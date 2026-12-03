# Production Security Architecture

```mermaid
flowchart TD
    B["Customer browser"] -->|HTTPS| E["Cloudflare edge / TLS"]
    E --> S["Workers static website"]
    S -->|HTML CSS JavaScript and security headers| B
    B --> Q["Client-side quotation workflow"]
    Q --> C["Consent and encoded handoff"]
    C --> W["External messaging service"]
```

Conceptual architecture of the reviewed deployment, without private account or infrastructure identifiers.

## Security boundaries

| Boundary | Design consideration |
| --- | --- |
| Browser to edge | Encrypted transport and HTTPS enforcement |
| Web response to browser | Content Security Policy and complementary browser headers |
| User input to quotation summary | Render user-supplied values as text rather than markup in the tested flow |
| Quotation to messaging service | Consent gate and encoded HTTPS handoff |
| Deployment administration | Restricted administrative access and secure account management practices |

The reviewed version did not require a dedicated quotation backend or its own customer database. This reduces some application-side exposure but does not eliminate privacy, client-side security or third-party processing risks. The external messaging handoff is a separate trust boundary.

[Back to case study](README.md)
