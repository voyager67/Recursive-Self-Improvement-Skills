# Third-Party Notices & Attribution

`rsi-skills` is an independent MIT-licensed implementation. No proprietary or incompatible third-party source code was copied into this repository.

## Runtime & Optional Python Dependencies

| Package | License | Role in `rsi-skills` |
| :--- | :--- | :--- |
| `pydantic` (`>=1.10,<3.0`) | MIT | Formal schema validation (`SkillSpec`, `RSIConfig`, telemetry models) |
| `jsonschema` (`>=4.18.0`) | MIT | Runtime I/O contract validation |
| `httpx` (`>=0.25.0`) | BSD-3-Clause | HTTP client for Anthropic and OpenAI provider adapters |
| `click` (`>=8.1.0`) | BSD-3-Clause | CLI command framework |
| `rich` (`>=13.0.0`) | MIT | Structured terminal output tables |
| `numpy` (`>=1.24.0`) | BSD-3-Clause | Statistical aggregation and percentiles |
| `scipy` (`>=1.10.0`) | BSD-3-Clause | Scientific utilities |
| `pyyaml` (`>=6.0`) | MIT | Configuration serialization support |
| `matplotlib` (optional `viz`) | PSF-based | Experimental result figures (`experiments/results/figures/`) |

## Conceptual Inspiration (No Code Copied)

- **Darwin Gödel Machine** (Zhang et al., 2025, arXiv:2505.22954): empirical validation archive concept.
- **AlphaEvolve** (Novikov et al., 2025, arXiv:2506.13131): automated external evaluator discipline.
- **GEPA** (Agrawal et al., ICLR 2026, arXiv:2507.19457): Actionable Side Information (ASI) & Pareto selection.
- **MetaSkill-Evolve** (Wang et al., 2026, arXiv:2607.05297): two-timescale task-skill / meta-skill recursion.
- **Voyager** (Wang et al., 2023, MIT) & **AWM** (Wang et al., 2024, Apache-2.0): executable vs. declarative skill libraries.
- **DSPy** (Khattab et al., 2024, MIT): typed I/O signatures.
