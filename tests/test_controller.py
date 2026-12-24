from dataclasses import replace
from math import exp

import pytest

from tek_oda.config import Config
from tek_oda.controller import AC, advance, control


def test_off_compressor_starts_at_upper_band_only_after_minimum_rest():
    config = Config()
    waiting = AC(age_s=config.min_off_s - config.dt_s)
    ready, _, _ = advance(waiting, config)

    assert not control(waiting, config.band, config).on
    assert not control(ready, config.band / 2, config).on

    started = control(ready, config.band, config)
    assert started.on
    assert started.age_s == 0
    assert started.q_kw == config.q_min


def test_running_compressor_stops_at_lower_band_only_after_minimum_run_time():
    config = Config()
    running = AC(
        on=True,
        age_s=config.min_on_s - config.dt_s,
        q_kw=config.q_min,
        target_kw=config.q_min,
    )
    ready, _, _ = advance(running, config)

    assert control(running, -config.band, config).on
    assert control(ready, -config.band / 2, config).on

    stopped = control(ready, -config.band, config)
    assert not stopped.on
    assert stopped.age_s == 0
    assert stopped.q_kw == stopped.target_kw == 0


def test_running_compressor_stays_on_below_lower_band_if_pi_needs_more_than_minimum():
    config = Config()
    integral_k_min = (config.q_max / config.kp + config.band) * config.ti_min
    running = AC(
        integral_k_min=integral_k_min,
        on=True,
        age_s=config.min_on_s,
        q_kw=config.q_max,
        target_kw=config.q_max,
    )

    updated = control(running, -config.band, config)

    assert updated.on
    assert updated.target_kw == config.q_max


@pytest.mark.parametrize("dt_s", [60, 10])
def test_pi_uses_previous_integral_and_accumulates_in_control_minutes(dt_s):
    config = replace(Config(), dt_s=dt_s)
    error = config.band
    integral_k_min = config.band * config.ti_min
    running = AC(on=True, q_kw=config.q_min, integral_k_min=integral_k_min)

    updated = control(running, error, config)

    assert updated.target_kw == pytest.approx(config.kp * 2 * config.band)
    assert updated.integral_k_min == pytest.approx(
        integral_k_min + error * config.control_s / 60
    )


@pytest.mark.parametrize("limit", ["upper", "lower"])
def test_anti_windup_stops_accumulation_into_capacity_limit_and_allows_unwinding(limit):
    config = Config()
    error_k = config.band / 2
    if limit == "upper":
        integral_k_min = (config.q_max / config.kp + config.band) * config.ti_min
        target_kw = config.q_max
    else:
        error_k = -error_k
        integral_k_min = (config.q_min / config.kp - config.band) * config.ti_min
        target_kw = config.q_min
    running = AC(on=True, q_kw=target_kw, integral_k_min=integral_k_min)

    saturated = control(running, error_k, config)
    unwinding = control(running, -error_k, config)

    assert saturated.target_kw == target_kw
    assert saturated.integral_k_min == integral_k_min
    assert unwinding.integral_k_min == pytest.approx(
        integral_k_min - error_k * config.control_s / 60
    )


def test_pi_integral_stays_frozen_while_compressor_is_locked_off():
    config = Config()
    integral_k_min = config.band * config.ti_min
    waiting = AC(integral_k_min=integral_k_min)

    assert control(waiting, config.q_max / config.kp, config) == waiting


@pytest.mark.parametrize("dt_s", [60, 10])
def test_capacity_and_electric_power_follow_analytical_inverter_response(dt_s):
    config = replace(Config(), dt_s=dt_s)
    running = AC(on=True, q_kw=config.q_min, target_kw=config.q_max)
    time_in_tau = config.dt_s / (60 * config.tau_min)
    decay = exp(-time_in_tau)
    drop_kw = config.q_max - config.q_min

    updated, mean_cooling_kw, mean_power_kw = advance(running, config)

    assert updated.age_s == config.dt_s
    assert updated.q_kw == pytest.approx(config.q_max - drop_kw * decay, abs=1e-12, rel=0)
    expected_mean_kw = config.q_max - drop_kw * (1 - decay) / time_in_tau
    assert mean_cooling_kw == pytest.approx(expected_mean_kw, abs=1e-12, rel=0)
    assert mean_power_kw == pytest.approx(expected_mean_kw / config.cop, abs=1e-12, rel=0)
    assert config.q_min < mean_cooling_kw < updated.q_kw < config.q_max


def test_stopped_compressor_uses_standby_power_and_no_cooling():
    config = Config()

    updated, cooling_kw, power_kw = advance(AC(), config)

    assert not updated.on
    assert cooling_kw == 0
    assert power_kw == config.standby
