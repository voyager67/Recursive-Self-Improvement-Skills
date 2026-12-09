"""Anthropic Messages API connector (verified for Claude Fable 5.2: claude-fable-5-2)."""

from __future__ import annotations

import time
from typing import Any

import httpx

from rsi_skills.config import ProviderSettings
from rsi_skills.models.connector import (
    ModelConnector,
    ModelConnectorError,
    ModelRequest,
    ModelResponse,
    TokenUsage,
    estimate_cost_usd,
    extract_json_object,
)


class AnthropicConnector(ModelConnector):
    """Real Anthropic Messages API adapter with retries, timeouts, and tool/JSON support."""

    API_VERSION = "2023-06-01"

    def __init__(self, settings: ProviderSettings, client: httpx.Client | None = None) -> None:
        super().__init__(settings)
        self._base_url = (settings.base_url or "https://api.anthropic.com/v1").rstrip("/")
        self._client = client

    def is_available(self) -> tuple[bool, str]:
        key = self.settings.resolve_api_key()
        if not key:
            env_name = self.settings.api_key_env or "ANTHROPIC_API_KEY"
            return False, f"BLOCKED: Missing credential in environment variable {env_name}."
        return True, "Credential configured"

    def build_payload(self, request: ModelRequest) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": self.settings.model_id,
            "max_tokens": request.max_tokens,
            "temperature": request.temperature,
            "messages": [{"role": "user", "content": request.user_prompt}],
        }
        if request.system_prompt:
            payload["system"] = request.system_prompt
        if request.tools:
            payload["tools"] = request.tools
        return payload

    def parse_response(self, data: dict[str, Any], latency_ms: float) -> ModelResponse:
        text_parts: list[str] = []
        tool_calls: list[dict[str, Any]] = []
        for block in data.get("content", []):
            btype = block.get("type")
            if btype == "text":
                text_parts.append(block.get("text", ""))
            elif btype == "tool_use":
                tool_calls.append(
                    {
                        "id": block.get("id"),
                        "name": block.get("name"),
                        "input": block.get("input", {}),
                    }
                )
        text = "\n".join(text_parts).strip()
        parsed_json = extract_json_object(text)

        raw_usage = data.get("usage", {})
        usage = TokenUsage(
            input_tokens=int(raw_usage.get("input_tokens", 0)),
            output_tokens=int(raw_usage.get("output_tokens", 0)),
            cached_input_tokens=int(raw_usage.get("cache_read_input_tokens", 0)),
        )
        return ModelResponse(
            provider=self.provider_name,
            model_id=self.model_id,
            text=text,
            parsed_json=parsed_json,
            tool_calls=tool_calls,
            usage=usage,
            latency_ms=round(latency_ms, 3),
            cost_usd=estimate_cost_usd(self.model_id, usage),
            is_live_api=True,
        )

    def complete(self, request: ModelRequest) -> ModelResponse:
        ok, reason = self.is_available()
        if not ok:
            raise ModelConnectorError(reason)

        api_key = self.settings.resolve_api_key()
        headers = {
            "x-api-key": api_key or "",
            "anthropic-version": self.API_VERSION,
            "content-type": "application/json",
        }
        payload = self.build_payload(request)
        url = f"{self._base_url}/messages"

        last_exc: Exception | None = None
        for attempt in range(self.settings.max_retries + 1):
            t0 = time.perf_counter()
            try:
                if self._client is not None:
                    resp = self._client.post(
                        url, headers=headers, json=payload, timeout=self.settings.timeout_sec
                    )
                else:
                    with httpx.Client(timeout=self.settings.timeout_sec) as client:
                        resp = client.post(url, headers=headers, json=payload)
                resp.raise_for_status()
                elapsed = (time.perf_counter() - t0) * 1000.0
                return self.parse_response(resp.json(), elapsed)
            except Exception as exc:  # noqa: BLE001
                last_exc = exc
                if attempt < self.settings.max_retries:
                    time.sleep(0.25 * (2**attempt))

        raise ModelConnectorError(
            f"Anthropic request failed after {self.settings.max_retries + 1} attempts: {last_exc}"
        )
