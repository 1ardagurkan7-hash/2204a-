"""Analitik doğrulama, konfor korumalı erken sonlandırma, rejim ve duyarlılık testleri."""

from dataclasses import replace

import pytest

from tek_oda.config import DURATIONS, Config
from tek_oda.experiment import run, run_guarded, warm_up
from tek_oda.metrics import balance_error, compare, compressor_regimes
from tek_oda.physics import analytic_temperature
from tek_oda.sensitivity import analytic_validation, run_sensitivity


def test_analytic_temperature_matches_boundary_and_steady_state():
    cfg = Config()
    t0, outdoor, solar, q = 23.0, 35.0, 0.4, 0.0
    t_inf = outdoor + cfg.r * (cfg.qi + solar - q)

    assert analytic_temperature(0.0, t0, outdoor, solar, q, cfg) == pytest.approx(t0)
    assert analytic_temperature(500.0, t0, outdoor, solar, q, cfg) == pytest.approx(t_inf, abs=1e-6)


def test_euler_matches_analytic_solution_with_first_order_convergence():
    df = analytic_validation(Config(), hours=4.0)

    for scenario in ("serbest_isinma", "sabit_sogutma"):
        sub = df[df["scenario"] == scenario].set_index("dt_s")
        err_60 = float(sub.loc[60, "max_abs_err_c"])
        err_10 = float(sub.loc[10, "max_abs_err_c"])
        assert err_60 < 5e-3
        assert err_10 < 1e-3
        # İleri Euler O(dt) yakınsama: adım 6 kat küçülünce hata ~6 kat azalır.
        ratio = err_60 / err_10
        assert 5.5 < ratio < 6.5


@pytest.mark.parametrize("low, high", [(27, 37), (29, 40)])
def test_guarded_scenario_prevents_comfort_violation_with_margin(low, high):
    cfg = Config(low=low, high=high)
    initial = warm_up(cfg)
    normal = run(cfg, initial=initial)["normal"]
    guarded = run_guarded(cfg, duration_s=DURATIONS["tf"], margin_c=0.3, initial=initial)

    details = compare(normal, guarded, DURATIONS["tf"], cfg)

    assert balance_error(guarded, cfg) < 1e-3
    assert details["actual_command_min"] < 60.0
    assert details["comfort_violation_min"] == 0.0
    assert details["max_temp_c"] <= cfg.setpoint + cfg.delta


def test_guarded_scenario_rejects_invalid_bounds():
    cfg = Config()
    with pytest.raises(ValueError):
        run_guarded(cfg, margin_c=-0.1)
    with pytest.raises(ValueError):
        run_guarded(cfg, comfort_limit_c=0.0)


def test_default_fifteen_minute_command_is_full_compressor_shutoff():
    cfg = Config(low=27, high=37)
    frames = run(cfg)
    regimes = compressor_regimes(frames["normal"], frames["I"], DURATIONS["I"], cfg)

    assert regimes["off_min"] == 15.0
    assert regimes["throttled_min"] == 0.0
    assert regimes["unchanged_min"] == 0.0
    assert regimes["elevated_min"] == 0.0


def test_small_setpoint_step_produces_inverter_throttling_without_shutoff():
    # delta=0.1 K < band=0.5 K olduğu için kompresör kapanmaz, kapasite kısılır.
    cfg = replace(Config(low=27, high=37), delta=0.1)
    frames = run(cfg)
    regimes = compressor_regimes(frames["normal"], frames["I"], DURATIONS["I"], cfg)
    details = compare(frames["normal"], frames["I"], DURATIONS["I"], cfg)

    total_min = (
        regimes["off_min"]
        + regimes["throttled_min"]
        + regimes["unchanged_min"]
        + regimes["elevated_min"]
    )
    assert total_min == pytest.approx(details["actual_command_min"])
    assert regimes["off_min"] == 0.0
    assert regimes["throttled_min"] > 0.0


def test_extended_compare_metrics_are_consistent():
    cfg = Config(low=27, high=37)
    frames = run(cfg)
    details = compare(frames["normal"], frames["I"], DURATIONS["I"], cfg)

    assert details["deferred_kwh"] > 0.0
    assert details["extra_kwh"] >= details["return_net_kwh"]
    assert details["max_temp_dev_c"] >= 0.0
    assert details["comfort_violation_min"] == 0.0
    assert details["comfort_violation_k_min"] == 0.0


def test_sensitivity_scan_shows_rebound_peak_grows_with_kp():
    df = run_sensitivity(Config(), grid={"kp": (0.5, 1.0, 2.0)}, cases=("I",))
    peaks = df.sort_values("value")["peak_extra_kw"].to_list()

    assert len(peaks) == 3
    assert peaks[0] < peaks[1] < peaks[2]
