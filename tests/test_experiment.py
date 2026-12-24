from dataclasses import replace
from itertools import groupby
from math import fsum

import numpy as np
import pytest
from numpy.testing import assert_allclose, assert_array_equal
from pandas.testing import assert_frame_equal

from tek_oda.config import Config
from tek_oda.controller import AC, control
from tek_oda.experiment import run, warm_up
from tek_oda.metrics import balance_error, energy


DAY_SECONDS = 24 * 3600
COMMAND_START_S = 14 * 3600
COMMAND_SECONDS = {"normal": 0, "I": 15 * 60, "tf": 60 * 60}


@pytest.fixture(scope="module", params=[(27, 37), (29, 40)], ids=["27-37", "29-40"])
def matched_runs(request):
    low, high = request.param
    coarse = replace(Config(), low=low, high=high, dt_s=60)
    fine = replace(coarse, dt_s=10)
    return (coarse, run(coarse)), (fine, run(fine))


@pytest.fixture(params=[0, 1], ids=["60-s", "10-s"])
def configured_runs(request, matched_runs):
    return matched_runs[request.param]


@pytest.fixture(scope="module")
def common_initial_runs(matched_runs):
    (coarse_config, coarse), (fine_config, _) = matched_runs
    initial = warm_up(coarse_config)
    return (coarse_config, coarse), (fine_config, run(fine_config, initial=initial))


@pytest.fixture(params=["independent-warm-up", "common-initial-state"])
def step_comparison(request, matched_runs):
    if request.param == "independent-warm-up":
        return matched_runs
    return request.getfixturevalue("common_initial_runs")


@pytest.fixture(params=COMMAND_SECONDS)
def case_name(request):
    return request.param


def test_case_uses_correct_command_and_full_day_grid(configured_runs, case_name):
    config, runs = configured_runs
    assert runs.keys() == COMMAND_SECONDS.keys()
    frame = runs[case_name]
    time_s = frame["time_s"].to_numpy()

    assert_array_equal(time_s, np.arange(0, DAY_SECONDS, config.dt_s))
    in_case = (time_s >= COMMAND_START_S) & (
        time_s < COMMAND_START_S + COMMAND_SECONDS[case_name]
    )
    assert_array_equal(frame["setpoint_c"], config.setpoint + config.delta * in_case)
    assert_allclose(frame["temp_c"].iloc[1:], frame["end_c"].iloc[:-1], atol=1e-12, rtol=0)


def test_warm_up_is_a_full_normal_day_from_the_documented_seed(configured_runs):
    config, _ = configured_runs
    seed = (config.setpoint, AC(age_s=config.min_off_s))
    seed_day = run(config, initial=seed)["normal"]
    first, last = seed_day.iloc[0], seed_day.iloc[-1]
    warmed_temp, warmed_ac = warm_up(config)

    assert first["temp_c"] == config.setpoint
    assert first["integral_k_min"] == 0
    assert not first["on"]
    assert first["age_s"] == config.min_off_s + config.dt_s
    assert warmed_temp == last["end_c"]
    assert warmed_ac.on == last["on"]
    assert warmed_ac.age_s == last["age_s"]
    assert warmed_ac.integral_k_min == last["integral_k_min"]


def test_each_case_starts_from_the_unmodified_warm_up_state(configured_runs, case_name):
    config, runs = configured_runs
    warmed_temp, warmed_ac = warm_up(config)
    first = runs[case_name].iloc[0]
    first_ac = control(warmed_ac, warmed_temp - config.setpoint, config)
    instant_kw = first_ac.q_kw / config.cop if first_ac.on else config.standby

    assert first["temp_c"] == warmed_temp
    assert first["on"] == first_ac.on
    assert first["age_s"] == first_ac.age_s + config.dt_s
    assert first["integral_k_min"] == first_ac.integral_k_min
    assert first["instant_kw"] == instant_kw


def test_common_initial_state_matches_between_physics_steps(common_initial_runs, case_name):
    (coarse_config, coarse), (fine_config, fine) = common_initial_runs
    coarse_first, fine_first = coarse[case_name].iloc[0], fine[case_name].iloc[0]

    for column in ["temp_c", "on", "integral_k_min", "instant_kw"]:
        assert coarse_first[column] == fine_first[column]
    assert coarse_first["age_s"] - coarse_config.dt_s == fine_first["age_s"] - fine_config.dt_s


@pytest.mark.parametrize("intervention", ["I", "tf"])
def test_intervention_matches_normal_before_command_and_keeps_same_weather(
    configured_runs, intervention
):
    _, runs = configured_runs
    normal, case = runs["normal"], runs[intervention]
    before_command = normal["time_s"] < COMMAND_START_S
    weather_columns = ["time_s", "outdoor_c", "solar_kw"]

    assert_frame_equal(normal.loc[before_command], case.loc[before_command], check_exact=True)
    assert_frame_equal(normal[weather_columns], case[weather_columns], check_exact=True)


def test_thermal_energy_balance_passes_in_each_run(configured_runs, case_name):
    config, runs = configured_runs
    frame = runs[case_name]
    step_h = config.dt_s / 3600
    conduction = (frame["outdoor_c"] - frame["temp_c"]) / config.r
    inflow = conduction + config.qi + frame["solar_kw"]
    thermal_flow = conduction.abs() + abs(config.qi) + frame["solar_kw"].abs() + frame[
        "cooling_kw"
    ].abs()
    stored_kwh = config.c * (frame["end_c"].iloc[-1] - frame["temp_c"].iloc[0])
    net_kwh = fsum(inflow - frame["cooling_kw"]) * step_h
    reference_kwh = fsum(thermal_flow) * step_h
    relative_error = abs(stored_kwh - net_kwh) / reference_kwh

    assert relative_error < 0.001
    assert balance_error(frame, config) == pytest.approx(relative_error, abs=1e-12)


def test_electricity_follows_cop_or_standby_and_output_obeys_capacity(
    configured_runs, case_name
):
    config, runs = configured_runs
    frame = runs[case_name]
    on = frame["on"].to_numpy()
    cooling_kw = frame["cooling_kw"].to_numpy()
    power_kw = frame["power_kw"].to_numpy()

    assert np.all(cooling_kw[~on] == 0)
    assert np.all(cooling_kw[on] >= config.q_min - 1e-12)
    assert np.all(cooling_kw[on] <= config.q_max + 1e-12)
    assert_allclose(power_kw, np.where(on, cooling_kw / config.cop, config.standby))


def test_compressor_dwell_times_hold_within_each_run(configured_runs, case_name):
    config, runs = configured_runs
    frame = runs[case_name]
    on = frame["on"].to_numpy()
    age_s = frame["age_s"].to_numpy()
    transitions = np.flatnonzero(on[1:] != on[:-1]) + 1
    # İlk ve son çevrimlerin bir bölümü gözlem penceresinin dışında kalabilir.
    completed_stints = [(state, len(list(steps))) for state, steps in groupby(on)][1:-1]

    assert transitions.size > 0
    assert_array_equal(age_s[transitions], config.dt_s)
    for state, count in completed_stints:
        assert count * config.dt_s >= (config.min_on_s if state else config.min_off_s)


def test_temperature_step_convergence_includes_final_room_temperature(step_comparison, case_name):
    (coarse_config, coarse), (fine_config, fine) = step_comparison
    coarse_frame, fine_frame = coarse[case_name], fine[case_name]
    stride = coarse_config.dt_s // fine_config.dt_s
    aligned_fine = fine_frame.iloc[::stride]
    assert_array_equal(coarse_frame["time_s"], aligned_fine["time_s"])

    max_diff_c = max(
        np.max(np.abs(coarse_frame["temp_c"].to_numpy() - aligned_fine["temp_c"].to_numpy())),
        abs(coarse_frame["end_c"].iloc[-1] - fine_frame["end_c"].iloc[-1]),
    )
    assert max_diff_c < 0.05


def test_daily_electrical_energy_converges_between_physics_steps(step_comparison, case_name):
    (coarse_config, coarse), (fine_config, fine) = step_comparison
    coarse_power, fine_power = coarse[case_name]["power_kw"], fine[case_name]["power_kw"]

    coarse_kwh = fsum(coarse_power) * coarse_config.dt_s / 3600
    fine_kwh = fsum(fine_power) * fine_config.dt_s / 3600

    assert energy(coarse_power, coarse_config.dt_s) == pytest.approx(coarse_kwh)
    assert energy(fine_power, fine_config.dt_s) == pytest.approx(fine_kwh)
    assert abs(coarse_kwh - fine_kwh) / fine_kwh < 0.01
