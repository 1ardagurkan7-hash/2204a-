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
from tek_oda.experiment import run, warm_up
from tek_oda.metrics import balance_error, compare, energy


def _plot(frames: dict[str, pd.DataFrame], profile: str, path: Path) -> None:
    fig = Figure(figsize=(12, 6), layout="constrained")
    axes = fig.subplots(2, 2, sharex="col", sharey="row")
    fig.suptitle(f"Tek oda   /   Dış hava {profile} °C", size=16, weight="bold")
    styles = [("Normal", "#233952", "-"), ("I · 15 dk", "#bc4600", "--"),
              ("Ayrı test · 60 dk", "#00766a", ":")]
    start = START_S / HOUR
    end = start + (DURATIONS["tf"] + RETURN_S) / HOUR
    for col, (lo, hi) in enumerate([(0, DAY_H), (start - 1, end)]):
        top, bottom = axes[:, col]
        top.set_title(["Deney günü", "Komut ve dönüş"][col], loc="left")
        for frame, (label, color, line) in zip(frames.values(), styles, strict=True):
            times = np.r_[frame.time_s.to_numpy() / HOUR, DAY_H]
            temp = np.r_[frame.temp_c.to_numpy(), frame.end_c.iloc[-1]]
            top.plot(times, temp, label=label, color=color, ls=line, lw=2)
            bottom.stairs(frame.power_kw, times, color=color, ls=line, lw=2, baseline=None)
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
               ncols=3, frameon=False)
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
    for low, high in PROFILES:
        cfg = Config(low=low, high=high)
        fine = replace(cfg, dt_s=FINE_S)
        initial = warm_up(cfg)
        frames = run(cfg, initial=initial)
        independent = run(fine)
        common = run(fine, initial=initial)
        profile = f"{low}-{high}"
        _plot(frames, profile, output / f"{profile}.png")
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
            results.append(row)
    summary = pd.DataFrame(results)
    summary.to_csv(output / "ozet.csv", index=False)
    print(summary.to_string(index=False, na_rep="—"))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("sonuclar"))
    report(parser.parse_args().output)
