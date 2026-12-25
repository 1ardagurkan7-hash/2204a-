from dataclasses import replace

import numpy as np
import pytest
from numpy.testing import assert_allclose, assert_array_equal
from pandas.testing import assert_frame_equal

from otel import HotelConfig, simulate
from otel.rooms import generate_rooms
from otel import simulation
from tek_oda.config import PROFILES, Config
from tek_oda.experiment import run, warm_up
from tek_oda.physics import next_temperature, weather


@pytest.fixture(scope="module")
def result():
    return simulate(HotelConfig())


def test_seed_reproduces_rooms_and_full_day_but_other_seed_changes_room_set(result):
    repeated = simulate(result.config)
    assert result.rooms == repeated.rooms
    assert result.start_states == repeated.start_states
    assert_frame_equal(result.readings, repeated.readings, check_exact=True)
    assert_frame_equal(result.hotel, repeated.hotel, check_exact=True)
    assert generate_rooms(replace(result.config, seed=2)) != result.rooms


def test_room_parameters_and_guest_counts(result):
    nominal = result.config.room
    assert len(result.rooms) == 25
    guests = [room.guest for room in result.rooms if room.guest is not None]
    assert len(guests) == 20
    assert all(guest.permitted for guest in guests)
    assert all(22 <= guest.preference_c <= 25 for guest in guests)
    assert all(0.7 * nominal.r <= room.physics.r <= 1.3 * nominal.r for room in result.rooms)
    assert all(0.7 * nominal.c <= room.physics.c <= 1.3 * nominal.c for room in result.rooms)
    assert len({room.physics.c for room in result.rooms}) == 25


def test_general_room_counts_round_half_up_and_only_occupied_rooms_may_be_permitted():
    cfg = HotelConfig(room_count=5, occupancy=0.5, participation=0.5)
    rooms = generate_rooms(cfg)
    assert sum(room.guest is not None for room in rooms) == 3
    assert sum(room.guest is not None and room.guest.permitted for room in rooms) == 2


def test_a_perturbed_room_has_no_impact_on_other_rooms_or_exogenous_load(monkeypatch):
    cfg = HotelConfig(room_count=2, occupancy=1)
    base = simulate(cfg)
    first, second = base.rooms
    changed = replace(first, physics=replace(first.physics, c=first.physics.c * 1.3))
    monkeypatch.setattr(simulation, "generate_rooms", lambda _: (changed, second))
    perturbed = simulate(cfg)

    assert base.start_states[0] != perturbed.start_states[0]
    assert base.start_states[1] == perturbed.start_states[1]
    assert base.start_states[0].ac is not base.start_states[1].ac
    assert_frame_equal(
        base.readings[base.readings.room_id == 2],
        perturbed.readings[perturbed.readings.room_id == 2],
        check_exact=True,
    )
    assert_array_equal(base.hotel.other_kw, perturbed.hotel.other_kw)


@pytest.mark.parametrize("bounds", PROFILES)
def test_one_occupied_room_matches_single_room_engine_exactly(bounds):
    room = Config(low=bounds[0], high=bounds[1], setpoint=float(Config().setpoint))
    hotel = simulate(HotelConfig(
        room_count=1, occupancy=1, rc_variation=0,
        preference_c=(room.setpoint, room.setpoint), reference_load_kw=0, room=room,
    ))
    single = run(room)["normal"]
    initial_temp, initial_ac = warm_up(room)
    assert hotel.start_states[0].temp_c == initial_temp
    assert hotel.start_states[0].ac == initial_ac
    shared = [column for column in single.columns if column in hotel.readings]
    assert_frame_equal(hotel.readings[shared], single[shared], check_exact=True)
    assert_array_equal(hotel.hotel.total_kw, single.power_kw)


def test_full_measurement_grid_and_warmup_state_transfer(result):
    assert_array_equal(result.hotel.time_s, np.arange(0, 86400, 60))
    assert result.readings.groupby("time_s").room_id.nunique().eq(25).all()
    assert len(result.readings) == 1440 * 25
    assert_array_equal(result.readings[result.readings.time_s == 0].temp_c,
                       [state.temp_c for state in result.start_states])
    assert_array_equal(result.readings[result.readings.time_s == 86340].end_c,
                       [state.temp_c for state in result.end_states])
    assert_allclose(result.hotel.cumulative_kwh.iloc[0], result.hotel.total_kw.iloc[0] / 60)
    for room, start in zip(result.rooms, result.start_states, strict=True):
        if room.guest:
            assert (start.temp_c, start.ac) == warm_up(room.physics)
            room_rows = result.readings[result.readings.room_id == room.room_id]
            assert room_rows.setpoint_c.eq(room.guest.preference_c).all()


def test_empty_room_is_unpowered_and_still_exchanges_heat(result):
    empty = [room for room in result.rooms if room.guest is None]
    rows = result.readings[result.readings.room_id.isin(room.room_id for room in empty)]
    assert len(empty) == 5
    assert (rows[["cooling_kw", "power_kw", "instant_kw", "cumulative_kwh"]] == 0).all().all()
    assert rows.setpoint_c.isna().all()
    assert not rows.on.any()
    air, solar = weather(np.array([0.5 / 60]), result.config.room)
    for room in empty:
        first = rows[rows.room_id == room.room_id].iloc[0]
        assert room.physics.qi == 0
        assert first.end_c == next_temperature(first.temp_c, air[0], solar[0], 0, room.physics)


def test_minute_power_and_daily_energy_reconcile(result):
    meter = result.hotel
    readings = result.readings
    grouped = readings.groupby("time_s")
    assert_allclose(meter.ac_kw, grouped.power_kw.sum(), rtol=0, atol=1e-12)
    assert_array_equal(meter.running_compressors, grouped.on.sum())
    assert_allclose(meter.total_kw, meter.ac_kw + meter.other_kw, rtol=0, atol=1e-12)
    assert meter.cumulative_kwh.iloc[-1] == pytest.approx(meter.total_kw.sum() / 60)
    assert readings.groupby("room_id").cumulative_kwh.last().sum() == pytest.approx(
        meter.ac_kw.sum() / 60,
    )
    assert result.config.base_load_kw == 10
    assert meter.other_kw.between(9.5, 10.5).all()


def test_fixed_windows_cover_full_day_and_use_mean_kw(result):
    window = result.windows
    assert_array_equal(window.start_s, np.arange(0, 86400, 900))
    assert_array_equal(window.end_s, np.arange(900, 86401, 900))
    assert len(window) == 96
    for row in window.itertuples(index=False):
        mask = result.hotel.time_s.between(row.start_s, row.end_s, inclusive="left")
        # Çeyrek saatin kWh değerini 0,25 saate bölerek ortalama kW bulunur.
        assert mask.sum() == 15
        assert row.mean_kw == pytest.approx(result.hotel.total_kw[mask].sum() / 60 / 0.25)


def test_constant_twelve_kw_is_three_kwh_per_window():
    run_result = simulate(HotelConfig(
        occupancy=0, reference_load_kw=48, load_noise=0,
    ))
    assert_array_equal(run_result.windows.mean_kw, np.full(96, 12.0))
    assert run_result.hotel.cumulative_kwh.iloc[14] == pytest.approx(3)
    assert run_result.hotel.cumulative_kwh.iloc[-1] == pytest.approx(288)


@pytest.mark.parametrize("invalid", [
    {"room_count": 0}, {"seed": -1}, {"participation": 1.1}, {"occupancy": np.nan},
    {"rc_variation": 1}, {"load_noise": -0.05}, {"reference_load_kw": -1},
    {"preference_c": (25, 22)}, {"room": Config(dt_s=10)},
    {"rc_variation": 0.6, "room": Config(r=1.0, c=0.05)},
])
def test_invalid_configuration_is_rejected(invalid):
    with pytest.raises(ValueError):
        HotelConfig(**invalid)


def test_every_room_satisfies_thermal_energy_balance(result):
    from tek_oda.metrics import balance_error

    air, solar = weather((result.hotel.time_s.to_numpy() + 30) / 3600, result.config.room)
    for room in result.rooms:
        sub = result.readings[result.readings.room_id == room.room_id].copy()
        sub["outdoor_c"] = air
        sub["solar_kw"] = solar
        assert balance_error(sub, room.physics) < 1e-3
