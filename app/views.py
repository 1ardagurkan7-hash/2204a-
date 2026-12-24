"""Yalnız seçilen bölümün görünümü ve son başarılı koşusu."""

from math import isfinite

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
    ROOM,
    calculate,
    change_label,
    csv_bytes,
    temperatures,
)

from otel.config import DEVELOPMENT_SEEDS
from otel.config import WINDOW_MIN as W
from otel.dispatch import FOLLOW, RATES, START, STOP
from tek_oda.config import DURATIONS, MINUTE, PROFILES, RETURN_S, START_S

FIELDS = {
    "setpoint": ("Hedef sıcaklık (°C)", "Misafirin normal sıcaklık tercihidir."),
    "delta": ("Müdahale (°C)", "Geçici sıcaklık artışı ve tek oda konfor sınırıdır."),
    "r": ("Isıl direnç R (K/kW)", "Direnç arttıkça dışarıdan ısı geçişi azalır."),
    "c": ("Isıl kapasite C (kWh/K)", "Kapasite arttıkça sıcaklık daha yavaş değişir."),
    "cop": ("COP (oran)", "Soğutma gücünün elektrik gücüne oranıdır."),
    "qi": ("İç kazanç (kW)", "İnsan ve cihazların odaya verdiği ısıdır."),
    "solar_peak": (
        "Güneş kazancı (kW)",
        "Güneşten gelen ısının günlük tepe değeridir.",
    ),
}
TAGS = {ROOM: "tek-oda", HOTEL: "2a", CONTROL: "2b"}
cached = st.cache_data(max_entries=8, show_spinner=False)(calculate)


def num(value, places=2):
    if pd.isna(value):
        return "Hesaplanamadı"
    return f"{value:.{places}f}".replace(".", ",")


def pct(value):
    return "Hesaplanamadı" if pd.isna(value) else "%" + num(value, 1)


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
    for field in DEFAULTS[section]:
        state.pop(TAGS[section] + "_" + field, None)
    state.pop("result_" + section, None)


def controls(section):
    defaults = DEFAULTS[section]
    prefix = TAGS[section] + "_"
    params = {}

    def select(field, title, options, formatter=str):
        params[field] = st.selectbox(
            title,
            options,
            index=options.index(defaults[field]),
            format_func=formatter,
            key=prefix + field,
            persist_state="session",
        )

    def number(field):
        title, help_text = FIELDS[field]
        raw = st.text_input(
            title,
            str(defaults[field]).replace(".", ","),
            help=help_text,
            key=prefix + field,
            persist_state="session",
        )
        try:
            params[field] = float(raw.replace(",", "."))
        except ValueError:
            params[field] = float("nan")

    with st.container(key="scenario", gap="xsmall"):
        with st.grid(
            4 if section == CONTROL else 3 if section == ROOM else 2, key="inputs"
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
            with st.expander("Gelişmiş fizik ayarları"), st.grid(2):
                for field in list(FIELDS)[2:]:
                    number(field)
        with st.container(horizontal=True):
            run = st.button("Simülasyonu çalıştır", type="primary")
            st.button("Varsayılanlara dön", on_click=reset, args=(section,))
    key = "result_" + section
    invalid = False
    for field, (label, _) in FIELDS.items():
        if field not in params:
            continue
        value = params[field]
        if not isfinite(value):
            st.error(f"{label} için sonlu bir sayı girin.")
        elif field in ("r", "c", "delta", "cop") and value <= 0:
            st.error(f"{label} sıfırdan büyük olmalı.")
        elif field in ("qi", "solar_peak") and value < 0:
            st.error(f"{label} negatif olamaz.")
        else:
            continue
        invalid = True
    if not invalid and (run or key not in st.session_state):
        try:
            with st.spinner("Simülasyon hesaplanıyor…"):
                result = cached(section, **params)
            st.session_state[key] = params, result
        except (ValueError, ArithmeticError, RuntimeError):
            st.error("Koşu tamamlanamadı. Ayarları kontrol edip yeniden çalıştırın.")
    if key not in st.session_state:
        st.stop()
    saved, result = st.session_state[key]
    if invalid or params != saved:
        st.warning("Yeni ayarlar henüz çalıştırılmadı. Son başarılı koşu gösteriliyor.")
    st.caption("Gösterilen koşu · " + describe(saved))
    name = prefix + "-".join(map(str, saved["profile"]))
    if section == ROOM:
        name += f"_hedef-{saved['setpoint']}_delta-{saved['delta']}"
    else:
        name += f"_tohum-{saved['seed']}"
    if section == CONTROL:
        name += f"_hedef-{round(100 * saved['rate'])}_sapma-{int(saved['bias'])}"
    return result, name


def metrics(items, columns=4):
    with st.container(key="readout"), st.grid(columns, key="kpis") as grid:
        for label, value, detail in items:
            with grid.cell():
                st.metric(label, value)
                st.caption(detail)


def chart(fig, alt):
    st.plotly_chart(fig, theme=None, config=OPTIONS, alt=alt)


def download(label, frame, name):
    st.download_button(
        label, csv_bytes(frame), name + ".csv", "text/csv", on_click="ignore"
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


def dashboard(result, name):
    a, d, stats, win, burden, log = result
    change = stats["reduction_kw"]
    peak = stats["peak_min"]
    if stats["d_violation_c_min"] > 0 or stats["a_violation_c_min"] > 0:
        st.error("Ölçüm gününde konfor üst sınırı aşıldı.")
    metrics(
        [
            (
                "Ortalama " + change_label(change).lower(),
                num(abs(change), 3) + " kW",
                f"{pct(abs(stats['hotel_pct']) if pd.notna(stats['hotel_pct']) else None)} · {span(START, STOP - START)}",
            ),
            (
                "Hedefe uyan pencereler",
                f"{stats['hits']} / {len(win)}",
                pct(100 * stats["hits"] / len(win)),
            ),
            (
                "Dönüşte ek pik",
                num(stats["rebound_kw"], 3) + " kW",
                "Artış yok" if peak is None else clock(peak) + " · D − A",
            ),
            (
                "Konfor ihlali",
                num(stats["d_violation_c_min"]) + " °C·dk",
                "D yönetilen · A normal " + num(stats["a_violation_c_min"]) + " °C·dk",
            ),
        ]
    )
    with st.container(key="graph"):
        full = view_range("Normal ve yönetilen otel gücü", "Olay ve dönüş")
        chart(
            comparison(a, d, win, full),
            "Normal, yönetilen ve hedef 15 dakika ortalamaları",
        )
        st.caption(
            f"Yönetim {span(START, STOP - START)} · Dönüş {span(STOP, FOLLOW - STOP)} · "
            "Azaltım A − D, yüzde ise pencere yüzdelerinin ortalamasıdır."
        )
        i = st.selectbox(
            "Yönetim penceresi",
            list(win.index),
            format_func=lambda i: span(win.loc[i, "window_min"]),
        )
        row = win.loc[i]
        excess = max(0, row.d_kw - row.target_kw)
        st.write(
            f"**A** {num(row.a_kw, 3)} kW · **D** {num(row.d_kw, 3)} kW · "
            f"**Tavan** {num(row.target_kw, 3)} kW · **A − D** {num(row.reduction_kw, 3)} kW · "
            f"**Aşım** {num(excess, 3)} kW ({num(row.excess_kwh, 3)} kWh)"
        )
        st.write(
            "Bu pencerede yönetilen güç hedefi karşıladı."
            if row.hit
            else f"Bu pencerede yönetilen güç tavanı {num(excess, 3)} kW aştı."
        )
    records = []
    for label, frame in [("A", a), ("D", d)]:
        peak_row = frame.loc[frame.mean_kw.idxmax()]
        code = label.lower()
        records.append(
            {
                "Koşu": label,
                "Günlük tepe (kW)": num(peak_row.mean_kw, 3),
                "Saat": span(peak_row.start_s // MINUTE),
                "Dönüş tepesi (kW)": num(stats[code + "_return_kw"], 3),
                "Gün (kWh)": num(stats[code + "_kwh"], 3),
            }
        )
    st.dataframe(records, hide_index=True)
    with st.expander("Konfor ve adalet"):
        st.write(
            "Günlük mutlak sıcaklık sapması · A "
            + num(stats["a_deviation_c_min"])
            + " °C·dk · D "
            + num(stats["d_deviation_c_min"])
            + " °C·dk"
        )
        st.write(
            "İhlal, tercihin 1 °C üzerindeki sınırı aşan sıcaklığın süreyle toplamıdır. "
            "0,3 °C planlama payı yalnızca aday seçiminde kullanılır."
        )
        st.write(
            f"**P90−P10** {num(stats['p90_p10_c'], 4)} °C · İzinli dakika başına yükün "
            "90. ve 10. yüzdelikleri arasındaki fark."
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
        )
    with st.expander("Karar günlüğü"):
        journal(log, name)
    with st.expander("Dışa aktarım ve yöntem"):
        st.write(
            "±1 °C seçildiğinde motor tohuma göre tek sapma üretir. Gerçek hava A ve D’de "
            f"gün boyunca {num(stats['offset'], 3)} °C kayar. Tahmin temel profili kullanır."
        )
        st.write(
            "Dönüşte ek pik, aynı dakikadaki en büyük pozitif D − A farkıdır. "
            "A ve D karşılaştırması yönetimin bütününü ölçer."
        )
        download("Pencereler CSV", win, name + "_pencereler")
        download("Koşu özeti CSV", pd.DataFrame([stats]), name + "_ozet")


def journal(log, name):
    if log.empty:
        st.info("Karar kaydı yok.")
        return
    labels = {
        "room_id": "Oda",
        "time_min": "Zaman",
        "decision": "Karar",
        "reason": "Gerekçe",
        "window_min": "Pencere",
        "target_kw": "Tavan (kW)",
        "temp_c": "Sıcaklık (°C)",
        "preference_c": "Tercih (°C)",
        "normal_end_c": "Normal bitiş (°C)",
        "previous_c_min": "Geçmiş (°C·dk)",
        "elapsed_min": "Dinlenme (dk)",
        "planned_min": "Plan",
        "peak_c": "Tahmini tepe (°C)",
        "gain_kw": "Katkı (kW)",
        "score": "Puan",
        "selection_step": "Seçim sırası",
        "command_id": "Komut",
        "start_min": "Başlangıç",
        "end_min": "Bitiş",
        "duration_min": "Süre (dk)",
        "end_reason": "Bitiş nedeni",
        "release_c": "Bitiş (°C)",
        "overshoot_c": "Sonraki artış (°C)",
    }
    with st.grid(2):
        for key in ("room_id", "time_min", "decision", "reason"):
            value = st.selectbox(
                labels[key],
                [None, *sorted(log[key].dropna().unique())],
                format_func=lambda v, field=key: (
                    "Tümü" if v is None else clock(v) if field == "time_min" else str(v)
                ),
            )
            if value is not None:
                log = log[log[key] == value]
    display = log.copy()
    for key in display:
        if key in ("time_min", "window_min", "planned_min", "start_min", "end_min"):
            display[key] = display[key].map(lambda v: clock(v) if pd.notna(v) else "—")
        elif pd.api.types.is_float_dtype(display[key]):
            display[key] = display[key].map(lambda v: num(v, 3) if pd.notna(v) else "—")
    display = display.rename(columns=labels)
    front = ["Oda", "Zaman", "Karar", "Gerekçe"]
    st.dataframe(
        display[front + [c for c in display if c not in front]], hide_index=True
    )
    download("Filtreli kararlar CSV", log.rename(columns=labels), name + "_kararlar")


def minute_picker(start=0, end=DAY):
    return st.selectbox("Saat", range(start, end), format_func=clock, index=0)


def hotel_view(result, name):
    a, stats = result
    data, empty = temperatures(a)
    st.write(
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
        ]
    )
    meter = a.hotel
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
        ("Çalışan kompresörler", "Adet", [("Kompresör", meter.running_compressors, 1)]),
    ]:
        st.subheader(title)
        fig = go.Figure()
        for i, (label, series, step) in enumerate(curves):
            line(fig, label, series, i, step)
        fig.update_yaxes(title=unit, dtick=1 if unit == "Adet" else None)
        chart(finish(fig), title)
    st.subheader("Oda sıcaklıkları")
    chart(heatmap(data, empty), "Dolu odaların sıcaklığı ve boş odaların konumu")
    st.caption(
        "Renk ölçeği 21,5–26,0 °C ile sınırlıdır. Kesin değer için oda ve saat seçin."
    )
    with st.grid(2):
        rid = st.selectbox("Oda", data.index.tolist())
        t = minute_picker()
    row = meter.iloc[t]
    st.write(
        f"Oda {rid} · "
        + ("Boş" if rid in empty else num(data.loc[rid].iloc[t]) + " °C")
        + f" · {clock(t)} · Toplam {num(row.total_kw)} kW · 15 dk {num(a.windows.mean_kw.iloc[t // W])} kW · "
        f"Klima {num(row.ac_kw)} kW · Diğer {num(row.other_kw)} kW · {int(row.running_compressors)} kompresör"
    )
    download("2A özet CSV", pd.DataFrame([stats]), name)


def laboratory_view(result, name):
    frames, rows = result
    key = st.selectbox("Gösterge koşusu", list(CASES), index=1, format_func=CASES.get)
    s = rows[key]
    metrics(
        [
            ("Günlük sıcaklık", f"{num(s['low'])}–{num(s['high'])} °C", CASES[key]),
            ("Günlük enerji", num(s["kwh"], 3) + " kWh", "00:00–24:00"),
            (
                "Ortalama güç farkı",
                num(s["mean_delta_kw"], 3) + " kW",
                "Komut sırasında koşu − normal",
            ),
            (
                "Dönüş ek enerjisi",
                num(s["extra_kwh"], 4) + " kWh",
                span(s["release"], RETURN_S // MINUTE),
            ),
            (
                "Konfor ihlali",
                num(s["comfort_violation_k_min"], 3) + " °C·dk",
                "Komut ve dönüş boyunca",
            ),
            (
                "Fiilî süre",
                num(s["actual_command_min"], 0) + " dk",
                "Başlangıç " + clock(START_S // MINUTE)
                if key != "normal"
                else "Komut yok",
            ),
        ],
        3,
    )
    if s["comfort_violation_k_min"] > 0:
        st.error("Seçili koşuda konfor sınırı aşıldı.")
    st.caption(
        "Negatif fark güç azalmasıdır. Dönüş enerjisi yalnız pozitif ek tüketimi toplar. "
        "Korumalı stres testi 0,3 °C payla kesilir. Noktalı dikeyler başlangıç ve fiilî bitişlerdir."
    )
    full = view_range("Sıcaklık ve elektrik gücü", "Müdahale çevresi")
    interval = (
        (0, DAY)
        if full
        else (START_S // MINUTE - 30, (START_S + DURATIONS["tf"] + RETURN_S) // MINUTE)
    )
    outdoor = st.toggle("Dış havayı göster")
    fig = room_plot(frames, rows, interval, outdoor)
    chart(fig, "Dört koşunun aynı saatlerdeki oda sıcaklığı ve elektrik gücü")
    t = minute_picker(interval[0], min(DAY, interval[1] + 1))
    st.dataframe(
        [
            {
                "Koşu": CASES[k],
                "Oda (°C)": num(df.temp_c.iloc[t]),
                "Güç (kW)": num(df.power_kw.iloc[t], 3),
                "Dış hava (°C)": num(df.outdoor_c.iloc[t]),
                "Gün (kWh)": num(rows[k]["kwh"], 3),
                "Komut (dk)": int(rows[k]["actual_command_min"]),
            }
            for k, df in frames.items()
        ],
        hide_index=True,
    )
    with st.container(horizontal=True):
        download(
            "Dakikalar CSV",
            pd.concat([df.assign(koşu=CASES[k]) for k, df in frames.items()]),
            name,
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
            lambda: png(fig),
            name + ".png",
            "image/png",
            on_click="ignore",
        )
