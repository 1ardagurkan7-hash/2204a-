"""Bulgular şekillerini kayıtlı CSV dosyalarından üretir. Simülasyon çalıştırmaz."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent

COLORS = {
    "A": "#4D4D4D",
    "D": "#0072B2",
    "E": "#E69F00",
    "F0": "#7B3294",
    "F": "#1B7F3A",
    "hedef": "#B22222",
}
HATCH = {"A": "", "D": "///", "E": "\\\\\\", "F0": "xx", "F": "..", "27-37": "", "29-40": "///"}


def virgul(value, _pos=None):
    text = f"{value:.3f}".rstrip("0").rstrip(".")
    return text.replace(".", ",")


def style():
    plt.rcParams.update(
        {
            "font.family": "Liberation Serif",
            "font.size": 9,
            "axes.labelsize": 9,
            "axes.titlesize": 10,
            "legend.fontsize": 8,
            "xtick.labelsize": 8,
            "ytick.labelsize": 8,
            "axes.linewidth": 0.6,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "savefig.facecolor": "white",
            "axes.unicode_minus": False,
        }
    )


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=300, bbox_inches="tight")
    fig.savefig(OUT / f"{name}.svg", bbox_inches="tight")
    plt.close(fig)


def sekil5():
    ozet = pd.read_csv(ROOT / "docs/tek-oda/ozet.csv")
    kor = pd.read_csv(ROOT / "docs/tek-oda/korumali.csv")
    labels = ["15 dk\nmüdahale", "60 dk\nkorumasız", "60 dk\nm = 0,3 °C", "60 dk\nm = 0,0 °C"]
    fig, axes = plt.subplots(1, 2, figsize=(6.4, 3.15), constrained_layout=True)
    x = np.arange(len(labels))
    width = 0.36
    for i, profile in enumerate(["27-37", "29-40"]):
        viol, reb = [], []
        row_i = ozet[(ozet.profile == profile) & (ozet.case == "I")].iloc[0]
        row_s = ozet[(ozet.profile == profile) & (ozet.case == "tf")].iloc[0]
        row_m3 = kor[(kor.profile == profile) & (kor.margin_c == 0.3)].iloc[0]
        row_m0 = kor[(kor.profile == profile) & (kor.margin_c == 0.0)].iloc[0]
        for row in (row_i, row_s, row_m3, row_m0):
            viol.append(row.comfort_violation_min)
            reb.append(row.peak_extra_kw)
        offset = (i - 0.5) * width
        color = "#4D4D4D" if profile == "27-37" else "#0072B2"
        for ax, values in ((axes[0], viol), (axes[1], reb)):
            ax.bar(
                x + offset,
                values,
                width,
                label=profile.replace("-", "–") + " °C",
                color=color,
                hatch=HATCH[profile],
                edgecolor="black",
                linewidth=0.4,
            )
    axes[0].set_ylabel("Konfor ihlali (dk)")
    axes[1].set_ylabel("Dönüş ek gücü (kW)")
    axes[1].yaxis.set_major_formatter(FuncFormatter(virgul))
    for ax in axes:
        ax.set_xticks(x, labels)
        ax.set_ylim(bottom=0)
        ax.legend(frameon=False)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    axes[0].set_title("Konfor sınırı aşımı")
    axes[1].set_title("Müdahale sonrası ek güç")
    save(fig, "sekil5-tek-oda")


def sekil6():
    runs = pd.read_csv(ROOT / "docs/kucuk-otel/2b/kosular.csv")
    rates = [5, 10, 15]
    hotel = [runs.loc[runs.rate_pct == rate, "hotel_pct"].mean() for rate in rates]
    klima = [runs.loc[runs.rate_pct == rate, "ac_pct"].mean() for rate in rates]
    fig, ax = plt.subplots(figsize=(6.4, 3.2), constrained_layout=True)
    x = np.arange(len(rates))
    width = 0.34
    ax.bar(x - width / 2, hotel, width, label="Toplam otel gücü", color="#4D4D4D", edgecolor="black", linewidth=0.4)
    ax.bar(
        x + width / 2,
        klima,
        width,
        label="Yalnız klima gücü",
        color="#0072B2",
        hatch="///",
        edgecolor="black",
        linewidth=0.4,
    )
    ax.plot(x, rates, "o", color=COLORS["hedef"], label="Konulan hedef", markersize=6)
    for i, rate in enumerate(rates):
        ax.hlines(rate, i - 0.42, i + 0.42, colors=COLORS["hedef"], linestyles="--", linewidth=0.8)
    ax.set_xticks(x, ["%5", "%10", "%15"])
    ax.set_xlabel("Konulan azaltım hedefi")
    ax.set_ylabel("Gerçekleşen ortalama azaltım (%)")
    ax.set_ylim(0, 18)
    ax.yaxis.set_major_formatter(FuncFormatter(virgul))
    ax.legend(frameon=False, loc="upper left")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    save(fig, "sekil6-hedef-gerceklesen")


def sekil7():
    runs = pd.read_csv(ROOT / "docs/dogrulama/kosular.csv")
    test = runs[runs.group == "test"].copy()
    test["d_pct"] = 100 * test.d_reduction_kw / test.a_mean_kw
    test["e_pct"] = 100 * test.e_reduction_kw / test.a_mean_kw
    rooms = [25, 50, 100]
    fig, axes = plt.subplots(1, 3, figsize=(6.5, 3.05), constrained_layout=True)
    x = np.arange(len(rooms))
    width = 0.36
    series = [
        (axes[0], "d_pct", "e_pct", "Olay azaltımı (%)"),
        (axes[1], "d_rebound_kw", "e_rebound_kw", "Dönüş ek piki (kW)"),
        (axes[2], None, None, "Günlük tepe farkı (kW)"),
    ]
    test["d_day"] = test.d_day_kw - test.a_day_kw
    test["e_day"] = test.e_day_kw - test.a_day_kw
    series[2] = (axes[2], "d_day", "e_day", "A’ya göre günlük tepe farkı (kW)")
    for ax, dcol, ecol, ylabel in series:
        dvals = [test.loc[test.rooms == room, dcol].mean() for room in rooms]
        evals = [test.loc[test.rooms == room, ecol].mean() for room in rooms]
        ax.bar(x - width / 2, dvals, width, label="D", color=COLORS["D"], hatch="///", edgecolor="black", linewidth=0.4)
        ax.bar(x + width / 2, evals, width, label="E", color=COLORS["E"], hatch="\\\\\\", edgecolor="black", linewidth=0.4)
        ax.set_xticks(x, [str(room) for room in rooms])
        ax.set_xlabel("Oda sayısı")
        ax.set_ylabel(ylabel)
        ax.yaxis.set_major_formatter(FuncFormatter(virgul))
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.set_ylim(bottom=0)
    axes[0].legend(frameon=False, loc="upper left", bbox_to_anchor=(0.0, 1.0))
    axes[0].set_ylim(0, 4.6)
    save(fig, "sekil7-olcek")


def sekil8():
    runs = pd.read_csv(ROOT / "docs/trafo/ongorucu/kor.csv")
    pik = runs[runs.grid == "pik"]
    arms = ["A", "D", "E", "F0", "F"]
    means = [pik.loc[pik.arm == arm, "day_kwh"].mean() for arm in arms]
    wide = pik.pivot(index=["profile", "seed", "offset"], columns="arm")
    diff = wide.day_kwh["F"] - wide.day_kwh["A"]
    seeds = sorted(pik.seed.unique())
    cluster = diff.groupby(level="seed").mean().loc[seeds]
    draws = np.random.default_rng(2204).integers(len(seeds), size=(10000, len(seeds)))
    samples = cluster.to_numpy()[draws].mean(axis=1)
    low, high = np.quantile(samples, [0.025, 0.975])
    fig, axes = plt.subplots(1, 2, figsize=(6.5, 3.15), constrained_layout=True, gridspec_kw={"width_ratios": [1.45, 1]})
    axes[0].bar(
        arms,
        means,
        color=[COLORS[arm] for arm in arms],
        hatch=[HATCH[arm] for arm in arms],
        edgecolor="black",
        linewidth=0.4,
    )
    axes[0].set_ylabel("Günlük aşım enerjisi (kWh)")
    axes[0].set_xlabel("Algoritma")
    axes[0].set_ylim(0, 11)
    axes[0].yaxis.set_major_formatter(FuncFormatter(virgul))
    mean = float(diff.mean())
    axes[1].bar(["F − A"], [mean], color=COLORS["F"], hatch="..", edgecolor="black", linewidth=0.4, width=0.45)
    axes[1].errorbar(["F − A"], [mean], yerr=[[mean - low], [high - mean]], fmt="none", ecolor="black", capsize=4, linewidth=0.8)
    axes[1].axhline(0, color="black", linewidth=0.6)
    axes[1].set_ylabel("F − A günlük aşım farkı (kWh)")
    axes[1].set_ylim(-0.02, 0.09)
    axes[1].yaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v:.3f}".replace(".", ",")))
    for ax in axes:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    save(fig, "sekil8-trafo-asim")
    return mean, low, high


def sekil9():
    runs = pd.read_csv(ROOT / "docs/trafo/ongorucu/kor.csv")
    pik = runs[runs.grid == "pik"]
    wide = pik.pivot(index=["profile", "seed", "offset"], columns="arm")
    event = float((wide.event_kwh["F"] - wide.event_kwh["A"]).mean())
    ret = float((wide.return_kwh["F"] - wide.return_kwh["A"]).mean())
    daily = float((wide.day_kwh["F"] - wide.day_kwh["A"]).mean())
    labels = ["Müdahale\ndönemi", "Geri dönüş\ndönemi", "Günlük\nnet fark"]
    values = [event, ret, daily]
    colors = ["#1B7F3A", "#B22222", "#4D4D4D"]
    hatches = ["..", "xx", ""]
    fig, ax = plt.subplots(figsize=(6.4, 3.15), constrained_layout=True)
    bars = ax.bar(labels, values, color=colors, hatch=hatches, edgecolor="black", linewidth=0.4, width=0.62)
    ax.axhline(0, color="black", linewidth=0.6)
    ax.set_ylabel("F − A aşım enerjisi (kWh)")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v:.2f}".replace(".", ",")))
    for bar, value in zip(bars, values):
        y = value + (0.015 if value >= 0 else -0.028)
        ax.text(bar.get_x() + bar.get_width() / 2, y, f"{value:+.3f}".replace(".", ","), ha="center", va="bottom" if value >= 0 else "top", fontsize=8)
    ax.set_ylim(-0.28, 0.34)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    save(fig, "sekil9-mudahale-donus")
    return event, ret, daily


if __name__ == "__main__":
    style()
    sekil5()
    sekil6()
    sekil7()
    print("sekil8", sekil8())
    print("sekil9", sekil9())
