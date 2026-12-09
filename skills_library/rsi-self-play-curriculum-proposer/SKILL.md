---
name: rsi-self-play-curriculum-proposer
description: L1 automatic curriculum skill inspired by Absolute Zero Reasoner (AZR, arXiv:2505.03335) and Voyager. Use to prioritize which newly proposed or failing tasks maximize learning progress during self-play evolution.
license: MIT
metadata:
  version: "1.0.0"
  level: "L1"
  kind: "code"
  domain: "curriculum_generation"
  research_basis: "Absolute Zero: Reinforced Self-play Reasoning with Zero Data (arXiv:2505.03335)"
---

# RSI Self-Play Curriculum Learnability Scorer (L1)

## Research Inspiration
Absolute Zero: Reinforced Self-play Reasoning with Zero Data (arXiv:2505.03335)

## Purpose
Rank candidate training tasks by Absolute Zero learnability reward R = 4*p*(1-p), prioritizing frontier tasks near 50% solve rate.

## When to Use
Use to prioritize which newly proposed or failing tasks maximize learning progress during self-play evolution.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-self-play-curriculum-proposer/skill.json
```

## Contract Summary
- **Level**: `L1` | **Kind**: `code` | **Domain**: `curriculum_generation`
- **Input Schema**: `{"type": "object", "required": ["tasks"]}`
- **Output Schema**: `{"type": "object", "required": ["prioritized_task_ids", "top_learnability_reward"]}`
- **Embedded Unit Tests**: `1`
