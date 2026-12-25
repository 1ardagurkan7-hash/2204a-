"""Aşama 2C — Altı kollu bileşen (ablasyon) deneyi. Komut: python -m otel.ablation"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

from otel.config import DEVELOPMENT_SEEDS, WINDOW_MIN as W, scenario
from otel.dispatch import (
    FOLLOW,
    LIMIT,
    RATES,
    REST,
    START,
    STOP,
    Dispatcher,
    scale,
)
from otel.paired import comfort, evaluate, managed, normal_forecast, percent
from otel.rebound import ReboundDispatcher
from otel.simulation import simulate
from tek_oda.config import MINUTE, PROFILES

ARMS = ("A", "B-rastgele", "D-adalet", "D-dönüş", "D", "E")
COMPARISONS = (
    ("D - B-rastgele", "D", "B-rastgele"),
    ("D - (D-adalet)", "D", "D-adalet"),
    ("D - (D-dönüş)", "D", "D-dönüş"),
    ("E - D", "E", "D"),
)


def clock_str(minute: int | None) -> str:
    if minute is None or pd.isna(minute):
        return ""
    m = int(minute)
    return f"{m // 60:02}:{m % 60:02}"


def span_str(start_min: int) -> str:
    return f"{clock_str(start_min)}–{clock_str(start_min + W)}"


def rank_no_fairness(options: list[dict]) -> dict:
    """D puanından geçmiş yük (0,3) çıkarılır; güç (0,5) ve süre (0,2) göreli ağırlıkları korunur."""
    gains = [o["gain_kw"] for o in options]
    elapsed = [o["elapsed_min"] for o in options if o["elapsed_min"] is not None]
    has_never = any(o["elapsed_min"] is None for o in options)
    if has_never and elapsed:
        lo_age = min(min(elapsed), REST)
        hi_age = max(elapsed) + REST
    w_gain = 0.5 / 0.7
    w_age = 0.2 / 0.7
    for o in options:
        age = o["elapsed_min"]
        if age is None:
            age_score = 1.0
        elif has_never:
            age_score = (age - lo_age) / (hi_age - lo_age)
        else:
            age_score = scale(age, elapsed)
        o["score"] = w_gain * scale(o["gain_kw"], gains) + w_age * age_score
    return max(options, key=lambda o: (o["score"], -o["room_id"]))


class NoFairnessDispatcher(Dispatcher):
    """D−adalet: yalnızca geçmiş müdahale yükü terimi kaldırılır; zorunlu dinlenme korunur."""

    def _select(self, options):
        return rank_no_fairness(options)


class CommonReturnDispatcher(Dispatcher):
    """D−dönüş: kademeli 14.30/14.35/14.40 bitişleri ortak 14.30 bitişine çevrilir."""

    def _step_target(self, now, expected, target):
        return target

    def _possible_ends(self, start):
        if not START <= start < STOP:
            return ()
        return (min(start + LIMIT, STOP),)


def make_random_dispatcher(seed: int, rate_pct: int) -> type[Dispatcher]:
    """B-rastgele: D ile aynı kurallar, yalnız aday sırası kol-bağımsız tohumlu RNG ile."""

    class RandomDispatcher(Dispatcher):
        def __init__(self, rate, normal_kw, base_kw, air, sun):
            super().__init__(rate, normal_kw, base_kw, air, sun)
            seq = np.random.SeedSequence(seed, spawn_key=(7, rate_pct))
            self._rng = np.random.default_rng(seq)

        def _select(self, options):
            ordered = sorted(options, key=lambda o: o["room_id"])
            idx = int(self._rng.integers(len(ordered)))
            return ordered[idx]

    return RandomDispatcher


def _rebound_minute(a_hotel: pd.DataFrame, d_hotel: pd.DataFrame) -> int | None:
    diff = (d_hotel.total_kw - a_hotel.total_kw).iloc[STOP:FOLLOW]
    if diff.max() <= 0:
        return None
    return STOP + int(diff.argmax())


def _command_stats(ctl: Dispatcher | None) -> dict:
    if ctl is None or not ctl.commands:
        return dict(
            command_count=0,
            total_room_min=0,
            distinct_rooms=0,
            active_before_stop=0,
            end_before_1430=0,
            end_1430=0,
            end_1435=0,
            end_1440=0,
            end_after_1440=0,
            end_comfort_early=0,
        )
    cmds = ctl.commands
    # Bitiş dakikası eksik kalmış komut varsa yakala
    for c in cmds:
        if "end_min" not in c or "duration_min" not in c:
            raise RuntimeError(f"Sonlanmamış komut kaydı: {c}")
    return dict(
        command_count=len(cmds),
        total_room_min=int(sum(c["duration_min"] for c in cmds)),
        distinct_rooms=len({c["room_id"] for c in cmds}),
        active_before_stop=sum(c["start_min"] < STOP <= c["end_min"] for c in cmds),
        end_before_1430=sum(c["end_min"] < STOP for c in cmds),
        end_1430=sum(c["end_min"] == STOP for c in cmds),
        end_1435=sum(c["end_min"] == STOP + 5 for c in cmds),
        end_1440=sum(c["end_min"] == STOP + 10 for c in cmds),
        end_after_1440=sum(c["end_min"] > STOP + 10 for c in cmds),
        end_comfort_early=sum(
            "konfor" in str(c.get("end_reason", "")) for c in cmds
        ),
    )


def _baseline_row(
    a,
    normal_kw: dict[int, float],
    profile_label: str,
    seed: int,
    rate: float,
) -> dict:
    rate_pct = round(rate * 100)
    block_id = f"{profile_label}_s{seed}_r{rate_pct}"
    event_a = a.windows.iloc[START // W : STOP // W]
    targets = np.array([normal_kw[t] * (1 - rate) for t in range(START, STOP, W)])
    a_vals = event_a.mean_kw.to_numpy()
    hits = int((a_vals <= targets).sum())
    excess_kwh = float(np.maximum(0.0, a_vals - targets).sum() * W / 60.0)
    peak_idx = int(a.windows.mean_kw.idxmax())
    peak_start_min = int(a.windows.loc[peak_idx, "start_s"] // MINUTE)
    dev_c_min, viol_c_min = comfort(a)
    return dict(
        block_id=block_id,
        profile=profile_label,
        seed=seed,
        rate_pct=rate_pct,
        arm="A",
        a_event_mean_kw=float(a_vals.mean()),
        event_mean_kw=float(a_vals.mean()),
        reduction_kw=0.0,
        overall_reduction_pct=0.0,
        window_mean_reduction_pct=0.0,
        hits=hits,
        excess_kwh=excess_kwh,
        rebound_kw=0.0,
        rebound_min=np.nan,
        rebound_time="",
        return_15m_kw=float(a.windows.mean_kw.iloc[STOP // W : FOLLOW // W].max()),
        day_peak_15m_kw=float(a.windows.mean_kw.max()),
        day_peak_start_min=peak_start_min,
        day_peak_time=span_str(peak_start_min),
        day_kwh=float(a.hotel.cumulative_kwh.iloc[-1]),
        violation_c_min=float(viol_c_min),
        deviation_c_min=float(dev_c_min),
        p90_p10_c=0.0,
        top_share_pct=np.nan,
        burden_c_min=0.0,
        **_command_stats(None),
    )


def _managed_row(
    a,
    day,
    ctl: Dispatcher,
    normal_kw: dict[int, float],
    profile_label: str,
    seed: int,
    rate: float,
    arm: str,
) -> dict:
    rate_pct = round(rate * 100)
    block_id = f"{profile_label}_s{seed}_r{rate_pct}"
    stats, win = evaluate(a, day, ctl, normal_kw)
    a_mean = float(win.a_kw.mean())
    d_mean = float(win.d_kw.mean())
    overall_pct = percent(a_mean - d_mean, a_mean)
    peak_idx = int(day.windows.mean_kw.idxmax())
    peak_start_min = int(day.windows.loc[peak_idx, "start_s"] // MINUTE)
    reb_min = _rebound_minute(a.hotel, day.hotel)
    top_share = stats["top_share_pct"] if stats["burden_c_min"] > 0 else np.nan
    return dict(
        block_id=block_id,
        profile=profile_label,
        seed=seed,
        rate_pct=rate_pct,
        arm=arm,
        a_event_mean_kw=a_mean,
        event_mean_kw=d_mean,
        reduction_kw=float(stats["reduction_kw"]),
        overall_reduction_pct=float(overall_pct) if overall_pct is not None else np.nan,
        window_mean_reduction_pct=float(stats["hotel_pct"])
        if pd.notna(stats["hotel_pct"])
        else np.nan,
        hits=int(stats["hits"]),
        excess_kwh=float(stats["excess_kwh"]),
        rebound_kw=float(stats["rebound_kw"]),
        rebound_min=float(reb_min) if reb_min is not None else np.nan,
        rebound_time=clock_str(reb_min),
        return_15m_kw=float(stats["d_return_kw"]),
        day_peak_15m_kw=float(stats["d_day_kw"]),
        day_peak_start_min=peak_start_min,
        day_peak_time=span_str(peak_start_min),
        day_kwh=float(stats["d_kwh"]),
        violation_c_min=float(stats["d_violation_c_min"]),
        deviation_c_min=float(stats["d_deviation_c_min"]),
        p90_p10_c=float(stats["p90_p10_c"])
        if stats["p90_p10_c"] is not None
        else np.nan,
        top_share_pct=float(top_share) if pd.notna(top_share) else np.nan,
        burden_c_min=float(stats["burden_c_min"]),
        **_command_stats(ctl),
    )


def run_seed_profile(args: tuple[tuple[int, int], int]) -> list[dict]:
    """Bir (profil, tohum) için A bir kez üretilir; 3 hedef × 6 kol eşleştirilir."""
    profile, seed = args
    profile_label = f"{profile[0]}-{profile[1]}"
    cfg = scenario(profile, 25, seed)
    a = simulate(cfg)
    if len(a.hotel) != 1440 or len(a.windows) != 96:
        raise RuntimeError(f"Eksik zaman aralığı: {profile_label} s={seed}")
    rooms, start_states = a.rooms, a.start_states
    actual_load = a.hotel.other_kw.to_numpy()
    forecast = normal_forecast(cfg, rooms, start_states)

    rows: list[dict] = []
    for rate in RATES:
        rate_pct = round(rate * 100)
        rows.append(_baseline_row(a, forecast, profile_label, seed, rate))
        arm_specs: list[tuple[str, type[Dispatcher]]] = [
            ("B-rastgele", make_random_dispatcher(seed, rate_pct)),
            ("D-adalet", NoFairnessDispatcher),
            ("D-dönüş", CommonReturnDispatcher),
            ("D", Dispatcher),
            ("E", ReboundDispatcher),
        ]
        for arm_name, cls in arm_specs:
            day, ctl = managed(
                cfg,
                rooms,
                start_states,
                forecast,
                rate,
                actual_load=actual_load,
                controller_cls=cls,
            )
            if len(day.hotel) != 1440 or len(day.windows) != 96:
                raise RuntimeError(f"Eksik zaman aralığı: {arm_name} {profile_label} s={seed}")
            if day.start_states != a.start_states:
                raise RuntimeError(f"Başlangıç durumu eşleşmedi: {arm_name} {profile_label} s={seed}")
            if not np.allclose(day.hotel.other_kw.to_numpy(), actual_load, atol=0.0):
                raise RuntimeError(f"Klima dışı yük eşleşmedi: {arm_name} {profile_label} s={seed}")
            rows.append(
                _managed_row(a, day, ctl, forecast, profile_label, seed, rate, arm_name)
            )
    return rows


def validate_runs(runs: pd.DataFrame) -> None:
    expected_rows = len(PROFILES) * len(DEVELOPMENT_SEEDS) * len(RATES) * len(ARMS)
    if len(runs) != expected_rows:
        raise RuntimeError(f"Beklenen {expected_rows} satır, bulunan {len(runs)}")
    for bid, grp in runs.groupby("block_id"):
        if set(grp["arm"]) != set(ARMS):
            raise RuntimeError(f"Eksik kol: {bid} -> {set(grp['arm'])}")
        if grp["a_event_mean_kw"].nunique() != 1:
            raise RuntimeError(f"Blokta tutarsız A referansı: {bid}")
    required_finite = [
        "a_event_mean_kw",
        "event_mean_kw",
        "reduction_kw",
        "overall_reduction_pct",
        "window_mean_reduction_pct",
        "hits",
        "excess_kwh",
        "rebound_kw",
        "return_15m_kw",
        "day_peak_15m_kw",
        "day_kwh",
        "violation_c_min",
        "p90_p10_c",
    ]
    for col in required_finite:
        if not np.isfinite(runs[col].to_numpy(dtype=float)).all():
            raise RuntimeError(f"Geçersiz (NaN/inf) değer: {col}")


def build_summary(runs: pd.DataFrame) -> pd.DataFrame:
    rows = []

    def agg_group(scope: str, profile: str, rate_pct: str | int, arm: str, df: pd.DataFrame) -> dict:
        n = len(df)
        hits_total = int(df["hits"].sum())
        windows_total = n * 8
        valid_top = df["top_share_pct"].dropna()
        return dict(
            scope=scope,
            profile=profile,
            rate_pct=rate_pct,
            arm=arm,
            runs=n,
            a_event_mean_kw=df["a_event_mean_kw"].mean(),
            event_mean_kw=df["event_mean_kw"].mean(),
            reduction_kw=df["reduction_kw"].mean(),
            overall_reduction_pct=df["overall_reduction_pct"].mean(),
            window_mean_reduction_pct=df["window_mean_reduction_pct"].mean(),
            hits_per_run=df["hits"].mean(),
            hits_total=hits_total,
            windows_total=windows_total,
            hit_rate_pct=100.0 * hits_total / windows_total,
            excess_kwh=df["excess_kwh"].mean(),
            rebound_kw=df["rebound_kw"].mean(),
            return_15m_kw=df["return_15m_kw"].mean(),
            day_peak_15m_kw=df["day_peak_15m_kw"].mean(),
            day_kwh=df["day_kwh"].mean(),
            violation_c_min=df["violation_c_min"].mean(),
            max_violation_c_min=df["violation_c_min"].max(),
            p90_p10_c=df["p90_p10_c"].mean(),
            top_share_pct=valid_top.mean() if len(valid_top) else np.nan,
            command_count=df["command_count"].mean(),
            total_room_min=df["total_room_min"].mean(),
            distinct_rooms=df["distinct_rooms"].mean(),
            active_before_stop=df["active_before_stop"].mean(),
            end_before_1430=df["end_before_1430"].mean(),
            end_1430=df["end_1430"].mean(),
            end_1435=df["end_1435"].mean(),
            end_1440=df["end_1440"].mean(),
            end_after_1440=df["end_after_1440"].mean(),
            end_comfort_early=df["end_comfort_early"].mean(),
        )

    for (profile, rate_pct, arm), grp in runs.groupby(["profile", "rate_pct", "arm"], sort=True):
        rows.append(agg_group("profil_hedef", str(profile), int(rate_pct), str(arm), grp))
    for (rate_pct, arm), grp in runs.groupby(["rate_pct", "arm"], sort=True):
        rows.append(agg_group("hedef", "Tümü", int(rate_pct), str(arm), grp))
    for arm in ARMS:
        grp = runs[runs["arm"] == arm]
        rows.append(agg_group("genel", "Tümü", "Tümü", arm, grp))
    return pd.DataFrame(rows)


def build_differences(runs: pd.DataFrame) -> pd.DataFrame:
    by_block = runs.set_index(["block_id", "arm"])
    block_meta = runs[["block_id", "profile", "seed", "rate_pct"]].drop_duplicates()
    rows = []
    for _, meta in block_meta.iterrows():
        bid = meta["block_id"]
        for label, left_arm, right_arm in COMPARISONS:
            left = by_block.loc[(bid, left_arm)]
            right = by_block.loc[(bid, right_arm)]
            rows.append(
                dict(
                    block_id=bid,
                    profile=meta["profile"],
                    seed=int(meta["seed"]),
                    rate_pct=int(meta["rate_pct"]),
                    comparison=label,
                    left_arm=left_arm,
                    right_arm=right_arm,
                    diff_reduction_kw=float(left["reduction_kw"] - right["reduction_kw"]),
                    diff_overall_pct=float(
                        left["overall_reduction_pct"] - right["overall_reduction_pct"]
                    ),
                    diff_hits=int(left["hits"] - right["hits"]),
                    diff_rebound_kw=float(left["rebound_kw"] - right["rebound_kw"]),
                    diff_day_peak_15m_kw=float(
                        left["day_peak_15m_kw"] - right["day_peak_15m_kw"]
                    ),
                    diff_violation_c_min=float(
                        left["violation_c_min"] - right["violation_c_min"]
                    ),
                    diff_p90_p10_c=float(left["p90_p10_c"] - right["p90_p10_c"]),
                    diff_command_count=int(
                        left["command_count"] - right["command_count"]
                    ),
                    diff_total_room_min=int(
                        left["total_room_min"] - right["total_room_min"]
                    ),
                )
            )
    return pd.DataFrame(rows)


def plot_ablation(runs: pd.DataFrame, output: Path) -> None:
    from matplotlib.figure import Figure
    from matplotlib.ticker import FuncFormatter

    palette = {
        "A": "#17324D",
        "B-rastgele": "#64748B",
        "D-adalet": "#7C3AED",
        "D-dönüş": "#D97706",
        "D": "#B45309",
        "E": "#00645E",
    }
    short_labels = ["A", "B-rast.", "D−adalet", "D−dönüş", "D", "E"]
    panels = [
        ("reduction_kw", "Olay içi ortalama azaltım (A − kol)", "kW"),
        ("rebound_kw", "Dönüş ek piki (14:30–16:30, maks. dakikalık)", "kW"),
        ("day_peak_15m_kw", "Günlük en yüksek 15 dk ortalama güç", "kW"),
        ("p90_p10_c", "Adalet dağılımı (P90 − P10)", "°C"),
    ]
    rng = np.random.default_rng(2204)
    fig = Figure(figsize=(12.2, 8.2), layout="constrained")
    axes = fig.subplots(2, 2).ravel()
    fig.suptitle(
        "Aşama 2C · 25 Odalı Otelde Altı Kolun Bileşen Karşılaştırması (60 Eşleştirilmiş Koşul)",
        color="#17324D",
        fontsize=13.5,
        fontweight="bold",
    )
    for ax, (col, title, unit) in zip(axes, panels, strict=True):
        positions = np.arange(len(ARMS))
        grouped = [runs.loc[runs["arm"] == arm, col].to_numpy(dtype=float) for arm in ARMS]
        bp = ax.boxplot(
            grouped,
            positions=positions,
            widths=0.46,
            patch_artist=True,
            showfliers=False,
            medianprops={"color": "#111827", "linewidth": 1.8},
            whiskerprops={"color": "#475569", "linewidth": 1.1},
            capprops={"color": "#475569", "linewidth": 1.1},
        )
        for patch, arm in zip(bp["boxes"], ARMS, strict=True):
            patch.set_facecolor(palette[arm])
            patch.set_alpha(0.32)
            patch.set_edgecolor(palette[arm])
            patch.set_linewidth(1.3)
        for idx, (arm, vals) in enumerate(zip(ARMS, grouped, strict=True)):
            jitter = rng.uniform(-0.14, 0.14, size=len(vals))
            ax.scatter(
                np.full(len(vals), idx) + jitter,
                vals,
                color=palette[arm],
                alpha=0.55,
                s=16,
                edgecolors="none",
                zorder=3,
            )
            ax.scatter(
                [idx],
                [float(np.mean(vals))],
                color="white",
                edgecolors="#111827",
                marker="D",
                s=28,
                linewidths=1.0,
                zorder=4,
            )
        ax.set_xticks(positions, short_labels)
        ax.set_ylabel(unit)
        ax.set_title(title, fontsize=11, color="#17324D", pad=8)
        ax.yaxis.set_major_formatter(
            FuncFormatter(lambda v, _: f"{v:.3g}".replace(".", ","))
        )
        ax.grid(axis="y", alpha=0.28)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
        if col == "reduction_kw":
            ax.axhline(0.0, color="#64748B", lw=0.9, ls="--")
    fig.supxlabel(
        "Kutu: çeyrekler arası (IQR), kalın çizgi: medyan, beyaz eşkenar dörtgen: ortalama, noktalar: 60 geliştirme koşulu (2 profil × 10 tohum × 3 hedef).",
        fontsize=8.8,
        color="#334E68",
    )
    fig.savefig(output / "karsilastirma.png", dpi=160, facecolor="white")


def run(output: Path = Path("docs/kucuk-otel/2c"), workers: int = 4) -> None:
    output.mkdir(parents=True, exist_ok=True)
    tasks = list(product(PROFILES, DEVELOPMENT_SEEDS))
    records: list[dict] = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i, rows in enumerate(pool.map(run_seed_profile, tasks), 1):
            records.extend(rows)
            print(f"[2C] {i}/{len(tasks)} tamamlandı ({tasks[i - 1]})", flush=True)
    runs = pd.DataFrame(records)
    runs["arm"] = pd.Categorical(runs["arm"], categories=list(ARMS), ordered=True)
    runs = runs.sort_values(["profile", "seed", "rate_pct", "arm"]).reset_index(drop=True)
    runs["arm"] = runs["arm"].astype(str)
    validate_runs(runs)
    summary = build_summary(runs)
    diffs = build_differences(runs)

    runs.to_csv(output / "kosular.csv", index=False, float_format="%.10g")
    summary.to_csv(output / "ozet.csv", index=False, float_format="%.10g")
    diffs.to_csv(output / "farklar.csv", index=False, float_format="%.10g")
    plot_ablation(runs, output)
    print(
        f"[2C] Kaydedildi: {len(runs)} koşu, {len(summary)} özet, {len(diffs)} eşleştirilmiş fark -> {output}",
        flush=True,
    )


if __name__ == "__main__":
    run()
