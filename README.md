# Juvenile Crime Intelligence

**When juvenile crime numbers change, how much is a real change, and how much comes from reporting, policing or law?**

This project studies official data on cases registered against juveniles in India. It aims to combine a clean dataset, statistical analysis, an interactive dashboard and a natural-language query agent that shows its sources.

It began as my Class 12 project using pandas, NumPy and Matplotlib. I am now rebuilding it during my BTech as a reproducible data science and AI project.

> **Status:** in development. The 2022-2024 state-level dataset is ready. See the [roadmap](#roadmap) for what is planned.

## Contents

- [Why this project](#why-this-project)
- [First findings](#first-findings)
- [Research questions](#research-questions)
- [Dataset](#dataset)
- [How it will work](#how-it-will-work)
- [Methods](#methods)
- [Repository structure](#repository-structure)
- [Getting started](#getting-started)
- [Roadmap](#roadmap)
- [Limitations](#limitations)
- [Ethics](#ethics)
- [Sources](#sources)

## Why this project

Crime statistics are often reported as a single headline, such as "juvenile crime rose 11%". That number alone does not show:

- whether the change is spread across the country or comes from one state
- whether more offences happened or more were recorded
- whether states of very different sizes are being compared fairly

This project looks behind the headline and states clearly what the data cannot show.

## First findings

| Year | Cases | Change from previous year | Cases per lakh children |
|---|---:|---:|---:|
| 2022 | 30,555 | - | 6.9 |
| 2023 | 31,365 | +2.7% | 7.1 |
| 2024 | 34,878 | +11.2% | 7.9 |

**1. One state explains most of the 2024 increase.**
Cases in Bihar rose from 1,818 to 5,037 (+177%). That is 3,219 of the 3,513 additional cases nationally, or about 92%. Excluding Bihar, the national increase is about 1.0%. This data alone cannot say whether Bihar's jump reflects more offences, better recording or another cause.

**2. Counts and rates tell different stories.**
In 2024, Bihar had the most cases, but Delhi had the highest rate.

| State/UT | Cases in 2024 | Cases per lakh children |
|---|---:|---:|
| Delhi | 2,306 | 41.6 |
| Chhattisgarh | 2,180 | 22.4 |
| Haryana | 1,550 | 17.0 |
| Bihar | 5,037 | 10.6 |

This table shows selected states, not a ranking. Rates in small territories such as Chandigarh can move sharply with only a few cases.

## Research questions

1. Which state-level changes are unusual compared with that state's own history?
2. How much does each state contribute to the national change?
3. Do trends shift around major events, such as the Juvenile Justice Act 2015, COVID-19 and the 2024 move from the IPC to the BNS?
4. Are juvenile case rates associated with factors such as school dropout, poverty or urbanisation?
5. Can a query agent answer questions about this data accurately, and refuse those the data cannot answer?

## Dataset

**Coverage:** 28 states and 8 union territories, 2022-2024 (108 state-year rows)

| Column | Type | Meaning |
|---|---|---|
| `year` | integer | Reporting year |
| `state` | text | State or union territory |
| `cases` | integer | Cases registered against juveniles |
| `child_population_lakh` | decimal | Child population in lakh (1 lakh = 100,000) |

**Derived measure**

```text
case rate = cases / child_population_lakh
```

**Files**

- `data/raw/juvenile_cases_2022_2024_wide.csv`: one row per state, one column per year
- `data/processed/juvenile_cases_2022_2024.csv`: one row per state per year, used for analysis

**Check:** state totals add up to the published national totals for all three years.

## How it will work

```mermaid
flowchart LR
    A[NCRB tables] --> B[Clean and validate]
    B --> C[(Database)]
    C --> D[Statistical analysis]
    C --> E[Query agent]
    D --> F[Dashboard]
    E --> F
```

1. **Clean and validate:** standardise state names and check totals, duplicates and missing values.
2. **Store:** keep the data in a small SQL database, with a source for each figure.
3. **Analyse:** measure trends, contributions and unusual changes.
4. **Ask:** turn a plain-language question into a SQL query.
5. **Show:** present the results with their sources and limitations.

## Methods

| Part | Planned approach | How it will be checked |
|---|---|---|
| Trends | Rates and state contributions | Totals matched to NCRB |
| Unusual changes | Robust z-scores, change-point detection | Manual review of flagged cases |
| Policy impact | Interrupted time series | Sensitivity and placebo tests |
| Forecasting | Simple statistical models with uncertainty ranges | Compared with a "same as last year" baseline |
| Query agent | Language model that writes read-only SQL | About 100 questions with known answers |

Three years of data are too few for reliable forecasting or change-point detection. Those parts will start once earlier years are added.

## Repository structure

```text
juvenile-crime-intelligence/
├── data/
│   ├── raw/            # Original data, never edited
│   └── processed/      # Analysis-ready data
├── src/                # Source code
├── tests/              # Automated tests
├── app.py              # Application entry point
├── requirements.txt    # Python dependencies
└── README.md
```

## Getting started

You need Python 3 and Git.

```bash
git clone https://github.com/05aditiS/juvenile-crime-intelligence.git
cd juvenile-crime-intelligence
python -m venv .venv
```

Activate the environment:

```bash
# Windows
.venv\Scripts\activate

# macOS or Linux
source .venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Explore the data:

```python
import pandas as pd

df = pd.read_csv("data/processed/juvenile_cases_2022_2024.csv")
df["rate"] = df["cases"] / df["child_population_lakh"]

print(df.groupby("year")["cases"].sum())
print(df[df["year"] == 2024].nlargest(5, "rate"))
```

## Roadmap

- [x] Collect state-level data for 2022-2024
- [x] Check state totals against national totals
- [ ] Add data for 2013-2021
- [ ] Build the database and automated tests
- [ ] Analyse trends and unusual changes
- [ ] Study policy and socio-economic factors
- [ ] Add forecasting with uncertainty ranges
- [ ] Build the dashboard
- [ ] Build and evaluate the query agent
- [ ] Publish a short research report

## Limitations

- **Registered cases are not all offences.** Some incidents are never reported or recorded.
- **Cases are not children.** One case can involve several children.
- **Only the main offence is counted.** When one case includes several offences, NCRB counts the most serious.
- **Population is fixed.** The same child population is used for all three years, so rate changes here reflect only changes in cases.
- **Laws changed.** The BNS replaced the IPC in July 2024, which affects comparisons by offence type.
- **Zeros need care.** A zero means no cases were reported, not that no offences took place.
- **Association is not causation.** State-level patterns do not explain individual behaviour.

## Ethics

This project uses only aggregated public data and contains no information about individual children.

It will **not**:

- predict whether a child will offend
- profile individuals or communities
- label states as "most criminal"

The aim is to support better understanding of the data, prevention and child welfare.

## Sources

- National Crime Records Bureau (NCRB), *Crime in India* 2022, 2023 and 2024
- [Factly: juvenile crime data, 2013-2022](https://factly.in/data-ncrb-data-indicates-that-crimes-committed-by-juveniles-down-30-between-2013-2022/amp)
- [ThePrint/PTI: juvenile crime in 2024](https://theprint.in/india/over-11-pc-increase-in-crimes-by-juveniles-bihar-sees-177-pc-jump-ncrb/2924148/)

## Author

**Aditi** · [@05aditiS](https://github.com/05aditiS)