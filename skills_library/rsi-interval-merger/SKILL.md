---
name: rsi-interval-merger
description: Verified L0 algorithmic skill producing canonical minimal sorted disjoint intervals. Use when consolidating scheduling windows, time spans, or numeric ranges with touching or unsorted endpoints.
license: MIT
metadata:
  version: "1.0.0"
  level: "L0"
  kind: "code"
  domain: "algorithmic_repair"
---

# RSI Interval Merger

## Purpose
Merge unsorted, overlapping, touching, negative, or empty numeric intervals.

## When to Use
Use when consolidating scheduling windows, time spans, or numeric ranges with touching or unsorted endpoints.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-interval-merger/skill.json
```

## Contract Summary
- **Level**: `L0` | **Kind**: `code` | **Domain**: `algorithmic_repair`
- **Input Schema**: `{"type": "object", "required": ["intervals"], "properties": {"intervals": {"type": "array"}}}`
- **Output Schema**: `{"type": "object", "required": ["merged"], "properties": {"merged": {"type": "array"}}}`
- **Embedded Unit Tests**: `2`
