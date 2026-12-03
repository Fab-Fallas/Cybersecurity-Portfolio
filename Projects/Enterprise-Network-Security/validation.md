# Security Control Validation Register

[Case study](README.md) · [Suricata investigation](suricata.md)

## Documented observations — November 25, 2026

The implementation record and subsequent IDS/IPS report were reviewed for this register. Status refers only to the documented observation, not comprehensive security assurance.

| ID | Objective | Observed result | Status | Source reference |
| --- | --- | --- | --- | --- |
| VPN-01 | Establish encrypted peer connectivity | Recent handshake and exchanged bytes in WireGuard status | PASS — peer status | Implementation record, Fig. 3 |
| NAT-01 | Retrieve DMZ web page via simulated WAN | External host downloaded HTTPS response | PASS | Implementation record, Fig. 6 |
| NAT-02 | Retrieve remote web page via simulated WAN | External host downloaded HTTPS response | PASS | Implementation record, Fig. 7 |
| APP-01 | Verify remote application and database connectivity | HTTPS and authenticated PostgreSQL connection documented | PASS | Implementation record, Fig. 4 |
| APP-02 | Verify internal HTTPS | Internal service response documented | PASS | Implementation record, Fig. 5 |
| IDS-01 | Detect controlled WAN traffic | Alert action allowed | PASS — detection | Suricata report, Fig. 1 |
| IPS-01 | Observe prevention action in IPS mode | Two blocked alerts for TCP/443 | PASS — alert log only | Suricata report, Fig. 3 |
| IPS-02 | Confirm client-side HTTPS interruption and recovery | Client-side failure/recovery capture not retained | NOT DOCUMENTED | Suricata report, conclusion |

## Additional validation gaps

| Objective | Current record |
| --- | --- |
| Guest-to-corporate isolation | Final evidence and firewall attribution not available in reviewed documents |
| User-to-unauthorized-service denial | Final negative-test evidence not available |
| Public-to-private cloud denial outside permitted database flow | Final negative-test evidence not available |
| WAN administrative and database access denial | Final negative-test evidence not available |
| Final firewall rules and topology | Final screenshots not available |

## Source provenance

- Academic network security project, firewall configuration proposal (original group document).
- Implementation and evidence working record, November 25, 2026, pages 1–7.
- Suricata IDS/IPS implementation and test record, November 25, 2026, pages 1–3. This later record supersedes the earlier working document's IPS-pending statement for the limited WAN alert-log test.

Source documents are retained privately. See [evidence policy](evidence/README.md). No screenshots have been recreated or fabricated.

[Back to case study](README.md)
