---
name: rsi-lats-mcts-uct-selector
description: L2 tree-search branch selector derived from LATS (ICML 2024, arXiv:2310.04406). Use in L2/L3 skill-evolution tree search to balance exploitation of high-scoring branches with exploration of under-visited stepping stones.
license: MIT
metadata:
  version: "1.0.0"
  level: "L2"
  kind: "code"
  domain: "tree_search"
  academic_paper: "LATS: Language Agent Tree Search (Zhou et al., ICML 2024, arXiv:2310.04406)"
---

# RSI LATS Monte Carlo Tree Search UCT Selector (L2)

## Academic Paper Basis
LATS: Language Agent Tree Search (Zhou et al., ICML 2024, arXiv:2310.04406)

## Purpose
Rank candidate skill-evolution branches using LATS Upper Confidence Bound for Trees (UCT = value + c * sqrt(ln(N) / n_i)).

## When to Use
Use in L2/L3 skill-evolution tree search to balance exploitation of high-scoring branches with exploration of under-visited stepping stones.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-lats-mcts-uct-selector/skill.json
```

## Contract Summary
- **Level**: `L2` | **Kind**: `code` | **Domain**: `tree_search`
- **Input Schema**: `{"type": "object", "required": ["nodes", "parent_visits"]}`
- **Output Schema**: `{"type": "object", "required": ["selected_node_id", "ranked_uct"]}`
- **Embedded Unit Tests**: `1`
