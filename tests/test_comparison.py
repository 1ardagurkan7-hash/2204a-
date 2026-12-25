"""Panelde üç kol için gösterilen ve indirilen değerlerin motorla eşleşmesi."""

from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from charts import power_frame, power_spec
from scenarios import CONTROL, calculate, comparison_frames, csv_bytes, jury_run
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
    packed = jury_run(12, ANTALYA, seed=103, rate=0.15, bias=True)
    frame = power_frame(
        packed["a"].windows,
        packed["d_arm"].power,
        packed["e_arm"].power,
        packed["d_arm"].windows,
        full=True,
    )
    spec = power_spec(frame)
    assert [s["name"] for s in spec["series"]] == [
        "Müdahalesiz (Normal)",
        "Klasik Yönetim (D)",
        "Dönüş Korumalı Yönetim (E)",
        "Hedef Tavanı",
    ]
    np.testing.assert_allclose(frame.mudahalesiz_kw, a.mean_kw)
    np.testing.assert_allclose(frame.klasik_kw, d.power.mean_kw)
    np.testing.assert_allclose(frame.donus_korumali_kw, day.windows.mean_kw)
    event = frame[frame.dakika.isin(expected.window_min)]
    np.testing.assert_allclose(event.hedef_tavani_kw, expected.target_kw)


def test_draft_and_journal_arm_do_not_replace_last_run():
    app = AppTest.from_file(
        str(Path(__file__).parents[1] / "app/streamlit_app.py"), default_timeout=60
    ).run()
    app.button(key="start_run").click().run()
    app.slider(key="room_count").set_value(12).run()
    app.segmented_control(key="profile").set_value(ANTALYA).run()
    assert app.warning and app.session_state["last_success"][0]["room_count"] == 25
    app.button(key="start_run").click().run()
    assert not app.exception
    params, packed = app.session_state["last_success"]
    assert params["room_count"] == 12 and params["profile"] == ANTALYA
    assert packed["kind"] == "hotel"
    assert len(packed["e_arm"].burden) == len(packed["d_arm"].burden)
    assert len(packed["a"].windows) == 96
    app.session_state["science_open"] = True
    app.run()
    app.segmented_control(key="journal_arm").set_value("Klasik Yönetim").run()
    assert not app.exception and app.session_state["journal_run_id"].endswith("_D")
    app.segmented_control(key="journal_arm").set_value("Dönüş Korumalı Yönetim").run()
    assert not app.exception and app.session_state["journal_run_id"].endswith("_E")
    app.slider(key="room_count").set_value(4).run()
    app.button(key="start_run").click().run()
    assert not app.exception
    params, packed = app.session_state["last_success"]
    assert params["room_count"] == 4
    assert len(packed["a"].rooms) == 4
    assert packed["a"].config.antalya is True
