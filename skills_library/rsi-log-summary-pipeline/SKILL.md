---
name: rsi-log-summary-pipeline
description: L0 composite skill chaining rsi-batch-log-parser -> rsi-tabular-normalizer. Use for end-to-end raw-log parsing, deduplication, unit normalization, and category aggregation via composable child skills.
license: MIT
metadata:
  version: "1.0.0"
  level: "L0"
  kind: "composite"
  domain: "workflow_composition"
---

# RSI Log-to-Summary Composite Pipeline

## Purpose
End-to-end composite workflow parsing raw log records and producing deduplicated USD category totals.

## When to Use
Use for end-to-end raw-log parsing, deduplication, unit normalization, and category aggregation via composable child skills.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-log-summary-pipeline/skill.json
```

## Contract Summary
- **Level**: `L0` | **Kind**: `composite` | **Domain**: `workflow_composition`
- **Input Schema**: `{"type": "object", "required": ["records"], "properties": {"records": {"type": "array"}}}`
- **Output Schema**: `{"type": "object", "required": ["totals", "count"]}`
- **Embedded Unit Tests**: `1`
