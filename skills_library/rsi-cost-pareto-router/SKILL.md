---
name: rsi-cost-pareto-router
description: L2 cost-aware inference router optimizing quality-per-dollar across verified code skills and hosted frontier models. Use at inference time to prefer zero-cost verified code skills over expensive frontier LLM calls whenever reliability criteria are met.
license: MIT
metadata:
  version: "1.0.0"
  level: "L2"
  kind: "code"
  domain: "model_routing"
  reference: "Cost-Pareto Model & Skill Routing (Phase IV & E9 Efficiency)"
---

# RSI Cost-Pareto Skill and Model Router (L2)

## Research & Engineering Basis
Cost-Pareto Model & Skill Routing (Phase IV & E9 Efficiency)

## Purpose
Route each incoming task to a zero-cost verified code skill if reliable, else to the lowest-cost model meeting the reliability floor within USD budget.

## When to Use
Use at inference time to prefer zero-cost verified code skills over expensive frontier LLM calls whenever reliability criteria are met.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-cost-pareto-router/skill.json
```

## Contract Summary
- **Level**: `L2` | **Kind**: `code` | **Domain**: `model_routing`
- **Input Schema**: `{"type": "object", "required": ["routes", "min_reliability", "remaining_budget_usd"]}`
- **Output Schema**: `{"type": "object", "required": ["selected_route", "estimated_cost_usd", "reason"]}`
- **Embedded Unit Tests**: `1`
