"""Autonomous Skill Library Governance: general gap discovery, clustering, auto-composition, health audit."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from rsi_skills.benchmarks.datasets import BenchmarkTask
    from rsi_skills.engine.evaluation import EvaluationEngine
    from rsi_skills.engine.memory import ExecutionTrace
from rsi_skills.models.connector import ModelConnector, ModelRequest
from rsi_skills.sandbox.policy import sanitize_untrusted_text
from rsi_skills.skills.registry import SkillRegistry
from rsi_skills.skills.schema import (
    CompositeStep,
    SkillKind,
    SkillLevel,
    SkillSpec,
    SkillStatus,
)


@dataclass
class CapabilityGap:
    domain: str
    failure_count: int
    total_attempts: int
    failure_rate: float
    error_clusters: dict[str, int] = field(default_factory=dict)
    structural_diff_signals: list[str] = field(default_factory=list)
    sample_errors: list[str] = field(default_factory=list)
    sample_failed_inputs: list[dict[str, Any]] = field(default_factory=list)
    sample_expected_outputs: list[dict[str, Any]] = field(default_factory=list)
    model_diagnosis: str | None = None
    recommended_action: str = ""


@dataclass
class CompositeLiftReport:
    composite_skill_id: str
    composite_success_rate: float
    best_component_skill_id: str
    best_component_success_rate: float
    net_lift: float
    adds_capability: bool


@dataclass
class ConsolidationReport:
    checked_skills: int
    retired_skill_ids: list[str] = field(default_factory=list)
    reasons: dict[str, str] = field(default_factory=dict)


@dataclass
class LibraryHealthReport:
    total_active_skills: int
    decomposition_candidates: list[str] = field(default_factory=list)
    retirement_candidates: list[str] = field(default_factory=list)
    composable_pairs: list[tuple[str, str, list[str]]] = field(default_factory=list)


def classify_structural_diff(actual: Any, expected: Any) -> list[str]:
    """Domain-agnostic structural diff classifier for arbitrary task outputs."""
    signals: list[str] = []
    if type(actual) is not type(expected):
        signals.append(f"type_mismatch:{type(actual).__name__}_vs_{type(expected).__name__}")
        return signals
    if isinstance(expected, dict) and isinstance(actual, dict):
        missing = sorted(set(expected.keys()) - set(actual.keys()))
        extra = sorted(set(actual.keys()) - set(expected.keys()))
        if missing:
            signals.append(f"missing_keys:{','.join(missing[:3])}")
        if extra:
            signals.append(f"extra_keys:{','.join(extra[:3])}")
        for k in set(expected.keys()) & set(actual.keys()):
            if actual[k] != expected[k]:
                signals.extend(classify_structural_diff(actual[k], expected[k]))
    elif isinstance(expected, list) and isinstance(actual, list):
        if len(actual) != len(expected):
            signals.append(f"list_length_diff:{len(actual)}_vs_{len(expected)}")
        elif sorted(map(str, actual)) == sorted(map(str, expected)):
            signals.append("ordering_mismatch")
        else:
            signals.append("list_element_mismatch")
    elif isinstance(expected, str) and isinstance(actual, str):
        if actual.lower() == expected.lower():
            signals.append("case_mismatch")
        elif actual.strip() == expected.strip():
            signals.append("whitespace_mismatch")
        else:
            signals.append("string_format_mismatch")
    elif isinstance(expected, (int, float)) and isinstance(actual, (int, float)):
        signals.append("numeric_value_mismatch")
    else:
        signals.append("value_mismatch")
    return sorted(set(signals))[:6]


class SkillLibraryManager:
    """Implements Section 4.1, 4.4 & 5.4 governance: general gap discovery, auto-composition, health audit."""

    def __init__(self, registry: SkillRegistry) -> None:
        self.registry = registry

    def detect_capability_gaps(
        self,
        traces: list[ExecutionTrace],
        *,
        min_failures: int = 2,
        failure_rate_threshold: float = 0.25,
        connector: ModelConnector | None = None,
    ) -> list[CapabilityGap]:
        """Autonomously discover known or previously unknown capability gaps via error & diff clustering."""
        by_domain: dict[str, list[ExecutionTrace]] = {}
        for tr in traces:
            by_domain.setdefault(tr.domain, []).append(tr)

        gaps: list[CapabilityGap] = []
        for domain, items in sorted(by_domain.items()):
            failed = [t for t in items if not t.task_passed]
            rate = len(failed) / len(items) if items else 0.0
            if len(failed) >= min_failures and rate >= failure_rate_threshold:
                err_counts: Counter[str] = Counter()
                diff_counts: Counter[str] = Counter()
                for f in failed:
                    if f.error:
                        err_key = f.error.split(":")[0].strip()[:60]
                        err_counts[err_key] += 1
                    else:
                        err_counts["output_mismatch"] += 1
                    if f.expected_output is not None:
                        for sig in classify_structural_diff(f.output, f.expected_output):
                            diff_counts[sig] += 1

                top_errs = [f"{msg} (x{cnt})" for msg, cnt in err_counts.most_common(4)]
                top_diffs = [sig for sig, _ in diff_counts.most_common(6)]

                existing = self.registry.list_skills(domain=domain, status=SkillStatus.ACTIVE)
                action = (
                    f"Refine existing skill {existing[0].skill_id}"
                    if existing
                    else f"Generate new L0 skill for domain '{domain}'"
                )

                # Optional model-assisted root-cause analysis when a live connector is available
                model_diag: str | None = None
                if connector is not None:
                    avail, _ = connector.is_available()
                    if avail and connector.provider_name != "fixture":
                        try:
                            safe_errs = sanitize_untrusted_text("; ".join(top_errs))
                            resp = connector.complete(
                                ModelRequest(
                                    system_prompt="Diagnose the root capability gap concisely in 1-2 sentences.",
                                    user_prompt=(
                                        f"Domain: {domain}\nFailure rate: {rate:.2%}\n"
                                        f"Errors: {safe_errs}\nStructural diffs: {top_diffs}"
                                    ),
                                    max_tokens=200,
                                )
                            )
                            model_diag = resp.text.strip()
                        except Exception:  # noqa: BLE001
                            model_diag = None

                gaps.append(
                    CapabilityGap(
                        domain=domain,
                        failure_count=len(failed),
                        total_attempts=len(items),
                        failure_rate=round(rate, 4),
                        error_clusters=dict(err_counts),
                        structural_diff_signals=top_diffs,
                        sample_errors=top_errs,
                        sample_failed_inputs=[f.inputs for f in failed[:4]],
                        sample_expected_outputs=[
                            f.expected_output for f in failed[:4] if f.expected_output is not None
                        ],
                        model_diagnosis=model_diag,
                        recommended_action=action,
                    )
                )
        gaps.sort(key=lambda g: (-g.failure_rate, -g.failure_count))
        return gaps

    def check_dependency_conflicts(self, skill: SkillSpec) -> list[str]:
        """Verify all declared/composite dependencies exist, are non-retired, and form an acyclic DAG."""
        issues: list[str] = []
        dep_ids = set(skill.dependencies) | {s.skill_id for s in skill.composite_steps}
        for dep_id in sorted(dep_ids):
            dep = self.registry.get(dep_id)
            if dep is None:
                issues.append(f"Missing dependency '{dep_id}'.")
            elif dep.status == SkillStatus.RETIRED:
                issues.append(f"Dependency '{dep_id}@{dep.version}' is retired.")

        visiting: set[str] = set()
        visited: set[str] = set()

        def _dfs(curr_id: str, curr_spec: SkillSpec | None) -> bool:
            if curr_id in visiting:
                return True
            if curr_id in visited or curr_spec is None:
                return False
            visiting.add(curr_id)
            children = set(curr_spec.dependencies) | {s.skill_id for s in curr_spec.composite_steps}
            for ch in children:
                ch_spec = self.registry.get(ch)
                if _dfs(ch, ch_spec):
                    return True
            visiting.remove(curr_id)
            visited.add(curr_id)
            return False

        if _dfs(skill.skill_id, skill):
            issues.append(f"Circular dependency detected involving '{skill.skill_id}'.")

        return issues

    def measure_composite_lift(
        self,
        composite: SkillSpec,
        evaluator: EvaluationEngine,
        tasks: list[BenchmarkTask],
    ) -> CompositeLiftReport:
        """Measure whether a composite skill adds capability beyond its individual components."""
        if composite.kind != SkillKind.COMPOSITE:
            raise ValueError(f"Skill '{composite.skill_id}' is not a composite skill.")

        comp_rep = evaluator.evaluate_skill(composite, tasks, record_traces=False)
        best_child_id = "none"
        best_child_score = 0.0

        for step in composite.composite_steps:
            child = self.registry.get(step.skill_id, step.skill_version)
            if child is None:
                continue
            ch_rep = evaluator.evaluate_skill(child, tasks, record_traces=False)
            if ch_rep.metrics.task_success_rate >= best_child_score:
                best_child_score = ch_rep.metrics.task_success_rate
                best_child_id = child.skill_id

        lift = round(comp_rep.metrics.task_success_rate - best_child_score, 4)
        return CompositeLiftReport(
            composite_skill_id=composite.skill_id,
            composite_success_rate=comp_rep.metrics.task_success_rate,
            best_component_skill_id=best_child_id,
            best_component_success_rate=best_child_score,
            net_lift=lift,
            adds_capability=(lift > 0.0),
        )

    def auto_discover_compositions(self) -> list[SkillSpec]:
        """Discover schema-compatible producer -> consumer pairs and synthesize candidate composite skills."""
        active = self.registry.list_skills(status=SkillStatus.ACTIVE, level=SkillLevel.L0_TASK)
        candidates: list[SkillSpec] = []
        for prod in active:
            if prod.kind == SkillKind.COMPOSITE:
                continue
            prod_out_keys = set(prod.output_schema.get("required", [])) | set(
                prod.output_schema.get("properties", {}).keys()
            )
            if not prod_out_keys:
                continue
            for cons in active:
                if cons.skill_id == prod.skill_id or cons.kind == SkillKind.COMPOSITE:
                    continue
                cons_req = set(cons.input_schema.get("required", []))
                if cons_req and cons_req.issubset(prod_out_keys):
                    comp_id = f"auto_comp_{prod.skill_id}_to_{cons.skill_id}"
                    if self.registry.get(comp_id) is not None:
                        continue
                    in_req = list(prod.input_schema.get("required", []))
                    candidates.append(
                        SkillSpec(
                            skill_id=comp_id,
                            name=f"Auto-Composed {prod.name} -> {cons.name}",
                            version="0.1.0",
                            kind=SkillKind.COMPOSITE,
                            level=SkillLevel.L0_TASK,
                            status=SkillStatus.CANDIDATE,
                            domain=cons.domain,
                            purpose=f"Chain {prod.skill_id} into {cons.skill_id} via matching I/O contract.",
                            description="Autonomously discovered composite skill candidate.",
                            tags=["auto-composed", prod.domain, cons.domain],
                            input_schema=prod.input_schema,
                            output_schema=cons.output_schema,
                            dependencies=[prod.skill_id, cons.skill_id],
                            composite_steps=[
                                CompositeStep(
                                    step_id="stage_1",
                                    skill_id=prod.skill_id,
                                    input_mapping={k: f"inputs.{k}" for k in in_req},
                                ),
                                CompositeStep(
                                    step_id="stage_2",
                                    skill_id=cons.skill_id,
                                    input_mapping={k: f"steps.stage_1.{k}" for k in sorted(cons_req)},
                                ),
                            ],
                            generator="auto_composition_discoverer",
                        )
                    )
        return candidates

    def audit_library_health(
        self,
        *,
        max_complexity_threshold: int = 80,
        min_success_threshold: float = 0.2,
    ) -> LibraryHealthReport:
        """Identify overly broad skills for decomposition, low-performing skills for retirement, and composable pairs."""
        active = self.registry.list_skills(status=SkillStatus.ACTIVE, level=SkillLevel.L0_TASK)
        decomp: list[str] = []
        retire: list[str] = []
        for sk in active:
            if sk.complexity_score() > max_complexity_threshold:
                decomp.append(sk.skill_id)
            if sk.performance_history and sk.performance_history[-1].task_success_rate < min_success_threshold:
                retire.append(sk.skill_id)

        comp_cands = self.auto_discover_compositions()
        pairs = [
            (c.composite_steps[0].skill_id, c.composite_steps[1].skill_id, c.dependencies)
            for c in comp_cands
        ]
        return LibraryHealthReport(
            total_active_skills=len(active),
            decomposition_candidates=decomp,
            retirement_candidates=retire,
            composable_pairs=pairs,
        )

    def consolidate_library(self, *, domain: str | None = None) -> ConsolidationReport:
        """Retire exact-hash duplicate active skills (keeping highest-performing / simplest)."""
        active = self.registry.list_skills(domain=domain, status=SkillStatus.ACTIVE, latest_only=True)
        by_hash: dict[str, list[SkillSpec]] = {}
        for sk in active:
            by_hash.setdefault(f"{sk.domain}:{sk.content_hash()}", []).append(sk)

        retired: list[str] = []
        reasons: dict[str, str] = {}
        for _, group in by_hash.items():
            if len(group) <= 1:
                continue

            def _rank(s: SkillSpec) -> tuple[float, int, str]:
                perf = s.performance_history[-1].task_success_rate if s.performance_history else 0.0
                return (-perf, s.complexity_score(), s.skill_id)

            group.sort(key=_rank)
            keeper = group[0]
            for dup in group[1:]:
                self.registry.retire(
                    dup.skill_id,
                    dup.version,
                    reason=f"Consolidated: duplicate payload of {keeper.skill_id}@{keeper.version}",
                )
                retired.append(dup.skill_id)
                reasons[dup.skill_id] = f"Duplicate of {keeper.skill_id}@{keeper.version}"

        return ConsolidationReport(
            checked_skills=len(active),
            retired_skill_ids=retired,
            reasons=reasons,
        )
