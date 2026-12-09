# Model & Provider Integration Guide

## 1. System-Level Capability Improvement vs. Parameter Adaptation

`rsi-skills` explicitly distinguishes two mechanisms:
- **System-level capability improvement (Implemented)**: Externalized, versioned, contract-verified skills (`code`, `declarative`, `model_invocation`, `composite`), skill retrieval/composition, and bounded L2/L3 meta-skill evolution. **Ordinary hosted API calls to Claude Fable 5.2 or GPT-6 Astra do NOT modify model weights.**
- **Parameter / Weight Adaptation (Optional Future Research Track — BLOCKED in current sandbox)**: Fine-tuning, LoRA/PEFT, or RL over verified skill trajectories requires open model weights, explicit data rights, and GPU compute, which are not available in this CPU-only sandbox.

---

## 2. Supported Providers & Verified Specifications (Dec 2026)

| Provider | Adapter Class | Verified Model ID | Default Base URL | Auth Env Var | Verified Pricing (Dec 2026) | Status in Current Sandbox |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Anthropic** | `AnthropicConnector` | `claude-fable-5-2` | `https://api.anthropic.com/v1` | `ANTHROPIC_API_KEY` | \$8/MTok in, \$40/MTok out, \$0.20/MTok cache read | **BLOCKED** (missing credential & no outbound network) |
| **OpenAI** | `OpenAIConnector` | `gpt-6-astra` | `https://api.openai.com/v1` | `OPENAI_API_KEY` | \$10/MTok in, \$50/MTok out, \$1.00/MTok cache read | **BLOCKED** (missing credential & no outbound network) |
| **OpenAI-Compatible Local** | `OpenAIConnector` (`provider="openai_compat"`) | Configurable (e.g., Ollama / vLLM) | `http://localhost:11434/v1` | `LOCAL_LLM_API_KEY` | \$0 (local) | **NOT RUN** (no local inference server running in sandbox) |
| **Deterministic Fixture** | `DeterministicFixtureConnector` | `fixture-fable-5.2-sim`, `fixture-astra-sim`, `fixture-base-weak` | In-process | None | Modeled using verified Dec 2026 rates | **TESTED & EXECUTED** (`is_live_api=False`) |

Sources: [Anthropic Claude Fable 5.2](https://www.anthropic.com/claude/fable), [Claude Platform Pricing](https://platform.claude.com/docs/en/about-claude/pricing), [OpenAI API Pricing](https://developers.openai.com/api/docs/pricing), [NEAR AI GPT-6 Astra Spec](https://near.ai/models/openai/gpt-6-astra).

---

## 3. Credential Setup (For External Live Runs)

1. Copy `.env.example` to `.env` (never commit `.env`):
   ```bash
   cp .env.example .env
   ```
2. Export credentials in your shell:
   ```bash
   export RSI_DEFAULT_PROVIDER=anthropic
   export ANTHROPIC_API_KEY="sk-ant-..."
   export ANTHROPIC_MODEL="claude-fable-5-2"
   ```
   Or for GPT-6 Astra:
   ```bash
   export RSI_DEFAULT_PROVIDER=openai
   export OPENAI_API_KEY="sk-..."
   export OPENAI_MODEL="gpt-6-astra"
   ```
3. Verify provider readiness without exposing secrets:
   ```bash
   PYTHONPATH=src python3 -m rsi_skills.cli status
   ```

---

## 4. Honest Mock vs. Live Guarantee

- `DeterministicFixtureConnector` always sets `ModelResponse.is_live_api = False` and `raw_status = "fixture_deterministic"`.
- `AnthropicConnector.is_available()` and `OpenAIConnector.is_available()` explicitly return `(False, "BLOCKED: Missing credential...")` when credentials are absent, and `complete()` raises `ModelConnectorError` rather than silently falling back to a mock.
