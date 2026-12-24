"""Arayüzün gösterdiği işaretler, zaman sınırları ve oturum davranışı."""

from pathlib import Path

import pandas as pd
import pytest
from charts import comparison, png, room_plot
from scenarios import (
    CONTROL,
    DEFAULTS,
    HOTEL,
    ROOM,
    calculate,
    change_label,
    csv_bytes,
    decision_log,
    rebound_minute,
    temperatures,
)
from streamlit.testing.v1 import AppTest
from views import pct

from otel.config import HotelConfig
from otel.dispatch import FOLLOW, STOP
from otel.paired import (
    evaluate,
    managed,
    normal_forecast,
    outdoor_bias_c,
    percent,
    recovery,
)
from otel.simulation import measure, simulate
from tek_oda.config import DURATIONS, Config
from tek_oda.metrics import compare, energy


def test_room_metrics_and_exports():
    frames, rows = calculate(ROOM, **DEFAULTS[ROOM])
    for name, frame in frames.items():
        expected = compare(frames["normal"], frame, DURATIONS.get(name, 3600), Config())
        assert rows[name]["kwh"] == energy(frame.power_kw, 60)
        for key in (
            "actual_command_min",
            "mean_delta_kw",
            "extra_kwh",
            "comfort_violation_k_min",
        ):
            assert rows[name][key] == expected[key]
    assert rows["guard"]["release"] < rows["tf"]["release"]
    assert csv_bytes(frames["I"]).startswith(b"\xef\xbb\xbf")
    fig = room_plot(frames, rows, (810, 1020), True)
    assert png(fig).startswith(b"\x89PNG")
    assert "plotly.js" in fig.to_html(include_plotlyjs=True).lower()


def test_hot_hotel_peak_before_event_and_vacancy():
    a, stats = calculate(HOTEL, (29, 40), seed=7)
    assert stats["peak_start_s"] == 735 * 60
    assert stats["peak_15min_kw"] == a.windows.mean_kw.max()
    assert stats["total_kwh"] == energy(a.hotel.total_kw, 60)
    data, empty = temperatures(a)
    assert empty == [r.room_id for r in a.rooms if r.guest is None]
    assert len(empty) == 5 and data.loc[empty].isna().all().all()
    assert data.drop(empty).notna().all().all()


@pytest.mark.parametrize("bias", [False, True])
def test_paired_engine_and_fixed_intervals(bias):
    settings = dict(DEFAULTS[CONTROL], bias=bias)
    aw, dw, stats, win, burden, log = calculate(CONTROL, **settings)
    cfg = HotelConfig(room=Config(low=29, high=40))
    a = simulate(cfg)
    forecast = normal_forecast(cfg, a.rooms, a.start_states)
    offset = outdoor_bias_c(1) if bias else 0.0
    if bias:
        a = measure(cfg, a.rooms, a.start_states, outdoor_offset_c=offset)
    d, ctl = managed(
        cfg, a.rooms, a.start_states, forecast, 0.1, outdoor_offset_c=offset
    )
    expected, windows = evaluate(a, d, ctl, forecast)
    pd.testing.assert_frame_equal(win, windows)
    assert all(stats[k] == v for k, v in expected.items())
    assert (
        stats["peak_min"]
        == (d.hotel.total_kw - a.hotel.total_kw).iloc[870:990].idxmax()
    )
    assert len(burden) == 20 and sum(burden.values()) == stats["burden_c_min"]
    assert len(log) == len(ctl.decisions)
    assert win.window_min.tolist() == list(range(750, 870, 15))
    assert stats["reduction_kw"] == pytest.approx(
        (a.hotel.total_kw - d.hotel.total_kw).iloc[750:870].mean()
    )
    target = comparison(aw, dw, win, False).data[2]
    assert target.line.shape == "hv" and list(target.x) == list(range(750, 871, 15))


def test_positive_rebound_half_open():
    a = pd.DataFrame({"total_kw": [10.0] * 1440})
    d = a.copy()
    d.loc[FOLLOW, "total_kw"] = 50
    d.loc[STOP - 1, "total_kw"] = 40
    assert rebound_minute(a, d) is None
    d.loc[STOP, "total_kw"] = 13
    assert rebound_minute(a, d) == 870 and recovery(a, d) == 3
    assert rebound_minute(d, a) is None


def test_undefined_negative_and_empty():
    assert pct(percent(1, 0)) == "Hesaplanamadı"
    assert change_label(-0.1) == "Güç artışı"
    assert decision_log([]).empty


def test_session_draft_navigation_cache_and_reset():
    path = Path(__file__).parents[1] / "app/streamlit_app.py"
    app = AppTest.from_file(str(path), default_timeout=25).run()
    assert not app.exception and len(app.metric) == 4
    assert "result_" + ROOM not in app.session_state
    original = [m.value for m in app.metric]
    app.selectbox(key="2b_seed").select(7).run()
    assert app.warning and [m.value for m in app.metric] == original
    app.button[0].click().run()
    assert app.session_state["result_" + CONTROL][0]["seed"] == 7
    app.segmented_control[0].set_value(ROOM).run()
    assert not app.exception and len(app.metric) == 6
    app.text_input(key="tek-oda_c").set_value("0,8").run()
    app.segmented_control[0].set_value(CONTROL).run()
    assert app.selectbox(key="2b_seed").value == 7
    app.button[1].click().run()
    assert app.selectbox(key="2b_seed").value == 1
    assert [m.value for m in app.metric] == original
    app.segmented_control[0].set_value(ROOM).run()
    assert app.text_input(key="tek-oda_c").value == "0,8"
    app.segmented_control[0].set_value(HOTEL).run()
    assert not app.exception and len(app.metric) == 4


def test_cache_isolation_and_key():
    from views import cached

    cached.clear()
    options = DEFAULTS[ROOM]
    frames, _ = cached(ROOM, **options)
    frames["normal"].loc[0, "temp_c"] = -999
    again, _ = cached(ROOM, **options)
    assert again["normal"].temp_c.iloc[0] != -999
    modified, _ = cached(ROOM, **dict(options, setpoint=24.0))
    assert modified["normal"].setpoint_c.iloc[0] == 24
    assert again["normal"].setpoint_c.iloc[0] == 23
