from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from tek_oda.config import Config
from tek_oda.metrics import balance_error, compare, energy


@pytest.mark.parametrize("dt_s", [60, 10])
def test_meter_accumulates_three_kwh_at_twelve_kw_for_fifteen_minutes(dt_s):
    power_kw = np.full(15 * 60 // dt_s, 12)

    assert energy(power_kw, dt_s) == 3


def test_balance_error_uses_gross_thermal_exchange_when_net_heat_is_zero():
    config = Config()
    frame = pd.DataFrame(
        {
            "outdoor_c": [config.setpoint],
            "temp_c": [config.setpoint],
            "end_c": [config.setpoint + config.band],
            "solar_kw": [0],
            "cooling_kw": [config.qi],
        }
    )
    storage_error_kwh = config.c * config.band
    exchange_kwh = 2 * config.qi * config.dt_s / 3600

    assert balance_error(frame, config) == pytest.approx(storage_error_kwh / exchange_kwh)


def test_balance_error_is_undefined_when_all_heat_flows_are_zero():
    config = replace(Config(), qi=0)
    frame = pd.DataFrame(
        {
            "outdoor_c": [config.setpoint],
            "temp_c": [config.setpoint],
            "end_c": [config.setpoint],
            "solar_kw": [0],
            "cooling_kw": [0],
        }
    )

    with pytest.raises(ValueError):
        balance_error(frame, config)


@pytest.fixture
def paired_power_samples():
    config = Config()
    start_s, duration_s = 14 * 3600, 15 * 60
    midpoint_kw = (config.q_min + config.q_max) / (2 * config.cop)
    normal = pd.DataFrame(
        {
            "time_s": np.arange(0, 24 * 3600, config.dt_s),
            "temp_c": config.setpoint,
            "end_c": config.setpoint,
            "power_kw": midpoint_kw,
            "instant_kw": midpoint_kw,
        }
    ).set_index("time_s", drop=False)
    return config, start_s, duration_s, normal, normal.copy()


def test_power_comparison_uses_matched_samples_in_half_open_event_and_recovery(paired_power_samples):
    config, start_s, duration_s, normal, case = paired_power_samples
    stop_s = start_s + duration_s
    recovery_end_s = stop_s + 120 * 60
    midpoint_kw = normal.loc[start_s, "power_kw"]
    minimum_kw = config.q_min / config.cop
    maximum_kw = config.q_max / config.cop
    small_extra_kw = (maximum_kw - midpoint_kw) / 2
    case.loc[start_s, "power_kw"] = minimum_kw
    case.loc[start_s + config.dt_s, "power_kw"] = maximum_kw
    case.loc[stop_s, "power_kw"] += small_extra_kw
    case.loc[stop_s + config.dt_s, "power_kw"] = minimum_kw
    case.loc[recovery_end_s - config.dt_s, "power_kw"] += small_extra_kw / 2
    case.loc[recovery_end_s, "power_kw"] = maximum_kw

    details = compare(normal, case, duration_s, config)

    assert details["instant_delta_kw"] == 0
    assert details["first_delta_kw"] == pytest.approx(minimum_kw - midpoint_kw)
    event_net_kw = minimum_kw + maximum_kw - 2 * midpoint_kw
    assert details["mean_delta_kw"] == pytest.approx(event_net_kw * config.dt_s / duration_s)
    assert details["max_reduction_kw"] == pytest.approx(midpoint_kw - minimum_kw)
    assert details["reduced_min"] == config.dt_s / 60
    assert details["peak_extra_kw"] == pytest.approx(small_extra_kw)
    assert details["extra_kwh"] == pytest.approx(1.5 * small_extra_kw * config.dt_s / 3600)


@pytest.mark.parametrize(
    "crossing, expected_min",
    [("at-start", 0), ("within-first-step", 0.5), ("at-end", 15), ("unreached", None)],
)
def test_warming_duration_is_first_target_hit_during_command(
    paired_power_samples, crossing, expected_min
):
    config, start_s, duration_s, normal, case = paired_power_samples
    target_c = config.setpoint + config.delta
    if crossing == "at-start":
        case.loc[start_s, ["temp_c", "end_c"]] = target_c
    elif crossing == "within-first-step":
        case.loc[start_s, "end_c"] = target_c + config.delta
    elif crossing == "at-end":
        last_step_s = start_s + duration_s - config.dt_s
        case.loc[last_step_s, "end_c"] = target_c

    details = compare(normal, case, duration_s, config)

    assert details["warming_min"] == expected_min


def test_power_comparison_requires_identical_timestamps(paired_power_samples):
    config, _, duration_s, normal, case = paired_power_samples
    case["time_s"] += config.dt_s

    with pytest.raises(ValueError):
        compare(normal, case, duration_s, config)
