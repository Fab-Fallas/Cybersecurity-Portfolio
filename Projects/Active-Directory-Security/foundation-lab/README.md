# Active Directory Administration — SOCLAB

**Individual academic lab | Operating Systems | Windows Server 2022 Standard**

[Architecture](architecture.md) · [Validation](validation.md) · [Evidence index](evidence/README.md)

## Executive summary

Implemented a virtualized Windows Server 2022 domain controller to demonstrate centralized identity administration, DNS integration, role-based security group organization and Group Policy configuration. The lab was designed to support future integration with an existing SOC environment; that integration was not demonstrated by this report.

| Component | Documented configuration |
| --- | --- |
| Server | AD-DC |
| Root domain | soclab.local |
| NetBIOS | SOCLAB |
| Forest and domain functional levels | Windows Server 2016 |
| Identity infrastructure | AD DS, DNS, Global Catalog |
| User accounts | 5 |
| Custom security groups | 3 global security groups |
| Group Policy | Restriction of Control Panel and Windows Settings |

## Implementation

### 1. Server baseline

Installed Windows Server 2022 Standard in a virtual machine, renamed the host AD-DC, configured the time zone and assigned static addressing. The server was restarted and settings were checked before promotion.

### 2. Domain controller deployment

Installed AD DS and administrative tools using Server Manager. Created a new forest and root domain, enabled DNS and Global Catalog, configured a DSRM credential, and completed promotion. No password or recovery credential is included in this repository.

### 3. Identity and access administration

Created five lab user accounts and three global security groups: Administradores, Ventas and Soporte. Assigned members according to their simulated organizational functions. This demonstrates group-based identity organization; the report does not establish resource ACL enforcement or actual administrative privilege assignments.

### 4. Group Policy

Configured a GPO named Restricción Panel de Control with the user policy Prohibit access to Control Panel and PC settings set to Enabled. This is a configuration-level result: the report does not show client-side policy enforcement, effective scope or an exception test.

### 5. Infrastructure validation

Used Active Directory Users and Computers, DNS Manager, Services, PowerShell and dcdiag to inspect the domain and supporting services. The documented PowerShell screenshots show Get-ADDomain and Get-ADForest. The dcdiag screenshot shows successful displayed partition and enterprise checks.

## Security considerations

Static addressing and DNS support reliable domain service discovery. Correct time configuration supports meaningful audit timestamps; time synchronization itself is not independently tested. Group-based administration reduces the need for per-user permission management. A configured GPO is not equivalent to a verified effective client policy.

## Lessons learned

Domain controller health and identity configuration should be validated separately from endpoint policy enforcement. Future work should include a domain-joined client, effective policy reporting, resource authorization checks, backup and recovery tests, and a review of privileged access.

[Back to Active Directory portfolio](../README.md)
