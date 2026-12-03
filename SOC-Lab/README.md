# Security Operations & Threat Detection

**Independent SOC home lab | Endpoint monitoring · Network detection · Incident triage · Automated response**

Built an isolated VMware environment to develop practical SOC workflows: collect telemetry, investigate authentication events, correlate alerts, distinguish suspicious activity from benign behavior, tune detections and validate containment.

## Architecture

```mermaid
flowchart LR
    K["Kali / controlled test host"] --> U["Ubuntu / SSH + Suricata"]
    K --> W["Windows / Security Event Log"]
    U -->|Wazuh agent| M["Wazuh manager / SIEM"]
    W -->|Wazuh agent| M
    M --> D["Analyst dashboard"]
    M -.->|Active Response| U
```

Logical telemetry and response paths; all test traffic targets authorized virtual machines on the host-only lab network.

## Featured investigations

| Case study | Outcome |
| --- | --- |
| [Automated Threat Detection & Response](01-Featured-Lab-Automated-Detection-Response/CASE-STUDY.md) | Custom SSH correlation rule, level 10 alert and automated firewall containment documented |
| [Network Threat Detection & Investigation](00-Featured-Lab-Threat-Detection-Network-Analysis/CASE-STUDY.md) | Suricata detection and Wazuh ingestion documented; advanced packet investigation remains incomplete |

## Investigation labs

| Investigation | Analytical focus |
| --- | --- |
| [01 — Windows Failed Logon](Fundamental-Detection-Labs/Lab-01-Windows-Failed-Logon/README.md) | Event 4625; local interactive logon |
| [02 — SSH Brute Force](Fundamental-Detection-Labs/Lab-02-SSH-Brute-Force/README.md) | Linux authentication logs and Wazuh rule 5760 |
| [03 — Windows SMB Brute Force](Fundamental-Detection-Labs/Lab-03-Windows-Brute-Force/README.md) | Remote network authentication and NTLM |
| [04 — Suspected Account Compromise](Fundamental-Detection-Labs/Lab-04-Compromised-Account-Investigation/README.md) | Service logon context; compromise not substantiated |
| [05 — Network Scan Investigation](Fundamental-Detection-Labs/Lab-05-Network-Scan-Detection-%28Nmap%29/README.md) | Indirect host telemetry; visibility limitations |

## Guided SOC training

[LetsDefend — SOC Analyst learning path](LetsDefend/README.md) complements the independent lab with structured SOC practice. Training credentials and independently built case studies are documented separately.

## Analyst resources

- [Investigation workflow and triage methodology](analyst-workflow.md)
- [Detection and ATT&CK coverage matrix](detection-coverage.md)
- [Evidence inventory and documentation quality](evidence-index.md)
- [Environment setup](Environment-Setup/README.md)
- [Malware analysis workspace](Malware-Analysis/README.md) — separate material; completion is not asserted here.

## Scope and evidence

Findings are based on existing lab records and repository evidence references, not a new execution of the labs. The project distinguishes detection from compromise, containment from eradication, and observed results from future work.

[Back to portfolio](../README.md)
