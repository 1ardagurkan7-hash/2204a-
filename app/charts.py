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
from tek_oda.config import DAY_S, MINUTE, START_S

NAVY, TEAL, AMBER, PURPLE = "#17324D", "#00766F", "#B45309", "#67449A"
STYLES = [(NAVY, "dash"), (TEAL, "solid"), (AMBER, "dot"), (PURPLE, "dashdot")]
DAY = DAY_S // MINUTE
OPTIONS = {
    "scrollZoom": False,
    "displaylogo": False,
    "displayModeBar": False,
    "doubleClick": "reset",
}


def clock(m):
    return f"{int(m) // 60:02}:{int(m) % 60:02}"


def span(t, duration=W):
    return f"{clock(t)}–{clock(t + duration)}"


def _tick_step(width_min):
    if width_min > 600:
        return 180
    if width_min > 240:
        return 60
    if width_min > 90:
        return 30
    return 15


def finish(fig, interval=(0, DAY), height=360):
    left, right = int(interval[0]), int(interval[1])
    step = _tick_step(right - left)
    first_tick = ((left + step - 1) // step) * step
    ticks = list(range(first_tick, right + 1, step))
    if not ticks or ticks[0] != left:
        ticks = [left, *ticks]
    if ticks[-1] != right and right - ticks[-1] >= step // 2:
        ticks.append(right)
    fig.update_layout(
        template="plotly_white",
        height=height,
        dragmode=False,
        separators=",.",
        font={"color": NAVY, "size": 13},
        margin={"l": 58, "r": 14, "b": 10, "t": 44},
        legend={
            "orientation": "h",
            "x": 0,
            "xanchor": "left",
            "y": 1.03,
            "yanchor": "bottom",
            "bgcolor": "rgba(255,255,255,0.85)",
        },
        showlegend=True,
        hovermode="closest",
        paper_bgcolor="white",
        plot_bgcolor="white",
    )
    fig.update_xaxes(
        range=[left, right],
        tickvals=ticks,
        ticktext=[clock(t) for t in ticks],
        showgrid=False,
        title_text="Saat",
        automargin=True,
    )
    fig.update_yaxes(gridcolor="#DFE6EA", automargin=True)
    return fig


def line(fig, name, y, style=0, step=0, start=0, unit="", **position):
    x = np.arange(len(y)) * (step or 1) + start
    labels = [span(t, step) if step else clock(t) for t in x]
    if step:
        x = np.append(x, x[-1] + step)
        y = np.append(y, np.asarray(y)[-1])
        labels.append(labels[-1])
    color, dash = STYLES[style]
    suffix = f" {unit}" if unit else ""
    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            name=name,
            mode="lines",
            customdata=labels,
            hovertemplate=f"%{{customdata}} · %{{y:.3f}}{suffix}<extra>%{{fullData.name}}</extra>",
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


def comparison(a, d, win, full, *, e=None, interval=None, selected_window=None):
    fig = go.Figure()
    line(fig, "A · Normal", a.mean_kw, 0, W, unit="kW")
    fig.data[-1].line.width = 3.6
    line(fig, "D · Mevcut", d.mean_kw, 2, W, unit="kW")
    fig.data[-1].line.dash = "dashdot"
    if e is not None:
        line(fig, "E · Yeni", e.mean_kw, 1, W, unit="kW")
    line(fig, "Hedef tavanı", win.target_kw, 3, W, START, unit="kW")
    fig.data[-1].line.dash = "dot"
    for left, right, color, name in [
        (START, STOP, TEAL, "Yönetim"),
        (STOP, FOLLOW, AMBER, "Dönüş"),
    ]:
        fig.add_vrect(
            x0=left,
            x1=right,
            fillcolor=color,
            opacity=0.08,
            line_width=0,
            layer="below",
        )
        fig.add_vline(x=left, line_color=color, line_width=1.2, line_dash="dot")
        if not full:
            fig.add_annotation(
                x=(left + right) / 2,
                y=0.02,
                yref="paper",
                text=f"{name} ({span(left, right - left)})",
                font={"size": 11, "color": NAVY},
                showarrow=False,
                bgcolor="rgba(255,255,255,0.92)",
                bordercolor=color,
                borderwidth=1,
                borderpad=3,
            )
    if selected_window is not None:
        sel = int(selected_window)
        fig.add_vrect(
            x0=sel,
            x1=sel + W,
            fillcolor=NAVY,
            opacity=0.14,
            line={"color": NAVY, "width": 1.6},
            layer="below",
        )
        fig.add_annotation(
            x=sel + W / 2,
            y=0.98,
            yref="paper",
            yanchor="top",
            text=f"Seçili · {span(sel)}",
            font={"size": 11, "color": "white"},
            showarrow=False,
            bgcolor=NAVY,
            borderpad=3,
        )
    fig.update_yaxes(title="15 dk ortalama güç (kW)")
    view = interval if interval is not None else ((0, DAY) if full else (START - 30, FOLLOW + 30))
    # Tam günün gece yükü, olay yakınlaştırmasında küçük farkları gizlemesin.
    if not full:
        visible = [v for tr in fig.data for x, v in zip(tr.x, tr.y, strict=True)
                   if x < view[1] and x + W > view[0]]
        if visible:
            pad = max(.01, (max(visible)-min(visible)) * .2)
            fig.update_yaxes(range=[max(0, min(visible)-pad), max(visible)+pad])
    return finish(fig, view, 370).update_layout(margin_t=52)


def heatmap(data, empty, *, interval=(0, DAY)):
    clocks = np.array([clock(m) for m in range(DAY)])
    custom = np.broadcast_to(clocks[None, :], data.shape)
    fig = go.Figure(
        go.Heatmap(
            z=data.to_numpy(),
            y=data.index,
            x=np.arange(DAY),
            customdata=custom,
            zmin=21.5,
            zmax=26.0,
            colorscale=["#EDF7FA", "#43A79E", NAVY],
            hoverongaps=False,
            colorbar={"title": "°C", "thickness": 14, "len": 0.92},
            hovertemplate="Oda %{y} · %{customdata} · %{z:.2f} °C<extra></extra>",
        )
    )
    for rid in empty:
        fig.add_hrect(y0=rid - 0.45, y1=rid + 0.45, line_width=0, fillcolor="#FCEAD9")
        fig.add_annotation(
            x=0.015,
            xref="paper",
            xanchor="left",
            y=rid,
            text="◆ Boş",
            font={"color": AMBER, "size": 11},
            showarrow=False,
        )
    fig.update_yaxes(title="Oda", dtick=1, autorange="reversed")
    return finish(fig, interval, height=max(620, 19 * len(data) + 90)).update_layout(
        hovermode="closest", margin={"l": 44, "r": 14, "b": 12, "t": 18}
    )


def room_plot(frames, rows, interval, outdoor):
    fields = [("temp_c", "Oda sıcaklığı (°C)", "°C", 0), ("power_kw", "Elektrik gücü (kW)", "kW", 1)]
    if outdoor:
        fields.append(("outdoor_c", "Dış hava (°C)", "°C", 0))
    fig = make_subplots(
        rows=len(fields),
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.06,
    )
    for i, (field, title, unit, step) in enumerate(fields, 1):
        for j, (key, name) in enumerate(CASES.items()):
            if i == 3 and j:
                break
            line(
                fig,
                name if i < 3 else "Dış hava",
                frames[key][field],
                j,
                step=step,
                unit=unit,
                row=i,
                col=1,
            )
            fig.data[-1].update(
                legendgroup=name if i < 3 else "hava", showlegend=i != 2
            )
        fig.update_yaxes(title=title, row=i, col=1)

    start_min = START_S // MINUTE
    fig.add_vline(x=start_min, line_color=NAVY, line_dash="dash", line_width=1.4)
    fig.add_annotation(
        x=start_min,
        y=1.0,
        yref="paper",
        yanchor="top",
        xanchor="right",
        xshift=-4,
        text=f"Başlangıç {clock(start_min)}",
        font={"size": 10.5, "color": NAVY},
        showarrow=False,
        bgcolor="rgba(255,255,255,0.88)",
    )
    end_labels = {}
    for key in ("I", "guard", "tf"):
        rel = rows[key].get("release")
        if rel is not None and rel > start_min:
            end_labels.setdefault(rel, []).append(CASES[key])
    for idx, (minute, names) in enumerate(sorted(end_labels.items())):
        fig.add_vline(x=minute, line_color=AMBER, line_dash="dot", line_width=1.3)
        fig.add_annotation(
            x=minute,
            y=0.98 - (idx % 2) * 0.08,
            yref="paper",
            yanchor="top",
            xanchor="left",
            xshift=4,
            text=f"{' / '.join(names)} bitiş · {clock(minute)}",
            font={"size": 10, "color": AMBER},
            showarrow=False,
            bgcolor="rgba(255,255,255,0.88)",
        )
    finish(fig, interval, 260 * len(fields))
    for i in range(1, len(fields)):
        fig.update_xaxes(title=None, row=i, col=1)
    return fig


def png(fig, title=None):
    """Plotly ile aynı dizileri, zaman aralığını ve dikey işaretleri çevrimdışı çiz."""
    count = max(1, len({tr.yaxis or "y" for tr in fig.data}))
    image = Figure(figsize=(12, count * 3.4), layout="constrained")
    axes = np.atleast_1d(image.subplots(count, 1, sharex=True))
    if title:
        image.suptitle(title, fontsize=13, fontweight="bold", color=NAVY)
    for tr in fig.data:
        axis_id = tr.yaxis or "y"
        idx = int(axis_id[1:] or 1) - 1
        ax = axes[idx]
        ls = {"dash": "--", "solid": "-", "dot": ":", "dashdot": "-."}.get(tr.line.dash, "-")
        if tr.line.shape == "hv":
            ax.step(tr.x, tr.y, where="post", label=tr.name, color=tr.line.color, ls=ls, lw=1.9)
        else:
            ax.plot(tr.x, tr.y, label=tr.name, color=tr.line.color, ls=ls, lw=1.9)
    x_range = fig.layout.xaxis.range
    for i, ax in enumerate(axes):
        y_key = "yaxis" + (str(i + 1) if i else "")
        ax.set_ylabel(fig.layout[y_key].title.text or "")
        if x_range:
            ax.set_xlim(x_range)
        ax.yaxis.set_major_formatter(
            FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))
        )
        ax.grid(alpha=0.22)
        for s in fig.layout.shapes:
            if s.type == "rect" and s.x0 is not None and s.x1 is not None:
                ax.axvspan(s.x0, s.x1, color=s.fillcolor or TEAL, alpha=float(s.opacity or 0.08))
            elif s.type == "line" and s.x0 is not None and s.x0 == s.x1:
                ls = {"dash": "--", "dot": ":"}.get(getattr(s.line, "dash", "dot"), ":")
                col = getattr(s.line, "color", AMBER) or AMBER
                ax.axvline(s.x0, ls=ls, color=col, lw=1.1)
    if fig.layout.yaxis.range is not None:
        axes[0].set_ylim(fig.layout.yaxis.range)
    axes[0].legend(ncols=min(4, max(1, len(axes[0].get_legend_handles_labels()[0]))), frameon=False)
    if count >= 3 and axes[2].get_legend_handles_labels()[0]:
        axes[2].legend(frameon=False, loc="upper left")
    if fig.layout.xaxis.tickvals is not None:
        axes[-1].set_xticks(fig.layout.xaxis.tickvals, fig.layout.xaxis.ticktext)
    axes[-1].set_xlabel("Saat")
    buffer = BytesIO()
    image.savefig(buffer, format="png", dpi=150, facecolor="white")
    return buffer.getvalue()
