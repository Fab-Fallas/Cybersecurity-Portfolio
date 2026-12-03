# Enterprise Network Security Infrastructure

**Microchips Guatemala S.A. — simulated semiconductor enterprise**

Academic group project | Network Security | November 2026

[Architecture](architecture.md) · [Firewall policy](firewall-policy.md) · [Validation register](validation.md) · [Suricata case study](suricata.md)

## Executive summary

The scenario involved a fictional semiconductor manufacturer with insufficient network isolation, exposed services and risks to intellectual property. Our team designed and implemented a segmented enterprise network in GNS3, using two OPNsense firewalls to control corporate, external and simulated hybrid-cloud traffic.

My assigned responsibility was detailed firewall configuration and security-control validation. The project provides practical experience in network segmentation, least-privilege access, encrypted site-to-site connectivity, service publication and intrusion prevention.

| Architecture | Implementation |
| --- | --- |
| 2 OPNsense firewalls | Corporate and remote security boundaries |
| 4 corporate VLANs + DMZ | Segregated administration, users, servers, guests and public services |
| 2 simulated cloud zones | Public application and private data/backup services |
| WireGuard tunnel | Encrypted site-to-site connectivity |
| Suricata | WAN IDS and IPS testing |

## Architecture at a glance

```mermaid
flowchart TD
    EXT["External test host"] --- WAN["Simulated WAN"]
    WAN --- FW1["FW-01 / OPNsense"]
    WAN --- FW2["FW-02 / OPNsense"]
    FW1 <-.->|WireGuard tunnel| FW2
    FW1 --- ADMIN["VLAN 10 / Administration"]
    FW1 --- USERS["VLAN 20 / Users"]
    FW1 --- SRV["VLAN 30 / Internal services"]
    FW1 --- GUEST["VLAN 40 / Guests"]
    FW1 --- DMZ["DMZ / Public HTTPS"]
    FW2 --- PUB["Public cloud / HTTPS application"]
    FW2 --- PRIV["Private cloud / Database and backup"]
    PUB -.->|Restricted application flow| PRIV
```

Logical topology reconstructed from the implementation documentation; not a physical or final GNS3 screenshot.

## My contribution

- Designed detailed firewall policies for corporate LAN, WAN and simulated hybrid-cloud zones.
- Configured interface-level access controls and documented the removal of broad default permissions.
- Worked on WireGuard connectivity and security validation within the team lab.
- Configured and tested Suricata on FW-01; analyzed allowed and blocked alert records.
- Documented configuration decisions, observed outcomes and remaining validation gaps.

The wider architecture and service deployment were group deliverables; this page does not claim sole authorship.

## Results

| Control | Documented outcome |
| --- | --- |
| WireGuard | Recent handshake and exchanged traffic observed |
| Public HTTPS via FW-01 | External test host retrieved DMZ page |
| Public HTTPS via FW-02 | External test host retrieved cloud application page |
| Application-to-database connectivity | Authenticated PostgreSQL connection observed |
| Internal HTTPS | Service response documented |
| Suricata IDS | Allowed event recorded |
| Suricata IPS | Two blocked events recorded on WAN; end-to-end service interruption not documented |

See the [validation register](validation.md) for scope, limitations and evidence provenance.

## Engineering decisions

- Separate trust zones according to business function instead of relying on a flat network.
- Publish only required public services through NAT.
- Allow specific application-to-database traffic rather than broad public-to-private connectivity.
- Use an encrypted tunnel for controlled inter-site communication.
- Validate IDS and IPS separately; distinguish a firewall alert from proof of end-to-end service impact.

## Limitations and lessons learned

This is an isolated academic simulation, not a production deployment or a real public-cloud environment. Some rule screenshots reflect intermediate configurations. Multi-interface IDS inspection initially caused a stability issue; the firewall was recovered and testing resumed on WAN. The final negative-test matrix and complete service recovery evidence are not available for review. These gaps remain explicit rather than being represented as successful tests.

## Project documentation

- [Logical architecture and addressing](architecture.md)
- [Firewall control design and policy implementation](firewall-policy.md)
- [Validation and evidence register](validation.md)
- [Suricata detection and prevention investigation](suricata.md)
- [Evidence publication policy](evidence/README.md)

[Back to portfolio](../../README.md)
