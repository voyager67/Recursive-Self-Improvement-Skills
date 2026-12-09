---
name: rsi-specification-gaming-detector
description: L1 static heuristic detector for hardcoded lookup-table overfitting in generated code skills. Use in candidate review to reject skills that memorize dev inputs via hardcoded lookup tables instead of general logic.
license: MIT
metadata:
  version: "1.0.0"
  level: "L1"
  kind: "code"
  domain: "evaluation_integrity"
  reference: "Specification Gaming & Reward Hacking Analysis in Self-Improving Agents"
---

# RSI Specification Gaming Detector (L1)

## Research & Engineering Basis
Specification Gaming & Reward Hacking Analysis in Self-Improving Agents

## Purpose
Flag candidate code that appears to hardcode dev lookup tables or input-specific branches (reward hacking / overfitting).

## When to Use
Use in candidate review to reject skills that memorize dev inputs via hardcoded lookup tables instead of general logic.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-specification-gaming-detector/skill.json
```

## Contract Summary
- **Level**: `L1` | **Kind**: `code` | **Domain**: `evaluation_integrity`
- **Input Schema**: `{"type": "object", "required": ["code"]}`
- **Output Schema**: `{"type": "object", "required": ["flagged", "hardcoded_branch_count", "reason"]}`
- **Embedded Unit Tests**: `2`
