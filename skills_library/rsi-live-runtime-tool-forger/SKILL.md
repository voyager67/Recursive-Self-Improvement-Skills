---
name: rsi-live-runtime-tool-forger
description: L1 on-the-fly tool-creation skill inspired by Live-SWE-agent (arXiv:2511.13646). Use when an agent encounters repeated manual parsing, search, or transformation friction during live execution and should forge a reusable tool.
license: MIT
metadata:
  version: "1.0.0"
  level: "L1"
  kind: "model_invocation"
  domain: "skill_generation"
  research_basis: "Live-SWE-agent: Can Software Engineering Agents Self-Evolve on the Fly? (arXiv:2511.13646)"
---

# RSI Live Runtime Tool Forger (L1)

## Research Inspiration
Live-SWE-agent: Can Software Engineering Agents Self-Evolve on the Fly? (arXiv:2511.13646)

## Purpose
Forge a minimal, sandbox-safe reusable Python helper skill on the fly when an agent hits repeated runtime friction.

## When to Use
Use when an agent encounters repeated manual parsing, search, or transformation friction during live execution and should forge a reusable tool.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-live-runtime-tool-forger/skill.json
```

## Contract Summary
- **Level**: `L1` | **Kind**: `model_invocation` | **Domain**: `skill_generation`
- **Input Schema**: `{"type": "object", "required": ["friction_trace", "desired_contract"]}`
- **Output Schema**: `{"type": "object", "required": ["skill_id", "code", "unit_tests"]}`
- **Embedded Unit Tests**: `0`
