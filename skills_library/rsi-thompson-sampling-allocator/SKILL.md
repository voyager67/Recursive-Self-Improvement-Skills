---
name: rsi-thompson-sampling-allocator
description: L2 bandit compute allocator balancing high-yield skill domains with under-explored domains. Use in multi-domain evolution runs to decide which skill or domain should receive the next synthesis budget.
license: MIT
metadata:
  version: "1.0.0"
  level: "L2"
  kind: "code"
  domain: "compute_allocation"
  reference: "UCB1 Multi-Armed Bandit Compute Allocation (Auer et al., 2002; MetaSkill-Evolve Allocator)"
---

# RSI UCB1 / Bandit Compute Allocator (L2)

## Research & Engineering Basis
UCB1 Multi-Armed Bandit Compute Allocation (Auer et al., 2002; MetaSkill-Evolve Allocator)

## Purpose
Allocate the next evolution compute budget across domains/skills using deterministic UCB1 scoring over historical gain per unit cost.

## When to Use
Use in multi-domain evolution runs to decide which skill or domain should receive the next synthesis budget.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-thompson-sampling-allocator/skill.json
```

## Contract Summary
- **Level**: `L2` | **Kind**: `code` | **Domain**: `compute_allocation`
- **Input Schema**: `{"type": "object", "required": ["arms", "total_rounds"]}`
- **Output Schema**: `{"type": "object", "required": ["selected_arm", "arm_scores"]}`
- **Embedded Unit Tests**: `1`
