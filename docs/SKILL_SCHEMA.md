# Formal Skill Schema & Authoring Guide

`SkillSpec` (`src/rsi_skills/skills/schema.py`) defines a strict, machine-readable JSON representation for skills. You can export the live JSON Schema at any time via:

```bash
PYTHONPATH=src python3 -m rsi_skills.cli schema
```

---

## 1. Core Fields

| Field Group | Fields | Purpose |
| :--- | :--- | :--- |
| **Identity** | `skill_id`, `name`, `version` (SemVer), `kind`, `level` (`L0`–`L3`), `status`, `domain`, `tags` | Unique versioned addressing and discovery |
| **Contracts** | `input_schema`, `output_schema`, `preconditions`, `expected_capability` | Runtime JSON Schema validation before and after execution |
| **Payload** | `code` \| `declarative_rules` \| `prompt_template` \| `composite_steps` | Kind-specific implementation (validated by root validator) |
| **Security & Limits** | `permissions` (`PermissionSet`), `resource_limits` (`ResourceLimits`) | Least-privilege imports, no host/network access by default, CPU/RAM/timeout caps |
| **Verification** | `test_suite` (`list[SkillTestCase]`), `evaluation_metrics` | Embedded deterministic unit tests |
| **Lineage & Rollback** | `parent_skill_id`, `parent_version`, `derived_from`, `rollback_version`, `generation`, `author`, `generator`, `creation_rationale` | Full provenance chain and one-step rollback |
| **Telemetry** | `performance_history`, `known_limitations`, `compatibility` | Historical scores per split/model and known failure modes |

---

## 2. The Four Supported Skill Paradigms

### 2.1 `code` Skill (Sandboxed Executable Python)
Defines `def run(inputs: dict) -> dict`. Executed in an isolated subprocess with AST static checking and OS resource limits. Best for deterministic parsing, transformation, algorithmic logic, and zero-token-cost reuse.

```json
{
  "skill_id": "skill_interval_merger",
  "name": "Interval Merger",
  "version": "0.1.0",
  "kind": "code",
  "level": "L0",
  "status": "active",
  "domain": "algorithmic_repair",
  "purpose": "Merge overlapping numeric intervals.",
  "description": "Sorts and merges overlapping or touching [start, end] pairs.",
  "input_schema": {"type": "object", "required": ["intervals"]},
  "output_schema": {"type": "object", "required": ["merged"]},
  "code": "def run(inputs):\n    ivs = sorted(inputs.get('intervals', []))\n    if not ivs: return {'merged': []}\n    out = [list(ivs[0])]\n    for s, e in ivs[1:]:\n        if s <= out[-1][1]: out[-1][1] = max(out[-1][1], e)\n        else: out.append([s, e])\n    return {'merged': out}\n"
}
```

### 2.2 `declarative` Skill (Structured Rule Specification)
Interpreted deterministically without `exec()`. Used for lightweight data normalization rules and **L2 MetaSkillPolicy** configurations.

```json
{
  "skill_id": "skill_label_normalizer",
  "name": "Label Normalizer",
  "version": "0.1.0",
  "kind": "declarative",
  "level": "L0",
  "status": "active",
  "domain": "data_transformation",
  "purpose": "Normalize string labels.",
  "description": "Strips whitespace and lowercases labels.",
  "declarative_rules": {
    "field_transforms": {"label": {"source": "label", "ops": ["strip", "lower"]}}
  }
}
```

### 2.3 `model_invocation` Skill (Typed Model Contract)
Invokes a configured `ModelConnector` with prompt-injection-sanitized inputs and JSON Schema output validation.

### 2.4 `composite` Skill (DAG Composition of Child Skills)
Chains two or more registered skills via `composite_steps` with dot-path `input_mapping` (`inputs.<field>` or `steps.<step_id>.<field>`). Automatically benefits when child skills are upgraded in `SkillRegistry`.

---

## 3. Registry & Lifecycle Best Practices

1. **Never mutate an existing version**: `SkillRegistry.register()` rejects overwriting an existing `skill_id@version` by default. Always bump SemVer (`next_patch_version()` or `next_minor_version()`).
2. **Deduplicate before creation**: Call `registry.find_duplicate(candidate)` to detect exact payload hashes or high lexical overlap before registering new skills.
3. **Separate candidate and production**: New skills start as `draft` or `candidate` and cannot enter `active` without `verified_sandbox=True` and `verified_regression=True`.
4. **Always preserve rollback**: `registry.activate()` automatically links `rollback_version` to the superseded `active` version; `registry.rollback(skill_id)` restores it atomically.
