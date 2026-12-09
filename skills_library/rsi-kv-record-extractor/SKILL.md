---
name: rsi-kv-record-extractor
description: Deterministic L0 extraction skill handling quoted delimiters, negative multi-currency values, and type normalization. Use when extracting typed key-value fields from semi-structured log or invoice lines containing quoted delimiters or $, €, £ currency values.
license: MIT
metadata:
  version: "1.0.0"
  level: "L0"
  kind: "code"
  domain: "structured_extraction"
---

# RSI Key-Value Record Extractor

## Purpose
Parse semicolon-delimited records with quoted values, multi-currency amounts ($, €, £), numbers, and booleans.

## When to Use
Use when extracting typed key-value fields from semi-structured log or invoice lines containing quoted delimiters or $, €, £ currency values.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-kv-record-extractor/skill.json
```

## Contract Summary
- **Level**: `L0` | **Kind**: `code` | **Domain**: `structured_extraction`
- **Input Schema**: `{"type": "object", "required": ["text"], "properties": {"text": {"type": "string"}}}`
- **Output Schema**: `{"type": "object", "required": ["fields"], "properties": {"fields": {"type": "object"}}}`
- **Embedded Unit Tests**: `2`
