# Clinic Ransomware — Incident Response and Continuity

**Academic tabletop scenario | Incident response plan | ATT&CK / D3FEND coverage**

## Scenario

The case describes inaccessible appointment files, mass file renaming and a ransom note reported at 08:10. A previously tested backup from 06:00 was available. The case states that isolation stopped changes and restoration succeeded, with an additional 90 minutes required to reconcile manual appointment records. These are provided scenario outcomes, not a real clinic incident handled by the student.

## Response plan

| Phase | Planned responsibility and exit criteria |
| --- | --- |
| Preparation | IT coordination confirms backup availability, contacts and manual appointment process |
| Detection and analysis | Security monitoring validates affected systems and retains records |
| Containment | IT operations isolates the affected resource; reception uses manual records |
| Eradication | IT removes the cause and checks accounts and systems before reconnecting |
| Recovery | IT restores verified backup; reception reconciles records |
| Post-incident review | Coordination documents results and improvement actions within 48 hours |

The plan includes activation authority, alternate communication channels, escalation targets, evidence ownership and joint authorization to return to service. Dates, time zone and named custodians remain to be confirmed in the academic template.

## Coverage assessment

| Observation | ATT&CK interpretation | Proposed D3FEND control | Coverage |
| --- | --- | --- | --- |
| Mass file renaming | T1486 — Data Encrypted for Impact; medium confidence | D3-FIM — File Integrity Monitoring | Partial; threshold/alert not evidenced |
| Inaccessible files | T1486; high confidence within scenario | D3-RF — Restore File | Partial; successful restoration reported in scenario, test artifacts missing |
| Ransom note | T1491.001 — Internal Defacement, possible mapping only | D3-FCA — File Creation Analysis | Specific alert not confirmed |

A ransom note alone does not establish defacement. The original worksheet treats that mapping as tentative.

## Proposed validation

Use synthetic file renames and test note creation to verify monitoring, and restore a fictional sample to validate recovery. These are proposed tests, not executed results.

Source: completed academic IRP and MITRE matrix templates, dated November 19, 2026 (two pages each).

[Back to complementary projects](README.md)
