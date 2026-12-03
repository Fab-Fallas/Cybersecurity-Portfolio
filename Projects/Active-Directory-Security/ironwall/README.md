# IronWall Security CR — Enterprise Identity Infrastructure

**Academic final project | Windows Server 2022 | Enterprise identity administration**

This separate simulated enterprise project expanded the scope of domain administration to a larger user population, departmental organization, PowerShell automation and endpoint policy management.

## Reported environment

| Component | Project record |
| --- | --- |
| Domain | ironwall.local |
| Domain controller | IWS-DC01 |
| NetBIOS | IRONWALL |
| Platform | Windows Server 2022 |
| User population | 50 lab users |
| Provisioning | 3 manual accounts and 47 via PowerShell |
| Endpoint | Windows 11 Pro domain integration |

## Organizational design

```mermaid
flowchart TD
    D["ironwall.local"] --> U["OU_Usuarios"]
    U --> A["Administracion"]
    U --> F["Finanzas"]
    U --> H["RecursosHumanos"]
    U --> T["Tecnologia"]
    U --> V["Ventas"]
    D --> E["OU_Equipos"]
    D --> G["OU_Grupos"]
    D --> S["OU_Servidores"]
```

The diagram reflects the recorded departmental design. Final directory exports and screenshots have not been reviewed for this revision.

## Implementation scope

- Departmental organizational units and security groups.
- Manual and bulk PowerShell account provisioning.
- Password and lockout policies.
- Desktop wallpaper configuration and folder redirection.
- Command prompt restriction.
- Windows 11 Pro domain integration.

## Evidence status and next steps

These details are based on the prior project history and reported implementation. The original final report and provisioning script were not located in the material reviewed for this revision. The 50-user total, exact final OU distribution, GPO scope, effective client policies and domain join require source evidence before being marked as independently validated.

The SOCLAB practice report documents a different domain and five users; its screenshots are not evidence for IronWall.

Future documentation should include a sanitized directory inventory, original provisioning script with no embedded passwords, GPO reports, Windows 11 domain membership and effective-policy results.

[Back to Active Directory portfolio](../README.md)
