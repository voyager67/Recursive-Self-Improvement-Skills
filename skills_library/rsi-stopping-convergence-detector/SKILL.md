---
name: rsi-stopping-convergence-detector
description: L3 bounded-recursion controller inspired by STOP (arXiv:2310.02304) and Meta^n (arXiv:2608.24735). Use at the end of every L2/L3 recursive generation to enforce bounded depth, budgets, plateau convergence, and rollback.
license: MIT
metadata:
  version: "1.0.0"
  level: "L3"
  kind: "code"
  domain: "recursive_meta_optimization"
  research_basis: "STOP (arXiv:2310.02304) & Meta^n: Recursive Self-Improvement through Emergent Depth (arXiv:2608.24735)"
---

# RSI Recursive Convergence and Stopping Detector (L3)

## Research Inspiration
STOP (arXiv:2310.02304) & Meta^n: Recursive Self-Improvement through Emergent Depth (arXiv:2608.24735)

## Purpose
Inspect multi-generation utility, budget, depth, and plateau history to decide CONTINUE vs STOP vs ROLLBACK.

## When to Use
Use at the end of every L2/L3 recursive generation to enforce bounded depth, budgets, plateau convergence, and rollback.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-stopping-convergence-detector/skill.json
```

## Contract Summary
- **Level**: `L3` | **Kind**: `code` | **Domain**: `recursive_meta_optimization`
- **Input Schema**: `{"type": "object", "required": ["scores", "depth", "max_depth", "spent_usd", "max_budget_usd"]}`
- **Output Schema**: `{"type": "object", "required": ["action", "reason"]}`
- **Embedded Unit Tests**: `2`
