# Recursive Self-Improvement (RSI)

### Contract-Verified Bounded Recursive Self-Improving Skills

[![CI](https://github.com/voyager67/Recursive-Self-Improvement-Skills/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/voyager67/Recursive-Self-Improvement-Skills/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![MIT License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![GitHub Stars](https://img.shields.io/github/stars/voyager67/Recursive-Self-Improvement-Skills?style=social)](https://github.com/voyager67/Recursive-Self-Improvement-Skills/stargazers)

### What happens when AI becomes part of the process that builds what comes next?

> **The next frontier may not be just smarter AI. It may be AI that helps create what is smarter than itself.**

**Recursive self-improvement (RSI)** is the research direction in which AI systems help improve their own capabilities—or the data, tools, algorithms, evaluators, and research processes used to build their successors. A simplified loop is **propose → experiment → evaluate → retain verified gains → repeat**.

---

## Contents

- [How leading AI labs are approaching it](#how-leading-ai-labs-are-approaching-it)
- [A practical research implementation: RSI-Skills](#a-practical-research-implementation-rsi-skills)
- [Research figures and experimental results](#research-figures-and-experimental-results)
- [How to use RSI-Skills](#how-to-use-rsi-skills)
- [Command-line reference](#command-line-reference)
- [Research papers and venues](#research-papers--venues)
- [Documentation](#documentation)
- [The defining question](#the-defining-question)

---

## How leading AI labs are approaching it

- **Anthropic / Claude:** *Constitutional AI* uses AI-generated critiques, revisions, and feedback during training. Anthropic's [2026 report, *When AI builds itself*](https://www.anthropic.com/institute/recursive-self-improvement), describes AI taking on a growing role in internal engineering and AI development—and explicitly says fully autonomous successor-building has **not** been achieved.
- **Google DeepMind / Gemini:** [AlphaEvolve](https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/) combines Gemini models, evolutionary search, and automated evaluators to improve algorithms. DeepMind reports that one optimization reduced Gemini's training time by 1%.
- **Meta FAIR:** *Self-Rewarding* and *Meta-Rewarding Language Models* explore iterative training in which models judge their own outputs and then improve their ability to judge those judgments.
- **OpenAI:** *Weak-to-Strong Generalization* studies how weaker models can supervise stronger ones. It is important scalable-oversight research, **not** a demonstration of a model recursively training itself.

These are meaningful building blocks—self-critique, self-generated feedback, automated experimentation, and AI-assisted AI development. **Open-ended, fully autonomous RSI remains an unsolved research challenge.**

## A practical research implementation: RSI-Skills

**Recursive Self-Improvement Skills (RSI-Skills)** is an open-source Python research framework that explores a bounded, testable form of RSI: agents improve reusable skills and the policies that evolve them—not the underlying foundation-model weights.

- **47 reusable skills** in both `SKILL.md` and `skill.json` formats, spanning L0–L3 and four skill types: code, declarative, model-invocation, and composite.
- A controlled improvement loop combines contract-validated execution, sandboxing, failure diagnosis, meta-policy optimization, independent development/regression/held-out evaluation, versioning, and rollback.
- **12 deterministic offline experiments** cover 80 benchmark tasks across five domains. These validate the local framework and fixtures—not frontier-model performance. Anthropic and OpenAI live API runs are included as adapters but remain blocked in this release pending credentials and network access.

## Research figures and experimental results

The following figures are generated from the project's own experimental runs and are stored in `experiments/results/figures/`.

They provide a visual summary of the framework's evaluation, multi-generation skill evolution, and cross-model transfer experiments.

### 1. Held-out accuracy and meta-skill ablations

![E1 E2 E4 E10 held-out accuracy across ablations](experiments/results/figures/fig1_e1_to_e4_accuracy.png)

*E1/E2/E4/E10 — held-out accuracy across the raw-model baseline, manually seeded skills, ordinary L1 evolution, and the full RSI-Skills system with L2/L3 meta-optimization.*

### 2. Multi-generation recursive skill evolution

![E5 multi-generation evolution trajectory](experiments/results/figures/fig2_e5_evolution_trajectory.png)

*E5 — development success, held-out success, and regression rate during the evolution of `skill_interval_merger` across successive generations.*

### 3. Cross-model transferability

![E6 cross-model transferability of evolved executable skills](experiments/results/figures/fig3_e6_cross_model_transfer.png)

*E6 — held-out task success for transferred executable skills across three deterministic model-fixture profiles.*

**Research integrity note:** These figures represent deterministic local fixture experiments. They are not results from live frontier-model API evaluations. See [Experimental Design and Verified Results](docs/EXPERIMENTS.md) for the full methodology, metrics, limitations, and result tables.

---

## How to use RSI-Skills

RSI-Skills can be run entirely offline using its deterministic fixture provider. You do not need an API key to start exploring the framework.

### 1. Clone the repository

```bash
git clone https://github.com/voyager67/Recursive-Self-Improvement-Skills.git
cd Recursive-Self-Improvement-Skills
```

### 2. Create a Python environment

Python 3.10 or later is required.

**Windows (PowerShell):**

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install the framework

```bash
python -m pip install --upgrade pip
python -m pip install -e .
```

For development and testing, install the optional development dependencies:

```bash
python -m pip install -e ".[dev]"
```

### 4. Check your environment

```bash
rsi-skills --version
rsi-skills status
```

The default provider is the deterministic fixture provider, allowing offline execution without external API credentials.

### 5. Run your first recursive improvement cycle

```bash
rsi-skills demo
```

This runs an end-to-end vertical-slice recursive skill-evolution demonstration in a temporary workspace.

You can also run the longer lifecycle example:

```bash
python examples/quickstart_lifecycle.py
```

### 6. Load the complete 47-skill library

To import the bundled skills into a persistent workspace:

```bash
rsi-skills load-library --library-dir skills_library --storage-dir .rsi_skills_state
```

Inspect the imported skills and their versions:

```bash
rsi-skills inspect --storage-dir .rsi_skills_state
```

The complete library is documented in the [47-Skill Catalog](skills_library/CATALOG.md).

### 7. Evolve a particular skill

For example, evolve the interval-merging skill:

```bash
rsi-skills evolve --storage-dir .rsi_skills_state --skill-id skill_interval_merger --max-gen 4
```

Inspect the workspace again:

```bash
rsi-skills inspect --storage-dir .rsi_skills_state
```

The framework records skill versions, evaluation outcomes, audit records, and validated lessons in the workspace.

### 8. Verify a skill specification

Validate a sample skill's JSON specification, execution safety, and embedded unit tests:

```bash
rsi-skills verify examples/sample_skills/code_interval_merger.json
```

To print the formal `SkillSpec` JSON Schema:

```bash
rsi-skills schema
```

---

## Command-line reference

| Command | Purpose |
| :--- | :--- |
| `rsi-skills status` | Check provider availability and environment configuration. |
| `rsi-skills demo` | Run an end-to-end recursive skill-evolution demo. |
| `rsi-skills evolve` | Evolve a skill in a persistent workspace. |
| `rsi-skills inspect` | Inspect skills, versions, and audit history. |
| `rsi-skills rollback` | Restore a skill to its recorded rollback version. |
| `rsi-skills verify` | Validate a skill JSON specification and its tests. |
| `rsi-skills load-library` | Import the bundled skill library. |
| `rsi-skills live-check` | Check real API credentials and endpoint connectivity. |
| `rsi-skills schema` | Print the formal skill JSON schema. |

Run `rsi-skills --help` or `rsi-skills COMMAND --help` for command-specific options.

## Running the experiments

The deterministic offline experiment suite can be executed from the repository root:

```bash
python experiments/run_all.py
```

The experiment results and generated figures are stored under:

```text
experiments/
├── run_all.py
└── results/
    ├── fixture_e1_to_e12_results.json
    └── figures/
        ├── fig1_e1_to_e4_accuracy.png
        ├── fig2_e5_evolution_trajectory.png
        └── fig3_e6_cross_model_transfer.png
```

For the full experimental design, metric definitions, ablations, and limitations, see [docs/EXPERIMENTS.md](docs/EXPERIMENTS.md).

## Optional: connect a live model provider

The framework includes Anthropic and OpenAI connectors, as well as an OpenAI-compatible local-provider option.

To configure a live provider:

1. Copy `.env.example` to `.env`.
2. Add your own provider credentials to `.env`.
3. Set the provider and model configuration.
4. Run a live connectivity check.

**Never commit `.env` or real API keys to version control.**

For complete provider configuration instructions, see the [Model Integration Guide](docs/MODEL_INTEGRATION.md).

Live API execution requires valid credentials and network access. The deterministic offline experiments should not be interpreted as live frontier-model evaluations.

---

## Research papers & venues

1. [**Constitutional AI: Harmlessness from AI Feedback**](https://arxiv.org/abs/2212.08073) — Anthropic, 2022 · arXiv preprint; AI critique and feedback.
2. [**STaR: Bootstrapping Reasoning With Reasoning**](https://proceedings.neurips.cc/paper_files/paper/2022/hash/639a9a172c044fbb64175b5fad42e9a5-Abstract-Conference.html) — **NeurIPS 2022** · Learning from self-generated reasoning.
3. [**Self-Rewarding Language Models**](https://proceedings.mlr.press/v235/yuan24d.html) — **ICML 2024** · Iterative self-generated rewards.
4. [**Weak-to-Strong Generalization**](https://proceedings.mlr.press/v235/burns24b.html) — **ICML 2024** · Scalable supervision of stronger models.
5. [**Meta-Rewarding Language Models**](https://aclanthology.org/2025.emnlp-main.583/) — **EMNLP 2025** · Models improving their own evaluation ability.
6. [**AlphaEvolve: A Coding Agent for Scientific and Algorithmic Discovery**](https://arxiv.org/abs/2506.13131) — Google DeepMind, 2025 · arXiv technical report; evolutionary algorithm discovery.
7. [**Recursive Self-Improvement in AI: From Bounded Self-Refinement to Autonomous Research Loops**](https://arxiv.org/abs/2607.07663) — 2026 · arXiv preprint surveying the emerging RSI landscape.

---

## Documentation

| Resource | Description |
| :--- | :--- |
| [Architecture](docs/ARCHITECTURE.md) | System architecture, L0–L3 hierarchy, and controlled improvement loop. |
| [Skill Catalog](skills_library/CATALOG.md) | Complete catalog of all 47 bundled skills. |
| [Experimental Results](docs/EXPERIMENTS.md) | E1–E12 methodology, metrics, results, and limitations. |
| [Technical Research Report](docs/RESEARCH_REPORT.md) | Research framing, methodology, related work, and experimental evaluation. |
| [Model Integration](docs/MODEL_INTEGRATION.md) | Provider configuration and live API integration. |
| [Security](docs/SECURITY.md) | Sandbox and security design. |
| [Skill Schema](docs/SKILL_SCHEMA.md) | Formal skill specification and schema. |
| [Research Gaps and Proposals](docs/RESEARCH_GAPS_AND_PROPOSALS.md) | Open questions and future research directions. |

---

## The defining question

Can an AI improve not only its answers, but the very process by which it discovers better answers—and verify that each generation is genuinely better?

**The loop is the beginning. Verified improvement is the breakthrough.** ⭐ Star this repository if you believe this is one of AI's most important frontiers.

---

<p align="center"><sub>Company examples refer to published research and publicly reported workflows, not endorsements or claims that fully autonomous RSI has been achieved. Repository experiments are deterministic offline fixtures unless explicitly stated otherwise.</sub></p>