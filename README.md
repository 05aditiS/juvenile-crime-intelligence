# Juvenile Crime Intelligence

**When juvenile crime numbers change, how much is a real change, and how much comes from reporting, policing or law?**

This project studies official data on cases registered against juveniles in India. It aims to combine a validated dataset, statistical analysis, an interactive dashboard and a natural-language query agent that shows its sources.

It began as my Class 12 project using pandas, NumPy and Matplotlib. I am now rebuilding it during my BTech as a reproducible data science and AI project.

> **Status:** the 2013-2024 dataset, automated checks, PostgreSQL database, state contributions and unusual-change screen are working. The Bihar 2024 case study is available as a draft because official NCRB verification is pending. The dashboard, forecasting and query agent are planned.

## Contents

- [Why this project](#why-this-project)
- [First findings](#first-findings)
- [Research questions](#research-questions)
- [Dataset](#dataset)
- [Architecture](#architecture)
- [Database](#database)
- [Methods](#methods)
- [Repository structure](#repository-structure)
- [Getting started](#getting-started)
- [Testing](#testing)
- [Roadmap](#roadmap)
- [Limitations](#limitations)
- [Ethics](#ethics)
- [Guide for AI assistants](#guide-for-ai-assistants)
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
| 2018 | 31,591 | - | 7.1 |
| 2019 | 32,269 | +2.1% | 7.3 |
| 2020 | 29,768 | -7.8% | 6.7 |
| 2021 | 31,170 | +4.7% | 7.0 |
| 2022 | 30,555 | -2.0% | 6.9 |
| 2023 | 31,365 | +2.7% | 7.1 |
| 2024 | 34,878 | +11.2% | 7.9 |

**1. One state explains most of the 2024 increase.**
Cases in Bihar rose from 1,818 in 2023 to 5,037 in 2024 (+177%). That is 3,219 of the 3,513 additional cases nationally, or about 92%. Excluding Bihar, the national increase is about 1.0%. From 2018 to 2023, Bihar's yearly count stayed between 671 and 1,818.

This data alone cannot say whether the jump reflects more offences, better recording or another cause.

**2. Counts and rates tell different stories.**
In 2024, Bihar had the most cases, but Delhi had the highest rate.

| State/UT | Cases in 2024 | Cases per lakh children |
|---|---:|---:|
| Delhi | 2,306 | 41.6 |
| Chhattisgarh | 2,180 | 22.4 |
| Haryana | 1,550 | 17.0 |
| Bihar | 5,037 | 10.6 |

This table shows selected states, not a ranking. Rates in small territories can move sharply with only a few cases.

**2023-2024 state contributions**

The national total increased by 3,513 cases. Bihar contributed 3,219 cases, or about 91.6% of the net increase; excluding Bihar, the national change was about 1.0%. Percentage-point contributions are the primary measure; shares can be negative or exceed 100% when states move in opposite directions.

The unusual-change screen is retrospective: with only seven years, it is not a significance test and its flags are worth investigating, not proof of an increase or a crime. The 2020 and 2021 rows carry a COVID-19 caution.

## Research questions

1. How much does each state contribute to the national change?
2. Which state-level changes are unusual compared with that state's own history?
3. Do trends shift around major events, such as the Juvenile Justice Act 2015, COVID-19 and the 2024 move from the IPC to the BNS?
4. Are juvenile case rates associated with factors such as school dropout, poverty or urbanisation?
5. Can a query agent answer questions about this data accurately, and refuse those the data cannot answer?

Question 3 needs data from before 2018 to study the 2015 Act.

## Dataset

**Coverage:** states and union territories, 2013-2024 (424 state-year rows)

**Main file:** `data/processed/juvenile_cases_2013_2024.csv`

The existing `data/processed/juvenile_cases_2018_2024.csv` remains unchanged.

| Column | Type | Meaning |
|---|---|---|
| `year` | integer | Reporting year |
| `state` | text | State or union territory |
| `cases` | integer | Cases registered against juveniles (IPC/BNS + SLL) |
| `child_population_lakh` | decimal | Child population in lakh, based on the 2011 Census |

1 lakh = 100,000.

```text
case rate = cases / child_population_lakh
```

**Other data files**

- `data/raw/ncrb_2013_2017.csv`: official 2013-2017 IPC+SLL cases reported against juveniles
- `data/raw/ncrb_2018_2021_wide.csv`: NCRB figures for 2018-2021
- `data/raw/ncrb_5a1.csv` and `data/raw/juvenile_cases.csv`: source data for later years
- `data/processed/juvenile_cases_clean.csv`: cleaned 2022-2024 data
- `data/processed/juvenile_cases_2013_2024.csv`: combined 2013-2024 analysis-ready data

**Boundary rules**

- 2018-2019 have 35 states/UTs because Jammu and Kashmir includes Ladakh.
- 2020 onwards have 36, with Ladakh reported separately.
- Ladakh has no rows for 2018-2019. It is not recorded as zero.
- Dadra and Nagar Haveli and Daman and Diu are combined in every year.
- 2013-2017 use Jammu and Kashmir including Ladakh.
- Telangana was formed in June 2014. It has no 2013 row; Andhra Pradesh covers the undivided state in 2013.

**Check:** state totals add up to the published national total for every year.

## Architecture

```mermaid
flowchart LR
    A[NCRB tables] --> B[Clean and combine]
    B --> C[Validate]
    C --> D[(PostgreSQL)]
    D --> E[Statistical analysis]
    D --> F[Query agent]
    E --> G[Dashboard]
    F --> G
```

Everything up to PostgreSQL is working. The remaining parts are planned.

| Area | Tools |
|---|---|
| Data | Python, pandas |
| Database | PostgreSQL, SQLAlchemy, psycopg |
| Settings | python-dotenv |
| Tests | pytest |

## Database

**`states`**

| Column | Notes |
|---|---|
| `state_id` | Primary key |
| `name` | Unique state/UT name |

**`juvenile_cases`**

| Column | Notes |
|---|---|
| `state_id` | Links to `states` |
| `year` | Primary key together with `state_id` |
| `cases` | Zero or above |
| `child_population_lakh` | Above zero |

**`case_rates`** is a view with `state`, `year`, `cases`, `child_population_lakh` and `rate_per_lakh`. Use it for analysis and queries.

## Methods

| Part | Planned approach | How it will be checked |
|---|---|---|
| Trends | Rates and state contributions | Totals matched to NCRB |
| Unusual changes | Robust z-scores against each state's history | Manual review of flagged cases |
| Policy impact | Interrupted time series | Sensitivity and placebo tests |
| Forecasting | Simple statistical models with uncertainty ranges | Compared with a "same as last year" baseline |
| Query agent | Language model that writes read-only SQL | About 100 questions with known answers |

Seven yearly values are too few for reliable forecasting, so that part will start once older data is added.

## Repository structure

```text
juvenile-crime-intelligence/
├── data/
│   ├── raw/                # Original data, never edited
│   └── processed/          # Analysis-ready data
├── sql/
│   └── schema.sql          # Tables and case_rates view
├── src/
│   ├── config.py           # Reads settings from .env
│   └── data/
│       ├── clean.py        # Cleans source data
│       ├── reshape.py      # Reshapes source tables
│       ├── combine.py      # Joins 2018-2021 with 2022-2024
│       │                   # and builds the 2013-2024 dataset
│       ├── validate.py     # Checks data quality and totals
│       └── load.py         # Loads data into PostgreSQL
│   ├── analysis/
│   │   ├── stats.py    # State contributions and unusual-change screen
│   │   └── bihar.py    # Bihar 2024 case study
├── tests/                  # Automated tests
├── app.py                  # Application entry point
├── requirements.txt        # Python dependencies
├── docs/
│   ├── bihar_2024_case_study.md
│   ├── data_sources.md
│   └── figures/
└── README.md
```

**Planned:** `src/analysis/`, `src/agent/`, `notebooks/` and `docs/`.

## Getting started

You need Python 3, Git and PostgreSQL.

**1. Get the project**

```bash
git clone https://github.com/05aditiS/juvenile-crime-intelligence.git
cd juvenile-crime-intelligence
python -m venv .venv
```

**2. Activate the environment**

```bash
# Windows
.venv\Scripts\activate

# macOS or Linux
source .venv/bin/activate
```

**3. Install the dependencies**

```bash
pip install -r requirements.txt
```

**4. Create the database user and database**

Run these one at a time as a PostgreSQL admin, using your own password:

```sql
CREATE ROLE juvenile_app WITH LOGIN PASSWORD 'your_password';
```

```sql
CREATE DATABASE juvenile_crime OWNER juvenile_app;
```

**5. Create a `.env` file in the main folder**

```text
DATABASE_URL=postgresql+psycopg://juvenile_app:your_password@localhost:5432/juvenile_crime
```

Never commit this file.

**6. Build, check and load the data**

```bash
python -m src.data.combine
python -m src.data.validate
python -m src.data.load
```

The loader can be run again without creating duplicates.

**7. Try a query**

```sql
SELECT state, cases, rate_per_lakh
FROM case_rates
WHERE year = 2024
ORDER BY rate_per_lakh DESC
LIMIT 5;
```

**7. Run the Phase 3 state analysis**

```bash
python -m src.analysis.stats
```

This prints a readable summary and saves
`data/processed/state_contributions.csv` and
`data/processed/unusual_changes.csv`. It does not require PostgreSQL.

**8. Run the Bihar 2024 case study**

```bash
python -m src.analysis.bihar
```

This saves `data/processed/bihar_case_study.csv` and two charts in
`docs/figures/`. Read the [Bihar 2024 case-study report](docs/bihar_2024_case_study.md).
Official NCRB verification is pending.

## Testing

```bash
python -m pytest -v
```

The tests cover cleaning, combining years, missing columns and values, duplicates, negative counts, incorrect national totals and the Ladakh boundary rule.

## Roadmap

**Phase 1: Planning**
- [x] Define the research question and scope

**Phase 2: Data foundation**
- [x] Collect state-level data for 2018-2024
- [x] Add official 2013-2017 IPC+SLL cases against juveniles
- [x] Add validation and automated tests
- [x] Build the PostgreSQL database and loader

**Phase 3: Analysis (next)**
- [x] Measure state contributions to national change
- [x] Flag unusual state-level changes
- [ ] Write a Bihar 2024 case study (draft; official verification pending)
- [ ] Study policy and socio-economic factors
- [ ] Add forecasting with uncertainty ranges

**Phase 4: Query agent**
- [ ] Add a read-only database user
- [ ] Build the natural-language query agent
- [ ] Measure its accuracy on about 100 questions

**Phase 5: Presentation**
- [ ] Build the dashboard
- [ ] Add Docker and automated GitHub checks
- [ ] Publish a short research report

## Limitations

- **Registered cases are not all offences.** Some incidents are never reported or recorded.
- **Cases are not children.** One case can involve several children.
- **Only the main offence is counted.** When one case includes several offences, NCRB counts the most serious.
- **Population is fixed.** The 2011 child population is used for every year, so rate changes reflect only changes in cases.
- **Laws changed.** The BNS replaced the IPC in July 2024, which affects comparisons by offence type.
- **Boundaries changed.** Jammu and Kashmir includes Ladakh in 2018-2019.
- **2013-2017 boundaries differ.** Telangana is absent from 2013, Jammu and Kashmir includes Ladakh, and Dadra and Nagar Haveli is combined with Daman and Diu.
- **The 2014 national total is disputed in a separate Parliament reply.** This project retains the PIB Annexure-I published total of 38,455 until the source discrepancy can be checked directly.
- **COVID-19 affects comparisons.** Figures for 2020 and 2021 need extra care.
- **Zeros need care.** A zero means no cases were reported, not that no offences took place.
- **Association is not causation.** State-level patterns do not explain individual behaviour.

## Ethics

This project uses only aggregated public data and contains no information about individual children.

It will **not**:

- predict whether a child will offend
- profile individuals or communities
- label states as "most criminal"

The aim is to support better understanding of the data, prevention and child welfare.

## Guide for AI assistants

Read this whole README before helping with the project.

**About the developer**
- BTech student building this for a degree project and for AI, data science and computer science master's applications in Germany
- Works on Windows with VS Code, Command Prompt, PostgreSQL 15 and pgAdmin
- Prefers simple, step-by-step instructions with complete files

**Current state**
- Phase 2 is working for 2018-2024.
- The next task is Phase 3: `src/analysis/stats.py`, covering state contributions and unusual changes.
- Files for analysis, the agent and notebooks may exist locally but be empty. Ask before assuming what they contain.

**Data rules**
- Never invent, estimate or silently change crime figures.
- Never edit files in `data/raw/`.
- Never store missing data as zero.
- Give an official source for every new figure.
- When adding a year, add its published national total to `NATIONAL_TOTALS` in `validate.py`.
- If validation fails, find the cause. Do not weaken the check to make it pass.

**Code rules**
- Keep code simple, readable and close to the existing style.
- Run modules from the main folder, for example `python -m src.data.load`.
- Reuse `ROOT`, `CLEAN_CSV` and `COLUMNS` from `src/data/validate.py`.
- Read settings from `src/config.py`. Never put passwords or keys in code.
- Add tests for new behaviour and keep existing tests passing.
- Ask to see an existing file before replacing it.

**Analysis rules**
- Compare states using rates as well as counts.
- Describe unusual changes as "worth investigating", not as proof of more crime.
- Do not claim causes the data cannot support.
- Compare every forecast with a simple baseline and show its uncertainty.
- Do not use deep learning on this small yearly dataset.

**Query agent rules**
- Use a read-only database user and allow only `SELECT` queries.
- Show the SQL and data source with each answer.
- Refuse questions the data cannot answer.

**Git workflow**
- Use one branch and one pull request per feature.
- Name branches like `feat/state-analysis` or `docs/update-readme`.
- Start commit messages with `feat:`, `fix:`, `docs:` or `test:`.
- Add files by name instead of using `git add .`.
- Never commit `.env`.

## Sources

- National Crime Records Bureau (NCRB), *Crime in India*, state-wise juvenile tables
- [PIB release 1595255: cases against juveniles in 2013-2017](https://www.pib.gov.in/PressReleasePage.aspx?PRID=1595255)
- [Parliament 2014-2016 cross-check PDF](https://eparlib.nic.in/bitstream/123456789/806256/1/AU430.pdf) (could not be opened from this environment)
- [Parliament 2014 total discrepancy PDF](https://eparlib.nic.in/bitstream/123456789/705989/1/56564.pdf) (could not be opened from this environment)
- [NCRB Table 5A.1, 2018-2020](https://www.ncrb.mha.gov.in/uploads/2022/July/11/custom/crime-in-india/table-5A.1-2020.pdf)
- [PIB government reply, 2019-2021](https://www.pib.gov.in/PressReleasePage.aspx?PRID=1911738&reg=48&lang=2)
- [ThePrint/PTI: juvenile crime in 2024](https://theprint.in/india/over-11-pc-increase-in-crimes-by-juveniles-bihar-sees-177-pc-jump-ncrb/2924148/)

## Author

**Aditi** · [@05aditiS](https://github.com/05aditiS)