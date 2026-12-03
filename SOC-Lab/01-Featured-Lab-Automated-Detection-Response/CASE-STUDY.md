# Automated Threat Detection & Response

**Wazuh SIEM | Linux authentication | Detection engineering | Automated containment**

## Executive summary

The lab progressed from collecting isolated SSH authentication failures to correlating repeated failures from one source and invoking endpoint firewall containment. The original investigation documents the alert, response execution, connection timeout and firewall DROP entry.

## Investigation lifecycle

| Stage | Documented observation | Evidence reference |
| --- | --- | --- |
| Baseline | SSH and Wazuh agent operational | [Agent status](images/2-sudo-systemctl-status-wazuh-agent.png) |
| Analysis | Repeated failed SSH authentication events | [Endpoint log analysis](images/7-Endpoint-Log-Analysis.png) |
| Detection engineering | Custom rule 100001 derived from rule 5760 | [Rule implementation](images/11-Custom-Rule-Implementation.png) |
| Validation | Custom rule triggered | [Detection result](images/13-Detection-Result.png) |
| Containment | Active Response execution recorded | [Execution](images/15-Evidence-of-Execution.png) |
| Impact check | Client connection timeout reported | [Connection result](images/16-Attack-Blocking-Result.png) |
| Independent control check | Firewall DROP entry reported | [Firewall verification](images/17-Firewall-Verification.png) |

## Detection design

| Parameter | Recorded configuration |
| --- | --- |
| Base rule | 5760 — SSH authentication failed |
| Custom rule | 100001 |
| Frequency / timeframe | 5 events / 60 seconds configured |
| Correlation | Same source IP |
| Severity | Level 10 |
| ATT&CK | T1110 — Brute Force |
| Response | Local endpoint firewall-drop |
| Configured timeout | 600 seconds |

The configuration expresses intended correlation and response behavior. Exact threshold semantics, false-positive rate, and actual unblock timing were not independently measured in this documentation review.

## Analysis and disposition

Repeated failures from a controlled test host support a simulated password-guessing investigation. The source was contained in the documented exercise; successful credential compromise was not demonstrated. The original report lists inconsistent test-host addresses (.130 in its environment table and .30 in its firewall result). Source attribution should be reconciled with raw logs before making a definitive claim about the exact address.

## Operational considerations

In production, automated response requires allowlists, change approval, rollback procedures, monitoring for shared source addresses, and validation of legitimate traffic and block expiry. These are recommendations, not controls claimed as deployed.

## Evidence highlights

![Custom rule alert](images/13-Detection-Result.png)

![Active response execution](images/15-Evidence-of-Execution.png)

![Firewall verification](images/17-Firewall-Verification.png)

These are existing repository images; the present revision reviewed the accompanying written records and file paths, not the raw event exports.

[Original detailed implementation](README.md) · [SOC overview](../README.md)
