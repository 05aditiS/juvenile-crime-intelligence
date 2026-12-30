import pandas as pd
import pytest

from src.data.validate import CLEAN_CSV, find_problems


@pytest.fixture
def df():
    return pd.read_csv(CLEAN_CSV)


def test_clean_data_passes(df):
    assert find_problems(df) == []


def test_finds_missing_column(df):
    problems = find_problems(df.drop(columns="cases"))
    assert "Missing columns" in problems[0]


def test_finds_duplicate_rows(df):
    broken = pd.concat([df, df.head(1)], ignore_index=True)
    assert "Duplicate state-year rows found" in find_problems(broken)


def test_finds_missing_value(df):
    df["cases"] = df["cases"].where(df.index != 0)
    assert "Missing values found" in find_problems(df)


def test_finds_negative_cases(df):
    df.loc[0, "cases"] = -1
    assert "Negative case counts found" in find_problems(df)


def test_finds_wrong_national_total(df):
    df.loc[df["year"] == 2024, "cases"] += 1
    assert any("2024: total is" in p for p in find_problems(df))