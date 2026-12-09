---
name: rsi-seal-self-edit-synthesizer
description: L2 self-edit directive synthesizer derived from SEAL: Self-Adapting Language Models (MIT, arXiv:2506.10943, Jun 2025). Use to synthesize structured self-edit directives from new domain evidence (for external skill distillation or future GPU LoRA fine-tuning).
license: MIT
metadata:
  version: "1.0.0"
  level: "L2"
  kind: "model_invocation"
  domain: "self_adaptation"
  academic_paper: "SEAL: Self-Adapting Language Models (Zweiger et al., MIT, arXiv:2506.10943)"
---

# RSI SEAL Self-Edit Directive Synthesizer (L2)

## Academic Paper Basis
SEAL: Self-Adapting Language Models (Zweiger et al., MIT, arXiv:2506.10943)

## Purpose
Restructure new domain evidence into self-edit directives (synthetic verified examples + update hyperparameters) for lasting adaptation.

## When to Use
Use to synthesize structured self-edit directives from new domain evidence (for external skill distillation or future GPU LoRA fine-tuning).

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-seal-self-edit-synthesizer/skill.json
```

## Contract Summary
- **Level**: `L2` | **Kind**: `model_invocation` | **Domain**: `self_adaptation`
- **Input Schema**: `{"type": "object", "required": ["new_domain_context", "current_gaps"]}`
- **Output Schema**: `{"type": "object", "required": ["self_edit_examples", "update_directives"]}`
- **Embedded Unit Tests**: `0`
