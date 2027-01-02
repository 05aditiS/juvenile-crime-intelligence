import pandas as pd
import pytest

from src.analysis.bihar import (
    calculate_bihar_series,
    compare_with_bihar_history,
    calculate_neighbour_changes,
    calculate_national_context,
    calculate_ranks,
)


def make(df):
    return pd.DataFrame(
        df,
        columns=["year", "state", "cases", "child_population_lakh"],
    )


def test_bihar_series_and_history():
    df = make([
        [2018, "Bihar", 100, 100],
        [2018, "A", 100, 100],
        [2019, "Bihar", 150, 100],
        [2019, "A", 50, 100],
        [2020, "Bihar", 120, 100],
        [2020, "A", 80, 100],
    ])
    series = calculate_bihar_series(df)
    row = series[series["year"] == 2019].iloc[0]
    assert row["yearly_change"] == 50
    assert row["yearly_percent_change"] == 50
    assert row["bihar_share_national_pct"] == 75

    history = compare_with_bihar_history(df, recent_year=2020)
    assert history["baseline_median"] == 125
    assert history["baseline_min"] == 100
    assert history["baseline_max"] == 150


def test_ranking_by_cases_and_rate():
    df = make([
        [2024, "Bihar", 100, 50],
        [2024, "Small", 50, 10],
        [2024, "Large", 200, 100],
    ])
    ranks = calculate_ranks(df, 2024).set_index("state").loc["Bihar"]
    assert ranks["rank_by_cases"] == 2
    assert ranks["rank_by_rate"] == 2


def test_neighbour_changes():
    df = make([
        [2023, "Bihar", 100, 475],
        [2023, "Uttar Pradesh", 200, 800],
        [2023, "Jharkhand", 50, 100],
        [2023, "West Bengal", 80, 300],
        [2024, "Bihar", 180, 475],
        [2024, "Uttar Pradesh", 220, 800],
        [2024, "Jharkhand", 70, 100],
        [2024, "West Bengal", 60, 300],
    ])
    changes = calculate_neighbour_changes(df).set_index("state")
    assert changes.loc["Bihar", "change"] == 80
    assert changes.loc["Uttar Pradesh", "change"] == 20
    assert changes.loc["Jharkhand", "change"] == 20
    assert changes.loc["West Bengal", "change"] == -20


def test_real_bihar_results():
    from src.data.validate import CLEAN_CSV
    df = pd.read_csv(CLEAN_CSV)
    series = calculate_bihar_series(df).set_index("year")
    assert series.loc[2023, "cases"] == 1818
    assert series.loc[2024, "cases"] == 5037
    change = 5037 - 1818
    assert change == 3219
    assert change / 1818 * 100 == pytest.approx(177.1, abs=0.2)

    context = calculate_national_context(df)
    assert change / context["national_change"] * 100 == pytest.approx(
        91.6, abs=0.1
    )
    assert context["national_percent_change_excluding_bihar"] == pytest.approx(
        1.0, abs=0.1
    )

