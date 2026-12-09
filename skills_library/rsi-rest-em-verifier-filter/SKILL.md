---
name: rsi-rest-em-verifier-filter
description: L1 trajectory filter derived from ReST-EM (Singh et al., TMLR 2024) and Verifier-is-the-Curriculum (arXiv:2607.09709, 2026). Use before distilling verified trajectories into lessons, few-shot demos, or offline fine-tuning datasets.
license: MIT
metadata:
  version: "1.0.0"
  level: "L1"
  kind: "code"
  domain: "self_training"
  academic_paper: "ReST-EM (Singh et al., TMLR 2024) & The Verifier is the Curriculum (arXiv:2607.09709)"
---

# RSI ReST-EM Verifier-Precision Distillation Filter (L1)

## Academic Paper Basis
ReST-EM (Singh et al., TMLR 2024) & The Verifier is the Curriculum (arXiv:2607.09709)

## Purpose
Filter self-generated trajectories using strict binary verifier outcomes and verifier precision threshold before lesson/dataset distillation.

## When to Use
Use before distilling verified trajectories into lessons, few-shot demos, or offline fine-tuning datasets.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-rest-em-verifier-filter/skill.json
```

## Contract Summary
- **Level**: `L1` | **Kind**: `code` | **Domain**: `self_training`
- **Input Schema**: `{"type": "object", "required": ["trajectories"]}`
- **Output Schema**: `{"type": "object", "required": ["accepted_ids", "acceptance_rate", "distillation_safe"]}`
- **Embedded Unit Tests**: `2`
