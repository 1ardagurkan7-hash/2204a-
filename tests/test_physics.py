from dataclasses import replace
from math import exp

import numpy as np
import pytest
from numpy.testing import assert_allclose

from tek_oda.config import Config
from tek_oda.physics import next_temperature, weather


@pytest.mark.parametrize(
    "low, high",
    [(27, 37), (29, 40)],
    ids=["27-37", "29-40"],
)
def test_outdoor_temperature_matches_daily_extrema_and_phase(low, high):
    config = replace(Config(), low=low, high=high)
    hours = np.array([3, 9, 15, 21])
    midpoint = (low + high) / 2

    outdoor, _ = weather(hours, config)

    assert_allclose(outdoor, [low, midpoint, high, midpoint], atol=1e-12, rtol=0)


def test_solar_gain_is_zero_at_night_and_peaks_midway_through_daylight():
    config = Config()
    sunrise = config.daylight_start_h
    sunset = config.daylight_end_h
    midday = (sunrise + sunset) / 2
    hours = np.array([0, sunrise, (sunrise + midday) / 2, midday, sunset, 23])

    _, solar = weather(hours, config)

    assert_allclose(
        solar,
        [0, 0, config.solar_peak / np.sqrt(2), config.solar_peak, 0, 0],
        atol=1e-12,
        rtol=0,
    )


@pytest.mark.parametrize("dt_s", [60, 10])
@pytest.mark.parametrize("cooling_kw", [0, 3], ids=["warming", "cooling"])
def test_room_temperature_step_uses_net_thermal_power_and_hours(dt_s, cooling_kw):
    config = replace(Config(), dt_s=dt_s)
    room_c = config.setpoint
    outdoor_c = config.high

    result = next_temperature(room_c, outdoor_c, config.solar_peak, cooling_kw, config)

    # İçerisi 23 °C, dışarısı 37 °C iken iletim kazancı 0,56 kW.
    net_kw = 0.56 + config.qi + config.solar_peak - cooling_kw
    assert result == pytest.approx(room_c + net_kw * (dt_s / 3600) / config.c, abs=1e-12, rel=0)


def test_room_temperature_approaches_analytical_reference_under_constant_heat_gains():
    base = Config()
    duration_h = 24
    equilibrium_c = base.high + base.r * base.qi
    analytical_c = equilibrium_c + (base.setpoint - equilibrium_c) * exp(
        -duration_h / (base.r * base.c)
    )
    errors_c = []

    for dt_s in (60, 10):
        config = replace(base, dt_s=dt_s)
        temp_c = config.setpoint
        for _ in range(duration_h * 3600 // dt_s):
            temp_c = next_temperature(temp_c, config.high, 0, 0, config)
        errors_c.append(abs(temp_c - analytical_c))

    coarse_error_c, fine_error_c = errors_c
    assert fine_error_c < coarse_error_c < 0.05
