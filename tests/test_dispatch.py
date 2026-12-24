from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from otel import HotelConfig, simulate
from otel.dispatch import (
    Dispatcher, NOTICE, START, STOP, REST, LIMIT, RETURNS, W,
    possible_ends, project, rank, scale, window_mean,
)
from otel.paired import evaluate, fairness, managed, normal_forecast, percent, recovery
from otel.rooms import generate_rooms, RoomState
from tek_oda.controller import AC


@pytest.fixture(scope="module")
def pair():
    a = simulate(HotelConfig())
    forecast = normal_forecast(a.config, a.rooms, a.start_states)
    d, ctl = managed(a.config, a.rooms, a.start_states, forecast, 0.10)
    return a, d, ctl, forecast


@pytest.fixture
def unit():
    room = generate_rooms(HotelConfig(room_count=1, occupancy=1))[0]
    state = RoomState(room.guest.preference_c, AC(age_s=180))
    ctl = Dispatcher(.1, {t: 0 for t in range(START, STOP, W)}, 10,
                     np.full(1440, 30.), np.zeros(1440))
    return room, state, ctl


def test_last_five_minutes_affect_one_third_of_fixed_mean():
    assert window_mean([12] * 10, [9] * 5) == 11
    with pytest.raises(ValueError):
        window_mean([12] * 10, [9] * 6)


@pytest.mark.parametrize("minute, expected", [
    (850, (865,)), (855, (870,)), (860, (870, 875)), (865, RETURNS),
    (870, ()), (875, ()),
])
def test_time_eligible_groups(minute, expected):
    assert possible_ends(minute) == expected


def option(rid, end, gain=1):
    return dict(room_id=rid, planned_min=end, gain_kw=gain, previous_c_min=0, elapsed_min=None)


def test_group_counts_recomputed_and_tie_break_is_earliest(unit):
    _, _, ctl = unit
    pool = {rid: {end: option(rid, end) for end in RETURNS} for rid in (3, 2, 1)}
    assert ctl._allocate(865, 13, 10, pool) == 10
    assert [(c["room_id"], c["planned_min"]) for c in ctl.commands] == list(
        zip([1, 2, 3], RETURNS)
    )


@pytest.mark.parametrize("expected, gains, count, remaining", [
    (10, [1], 0, 10), (12, [0, -1], 0, 12), (12, [1], 1, 11), (11, [1, 1], 1, 10),
])
def test_allocation_stops(unit, expected, gains, count, remaining):
    _, _, ctl = unit
    pool = {rid: {870: option(rid, 870, gain)} for rid, gain in enumerate(gains)}
    assert ctl._allocate(855, expected, 10, pool) == remaining
    assert len(ctl.commands) == count


def test_score_rewards_less_burden_and_more_rest():
    assert scale(2, [2, 2], inverse=True) == 1
    a, b = option(1, 870), option(2, 870)
    a.update(previous_c_min=15, elapsed_min=15)
    b.update(elapsed_min=30)
    assert rank([a, b]) is b
    assert a["score"] == .5 and b["score"] == 1


@pytest.mark.parametrize("reason", ["iptal", "izin kaybı", "eksik veri", "konfor", "süre", "planlı dönüş"])
def test_first_protection_tick_and_actual_rest(unit, reason):
    room, state, ctl = unit
    now = STOP
    cmd = dict(start_min=now - (LIMIT if reason == "süre" else 10),
               planned_min=now if reason in ("süre", "planlı dönüş") else now + 5)
    ctl.active[1] = cmd
    if reason == "izin kaybı":
        room = replace(room, guest=replace(room.guest, permitted=False))
    if reason == "konfor":
        state = replace(state, temp_c=room.guest.preference_c + 1)
    active = ctl.tick(now, [room], [state], (), cancelled=[1] if reason == "iptal" else (),
                      missing=[1] if reason == "eksik veri" else ())
    assert not active
    assert cmd["end_reason"] == reason and cmd["end_min"] == ctl.last_end[1] == now


def test_rest_boundary_and_command_expiry(unit):
    room, state, ctl = unit
    ctl.active[1] = dict(start_min=START, planned_min=START + LIMIT)
    for delta in (0, 5, 10, REST):
        now = START + LIMIT + delta
        ctl.tick(now, [room], [state], [10] * (now % W))
        assert (ctl.decisions[-1]["reason"] == "dinlenme") == (delta < REST)
    assert ctl.estimates[0]["gap_kw"] > 0


def test_planning_bound_includes_equality(unit):
    room, state, ctl = unit
    state = replace(state, temp_c=room.guest.preference_c + .7)
    ctl.tick(START, [room], [state], [])
    assert not ctl.commands
    assert ctl.decisions[0]["reason"] == "konfor tahmini"


def test_forecast_is_pure_and_active_support_counted_once(unit):
    room, state, ctl = unit
    original = replace(state, ac=replace(state.ac))
    ctl.active[1] = dict(start_min=START, planned_min=START + W)
    now = START + 10
    projection = project(room, state, now, START + W, ctl.air, ctl.sun, START + W)
    ctl.tick(now, [room], [state], [12] * 10)
    assert original == state
    assert ctl.estimates[-1]["before_kw"] == pytest.approx(
        (120 + 5 * ctl.base_kw + sum(projection.power)) / W
    )
    assert ctl.estimates[-1]["forecast_kw"] == ctl.estimates[-1]["before_kw"]


def test_no_decision_at_or_after_stop(unit):
    room, state, ctl = unit
    for minute in range(STOP, STOP + 120):
        ctl.tick(minute, [room], [state], [])
    assert not ctl.estimates and not ctl.commands


def test_no_future_load_leakage_and_determinism(pair):
    a, d, ctl, forecast = pair
    load = a.hotel.other_kw.to_numpy().copy()
    cut = START + 25
    load[cut:] += 1
    other, changed = managed(a.config, a.rooms, a.start_states, forecast, .1, actual_load=load)
    pd.testing.assert_frame_equal(d.hotel.iloc[:cut], other.hotel.iloc[:cut], check_exact=True)
    assert [x for x in changed.estimates if x["time_min"] <= cut] == [
        x for x in ctl.estimates if x["time_min"] <= cut
    ]
    assert [(x["room_id"], x["start_min"]) for x in ctl.commands if x["start_min"] <= cut] == [
        (x["room_id"], x["start_min"]) for x in changed.commands if x["start_min"] <= cut
    ]
    repeated, other_ctl = managed(a.config, a.rooms, a.start_states, forecast, .1)
    pd.testing.assert_frame_equal(d.hotel, repeated.hotel, check_exact=True)
    assert other_ctl.commands == ctl.commands


def test_daily_protocol_and_records(pair):
    a, d, ctl, forecast = pair
    assert a.rooms == d.rooms and a.start_states == d.start_states
    pd.testing.assert_frame_equal(a.hotel.iloc[:START], d.hotel.iloc[:START], check_exact=True)
    np.testing.assert_array_equal(a.hotel.other_kw, d.hotel.other_kw)
    assert len(ctl.estimates) == 25 and ctl.estimates[0]["time_min"] == NOTICE
    assert ctl.estimates[-1]["time_min"] == STOP - 5
    assert len({c["command_id"] for c in ctl.commands}) == len(ctl.commands) > 0
    ends = {}
    for c in ctl.commands:
        assert START <= c["start_min"] < STOP
        assert 0 < c["duration_min"] == c["end_min"] - c["start_min"] <= LIMIT
        assert c["start_min"] >= ends.get(c["room_id"], 0) + REST
        assert c["end_reason"] and c["gain_kw"] > 0 and c["peak_c"] < c["preference_c"] + .7
        ends[c["room_id"]] = c["end_min"]
    summary, windows = evaluate(a, d, ctl, forecast)
    assert len(windows) == 8
    assert sum(ctl.burden.values()) == summary["burden_c_min"] == sum(
        c["duration_min"] for c in ctl.commands
    )
    assert windows.excess_kwh.sum() == pytest.approx(
        (windows.d_kw - windows.target_kw).clip(lower=0).sum() / 4
    )


def test_fairness_includes_never_selected_and_zero_denominator():
    assert percent(0, 0) is None
    assert fairness([0] * 20, 1440)["top_share_pct"] is None
    metrics = fairness([0] * 16 + [15] * 4, 1440)
    assert metrics["top_share_pct"] == 50
    assert metrics["p90_p10_c"] == pytest.approx(15 / 1440)


def test_recovery_uses_positive_simultaneous_difference_only():
    a = pd.DataFrame({"total_kw": np.full(1440, 12.)})
    d = a.copy()
    d.loc[STOP - 1, "total_kw"] = 25
    d.loc[STOP + 120, "total_kw"] = 25
    d.loc[STOP, "total_kw"] = 11
    assert recovery(a, d) == 0
    d.loc[STOP + 119, "total_kw"] = 15
    assert recovery(a, d) == 3


def test_normal_matches_archived_2a_minutes(pair):
    a, *_ = pair
    path = Path(__file__).parents[1] / "docs/kucuk-otel/27-37-tohum-1-otel.csv"
    expected = pd.read_csv(path, dtype=str).astype(a.hotel.dtypes.to_dict())
    pd.testing.assert_frame_equal(a.hotel, expected, check_exact=True)


def test_missing_temperature_does_not_create_false_success(unit):
    room, state, ctl = unit
    ctl.active[1] = dict(start_min=START, planned_min=START + LIMIT)
    assert not ctl.tick(START + 5, [room], [replace(state, temp_c=np.nan)], [12] * 5)
    assert ctl.last_end[1] == START + 5
    assert ctl.estimates[-1]["gap_kw"] is None


def test_fixed_targets_and_completed_measurements(pair):
    a, d, ctl, forecast = pair
    for row in ctl.estimates[1:]:
        left, now = row["window_min"], row["time_min"]
        assert row["target_kw"] == pytest.approx(.9 * forecast[left])
        assert left <= now < left + W
        # Son karardan pencere bitimine kadar gerçekleşen yük gürültüsünü ayır.
        if now == left + 10:
            actual = d.hotel.iloc[left:left + W].total_kw.sum()
            noise = (d.hotel.iloc[now:left + W].other_kw - a.config.base_load_kw).sum()
            assert row["forecast_kw"] == pytest.approx((actual - noise) / W)


def test_never_selected_room_strictly_outscores_just_rested_room_on_elapsed():
    # Dinlenmeden yeni çıkmış oda (elapsed=15) hiç seçilmemiş odayla (None) aynı süre puanını almamalı.
    rested = option(1, 795, gain=0.40)
    rested.update(previous_c_min=15, elapsed_min=REST)
    fresh = option(2, 795, gain=0.32)
    fresh.update(previous_c_min=0, elapsed_min=None)
    low_fresh = option(3, 795, gain=0.30)
    low_fresh.update(previous_c_min=0, elapsed_min=None)

    winner = rank([rested, fresh, low_fresh])
    assert winner is fresh
    assert rested["score"] == pytest.approx(0.5)
    assert fresh["score"] == pytest.approx(0.6)
    assert fresh["score"] > rested["score"]


def test_missing_flag_with_finite_temperature_still_aborts_forecast(unit):
    room, state, ctl = unit
    ctl.active[1] = dict(start_min=START, planned_min=START + LIMIT)
    assert not ctl.tick(START + 5, [room], [state], [12] * 5, missing=[1])
    assert ctl.last_end[1] == START + 5
    assert ctl.estimates[-1]["gap_kw"] is None
    assert ctl.estimates[-1]["reason"] == "eksik veri"


def test_decisions_and_commands_record_selection_step(pair):
    _, _, ctl, _ = pair
    assert all(c["selection_step"] >= 1 for c in ctl.commands)
    selected = [d for d in ctl.decisions if d["reason"] == "seçildi"]
    assert all(d["selection_step"] >= 1 for d in selected)


def test_managed_day_satisfies_thermal_energy_balance_for_every_room(pair):
    from tek_oda.metrics import balance_error
    from tek_oda.physics import weather

    _, d, _, _ = pair
    air, solar = weather((d.hotel.time_s.to_numpy() + 30) / 3600, d.config.room)
    for room in d.rooms:
        sub = d.readings[d.readings.room_id == room.room_id].copy()
        sub["outdoor_c"] = air
        sub["solar_kw"] = solar
        assert balance_error(sub, room.physics) < 1e-3


def test_outdoor_forecast_bias_changes_realized_day_without_leaking_to_controller(pair):
    from otel.paired import outdoor_bias_c
    from otel.simulation import measure
    from tek_oda.config import DAY_S, HOUR, MINUTE
    from tek_oda.physics import weather

    a, _, _, forecast = pair
    bias = outdoor_bias_c(a.config.seed)
    assert -1.0 <= bias <= 1.0
    assert bias == outdoor_bias_c(a.config.seed)
    actual_load = a.hotel.other_kw.to_numpy()
    d_biased, ctl_biased = managed(
        a.config, a.rooms, a.start_states, forecast, 0.10,
        actual_load=actual_load, outdoor_offset_c=1.0,
    )
    a_biased = measure(
        a.config, a.rooms, a.start_states, other=actual_load, outdoor_offset_c=1.0,
    )
    times = np.arange(0, DAY_S, MINUTE)
    expected_forecast_air, _ = weather((times + MINUTE / 2) / HOUR, a.config.room)
    np.testing.assert_allclose(ctl_biased.air, expected_forecast_air, rtol=0, atol=1e-12)
    np.testing.assert_allclose(d_biased.hotel.outdoor_c, expected_forecast_air + 1.0, rtol=0, atol=1e-12)
    assert a_biased.hotel.cumulative_kwh.iloc[-1] > a.hotel.cumulative_kwh.iloc[-1]
    _, win = evaluate(a_biased, d_biased, ctl_biased, forecast)
    assert win.forecast_error_kw.abs().mean() > 0.1


def test_final_window_paces_staggered_return_groups(pair):
    a, _, _, forecast = pair
    d5, ctl5 = managed(a.config, a.rooms, a.start_states, forecast, 0.05)
    summary, _ = evaluate(a, d5, ctl5, forecast)
    assert summary["returned_870"] > 0
    assert summary["returned_875"] > 0
    assert summary["returned_880"] > 0
