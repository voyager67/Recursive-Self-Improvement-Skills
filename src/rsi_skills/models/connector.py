"""Provider-agnostic model connector interface, usage accounting, and factory."""

from __future__ import annotations

import json
import re
from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field

from rsi_skills.config import DEFAULT_PRICING, ModelPricing, ProviderSettings


class ModelConnectorError(RuntimeError):
    """Raised on provider configuration, credential, network, or API failures."""


class TokenUsage(BaseModel):
    input_tokens: int = 0
    output_tokens: int = 0
    cached_input_tokens: int = 0

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


class ModelRequest(BaseModel):
    """Provider-agnostic inference request."""

    system_prompt: str = ""
    user_prompt: str
    temperature: float = Field(default=0.0, ge=0.0, le=2.0)
    max_tokens: int = Field(default=1024, ge=16, le=65536)
    json_schema: dict[str, Any] | None = None
    tools: list[dict[str, Any]] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class ModelResponse(BaseModel):
    """Provider-agnostic inference response with cost and latency telemetry."""

    provider: str
    model_id: str
    text: str
    parsed_json: dict[str, Any] | None = None
    tool_calls: list[dict[str, Any]] = Field(default_factory=list)
    usage: TokenUsage = Field(default_factory=TokenUsage)
    latency_ms: float = 0.0
    cost_usd: float = 0.0
    is_live_api: bool = False
    raw_status: str = "ok"


def estimate_cost_usd(model_id: str, usage: TokenUsage) -> float:
    pricing: ModelPricing = DEFAULT_PRICING.get(model_id, ModelPricing())
    non_cached = max(usage.input_tokens - usage.cached_input_tokens, 0)
    cost = (
        (non_cached / 1_000_000.0) * pricing.input_per_mtok
        + (usage.cached_input_tokens / 1_000_000.0) * pricing.cached_input_per_mtok
        + (usage.output_tokens / 1_000_000.0) * pricing.output_per_mtok
    )
    return round(cost, 8)


class ModelConnector(ABC):
    """Abstract base class for all model providers."""

    def __init__(self, settings: ProviderSettings) -> None:
        self.settings = settings

    @property
    def provider_name(self) -> str:
        return self.settings.provider

    @property
    def model_id(self) -> str:
        return self.settings.model_id

    @abstractmethod
    def is_available(self) -> tuple[bool, str]:
        """Return (available, reason). Never silently pretend a blocked API is live."""

    @abstractmethod
    def complete(self, request: ModelRequest) -> ModelResponse:
        """Execute a completion request."""


def build_connector(settings: ProviderSettings, seed: int = 42) -> ModelConnector:
    """Instantiate the requested provider connector."""
    from rsi_skills.models.anthropic_adapter import AnthropicConnector
    from rsi_skills.models.fixture_adapter import DeterministicFixtureConnector
    from rsi_skills.models.openai_adapter import OpenAIConnector

    if settings.provider == "anthropic":
        return AnthropicConnector(settings)
    if settings.provider in {"openai", "openai_compat"}:
        return OpenAIConnector(settings)
    if settings.provider == "fixture":
        return DeterministicFixtureConnector(settings, seed=seed)
    raise ModelConnectorError(f"Unsupported provider: {settings.provider!r}")


def extract_json_object(text: str) -> dict[str, Any] | None:
    """Robustly parse a JSON object from raw text, ```json fenced blocks, or prose-wrapped output."""
    stripped = text.strip()
    if not stripped:
        return None
    # 1) Direct JSON
    if stripped.startswith("{") and stripped.endswith("}"):
        try:
            obj = json.loads(stripped)
            return obj if isinstance(obj, dict) else None
        except json.JSONDecodeError:
            pass
    # 2) Markdown fenced ```json ... ``` or ``` ... ```
    for m in re.finditer(r"```(?:json)?\s*(\{.*?\})\s*```", stripped, re.DOTALL | re.IGNORECASE):
        try:
            obj = json.loads(m.group(1))
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            continue
    # 3) First balanced outermost {...} span
    start = stripped.find("{")
    end = stripped.rfind("}")
    if start != -1 and end > start:
        try:
            obj = json.loads(stripped[start : end + 1])
            return obj if isinstance(obj, dict) else None
        except json.JSONDecodeError:
            return None
    return None
