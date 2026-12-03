# Risk Assessment Methodology

The team defined the following scales for the fictional InnovaTech scenario. They are case-specific academic criteria, informed by the risk management approach referenced in ISO/IEC 27001:2022 and ISO/IEC 27005:2022; they are not prescribed thresholds from those standards.

| Level | Estimated incidents per year | Estimated loss per incident (CRC) |
| --- | --- | --- |
| 1 | Below 0.2 | Below 250,000 |
| 2 | 0.2 to below 1 | 250,000 to below 1,000,000 |
| 3 | 1 to below 3 | 1,000,000 to below 5,000,000 |
| 4 | 3 to below 6 | 5,000,000 to below 15,000,000 |
| 5 | 6 or more | 15,000,000 or more |

Numerical score = probability level × impact level. The risk classification is obtained from the agreed matrix cell, **not from the numerical product alone**.

| Probability ↓ / Impact → | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| 5 | Medium | High | Critical | Critical | Critical |
| 4 | Medium | High | High | Critical | Critical |
| 3 | Medium | Medium | High | High | High |
| 2 | Low | Medium | Medium | Medium | High |
| 1 | Low | Low | Low | Medium | Medium |

For example, probability 3 / impact 5 is High while probability 5 / impact 3 is Critical, despite both having a score of 15. The matrix, not arithmetic score thresholds, is the classification authority.

Inherent risk describes the initial modeled scenario. Residual risk is projected using estimated frequency and loss after proposed treatments. The projection does not demonstrate implemented controls or actual reduction.

Annualized exposure = estimated annual frequency × estimated loss per event. The sum across the register is an illustrative aggregate and may not account for dependencies or overlapping losses.

[Back to case study](README.md)
