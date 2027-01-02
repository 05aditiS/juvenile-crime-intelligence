"""Bihar 2024 registered juvenile-cases case study."""

import pandas as pd
import matplotlib.pyplot as plt

from src.data.validate import CLEAN_CSV, COLUMNS
from src.analysis.stats import (
    calculate_state_contributions,
    calculate_unusual_changes,
    national_change_excluding_state,
)

BIHAR = "Bihar"
NEIGHBOURS = ["Uttar Pradesh", "Jharkhand", "West Bengal"]
SOURCE_LABEL = "Source: NCRB Crime in India; project processed file"
BIHAR_START_YEAR = 2018


def _check_columns(df: pd.DataFrame) -> None:
    """Check the columns needed by this module."""
    missing = [column for column in COLUMNS if column not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")


def _analysis_data(df: pd.DataFrame) -> pd.DataFrame:
    """Keep the Bihar study on its existing 2018-2024 period."""
    _check_columns(df)
    return df[df["year"] >= BIHAR_START_YEAR].copy()


def calculate_bihar_series(df: pd.DataFrame) -> pd.DataFrame:
    """Return Bihar's annual cases, rates and yearly changes."""
    df = _analysis_data(df)
    bihar = df[df["state"] == BIHAR].sort_values("year").copy()
    bihar = bihar.rename(columns={"cases": "cases"})
    bihar["rate_per_lakh"] = (
        bihar["cases"] / bihar["child_population_lakh"]
    )
    bihar["yearly_change"] = bihar["cases"].diff()
    bihar["yearly_percent_change"] = (
        bihar["yearly_change"] / bihar["cases"].shift(1) * 100
    )
    national = df.groupby("year", as_index=False)["cases"].sum()
    national = national.rename(columns={"cases": "national_cases"})
    bihar = bihar.merge(national, on="year", how="left")
    bihar["bihar_share_national_pct"] = (
        bihar["cases"] / bihar["national_cases"] * 100
    )
    return bihar


def compare_with_bihar_history(
    df: pd.DataFrame,
    recent_year: int = 2024,
) -> dict:
    """Summarise 2024 against Bihar's 2018 to the prior year."""
    df = _analysis_data(df)
    series = calculate_bihar_series(df)
    recent = series[series["year"] == recent_year]
    if recent.empty:
        raise ValueError(f"No Bihar row for {recent_year}")
    baseline = series[
        (series["year"] >= 2018)
        & (series["year"] < recent_year)
    ]
    recent_cases = int(recent["cases"].iloc[0])
    baseline_median = float(baseline["cases"].median())
    baseline_min = int(baseline["cases"].min())
    baseline_max = int(baseline["cases"].max())
    return {
        "recent_cases": recent_cases,
        "baseline_median": baseline_median,
        "baseline_min": baseline_min,
        "baseline_max": baseline_max,
        "change_from_median": recent_cases - baseline_median,
    }


def calculate_ranks(df: pd.DataFrame, year: int) -> pd.DataFrame:
    """Return Bihar's rank by cases and rate for one year."""
    df = _analysis_data(df)
    rows = df[df["year"] == year].copy()
    if rows.empty:
        raise ValueError(f"No rows for {year}")
    rows["rate_per_lakh"] = (
        rows["cases"] / rows["child_population_lakh"]
    )
    rows["rank_by_cases"] = (
        rows["cases"].rank(method="min", ascending=False).astype(int)
    )
    rows["rank_by_rate"] = (
        rows["rate_per_lakh"].rank(method="min", ascending=False).astype(int)
    )
    return rows


def calculate_neighbour_changes(
    df: pd.DataFrame,
    previous_year: int = 2023,
    current_year: int = 2024,
) -> pd.DataFrame:
    """Return 2023 to 2024 changes for Bihar's neighbours."""
    df = _analysis_data(df)
    pair = df[
        df["state"].isin([BIHAR] + NEIGHBOURS)
        & df["year"].isin([previous_year, current_year])
    ].pivot(index="state", columns="year", values="cases")
    pair = pair.reset_index()
    pair["change"] = pair[current_year] - pair[previous_year]
    pair["percent_change"] = (
        pair["change"] / pair[previous_year] * 100
    ).where(pair[previous_year] != 0)
    return pair[["state", previous_year, current_year, "change",
                 "percent_change"]]


def calculate_national_context(
    df: pd.DataFrame,
    previous_year: int = 2023,
    current_year: int = 2024,
) -> dict:
    """Return national change with and without Bihar."""
    df = _analysis_data(df)
    totals = df[df["year"].isin([previous_year, current_year])]
    totals = totals.groupby("year", as_index=False)["cases"].sum()
    previous = int(totals.loc[
        totals["year"] == previous_year, "cases"
    ].iloc[0])
    current = int(totals.loc[
        totals["year"] == current_year, "cases"
    ].iloc[0])
    national_change = current - previous
    return {
        "previous_national_cases": previous,
        "current_national_cases": current,
        "national_change": national_change,
        "national_percent_change": national_change / previous * 100,
        "national_percent_change_excluding_bihar":
            national_change_excluding_state(
                df, BIHAR, previous_year, current_year
            ),
    }


def build_case_study(df: pd.DataFrame) -> pd.DataFrame:
    """Build the annual Bihar case-study table."""
    series = calculate_bihar_series(df)
    ranks_2023 = calculate_ranks(df, 2023).set_index("state").loc[BIHAR]
    ranks_2024 = calculate_ranks(df, 2024).set_index("state").loc[BIHAR]

    series["rank_by_cases_2023"] = None
    series["rank_by_rate_2023"] = None
    series["rank_by_cases_2024"] = None
    series["rank_by_rate_2024"] = None
    series.loc[
        series["year"] == 2023, "rank_by_cases_2023"
    ] = ranks_2023["rank_by_cases"]
    series.loc[
        series["year"] == 2023, "rank_by_rate_2023"
    ] = ranks_2023["rank_by_rate"]
    series.loc[
        series["year"] == 2024, "rank_by_cases_2024"
    ] = ranks_2024["rank_by_cases"]
    series.loc[
        series["year"] == 2024, "rank_by_rate_2024"
    ] = ranks_2024["rank_by_rate"]
    return series[
        COLUMNS[:1] + [
            "state", "cases", "child_population_lakh",
            "rate_per_lakh", "yearly_change",
            "yearly_percent_change", "national_cases",
            "bihar_share_national_pct",
            "rank_by_cases_2023", "rank_by_rate_2023",
            "rank_by_cases_2024", "rank_by_rate_2024",
        ]
    ]


def save_charts(df: pd.DataFrame, figures_dir) -> tuple:
    """Save Bihar and neighbour count charts."""
    series = calculate_bihar_series(df)
    figures_dir.mkdir(parents=True, exist_ok=True)
    bihar_path = figures_dir / "bihar_cases_2018_2024.png"
    neighbours_path = figures_dir / "bihar_vs_neighbours.png"
    if bihar_path.exists() or neighbours_path.exists():
        raise FileExistsError("Refusing to overwrite existing chart files")

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(
        series["year"], series["cases"],
        marker="o", linewidth=2, color="#b54708",
    )
    ax.set_xlim(series["year"].min(), series["year"].max())
    ax.set_xticks(series["year"])
    ax.set_ylim(0, None)
    ax.set_xlabel("Year")
    ax.set_ylabel("Registered juvenile cases")
    ax.set_title("Bihar registered juvenile cases, 2018-2024")
    ax.grid(axis="y", alpha=0.25)
    fig.text(0.01, 0.01, SOURCE_LABEL, fontsize=8)
    fig.tight_layout()
    fig.savefig(bihar_path, dpi=150)
    plt.close(fig)

    neighbour = calculate_neighbour_changes(df)
    neighbour = neighbour.sort_values("change", ascending=False)
    labels = neighbour["state"].tolist()
    changes = neighbour["change"].tolist()
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(labels, changes, color=["#b54708", "#7a9e9f",
                                   "#4c78a8", "#8c6d31"])
    ax.axhline(0, color="black", linewidth=0.8)
    lower = min(0, min(changes)) * 1.15
    upper = max(0, max(changes)) * 1.15
    ax.set_ylim(lower, upper if upper > 0 else 1)
    ax.set_xlabel("State")
    ax.set_ylabel("Change in registered juvenile cases, 2023-2024")
    ax.set_title("Bihar and neighbouring states: 2023-2024 change")
    fig.text(0.01, 0.01, SOURCE_LABEL, fontsize=8)
    fig.tight_layout()
    fig.savefig(neighbours_path, dpi=150)
    plt.close(fig)
    return bihar_path, neighbours_path


def main() -> int:
    """Run the Bihar case study and save outputs."""
    df = pd.read_csv(CLEAN_CSV)
    _check_columns(df)
    study = build_case_study(df)
    study_path = CLEAN_CSV.parent / "bihar_case_study.csv"
    if study_path.exists():
        raise FileExistsError(f"Refusing to overwrite existing file: {study_path}")
    study.to_csv(study_path, index=False)

    figures_dir = CLEAN_CSV.parents[2] / "docs" / "figures"
    bihar_chart, neighbour_chart = save_charts(df, figures_dir)

    history = compare_with_bihar_history(df)
    unusual = calculate_unusual_changes(df)
    bihar_unusual = unusual[
        (unusual["state"] == BIHAR)
        & (unusual["year"] == 2024)
    ].iloc[0]
    context = calculate_national_context(df)
    ranks_2023 = calculate_ranks(df, 2023).set_index("state").loc[BIHAR]
    ranks_2024 = calculate_ranks(df, 2024).set_index("state").loc[BIHAR]
    neighbours = calculate_neighbour_changes(df)

    print("Bihar 2024 case study")
    print(
        f"2023 cases: {study.loc[study['year'] == 2023, 'cases'].iloc[0]:,}"
    )
    print(
        f"2024 cases: {study.loc[study['year'] == 2024, 'cases'].iloc[0]:,}"
    )
    print(
        f"Change: {study.loc[study['year'] == 2024, 'yearly_change'].iloc[0]:+,}"
        f" ({study.loc[study['year'] == 2024, 'yearly_percent_change'].iloc[0]:.1f}%)"
    )
    print(
        "2024 compared with 2018-2023 median/min/max: "
        f"{history['baseline_median']:,.1f} / "
        f"{history['baseline_min']:,} / {history['baseline_max']:,}"
    )
    print(
        f"Bihar 2024 robust score: {bihar_unusual['robust_score']:.2f}; "
        f"flagged: {bool(bihar_unusual['flag'])}"
    )
    print(
        f"Ranks 2023/2024: cases {int(ranks_2023['rank_by_cases'])}/"
        f"{int(ranks_2024['rank_by_cases'])}; "
        f"rate {int(ranks_2023['rank_by_rate'])}/"
        f"{int(ranks_2024['rank_by_rate'])}"
    )
    print(
        f"National change: {context['national_change']:+,} "
        f"({context['national_percent_change']:.1f}%)"
    )
    print(
        "National change excluding Bihar: "
        f"{context['national_percent_change_excluding_bihar']:.1f}%"
    )
    print("\nNeighbour changes:")
    print(neighbours.to_string(index=False))
    print(f"\nSaved {study_path}")
    print(f"Saved {bihar_chart}")
    print(f"Saved {neighbour_chart}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
