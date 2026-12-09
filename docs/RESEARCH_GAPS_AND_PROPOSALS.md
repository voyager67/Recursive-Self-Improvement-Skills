# Phase II: Research Gaps, Proposals, Decision Matrix & Novelty Matrix

## 1. Investigation of Core Research Questions

| # | Research Question | Current State in Prior Work | Identified Gap | How `rsi-skills` Investigates It |
| :--- | :--- | :--- | :--- | :--- |
| RQ1 | Can generated skills reliably improve their own performance under independent tests? | DGM and AlphaEvolve validate against benchmarks; Voyager uses LLM self-verification. | Self-verification suffers from reward hacking; few systems enforce an immutable, separate evaluator per skill. | `EvaluationEngine` uses deterministic, immutable test suites separated from candidate generation (**E1, E2, E3**). |
| RQ2 | Can a skill improve the process that creates, evaluates, selects, or composes skills? | MetaSkill-Evolve (2026) evolves 5 prompt-level meta-roles; ADAS uses a fixed meta-agent. | Unexplored for typed executable+composite skills with formal contracts and rollback gates. | L2 meta-skills parameterize retrieval, hypothesis ranking, mutation operators, and composition thresholds (**E4**). |
| RQ3 | Can meta-skills optimize other meta-skills without unbounded or unstable recursion? | MetaSkill-Evolve uses two timescales; theoretical Gödel Machines lack practical bounds. | Little empirical study of explicit depth bounds, compute budgets, and plateau stopping criteria. | L3 `BoundedMetaOptimizer` enforces `max_recursion_depth`, budget caps, and convergence/regression stops (**E5, E8**). |
| RQ4 | Can the system preserve previous capabilities while evolving a skill? | Voyager avoids forgetting by appending; DGM keeps an archive. | Modifying an active skill in-place risks silent regressions on previously solved tasks. | Mandatory **regression suite gate** + immutable versioning + automatic rollback (**E8**). |
| RQ5 | Can it decide when to decompose, specialize, generalize, combine, replace, or retire a skill? | AWM and Voyager only append; libraries grow unbounded with redundant entries. | No automated lifecycle governance (redundancy detection, composition value-add check, retirement). | `SkillLifecycleManager` checks similarity before creation, measures composite lift over atomic parts, and retires dominated skills (**E2, E10**). |
| RQ6 | Can skills transfer between different models or model families? | Skill-MAS (2026) shows strategy transfer across 4 LLMs. | Executable code-backed skills should transfer even better than prompt skills, but compatibility metadata is rarely tracked. | `SkillSpec.compatibility` + cross-profile evaluation across `base-weak`, `fable-5.2-sim`, and `astra-sim` (**E6**). |
| RQ7 | Can improvements generalize to held-out tasks instead of overfitting a benchmark? | GEPA and MetaSkill-Evolve report held-out test sets; many coding-agent demos evaluate on dev sets. | Overfitting to dev failure traces is a primary failure mode of iterative refinement. | Strict 3-way split (`dev`, `regression`, `held_out`) enforced by `EvaluationEngine` (**E7**). |
| RQ8 | Can skill libraries self-organize to reduce redundancy and retrieval errors? | Voyager uses flat vector similarity; retrieval degrades as library size grows. | No domain/tag/contract pre-filtering or performance-weighted retrieval ranking. | `SkillRegistry` combines contract compatibility, domain tags, lexical/token similarity, and historical success rate (**E4, E10**). |
| RQ9 | Can recursive improvements converge, and what stopping criteria are appropriate? | Often stopped at arbitrary iteration counts. | Need multi-signal stopping: plateau window, regression spike, cost/budget exhaustion, or generalization drop. | `StoppingPolicy` monitors plateau patience, marginal gain threshold, regression ceiling, and budget (**E5, E8**). |
| RQ10 | What is the trade-off between performance gain, inference cost, latency, complexity, and reliability? | GEPA tracks metric calls; Skill-MAS reports cost-performance. | Rarely measured jointly with skill complexity (AST size/LOC) and amortized execution cost across reuse. | `ExperimentTracker` logs tokens, modeled USD cost, latency (ms), AST complexity, and cost-per-success (**E9**). |

---

## 2. Five Substantive Research Proposals

### Proposal P1: Contract-Verified Bounded Recursive Skill Evolution (CV-BRSE) — *SELECTED*
- **Problem**: Existing self-improving agents either evolve monolithic agent codebases without modularity/safety (DGM, ADAS) or evolve unstructured prompt files without executable verification, sandboxing, or lifecycle governance (MetaSkill-Evolve, AWM).
- **Related Work**: DGM (2025), MetaSkill-Evolve (2026), GEPA (2026), Voyager (2023), DSPy (2024).
- **Exact Gap**: No unified framework combines (1) typed multi-modal skills (`code`, `declarative`, `model_invocation`, `composite`) with formal I/O contracts and least-privilege sandboxing, (2) bounded L0–L3 two-timescale recursive meta-skill optimization, and (3) strict immutable dev/regression/held-out gating with automatic rollback.
- **Technical Mechanism**: Skills are first-class versioned artifacts (`SkillSpec`). An L1 improvement loop diagnoses structured failure traces (GEPA-style ASI) and proposes candidate mutations/compositions; an L2 meta-skill parameterizes retrieval, diagnosis, and mutation strategies; an L3 bounded optimizer evaluates alternative L2 policies on a slower timescale under hard depth/budget/regression bounds.
- **Algorithmic Design**: Two-timescale `OBSERVE -> DIAGNOSE -> HYPOTHESIZE -> GENERATE -> EXECUTE -> EVALUATE -> COMPARE -> ACCEPT/REJECT -> VERSION -> REPEAT` with Pareto-aware scoring (accuracy, regression safety, complexity, cost).
- **Feasibility & Compute**: High. Runs deterministically in local Python sandbox for full E1–E10 verification; seamlessly connects to Claude Fable 5.2 / GPT-6 Astra when credentials exist.
- **Experiments & Metrics**: Full E1–E10 across 4 domains (60 tasks, 3-way split).
- **Risks & Failure Modes**: Dev-set overfitting; meta-skill oscillation; sandbox escape attempts; skill bloat. Mitigated by held-out gates, two-timescale damping, AST+rlimit sandbox, and retirement policies.
- **Paper Contribution**: First formal empirical study of contract-verified, sandboxed, bounded L0–L3 skill evolution with complete ablations (E1–E10).

### Proposal P2: Pareto-Optimal Skill Library Compression & Self-Organization
- **Problem**: Lifelong skill libraries (Voyager, AWM) grow monotonically, causing retrieval collisions, stale duplicates, and rising context/maintenance costs.
- **Exact Gap**: Lack of principled merge/decompose/retire operators guided by Pareto frontier over coverage, retrieval precision, and complexity.
- **Mechanism**: Periodic library consolidation pass computing task-coverage overlap matrices, merging redundant skills, decomposing overly broad skills, and retiring Pareto-dominated versions.
- **Feasibility**: High; incorporated as a core lifecycle subsystem inside P1 rather than a standalone-only paper.

### Proposal P3: Cross-Model Skill Distillation & Portability Protocol
- **Problem**: Skills authored or evolved with a frontier model (e.g., Claude Fable 5.2) may fail when invoked by a smaller or different-family model (e.g., GPT-6 Astra or a local model) due to prompt sensitivity or tool-format assumptions.
- **Exact Gap**: Lack of model-compatibility metadata and executable-code distillation that decouples skill execution from model-specific prompt quirks.
- **Mechanism**: Compile validated procedural workflows into deterministic Python `code` skills whenever possible, attaching per-model compatibility scores and fallback adapters.
- **Feasibility**: High; directly tested via E6 (Cross-model transfer) inside P1.

### Proposal P4: Adversarial Verifier-Hardening Co-Evolution
- **Problem**: Generated skills can overfit weak test suites (specification gaming).
- **Exact Gap**: Fixed test suites miss edge cases, while letting the generator edit its own tests breaks evaluation integrity.
- **Mechanism**: An independent red-team test-proposer generates property-based edge cases that are quarantined for human/policy review before versioning the evaluation suite separately.
- **Feasibility**: Medium; deferred to future roadmap to preserve strict evaluator immutability in v0.1.0.

### Proposal P5: Hybrid Skill-to-Weight Parameter Adaptation (LoRA Distillation)
- **Problem**: External skill libraries add retrieval latency and prompt tokens; high-frequency validated skills could eventually be internalized into open-weights models.
- **Exact Gap**: Safe continual distillation of verified skill execution traces into LoRA adapters without catastrophic forgetting.
- **Mechanism**: Export verified `(input, skill_trace, output)` trajectories for offline LoRA/PEFT fine-tuning of open-weights models.
- **Feasibility**: Low in current CPU-only sandbox without GPU/weights; documented cleanly as an optional future research track (never conflated with hosted API calls).

---

## 3. Proposal Decision Matrix (Scale 1–5)

| Proposal | Research Relevance (20%) | Evidence of Gap (15%) | Technical Originality (20%) | Feasibility in Env (20%) | Measurable Outcomes (15%) | Cost & Extensibility (10%) | Weighted Score | Decision |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **P1: CV-BRSE (Core)** | 5 | 5 | 4 | 5 | 5 | 5 | **4.80** | **SELECTED (Primary)** |
| **P2: Library Compression** | 4 | 4 | 4 | 5 | 4 | 5 | **4.30** | **Integrated into P1** |
| **P3: Cross-Model Portability** | 5 | 4 | 4 | 4 | 5 | 4 | **4.35** | **Integrated into P1 (E6)** |
| **P4: Adversarial Verifier** | 4 | 4 | 4 | 3 | 4 | 3 | **3.70** | Deferred (Roadmap) |
| **P5: LoRA Weight Adaptation** | 4 | 3 | 3 | 1 | 4 | 2 | **2.85** | Deferred (Blocked: no GPU/weights) |

---

## 4. Conservative Novelty Matrix

| Claimed Contribution | Closest Prior Work | Concrete Difference | Conservative Claim Status |
| :--- | :--- | :--- | :--- |
| Multi-modal typed `SkillSpec` (`code`, `declarative`, `model_invocation`, `composite`) with formal contracts & permissions | Voyager (untyped JS code), DSPy (typed LM signatures), AWM (text workflows) | Unifies all 4 skill paradigms under one validated JSON schema with least-privilege permissions, lineage, and rollback references. | **Engineering & architectural integration** (validated via unit/schema/sandbox tests). |
| Bounded L0–L3 two-timescale recursive skill & meta-skill optimization with hard stopping criteria | MetaSkill-Evolve (2026, two-timescale prompt meta-skills), DGM (2025, whole-agent archive) | Applies two-timescale recursion to typed executable/composite skills with explicit depth caps, Pareto complexity-cost selection, and regression/held-out rollback gates. | **Research hypothesis** tested on local deterministic benchmarks (E4, E5, E8); frontier-LLM generalization remains **BLOCKED** pending live API runs. |
| Automated skill lifecycle governance (deduplication, composition lift check, deprecation, retirement) | Voyager / AWM (append-only libraries) | Measures whether composite skills outperform atomic components and retires Pareto-dominated skills. | **Demonstrated** in local benchmark suite (E2, E10). |
| Hardened subprocess + AST + `rlimit` skill sandbox with prompt-injection hygiene | DGM / ADAS (explicitly warn of untrusted code execution risks) | Enforces static AST import/builtin allowlisting, isolated temp dirs, OS resource limits, and secret-free subprocess environments. | **Implemented & verified** via adversarial sandbox security test suite. |
