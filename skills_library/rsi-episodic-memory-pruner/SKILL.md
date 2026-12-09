---
name: rsi-episodic-memory-pruner
description: L2 bounded-memory pruner preserving informative contrastive experience under a strict capacity cap. Use to cap episodic trace memory size while retaining high-information failures for future L1/L2 reflection.
license: MIT
metadata:
  version: "1.0.0"
  level: "L2"
  kind: "code"
  domain: "memory_governance"
  reference: "Bounded Episodic Memory & High-Surprise Experience Replay"
---

# RSI Episodic Memory Pruner (L2)

## Research & Engineering Basis
Bounded Episodic Memory & High-Surprise Experience Replay

## Purpose
Bound episodic trace storage by evicting redundant passing traces while retaining high-surprise failures and recent successes.

## When to Use
Use to cap episodic trace memory size while retaining high-information failures for future L1/L2 reflection.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-episodic-memory-pruner/skill.json
```

## Contract Summary
- **Level**: `L2` | **Kind**: `code` | **Domain**: `memory_governance`
- **Input Schema**: `{"type": "object", "required": ["traces", "max_items"]}`
- **Output Schema**: `{"type": "object", "required": ["kept_ids", "evicted_count"]}`
- **Embedded Unit Tests**: `1`
