"""Command-line interface for RSI-Skills (status, demo, evolve, inspect, rollback, verify, schema)."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table

from rsi_skills import __version__
from rsi_skills._compat import from_dict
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
from rsi_skills.skills.schema import SkillKind, SkillSpec

console = Console()


@click.group()
@click.version_option(version=__version__)
def main() -> None:
    """RSI-Skills: Contract-Verified Bounded Recursive Self-Improving Skills."""


@main.command()
def status() -> None:
    """Check provider availability and environment configuration."""
    RSIConfig.from_env()  # loads .env if present
    table = Table(title="RSI-Skills Provider & Environment Status")
    table.add_column("Provider", style="cyan")
    table.add_column("Model ID")
    table.add_column("Status")
    table.add_column("Detail")

    checks = [
        ProviderSettings(provider="anthropic", model_id="claude-fable-5-2", api_key_env="ANTHROPIC_API_KEY"),
        ProviderSettings(provider="openai", model_id="gpt-6-astra", api_key_env="OPENAI_API_KEY"),
        ProviderSettings(provider="fixture", model_id="fixture-fable-5.2-sim"),
        ProviderSettings(provider="fixture", model_id="fixture-astra-sim"),
        ProviderSettings(provider="fixture", model_id="fixture-base-weak"),
    ]
    for cfg in checks:
        conn = build_connector(cfg)
        ok, detail = conn.is_available()
        state = "AVAILABLE (FIXTURE)" if cfg.provider == "fixture" else ("AVAILABLE" if ok else "BLOCKED")
        table.add_row(cfg.provider, cfg.model_id, state, detail)
    console.print(table)


@main.command()
@click.option("--skill-id", default="skill_interval_merger", help="Seed skill ID to evolve.")
@click.option("--max-gen", default=4, type=int, help="Maximum evolution generations.")
@click.option("--use-meta/--no-meta", default=True, help="Use L2 meta-skill policy vs. naive L1.")
def demo(skill_id: str, max_gen: int, use_meta: bool) -> None:
    """Run an end-to-end vertical-slice recursive skill evolution demo in a temp workspace."""
    with tempfile.TemporaryDirectory(prefix="rsi_demo_") as tmp:
        _run_evolve(Path(tmp), skill_id=skill_id, max_gen=max_gen, use_meta=use_meta, seed_if_empty=True)


@main.command()
@click.option("--storage-dir", default=".rsi_skills_state", help="Persistent state directory.")
@click.option("--skill-id", default="skill_kv_extractor", help="Target skill ID to evolve.")
@click.option("--max-gen", default=4, type=int, help="Maximum evolution generations.")
@click.option("--use-meta/--no-meta", default=True, help="Use L2 meta-skill policy.")
def evolve(storage_dir: str, skill_id: str, max_gen: int, use_meta: bool) -> None:
    """Evolve a skill in a persistent SkillRegistry workspace."""
    _run_evolve(Path(storage_dir), skill_id=skill_id, max_gen=max_gen, use_meta=use_meta, seed_if_empty=True)


def _run_evolve(storage_dir: Path, *, skill_id: str, max_gen: int, use_meta: bool, seed_if_empty: bool) -> None:
    cfg = RSIConfig.from_env(storage_dir=storage_dir)
    registry = SkillRegistry(cfg.storage_dir)
    memory = MemoryStore(cfg.storage_dir)
    sandbox = SandboxExecutor(cfg.sandbox)
    connector = build_connector(cfg.default_provider, seed=cfg.seed)
    exec_engine = ExecutionEngine(registry, sandbox, connector)
    eval_engine = EvaluationEngine(exec_engine, memory)
    imp_engine = ImprovementEngine(connector, memory)
    orch = RSIOrchestrator(cfg, registry, eval_engine, imp_engine, memory, connector)

    if seed_if_empty and not registry.list_skills():
        for seed_skill in build_seed_skills():
            registry.register(seed_skill)

    suite = build_default_benchmark_suite()
    base_pol = BoundedMetaOptimizer.default_baseline_policy()
    policy = orch.meta_optimizer.propose_meta_candidates(base_pol, depth=0)[0] if use_meta else base_pol
    summary = orch.evolve_skill(skill_id, suite, meta_policy=policy, max_generations=max_gen)

    console.print(
        f"[bold green]Evolved {summary.skill_id}[/bold green]: "
        f"v{summary.initial_version} -> v{summary.final_version} "
        f"| Dev: {summary.initial_dev_score:.2%} -> {summary.final_dev_score:.2%} "
        f"| Held-out: {summary.initial_held_out_score:.2%} -> {summary.final_held_out_score:.2%} "
        f"| Stopped: {summary.stopped_reason}"
    )
    for step in summary.trajectory:
        console.print(
            f"  Gen {step.generation}: v{step.active_version} | dev={step.dev_score:.2%} "
            f"| ho={step.held_out_score:.2%} | reg={step.regression_rate:.2%} | {step.decision} ({step.reason})"
        )


@main.command()
@click.option("--storage-dir", default=".rsi_skills_state", help="Persistent state directory.")
def inspect(storage_dir: str) -> None:
    """Inspect registered skills, versions, and audit history in a workspace."""
    reg = SkillRegistry(Path(storage_dir))
    mem = MemoryStore(Path(storage_dir))
    table = Table(title=f"SkillRegistry ({storage_dir})")
    table.add_column("Skill ID", style="cyan")
    table.add_column("Version")
    table.add_column("Kind")
    table.add_column("Level")
    table.add_column("Status")
    table.add_column("Rollback")

    for sk in reg.list_skills(latest_only=False):
        table.add_row(sk.skill_id, sk.version, sk.kind.value, sk.level.value, sk.status.value, sk.rollback_version or "-")
    console.print(table)
    console.print(f"Audit records: {len(mem.load_audit_records())} | Validated lessons: {len(mem.load_lessons())}")


@main.command()
@click.option("--storage-dir", default=".rsi_skills_state", help="Persistent state directory.")
@click.option("--skill-id", required=True, help="Skill ID to roll back.")
@click.option("--reason", default="Manual CLI rollback", help="Rollback reason for audit trail.")
def rollback(storage_dir: str, skill_id: str, reason: str) -> None:
    """Roll back an active skill to its recorded rollback_version."""
    reg = SkillRegistry(Path(storage_dir))
    restored = reg.rollback(skill_id, reason=reason)
    console.print(f"[bold yellow]Rolled back {skill_id}[/bold yellow] -> restored active v{restored.version}")


@main.command()
@click.argument("skill_json", type=click.Path(exists=True, dir_okay=False))
def verify(skill_json: str) -> None:
    """Validate a JSON skill specification (schema, AST safety, and embedded unit tests)."""
    raw = json.loads(Path(skill_json).read_text(encoding="utf-8"))
    spec = from_dict(SkillSpec, raw)
    sandbox = SandboxExecutor()
    if spec.kind == SkillKind.CODE:
        viols = sandbox.validate_only(spec.code or "", spec.permissions)
        if viols:
            for v in viols:
                console.print(f"[bold red]AST VIOLATION[/bold red] ({v.rule}): {v.detail}")
            raise SystemExit(1)

    with tempfile.TemporaryDirectory(prefix="rsi_verify_") as tmp:
        reg = SkillRegistry(Path(tmp))
        reg.register(spec)
        ee = ExecutionEngine(reg, sandbox)
        ev = EvaluationEngine(ee)
        ok, errs = ev.verify_skill_unit_tests(spec)
        if not ok:
            for e in errs:
                console.print(f"[bold red]TEST FAILED[/bold red]: {e}")
            raise SystemExit(1)

    console.print(
        f"[bold green]VERIFIED[/bold green] {spec.skill_id}@{spec.version} "
        f"(kind={spec.kind.value}, level={spec.level.value}, tests={len(spec.test_suite)})"
    )


@main.command()
def schema() -> None:
    """Print the formal JSON Schema for SkillSpec."""
    click.echo(json.dumps(SkillSpec.export_json_schema(), indent=2))



@main.command("live-check")
@click.option("--provider", type=click.Choice(["anthropic", "openai"]), default="anthropic")
@click.option("--model", default=None, help="Optional model ID override (e.g. claude-fable-5-2, gpt-6.2-astra).")
def live_check(provider: str, model: str | None) -> None:
    """Verify real API credentials and live endpoint connectivity (never uses fixtures)."""
    from rsi_skills.config import load_dotenv_file
    load_dotenv_file()
    if provider == "anthropic":
        cfg = ProviderSettings(
            provider="anthropic",
            model_id=model or "claude-fable-5-2",
            base_url="https://api.anthropic.com/v1",
            api_key_env="ANTHROPIC_API_KEY",
        )
    else:
        cfg = ProviderSettings(
            provider="openai",
            model_id=model or "gpt-6.2-astra",
            base_url="https://api.openai.com/v1",
            api_key_env="OPENAI_API_KEY",
        )
    conn = build_connector(cfg)
    ok, detail = conn.is_available()
    if not ok:
        console.print(f"[bold yellow]BLOCKED[/bold yellow] ({cfg.provider}/{cfg.model_id}): {detail}")
        raise SystemExit(2)
    from rsi_skills.models.connector import ModelRequest
    try:
        resp = conn.complete(ModelRequest(user_prompt='Reply with JSON {"ok": true}', max_tokens=32))
        console.print(
            f"[bold green]LIVE PASSED[/bold green] ({cfg.provider}/{cfg.model_id}) | "
            f"tokens={resp.usage.total_tokens} | cost=${resp.cost_usd:.6f} | latency={resp.latency_ms}ms"
        )
    except Exception as exc:  # noqa: BLE001
        console.print(f"[bold red]LIVE BLOCKED/FAILED[/bold red] ({cfg.provider}/{cfg.model_id}): {exc}")
        raise SystemExit(2)



@main.command("load-library")
@click.option("--library-dir", default="skills_library", help="Directory containing <skill>/skill.json folders.")
@click.option("--storage-dir", default=".rsi_skills_state", help="Target persistent SkillRegistry directory.")
def load_library(library_dir: str, storage_dir: str) -> None:
    """Import all dual-format skills from skills_library/ into a SkillRegistry workspace."""
    lib_path = Path(library_dir)
    if not lib_path.exists():
        console.print(f"[bold red]Library directory not found[/bold red]: {lib_path}")
        raise SystemExit(1)
    reg = SkillRegistry(Path(storage_dir))
    loaded = 0
    for json_file in sorted(lib_path.glob("*/skill.json")):
        spec = from_dict(SkillSpec, json.loads(json_file.read_text(encoding="utf-8")))
        reg.register(spec, overwrite=True)
        loaded += 1
    console.print(f"[bold green]Loaded {loaded} skill(s)[/bold green] from {lib_path} into {storage_dir}")


if __name__ == "__main__":
    main()
