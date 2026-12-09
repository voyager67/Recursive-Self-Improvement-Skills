# Security Architecture & Audit Report

## 1. Threat Model

Recursive self-improving skill systems execute model-generated code and inspect untrusted execution traces. Key threats include:
1. **Arbitrary host code execution / privilege escalation** via generated `code` skills.
2. **Secret exfiltration** (reading `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` from environment variables).
3. **Denial of service** via infinite loops, fork bombs, or memory exhaustion.
4. **Prompt-injection propagation** from untrusted external web/repo/trace text into LLM synthesis prompts.
5. **Reward hacking / self-approval** where a candidate modifies its own tests or silently breaks prior capabilities.

---

## 2. Implemented Controls

| Control | Implementation | Verification |
| :--- | :--- | :--- |
| **Static AST Gate** | `src/rsi_skills/sandbox/policy.py` (`check_code_safety`) blocks `os`, `sys`, `subprocess`, `socket`, `http`, `urllib`, `requests`, `httpx`, `shutil`, `pathlib`, `ctypes`, `importlib`, `pickle`, `builtins`, `eval`, `exec`, `open`, `compile`, `__import__`, and dunder attribute escapes (`__subclasses__`, `__globals__`, etc.). | **PASSED** (`tests/test_sandbox_security.py`) |
| **Subprocess Isolation** | `src/rsi_skills/sandbox/executor.py` runs skills in a separate Python `-I` (isolated mode) subprocess inside an ephemeral `TemporaryDirectory`. | **PASSED** |
| **Secret-Free Environment** | Subprocess receives a minimal synthetic `env` (`PATH`, `HOME`, `TMPDIR`, `PYTHONNOUSERSITE=1`); all host environment variables and API keys are stripped. | **PASSED** |
| **OS Resource Limits & Timeout** | Enforces `RLIMIT_CPU`, `RLIMIT_AS` (memory), `RLIMIT_FSIZE=0` (no disk writes), output byte cap, and `subprocess.run(..., timeout=...)`. | **PASSED** (infinite loop killed at 0.5s) |
| **Prompt-Injection Hygiene** | `sanitize_untrusted_text()` strips common override/exfiltration directives before injecting untrusted error traces into prompts. | **PASSED** |
| **Candidate vs. Production Separation** | `SkillLifecycleManager` blocks activation without `verified_sandbox=True` and `verified_regression=True`, and blocks auto-activation if `requires_human_approval=True`. | **PASSED** (`tests/test_schema_and_registry.py`) |
| **Immutable Evaluator & Audit Log** | `EvaluationEngine` runs immutable test splits; every accept/reject/rollback is appended to `memory/cycle_audit.jsonl`. | **PASSED** (`tests/test_execution_and_loop.py`) |

---

## 3. Residual Limitations & Operational Recommendations

- Subprocess + `setrlimit` + AST allowlisting provides strong defense-in-depth for research benchmarks, but is **not a replacement for OS container/microVM isolation (Docker, gVisor, Firecracker)** when executing untrusted code in multi-tenant production environments.
- Never grant `allow_network=True`, `allow_filesystem_write=True`, or `allow_subprocess=True` without container isolation and explicit human approval (`requires_human_approval=True`).
- Dependency vulnerability scanning (`pip-audit` / `safety`) was **NOT RUN** due to offline sandbox network isolation.
