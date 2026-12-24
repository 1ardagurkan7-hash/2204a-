"""Günlük dengeleme ve eşleştirilmiş deneyler."""

import numpy as np
import pandas as pd

from tek_oda.config import DAY_S, DURATIONS, HOUR, START_S, Config
from tek_oda.controller import AC, advance, control
from tek_oda.physics import next_temperature, weather

__all__ = ["room_step", "run", "run_guarded", "warm_up"]

COLUMNS = ["time_s", "temp_c", "end_c", "outdoor_c", "solar_kw", "setpoint_c",
           "cooling_kw", "power_kw", "instant_kw", "on", "integral_k_min", "age_s"]


def room_step(
    cfg: Config, time_s: int, temp_c: float, ac: AC, setpoint_c: float,
    outdoor_c: float, solar_kw: float,
) -> tuple[float, AC, float, float, float]:
    """Bir adımda oda ve cihaz durumu, ortalama soğutma ve elektrik güçleri."""
    if time_s % cfg.control_s == 0:
        ac = control(ac, temp_c - setpoint_c, cfg)
    instant_kw = ac.q_kw / cfg.cop if ac.on else cfg.standby
    ac, cooling_kw, power_kw = advance(ac, cfg)
    end_c = next_temperature(temp_c, outdoor_c, solar_kw, cooling_kw, cfg)
    return end_c, ac, cooling_kw, power_kw, instant_kw


def _day(cfg: Config, temp: float, ac: AC, duration_s: int, *,
         record: bool = True, guard_c: float | None = None) -> tuple[float, AC, list]:
    times = np.arange(0, DAY_S, cfg.dt_s)  # {s} aralık başlangıçları
    # Dış akışların aralık ortalamasını orta nokta örneğiyle yaklaşık hesapla.
    outdoor, solar = weather((times + cfg.dt_s / 2) / HOUR, cfg)
    rows = []
    released = False
    for t, air, sun in zip(times, outdoor, solar, strict=True):
        in_window = START_S <= t < START_S + duration_s
        if guard_c is not None and in_window and not released and t % cfg.control_s == 0:
            if temp >= guard_c:
                released = True
        active = in_window and not released
        target = cfg.setpoint + (cfg.delta if active else 0)
        end, ac, cooling, power, instant = room_step(cfg, t, temp, ac, target, air, sun)
        if record:
            rows.append((t, temp, end, air, sun, target, cooling, power, instant,
                         ac.on, ac.integral_k_min, ac.age_s))
        temp = end
    return temp, ac, rows


def warm_up(cfg: Config) -> tuple[float, AC]:
    """Önceki günün normal koşusunu deney sayacına katma."""
    initial = AC(age_s=cfg.min_off_s)
    temp, ac, _ = _day(cfg, cfg.setpoint, initial, 0, record=False)
    return temp, ac


def run(cfg: Config, *, initial: tuple[float, AC] | None = None) -> dict[str, pd.DataFrame]:
    """Dengeleme sonundaki değişmez cihaz durumu ve sıcaklığı her kola aktar."""
    temp, ac = warm_up(cfg) if initial is None else initial
    frames = {}
    for name, duration in DURATIONS.items():
        _, _, rows = _day(cfg, temp, ac, duration)
        frames[name] = pd.DataFrame.from_records(rows, columns=COLUMNS)
    return frames


def run_guarded(
    cfg: Config,
    *,
    duration_s: int = DURATIONS["tf"],
    margin_c: float = 0.3,
    comfort_limit_c: float | None = None,
    initial: tuple[float, AC] | None = None,
) -> pd.DataFrame:
    """Konfor üst sınırına margin_c kadar yaklaşıldığında komutu erken kes."""
    if margin_c < 0:
        raise ValueError("Güvenlik payı negatif olamaz")
    limit = cfg.delta if comfort_limit_c is None else comfort_limit_c
    if limit <= 0:
        raise ValueError("Konfor üst sınırı pozitif olmalı")
    temp, ac = warm_up(cfg) if initial is None else initial
    guard_c = cfg.setpoint + limit - margin_c  # {°C} erken sonlandırma eşiği
    _, _, rows = _day(cfg, temp, ac, duration_s, guard_c=guard_c)
    return pd.DataFrame.from_records(rows, columns=COLUMNS)
