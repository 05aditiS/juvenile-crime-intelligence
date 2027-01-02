"""Combine 2018-2021 history with the cleaned 2022-2024 data."""

import pandas as pd

from src.data.validate import CLEAN_CSV, COLUMNS, ROOT

HISTORY_CSV = ROOT / "data" / "raw" / "ncrb_2018_2021_wide.csv"
RECENT_CSV = ROOT / "data" / "processed" / "juvenile_cases_clean.csv"
EARLY_CSV = ROOT / "data" / "raw" / "ncrb_2013_2017.csv"
EXISTING_2018_2024_CSV = ROOT / "data" / "processed" / "juvenile_cases_2018_2024.csv"
MERGED_UT = "Dadra and Nagar Haveli and Daman and Diu"


def combine(history: pd.DataFrame, recent: pd.DataFrame) -> pd.DataFrame:
    """Return one row per state per year for all available years."""
    history = history.melt(
        id_vars="state", var_name="year", value_name="cases"
    ).dropna(subset=["cases"])
    history = history.astype({"year": int, "cases": int})

    population = (
        recent[recent["year"] == 2022]
        .set_index("state")["child_population_lakh"]
    )
    unknown = sorted(set(history["state"]) - set(population.index))
    if unknown:
        raise ValueError(f"State names do not match: {unknown}")

    history["child_population_lakh"] = history["state"].map(population)

    # Before 2020, Jammu and Kashmir figures included Ladakh.
    old_jk = (history["state"] == "Jammu and Kashmir") & (history["year"] < 2020)
    history.loc[old_jk, "child_population_lakh"] = round(
        population["Jammu and Kashmir"] + population["Ladakh"], 1
    )

    combined = pd.concat([history[COLUMNS], recent[COLUMNS]])
    return combined.sort_values(["year", "state"]).reset_index(drop=True)


def combine_extended(
    early: pd.DataFrame,
    existing: pd.DataFrame,
) -> pd.DataFrame:
    """Create the 2013-2024 dataset from official 2013-2017 cases."""
    early = early[[ "year", "state", "cases"]].copy()
    existing = existing[COLUMNS].copy()

    population = (
        existing[existing["year"] == 2022]
        .set_index("state")["child_population_lakh"]
    )
    unknown = sorted(set(early["state"]) - set(population.index))
    required_without_2013 = {"Jammu and Kashmir", "Andhra Pradesh"}
    unknown = [
        state for state in unknown
        if state not in required_without_2013
        and state != MERGED_UT
    ]
    if unknown:
        raise ValueError(f"State names do not match: {unknown}")

    early["child_population_lakh"] = early["state"].map(population)
    early.loc[
        early["state"] == "Jammu and Kashmir",
        "child_population_lakh",
    ] = round(
        population["Jammu and Kashmir"] + population["Ladakh"], 1
    )
    early.loc[
        early["state"] == MERGED_UT,
        "child_population_lakh",
    ] = 1.9
    early.loc[
        (early["year"] == 2013)
        & (early["state"] == "Andhra Pradesh"),
        "child_population_lakh",
    ] = round(
        population["Andhra Pradesh"] + population["Telangana"], 1
    )

    early = early[
        ~((early["year"] == 2013)
          & (early["state"] == "Telangana"))
    ].copy()
    if early[["year", "state"]].duplicated().any():
        raise ValueError("Duplicate state-year rows in 2013-2017 data")

    combined = pd.concat([early, existing[COLUMNS]], ignore_index=True)
    combined = combined.sort_values(
        ["year", "state"], ignore_index=True
    )
    if combined[COLUMNS].isna().any().any():
        raise ValueError("Child population is missing for a state-year")
    return combined


def main() -> None:
    early = pd.read_csv(EARLY_CSV)
    existing = pd.read_csv(EXISTING_2018_2024_CSV)
    df = combine_extended(early, existing)
    df.to_csv(CLEAN_CSV, index=False)
    print(f"Saved {len(df)} rows to {CLEAN_CSV.name}")


if __name__ == "__main__":
    main()