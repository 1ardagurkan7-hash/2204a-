"""E kolunun değişmezleri ve eşleştirilmiş deney bütünlüğü."""

from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from otel.config import ANTALYA, DEVELOPMENT_SEEDS, TEST_SEEDS, HotelConfig, scenario
from otel.dispatch import COMFORT, MARGIN, REST, START, STOP, W, project
from otel.paired import evaluate, fairness, managed, normal_forecast
from otel.rebound import ReboundDispatcher, window_power
from otel.rooms import RoomState, generate_rooms
from otel.simulation import climate, simulate
from otel.validation import block, plot, summarize
from tek_oda.config import DAY_S, HOUR, MINUTE
from tek_oda.controller import AC


@pytest.mark.parametrize("count", [-1, 0, 101, 1.2, True])
def test_room_count_validation(count):
    with pytest.raises(ValueError, match="room_count"):
        HotelConfig(room_count=count)


def test_all_sizes_preserve_load_and_rounding():
    for count in range(1, 101):
        cfg = HotelConfig(room_count=count, participation=0.5)
        assert cfg.base_load_kw == pytest.approx(count * 0.4)
        assert cfg.occupied_count == (count * 8 + 5) // 10
        rooms = generate_rooms(cfg)
        assert (
            sum(bool(r.guest and r.guest.permitted) for r in rooms)
            == (cfg.occupied_count + 1) // 2
        )


def test_antalya_midpoints_and_periodicity():
    cfg = scenario(ANTALYA, 1, 101)
    t = np.array([0, 6, 13, 15, 24]) * HOUR - MINUTE / 2
    air, sun = climate(t, cfg)
    np.testing.assert_allclose(air, [29, 26, 35, 36, 29])
    np.testing.assert_allclose(sun, [0, 0, 0.4, 0.312, 0])
    assert climate(np.array([7.5 * HOUR - MINUTE / 2]), cfg)[0][0] == 27.5
    assert simulate(cfg).hotel.outdoor_c.iloc[0] == pytest.approx(29 - 1 / 120)


def test_fixed_windows_do_not_renormalize_partial_minutes():
    values = window_power([3.0] * 5 + [2.0] * 15, START + 10, START + 30)
    np.testing.assert_allclose(values, [1.0, 2.0])


@pytest.fixture(scope="module")
def triple():
    cfg = scenario(ANTALYA, 25, 101)
    a = simulate(cfg)
    forecast = normal_forecast(cfg, a.rooms, a.start_states)
    args = cfg, a.rooms, a.start_states, forecast, 0.1
    d, _ = managed(*args)
    e, ctl = managed(*args, controller_cls=ReboundDispatcher)
    return a, d, e, ctl, args


def test_paired_arms_and_recovery(triple):
    a, d, e, ctl, args = triple
    assert a.start_states == d.start_states == e.start_states
    pd.testing.assert_series_equal(a.hotel.other_kw, e.hotel.other_kw)
    pd.testing.assert_series_equal(d.hotel.outdoor_c, e.hotel.outdoor_c)
    metrics, win = evaluate(a, e, ctl, args[3])
    assert win.reduction_kw.mean() > 0
    assert (
        metrics["rebound_kw"]
        < (d.hotel.total_kw - a.hotel.total_kw).iloc[STOP : STOP + 120].max()
    )
    assert metrics["d_violation_c_min"] == 0
    assert len(ctl.calendar) == 24 * 5
    assert any(row["return_kw"] > 0 for row in ctl.calendar)
    blocked = [r for r in ctl.decisions if r["reason"].startswith("dönüş yığılması")]
    assert blocked and all(r["projected_kw"] > r["limit_kw"] for r in blocked)
    for cmd in ctl.commands:
        assert cmd["peak_c"] < cmd["preference_c"] + (COMFORT - MARGIN)
        assert cmd["end_min"] <= STOP + 15  # kademeli STOP sonrası bitişlere izin
        assert cmd["elapsed_min"] is None or cmd["elapsed_min"] >= REST
        assert cmd["duration_min"] <= 15


def test_calendar_against_direct_projection():
    # Geniş bütçe ile tek adaya yer aç. Karar anında ve aktifken karşılaştır.
    cfg = HotelConfig(room_count=1)
    (room,) = generate_rooms(cfg)
    state = RoomState(room.guest.preference_c, AC(20, True, 600, 1.0, 1.0))
    air, sun = climate(np.arange(0, DAY_S, MINUTE), cfg)
    forecast = dict.fromkeys(range(0, 1440, W), 2.0)
    forecast[START] = 0.7
    ctl = ReboundDispatcher(0.5, forecast, cfg.base_load_kw, air, sun)
    ctl.tick(START, [room], [state], ())
    (cmd,) = ctl.commands
    for now in (START, START + 5):
        if now != START:
            ctl.tick(now, [room], [state], [0.7] * 5)
        stop = ctl.calendar[-1]["window_min"] + W
        release = cmd["planned_min"]
        assert stop >= release + 45
        ref = project(room, state, now, stop, air, sun)
        trial = project(room, state, now, stop, air, sun, release)
        tail = np.maximum(0, np.subtract(trial.power, ref.power))
        tail[: release - now] = 0
        for row in ctl.calendar[-4:]:
            i = row["window_min"] - now
            assert row["return_kw"] == pytest.approx(tail[i : i + W].mean())
            assert row["planned_kw"] == pytest.approx(
                cfg.base_load_kw + np.mean(trial.power[i : i + W])
            )
    hot = replace(state, temp_c=room.guest.preference_c + (COMFORT - MARGIN))
    assert not ctl.tick(START + 6, [room], [hot], ())
    assert cmd["end_reason"] == "konfor payında erken kesme"


def test_no_future_load_leakage(triple):
    a, _, _, ctl, args = triple
    load = a.hotel.other_kw.to_numpy().copy()
    load[START + 10 :] += 5
    _, changed = managed(*args, controller_cls=ReboundDispatcher, actual_load=load)
    before = lambda obj: [x for x in obj.calendar if x["time_min"] <= START + 10]
    assert before(ctl) == before(changed)
    assert ctl.estimates != changed.estimates


def test_independent_grid_and_historical_d():
    root = Path(__file__).parents[1] / "docs"
    runs = pd.read_csv(root / "dogrulama/kosular.csv")
    dev = runs[runs.group == "dev"]
    test = runs[runs.group == "test"]
    assert set(DEVELOPMENT_SEEDS).isdisjoint(TEST_SEEDS)
    assert set(dev.seed) == set(DEVELOPMENT_SEEDS)
    assert set(test.seed) == set(TEST_SEEDS)
    keys = ["rooms", "profile", "seed", "offset_c", "rate_pct"]
    expected = pd.MultiIndex.from_product(
        [
            [25, 50, 100],
            ["27-37", "29-40", "Antalya"],
            TEST_SEEDS,
            [-1, 0, 1],
            [5, 10, 15],
        ],
        names=keys,
    )
    assert test.set_index(keys).index.sort_values().equals(expected.sort_values())
    assert not runs.isna().any().any()
    for arm in ("d", "e"):
        np.testing.assert_allclose(
            runs.a_mean_kw - runs[arm + "_mean_kw"],
            runs[arm + "_reduction_kw"],
            atol=1e-12,
        )
    archived = pd.read_csv(root / "kucuk-otel/2b/kosular.csv")
    same = dev.merge(
        archived,
        on=["profile", "seed", "rate_pct"],
        suffixes=("", "_old"),
        validate="one_to_one",
    )
    assert len(same) == len(archived)
    for key in ("d_day_kw", "a_day_kw", "d_rebound_kw", "d_reduction_kw"):
        old = key + "_old" if key.endswith("day_kw") else key[2:]
        np.testing.assert_allclose(same[key], same[old], rtol=1e-7)


def test_no_eligible_guest_or_bad_profile_flag():
    assert fairness([], 1440)["p90_p10_c"] is None
    with pytest.raises(ValueError, match="antalya"):
        HotelConfig(antalya="hayır")


def test_validation_offsets_and_repeatability():
    args = (1, ANTALYA, 101)
    rows = block(args)
    assert len(rows) == 9
    assert rows == block(args)
    assert {r["offset_c"] for r in rows} == {-1, 0, 1}
    assert len({r["a_mean_kw"] for r in rows}) == 3
    with pytest.raises(ValueError, match="tohum"):
        block((1, ANTALYA, 75))


def test_paired_summary_and_plot_data(monkeypatch, tmp_path):
    from matplotlib.figure import Figure

    folder = Path(__file__).parents[1] / "docs/dogrulama"
    data = pd.read_csv(folder / "kosular.csv")
    with pytest.raises(ValueError, match="tohum"):
        summarize(data.iloc[1:10])
    summary = summarize(data)
    pd.testing.assert_frame_equal(
        summary,
        pd.read_csv(folder / "ozet.csv"),
        check_dtype=False,
        check_exact=False,
        rtol=1e-8,
        atol=1e-12,
    )
    assert (summary.day_down + summary.day_equal + summary.day_up == 10).all()
    assert (summary.day_e_a_mean_lo <= summary.day_e_a_mean_hi).all()
    figures = {}

    def capture(fig, path, **kwargs):
        figures[path.name] = fig

    monkeypatch.setattr(Figure, "savefig", capture)
    plot(data, tmp_path)
    for size in (25, 50, 100):
        means = (
            data[(data.group == "test") & (data.rooms == size)]
            .groupby("profile")
            .mean(numeric_only=True)
        )
        fig = figures[f"guc-{size}.png"]
        for axis, key in zip(
            fig.axes, ["mean_kw", "rebound_kw", "day_kw"], strict=True
        ):
            for artist, arm in zip(axis.collections, "ade", strict=True):
                values = (
                    0 if arm == "a" and key == "rebound_kw" else means[arm + "_" + key]
                )
                np.testing.assert_allclose(artist.get_offsets()[:, 1], values)


def test_no_deficit_logs_acik_yok():
    cfg = HotelConfig(room_count=1)
    (room,) = generate_rooms(cfg)
    state = RoomState(room.guest.preference_c, AC(20, True, 600, 1.0, 1.0))
    air, sun = climate(np.arange(0, DAY_S, MINUTE), cfg)
    # Tahmin edilen normal güç hedeften çok yüksek; başlangıçta açık yok.
    forecast = dict.fromkeys(range(0, 1440, W), 50.0)
    ctl = ReboundDispatcher(0.1, forecast, cfg.base_load_kw, air, sun)
    ctl.tick(START, [room], [state], ())
    assert not ctl.commands
    assert ctl.decisions and ctl.decisions[-1]["reason"] == "açık yok"
