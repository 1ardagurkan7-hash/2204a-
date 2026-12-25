"""Adım ortalamalarından enerji, ısı dengesi ve komut etkisi."""

import numpy as np
import pandas as pd

from tek_oda.config import HOUR, MINUTE, RETURN_S, START_S, Config

__all__ = ["energy", "balance_error", "compare", "compressor_regimes"]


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
    if event.empty:
        return None
    target = cfg.setpoint + cfg.delta
    if event.temp_c.iloc[0] >= target:
        return 0.0
    hits = event[event.end_c >= target]
    if hits.empty:
        return None
    row = hits.iloc[0]
    fraction = (
        0.0
        if row.temp_c >= target
        else (target - row.temp_c) / (row.end_c - row.temp_c)
    )
    return float((row.time_s - START_S + fraction * cfg.dt_s) / MINUTE)


def _effective_stop(case: pd.DataFrame, duration_s: int, cfg: Config) -> int:
    """Erken sonlandırma varsa gerçek komut bitiş zamanını {s} döndür."""
    nominal_stop = START_S + duration_s
    if "setpoint_c" not in case.columns:
        return nominal_stop
    in_window = case[(case.time_s >= START_S) & (case.time_s < nominal_stop)]
    active_rows = in_window[in_window.setpoint_c > cfg.setpoint]
    if active_rows.empty:
        return START_S
    return int(active_rows.time_s.iloc[-1]) + cfg.dt_s


def compare(
    normal: pd.DataFrame,
    case: pd.DataFrame,
    duration_s: int,
    cfg: Config,
    *,
    comfort_limit_c: float | None = None,
) -> dict[str, float | None]:
    """İşaretli fark müdahaleli eksi normaldir. Dönüşte pozitif ve net farkı ayrı hesapla."""
    if not normal.time_s.equals(case.time_s):
        raise ValueError("Karşılaştırma için zaman eksenleri aynı olmalı")
    stop = _effective_stop(case, duration_s, cfg)  # {s} gerçek komut bitiş anı
    active = (case.time_s >= START_S) & (case.time_s < stop)
    after = (case.time_s >= stop) & (case.time_s < stop + RETURN_S)
    window = active | after
    diff = case.power_kw - normal.power_kw
    change = diff[active]
    after_diff = diff[after]
    extra = after_diff.clip(lower=0)

    limit = cfg.delta if comfort_limit_c is None else comfort_limit_c
    upper_c = cfg.setpoint + limit  # {°C} gerçek konfor üst sınırı
    dt_min = cfg.dt_s / MINUTE  # {min}
    win_frame = case[window]
    max_temp_c = float(max(win_frame.temp_c.max(), win_frame.end_c.max()))
    exceed = (win_frame.end_c - upper_c).clip(lower=0)
    viol_min = float((win_frame.end_c > upper_c).sum() * dt_min)
    viol_k_min = float(exceed.sum() * dt_min)

    after_frame = case[after]
    if not after_frame.empty:
        t_release = float(after_frame.temp_c.iloc[0])
        max_after = float(max(after_frame.temp_c.max(), after_frame.end_c.max()))
        post_release_overshoot = max(0.0, max_after - t_release)
    else:
        post_release_overshoot = 0.0

    has_active = not change.empty
    return {
        "actual_command_min": float((stop - START_S) / MINUTE),
        "instant_delta_kw": float((case.instant_kw - normal.instant_kw)[active].iloc[0]) if has_active else 0.0,
        "first_delta_kw": float(change.iloc[0]) if has_active else 0.0,
        "mean_delta_kw": float(change.mean()) if has_active else 0.0,
        "deferred_kwh": float(-energy(change, cfg.dt_s)) if has_active else 0.0,
        "max_reduction_kw": max(0.0, -float(change.min())) if has_active else 0.0,
        "reduced_min": float((change < 0).sum() * dt_min) if has_active else 0.0,
        "peak_extra_kw": float(extra.max()) if not extra.empty else 0.0,
        "extra_kwh": energy(extra, cfg.dt_s),
        "return_net_kwh": energy(after_diff, cfg.dt_s),
        "daily_delta_kwh": energy(diff, cfg.dt_s),
        "max_temp_c": max_temp_c,
        "max_temp_dev_c": max(0.0, max_temp_c - cfg.setpoint),
        "post_release_overshoot_c": post_release_overshoot,
        "comfort_violation_min": viol_min,
        "comfort_violation_k_min": viol_k_min,
        "warming_min": _warming(case[active], cfg),
    }


def compressor_regimes(
    normal: pd.DataFrame,
    case: pd.DataFrame,
    duration_s: int,
    cfg: Config,
    *,
    tol_kw: float = 1e-9,
) -> dict[str, float]:
    """Komut süresinde kompresör davranışını ve dönüşte toparlanma süresini ölç."""
    if not normal.time_s.equals(case.time_s):
        raise ValueError("Karşılaştırma için zaman eksenleri aynı olmalı")
    stop = _effective_stop(case, duration_s, cfg)
    active = (case.time_s >= START_S) & (case.time_s < stop)
    after = (case.time_s >= stop) & (case.time_s < stop + RETURN_S)
    diff = (case.power_kw - normal.power_kw).to_numpy()
    on = case.on.to_numpy()
    dt_min = cfg.dt_s / MINUTE

    act_on = on[active]
    act_diff = diff[active]
    off_min = float((~act_on).sum() * dt_min)
    throttled_min = float((act_on & (act_diff < -tol_kw)).sum() * dt_min)
    unchanged_min = float((act_on & (np.abs(act_diff) <= tol_kw)).sum() * dt_min)
    elevated_min = float((act_on & (act_diff > tol_kw)).sum() * dt_min)

    # Dönüş penceresinde pozitif ek güç çeken toplam süre ve ilk normale dönüş anı
    ret_diff = diff[after]
    recovery_elevated_min = float((ret_diff > tol_kw).sum() * dt_min)
    below_or_equal = np.flatnonzero(ret_diff <= tol_kw)
    # İlk yükseliş sonrası normal güç seviyesine ilk iniş süresi
    pos_indices = np.flatnonzero(ret_diff > tol_kw)
    if len(pos_indices) == 0:
        return_to_normal_min = 0.0
    else:
        first_pos = int(pos_indices[0])
        after_first_pos = below_or_equal[below_or_equal > first_pos]
        if len(after_first_pos) > 0:
            return_to_normal_min = float(after_first_pos[0] * dt_min)
        else:
            return_to_normal_min = float(len(ret_diff) * dt_min)

    return {
        "off_min": off_min,
        "throttled_min": throttled_min,
        "unchanged_min": unchanged_min,
        "elevated_min": elevated_min,
        "recovery_elevated_min": recovery_elevated_min,
        "return_to_normal_min": return_to_normal_min,
    }
