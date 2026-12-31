# Tropical Hunters Advent CTF 2026 — Cybersecurity Portfolio

**Fabián Fallas Mena** · Junior Cybersecurity / SOC · Digital Forensics and Incident Response

[Español — complete technical portfolio](README.md) · [Publication scope](NOTICE.md) · [Validation notes](docs/VALIDACION.md)

## Overview

This portfolio documents 24 labs from the authorized Tropical Hunters Advent CTF and the final puzzle. The cases cover simulated security incidents, forensic investigations, reverse engineering and cryptographic analysis. The focus is on evidence-based reasoning, limitations, defensive controls and lessons learned.

**Historical result:** all 24 labs and the final puzzle were recorded as solved in the source documentation. Completion was not independently revalidated during preparation of this public edition.

## Recommended cases for SOC and cybersecurity reviewers

| Case | Focus |
|---|---|
| [Day 06 — Windows security logs](Dia-06/) | Event correlation, timelines, account activity and indicators. |
| [Day 12 — DNS tunneling](Dia-12/) | Network forensics, anomalous DNS patterns and defensive detection. |
| [Day 13 — Scheduled task investigation](Dia-13/) | Persistence, static analysis, firewall correlation and remediation. |
| [Day 17 — Static reverse engineering](Dia-17/) | ELF identification, Ghidra workflow and cryptographic routine analysis. |
| [Day 19 — Linux persistence](Dia-19/) | SSH activity, permissions, systemd, timeline reconstruction and response. |
| [Day 20 — API security](Dia-20/) | Authentication versus authorization, Mass Assignment and security recommendations. |
| [Day 23 — Cryptographic implementation review](Dia-23/) | ECDSA signature correlation, nonce reuse risks and defensive recommendations. |

## Skills demonstrated through the labs

- Digital evidence handling and SHA-256 verification where recorded.
- Windows event log and Linux system investigation.
- Network traffic analysis, HTTP and DNS.
- Static analysis of ELF and Java bytecode.
- Python and PowerShell for local evidence processing.
- Mapping observed behaviors to defensive controls, MITRE ATT&CK and application security concepts.

The individual technical reports are in Spanish. They include the original analytical reasoning, documented limitations, learning progression and technical assistance where applicable. The [complete lab index](README.md#índice-de-laboratorios) provides direct access to each case.

## Responsible disclosure and reproduction

The public edition intentionally excludes original challenge files, solved outputs, flags, narrative pieces, credentials, organizer binaries and operational remote exploitation material. Selected screenshots illustrate the historical process; no missing evidence has been fabricated. The included offline scripts require input files obtained through authorized access and are not represented as end-to-end tested by this publication review.

See [NOTICE](NOTICE.md), [script guide](docs/SCRIPTS.md), and [validation notes](docs/VALIDACION.md).
