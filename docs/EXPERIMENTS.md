# Phase VIII: Experimental Design, Metric Formulas & Verified Results (E1–E12)

**Execution Date**: 2026-12-06  
**Benchmark**: `rsi-skills-core-bench` v2.0.0 (80 tasks across 5 domains: 30 `dev`, 20 `regression`, 30 `held_out`; zero leakage verified programmatically)  
**Raw Artifact**: `experiments/results/fixture_e1_to_e12_results.json`  
**Figures**: `experiments/results/figures/fig1_e1_to_e4_accuracy.png`, `fig2_e5_evolution_trajectory.png`, `fig3_e6_cross_model_transfer.png`  
**Provider Honesty Notice**: All runs below executed locally using `DeterministicFixtureConnector` (`is_live_api=False`) with real subprocess sandbox execution. Live API runs on `claude-fable-5-2` and `gpt-6-astra` are **BLOCKED** due to missing API keys and sandbox network isolation.

---

## 1. Exact Metric Definitions (`src/rsi_skills/benchmarks/metrics.py`)

- **Task Success Rate (TSR)**: $\text{TSR} = \frac{1}{N}\sum_{i=1}^N \mathbb{I}[\text{match}(\hat{y}_i, y_i)]$ with Wilson 95% CI.
- **Skill Execution Success Rate (ESR)**: $\text{ESR} = \frac{1}{N}\sum_{i=1}^N \mathbb{I}[\text{exec\_ok}_i]$.
- **Absolute Improvement**: $\Delta_{\text{abs}} = \text{TSR}_{\text{cand}} - \text{TSR}_{\text{base}}$.
- **Relative Improvement**: $\Delta_{\text{rel}} = (\text{TSR}_{\text{cand}} - \text{TSR}_{\text{base}}) / \text{TSR}_{\text{base}}$ (undefined if $\text{TSR}_{\text{base}} = 0$).
- **Generalization Ratio**: $G = \text{TSR}_{\text{held\_out}} / \text{TSR}_{\text{dev}}$.
- **Cross-Model Transferability**: $T = \text{TSR}_{\text{target\_model}} / \text{TSR}_{\text{source\_model}}$.
- **Regression Rate**: $R = \frac{|\{i : \text{base}_i = 1 \land \text{cand}_i = 0\}|}{|\{i : \text{base}_i = 1\}|}$.
- **Cost per Successful Task**: $\text{CPS} = \frac{\sum \text{cost\_usd}_i}{\sum \mathbb{I}[\text{pass}_i]}$.
- **Skill Complexity**: Non-empty, non-comment LOC (for `code`), rule count (`declarative`), prompt token count (`model_invocation`), or $5 \times |\text{steps}|$ (`composite`).

---

## 2. Summary of Executed Experiments (E1–E12)

| Exp | Question | Baseline / Control | Experimental System | Verified Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **E1** | Skill Augmentation (held-out, $n=24$) | Raw fixture model (`0.0%`, 95% CI `[0.0%, 13.8%]`, \$0.1660) | Full RSI-Skills (`100.0%`, \$0.00 inference) | **+100.0 pp** held-out lift | **EXECUTED (Local Fixture)** |
| **E2** | Skill Generation & Composition | Seed v0.1.0 manual skills (`0.0%` held-out) | Evolved + Composite pipeline (`100.0%` held-out) | **+100.0 pp**; composite workflow lifted `0.0% -> 100.0%` when child skills evolved | **EXECUTED (Local Fixture)** |
| **E3** | Skill Refinement | Original v0.1.0 (`0.0%` dev & held-out) | Evolved v0.1.1 (`100.0%` dev & held-out) | All 3 core skills refined cleanly in 1 gen under L2 policy | **EXECUTED (Local Fixture)** |
| **E4** | Meta-Skill Effect | Ordinary L1 single-defect (`25.0%` held-out; stuck on 3/4 domains) | L3-selected L2 `meta_policy_l2@0.1.1` (`100.0%` held-out) | **+75.0 pp** meta-skill lift; escaped epistatic plateaus | **EXECUTED (Local Fixture)** |
| **E5** | Multi-Generation Evolution | Gen 0 (`0.0%` dev, `0.0%` HO) | `skill_interval_merger` L1 Gen 0→1→2→3 | Dev: `0% → 16.7% → 83.3% → 100%`; HO: `0% → 0% → 100% → 100%`; Reg: `0%` throughout | **EXECUTED (Local Fixture)** |
| **E6** | Cross-Model Transfer | Raw `fable-5.2-sim`, `astra-sim`, `base-weak` (`0.0%`) | Transferred executable skills evolved on `fable-5.2-sim` | `100.0%` across all 3 profiles (**Transferability = 1.00**) | **EXECUTED (Local Fixture)** |
| **E7** | Generalization | Dev mean (`100.0%`), Regression mean (`100.0%`) | Held-out mean (`100.0%`) | **Generalization Ratio = 1.00** (zero dev/HO leakage) | **EXECUTED (Local Fixture)** |
| **E8** | Stability & Rollback | Adversarial regressive probe injected at Gen 1 | Regression gate + rollback drill | **1/1 regressive probe blocked** (`reg=0.0%`); rollback `v0.1.1 -> v0.1.0` succeeded; 2 audit records logged | **EXECUTED (Local Fixture)** |
| **E9** | Efficiency | Raw model: 5,396 tokens, \$0.1660, 45.25 ms avg (0% pass) | Evolved skills: 591 one-time synthesis tokens (\$0.0201), **0 inference tokens / \$0.00**, 25.92 ms avg (100% pass) | **8.3× lower upfront cost**, \$0 marginal cost per reuse, **1.75× faster** | **EXECUTED (Local Fixture)** |
| **E10** | Ablations | Full (`100%`, 0% reg) vs. No Skills (`0%`), No Evolution (`0%`), No L2 Meta (`25%`), No Regression Gate (probe causes **100% regression**) | Component removal | Each component is causally necessary for accuracy or safety | **EXECUTED (Local Fixture)** |

---

| **E11** | L2 vs. L3 Recursive Meta-Optimization | Baseline L2 (`0.08866`) vs. L3 `random_mutation@0.1.0` (`1.11815`) | L3 `evolutionary_archive@0.2.0` (`1.11933`) across 13 trials, depth 2 | **L3 evolutionary archive selected** and persisted with immutable `L3` audit record | **EXECUTED (Local Fixture)** |
| **E12** | Autonomous Unseen-Domain Gap → Generate → Evolve (`text_normalization`, 0 seed skills) | Raw model (`0.0%` held-out) → generated v0.1.0 (`0.0%`) | Evolved `gen_skill_text_normalization@0.1.1` (`100.0%` held-out) | **+100.0 pp** from scratch on unseen domain with 0% regression | **EXECUTED (Local Fixture)** |

*Additional Rigor Checks*: 5-seed reproducibility (`seeds=[42..46]`: `mean=1.0, std=0.0`); OOD stress split (`€`/`£`/`m_usd`: `0.0%`, auto-flagged by `detect_capability_gaps()`). Live API runs are stored separately in `experiments/results/live_models/live_validation_report.json` (`status: "BLOCKED"` without credentials).

---

## 3. Failure Analysis, Negative Results & Limitations

1. **Negative Result — Single-Defect L1 Epistatic Plateau**: Under the baseline L2 policy (`max_defects_per_patch=1, beam=1`), ordinary L1 evolution **completely failed (0.00% gain)** on `structured_extraction` and `data_transformation` because every failing dev task contained two or more coupled defects (e.g., quoted semicolons *and* currency symbols). Fixing only one defect produced zero exact-match gain, triggering `plateau_converged` after 2 generations. This negative result directly motivates L2/L3 meta-skill evolution.
2. **Synthetic Fixture Scope Limitation**: Because live API credentials for Claude Fable 5.2 and GPT-6 Astra were unavailable, the offline fixture E1–E12 numbers validate the **architecture, sandbox, registry, evaluator, regression gate, and bounded L0–L3 optimization mechanics** on deterministic structured-data benchmarks, NOT live frontier-LLM open-ended synthesis performance.
3. **Sample Size**: 80 tasks (30 held-out) across 5 domains is appropriate for rapid, reproducible engineering verification, but a conference publication should expand to 300+ tasks across external benchmarks (e.g., SWE-bench Verified, LiveCodeBench, OfficeQA) with live API models and multi-seed variance reporting.
