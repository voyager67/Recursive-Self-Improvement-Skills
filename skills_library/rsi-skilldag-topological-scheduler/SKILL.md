---
name: rsi-skilldag-topological-scheduler
description: L2 typed skill graph scheduler derived from SkillDAG (Bai et al., arXiv:2606.03056, Jun 2026). Use before composing multi-skill DAGs to guarantee acyclic execution order and safe dependency resolution.
license: MIT
metadata:
  version: "1.0.0"
  level: "L2"
  kind: "code"
  domain: "skill_composition"
  academic_paper: "SkillDAG: Self-Evolving Typed Skill Graphs for LLM Skill Selection at Scale (Bai et al., arXiv:2606.03056)"
---

# RSI SkillDAG Typed Skill Graph Scheduler (L2)

## Academic Paper Basis
SkillDAG: Self-Evolving Typed Skill Graphs for LLM Skill Selection at Scale (Bai et al., arXiv:2606.03056)

## Purpose
Compute a valid Kahn topological execution order for a typed skill dependency DAG and detect circular dependencies.

## When to Use
Use before composing multi-skill DAGs to guarantee acyclic execution order and safe dependency resolution.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-skilldag-topological-scheduler/skill.json
```

## Contract Summary
- **Level**: `L2` | **Kind**: `code` | **Domain**: `skill_composition`
- **Input Schema**: `{"type": "object", "required": ["edges"]}`
- **Output Schema**: `{"type": "object", "required": ["valid_dag", "execution_order"]}`
- **Embedded Unit Tests**: `2`
