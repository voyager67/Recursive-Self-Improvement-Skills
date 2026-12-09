---
name: rsi-regression-gate-auditor
description: L1 deterministic promotion gate inspired by SICA (arXiv:2504.15228) and Darwin Godel Machine (arXiv:2505.22954). Use as the mandatory deterministic accept/reject/rollback gate before promoting any evolved candidate skill.
license: MIT
metadata:
  version: "1.0.0"
  level: "L1"
  kind: "code"
  domain: "verification"
  research_basis: "SICA (ICLR 2025 SSI-FM, arXiv:2504.15228) & Darwin Godel Machine (arXiv:2505.22954)"
---

# RSI Regression and Generalization Gate Auditor (L1)

## Research Inspiration
SICA (ICLR 2025 SSI-FM, arXiv:2504.15228) & Darwin Godel Machine (arXiv:2505.22954)

## Purpose
Enforce independent acceptance gating across dev delta, zero-regression ceiling, and held-out non-degradation.

## When to Use
Use as the mandatory deterministic accept/reject/rollback gate before promoting any evolved candidate skill.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-regression-gate-auditor/skill.json
```

## Contract Summary
- **Level**: `L1` | **Kind**: `code` | **Domain**: `verification`
- **Input Schema**: `{"type": "object", "required": ["baseline_dev", "candidate_dev", "regression_rate", "baseline_held_out", "candidate_held_out"]}`
- **Output Schema**: `{"type": "object", "required": ["decision", "dev_delta", "reason"]}`
- **Embedded Unit Tests**: `2`
