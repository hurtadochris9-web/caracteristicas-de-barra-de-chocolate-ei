"""Etapa 2: Limpieza reproducible de data/raw/chocolate.csv -> data/clean/chocolate_clean.csv."""

from __future__ import annotations

import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_PATH = ROOT / "data" / "raw" / "chocolate.csv"
CLEAN_PATH = ROOT / "data" / "clean" / "chocolate_clean.csv"
OUT_TABLES = ROOT / "outputs" / "tables"
CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_TABLES.mkdir(parents=True, exist_ok=True)

# Explicit country / location standardization map (preserving raw values in *_raw columns)
COMPANY_LOCATION_MAP = {
    "U.S.A": "USA",
    "U.k.": "UK",
    "Scotland": "UK",
    "Wales": "UK",
    "U.a.e.": "United Arab Emirates",
    "Costa rica": "Costa Rica",
    "Czech republic": "Czech Republic",
    "Dominican republic": "Dominican Republic",
    "El salvador": "El Salvador",
    "New zealand": "New Zealand",
    "Puerto rico": "Puerto Rico",
    "Sao tome": "Sao Tome & Principe",
    "Sao tome & principe": "Sao Tome & Principe",
    "South africa": "South Africa",
    "South korea": "South Korea",
    "St. lucia": "St. Lucia",
    "St.vincent-grenadines": "St. Vincent & Grenadines",
}

BEAN_ORIGIN_MAP = {
    "Bolvia": "Bolivia",  # typo confirmed (1 row vs 71 Bolivia)
    "U.s.a.": "USA",
    "Costa rica": "Costa Rica",
    "Dominican republic": "Dominican Republic",
    "Dr congo": "DR Congo",
    "El salvador": "El Salvador",
    "Ivory coast": "Ivory Coast",
    "Papua new guinea": "Papua New Guinea",
    "Puerto rico": "Puerto Rico",
    "Sao tome": "Sao Tome & Principe",
    "Sao tome & principe": "Sao Tome & Principe",
    "Principe": "Sao Tome & Principe",
    "Sierra leone": "Sierra Leone",
    "Solomon islands": "Solomon Islands",
    "Sri lanka": "Sri Lanka",
    "St. lucia": "St. Lucia",
    "St.vincent-grenadines": "St. Vincent & Grenadines",
    "Sulawesi": "Indonesia",
    "Sumatra": "Indonesia",
    "Tobago": "Trinidad & Tobago",
    "Trinidad": "Trinidad & Tobago",
    "Blend": "Blend",
}

# Explicit high-frequency taste descriptor normalization (conservative, typo/variant only)
TASTE_NORMALIZATION_MAP = {
    "smokey": "smoky",
    "smoke": "smoky",
    "choco": "chocolate",
    "chocolaty": "chocolate",
    "chocolatey": "chocolate",
    "fruity": "fruit",
    "spice": "spicy",
    "sliglty dry": "slightly dry",
    "sublte strawberry": "subtle strawberry",
    "alkalyzed notes": "alkalized notes",
    "nut": "nutty",
    "nuts": "nutty",
    "roast": "roasty",
    "roasted": "roasty",
    "cream": "creamy",
    "earth": "earthy",
    "wood": "woody",
    "grass": "grassy",
    "acid": "acidic",
    "mild choco": "mild chocolate",
    "dark choco": "dark chocolate",
    "rich choco": "rich chocolate",
    "sweetness": "sweet",
    "vanilla note": "vanilla",
}

INGREDIENT_COLS = {
    "beans": "have_bean",
    "cocoa_butter": "have_cocoa_butter",
    "vanilla": "have_vanila",  # original typo in source
    "lecithin": "have_lecithin",
    "salt": "have_salt",
    "sugar": "have_sugar",
    "sweetener_without_sugar": "have_sweetener_without_sugar",
}


def normalize_taste(val: object) -> object:
    if pd.isna(val):
        return pd.NA
    s = str(val).strip().lower()
    if s == "":
        return pd.NA
    return TASTE_NORMALIZATION_MAP.get(s, s)


def main() -> None:
    df_raw = pd.read_csv(RAW_PATH)
    rows_before = len(df_raw)
    cols_before = df_raw.shape[1]

    # Drop unnamed index column
    unnamed_cols = [c for c in df_raw.columns if c.startswith("Unnamed:") or c == ""]
    df = df_raw.drop(columns=unnamed_cols).copy()

    # Trim string columns
    text_cols = df.select_dtypes(include=["object", "string"]).columns.tolist()
    for c in text_cols:
        df[c] = df[c].where(df[c].isna(), df[c].astype(str).str.strip())

    # Inspect same-bar rows across different reviews
    bar_cols = ["company", "country_of_bean_origin", "specific_bean_origin_or_bar_name", "cocoa_percent"]
    same_bar_mask = df.duplicated(subset=bar_cols, keep=False)
    same_bar_rows = (
        df.loc[same_bar_mask, ["ref", "review_date"] + bar_cols + ["rating", "first_taste"]]
        .sort_values(bar_cols + ["review_date", "ref"])
    )

    # Preserve raw geography columns for traceability, then standardize
    df["company_location_raw"] = df["company_location"]
    df["company_location"] = df["company_location"].replace(COMPANY_LOCATION_MAP)

    df["country_of_bean_origin_raw"] = df["country_of_bean_origin"]
    df["country_of_bean_origin"] = df["country_of_bean_origin"].replace(BEAN_ORIGIN_MAP)
    df["is_blend"] = (df["country_of_bean_origin"] == "Blend").astype(int)

    # Convert binary ingredient columns to 0/1 ints (fixing 'have_vanila' typo via mapping)
    ing_changes = {}
    for col, pos_val in INGREDIENT_COLS.items():
        valid_vals = set(df[col].dropna().unique().tolist())
        binary = (df[col] == pos_val).astype(int)
        ing_changes[col] = {
            "source_positive_value": pos_val,
            "source_unique_values": sorted(valid_vals),
            "count_present": int(binary.sum()),
            "pct_present": round(float(binary.mean() * 100), 2),
        }
        df[col] = binary

    # Validate counts_of_ingredients against sum of binary columns
    ing_sum = df[list(INGREDIENT_COLS.keys())].sum(axis=1)
    ing_mismatch_after = int((ing_sum != df["counts_of_ingredients"]).sum())
    assert ing_mismatch_after == 0, f"Ingredient count mismatch: {ing_mismatch_after}"

    # Normalize taste columns and compute taste_count
    taste_cols = ["first_taste", "second_taste", "third_taste", "fourth_taste"]
    for c in taste_cols:
        df[f"{c}_raw"] = df[c]
        df[c] = df[c].map(normalize_taste)

    df["taste_count"] = df[taste_cols].notna().sum(axis=1).astype(int)

    # Cocoa percent bins for descriptive comparisons
    bins = [0, 60, 69.99, 70.0, 74.99, 79.99, 100]
    labels = ["<=60%", "60.1–69.9%", "70%", "70.1–74.9%", "75–79.9%", "80–100%"]
    df["cocoa_bin"] = pd.cut(df["cocoa_percent"], bins=bins, labels=labels, include_lowest=True)

    # Flag the single non-quarter rating (kept unchanged and documented)
    df["rating_is_non_quarter"] = (
        ((df["rating"] * 4) - (df["rating"] * 4).round()).abs() > 1e-9
    ).astype(int)

    # Validations
    key_cols = [
        "ref",
        "company",
        "review_date",
        "country_of_bean_origin_raw",
        "specific_bean_origin_or_bar_name",
        "cocoa_percent",
        "rating",
    ]
    exact_dups_after = int(df.duplicated().sum())
    key_dups_after = int(df.duplicated(subset=key_cols).sum())
    assert exact_dups_after == 0, f"Found {exact_dups_after} exact duplicates"
    assert key_dups_after == 0, f"Found {key_dups_after} key duplicates"
    assert df["rating"].between(1.0, 4.0).all(), "rating out of [1.0, 4.0]"
    assert df["cocoa_percent"].gt(0).all() and df["cocoa_percent"].le(100).all(), "cocoa_percent out of (0, 100]"
    assert df["review_date"].between(2006, 2020).all(), "review_date out of [2006, 2020]"

    # Reorder columns cleanly
    ordered_cols = [
        "ref",
        "review_date",
        "company",
        "company_location",
        "company_location_raw",
        "country_of_bean_origin",
        "country_of_bean_origin_raw",
        "is_blend",
        "specific_bean_origin_or_bar_name",
        "cocoa_percent",
        "cocoa_bin",
        "rating",
        "rating_is_non_quarter",
        "counts_of_ingredients",
        "beans",
        "cocoa_butter",
        "vanilla",
        "lecithin",
        "salt",
        "sugar",
        "sweetener_without_sugar",
        "taste_count",
        "first_taste",
        "second_taste",
        "third_taste",
        "fourth_taste",
        "first_taste_raw",
        "second_taste_raw",
        "third_taste_raw",
        "fourth_taste_raw",
    ]
    df = df[ordered_cols]
    df.to_csv(CLEAN_PATH, index=False)

    # Track how many rows were changed by geography maps
    company_loc_changed = int((df["company_location"] != df["company_location_raw"]).sum())
    bean_origin_changed = int((df["country_of_bean_origin"] != df["country_of_bean_origin_raw"]).sum())

    # Track taste normalizations
    taste_changed = 0
    for c in taste_cols:
        mask = df[c].notna() & df[f"{c}_raw"].notna()
        taste_changed += int((df.loc[mask, c].astype(str) != df.loc[mask, f"{c}_raw"].astype(str).str.lower()).sum())

    report = {
        "rows_before": rows_before,
        "cols_before": cols_before,
        "unnamed_cols_dropped": unnamed_cols,
        "rows_after": int(len(df)),
        "cols_after": int(df.shape[1]),
        "rows_removed": int(rows_before - len(df)),
        "exact_duplicates_after": exact_dups_after,
        "key_duplicates_after": key_dups_after,
        "ingredient_count_mismatch_after": ing_mismatch_after,
        "company_location_unique_before": int(df["company_location_raw"].nunique()),
        "company_location_unique_after": int(df["company_location"].nunique()),
        "company_location_rows_standardized": company_loc_changed,
        "bean_origin_unique_before": int(df["country_of_bean_origin_raw"].nunique()),
        "bean_origin_unique_after": int(df["country_of_bean_origin"].nunique()),
        "bean_origin_rows_standardized": bean_origin_changed,
        "blend_rows": int(df["is_blend"].sum()),
        "bolvia_fixed_rows": int((df["country_of_bean_origin_raw"] == "Bolvia").sum()),
        "taste_mentions_normalized": taste_changed,
        "rating_non_quarter_kept": int(df["rating_is_non_quarter"].sum()),
        "rating_range_valid": bool(df["rating"].between(1.0, 4.0).all()),
        "cocoa_range_valid": bool(df["cocoa_percent"].between(0.01, 100.0).all()),
        "review_date_range_valid": bool(df["review_date"].between(2006, 2020).all()),
        "ingredients_summary": ing_changes,
        "company_location_map": COMPANY_LOCATION_MAP,
        "bean_origin_map": BEAN_ORIGIN_MAP,
        "taste_normalization_map": TASTE_NORMALIZATION_MAP,
        "same_bar_different_review_rows": same_bar_rows.to_dict(orient="records"),
    }

    with open(OUT_TABLES / "cleaning_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"Saved clean dataset to {CLEAN_PATH} ({len(df)} rows, {df.shape[1]} cols)")
    print(f"Company locations: {report['company_location_unique_before']} -> {report['company_location_unique_after']} ({company_loc_changed} rows standardized)")
    print(f"Bean origins: {report['bean_origin_unique_before']} -> {report['bean_origin_unique_after']} ({bean_origin_changed} rows standardized)")
    print(f"Taste mentions normalized: {taste_changed}")
    print(f"Same bar in different reviews ({len(same_bar_rows)} rows):")
    print(same_bar_rows.to_string(index=False))


if __name__ == "__main__":
    main()
