# Validation & Evidence Register

The following checks are based on review of the original V3.1 source and academic annexes, plus an independent recalculation of its ten seed records. No new browser-based end-to-end test was executed in this revision.

| ID | Check | Result | Evidence type |
| --- | --- | --- | --- |
| RISK-01 | Seed dataset | 10 fictional records | Source inspection |
| RISK-02 | Frequency/impact mapping | Five levels match annex B | Source inspection |
| RISK-03 | Classification | Matrix lookup used instead of score thresholds | Source inspection |
| RISK-04 | Inherent distribution | 1 critical, 8 high, 1 medium | Independent recalculation |
| RISK-05 | Projected residual distribution | 0 critical, 2 high, 8 medium | Independent recalculation |
| RISK-06 | Estimated annual exposure | CRC 188,500,000 inherent; CRC 45,500,000 projected | Independent recalculation |
| RISK-07 | Dashboard and matrix | Documented in annex C | Original screenshot references |
| RISK-08 | Register and treatments | Documented in annex C | Original screenshot references |
| RISK-09 | Persistence and import/export | Implemented in source | Runtime retest pending |
| RISK-10 | Security safeguards | Input and export safeguards observed | Security testing pending |

## Suggested browser acceptance tests

- Open the original prototype with a clean browser storage state and confirm the 10-record distribution.
- Add a fictional risk, edit its frequency and impact, and verify matrix and dashboard updates.
- Refresh the browser and verify saved data persists.
- Export and import a JSON backup; verify duplicate IDs are rejected.
- Export CSV and inspect formula-like text fields safely.
- Compare inherent and projected residual views and confirm that proposed treatments are not represented as proven effective.

These are suggested tests, not completed test results.

[Back to case study](README.md)
