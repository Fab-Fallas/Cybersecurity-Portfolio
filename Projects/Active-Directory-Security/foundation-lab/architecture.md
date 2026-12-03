# Logical Architecture — SOCLAB

```mermaid
flowchart TD
    A["Windows Server 2022 / AD-DC"] --> D["AD DS / soclab.local"]
    A --> N["AD-integrated DNS"]
    A --> G["Global Catalog"]
    D --> U["Five lab user accounts"]
    U --> ADM["Administradores / 1 member"]
    U --> SALES["Ventas / 2 members"]
    U --> SUP["Soporte / 2 members"]
    D --> P["Control Panel restriction / configured GPO"]
```

Logical view reconstructed from the academic report, not a screenshot of the virtual topology.

The report uses an isolated virtual environment and identifies a static server address. Some screenshots also show a separate interface address; this diagram intentionally avoids treating those addresses as a complete verified network map.

## Design rationale

| Design choice | Purpose |
| --- | --- |
| Single domain controller | Centralize directory administration in a small lab |
| AD-integrated DNS | Support domain service discovery |
| Global Catalog | Support directory queries and authentication functions |
| Global security groups | Organize accounts according to simulated responsibilities |
| User-side GPO | Configure a centralized restriction on settings access |

The custom groups are not represented as organizational units or as privileged built-in groups. A redundant domain controller, production-grade recovery, client-side GPO enforcement and SOC integration are outside the documented validation scope.

[Back to case study](README.md)
