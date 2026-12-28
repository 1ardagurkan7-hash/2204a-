"""Motor çıktılarından panel verileri. Burada sunum yuvarlaması yapılmaz."""

from math import isfinite
from typing import NamedTuple

import numpy as np
import pandas as pd

from otel.config import ANTALYA, scenario
from otel.dispatch import FOLLOW, MARGIN, STOP, Dispatcher
from otel.paired import evaluate, managed, normal_forecast, outdoor_bias_c
from otel.power import other_load_kw
from otel.predictive import controller
from otel.rebound import ReboundDispatcher
from otel.report import _summary
from otel.simulation import measure, simulate
from tek_oda.config import DURATIONS, HOUR, MINUTE, START_S, Config
from tek_oda.experiment import run, run_guarded, warm_up
from tek_oda.metrics import compare, energy

ROOM, HOTEL, CONTROL = "Tek Oda", "25 Odalı Otel", "Akıllı Yönetim"
BASE = Config()
NORMAL_SUMMER = (BASE.low, BASE.high)
HOT_SUMMER = (29, 40)
PANEL_DEFAULTS = {
    "room_count": 25,
    "profile": HOT_SUMMER,
    "rate": 0.10,
    "seed": 1,
    "bias": False,
    **{
        field: float(getattr(BASE, field))
        for field in ("setpoint", "delta", "r", "c", "cop", "qi", "solar_peak")
    },
}
WEATHER_LABELS = {
    NORMAL_SUMMER: "Normal yaz (27–37 °C)",
    HOT_SUMMER: "Sıcak yaz (29–40 °C)",
    ANTALYA: "Antalya",
}
DEFAULTS = {
    ROOM: {
        "profile": (BASE.low, BASE.high),
        **{
            field: float(getattr(BASE, field))
            for field in ("setpoint", "delta", "r", "c", "cop", "qi", "solar_peak")
        },
    },
    HOTEL: {"profile": (BASE.low, BASE.high), "seed": 1, "room_count": 25},
    CONTROL: {
        "profile": (29, 40),
        "seed": 1,
        "room_count": 25,
        "rate": 0.10,
        "bias": False,
    },
}
CASES = {"normal": "Normal", "I": "15 dk (I)", "tf": "60 dk stres", "guard": "Korumalı"}
PHYSICS_FIELDS = {
    "setpoint": ("Hedef sıcaklık (°C)", "Misafirin normal sıcaklık tercihidir."),
    "delta": (
        "Müdahale (°C)",
        "Geçici sıcaklık artışı ve tek oda konfor üst sınırıdır.",
    ),
    "r": ("Isıl direnç R (K/kW)", "Direnç arttıkça dışarıdan ısı geçişi azalır."),
    "c": (
        "Isıl kapasite C (kWh/K)",
        "Kapasite arttıkça oda sıcaklığı daha yavaş değişir.",
    ),
    "cop": ("COP (oran)", "Soğutma gücünün elektrik gücüne oranıdır."),
    "qi": ("İç kazanç (kW)", "İnsan ve cihazların odaya verdiği sürekli ısıdır."),
    "solar_peak": (
        "Güneş kazancı (kW)",
        "Güneşten gelen ısının günlük tepe değeridir.",
    ),
}


def parse_number(raw):
    """Virgül veya noktalı sayı metnini float olarak ayrıştır; geçersizse NaN döndür."""
    if isinstance(raw, (int, float)):
        return float(raw)
    text = str(raw).strip().replace(",", ".")
    if not text:
        return float("nan")
    try:
        return float(text)
    except ValueError:
        return float("nan")


def validate_physics(params):
    """Tek oda fizik girdilerini motor çağrısından önce doğrula."""
    errors = []
    for field, (label, _) in PHYSICS_FIELDS.items():
        if field not in params:
            continue
        value = params[field]
        if not isinstance(value, (int, float)) or not isfinite(value):
            errors.append(
                (field, f"{label} için sonlu bir sayı girin (ör. 23 veya 0,5).")
            )
        elif field in ("r", "c", "delta", "cop") and value <= 0:
            errors.append((field, f"{label} sıfırdan büyük olmalıdır."))
        elif field in ("qi", "solar_peak") and value < 0:
            errors.append((field, f"{label} negatif olamaz."))
    r, c = params.get("r"), params.get("c")
    # 1R1C ısı iletimi için Euler çarpanı 1 − Δt/(RC). Mutlak değeri 1'den küçük olmalı.
    if (
        not errors
        and r is not None
        and c is not None
        and r * c <= BASE.dt_s / (2 * HOUR)
    ):
        errors.append(
            (
                "c",
                "R × C, ısı modelinin bir dakikalık Euler adımının yarısından büyük olmalı. R veya C değerini artırın.",
            )
        )
    return errors


def overall_reduction_pct(win):
    """Olay geneli toplam yüzde: 100 × (ortalama A − ortalama D) / ortalama A."""
    if win is None or win.empty:
        return None
    mean_a = float(win["a_kw"].mean())
    mean_d = float(win["d_kw"].mean())
    if not mean_a or not (isfinite(mean_a) and isfinite(mean_d)):
        return None
    return 100.0 * (mean_a - mean_d) / mean_a


def zoom_interval(base, level, *, min_span=30, focus=None):
    """Verilen (sol, sağ) dakika aralığını merkez etrafında kademeli daralt."""
    left, right = int(base[0]), int(base[1])
    if level <= 0 or right - left <= min_span:
        return (left, right)
    span_len = max(min_span, round((right - left) / (2**level)))
    center = (left + right) / 2 if focus is None else focus
    new_left = max(left, min(right - span_len, round(center - span_len / 2)))
    return new_left, new_left + span_len


def laboratory(cfg):
    start = warm_up(cfg)
    frames = run(cfg, initial=start)
    frames["guard"] = run_guarded(cfg, margin_c=MARGIN, initial=start)
    rows = {}
    for name, frame in frames.items():
        duration = DURATIONS["tf" if name == "guard" else name]
        if not np.isfinite(frame[["temp_c", "end_c", "power_kw"]].to_numpy()).all():
            raise ValueError("Fizik ayarları sonlu bir sonuç üretmedi.")
        stats = compare(frames["normal"], frame, duration, cfg)
        release = (
            None
            if name == "normal" or stats["actual_command_min"] <= 0
            else START_S // MINUTE + int(stats["actual_command_min"])
        )
        rows[name] = dict(
            **stats,
            low=min(frame.temp_c.min(), frame.end_c.min()),
            high=max(frame.temp_c.max(), frame.end_c.max()),
            kwh=energy(frame.power_kw, cfg.dt_s),
            release=release,
        )
    return frames, rows


def rebound_minute(a, d):
    diff = (d.total_kw - a.total_kw).iloc[STOP:FOLLOW]
    return STOP + int(diff.argmax()) if diff.max() > 0 else None


def temperatures(result):
    data = result.readings.pivot(index="room_id", columns="time_s", values="temp_c")
    empty = [r.room_id for r in result.rooms if r.guest is None]
    data.loc[empty] = float("nan")
    return data, empty


class Arm(NamedTuple):
    power: pd.DataFrame
    stats: dict
    windows: pd.DataFrame
    burden: dict
    log: pd.DataFrame


def calculate(
    section,
    profile,
    seed=1,
    rate=0.1,
    bias=False,
    room_count=25,
    include_e=False,
    **physics,
):
    if section == ROOM:
        return laboratory(Config(low=profile[0], high=profile[1], **physics))
    hotel = scenario(profile, room_count, seed)
    a = simulate(hotel)
    if section == HOTEL:
        return a, _summary(a)
    forecast = normal_forecast(hotel, a.rooms, a.start_states)
    offset = outdoor_bias_c(seed) if bias else 0.0
    load = other_load_kw(hotel, len(a.hotel))
    if bias:
        a = measure(hotel, a.rooms, a.start_states, other=load, outdoor_offset_c=offset)

    def arm(cls):
        day, ctl = managed(
            hotel,
            a.rooms,
            a.start_states,
            forecast,
            rate,
            controller_cls=cls,
            actual_load=load,
            outdoor_offset_c=offset,
        )
        stats, windows = evaluate(a, day, ctl, forecast)
        stats["peak_min"] = rebound_minute(a.hotel, day.hotel)
        stats["offset"] = offset
        stats["overall_hotel_pct"] = overall_reduction_pct(windows)
        burden = {
            r.room_id: ctl.burden[r.room_id]
            for r in a.rooms
            if r.guest and r.guest.permitted
        }
        return Arm(day.windows, stats, windows, burden, decision_log(ctl.decisions))

    d = arm(Dispatcher)
    if not include_e:  # 2B analiz arayüzü
        return a.windows, *d
    return a.windows, d, arm(ReboundDispatcher)


def comparison_frames(a, d, e, f=None):
    """Sayılar hem karşılaştırma tablosu hem indirmeler için aynı kaynaktan gelir."""
    fields = ("forecast_kw", "gap_kw", "reduction_kw", "hotel_pct", "ac_pct", "hit", "excess_kwh")
    win = d.windows.rename(columns={k: "d_" + k for k in fields}).copy()
    for key in fields:
        win["e_" + key] = e.windows[key]
    win["e_kw"] = e.windows.d_kw
    win["a_hit"] = win.a_kw <= win.target_kw
    records = []
    arms = [("A", None), ("D", d), ("E", e)]
    if f is not None:
        arms.append(("F", f))
        win["f_kw"] = f.windows.d_kw
        for field in fields:
            win["f_" + field] = f.windows[field]
    for code, arm in arms:
        stats = arm.stats if arm else d.stats
        prefix = "d_" if arm else "a_"
        power = arm.power if arm else a
        peak = power.loc[power.mean_kw.idxmax()]
        records.append(
            dict(
                kol=code,
                mean_kw=win[code.lower() + "_kw"].mean(),
                reduction_kw=stats["reduction_kw"] if arm else 0.0,
                hits=stats["hits"] if arm else int(win.a_hit.sum()),
                rebound_kw=stats["rebound_kw"] if arm else 0.0,
                day_kw=peak.mean_kw,
                peak_start_s=int(peak.start_s),
                return_kw=stats[prefix + "return_kw"],
                energy_kwh=stats[prefix + "kwh"],
                violation_c_min=stats[prefix + "violation_c_min"],
                p90_p10_c=stats["p90_p10_c"] if arm else 0.0,
                top_share_pct=stats["top_share_pct"] if arm else None,
                offset_c=stats["offset"],
            )
        )
    return win, pd.DataFrame(records)


def decision_log(entries):
    frame = pd.DataFrame(entries)
    if frame.empty:
        return pd.DataFrame(columns=["room_id", "time_min", "decision", "reason"])
    frame["decision"] = frame.reason.map(
        {"seçildi": "Seçildi", "hazırlık": "Hazırlık"}
    ).fillna("Seçilmedi")
    return frame


def filter_journal(log, *, room_id=None, time_min=None, decision=None, reason=None):
    """Karar günlüğünü bağımlı filtre sırasıyla süz; geçersiz kalan seçimleri None döndür."""
    filtered = log
    resolved = {}
    for key, raw in (
        ("room_id", room_id),
        ("time_min", time_min),
        ("decision", decision),
        ("reason", reason),
    ):
        options = (
            sorted(filtered[key].dropna().unique().tolist())
            if not filtered.empty
            else []
        )
        value = raw if raw in options else None
        resolved[key] = (value, options)
        if value is not None:
            filtered = filtered[filtered[key] == value]
    return filtered, resolved


def change_label(kw):
    return "Güç artışı" if kw < 0 else "Güç azaltımı" if kw > 0 else "Değişim yok"


CSV_SCENARIO_COLUMNS = {
    "room_count": "oda_sayısı",
    "seed": "tohum",
    "rate": "hedef_oranı",
    "bias": "tahmin_sapması",
    "setpoint": "hedef_sıcaklık_c",
    "delta": "müdahale_c",
    "r": "r_k_kw",
    "c": "c_kwh_k",
    "cop": "cop",
    "qi": "iç_kazanç_kw",
    "solar_peak": "güneş_kazancı_kw",
}


def comfort_gaps(result):
    """Dolu odaların tercih sıcaklığına göre dakika farkı (°C)."""
    occupied = [room for room in result.rooms if room.guest is not None]
    prefs = {room.room_id: room.guest.preference_c for room in occupied}
    rows = result.readings[result.readings.room_id.isin(prefs)].copy()
    rows["gap_c"] = rows.end_c - rows.room_id.map(prefs)
    grouped = rows.groupby("time_s", sort=True)["gap_c"]
    minutes = (grouped.mean().index.to_numpy() // 60).astype(int)
    return pd.DataFrame(
        {
            "dakika": minutes,
            "saat": [f"{m // 60:02}:{m % 60:02}" for m in minutes],
            "ortalama_fark_c": grouped.mean().to_numpy(),
            "en_yuksek_fark_c": grouped.max().to_numpy(),
            "konfor_siniri_c": 1.0,
        }
    )


def jury_run(
    room_count,
    profile,
    seed=1,
    rate=0.1,
    bias=False,
    **physics,
):
    """100 odada trafo farkındalıklı F kolunu da çalıştır."""
    if int(room_count) == 1:
        fields = {
            key: physics[key]
            for key in ("setpoint", "delta", "r", "c", "cop", "qi", "solar_peak")
            if key in physics
        }
        frames, rows = laboratory(Config(low=profile[0], high=profile[1], **fields))
        return {"kind": "room", "frames": frames, "rows": rows}

    hotel = scenario(profile, int(room_count), int(seed))
    baseline = simulate(hotel)
    forecast = normal_forecast(hotel, baseline.rooms, baseline.start_states)
    offset = outdoor_bias_c(int(seed)) if bias else 0.0
    load = other_load_kw(hotel, len(baseline.hotel))
    measured = (
        measure(
            hotel,
            baseline.rooms,
            baseline.start_states,
            other=load,
            outdoor_offset_c=offset,
        )
        if bias
        else baseline
    )

    def arm(cls):
        day, ctl = managed(
            hotel,
            measured.rooms,
            measured.start_states,
            forecast,
            rate,
            controller_cls=cls,
            actual_load=load,
            outdoor_offset_c=offset,
        )
        stats, windows = evaluate(measured, day, ctl, forecast)
        stats["peak_min"] = rebound_minute(measured.hotel, day.hotel)
        stats["offset"] = offset
        stats["overall_hotel_pct"] = overall_reduction_pct(windows)
        burden = {
            room.room_id: ctl.burden[room.room_id]
            for room in measured.rooms
            if room.guest and room.guest.permitted
        }
        packed = Arm(day.windows, stats, windows, burden, decision_log(ctl.decisions))
        return day, packed

    d_day, d_arm = arm(Dispatcher)
    e_day, e_arm = arm(ReboundDispatcher)
    comfort = comfort_gaps(e_day).assign(
        klasik_en_yuksek_fark_c=comfort_gaps(d_day)["en_yuksek_fark_c"].to_numpy()
    )
    extra = {}
    if hotel.room_count == 100:
        f_day, f_arm = arm(controller(physics.get("grid", "pik")))
        extra = {"f": f_day, "f_arm": f_arm}
        comfort["f_max_c"] = comfort_gaps(f_day)["en_yuksek_fark_c"]
    return {
        **extra,
        "kind": "hotel",
        "a": measured,
        "d": d_day,
        "e": e_day,
        "d_arm": d_arm,
        "e_arm": e_arm,
        "comfort": comfort,
    }


def csv_bytes(data, scenario=None):
    if scenario:
        if scenario["profile"] == ANTALYA:
            settings = {"hava_profili": "Antalya (VARSAYIM)"}
        else:
            low, high = scenario["profile"]
            settings = {"dış_hava_alt_c": low, "dış_hava_üst_c": high}
        for key, value in scenario.items():
            if key == "profile":
                continue
            settings[CSV_SCENARIO_COLUMNS.get(key, key)] = value
        data = data.assign(**settings)
    return data.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig")
