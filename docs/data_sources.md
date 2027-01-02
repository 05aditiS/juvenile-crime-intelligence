# 2013-2017 data sources

## Main source

- **Official source:** Press Information Bureau, "Children in Conflict with Law", release 1595255, 6 December 2019.
- **URL:** https://www.pib.gov.in/PressReleasePage.aspx?PRID=1595255
- **NCRB citation:** The release says figures were provided by NCRB and cites *Crime in India*.
- **Table:** Annexure-I, "State/UT-wise Juveniles Apprehended under IPC and SLL Crimes (IPC+SLL) During 2013-2017".
- **Page:** Annexure-I is shown on the saved release pages 2-4 of 7.
- **Measure used:** `Cases Reported against Juveniles`, IPC+SLL, for 2013-2017.
- **Not used:** total juveniles apprehended and juveniles cases pending disposal at end of year.

The saved HTML/table contains all 2013-2017 columns. The separate saved PDF generated from the release did not expose the 2015-2017 columns in text, so it was not used as the extraction source.

## Cross-check sources

- The requested Parliament cross-check for 2014-2016:
  https://eparlib.nic.in/bitstream/123456789/806256/1/AU430.pdf
- The requested 2014 discrepancy source:
  https://eparlib.nic.in/bitstream/123456789/705989/1/56564.pdf

Neither Parliament host resolved from this environment. The files could not be opened. The PIB Annexure-I published national total of 38,455 for 2014 was retained. The 56564 reply reportedly gives 38,565 for 2014; this is recorded as an unresolved discrepancy and was not substituted.

## Definition and counting decisions

- The measure is registered cases against juveniles, not juveniles apprehended.
- IPC and SLL values are already combined in the source table. We used only the IPC+SLL cases-reported column.
- No cases, pending cases or apprehended-person totals were used.
- The 2018-2024 `cases` column is also IPC/BNS + SLL registered cases. This report does not establish whether later classification changes affect comparability.
- Any source footnotes visible in the release are not treated as zero or missing data.

## Boundaries

- In 2013, Telangana was not a separate state and was not created as a row or split with estimates.
- Andhra Pradesh in 2013 uses the undivided-state population. Its child population is 264.9 lakh, the sum of the existing Andhra Pradesh and Telangana 2022 population values of 151.1 and 113.8 lakh.
- Jammu and Kashmir includes Ladakh for 2013-2017.
- Dadra and Nagar Haveli and Daman and Diu are combined in every year. The combined population is 1.9 lakh in the existing dataset.
- Telangana, Jammu and Kashmir and Ladakh rows follow the 2014-2024 boundary rules already used by the project.

## Manual checks

| Year | Published national total | Our state/UT total | Representative state/UT values checked |
|---|---:|---:|---|
| 2013 | 35,861 | 35,861 | Bihar 2,104; Gujarat 2,132; Madhya Pradesh 6,703; Maharashtra 6,035; combined D&N Haveli+Daman & Diu 23 |
| 2014 | 38,455 (PIB); 38,565 in another reply | 38,455 | Bihar 4,371; Gujarat 4,380; Madhya Pradesh 6,512; Maharashtra 5,407; combined D&N Haveli+Daman & Diu 8 |
| 2015 | 33,433 | 33,433 | Bihar 1,658; Gujarat 1,577; Madhya Pradesh 6,583; Maharashtra 5,693; combined D&N Haveli+Daman & Diu 20 |
| 2016 | 35,849 | 35,849 | Bihar 2,335; Gujarat 1,681; Madhya Pradesh 7,369; Maharashtra 6,606; combined D&N Haveli+Daman & Diu 7 |
| 2017 | 33,606 | 33,606 | Bihar 1,142; Gujarat 2,013; Madhya Pradesh 6,491; Maharashtra 6,026; combined D&N Haveli+Daman & Diu 21 |

The 2014-2016 Parliament cross-check PDF and the 2014 discrepancy PDF were unavailable. These entries remain manual-check items.
