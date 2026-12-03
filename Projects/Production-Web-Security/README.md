# Flor & Shine — Production Web Security & Hardening

**Professional client engagement | Freelance web development & security hardening | November 2026**

[Security architecture](architecture.md) · [Hardening process](hardening.md) · [Validation register](validation.md) · [Evidence policy](evidence/README.md)

## Executive summary

Delivered a commercial website for a residential cleaning business in the United States and applied security controls to its live Cloudflare deployment. Unlike the academic simulations in this portfolio, this engagement involved a real client, a public-facing service and changes that needed to preserve the site's commercial functionality.

My responsibilities included development, deployment, security configuration, scoped security review, remediation and functional verification. The work was project-based freelance delivery rather than a claim of salaried cybersecurity employment.

## Security outcomes

| Area | Result documented during the engagement |
| --- | --- |
| Secure transport | HTTP-to-HTTPS redirection returned 301 |
| HSTS | Response header confirmed in production |
| Content Security Policy | Enforced CSP confirmed in production; site functionality subsequently confirmed |
| Browser security headers | Additional headers present in reviewed deployment configuration |
| Application input handling | HTML-like input displayed as text in the tested quotation summary |
| Consent flow | Local browser test confirmed consent was required before opening the quotation handoff |
| Secret exposure review | No private credentials identified in the inspected package; limited to reviewed files |

## Delivery workflow

1. Review the website package and scope the security assessment.
2. Identify configuration and input-handling concerns.
3. Apply secure transport and browser security controls incrementally.
4. Verify effective response headers in the deployed environment.
5. Recheck the website's intended business functionality after security changes.
6. Record evidence and distinguish verified results from outstanding checks.

## Why this project matters

Security changes on a commercial website must balance protective controls with availability and usability. The CSP implementation required particular care to preserve the existing interactive quotation workflow. The project demonstrates practical change validation, remediation, troubleshooting and communication of security limitations.

## Scope and confidentiality

The initial assessment included static package review and isolated local browser testing; subsequent production verification was recorded during the engagement. It was not a comprehensive penetration test, a compliance audit or a certification of security. No new active test was performed for this portfolio revision.

The case study intentionally excludes client source code, customer information, account details, private configurations, unresolved client-specific findings and administrative screenshots. Results describe the November 2026 engagement, not a guarantee of current security posture.

[Back to portfolio](../../README.md)
