---
name: rsi-evolutionary-archive-search
description: L3 bounded recursive strategy inspired by OpenEvolve archive evolution and STOP self-taught optimization. Use as the L3 bounded recursive strategy to evolve L2 meta-skills without unbounded recursion or budget overrun.
license: MIT
metadata:
  version: "1.0.0"
  level: "L3"
  kind: "declarative"
  domain: "recursive_meta_optimization"
---

# RSI Bounded Evolutionary Archive Search (L3)

## Purpose
Govern how L2 meta-skill populations mutate, cross over, and stop under strict depth, wall-time, and USD bounds.

## When to Use
Use as the L3 bounded recursive strategy to evolve L2 meta-skills without unbounded recursion or budget overrun.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-evolutionary-archive-search/skill.json
```

## Contract Summary
- **Level**: `L3` | **Kind**: `declarative` | **Domain**: `recursive_meta_optimization`
- **Input Schema**: `{"type": "object"}`
- **Output Schema**: `{"type": "object"}`
- **Embedded Unit Tests**: `0`
