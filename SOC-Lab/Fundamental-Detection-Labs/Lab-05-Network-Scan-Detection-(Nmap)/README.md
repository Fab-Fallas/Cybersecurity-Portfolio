# Network Service Discovery Investigation

**Disposition:** Indirect host indicators observed; dedicated scan alert and packet-level confirmation not established in this lab.

## Objective

Simulate a network scan from an attacker machine (Kali Linux) against a monitored Linux endpoint and analyze how scan activity is reflected in host-based logs using Wazuh SIEM.

## Enviroment

| Component | Role | IP Addres  |
| --- | --- | --- |
| Wazuh Siem | Log Analysis | 192.168.56.10 |
| Ubuntu Agent | Target | 192.168.56.20 |
| Kali Linux | Attacker | 192.168.56.30 |

## Pre-Conditions

Ubuntu agent active and reporting to Wazuh
Network connectivity verified between all machines
SSH service running on Ubuntu target

## Attack Simulation

A network scan was performed using Nmap from the attacker machine:

```bash
nmap -sS -p- 192.168.56.20
```

> Evidence gap: original attachment is not available in this repository.

## Detection

Although no standalone port-scan alert was observed in this configuration, multiple anomalous SSH-related events were detected during the scan.

> Evidence gap: original attachment is not available in this repository.

## Host Log Evidence

System logs from the Ubuntu agent revealed multiple suspicious connection attempts originating from the attacker machine:

> Evidence gap: original attachment is not available in this repository.

## Observed Indicators

- Multiple connection attempts from a single IP (192.168.56.30)
- Protocol negotiation errors
- Invalid user login attempts
- Rapid connection closures (pre-authentication)

## Analysis

The activity observed corresponds to a network reconnaissance scan.

While no dedicated port-scan alert was observed in this configuration, it provides strong indicators through:

- SSH anomalies
- Repeated failed authentication attempts
- Abnormal connection patterns

These artifacts allow analysts to infer scanning behavior at the host level.

## MITRE ATT&CK Mapping

- **T1046 — Network Service Discovery**

## Recommendations

- Implement network-based IDS (e.g., Suricata) for full visibility
- Restrict SSH access using firewall rules
- Enable rate limiting and intrusion prevention (Fail2Ban)
- Monitor repeated connection anomalies

## Conclusion

The lab demonstrates how host-based monitoring solutions like Wazuh can detect indirect indicators of network scanning activity, even without dedicated network traffic analysis.


[Back to SOC overview](../../README.md)
