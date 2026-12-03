# Validation Register — SOCLAB

Results are based on the original individual report and its figures, not a new execution of the lab.

| ID | Objective | Observed evidence | Status |
| --- | --- | --- | --- |
| AD-01 | Install AD DS | Role installation success shown in Server Manager, Fig. 9 | PASS — installation |
| AD-02 | Create root domain | soclab.local visible in ADUC, Fig. 14 | PASS |
| AD-03 | Verify DNS integration | AD-integrated zones visible in DNS Manager, Fig. 15 | PASS — zone presence |
| AD-04 | Inspect critical services | Report records AD DS, DNS and Netlogon running; Figs. 16–17 show service status | PASS — reported service status |
| AD-05 | Query domain and forest | Get-ADDomain and Get-ADForest outputs, Figs. 18–19 | PASS |
| AD-06 | Diagnose domain controller | Displayed dcdiag partition and enterprise tests passed, Fig. 20 | PASS — displayed checks |
| IAM-01 | Create five users | Five selected accounts in ADUC, Fig. 21 | PASS — account creation |
| IAM-02 | Create groups and assign members | Three groups and membership records, Figs. 22–27 | PASS — configuration |
| GPO-01 | Configure restrictive policy | Prohibit access to Control Panel and PC settings enabled, Fig. 28 | PASS — configuration |
| GPO-02 | Confirm effective client restriction | No client-side enforcement evidence in source | NOT DOCUMENTED |

## Verification commands documented

```powershell
Get-ADDomain
Get-ADForest
dcdiag
```

These commands were used in the original lab. The screenshot of dcdiag shows a subset of the diagnostic output; it is not a full export and does not certify production readiness.

## Recommended follow-up checks (not yet evidenced)

- Validate effective Group Policy on a domain-joined client with gpresult.
- Confirm group membership and resource access with test accounts.
- Check DNS resolution, service records and time synchronization.
- Document domain controller backup and recovery.

[Back to case study](README.md)
