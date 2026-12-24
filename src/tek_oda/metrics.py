"""Adım ortalamalarından enerji, ısı dengesi ve komut etkisi."""

import numpy as np
import pandas as pd

from tek_oda.config import HOUR, MINUTE, RETURN_S, START_S, Config

__all__ = ["energy", "balance_error", "compare"]


def energy(power_kw, dt_s: int) -> float:
    """Eşit süreli güç örneklerini {kW} enerjiye {kWh} çevir."""
    return float(np.sum(np.asarray(power_kw)) * dt_s / HOUR)


def balance_error(frame: pd.DataFrame, cfg: Config) -> float:
    """Isıl artığın toplam mutlak enerji alışverişine oranı {1}."""
    wall = (frame.outdoor_c - frame.temp_c) / cfg.r
    net = wall + cfg.qi + frame.solar_kw - frame.cooling_kw
    gross = abs(wall) + abs(cfg.qi) + abs(frame.solar_kw) + abs(frame.cooling_kw)
    scale = energy(gross, cfg.dt_s)
    if scale == 0:
        raise ValueError("Isı alışverişi yokken bağıl hata tanımsız")
    stored = cfg.c * (frame.end_c.iloc[-1] - frame.temp_c.iloc[0])  # {kWh} ısıl
    return abs(stored - energy(net, cfg.dt_s)) / scale


def _warming(event: pd.DataFrame, cfg: Config) -> float | None:
    """Komut sırasında hedefe ilk erişim. Son adımın bitişi dahildir."""
    target = cfg.setpoint + cfg.delta
    if event.temp_c.iloc[0] >= target:
        return 0.0
    hits = event[event.end_c >= target]
    if hits.empty:
        return None
    row = hits.iloc[0]
    fraction = (target - row.temp_c) / (row.end_c - row.temp_c)
    return float((row.time_s - START_S + fraction * cfg.dt_s) / MINUTE)


def compare(normal: pd.DataFrame, case: pd.DataFrame, duration_s: int,
            cfg: Config) -> dict[str, float | None]:
    """İşaretli fark müdahaleli eksi normaldir. Dönüşte yalnız fazlayı topla."""
    if not normal.time_s.equals(case.time_s):
        raise ValueError("Karşılaştırma için zaman eksenleri aynı olmalı")
    stop = START_S + duration_s  # {s} komutun bittiği an
    active = (case.time_s >= START_S) & (case.time_s < stop)
    after = (case.time_s >= stop) & (case.time_s < stop + RETURN_S)
    diff = case.power_kw - normal.power_kw
    change = diff[active]
    extra = diff[after].clip(lower=0)
    return {
        "instant_delta_kw": float((case.instant_kw - normal.instant_kw)[active].iloc[0]),
        "first_delta_kw": float(change.iloc[0]),
        "mean_delta_kw": float(change.mean()),
        "max_reduction_kw": max(0.0, -float(change.min())),
        "reduced_min": float((change < 0).sum() * cfg.dt_s / MINUTE),
        "peak_extra_kw": float(extra.max()),
        "extra_kwh": energy(extra, cfg.dt_s),
        "warming_min": _warming(case[active], cfg),
    }
