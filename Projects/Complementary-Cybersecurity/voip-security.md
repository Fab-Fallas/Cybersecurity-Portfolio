# VoIP Infrastructure & Security — Issabel and Asterisk

**Academic implementation summary | Systems and network administration**

## Reported implementation

The historical lab record describes a virtual Issabel 5 PBX with Asterisk 20, two PJSIP extensions and softphone clients Zoiper and MicroSIP. An internal call was reported successful. An external PJSIP trunk using Callcentric was configured, but external calling was not verified.

```mermaid
flowchart LR
    A["Zoiper / extension"] <-->|PJSIP| P["Issabel / Asterisk PBX"]
    P <-->|PJSIP| B["MicroSIP / extension"]
    P -.->|Configured; external call unverified| T["SIP provider"]
```

## Status

| Item | Historical record |
| --- | --- |
| Virtual PBX installation | Reported complete |
| Two extensions | Reported configured |
| Internal call | Reported successful |
| SIP trunk | Reported configured |
| External calling | Not verified |
| Security hardening | Recommendations; implementation evidence pending |

## Defensive recommendations

Restrict administrative and SIP access to approved networks, use unique strong credentials, update the PBX, review authentication logs, apply rate limits and use encrypted signaling/media where supported and appropriate. Assess NAT, latency, jitter and packet loss separately from authentication and trunk configuration.

These are recommended controls, not verified deployed measures. The original report or screenshots were not retrieved during this revision; results remain a historical summary pending evidence.

[Back to complementary projects](README.md)
