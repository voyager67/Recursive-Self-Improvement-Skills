---
name: rsi-novelty-behavioral-scorer
description: L2 behavioral novelty scorer inspired by Lehman & Stanley Novelty Search and OMNI (ICLR 2024). Use to reward candidates solving previously unsolved task subsets even when their aggregate accuracy ties existing archive members.
license: MIT
metadata:
  version: "1.0.0"
  level: "L2"
  kind: "code"
  domain: "open_ended_evolution"
  reference: "Novelty Search (Lehman & Stanley, 2011) & OMNI (Zhang et al., ICLR 2024)"
---

# RSI Behavioral Novelty Scorer (L2)

## Research & Engineering Basis
Novelty Search (Lehman & Stanley, 2011) & OMNI (Zhang et al., ICLR 2024)

## Purpose
Compute k-NN Hamming behavioral novelty of candidate pass/fail bitvectors against the archive to protect stepping stones.

## When to Use
Use to reward candidates solving previously unsolved task subsets even when their aggregate accuracy ties existing archive members.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-novelty-behavioral-scorer/skill.json
```

## Contract Summary
- **Level**: `L2` | **Kind**: `code` | **Domain**: `open_ended_evolution`
- **Input Schema**: `{"type": "object", "required": ["candidate_vector", "archive_vectors"]}`
- **Output Schema**: `{"type": "object", "required": ["novelty_score", "is_novel"]}`
- **Embedded Unit Tests**: `2`
