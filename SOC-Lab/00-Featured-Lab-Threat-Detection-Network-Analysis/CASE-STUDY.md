# Network Threat Detection & Investigation

**Suricata IDS | Wazuh | Network telemetry | Detection pipeline**

## Executive summary

The lab integrated Suricata with Wazuh to improve visibility beyond endpoint authentication logs. The recorded investigation describes network reconnaissance detection and forwarding of Suricata events into the centralized SIEM.

## Data flow

```mermaid
flowchart LR
    T["Controlled network activity"] --> S["Suricata sensor"]
    S --> E["eve.json"]
    E --> A["Wazuh agent"]
    A --> M["Wazuh manager"]
    M --> V["Analyst review"]
```

## Findings and scope

| Area | Documented result |
| --- | --- |
| Sensor detection | Suricata events generated during the controlled scan |
| Log ingestion | Suricata eve.json forwarding to Wazuh reported |
| Rule maturity | Decoder-level severity 3 recorded; tuning remains necessary |
| Troubleshooting | Agent event queue saturation identified |
| Packet analysis | Advanced Wireshark scenario listed as in progress |

![Existing Suricata fast log evidence](images/Suricata-Fast-Log.png)

The available image is identified as Suricata fast-log evidence in the original case. The original narrative reports SIEM integration, but a dedicated SIEM screenshot or raw event export is not present in this project folder.

## Analyst interpretation

Scan-like network behavior should be correlated with the source, destination, sensor signature and asset context. A scan alone does not establish exploitation. In a controlled internal discovery scenario, T1046 (Network Service Discovery) is a useful behavioral mapping; T1595 is more appropriate where the activity represents external reconnaissance.

## Next improvements

Collect correlated sensor and SIEM events, preserve packet-analysis artifacts, measure queue drops, and document rule tuning with before/after observations.

[Original investigation](README.md) · [SOC overview](../README.md)
