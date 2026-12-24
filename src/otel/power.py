"""Klima dışı yük, otel sayaçları ve sabit güç pencereleri."""

import numpy as np
import pandas as pd

from otel.config import WINDOW_MIN, HotelConfig
from tek_oda.config import HOUR, MINUTE

__all__ = ["other_load_kw", "hotel_power"]


def other_load_kw(cfg: HotelConfig, samples: int) -> np.ndarray:
    """Ölçüm dakikaları için bağımsız ve tohumlu bağıl yük sapması {1}."""
    load_seed = np.random.SeedSequence(cfg.seed, spawn_key=(2,))
    noise = np.random.default_rng(load_seed).uniform(-cfg.load_noise, cfg.load_noise, samples)
    return cfg.base_load_kw * (1 + noise)


def hotel_power(
    time_s: np.ndarray, outdoor_c: np.ndarray, readings: pd.DataFrame, cfg: HotelConfig, *, other=None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Dakikalık güç {kW}, sayaç {kWh} ve sabit 15 dk pencereleri."""
    grouped = readings.groupby("time_s", sort=False)
    ac_kw = grouped.power_kw.sum().reindex(time_s).to_numpy()
    other_kw = other_load_kw(cfg, time_s.size) if other is None else other
    total_kw = ac_kw + other_kw
    step_h = MINUTE / HOUR
    minute = pd.DataFrame({
        "time_s": time_s,
        "outdoor_c": outdoor_c,
        "ac_kw": ac_kw,
        "other_kw": other_kw,
        "total_kw": total_kw,
        "running_compressors": grouped.on.sum().reindex(time_s).to_numpy(),
        "cumulative_kwh": np.cumsum(total_kw * step_h),
    })
    windows = pd.DataFrame({
        "start_s": time_s[::WINDOW_MIN],
        "end_s": time_s[::WINDOW_MIN] + WINDOW_MIN * MINUTE,
        "mean_kw": total_kw.reshape(-1, WINDOW_MIN).mean(axis=1),
    })
    return minute, windows
