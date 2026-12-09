# RSI-Skills v1.2.0 — Complete 47-Skill Research Library Catalog (`skills_library/`)

All **47 orthogonal skills** ship in dual format (`SKILL.md` for [agentskills.io](https://agentskills.io/specification) clients + `skill.json` for `rsi-skills`), spanning **L0–L3** and all 4 skill kinds (`code`, `declarative`, `model_invocation`, `composite`).

## Quick Load Into RSI-Skills
```bash
rsi-skills load-library --library-dir skills_library --storage-dir .rsi_skills_state
rsi-skills inspect --storage-dir .rsi_skills_state
```

## Complete 47-Skill Matrix (L0–L3)

| Level | Skill ID | Kind | Domain | Unit Tests | Purpose |
| :---: | :--- | :---: | :--- | :---: | :--- |
| **L0** | `rsi-batch-log-parser` | `code` | `workflow_composition` | 1 | Parse a batch of semi-structured log lines into typed row dictionaries for downstream aggregation. |
| **L0** | `rsi-code-safety-auditor` | `code` | `security_audit` | 2 | Statically inspect Python code strings for risky calls/imports and measure non-empty LOC complexity. |
| **L0** | `rsi-interval-merger` | `code` | `algorithmic_repair` | 2 | Merge unsorted, overlapping, touching, negative, or empty numeric intervals. |
| **L0** | `rsi-json-contract-validator` | `code` | `verification` | 2 | Validate payload dictionaries against required keys and expected primitive types. |
| **L0** | `rsi-kv-record-extractor` | `code` | `structured_extraction` | 2 | Parse semicolon-delimited records with quoted values, multi-currency amounts ($, €, £), numbers, and booleans. |
| **L0** | `rsi-label-normalizer` | `declarative` | `data_transformation` | 1 | Normalize string labels via zero-exec declarative rules. |
| **L0** | `rsi-log-summary-pipeline` | `composite` | `workflow_composition` | 1 | End-to-end composite workflow parsing raw log records and producing deduplicated USD category totals. |
| **L0** | `rsi-prompt-injection-firewall` | `code` | `security_audit` | 2 | Scan untrusted trace text or external documents for prompt-injection directives and secret-exfiltration attempts and return sanitized output. |
| **L0** | `rsi-tabular-normalizer` | `code` | `data_transformation` | 1 | Deduplicate rows by ID, filter nulls, normalize units (cents, usd, k_usd, m_usd) to USD, and aggregate by category. |
| **L0** | `rsi-text-slugifier` | `code` | `text_normalization` | 1 | Convert arbitrary noisy text into clean lowercase hyphenated URL-safe slugs. |
| **L1** | `rsi-adversarial-edge-case-proposer` | `model_invocation` | `verification` | 0 | Red-team an active skill by proposing tricky OOD boundary test cases quarantined for human/policy review before benchmark versioning. |
| **L1** | `rsi-autoguide-context-matcher` | `code` | `skill_retrieval` | 1 | Match current task/state keywords against IF-context-THEN-guideline rules distilled from offline trajectories. |
| **L1** | `rsi-benchmark-leakage-detector` | `code` | `evaluation_integrity` | 2 | Detect exact duplicates and high token-Jaccard near-duplicates between dev and held_out task splits. |
| **L1** | `rsi-contrastive-insight-extractor` | `code` | `skill_improvement` | 1 | Compare passing vs. failing execution traces to isolate input keys/tags disproportionately associated with failure. |
| **L1** | `rsi-critic-tool-verifier` | `model_invocation` | `verification` | 0 | Execute CRITIC's Verify -> Correct -> Verify cycle using external tool/interpreter feedback rather than blind LLM self-critique. |
| **L1** | `rsi-diagnose-and-audit-pipeline` | `composite` | `skill_improvement` | 1 | Composite L1 workflow pairing trace failure clustering with static candidate safety & complexity auditing. |
| **L1** | `rsi-evolutionary-crossover-synthesizer` | `model_invocation` | `skill_improvement` | 0 | Recombine complementary strengths of two Pareto-elite parent skills into a unified hybrid candidate. |
| **L1** | `rsi-failure-trace-diagnoser` | `code` | `skill_improvement` | 1 | Cluster failed execution traces by error signature and output-key mismatch to produce ranked L1 repair hypotheses. |
| **L1** | `rsi-ladder-problem-decomposer` | `model_invocation` | `curriculum_generation` | 0 | Recursively decompose an unsolved hard task into a difficulty-graded ladder of progressively simpler verifiable sub-problems. |
| **L1** | `rsi-live-runtime-tool-forger` | `model_invocation` | `skill_generation` | 0 | Forge a minimal, sandbox-safe reusable Python helper skill on the fly when an agent hits repeated runtime friction. |
| **L1** | `rsi-paired-bootstrap-significance` | `code` | `statistical_evaluation` | 2 | Compute exact discordant-pair McNemar chi-square statistic and win/loss delta between baseline and candidate binary outcomes. |
| **L1** | `rsi-red-green-tdd-improver` | `model_invocation` | `skill_improvement` | 0 | Generate minimal, regression-safe candidate code patches from failing traces using Red-Green TDD discipline. |
| **L1** | `rsi-regression-gate-auditor` | `code` | `verification` | 2 | Enforce independent acceptance gating across dev delta, zero-regression ceiling, and held-out non-degradation. |
| **L1** | `rsi-rest-em-verifier-filter` | `code` | `self_training` | 2 | Filter self-generated trajectories using strict binary verifier outcomes and verifier precision threshold before lesson/dataset distillation. |
| **L1** | `rsi-self-play-curriculum-proposer` | `code` | `curriculum_generation` | 1 | Rank candidate training tasks by Absolute Zero learnability reward R = 4*p*(1-p), prioritizing frontier tasks near 50% solve rate. |
| **L1** | `rsi-specification-gaming-detector` | `code` | `evaluation_integrity` | 2 | Flag candidate code that appears to hardcode dev lookup tables or input-specific branches (reward hacking / overfitting). |
| **L1** | `rsi-textual-gradient-optimizer` | `model_invocation` | `skill_improvement` | 0 | Compute natural-language loss gradients ('textual gradients') and apply one minimal variable update step to a skill. |
| **L2** | `rsi-catastrophic-forgetting-tracker` | `code` | `continual_learning` | 2 | Compute continual-learning Backward Transfer (BWT) and worst-domain forgetting across skill evolution generations. |
| **L2** | `rsi-cost-pareto-router` | `code` | `model_routing` | 1 | Route each incoming task to a zero-cost verified code skill if reliable, else to the lowest-cost model meeting the reliability floor within USD budget. |
| **L2** | `rsi-dream-replay-policy-evaluator` | `code` | `meta_optimization` | 1 | Score candidate L2 policies offline by replaying historical discovery traces (measuring win-rate lift and cost reduction without live rollouts). |
| **L2** | `rsi-episodic-memory-pruner` | `code` | `memory_governance` | 1 | Bound episodic trace storage by evicting redundant passing traces while retaining high-surprise failures and recent successes. |
| **L2** | `rsi-godel-self-inspector` | `model_invocation` | `meta_optimization` | 0 | Execute bounded self-referential inspection (self_inspect -> interact -> self_update -> continue_improve) against immutable external utility. |
| **L2** | `rsi-island-population-router` | `code` | `meta_optimization` | 1 | Manage isolated evolutionary skill islands, migrate top elites across islands, and flag stagnant islands for reset. |
| **L2** | `rsi-lats-mcts-uct-selector` | `code` | `tree_search` | 1 | Rank candidate skill-evolution branches using LATS Upper Confidence Bound for Trees (UCT = value + c * sqrt(ln(N) / n_i)). |
| **L2** | `rsi-map-elites-archive` | `code` | `meta_optimization` | 1 | Partition candidate skills into behavioral descriptor cells (complexity x cost) and retain the highest-fitness elite per cell. |
| **L2** | `rsi-novelty-behavioral-scorer` | `code` | `open_ended_evolution` | 2 | Compute k-NN Hamming behavioral novelty of candidate pass/fail bitvectors against the archive to protect stepping stones. |
| **L2** | `rsi-pareto-frontier-selector` | `code` | `meta_optimization` | 1 | Compute the exact non-dominated Pareto frontier over (accuracy maximize, regression minimize, complexity minimize, cost minimize). |
| **L2** | `rsi-pareto-meta-policy` | `declarative` | `meta_optimization` | 0 | Configure L1 improvement to escape epistatic fitness valleys via joint multi-defect synthesis, Pareto selection, and lesson reuse. |
| **L2** | `rsi-poet-minimal-criterion-filter` | `code` | `open_ended_evolution` | 1 | Admit newly proposed tasks only if they satisfy POET's Minimal Criterion (neither trivially solved nor impossible) and identify cross-niche skill transfers. |
| **L2** | `rsi-promptbreeder-mutator` | `model_invocation` | `meta_optimization` | 0 | Jointly evolve both task-skill prompts AND the mutation-prompts used to improve future task skills. |
| **L2** | `rsi-seal-self-edit-synthesizer` | `model_invocation` | `self_adaptation` | 0 | Restructure new domain evidence into self-edit directives (synthetic verified examples + update hyperparameters) for lasting adaptation. |
| **L2** | `rsi-skill-dedup-and-merger` | `code` | `library_governance` | 1 | Detect redundant skills sharing identical domain and high tag/contract Jaccard similarity, recommending which dominated skill to retire. |
| **L2** | `rsi-skilldag-topological-scheduler` | `code` | `skill_composition` | 2 | Compute a valid Kahn topological execution order for a typed skill dependency DAG and detect circular dependencies. |
| **L2** | `rsi-thompson-sampling-allocator` | `code` | `compute_allocation` | 1 | Allocate the next evolution compute budget across domains/skills using deterministic UCB1 scoring over historical gain per unit cost. |
| **L3** | `rsi-evolutionary-archive-search` | `declarative` | `recursive_meta_optimization` | 0 | Govern how L2 meta-skill populations mutate, cross over, and stop under strict depth, wall-time, and USD bounds. |
| **L3** | `rsi-godel-expected-utility-gate` | `code` | `recursive_meta_optimization` | 2 | Enforce Schmidhuber's formal switch condition: E[U(candidate)] - uncertainty_margin > E[U(current)] + switch_cost. |
| **L3** | `rsi-stopping-convergence-detector` | `code` | `recursive_meta_optimization` | 2 | Inspect multi-generation utility, budget, depth, and plateau history to decide CONTINUE vs STOP vs ROLLBACK. |
