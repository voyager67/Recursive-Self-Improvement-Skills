---
name: rsi-map-elites-archive
description: L2 Quality-Diversity archive skill inspired by OpenEvolve and CodeEvolve (arXiv:2510.14150). Use in L2 meta-optimization to preserve diverse stepping-stone skills across complexity and cost niches rather than collapsing to a single greedy optimum.
license: MIT
metadata:
  version: "1.0.0"
  level: "L2"
  kind: "code"
  domain: "meta_optimization"
  research_basis: "OpenEvolve (github.com/algorithmicsuperintelligence/openevolve) & CodeEvolve (arXiv:2510.14150)"
---

# RSI MAP-Elites Quality-Diversity Archive (L2)

## Research Inspiration
OpenEvolve (github.com/algorithmicsuperintelligence/openevolve) & CodeEvolve (arXiv:2510.14150)

## Purpose
Partition candidate skills into behavioral descriptor cells (complexity x cost) and retain the highest-fitness elite per cell.

## When to Use
Use in L2 meta-optimization to preserve diverse stepping-stone skills across complexity and cost niches rather than collapsing to a single greedy optimum.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-map-elites-archive/skill.json
```

## Contract Summary
- **Level**: `L2` | **Kind**: `code` | **Domain**: `meta_optimization`
- **Input Schema**: `{"type": "object", "required": ["candidates"], "properties": {"candidates": {"type": "array"}}}`
- **Output Schema**: `{"type": "object", "required": ["elites", "cells_filled", "best_overall"]}`
- **Embedded Unit Tests**: `1`
