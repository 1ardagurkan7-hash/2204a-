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
    comparison_frames,
    csv_bytes,
    filter_journal,
    parse_number,
    temperatures,
    validate_physics,
    zoom_interval,
)

from otel.config import ANTALYA, DEVELOPMENT_SEEDS, TEST_SEEDS, WEATHERS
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
    if pair == ANTALYA:
        return ANTALYA
    return f"{pair[0]}–{pair[1]} °C"


def describe(params):
    parts = [profile_name(params["profile"])]
    if "seed" in params:
        parts.insert(0, f"{params['room_count']} odalı otel")
        if params["profile"] == ANTALYA:
            parts.append("VARSAYIM")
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
            5 if section == CONTROL else 3,
            key="inputs",
            gap="small",
        ):
            select(
                "profile",
                "Hava profili",
                PROFILES if section == ROOM else WEATHERS,
                profile_name,
            )
            if section == ROOM:
                number("setpoint")
                number("delta")
            else:
                select("room_count", "Oda sayısı", range(1, 101))
                select("seed", "Tohum", DEVELOPMENT_SEEDS + TEST_SEEDS)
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
            with st.spinner(
                "Simülasyon hesaplanıyor…"
                if section != CONTROL
                else f"{params['room_count']} oda için A, D ve E hesaplanıyor…"
            ):
                result = cached(section, include_e=section == CONTROL, **params)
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

    name = prefix + (
        ANTALYA if saved["profile"] == ANTALYA else "-".join(map(str, saved["profile"]))
    )
    if section == ROOM:
        name += f"_hedef-{saved['setpoint']}_delta-{saved['delta']}"
    else:
        name += f"_{saved['room_count']}-oda_tohum-{saved['seed']}"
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
        st.header(title, anchor=False)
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
    a, d, e = result
    win, summary = comparison_frames(a, d, e)
    if summary.violation_c_min.max() > 0:
        st.error("Ölçüm gününde konfor üst sınırı aşıldı.")

    e_red = e.stats["reduction_kw"]
    d_red = d.stats["reduction_kw"]
    e_peak = e.stats["peak_min"]
    hits_vals = [f"{int(x)} / 8" for x in summary["hits"]]
    day_vals = [num(x, 3) for x in summary["day_kw"]]

    metrics(
        [
            (
                "Olayda " + change_label(e_red).lower(),
                f"E  {num(abs(e_red), 3)} kW",
                f"Olay geneli {signed_pct(e.stats['overall_hotel_pct'])} · D {num(d_red, 3)} kW",
            ),
            (
                "Hedefe uyan pencere",
                f"E  {hits_vals[2]}",
                f"A {hits_vals[0]} · D {hits_vals[1]}",
            ),
            (
                "Dönüşte ek pik",
                f"E  {num(e.stats['rebound_kw'], 3)} kW",
                (
                    f"Artış yok · D {num(d.stats['rebound_kw'], 3)} kW"
                    if e_peak is None
                    else f"{clock(e_peak)} · D {num(d.stats['rebound_kw'], 3)} kW"
                ),
            ),
            (
                "Günlük 15 dk tepe",
                f"E  {day_vals[2]} kW",
                f"A {day_vals[0]} · D {day_vals[1]}",
            ),
        ],
        highlight_key="kpi_primary" if e_red >= 0 else "kpi_primary_increase",
    )

    with st.container(key="graph", gap="xsmall"):
        full = view_range(
            f"{scenario['room_count']} odalı otel · Güç", RANGE_LABELS[CONTROL]
        )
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
            d.power,
            win,
            full,
            e=e.power,
            interval=active_interval,
            selected_window=selected_win_min,
        )
        chart(
            fig,
            f"Normal A, mevcut D, dönüşü planlayan E ve hedef tavanı, seçili pencere {span(selected_win_min)}",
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

        with st.container(key="window_detail", gap="xsmall"):
            st.caption(
                f"**{span(selected_win_min)}** · Hedefe uyan kollar · "
                + (", ".join(c.upper() for c in "ade" if row[c + "_hit"]) or "Yok")
            )
            with st.grid(4, key="win_cells", gap="xsmall") as wgrid:
                for label, value in (
                    ("A · Normal", row.a_kw),
                    ("D · Mevcut", row.d_kw),
                    ("E · Yeni", row.e_kw),
                    ("Hedef tavanı", row.target_kw),
                ):
                    with wgrid.cell():
                        st.caption(label)
                        st.markdown(f"**{num(value, 3)} kW**")
            st.caption(
                "Tavan aşımı · "
                + "  ·  ".join(
                    f"{code.upper()} {num(max(0, row[code + '_kw'] - row.target_kw), 3)} kW"
                    for code in "de"
                )
            )

    labels = {
        "mean_kw": "Olay ortalaması (kW)",
        "reduction_kw": "A’ya göre azaltım (kW)",
        "hits": "Hedefe uyan pencere",
        "rebound_kw": "Dakikalık ek pik (kW)",
        "day_kw": "Günlük 15 dk tepe (kW)",
        "peak_start_s": "Tepe aralığı",
        "return_kw": "Dönüşte 15 dk tepe (kW)",
        "violation_c_min": "Konfor ihlali (°C·dk)",
        "p90_p10_c": "Adalet · P90−P10 (°C)",
        "energy_kwh": "Günlük enerji (kWh)",
    }
    table = summary.set_index("kol")[list(labels)].T.astype(object)
    for field in table.index:
        formatter = lambda v, key=field: num(v, 4 if key == "p90_p10_c" else 3)
        if field == "hits":
            formatter = lambda v: f"{int(v)} / 8"
        elif field == "peak_start_s":
            formatter = lambda v: span(v // MINUTE)
        table.loc[field] = table.loc[field].map(formatter)
    table.columns = ["A · Normal", "D · Mevcut", "E · Yeni"]
    st.table(
        table.rename(index=labels).rename_axis("Ölçüt").reset_index(),
        hide_index=True,
        border="horizontal",
        alt="Normal, mevcut ve yeni yönetimin olay, dönüş, konfor ve adalet ölçümleri",
    )
    st.caption(
        "E, komut bitiminden sonraki en az 45 dakikayı öngörür. Dönüş yükü tavana sığmazsa "
        "odayı o turda seçmez. Bu yüzden olay içi azaltım sınırlı kalabilir."
    )

    with st.expander("Konfor ve adalet"):
        st.write(
            "İhlal, tercih + 1 °C üzerindeki sıcaklık farkının süreyle toplamıdır. "
            "E, 0,3 °C planlama payına ulaşıldığında komutu erken keser. "
            "P90−P10, izinli dakika başına müdahale yükünün yüzdelik farkıdır. "
            "Fark büyüdükçe dağılım daha eşitsizdir."
        )
        st.write(
            f"Günlük mutlak sapma (°C·dk) · A {num(d.stats['a_deviation_c_min'])} · "
            f"D {num(d.stats['d_deviation_c_min'])} · E {num(e.stats['d_deviation_c_min'])}"
        )
        for code, arm in (("D", d), ("E", e)):
            share = (
                pct(arm.stats["top_share_pct"])
                if arm.stats["burden_c_min"]
                else "Müdahale yok"
            )
            st.write(f"{code} · En çok yük alan %10’un payı · {share}")
        st.dataframe(
            [
                {"Oda": rid, "D (°C·dk)": num(load), "E (°C·dk)": num(e.burden[rid])}
                for rid, load in d.burden.items()
            ],
            hide_index=True,
            alt="İzinli odaların toplam müdahale yükü dağılımı",
        )

    details = st.expander("Karar günlüğü", key="journal_open", on_change="rerun")
    if details.open:
        with details:
            code = st.segmented_control(
                "Yönetim kolu",
                ["D", "E"],
                default="E",
                required=True,
                key="journal_arm",
                persist_state="session",
            )
            journal(
                (d if code == "D" else e).log.assign(kol=code),
                name + "_" + code,
                scenario,
            )

    with st.expander("Dışa aktarım ve yöntem"):
        st.write(
            "Olay geneli, ortalama azaltımın A ortalamasına oranıdır. "
            "Pencere yüzdesi sekiz ayrı oranın ortalamasıdır."
        )
        for code, arm in (("D", d), ("E", e)):
            t = arm.stats["peak_min"]
            st.write(
                f"{code} · Olay geneli {signed_pct(arm.stats['overall_hotel_pct'])} · "
                f"Pencere yüzdesi {signed_pct(arm.stats['hotel_pct'])} · "
                f"Ek pik {clock(t) if t is not None else 'yok'}"
            )
        st.write(
            "Dönüş ek piki 14:30–16:30 arasındaki en yüksek pozitif dakikalık farktır. "
            f"Üç koşuda da dış hava sapması {num(d.stats['offset'], 3)} °C. "
            "Tahmin temel profili kullanır. Sonuçlar sentetik simülasyona aittir."
        )
        with st.container(horizontal=True, gap="small"):
            download("Pencereler CSV", win, name + "_pencereler", scenario)
            download("Koşu özeti CSV", summary, name + "_ozet", scenario)
            download(
                "Günlük güç CSV",
                a.rename(columns={"mean_kw": "a_kw"}).assign(
                    d_kw=d.power.mean_kw, e_kw=e.power.mean_kw
                ),
                name + "_gun",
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
                lambda: png(fig, title=describe(scenario)),
                name + ".png",
                "image/png",
                on_click="ignore",
            )


def journal(log, name, scenario):
    if log.empty:
        st.info("Karar kaydı yok.")
        return

    if st.session_state.get("journal_run_id") != name:
        clear_journal_filters()
        st.session_state["journal_run_id"] = name

    labels = {
        "return_kw": "Tahmini ek dönüş (kW)",
        "limit_kw": "Dönüş tavanı (kW)",
        "projected_kw": "Adayla tahmin (kW)",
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
        f"{log['kol'].iat[0]} · Filtreli kararlar CSV",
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
    st.header(f"{len(a.rooms)} Odalı Otel", anchor=False)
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
