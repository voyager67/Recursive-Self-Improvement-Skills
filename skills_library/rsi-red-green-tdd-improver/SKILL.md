---
name: rsi-red-green-tdd-improver
description: L1 model-invocation skill inspired by obra/superpowers TDD and Darwin Godel Machine empirical validation. Use with Claude Fable 5.2 or GPT-6.2 Astra to synthesize minimal, regression-safe candidate code patches during L1 evolution.
license: MIT
metadata:
  version: "1.0.0"
  level: "L1"
  kind: "model_invocation"
  domain: "skill_improvement"
---

# RSI Red-Green TDD Skill Improver (L1)

## Purpose
Generate minimal, regression-safe candidate code patches from failing traces using Red-Green TDD discipline.

## When to Use
Use with Claude Fable 5.2 or GPT-6.2 Astra to synthesize minimal, regression-safe candidate code patches during L1 evolution.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-red-green-tdd-improver/skill.json
```

## Contract Summary
- **Level**: `L1` | **Kind**: `model_invocation` | **Domain**: `skill_improvement`
- **Input Schema**: `{"type": "object", "required": ["skill_code", "diagnosis", "failing_examples"]}`
- **Output Schema**: `{"type": "object", "required": ["code", "hypothesis"]}`
- **Embedded Unit Tests**: `0`
