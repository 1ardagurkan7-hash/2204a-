"""İki hava profilinin deney kaydını, hata tablosunu ve grafiklerini yaz."""

from argparse import ArgumentParser
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from tek_oda.config import (
    DAY_H, DURATIONS, FINE_S, HOUR, PROFILES, RETURN_S, START_S, Config,
)
from tek_oda.experiment import run, run_guarded, warm_up
from tek_oda.metrics import balance_error, compare, compressor_regimes, energy
from tek_oda.sensitivity import analytic_validation, run_sensitivity


def _plot(frames: dict[str, pd.DataFrame], profile: str, path: Path,
          guarded: pd.DataFrame | None = None) -> None:
    fig = Figure(figsize=(12, 6.2), layout="constrained")
    axes = fig.subplots(2, 2, sharex="col", sharey="row")
    fig.suptitle(f"Tek oda   /   Dış hava {profile} °C", size=15, weight="bold")
    series = [
        (frames["normal"], "Normal", "#233952", "-"),
        (frames["I"], "I · 15 dk", "#bc4600", "--"),
        (frames["tf"], "Stres testi · 60 dk", "#00766a", ":"),
    ]
    if guarded is not None:
        series.append((guarded, "Konfor korumalı (m=0,3 °C)", "#7b2cbf", "-."))
    start = START_S / HOUR
    end = start + (DURATIONS["tf"] + RETURN_S) / HOUR
    for col, (lo, hi) in enumerate([(0, DAY_H), (start - 1, end)]):
        top, bottom = axes[:, col]
        top.set_title(["Deney günü", "Komut ve dönüş"][col], loc="left")
        for frame, label, color, line in series:
            times = np.r_[frame.time_s.to_numpy() / HOUR, DAY_H]
            temp = np.r_[frame.temp_c.to_numpy(), frame.end_c.iloc[-1]]
            top.plot(times, temp, label=label, color=color, ls=line, lw=2)
            bottom.stairs(frame.power_kw, times, color=color, ls=line, lw=2, baseline=None)
        top.axhline(24.0, color="#c1121f", lw=1.0, ls="--", alpha=0.55)
        for ax in (top, bottom):
            ax.set_xlim(lo, hi)
            ax.grid(alpha=0.18)
            ax.spines[["top", "right"]].set_visible(False)
            for duration in DURATIONS.values():
                ax.axvline(start + duration / HOUR, color="#777777", lw=0.8, alpha=0.6)
        bottom.set_xlabel("Günün saati")
        bottom.set_xticks(np.arange(lo, hi + 1, 1 if col else 3))
    axes[0, 0].set_ylabel("Oda sıcaklığı (°C)")
    axes[1, 0].set_ylabel("Elektrik gücü (kW)")
    axes[1, 0].set_ylim(bottom=0)
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="outside lower center",
               ncols=len(series), frameon=False)
    fig.savefig(path, dpi=150)


def _plot_sensitivity(df: pd.DataFrame, path: Path) -> None:
    """Parametre duyarlılığının geri dönüş zirvesi ve sıcaklık sapmasına etkisini çiz."""
    params = ["c", "r", "kp", "ti_min", "cop", "band"]
    labels = {
        "c": "Isıl kapasite C (kWh/K)",
        "r": "Isıl direnç R (K/kW)",
        "kp": "PI kazancı Kp (kW/K)",
        "ti_min": "İntegral süresi Ti (dk)",
        "cop": "Sabit COP",
        "band": "Termostat bandı b (±°C)",
    }
    fig = Figure(figsize=(12, 7.2), layout="constrained")
    axes = fig.subplots(2, 3)
    fig.suptitle("Duyarlılık analizi (27–37 °C) · Geri dönüş zirvesi (kW)", size=14, weight="bold")
    for ax, param in zip(axes.flat, params, strict=True):
        sub = df[df["parameter"] == param]
        for case, label, color, marker in [
            ("I", "I · 15 dk", "#bc4600", "o"),
            ("tf", "Stres · 60 dk", "#00766a", "s"),
        ]:
            part = sub[sub["case"] == case].sort_values("value")
            ax.plot(part["value"], part["peak_extra_kw"], label=label, color=color,
                    marker=marker, lw=2, ms=5)
        ax.set_title(labels[param], loc="left", fontsize=10.5)
        ax.set_ylabel("Ek zirve (kW)")
        ax.set_ylim(bottom=0)
        ax.grid(alpha=0.2)
        ax.spines[["top", "right"]].set_visible(False)
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="outside lower center",
               ncols=2, frameon=False)
    fig.savefig(path, dpi=150)


def _differences(frame: pd.DataFrame, fine: pd.DataFrame, cfg: Config) -> tuple[float, float]:
    # Adım sonlarını eşleştir. İlk anı ve 24.00'ü de kıyasa kat.
    stride = cfg.dt_s // FINE_S  # {1} bir kaba adım başına ince adım sayısı
    temp = np.r_[frame.temp_c.iloc[0], frame.end_c]
    reference = np.r_[fine.temp_c.iloc[0], fine.end_c.iloc[stride - 1::stride]]
    kwh = energy(fine.power_kw, FINE_S)  # {kWh} elektrik, ince adım referansı
    return np.max(abs(temp - reference)), abs(energy(frame.power_kw, cfg.dt_s) - kwh) / kwh


def report(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    results = []
    guarded_results = []
    for low, high in PROFILES:
        cfg = Config(low=low, high=high)
        fine = replace(cfg, dt_s=FINE_S)
        initial = warm_up(cfg)
        frames = run(cfg, initial=initial)
        independent = run(fine)
        common = run(fine, initial=initial)
        guarded_m03 = run_guarded(cfg, duration_s=DURATIONS["tf"], margin_c=0.3, initial=initial)
        guarded_m00 = run_guarded(cfg, duration_s=DURATIONS["tf"], margin_c=0.0, initial=initial)
        profile = f"{low}-{high}"
        _plot(frames, profile, output / f"{profile}.png", guarded=guarded_m03)
        for key, frame in frames.items():
            frame.to_csv(output / f"{profile}-{key}.csv", index=False)
            temperature, electric = _differences(frame, independent[key], cfg)
            same_t, same_w = _differences(frame, common[key], cfg)
            row = dict(
                profile=profile, case=key, daily_kwh=energy(frame.power_kw, cfg.dt_s),
                fine_kwh=energy(independent[key].power_kw, FINE_S),
                balance_pct=100 * balance_error(frame, cfg),
                fine_balance_pct=100 * balance_error(independent[key], fine),
                max_temp_diff_c=temperature, energy_diff_pct=100 * electric,
                common_temp_diff_c=same_t, common_energy_diff_pct=100 * same_w,
            )
            if key != "normal":
                row.update(compare(frames["normal"], frame, DURATIONS[key], cfg))
                row.update(compressor_regimes(frames["normal"], frame, DURATIONS[key], cfg))
            results.append(row)
        for g_label, g_frame, margin_c in [
            ("korumali_m03", guarded_m03, 0.3),
            ("korumali_m00", guarded_m00, 0.0),
        ]:
            g_row = dict(
                profile=profile,
                case=g_label,
                margin_c=margin_c,
                daily_kwh=energy(g_frame.power_kw, cfg.dt_s),
                balance_pct=100 * balance_error(g_frame, cfg),
            )
            g_row.update(compare(frames["normal"], g_frame, DURATIONS["tf"], cfg))
            g_row.update(compressor_regimes(frames["normal"], g_frame, DURATIONS["tf"], cfg))
            guarded_results.append(g_row)

    summary = pd.DataFrame(results)
    summary.to_csv(output / "ozet.csv", index=False)
    guarded_df = pd.DataFrame(guarded_results)
    guarded_df.to_csv(output / "korumali.csv", index=False)

    analytic_df = analytic_validation(Config())
    analytic_df.to_csv(output / "analitik.csv", index=False)

    sens_df = run_sensitivity(Config())
    sens_df.to_csv(output / "duyarlilik.csv", index=False)
    _plot_sensitivity(sens_df, output / "duyarlilik.png")

    print(summary.to_string(index=False, na_rep="—"))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("sonuclar"))
    report(parser.parse_args().output)
