"""Ortak saatte 24 saat dengeleme ve normal ölçüm."""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from otel.config import WINDOW_MIN, HotelConfig
from otel.power import hotel_power
from otel.rooms import Room, RoomState, generate_rooms
from tek_oda.config import DAY_S, HOUR, MINUTE
from tek_oda.controller import AC
from tek_oda.experiment import room_step
from tek_oda.physics import next_temperature, weather

__all__ = ["HotelResult", "simulate"]


@dataclass(frozen=True, slots=True)
class HotelResult:
    config: HotelConfig
    rooms: tuple[Room, ...]
    start_states: tuple[RoomState, ...]
    end_states: tuple[RoomState, ...]
    readings: pd.DataFrame
    hotel: pd.DataFrame
    windows: pd.DataFrame


def _step(room: Room, state: RoomState, t: int, air: float, sun: float, offset=0.0):
    if room.guest is None:
        # Boş odada klima beslemesi kesik. Oda iletim ve güneşle evrilir.
        temp_c = next_temperature(state.temp_c, air, sun, 0.0, room.physics)
        ac = AC(age_s=state.ac.age_s + room.physics.dt_s)
        return RoomState(temp_c, ac), 0.0, 0.0, 0.0
    temp_c, ac, cooling, power, instant = room_step(
        room.physics, t, state.temp_c, state.ac, room.guest.preference_c + offset, air, sun,
    )
    return RoomState(temp_c, ac), cooling, power, instant


def _day(rooms, initial, times, outdoor, solar, *, record: bool, dispatcher=None, other=None):
    states = list(initial)
    rows = []
    step_h = MINUTE / HOUR
    cumulative = [0.0] * len(rooms)
    measured = []
    for minute, (t, air, sun) in enumerate(zip(times, outdoor, solar, strict=True)):
        active = ()
        if dispatcher is not None:
            if minute % WINDOW_MIN == 0:
                measured = []
            active = dispatcher.tick(minute, rooms, states, tuple(measured))
            total = other[minute]  # Yalnız karar verildikten sonra ölçüme katılır.
        for i, room in enumerate(rooms):
            prev = states[i]
            offset = room.physics.delta if room.room_id in active else 0.0
            state, cooling, power, instant = _step(room, prev, t, air, sun, offset)
            if dispatcher is not None:
                total += power
            states[i] = state
            if record:
                cumulative[i] += power * step_h
                rows.append((
                    t, room.room_id, prev.temp_c, state.temp_c,
                    room.guest.preference_c + offset if room.guest else None,
                    state.ac.on, state.ac.integral_k_min, state.ac.age_s,
                    state.ac.q_kw, state.ac.target_kw, cooling, power, instant, cumulative[i],
                ))
        if dispatcher is not None:
            measured.append(total)
    return tuple(states), rows


def climate(times, cfg):
    """Dakika ortasında hava ve oda güneş kazancı. Antalya sentetiktir."""
    hours = (times + MINUTE / 2) / HOUR
    if not cfg.antalya:
        return weather(hours, cfg.room)
    # VARSAYIM · docs/parametreler.md, saat başları ve ertesi gece yarısı.
    air = [29, 28, 28, 27, 27, 26, 26, 27, 28, 30, 32, 33, 34,
           35, 36, 36, 35, 34, 33, 32, 31, 30, 30, 29, 29]
    gain = [0, 0, 0, 0, 0, 0, 0, .10, .32, .53, .72, .88, .97,
            1, .92, .78, .56, .33, .14, .03, 0, 0, 0, 0, 0]
    return np.interp(hours, range(25), air), cfg.room.solar_peak * np.interp(hours, range(25), gain)


def simulate(cfg: HotelConfig) -> HotelResult:
    """Aynı odaları iki tam gün yürüt, yalnız ikinci günün sayaçlarını tut."""
    rooms = generate_rooms(cfg)
    times = np.arange(0, DAY_S, MINUTE)
    air, solar = climate(times, cfg)
    initial = tuple(RoomState(r.initial_c, AC(age_s=r.physics.min_off_s)) for r in rooms)
    start, _ = _day(rooms, initial, times, air, solar, record=False)
    return measure(cfg, rooms, start)


def measure(
    cfg, rooms, start, *, dispatcher=None, other=None, outdoor_offset_c: float = 0.0,
) -> HotelResult:
    """Ortak başlangıçtan bir ölçüm günü. Her çağrı kendi durumlarını oluşturur."""
    times = np.arange(0, DAY_S, MINUTE)
    air, solar = climate(times, cfg)
    if outdoor_offset_c:
        air = air + outdoor_offset_c
    end, rows = _day(rooms, start, times, air, solar, record=True,
                     dispatcher=dispatcher, other=other)
    readings = pd.DataFrame.from_records(rows, columns=[
        "time_s", "room_id", "temp_c", "end_c", "setpoint_c", "on", "integral_k_min",
        "age_s", "capacity_end_kw", "capacity_target_kw", "cooling_kw", "power_kw",
        "instant_kw", "cumulative_kwh",
    ])
    hotel, windows = hotel_power(times, air, readings, cfg, other=other)
    return HotelResult(cfg, rooms, start, end, readings, hotel, windows)
