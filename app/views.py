"""Tek ekran jüri paneli: kurulum, sonuç kartları ve bilimsel çekmece."""

import pandas as pd
import streamlit as st
from charts import (
    POWER_COLUMNS,
    clock,
    grid_spec,
    comfort_spec,
    png_from_frame,
    power_frame,
    power_spec,
    room_frame,
    room_spec,
    span,
)
from scenarios import (
    PANEL_DEFAULTS,
    PHYSICS_FIELDS,
    WEATHER_LABELS,
    comparison_frames,
    csv_bytes,
    filter_journal,
    jury_run,
    parse_number,
    validate_physics,
)

from otel.config import ANTALYA, DEVELOPMENT_SEEDS, TEST_SEEDS
from otel.dispatch import FOLLOW, RATES, START, STOP, W
from otel.grid_profile import PLAN_KW, RATED_KW, external_kw, grid_metrics
from tek_oda.config import PROFILES

FIELDS = PHYSICS_FIELDS
SEEDS = DEVELOPMENT_SEEDS + TEST_SEEDS
cached = st.cache_data(max_entries=8, show_spinner=False)(jury_run)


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


def weather_label(profile):
    return WEATHER_LABELS.get(profile, str(profile))


def describe(params):
    parts = [f"{params['room_count']} oda", weather_label(params["profile"])]
    if params["room_count"] >= 2:
        parts.extend(
            [
                f"Hedef %{round(params['rate'] * 100)}",
                f"Tohum {params['seed']}",
                "Sapma ±1 °C" if params["bias"] else "Sapma kapalı",
            ]
        )
        if "grid" in params:
            parts.append("Dış yük " + params["grid"])
        if params["profile"] == ANTALYA:
            parts.append("VARSAYIM")
    else:
        for key in ("r", "c", "cop"):
            parts.append(f"{key.upper()} {str(params[key]).replace('.', ',')}")
    return " · ".join(parts)


def _init_state():
    for key, value in PANEL_DEFAULTS.items():
        st.session_state.setdefault(key, value)
    st.session_state.setdefault("power_range", "Olay ve dönüş")


def setup_card():
    _init_state()
    room_count = int(st.session_state.room_count)
    if room_count == 1 and st.session_state.profile == ANTALYA:
        st.session_state.profile = PROFILES[0]

    weather_options = list(PROFILES) if room_count == 1 else [*PROFILES, ANTALYA]
    if st.session_state.profile not in weather_options:
        st.session_state.profile = weather_options[0]

    with st.card(
        "Simülasyon kurulumu",
        caption="Önce oda sayısını ve hava koşulunu seçin. Sonuçlar başlatınca açılır.",
        height="content",
    ) as card:
        with card.header_extras.popover("Gelişmiş ayarlar", icon=":material/tune:"):
            st.selectbox(
                "Rastgelelik tohumu",
                SEEDS,
                key="seed",
                persist_state="session",
                disabled=room_count == 1,
                help="1 odada laboratuvar koşusu tohum kullanmaz.",
            )
            st.segmented_control(
                "Hava tahmin sapması",
                [False, True],
                format_func=lambda b: "±1 °C" if b else "Kapalı",
                key="bias",
                persist_state="session",
                required=True,
                disabled=room_count == 1,
            )
            if room_count == 1:
                st.caption("1 oda fizik parametreleri")
                cols = st.columns(3)
                for col, field in zip(cols, ("r", "c", "cop"), strict=True):
                    label, help_text = FIELDS[field]
                    wkey = f"phys_{field}"
                    if wkey not in st.session_state:
                        st.session_state[wkey] = str(st.session_state[field]).replace(".", ",")
                    raw = col.text_input(
                        label,
                        help=help_text,
                        key=wkey,
                        persist_state="session",
                    )
                    st.session_state[field] = parse_number(raw)
                extra = st.columns(2)
                for col, field in zip(extra, ("setpoint", "delta"), strict=True):
                    label, help_text = FIELDS[field]
                    wkey = f"phys_{field}"
                    if wkey not in st.session_state:
                        st.session_state[wkey] = str(st.session_state[field]).replace(".", ",")
                    raw = col.text_input(
                        label,
                        help=help_text,
                        key=wkey,
                        persist_state="session",
                    )
                    st.session_state[field] = parse_number(raw)
                gains = st.columns(2)
                for col, field in zip(gains, ("qi", "solar_peak"), strict=True):
                    label, help_text = FIELDS[field]
                    wkey = f"phys_{field}"
                    if wkey not in st.session_state:
                        st.session_state[wkey] = str(st.session_state[field]).replace(".", ",")
                    raw = col.text_input(
                        label,
                        help=help_text,
                        key=wkey,
                        persist_state="session",
                    )
                    st.session_state[field] = parse_number(raw)

        count_col, weather_col = st.columns((1.3, 1.7), vertical_alignment="bottom")
        with count_col:
            st.slider(
                "Oda sayısı (1–100)",
                min_value=1,
                max_value=100,
                step=1,
                key="room_count",
                persist_state="session",
            )
            st.caption(f"{int(st.session_state.room_count)} oda")
        with weather_col:
            st.segmented_control(
                "Hava koşulu",
                weather_options,
                format_func=weather_label,
                key="profile",
                persist_state="session",
                required=True,
                width="stretch",
            )

        if room_count == 100:
            st.segmented_control("Dış yük", ["pik", "400", "420"], key="grid",
                                 format_func=lambda x: "Değişken pik" if x == "pik" else x + " kW",
                                 required=True, default="pik", persist_state="session")
        action_cols = st.columns((2.2, 1), vertical_alignment="bottom")
        with action_cols[0]:
            if int(st.session_state.room_count) >= 2:
                st.segmented_control(
                    "Azaltım hedefi",
                    list(RATES),
                    format_func=lambda r: f"%{round(100 * r)}",
                    key="rate",
                    persist_state="session",
                    required=True,
                )
            else:
                st.caption("1 odada tek oda fizik ve konfor analizi çalışır.")
        with action_cols[1]:
            started = st.button(
                "Simülasyonu başlat",
                type="primary",
                width="stretch",
                key="start_run",
            )
    return started, current_params()


def current_params():
    room_count = int(st.session_state.room_count)
    params = {
        "room_count": room_count,
        "profile": st.session_state.profile,
        "seed": int(st.session_state.seed),
        "rate": float(st.session_state.get("rate", PANEL_DEFAULTS["rate"])),
        "bias": bool(st.session_state.bias),
    }
    if room_count == 100:
        params["grid"] = st.session_state.get("grid", "pik")
    if room_count == 1:
        for field in ("setpoint", "delta", "r", "c", "cop", "qi", "solar_peak"):
            params[field] = st.session_state[field]
        params["bias"] = False
    return params


def maybe_run(started, params):
    field_errors = validate_physics(params) if params["room_count"] == 1 else []
    for _, message in field_errors:
        st.error(message)
    invalid = bool(field_errors)
    saved = st.session_state.get("last_success")

    if started and not invalid:
        try:
            with st.spinner("Simülasyon hesaplanıyor…"):
                result = cached(**_cache_args(params))
            st.session_state.last_success = (params, result)
            saved = st.session_state.last_success
        except (ValueError, ArithmeticError, RuntimeError):
            st.error("Koşu tamamlanamadı. Ayarları kontrol edip yeniden başlatın.")

    if saved is None:
        st.info("Sonuçları görmek için kurulumu tamamlayıp Simülasyonu başlatın.")
        return None

    saved_params, result = saved
    st.caption("Gösterilen koşu · " + describe(saved_params))
    if invalid or params != saved_params:
        st.warning("Yeni ayarlar henüz çalıştırılmadı. Son başarılı koşu gösteriliyor.")
    return saved_params, result


def _cache_args(params):
    args = {
        "room_count": params["room_count"],
        "profile": params["profile"],
        "seed": params["seed"],
        "rate": params["rate"],
        "bias": params["bias"],
    }
    if params["room_count"] == 1:
        for field in ("setpoint", "delta", "r", "c", "cop", "qi", "solar_peak"):
            args[field] = params[field]
    if "grid" in params:
        args["grid"] = params["grid"]
    return args


def download(label, frame, name, scenario):
    st.download_button(
        label,
        lambda: csv_bytes(frame, scenario),
        name + ".csv",
        "text/csv",
        on_click="ignore",
    )


def transformer_card(result, params, summary):
    grid = params["grid"]
    external = external_kw(grid)
    totals = {code: result[code.lower()].hotel.total_kw.to_numpy() + external for code in "ADEF"}
    with st.card("Trafo ve pik yönetimi · 500 kVA",
                 caption="Anma 475 kW · Plan 451,25 kW · Güç faktörü 0,95 · Sentetik dış yük",
                 height="content"):
        records = []
        with st.grid(4, min_column_width=244, gap="small"):
            for code, label in zip("ADEF", ("Normal", "Klasik", "Dönüş korumalı", "Öngörücü"),
                                   strict=True):
                total = totals[code]
                values = grid_metrics(total)
                records.append({"Kol": code, "Günlük aşım (dk)": values["minutes"],
                                "Günlük aşım (kWh)": values["kwh"],
                                "Yönetim aşımı (kWh)": grid_metrics(total[START:STOP])["kwh"],
                                "Dönüş aşımı (kWh)": grid_metrics(total[STOP:FOLLOW])["kwh"],
                                "Aşan 15 dk pencere": values["windows"]})
                st.metric(f"{code} · {label}", f"{num(values['peak_kw'], 2)} kW",
                          f"{values['minutes']} dk aşım · {num(values['kwh'], 3)} kWh",
                          delta_color="off", delta_arrow="off", border=True,
                          help="Günlük en yüksek dakikalık güç ve anma sınırı aşımı")
        resolution = st.segmented_control("Trafo ölçümü", ["1 dk", "15 dk"], default="15 dk",
                                           required=True, key="grid_step")
        step = 1 if resolution == "1 dk" else W
        data = pd.DataFrame({k: v.reshape(-1, step).mean(axis=1) for k, v in totals.items()})
        data["Anma"] = RATED_KW
        data["Plan"] = PLAN_KW
        data.insert(0, "saat", [clock(i * step) for i in data.index])
        view = data.iloc[(START - 30) // step:(FOLLOW + 30) // step + 1]
        st.echarts_chart(grid_spec(view), height=360, key="grid_chart",
                         alt="Trafo aktif gücü, anma ve plan sınırları")
        table = pd.DataFrame(records)
        table["Ek pik (kW)"] = summary.rebound_kw
        table["Konfor (°C·dk)"] = summary.violation_c_min
        st.dataframe(table, hide_index=True)
        change = records[0]["Günlük aşım (kWh)"] - records[-1]["Günlük aşım (kWh)"]
        if records[-1]["Günlük aşım (dk)"] == 0:
            message = "F anma sınırını aşmadı."
            if records[0]["Günlük aşım (dk)"] == 0:
                message += " Müdahalesiz koşu da sınır içinde kaldı."
        elif change == 0:
            message = "F ile günlük anma aşım enerjisi A ile aynı kaldı."
        else:
            direction = "azaldı" if change > 0 else "arttı"
            message = f"F ile günlük anma aşım enerjisi A’ya göre {num(abs(change), 4)} kWh {direction}."
        difference = records[-1]["Günlük aşım (dk)"] - records[0]["Günlük aşım (dk)"]
        if difference:
            trend = "uzadı" if difference > 0 else "kısaldı"
            message += f" Aşım süresi {abs(difference)} dakika {trend}."
        st.write(message)
        st.caption("Kartlar ve aşım enerjileri dakikalık seriden hesaplanır. Ek pik, dönüşte "
                   "A’ya göre en yüksek pozitif dakikalık farktır.")
        name = _filename(params) + f"_{step}dk"
        with st.container(horizontal=True):
            download("Trafo CSV", data, name, params)
            download("Aşım CSV", table, name + "_asim", params)
            st.download_button("Trafo PNG", lambda: png_from_frame(
                view, list(data.columns[1:]), "Trafo ve pik yönetimi", "kW"),
                name + ".png", "image/png", on_click="ignore")


def hotel_results(result, params):
    a, d, e = result["a"], result["d_arm"], result["e_arm"]
    f = result.get("f_arm")
    win, summary = comparison_frames(result["a"].windows, d, e, f)
    if f:
        transformer_card(result, params, summary)
    comfort = result["comfort"]
    violation = float(summary.violation_c_min.max())
    focus = f or e
    tag = "F" if f else "E"
    reduction = focus.stats["reduction_kw"]
    d_rebound = d.stats["rebound_kw"]
    rebound = focus.stats["rebound_kw"]
    day_peak = float(focus.power.mean_kw.max())
    a_day_peak = float(a.windows.mean_kw.max())
    d_day_peak = float(d.power.mean_kw.max())

    with st.grid(4, min_column_width=244, gap="small"):
        st.metric(
            f"Güç azaltımı ({tag})",
            f"{num(reduction, 3)} kW",
            f"{signed_pct(focus.stats['overall_hotel_pct'])} · Klasik {num(d.stats['reduction_kw'], 3)} kW",
            border=True,
            height="stretch",
            delta_color="off",
            delta_arrow="off",
            help="Yönetim sırasında güç azaltımı. A ile yönetilen otelin iki saatlik ortalama güç farkı.",
        )
        st.metric(
            "Dönüş ek yükü",
            f"{num(rebound, 3)} kW",
            f"Klasik {num(d_rebound, 3)} kW",
            border=True,
            height="stretch",
            delta_color="off",
            delta_arrow="off",
            help="Dönüşteki ek yük / geri tepme. 14:30–16:30 arasındaki en yüksek pozitif dakikalık fark.",
        )
        st.metric(
            f"Günlük tepe güç ({tag})",
            f"{num(day_peak, 3)} kW",
            f"Normal {num(a_day_peak, 3)} · Klasik {num(d_day_peak, 3)} kW",
            border=True,
            height="stretch",
            delta_color="off",
            delta_arrow="off",
            help="96 sabit 15 dakikalık pencere içindeki en yüksek ortalama güç.",
        )
        comfort_ok = violation <= 0
        st.metric(
            "Misafir konforu",
            "0 ihlal" if comfort_ok else f"{num(violation, 3)} °C·dk",
            "Korundu" if comfort_ok else "Aşım uyarısı",
            border=True,
            height="stretch",
            delta_color="off",
            delta_arrow="off",
        )

    if violation > 0:
        st.error("Ölçüm gününde konfor üst sınırı aşıldı.")

    with st.card(
        "Otel elektrik gücü karşılaştırması",
        caption="Sabit 15 dakikalık ortalamalar ve yönetim hedefi.",
        height="content",
    ) as card:
        full = (
            card.header_extras.segmented_control(
                "Zaman aralığı",
                ["Olay ve dönüş", "24 saat"],
                key="power_range",
                persist_state="session",
                required=True,
                label_visibility="collapsed",
            )
            == "24 saat"
        )
        frame = power_frame(
            result["a"].windows,
            d.power,
            e.power,
            win,
            full=full,
        )
        if f:
            frame["f_kw"] = f.power.mean_kw.to_numpy()[frame.dakika.to_numpy() // W]
        st.echarts_chart(
            power_spec(frame),
            height=420,
            alt="Otel 15 dakikalık gücü: müdahalesiz, klasik ve dönüş korumalı yönetim",
            key="power_chart",
        )

    with st.card(
        "Misafir konforu ve sıcaklık farkı",
        caption="Dolu odaların tercih sıcaklığına göre ortalama ve en yüksek ısınma farkı.",
        height="content",
    ):
        st.echarts_chart(
            comfort_spec(comfort),
            height=300,
            alt="Dolu odalarda tercih sıcaklığına göre fark ve +1,0 °C konfor sınırı",
            key="comfort_chart",
        )

    details = st.expander(
        "Bilimsel detaylar, karar günlüğü ve indirme",
        key="science_open",
        on_change="rerun",
    )
    if details.open:
        with details:
            scientific_hotel(result, win, summary, params, frame, comfort)


def scientific_hotel(result, win, summary, params, power, comfort):
    d, e = result["d_arm"], result["e_arm"]
    labels = {
        "mean_kw": "Olay ortalaması (kW)",
        "reduction_kw": "Müdahalesize göre azaltım (kW)",
        "hits": "Hedefe uyan pencere",
        "rebound_kw": "Dakikalık ek pik (kW)",
        "day_kw": "Günlük 15 dk tepe (kW)",
        "peak_start_s": "Tepe aralığı",
        "return_kw": "Dönüşte 15 dk tepe (kW)",
        "violation_c_min": "Konfor ihlali (°C·dk)",
        "p90_p10_c": "Adalet · P90−P10 (°C)",
        "energy_kwh": "Günlük enerji (kWh)",
        "top_share_pct": "Üst %10 yük payı (%)",
    }
    table = summary.set_index("kol")[list(labels)].T.astype(object)
    for field in table.index:
        formatter = lambda v, key=field: num(v, 4 if key == "p90_p10_c" else 3)
        if field == "hits":
            formatter = lambda v: f"{int(v)} / 8"
        elif field == "peak_start_s":
            formatter = lambda v: span(v // 60)
        if field == "top_share_pct":
            formatter = lambda v: "Müdahale yok" if pd.isna(v) else num(v, 2)
        table.loc[field] = table.loc[field].map(formatter)
    f = result.get("f_arm")
    table.columns = [
        "Müdahalesiz (Normal)",
        "Klasik Yönetim",
        "Dönüş Korumalı Yönetim",
    ] + (["Öngörücü (F)"] if f else [])
    st.table(
        table.rename(index=labels).rename_axis("Ölçüt").reset_index(),
        hide_index=True,
        border="horizontal",
        alt="Yöntemlerin olay, dönüş, konfor ve adalet ölçümleri",
    )
    st.caption(
        "P90−P10 izinli dakika başına müdahale yükünün yüzdelik farkıdır. "
        "Konfor ihlali tercih + 1 °C üzerindeki farkın süreyle toplamıdır. "
        f"Dış hava sapması {num(d.stats['offset'], 3)} °C. Sonuçlar sentetik simülasyondur."
    )

    code = st.segmented_control(
        "Yönetim kolu",
        ["Klasik Yönetim", "Dönüş Korumalı Yönetim"] + (["Öngörücü (F)"] if f else []),
        default="Dönüş Korumalı Yönetim",
        required=True,
        key="journal_arm",
        persist_state="session",
    )
    arm = d if code == "Klasik Yönetim" else e
    tag = "D" if code == "Klasik Yönetim" else "E"
    if code == "Öngörücü (F)":
        arm, tag = f, "F"
    journal(arm.log.assign(kol=tag), _filename(params) + "_" + tag, params)

    name = _filename(params)
    with st.container(horizontal=True, gap="small"):
        download("Pencereler CSV", win, name + "_pencereler", params)
        download("Koşu özeti CSV", summary, name + "_ozet", params)
        download(
            "Günlük güç CSV",
            result["a"].windows.rename(columns={"mean_kw": "mudahalesiz_kw"}).assign(
                klasik_kw=d.power.mean_kw, donus_korumali_kw=e.power.mean_kw,
                **({"f_kw": f.power.mean_kw} if f else {})
            ),
            name + "_gun",
            params,
        )
        download("Konfor CSV", comfort, name + "_konfor", params)
        columns = POWER_COLUMNS.copy()
        if f:
            columns["f_kw"] = "Öngörücü (F)"
        power_png = power.rename(columns=columns)
        st.download_button(
            "Güç grafiği PNG",
            lambda: png_from_frame(
                power_png,
                list(columns.values()),
                "Otel elektrik gücü karşılaştırması",
                "kW",
            ),
            name + "_guc.png",
            "image/png",
            on_click="ignore",
        )
        comfort_png = comfort.rename(
            columns={
                "ortalama_fark_c": "Ortalama sıcaklık farkı (E)",
                "en_yuksek_fark_c": "En yüksek sıcaklık farkı (E)",
                "klasik_en_yuksek_fark_c": "En yüksek sıcaklık farkı (D)",
                "f_max_c": "En yüksek sıcaklık farkı (F)",
                "konfor_siniri_c": "Konfor üst sınırı (+1,0 °C)",
            }
        )
        comfort_cols = [
            col
            for col in (
                "Ortalama sıcaklık farkı (E)",
                "En yüksek sıcaklık farkı (E)",
                "En yüksek sıcaklık farkı (D)",
                "En yüksek sıcaklık farkı (F)",
                "Konfor üst sınırı (+1,0 °C)",
            )
            if col in comfort_png.columns
        ]
        st.download_button(
            "Konfor grafiği PNG",
            lambda: png_from_frame(
                comfort_png,
                comfort_cols,
                "Misafir konforu ve sıcaklık farkı",
                "°C",
            ),
            name + "_konfor.png",
            "image/png",
            on_click="ignore",
        )


def room_results(result, params):
    frames, rows = result["frames"], result["rows"]
    guarded = rows["guard"]
    violation = guarded["comfort_violation_k_min"]
    with st.grid(4, gap="small"):
        st.metric(
            "Korumalı enerji",
            f"{num(guarded['kwh'], 3)} kWh",
            "00:00–24:00",
            border=True,
            height="stretch",
            delta_color="off",
            delta_arrow="off",
        )
        st.metric(
            "Sıcaklık aralığı",
            f"{num(guarded['low'], 1)}–{num(guarded['high'], 1)} °C",
            "Korumalı koşu",
            border=True,
            height="stretch",
            delta_color="off",
            delta_arrow="off",
        )
        st.metric(
            "Müdahale süresi",
            f"{num(guarded['actual_command_min'], 0)} dk",
            "0,3 °C erken kesme",
            border=True,
            height="stretch",
            delta_color="off",
            delta_arrow="off",
        )
        st.metric(
            "Misafir konforu",
            "0 ihlal" if violation <= 0 else f"{num(violation, 3)} °C·dk",
            "Korundu" if violation <= 0 else "Aşım uyarısı",
            border=True,
            height="stretch",
            delta_color="off",
            delta_arrow="off",
        )
    if violation > 0:
        st.error("Korumalı koşuda konfor üst sınırı aşıldı.")

    temp = room_frame(frames, "temp_c")
    power = room_frame(frames, "power_kw")
    with st.card("Oda sıcaklığı", caption="Normal, kısa müdahale, stres ve korumalı koşu.", height="content"):
        st.echarts_chart(
            room_spec(temp, "°C", ["Normal", "15 dk müdahale", "60 dk stres", "Korumalı"]),
            height=360,
            alt="Tek oda sıcaklığı dört koşuda aynı dakikalarda",
            key="room_temp_chart",
        )
    with st.card("Oda elektrik gücü", caption="Aynı dört koşunun elektrik gücü.", height="content"):
        st.echarts_chart(
            room_spec(
                power,
                "kW",
                ["Normal", "15 dk müdahale", "60 dk stres", "Korumalı"],
                value_format="%.3f",
            ),
            height=300,
            alt="Tek oda elektrik gücü dört koşuda aynı dakikalarda",
            key="room_power_chart",
        )

    details = st.expander(
        "Bilimsel detaylar ve indirme",
        key="science_open",
        on_change="rerun",
    )
    if details.open:
        with details:
            name = _filename(params)
            rows_table = []
            labels = {
                "normal": "Normal",
                "I": "15 dk müdahale",
                "tf": "60 dk stres",
                "guard": "Korumalı",
            }
            for key, row in rows.items():
                rows_table.append(
                    {
                        "Koşu": labels[key],
                        "Enerji (kWh)": num(row["kwh"], 3),
                        "Konfor ihlali (°C·dk)": num(row["comfort_violation_k_min"], 3),
                        "Fiilî süre (dk)": int(row["actual_command_min"]),
                    }
                )
            st.dataframe(rows_table, hide_index=True, alt="Tek oda koşu özeti")
            with st.container(horizontal=True, gap="small"):
                download(
                    "Dakikalar CSV",
                    pd.concat(
                        [df.assign(koşu=labels[k]) for k, df in frames.items()],
                        ignore_index=True,
                    ),
                    name,
                    params,
                )
                st.download_button(
                    "Sıcaklık grafiği PNG",
                    lambda: png_from_frame(
                        temp,
                        ["Normal", "15 dk müdahale", "60 dk stres", "Korumalı"],
                        "Tek oda sıcaklığı",
                        "°C",
                    ),
                    name + "_sicaklik.png",
                    "image/png",
                    on_click="ignore",
                )
                st.download_button(
                    "Güç grafiği PNG",
                    lambda: png_from_frame(
                        power,
                        ["Normal", "15 dk müdahale", "60 dk stres", "Korumalı"],
                        "Tek oda elektrik gücü",
                        "kW",
                    ),
                    name + "_guc.png",
                    "image/png",
                    on_click="ignore",
                )


def _filename(params):
    profile = params["profile"]
    weather = "antalya" if profile == ANTALYA else f"{profile[0]}-{profile[1]}"
    name = f"{params['room_count']}-oda_{weather}"
    if params["room_count"] >= 2:
        name += f"_tohum-{params['seed']}_hedef-{round(100 * params['rate'])}_sapma-{int(params['bias'])}"
    if "grid" in params:
        name += "_trafo-" + params["grid"]
    return name


def clear_journal_filters():
    for key in (
        "journal_room_id",
        "journal_time_min",
        "journal_decision",
        "journal_reason",
    ):
        st.session_state[key] = None


def journal(log, name, scenario):
    if log.empty:
        st.info("Karar kaydı yok.")
        return

    if st.session_state.get("journal_run_id") != name:
        clear_journal_filters()
        st.session_state["journal_run_id"] = name

    labels = {
        "return_kw": "Tahmini ek dönüş (kW)",
        "limit_kw": "Karar tavanı (kW)",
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
                    "Tümü" if v is None else clock_label(v) if field == "time_min" else str(v)
                ),
                key=wkey,
                persist_state="session",
            )

    filtered, _ = filter_journal(log, **chosen)
    active_filters = [
        f"{labels[k]}: {clock_label(v) if k == 'time_min' else v}"
        for k, v in chosen.items()
        if v is not None
    ]
    cmd_count = (
        int(filtered["command_id"].dropna().nunique())
        if "command_id" in filtered.columns
        else 0
    )

    with st.container(horizontal=True, vertical_alignment="center", gap="small"):
        st.button(
            "Filtreleri temizle",
            key="journal_clear",
            on_click=clear_journal_filters,
            disabled=not active_filters,
        )
        st.caption(
            f"Görünür kayıt: **{len(filtered)} / {len(log)}** · Benzersiz komut: **{cmd_count}**"
            + (
                f" · Aktif filtreler: {', '.join(active_filters)}"
                if active_filters
                else " · Filtre yok"
            )
        )

    if filtered.empty:
        st.info(
            "Seçilen filtrelerle eşleşen kayıt bulunamadı. Filtreleri temizleyerek tüm kayıtları görebilirsiniz."
        )
        return

    display = filtered.copy()
    for key in display:
        if key in ("time_min", "window_min", "planned_min", "start_min", "end_min"):
            display[key] = display[key].map(lambda v: clock_label(v) if pd.notna(v) else "—")
        elif key in ("command_id", "selection_step", "duration_min"):
            display[key] = display[key].map(lambda v: str(int(v)) if pd.notna(v) else "—")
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


def clock_label(minute):
    return f"{int(minute) // 60:02}:{int(minute) % 60:02}"


def render():
    started, params = setup_card()
    packed = maybe_run(started, params)
    if packed is None:
        return
    saved, result = packed
    if result["kind"] == "room":
        room_results(result, saved)
    else:
        hotel_results(result, saved)
