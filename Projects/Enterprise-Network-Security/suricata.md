# Suricata — From Detection to Prevention

[Case study](README.md) · [Validation register](validation.md)

**FW-01 | OPNsense 26.1.6 | Isolated WAN test | November 25, 2026**

## Objective

Demonstrate the distinction between passive intrusion detection and inline prevention by observing action changes in Suricata alerts for controlled lab traffic.

## Investigation

1. Initially enabled PCAP live mode (IDS) on WAN. The test produced an allowed alert.
2. Broader multi-interface inspection caused a temporary firewall availability problem. The firewall was recovered; testing was narrowed to WAN.
3. Later configured Netmap IPS mode and prepared a custom drop rule scoped to the external test host and FW-01.
4. Reviewed the alert interface and observed two blocked TCP/443 events, alongside the earlier allowed event.

## Observed evidence

The original IPS alert screenshot (Suricata test report, page 3) displays three WAN events. The following is a normalized summary, not a raw log export.

| Stage | Interface | Destination service | Action | Count |
| --- | --- | --- | --- | --- |
| Detection | WAN | TCP/443 | allowed | 1 |
| Prevention | WAN | TCP/443 | blocked | 2 |

## Interpretation

The alert records establish that Suricata reported blocking the controlled traffic in IPS mode. The earlier rule-edit form alone would not establish that the rule was saved or applied. The operational alert evidence is therefore more useful than a configuration screenshot.

The client-side HTTPS interruption and recovery sequence was not captured. No claim is made about complete service interruption, broad attack coverage or production readiness.

## Lessons learned

- Start inspection with a limited interface scope, particularly in virtualized environments.
- Treat configuration, alert generation and end-to-end service validation as separate evidence types.
- Preserve management access and a recovery plan before enabling inline prevention.
- Correlate firewall events with client behavior for stronger validation.

[Back to case study](README.md)
