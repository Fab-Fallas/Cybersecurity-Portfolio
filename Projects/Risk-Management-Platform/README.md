# InnovaTech Risk Control — Cybersecurity Risk Management Platform

**GRC · Information Security Management System (ISMS) · Risk analytics · Frontend engineering**

Academic project | CIB-10 Risk Management | Universidad Cenfotec | Version 3.1

[Application source](app/index.html) · [Risk methodology](methodology.md) · [Technical design](architecture.md) · [Validation register](validation.md)

## Executive summary

InnovaTech Risk Control is a browser-based application developed to support an academic information security risk management plan for a fictional software company. It turns a static risk register into an interactive workflow for identifying assets, scoring risk, prioritizing treatments and comparing inherent risk with projected residual risk.

The prototype includes ten hypothetical scenarios spanning source code, customer databases, cloud infrastructure, endpoints, CI/CD, backups, identity, remote access, web applications and project documentation. These are academic assumptions, not confirmed incidents or audited financial losses.

## Key capabilities

| Module | Capability |
| --- | --- |
| Executive dashboard | Risk distribution, priorities, estimated financial exposure and treatment status |
| Risk register | Create, view, edit, delete, search and filter records |
| Risk assessment | Annual frequency and estimated loss mapped to five probability and impact levels |
| Interactive matrix | 5 × 5 inherent and projected residual risk views |
| Treatment planning | Proposed controls, responsible roles, deadlines and review status |
| Data portability | Local persistence, JSON import/export and CSV export |

## Scenario results

The initial dataset contains ten risk records. Independent recalculation from the source data and its matrix produces:

| Risk level | Inherent | Projected residual |
| --- | ---: | ---: |
| Critical | 1 | 0 |
| High | 8 | 2 |
| Medium | 1 | 8 |
| Low | 0 | 0 |

The estimated annual exposure (sum of frequency × per-incident loss) is CRC 188,500,000 before treatment and CRC 45,500,000 in the projected scenario. These are model outputs based on assumed inputs, not measured savings, forecasts or evidence of control effectiveness.

## Run the prototype

1. Download [index.html](app/index.html) from GitHub using the raw/download option.
2. Open the file in a modern browser.
3. Explore the dashboard, risk register, matrix and treatment views using the included fictional dataset.

The original application interface is Spanish. The portfolio documentation is English. No server or installation is required; browser local storage behavior may vary when opening a local file. A deployed GitHub Pages demo is not part of this revision.

## Contribution and attribution

The project was developed in an academic team context. I worked on turning the risk management methodology into an interactive web tool with ChatGPT assistance for application development, interface design, calculations and review. The team determined the scenario assessments and final methodology. This is an academic prototype, not a certified ISMS or production GRC system.

## Engineering and security

The application uses HTML, CSS and vanilla JavaScript, with browser-local data persistence and no shared backend. The source includes HTML escaping, non-negative numeric normalization, duplicate-ID checks for imported records, import-size limits and CSV formula-prefix mitigation. These are code-level observations, not an independent security audit.

See [technical design](architecture.md) and [validation](validation.md) for limitations and recommended tests.

## Evidence

The academic annexes contain four application screenshots covering the dashboard, matrix, register and treatment plan. An [evidence index](evidence/README.md) identifies these originals; screenshots are not uploaded in this revision.

[Back to portfolio](../../README.md)
