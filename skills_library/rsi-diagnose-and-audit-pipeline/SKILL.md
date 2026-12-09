---
name: rsi-diagnose-and-audit-pipeline
description: L1 composite governance skill chaining rsi-failure-trace-diagnoser -> rsi-code-safety-auditor. Use in L1 cycles to run trace failure clustering and candidate code security/complexity auditing as one atomic composite step.
license: MIT
metadata:
  version: "1.0.0"
  level: "L1"
  kind: "composite"
  domain: "skill_improvement"
  research_basis: "GEPA (arXiv:2507.19457) + DGM/STOP Safety Controls"
---

# RSI Failure-Diagnose and Safety-Audit Composite (L1)

## Research Inspiration
GEPA (arXiv:2507.19457) + DGM/STOP Safety Controls

## Purpose
Composite L1 workflow pairing trace failure clustering with static candidate safety & complexity auditing.

## When to Use
Use in L1 cycles to run trace failure clustering and candidate code security/complexity auditing as one atomic composite step.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-diagnose-and-audit-pipeline/skill.json
```

## Contract Summary
- **Level**: `L1` | **Kind**: `composite` | **Domain**: `skill_improvement`
- **Input Schema**: `{"type": "object", "required": ["failures", "code"]}`
- **Output Schema**: `{"type": "object", "required": ["safe", "findings", "loc"]}`
- **Embedded Unit Tests**: `1`
