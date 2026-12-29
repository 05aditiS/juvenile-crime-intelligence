import pandas as pd
import pytest

from src.data.clean import clean


def make(rows):
    return pd.DataFrame(
        rows, columns=["year", "state", "cases", "child_population_lakh"]
    )


def test_fixes_names_and_calculates_rate():
    out = clean(make([["2010", " Orissa ", "1,000", "100"]]))
    assert out.loc[0, "state"] == "Odisha"
    assert out.loc[0, "rate_per_lakh"] == 10.0


def test_removes_total_rows():
    out = clean(make([["2024", "Goa", "15", None],
                      ["2024", "Total State(s)", "999", None]]))
    assert out["state"].tolist() == ["Goa"]


def test_rejects_unknown_state():
    with pytest.raises(ValueError, match="Unknown state"):
        clean(make([["2024", "Atlantis", "5", None]]))