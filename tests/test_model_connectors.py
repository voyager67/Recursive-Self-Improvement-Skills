"""Contract tests for Anthropic (Claude Fable 5.2), OpenAI (GPT-6 Astra), and Fixture connectors."""

from __future__ import annotations

import os
import unittest

from rsi_skills.config import ProviderSettings
from rsi_skills.models.anthropic_adapter import AnthropicConnector
from rsi_skills.models.connector import ModelConnectorError, ModelRequest, build_connector
from rsi_skills.models.openai_adapter import OpenAIConnector


class TestModelConnectors(unittest.TestCase):
    def test_anthropic_fable_5_2_blocked_without_credential(self) -> None:
        os.environ.pop("ANTHROPIC_API_KEY", None)
        cfg = ProviderSettings(
            provider="anthropic",
            model_id="claude-fable-5-2",
            api_key_env="ANTHROPIC_API_KEY",
        )
        conn = AnthropicConnector(cfg)
        ok, reason = conn.is_available()
        self.assertFalse(ok)
        self.assertIn("BLOCKED", reason)
        with self.assertRaises(ModelConnectorError):
            conn.complete(ModelRequest(user_prompt="hello"))

    def test_anthropic_payload_and_response_parsing(self) -> None:
        cfg = ProviderSettings(provider="anthropic", model_id="claude-fable-5-2")
        conn = AnthropicConnector(cfg)
        payload = conn.build_payload(
            ModelRequest(system_prompt="sys", user_prompt="hi", max_tokens=256)
        )
        self.assertEqual(payload["model"], "claude-fable-5-2")
        self.assertEqual(payload["system"], "sys")
        resp = conn.parse_response(
            {
                "content": [{"type": "text", "text": '{"answer": 42}'}],
                "usage": {"input_tokens": 1000, "output_tokens": 500, "cache_read_input_tokens": 200},
            },
            latency_ms=120.5,
        )
        self.assertEqual(resp.parsed_json, {"answer": 42})
        self.assertTrue(resp.is_live_api)
        self.assertGreater(resp.cost_usd, 0.0)

    def test_openai_astra_blocked_without_credential(self) -> None:
        os.environ.pop("OPENAI_API_KEY", None)
        cfg = ProviderSettings(
            provider="openai",
            model_id="gpt-6-astra",
            api_key_env="OPENAI_API_KEY",
        )
        conn = OpenAIConnector(cfg)
        ok, reason = conn.is_available()
        self.assertFalse(ok)
        self.assertIn("BLOCKED", reason)
        with self.assertRaises(ModelConnectorError):
            conn.complete(ModelRequest(user_prompt="hello"))

    def test_openai_responses_and_chat_parsing(self) -> None:
        cfg = ProviderSettings(provider="openai", model_id="gpt-6-astra")
        conn = OpenAIConnector(cfg, use_responses_api=True)
        p = conn.build_payload(ModelRequest(system_prompt="inst", user_prompt="hello"))
        self.assertEqual(p["model"], "gpt-6-astra")
        self.assertEqual(p["instructions"], "inst")
        r = conn.parse_response(
            {"output_text": '{"ok": true}', "usage": {"input_tokens": 500, "output_tokens": 100}},
            latency_ms=80.0,
        )
        self.assertEqual(r.parsed_json, {"ok": True})
        self.assertGreater(r.cost_usd, 0.0)

    def test_fixture_connector_deterministic_and_explicitly_non_live(self) -> None:
        cfg = ProviderSettings(provider="fixture", model_id="fixture-fable-5.2-sim")
        conn = build_connector(cfg, seed=42)
        ok, reason = conn.is_available()
        self.assertTrue(ok)
        self.assertIn("NOT a live API", reason)
        r1 = conn.complete(ModelRequest(user_prompt="test"))
        r2 = conn.complete(ModelRequest(user_prompt="test"))
        self.assertFalse(r1.is_live_api)
        self.assertEqual(r1.text, r2.text)
        self.assertEqual(r1.latency_ms, r2.latency_ms)


    def test_openai_auto_enables_responses_api_for_gpt_6_astra(self) -> None:
        conn = build_connector(ProviderSettings(provider="openai", model_id="gpt-6.2-astra"))
        assert isinstance(conn, OpenAIConnector)
        self.assertTrue(conn._use_responses_api)
        compat = build_connector(ProviderSettings(provider="openai_compat", model_id="llama3"))
        assert isinstance(compat, OpenAIConnector)
        self.assertFalse(compat._use_responses_api)


    def test_extract_json_handles_markdown_fences_and_prose(self) -> None:
        from rsi_skills.models.connector import extract_json_object
        fenced = "Here is the output:\n```json\n{\"merged\": [[1, 8]]}\n```"
        self.assertEqual(extract_json_object(fenced), {"merged": [[1, 8]]})
        prose = 'Answer: {"slug": "hello-world"} done.'
        self.assertEqual(extract_json_object(prose), {"slug": "hello-world"})
        self.assertIsNone(extract_json_object("no json here"))


if __name__ == "__main__":
    unittest.main()
