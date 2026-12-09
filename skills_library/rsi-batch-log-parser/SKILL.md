---
name: rsi-batch-log-parser
description: Stage-1 L0 parser designed to compose directly with rsi-tabular-normalizer. Use as stage 1 of a composite workflow to parse batches of semi-structured log lines into normalized row dicts.
license: MIT
metadata:
  version: "1.0.0"
  level: "L0"
  kind: "code"
  domain: "workflow_composition"
---

# RSI Batch Log Line Parser

## Purpose
Parse a batch of semi-structured log lines into typed row dictionaries for downstream aggregation.

## When to Use
Use as stage 1 of a composite workflow to parse batches of semi-structured log lines into normalized row dicts.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-batch-log-parser/skill.json
```

## Contract Summary
- **Level**: `L0` | **Kind**: `code` | **Domain**: `workflow_composition`
- **Input Schema**: `{"type": "object", "required": ["records"], "properties": {"records": {"type": "array"}}}`
- **Output Schema**: `{"type": "object", "required": ["rows"], "properties": {"rows": {"type": "array"}}}`
- **Embedded Unit Tests**: `1`
