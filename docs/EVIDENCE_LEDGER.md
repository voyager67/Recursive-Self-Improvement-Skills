# Research Evidence Ledger

**Date Checked**: 2026-12-06  
**Project**: Recursive Self-Improving Skills (`rsi-skills`)  
**Policy**: Every entry is classified as `Verified fact`, `Research hypothesis`, `Engineering assumption`, `Proposed contribution`, or `Unknown / inaccessible`. External repository contents and web pages are treated as untrusted data.

---

## 1. Evidence Classification Rules

| Evidence Class | Treatment |
| :--- | :--- |
| **Verified fact** | Supported by a primary source, inspected code, or reproducible observation; linked directly. |
| **Research hypothesis** | Proposition to test experimentally; never stated as a proven result. |
| **Engineering assumption** | Temporary design decision recorded with rationale and revisit trigger. |
| **Proposed contribution** | Our design idea, conservatively compared against closest prior work. |
| **Unknown / inaccessible** | Explicitly marked when unverified or blocked; never inferred. |

---

## 2. Primary Literature & Repository Ledger

### 2.1 Darwin Gödel Machine (DGM)
- **Direct URLs**: [arXiv:2505.22954v2](https://arxiv.org/html/2505.22954v2) | [GitHub: jennyzzt/dgm](https://github.com/jennyzzt/dgm) | [Sakana AI Blog](https://sakana.ai/dgm/)
- **Type**: Academic paper + open-source repository (Zhang, Hu, Lu, Lange, Clune; UBC / Vector Institute / Sakana AI; May–Sep 2025)
- **Evidence Class**: Verified fact
- **Research Area**: Recursive self-improvement, open-ended Darwinian evolution of coding agents
- **Actual Mechanism**: Replaces the theoretical Gödel Machine's mathematical proof requirement with empirical benchmark validation. Maintains an archive of self-modifying coding agents (`coding_agent.py`, `DGM_outer.py`), samples stepping-stone parents, mutates the agent's own codebase, and validates changes on coding benchmarks.
- **Skill Mechanism**: Whole-agent codebase modification rather than modular, typed, reusable skill units.
- **Improvement Mechanism**: Open-ended archive search + LLM-driven self-code-editing; modifying its own code also improves its ability to edit code.
- **Evaluation Method**: Empirical validation on SWE-bench and Polyglot multi-language coding benchmarks.
- **Reported Results**: Improved SWE-bench performance from 20.0% to 50.0% and Polyglot from 14.2% to 30.7%, outperforming a non-self-improving control (`DGM w/o Self-improve`).
- **Limitations**: High compute/API cost; executes untrusted model-generated code (repo includes explicit safety warning); lacks formal skill contracts, per-skill rollback, or cross-task skill library composition.
- **Reusable Ideas**: Archive of stepping stones; empirical validation replacing formal proofs; mandatory self-improvement ablation control.
- **Licensing / Status**: Public GitHub repo (license file not directly verified in snippet — marked `Unknown / inaccessible` for redistribution; concept referenced only, no code copied).
- **Relevance & Extension Opportunity**: High. Our system adapts archive-based empirical validation to **typed, sandboxed, composable skills** with bounded L0–L3 recursion and strict regression/held-out gates.

### 2.2 AlphaEvolve
- **Direct URLs**: [arXiv:2506.13131](https://arxiv.org/abs/2506.13131) | [Google DeepMind Blog](https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/)
- **Type**: White paper (Novikov et al., Google DeepMind; May–Jun 2025)
- **Evidence Class**: Verified fact
- **Research Area**: Evolutionary coding agents for scientific and algorithmic discovery
- **Actual Mechanism**: Orchestrates an autonomous pipeline of LLMs making direct code changes to target algorithms, guided continuously by automated, externally verifiable evaluators.
- **Skill Mechanism**: Evolves single-target algorithmic programs/heuristics rather than a general reusable skill library.
- **Improvement Mechanism**: Evolutionary search over code diffs guided by deterministic/automated evaluators.
- **Evaluation Method**: Automated domain verifiers (mathematical proofs/bounds, circuit equivalence verification, production scheduling/kernel speedups).
- **Reported Results**: 48 scalar multiplications for $4 \times 4$ complex matrix multiplication (first improvement over Strassen in 56 years); 0.7% global Borg compute recovery; 23% kernel speedup (1% Gemini training time reduction); up to 32.5% FlashAttention kernel speedup; 593-sphere 11D kissing number lower bound.
- **Limitations**: Proprietary system (no public codebase); requires problem-specific automated evaluators; does not build a transferable cross-task skill library or meta-evolve its own evolutionary loop.
- **Reusable Ideas**: Strict reliance on **automated, externally verifiable evaluators** rather than LLM self-approval.
- **Licensing**: Proprietary (no code reused).

### 2.3 MetaSkill-Evolve
- **Direct URLs**: [arXiv:2607.05297](https://arxiv.org/abs/2607.05297)
- **Type**: Academic paper (Wang, Yan, Bi, Yan, Tresp, Ma; Jul 2026)
- **Evidence Class**: Verified fact
- **Research Area**: Recursive self-improvement of LLM agents via two-timescale meta-skill evolution
- **Actual Mechanism**: Each branch carries both a task skill $s$ and a branch-local meta-skill $m = (\psi, \sigma, \alpha, \pi, \varepsilon)$ parameterizing five pipeline roles (Analyzer, Retriever, Allocator, Proposer, Evolver). Task skills evolve on a fast loop while the meta-skill evolves on a slower loop using the same pipeline applied to itself.
- **Skill Mechanism**: Procedural skill files rewritten from execution traces.
- **Improvement Mechanism**: Two-timescale recursive evolution with a single frozen backbone LLM.
- **Evaluation Method**: Held-out test accuracy on OfficeQA, SealQA, and ALFWorld compared against no-skill, static-skill, and single-level evolution baselines.
- **Reported Results**: Outperformed raw backbone by +23.54 (OfficeQA), +16.09 (SealQA), and +1.92 (ALFWorld) points, beating single-level evolution.
- **Limitations**: Operates primarily on natural-language procedural skill files rather than typed executable code + composite skills with formal I/O schemas, least-privilege sandboxing, and regression-gated rollback.
- **Reusable Ideas**: Two-timescale separation (fast L0/L1 task-skill evolution, slow L2/L3 meta-skill evolution) to prevent unstable recursion.
- **Licensing / Status**: Academic preprint (code license not verified — marked `Unknown / inaccessible`; independent implementation inspired by two-timescale principle).

### 2.4 Skill-MAS
- **Direct URLs**: [arXiv:2606.18837v2](https://arxiv.org/html/2606.18837v2)
- **Type**: Academic paper (Jun 2026)
- **Evidence Class**: Verified fact
- **Research Area**: Evolving meta-skills for automatic multi-agent systems
- **Actual Mechanism**: Decouples experience retention from model weight updates by representing orchestration capability as an evolvable Meta-Skill refined via (1) Multi-Trajectory Rollout and (2) Selective Reflection with hierarchical contrastive analysis.
- **Skill Mechanism**: Strategy-level orchestration meta-skill.
- **Evaluation Method**: Four complex benchmarks across four distinct LLMs, measuring performance, cost-performance trade-off, and cross-LLM transferability.
- **Reported Results**: Strong performance gains with favorable cost-performance and transfer across unseen tasks and different LLMs.
- **Limitations**: Focused on MAS orchestration topology rather than general executable task skills, permissioned sandboxing, or skill retirement/composition.
- **Reusable Ideas**: Contrastive failure-vs-success reflection and explicit cross-LLM transfer evaluation.

### 2.5 GEPA (Reflective Prompt Evolution)
- **Direct URLs**: [arXiv:2507.19457](https://arxiv.org/abs/2507.19457) | [GitHub: gepa-ai/gepa](https://github.com/gepa-ai/gepa)
- **Type**: Academic paper (ICLR 2026 Oral; Agrawal et al., Jul 2025 / Feb 2026) + open-source repository
- **Evidence Class**: Verified fact
- **Research Area**: Reflective prompt & artifact evolution, Pareto-aware search
- **Actual Mechanism**: Iterative reflection over execution traces ("Actionable Side Information": outputs, errors), mutation, and Pareto-aware candidate selection within a bounded `max_metric_calls` budget. Integrated as `dspy.GEPA`.
- **Evaluation Method**: AIME-2025 and code optimization benchmarks vs. RL and MIPROv2.
- **Reported Results**: Outperforms MIPROv2 by >10% (+12% on AIME-2025) with minimal evaluations; outperforms RL baselines in sample efficiency.
- **Limitations**: Optimizes text/prompt/single-artifact candidates rather than a versioned multi-skill library with dependency graphs, composition, and sandboxed permissions.
- **Reusable Ideas**: **Actionable Side Information (ASI)** (structured execution errors/traces fed to reflection) and **Pareto-aware selection** (balancing accuracy vs. cost/complexity).

### 2.6 Voyager
- **Direct URLs**: [GitHub: MineDojo/Voyager](https://github.com/minedojo/voyager) | [Skill Library Docs](https://github.com/MineDojo/Voyager/blob/main/skill_library/README.md)
- **Type**: Academic paper + open-source repository (Wang et al., MineDojo; 2023; MIT License)
- **Evidence Class**: Verified fact
- **Research Area**: Embodied lifelong skill learning
- **Actual Mechanism**: Three components: (1) automatic curriculum, (2) ever-growing vector-indexed skill library of executable JS code + descriptions (`skills.json`, `vectordb`), and (3) iterative prompting with environment feedback, execution errors, and self-verification.
- **Reported Results**: 3.3× more unique items, 2.3× longer travel distances, up to 15.3× faster tech-tree milestones in Minecraft.
- **Limitations**: Domain-specific (Minecraft/Mineflayer); static improvement loop (no meta-skill evolution); relies on LLM self-verification; no formal I/O schema or regression rollback.
- **Reusable Ideas**: Compositional executable skill library indexed by descriptions; alleviation of catastrophic forgetting via persistent external skills.

### 2.7 Reflexion
- **Direct URLs**: [arXiv:2303.11366](https://arxiv.org/abs/2303.11366) | [GitHub: noahshinn/reflexion](https://github.com/noahshinn/reflexion)
- **Type**: Academic paper (NeurIPS 2023; Shinn et al.) + open-source repository
- **Evidence Class**: Verified fact
- **Research Area**: Verbal reinforcement learning from execution feedback
- **Actual Mechanism**: Reinforces language agents without weight updates by generating verbal self-reflections from environment/compiler/test feedback and storing them in an episodic memory buffer.
- **Reported Results**: 91% pass@1 on HumanEval vs. 80% GPT-4 baseline.
- **Limitations**: Episodic memory is task-local and unstructured; reflections are not compiled into reusable, versioned, testable skills; no meta-level optimization.
- **Reusable Ideas**: Separating scalar reward from linguistic diagnostic feedback; ablation over feedback types.

### 2.8 DSPy
- **Direct URLs**: [GitHub: stanfordnlp/dspy](https://github.com/stanfordnlp/dspy) | [dspy.ai](https://dspy.ai/current/)
- **Type**: Open-source Python framework (Stanford NLP; MIT License; 39k+ stars)
- **Evidence Class**: Verified fact
- **Research Area**: Declarative LM programming & automated prompt/pipeline compilation
- **Actual Mechanism**: Typed `Signature` (InputField/OutputField), composable `Module`s (`Predict`, `ChainOfThought`, `ReAct`), and `Optimizer`s (`BootstrapFewShot`, `MIPROv2`, `GEPA`) that compile programs against an explicit metric function.
- **Limitations**: Focuses on compiling a fixed program topology; does not autonomously discover capability gaps, manage a versioned skill registry, or enforce code-execution sandboxing.
- **Reusable Ideas**: Explicit typed I/O signatures and metric-driven compilation.

### 2.9 ADAS (Automated Design of Agentic Systems)
- **Direct URLs**: [arXiv:2408.08435](https://arxiv.org/abs/2408.08435) | [GitHub: ShengranHu/ADAS](https://github.com/ShengranHu/ADAS)
- **Type**: Academic paper (ICLR 2025; Hu, Lu, Clune) + open-source repository
- **Evidence Class**: Verified fact
- **Research Area**: Meta-agent search over agent architectures in code
- **Actual Mechanism**: `Meta Agent Search` uses a fixed meta-agent to iteratively program new agent architectures in Python code from a growing archive of discoveries.
- **Limitations**: Meta-agent itself is fixed (non-recursive); executes untrusted model-generated code without strong sandboxing; coarse whole-agent granularity.
- **Reusable Ideas**: Code-as-search-space for Turing-complete agentic behaviors + archive-conditioned generation.

### 2.10 Agent Workflow Memory (AWM)
- **Direct URLs**: [arXiv:2409.07429](https://arxiv.org/abs/2409.07429) | [GitHub: zorazrw/agent-workflow-memory](https://github.com/zorazrw/agent-workflow-memory)
- **Type**: Academic paper (Wang, Mao, Fried, Neubig; Sep 2024; Apache-2.0 License) + open-source repository
- **Evidence Class**: Verified fact
- **Research Area**: Online/offline workflow induction for web agents
- **Actual Mechanism**: Induces abstract multi-step workflow recipes from solved trajectories (offline or online) and retrieves them for new tasks.
- **Reported Results**: 35.6% success on WebArena; +8.9 to +14.0 absolute points generalization gain under widening train-test gaps.
- **Limitations**: Workflows are text recipes (not typed executable code with contracts/tests); no recursive meta-evolution or retirement/deduplication governance.
- **Reusable Ideas**: Distinguishing concrete executable skills (Voyager) from abstract declarative workflows (AWM) — we support **both** (`code` and `declarative`/`composite` skills).

### 2.11 Coding Agent & Orchestration Infrastructure Leads
| System | URL | License | Status (Dec 2026) | Key Architectural Insight | Why Not Recursive Skill Evolution |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **OpenHands** | [github.com/OpenHands/openhands](https://github.com/OpenHands/openhands) | MIT (core) | Active (`agent-canvas:1.48.0`) | Clean separation between Agent Server, LiteLLM proxy, and isolated container sandboxes. | General coding agent platform, not a recursive skill-evolution engine. |
| **SWE-agent / mini-swe-agent** | [github.com/swe-agent/swe-agent](https://github.com/swe-agent/swe-agent) | MIT | Maintenance mode (superseded by `mini-swe-agent`) | Agent-Computer Interface (ACI) design matters hugely; simplicity (~100 LOC) rivals complex harnesses. | Fixed harness; no autonomous skill evolution or meta-optimization. |
| **Aider** | [Aider-AI/aider](https://better-design.com/blog/aider-ai) | Apache-2.0 | Active (`0.86.2`) | Git-backed atomic commits for reversibility/auditability; tree-sitter repo map. | Pair-programming CLI, not self-improving skill discovery. |
| **AutoGen** | [langchain-vs-autogen](https://www.langchain.com/resources/langchain-vs-autogen) | MIT / CC-BY | Maintenance mode (Oct 2025; succeeded by Microsoft Agent Framework 1.0 GA Apr 2026) | Multi-agent conversational loops. | Static conversation orchestration; no versioned skill evolution. |
| **LangGraph** | [langchain-vs-autogen](https://www.langchain.com/resources/langchain-vs-autogen) | MIT | Active (`1.0` GA Oct 2025, `1.2.x` in 2026) | Explicit typed-state graph with durable checkpointing and human-in-the-loop interrupts. | Workflow runtime, not a self-improving skill discovery/evaluation framework. |

---

## 3. Target Development Models Verified (Dec 2026)

| Model | Provider | Verified Model ID | API Endpoint | Context Window | Verified Pricing (Dec 2026) | Primary Source | Local Environment Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Claude Fable 5.2** | Anthropic | `claude-fable-5-2` | `https://api.anthropic.com/v1/messages` | 1M tokens | \$8 / MTok input, \$40 / MTok output, \$0.20 / MTok cache read | [Anthropic Fable](https://www.anthropic.com/claude/fable), [Claude Pricing](https://platform.claude.com/docs/en/about-claude/pricing) | **BLOCKED** (no `ANTHROPIC_API_KEY`; sandbox has no outbound network) |
| **GPT-6 Astra** | OpenAI | `gpt-6-astra` | `https://api.openai.com/v1/responses` (or OpenAI-compatible) | 1.05M tokens | \$10 / MTok input, \$50 / MTok output, \$1.00 / MTok cached input | [OpenAI Pricing](https://developers.openai.com/api/docs/pricing), [DataCamp Benchmark](https://www.datacamp.com/blog/claude-fable-5-2-vs-gpt-6-astra), [NEAR AI Spec](https://near.ai/models/openai/gpt-6-astra) | **BLOCKED** (no `OPENAI_API_KEY`; sandbox has no outbound network) |
| **Local Deterministic Fixture** | Built-in (`rsi_skills`) | `fixture-base-weak`, `fixture-fable-5.2-sim`, `fixture-astra-sim` | In-process deterministic adapter | Configurable | Modeled using published Dec 2026 rates for cost-efficiency analysis | Internal (`src/rsi_skills/models/fixture_adapter.py`) | **AVAILABLE & TESTED** (never represented as live API calls) |

---

## 4. Key Synthesis for Architecture

1. **No single prior system combines**: (a) typed multi-modal skills (`code`, `declarative`, `model_invocation`, `composite`) with formal I/O contracts, (b) hardened subprocess + AST sandboxing with least-privilege permissions, (c) two-timescale bounded recursive meta-skill evolution (L0–L3), and (d) immutable independent evaluation with strict dev/regression/held-out splits and automatic rollback.
2. **Simplicity wins**: Following `mini-swe-agent` and `GEPA`, we keep the core recursive skill engine clean, transparent, and fully testable without bloating into a generic multi-agent UI framework.
3. **System-level vs. weight-level clarity**: All hosted API calls (`claude-fable-5-2`, `gpt-6-astra`) are frozen-weight inference calls; skill evolution improves **system-level capability** (verified external skills, selection, composition, workflows), never claiming to alter proprietary model weights.

---

## 5. Additional Verified Sources Integrated in v0.3.0 (from Research Handoff PDF)

| Item | Direct URL | Type | License | Evidence Class | Verified Mechanism & Integration into `rsi-skills` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **STOP (Self-Taught Optimizer)** | [arXiv:2310.02304](https://arxiv.org/abs/2310.02304) | Paper | N/A | Verified fact | Seed improver recursively improves itself (beam search, genetic algorithms, simulated annealing); explicitly distinguishes scaffolding improvement from unchanged LM weights. |
| **OpenEvolve** | [github.com/codelion/openevolve](https://github.com/codelion/openevolve) | Repository | Apache-2.0 | Verified fact | Open-source AlphaEvolve-style implementation using MAP-Elites and island populations. Inspired archive-guided evolutionary L3 meta-search in `meta.py`. |
| **Agent Skills Specification** | [agentskills.io](https://agentskills.io/) / [anthropics/skills](https://github.com/anthropics/skills) | Specification & Repo | Public Spec | Verified fact | Portable folder packaging (`SKILL.md` + metadata) with progressive disclosure (discover -> activate -> execute). Integrated via `SkillRegistry.export_agent_skill()`. |
| **OpenAI GPT-6.2 Astra** | [developers.openai.com/api/docs/models/gpt-6.2-astra](https://developers.openai.com/api/docs/models/gpt-6.2-astra) | API Docs | Proprietary | Verified fact | Responses API (`output[].content[].text`) targeting `gpt-6.2-astra`. Integrated in `OpenAIConnector` + `DEFAULT_PRICING`; live calls remain **BLOCKED** pending `OPENAI_API_KEY`. |
| **Verified Upstream Licenses** | DGM (`Apache-2.0`), ADAS (`Apache-2.0`), GEPA (`MIT`), DSPy (`MIT`), OpenEvolve (`Apache-2.0`) | License texts | Permissive | Verified fact | Confirmed permissive licenses; no upstream code copied (independent MIT implementation). |

---

## 6. Frontier RSI Papers & Repositories Integrated in v1.0.0 (25-Skill Library)

| Item | Direct URL | Type | License | Verified Mechanism Converted into `skills_library/` |
| :--- | :--- | :--- | :--- | :--- |
| **Gödel Agent** | [arXiv:2410.04444](https://arxiv.org/pdf/2410.04444) / [Arvid-pku/Godel_Agent](https://github.com/Arvid-pku/Godel_Agent) | Paper + Repo | MIT | 4-action self-referential inspection (`self_inspect`, `interact`, `self_update`, `continue_improve`) → `rsi-godel-self-inspector` (L2). |
| **TextGrad** | [arXiv:2406.07496](https://arxiv.org/abs/2406.07496) / [zou-group/textgrad](https://github.com/zou-group/textgrad) | Nature Paper + Repo | MIT | Automatic differentiation via natural-language textual gradients → `rsi-textual-gradient-optimizer` (L1). |
| **Promptbreeder** | [arXiv:2309.16797](https://arxiv.org/abs/2309.16797) | Paper (DeepMind) | N/A | Joint self-referential evolution of task prompts AND mutation prompts → `rsi-promptbreeder-mutator` (L2). |
| **Absolute Zero Reasoner (AZR)** | [arXiv:2505.03335](https://arxiv.org/abs/2505.03335) / [LeapLabTHU/Absolute-Zero-Reasoner](https://github.com/LeapLabTHU/Absolute-Zero-Reasoner) | Paper + Repo | MIT | Self-play curriculum with learnability reward peaking at intermediate solve rate ($4p(1-p)$) → `rsi-self-play-curriculum-proposer` (L1). |
| **SICA (Self-Improving Coding Agent)** | [arXiv:2504.15228](https://arxiv.org/pdf/2504.15228) / [MaximeRobeyns/self_improving_coding_agent](https://github.com/MaximeRobeyns/self_improving_coding_agent) | ICLR 2025 Workshop + Repo | MIT | Unified self-editing agent gated by benchmark archive (`17% -> 53%` SWE-bench Verified subset) → `rsi-regression-gate-auditor` (L1). |
| **Live-SWE-agent** | [arXiv:2511.13646](https://arxiv.org/abs/2511.13646) / [OpenAutoCoder/live-swe-agent](https://github.com/OpenAutoCoder/live-swe-agent) | Paper + Repo | MIT | Runtime on-the-fly tool/scaffold evolution (`77.4%` SWE-bench Verified) → `rsi-live-runtime-tool-forger` (L1). |
| **ExpeL** | [arXiv:2308.10144](https://arxiv.org/abs/2308.10144) / [LeapLabTHU/ExpeL](https://github.com/LeapLabTHU/ExpeL) | AAAI 2024 + Repo | MIT | Contrastive insight extraction from paired success/failure trajectories → `rsi-contrastive-insight-extractor` (L1). |
| **CodeEvolve / OpenEvolve** | [arXiv:2510.14150](https://arxiv.org/html/2510.14150v4) / [algorithmicsuperintelligence/openevolve](https://github.com/algorithmicsuperintelligence/openevolve) | Paper + Repo | Apache-2.0 | MAP-Elites Quality-Diversity grid + island populations → `rsi-map-elites-archive` (L2) & `rsi-island-population-router` (L2). |
| **Meta^n** | [arXiv:2608.24735](https://arxiv.org/html/2608.24735v1) | Paper (Aug 2026) | N/A | Recursive meta-layers with emergent depth & convergence bounds → `rsi-stopping-convergence-detector` (L3). |

---

## 7. Pure Academic Research Papers Converted into Skills in v1.1.0 (35-Skill Library)

| Paper | Direct arXiv URL | Venue / Date | Core Algorithmic Mechanism Converted into `skills_library/` |
| :--- | :--- | :--- | :--- |
| **LATS: Language Agent Tree Search** | [arXiv:2310.04406](https://arxiv.org/abs/2310.04406) | ICML 2024 | MCTS with UCT node scoring ($V_i + c\sqrt{\ln(N+1)/n_i}$) → `rsi-lats-mcts-uct-selector` (L2). |
| **POET: Paired Open-Ended Trailblazer** | [arXiv:1901.01753](https://arxiv.org/abs/1901.01753) | GECCO / arXiv 2019 | Minimal-criterion task admission & cross-niche transfer → `rsi-poet-minimal-criterion-filter` (L2). |
| **SkillDAG: Self-Evolving Typed Skill Graphs** | [arXiv:2606.03056](https://arxiv.org/html/2609.33867v2) | Jun 2026 | Typed skill DAG topological scheduling & cycle detection → `rsi-skilldag-topological-scheduler` (L2). |
| **ReST-EM & The Verifier is the Curriculum** | [arXiv:2607.09709](https://arxiv.org/html/2607.09709v2) | TMLR 2024 / Sep 2026 | Binary verifier-precision gated self-distillation → `rsi-rest-em-verifier-filter` (L1). |
| **Schmidhuber's Gödel Machine** | Foundational (2003/2007) | AGI / Theory | Expected-utility switch gate ($E[U_{	ext{cand}}] - z\sigma > E[U_{	ext{curr}}] + c_{	ext{switch}}$) → `rsi-godel-expected-utility-gate` (L3). |
| **AutoGuide** | [arXiv:2403.08978](https://arxiv.org/abs/2403.08978) | NeurIPS 2024 | State-aware conditional `IF context THEN guideline` matching → `rsi-autoguide-context-matcher` (L1). |
| **Dream-RSI** | [arXiv:2609.14858](https://arxiv.org/html/2609.14858v1) | Sep 2026 | Offline discovery-history replay simulator for L2 policy evaluation → `rsi-dream-replay-policy-evaluator` (L2). |
| **LADDER** | [arXiv:2503.00735](https://arxiv.org/abs/2503.00735) | Mar 2025 | Recursive problem decomposition into difficulty-graded verifiable variants → `rsi-ladder-problem-decomposer` (L1). |
| **CRITIC** | [arXiv:2305.11738](https://arxiv.org/abs/2305.11738) | ICLR 2024 | Tool-interactive `Verify -> Correct -> Verify` self-correction → `rsi-critic-tool-verifier` (L1). |
| **SEAL: Self-Adapting Language Models** | [arXiv:2506.10943](https://arxiv.org/abs/2506.10943) | MIT, Jun 2025 | Self-edit directive synthesis (synthetic data + update directives) → `rsi-seal-self-edit-synthesizer` (L2). |
