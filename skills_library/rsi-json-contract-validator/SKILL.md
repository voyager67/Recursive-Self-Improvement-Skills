---
name: rsi-json-contract-validator
description: Lightweight L0 contract checker inspired by DSPy typed signatures. Use before invoking downstream tools or skills to enforce required input/output contract fields.
license: MIT
metadata:
  version: "1.0.0"
  level: "L0"
  kind: "code"
  domain: "verification"
---

# RSI JSON Contract Validator

## Purpose
Validate payload dictionaries against required keys and expected primitive types.

## When to Use
Use before invoking downstream tools or skills to enforce required input/output contract fields.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-json-contract-validator/skill.json
```

## Contract Summary
- **Level**: `L0` | **Kind**: `code` | **Domain**: `verification`
- **Input Schema**: `{"type": "object", "required": ["payload", "required_keys"]}`
- **Output Schema**: `{"type": "object", "required": ["valid", "missing_keys"]}`
- **Embedded Unit Tests**: `2`
