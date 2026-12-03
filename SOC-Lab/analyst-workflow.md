# SOC Investigation Workflow

A practical workflow derived from the existing home-lab cases; intended as a repeatable Tier 1 investigation method.

1. Validate alert source, time, endpoint and telemetry availability.
2. Identify authentication or network activity and its relevant fields.
3. Correlate events by source, account, target and time window.
4. Compare plausible explanations: user error, expected service behavior, controlled testing or suspicious activity.
5. Assess whether evidence supports a detection, attempted compromise or actual unauthorized access.
6. Document confidence, missing evidence and escalation rationale.
7. Where authorized, validate containment using response logs, endpoint controls and client behavior.
8. Record disposition and follow-up recommendations.

## Example: suspected account compromise

The recorded Windows case contained failed logons (4625), a lockout alert and successful logons (4624). Analysis found that the successful events were service logons (Type 5) without evidence of the test-host source. Thus the simulated credential attack remained a valid detection, while the compromise hypothesis was not substantiated by the reviewed events.

A benign service logon does not negate the preceding malicious or suspicious authentication attempts.

[Detailed investigation](Fundamental-Detection-Labs/Lab-04-Compromised-Account-Investigation/README.md) · [SOC overview](README.md)
