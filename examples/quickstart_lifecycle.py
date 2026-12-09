"""Runnable Quickstart Example: Full Skill Lifecycle & Recursive Evolution."""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from rsi_skills.benchmarks.datasets import build_default_benchmark_suite, build_seed_skills
from rsi_skills.config import RSIConfig
from rsi_skills.engine.evaluation import EvaluationEngine
from rsi_skills.engine.execution import ExecutionEngine
from rsi_skills.engine.improvement import ImprovementEngine
from rsi_skills.engine.memory import MemoryStore
from rsi_skills.engine.meta import BoundedMetaOptimizer
from rsi_skills.engine.orchestrator import RSIOrchestrator
from rsi_skills.models.connector import build_connector
from rsi_skills.sandbox.executor import SandboxExecutor
from rsi_skills.skills.registry import SkillRegistry


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="rsi_quickstart_") as tmp:
        cfg = RSIConfig.from_env(storage_dir=Path(tmp))
        registry = SkillRegistry(cfg.storage_dir)
        memory = MemoryStore(cfg.storage_dir)
        sandbox = SandboxExecutor(cfg.sandbox)
        connector = build_connector(cfg.default_provider, seed=cfg.seed)
        exec_engine = ExecutionEngine(registry, sandbox, connector)
        eval_engine = EvaluationEngine(exec_engine, memory)
        imp_engine = ImprovementEngine(connector, memory)
        orch = RSIOrchestrator(cfg, registry, eval_engine, imp_engine, memory, connector)

        for skill in build_seed_skills():
            registry.register(skill)

        suite = build_default_benchmark_suite()
        l2_policy = orch.meta_optimizer.propose_meta_candidates(
            BoundedMetaOptimizer.default_baseline_policy(), depth=0
        )[0]

        for skill_id in ["skill_kv_extractor", "skill_row_aggregator", "skill_interval_merger"]:
            res = orch.evolve_skill(skill_id, suite, meta_policy=l2_policy, max_generations=4)
            print(
                f"{skill_id}: v{res.initial_version} -> v{res.final_version} | "
                f"Dev {res.initial_dev_score:.0%} -> {res.final_dev_score:.0%} | "
                f"Held-Out {res.initial_held_out_score:.0%} -> {res.final_held_out_score:.0%} | "
                f"Stopped: {res.stopped_reason}"
            )

        print(f"\nImmutable audit records written: {len(memory.load_audit_records())}")
        print(f"Validated lessons stored: {len(memory.load_lessons())}")


if __name__ == "__main__":
    main()
