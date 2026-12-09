---
name: rsi-autoguide-context-matcher
description: L1 state-aware guideline selector derived from AutoGuide (Fu et al., NeurIPS 2024, arXiv:2403.08978). Use at inference or L1 diagnosis time to retrieve only the conditional guidelines whose state triggers actually match.
license: MIT
metadata:
  version: "1.0.0"
  level: "L1"
  kind: "code"
  domain: "skill_retrieval"
  academic_paper: "AutoGuide: Automated Generation and Selection of Context-Aware Guidelines (Fu et al., NeurIPS 2024, arXiv:2403.08978)"
---

# RSI AutoGuide Conditional Guideline Matcher (L1)

## Academic Paper Basis
AutoGuide: Automated Generation and Selection of Context-Aware Guidelines (Fu et al., NeurIPS 2024, arXiv:2403.08978)

## Purpose
Match current task/state keywords against IF-context-THEN-guideline rules distilled from offline trajectories.

## When to Use
Use at inference or L1 diagnosis time to retrieve only the conditional guidelines whose state triggers actually match.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-autoguide-context-matcher/skill.json
```

## Contract Summary
- **Level**: `L1` | **Kind**: `code` | **Domain**: `skill_retrieval`
- **Input Schema**: `{"type": "object", "required": ["state_text", "guidelines"]}`
- **Output Schema**: `{"type": "object", "required": ["matched_guidelines", "match_count"]}`
- **Embedded Unit Tests**: `1`
