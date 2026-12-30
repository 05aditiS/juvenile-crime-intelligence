"""Validate the cleaned data and load it into PostgreSQL."""

import pandas as pd
from sqlalchemy import create_engine, text

from src.config import DATABASE_URL
from src.data.validate import CLEAN_CSV, COLUMNS, ROOT, find_problems

SCHEMA = ROOT / "sql" / "schema.sql"

INSERT_STATE = text("""
    INSERT INTO states (name) VALUES (:state)
    ON CONFLICT (name) DO NOTHING
""")

INSERT_CASES = text("""
    INSERT INTO juvenile_cases (state_id, year, cases, child_population_lakh)
    VALUES (
        (SELECT state_id FROM states WHERE name = :state),
        :year, :cases, :child_population_lakh
    )
    ON CONFLICT (state_id, year) DO UPDATE SET
        cases = EXCLUDED.cases,
        child_population_lakh = EXCLUDED.child_population_lakh
""")

TOTALS = text("""
    SELECT year, COUNT(*) AS states, SUM(cases) AS cases
    FROM juvenile_cases GROUP BY year ORDER BY year
""")


def main() -> None:
    if not DATABASE_URL:
        raise SystemExit("DATABASE_URL is missing from .env")

    df = pd.read_csv(CLEAN_CSV)
    problems = find_problems(df)
    if problems:
        raise SystemExit("Data not loaded:\n- " + "\n- ".join(problems))

    states = [{"state": name} for name in df["state"].unique()]
    statements = SCHEMA.read_text(encoding="utf-8").split(";")

    # One transaction: if any step fails, nothing is saved.
    with create_engine(DATABASE_URL).begin() as conn:
        for statement in statements:
            if statement.strip():
                conn.execute(text(statement))
        conn.execute(INSERT_STATE, states)
        conn.execute(INSERT_CASES, df[COLUMNS].to_dict("records"))

        for row in conn.execute(TOTALS):
            print(f"{row.year}: {row.states} states/UTs, {row.cases} cases")


if __name__ == "__main__":
    main()