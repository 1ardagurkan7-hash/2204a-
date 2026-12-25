"""A ile D veya E için eşleştirilmiş günler ve olay ölçümleri."""

from dataclasses import replace
from math import ceil

import numpy as np
import pandas as pd

from otel.config import HotelConfig, WINDOW_MIN as W
from otel.dispatch import COMFORT, Dispatcher, FOLLOW, REST, RETURNS, START, STOP
from otel.power import other_load_kw
from otel.simulation import climate, measure
from tek_oda.config import DAY_S, HOUR, MINUTE


def outdoor_bias_c(seed: int, limit_c: float = 1.0) -> float:
    """Ölçüm günü için tohumlu dış hava tahmin sapması {°C}, U(-limit, +limit)."""
    weather_seed = np.random.SeedSequence(seed, spawn_key=(3,))
    return float(np.random.default_rng(weather_seed).uniform(-limit_c, limit_c))


def normal_forecast(cfg, rooms, initial):
    quiet = replace(cfg, load_noise=0.0)
    predicted = measure(quiet, rooms, initial)
    return dict(zip(predicted.windows.start_s // MINUTE, predicted.windows.mean_kw, strict=True))


def managed(
    cfg: HotelConfig,
    rooms,
    initial,
    normal_kw,
    rate,
    *,
    actual_load=None,
    controller_cls=Dispatcher,
    outdoor_offset_c: float = 0.0,
):
    times = np.arange(0, DAY_S, MINUTE)
    air, sun = climate(times, cfg)
    controller = controller_cls(rate, normal_kw, cfg.base_load_kw, air, sun)
    if actual_load is None:
        actual_load = other_load_kw(cfg, len(times))
    if len(actual_load) != len(times) or not np.isfinite(actual_load).all():
        raise ValueError("Ölçüm günü için eksiksiz bir yük dizisi gerekli")
    result = measure(
        cfg, rooms, initial, dispatcher=controller, other=actual_load,
        outdoor_offset_c=outdoor_offset_c,
    )
    return result, controller


def percent(diff, reference):
    return 100 * diff / reference if reference else None


def fairness(loads, minutes):
    if len(loads) == 0:
        return dict(p90_p10_c=None, top_share_pct=None, burden_c_min=0, selected_rooms=0)
    normalized = np.array(loads) / minutes
    p10, p90 = np.percentile(normalized, [10, 90])
    top = ceil(len(loads) / 10)
    return dict(p90_p10_c=p90 - p10, top_share_pct=percent(sum(sorted(loads)[-top:]), sum(loads)),
                burden_c_min=sum(loads), selected_rooms=np.count_nonzero(loads))


def comfort(result):
    rows = result.readings
    preferences = {r.room_id: r.guest.preference_c for r in result.rooms if r.guest}
    delta = rows.end_c - rows.room_id.map(preferences)
    return delta.abs().sum(), (delta - COMFORT).clip(lower=0).sum()


def recovery(a, d):
    diff = (d.total_kw - a.total_kw).iloc[STOP:FOLLOW]
    return max(0, diff.max())


def evaluate(a, d, ctl, normal_kw):
    """Sabit pencereyi aynı saatlerdeki A ölçümüyle karşılaştır."""
    windows = []
    decisions = {row["window_min"]: row for row in ctl.estimates}
    for start in range(START, STOP, W):
        span = slice(start, start + W)
        base = a.hotel.iloc[span]
        managed_day = d.hotel.iloc[span]
        av, dv = base.total_kw.mean(), managed_day.total_kw.mean()
        target = ctl.targets[start]
        final = decisions[start]
        windows.append(dict(
            window_min=start, target_kw=target, normal_kw=normal_kw[start],
            forecast_kw=final["forecast_kw"], gap_kw=final["gap_kw"],
            a_kw=av, d_kw=dv, reduction_kw=av - dv,
            hotel_pct=percent(av - dv, av),
            ac_pct=percent(base.ac_kw.mean() - managed_day.ac_kw.mean(), base.ac_kw.mean()),
            forecast_error_kw=normal_kw[start] - av, hit=dv <= target,
            excess_kwh=max(0, dv - target) * W * MINUTE / HOUR,
        ))
    win = pd.DataFrame(windows)
    eligible = [r.room_id for r in a.rooms if r.guest and r.guest.permitted]
    for cmd in ctl.commands:
        end = cmd["end_min"]
        after = d.readings[(d.readings.room_id == cmd["room_id"])
                           & (d.readings.time_s >= end * MINUTE)
                           & (d.readings.time_s < (end + REST) * MINUTE)]
        cmd["overshoot_c"] = max(0, after.end_c.max() - cmd["release_c"])
    summary = dict(
        hits=int(win.hit.sum()), excess_kwh=win.excess_kwh.sum(),
        normal_mae_kw=win.forecast_error_kw.abs().mean(),
        reduction_kw=win.reduction_kw.mean(), hotel_pct=win.hotel_pct.mean(),
        ac_pct=win.ac_pct.mean(), rebound_kw=recovery(a.hotel, d.hotel),
        max_overshoot_c=max((c["overshoot_c"] for c in ctl.commands), default=0),
        **fairness([ctl.burden[rid] for rid in eligible], len(d.hotel)),
    )
    for label, result in (("a", a), ("d", d)):
        power = result.windows.mean_kw
        summary[label + "_event_kw"] = power.iloc[START // W:STOP // W].max()
        summary[label + "_day_kw"] = power.max()
        summary[label + "_return_kw"] = power.iloc[STOP // W:FOLLOW // W].max()
        summary[label + "_kwh"] = result.hotel.cumulative_kwh.iloc[-1]
        summary[label + "_deviation_c_min"], summary[label + "_violation_c_min"] = comfort(result)
    for end in RETURNS:
        summary[f"returned_{end}"] = sum(
            c["planned_min"] == c["end_min"] == end for c in ctl.commands
        )
    return summary, win
