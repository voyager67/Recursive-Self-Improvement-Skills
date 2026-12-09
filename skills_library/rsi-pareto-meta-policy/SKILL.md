---
name: rsi-pareto-meta-policy
description: L2 meta-skill inspired by GEPA Pareto selection and MetaSkill-Evolve two-timescale adaptation. Use as the L2 meta-skill policy to escape single-defect plateaus while balancing accuracy, code complexity, and synthesis cost.
license: MIT
metadata:
  version: "1.0.0"
  level: "L2"
  kind: "declarative"
  domain: "meta_optimization"
---

# RSI Pareto Multi-Defect Meta-Skill Policy (L2)

## Purpose
Configure L1 improvement to escape epistatic fitness valleys via joint multi-defect synthesis, Pareto selection, and lesson reuse.

## When to Use
Use as the L2 meta-skill policy to escape single-defect plateaus while balancing accuracy, code complexity, and synthesis cost.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-pareto-meta-policy/skill.json
```

## Contract Summary
- **Level**: `L2` | **Kind**: `declarative` | **Domain**: `meta_optimization`
- **Input Schema**: `{"type": "object"}`
- **Output Schema**: `{"type": "object"}`
- **Embedded Unit Tests**: `0`
