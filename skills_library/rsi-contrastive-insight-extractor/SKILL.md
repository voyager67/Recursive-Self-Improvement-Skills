---
name: rsi-contrastive-insight-extractor
description: L1 contrastive trace analyzer inspired by ExpeL (AAAI 2024, arXiv:2308.10144) and Skill-MAS (arXiv:2606.18837). Use to contrast solved vs. failed tasks and distill generalizable failure-triggering features before generating candidate patches.
license: MIT
metadata:
  version: "1.0.0"
  level: "L1"
  kind: "code"
  domain: "skill_improvement"
  research_basis: "ExpeL (AAAI 2024, arXiv:2308.10144) & Skill-MAS (arXiv:2606.18837)"
---

# RSI Contrastive Insight Extractor (L1)

## Research Inspiration
ExpeL (AAAI 2024, arXiv:2308.10144) & Skill-MAS (arXiv:2606.18837)

## Purpose
Compare passing vs. failing execution traces to isolate input keys/tags disproportionately associated with failure.

## When to Use
Use to contrast solved vs. failed tasks and distill generalizable failure-triggering features before generating candidate patches.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-contrastive-insight-extractor/skill.json
```

## Contract Summary
- **Level**: `L1` | **Kind**: `code` | **Domain**: `skill_improvement`
- **Input Schema**: `{"type": "object", "required": ["passed_tags", "failed_tags"]}`
- **Output Schema**: `{"type": "object", "required": ["failure_correlated_features", "insight"]}`
- **Embedded Unit Tests**: `1`
