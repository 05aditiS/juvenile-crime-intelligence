# Bihar 2024 registered juvenile-cases case study

## Short answer

The project data contains 1,818 registered juvenile cases for Bihar in 2023 and 5,037 in 2024. That is a change of 3,219 cases, or about 177.1%. The 5,037 figure is **not officially verified against NCRB** in this repository: the NCRB source page and attempted 2024 table download were unavailable during review. The project has not changed the value.

## Data and verification status

The values trace from `data/processed/juvenile_cases_2018_2024.csv` to `data/raw/ncrb_5a1.csv` and `data/raw/juvenile_cases.csv`. The 2024 report and table should be checked in the official *Crime in India* publication. The likely table is Table 5A.1, but report year, page and footnotes could not be confirmed.

Official source to check: [NCRB Crime in India year-wise page](https://ncrb.gov.in/crime-in-india-year-wise.html). The project could not open it or inspect Bihar-specific footnotes. The figure remains pending official verification.

## What changed

Bihar's registered-case count rose from 1,818 to 5,037. Its 2024 count was above the 2018-2023 median, minimum and maximum. Bihar accounted for about 91.6% of the national net increase. Without Bihar, the national change was about 1.0%. Bihar's 2024 change is marked worth investigating by the project-wide robust screen.

## How unusual it is

For Bihar, 2024 is a large positive outlier relative to Bihar's other six years in the robust screen. This is a descriptive screen with a median and median absolute deviation; it is not a significance test. With seven annual values, it cannot establish rarity in a formal statistical sense.

## Possible explanations

| Explanation | Evidence for | Evidence against | Source | Data needed to test | Status |
|---|---|---|---|---|---|
| Data entry or publication error | The 2024 value is concentrated in one state and needs independent transcription checking | The project processed and raw files agree; state totals match the project national totals | Project data and NCRB table still pending | NCRB table image/PDF, Bihar state annexure, correction circular | Cannot be tested with current data |
| Late reporting or backlog counted in 2024 | State reporting can differ in completeness across years | No Bihar late-reporting or backlog evidence was found in accessible data | [NCRB report year-wise page](https://ncrb.gov.in/crime-in-india-year-wise.html) | NCRB footnotes, police station submission dates, revision notices | Cannot be tested with current data |
| Police registration or recording change | A registration increase is one way to raise the count | No evidence identifies a Bihar-specific procedural change; counts do not show recording behaviour | [NCRB methodological context](https://ncrb.gov.in/crime-in-india-year-wise.html) | Police-order records, station-level submissions, complaint-to-case conversion data | Cannot be tested with current data |
| July 2024 IPC-to-BNS change | Nationwide legal and offence classification changed in 2024 | It applied nationwide and does not explain a Bihar-only concentration by itself | [Bharatiya Nyaya Sanhita, 2023](https://www.indiacode.nic.in/handle/123456789/20062) | Bihar offence-category counts before/after, classification crosswalk | Not supported as the sole Bihar-only explanation |
| Real increase in offences | The registered count is materially higher | Registered cases may be affected by reporting, recording or revisions; no independent offence measure is available | No direct evidence | Victim surveys, police-initiated cases, offence-level records | Cannot be tested with current data |

## What we cannot conclude

The data cannot say whether offences, reporting or registration practices changed. It cannot distinguish a backlog from a real increase, identify which offence types drove the jump, or attribute the change to a policy. "Registered cases" is the limit of the evidence.

## Next checks

1. Open and inspect the official 2024 Crime in India Table 5A.1 and any Bihar footnotes.
2. Compare 2023 and 2024 Bihar by offence category and IPC/BNS crosswalk.
3. Check Bihar state police revisions, late submissions and NCRB correction notices.
4. Compare police-station and district submissions for completeness.
5. Add an independent source for offences or victimisation before making causal claims.

## Sources

- National Crime Records Bureau, [Crime in India year-wise](https://ncrb.gov.in/crime-in-india-year-wise.html) (official 2024 publication needs hand verification).
- India Code, [Bharatiya Nyaya Sanhita, 2023](https://www.indiacode.nic.in/handle/123456789/20062).
- Project [processed 2018-2024 data](../data/processed/juvenile_cases_2018_2024.csv).
