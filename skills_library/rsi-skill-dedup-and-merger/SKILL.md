---
name: rsi-skill-dedup-and-merger
description: L2 skill-library self-organization skill preventing unbounded library bloat and retrieval collisions. Use periodically to keep the active skill library compact and prevent retrieval collisions between overlapping skills.
license: MIT
metadata:
  version: "1.0.0"
  level: "L2"
  kind: "code"
  domain: "library_governance"
  reference: "Skill Library Self-Organization & Pareto Consolidation"
---

# RSI Skill Deduplication and Consolidation Analyzer (L2)

## Research & Engineering Basis
Skill Library Self-Organization & Pareto Consolidation

## Purpose
Detect redundant skills sharing identical domain and high tag/contract Jaccard similarity, recommending which dominated skill to retire.

## When to Use
Use periodically to keep the active skill library compact and prevent retrieval collisions between overlapping skills.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-skill-dedup-and-merger/skill.json
```

## Contract Summary
- **Level**: `L2` | **Kind**: `code` | **Domain**: `library_governance`
- **Input Schema**: `{"type": "object", "required": ["skills"]}`
- **Output Schema**: `{"type": "object", "required": ["retire_ids", "keep_ids"]}`
- **Embedded Unit Tests**: `1`
