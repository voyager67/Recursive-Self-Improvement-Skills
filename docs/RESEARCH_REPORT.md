# Contract-Verified Bounded Recursive Skill Evolution (RSI-Skills)

*Technical Report / Pre-Submission Manuscript Foundation — v1.2.0 (December 2026)*  
*Note: This report has not undergone external peer review. All live frontier-LLM API experiments (Claude Fable 5.2, GPT-6 Astra) remain BLOCKED pending credentials and network access; empirical results reported here are from reproducible local deterministic benchmark runs.*

---

## Abstract

Self-improving LLM agent systems have demonstrated substantial benchmark gains through whole-agent code evolution (Darwin Gödel Machine), evaluator-guided algorithm search (AlphaEvolve), reflective prompt optimization (GEPA), and two-timescale meta-skill evolution (MetaSkill-Evolve). However, existing systems rarely unify formal typed skill contracts, least-privilege execution sandboxing, lifecycle governance (versioning, deduplication, composition, rollback, retirement), and bounded recursive meta-optimization in one verifiable architecture. We present **RSI-Skills**, a contract-verified, bounded recursive skill-evolution framework organizing skills into a four-level hierarchy (L0 task skills, L1 improvement skills, L2 declarative meta-skill policies, and L3 bounded recursive meta-optimization) gated by an immutable deterministic evaluator across disjoint development, regression, and held-out splits. On an 80-task, 5-domain deterministic benchmark (`rsi-skills-core-bench` v2.0.0: 30 dev, 20 regression, 30 held-out) using offline model fixtures, we find that ordinary single-defect L1 evolution solves decomposable algorithmic tasks in 3 generations (`0.0% -> 100.0%`) but stalls completely (`0.0%`) on epistatic tasks with coupled defects. Enabling L3-selected L2 joint multi-defect meta-skills escapes these epistatic plateaus, lifting held-out accuracy from `25.0%` (L1-only) to `100.0%` with `0.0%` regression, `1.00` cross-model transferability, and `$0.00` marginal inference cost per reuse after a one-time synthesis cost.

---

## 1. Introduction & Problem Statement

A central open question in autonomous AI systems is how an agent can autonomously discover capability gaps, synthesize reusable skills, verify them objectively without self-approval bias, and recursively improve the skill-development process itself without unbounded recursion or silent regressions. Crucially, external skill evolution improves **system-level capability** (verified procedural tools, selection, and composition) rather than modifying frozen proprietary model weights.

## 2. Related Work & Positioning

- **Whole-Agent Evolution**: [Darwin Gödel Machine](https://arxiv.org/html/2505.22954v2) (Zhang et al., 2025) and [ADAS](https://arxiv.org/abs/2408.08435) (Hu et al., ICLR 2025) evolve agent codebases in Python, demonstrating strong coding gains (SWE-bench `20% -> 50%`), but lack modular typed skill contracts, per-skill rollback, and fine-grained sandboxing.
- **Evaluator-Guided Search**: [AlphaEvolve](https://arxiv.org/abs/2506.13131) (Novikov et al., 2025) proves the power of strict automated evaluators over LLM self-judging, but targets single algorithms rather than a composable skill library.
- **Reflective & Meta-Skill Evolution**: [GEPA](https://arxiv.org/abs/2507.19457) (Agrawal et al., ICLR 2026 Oral) introduces Actionable Side Information (ASI) and Pareto selection; [MetaSkill-Evolve](https://arxiv.org/abs/2607.05297) (Wang et al., Jul 2026) introduces two-timescale meta-skill evolution; [Skill-MAS](https://arxiv.org/html/2606.18837v2) (Jun 2026) evolves orchestration meta-skills across 4 LLMs.
- **Skill Libraries & Workflows**: [Voyager](https://github.com/minedojo/voyager) (Wang et al., 2023) and [Agent Workflow Memory](https://arxiv.org/abs/2409.07429) (Wang et al., 2024) accumulate executable skills or abstract workflows, but operate append-only with static improvement pipelines.

**Conservative Contribution**: RSI-Skills integrates typed multi-modal skills (`code`, `declarative`, `model_invocation`, `composite`), hardened AST+subprocess+`rlimit` sandboxing, immutable 3-split evaluation with regression rollback, and bounded L0–L3 two-timescale meta-optimization into an auditable, open-source Python research platform.

## 3. Methodology

See `docs/ARCHITECTURE.md` and `docs/SKILL_SCHEMA.md` for full formal specifications. The improvement loop executes `OBSERVE -> DIAGNOSE -> HYPOTHESIZE -> GENERATE -> EXECUTE -> EVALUATE -> COMPARE -> ACCEPT/REJECT -> VERSION -> REPEAT`, enforcing `max_recursion_depth <= 2`, fixed USD/generation budgets, plateau patience, and zero-regression gating.

## 4. Experimental Evaluation (E1–E12)

All 12 offline fixture experiments (E1–E12) were executed reproducibly via `python3 experiments/run_all.py` (full data in `experiments/results/fixture_e1_to_e12_results.json` and `docs/EXPERIMENTS.md`):
- **E1/E2/E3 (Augmentation, Generation, Refinement)**: Held-out task success rose from `0.0%` (raw fixture model and v0.1.0 seed skills) to `100.0%` across all 4 domains (`structured_extraction`, `data_transformation`, `algorithmic_repair`, `workflow_composition`).
- **E4 (Meta-Skill Effect — Key Finding)**: Ordinary single-defect L1 evolution achieved only `25.0%` held-out accuracy because coupled defects in extraction and transformation created epistatic fitness valleys. L3 `BoundedMetaOptimizer` evaluated 3 L2 policies (`0.1.0`, `0.1.1`, `0.1.2`), selected `meta_policy_l2@0.1.1` (utility `1.119` vs. `0.421`), and lifted held-out accuracy to `100.0%` (**+75.0 pp**) while cutting total evolution generations from 7 to 3 and cost from `\$0.0468` to `\$0.0201`.
- **E5/E7 (Multi-Generation & Generalization)**: Incremental L1 on `skill_interval_merger` progressed cleanly across 3 generations (`0.0% -> 16.7% -> 83.3% -> 100.0%` dev; `0.0% -> 0.0% -> 100.0% -> 100.0%` held-out; `0.0%` regression). Generalization ratio $G = 1.00$ across all 4 domains.
- **E6 (Cross-Model Transfer)**: Executable skills evolved under `fixture-fable-5.2-sim` transferred with `1.00` transferability to `fixture-astra-sim` and `fixture-base-weak`.
- **E8/E10 (Stability & Ablations)**: Injecting an adversarial regressive candidate caused `100.0%` regression when the regression gate was ablated, vs. `0.0%` regression with the gate enabled (`1/1` probe blocked). Rollback restored `v0.1.1 -> v0.1.0` cleanly with immutable audit logging.
- **E9 (Efficiency)**: Amortized execution of evolved Python skills reduced per-24-task inference cost from `\$0.1660` (5,396 tokens, 45.25 ms avg) to `\$0.00` (0 tokens, 25.92 ms avg) after a one-time synthesis cost of `\$0.0201` (591 tokens).

- **E11 (L2 vs. L3 Recursive Meta-Optimization)**: Executable L3 optimization over 13 isolated L2 trials (`depth=2`) selected `evolutionary_archive@0.2.0` (`1.11933` utility) over `random_mutation@0.1.0` (`1.11815`) and baseline L2 (`0.08866`), logging an immutable `L3` audit record.
- **E12 (Autonomous Unseen-Domain Generation)**: On the 5th unseen domain (`text_normalization`, zero pre-seeded skills), raw model held-out accuracy was `0.0%`; `SkillGenerator` synthesized `gen_skill_text_normalization@0.1.0` from discovered failure traces and `RSIOrchestrator` evolved it to `v0.1.1` achieving `100.0%` held-out accuracy with `0.0%` regression.

## 5. Limitations & Future Roadmap

1. **Live Frontier-LLM Evaluation (BLOCKED)**: Re-run `experiments/run_all.py` with live `claude-fable-5-2` and `gpt-6-astra` credentials on external open-ended benchmarks (SWE-bench Verified, OfficeQA, LiveCodeBench).
2. **Containerized Production Sandbox**: Upgrade subprocess `rlimit` isolation to Docker/gVisor microVMs for untrusted network/filesystem skills.
3. **Adversarial Verifier Co-Evolution (P4)** and **Offline LoRA Distillation of Verified Traces (P5)** for open-weights models when GPU compute is available.
