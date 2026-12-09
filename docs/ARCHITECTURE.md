# System Architecture — RSI-Skills

## 1. Design Principle

The organizing center of `rsi-skills` is the **recursively evolving, contract-verified skill architecture**. Model connectors, registries, execution sandboxes, memory stores, and experiment trackers exist solely to support safe, measurable skill discovery, execution, evaluation, and bounded recursive improvement.

---

## 2. High-Level System Architecture

```mermaid
flowchart TD
    Task["Incoming Task / Benchmark Split"] --> Reg["SkillRegistry (Versioned JSON Store)"]
    Reg --> Exec["ExecutionEngine (Contract Validator)"]
    Exec -->|code| SB["SandboxExecutor (AST + Subprocess + rlimit)"]
    Exec -->|declarative| Decl["Deterministic Rule Interpreter"]
    Exec -->|model_invocation| Conn["ModelConnector (Fable 5.2 / Astra / Fixture)"]
    Exec -->|composite| Exec

    Exec --> Eval["Immutable EvaluationEngine (Dev / Regression / Held-Out)"]
    Eval --> Mem["MemoryStore (Append-Only Traces + Audit Log + Lessons)"]

    Mem --> L1["L1 ImprovementEngine (Diagnose -> Hypothesize -> Synthesize)"]
    L2["L2 MetaSkillPolicy (Retrieval, Patch Breadth, Beam, Lessons)"] --> L1
    L3["L3 BoundedMetaOptimizer (Depth <= 2, Budget, Stopping Criteria)"] --> L2

    L1 -->|Candidate SkillSpec| Gate["Independent Gate (Sandbox + Unit Tests + Regression)"]
    Gate -->|PASS & Gain >= Threshold| Reg
    Gate -->|FAIL / Regression| Reject["Reject / Rollback (Logged to Audit)"]
```

---

## 3. Bounded L0–L3 Recursive Hierarchy

| Level | Component | Role | Concrete Implementation | Bounds & Safety Controls |
| :--- | :--- | :--- | :--- | :--- |
| **L0** | Task Skills | Solve domain tasks (`code`, `declarative`, `model_invocation`, `composite`) | `SkillSpec` (`level=L0`) executed via `ExecutionEngine` | JSON Schema I/O contracts, AST allowlist, subprocess `rlimit`, timeout |
| **L1** | Improvement Skills | Diagnose failure traces (ASI), formulate hypotheses, synthesize candidate skill revisions | `ImprovementEngine` (`src/rsi_skills/engine/improvement.py`) | Cannot modify evaluator/tests; candidates isolated as `status=candidate` |
| **L2** | Meta-Skills | Parameterize *how* L1 diagnoses, generates, selects, and reuses lessons | `MetaSkillPolicy` stored as versioned `level=L2` `SkillSpec` | Explicit bounded parameter ranges (`max_defects_per_patch`, `beam_width`, `complexity_penalty`) |
| **L3** | Recursive Optimization | Evaluate alternative L2 meta-skill strategies on a slower timescale and promote superior policies | `BoundedMetaOptimizer` (`src/rsi_skills/engine/meta.py`) | Hard `max_recursion_depth <= 2`, fixed USD/generation budgets, independent utility score, zero-regression gate |

---

## 4. Formal Skill Lifecycle

```mermaid
stateDiagram-v2
    [*] --> draft
    draft --> candidate: Schema & AST validation
    draft --> retired
    candidate --> active: Sandbox OK + Regression=0 + No human-approval block
    candidate --> retired: Rejected / Dominated
    candidate --> draft: Needs revision
    active --> deprecated: Superseded by newer version
    active --> rolled_back: Regression detected -> restore rollback_version
    active --> retired: Obsolete / Redundant
    deprecated --> active: Restored via rollback
    deprecated --> retired
    rolled_back --> retired
    rolled_back --> candidate
    retired --> [*]
```

---

## 5. Controlled Improvement Loop (Phase VI)

Every cycle executed by `RSIOrchestrator.evolve_skill` follows the strict 10-stage scientific protocol:

1. **OBSERVE**: Run unchanged baseline skill on `dev`, `regression`, and `held_out` splits.
2. **DIAGNOSE**: Extract Actionable Side Information (runtime exceptions, expected-vs-actual diffs) from `dev` failures only (never inspecting `held_out`!).
3. **HYPOTHESIZE**: Formulate an explicit, falsifiable defect-remediation hypothesis.
4. **GENERATE**: Produce bounded candidate `SkillSpec` versions governed by the active L2 `MetaSkillPolicy`.
5. **EXECUTE**: Run each candidate inside the hardened `SandboxExecutor` with secret-free env and `rlimit` caps.
6. **EVALUATE**: Score candidates using the immutable `EvaluationEngine` on embedded unit tests, `dev`, and `regression`.
7. **COMPARE**: Apply Pareto-aware objective (`dev_score - complexity_penalty * delta_complexity`) and strict regression gate (`regression_rate <= max_regression_rate`).
8. **ACCEPT / REJECT**: Promote only if sandbox + unit tests + regression gate pass AND marginal gain `>= min_marginal_gain`; otherwise reject and retain baseline.
9. **VERSION**: Persist accepted version immutably in `SkillRegistry`, deprecate prior active version with `rollback_version` pointer, and append a `CycleAuditRecord` + validated lesson to `MemoryStore`.
10. **REPEAT / STOP**: Halt automatically upon `dev_ceiling_reached`, `plateau_converged`, `budget_exhausted`, `max_generations_reached`, or `plateau_after_rejections`.
