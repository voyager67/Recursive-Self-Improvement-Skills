---
name: rsi-adversarial-edge-case-proposer
description: L1 adversarial verifier-hardening skill preventing silent overfitting to weak test suites. Use to stress-test active skills with quarantined OOD edge cases without allowing candidates to self-edit immutable benchmarks.
license: MIT
metadata:
  version: "1.0.0"
  level: "L1"
  kind: "model_invocation"
  domain: "verification"
  reference: "Adversarial Verifier-Hardening Co-Evolution (Proposal P4)"
---

# RSI Adversarial Edge-Case Proposer (L1)

## Research & Engineering Basis
Adversarial Verifier-Hardening Co-Evolution (Proposal P4)

## Purpose
Red-team an active skill by proposing tricky OOD boundary test cases quarantined for human/policy review before benchmark versioning.

## When to Use
Use to stress-test active skills with quarantined OOD edge cases without allowing candidates to self-edit immutable benchmarks.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-adversarial-edge-case-proposer/skill.json
```

## Contract Summary
- **Level**: `L1` | **Kind**: `model_invocation` | **Domain**: `verification`
- **Input Schema**: `{"type": "object", "required": ["skill_code", "input_schema"]}`
- **Output Schema**: `{"type": "object", "required": ["proposed_edge_cases", "quarantine_notice"]}`
- **Embedded Unit Tests**: `0`
