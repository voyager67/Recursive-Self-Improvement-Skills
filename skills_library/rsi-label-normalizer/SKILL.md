---
name: rsi-label-normalizer
description: L0 declarative skill demonstrating safe rule-based execution without Python exec(). Use when deterministic label trimming and lowercasing is needed with zero code-execution surface.
license: MIT
metadata:
  version: "1.0.0"
  level: "L0"
  kind: "declarative"
  domain: "data_transformation"
---

# RSI Declarative Label Normalizer

## Purpose
Normalize string labels via zero-exec declarative rules.

## When to Use
Use when deterministic label trimming and lowercasing is needed with zero code-execution surface.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-label-normalizer/skill.json
```

## Contract Summary
- **Level**: `L0` | **Kind**: `declarative` | **Domain**: `data_transformation`
- **Input Schema**: `{"type": "object", "required": ["label"], "properties": {"label": {"type": "string"}}}`
- **Output Schema**: `{"type": "object", "required": ["label"], "properties": {"label": {"type": "string"}}}`
- **Embedded Unit Tests**: `1`
