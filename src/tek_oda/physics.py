"""Tek düğümlü oda ve günlük dış koşullar."""

import numpy as np

from tek_oda.config import DAY_H, HOUR, PEAK_H, Config

__all__ = ["weather", "next_temperature"]


def weather(hour: np.ndarray, cfg: Config) -> tuple[np.ndarray, np.ndarray]:
    """Günün saatinden dış hava {°C} ve güneş kazancı {kW} üret."""
    hour = np.asarray(hour) % DAY_H  # {h}
    phase = 2 * np.pi * (hour - PEAK_H) / DAY_H
    outdoor = (cfg.high + cfg.low + (cfg.high - cfg.low) * np.cos(phase)) / 2
    start, end = cfg.daylight_start_h, cfg.daylight_end_h
    daylight = (hour - start) / (end - start)
    sun = np.where((hour > start) & (hour < end), np.sin(np.pi * daylight), 0)
    return outdoor, cfg.solar_peak * sun


def next_temperature(temp: float, outdoor: float, solar: float, q: float,
                     cfg: Config) -> float:
    """İleri Euler. Sıcaklıklar {°C}, güneş ve adım ortalaması soğutma {kW}."""
    net = (outdoor - temp) / cfg.r + cfg.qi + solar - q  # {kW}
    # Sıcaklık artışı {h} × {kW} / {kWh/K} = {K}.
    return temp + (cfg.dt_s / HOUR) * net / cfg.c
