import pandas as pd

from src.data.combine import HISTORY_CSV, RECENT_CSV, combine


def test_ladakh_is_counted_with_jammu_and_kashmir_before_2020():
    df = combine(pd.read_csv(HISTORY_CSV), pd.read_csv(RECENT_CSV))
    old = df[df["year"] == 2019].set_index("state")

    assert "Ladakh" not in old.index
    assert old.loc["Jammu and Kashmir", "child_population_lakh"] == 49.9