from dataclasses import replace

import pytest
from pandas.testing import assert_frame_equal

from tek_oda.config import Config
from tek_oda.experiment import run


@pytest.mark.parametrize(
    "updates",
    [
        pytest.param({"setpoint": "23"}, id="non-numeric"),
        pytest.param({"r": float("nan")}, id="nan"),
        pytest.param({"high": float("inf")}, id="infinite"),
        pytest.param({"min_on_s": True}, id="boolean"),
        pytest.param({"dt_s": 0}, id="zero-physics-step"),
        pytest.param({"min_off_s": -60}, id="negative-minimum-rest"),
        pytest.param({"min_on_s": 180.5}, id="fractional-minimum-runtime"),
        pytest.param({"dt_s": 40}, id="physics-step-does-not-divide-control"),
        pytest.param({"dt_s": 1, "control_s": 16}, id="control-step-misses-command-end"),
        pytest.param({"daylight_start_h": 18, "daylight_end_h": 6}, id="daylight-reversed"),
        pytest.param({"daylight_start_h": -1}, id="sunrise-outside-day"),
        pytest.param({"daylight_end_h": 25}, id="sunset-outside-day"),
        pytest.param({"low": 37, "high": 27}, id="weather-range-reversed"),
        pytest.param({"q_min": 0}, id="zero-on-capacity"),
        pytest.param({"q_min": 3, "q_max": 0.6}, id="capacity-range-reversed"),
        pytest.param({"r": 1.0, "c": 1 / 120}, id="euler-boundary-unstable"),
        pytest.param({"r": 0.5, "c": 0.01}, id="euler-divergent-rc"),
    ],
)
def test_config_rejects_invalid_ranges_types_and_timing(updates):
    with pytest.raises(ValueError):
        Config(**updates)


@pytest.mark.parametrize("field", ["r", "c", "kp", "ti_min", "tau_min", "cop", "band", "delta"])
def test_config_requires_positive_thermal_and_control_parameters(field):
    with pytest.raises(ValueError):
        Config(**{field: 0})


@pytest.mark.parametrize("field", ["qi", "solar_peak", "standby"])
def test_config_rejects_negative_heat_gains_and_standby_power(field):
    with pytest.raises(ValueError):
        Config(**{field: -0.01})


@pytest.mark.parametrize("low, high", [(27, 37), (29, 40)], ids=["27-37", "29-40"])
@pytest.mark.parametrize("dt_s", [60, 10], ids=["60-s", "10-s"])
def test_equal_configurations_reproduce_all_three_runs_exactly(low, high, dt_s):
    config = Config(low=low, high=high, dt_s=dt_s)
    first = run(config)

    repeated = run(replace(config))

    assert first.keys() == repeated.keys() == {"normal", "I", "tf"}
    for case, frame in first.items():
        assert_frame_equal(frame, repeated[case], check_exact=True)
