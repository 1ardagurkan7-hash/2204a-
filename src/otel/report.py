"""Tohumlu deney kayıtlarını dışa aktar ve örnek koşuları çiz."""

from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from otel.config import DEVELOPMENT_SEEDS, WINDOW_MIN, HotelConfig
from otel.simulation import HotelResult, simulate
from tek_oda.config import DAY_H, HOUR, MINUTE, PROFILES
from tek_oda.metrics import energy

__all__ = ["write_report"]


def _label(result: HotelResult) -> str:
    if result.config.antalya:
        return "Antalya"
    room = result.config.room
    return f"{room.low:g}-{room.high:g}"


def _room_table(result: HotelResult) -> pd.DataFrame:
    return pd.DataFrame.from_records([
        {
            "room_id": room.room_id,
            "r_k_per_kw": room.physics.r,
            "c_kwh_per_k": room.physics.c,
            "qi_kw": room.physics.qi,
            "solar_peak_kw": room.physics.solar_peak,
            "occupied": room.guest is not None,
            "permitted": room.guest.permitted if room.guest else False,
            "preference_c": room.guest.preference_c if room.guest else None,
            "seed_temp_c": room.initial_c,
            "measurement_start_c": start.temp_c,
            "measurement_start_on": start.ac.on,
            "measurement_start_integral_k_min": start.ac.integral_k_min,
            "measurement_start_age_s": start.ac.age_s,
            "measurement_start_capacity_kw": start.ac.q_kw,
            "measurement_start_target_kw": start.ac.target_kw,
        }
        for room, start in zip(result.rooms, result.start_states, strict=True)
    ])


def _summary(result: HotelResult) -> dict:
    meter = result.hotel
    peak = result.windows.loc[result.windows.mean_kw.idxmax()]
    ac_kwh = energy(meter.ac_kw, MINUTE)
    other_kwh = energy(meter.other_kw, MINUTE)
    total_kwh = energy(meter.total_kw, MINUTE)
    return {
        "profile_c": _label(result),
        "seed": result.config.seed,
        "rooms": result.config.room_count,
        "occupied": result.config.occupied_count,
        "permitted": result.config.permitted_count,
        "base_other_kw": result.config.base_load_kw,
        "peak_15min_kw": peak.mean_kw,
        "peak_start_s": int(peak.start_s),
        "total_kwh": total_kwh,
        "ac_kwh": ac_kwh,
        "other_kwh": other_kwh,
        "ac_share_pct": ac_kwh / total_kwh * 100 if total_kwh else None,
        "other_share_pct": other_kwh / total_kwh * 100 if total_kwh else None,
    }


def _plot(result: HotelResult, room_energy: pd.Series, path: Path, limits: tuple[float, float]):
    meter = result.hotel
    fig = Figure(figsize=(12, 9), layout="constrained")
    axes = fig.subplot_mosaic([["total", "total"], ["loads", "compressors"], ["heat", "energy"]])
    fig.suptitle(
        f"{result.config.room_count} odalı normal otel  ·  Dış hava {_label(result)} °C"
        f"  ·  Tohum {result.config.seed}",
        weight="bold", fontsize=17,
    )
    edges_h = np.r_[meter.time_s.to_numpy() / HOUR, DAY_H]
    total = axes["total"]
    total.stairs(meter.total_kw, edges_h, baseline=None, color="#233952", alpha=0.55,
                 label="Dakika ortalaması")
    window_edges = np.r_[result.windows.start_s.to_numpy() / HOUR, DAY_H]
    total.stairs(result.windows.mean_kw, window_edges, baseline=None, color="#0072B2",
                 linewidth=2, label=f"Sabit {WINDOW_MIN} dk ortalaması")
    total.legend(frameon=False, ncols=2)
    total.set(title="Toplam elektrik gücü", ylabel="Güç (kW)", ylim=(0, None))
    loads = axes["loads"]
    loads.stairs(meter.ac_kw, edges_h, baseline=None, color="#0072B2", label="Klima")
    loads.stairs(meter.other_kw, edges_h, baseline=None, color="#b64c11", linestyle="--",
                 label="Klima dışı")
    loads.legend(frameon=False)
    loads.set(title="Elektrik yükü bileşenleri", ylabel="Güç (kW)", ylim=(0, None))
    compressors = axes["compressors"]
    compressors.stairs(meter.running_compressors, edges_h, baseline=None, color="#233952")
    compressors.set(title="Çalışan kompresörler", ylabel="Adet",
                    ylim=(0, max(1, result.config.room_count)))
    heat = axes["heat"]
    matrix = result.readings.pivot(index="room_id", columns="time_s", values="temp_c")
    from matplotlib import colormaps
    heat_cmap = colormaps["cividis"].with_extremes(over="#d97706")
    image = heat.imshow(
        matrix, origin="lower", aspect="auto", interpolation="nearest", cmap=heat_cmap,
        extent=(0, DAY_H, 0.5, len(matrix) + 0.5), vmin=limits[0], vmax=limits[1],
    )
    fig.colorbar(image, ax=heat, extend="max",
                 label="Sıcaklık (°C)\n(turuncu >26: boş)")
    heat.set(title="Oda sıcaklığı · dakika başı", ylabel="Oda numarası")
    for ax in (total, loads, compressors, heat):
        ax.set(xlim=(0, DAY_H), xticks=[0, 6, 12, 18, 24], xlabel="Günün saati")
    energy_axis = axes["energy"]
    energy_axis.bar(room_energy.index, room_energy, color="#0072B2", width=0.75)
    energy_axis.set(title="Oda başına klima enerjisi", ylabel="Enerji (kWh)",
                    xlabel="Oda numarası", ylim=(0, None))
    for ax in (total, loads, compressors, energy_axis):
        ax.grid(axis="y", alpha=0.2)
        ax.set_axisbelow(True)
    fig.savefig(path, dpi=150, facecolor="white")


def write_report(output: Path, *, all_traces: bool = False) -> pd.DataFrame:
    """İki hava profili ve on tohum için özet. İlk tohum için grafik ve ham kayıt."""
    output.mkdir(parents=True, exist_ok=True)
    summaries = []
    room_energies = []
    samples = []
    for low, high in PROFILES:
        for seed in DEVELOPMENT_SEEDS:
            cfg = HotelConfig(seed=seed)
            cfg = replace(cfg, room=replace(cfg.room, low=low, high=high))
            result = simulate(cfg)
            profile = _label(result)
            summaries.append(_summary(result))
            per_room = result.readings.groupby("room_id").cumulative_kwh.last()
            room_energies.append(per_room.rename("ac_kwh").reset_index().assign(
                profile_c=profile, seed=seed,
            ))
            if seed == DEVELOPMENT_SEEDS[0]:
                samples.append((result, per_room))
            if seed == DEVELOPMENT_SEEDS[0] or all_traces:
                stem = f"{profile}-tohum-{seed}"
                _room_table(result).to_csv(output / f"{stem}-ozellikler.csv", index=False)
                result.hotel.to_csv(output / f"{stem}-otel.csv", index=False)
                result.windows.to_csv(output / f"{stem}-pencereler.csv", index=False)
                result.readings.to_csv(output / f"{stem}-odalar.csv.gz", index=False,
                                       compression={"method": "gzip", "mtime": 0})
    limits = (
        min(result.readings.temp_c.min() for result, _ in samples),
        26.0,
    )
    for result, per_room in samples:
        _plot(result, per_room, output / f"{_label(result)}-tohum-{result.config.seed}.png", limits)
    summary = pd.DataFrame(summaries)
    summary.to_csv(output / "ozet.csv", index=False)
    pd.concat(room_energies, ignore_index=True).to_csv(output / "oda-enerjisi.csv", index=False)
    return summary
