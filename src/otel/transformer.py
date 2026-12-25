"""Tek 100 odalı otelin 500 kVA sanal trafo üzerindeki yük yansıması.

Komut:
    python -m otel.transformer

Çıktılar `docs/trafo/` altında üretilir:
    - kosular.csv
    - ozet.csv
    - trafo.png
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from otel.config import TEST_SEEDS, WINDOW_MIN as W, scenario
from otel.dispatch import Dispatcher, FOLLOW, START, STOP
from otel.paired import managed, normal_forecast
from otel.rebound import ReboundDispatcher
from otel.simulation import simulate
from tek_oda.config import DAY_S, HOUR, MINUTE, PROFILES

OUT_DIR = Path("docs/trafo")

ROOM_COUNT = 100
OCCUPANCY = 0.80
PARTICIPATION = 1.0
BASE_LOAD_KW = 40.0
TARGET_RATE = 0.10
OUTDOOR_OFFSET_C = 0.0

SEEDS = TEST_SEEDS  # 101..110
ARMS = ("A", "D", "E")

PF = 0.95
TRAFO_RATED_KVA = 500.0
PLAN_THRESHOLD_KVA = 475.0
PLAN_THRESHOLD_KW = PLAN_THRESHOLD_KVA * PF  # 451.25 kW
RATED_THRESHOLD_KW = TRAFO_RATED_KVA * PF  # 475.0 kW

SCENARIOS: tuple[tuple[str, float], ...] = (
    ("ana_400kw", 400.0),
    ("stres_420kw", 420.0),
)
THRESHOLDS: tuple[tuple[str, float, float], ...] = (
    ("plan_451_25kw", PLAN_THRESHOLD_KW, PLAN_THRESHOLD_KVA),
    ("anma_475kw", RATED_THRESHOLD_KW, TRAFO_RATED_KVA),
)
PERIODS: tuple[tuple[str, int, int], ...] = (
    ("gunluk", 0, DAY_S // MINUTE),
    ("yonetim", START, STOP),
    ("donus", STOP, FOLLOW),
)

EXAMPLE_PROFILE = "29-40"
EXAMPLE_SEED = 101

ARM_COLORS = {
    "A": "#264653",
    "D": "#2A9D8F",
    "E": "#E76F51",
}


def profile_label(profile: tuple[float, float]) -> str:
    return f"{int(profile[0])}-{int(profile[1])}"


def longest_true_run(mask: np.ndarray) -> int:
    """Ardışık True elemanlarının en uzun dizisi."""
    if not mask.any():
        return 0
    padded = np.concatenate(([False], mask, [False]))
    changes = np.diff(padded.astype(int))
    starts = np.flatnonzero(changes == 1)
    ends = np.flatnonzero(changes == -1)
    return int((ends - starts).max())


def evaluate_series(
    arm_p: np.ndarray,
    ref_a_p: np.ndarray,
    other_p: np.ndarray,
    bg_kw: float,
    threshold_kw: float,
    resolution: str,
) -> dict[str, float | int]:
    """Tek dönem ve çözünürlük için trafo ve aşım taşınma ölçülerini hesapla."""
    if resolution == "dakikalik":
        step_h = MINUTE / HOUR
        step_min = 1
    elif resolution == "15dk_ortalama":
        step_h = W * MINUTE / HOUR
        step_min = W
    else:
        raise ValueError(f"Bilinmeyen çözünürlük: {resolution}")

    if arm_p.shape != ref_a_p.shape or arm_p.shape != other_p.shape:
        raise RuntimeError("Trafo seri boyutları uyuşmuyor")
    if not (np.isfinite(arm_p).all() and np.isfinite(ref_a_p).all() and np.isfinite(other_p).all()):
        raise RuntimeError("Trafo serisinde geçersiz (NaN/inf) değer var")

    arm_exceed = arm_p > threshold_kw
    ref_exceed = ref_a_p > threshold_kw

    arm_excess = np.maximum(0.0, arm_p - threshold_kw)
    ref_excess = np.maximum(0.0, ref_a_p - threshold_kw)

    floor_deficit = np.maximum(0.0, bg_kw + other_p - threshold_kw)
    floor_deficit_kwh = float(floor_deficit.sum() * step_h)
    excess_kwh = float(arm_excess.sum() * step_h)
    ref_excess_kwh = float(ref_excess.sum() * step_h)

    exceed_count = int(arm_exceed.sum())
    longest_steps = longest_true_run(arm_exceed)

    new_mask = (~ref_exceed) & arm_exceed
    prevented_mask = ref_exceed & (~arm_exceed)

    max_kw = float(arm_p.max())
    max_kva = max_kw / PF
    max_loading_pct = 100.0 * max_kva / TRAFO_RATED_KVA
    max_excess_kw = float(arm_excess.max())
    max_excess_kva = max_excess_kw / PF

    return {
        "max_kw": max_kw,
        "max_kva": max_kva,
        "max_loading_pct": max_loading_pct,
        "max_kw_vs_a": max_kw - float(ref_a_p.max()),
        "exceed_count": exceed_count,
        "exceed_duration_min": exceed_count * step_min if resolution == "dakikalik" else np.nan,
        "exceed_window_span_min": exceed_count * step_min if resolution == "15dk_ortalama" else np.nan,
        "longest_run_steps": longest_steps,
        "longest_run_min": longest_steps * step_min if resolution == "dakikalik" else np.nan,
        "longest_run_span_min": longest_steps * step_min if resolution == "15dk_ortalama" else np.nan,
        "max_excess_kw": max_excess_kw,
        "max_excess_kva": max_excess_kva,
        "excess_kwh": excess_kwh,
        "net_excess_kwh_vs_a": excess_kwh - ref_excess_kwh,
        "new_exceed_count": int(new_mask.sum()),
        "prevented_exceed_count": int(prevented_mask.sum()),
        "new_exceed_duration_min": int(new_mask.sum()) * step_min if resolution == "dakikalik" else np.nan,
        "prevented_exceed_duration_min": (
            int(prevented_mask.sum()) * step_min if resolution == "dakikalik" else np.nan
        ),
        "new_exceed_window_span_min": (
            int(new_mask.sum()) * step_min if resolution == "15dk_ortalama" else np.nan
        ),
        "prevented_exceed_window_span_min": (
            int(prevented_mask.sum()) * step_min if resolution == "15dk_ortalama" else np.nan
        ),
        "new_excess_kwh": float(arm_excess[new_mask].sum() * step_h),
        "prevented_excess_kwh": float(ref_excess[prevented_mask].sum() * step_h),
        "floor_deficit_min_kw": float(floor_deficit.min()),
        "floor_deficit_mean_kw": float(floor_deficit.mean()),
        "floor_deficit_max_kw": float(floor_deficit.max()),
        "floor_deficit_kwh": floor_deficit_kwh,
        "above_floor_excess_kwh": excess_kwh - floor_deficit_kwh,
    }


def simulate_hotel_block(args: tuple[tuple[float, float], int]) -> dict[str, dict[str, object]]:
    """Tek 100 odalı otel profil-tohum bloğu için A, D ve E serilerini üret."""
    profile, seed = args
    pname = profile_label(profile)
    cfg = scenario(profile, ROOM_COUNT, seed)

    if (
        cfg.room_count != ROOM_COUNT
        or cfg.occupied_count != 80
        or cfg.permitted_count != 80
        or cfg.base_load_kw != BASE_LOAD_KW
    ):
        raise RuntimeError(
            f"100 oda yapılandırması beklenenden farklı: oda={cfg.room_count}, "
            f"dolu={cfg.occupied_count}, izinli={cfg.permitted_count}, taban={cfg.base_load_kw}"
        )

    res_a = simulate(cfg)
    actual_load = res_a.hotel["other_kw"].to_numpy(dtype=float)
    normal_kw = normal_forecast(cfg, res_a.rooms, res_a.start_states)

    res_d, _ = managed(
        cfg,
        res_a.rooms,
        res_a.start_states,
        normal_kw,
        TARGET_RATE,
        actual_load=actual_load,
        controller_cls=Dispatcher,
        outdoor_offset_c=OUTDOOR_OFFSET_C,
    )
    res_e, _ = managed(
        cfg,
        res_a.rooms,
        res_a.start_states,
        normal_kw,
        TARGET_RATE,
        actual_load=actual_load,
        controller_cls=ReboundDispatcher,
        outdoor_offset_c=OUTDOOR_OFFSET_C,
    )

    series: dict[str, dict[str, object]] = {}
    for arm, res in (("A", res_a), ("D", res_d), ("E", res_e)):
        if len(res.hotel) != 1440 or len(res.windows) != 96:
            raise RuntimeError(
                f"{pname} s={seed} {arm}: eksik zaman serisi "
                f"(dk={len(res.hotel)}, pencere={len(res.windows)})"
            )
        other_min = res.hotel["other_kw"].to_numpy(dtype=float)
        if not np.allclose(other_min, actual_load, atol=1e-12):
            raise RuntimeError(f"{pname} s={seed} {arm}: klima dışı yük eşleşmedi")
        other_win = other_min.reshape(96, W).mean(axis=1)
        series[arm] = {
            "profile": pname,
            "seed": seed,
            "room_count": len(res.rooms),
            "occupied_count": sum(1 for r in res.rooms if r.guest is not None),
            "permitted_count": sum(1 for r in res.rooms if r.guest is not None and r.guest.permitted),
            "base_load_kw": cfg.base_load_kw,
            "hotel_min_kw": res.hotel["total_kw"].to_numpy(dtype=float),
            "hotel_win_kw": res.windows["mean_kw"].to_numpy(dtype=float),
            "other_min_kw": other_min,
            "other_win_kw": other_win,
        }
    return series


def run_all() -> tuple[pd.DataFrame, dict[str, dict[str, np.ndarray]]]:
    """60 otel serisini üret ve iki dış yükle (120 trafo değerlendirmesi) ölç."""
    tasks = [(profile, seed) for profile in PROFILES for seed in SEEDS]
    with ProcessPoolExecutor() as pool:
        blocks = list(pool.map(simulate_hotel_block, tasks))

    rows: list[dict[str, object]] = []
    example_series: dict[str, dict[str, np.ndarray]] = {}
    hotel_series_count = 0
    trafo_eval_count = 0

    for block in blocks:
        hotel_series_count += len(block)
        pname = str(block["A"]["profile"])
        seed = int(block["A"]["seed"])

        if pname == EXAMPLE_PROFILE and seed == EXAMPLE_SEED:
            example_series = {
                arm: {
                    "hotel_win_kw": np.array(block[arm]["hotel_win_kw"], dtype=float),
                    "hotel_min_kw": np.array(block[arm]["hotel_min_kw"], dtype=float),
                }
                for arm in ARMS
            }

        for scenario_name, bg_kw in SCENARIOS:
            for arm in ARMS:
                trafo_eval_count += 1
                item = block[arm]
                ref_a = block["A"]

                for period_name, p_start, p_stop in PERIODS:
                    sl_min = slice(p_start, p_stop)
                    arm_min = bg_kw + item["hotel_min_kw"][sl_min]
                    ref_min = bg_kw + ref_a["hotel_min_kw"][sl_min]
                    oth_min = item["other_min_kw"][sl_min]

                    sl_win = slice(p_start // W, p_stop // W)
                    arm_win = bg_kw + item["hotel_win_kw"][sl_win]
                    ref_win = bg_kw + ref_a["hotel_win_kw"][sl_win]
                    oth_win = item["other_win_kw"][sl_win]

                    for resolution, arm_arr, ref_arr, oth_arr in (
                        ("dakikalik", arm_min, ref_min, oth_min),
                        ("15dk_ortalama", arm_win, ref_win, oth_win),
                    ):
                        for thr_name, thr_kw, thr_kva in THRESHOLDS:
                            metrics = evaluate_series(
                                arm_arr, ref_arr, oth_arr, bg_kw, thr_kw, resolution
                            )
                            rows.append(
                                {
                                    "scenario": scenario_name,
                                    "bg_kw": bg_kw,
                                    "profile": pname,
                                    "seed": seed,
                                    "arm": arm,
                                    "room_count": item["room_count"],
                                    "occupied_count": item["occupied_count"],
                                    "permitted_count": item["permitted_count"],
                                    "base_load_kw": item["base_load_kw"],
                                    "period": period_name,
                                    "resolution": resolution,
                                    "threshold": thr_name,
                                    "threshold_kw": thr_kw,
                                    "threshold_kva": thr_kva,
                                    **metrics,
                                }
                            )

    if hotel_series_count != 60:
        raise RuntimeError(f"Beklenen 60 otel serisi, üretilen {hotel_series_count}")
    if trafo_eval_count != 120:
        raise RuntimeError(f"Beklenen 120 trafo değerlendirmesi, üretilen {trafo_eval_count}")

    df = pd.DataFrame(rows)
    validate_runs(df)
    return df, example_series


def validate_runs(df: pd.DataFrame) -> None:
    """Trafo deney bütünlüğünü çalışma zamanında doğrula."""
    expected_rows = 2 * 2 * 10 * 3 * 3 * 2 * 2  # 1440
    if len(df) != expected_rows:
        raise RuntimeError(f"Beklenen {expected_rows} satır, üretilen {len(df)}")
    if set(df["arm"].unique()) != set(ARMS):
        raise RuntimeError(f"Eksik/fazla kol: {df['arm'].unique()}")
    if set(df["scenario"].unique()) != {s[0] for s in SCENARIOS}:
        raise RuntimeError(f"Eksik/fazla senaryo: {df['scenario'].unique()}")
    if (df["room_count"] != ROOM_COUNT).any() or (df["base_load_kw"] != BASE_LOAD_KW).any():
        raise RuntimeError("100 oda veya 40 kW klima dışı yük doğrulaması başarısız")

    a_rows = df[df["arm"] == "A"]
    if (a_rows["new_exceed_count"] != 0).any() or (a_rows["prevented_exceed_count"] != 0).any():
        raise RuntimeError("A kolunda yeni/önlenen aşım sıfır değil")
    if not np.allclose(a_rows["net_excess_kwh_vs_a"].to_numpy(), 0.0, atol=1e-12):
        raise RuntimeError("A kolunda net_excess_kwh_vs_a sıfır değil")


def build_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Senaryo × profil × kol × dönem × çözünürlük × eşik özet tablosu."""
    metric_cols = [
        "max_kw",
        "max_kva",
        "max_loading_pct",
        "max_kw_vs_a",
        "exceed_count",
        "exceed_duration_min",
        "exceed_window_span_min",
        "longest_run_steps",
        "longest_run_min",
        "longest_run_span_min",
        "max_excess_kw",
        "max_excess_kva",
        "excess_kwh",
        "net_excess_kwh_vs_a",
        "new_exceed_count",
        "prevented_exceed_count",
        "new_exceed_duration_min",
        "prevented_exceed_duration_min",
        "new_exceed_window_span_min",
        "prevented_exceed_window_span_min",
        "new_excess_kwh",
        "prevented_excess_kwh",
        "floor_deficit_min_kw",
        "floor_deficit_mean_kw",
        "floor_deficit_max_kw",
        "floor_deficit_kwh",
        "above_floor_excess_kwh",
    ]
    group_cols = ["scenario", "bg_kw", "profile", "arm", "period", "resolution", "threshold", "threshold_kw"]

    parts = []
    for sub_df in (df, df.assign(profile="Tümü")):
        g = sub_df.groupby(group_cols, sort=False, dropna=False)
        agg = g[metric_cols].mean(numeric_only=True).reset_index()
        agg.insert(len(group_cols), "n_runs", g.size().to_numpy())
        agg["runs_with_exceed"] = g["exceed_count"].apply(lambda s: int((s > 0).sum())).to_numpy()
        agg["max_of_max_kw"] = g["max_kw"].max().to_numpy()
        agg["max_of_loading_pct"] = g["max_loading_pct"].max().to_numpy()
        parts.append(agg)

    return pd.concat(parts, ignore_index=True)


def plot_example(example_series: dict[str, dict[str, np.ndarray]], out_path: Path) -> None:
    """İki senaryo yan yana, aynı y ekseni, tek örnek koşul (29–40 °C, tohum 101)."""
    if not example_series:
        raise RuntimeError("Örnek koşul (29-40, tohum 101) bulunamadı")

    hours = np.arange(96) * (W / 60.0) + (W / 120.0)
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.4), sharey=True)

    all_vals = []
    for _, bg_kw in SCENARIOS:
        for arm in ARMS:
            all_vals.append(bg_kw + example_series[arm]["hotel_win_kw"])
    y_min = min(float(v.min()) for v in all_vals) - 4.0
    y_max = max(max(float(v.max()) for v in all_vals), RATED_THRESHOLD_KW) + 6.0

    panel_titles = {
        "ana_400kw": "Ana senaryo: dış yük $B_t = 400$ kW\n(otel plan bütçesi 51,25 kW)",
        "stres_420kw": "Stres senaryosu: dış yük $B_t = 420$ kW\n(otel plan bütçesi 31,25 kW; klima dışı ≈ 40 kW)",
    }

    for ax, (scenario_name, bg_kw) in zip(axes, SCENARIOS, strict=True):
        ax.axvspan(START / 60.0, STOP / 60.0, color="#E9F5F2", alpha=0.85, label="Yönetim [12.30, 14.30)")
        ax.axvspan(STOP / 60.0, FOLLOW / 60.0, color="#FDECE8", alpha=0.85, label="Dönüş [14.30, 16.30)")

        for arm, ls, lw in (("A", "-", 1.8), ("D", "--", 1.8), ("E", "-", 2.1)):
            y = bg_kw + example_series[arm]["hotel_win_kw"]
            ax.plot(hours, y, label=f"Kol {arm}", color=ARM_COLORS[arm], linestyle=ls, linewidth=lw)

        ax.axhline(
            PLAN_THRESHOLD_KW,
            color="#D97706",
            linestyle=":",
            linewidth=1.6,
            label="Plan tavanı 451,25 kW (475 kVA)",
        )
        ax.axhline(
            RATED_THRESHOLD_KW,
            color="#B91C1C",
            linestyle="-.",
            linewidth=1.5,
            label="Anma sınırı 475,0 kW (500 kVA)",
        )

        ax.set_title(panel_titles[scenario_name], fontsize=10.5, fontweight="bold")
        ax.set_xlabel("Günün saati", fontsize=9.5)
        ax.set_xlim(0, 24)
        ax.set_xticks(range(0, 25, 3))
        ax.set_xticklabels([f"{h:02d}:00" for h in range(0, 25, 3)], fontsize=8.5)
        ax.set_ylim(y_min, y_max)
        ax.grid(True, linestyle=":", alpha=0.45)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    axes[0].set_ylabel("Sabit 15 dk ortalama trafo gücü (kW, PF = 0,95)", fontsize=9.5)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="lower center",
        ncol=4,
        frameon=False,
        fontsize=8.5,
        bbox_to_anchor=(0.5, 0.01),
    )
    fig.suptitle(
        "500 kVA Sanal Trafo Toplam Güç Profili — Tek Örnek Koşul (100 oda, 29–40 °C, tohum 101, %10 hedef)",
        fontsize=12,
        fontweight="bold",
        y=0.98,
    )
    fig.text(
        0.5,
        0.925,
        "Not: Yalnız tek örnek koşulu gösterir (genelleme değildir); tüm 20 profil-tohum bloğunun özeti ozet.csv içindedir.",
        ha="center",
        fontsize=8.5,
        color="#444444",
    )
    plt.tight_layout(rect=[0.0, 0.09, 1.0, 0.90])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=220)
    plt.close(fig)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df, example_series = run_all()
    summary = build_summary(df)

    df.to_csv(OUT_DIR / "kosular.csv", index=False)
    summary.to_csv(OUT_DIR / "ozet.csv", index=False)
    plot_example(example_series, OUT_DIR / "trafo.png")

    print(
        f"Trafo tamamlandı: 60 otel serisi (100 oda, 80 dolu, 80 izinli, taban {BASE_LOAD_KW:.1f} kW), "
        f"120 trafo değerlendirmesi, {len(df)} ölçüm satırı."
    )
    for sc in ("ana_400kw", "stres_420kw"):
        sub = summary[
            (summary["scenario"] == sc)
            & (summary["profile"] == "Tümü")
            & (summary["period"] == "gunluk")
            & (summary["resolution"] == "15dk_ortalama")
            & (summary["threshold"] == "plan_451_25kw")
        ][["arm", "max_kw", "max_loading_pct", "exceed_count", "excess_kwh", "net_excess_kwh_vs_a"]]
        print(f"\n[{sc}] Günlük 15 dk ortalama — Plan tavanı (451,25 kW):")
        print(sub.to_string(index=False))


if __name__ == "__main__":
    main()
