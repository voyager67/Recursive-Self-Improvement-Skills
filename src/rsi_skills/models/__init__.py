"""Provider-agnostic model connectors and multi-model router."""

from rsi_skills.models.anthropic_adapter import AnthropicConnector
from rsi_skills.models.connector import (
    ModelConnector,
    ModelConnectorError,
    ModelRequest,
    ModelResponse,
    TokenUsage,
    build_connector,
)
from rsi_skills.models.fixture_adapter import DeterministicFixtureConnector
from rsi_skills.models.openai_adapter import OpenAIConnector
from rsi_skills.models.router import CriticReview, DomainModelStats, ModelRouter

__all__ = [
    "AnthropicConnector",
    "CriticReview",
    "DeterministicFixtureConnector",
    "DomainModelStats",
    "ModelConnector",
    "ModelConnectorError",
    "ModelRequest",
    "ModelResponse",
    "ModelRouter",
    "OpenAIConnector",
    "TokenUsage",
    "build_connector",
]
