---
name: rsi-failure-trace-diagnoser
description: L1 improvement skill inspired by GEPA Actionable Side Information (ASI) and Reflexion. Use during L1 improvement cycles to distill raw failing execution traces into clustered root-cause hypotheses.
license: MIT
metadata:
  version: "1.0.0"
  level: "L1"
  kind: "code"
  domain: "skill_improvement"
---

# RSI Failure Trace Diagnoser (L1)

## Purpose
Cluster failed execution traces by error signature and output-key mismatch to produce ranked L1 repair hypotheses.

## When to Use
Use during L1 improvement cycles to distill raw failing execution traces into clustered root-cause hypotheses.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-failure-trace-diagnoser/skill.json
```

## Contract Summary
- **Level**: `L1` | **Kind**: `code` | **Domain**: `skill_improvement`
- **Input Schema**: `{"type": "object", "required": ["failures"], "properties": {"failures": {"type": "array"}}}`
- **Output Schema**: `{"type": "object", "required": ["failure_count", "top_clusters", "hypothesis"]}`
- **Embedded Unit Tests**: `1`
