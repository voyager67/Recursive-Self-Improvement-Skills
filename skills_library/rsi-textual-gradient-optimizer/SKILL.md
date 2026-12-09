---
name: rsi-textual-gradient-optimizer
description: L1 textual backpropagation skill inspired by TextGrad (Stanford, Nature / arXiv:2406.07496). Use with live LLMs to perform principled textual backpropagation over skill prompts or code snippets.
license: MIT
metadata:
  version: "1.0.0"
  level: "L1"
  kind: "model_invocation"
  domain: "skill_improvement"
  research_basis: "TextGrad: Automatic 'Differentiation' via Text (Nature / arXiv:2406.07496)"
---

# RSI Textual Gradient Optimizer (L1)

## Research Inspiration
TextGrad: Automatic 'Differentiation' via Text (Nature / arXiv:2406.07496)

## Purpose
Compute natural-language loss gradients ('textual gradients') and apply one minimal variable update step to a skill.

## When to Use
Use with live LLMs to perform principled textual backpropagation over skill prompts or code snippets.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-textual-gradient-optimizer/skill.json
```

## Contract Summary
- **Level**: `L1` | **Kind**: `model_invocation` | **Domain**: `skill_improvement`
- **Input Schema**: `{"type": "object", "required": ["variable_text", "loss_feedback"]}`
- **Output Schema**: `{"type": "object", "required": ["textual_gradient", "updated_variable"]}`
- **Embedded Unit Tests**: `0`
