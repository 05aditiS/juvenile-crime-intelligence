"""Combine 2018-2021 history with the cleaned 2022-2024 data."""

import pandas as pd

from src.data.validate import CLEAN_CSV, COLUMNS, ROOT

HISTORY_CSV = ROOT / "data" / "raw" / "ncrb_2018_2021_wide.csv"
RECENT_CSV = ROOT / "data" / "processed" / "juvenile_cases_clean.csv"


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


def main() -> None:
    df = combine(pd.read_csv(HISTORY_CSV), pd.read_csv(RECENT_CSV))
    df.to_csv(CLEAN_CSV, index=False)
    print(f"Saved {len(df)} rows to {CLEAN_CSV.name}")


if __name__ == "__main__":
    main()