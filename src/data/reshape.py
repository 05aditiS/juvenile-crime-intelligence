from pathlib import Path

import pandas as pd

RAW = Path(__file__).resolve().parents[2] / "data" / "raw"

wide = pd.read_csv(RAW / "ncrb_5a1.csv")
long = wide.melt(
    id_vars=["state", "child_population_lakh"],
    var_name="year",
    value_name="cases",
)
long = long[["year", "state", "cases", "child_population_lakh"]]
long.to_csv(RAW / "juvenile_cases.csv", index=False)

print(f"{len(long)} rows")
print(long.groupby("year")["cases"].sum())