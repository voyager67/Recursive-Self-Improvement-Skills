# Changelog

## [1.2.0] - 2026-12-07

### Added
- **12 Orthogonal High-Leverage RSI Skills (Expanding `skills_library/` from 35 → 47 Verified Skills)**:
  - *Statistical & Evaluation Integrity*: `rsi-paired-bootstrap-significance`, `rsi-benchmark-leakage-detector`, `rsi-specification-gaming-detector`
  - *Continual Learning & Memory Governance*: `rsi-catastrophic-forgetting-tracker`, `rsi-skill-dedup-and-merger`, `rsi-episodic-memory-pruner`
  - *Compute Allocation, Novelty & Crossover*: `rsi-thompson-sampling-allocator`, `rsi-novelty-behavioral-scorer`, `rsi-evolutionary-crossover-synthesizer`
  - *Adversarial Safety & Cost Routing*: `rsi-adversarial-edge-case-proposer`, `rsi-prompt-injection-firewall`, `rsi-cost-pareto-router`
- Updated `skills_library/CATALOG.md` and `tests/test_skills_library.py` verifying all **47 dual-format skills** (**35/35 tests passing**).

## [1.1.0] - 2026-12-07

### Added
- **10 Pure Academic-Paper RSI Skills (Expanding `skills_library/` from 25 → 35 Verified Skills)**:
  - `rsi-lats-mcts-uct-selector` (L2 `code`, LATS ICML 2024)
  - `rsi-poet-minimal-criterion-filter` (L2 `code`, POET)
  - `rsi-skilldag-topological-scheduler` (L2 `code`, SkillDAG 2026)
  - `rsi-rest-em-verifier-filter` (L1 `code`, ReST-EM TMLR 2024 & Verifier-is-the-Curriculum 2026)
  - `rsi-godel-expected-utility-gate` (L3 `code`, Schmidhuber Gödel Machine)
  - `rsi-autoguide-context-matcher` (L1 `code`, AutoGuide NeurIPS 2024)
  - `rsi-dream-replay-policy-evaluator` (L2 `code`, Dream-RSI Sep 2026)
  - `rsi-ladder-problem-decomposer` (L1 `model_invocation`, LADDER Mar 2025)
  - `rsi-critic-tool-verifier` (L1 `model_invocation`, CRITIC ICLR 2024)
  - `rsi-seal-self-edit-synthesizer` (L2 `model_invocation`, SEAL MIT Jun 2025)
- Updated `docs/EVIDENCE_LEDGER.md`, `skills_library/CATALOG.md`, and `tests/test_skills_library.py` verifying all **35 skills** (**35/35 tests passing**).

## [1.0.0] - 2026-12-07

### Added
- **Complete 25-Skill Research-Grounded RSI Library (`skills_library/` + `skills_library/CATALOG.md`)**: Expanded from 13 to **25 verified dual-format (`SKILL.md` + `skill.json`) skills** across L0–L3 and all 4 skill kinds, converting proven mechanisms from **Gödel Agent, TextGrad, Promptbreeder, Absolute Zero Reasoner (AZR), SICA, Live-SWE-agent, ExpeL, CodeEvolve/OpenEvolve (MAP-Elites + Islands), FunSearch, Meta^n, GEPA, MetaSkill-Evolve, Darwin Gödel Machine, STOP, Voyager, Reflexion, DSPy, and `obra/superpowers`**.
- **Updated Evidence Ledger (`docs/EVIDENCE_LEDGER.md`)**: Added 9 newly verified frontier papers and open-source repositories with direct URLs and permissive license verification.
- **Full 25-Skill Verification (`tests/test_skills_library.py`)**: All 25 skills verified for `agentskills.io` compliance, AST safety, zero dependency cycles, embedded unit tests, and `rsi-skills load-library` CLI import (**35/35 tests passing**).

## [0.6.0] - 2026-12-07

### Added
- **Bundled 13-Skill Recursive Self-Improvement Library (`skills_library/`)**: 13 ready-to-use, verified skills covering all 4 recursive levels (`L0`, `L1`, `L2`, `L3`) and all 4 skill kinds (`code`, `declarative`, `model_invocation`, `composite`) in dual format:
  - `SKILL.md`: Compliant with the open `agentskills.io` specification (works directly with Claude Code, Codex, Cursor, Copilot, and Gemini/Antigravity CLI).
  - `skill.json`: Formal contract-verified `SkillSpec` with embedded unit tests verified by `SandboxExecutor` and `EvaluationEngine`.
- **CLI `rsi-skills load-library`**: Imports all 13 bundled skills into any `SkillRegistry` workspace in one command.
- **Library Verification Suite (`tests/test_skills_library.py`)**: Validates `agentskills.io` frontmatter, AST safety, dependency DAG integrity, embedded unit tests, and CLI loading (**35/35 tests passing**).

## [0.5.1] - 2026-12-07

### Fixed
- **Subprocess batching for code-skill evaluation (`SandboxExecutor.execute_code_batch` + `EvaluationEngine.evaluate_skill`)**: Evaluates multiple inputs for the same `SkillKind.CODE` skill inside a single isolated `python -I` subprocess (preserving identical AST checks, secret-free env, OS resource limits, JSON Schema validation, and per-item error isolation). Reduced `test_executable_l3_recursive_meta_cycle` from 204 to 45 subprocess spawns (`3.56s -> 1.06s`), `test_live_workflow_end_to_end_http_transport_contract` from 264 to 60 subprocess spawns (`4.90s -> 1.34s`), and the complete 33-test suite from `11.31s` to `3.80s`.
- **Documentation consistency**: Updated `README.md` (E1–E12, BibTeX `v0.5.1`), `docs/EXPERIMENTS.md` (E1–E12, 80-task / 5-domain `v2.0.0` benchmark), `docs/RESEARCH_REPORT.md` (`v0.5.1`, 80-task / 5-domain 30/20/30 split, E1–E12), and `RELEASE_HANDOFF.md` (`v0.5.1`, fixed 30-test vs. 33/33 test count inconsistency).

## [0.5.0] - 2026-12-07

### Fixed & Hardened
- **Robust Live LLM JSON Extraction (`extract_json_object`)**: Both `AnthropicConnector` and `OpenAIConnector` now parse JSON objects from raw JSON, markdown-fenced ` ```json ... ``` ` blocks, and prose-wrapped replies so live frontier models are never mis-scored for formatting fences.
- **Strict `skill_id` Path-Traversal Guard**: `SkillSpec` rejects `..`, `/`, and `\` in `skill_id` at schema validation time.
- **GitHub Actions CI Workflow (`.github/workflows/ci.yml`)**: Multi-OS (Ubuntu + Windows), multi-Python (3.10–3.12) CI running tests, wheel build, `ruff`, and `mypy`.
- Verified **33/33 tests** passing in clean-room ZIP extraction and built clean `rsi_skills-0.5.0-py3-none-any.whl`.

## [0.4.1] - 2026-12-07

### Fixed
- **Pydantic v2 compatibility bug in `SkillGenerator._generate_code_live()`**: Replaced `SkillSpec.__fields__["permissions"].default_factory()` with direct `PermissionSet()` instantiation so live code generation works cleanly on both Pydantic v1 and Pydantic v2.
- **Automatic OpenAI Responses API selection for `gpt-6` / `astra` models**: `OpenAIConnector` now automatically routes `gpt-6-astra` and `gpt-6.2-astra` to `/v1/responses` (while keeping `/v1/chat/completions` for legacy/local `openai_compat` models unless overridden).
- Updated `.env.example` default OpenAI model to `gpt-6.2-astra` and synced `docs/EXPERIMENTS.md` with E11–E12, 5-seed, and OOD stress results.
- Verified clean-room extraction from ZIP archive and passed **31/31 tests** with zero Pydantic v1-only calls outside `_compat.py`.

## [0.4.0] - 2026-12-07

### Added
- **Dedicated Live-Model Validation Runner (`experiments/run_live.py`)**: Strictly separated from offline deterministic fixtures; runs live provider preflight, raw live baseline, full live workflow (gap detection -> model-generated skill -> sandbox -> evaluation -> multi-generation refinement -> L2/L3 optimization -> independent critic), and live cross-model transfer (`claude-fable-5-2` <-> `gpt-6.2-astra`) writing to `experiments/results/live_models/live_validation_report.json`.
- **Shared Cross-Tree `RecursiveBudgetTracker` (`src/rsi_skills/config.py`)**: Propagates wall-clock deadlines (`max_wall_time_sec`), USD ceilings (`max_budget_usd`), and L2 trial caps (`max_l2_trials`) across the entire L3 -> L2 -> L1 execution tree.
- **CLI `rsi-skills live-check`**: Verifies live Anthropic/OpenAI credentials and endpoint connectivity without falling back to fixtures.
- **End-to-End HTTP Transport Contract & Budget Tests (`tests/test_live_workflow_and_budgets.py`)**: Expands test suite to **30/30 passing tests**.

### Fixed
- Updated `RELEASE_HANDOFF.md`, `README.md`, and `docs/EXPERIMENTS.md` to eliminate stale `v0.1.0`/`E1-E10` references.
- Renamed offline fixture output from `e1_to_e10_results.json` to `fixture_e1_to_e12_results.json` with explicit `report_type: "DETERMINISTIC_FIXTURE_BENCHMARK"` and `is_live_api: false`.
- Resolved long-running L3 unit test (`test_executable_l3_recursive_meta_cycle`) via bounded `max_l2_trials=5` and depth-1 unit scope while keeping full depth-2 execution in E11.

## [0.3.0] - 2026-12-06

### Added
- **Autonomous General Skill Generation (`src/rsi_skills/engine/generator.py`)**: `SkillGenerator` synthesizes complete, contract-verified `SkillSpec` artifacts (`code`, `declarative`, `model_invocation`, `composite`) from any discovered `CapabilityGap`, with automatic JSON Schema inference, auto-derived unit tests, live LLM AST/sandbox repair loop, and explicitly labeled `offline_general_fallback`.
- **Executable L2/L3 Bounded Recursive Meta-Optimization (`src/rsi_skills/engine/meta.py`)**: Dynamic archive-guided evolutionary mutation & crossover over L2 `MetaSkillPolicy` populations, plus executable `run_l3_meta_cycle()` comparing versioned L3 `MetaSearchStrategy` algorithms (`random_mutation` vs. `evolutionary_archive`) under hard depth and wall-time budgets with immutable `L3` audit records.
- **Generalized Gap Discovery & Auto-Composition (`src/rsi_skills/skills/library_ops.py`)**: Domain-agnostic `classify_structural_diff()` clustering, optional live-LLM root-cause diagnosis, schema-compatible `auto_discover_compositions()`, and `audit_library_health()`.
- **Agent Skills Portable Export (`SkillRegistry.export_agent_skill`)**: Exports `SKILL.md` (YAML frontmatter) + `skill.json` compatible with the `agentskills.io` specification.
- **OpenAI `gpt-6.2-astra` & Responses API Block Parsing (`openai_adapter.py`)**: Supports `output[].content[].text` in addition to `output_text` and Chat Completions.
- **5th Unseen Benchmark Domain (`text_normalization`, 80 total tasks)** + **E11 (L2 vs. L3 Recursive Meta-Optimization)** and **E12 (Autonomous Gap Discovery -> From-Scratch Generation -> Evolution)** in `experiments/run_all.py`.
- **27/27 Passing Tests** including `tests/test_v030_general_rsi.py`.

### Fixed
- Resolved circular import between `skills/library_ops.py` and `engine/generator.py` via `TYPE_CHECKING`.
- Added safe builtins `iter` and `next` to `SandboxExecutor` harness.
- Enforced `max_wall_time_sec` budget across the complete recursive loop in `RSIOrchestrator` and `BoundedMetaOptimizer`.

## [0.2.0] - 2026-12-06

### Fixed
- **Cross-platform Windows/macOS/Linux sandbox compatibility**: Made POSIX `resource` module optional in `sandbox/executor.py` and added platform-safe secret-free `_build_clean_env()` so Windows users do not hit `ModuleNotFoundError: No module named 'resource'`.
- **Built-in `.env` loading**: Added zero-dependency `load_dotenv_file()` in `config.py` so copying `.env.example` to `.env` works automatically without overwriting exported shell variables.

### Added
- `ModelRouter` (`src/rsi_skills/models/router.py`): capability/cost/latency/reliability routing, per-domain telemetry, and independent `generator`/`critic` role separation.
- `SkillLibraryManager` (`src/rsi_skills/skills/library_ops.py`): autonomous capability-gap detection from traces, DFS circular-dependency checks, composite value-add measurement, and duplicate library consolidation.
- Full CLI operational suite (`evolve`, `inspect`, `rollback`, `verify`) and runnable sample JSON skills in `examples/sample_skills/`.
- Research-rigor experiment additions: 5-seed reproducibility check, composite value-add measurement, independent critic review, and honest OOD stress failure boundary (`€`/`£`/`m_usd`) with automated gap re-detection.
- Expanded automated test suite to 22/22 passing tests + verified editable install (`rsi-skills` CLI binary).

## [0.1.0] - 2026-12-06

### Added
- Formal machine-readable `SkillSpec` schema (`code`, `declarative`, `model_invocation`, `composite`) with SemVer validation, I/O JSON schemas, least-privilege permissions, resource limits, lineage, and rollback metadata.
- Persistent versioned `SkillRegistry` and guarded `SkillLifecycleManager` supporting deduplication, retrieval, activation, deprecation, rollback, and retirement.
- Hardened `SandboxExecutor` with static AST allowlisting, subprocess `-I` isolation, secret-free environment, `RLIMIT_CPU`/`RLIMIT_AS`/`RLIMIT_FSIZE`, timeout enforcement, and prompt-injection sanitizer.
- Provider-agnostic `ModelConnector` with `AnthropicConnector` (`claude-fable-5-2`), `OpenAIConnector` (`gpt-6-astra` / OpenAI-compatible), and explicitly labeled `DeterministicFixtureConnector`.
- Immutable `EvaluationEngine`, append-only `MemoryStore`, L1 `ImprovementEngine`, L2 `MetaSkillPolicy`, L3 `BoundedMetaOptimizer`, and `RSIOrchestrator`.
- 64-task, 4-domain deterministic benchmark (`rsi-skills-core-bench` v1.0.0) with strict dev/regression/held-out separation and reproducible E1–E10 runner (`experiments/run_all.py`) with 3 generated figures.
- 17 automated unit, integration, contract, and adversarial security tests (`tests/`).
- Full research and engineering documentation (`docs/`, `README.md`, `RELEASE_HANDOFF.md`).
