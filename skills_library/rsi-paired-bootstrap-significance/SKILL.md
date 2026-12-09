---
name: rsi-paired-bootstrap-significance
description: L1 statistical significance skill preventing noisy promotions on small benchmarks. Use before promoting a candidate skill when sample size is small to reject statistically noisy improvements.
license: MIT
metadata:
  version: "1.0.0"
  level: "L1"
  kind: "code"
  domain: "statistical_evaluation"
  reference: "McNemar Exact/Continuity-Corrected Paired Test for Binary Classifiers & Agents"
---

# RSI Paired Significance Gate (L1)

## Research & Engineering Basis
McNemar Exact/Continuity-Corrected Paired Test for Binary Classifiers & Agents

## Purpose
Compute exact discordant-pair McNemar chi-square statistic and win/loss delta between baseline and candidate binary outcomes.

## When to Use
Use before promoting a candidate skill when sample size is small to reject statistically noisy improvements.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-paired-bootstrap-significance/skill.json
```

## Contract Summary
- **Level**: `L1` | **Kind**: `code` | **Domain**: `statistical_evaluation`
- **Input Schema**: `{"type": "object", "required": ["baseline_pass", "candidate_pass"]}`
- **Output Schema**: `{"type": "object", "required": ["wins", "losses", "mcnemar_chi2", "significant_p05"]}`
- **Embedded Unit Tests**: `2`
