"""Jüri paneli için ECharts seçenekleri ve çevrimdışı PNG."""

from io import BytesIO

import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter

from otel.config import WINDOW_MIN as W
from otel.dispatch import FOLLOW, START, STOP
from tek_oda.config import DAY_S, MINUTE

NAVY, TEAL, AMBER, PURPLE = "#17324D", "#00766F", "#B45309", "#67449A"
DAY = DAY_S // MINUTE
POWER_COLUMNS = {
    "mudahalesiz_kw": "Müdahalesiz (Normal)",
    "klasik_kw": "Klasik Yönetim (D)",
    "donus_korumali_kw": "Dönüş Korumalı Yönetim (E)",
    "hedef_tavani_kw": "Hedef Tavanı",
}
POWER_STYLE = {
    "mudahalesiz_kw": {"color": NAVY, "type": "dashed", "width": 2.4},
    "klasik_kw": {"color": AMBER, "type": "dotted", "width": 2.2},
    "donus_korumali_kw": {"color": TEAL, "type": "solid", "width": 2.6},
    "hedef_tavani_kw": {"color": PURPLE, "type": "dashed", "width": 1.8},
}


def clock(m):
    return f"{int(m) // 60:02}:{int(m) % 60:02}"


def span(t, duration=W):
    return f"{clock(t)}–{clock(t + duration)}"


def _zoom():
    return [{"type": "inside"}, {"type": "slider", "height": 18, "bottom": 8}]


def power_frame(a_windows, d_windows, e_windows, event_windows, *, full=True):
    """96 sabit pencerelik güç karşılaştırması. Hedef tavanı yalnız olayda doludur."""
    start = a_windows.start_s.to_numpy() // MINUTE
    frame = pd.DataFrame(
        {
            "saat": [clock(m) for m in start],
            "dakika": start.astype(int),
            "mudahalesiz_kw": a_windows.mean_kw.to_numpy(),
            "klasik_kw": d_windows.mean_kw.to_numpy(),
            "donus_korumali_kw": e_windows.mean_kw.to_numpy(),
            "hedef_tavani_kw": np.nan,
        }
    )
    targets = event_windows.set_index("window_min")["target_kw"]
    frame.loc[frame.dakika.isin(targets.index), "hedef_tavani_kw"] = frame.loc[
        frame.dakika.isin(targets.index), "dakika"
    ].map(targets)
    if full:
        return frame.reset_index(drop=True)
    left, right = START - 30, FOLLOW + 30
    return frame[(frame.dakika >= left) & (frame.dakika < right)].reset_index(drop=True)


def power_spec(frame):
    series = []
    labels = POWER_COLUMNS.copy()
    styles = POWER_STYLE.copy()
    if "f_kw" in frame:
        labels["f_kw"] = "Öngörücü (F)"
        styles["f_kw"] = {"color": "#2266CC", "width": 2.5, "type": "solid"}
    for column, name in labels.items():
        style = styles[column]
        item = {
            "type": "line",
            "name": name,
            "step": "end",
            "showSymbol": False,
            "encode": {"x": "saat", "y": column},
            "lineStyle": {
                "color": style["color"],
                "type": style["type"],
                "width": style["width"],
            },
            "itemStyle": {"color": style["color"]},
        }
        if column == "donus_korumali_kw":
            item["markArea"] = {
                "silent": True,
                "label": {"position": "insideTop", "color": NAVY, "fontSize": 11},
                "data": [
                    [
                        {
                            "name": "Yönetim (12:30–14:30)",
                            "xAxis": clock(START),
                            "itemStyle": {"color": "rgba(0, 118, 111, 0.08)"},
                        },
                        {"xAxis": clock(STOP)},
                    ],
                    [
                        {
                            "name": "Dönüş (14:30–16:30)",
                            "xAxis": clock(STOP),
                            "itemStyle": {"color": "rgba(180, 83, 9, 0.08)"},
                        },
                        {"xAxis": clock(FOLLOW)},
                    ],
                ],
            }
        series.append(item)
    return {
        "legend": {"top": 0},
        "tooltip": {
            "trigger": "axis",
            "axisPointer": {"type": "cross"},
            "valueFormatter": "%.3f kW",
        },
        "grid": {"left": 56, "right": 18, "top": 42, "bottom": 64},
        "dataset": {"source": frame.drop(columns=["dakika"])},
        "xAxis": {"type": "category", "name": "Saat", "boundaryGap": False},
        "yAxis": {"type": "value", "name": "kW", "scale": True},
        "dataZoom": _zoom(),
        "series": series,
    }


def comfort_spec(frame):
    series = [
        {
            "type": "line",
            "name": "Ortalama sıcaklık farkı (E)",
            "showSymbol": False,
            "encode": {"x": "saat", "y": "ortalama_fark_c"},
            "lineStyle": {"color": TEAL, "width": 2.4, "type": "solid"},
            "itemStyle": {"color": TEAL},
        },
        {
            "type": "line",
            "name": "En yüksek sıcaklık farkı (E)",
            "showSymbol": False,
            "encode": {"x": "saat", "y": "en_yuksek_fark_c"},
            "lineStyle": {"color": AMBER, "width": 2.2, "type": "dashed"},
            "itemStyle": {"color": AMBER},
        },
        {
            "type": "line",
            "name": "Konfor üst sınırı (+1,0 °C)",
            "showSymbol": False,
            "encode": {"x": "saat", "y": "konfor_siniri_c"},
            "lineStyle": {"color": PURPLE, "width": 1.6, "type": "dotted"},
            "itemStyle": {"color": PURPLE},
        },
    ]
    if "f_max_c" in frame:
        series.append(dict(type="line", name="En yüksek sıcaklık farkı (F)", showSymbol=False,
                           encode={"x": "saat", "y": "f_max_c"}, itemStyle={"color": "#2266CC"}))
    if "klasik_en_yuksek_fark_c" in frame.columns:
        series.append(
            {
                "type": "line",
                "name": "En yüksek sıcaklık farkı (D)",
                "showSymbol": False,
                "encode": {"x": "saat", "y": "klasik_en_yuksek_fark_c"},
                "lineStyle": {"color": NAVY, "width": 1.8, "type": "dashdot"},
                "itemStyle": {"color": NAVY},
            }
        )
    return {
        "legend": {"top": 0},
        "tooltip": {
            "trigger": "axis",
            "axisPointer": {"type": "cross"},
            "valueFormatter": "%.2f °C",
        },
        "grid": {"left": 52, "right": 18, "top": 42, "bottom": 64},
        "dataset": {"source": frame.drop(columns=["dakika"])},
        "xAxis": {"type": "category", "name": "Saat", "boundaryGap": False},
        "yAxis": {"type": "value", "name": "Fark (°C)"},
        "dataZoom": _zoom(),
        "series": series,
    }


def room_frame(frames, field):
    minutes = (frames["normal"].time_s.to_numpy() // MINUTE).astype(int)
    data = {"saat": [clock(m) for m in minutes], "dakika": minutes}
    labels = {
        "normal": "Normal",
        "I": "15 dk müdahale",
        "tf": "60 dk stres",
        "guard": "Korumalı",
    }
    for key, label in labels.items():
        data[label] = frames[key][field].to_numpy()
    if field == "temp_c":
        data["Dış hava"] = frames["normal"].outdoor_c.to_numpy()
    return pd.DataFrame(data)


def room_spec(frame, ylabel, columns, value_format="%.2f"):
    palette = [NAVY, TEAL, AMBER, PURPLE, "#5B6B7A"]
    dashes = ["solid", "dashed", "dotted", "dashdot", "solid"]
    series = []
    for idx, column in enumerate(columns):
        series.append(
            {
                "type": "line",
                "name": column,
                "showSymbol": False,
                "encode": {"x": "saat", "y": column},
                "lineStyle": {
                    "color": palette[idx % len(palette)],
                    "type": dashes[idx % len(dashes)],
                    "width": 2.2,
                },
                "itemStyle": {"color": palette[idx % len(palette)]},
            }
        )
    return {
        "legend": {"top": 0},
        "tooltip": {
            "trigger": "axis",
            "axisPointer": {"type": "cross"},
            "valueFormatter": f"{value_format} {ylabel}",
        },
        "grid": {"left": 52, "right": 18, "top": 42, "bottom": 64},
        "dataset": {"source": frame.drop(columns=["dakika"])},
        "xAxis": {"type": "category", "name": "Saat", "boundaryGap": False},
        "yAxis": {"type": "value", "name": ylabel, "scale": ylabel == "°C"},
        "dataZoom": _zoom(),
        "series": series,
    }


def png_from_frame(frame, columns, title, ylabel, *, x="saat"):
    """Kaleido/Chrome olmadan Matplotlib PNG üretir."""
    image = Figure(figsize=(12, 4.2), layout="constrained")
    axis = image.subplots(1, 1)
    styles = ["-", "--", ":", "-."]
    colors = [NAVY, TEAL, AMBER, PURPLE, "#2266CC"]
    if "Anma" in columns:
        colors = [NAVY, AMBER, TEAL, "#2266CC", "#BA2334", "#64748B"]
        styles = ["--", ":", "-", "-", "--", "--"]
    x_vals = np.arange(len(frame))
    for idx, column in enumerate(columns):
        y = frame[column].to_numpy(dtype=float)
        axis.plot(
            x_vals,
            y,
            label=column,
            color=colors[idx % len(colors)],
            ls=styles[idx % len(styles)],
            lw=1.9,
            drawstyle="steps-post" if "Anma" in columns else "default",
        )
    axis.set_title(title, color=NAVY, fontsize=13, fontweight="bold")
    axis.set_ylabel(ylabel)
    axis.set_xlabel("Saat")
    ticks = list(range(0, len(frame), max(1, len(frame) // 8)))
    if ticks[-1] != len(frame) - 1:
        ticks.append(len(frame) - 1)
    axis.set_xticks(ticks, [str(frame.iloc[i][x]) for i in ticks])
    axis.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
    axis.grid(alpha=0.22)
    axis.legend(ncols=min(4, len(columns)), frameon=False)
    buffer = BytesIO()
    image.savefig(buffer, format="png", dpi=150, facecolor="white")
    return buffer.getvalue()


def grid_spec(frame):
    """Aynı dakikada dört kolu ve iki aktif güç eşiğini göster."""
    series = []
    for code, color, line in zip("ADEF", (NAVY, AMBER, TEAL, "#2266CC"),
                                 ("dashed", "dotted", "solid", "solid"), strict=True):
        series.append(dict(type="line", name=code, showSymbol=False, step="end",
                           encode={"x": "saat", "y": code},
                           itemStyle={"color": color}, lineStyle={"type": line, "width": 2}))
    series[0]["markArea"] = {
        "silent": True,
        "data": [
            [dict(name=name, xAxis=clock(left), itemStyle={"color": shade}),
             dict(xAxis=clock(right))]
            for name, left, right, shade in (
                ("Yönetim", START, STOP, "rgba(0,118,111,0.07)"),
                ("Dönüş", STOP, FOLLOW, "rgba(180,83,9,0.07)"),
            )
        ],
    }
    if frame[list("ADEF")].max().max() > frame["Anma"].iloc[0]:
        series[0]["markArea"]["data"].append([
            {"yAxis": float(frame["Anma"].iloc[0]), "itemStyle": {"color": "rgba(186,35,52,0.09)"}},
            {"yAxis": float(frame[list("ADEF")].max().max())},
        ])
    for name, color in (("Anma", "#BA2334"), ("Plan", "#64748B")):
        series.append(dict(type="line", name=name, showSymbol=False,
                           encode={"x": "saat", "y": name}, itemStyle={"color": color},
                           lineStyle={"type": "dashed", "width": 1.6}))
    return dict(animation=False, legend={"top": 0}, tooltip={"trigger": "axis", "valueFormatter": "%.3f kW"},
                grid={"left": 60, "right": 20, "top": 52, "bottom": 65},
                dataset={"source": frame}, xAxis={"type": "category", "boundaryGap": False},
                yAxis={"type": "value", "scale": True, "name": "kW"},
                dataZoom=_zoom(), series=series)
