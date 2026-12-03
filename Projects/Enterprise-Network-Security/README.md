# Enterprise Network Security Infrastructure

**Academic group project | Simulated semiconductor manufacturing enterprise | Case study in preparation**

## Overview

Designed and implemented security controls for a simulated enterprise network in GNS3. My assigned focus was detailed firewall configuration and security-control validation.

## Architecture

- Two OPNsense firewalls connecting enterprise LAN and simulated public/private cloud networks.
- VLAN-based segmentation and a dedicated DMZ.
- Site-to-site WireGuard connectivity.
- Suricata intrusion detection and prevention.
- Virtualized servers and endpoints in an isolated lab.

## Technical contribution

Configured firewall interfaces, segmentation and access-control rules; participated in routing and connectivity validation; configured Suricata and generated test alerts in the lab.

## Reported validation

| Control | Observed result | Evidence status |
| --- | --- | --- |
| WireGuard tunnel | Connectivity established between firewalls | Capture to be added |
| Guest network isolation | Guest-to-DMZ DNS server ICMP requests received no reply | Firewall-log attribution to be documented |
| Suricata | Alerts generated; IPS enabled | Alert and blocking evidence to be reviewed |

The project uses simulated cloud networks, not a deployed public-cloud service. Enabling IPS alone does not establish that every attempted attack was blocked.

## Documentation next steps

Add the approved topology, sanitized rule screenshots, firewall logs, VPN validation, Suricata evidence and explicit attribution of individual and team work.

[Back to portfolio](../../README.md)
