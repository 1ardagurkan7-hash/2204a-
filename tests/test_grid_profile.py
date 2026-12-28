"""Trafo sayaçlarının dakika ve pencere ölçeğindeki sınırları."""

import numpy as np
import pytest

from otel.dispatch import STOP
from otel.grid_profile import PLAN_KW, RATED_KW, external_kw, grid_metrics
from otel.transformer import PLAN_THRESHOLD_KW, RATED_THRESHOLD_KW


def test_external_and_return_plateau():
    assert (PLAN_KW, RATED_KW) == (PLAN_THRESHOLD_KW, RATED_THRESHOLD_KW)
    np.testing.assert_equal(external_kw("400"), np.full(1440, 400))
    np.testing.assert_equal(external_kw("420"), np.full(1440, 420))
    grid = external_kw("pik")
    assert grid[780] == 407
    np.testing.assert_equal(grid[STOP:STOP + 61], np.full(61, 404))
    np.testing.assert_allclose(np.diff(grid[780:STOP + 1]), -3 / 90)
    with pytest.raises(ValueError):
        external_kw("unknown")


def test_threshold_before_and_after_averaging():
    total = np.full(30, RATED_KW)
    total[0] += 3
    total[1] -= 3
    total[15:] += 2
    result = grid_metrics(total)
    assert result["minutes"] == 16
    assert result["kwh"] == pytest.approx(33 / 60)
    assert result["windows"] == 1
    assert result["kwh15"] == pytest.approx(0.5)
    assert grid_metrics(np.full(15, RATED_KW))["minutes"] == 0
