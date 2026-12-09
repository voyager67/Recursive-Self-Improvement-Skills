---
name: rsi-prompt-injection-firewall
description: L0 deterministic security firewall shielding L1/L2 synthesis prompts from indirect prompt injection. Use before feeding untrusted external web pages, repo issues, or trace logs into LLM prompts.
license: MIT
metadata:
  version: "1.0.0"
  level: "L0"
  kind: "code"
  domain: "security_audit"
  reference: "Indirect Prompt-Injection Defense for Autonomous Coding & Self-Improving Agents"
---

# RSI Prompt-Injection and Exfiltration Firewall (L0)

## Research & Engineering Basis
Indirect Prompt-Injection Defense for Autonomous Coding & Self-Improving Agents

## Purpose
Scan untrusted trace text or external documents for prompt-injection directives and secret-exfiltration attempts and return sanitized output.

## When to Use
Use before feeding untrusted external web pages, repo issues, or trace logs into LLM prompts.

## Verification & Execution in RSI-Skills
```bash
rsi-skills verify skills_library/rsi-prompt-injection-firewall/skill.json
```

## Contract Summary
- **Level**: `L0` | **Kind**: `code` | **Domain**: `security_audit`
- **Input Schema**: `{"type": "object", "required": ["text"], "properties": {"text": {"type": "string"}}}`
- **Output Schema**: `{"type": "object", "required": ["safe", "matched_rules", "sanitized_text"]}`
- **Embedded Unit Tests**: `2`
