# Technical Architecture

## Data flow

```mermaid
flowchart TD
    A["Fictional seed dataset / JSON import"] --> B["Normalize and validate risk records"]
    U["Risk record editor"] --> B
    B --> R["In-memory risk register"]
    R <--> L["Browser localStorage"]
    R --> E["Evaluation: frequency and loss"]
    E --> M["5 x 5 matrix lookup"]
    M --> D["Dashboard and risk distribution"]
    M --> V["Inherent / residual matrix"]
    R --> T["Treatment tracking"]
    R --> X["JSON / CSV export"]
```

## Implementation

The original V3.1 prototype is a self-contained HTML file containing styling, sample data and JavaScript. It exposes a small inspection API (window.InnovaTechRiskControl) for evaluation and snapshot checks. The risk register is persisted locally using browser localStorage; there is no shared database or authentication service.

## Input and export safeguards observed in source

| Safeguard | Source-level behavior |
| --- | --- |
| HTML escaping | Escapes &, angle brackets and quotes in display strings |
| Numeric normalization | Non-finite and negative values use fallback values |
| JSON import | 4 MB limit, maximum 1,000 records, duplicate ID rejection |
| Replacement confirmation | User confirmation before replacing current records during import |
| CSV export | Quotes fields and prefixes values beginning with formula-like characters |

These mechanisms are not proof of comprehensive XSS prevention or spreadsheet safety. No new penetration test or dependency audit was conducted.

## Production considerations

A production implementation would need authenticated access, authorization, encrypted transport, server-side validation, a controlled database, audit logging, backup and retention procedures, security testing and governance approval. Do not use the current prototype to store confidential operational risk data. Browser storage is not a security boundary.

[Back to case study](README.md)
