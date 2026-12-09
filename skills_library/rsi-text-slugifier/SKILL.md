---
name: rsi-text-slugifier
description: Deterministic L0 text normalization skill stripping punctuation, collapsing whitespace, and trimming hyphens. Use when generating safe skill IDs, URLs, branch names, or filenames from arbitrary titles.
license: MIT
metadata:
  version: "1.0.0"
  level: "L0"
  kind: "code"
  domain: "text_normalization"
---

# RSI Text Slugifier

## Purpose
Convert arbitrary noisy text into clean lowercase hyphenated URL-safe slugs.

## When to Use
Use when generating safe skill IDs, URLs, branch names, or filenames from arbitrary titles.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-text-slugifier/skill.json
```

## Contract Summary
- **Level**: `L0` | **Kind**: `code` | **Domain**: `text_normalization`
- **Input Schema**: `{"type": "object", "required": ["text"], "properties": {"text": {"type": "string"}}}`
- **Output Schema**: `{"type": "object", "required": ["slug"], "properties": {"slug": {"type": "string"}}}`
- **Embedded Unit Tests**: `1`
