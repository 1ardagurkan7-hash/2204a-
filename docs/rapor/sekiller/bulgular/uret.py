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
    "profil_a": "#4D4D4D",
    "profil_b": "#0072B2",
}


def virgul(value, _pos=None):
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return text.replace(".", ",")


def style():
    plt.rcParams.update(
        {
            "font.family": "Liberation Serif",
            "font.size": 11,
            "axes.labelsize": 11,
            "axes.titlesize": 12,
            "legend.fontsize": 10,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
            "axes.linewidth": 0.7,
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


def clean(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(width=0.7, length=3.5)


def sekil5():
    ozet = pd.read_csv(ROOT / "docs/tek-oda/ozet.csv")
    kor = pd.read_csv(ROOT / "docs/tek-oda/korumali.csv")
    labels = ["15 dk\nmüdahale", "60 dk\nkorumasız", "60 dk\npay 0,30 °C", "60 dk\npay 0 °C"]
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 3.35), constrained_layout=True)
    x = np.arange(len(labels))
    width = 0.36
    for i, profile in enumerate(["27-37", "29-40"]):
        viol, reb = [], []
        rows = [
            ozet[(ozet.profile == profile) & (ozet.case == "I")].iloc[0],
            ozet[(ozet.profile == profile) & (ozet.case == "tf")].iloc[0],
            kor[(kor.profile == profile) & (kor.margin_c == 0.3)].iloc[0],
            kor[(kor.profile == profile) & (kor.margin_c == 0.0)].iloc[0],
        ]
        for row in rows:
            viol.append(row.comfort_violation_min)
            reb.append(row.peak_extra_kw)
        offset = (i - 0.5) * width
        color = COLORS["profil_a"] if profile == "27-37" else COLORS["profil_b"]
        for ax, values in ((axes[0], viol), (axes[1], reb)):
            ax.bar(
                x + offset,
                values,
                width,
                label=profile.replace("-", "–") + " °C",
                color=color,
                edgecolor="black",
                linewidth=0.5,
            )
    axes[0].set_ylabel("Konfor ihlali (dk)")
    axes[1].set_ylabel("Dönüş ek gücü (kW)")
    axes[1].yaxis.set_major_formatter(FuncFormatter(virgul))
    axes[0].set_title("Konfor sınırı aşımı")
    axes[1].set_title("Müdahale sonrası ek güç")
    for ax in axes:
        ax.set_xticks(x, labels)
        ax.set_ylim(bottom=0)
        ax.legend(frameon=False)
        clean(ax)
    save(fig, "sekil5-tek-oda")


def sekil6():
    runs = pd.read_csv(ROOT / "docs/kucuk-otel/2b/kosular.csv")
    rates = [5, 10, 15]
    hotel = [runs.loc[runs.rate_pct == rate, "hotel_pct"].mean() for rate in rates]
    klima = [runs.loc[runs.rate_pct == rate, "ac_pct"].mean() for rate in rates]
    fig, ax = plt.subplots(figsize=(6.6, 3.45), constrained_layout=True)
    x = np.arange(len(rates))
    width = 0.34
    bars_h = ax.bar(x - width / 2, hotel, width, label="Toplam otel gücü", color=COLORS["A"], edgecolor="black", linewidth=0.5)
    bars_k = ax.bar(x + width / 2, klima, width, label="Yalnız klima gücü", color=COLORS["D"], edgecolor="black", linewidth=0.5)
    ax.plot(x, rates, "D", color=COLORS["hedef"], label="Konulan hedef", markersize=7)
    for i, rate in enumerate(rates):
        ax.hlines(rate, i - 0.42, i + 0.42, colors=COLORS["hedef"], linestyles="--", linewidth=1.0)
    for bars, color in ((bars_h, "white"), (bars_k, "white")):
        for bar in bars:
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() - 0.35,
                f"{bar.get_height():.2f}".replace(".", ","),
                ha="center",
                va="top",
                fontsize=9,
                color=color,
            )
    ax.set_xticks(x, ["%5", "%10", "%15"])
    ax.set_xlabel("Konulan azaltım hedefi")
    ax.set_ylabel("Gerçekleşen ortalama azaltım (%)")
    ax.set_ylim(0, 19)
    ax.yaxis.set_major_formatter(FuncFormatter(virgul))
    ax.legend(frameon=False, loc="upper left")
    clean(ax)
    save(fig, "sekil6-hedef-gerceklesen")


def sekil7():
    runs = pd.read_csv(ROOT / "docs/dogrulama/kosular.csv")
    test = runs[runs.group == "test"].copy()
    test["d_pct"] = 100 * test.d_reduction_kw / test.a_mean_kw
    test["e_pct"] = 100 * test.e_reduction_kw / test.a_mean_kw
    test["d_day"] = test.d_day_kw - test.a_day_kw
    test["e_day"] = test.e_day_kw - test.a_day_kw
    rooms = [25, 50, 100]
    fig, axes = plt.subplots(1, 3, figsize=(6.7, 3.25), constrained_layout=True)
    x = np.arange(len(rooms))
    width = 0.36
    panels = [
        (axes[0], "d_pct", "e_pct", "Olay azaltımı (%)"),
        (axes[1], "d_rebound_kw", "e_rebound_kw", "Dönüş ek piki (kW)"),
        (axes[2], "d_day", "e_day", "Günlük otel tepesi farkı (kW)"),
    ]
    for ax, dcol, ecol, ylabel in panels:
        dvals = [test.loc[test.rooms == room, dcol].mean() for room in rooms]
        evals = [test.loc[test.rooms == room, ecol].mean() for room in rooms]
        ax.bar(x - width / 2, dvals, width, label="D", color=COLORS["D"], edgecolor="black", linewidth=0.5)
        ax.bar(x + width / 2, evals, width, label="E", color=COLORS["E"], edgecolor="black", linewidth=0.5)
        ax.set_xticks(x, [str(room) for room in rooms])
        ax.set_xlabel("Oda sayısı")
        ax.set_ylabel(ylabel)
        ax.yaxis.set_major_formatter(FuncFormatter(virgul))
        ax.set_ylim(bottom=0)
        clean(ax)
    axes[0].set_ylim(0, 4.8)
    axes[0].legend(frameon=False, loc="upper left")
    save(fig, "sekil7-olcek")


def sekil8():
    runs = pd.read_csv(ROOT / "docs/trafo/ongorucu/kor.csv")
    pik = runs[runs.grid == "pik"]
    arms = ["A", "D", "E", "F0", "F"]
    means = [pik.loc[pik.arm == arm, "day_kwh"].mean() for arm in arms]
    fig, ax = plt.subplots(figsize=(6.6, 3.35), constrained_layout=True)
    bars = ax.bar(arms, means, color=[COLORS[arm] for arm in arms], edgecolor="black", linewidth=0.5)
    for bar, value in zip(bars, means):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 0.15, f"{value:.3f}".replace(".", ","), ha="center", va="bottom", fontsize=10)
    ax.set_ylabel("Günlük anma aşım enerjisi (kWh)")
    ax.set_xlabel("Algoritma")
    ax.set_ylim(0, 11.2)
    ax.yaxis.set_major_formatter(FuncFormatter(virgul))
    clean(ax)
    save(fig, "sekil8-trafo-asim")


def sekil9():
    runs = pd.read_csv(ROOT / "docs/trafo/ongorucu/kor.csv")
    pik = runs[runs.grid == "pik"]
    wide = pik.pivot(index=["profile", "seed", "offset"], columns="arm")
    event = float((wide.event_kwh["F"] - wide.event_kwh["A"]).mean())
    ret = float((wide.return_kwh["F"] - wide.return_kwh["A"]).mean())
    daily = float((wide.day_kwh["F"] - wide.day_kwh["A"]).mean())
    labels = ["Müdahale dönemi\n12.30–14.30", "Geri dönüş dönemi\n14.30–16.30", "Günlük net fark"]
    values = [event, ret, daily]
    colors = [COLORS["F"], COLORS["hedef"], COLORS["A"]]
    fig, ax = plt.subplots(figsize=(6.6, 3.55), constrained_layout=True)
    bars = ax.bar(labels, values, color=colors, edgecolor="black", linewidth=0.5, width=0.62)
    ax.axhline(0, color="black", linewidth=0.7)
    ax.set_ylabel("F − A aşım enerjisi (kWh)")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v:.2f}".replace(".", ",")))
    for bar, value in zip(bars, values):
        label = f"{value:+.3f}".replace(".", ",")
        if value >= 0:
            ax.text(bar.get_x() + bar.get_width() / 2, value + 0.012, label, ha="center", va="bottom", fontsize=11)
        else:
            ax.text(bar.get_x() + bar.get_width() / 2, value - 0.012, label, ha="center", va="top", fontsize=11)
    ax.set_ylim(-0.30, 0.36)
    clean(ax)
    save(fig, "sekil9-mudahale-donus")
    return event, ret, daily


if __name__ == "__main__":
    style()
    sekil5()
    sekil6()
    sekil7()
    sekil8()
    print("sekil9", sekil9())
