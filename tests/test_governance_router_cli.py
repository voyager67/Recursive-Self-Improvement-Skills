"""Tests for ModelRouter, SkillLibraryManager, .env loader, Windows-safe env, and CLI commands."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

from click.testing import CliRunner

from rsi_skills.cli import main as cli_main
from rsi_skills.config import ProviderSettings, load_dotenv_file
from rsi_skills.engine.memory import ExecutionTrace
from rsi_skills.models.connector import build_connector
from rsi_skills.models.router import ModelRouter
from rsi_skills.sandbox.executor import _build_clean_env
from rsi_skills.skills.library_ops import SkillLibraryManager
from rsi_skills.skills.registry import SkillRegistry
from rsi_skills.skills.schema import SkillKind, SkillSpec, SkillStatus


class TestGovernanceRouterAndCLI(unittest.TestCase):
    def test_dotenv_loader_respects_existing_env(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env_file = Path(tmp) / ".env"
            env_file.write_text(
                "# comment\nRSI_TEST_DOTENV_A=hello\nRSI_TEST_DOTENV_B=\"quoted\"\n",
                encoding="utf-8",
            )
            os.environ["RSI_TEST_DOTENV_A"] = "preset"
            os.environ.pop("RSI_TEST_DOTENV_B", None)
            try:
                loaded = load_dotenv_file(env_file)
                self.assertEqual(os.environ["RSI_TEST_DOTENV_A"], "preset")
                self.assertEqual(os.environ["RSI_TEST_DOTENV_B"], "quoted")
                self.assertNotIn("RSI_TEST_DOTENV_A", loaded)
                self.assertEqual(loaded["RSI_TEST_DOTENV_B"], "quoted")
            finally:
                os.environ.pop("RSI_TEST_DOTENV_A", None)
                os.environ.pop("RSI_TEST_DOTENV_B", None)

    def test_clean_env_strips_secrets(self) -> None:
        os.environ["ANTHROPIC_API_KEY"] = "fake-secret-do-not-leak"
        try:
            env = _build_clean_env("/tmp/test_dir")
            self.assertNotIn("ANTHROPIC_API_KEY", env)
            self.assertEqual(env["PYTHONNOUSERSITE"], "1")
        finally:
            os.environ.pop("ANTHROPIC_API_KEY", None)

    def test_model_router_selection_and_independent_critic(self) -> None:
        router = ModelRouter()
        c_fable = build_connector(ProviderSettings(provider="fixture", model_id="fixture-fable-5.2-sim"))
        c_weak = build_connector(ProviderSettings(provider="fixture", model_id="fixture-base-weak"))
        router.register(c_fable, role="generator")
        router.register(c_weak, role="critic")

        router.record_observation("parsing", "fixture-fable-5.2-sim", succeeded=True, latency_ms=40.0, cost_usd=0.01)
        router.record_observation("parsing", "fixture-base-weak", succeeded=False, latency_ms=20.0, cost_usd=0.001)

        chosen = router.select_model("parsing", prefer_low_cost=False)
        self.assertEqual(chosen.model_id, "fixture-fable-5.2-sim")

        # Unsafe skill rejected by independent critic
        unsafe = SkillSpec(
            skill_id="s_unsafe",
            name="Unsafe",
            kind=SkillKind.CODE,
            domain="parsing",
            purpose="p",
            description="d",
            code="import os\ndef run(inputs): return {}",
        )
        review = router.independent_critique(unsafe, generator_model_id="fixture-fable-5.2-sim")
        self.assertFalse(review.approved)
        self.assertEqual(review.critic_model_id, "fixture-base-weak")
        self.assertTrue(len(review.issues) >= 2)  # AST violation + missing test_suite

    def test_library_manager_gaps_cycles_and_consolidation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            reg = SkillRegistry(Path(tmp))
            mgr = SkillLibraryManager(reg)

            # 1) Gap detection from execution traces
            traces = [
                ExecutionTrace(
                    task_id=f"t{i}",
                    domain="ood_currency",
                    split="held_out",
                    skill_id="s1",
                    skill_version="0.1.0",
                    model_id="fixture",
                    inputs={},
                    output={},
                    execution_ok=True,
                    task_passed=False,
                    error="Unsupported currency EUR",
                )
                for i in range(3)
            ]
            gaps = mgr.detect_capability_gaps(traces)
            self.assertEqual(len(gaps), 1)
            self.assertEqual(gaps[0].domain, "ood_currency")
            self.assertEqual(gaps[0].failure_rate, 1.0)

            # 2) Circular dependency detection
            a = SkillSpec(
                skill_id="cyc_a",
                name="Cycle A",
                kind=SkillKind.DECLARATIVE,
                status=SkillStatus.ACTIVE,
                domain="demo",
                purpose="p",
                description="d",
                dependencies=["cyc_b"],
                declarative_rules={"static_fields": {"a": 1}},
            )
            b = SkillSpec(
                skill_id="cyc_b",
                name="Cycle B",
                kind=SkillKind.DECLARATIVE,
                status=SkillStatus.ACTIVE,
                domain="demo",
                purpose="p",
                description="d",
                dependencies=["cyc_a"],
                declarative_rules={"static_fields": {"b": 2}},
            )
            reg.register(a)
            reg.register(b)
            issues = mgr.check_dependency_conflicts(a)
            self.assertTrue(any("Circular dependency" in msg for msg in issues))

            # 3) Duplicate consolidation
            d1 = SkillSpec(
                skill_id="dup_1",
                name="D1",
                kind=SkillKind.CODE,
                status=SkillStatus.ACTIVE,
                domain="math",
                purpose="add",
                description="d",
                code="def run(inputs): return {'s': 1}",
            )
            d2 = SkillSpec(
                skill_id="dup_2",
                name="D2",
                kind=SkillKind.CODE,
                status=SkillStatus.ACTIVE,
                domain="math",
                purpose="add",
                description="d",
                code="def run(inputs): return {'s': 1}",
            )
            reg.register(d1)
            reg.register(d2)
            cons = mgr.consolidate_library(domain="math")
            self.assertEqual(len(cons.retired_skill_ids), 1)

    def test_cli_verify_evolve_inspect_rollback(self) -> None:
        runner = CliRunner()
        repo_root = Path(__file__).resolve().parent.parent
        for sample in [
            repo_root / "examples/sample_skills/code_interval_merger.json",
            repo_root / "examples/sample_skills/declarative_normalizer.json",
        ]:
            res = runner.invoke(cli_main, ["verify", str(sample)])
            self.assertEqual(res.exit_code, 0, res.output)
            self.assertIn("VERIFIED", res.output)

        with tempfile.TemporaryDirectory() as tmp:
            r1 = runner.invoke(
                cli_main,
                ["evolve", "--storage-dir", tmp, "--skill-id", "skill_interval_merger", "--max-gen", "3"],
            )
            self.assertEqual(r1.exit_code, 0, r1.output)
            self.assertIn("Evolved skill_interval_merger", r1.output)

            r2 = runner.invoke(cli_main, ["inspect", "--storage-dir", tmp])
            self.assertEqual(r2.exit_code, 0, r2.output)
            self.assertIn("skill_interval_merger", r2.output)

            r3 = runner.invoke(
                cli_main,
                ["rollback", "--storage-dir", tmp, "--skill-id", "skill_interval_merger"],
            )
            self.assertEqual(r3.exit_code, 0, r3.output)
            self.assertIn("restored active v0.1.0", r3.output)


if __name__ == "__main__":
    unittest.main()
