---
name: rsi-promptbreeder-mutator
description: L2 self-referential mutation skill inspired by DeepMind Promptbreeder (arXiv:2309.16797). Use in L2 meta-evolution when static mutation prompts stop producing stronger task-skill candidates.
license: MIT
metadata:
  version: "1.0.0"
  level: "L2"
  kind: "model_invocation"
  domain: "meta_optimization"
  research_basis: "Promptbreeder: Self-Referential Self-Improvement Via Prompt Evolution (DeepMind, arXiv:2309.16797)"
---

# RSI Promptbreeder Self-Referential Mutator (L2)

## Research Inspiration
Promptbreeder: Self-Referential Self-Improvement Via Prompt Evolution (DeepMind, arXiv:2309.16797)

## Purpose
Jointly evolve both task-skill prompts AND the mutation-prompts used to improve future task skills.

## When to Use
Use in L2 meta-evolution when static mutation prompts stop producing stronger task-skill candidates.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-promptbreeder-mutator/skill.json
```

## Contract Summary
- **Level**: `L2` | **Kind**: `model_invocation` | **Domain**: `meta_optimization`
- **Input Schema**: `{"type": "object", "required": ["task_prompt", "mutation_prompt", "fitness_history"]}`
- **Output Schema**: `{"type": "object", "required": ["next_task_prompt", "next_mutation_prompt"]}`
- **Embedded Unit Tests**: `0`
