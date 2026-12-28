"""Trafo deneyi, karar zamanı bilgisi ve panel bütünlüğü."""

from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from otel.config import DEVELOPMENT_SEEDS, TEST_SEEDS, scenario
from otel.dispatch import LIMIT, MARGIN, START, STEP, STOP
from otel.paired import comfort, managed, normal_forecast
from otel.predictive import START_LIMIT, controller
from otel.predictive_validation import BLIND, block
from otel.simulation import simulate


def test_resume_reads_completed_block(tmp_path):
    assert len(set(BLIND)) == 20
    assert set(BLIND).isdisjoint(DEVELOPMENT_SEEDS + TEST_SEEDS)
    path = tmp_path / "27_1_0.csv"
    frame = pd.DataFrame({"arm": ["A", "D", "E", "F0", "F"] * 3})
    frame.to_csv(path, index=False)
    pd.testing.assert_frame_equal(block(((27, 37), 1, 0, tmp_path)), frame)


@pytest.fixture(scope="module")
def hot():
    cfg = scenario((29, 40), 100, 1)
    a = simulate(cfg)
    forecast = normal_forecast(cfg, a.rooms, a.start_states)
    return a, forecast


@pytest.mark.parametrize("predictive", [True, False])
def test_eligibility_and_command_bounds(hot, predictive):
    a, forecast = hot
    day, ctl = managed(a.config, a.rooms, a.start_states, forecast, 0.10,
                       controller_cls=controller("pik", predictive))
    assert ctl.commands
    assert comfort(day)[1] == 0
    assert len(set(c["room_id"] for c in ctl.commands)) == len(ctl.commands)
    counts = Counter(c["start_min"] for c in ctl.commands)
    assert max(counts.values()) <= START_LIMIT
    guests = {r.room_id: r.guest for r in a.rooms}
    for c in ctl.commands:
        guest = guests[c["room_id"]]
        assert guest.permitted
        assert START <= c["start_min"] < STOP
        assert c["start_min"] % STEP == 0
        assert 0 < c["duration_min"] <= LIMIT
        assert c["end_min"] <= STOP + 2 * STEP
        assert c["peak_c"] < guest.preference_c + 1 - MARGIN
    np.testing.assert_array_equal(a.hotel.total_kw[:START], day.hotel.total_kw[:START])
    occupied = day.readings[day.readings.setpoint_c.notna()]
    switches = occupied.groupby("room_id").on.diff().fillna(False).astype(bool)
    gaps = occupied.loc[switches].groupby("room_id").time_s.diff().dropna()
    assert (gaps >= 180).all()


def test_future_noise_does_not_affect_earlier_decisions(hot):
    a, forecast = hot
    cutoff = START + 45
    load = a.hotel.other_kw.to_numpy(copy=True)
    logs = []
    for change in (0, 2):
        load[cutoff:] += change
        _, ctl = managed(a.config, a.rooms, a.start_states, forecast, 0.1,
                         actual_load=load, controller_cls=controller("pik"))
        logs.append([(d["time_min"], d["room_id"], d["reason"], d.get("planned_min"))
                     for d in ctl.decisions if d["time_min"] <= cutoff])
    assert logs[0] == logs[1]


def test_four_arm_grid_panel():
    app = AppTest.from_file(str(Path(__file__).parents[1] / "app/streamlit_app.py"),
                            default_timeout=90).run()
    app.slider(key="room_count").set_value(100).run()
    app.button(key="start_run").click().run()
    assert not app.exception
    params, result = app.session_state["last_success"]
    assert params["grid"] == "pik"
    assert {k for k in result if k.endswith("_arm")} == {"d_arm", "e_arm", "f_arm"}
    assert [m.label.split(" · ")[0] for m in app.metric[:4]] == list("ADEF")
    app.segmented_control(key="grid_step").set_value("1 dk").run()
    app.session_state["science_open"] = True
    app.run()
    app.segmented_control(key="journal_arm").set_value("Öngörücü (F)").run()
    assert not app.exception
