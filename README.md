# Recursive Self-Improvement (RSI)

### What happens when AI becomes part of the process that builds what comes next?

<p align="center">
  <img src="assets/rsi-loop.gif" alt="Animated research diagram of recursive self-improvement: propose, experiment, evaluate, retain verified gains, and repeat." width="100%" />
</p>

> **The next frontier may not be just smarter AI. It may be AI that helps create what is smarter than itself.**

**Recursive self-improvement (RSI)** is the research direction in which AI systems help improve their own capabilities—or the data, tools, algorithms, evaluators, and research processes used to build their successors. A simplified loop is **propose → experiment → evaluate → retain verified gains → repeat**.

### How leading AI labs are approaching it

- **Anthropic / Claude:** *Constitutional AI* uses AI-generated critiques, revisions, and feedback during training. Anthropic's [2026 report, *When AI builds itself*](https://www.anthropic.com/institute/recursive-self-improvement), describes AI taking on a growing role in internal engineering and AI development—and explicitly says fully autonomous successor-building has **not** been achieved.
- **Google DeepMind / Gemini:** [AlphaEvolve](https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/) combines Gemini models, evolutionary search, and automated evaluators to improve algorithms. DeepMind reports that one optimization reduced Gemini's training time by 1%.
- **Meta FAIR:** *Self-Rewarding* and *Meta-Rewarding Language Models* explore iterative training in which models judge their own outputs and then improve their ability to judge those judgments.
- **OpenAI:** *Weak-to-Strong Generalization* studies how weaker models can supervise stronger ones. It is important scalable-oversight research, **not** a demonstration of a model recursively training itself.

These are meaningful building blocks—self-critique, self-generated feedback, automated experimentation, and AI-assisted AI development. **Open-ended, fully autonomous RSI remains an unsolved research challenge.**

### A practical research implementation: RSI-Skills

**Recursive Self-Improvement Skills (RSI-Skills)** is an open-source Python research framework that explores a bounded, testable form of RSI: agents improve reusable skills and the policies that evolve them—not the underlying foundation-model weights.

- **47 reusable skills** in both `SKILL.md` and `skill.json` formats, spanning L0–L3 and four skill types: code, declarative, model-invocation, and composite.
- A controlled improvement loop combines contract-validated execution, sandboxing, failure diagnosis, meta-policy optimization, independent development/regression/held-out evaluation, versioning, and rollback.
- **12 deterministic offline experiments** cover 80 benchmark tasks across five domains. These validate the local framework and fixtures—not frontier-model performance. Anthropic and OpenAI live API runs are included as adapters but remain blocked in this release pending credentials and network access.

Explore the [architecture](docs/ARCHITECTURE.md), [skill catalog](skills_library/CATALOG.md), [experimental results](docs/EXPERIMENTS.md), and [technical research report](docs/RESEARCH_REPORT.md).

### Research papers & venues

1. [**Constitutional AI: Harmlessness from AI Feedback**](https://arxiv.org/abs/2212.08073) — Anthropic, 2022 · arXiv preprint; AI critique and feedback.
2. [**STaR: Bootstrapping Reasoning With Reasoning**](https://proceedings.neurips.cc/paper_files/paper/2022/hash/639a9a172c044fbb64175b5fad42e9a5-Abstract-Conference.html) — **NeurIPS 2022** · Learning from self-generated reasoning.
3. [**Self-Rewarding Language Models**](https://proceedings.mlr.press/v235/yuan24d.html) — **ICML 2024** · Iterative self-generated rewards.
4. [**Weak-to-Strong Generalization**](https://proceedings.mlr.press/v235/burns24b.html) — **ICML 2024** · Scalable supervision of stronger models.
5. [**Meta-Rewarding Language Models**](https://aclanthology.org/2025.emnlp-main.583/) — **EMNLP 2025** · Models improving their own evaluation ability.
6. [**AlphaEvolve: A Coding Agent for Scientific and Algorithmic Discovery**](https://arxiv.org/abs/2506.13131) — Google DeepMind, 2025 · arXiv technical report; evolutionary algorithm discovery.
7. [**Recursive Self-Improvement in AI: From Bounded Self-Refinement to Autonomous Research Loops**](https://arxiv.org/abs/2607.07663) — 2026 · arXiv preprint surveying the emerging RSI landscape.

### The defining question

Can an AI improve not only its answers, but the very process by which it discovers better answers—and verify that each generation is genuinely better?

**The loop is the beginning. Verified improvement is the breakthrough.** ⭐ Star this repository if you believe this is one of AI's most important frontiers.

---

<p align="center"><sub>Company examples refer to published research and publicly reported workflows, not endorsements or claims that fully autonomous RSI has been achieved. Repository experiments are deterministic offline fixtures unless explicitly stated otherwise.</sub></p>
