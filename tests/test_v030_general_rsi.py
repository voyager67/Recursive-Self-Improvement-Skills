"""Tests for v0.3.0 upgrades: general skill generation, executable L3 recursion, Agent Skills export, gpt-6.2-astra."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from rsi_skills.benchmarks.datasets import build_default_benchmark_suite, build_seed_skills
from rsi_skills.config import ProviderSettings, RSIConfig
from rsi_skills.engine.evaluation import EvaluationEngine
from rsi_skills.engine.execution import ExecutionEngine
from rsi_skills.engine.generator import SkillGenerator, infer_json_schema
from rsi_skills.engine.improvement import ImprovementEngine
from rsi_skills.engine.memory import MemoryStore
from rsi_skills.engine.orchestrator import RSIOrchestrator
from rsi_skills.models.connector import build_connector
from rsi_skills.models.openai_adapter import OpenAIConnector
from rsi_skills.sandbox.executor import SandboxExecutor
from rsi_skills.skills.library_ops import CapabilityGap, SkillLibraryManager
from rsi_skills.skills.registry import SkillRegistry
from rsi_skills.skills.schema import SkillKind, SkillLevel


class TestV030GeneralRSI(unittest.TestCase):
    def test_openai_responses_output_blocks_and_gpt_6_2_astra(self) -> None:
        cfg = ProviderSettings(provider="openai", model_id="gpt-6.2-astra")
        conn = OpenAIConnector(cfg, use_responses_api=True)
        resp = conn.parse_response(
            {
                "output": [
                    {"content": [{"type": "output_text", "text": '{"slug": "hello-world"}'}]}
                ],
                "usage": {"input_tokens": 400, "output_tokens": 100},
            },
            latency_ms=65.0,
        )
        self.assertEqual(resp.parsed_json, {"slug": "hello-world"})
        self.assertGreater(resp.cost_usd, 0.0)

    def test_agent_skills_portable_export_and_auto_composition(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            reg = SkillRegistry(Path(tmp) / "state")
            for s in build_seed_skills():
                reg.register(s)
            exported = reg.export_agent_skill("skill_kv_extractor", Path(tmp) / "exports")
            self.assertTrue((exported / "SKILL.md").exists())
            self.assertTrue((exported / "skill.json").exists())
            md = (exported / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("name: skill_kv_extractor", md)

            mgr = SkillLibraryManager(reg)
            auto_comps = mgr.auto_discover_compositions()
            self.assertTrue(
                any(
                    c.composite_steps[0].skill_id == "skill_batch_record_parser"
                    and c.composite_steps[1].skill_id == "skill_row_aggregator"
                    for c in auto_comps
                )
            )
            health = mgr.audit_library_health()
            self.assertGreaterEqual(health.total_active_skills, 5)

    def test_general_skill_generator_all_four_kinds_and_schema_inference(self) -> None:
        schema = infer_json_schema([{"text": "Hello", "count": 2}, {"text": "World", "count": 3}])
        self.assertEqual(schema["required"], ["count", "text"])
        self.assertEqual(schema["properties"]["text"]["type"], "string")
        self.assertEqual(schema["properties"]["count"]["type"], "integer")

        gap = CapabilityGap(
            domain="custom_slug",
            failure_count=3,
            total_attempts=3,
            failure_rate=1.0,
            structural_diff_signals=["string_format_mismatch"],
            sample_failed_inputs=[{"text": "Hello World"}],
            sample_expected_outputs=[{"slug": "hello-world"}],
        )
        gen = SkillGenerator(SandboxExecutor())
        for kind in (SkillKind.CODE, SkillKind.DECLARATIVE, SkillKind.MODEL_INVOCATION, SkillKind.COMPOSITE):
            res = gen.generate_from_gap(gap, preferred_kind=kind, skill_id_override=f"g_{kind.value}")
            self.assertEqual(res.skill.kind, kind)
            self.assertFalse(res.is_model_driven)
            self.assertEqual(res.skill.generator, "offline_general_fallback")

    def test_executable_l3_recursive_meta_cycle(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg = RSIConfig(storage_dir=Path(tmp), seed=42)
            cfg.budget.max_recursion_depth = 1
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

            def _eval_l2(pol):
                with tempfile.TemporaryDirectory() as t2:
                    c2 = RSIConfig(storage_dir=Path(t2), seed=42)
                    r2 = SkillRegistry(c2.storage_dir)
                    m2 = MemoryStore(c2.storage_dir)
                    o2 = RSIOrchestrator(
                        c2, r2, EvaluationEngine(ExecutionEngine(r2, SandboxExecutor(), conn), m2), ImprovementEngine(conn, m2), m2, conn
                    )
                    for s in build_seed_skills():
                        r2.register(s)
                    res = o2.evolve_skill("skill_kv_extractor", suite, meta_policy=pol, max_generations=3)
                    return (res.final_dev_score - res.initial_dev_score, max(1, res.generations_run), res.total_cost_usd, 0.0)

            from rsi_skills.engine.meta import MetaSearchStrategy
            strats = [
                MetaSearchStrategy(version='0.1.0', search_algorithm='random_mutation', population_size=2, mutation_strength=0.35),
                MetaSearchStrategy(version='0.2.0', search_algorithm='evolutionary_archive', population_size=2, mutation_strength=0.75, use_archive_crossover=True),
            ]
            l3_res = orch.meta_optimizer.run_l3_meta_cycle(_eval_l2, l3_strategies=strats, seed=42, max_l2_trials=5)
            self.assertGreater(l3_res.best_l2_utility, l3_res.baseline_l2_utility)
            self.assertEqual(l3_res.selected_l3_strategy.search_algorithm, "evolutionary_archive")
            self.assertGreaterEqual(l3_res.depth_reached, 1)
            l3_audits = [a for a in mem.load_audit_records() if a.recursion_level == "L3"]
            self.assertEqual(len(l3_audits), 1)
            self.assertTrue(len(reg.list_skills(level=SkillLevel.L3_RECURSIVE)) >= 1)

    def test_autonomous_unseen_domain_discover_generate_evolve(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg = RSIConfig(storage_dir=Path(tmp), seed=42)
            reg = SkillRegistry(cfg.storage_dir)
            mem = MemoryStore(cfg.storage_dir)
            sb = SandboxExecutor(cfg.sandbox)
            conn = build_connector(cfg.default_provider, seed=42)
            ee = ExecutionEngine(reg, sb, conn)
            ev = EvaluationEngine(ee, mem)
            imp = ImprovementEngine(conn, mem)
            orch = RSIOrchestrator(cfg, reg, ev, imp, mem, conn)
            suite = build_default_benchmark_suite()

            # Confirm NO skill exists for text_normalization beforehand
            self.assertEqual(reg.list_skills(domain="text_normalization"), [])
            out = orch.autonomous_discover_generate_and_evolve(suite, "text_normalization", max_generations=3)
            self.assertTrue(out["gap_detected"])
            self.assertEqual(out["raw_model_held_out_rate"], 0.0)
            self.assertEqual(out["evolved_final_held_out_rate"], 1.0)
            self.assertIsNotNone(reg.get(out["generated_skill_id"]))


if __name__ == "__main__":
    unittest.main()
