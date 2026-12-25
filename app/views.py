"""Yalnız seçilen bölümün görünümü ve son başarılı koşusu."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from charts import (
    DAY,
    OPTIONS,
    clock,
    comparison,
    finish,
    heatmap,
    line,
    png,
    room_plot,
    span,
)
from scenarios import (
    CASES,
    CONTROL,
    DEFAULTS,
    HOTEL,
    PHYSICS_FIELDS,
    ROOM,
    calculate,
    change_label,
    csv_bytes,
    filter_journal,
    parse_number,
    temperatures,
    validate_physics,
    zoom_interval,
)

from otel.config import DEVELOPMENT_SEEDS
from otel.config import WINDOW_MIN as W
from otel.dispatch import FOLLOW, RATES, START, STOP
from tek_oda.config import DURATIONS, MINUTE, PROFILES, RETURN_S, START_S

FIELDS = PHYSICS_FIELDS
RANGE_LABELS = {ROOM: "Müdahale çevresi", CONTROL: "Olay ve dönüş"}
TAGS = {ROOM: "tek-oda", HOTEL: "2a", CONTROL: "2b"}
cached = st.cache_data(max_entries=8, show_spinner=False)(calculate)


def num(value, places=2):
    if pd.isna(value):
        return "Hesaplanamadı"
    return f"{value:.{places}f}".replace(".", ",")


def pct(value):
    return "Hesaplanamadı" if pd.isna(value) else "%" + num(value, 1)


def signed_pct(value):
    if pd.isna(value):
        return "Hesaplanamadı"
    if value < 0:
        return "−%" + num(abs(value), 1)
    return "%" + num(value, 1)


def profile_name(pair):
    return f"{pair[0]}–{pair[1]} °C"


def describe(params):
    parts = [profile_name(params["profile"])]
    if "seed" in params:
        parts.append(f"Tohum {params['seed']}")
    if "rate" in params:
        parts.extend(
            [
                f"Hedef %{round(params['rate'] * 100)}",
                "Sapma ±1 °C" if params["bias"] else "Sapma kapalı",
            ]
        )
    for key, (label, _) in FIELDS.items():
        if key in params:
            parts.append(f"{label} {str(params[key]).replace('.', ',')}")
    return " · ".join(parts)


def reset(section):
    state = st.session_state
    defaults = DEFAULTS[section]
    prefix = TAGS[section] + "_"
    for field, value in defaults.items():
        wkey = prefix + field
        if section == ROOM and field in FIELDS:
            state[wkey] = str(value).replace(".", ",")
        else:
            state[wkey] = value
    state.pop("result_" + section, None)
    state["zoom_" + TAGS[section]] = 0
    if section in RANGE_LABELS:
        state[RANGE_LABELS[section]] = RANGE_LABELS[section]
    if section == CONTROL:
        state["2b_window"] = 0
        clear_journal_filters()
    elif section == ROOM:
        state["room_case"] = "I"
        state["room_outdoor"] = False
        state["room_minute"] = START_S // MINUTE - 30
    else:
        state["2a_room"] = 1
        state["2a_minute"] = 0


def clear_journal_filters():
    for key in (
        "journal_room_id",
        "journal_time_min",
        "journal_decision",
        "journal_reason",
    ):
        st.session_state[key] = None


def _set_zoom(key, level):
    st.session_state[key] = level


def _zoom_bar(tag, base_interval, *, focus=None):
    """Yakınlaştırma düzeyi, düğmeler çizilmeden önce güncellenir."""
    zkey = f"zoom_{tag}"
    bkey = f"zoom_base_{tag}"
    if st.session_state.get(bkey) != base_interval:
        st.session_state[bkey] = base_interval
        st.session_state[zkey] = 0
    level = st.session_state[zkey]
    with st.container(horizontal=True, vertical_alignment="center", gap="xsmall"):
        for suffix, label, new_level, disabled in [
            ("in", "Yakınlaştır", level + 1, level == 2),
            ("out", "Uzaklaştır", level - 1, level == 0),
            ("reset", "Görünümü sıfırla", 0, level == 0),
        ]:
            st.button(
                label,
                key=f"{zkey}_{suffix}",
                on_click=_set_zoom,
                args=(zkey, new_level),
                disabled=disabled,
            )
    return zoom_interval(base_interval, level, focus=focus), level


def controls(section):
    defaults = DEFAULTS[section]
    prefix = TAGS[section] + "_"
    params = {}

    def select(field, title, options, formatter=str):
        wkey = prefix + field
        if wkey not in st.session_state:
            st.session_state[wkey] = defaults[field]
        params[field] = st.selectbox(
            title,
            options,
            format_func=formatter,
            key=wkey,
            persist_state="session",
        )

    def number(field):
        title, help_text = FIELDS[field]
        wkey = prefix + field
        if wkey not in st.session_state:
            st.session_state[wkey] = str(defaults[field]).replace(".", ",")
        raw = st.text_input(
            title,
            help=help_text,
            key=wkey,
            persist_state="session",
        )
        params[field] = parse_number(raw)

    with st.container(key="scenario", gap="xxsmall"):
        with st.grid(
            4 if section == CONTROL else 3 if section == ROOM else 2,
            key="inputs",
            gap="small",
        ):
            select("profile", "Hava profili", PROFILES, profile_name)
            if section == ROOM:
                number("setpoint")
                number("delta")
            else:
                select("seed", "Tohum", DEVELOPMENT_SEEDS)
                if section == CONTROL:
                    select("rate", "Hedef", RATES, lambda r: f"%{round(100 * r)}")
                    select(
                        "bias",
                        "Tahmin sapması",
                        [False, True],
                        lambda b: "±1 °C" if b else "Kapalı",
                    )
        if section == ROOM:
            with st.expander("Gelişmiş fizik ayarları"), st.grid(2, gap="small"):
                for field in list(FIELDS)[2:]:
                    number(field)
        with st.container(horizontal=True, vertical_alignment="center", gap="small"):
            run_clicked = st.button("Simülasyonu çalıştır", type="primary")
            st.button("Varsayılanlara dön", on_click=reset, args=(section,))
        status_slot = st.empty()

    key = "result_" + section
    field_errors = validate_physics(params)
    invalid = bool(field_errors)
    for _, message in field_errors:
        st.error(message)

    if not invalid and (run_clicked or key not in st.session_state):
        try:
            with st.spinner("Simülasyon hesaplanıyor…"):
                result = cached(section, **params)
            st.session_state[key] = params, result
            if run_clicked and section == CONTROL:
                clear_journal_filters()
        except (ValueError, ArithmeticError, RuntimeError):
            st.error("Koşu tamamlanamadı. Ayarları kontrol edip yeniden çalıştırın.")
    if key not in st.session_state:
        st.stop()

    saved, result = st.session_state[key]
    status_slot.caption("Gösterilen koşu · " + describe(saved))
    if invalid or params != saved:
        st.warning("Yeni ayarlar henüz çalıştırılmadı. Son başarılı koşu gösteriliyor.")

    name = prefix + "-".join(map(str, saved["profile"]))
    if section == ROOM:
        name += f"_hedef-{saved['setpoint']}_delta-{saved['delta']}"
    else:
        name += f"_tohum-{saved['seed']}"
    if section == CONTROL:
        name += f"_hedef-{round(100 * saved['rate'])}_sapma-{int(saved['bias'])}"
    return result, name, saved


def metrics(items, columns=4, *, highlight_key=None):
    with st.container(key="readout"), st.grid(columns, key="kpis", gap="small") as grid:
        for idx, (label, value, detail) in enumerate(items):
            with grid.cell():
                if highlight_key and idx == 0:
                    with st.container(key=highlight_key):
                        st.metric(label, value)
                        st.caption(detail)
                else:
                    st.metric(label, value)
                    st.caption(detail)


def chart(fig, alt):
    st.plotly_chart(fig, theme=None, config=OPTIONS, alt=alt)


def download(label, frame, name, scenario):
    st.download_button(
        label,
        lambda: csv_bytes(frame, scenario),
        name + ".csv",
        "text/csv",
        on_click="ignore",
    )


def view_range(title, zoom):
    with st.container(
        horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"
    ):
        st.subheader(title, anchor=False)
        selected = st.segmented_control(
            "Zaman aralığı",
            [zoom, "Tüm gün"],
            default=zoom,
            required=True,
            key=zoom,
            persist_state="session",
            label_visibility="collapsed",
        )
    return selected == "Tüm gün"


def dashboard(result, name, scenario):
    a, d, stats, win, burden, log = result
    change = stats["reduction_kw"]
    peak = stats["peak_min"]
    overall_pct = stats.get("overall_hotel_pct")
    window_avg_pct = stats.get("hotel_pct")
    if stats["d_violation_c_min"] > 0 or stats["a_violation_c_min"] > 0:
        st.error("Ölçüm gününde konfor üst sınırı aşıldı.")

    metrics(
        [
            (
                "Ortalama " + change_label(change).lower(),
                num(abs(change), 3) + " kW",
                f"Olay geneli {signed_pct(overall_pct)} · {span(START, STOP - START)}",
            ),
            (
                "Hedefe uyan pencereler",
                f"{stats['hits']} / {len(win)}",
                f"{pct(100 * stats['hits'] / len(win))} · tavanla eşitlik dahil",
            ),
            (
                "Dönüşte ek pik",
                num(stats["rebound_kw"], 3) + " kW",
                f"Artış yok · {span(STOP, FOLLOW - STOP)}"
                if peak is None
                else f"{clock(peak)} · dakikalık D − A",
            ),
            (
                "Konfor ihlali",
                num(stats["d_violation_c_min"]) + " °C·dk",
                f"00:00–24:00 · A normal {num(stats['a_violation_c_min'])} °C·dk",
            ),
        ],
        highlight_key="kpi_primary_increase" if change < 0 else "kpi_primary",
    )

    with st.container(key="graph", gap="xsmall"):
        full = view_range("Normal ve yönetilen otel gücü", RANGE_LABELS[CONTROL])
        base_interval = (0, DAY) if full else (START - 30, FOLLOW + 30)

        with st.container(
            horizontal=True,
            horizontal_alignment="distribute",
            vertical_alignment="bottom",
            gap="small",
        ):
            sel_idx = st.selectbox(
                "İncelenecek 15 dk pencere",
                list(win.index),
                format_func=lambda idx: span(win.loc[idx, "window_min"]),
                key="2b_window",
                persist_state="session",
            )
            row = win.loc[sel_idx]
            selected_win_min = int(row["window_min"])
            active_interval, zoom_level = _zoom_bar(
                TAGS[CONTROL], base_interval, focus=selected_win_min + W / 2
            )
        fig = comparison(
            a,
            d,
            win,
            full,
            interval=active_interval,
            selected_window=selected_win_min,
        )
        chart(
            fig,
            f"Normal A, yönetilen D ve hedef tavanı; seçili pencere {span(selected_win_min)}",
        )
        zoom_note = (
            f" · Yakınlaştırma {clock(active_interval[0])}–{clock(active_interval[1])}"
            if zoom_level
            else ""
        )
        st.caption(
            f"Yönetim {span(START, STOP - START)} · Dönüş {span(STOP, FOLLOW - STOP)} · "
            "Yakınlaştırma seçili pencereyi görünür tutar." + zoom_note
        )

        excess = max(0.0, float(row.d_kw - row.target_kw))
        with st.container(key="window_detail", gap="xsmall"):
            st.caption(
                f"**{span(selected_win_min)}** · "
                + (
                    "Bu pencerede yönetilen güç hedefi karşıladı."
                    if row.hit
                    else f"Bu pencerede yönetilen güç tavanı {num(excess, 3)} kW aştı."
                )
            )
            with st.grid(5, key="win_cells", gap="small") as wgrid:
                for w_label, w_val in [
                    ("Normal (A)", f"{num(row.a_kw, 3)} kW"),
                    ("Yönetilen (D)", f"{num(row.d_kw, 3)} kW"),
                    ("Hedef tavanı", f"{num(row.target_kw, 3)} kW"),
                    ("Fark (A − D)", f"{num(row.reduction_kw, 3)} kW"),
                    ("Aşım", f"{num(excess, 3)} kW ({num(row.excess_kwh, 3)} kWh)"),
                ]:
                    with wgrid.cell():
                        st.caption(w_label)
                        st.markdown(f"**{w_val}**")

    records = []
    for label, frame in [("A · Normal", a), ("D · Yönetilen", d)]:
        peak_row = frame.loc[frame.mean_kw.idxmax()]
        code = "a" if label.startswith("A") else "d"
        records.append(
            {
                "Koşu": label,
                "Günlük 15 dk tepe (kW)": num(peak_row.mean_kw, 3),
                "Tepe saati": span(peak_row.start_s // MINUTE),
                "Dönüş 15 dk tepe (kW)": num(stats[code + "_return_kw"], 3),
                "Dakikalık ek pik (kW)": (
                    "—" if code == "a" else num(stats["rebound_kw"], 3)
                ),
                "Günlük enerji (kWh)": num(stats[code + "_kwh"], 3),
            }
        )
    st.dataframe(
        records, hide_index=True, alt="A ve D koşularının günlük, dönüş ve enerji özeti"
    )

    with st.expander("Konfor ve adalet"):
        st.write(
            "Günlük mutlak sıcaklık sapması (00:00–24:00) · A "
            + num(stats["a_deviation_c_min"])
            + " °C·dk · D "
            + num(stats["d_deviation_c_min"])
            + " °C·dk"
        )
        st.write(
            "Gerçek ihlal, tercihin 1 °C üzerindeki sınırı aşan sıcaklığın süreyle toplamıdır. "
            "0,3 °C planlama payı yalnızca aday seçiminde kullanılır, ihlal hesabına katılmaz."
        )
        st.write(
            f"**P90−P10** {num(stats['p90_p10_c'], 4)} °C · İzinli dakika başına müdahale yükünün "
            "90. ve 10. yüzdelikleri arasındaki farktır; değer büyüdükçe müdahale odalar arasında daha eşitsiz dağılır."
        )
        st.write(
            "En çok yük alan %10’un payı · "
            + (pct(stats["top_share_pct"]) if stats["burden_c_min"] else "Müdahale yok")
        )
        st.dataframe(
            [
                {
                    "Oda": rid,
                    "Müdahale yükü (°C·dk)": num(load),
                    "Durum": "Seçildi" if load else "Müdahale yok",
                }
                for rid, load in burden.items()
            ],
            hide_index=True,
            alt="İzinli 20 odanın toplam müdahale yükü dağılımı",
        )

    details = st.expander("Karar günlüğü", key="journal_open", on_change="rerun")
    if details.open:
        with details:
            journal(log, name, scenario)

    with st.expander("Dışa aktarım ve yöntem"):
        st.write(
            f"Olay geneli {signed_pct(overall_pct)}, olayın toplam A − D farkının "
            f"A gücüne oranıdır. Pencere ortalaması {signed_pct(window_avg_pct)}, "
            "sekiz pencerenin ayrı yüzdelerinin ortalamasıdır."
        )
        st.write(
            "±1 °C seçildiğinde motor tohuma göre tek sapma üretir. Gerçek hava A ve D’de "
            f"gün boyunca {num(stats['offset'], 3)} °C kayar. Tahmin temel profili kullanır."
        )
        st.write(
            "Bu sonuçlar sentetik simülasyon çıktısıdır; gerçek saha ölçümü veya şebeke kesintisi önleme iddiası taşımaz. "
            "Yalnız A ve D karşılaştırmasından adalet puanının veya kademeli dönüşün tek başına etkisi ayrıştırılamaz."
        )
        with st.container(horizontal=True, gap="small"):
            download("Pencereler CSV", win, name + "_pencereler", scenario)
            download("Koşu özeti CSV", pd.DataFrame([stats]), name + "_ozet", scenario)


def journal(log, name, scenario):
    if log.empty:
        st.info("Karar kaydı yok.")
        return

    if st.session_state.get("journal_run_id") != name:
        clear_journal_filters()
        st.session_state["journal_run_id"] = name

    labels = {
        "room_id": "Oda",
        "time_min": "Zaman",
        "decision": "Karar",
        "reason": "Gerekçe",
        "command_id": "Komut",
        "selection_step": "Seçim sırası",
        "planned_min": "Planlanan bitiş",
        "end_min": "Gerçek bitiş",
        "duration_min": "Fiilî süre (dk)",
        "end_reason": "Sonlandırma nedeni",
        "window_min": "Pencere",
        "target_kw": "Tavan (kW)",
        "temp_c": "Sıcaklık (°C)",
        "preference_c": "Tercih (°C)",
        "normal_end_c": "Normal bitiş (°C)",
        "previous_c_min": "Geçmiş (°C·dk)",
        "elapsed_min": "Dinlenme (dk)",
        "peak_c": "Tahmini tepe (°C)",
        "gain_kw": "Katkı (kW)",
        "score": "Puan",
        "start_min": "Başlangıç",
        "release_c": "Bitiş (°C)",
        "overshoot_c": "Sonraki artış (°C)",
    }

    current = {
        key: st.session_state.get(f"journal_{key}")
        for key in ("room_id", "time_min", "decision", "reason")
    }
    _, resolved = filter_journal(log, **current)

    with st.grid(4, key="journal_filters", gap="small"):
        chosen = {}
        for key in ("room_id", "time_min", "decision", "reason"):
            valid_val, options = resolved[key]
            wkey = f"journal_{key}"
            if wkey not in st.session_state or st.session_state.get(wkey) != valid_val:
                st.session_state[wkey] = valid_val
            choices = [None, *options]
            chosen[key] = st.selectbox(
                labels[key],
                choices,
                format_func=lambda v, field=key: (
                    "Tümü" if v is None else clock(v) if field == "time_min" else str(v)
                ),
                key=wkey,
                persist_state="session",
            )

    filtered, _ = filter_journal(log, **chosen)
    active_filters = [
        f"{labels[k]}: {clock(v) if k == 'time_min' else v}"
        for k, v in chosen.items()
        if v is not None
    ]
    cmd_count = (
        int(filtered["command_id"].dropna().nunique())
        if "command_id" in filtered.columns
        else 0
    )

    with st.container(
        horizontal=True,
        vertical_alignment="center",
        gap="small",
    ):
        st.button(
            "Filtreleri temizle",
            key="journal_clear",
            on_click=clear_journal_filters,
            disabled=not active_filters,
        )
        summary_text = (
            f"Görünür kayıt: **{len(filtered)} / {len(log)}** · Benzersiz komut: **{cmd_count}**"
            + (
                f" · Aktif filtreler: {', '.join(active_filters)}"
                if active_filters
                else " · Filtre yok"
            )
        )
        st.caption(summary_text)

    if filtered.empty:
        st.info(
            "Seçilen filtrelerle eşleşen kayıt bulunamadı. Filtreleri temizleyerek tüm kayıtları görebilirsiniz."
        )
        return

    display = filtered.copy()
    for key in display:
        if key in ("time_min", "window_min", "planned_min", "start_min", "end_min"):
            display[key] = display[key].map(lambda v: clock(v) if pd.notna(v) else "—")
        elif key in ("command_id", "selection_step", "duration_min"):
            display[key] = display[key].map(
                lambda v: str(int(v)) if pd.notna(v) else "—"
            )
        elif pd.api.types.is_float_dtype(display[key]):
            display[key] = display[key].map(lambda v: num(v, 3) if pd.notna(v) else "—")
    display = display.rename(columns=labels)
    front = [
        c
        for c in (
            "Oda",
            "Zaman",
            "Karar",
            "Gerekçe",
            "Komut",
            "Planlanan bitiş",
            "Gerçek bitiş",
            "Fiilî süre (dk)",
            "Sonlandırma nedeni",
        )
        if c in display.columns
    ]
    st.dataframe(
        display[front + [c for c in display if c not in front]],
        hide_index=True,
        alt="Filtrelenmiş klima kontrol karar günlüğü",
    )
    download(
        "Filtreli kararlar CSV",
        filtered.rename(columns=labels),
        name + "_kararlar",
        scenario,
    )


def minute_picker(start=0, end=DAY, key=None):
    options = range(start, end)
    if key is not None:
        if st.session_state.get(key) not in options:
            st.session_state[key] = start
        return st.selectbox("Saat", options, format_func=clock, key=key)
    return st.selectbox("Saat", options, format_func=clock, index=0)


def hotel_view(result, name, scenario):
    a, stats = result
    data, empty = temperatures(a)
    st.caption(
        f"Ölçüm günü (00:00–24:00, 1.440 dk, 96 pencere; 24 saatlik dengeleme hariç) · "
        f"{len(a.rooms)} oda · {stats['occupied']} dolu · {stats['permitted']} izinli · {len(empty)} boş"
    )
    metrics(
        [
            (
                "15 dk tepe",
                num(stats["peak_15min_kw"], 3) + " kW",
                span(stats["peak_start_s"] // MINUTE),
            ),
            ("Günlük toplam", num(stats["total_kwh"]) + " kWh", "00:00–24:00"),
            ("Klima", num(stats["ac_kwh"]) + " kWh", pct(stats["ac_share_pct"])),
            (
                "Klima dışı",
                num(stats["other_kwh"]) + " kWh",
                pct(stats["other_share_pct"]),
            ),
        ],
        highlight_key="kpi_primary",
    )
    meter = a.hotel
    with st.container(key="graph", gap="xsmall"):
        active_interval, _ = _zoom_bar(TAGS[HOTEL], (0, DAY))
        for title, unit, curves in [
            (
                "Toplam otel gücü",
                "Güç (kW)",
                [
                    ("Dakikalık", meter.total_kw, 0),
                    ("15 dk ortalama", a.windows.mean_kw, W),
                ],
            ),
            (
                "Elektrik yükleri",
                "Güç (kW)",
                [("Klima", meter.ac_kw, 0), ("Klima dışı", meter.other_kw, 0)],
            ),
            (
                "Çalışan kompresörler",
                "Adet",
                [("Kompresör", meter.running_compressors, 1)],
            ),
        ]:
            st.subheader(title, anchor=False)
            fig = go.Figure()
            for i, (label, series, step) in enumerate(curves):
                line(
                    fig, label, series, i, step, unit="adet" if unit == "Adet" else "kW"
                )
            fig.update_yaxes(title=unit, dtick=2 if unit == "Adet" else None)
            chart(finish(fig, active_interval, height=300), title)

    with st.container(key="heatmap_panel", gap="xsmall"):
        st.subheader("Oda sıcaklıkları", anchor=False)
        chart(
            heatmap(data, empty, interval=active_interval),
            "Dolu odaların 21,5–26,0 °C sabit ölçekli sıcaklık ısı haritası ve boş odalar",
        )
        st.caption(
            "Renk ölçeği dolu odalar için 21,5–26,0 °C sabittir · Turuncu (◆ Boş) şeritler klima beslemesi kapalı boş odalardır. "
            "Ölçek dışındaki dolu odaların kesin sıcaklığı aşağıdaki oda ve saat seçicisinde okunur."
        )
        room_ids = data.index.tolist()
        if st.session_state.get("2a_room") not in room_ids:
            st.session_state["2a_room"] = room_ids[0]
        with st.grid(2, gap="small"):
            rid = st.selectbox("Oda", room_ids, key="2a_room")
            t = minute_picker(key="2a_minute")
        row = meter.iloc[t]
        is_empty = rid in empty
        temp_text = (
            "Boş (klima kapalı)"
            if is_empty
            else f"Dolu · {num(data.loc[rid].iloc[t])} °C"
        )
        st.info(
            f"**Oda {rid}** ({temp_text}) · **{clock(t)}** · "
            f"Toplam {num(row.total_kw)} kW · 15 dk ort. {num(a.windows.mean_kw.iloc[t // W])} kW · "
            f"Klima {num(row.ac_kw)} kW · Klima dışı {num(row.other_kw)} kW · {int(row.running_compressors)} kompresör"
        )
    download("2A özet CSV", pd.DataFrame([stats]), name, scenario)


def laboratory_view(result, name, scenario):
    frames, rows = result
    if st.session_state.get("room_case") not in CASES:
        st.session_state["room_case"] = "I"
    key = st.selectbox(
        "Gösterge koşusu",
        list(CASES),
        format_func=CASES.get,
        key="room_case",
        persist_state="session",
    )
    s = rows[key]
    is_normal = key == "normal" or s["release"] is None
    metrics(
        [
            ("Günlük sıcaklık", f"{num(s['low'])}–{num(s['high'])} °C", CASES[key]),
            ("Günlük enerji", num(s["kwh"], 3) + " kWh", "00:00–24:00"),
            (
                "Ortalama güç farkı",
                "Komut yok" if is_normal else num(s["mean_delta_kw"], 3) + " kW",
                "Referans normal çalışma"
                if is_normal
                else "Komut sırasında koşu − normal",
            ),
            (
                "Dönüş ek enerjisi",
                "Komut yok" if is_normal else num(s["extra_kwh"], 4) + " kWh",
                "Geri dönüş yok"
                if is_normal
                else f"{span(s['release'], RETURN_S // MINUTE)} · pozitif ek",
            ),
            (
                "Konfor ihlali",
                num(s["comfort_violation_k_min"], 3) + " °C·dk",
                "Komut ve dönüş boyunca",
            ),
            (
                "Fiilî süre",
                "0 dk" if is_normal else num(s["actual_command_min"], 0) + " dk",
                "Komut uygulanmadı"
                if is_normal
                else f"{clock(START_S // MINUTE)}–{clock(s['release'])}",
            ),
        ],
        3,
    )
    if s["comfort_violation_k_min"] > 0:
        st.error("Seçili koşuda konfor üst sınırı (tercih + Δu) aşıldı.")
    st.caption(
        "Tek odada konfor üst sınırı tercih + Δu değeridir. Normal koşuda komut uygulanmaz; "
        "15 dk (I) kısa müdahaledir; 60 dk stres testi korumasızdır; Korumalı koşu 0,3 °C payla erken kesilir. "
        "Negatif güç farkı (koşu − normal) azaltmayı gösterir."
    )

    with st.container(key="graph", gap="xsmall"):
        full = view_range("Sıcaklık ve elektrik gücü", RANGE_LABELS[ROOM])
        base_interval = (
            (0, DAY)
            if full
            else (
                START_S // MINUTE - 30,
                (START_S + DURATIONS["tf"] + RETURN_S) // MINUTE,
            )
        )
        with st.container(
            horizontal=True,
            horizontal_alignment="distribute",
            vertical_alignment="center",
            gap="small",
        ):
            outdoor = st.toggle("Dış havayı göster", key="room_outdoor")
            active_interval, _ = _zoom_bar(TAGS[ROOM], base_interval)

        fig = room_plot(frames, rows, active_interval, outdoor)
        chart(
            fig,
            "Dört tek oda koşusunun aynı dakikalardaki oda sıcaklığı ve elektrik gücü",
        )

        t = minute_picker(
            active_interval[0], min(DAY, active_interval[1] + 1), key="room_minute"
        )
        st.dataframe(
            [
                {
                    "Koşu": CASES[k],
                    "Oda (°C)": num(df.temp_c.iloc[t]),
                    "Güç (kW)": num(df.power_kw.iloc[t], 3),
                    "Dış hava (°C)": num(df.outdoor_c.iloc[t]),
                    "Gün (kWh)": num(rows[k]["kwh"], 3),
                    "Fiilî komut (dk)": int(rows[k]["actual_command_min"]),
                }
                for k, df in frames.items()
            ],
            hide_index=True,
            alt="Seçilen dakikada dört tek oda koşusunun sayısal karşılaştırması",
        )
        st.caption(
            "Dışa aktarım kapsamı: CSV tüm günü (1.440 dk), çevrimdışı HTML ve PNG ekrandaki seçili zaman aralığını içerir. "
            "Lejanttan yapılan geçici seri gizleme PNG çıktısına yansımaz; Yakınlaştır/Görünümü sıfırla aralığı PNG ve HTML’ye yansır."
        )
        with st.container(horizontal=True, gap="small"):
            download(
                "Dakikalar CSV",
                pd.concat([df.assign(koşu=CASES[k]) for k, df in frames.items()]),
                name,
                scenario,
            )
            st.download_button(
                "Çevrimdışı HTML",
                lambda: fig.to_html(include_plotlyjs=True, config=OPTIONS),
                name + ".html",
                "text/html",
                on_click="ignore",
            )
            st.download_button(
                "Grafik PNG",
                lambda: png(
                    fig,
                    title=f"Tek Oda · {clock(active_interval[0])}–{clock(active_interval[1])}",
                ),
                name + ".png",
                "image/png",
                on_click="ignore",
            )
