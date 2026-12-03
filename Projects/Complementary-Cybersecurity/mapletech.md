# MapleTech — Threat-Informed Defense for Hybrid IoT Infrastructure

**Academic scenario analysis | CIB-12 Network Security | ATT&CK and D3FEND**

## Scope

MapleTech is a fictional industrial IoT technology company with hybrid infrastructure. The scenario describes anomalous activity on servers associated with client IoT devices and suspected administrative credential exposure through spear phishing. Other attack stages are hypotheses, not confirmed events.

## Threat and defense mapping

| ATT&CK technique | Interpretation | Proposed defense in the academic report |
| --- | --- | --- |
| T1593 — Search Open Websites/Domains | Possible public-information reconnaissance | D3-DPR — Decoy Public Release; monitored decoy contact |
| T1566 — Phishing | Suspected initial access | D3-EF — Email Filtering |
| T1059 — Command and Scripting Interpreter | Hypothetical execution on servers | D3-SEA — Script Execution Analysis |
| T1098 — Account Manipulation | Hypothetical role or permission modification | D3-UAP — User Account Permissions |
| T1041 — Exfiltration Over C2 Channel | Hypothetical outbound data transfer | D3-NTA — Network Traffic Analysis |

Mappings reproduce the analytical intent of the original report. They are proposed relationships, not deployed controls or proven attack chronology.

## Incident response design

| Phase | Proposed activity |
| --- | --- |
| Detection | Correlate IoT server, identity, mail and outbound network telemetry; preserve evidence |
| Containment | Revoke suspicious sessions and restrict affected systems in coordination with operational owners |
| Eradication | Review accounts, permissions and processes; correct weaknesses or rebuild from a trusted image |
| Recovery | Restore verified backups and reconnect services gradually after operational validation |

The recovery plan prioritizes essential IoT services and requires business owners to agree recovery objectives. The scenario does not establish RTO or RPO values.

## Outcome and limitations

The deliverable demonstrates structured threat hypotheses, defensive control selection and response planning. No live IoT infrastructure, logs or controls were tested. The source is the five-page MapleTech academic report, November 2026; framework catalogs are available at [MITRE ATT&CK](https://attack.mitre.org/) and [MITRE D3FEND](https://d3fend.mitre.org/).

[Back to complementary projects](README.md)
