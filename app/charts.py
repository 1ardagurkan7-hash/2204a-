"""Dakika ekseninde eşzamanlı ve sabit aralıklı ölçümler."""

from io import BytesIO

import numpy as np
import plotly.graph_objects as go
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter
from plotly.subplots import make_subplots
from scenarios import CASES

from otel.config import WINDOW_MIN as W
from otel.dispatch import FOLLOW, START, STOP
from tek_oda.config import DAY_S, MINUTE

NAVY, TEAL, AMBER = "#17324D", "#00766F", "#B45309"
STYLES = [(NAVY, "dash"), (TEAL, "solid"), (AMBER, "dot"), ("#67449A", "dashdot")]
DAY = DAY_S // MINUTE
OPTIONS = {
    "scrollZoom": False,
    "displaylogo": False,
    "displayModeBar": True,
    "doubleClick": "reset",
    "modeBarButtonsToRemove": ["select2d", "lasso2d", "autoScale2d", "pan2d"],
}


def clock(m):
    return f"{int(m) // 60:02}:{int(m) % 60:02}"


def span(t, duration=W):
    return f"{clock(t)}–{clock(t + duration)}"


def finish(fig, interval=(0, DAY), height=340):
    left, right = interval
    ticks = list(range(left, right + 1, 180 if right - left > 480 else 30))
    fig.update_layout(
        template="plotly_white",
        height=height,
        dragmode=False,
        separators=",.",
        font={"color": NAVY, "size": 13},
        margin={"l": 8, "r": 12, "b": 8, "t": 44},
        legend={"orientation": "h", "y": 1.02, "yanchor": "bottom"},
        showlegend=True,
        hovermode="closest",
    )
    fig.update_xaxes(
        range=interval,
        tickvals=ticks,
        ticktext=[clock(t) for t in ticks],
        showgrid=False,
        title_text="Saat",
    )
    fig.update_yaxes(gridcolor="#DFE6EA")
    return fig


def line(fig, name, y, style=0, step=0, start=0, **position):
    x = np.arange(len(y)) * (step or 1) + start
    labels = [span(t, step) if step else clock(t) for t in x]
    if step:
        x = np.append(x, x[-1] + step)
        y = np.append(y, np.asarray(y)[-1])
        labels.append(labels[-1])
    color, dash = STYLES[style]
    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            name=name,
            mode="lines",
            customdata=labels,
            hovertemplate="%{customdata} · %{y:.3f}<extra>%{fullData.name}</extra>",
            line={
                "shape": "hv" if step else "linear",
                "color": color,
                "dash": dash,
                "width": 2.4,
                "simplify": False,
            },
        ),
        **position,
    )


def comparison(a, d, win, full):
    fig = go.Figure()
    line(fig, "A · Normal", a.mean_kw, step=W)
    line(fig, "D · Yönetilen", d.mean_kw, 1, W)
    line(fig, "Hedef tavanı", win.target_kw, 2, W, START)
    for left, right, color, name in [
        (START, STOP, TEAL, "Yönetim"),
        (STOP, FOLLOW, AMBER, "Dönüş"),
    ]:
        fig.add_vrect(
            x0=left,
            x1=right,
            fillcolor=color,
            opacity=0.09,
            line_width=0,
            layer="below",
        )
        fig.add_vline(x=left, line_color=color, line_width=1, line_dash="dot")
        if not full:
            fig.add_annotation(
                x=(left + right) / 2,
                y=0.02,
                yref="paper",
                text=name,
                showarrow=False,
                bgcolor="white",
            )
    fig.update_yaxes(title="15 dk ortalama güç (kW)")
    return finish(fig, (0, DAY) if full else (START - 30, FOLLOW + 30), 380)


def heatmap(data, empty):
    fig = go.Figure(
        go.Heatmap(
            z=data.to_numpy(),
            y=data.index,
            x=np.arange(DAY),
            zmin=21.5,
            zmax=26,
            colorscale=["#EDF7FA", "#43A79E", NAVY],
            hoverongaps=False,
            colorbar={"title": "°C", "thickness": 12},
            hovertemplate="Oda %{y} · %{z:.2f} °C<extra></extra>",
        )
    )
    for rid in empty:
        fig.add_hrect(y0=rid - 0.45, y1=rid + 0.45, line_width=0, fillcolor="#FCEAD9")
        fig.add_annotation(
            x=0.04,
            xref="paper",
            y=rid,
            text="◆ Boş",
            font={"color": AMBER},
            showarrow=False,
        )
    fig.update_yaxes(title="Oda", dtick=1, autorange="reversed")
    return finish(fig, height=640).update_layout(hovermode="closest")


def room_plot(frames, rows, interval, outdoor):
    fields = [("temp_c", "Oda (°C)"), ("power_kw", "Güç (kW)")]
    if outdoor:
        fields.append(("outdoor_c", "Dış hava (°C)"))
    fig = make_subplots(rows=len(fields), cols=1, shared_xaxes=True)
    for i, (field, title) in enumerate(fields, 1):
        for j, (key, name) in enumerate(CASES.items()):
            if i == 3 and j:
                break
            line(
                fig, name if i < 3 else "Dış hava", frames[key][field], j, row=i, col=1
            )
            fig.data[-1].update(
                legendgroup=name if i < 3 else "hava", showlegend=i != 2
            )
        fig.update_yaxes(title=title, row=i, col=1)
    for minute in {row["release"] for row in rows.values()}:
        fig.add_vline(x=minute, line_color=AMBER, line_dash="dot", line_width=1)
    finish(fig, interval, 270 * len(fields))
    for i in range(1, len(fields)):
        fig.update_xaxes(title=None, row=i, col=1)
    return fig


def png(fig):
    """Plotly ile aynı dizileri ve zaman aralığını çevrimdışı çiz."""
    count = len({tr.yaxis for tr in fig.data})
    image = Figure(figsize=(12, count * 3.5), layout="constrained")
    axes = image.subplots(count, 1, sharex=True)
    for tr in fig.data:
        ax = axes[int(tr.yaxis[1:] or 1) - 1]
        ax.plot(
            tr.x,
            tr.y,
            label=tr.name,
            color=tr.line.color,
            ls={"dash": "--", "solid": "-", "dot": ":", "dashdot": "-."}[tr.line.dash],
        )
    for i, ax in enumerate(axes):
        ax.set_ylabel(fig.layout["yaxis" + (str(i + 1) if i else "")].title.text)
        ax.set_xlim(fig.layout.xaxis.range)
        ax.yaxis.set_major_formatter(
            FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))
        )
        ax.grid(alpha=0.2)
        for x in {s.x0 for s in fig.layout.shapes}:
            ax.axvline(x, ls=":", color=AMBER)
    axes[0].legend(ncols=4)
    axes[-1].set_xticks(fig.layout.xaxis.tickvals, fig.layout.xaxis.ticktext)
    axes[-1].set_xlabel("Saat")
    buffer = BytesIO()
    image.savefig(buffer, format="png", dpi=150)
    return buffer.getvalue()
