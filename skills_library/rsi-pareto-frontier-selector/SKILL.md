---
name: rsi-pareto-frontier-selector
description: L2 Pareto-aware candidate selection skill inspired by GEPA (ICLR 2026 Oral, arXiv:2507.19457). Use when choosing among candidate skill versions with competing accuracy, complexity, and cost trade-offs.
license: MIT
metadata:
  version: "1.0.0"
  level: "L2"
  kind: "code"
  domain: "meta_optimization"
  research_basis: "GEPA: Reflective Prompt Evolution Can Outperform RL (ICLR 2026 Oral, arXiv:2507.19457)"
---

# RSI Pareto Frontier Selector (L2)

## Research Inspiration
GEPA: Reflective Prompt Evolution Can Outperform RL (ICLR 2026 Oral, arXiv:2507.19457)

## Purpose
Compute the exact non-dominated Pareto frontier over (accuracy maximize, regression minimize, complexity minimize, cost minimize).

## When to Use
Use when choosing among candidate skill versions with competing accuracy, complexity, and cost trade-offs.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-pareto-frontier-selector/skill.json
```

## Contract Summary
- **Level**: `L2` | **Kind**: `code` | **Domain**: `meta_optimization`
- **Input Schema**: `{"type": "object", "required": ["candidates"], "properties": {"candidates": {"type": "array"}}}`
- **Output Schema**: `{"type": "object", "required": ["pareto_ids", "recommended_id"]}`
- **Embedded Unit Tests**: `1`
