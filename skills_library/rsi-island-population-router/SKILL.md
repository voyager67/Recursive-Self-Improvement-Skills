---
name: rsi-island-population-router
description: L2 island-model evolution manager inspired by DeepMind FunSearch (Nature 2024) and OpenEvolve. Use to coordinate parallel evolutionary branches, prevent premature convergence, and reset stagnant islands.
license: MIT
metadata:
  version: "1.0.0"
  level: "L2"
  kind: "code"
  domain: "meta_optimization"
  research_basis: "FunSearch (DeepMind, Nature 2024) & OpenEvolve"
---

# RSI Island Population Router (L2)

## Research Inspiration
FunSearch (DeepMind, Nature 2024) & OpenEvolve

## Purpose
Manage isolated evolutionary skill islands, migrate top elites across islands, and flag stagnant islands for reset.

## When to Use
Use to coordinate parallel evolutionary branches, prevent premature convergence, and reset stagnant islands.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-island-population-router/skill.json
```

## Contract Summary
- **Level**: `L2` | **Kind**: `code` | **Domain**: `meta_optimization`
- **Input Schema**: `{"type": "object", "required": ["islands"]}`
- **Output Schema**: `{"type": "object", "required": ["best_island", "migrant", "stagnant_islands"]}`
- **Embedded Unit Tests**: `1`
