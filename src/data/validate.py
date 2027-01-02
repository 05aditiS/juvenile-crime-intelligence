"""Check the cleaned juvenile cases data before it is used."""

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CLEAN_CSV = ROOT / "data" / "processed" / "juvenile_cases_2013_2024.csv"

COLUMNS = ["year", "state", "cases", "child_population_lakh"]
NUMERIC_COLUMNS = ["year", "cases", "child_population_lakh"]

# Published NCRB national totals
NATIONAL_TOTALS = {
    2013: 35861,
    2014: 38455,
    2015: 33433,
    2016: 35849,
    2017: 33606,
    2018: 31591,
    2019: 32269,
    2020: 29768,
    2021: 31170,
    2022: 30555,
    2023: 31365,
    2024: 34878,
}

# Ladakh is reported separately from 2020 onwards.
EXPECTED_STATES = {
    year: (
        34 if year == 2013
        else 35 if year < 2018
        else 35 if year < 2020
        else 36
    )
    for year in NATIONAL_TOTALS
}


def find_problems(df: pd.DataFrame) -> list[str]:
    """Return a list of problems. An empty list means the data passed."""
    missing = [col for col in COLUMNS if col not in df.columns]
    if missing:
        return [f"Missing columns: {missing}"]

    not_numeric = [
        col for col in NUMERIC_COLUMNS
        if not pd.api.types.is_numeric_dtype(df[col])
    ]
    if not_numeric:
        return [f"Columns are not numeric: {not_numeric}"]

    problems = []

    if df[COLUMNS].isna().any().any():
        problems.append("Missing values found")

    if df.duplicated(["year", "state"]).any():
        problems.append("Duplicate state-year rows found")

    if (df["cases"] < 0).any():
        problems.append("Negative case counts found")

    if (df["child_population_lakh"] <= 0).any():
        problems.append("Child population must be above zero")

    unexpected = sorted(set(df["year"].dropna()) - set(NATIONAL_TOTALS))
    if unexpected:
        problems.append(f"No national total to check for years: {unexpected}")

    for year, expected in NATIONAL_TOTALS.items():
        rows = df[df["year"] == year]

        state_count = rows["state"].nunique()
        if state_count != EXPECTED_STATES[year]:
            problems.append(
                f"{year}: found {state_count} states/UTs, "
                f"expected {EXPECTED_STATES[year]}"
            )

        total = rows["cases"].sum()
        if total != expected:
            problems.append(f"{year}: total is {total}, expected {expected}")

    return problems


def main() -> int:
    df = pd.read_csv(CLEAN_CSV)
    problems = find_problems(df)

    if problems:
        print("Validation FAILED")
        for problem in problems:
            print(f"- {problem}")
        return 1

    print(f"Validation passed: {len(df)} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())