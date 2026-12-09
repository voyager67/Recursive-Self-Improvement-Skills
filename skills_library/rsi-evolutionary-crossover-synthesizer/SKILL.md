---
name: rsi-evolutionary-crossover-synthesizer
description: L1 evolutionary crossover skill inspired by EvoPrompt (ICLR 2024) and FunSearch. Use when two archive elites solve complementary task subsets and should be recombined into a single stronger skill.
license: MIT
metadata:
  version: "1.0.0"
  level: "L1"
  kind: "model_invocation"
  domain: "skill_improvement"
  reference: "EvoPrompt (Guo et al., ICLR 2024) & FunSearch (DeepMind, Nature 2024)"
---

# RSI Evolutionary Crossover Synthesizer (L1)

## Research & Engineering Basis
EvoPrompt (Guo et al., ICLR 2024) & FunSearch (DeepMind, Nature 2024)

## Purpose
Recombine complementary strengths of two Pareto-elite parent skills into a unified hybrid candidate.

## When to Use
Use when two archive elites solve complementary task subsets and should be recombined into a single stronger skill.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-evolutionary-crossover-synthesizer/skill.json
```

## Contract Summary
- **Level**: `L1` | **Kind**: `model_invocation` | **Domain**: `skill_improvement`
- **Input Schema**: `{"type": "object", "required": ["parent_a_code", "parent_b_code", "complementary_strengths"]}`
- **Output Schema**: `{"type": "object", "required": ["hybrid_code", "rationale"]}`
- **Embedded Unit Tests**: `0`
