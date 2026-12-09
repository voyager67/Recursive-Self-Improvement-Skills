---
name: rsi-dream-replay-policy-evaluator
description: L2 offline replay policy evaluator derived from Dream-RSI (arXiv:2609.14858, Sep 2026). Use to cheaply pre-screen candidate L2 policies on historical discovery traces before spending live API compute.
license: MIT
metadata:
  version: "1.0.0"
  level: "L2"
  kind: "code"
  domain: "meta_optimization"
  academic_paper: "Dream-RSI: Recursive Self-Improvement through Evolving Worlds (arXiv:2609.14858, Sep 2026)"
---

# RSI Dream-RSI Replay Policy Evaluator (L2)

## Academic Paper Basis
Dream-RSI: Recursive Self-Improvement through Evolving Worlds (arXiv:2609.14858, Sep 2026)

## Purpose
Score candidate L2 policies offline by replaying historical discovery traces (measuring win-rate lift and cost reduction without live rollouts).

## When to Use
Use to cheaply pre-screen candidate L2 policies on historical discovery traces before spending live API compute.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-dream-replay-policy-evaluator/skill.json
```

## Contract Summary
- **Level**: `L2` | **Kind**: `code` | **Domain**: `meta_optimization`
- **Input Schema**: `{"type": "object", "required": ["replay_episodes", "policy_max_defects"]}`
- **Output Schema**: `{"type": "object", "required": ["predicted_solve_rate", "episodes_replayed"]}`
- **Embedded Unit Tests**: `1`
