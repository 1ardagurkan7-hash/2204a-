"""Aşama 2B için 20 normal gün ve 60 yönetilen gün."""

from argparse import ArgumentParser
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from otel.config import DEVELOPMENT_SEEDS, HotelConfig, WINDOW_MIN as W
from otel.dispatch import FOLLOW, NOTICE, RATES, RETURNS, START, STOP
from otel.paired import evaluate, managed, normal_forecast, outdoor_bias_c
from otel.simulation import measure, simulate
from tek_oda.config import PROFILES


def plot(samples, output):
    fig = Figure(figsize=(12, 7), layout="constrained")
    axes = fig.subplots(2, 1, sharex=True, sharey=True)
    for ax, (profile, curves) in zip(axes, samples.items(), strict=True):
        ax.set_title(f"Dış hava {profile} °C   ·   Tohum 1", loc="left")
        ax.axvspan(START, STOP, color="#dbeceb")
        ax.axvspan(STOP, FOLLOW, color="#f6eee3")
        for (label, curve), color, style in zip(
            curves.items(), ["#172b42", "#0072b2", "#ac4400", "#6a4093"],
            ["-", "--", "-.", ":"], strict=True,
        ):
            ax.stairs(curve, np.arange(len(curve) + 1) * W, label=label,
                      color=color, ls=style, lw=2, baseline=None)
        ax.set(xlim=(NOTICE - W, FOLLOW + W), ylabel="15 dk ortalama güç (kW)")
        ax.grid(axis="y", alpha=0.25)
    ticks = np.arange(NOTICE - W, FOLLOW + W, 30)
    axes[-1].set_xticks(ticks, [f"{t // 60:02}:{t % 60:02}" for t in ticks])
    fig.suptitle("Otel gücü   •   12.30–14.30 yönetim ve 14.30–16.30 dönüş", weight="bold")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside lower center", ncols=4)
    fig.savefig(output / "guc.png", dpi=160)


def differences(data):
    """Önce aynı tohumda A−D farkını al, sonra tohumlar arasında özetle."""
    paired = data[["profile", "rate_pct"]].copy()
    for metric in ("event_kw", "day_kw", "return_kw", "kwh"):
        paired[metric] = data["a_" + metric] - data["d_" + metric]
    return paired.groupby(["profile", "rate_pct"]).quantile(
        [.25, .50, .75]
    ).rename_axis(["profile", "rate_pct", "quantile"]).reset_index()


def _summarize(runs):
    data = pd.DataFrame(runs)
    groups = data.groupby(["profile", "rate_pct"])
    summary = groups.mean(numeric_only=True).drop(columns="seed")
    summary["hits"] = groups.hits.sum()
    summary["windows"] = groups.size() * ((STOP - START) // W)
    summary["success_pct"] = summary.hits / summary.windows * 100
    summary["worst_rebound_kw"] = groups.rebound_kw.max()
    summary["worst_overshoot_c"] = groups.max_overshoot_c.max()
    for minute in RETURNS:
        end = f"returned_{minute}"
        summary[end] = groups[end].sum()
    return data, summary


def report(output: Path, full=False):
    output.mkdir(parents=True, exist_ok=True)
    runs, weather_runs, windows, samples = [], [], [], {}
    decisions, estimates, commands = [], [], []
    for low, high in PROFILES:
        profile = f"{low}-{high}"
        for seed in DEVELOPMENT_SEEDS:
            cfg = HotelConfig(seed=seed)
            cfg = replace(cfg, room=replace(cfg.room, low=low, high=high))
            a = simulate(cfg)
            forecast = normal_forecast(cfg, a.rooms, a.start_states)
            bias_c = outdoor_bias_c(seed)
            actual_load = a.hotel.other_kw.to_numpy()
            a_weather = measure(
                cfg, a.rooms, a.start_states, other=actual_load, outdoor_offset_c=bias_c,
            )
            if seed == 1:
                samples[profile] = {"A": a.windows.mean_kw.to_numpy()}
            for rate in RATES:
                pct = round(100 * rate)
                context = dict(profile=profile, seed=seed, rate_pct=pct)
                d, ctl = managed(cfg, a.rooms, a.start_states, forecast, rate)
                summary, table = evaluate(a, d, ctl, forecast)
                runs.append({**context, **summary})
                windows.append(table.assign(**context))
                if seed == 1:
                    samples[profile][f"D %{pct}"] = d.windows.mean_kw.to_numpy()
                if full or (seed == 1 and pct == 10 and low == PROFILES[0][0]):
                    for entries, sink in ((ctl.decisions, decisions), (ctl.commands, commands),
                                          (ctl.estimates, estimates)):
                        sink.extend({**context, **entry} for entry in entries)
                d_w, ctl_w = managed(
                    cfg, a.rooms, a.start_states, forecast, rate,
                    actual_load=actual_load, outdoor_offset_c=bias_c,
                )
                w_summary, _ = evaluate(a_weather, d_w, ctl_w, forecast)
                weather_runs.append({**context, "outdoor_bias_c": bias_c, **w_summary})
    plot(samples, output)
    data, summary = _summarize(runs)
    _, weather_summary = _summarize(weather_runs)
    for name, frame in (
        ("farklar", differences(data)),
        ("ozet", summary.reset_index()),
        ("hava-sapmasi", weather_summary.reset_index()),
        ("kosular", data),
        ("pencereler", pd.concat(windows)), ("kararlar", pd.DataFrame(decisions)),
        ("komutlar", pd.DataFrame(commands)), ("tahminler", pd.DataFrame(estimates)),
    ):
        if "top_share_pct" in frame:
            frame["fairness_status"] = np.where(frame.burden_c_min == 0, "müdahale yok", "ölçüldü")
        frame.to_csv(output / f"{name}.csv", index=False, float_format="%.9g")
    return summary


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("sonuclar/2b"))
    parser.add_argument("--full", action="store_true", help="Tüm karar günlüklerini yaz")
    args = parser.parse_args()
    print(report(args.output, args.full).round(4).to_string())
