"""Motor çıktılarından panel verileri. Burada sunum yuvarlaması yapılmaz."""

import numpy as np
import pandas as pd

from otel.config import HotelConfig
from otel.dispatch import FOLLOW, MARGIN, STOP
from otel.paired import evaluate, managed, normal_forecast, outdoor_bias_c
from otel.report import _summary
from otel.simulation import measure, simulate
from tek_oda.config import DURATIONS, MINUTE, START_S, Config
from tek_oda.experiment import run, run_guarded, warm_up
from tek_oda.metrics import compare, energy

ROOM, HOTEL, CONTROL = "Tek Oda", "25 Odalı Otel", "Akıllı Yönetim"
BASE = Config()
DEFAULTS = {
    ROOM: {
        "profile": (BASE.low, BASE.high),
        **{
            field: float(getattr(BASE, field))
            for field in ("setpoint", "delta", "r", "c", "cop", "qi", "solar_peak")
        },
    },
    HOTEL: {"profile": (BASE.low, BASE.high), "seed": 1},
    CONTROL: {"profile": (29, 40), "seed": 1, "rate": 0.10, "bias": False},
}
CASES = {"normal": "Normal", "I": "15 dk (I)", "tf": "60 dk stres", "guard": "Korumalı"}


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
        rows[name] = dict(
            **stats,
            low=min(frame.temp_c.min(), frame.end_c.min()),
            high=max(frame.temp_c.max(), frame.end_c.max()),
            kwh=energy(frame.power_kw, cfg.dt_s),
            release=START_S // MINUTE + int(stats["actual_command_min"]),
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


def calculate(section, profile, seed=1, rate=0.1, bias=False, **physics):
    cfg = Config(low=profile[0], high=profile[1], **physics)
    if section == ROOM:
        return laboratory(cfg)
    hotel = HotelConfig(seed=seed, room=cfg)
    a = simulate(hotel)
    if section == HOTEL:
        return a, _summary(a)
    forecast = normal_forecast(hotel, a.rooms, a.start_states)
    offset = outdoor_bias_c(seed) if bias else 0.0
    load = a.hotel.other_kw.to_numpy()
    if bias:
        a = measure(hotel, a.rooms, a.start_states, other=load, outdoor_offset_c=offset)
    d, ctl = managed(
        hotel,
        a.rooms,
        a.start_states,
        forecast,
        rate,
        actual_load=load,
        outdoor_offset_c=offset,
    )
    stats, windows = evaluate(a, d, ctl, forecast)
    stats["peak_min"] = rebound_minute(a.hotel, d.hotel)
    stats["offset"] = offset
    burden = {
        r.room_id: ctl.burden[r.room_id]
        for r in a.rooms
        if r.guest and r.guest.permitted
    }
    return a.windows, d.windows, stats, windows, burden, decision_log(ctl.decisions)


def decision_log(entries):
    frame = pd.DataFrame(entries)
    if frame.empty:
        return pd.DataFrame(columns=["room_id", "time_min", "decision", "reason"])
    frame["decision"] = frame.reason.map(
        {"seçildi": "Seçildi", "hazırlık": "Hazırlık"}
    ).fillna("Seçilmedi")
    return frame


def change_label(kw):
    return "Güç artışı" if kw < 0 else "Güç azaltımı" if kw > 0 else "Değişim yok"


def csv_bytes(data):
    return data.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig")
