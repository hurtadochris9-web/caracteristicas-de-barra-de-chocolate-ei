"""Etapa 3: Análisis estadístico v1 (descriptiva, correlaciones y pruebas entre grupos)."""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
CLEAN_PATH = ROOT / "data" / "clean" / "chocolate_clean.csv"
OUT_TABLES = ROOT / "outputs" / "tables"
OUT_TABLES.mkdir(parents=True, exist_ok=True)


def rank_biserial_from_mwu(u_stat: float, n1: int, n2: int) -> float:
    """Rank-biserial correlation for Mann-Whitney U (positive => group1 > group2)."""
    return float((2.0 * u_stat) / (n1 * n2) - 1.0)


def epsilon_squared_kruskal(h_stat: float, n_total: int, k_groups: int) -> float:
    """Epsilon-squared effect size for Kruskal-Wallis."""
    if n_total <= k_groups:
        return 0.0
    return float((h_stat - k_groups + 1.0) / (n_total - k_groups))


def holm_adjust(p_values: list[float]) -> list[float]:
    """Holm-Bonferroni step-down adjusted p-values."""
    m = len(p_values)
    order = np.argsort(p_values)
    adjusted = np.empty(m, dtype=float)
    running_max = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, p_values[idx] * (m - rank))
        running_max = max(running_max, val)
        adjusted[idx] = running_max
    return adjusted.tolist()


def main() -> None:
    df = pd.read_csv(CLEAN_PATH)
    global_mean = float(df["rating"].mean())
    global_median = float(df["rating"].median())
    global_std = float(df["rating"].std(ddof=1))
    q1 = float(df["rating"].quantile(0.25))
    q3 = float(df["rating"].quantile(0.75))

    # ------------------------------------------------------------------
    # Q1: Distribución de rating y evolución temporal (2006-2020)
    # ------------------------------------------------------------------
    rating_dist = (
        df["rating"].value_counts().sort_index().reset_index()
    )
    rating_dist.columns = ["rating", "count"]
    rating_dist["pct"] = (rating_dist["count"] / len(df) * 100).round(2)
    rating_dist.to_csv(OUT_TABLES / "q1_rating_distribution.csv", index=False)

    yearly = (
        df.groupby("review_date")["rating"]
        .agg(
            n="count",
            mean="mean",
            median="median",
            std="std",
            q1=lambda s: s.quantile(0.25),
            q3=lambda s: s.quantile(0.75),
            min="min",
            max="max",
        )
        .reset_index()
    )
    yearly["iqr"] = yearly["q3"] - yearly["q1"]
    yearly = yearly.round(4)
    yearly.to_csv(OUT_TABLES / "q1_rating_by_year.csv", index=False)

    spear_year = stats.spearmanr(df["review_date"], df["rating"])
    pear_year = stats.pearsonr(df["review_date"], df["rating"])
    kw_year_groups = [g["rating"].values for _, g in df.groupby("review_date")]
    kw_year = stats.kruskal(*kw_year_groups)

    # ------------------------------------------------------------------
    # Q2: Porcentaje de cacao, cantidad de ingredientes y cada ingrediente
    # ------------------------------------------------------------------
    spear_cocoa = stats.spearmanr(df["cocoa_percent"], df["rating"])
    pear_cocoa = stats.pearsonr(df["cocoa_percent"], df["rating"])

    bin_order = ["<=60%", "60.1–69.9%", "70%", "70.1–74.9%", "75–79.9%", "80–100%"]
    cocoa_bins_df = (
        df.groupby("cocoa_bin")["rating"]
        .agg(
            n="count",
            mean="mean",
            median="median",
            std="std",
            q1=lambda s: s.quantile(0.25),
            q3=lambda s: s.quantile(0.75),
        )
        .reindex(bin_order)
        .reset_index()
    )
    cocoa_bins_df["iqr"] = cocoa_bins_df["q3"] - cocoa_bins_df["q1"]
    cocoa_bins_df = cocoa_bins_df.round(4)
    cocoa_bins_df.to_csv(OUT_TABLES / "q2_rating_by_cocoa_bin.csv", index=False)
    kw_cocoa_groups = [g["rating"].values for _, g in df.groupby("cocoa_bin")]
    kw_cocoa = stats.kruskal(*kw_cocoa_groups)

    # Counts of ingredients
    spear_ing_cnt = stats.spearmanr(df["counts_of_ingredients"], df["rating"])
    pear_ing_cnt = stats.pearsonr(df["counts_of_ingredients"], df["rating"])
    ing_cnt_df = (
        df.groupby("counts_of_ingredients")["rating"]
        .agg(
            n="count",
            mean="mean",
            median="median",
            std="std",
            q1=lambda s: s.quantile(0.25),
            q3=lambda s: s.quantile(0.75),
        )
        .reset_index()
    )
    ing_cnt_df["iqr"] = ing_cnt_df["q3"] - ing_cnt_df["q1"]
    ing_cnt_df = ing_cnt_df.round(4)
    ing_cnt_df.to_csv(OUT_TABLES / "q2_rating_by_ingredient_count.csv", index=False)
    kw_ing_cnt_groups = [g["rating"].values for _, g in df.groupby("counts_of_ingredients")]
    kw_ing_cnt = stats.kruskal(*kw_ing_cnt_groups)

    # Active binary ingredients (excluding constant 'beans')
    active_ings = [
        ("cocoa_butter", "Manteca de cacao"),
        ("vanilla", "Vainilla"),
        ("lecithin", "Lecitina"),
        ("salt", "Sal"),
        ("sugar", "Azúcar"),
        ("sweetener_without_sugar", "Edulcorante sin azúcar"),
    ]
    ing_rows = []
    for col, label in active_ings:
        yes = df.loc[df[col] == 1, "rating"]
        no = df.loc[df[col] == 0, "rating"]
        u_stat, p_val = stats.mannwhitneyu(yes, no, alternative="two-sided")
        rbc = rank_biserial_from_mwu(float(u_stat), len(yes), len(no))
        ing_rows.append(
            {
                "ingredient_col": col,
                "ingredient_label": label,
                "n_present": int(len(yes)),
                "pct_present": round(float(len(yes) / len(df) * 100), 2),
                "n_absent": int(len(no)),
                "mean_present": round(float(yes.mean()), 4),
                "mean_absent": round(float(no.mean()), 4),
                "diff_mean": round(float(yes.mean() - no.mean()), 4),
                "median_present": round(float(yes.median()), 4),
                "median_absent": round(float(no.median()), 4),
                "diff_median": round(float(yes.median() - no.median()), 4),
                "u_stat": float(u_stat),
                "p_value": float(p_val),
                "rank_biserial": round(rbc, 4),
            }
        )
    p_adj_ing = holm_adjust([r["p_value"] for r in ing_rows])
    for r, pa in zip(ing_rows, p_adj_ing):
        r["p_holm"] = float(pa)
        r["significant_holm_005"] = bool(pa < 0.05)
    ing_tests_df = pd.DataFrame(ing_rows).sort_values("diff_mean")
    ing_tests_df.to_csv(OUT_TABLES / "q2_ingredient_tests.csv", index=False)

    # ------------------------------------------------------------------
    # Q3: Origen del grano y país del fabricante (n >= 20)
    # ------------------------------------------------------------------
    min_n = 20

    # Bean origins (excluding Blend from country KW test; report Blend separately)
    origins_all = (
        df.groupby("country_of_bean_origin")["rating"]
        .agg(
            n="count",
            mean="mean",
            median="median",
            std="std",
            q1=lambda s: s.quantile(0.25),
            q3=lambda s: s.quantile(0.75),
        )
        .reset_index()
    )
    origins_all["iqr"] = origins_all["q3"] - origins_all["q1"]
    origins_all["diff_from_global_mean"] = origins_all["mean"] - global_mean
    origins_all = origins_all.sort_values(["mean", "n"], ascending=[False, False]).round(4)
    origins_all.to_csv(OUT_TABLES / "q3_bean_origins_all.csv", index=False)

    single_origin_df = df[df["is_blend"] == 0]
    eligible_origins = origins_all[
        (origins_all["n"] >= min_n) & (origins_all["country_of_bean_origin"] != "Blend")
    ].copy()
    eligible_origins.to_csv(OUT_TABLES / "q3_bean_origins_n20.csv", index=False)

    origin_names = eligible_origins["country_of_bean_origin"].tolist()
    kw_origin_groups = [
        single_origin_df.loc[single_origin_df["country_of_bean_origin"] == o, "rating"].values
        for o in origin_names
    ]
    kw_origin = stats.kruskal(*kw_origin_groups)
    n_origin_total = sum(len(g) for g in kw_origin_groups)
    eps2_origin = epsilon_squared_kruskal(float(kw_origin.statistic), n_origin_total, len(origin_names))

    # Blend vs single origin
    blend_r = df.loc[df["is_blend"] == 1, "rating"]
    single_r = df.loc[df["is_blend"] == 0, "rating"]
    u_blend, p_blend = stats.mannwhitneyu(blend_r, single_r, alternative="two-sided")
    rbc_blend = rank_biserial_from_mwu(float(u_blend), len(blend_r), len(single_r))

    # Company locations (n >= 20)
    locs_all = (
        df.groupby("company_location")["rating"]
        .agg(
            n="count",
            mean="mean",
            median="median",
            std="std",
            q1=lambda s: s.quantile(0.25),
            q3=lambda s: s.quantile(0.75),
        )
        .reset_index()
    )
    locs_all["iqr"] = locs_all["q3"] - locs_all["q1"]
    locs_all["diff_from_global_mean"] = locs_all["mean"] - global_mean
    locs_all = locs_all.sort_values(["mean", "n"], ascending=[False, False]).round(4)
    locs_all.to_csv(OUT_TABLES / "q3_company_locations_all.csv", index=False)

    eligible_locs = locs_all[locs_all["n"] >= min_n].copy()
    eligible_locs.to_csv(OUT_TABLES / "q3_company_locations_n20.csv", index=False)

    loc_names = eligible_locs["company_location"].tolist()
    kw_loc_groups = [df.loc[df["company_location"] == l, "rating"].values for l in loc_names]
    kw_loc = stats.kruskal(*kw_loc_groups)
    n_loc_total = sum(len(g) for g in kw_loc_groups)
    eps2_loc = epsilon_squared_kruskal(float(kw_loc.statistic), n_loc_total, len(loc_names))

    # ------------------------------------------------------------------
    # Q4: Notas de cata normalizadas (n >= 20) y relación con taste_count
    # ------------------------------------------------------------------
    taste_cols = ["first_taste", "second_taste", "third_taste", "fourth_taste"]
    # Build long table of (bar_index, taste, rating) deduplicating repeated descriptor inside same bar
    parts = []
    for c in taste_cols:
        sub = df[["rating", c]].dropna(subset=[c]).copy()
        sub["bar_id"] = sub.index
        sub = sub.rename(columns={c: "taste"})
        parts.append(sub[["bar_id", "taste", "rating"]])
    tastes_long = pd.concat(parts, ignore_index=True).drop_duplicates(subset=["bar_id", "taste"])

    taste_stats = (
        tastes_long.groupby("taste")["rating"]
        .agg(n="count", mean="mean", median="median", std="std")
        .reset_index()
    )
    taste_stats["diff_from_global_mean"] = taste_stats["mean"] - global_mean

    # Mann-Whitney U for bars WITH descriptor vs bars WITHOUT descriptor (for n >= 20)
    eligible_tastes = taste_stats[taste_stats["n"] >= min_n].copy()
    mw_rows = []
    all_bar_ids = set(df.index.tolist())
    for _, row in eligible_tastes.iterrows():
        t = row["taste"]
        present_ids = tastes_long.loc[tastes_long["taste"] == t, "bar_id"].values
        present_mask = df.index.isin(present_ids)
        yes = df.loc[present_mask, "rating"]
        no = df.loc[~present_mask, "rating"]
        u_stat, p_val = stats.mannwhitneyu(yes, no, alternative="two-sided")
        rbc = rank_biserial_from_mwu(float(u_stat), len(yes), len(no))
        mw_rows.append(
            {
                "taste": t,
                "n_present": int(len(yes)),
                "mean_present": round(float(yes.mean()), 4),
                "mean_absent": round(float(no.mean()), 4),
                "diff_present_vs_absent": round(float(yes.mean() - no.mean()), 4),
                "diff_from_global_mean": round(float(yes.mean() - global_mean), 4),
                "median_present": round(float(yes.median()), 4),
                "u_stat": float(u_stat),
                "p_value": float(p_val),
                "rank_biserial": round(rbc, 4),
            }
        )
    p_adj_tastes = holm_adjust([r["p_value"] for r in mw_rows])
    for r, pa in zip(mw_rows, p_adj_tastes):
        r["p_holm"] = float(pa)
        r["significant_holm_005"] = bool(pa < 0.05)

    tastes_n20_df = pd.DataFrame(mw_rows).sort_values("diff_from_global_mean", ascending=False)
    tastes_n20_df.to_csv(OUT_TABLES / "q4_taste_notes_n20.csv", index=False)
    taste_stats.sort_values("n", ascending=False).round(4).to_csv(
        OUT_TABLES / "q4_taste_notes_all.csv", index=False
    )

    # Also test taste_count vs rating
    spear_taste_cnt = stats.spearmanr(df["taste_count"], df["rating"])
    taste_cnt_df = (
        df.groupby("taste_count")["rating"]
        .agg(n="count", mean="mean", median="median", std="std")
        .reset_index()
        .round(4)
    )
    taste_cnt_df.to_csv(OUT_TABLES / "q4_rating_by_taste_count.csv", index=False)

    # ------------------------------------------------------------------
    # Save master JSON summary with exact stats used in charts & HTML
    # ------------------------------------------------------------------
    summary = {
        "n_total": int(len(df)),
        "global_rating": {
            "mean": round(global_mean, 4),
            "median": round(global_median, 4),
            "std": round(global_std, 4),
            "q1": round(q1, 4),
            "q3": round(q3, 4),
            "iqr": round(q3 - q1, 4),
            "min": float(df["rating"].min()),
            "max": float(df["rating"].max()),
        },
        "q1_year": {
            "spearman_rho": round(float(spear_year.statistic), 4),
            "spearman_p": float(spear_year.pvalue),
            "pearson_r": round(float(pear_year.statistic), 4),
            "pearson_p": float(pear_year.pvalue),
            "kruskal_h": round(float(kw_year.statistic), 4),
            "kruskal_p": float(kw_year.pvalue),
            "kruskal_eps2": round(epsilon_squared_kruskal(float(kw_year.statistic), len(df), len(kw_year_groups)), 4),
        },
        "q2_cocoa": {
            "cocoa_mean": round(float(df["cocoa_percent"].mean()), 2),
            "cocoa_median": round(float(df["cocoa_percent"].median()), 2),
            "spearman_rho": round(float(spear_cocoa.statistic), 4),
            "spearman_p": float(spear_cocoa.pvalue),
            "pearson_r": round(float(pear_cocoa.statistic), 4),
            "pearson_p": float(pear_cocoa.pvalue),
            "kruskal_bins_h": round(float(kw_cocoa.statistic), 4),
            "kruskal_bins_p": float(kw_cocoa.pvalue),
            "kruskal_bins_eps2": round(
                epsilon_squared_kruskal(float(kw_cocoa.statistic), len(df), len(kw_cocoa_groups)), 4
            ),
        },
        "q2_ingredient_count": {
            "spearman_rho": round(float(spear_ing_cnt.statistic), 4),
            "spearman_p": float(spear_ing_cnt.pvalue),
            "pearson_r": round(float(pear_ing_cnt.statistic), 4),
            "pearson_p": float(pear_ing_cnt.pvalue),
            "kruskal_h": round(float(kw_ing_cnt.statistic), 4),
            "kruskal_p": float(kw_ing_cnt.pvalue),
            "kruskal_eps2": round(
                epsilon_squared_kruskal(float(kw_ing_cnt.statistic), len(df), len(kw_ing_cnt_groups)), 4
            ),
        },
        "q3_bean_origin": {
            "min_n": min_n,
            "k_groups": int(len(origin_names)),
            "n_in_groups": int(n_origin_total),
            "kruskal_h": round(float(kw_origin.statistic), 4),
            "kruskal_p": float(kw_origin.pvalue),
            "kruskal_eps2": round(eps2_origin, 4),
            "blend_vs_single": {
                "n_blend": int(len(blend_r)),
                "mean_blend": round(float(blend_r.mean()), 4),
                "median_blend": round(float(blend_r.median()), 4),
                "n_single": int(len(single_r)),
                "mean_single": round(float(single_r.mean()), 4),
                "median_single": round(float(single_r.median()), 4),
                "u_stat": float(u_blend),
                "p_value": float(p_blend),
                "rank_biserial": round(rbc_blend, 4),
            },
        },
        "q3_company_location": {
            "min_n": min_n,
            "k_groups": int(len(loc_names)),
            "n_in_groups": int(n_loc_total),
            "kruskal_h": round(float(kw_loc.statistic), 4),
            "kruskal_p": float(kw_loc.pvalue),
            "kruskal_eps2": round(eps2_loc, 4),
        },
        "q4_tastes": {
            "min_n": min_n,
            "unique_normalized_tastes": int(tastes_long["taste"].nunique()),
            "eligible_tastes_n20": int(len(tastes_n20_df)),
            "significant_tastes_holm_005": int(tastes_n20_df["significant_holm_005"].sum()),
            "taste_count_spearman_rho": round(float(spear_taste_cnt.statistic), 4),
            "taste_count_spearman_p": float(spear_taste_cnt.pvalue),
        },
    }

    with open(OUT_TABLES / "analysis_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print("=== ANALYSIS SUMMARY ===")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print("\n=== Q2 INGREDIENTS (sorted by diff_mean) ===")
    print(ing_tests_df[["ingredient_label", "n_present", "mean_present", "mean_absent", "diff_mean", "p_holm", "rank_biserial"]].to_string(index=False))
    print("\n=== Q3 TOP/BOTTOM 5 BEAN ORIGINS (n>=20) ===")
    print(eligible_origins.head(5)[["country_of_bean_origin", "n", "mean", "median"]].to_string(index=False))
    print("...")
    print(eligible_origins.tail(5)[["country_of_bean_origin", "n", "mean", "median"]].to_string(index=False))
    print("\n=== Q3 TOP/BOTTOM 5 COMPANY LOCATIONS (n>=20) ===")
    print(eligible_locs.head(5)[["company_location", "n", "mean", "median"]].to_string(index=False))
    print("...")
    print(eligible_locs.tail(5)[["company_location", "n", "mean", "median"]].to_string(index=False))
    print("\n=== Q4 TOP 10 & BOTTOM 10 TASTE NOTES (n>=20) ===")
    print(tastes_n20_df.head(10)[["taste", "n_present", "mean_present", "diff_from_global_mean", "p_holm"]].to_string(index=False))
    print("...")
    print(tastes_n20_df.tail(10)[["taste", "n_present", "mean_present", "diff_from_global_mean", "p_holm"]].to_string(index=False))


if __name__ == "__main__":
    main()
