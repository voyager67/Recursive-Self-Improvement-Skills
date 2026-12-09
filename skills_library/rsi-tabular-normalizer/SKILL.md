---
name: rsi-tabular-normalizer
description: Deterministic L0 tabular transformation skill with ID deduplication and multi-scale unit conversion. Use when cleaning, deduplicating, unit-normalizing (cents, usd, k_usd, m_usd), and aggregating tabular cost or metric rows.
license: MIT
metadata:
  version: "1.0.0"
  level: "L0"
  kind: "code"
  domain: "data_transformation"
---

# RSI Tabular Normalizer and Aggregator

## Purpose
Deduplicate rows by ID, filter nulls, normalize units (cents, usd, k_usd, m_usd) to USD, and aggregate by category.

## When to Use
Use when cleaning, deduplicating, unit-normalizing (cents, usd, k_usd, m_usd), and aggregating tabular cost or metric rows.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-tabular-normalizer/skill.json
```

## Contract Summary
- **Level**: `L0` | **Kind**: `code` | **Domain**: `data_transformation`
- **Input Schema**: `{"type": "object", "required": ["rows"], "properties": {"rows": {"type": "array"}}}`
- **Output Schema**: `{"type": "object", "required": ["totals", "count"]}`
- **Embedded Unit Tests**: `1`
