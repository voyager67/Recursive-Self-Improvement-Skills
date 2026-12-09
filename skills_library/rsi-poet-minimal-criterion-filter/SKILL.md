---
name: rsi-poet-minimal-criterion-filter
description: L2 open-ended co-evolution filter derived from POET (Wang et al., arXiv:1901.01753). Use when co-evolving tasks alongside skills to admit only Goldilocks challenges that drive open-ended progress.
license: MIT
metadata:
  version: "1.0.0"
  level: "L2"
  kind: "code"
  domain: "open_ended_evolution"
  academic_paper: "POET: Paired Open-Ended Trailblazer (Wang et al., arXiv:1901.01753)"
---

# RSI POET Minimal-Criterion and Transfer Gate (L2)

## Academic Paper Basis
POET: Paired Open-Ended Trailblazer (Wang et al., arXiv:1901.01753)

## Purpose
Admit newly proposed tasks only if they satisfy POET's Minimal Criterion (neither trivially solved nor impossible) and identify cross-niche skill transfers.

## When to Use
Use when co-evolving tasks alongside skills to admit only Goldilocks challenges that drive open-ended progress.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-poet-minimal-criterion-filter/skill.json
```

## Contract Summary
- **Level**: `L2` | **Kind**: `code` | **Domain**: `open_ended_evolution`
- **Input Schema**: `{"type": "object", "required": ["candidate_tasks"]}`
- **Output Schema**: `{"type": "object", "required": ["admitted_task_ids", "rejected_too_easy", "rejected_too_hard"]}`
- **Embedded Unit Tests**: `1`
