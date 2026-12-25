"""Arayüzün gösterdiği işaretler, zaman sınırları ve oturum davranışı."""

from io import BytesIO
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
    filter_journal,
    overall_reduction_pct,
    parse_number,
    rebound_minute,
    temperatures,
    validate_physics,
    zoom_interval,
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
from tek_oda.config import DURATIONS, START_S, Config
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
    assert rows["normal"]["release"] is None
    assert rows["guard"]["release"] < rows["tf"]["release"]
    assert csv_bytes(frames["I"]).startswith(b"\xef\xbb\xbf")
    fig = room_plot(frames, rows, (810, 1020), True)
    assert png(fig, title="Tek Oda").startswith(b"\x89PNG")
    assert "plotly.js" in fig.to_html(include_plotlyjs=True).lower()
    # Komutsuz Normal için yapay bitiş çizgisi eklenmemeli; başlangıç + komutlu bitişler çizilmeli.
    vlines = sorted({s.x0 for s in fig.layout.shapes if s.type == "line"})
    expected_lines = sorted(
        {START_S // 60}
        | {rows[k]["release"] for k in ("I", "guard", "tf") if rows[k]["release"]}
    )
    assert vlines == expected_lines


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
    assert signed_pct(None) == "Hesaplanamadı"
    assert signed_pct(-4.25) == "−%4,2"
    assert signed_pct(4.25) == "%4,2"
    assert change_label(-0.1) == "Güç artışı"
    assert decision_log([]).empty


def test_overall_vs_window_mean_percentage_and_zero_denominator():
    # İki farklı tabanlı pencerede pencere ortalaması %20,0 iken olay geneli %23,33... olur.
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

    path = Path(__file__).parents[1] / "app/streamlit_app.py"
    app = AppTest.from_file(str(path), default_timeout=25).run()
    app.segmented_control[0].set_value(ROOM).run()
    before_metrics = [m.value for m in app.metric]

    # Normal koşuda yapay geri dönüş/komut gösterilmemeli
    app.selectbox(key="room_case").select("normal").run()
    assert app.metric[2].value == "Komut yok"
    assert app.metric[3].value == "Komut yok"
    assert app.metric[5].value == "0 dk"

    # Fiziksel olarak geçersiz girdi motor çağrısını engellemeli ve son başarılı koşuyu korumalı
    app.selectbox(key="room_case").select("I").run()
    app.text_input(key="tek-oda_r").set_value("0").run()
    app.text_input(key="tek-oda_c").set_value("abc").run()
    app.button[0].click().run()
    assert app.error and app.warning
    assert [m.value for m in app.metric] == before_metrics

    # Geçerli girdiye dönülünce hata kalkmalı ve yeni koşu çalışmalı
    app.text_input(key="tek-oda_r").set_value("6,0").run()
    app.text_input(key="tek-oda_c").set_value("0,6").run()
    app.button[0].click().run()
    assert not app.error
    assert app.session_state["result_" + ROOM][0]["c"] == pytest.approx(0.6)


def test_journal_filters_unique_commands_and_reset():
    _, _, _, _, _, log = calculate(CONTROL, **DEFAULTS[CONTROL])
    chosen_rows = log[log["decision"] == "Seçildi"]
    assert not chosen_rows.empty
    # Her seçilen komut tek command_id taşır ve iki kez sayılmaz
    assert chosen_rows["command_id"].nunique() == len(chosen_rows)
    assert set(log["decision"].unique()) <= {"Seçildi", "Hazırlık", "Seçilmedi"}

    # Bağımlı filtrelerde geçersizleşen alt seçim None'a döner
    first_room = int(chosen_rows["room_id"].iloc[0])
    filtered, resolved = filter_journal(
        log, room_id=first_room, time_min=9999, decision="Seçildi"
    )
    assert resolved["time_min"][0] is None
    assert not filtered.empty and (filtered["room_id"] == first_room).all()
    assert (filtered["decision"] == "Seçildi").all()

    # Boş günlük güvenle işlenir
    empty_df, empty_res = filter_journal(decision_log([]), room_id=1)
    assert empty_df.empty and empty_res["room_id"] == (None, [])


def test_zoom_interval_and_window_highlight():
    assert zoom_interval((720, 1020), 0) == (720, 1020)
    z1 = zoom_interval((720, 1020), 1)
    z2 = zoom_interval((720, 1020), 2)
    assert z1[1] - z1[0] == 150
    assert z2[1] - z2[0] == 75
    assert zoom_interval((750, 770), 2, min_span=30) == (750, 770)

    aw, dw, _, win, _, _ = calculate(CONTROL, **DEFAULTS[CONTROL])
    fig = comparison(aw, dw, win, False, interval=z1, selected_window=765)
    assert list(fig.layout.xaxis.range) == [z1[0], z1[1]]
    assert any(
        s.type == "rect" and s.x0 == 765 and s.x1 == 780 for s in fig.layout.shapes
    )
    assert any("12:45–13:00" in (a.text or "") for a in fig.layout.annotations)
    assert png(fig).startswith(b"\x89PNG")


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


def test_simulation_call_count_not_retriggered_by_ui_interactions(monkeypatch):
    import streamlit as st
    import views

    calls = []

    def counted_calculate(*args, **kwargs):
        calls.append((args, kwargs))
        return calculate(*args, **kwargs)

    wrapped = st.cache_data(max_entries=8, show_spinner=False)(counted_calculate)
    monkeypatch.setattr(views, "cached", wrapped)

    path = Path(__file__).parents[1] / "app/streamlit_app.py"
    app = AppTest.from_file(str(path), default_timeout=25).run()
    assert len(calls) == 1

    # Taslak değişikliği, pencere seçimi, yakınlaştırma, aralık değişimi ve günlük filtresi hesabı yeniden başlatmamalı
    app.selectbox(key="2b_seed").select(7).run()
    assert len(calls) == 1
    app.selectbox(key="2b_window").select(2).run()
    assert len(calls) == 1
    app.button(key="zoom_2b_in").click().run()
    assert len(calls) == 1
    app.button(key="zoom_2b_reset").click().run()
    assert len(calls) == 1
    app.segmented_control(key="Olay ve dönüş").set_value("Tüm gün").run()
    assert len(calls) == 1
    assert not any(select.key == "journal_decision" for select in app.selectbox)
    app.session_state["journal_open"] = True
    app.run()
    app.selectbox(key="journal_decision").select("Seçildi").run()
    assert len(calls) == 1
    app.button(key="journal_clear").click().run()
    assert len(calls) == 1

    # Yeni koşu başlatılınca tam 1 kez hesaplanır ve günlük filtresi temizlenir
    app.button[0].click().run()
    assert len(calls) == 2

    # Önbellekteki ilk koşuya geri dönünce tekrar hesaplanmaz
    app.selectbox(key="2b_seed").select(1).run()
    app.button[0].click().run()
    assert len(calls) == 2


def test_zoom_buttons_reflect_limits_and_room_reset():
    path = Path(__file__).parents[1] / "app/streamlit_app.py"
    app = AppTest.from_file(str(path), default_timeout=25).run()
    assert app.button(key="zoom_2b_out").disabled
    assert app.button(key="zoom_2b_reset").disabled
    app.button(key="zoom_2b_in").click().run()
    app.button(key="zoom_2b_in").click().run()
    assert app.button(key="zoom_2b_in").disabled
    app.button(key="zoom_2b_reset").click().run()
    assert app.button(key="zoom_2b_out").disabled
    assert app.button(key="zoom_2b_reset").disabled
    app.segmented_control[0].set_value(ROOM).run()
    app.segmented_control(key="Müdahale çevresi").set_value("Tüm gün").run()
    app.button(key="zoom_tek-oda_in").click().run()
    app.button[1].click().run()
    assert app.segmented_control(key="Müdahale çevresi").value == "Müdahale çevresi"
    assert app.button(key="zoom_tek-oda_out").disabled


def test_focused_zoom_keeps_edge_of_event_visible():
    for focus in (757.5, 862.5):
        left, right = zoom_interval((720, 1020), 2, focus=focus)
        assert 720 <= left <= focus - 7.5
        assert focus + 7.5 <= right <= 1020
        assert right - left == 75


def test_unstable_room_parameters_are_rejected():
    # Δt/RC = 2, açık Euler kararlılık bölgesinin dışında.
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
