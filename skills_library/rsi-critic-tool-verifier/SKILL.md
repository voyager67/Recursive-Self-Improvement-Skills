---
name: rsi-critic-tool-verifier
description: L1 tool-grounded self-correction skill derived from CRITIC (Gou et al., ICLR 2024, arXiv:2305.11738). Use whenever external sandbox or verifier outputs are available to ground LLM self-correction and prevent hallucinated edits.
license: MIT
metadata:
  version: "1.0.0"
  level: "L1"
  kind: "model_invocation"
  domain: "verification"
  academic_paper: "CRITIC: Large Language Models Can Self-Correct with Tool-Interactive Critiquing (Gou et al., ICLR 2024, arXiv:2305.11738)"
---

# RSI CRITIC Tool-Interactive Self-Corrector (L1)

## Academic Paper Basis
CRITIC: Large Language Models Can Self-Correct with Tool-Interactive Critiquing (Gou et al., ICLR 2024, arXiv:2305.11738)

## Purpose
Execute CRITIC's Verify -> Correct -> Verify cycle using external tool/interpreter feedback rather than blind LLM self-critique.

## When to Use
Use whenever external sandbox or verifier outputs are available to ground LLM self-correction and prevent hallucinated edits.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-critic-tool-verifier/skill.json
```

## Contract Summary
- **Level**: `L1` | **Kind**: `model_invocation` | **Domain**: `verification`
- **Input Schema**: `{"type": "object", "required": ["initial_output", "tool_verification_feedback"]}`
- **Output Schema**: `{"type": "object", "required": ["is_correct", "corrected_output", "critique"]}`
- **Embedded Unit Tests**: `0`
