"""%10 trafo deneyi. python -m otel.predictive_validation [--blind]"""

import argparse
import os
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

from otel.config import DEVELOPMENT_SEEDS, scenario
from otel.dispatch import Dispatcher, FOLLOW, START, STOP, W
from otel.grid_profile import GRIDS, external_kw, grid_metrics
from otel.paired import comfort, fairness, managed, normal_forecast, recovery
from otel.predictive import controller
from otel.rebound import ReboundDispatcher
from otel.simulation import measure, simulate
from tek_oda.config import PROFILES

BLIND = tuple(range(201, 221))
OUTPUT = Path("docs/trafo/ongorucu")
PERIODS = {"day": slice(None), "event": slice(START, STOP), "return": slice(STOP, FOLLOW)}


def metrics(a, day, ctl, forecast):
    event = PERIODS["event"]
    power = day.hotel.total_kw.to_numpy()
    base = a.hotel.total_kw.to_numpy()
    reduction = (base[event] - power[event]).mean()
    loads = [ctl.burden[r.room_id] if ctl else 0 for r in day.rooms if r.guest and r.guest.permitted]
    targets = [forecast[t] * 0.9 for t in range(START, STOP, W)]
    return dict(
        reduction_kw=reduction, reduction_pct=100 * reduction / base[event].mean(),
        hits=int((power[event].reshape(-1, W).mean(axis=1) <= targets).sum()),
        rebound_kw=recovery(a.hotel, day.hotel), violation=comfort(day)[1],
        hotel_peak=day.windows.mean_kw.max(), commands=len(ctl.commands) if ctl else 0,
        **fairness(loads, len(power)),
    )


@lru_cache(maxsize=1)
def initial_day(profile, seed):
    cfg = scenario(profile, 100, seed)
    base = simulate(cfg)
    return base, normal_forecast(cfg, base.rooms, base.start_states)


def block(job):
    profile, seed, offset, folder = job
    path = folder / f"{profile[0]}_{seed}_{offset}.csv"
    if path.exists():
        return pd.read_csv(path)
    base, forecast = initial_day(profile, seed)
    cfg, rooms, states = base.config, base.rooms, base.start_states
    other = base.hotel.other_kw.to_numpy()
    a = measure(cfg, rooms, states, other=other, outdoor_offset_c=offset) if offset else base
    records = []

    def run(arm, cls, grids):
        day, ctl = (a, None) if cls is None else managed(
            cfg, rooms, states, forecast, 0.10, actual_load=other,
            outdoor_offset_c=offset, controller_cls=cls,
        )
        stats = metrics(a, day, ctl, forecast)
        for grid in grids:
            total = day.hotel.total_kw.to_numpy() + external_kw(grid)
            row = dict(profile=profile[0], seed=seed, offset=offset, grid=grid, arm=arm, **stats)
            for name, span in PERIODS.items():
                for key, value in grid_metrics(total[span]).items():
                    row[f"{name}_{key}"] = value
            records.append(row)

    run("A", None, GRIDS)
    run("D", Dispatcher, GRIDS)
    run("E", ReboundDispatcher, GRIDS)
    for grid in GRIDS:
        run("F0", controller(grid, False), [grid])
        run("F", controller(grid), [grid])
    frame = pd.DataFrame(records)
    tmp = path.with_suffix(f".{os.getpid()}.tmp")
    frame.to_csv(tmp, index=False)
    tmp.replace(path)
    print(path.name, flush=True)
    return pd.read_csv(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--blind", action="store_true")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    seeds = BLIND if args.blind else DEVELOPMENT_SEEDS
    digest = sha256()
    for path in sorted(Path("src").glob("*/*.py")):
        digest.update(path.read_bytes())
    folder = Path("sonuclar") / digest.hexdigest()[:16]
    folder.mkdir(parents=True, exist_ok=True)
    jobs = product(PROFILES, seeds, (-1, 0, 1), [folder])
    with ProcessPoolExecutor(args.workers) as pool:
        df = pd.concat(pool.map(block, jobs, chunksize=3), ignore_index=True)
    keys = ["profile", "seed", "offset", "grid", "arm"]
    if df.duplicated(keys).any() or len(df) != len(seeds) * 90 or set(df.seed) != set(seeds):
        raise ValueError("Eksik veya tekrarlı deney matrisi")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT / ("kor.csv" if args.blind else "gelistirme.csv"), index=False)


if __name__ == "__main__":
    main()
