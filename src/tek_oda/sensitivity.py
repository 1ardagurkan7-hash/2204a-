"""Tek yönlü parametre duyarlılığı ve sabit koşullarda analitik doğrulama."""

from dataclasses import replace

import numpy as np
import pandas as pd

from tek_oda.config import DURATIONS, FINE_S, HOUR, Config
from tek_oda.experiment import run
from tek_oda.metrics import compare, compressor_regimes
from tek_oda.physics import analytic_temperature, next_temperature

__all__ = ["SENSITIVITY_GRID", "run_sensitivity", "analytic_validation"]

# Mevcut parametre tablosundaki aralıklar (c, r, cop) ve VARSAYIM taramaları (kp, ti_min, band).
SENSITIVITY_GRID: dict[str, tuple[float, ...]] = {
    "c": (0.1, 0.35, 0.5, 0.65, 1.5),
    "r": (17.5, 25.0, 32.5),
    "kp": (0.5, 1.0, 2.0),
    "ti_min": (10.0, 20.0, 40.0, 60.0),
    "cop": (2.5, 3.0, 4.0),
    "band": (0.25, 0.5, 0.75),
}


def run_sensitivity(
    base_cfg: Config | None = None,
    *,
    grid: dict[str, tuple[float, ...]] | None = None,
    cases: tuple[str, ...] = ("I", "tf"),
) -> pd.DataFrame:
    """Her parametreyi tek başına değiştirerek güç, sıcaklık ve geri dönüş etkisini ölç."""
    cfg0 = Config() if base_cfg is None else base_cfg
    scan = SENSITIVITY_GRID if grid is None else grid
    rows = []
    for param, values in scan.items():
        base_val = getattr(cfg0, param)
        for val in values:
            cfg = replace(cfg0, **{param: val})
            frames = run(cfg)
            normal = frames["normal"]
            for case in cases:
                frame = frames[case]
                duration_s = DURATIONS[case]
                metrics = compare(normal, frame, duration_s, cfg)
                regimes = compressor_regimes(normal, frame, duration_s, cfg)
                rows.append({
                    "parameter": param,
                    "value": val,
                    "is_baseline": bool(val == base_val),
                    "case": case,
                    **metrics,
                    **regimes,
                })
    return pd.DataFrame(rows)


def analytic_validation(
    base_cfg: Config | None = None,
    *,
    outdoor_c: float = 35.0,
    solar_kw: float = 0.4,
    hours: float = 4.0,
) -> pd.DataFrame:
    """Sabit dış koşullarda ileri Euler sonucunu 1R1C analitik çözümüyle karşılaştır."""
    cfg0 = Config() if base_cfg is None else base_cfg
    scenarios = [
        ("serbest_isinma", 23.0, 0.0),
        ("sabit_sogutma", 25.0, 1.5),
    ]
    rows = []
    for name, t0, q_kw in scenarios:
        for dt_s in (cfg0.dt_s, FINE_S):
            cfg = replace(cfg0, dt_s=dt_s)
            steps = int(round(hours * HOUR / dt_s))
            times_h = np.arange(0, steps + 1) * dt_s / HOUR  # {h}
            euler = np.empty(steps + 1, dtype=float)
            euler[0] = t0
            temp = t0
            for i in range(steps):
                temp = next_temperature(temp, outdoor_c, solar_kw, q_kw, cfg)
                euler[i + 1] = temp
            exact = np.asarray(
                analytic_temperature(times_h, t0, outdoor_c, solar_kw, q_kw, cfg),
                dtype=float,
            )
            err = np.abs(euler - exact)
            rows.append({
                "scenario": name,
                "dt_s": dt_s,
                "hours": hours,
                "t0_c": t0,
                "q_kw": q_kw,
                "euler_end_c": float(euler[-1]),
                "analytic_end_c": float(exact[-1]),
                "max_abs_err_c": float(err.max()),
                "final_abs_err_c": float(err[-1]),
            })
    return pd.DataFrame(rows)
