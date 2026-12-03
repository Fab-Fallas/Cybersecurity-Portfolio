# Detection Coverage & ATT&CK Mapping

Mappings describe behavior in controlled simulations, not proof that a technique occurred in production or that an account was compromised.

| Scenario | Telemetry / rule | ATT&CK interpretation | Evidence maturity |
| --- | --- | --- | --- |
| Local Windows failed logon | Event 4625 / Wazuh 60122 | T1110 when repeated guessing is supported; a single failure is insufficient | Existing image referenced |
| SSH password guessing | auth.log / Wazuh 5760 | T1110 — Brute Force | Existing images referenced |
| SMB password guessing | Event 4625 / Type 3 / NTLM | T1110 — Brute Force | Existing images referenced |
| Suspected account compromise | Events 4625, 4624; lockout rule 60115 | T1110 attempt; T1078 not established by service logons | Narrative only; images missing |
| Internal network scan | Host connection anomalies | T1046 — Network Service Discovery, given internal scenario | Indirect indicators; images missing |
| Suricata network investigation | IDS logs / eve.json ingestion | T1046 for internal discovery; T1595 for external reconnaissance if supported | Sensor image; SIEM narrative |
| Automated SSH containment | Rule 100001 / Active Response / firewall | T1110 detection and defensive response | Existing images referenced |

## Interpretation notes

Vendor-supplied ATT&CK labels are useful leads, not a substitute for analyst interpretation. The original Windows logon case notes a T1078 mapping, but failed logons alone do not demonstrate successful valid-account abuse. Detection coverage here is qualitative; no recall, precision or detection-latency benchmarks were measured.

[Back to SOC overview](README.md)
