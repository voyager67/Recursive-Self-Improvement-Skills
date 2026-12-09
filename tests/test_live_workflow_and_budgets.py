"""Tests for cross-tree RecursiveBudgetTracker enforcement and live-workflow HTTP contracts.

NOTE: HTTP transport tests use httpx.MockTransport solely to verify request/response
wiring and end-to-end workflow execution without bugs; they are contract tests,
NOT live API validations.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

import httpx

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from experiments.run_live import run_live_validation  # noqa: E402
from rsi_skills.config import ProviderSettings, RecursiveBudgetTracker  # noqa: E402
from rsi_skills.engine.meta import BoundedMetaOptimizer  # noqa: E402
from rsi_skills.models.anthropic_adapter import AnthropicConnector  # noqa: E402
from rsi_skills.models.openai_adapter import OpenAIConnector  # noqa: E402
from rsi_skills.skills.registry import SkillRegistry  # noqa: E402


class TestBudgetsAndLiveWorkflowContracts(unittest.TestCase):
    def test_l3_budget_tracker_enforces_wall_time_trials_and_usd(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            reg = SkillRegistry(Path(tmp))
            opt = BoundedMetaOptimizer(reg, max_recursion_depth=2, max_wall_time_sec=5.0, seed=42)

            # 1) max_l2_trials=2 halts immediately after 2 trials
            calls = {"n": 0}
            def _fast_eval(pol):
                calls["n"] += 1
                return (0.5, 1, 0.001, 0.0)

            r_trials = opt.run_l3_meta_cycle(_fast_eval, max_l2_trials=2)
            self.assertEqual(r_trials.stopped_reason, "max_l2_trials_reached")
            self.assertEqual(calls["n"], 2)

            # 2) max_budget_usd=0.005 halts when USD budget exhausted
            def _expensive_eval(pol):
                return (0.5, 1, 0.006, 0.0)

            r_usd = opt.run_l3_meta_cycle(_expensive_eval, max_budget_usd=0.005)
            self.assertEqual(r_usd.stopped_reason, "budget_exhausted")

            # 3) tight wall-time budget halts promptly without hanging
            def _slow_eval(pol):
                time.sleep(0.06)
                return (0.5, 1, 0.001, 0.0)

            tight = RecursiveBudgetTracker(max_wall_time_sec=0.10, max_budget_usd=5.0, max_l2_trials=20)
            r_time = opt.run_l3_meta_cycle(_slow_eval, budget_tracker=tight)
            self.assertEqual(r_time.stopped_reason, "wall_time_budget_exhausted")
            self.assertLess(r_time.elapsed_sec, 1.0)

    def test_live_validation_honestly_blocks_without_credentials(self) -> None:
        os.environ.pop("ANTHROPIC_API_KEY", None)
        os.environ.pop("OPENAI_API_KEY", None)
        with tempfile.TemporaryDirectory() as tmp:
            p_conn = AnthropicConnector(
                ProviderSettings(provider="anthropic", model_id="claude-fable-5-2", api_key_env="ANTHROPIC_API_KEY")
            )
            s_conn = OpenAIConnector(
                ProviderSettings(provider="openai", model_id="gpt-6.2-astra", api_key_env="OPENAI_API_KEY")
            )
            rep = run_live_validation(
                primary_connector=p_conn,
                secondary_connector=s_conn,
                output_dir=Path(tmp),
            )
            self.assertEqual(rep["status"], "BLOCKED")
            self.assertFalse(rep["is_live_api"])
            self.assertNotIn("results", rep)
            self.assertTrue((Path(tmp) / "live_validation_report.json").exists())

    def test_live_workflow_end_to_end_http_transport_contract(self) -> None:
        """Verifies full live workflow wiring (Anthropic Fable 5.2 + OpenAI GPT-6.2 Astra) via MockTransport."""
        os.environ["RSI_MOCK_ANTHROPIC_KEY"] = "test-contract-key-a"
        os.environ["RSI_MOCK_OPENAI_KEY"] = "test-contract-key-o"
        try:
            def _anthropic_handler(request: httpx.Request) -> httpx.Response:
                body = json.loads(request.content.decode("utf-8"))
                user_msg = body["messages"][0]["content"]
                if "Health check" in user_msg:
                    text = '{"ok": true}'
                elif "Generate a self-contained Python skill" in user_msg:
                    text = (
                        "```python\n"
                        "import re\n"
                        "def run(inputs):\n"
                        "    raw = str(inputs.get('text', '')).strip().lower()\n"
                        "    return {'slug': re.sub(r'[^a-z0-9]+', '-', raw).strip('-')}\n"
                        "```"
                    )
                elif "Current code:" in user_msg:
                    text = (
                        "```python\n"
                        "def run(inputs):\n"
                        "    ivs = inputs.get('intervals', [])\n"
                        "    if not ivs: return {'merged': []}\n"
                        "    ivs = sorted(ivs)\n"
                        "    out = [list(ivs[0])]\n"
                        "    for s, e in ivs[1:]:\n"
                        "        if s <= out[-1][1]: out[-1][1] = max(out[-1][1], e)\n"
                        "        else: out.append([s, e])\n"
                        "    return {'merged': out}\n"
                        "```"
                    )
                elif "Diagnose" in user_msg or "Failure rate" in user_msg:
                    text = "Model fails to strip punctuation and collapse hyphens into URL-safe slugs."
                else:
                    text = '{"slug": "wrong-raw-answer"}'
                return httpx.Response(
                    200,
                    json={
                        "content": [{"type": "text", "text": text}],
                        "usage": {"input_tokens": 120, "output_tokens": 60},
                    },
                )

            def _openai_handler(request: httpx.Request) -> httpx.Response:
                body = json.loads(request.content.decode("utf-8"))
                prompt = str(body.get("input", body.get("messages", "")))
                text = '{"ok": true}' if "Health check" in prompt else '{"slug": "wrong-raw-astra"}'
                return httpx.Response(
                    200,
                    json={
                        "output": [{"content": [{"type": "output_text", "text": text}]}],
                        "usage": {"input_tokens": 110, "output_tokens": 50},
                    },
                )

            a_client = httpx.Client(transport=httpx.MockTransport(_anthropic_handler))
            o_client = httpx.Client(transport=httpx.MockTransport(_openai_handler))

            p_conn = AnthropicConnector(
                ProviderSettings(provider="anthropic", model_id="claude-fable-5-2", api_key_env="RSI_MOCK_ANTHROPIC_KEY"),
                client=a_client,
            )
            s_conn = OpenAIConnector(
                ProviderSettings(provider="openai", model_id="gpt-6.2-astra", api_key_env="RSI_MOCK_OPENAI_KEY"),
                use_responses_api=True,
                client=o_client,
            )

            with tempfile.TemporaryDirectory() as tmp:
                rep = run_live_validation(
                    primary_connector=p_conn,
                    secondary_connector=s_conn,
                    output_dir=Path(tmp),
                    max_generations=2,
                    max_budget_usd=1.0,
                    max_wall_time_sec=15.0,
                )
                self.assertEqual(rep["status"], "PASSED")
                res = rep["results"]
                # Unseen domain: raw model failed (0%), live-generated skill achieved 100% held-out!
                self.assertTrue(res["live_unseen_domain_workflow"]["is_model_driven_generation"])
                self.assertEqual(res["live_unseen_domain_workflow"]["raw_model_held_out_rate"], 0.0)
                self.assertEqual(res["live_unseen_domain_workflow"]["evolved_final_held_out_rate"], 1.0)
                # Cross-model transfer: Fable-generated skill lifted Astra from 0% -> 100%!
                self.assertEqual(res["cross_model_transfer"]["status"], "PASSED")
                self.assertEqual(res["cross_model_transfer"]["target_raw_held_out_rate"], 0.0)
                self.assertEqual(res["cross_model_transfer"]["target_with_transferred_skill_rate"], 1.0)
                # Real telemetry recorded
                self.assertGreater(res["total_budget_used"]["tokens_used"], 0)
                self.assertGreater(res["total_budget_used"]["spent_usd"], 0.0)
        finally:
            os.environ.pop("RSI_MOCK_ANTHROPIC_KEY", None)
            os.environ.pop("RSI_MOCK_OPENAI_KEY", None)


if __name__ == "__main__":
    unittest.main()
