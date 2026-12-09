---
name: rsi-godel-expected-utility-gate
description: L3 formal utility switch gate derived from Schmidhuber's Godel Machine (2003/2007). Use in L3 meta-updates to prevent switching meta-policies when candidate improvements are indistinguishable from noise or outweighed by switching cost.
license: MIT
metadata:
  version: "1.0.0"
  level: "L3"
  kind: "code"
  domain: "recursive_meta_optimization"
  academic_paper: "Schmidhuber (2003/2007), Godel Machines: Fully Self-Referential Optimal Universal Self-Improvers"
---

# RSI Godel Machine Expected-Utility Switch Gate (L3)

## Academic Paper Basis
Schmidhuber (2003/2007), Godel Machines: Fully Self-Referential Optimal Universal Self-Improvers

## Purpose
Enforce Schmidhuber's formal switch condition: E[U(candidate)] - uncertainty_margin > E[U(current)] + switch_cost.

## When to Use
Use in L3 meta-updates to prevent switching meta-policies when candidate improvements are indistinguishable from noise or outweighed by switching cost.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-godel-expected-utility-gate/skill.json
```

## Contract Summary
- **Level**: `L3` | **Kind**: `code` | **Domain**: `recursive_meta_optimization`
- **Input Schema**: `{"type": "object", "required": ["current_utility", "candidate_utility", "candidate_std", "switch_cost"]}`
- **Output Schema**: `{"type": "object", "required": ["approve_switch", "lower_confidence_gain"]}`
- **Embedded Unit Tests**: `2`
