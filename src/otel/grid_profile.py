"""Sentetik dış yük tahmini ve gerçekleşen trafo ölçümleri (docs/parametreler.md)."""

import numpy as np

from otel.config import WINDOW_MIN as W
from tek_oda.config import DAY_S, MINUTE

RATED_KW = 500 * 0.95
PLAN_KW = RATED_KW * 0.95
GRIDS = ("400", "pik", "420")
MINUTES = DAY_S // MINUTE


def external_kw(grid):
    if grid not in GRIDS:
        raise ValueError("Bilinmeyen dış yük")
    if grid != "pik":
        return np.full(MINUTES, float(grid))
    return np.interp(
        np.arange(MINUTES),
        [0, 480, 690, 750, 780, 870, 900, 930, 990, 1200, 1440],
        [330, 370, 395, 404, 407, 404, 404, 404, 400, 380, 330],
    )


def grid_metrics(total):
    """Dakika serisi ve sabit pencere serisi ayrı eşiklenir."""
    windows = total.reshape(-1, W).mean(axis=1)
    excess = np.maximum(total - RATED_KW, 0)
    return dict(
        peak_kw=total.max(), peak15_kw=windows.max(),
        minutes=int(np.count_nonzero(excess)), kwh=excess.sum() / 60,
        windows=int((windows > RATED_KW).sum()),
        kwh15=np.maximum(windows - RATED_KW, 0).sum() * W / 60,
        plan_kwh=np.maximum(total - PLAN_KW, 0).sum() / 60,
    )
