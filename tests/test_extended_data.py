import pandas as pd
import pytest

from src.analysis.bihar import (
    calculate_bihar_series,
    calculate_national_context,
    calculate_ranks,
)
from src.analysis.stats import (
    calculate_state_contributions,
    calculate_unusual_changes,
    national_change_excluding_state,
)
from src.data.validate import CLEAN_CSV, NATIONAL_TOTALS, find_problems


@pytest.fixture
def combined():
    return pd.read_csv(CLEAN_CSV)


def test_expected_rows_per_year(combined):
    counts = combined.groupby("year").size().to_dict()
    assert counts == {
        2013: 34,
        2014: 35,
        2015: 35,
        2016: 35,
        2017: 35,
        2018: 35,
        2019: 35,
        2020: 36,
        2021: 36,
        2022: 36,
        2023: 36,
        2024: 36,
    }
    assert len(combined) == 424
    assert not combined[["year", "state"]].duplicated().any()


def test_boundaries(combined):
    assert not combined[
        (combined["year"] == 2013)
        & (combined["state"] == "Telangana")
    ].any(axis=None)
    assert not combined[
        (combined["year"] < 2020)
        & (combined["state"] == "Ladakh")
    ].any(axis=None)


def test_published_national_totals(combined):
    for year, published in NATIONAL_TOTALS.items():
        assert int(combined.loc[combined["year"] == year, "cases"].sum()) == (
            published
        )
    assert find_problems(combined) == []


def test_existing_2018_2024_rows_unchanged(combined):
    from src.data.validate import ROOT

    original = pd.read_csv(
        ROOT / "data" / "processed" / "juvenile_cases_2018_2024.csv"
    )
    current = combined[combined["year"] >= 2018]
    pd.testing.assert_frame_equal(
        current.reset_index(drop=True),
        original.sort_values(
            ["year", "state"], ignore_index=True
        ),
        check_dtype=False,
    )


def test_stats_and_bihar_keep_2018_2024_results(combined):
    contributions = calculate_state_contributions(combined)
    latest = contributions[
        (contributions["previous_year"] == 2023)
        & (contributions["current_year"] == 2024)
        & (contributions["state"] == "Bihar")
    ].iloc[0]
    assert latest["absolute_change"] == 3219
    assert latest["share_of_national_change_pct"] == pytest.approx(
        91.6, abs=0.1
    )
    assert national_change_excluding_state(combined, "Bihar") == pytest.approx(
        1.0, abs=0.1
    )

    bihar = calculate_bihar_series(combined).set_index("year")
    assert bihar.loc[2023, "cases"] == 1818
    assert bihar.loc[2024, "cases"] == 5037
    assert bihar.loc[2024, "yearly_change"] == 3219
    context = calculate_national_context(combined)
    assert context["national_percent_change_excluding_bihar"] == pytest.approx(
        1.0, abs=0.1
    )
    ranks = calculate_ranks(combined, 2024).set_index("state").loc["Bihar"]
    assert ranks["rank_by_cases"] == 1

    unusual = calculate_unusual_changes(combined)
    jk = unusual[
        (unusual["state"] == "Jammu and Kashmir + Ladakh")
        & (unusual["year"] == 2024)
    ].iloc[0]
    assert jk["cases"] == 275
    assert jk["child_population_lakh"] == 49.9
