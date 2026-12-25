"""Panelde üç kol için gösterilen ve indirilen değerlerin motorla eşleşmesi."""

from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from charts import comparison
from scenarios import CONTROL, HOTEL, calculate, comparison_frames, csv_bytes
from streamlit.testing.v1 import AppTest

from otel.config import ANTALYA, scenario
from otel.dispatch import START, STOP, W
from otel.paired import evaluate, managed, normal_forecast, outdoor_bias_c
from otel.rebound import ReboundDispatcher
from otel.simulation import measure, simulate


def test_three_arm_chart_and_csv_with_weather_bias():
    params = dict(profile=ANTALYA, seed=103, room_count=12, rate=0.15, bias=True)
    a, d, e = calculate(CONTROL, include_e=True, **params)
    win, summary = comparison_frames(a, d, e)
    cfg = scenario(ANTALYA, 12, 103)
    base = simulate(cfg)
    initial = base.rooms, base.start_states
    offset = outdoor_bias_c(103)
    forecast = normal_forecast(cfg, *initial)
    actual = measure(cfg, *initial, outdoor_offset_c=offset)
    day, ctl = managed(
        cfg,
        *initial,
        forecast,
        0.15,
        controller_cls=ReboundDispatcher,
        outdoor_offset_c=offset,
    )
    metrics, expected = evaluate(actual, day, ctl, forecast)
    pd.testing.assert_frame_equal(a, actual.windows)
    pd.testing.assert_frame_equal(e.power, day.windows)
    assert e.log.reason.tolist() == [row["reason"] for row in ctl.decisions]
    data = csv_bytes(win, params)
    assert data.startswith(b"\xef\xbb\xbf")
    decoded = pd.read_csv(BytesIO(data), sep=";", decimal=",")
    assert decoded.window_min.tolist() == list(range(START, STOP, W))
    assert decoded.oda_sayısı.eq(12).all()
    assert decoded.hava_profili.eq("Antalya (VARSAYIM)").all()
    np.testing.assert_allclose(decoded.e_kw, expected.d_kw)
    np.testing.assert_allclose(decoded.d_kw, d.windows.d_kw)
    np.testing.assert_allclose(decoded.a_kw, expected.a_kw)
    assert summary.kol.tolist() == ["A", "D", "E"]
    assert summary.offset_c.eq(offset).all()
    assert summary.day_kw.tolist() == [
        a.mean_kw.max(),
        d.power.mean_kw.max(),
        day.windows.mean_kw.max(),
    ]
    for field in ("reduction_kw", "p90_p10_c", "rebound_kw", "hits"):
        assert summary.loc[2, field] == pytest.approx(metrics[field])
    fig = comparison(a, d.power, win, False, e=e.power)
    assert len({tr.line.dash for tr in fig.data}) == 4
    for tr, values in zip(
        fig.data,
        (a.mean_kw, d.power.mean_kw, day.windows.mean_kw, expected.target_kw),
        strict=True,
    ):
        assert tr.line.shape == "hv"
        np.testing.assert_allclose(tr.y[:-1], values)


def test_draft_and_journal_arm_do_not_replace_last_run():
    app = AppTest.from_file(
        str(Path(__file__).parents[1] / "app/streamlit_app.py"), default_timeout=45
    ).run()
    app.selectbox(key="2b_room_count").select(1)
    app.selectbox(key="2b_profile").select(ANTALYA).run()
    key = "result_" + CONTROL
    assert app.warning and app.session_state[key][0]["room_count"] == 25
    app.button[0].click().run()
    assert not app.exception
    params, (a, d, e) = app.session_state[key]
    assert params["room_count"] == 1 and params["profile"] == ANTALYA
    assert len(e.burden) == len(d.burden) == 1
    assert len(a) == 96
    app.session_state["journal_open"] = True
    app.run()
    app.segmented_control(key="journal_arm").set_value("D").run()
    assert not app.exception and app.session_state["journal_run_id"].endswith("_D")
    app.segmented_control(key="journal_arm").set_value("E").run()
    assert not app.exception and app.session_state["journal_run_id"].endswith("_E")
    app.segmented_control(key="section").set_value(HOTEL).run()
    app.selectbox(key="2a_room_count").select(4)
    app.selectbox(key="2a_profile").select(ANTALYA).run()
    app.button[0].click().run()
    assert not app.exception
    _, (hotel, stats) = app.session_state["result_" + HOTEL]
    assert stats["rooms"] == len(hotel.rooms) == 4
    assert stats["profile_c"] == ANTALYA
    app.segmented_control(key="section").set_value(CONTROL).run()
    assert app.selectbox(key="2b_room_count").value == 1
