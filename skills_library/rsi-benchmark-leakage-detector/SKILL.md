---
name: rsi-benchmark-leakage-detector
description: L1 contamination scanner enforcing strict train/dev vs. held-out separation. Use before running any benchmark or evolution cycle to guarantee zero exact or near-duplicate dev/held-out contamination.
license: MIT
metadata:
  version: "1.0.0"
  level: "L1"
  kind: "code"
  domain: "evaluation_integrity"
  reference: "Evaluation Integrity & Data Contamination Auditing Best Practices"
---

# RSI Benchmark Leakage Detector (L1)

## Research & Engineering Basis
Evaluation Integrity & Data Contamination Auditing Best Practices

## Purpose
Detect exact duplicates and high token-Jaccard near-duplicates between dev and held_out task splits.

## When to Use
Use before running any benchmark or evolution cycle to guarantee zero exact or near-duplicate dev/held-out contamination.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-benchmark-leakage-detector/skill.json
```

## Contract Summary
- **Level**: `L1` | **Kind**: `code` | **Domain**: `evaluation_integrity`
- **Input Schema**: `{"type": "object", "required": ["dev_texts", "held_out_texts"]}`
- **Output Schema**: `{"type": "object", "required": ["clean", "exact_overlaps", "near_duplicate_pairs"]}`
- **Embedded Unit Tests**: `2`
