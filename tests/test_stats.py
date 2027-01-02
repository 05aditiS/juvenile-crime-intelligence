import pandas as pd
import pytest

from src.analysis.stats import (
    CHANGE_THRESHOLD,
    SCORE_THRESHOLD,
    calculate_state_contributions,
    calculate_unusual_changes,
    national_change_excluding_state,
)


def make(df):
    return pd.DataFrame(df, columns=[
        "year", "state", "cases", "child_population_lakh"
    ])


def test_contribution_math_and_sum_to_national_change():
    df = make([
        [2018, "A", 100, 10],
        [2018, "B", 50, 10],
        [2019, "A", 130, 10],
        [2019, "B", 40, 10],
    ])
    out = calculate_state_contributions(df)
    a = out[(out["previous_year"] == 2018) & (out["state"] == "A")].iloc[0]
    b = out[(out["previous_year"] == 2018) & (out["state"] == "B")].iloc[0]
    assert a["absolute_change"] == 30
    assert a["contribution_percentage_points"] == pytest.approx(20)
    assert a["share_of_national_change_pct"] == pytest.approx(150)
    assert b["share_of_national_change_pct"] == pytest.approx(-50)
    assert out["absolute_change"].sum() == 20
    assert out["national_change"].iloc[0] == 20
    assert national_change_excluding_state(df, "A") == pytest.approx(-20)


def test_zero_previous_cases_and_zero_national_change():
    df = make([
        [2018, "A", 0, 10],
        [2018, "B", 20, 10],
        [2019, "A", 10, 10],
        [2019, "B", 10, 10],
    ])
    out = calculate_state_contributions(df)
    a = out[out["state"] == "A"].iloc[0]
    assert pd.isna(a["percent_change"])

    flat = make([
        [2018, "A", 10, 10],
        [2018, "B", 20, 10],
        [2019, "A", 20, 10],
        [2019, "B", 10, 10],
    ])
    flat_out = calculate_state_contributions(flat)
    assert flat_out["national_change"].iloc[0] == 0
    assert flat_out["share_of_national_change_pct"].isna().all()


def test_jk_ladakh_2019_to_2020_rule():
    df = make([
        [2019, "Jammu and Kashmir", 100, 50],
        [2020, "Jammu and Kashmir", 60, 40],
        [2020, "Ladakh", 40, 10],
    ])
    out = calculate_state_contributions(df)
    row = out[out["state"] == "Jammu and Kashmir + Ladakh"].iloc[0]
    assert row["previous_cases"] == 100
    assert row["current_cases"] == 100
    assert row["absolute_change"] == 0
    assert pd.isna(row["share_of_national_change_pct"])


def test_mad_zero_and_too_few_baseline_years():
    stable = make([
        [2018, "A", 10, 10],
        [2019, "A", 10, 10],
        [2020, "A", 10, 10],
    ])
    stable_out = calculate_unusual_changes(stable)
    assert stable_out["robust_score"].isna().all()
    assert stable_out["score_reason"].eq("fewer than 4 baseline years").all()

    seven = make([[year, "A", 10, 10] for year in range(2018, 2025)])
    seven_out = calculate_unusual_changes(seven)
    assert seven_out["robust_score"].isna().all()
    assert seven_out["score_reason"].eq("MAD is 0").all()


def test_clear_outlier_flagged_and_stable_series_not_flagged():
    values = [100, 101, 99, 100, 102, 98, 500]
    outlier = make([
        [year, "A", cases, 10]
        for year, cases in zip(range(2018, 2025), values)
    ])
    outlier_out = calculate_unusual_changes(outlier)
    row = outlier_out[outlier_out["year"] == 2024].iloc[0]
    assert abs(row["robust_score"]) >= SCORE_THRESHOLD
    assert abs(row["cases"] - row["baseline_median"]) >= CHANGE_THRESHOLD
    assert row["flag"]

    stable_values = [100, 101, 99, 100, 102, 98, 100]
    stable = make([
        [year, "A", cases, 10]
        for year, cases in zip(range(2018, 2025), stable_values)
    ])
    stable_out = calculate_unusual_changes(stable)
    assert not stable_out["flag"].any()


def test_real_dataset_key_results():
    from src.data.validate import CLEAN_CSV
    df = pd.read_csv(CLEAN_CSV)
    totals = df.groupby("year")["cases"].sum()
    assert totals.loc[2023] == 31365
    assert totals.loc[2024] == 34878
    assert totals.loc[2024] - totals.loc[2023] == 3513

    pivot = df[df["state"] == "Bihar"].set_index("year")["cases"]
    assert pivot.loc[2023] == 1818
    assert pivot.loc[2024] == 5037
    change = pivot.loc[2024] - pivot.loc[2023]
    assert change == 3219
    assert change / 3513 * 100 == pytest.approx(91.6, abs=0.1)

    excluded = national_change_excluding_state(df, "Bihar")
    assert excluded == pytest.approx(1.0, abs=0.1)

    unusual = calculate_unusual_changes(df)
    bihar = unusual[(unusual["state"] == "Bihar") & (unusual["year"] == 2024)]
    assert not bihar.empty
    assert bihar.iloc[0]["flag"]
