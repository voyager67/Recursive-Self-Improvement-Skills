"""OpenAI / OpenAI-compatible API connector (verified for GPT-6 Astra: gpt-6-astra)."""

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


class OpenAIConnector(ModelConnector):
    """Real OpenAI Chat Completions / Responses API adapter with retries and structured output."""

    def __init__(
        self,
        settings: ProviderSettings,
        *,
        use_responses_api: bool | None = None,
        client: httpx.Client | None = None,
    ) -> None:
        super().__init__(settings)
        self._base_url = (settings.base_url or "https://api.openai.com/v1").rstrip("/")
        if use_responses_api is None:
            mid = settings.model_id.lower()
            self._use_responses_api = ("astra" in mid) or mid.startswith("gpt-6")
        else:
            self._use_responses_api = use_responses_api
        self._client = client

    def is_available(self) -> tuple[bool, str]:
        if self.settings.provider == "openai_compat":
            return True, f"OpenAI-compatible endpoint configured ({self._base_url})"
        key = self.settings.resolve_api_key()
        if not key:
            env_name = self.settings.api_key_env or "OPENAI_API_KEY"
            return False, f"BLOCKED: Missing credential in environment variable {env_name}."
        return True, "Credential configured"

    def build_payload(self, request: ModelRequest) -> dict[str, Any]:
        if self._use_responses_api:
            payload: dict[str, Any] = {
                "model": self.settings.model_id,
                "input": request.user_prompt,
                "max_output_tokens": request.max_tokens,
                "temperature": request.temperature,
            }
            if request.system_prompt:
                payload["instructions"] = request.system_prompt
            return payload

        messages: list[dict[str, str]] = []
        if request.system_prompt:
            messages.append({"role": "system", "content": request.system_prompt})
        messages.append({"role": "user", "content": request.user_prompt})
        payload = {
            "model": self.settings.model_id,
            "messages": messages,
            "max_tokens": request.max_tokens,
            "temperature": request.temperature,
        }
        if request.json_schema is not None:
            payload["response_format"] = {
                "type": "json_schema",
                "json_schema": {"name": "skill_output", "schema": request.json_schema},
            }
        if request.tools:
            payload["tools"] = request.tools
        return payload

    def parse_response(self, data: dict[str, Any], latency_ms: float) -> ModelResponse:
        text = ""
        tool_calls: list[dict[str, Any]] = []
        if "output_text" in data:
            text = str(data.get("output_text", "")).strip()
        elif "output" in data and isinstance(data["output"], list):
            chunks: list[str] = []
            for item in data["output"]:
                for content in item.get("content", []):
                    if content.get("text"):
                        chunks.append(str(content["text"]))
            text = "\n".join(chunks).strip()
        elif "choices" in data and data["choices"]:
            msg = data["choices"][0].get("message", {})
            text = str(msg.get("content") or "").strip()
            tool_calls = list(msg.get("tool_calls") or [])

        parsed_json = extract_json_object(text)

        raw_usage = data.get("usage", {})
        usage = TokenUsage(
            input_tokens=int(raw_usage.get("prompt_tokens", raw_usage.get("input_tokens", 0))),
            output_tokens=int(raw_usage.get("completion_tokens", raw_usage.get("output_tokens", 0))),
            cached_input_tokens=int(
                raw_usage.get("prompt_tokens_details", {}).get("cached_tokens", 0)
            ),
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

        api_key = self.settings.resolve_api_key() or "local"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        endpoint = "/responses" if self._use_responses_api else "/chat/completions"
        url = f"{self._base_url}{endpoint}"
        payload = self.build_payload(request)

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
            f"OpenAI request failed after {self.settings.max_retries + 1} attempts: {last_exc}"
        )
