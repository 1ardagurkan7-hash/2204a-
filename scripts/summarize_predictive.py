"""Eşleştirilmiş trafo koşularını tohum düzeyinde özetle."""

from itertools import product

import numpy as np
import pandas as pd

from otel.predictive_validation import BLIND, DEVELOPMENT_SEEDS, GRIDS, OUTPUT, PROFILES

ARMS = ("A", "D", "E", "F0", "F")
KEY = ["profile", "seed", "offset", "grid", "arm"]
OUTCOMES = ["day_kwh", "day_minutes", "day_kwh15", "event_kwh", "return_kwh",
            "rebound_kw", "hotel_peak", "reduction_kw", "p90_p10_c"]


def read_runs(name, seeds):
    df = pd.read_csv(OUTPUT / f"{name}.csv")
    expected = set(product([p[0] for p in PROFILES], seeds, (-1, 0, 1), GRIDS, ARMS))
    if len(df) != len(expected) or set(df[KEY].itertuples(index=False, name=None)) != expected:
        raise ValueError(f"Eksik veya tekrarlı blok: {name}")
    if not np.isfinite(df.drop(columns=["grid", "arm", "top_share_pct"])).all().all():
        raise ValueError("Eksik ölçüm")
    if not df.top_share_pct.isna().equals(df.commands == 0):
        raise ValueError("Tanımsız yük payı ile komut sayısı uyuşmuyor")
    return df


def compare(df):
    """Tüm profil ve sapmaları aynı tohum içinde tutarak farkın aralığını hesapla."""
    rows = []
    seeds = sorted(df.seed.unique())
    draws = np.random.default_rng(2204).integers(len(seeds), size=(10000, len(seeds)))
    for grid, group in df.groupby("grid"):
        paired = group.set_index(KEY).sort_index()[OUTCOMES]
        f = paired.xs("F", level="arm")
        for arm in ARMS[:-1]:
            diff = f - paired.xs(arm, level="arm")
            cluster = diff.groupby(level="seed").mean().loc[seeds]
            for metric in OUTCOMES:
                samples = cluster[metric].to_numpy()[draws].mean(axis=1)
                low, high = np.quantile(samples, [0.025, 0.975])
                delta = diff[metric]
                rows.append(dict(grid=grid, reference=arm, metric=metric,
                                 mean=delta.mean(), low=low, high=high,
                                 lower=(delta < 0).sum(), equal=(delta == 0).sum(),
                                 higher=(delta > 0).sum()))
    return pd.DataFrame(rows)


def acceptance(df):
    rows = []
    for grid, group in df.groupby("grid"):
        indexed = group.set_index(KEY).sort_index()
        a = indexed.xs("A", level="arm")
        d = indexed.xs("D", level="arm")
        f = indexed.xs("F", level="arm")
        exposed = a.day_minutes > 0
        safe = f.day_minutes == 0
        rows.append(dict(
            grid=grid, blocks=len(f), exposed=exposed.sum(), prevented=(exposed & safe).sum(),
            introduced=(~exposed & ~safe).sum(), active=(f.commands > 0).sum(),
            lower_kwh=(f.day_kwh < a.day_kwh).sum(), lower_minutes=(f.day_minutes < a.day_minutes).sum(),
            comfort=(f.violation == 0).sum(), p90_p10=(f.p90_p10_c <= 0.025).sum(),
            fair_share=(f.top_share_pct <= 20).sum(), day_peak_ok=(f.hotel_peak <= a.hotel_peak).sum(),
            rebound_below_d=(f.rebound_kw < d.rebound_kw).sum(),
            rebound_goal=((f.rebound_kw <= 2) & (f.rebound_kw <= 0.25 * d.rebound_kw)).sum(),
            reduction_goal=((f.reduction_kw >= 2) & (f.reduction_pct >= 3)).sum(),
        ))
    return pd.DataFrame(rows)


def plot_peak(df):
    """A ve F farkını aynı oda tohumlarıyla altı hava koşulunda göster."""
    from matplotlib.figure import Figure
    from matplotlib.ticker import FuncFormatter

    paired = df[df.grid == "pik"].pivot(index=["profile", "offset", "seed"],
                                       columns="arm", values=["event_kwh", "day_kwh"])
    fig = Figure(figsize=(10, 4.7), layout="constrained")
    axes = fig.subplots(1, 2, sharey=True)
    for ax, metric, title in zip(axes, ["event_kwh", "day_kwh"],
                                 ["Yönetim · 12.30–14.30", "Günün tamamı"], strict=True):
        diff = paired[metric]["F"] - paired[metric]["A"]
        labels = []
        ax.axvline(0, color="#34495e", lw=1)
        for i, ((low, offset), group) in enumerate(diff.groupby(level=["profile", "offset"])):
            labels.append(f"{low}–{dict(PROFILES)[low]} °C   /   {offset:+d} °C")
            ax.scatter(group, np.full(len(group), i), s=22, alpha=0.55, color="#5486a5")
            ax.scatter(group.mean(), i, marker="D", s=55, color="#982c12", zorder=4)
        ax.set_yticks(range(len(labels)), labels)
        ax.set_title(title, pad=12)
        ax.set_xlabel("F − A (kWh)")
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:g}".replace(".", ",")))
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0, pad=8)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#e0e5e9")
        ax.margins(x=0.08, y=0.12)
    left = min(ax.get_xlim()[0] for ax in axes)
    right = max(ax.get_xlim()[1] for ax in axes)
    for ax in axes:
        ax.set_xlim(left, right)
    axes[0].invert_yaxis()
    axes[0].set_ylabel("Hava profili / sapma")
    fig.suptitle("Değişken dış yükte anma aşım enerjisinin değişimi", fontsize=15)
    fig.supxlabel("Mavi noktalar eşleşmiş tohumları, kırmızı baklavalar ortalamayı gösterir.",
                  fontsize=10)
    fig.savefig(OUTPUT / "pik.png", dpi=180)


def main():
    for name, seeds in [("gelistirme", DEVELOPMENT_SEEDS), ("kor", BLIND)]:
        runs = read_runs(name, seeds)
        if name == "kor":
            plot_peak(runs)
        mean = runs.drop(columns=["profile", "seed", "offset"]).groupby(["grid", "arm"]).mean()
        mean.to_csv(OUTPUT / f"{name}_ozet.csv")
        compare(runs).to_csv(OUTPUT / f"{name}_fark.csv", index=False)
        acceptance(runs).to_csv(OUTPUT / f"{name}_kabul.csv", index=False)


if __name__ == "__main__":
    main()
