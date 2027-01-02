"""State contribution and unusual-change analysis for 2018-2024."""

import pandas as pd

from src.data.validate import CLEAN_CSV, COLUMNS

SCORE_THRESHOLD = 3.5
CHANGE_THRESHOLD = 50
MAD_SCALE = 1.4826
ROBUST_SCORE_THRESHOLD = SCORE_THRESHOLD
ABSOLUTE_CHANGE_THRESHOLD = CHANGE_THRESHOLD
JK_STATE = "Jammu and Kashmir"
JK_LADAKH_STATE = "Jammu and Kashmir + Ladakh"
LADAKH_STATE = "Ladakh"


def _check_columns(df: pd.DataFrame) -> None:
    """Check the columns needed by this module."""
    missing = [column for column in COLUMNS if column not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")


def _combine_jk_ladakh(df: pd.DataFrame) -> pd.DataFrame:
    """Create a boundary-consistent J&K plus Ladakh series."""
    result = df.copy()
    jk = result["state"] == JK_STATE
    ladakh = result["state"] == LADAKH_STATE

    for year in sorted(result.loc[jk, "year"].unique()):
        if year >= 2020:
            jk_row = result.loc[jk & (result["year"] == year)]
            ladakh_row = result.loc[ladakh & (result["year"] == year)]
            if jk_row.empty:
                continue
            combined_cases = int(jk_row["cases"].sum())
            if not ladakh_row.empty:
                combined_cases += int(ladakh_row["cases"].sum())
            combined_population = float(jk_row["child_population_lakh"].sum())
            if not ladakh_row.empty:
                combined_population += float(
                    ladakh_row["child_population_lakh"].sum()
                )
            combined_row = pd.DataFrame(
                [{
                    "year": year,
                    "state": JK_LADAKH_STATE,
                    "cases": combined_cases,
                    "child_population_lakh": combined_population,
                }]
            )
            result = pd.concat(
                [result, combined_row],
                ignore_index=True,
            )

    result = result.loc[
        ~((result["state"] == JK_STATE) & (result["year"] >= 2020))
        & ~(result["state"] == LADAKH_STATE)
    ].copy()
    result.loc[result["state"] == JK_STATE, "state"] = JK_LADAKH_STATE
    return result.sort_values(["state", "year"], ignore_index=True)


def calculate_state_contributions(df: pd.DataFrame) -> pd.DataFrame:
    """Return state changes and national contribution by consecutive year pair."""
    _check_columns(df)
    rows = []
    for previous_year, current_year in zip(
        sorted(df["year"].unique())[:-1],
        sorted(df["year"].unique())[1:],
    ):
        previous = df[df["year"] == previous_year].copy()
        current = df[df["year"] == current_year].copy()

        if current_year == 2020:
            previous.loc[
                previous["state"] == JK_STATE, "state"
            ] = JK_LADAKH_STATE

            current_special = current["state"].isin(
                [JK_STATE, LADAKH_STATE]
            )
            if current_special.any():
                combined_cases = int(
                    current.loc[current_special, "cases"].sum()
                )
                combined_population = float(
                    current.loc[
                        current_special, "child_population_lakh"
                    ].sum()
                )
                current = current.loc[~current_special].copy()
                current = pd.concat(
                    [
                        current,
                        pd.DataFrame([{
                            "year": current_year,
                            "state": JK_LADAKH_STATE,
                            "cases": combined_cases,
                            "child_population_lakh": combined_population,
                        }]),
                    ],
                    ignore_index=True,
                )

        previous = previous.groupby(
            ["state"], as_index=False
        ).agg(
            previous_cases=("cases", "sum"),
            previous_population=("child_population_lakh", "sum"),
        )
        current = current.groupby(
            ["state"], as_index=False
        ).agg(
            current_cases=("cases", "sum"),
            current_population=("child_population_lakh", "sum"),
        )

        pair = previous.merge(current, on="state", how="outer")
        pair["previous_cases"] = pair["previous_cases"].fillna(0)
        pair["current_cases"] = pair["current_cases"].fillna(0)
        pair["previous_population"] = pair["previous_population"].replace(0, pd.NA)
        pair["current_population"] = pair["current_population"].replace(0, pd.NA)

        previous_national = int(pair["previous_cases"].sum())
        current_national = int(pair["current_cases"].sum())
        national_change = current_national - previous_national

        pair["previous_year"] = previous_year
        pair["current_year"] = current_year
        pair["absolute_change"] = pair["current_cases"] - pair["previous_cases"]
        pair["percent_change"] = (
            pair["absolute_change"] / pair["previous_cases"] * 100
        ).where(pair["previous_cases"] != 0)
        pair["change_pct"] = pair["percent_change"]
        if previous_national == 0:
            pair["contribution_percentage_points"] = pd.NA
        else:
            pair["contribution_percentage_points"] = (
                pair["absolute_change"] / previous_national * 100
            )
        pair["contribution_pp"] = pair["contribution_percentage_points"]
        if national_change == 0:
            pair["share_of_national_change_pct"] = pd.NA
        else:
            pair["share_of_national_change_pct"] = (
                pair["absolute_change"] / national_change * 100
            )
        pair["share_of_net_national_change_pct"] = (
            pair["share_of_national_change_pct"]
        )
        pair["previous_rate_per_lakh"] = (
            pair["previous_cases"] / pair["previous_population"]
        ).where(pair["previous_population"].notna())
        pair["current_rate_per_lakh"] = (
            pair["current_cases"] / pair["current_population"]
        ).where(pair["current_population"].notna())
        pair["previous_national_cases"] = previous_national
        pair["current_national_cases"] = current_national
        pair["national_change"] = national_change
        if previous_national == 0:
            pair["national_percent_change"] = pd.NA
        else:
            pair["national_percent_change"] = (
                national_change / previous_national * 100
            )
        rows.append(pair)

    if not rows:
        return pd.DataFrame()
    return pd.concat(rows, ignore_index=True)


def state_contributions(df: pd.DataFrame) -> pd.DataFrame:
    """Alias for calculate_state_contributions."""
    return calculate_state_contributions(df)


def national_change_excluding_state(
    df: pd.DataFrame,
    excluded_state: str,
    previous_year: int | None = None,
    current_year: int | None = None,
) -> float:
    """Return national percent change when one state is excluded."""
    _check_columns(df)
    years = sorted(df["year"].unique())
    if previous_year is None or current_year is None:
        if len(years) < 2:
            return float("nan")
        previous_year, current_year = years[-2], years[-1]

    previous = df[df["year"] == previous_year]
    current = df[df["year"] == current_year]
    excluded_states = [excluded_state]
    if excluded_state in (JK_STATE, JK_LADAKH_STATE):
        excluded_states = [JK_STATE, JK_LADAKH_STATE, LADAKH_STATE]
    previous_cases = previous.loc[
        ~previous["state"].isin(excluded_states), "cases"
    ].sum()
    current_cases = current.loc[
        ~current["state"].isin(excluded_states), "cases"
    ].sum()
    if previous_cases == 0:
        return float("nan")
    return (current_cases - previous_cases) / previous_cases * 100


calculate_national_change_excluding_state = (
    national_change_excluding_state
)


def calculate_unusual_changes(df: pd.DataFrame) -> pd.DataFrame:
    """Score each state-year against its other years using median and MAD."""
    _check_columns(df)
    boundary_series = _combine_jk_ladakh(df)
    rows = []

    for _, state_rows in boundary_series.groupby("state"):
        state_rows = state_rows.sort_values("year")
        for position, state_row in state_rows.iterrows():
            year = int(state_row["year"])
            cases = float(state_row["cases"])
            baseline = state_rows.loc[
                state_rows["year"] != year, "cases"
            ].astype(float)
            median = float(baseline.median()) if not baseline.empty else float("nan")

            if len(baseline) < 4:
                score = float("nan")
                mad = float("nan")
                reason = "fewer than 4 baseline years"
            else:
                mad = float((baseline - median).abs().median())
                if mad == 0:
                    score = float("nan")
                    reason = "MAD is 0"
                else:
                    score = (cases - median) / (MAD_SCALE * mad)
                    reason = ""

            difference = abs(cases - median)
            is_flagged = (
                pd.notna(score)
                and abs(score) >= SCORE_THRESHOLD
                and difference >= CHANGE_THRESHOLD
            )
            rows.append({
                "state": state_row["state"],
                "year": year,
                "cases": int(cases),
                "child_population_lakh": state_row["child_population_lakh"],
                "rate_per_lakh": (
                    cases / state_row["child_population_lakh"]
                    if state_row["child_population_lakh"] > 0
                    else float("nan")
                ),
                "baseline_median": median,
                "baseline_mad": mad,
                "robust_score": score,
                "flag": bool(is_flagged),
                "score_reason": reason,
                "mad": mad,
                "median_cases": median,
                "absolute_deviation": difference,
                "caution": (
                    "COVID-19: interpret with caution"
                    if year in (2020, 2021)
                    else ""
                ),
                "caution_note": (
                    "COVID-19: interpret with caution"
                    if year in (2020, 2021)
                    else ""
                ),
            })

    return pd.DataFrame(rows).sort_values(
        ["state", "year"], ignore_index=True
    )


detect_unusual_changes = calculate_unusual_changes
find_unusual_changes = calculate_unusual_changes
unusual_changes = calculate_unusual_changes


def main() -> int:
    """Run the analysis and save output CSV files."""
    df = pd.read_csv(CLEAN_CSV)
    _check_columns(df)

    contributions = calculate_state_contributions(df)
    unusual = calculate_unusual_changes(df)

    output_dir = CLEAN_CSV.parent
    contribution_path = output_dir / "state_contributions.csv"
    unusual_path = output_dir / "unusual_changes.csv"

    if contribution_path.exists():
        raise FileExistsError(f"Refusing to overwrite existing file: {contribution_path}")
    if unusual_path.exists():
        raise FileExistsError(f"Refusing to overwrite existing file: {unusual_path}")

    contributions.to_csv(contribution_path, index=False)
    unusual.to_csv(unusual_path, index=False)

    print("National year-on-year changes:")
    summary = contributions.drop_duplicates(
        ["previous_year", "current_year", "national_change"]
    )[["previous_year", "current_year",
       "previous_national_cases", "current_national_cases",
       "national_change", "national_percent_change"]]
    print(summary.to_string(index=False))

    print("\nTop 2024 state contributors:")
    latest = contributions[
        (contributions["previous_year"] == 2023)
        & (contributions["current_year"] == 2024)
    ].sort_values("absolute_change", ascending=False)
    print(latest[[
        "state", "previous_cases", "current_cases", "absolute_change",
        "contribution_percentage_points",
    ]].head(5).to_string(index=False))

    print("\nUnusual states-years worth investigating:")
    flags = unusual[unusual["flag"]]
    print(flags[[
        "state", "year", "cases", "robust_score"
    ]].to_string(index=False) if not flags.empty else "None")

    print(f"\nSaved {contribution_path}")
    print(f"Saved {unusual_path}")
    print(
        "\nNote: Shares can be negative or exceed 100% when states move "
        "in opposite directions; percentage points are the main measure."
    )
    print(
        "Note: Flags are a retrospective screen on seven years, not a "
        "significance test; describe them as worth investigating."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())