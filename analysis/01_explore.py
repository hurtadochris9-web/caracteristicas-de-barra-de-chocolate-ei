"""Etapa 1: Exploración y auditoría inicial de data/raw/chocolate.csv."""

from __future__ import annotations

import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_PATH = ROOT / "data" / "raw" / "chocolate.csv"
OUT_DIR = ROOT / "outputs" / "tables"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    df = pd.read_csv(RAW_PATH)
    # Remove unnamed index column only in memory for auditing
    unnamed_cols = [c for c in df.columns if c.startswith("Unnamed:") or c == ""]
    df_data = df.drop(columns=unnamed_cols)

    nulls = df_data.isna().sum().to_dict()
    empty_str = {
        c: int((df_data[c].astype(str).str.strip() == "").sum())
        for c in df_data.select_dtypes(include=["object", "string"]).columns
    }

    # Duplicates
    exact_dups = int(df_data.duplicated().sum())
    key_cols = [
        "ref",
        "company",
        "review_date",
        "country_of_bean_origin",
        "specific_bean_origin_or_bar_name",
        "cocoa_percent",
        "rating",
    ]
    key_dups = int(df_data.duplicated(subset=key_cols).sum())

    # Normalized key duplicates (case/space insensitive)
    norm_df = df_data[key_cols].copy()
    for c in ["company", "country_of_bean_origin", "specific_bean_origin_or_bar_name"]:
        norm_df[c] = norm_df[c].astype(str).str.strip().str.lower()
    norm_key_dups = int(norm_df.duplicated().sum())

    # Potential duplicate bars ignoring ref and review_date
    bar_cols = ["company", "country_of_bean_origin", "specific_bean_origin_or_bar_name", "cocoa_percent"]
    bar_norm = df_data[bar_cols].copy()
    for c in ["company", "country_of_bean_origin", "specific_bean_origin_or_bar_name"]:
        bar_norm[c] = bar_norm[c].astype(str).str.strip().str.lower()
    bar_dups_count = int(bar_norm.duplicated().sum())

    # Rating step check (multiples of 0.25)
    rating_non_quarter = df_data[
        ((df_data["rating"] * 4) - (df_data["rating"] * 4).round()).abs() > 1e-9
    ]

    # Ingredient consistency check
    ing_map = {
        "beans": "have_bean",
        "cocoa_butter": "have_cocoa_butter",
        "vanilla": "have_vanila",
        "lecithin": "have_lecithin",
        "salt": "have_salt",
        "sugar": "have_sugar",
        "sweetener_without_sugar": "have_sweetener_without_sugar",
    }
    ing_sum = sum((df_data[col] == pos_val).astype(int) for col, pos_val in ing_map.items())
    ing_mismatch = int((ing_sum != df_data["counts_of_ingredients"]).sum())

    # Unique values in binary columns
    ing_uniques = {col: sorted(df_data[col].dropna().unique().tolist()) for col in ing_map}

    # Check whitespace issues in text columns
    whitespace_issues = {}
    for col in df_data.select_dtypes(include=["object", "string"]).columns:
        s = df_data[col].dropna().astype(str)
        n_ws = int((s != s.str.strip()).sum())
        if n_ws > 0:
            whitespace_issues[col] = n_ws

    # All taste notes frequencies (raw)
    taste_cols = ["first_taste", "second_taste", "third_taste", "fourth_taste"]
    tastes_long = pd.concat([df_data[c].dropna().astype(str).str.strip().str.lower() for c in taste_cols])
    tastes_long = tastes_long[tastes_long != ""]
    taste_counts = tastes_long.value_counts().reset_index()
    taste_counts.columns = ["taste_raw_lower", "count"]
    taste_counts.to_csv(OUT_DIR / "explore_taste_raw_counts.csv", index=False)

    # Save country lists
    df_data["country_of_bean_origin"].value_counts().rename_axis("country_of_bean_origin").reset_index(
        name="count"
    ).to_csv(OUT_DIR / "explore_bean_origin_counts.csv", index=False)
    df_data["company_location"].value_counts().rename_axis("company_location").reset_index(
        name="count"
    ).to_csv(OUT_DIR / "explore_company_location_counts.csv", index=False)

    # Check ref vs review_date correlation just to document
    summary = {
        "rows": int(len(df)),
        "cols_raw": int(df.shape[1]),
        "unnamed_cols": unnamed_cols,
        "cols_data": int(df_data.shape[1]),
        "dtypes": {c: str(t) for c, t in df_data.dtypes.items()},
        "null_counts": nulls,
        "empty_string_counts": empty_str,
        "exact_duplicates": exact_dups,
        "key_duplicates": key_dups,
        "normalized_key_duplicates": norm_key_dups,
        "same_bar_different_review_count": bar_dups_count,
        "ingredient_count_mismatch": ing_mismatch,
        "ingredient_unique_values": ing_uniques,
        "whitespace_issues": whitespace_issues,
        "review_date_min": int(df_data["review_date"].min()),
        "review_date_max": int(df_data["review_date"].max()),
        "cocoa_percent_min": float(df_data["cocoa_percent"].min()),
        "cocoa_percent_max": float(df_data["cocoa_percent"].max()),
        "rating_min": float(df_data["rating"].min()),
        "rating_max": float(df_data["rating"].max()),
        "rating_mean": round(float(df_data["rating"].mean()), 4),
        "rating_median": float(df_data["rating"].median()),
        "rating_value_counts": {
            str(k): int(v) for k, v in df_data["rating"].value_counts().sort_index().items()
        },
        "rating_non_quarter_rows": rating_non_quarter.to_dict(orient="records"),
        "unique_companies": int(df_data["company"].nunique()),
        "unique_company_locations": int(df_data["company_location"].nunique()),
        "unique_bean_origins": int(df_data["country_of_bean_origin"].nunique()),
        "unique_tastes_raw_lower": int(tastes_long.nunique()),
        "total_taste_mentions": int(len(tastes_long)),
    }

    with open(OUT_DIR / "explore_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print("\nTop 40 raw taste terms:")
    print(taste_counts.head(40).to_string(index=False))
    print("\nTaste terms with potential typos (freq <= 3, sample containing common substrings):")
    # Also save normalized key duplicate rows if any
    if norm_key_dups > 0:
        dup_mask = norm_df.duplicated(keep=False)
        print("\nNormalized key duplicate rows:")
        print(df_data.loc[dup_mask, key_cols].to_string())


if __name__ == "__main__":
    main()
