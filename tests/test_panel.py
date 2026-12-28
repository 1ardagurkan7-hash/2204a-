"""Arayüzün gösterdiği işaretler, zaman sınırları ve oturum davranışı."""

from io import BytesIO
from pathlib import Path

import pandas as pd
import pytest
from charts import comfort_spec, png_from_frame, power_frame, power_spec, room_frame
from scenarios import (
    CONTROL,
    DEFAULTS,
    HOTEL,
    PANEL_DEFAULTS,
    ROOM,
    calculate,
    change_label,
    comfort_gaps,
    comparison_frames,
    csv_bytes,
    decision_log,
    filter_journal,
    jury_run,
    overall_reduction_pct,
    parse_number,
    rebound_minute,
    temperatures,
    validate_physics,
)
from streamlit.testing.v1 import AppTest
from views import pct, signed_pct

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

APP = Path(__file__).parents[1] / "app/streamlit_app.py"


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
    assert rows["normal"]["release"] is None
    assert rows["guard"]["release"] < rows["tf"]["release"]
    assert csv_bytes(frames["I"]).startswith(b"\xef\xbb\xbf")
    temp = room_frame(frames, "temp_c")
    assert png_from_frame(
        temp, ["Normal", "15 dk müdahale", "60 dk stres", "Korumalı"], "Tek Oda", "°C"
    ).startswith(b"\x89PNG")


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
    assert stats["overall_hotel_pct"] == pytest.approx(
        100.0 * (win.a_kw.mean() - win.d_kw.mean()) / win.a_kw.mean()
    )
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
    packed = jury_run(25, (29, 40), seed=1, rate=0.1, bias=bias)
    frame = power_frame(
        packed["a"].windows, packed["d_arm"].power, packed["e_arm"].power, packed["d_arm"].windows
    )
    spec = power_spec(frame)
    assert spec["tooltip"]["trigger"] == "axis"
    assert spec["dataZoom"]
    names = [series["name"] for series in spec["series"]]
    assert names == [
        "Müdahalesiz (Normal)",
        "Klasik Yönetim (D)",
        "Dönüş Korumalı Yönetim (E)",
        "Hedef Tavanı",
    ]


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
    assert signed_pct(None) == "Hesaplanamadı"
    assert signed_pct(-4.25) == "−%4,2"
    assert signed_pct(4.25) == "%4,2"
    assert change_label(-0.1) == "Güç artışı"
    assert decision_log([]).empty


def test_overall_vs_window_mean_percentage_and_zero_denominator():
    win = pd.DataFrame({"a_kw": [100.0, 200.0], "d_kw": [90.0, 140.0]})
    window_mean_pct = float((100.0 * (win.a_kw - win.d_kw) / win.a_kw).mean())
    overall = overall_reduction_pct(win)
    assert window_mean_pct == pytest.approx(20.0)
    assert overall == pytest.approx(100.0 * 70.0 / 300.0)
    assert overall != pytest.approx(window_mean_pct)

    zero_win = pd.DataFrame({"a_kw": [0.0, 0.0], "d_kw": [0.0, 1.0]})
    assert overall_reduction_pct(zero_win) is None
    assert signed_pct(overall_reduction_pct(zero_win)) == "Hesaplanamadı"

    increase_win = pd.DataFrame({"a_kw": [100.0, 100.0], "d_kw": [105.0, 105.0]})
    assert overall_reduction_pct(increase_win) == pytest.approx(-5.0)
    assert signed_pct(overall_reduction_pct(increase_win)) == "−%5,0"


def test_physics_validation_and_recovery_in_app():
    assert parse_number("0,5") == pytest.approx(0.5)
    assert parse_number("2.25") == pytest.approx(2.25)
    assert pd.isna(parse_number(""))
    assert pd.isna(parse_number("abc"))

    bad = {
        "setpoint": float("nan"),
        "delta": 0.0,
        "r": -1.0,
        "c": 0.0,
        "cop": -2.0,
        "qi": -0.1,
        "solar_peak": float("inf"),
    }
    errs = dict(validate_physics(bad))
    assert set(errs) == {"setpoint", "delta", "r", "c", "cop", "qi", "solar_peak"}
    assert validate_physics(DEFAULTS[ROOM]) == []

    app = AppTest.from_file(str(APP), default_timeout=40).run()
    assert not app.metric
    app.slider(key="room_count").set_value(1).run()
    app.button(key="start_run").click().run()
    assert not app.exception and len(app.metric) == 4
    before = [m.value for m in app.metric]
    app.text_input(key="phys_r").set_value("0").run()
    app.text_input(key="phys_c").set_value("abc").run()
    app.button(key="start_run").click().run()
    assert app.error and app.warning
    assert [m.value for m in app.metric] == before
    app.text_input(key="phys_r").set_value("25").run()
    app.text_input(key="phys_c").set_value("0,5").run()
    app.button(key="start_run").click().run()
    assert not app.error
    assert app.session_state["last_success"][0]["c"] == pytest.approx(0.5)


def test_journal_filters_unique_commands_and_reset():
    _, _, _, _, _, log = calculate(CONTROL, **DEFAULTS[CONTROL])
    chosen_rows = log[log["decision"] == "Seçildi"]
    assert not chosen_rows.empty
    assert chosen_rows["command_id"].nunique() == len(chosen_rows)
    assert set(log["decision"].unique()) <= {"Seçildi", "Hazırlık", "Seçilmedi"}

    first_room = int(chosen_rows["room_id"].iloc[0])
    filtered, resolved = filter_journal(
        log, room_id=first_room, time_min=9999, decision="Seçildi"
    )
    assert resolved["time_min"][0] is None
    assert not filtered.empty and (filtered["room_id"] == first_room).all()
    assert (filtered["decision"] == "Seçildi").all()

    empty_df, empty_res = filter_journal(decision_log([]), room_id=1)
    assert empty_df.empty and empty_res["room_id"] == (None, [])


def test_comfort_chart_and_offline_png():
    packed = jury_run(25, (29, 40), seed=1, rate=0.1, bias=False)
    gaps = comfort_gaps(packed["e"]).assign(
        klasik_en_yuksek_fark_c=comfort_gaps(packed["d"])["en_yuksek_fark_c"].to_numpy()
    )
    pd.testing.assert_frame_equal(gaps, packed["comfort"])
    spec = comfort_spec(gaps)
    assert spec["series"][2]["name"] == "Konfor üst sınırı (+1,0 °C)"
    assert spec["series"][3]["name"] == "En yüksek sıcaklık farkı (D)"
    assert gaps["konfor_siniri_c"].eq(1.0).all()
    png = png_from_frame(
        gaps,
        [
            "ortalama_fark_c",
            "en_yuksek_fark_c",
            "klasik_en_yuksek_fark_c",
            "konfor_siniri_c",
        ],
        "Konfor",
        "°C",
    )
    assert png.startswith(b"\x89PNG")


def test_opening_screen_has_no_results_until_start():
    app = AppTest.from_file(str(APP), default_timeout=40).run()
    assert not app.exception
    assert not app.metric
    assert not app.get("echarts_chart")
    assert app.slider(key="room_count").value == 25
    app.button(key="start_run").click().run()
    assert not app.exception
    assert len(app.metric) == 4
    assert all(
        m.proto.direction == m.proto.MetricDirection.NONE for m in app.metric
    )
    assert len(app.get("echarts_chart")) == 2
    original = [m.value for m in app.metric]
    app.slider(key="room_count").set_value(30).run()
    assert app.warning and [m.value for m in app.metric] == original
    app.button(key="start_run").click().run()
    assert app.session_state["last_success"][0]["room_count"] == 30


def test_one_room_uses_laboratory_and_hides_hotel_target():
    app = AppTest.from_file(str(APP), default_timeout=40).run()
    app.slider(key="room_count").set_value(1).run()
    assert not any(getattr(w, "key", None) == "rate" for w in app.segmented_control)
    app.button(key="start_run").click().run()
    assert not app.exception
    assert app.session_state["last_success"][1]["kind"] == "room"
    assert len(app.metric) == 4
    assert len(app.get("echarts_chart")) == 2


def test_cache_isolation_and_key():
    from views import cached

    cached.clear()
    first = cached(25, (29, 40), seed=1, rate=0.1, bias=False)
    first["comfort"].loc[0, "ortalama_fark_c"] = -999
    again = cached(25, (29, 40), seed=1, rate=0.1, bias=False)
    assert again["comfort"].ortalama_fark_c.iloc[0] != -999
    changed = cached(25, (29, 40), seed=2, rate=0.1, bias=False)
    assert changed["a"].config.seed == 2


def test_simulation_call_count_not_retriggered_by_ui_interactions(monkeypatch):
    import streamlit as st
    import views

    calls = []

    def counted(*args, **kwargs):
        calls.append((args, kwargs))
        return jury_run(*args, **kwargs)

    wrapped = st.cache_data(max_entries=8, show_spinner=False)(counted)
    monkeypatch.setattr(views, "cached", wrapped)

    app = AppTest.from_file(str(APP), default_timeout=40).run()
    assert len(calls) == 0
    app.button(key="start_run").click().run()
    assert len(calls) == 1
    app.slider(key="room_count").set_value(20).run()
    assert len(calls) == 1
    app.segmented_control(key="power_range").set_value("24 saat").run()
    assert len(calls) == 1
    app.session_state["science_open"] = True
    app.run()
    app.selectbox(key="journal_decision").select("Seçildi").run()
    assert len(calls) == 1
    app.button(key="journal_clear").click().run()
    assert len(calls) == 1
    app.button(key="start_run").click().run()
    assert len(calls) == 2


def test_unstable_room_parameters_are_rejected():
    params = {**DEFAULTS[ROOM], "r": 1.0, "c": 1 / 120}
    assert "c" in dict(validate_physics(params))


def test_csv_keeps_successful_scenario_values_and_source():
    data = pd.DataFrame({"power_kw": [1.25]})
    params = {**DEFAULTS[ROOM], "c": 0.65, "cop": 4.0}
    exported = csv_bytes(data, params)
    assert exported.startswith(b"\xef\xbb\xbf")
    read_back = pd.read_csv(BytesIO(exported), sep=";", decimal=",")
    assert read_back.loc[0].to_dict() == {
        "power_kw": 1.25,
        "dış_hava_alt_c": 27,
        "dış_hava_üst_c": 37,
        "hedef_sıcaklık_c": 23.0,
        "müdahale_c": 1.0,
        "r_k_kw": 25.0,
        "c_kwh_k": 0.65,
        "cop": 4.0,
        "iç_kazanç_kw": 0.15,
        "güneş_kazancı_kw": 0.4,
    }
    assert data.columns.tolist() == ["power_kw"]
    assert PANEL_DEFAULTS["room_count"] == 25
