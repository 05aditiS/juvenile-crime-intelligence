CREATE TABLE IF NOT EXISTS states (
    state_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS juvenile_cases (
    state_id INTEGER NOT NULL REFERENCES states (state_id),
    year INTEGER NOT NULL,
    cases INTEGER NOT NULL CHECK (cases >= 0),
    child_population_lakh NUMERIC(8, 1) NOT NULL
        CHECK (child_population_lakh > 0),
    PRIMARY KEY (state_id, year)
);

CREATE OR REPLACE VIEW case_rates AS
SELECT
    s.name AS state,
    c.year,
    c.cases,
    c.child_population_lakh,
    ROUND(c.cases / c.child_population_lakh, 2) AS rate_per_lakh
FROM juvenile_cases c
JOIN states s ON s.state_id = c.state_id;