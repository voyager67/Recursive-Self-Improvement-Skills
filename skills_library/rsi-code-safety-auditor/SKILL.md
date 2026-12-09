---
name: rsi-code-safety-auditor
description: L0 pre-flight security & complexity checker inspired by DGM/STOP safety controls. Use to pre-screen generated Python skill code for dangerous imports/calls and LOC complexity bloat.
license: MIT
metadata:
  version: "1.0.0"
  level: "L0"
  kind: "code"
  domain: "security_audit"
---

# RSI Code Safety and Complexity Auditor

## Purpose
Statically inspect Python code strings for risky calls/imports and measure non-empty LOC complexity.

## When to Use
Use to pre-screen generated Python skill code for dangerous imports/calls and LOC complexity bloat.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-code-safety-auditor/skill.json
```

## Contract Summary
- **Level**: `L0` | **Kind**: `code` | **Domain**: `security_audit`
- **Input Schema**: `{"type": "object", "required": ["code"], "properties": {"code": {"type": "string"}}}`
- **Output Schema**: `{"type": "object", "required": ["safe", "findings", "loc"]}`
- **Embedded Unit Tests**: `2`
