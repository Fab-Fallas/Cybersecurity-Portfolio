# Logical Architecture & Addressing

[Case study](README.md) · [Firewall policy](firewall-policy.md)

## Network zones

| Zone | Network | Purpose |
| --- | --- | --- |
| VLAN 10 | 10.10.10.0/24 | Administration |
| VLAN 20 | 10.10.20.0/24 | Users |
| VLAN 30 | 10.10.30.0/24 | Internal services |
| VLAN 40 | 10.10.40.0/24 | Guests |
| DMZ | 10.10.50.0/24 | Public HTTPS |
| Simulated WAN | 10.255.0.0/24 | External connectivity |
| Public cloud | 10.20.10.0/24 | Remote application |
| Private cloud | 10.20.20.0/24 | Database and backup |
| WireGuard | 10.99.0.0/30 | Encrypted site-to-site tunnel |

The addressing follows the November 25 implementation record and original academic design; all addresses are private lab addresses. The final physical topology capture is not available in the reviewed records.

## Security boundaries

FW-01 separates corporate VLANs, DMZ and WAN. FW-02 separates simulated public and private cloud zones. Both connect to the simulated WAN, while WireGuard provides a distinct encrypted logical path.

## Services

| Service | Zone | Implementation |
| --- | --- | --- |
| DNS | Internal services | Dnsmasq |
| Public web | DMZ | Nginx TLS |
| Internal web | Internal services | Nginx TLS |
| Remote application | Public cloud | Nginx TLS, PostgreSQL client |
| Database | Private cloud | PostgreSQL |
| File transfer and backup | Internal services / private cloud | SFTP |

## VPN design

FW-01 and FW-02 use a WireGuard tunnel with documented peer handshake and traffic counters. The implementation record identifies routes between the internal services and private-cloud subnets. The tunnel is not evidence that every firewall policy or application flow has been tested.

[Back to case study](README.md)
