# Firewall Policy & Control Design

[Case study](README.md) · [Validation](validation.md)

## Security objectives

Restrict inter-zone communication, minimize externally exposed services, isolate guest traffic, and limit application access to necessary destinations. The table summarizes recorded configurations, not a live export of every rule.

| Boundary | Recorded policy | Security purpose |
| --- | --- | --- |
| Administration / LAN | Explicit management and corporate DNS permissions | Restrict management access |
| Users / servers | Permit required DNS and HTTPS; deny other unauthorized flows | Limit lateral movement |
| Guest / corporate | Block corporate access; permit required DNS/web flows | Separate untrusted endpoints |
| WAN / DMZ | HTTPS publication via NAT; restrict administrative and database traffic | Reduce public exposure |
| DMZ / corporate | Block unauthorized initiated connections | Contain exposed services |
| WAN / VPN | Permit WireGuard peer traffic | Enable encrypted site-to-site connectivity |
| VPN / cloud | Permit designated SFTP flow; restrict other unauthorized access | Protect backup transport |
| Public / private cloud | Permit application-to-database TCP/5432; deny other unauthorized traffic | Isolate data services |
| Private cloud / corporate | Restrict initiated connections toward local networks | Reduce cross-zone exposure |

## Configuration decisions

The lab applied interface-specific exceptions before broader restrictions. Broad default LAN IPv4/IPv6 rules were subsequently disabled, retaining a temporary management rule to avoid administrative lockout. Some screenshots predate the final changes, so this summary is not a claim that the full final rule set was independently audited.

## Verification strategy

For each permitted or denied flow, compare observed client behavior with firewall logs and rule attribution. A failed connection alone does not establish that a firewall rule caused the failure. Keep management access and recovery procedures available during policy changes.

[Back to case study](README.md)
