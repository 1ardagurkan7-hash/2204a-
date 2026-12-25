"""Eşleştirilmiş geliştirme ve bağımsız doğrulama. python -m otel.validation"""

from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

from otel.config import ANTALYA, DEVELOPMENT_SEEDS, TEST_SEEDS, WEATHERS, scenario
from otel.dispatch import RATES, Dispatcher
from otel.paired import evaluate, managed, normal_forecast
from otel.rebound import ReboundDispatcher
from otel.simulation import measure, simulate


def block(args):
    count, profile, seed = args
    if seed not in DEVELOPMENT_SEEDS + TEST_SEEDS:
        raise ValueError("Tanımsız deney tohumu")
    cfg = scenario(profile, count, seed)
    base = simulate(cfg)
    rooms, initial = base.rooms, base.start_states
    forecast = normal_forecast(cfg, rooms, initial)
    rows = []
    for offset in (0,) if seed in DEVELOPMENT_SEEDS else (0, -1, 1):
        a = (
            base
            if not offset
            else measure(cfg, rooms, initial, outdoor_offset_c=offset)
        )
        for rate in RATES:
            row = dict(
                group="test" if seed in TEST_SEEDS else "dev",
                rooms=count,
                profile=ANTALYA if cfg.antalya else f"{profile[0]}-{profile[1]}",
                seed=seed,
                offset_c=offset,
                rate_pct=round(rate * 100),
            )
            for arm, cls in (("d", Dispatcher), ("e", ReboundDispatcher)):
                day, ctl = managed(
                    cfg,
                    rooms,
                    initial,
                    forecast,
                    rate,
                    outdoor_offset_c=offset,
                    controller_cls=cls,
                )
                stats, win = evaluate(a, day, ctl, forecast)
                row.update(
                    a_mean_kw=win.a_kw.mean(),
                    a_day_kw=stats["a_day_kw"],
                    a_violation=stats["a_violation_c_min"],
                    a_hits=int((win.a_kw <= win.target_kw).sum()),
                )
                row[arm + "_mean_kw"] = win.d_kw.mean()
                row[arm + "_day_kw"] = stats["d_day_kw"]
                row[arm + "_violation"] = stats["d_violation_c_min"]
                for key in ("hits", "reduction_kw", "rebound_kw", "p90_p10_c"):
                    row[arm + "_" + key] = stats[key]
            rows.append(row)
    return rows


def run(output, workers=4):
    output.mkdir(parents=True, exist_ok=True)
    blocks = [
        *product([25], WEATHERS, DEVELOPMENT_SEEDS),
        *product([100, 50, 25], WEATHERS, TEST_SEEDS),
    ]
    records = []
    with ProcessPoolExecutor(workers) as pool:
        for i, rows in enumerate(pool.map(block, blocks)):
            records.extend(rows)
            print(i + 1, len(blocks), blocks[i], flush=True)
    pd.DataFrame(records).to_csv(output / "kosular.csv", index=False)
    report(output)


GROUP = ["group", "rooms", "profile", "offset_c", "rate_pct"]


def summarize(runs):
    """Her hücrede tohumlar arası özet. Tohum içindeki A, D ve E birlikte kalır."""
    rng = np.random.default_rng(2204)
    rows = []
    for key, data in runs.groupby(GROUP, sort=True):
        seeds = TEST_SEEDS if key[0] == "test" else DEVELOPMENT_SEEDS
        if sorted(data.seed) != list(seeds):
            raise ValueError(f"Eksik veya yinelenen tohum: {key}")
        row = dict(zip(GROUP, key, strict=True))
        row.update(data.drop(columns=[*GROUP, "seed"]).mean().to_dict())
        day = data.e_day_kw - data.a_day_kw
        rebound = data.e_rebound_kw - data.d_rebound_kw
        comparable = (data.e_hits - data.d_hits).abs() / 8 <= 0.02
        row.update(
            n=len(data),
            day_down=(day < 0).sum(),
            day_up=(day > 0).sum(),
            day_equal=(day == 0).sum(),
            rebound_down=(rebound < 0).sum(),
            event_down=(data.e_reduction_kw > 0).sum(),
            similar_hits=comparable.sum(),
            similar_rebound_down=(comparable & (rebound < 0)).sum(),
            max_violation=data[["a_violation", "d_violation", "e_violation"]]
            .max()
            .max(),
        )
        samples = rng.integers(len(data), size=(10000, len(data)))
        for name, values in (
            ("day_e_a", day),
            ("rebound_e_d", rebound),
            ("event_a_e", data.e_reduction_kw),
        ):
            q1, median, q3 = np.percentile(values, [25, 50, 75])
            low, high = np.percentile(
                values.to_numpy()[samples].mean(axis=1), [2.5, 97.5]
            )
            row.update(
                {
                    name + "_median": median,
                    name + "_iqr": q3 - q1,
                    name + "_mean_lo": low,
                    name + "_mean_hi": high,
                }
            )
        rows.append(row)
    return pd.DataFrame(rows)


def plot(runs, output):
    """Her ölçekte üç iklim. Aynı eksende olay azaltımı ve dönüş farkı."""
    from matplotlib.figure import Figure
    from matplotlib.ticker import FuncFormatter

    test = runs[runs.group == "test"]
    names = ["27-37", "29-40", ANTALYA]
    styles = [
        ("a", "A · Normal", "#17324D", "o"),
        ("d", "D · Mevcut", "#B45309", "s"),
        ("e", "E · Yeni", "#00766F", "^"),
    ]
    for scale in (25, 50, 100):
        data = test[test.rooms == scale]
        means = data.groupby("profile").mean(numeric_only=True).loc[names]
        fig = Figure(figsize=(11, 4.6), layout="constrained")
        axes = fig.subplots(1, 3)
        fig.suptitle(
            f"{scale} oda · Bağımsız senaryoların ortalaması",
            color="#17324D",
            fontsize=15,
            fontweight="bold",
        )
        for ax, title, key in zip(
            axes,
            ["Olay ortalaması", "Dönüş ek piki", "Günlük 15 dk tepe"],
            ["mean_kw", "rebound_kw", "day_kw"],
            strict=True,
        ):
            for i, (code, label, color, symbol) in enumerate(styles):
                y = (
                    np.zeros(3)
                    if code == "a" and key == "rebound_kw"
                    else means[code + "_" + key]
                )
                ax.scatter(
                    np.arange(3) + (i - 1) * 0.16,
                    y,
                    label=label,
                    color=color,
                    marker=symbol,
                    s=52,
                )
            ax.set_xticks(range(3), ["27–37 °C", "29–40 °C", ANTALYA])
            ax.set_xlim(-0.5, 2.5)
            ax.set_ylabel("kW")
            ax.set_title(title, pad=12)
            ax.yaxis.set_major_formatter(
                FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))
            )
            ax.set_axisbelow(True)
            ax.grid(axis="y", alpha=0.3)
            ax.spines[["top", "right"]].set_visible(False)
        axes[1].legend(loc="center", frameon=False)
        fig.savefig(output / f"guc-{scale}.png", dpi=160)


def report(output):
    runs = pd.read_csv(output / "kosular.csv", float_precision="round_trip")
    summary = summarize(runs)
    summary.to_csv(output / "ozet.csv", index=False, float_format="%.10g")
    plot(runs, output)


if __name__ == "__main__":
    run(Path("docs/dogrulama"))
