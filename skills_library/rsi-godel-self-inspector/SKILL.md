---
name: rsi-godel-self-inspector
description: L2 self-referential policy inspector inspired by Godel Agent (arXiv:2410.04444). Use to introspect the agent's own L1/L2 improvement policy and propose auditable self-updates under strict budget bounds.
license: MIT
metadata:
  version: "1.0.0"
  level: "L2"
  kind: "model_invocation"
  domain: "meta_optimization"
  research_basis: "Godel Agent: A Self-Referential Agent Framework for RSI (arXiv:2410.04444, github.com/Arvid-pku/Godel_Agent)"
---

# RSI Godel Self-Referential Inspector (L2)

## Research Inspiration
Godel Agent: A Self-Referential Agent Framework for RSI (arXiv:2410.04444, github.com/Arvid-pku/Godel_Agent)

## Purpose
Execute bounded self-referential inspection (self_inspect -> interact -> self_update -> continue_improve) against immutable external utility.

## When to Use
Use to introspect the agent's own L1/L2 improvement policy and propose auditable self-updates under strict budget bounds.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-godel-self-inspector/skill.json
```

## Contract Summary
- **Level**: `L2` | **Kind**: `model_invocation` | **Domain**: `meta_optimization`
- **Input Schema**: `{"type": "object", "required": ["current_policy", "utility_report", "remaining_budget"]}`
- **Output Schema**: `{"type": "object", "required": ["action", "proposed_policy_diff", "rationale"]}`
- **Embedded Unit Tests**: `0`
