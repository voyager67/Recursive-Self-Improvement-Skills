"""Integration and end-to-end tests for ExecutionEngine, EvaluationEngine, and RSIOrchestrator."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from rsi_skills.benchmarks.datasets import build_default_benchmark_suite, build_seed_skills
from rsi_skills.config import ProviderSettings, RSIConfig
from rsi_skills.engine.evaluation import EvaluationEngine
from rsi_skills.engine.execution import ExecutionEngine
from rsi_skills.engine.improvement import ImprovementEngine
from rsi_skills.engine.memory import MemoryStore
from rsi_skills.engine.meta import BoundedMetaOptimizer
from rsi_skills.engine.orchestrator import RSIOrchestrator
from rsi_skills.models.connector import build_connector
from rsi_skills.sandbox.executor import SandboxExecutor
from rsi_skills.skills.registry import SkillRegistry
from rsi_skills.skills.schema import SkillKind, SkillSpec, SkillStatus


class TestExecutionEvalAndRecursiveLoop(unittest.TestCase):
    def test_benchmark_suite_has_zero_leakage(self) -> None:
        suite = build_default_benchmark_suite()
        self.assertEqual(len(suite.tasks), 80)
        self.assertTrue(suite.verify_no_leakage())
        self.assertEqual(len(suite.by_split("dev")), 30)
        self.assertEqual(len(suite.by_split("regression")), 20)
        self.assertEqual(len(suite.by_split("held_out")), 30)

    def test_declarative_and_contract_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            reg = SkillRegistry(Path(tmp))
            sb = SandboxExecutor()
            ee = ExecutionEngine(reg, sb)
            decl = SkillSpec(
                skill_id="s_norm",
                name="Normalizer",
                kind=SkillKind.DECLARATIVE,
                status=SkillStatus.ACTIVE,
                domain="text",
                purpose="Trim and lowercase label",
                description="Declarative skill",
                input_schema={"type": "object", "required": ["label"], "properties": {"label": {"type": "string"}}},
                output_schema={"type": "object", "required": ["label"], "properties": {"label": {"type": "string"}}},
                declarative_rules={"field_transforms": {"label": {"source": "label", "ops": ["strip", "lower"]}}},
            )
            ok_out = ee.execute_skill(decl, {"label": "  Hello World  "})
            self.assertTrue(ok_out.ok)
            self.assertEqual(ok_out.output, {"label": "hello world"})

            bad_out = ee.execute_skill(decl, {"wrong_key": 123})
            self.assertFalse(bad_out.ok)
            self.assertIn("Input contract violation", bad_out.error or "")

    def test_end_to_end_recursive_loop_with_regression_gate_and_rollback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg = RSIConfig(
                storage_dir=Path(tmp),
                default_provider=ProviderSettings(provider="fixture", model_id="fixture-fable-5.2-sim"),
            )
            reg = SkillRegistry(cfg.storage_dir)
            mem = MemoryStore(cfg.storage_dir)
            sb = SandboxExecutor(cfg.sandbox)
            conn = build_connector(cfg.default_provider, seed=42)
            ee = ExecutionEngine(reg, sb, conn)
            ev = EvaluationEngine(ee, mem)
            imp = ImprovementEngine(conn, mem)
            orch = RSIOrchestrator(cfg, reg, ev, imp, mem, conn)
            for s in build_seed_skills():
                reg.register(s)
            suite = build_default_benchmark_suite()

            l2_cands = orch.meta_optimizer.propose_meta_candidates(
                BoundedMetaOptimizer.default_baseline_policy(), depth=0
            )
            summary = orch.evolve_skill(
                "skill_interval_merger",
                suite,
                meta_policy=l2_cands[0],
                max_generations=3,
                inject_regression_probe=True,
                enable_regression_gate=True,
            )
            self.assertEqual(summary.final_dev_score, 1.0)
            self.assertEqual(summary.final_held_out_score, 1.0)
            self.assertGreaterEqual(summary.regressions_blocked, 1)
            self.assertGreaterEqual(len(mem.load_audit_records()), 2)

            # Rollback test
            restored = reg.rollback("skill_interval_merger", reason="unit test rollback")
            self.assertEqual(restored.version, "0.1.0")


if __name__ == "__main__":
    unittest.main()
