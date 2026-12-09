---
name: rsi-catastrophic-forgetting-tracker
description: L2 continual-learning monitor tracking Backward Transfer (Lopez-Paz & Ranzato) across domains. Use across multi-domain evolution cycles to quantify Backward Transfer and trigger alerts if earlier capabilities degrade.
license: MIT
metadata:
  version: "1.0.0"
  level: "L2"
  kind: "code"
  domain: "continual_learning"
  reference: "Gradient Episodic Memory / Continual Learning BWT Metrics (Lopez-Paz & Ranzato, NeurIPS 2017)"
---

# RSI Catastrophic Forgetting Tracker (L2)

## Research & Engineering Basis
Gradient Episodic Memory / Continual Learning BWT Metrics (Lopez-Paz & Ranzato, NeurIPS 2017)

## Purpose
Compute continual-learning Backward Transfer (BWT) and worst-domain forgetting across skill evolution generations.

## When to Use
Use across multi-domain evolution cycles to quantify Backward Transfer and trigger alerts if earlier capabilities degrade.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-catastrophic-forgetting-tracker/skill.json
```

## Contract Summary
- **Level**: `L2` | **Kind**: `code` | **Domain**: `continual_learning`
- **Input Schema**: `{"type": "object", "required": ["initial_scores", "current_scores"]}`
- **Output Schema**: `{"type": "object", "required": ["backward_transfer", "max_forgetting", "forgetting_alert"]}`
- **Embedded Unit Tests**: `2`
