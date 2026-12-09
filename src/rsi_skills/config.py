"""Configuration management, built-in .env loading, and secret-safe settings for RSI-Skills."""

from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from rsi_skills._compat import to_dict


def load_dotenv_file(dotenv_path: Path | str | None = None) -> dict[str, str]:
    """Load key=value pairs from a .env file into os.environ without overwriting existing vars."""
    path = Path(dotenv_path) if dotenv_path else Path.cwd() / ".env"
    loaded: dict[str, str] = {}
    if not path.exists() or not path.is_file():
        return loaded
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key and key not in os.environ and val != "":
            os.environ[key] = val
            loaded[key] = val
    return loaded


class ModelPricing(BaseModel):
    """Per-million-token pricing in USD (verified Dec 2026 published rates)."""

    input_per_mtok: float = 0.0
    output_per_mtok: float = 0.0
    cached_input_per_mtok: float = 0.0


DEFAULT_PRICING: dict[str, ModelPricing] = {
    "claude-fable-5-2": ModelPricing(
        input_per_mtok=8.0, output_per_mtok=40.0, cached_input_per_mtok=0.20
    ),
    "gpt-6-astra": ModelPricing(
        input_per_mtok=10.0, output_per_mtok=50.0, cached_input_per_mtok=1.00
    ),
    "gpt-6.2-astra": ModelPricing(
        input_per_mtok=10.0, output_per_mtok=50.0, cached_input_per_mtok=1.00
    ),
    "fixture-fable-5.2-sim": ModelPricing(
        input_per_mtok=8.0, output_per_mtok=40.0, cached_input_per_mtok=0.20
    ),
    "fixture-astra-sim": ModelPricing(
        input_per_mtok=10.0, output_per_mtok=50.0, cached_input_per_mtok=1.00
    ),
    "fixture-base-weak": ModelPricing(
        input_per_mtok=0.40, output_per_mtok=1.60, cached_input_per_mtok=0.10
    ),
}


class SandboxConfig(BaseModel):
    """Hard resource and isolation limits for untrusted skill execution."""

    timeout_sec: float = Field(default=5.0, gt=0.1, le=60.0)
    max_memory_mb: int = Field(default=256, ge=32, le=2048)
    max_cpu_sec: int = Field(default=4, ge=1, le=60)
    max_output_bytes: int = Field(default=65536, ge=1024, le=1_048_576)
    allow_network: bool = False
    allow_filesystem_write: bool = False


class RecursionBudget(BaseModel):
    """Strict bounds preventing unbounded or unstable recursive self-improvement."""

    max_recursion_depth: int = Field(default=2, ge=0, le=3)
    max_generations: int = Field(default=6, ge=1, le=50)
    max_candidates_per_gen: int = Field(default=4, ge=1, le=20)
    max_budget_usd: float = Field(default=5.0, ge=0.0)
    plateau_patience: int = Field(default=2, ge=1, le=10)
    min_marginal_gain: float = Field(default=0.01, ge=0.0)
    max_regression_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    meta_update_interval: int = Field(default=2, ge=1, le=10)
    max_wall_time_sec: float = Field(default=120.0, gt=0.05, le=3600.0)
    max_l2_trials: int = Field(default=12, ge=1, le=100)


class ProviderSettings(BaseModel):
    """Provider connection parameters; secrets are read from env and redacted on export."""

    provider: str = "fixture"
    model_id: str = "fixture-fable-5.2-sim"
    base_url: str | None = None
    api_key_env: str | None = None
    timeout_sec: float = 30.0
    max_retries: int = 2

    def resolve_api_key(self) -> str | None:
        if not self.api_key_env:
            return None
        val = os.environ.get(self.api_key_env, "").strip()
        return val or None

    def safe_dump(self) -> dict[str, Any]:
        data = to_dict(self)
        data["api_key_configured"] = bool(self.resolve_api_key())
        return data


class RSIConfig(BaseModel):
    """Top-level configuration for the RSI-Skills system."""

    storage_dir: Path = Field(default=Path(".rsi_skills_state"))
    seed: int = 42
    default_provider: ProviderSettings = Field(default_factory=ProviderSettings)
    sandbox: SandboxConfig = Field(default_factory=SandboxConfig)
    budget: RecursionBudget = Field(default_factory=RecursionBudget)

    @classmethod
    def from_env(
        cls,
        storage_dir: Path | None = None,
        dotenv_path: Path | str | None = None,
    ) -> "RSIConfig":
        load_dotenv_file(dotenv_path)
        provider = os.environ.get("RSI_DEFAULT_PROVIDER", "fixture").strip()
        model_id = os.environ.get("RSI_DEFAULT_MODEL", "fixture-fable-5.2-sim").strip()
        base_url: str | None = None
        api_key_env: str | None = None
        if provider == "anthropic":
            base_url = os.environ.get("ANTHROPIC_BASE_URL", "https://api.anthropic.com/v1")
            api_key_env = "ANTHROPIC_API_KEY"
            model_id = os.environ.get("ANTHROPIC_MODEL", "claude-fable-5-2")
        elif provider == "openai":
            base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
            api_key_env = "OPENAI_API_KEY"
            model_id = os.environ.get("OPENAI_MODEL", "gpt-6-astra")
        elif provider == "openai_compat":
            base_url = os.environ.get("LOCAL_LLM_BASE_URL", "http://localhost:11434/v1")
            api_key_env = "LOCAL_LLM_API_KEY"
            model_id = os.environ.get("LOCAL_LLM_MODEL", model_id)

        return cls(
            storage_dir=storage_dir or Path(os.environ.get("RSI_STORAGE_DIR", ".rsi_skills_state")),
            default_provider=ProviderSettings(
                provider=provider,
                model_id=model_id,
                base_url=base_url,
                api_key_env=api_key_env,
            ),
            sandbox=SandboxConfig(
                timeout_sec=float(os.environ.get("RSI_SANDBOX_TIMEOUT_SEC", "5.0")),
                max_memory_mb=int(os.environ.get("RSI_SANDBOX_MAX_MEMORY_MB", "256")),
            ),
            budget=RecursionBudget(
                max_recursion_depth=int(os.environ.get("RSI_MAX_RECURSION_DEPTH", "2")),
                max_generations=int(os.environ.get("RSI_MAX_GENERATIONS", "6")),
                max_budget_usd=float(os.environ.get("RSI_MAX_BUDGET_USD", "5.0")),
            ),
        )


class RecursiveBudgetTracker:
    """Shared wall-clock, USD, and L2-trial budget tracker propagated across L3 -> L2 -> L1 -> L0."""

    def __init__(
        self,
        *,
        max_wall_time_sec: float = 120.0,
        max_budget_usd: float = 5.0,
        max_l2_trials: int = 12,
    ) -> None:
        self.start_monotonic = time.perf_counter()
        self.deadline_monotonic = self.start_monotonic + max_wall_time_sec
        self.max_wall_time_sec = max_wall_time_sec
        self.max_budget_usd = max_budget_usd
        self.max_l2_trials = max_l2_trials
        self.spent_usd = 0.0
        self.tokens_used = 0
        self.l2_trials_used = 0

    def elapsed_sec(self) -> float:
        return round(time.perf_counter() - self.start_monotonic, 4)

    def remaining_wall_time_sec(self) -> float:
        return max(0.0, self.deadline_monotonic - time.perf_counter())

    def record_cost(self, cost_usd: float, tokens: int = 0) -> None:
        self.spent_usd = round(self.spent_usd + max(0.0, cost_usd), 8)
        self.tokens_used += max(0, tokens)

    def record_l2_trial(self) -> None:
        self.l2_trials_used += 1

    def check_stop_reason(self) -> str | None:
        if time.perf_counter() >= self.deadline_monotonic:
            return "wall_time_budget_exhausted"
        if self.spent_usd >= self.max_budget_usd:
            return "budget_exhausted"
        if self.l2_trials_used >= self.max_l2_trials:
            return "max_l2_trials_reached"
        return None
