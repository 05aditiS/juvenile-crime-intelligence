"""Clean state-wise juvenile crime data: raw CSV -> processed CSV."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw" / "juvenile_cases.csv"
OUT = ROOT / "data" / "processed" / "juvenile_cases_clean.csv"

COLUMNS = ["year", "state", "cases", "child_population_lakh"]
MERGED_UT = "Dadra and Nagar Haveli and Daman and Diu"

STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
    "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka",
    "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya",
    "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim",
    "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand",
    "West Bengal", "Andaman and Nicobar Islands", "Chandigarh", "Delhi",
    "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry", MERGED_UT,
]

# Old or alternative names -> current name
ALIASES = {
    "orissa": "Odisha",
    "pondicherry": "Puducherry",
    "uttaranchal": "Uttarakhand",
    "delhi ut": "Delhi",
    "nct of delhi": "Delhi",
    "a and n islands": "Andaman and Nicobar Islands",
    "d and n haveli and daman and diu": MERGED_UT,
    "dadra and nagar haveli": MERGED_UT,  # separate UTs before 2020
    "d and n haveli": MERGED_UT,
    "daman and diu": MERGED_UT,
}
LOOKUP = {s.lower(): s for s in STATES} | ALIASES


def _to_number(col: pd.Series) -> pd.Series:
    """Turn text such as '1,234' into numbers."""
    text = col.astype("string").str.replace(",", "", regex=False).str.strip()
    return pd.to_numeric(text.replace("", pd.NA))


def clean(df: pd.DataFrame) -> pd.DataFrame:
    missing = set(COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    df = df[COLUMNS].copy()

    # Tidy names: remove footnote marks, '&' and extra spaces
    key = (
        df["state"].astype("string").str.lower()
        .str.replace("&", " and ", regex=False)
        .str.replace(r"[^a-z ]", " ", regex=True)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )

    # Remove "Total" rows so cases are not counted twice
    keep = ~key.str.startswith("total", na=False)
    df, key = df[keep].copy(), key[keep]

    df["state"] = key.map(LOOKUP)
    if df["state"].isna().any():
        bad = key[df["state"].isna()].fillna("(blank)").unique().tolist()
        raise ValueError(f"Unknown state names: {bad}")

    for col in ["year", "cases", "child_population_lakh"]:
        df[col] = _to_number(df[col])
    if df[["year", "cases"]].isna().any().any():
        raise ValueError("Every row needs a year and a case count")
    if (df["cases"] < 0).any():
        raise ValueError("Cases cannot be negative")
    if (df["child_population_lakh"] <= 0).any():
        raise ValueError("Population must be above zero")

    if df.assign(key=key).duplicated(["year", "key"]).any():
        raise ValueError("The same state and year appears twice")

    # Combine the two UTs that merged in 2020
    df = df.groupby(["year", "state"], as_index=False).agg(
        cases=("cases", "sum"),
        child_population_lakh=(
            "child_population_lakh", lambda s: s.sum(skipna=False)
        ),
    )
    df = df.astype({"year": int, "cases": int})
    df["rate_per_lakh"] = (df["cases"] / df["child_population_lakh"]).round(1)
    return df.sort_values(["state", "year"], ignore_index=True)


if __name__ == "__main__":
    result = clean(pd.read_csv(RAW, dtype=str))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(OUT, index=False)
    print(f"Saved {len(result)} rows to {OUT}")