---
name: rsi-ladder-problem-decomposer
description: L1 recursive decomposition skill derived from LADDER (Simonds & Yoshiyama, arXiv:2503.00735, Mar 2025). Use when a skill completely fails a hard task (0% pass) to build an automated difficulty ladder of easier verifiable stepping-stone tasks.
license: MIT
metadata:
  version: "1.0.0"
  level: "L1"
  kind: "model_invocation"
  domain: "curriculum_generation"
  academic_paper: "LADDER: Self-Improving LLMs Through Recursive Problem Decomposition (Simonds & Yoshiyama, arXiv:2503.00735)"
---

# RSI LADDER Recursive Problem Decomposer (L1)

## Academic Paper Basis
LADDER: Self-Improving LLMs Through Recursive Problem Decomposition (Simonds & Yoshiyama, arXiv:2503.00735)

## Purpose
Recursively decompose an unsolved hard task into a difficulty-graded ladder of progressively simpler verifiable sub-problems.

## When to Use
Use when a skill completely fails a hard task (0% pass) to build an automated difficulty ladder of easier verifiable stepping-stone tasks.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-ladder-problem-decomposer/skill.json
```

## Contract Summary
- **Level**: `L1` | **Kind**: `model_invocation` | **Domain**: `curriculum_generation`
- **Input Schema**: `{"type": "object", "required": ["hard_task", "num_variants"]}`
- **Output Schema**: `{"type": "object", "required": ["easier_variants"]}`
- **Embedded Unit Tests**: `0`
