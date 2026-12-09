"""Immutable, deterministic EvaluationEngine for independent skill & baseline verification.

Generated skills NEVER have write access to test cases, scoring logic, or split boundaries.
"""

from __future__ import annotations

import math
from typing import Any

from pydantic import BaseModel, Field

from rsi_skills.benchmarks.datasets import BenchmarkTask
from rsi_skills.benchmarks.metrics import MetricSummary, summarize_results
from rsi_skills.engine.execution import ExecutionEngine
from rsi_skills.engine.memory import ExecutionTrace, MemoryStore
from rsi_skills.models.connector import ModelConnector, ModelRequest
import jsonschema
from rsi_skills.engine.execution import ExecutionOutcome
from rsi_skills.skills.schema import SkillKind, SkillSpec


class TaskEvalResult(BaseModel):
    task_id: str
    domain: str
    split: str
    execution_ok: bool
    task_passed: bool
    output: dict[str, Any] = Field(default_factory=dict)
    expected: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None
    latency_ms: float = 0.0
    tokens: int = 0
    cost_usd: float = 0.0


class EvaluationReport(BaseModel):
    split: str
    domain: str | None
    model_id: str
    skill_id: str | None
    skill_version: str | None
    metrics: MetricSummary
    results: list[TaskEvalResult]

    def failed_results(self) -> list[TaskEvalResult]:
        return [r for r in self.results if not r.task_passed]


def deterministic_match(actual: Any, expected: Any, float_tol: float = 1e-6) -> bool:
    """Strict structural + numeric tolerance comparison for deterministic verification."""
    if type(actual) is bool or type(expected) is bool:
        return actual is expected
    if isinstance(actual, (int, float)) and isinstance(expected, (int, float)):
        return math.isclose(float(actual), float(expected), rel_tol=float_tol, abs_tol=float_tol)
    if isinstance(actual, dict) and isinstance(expected, dict):
        if set(actual.keys()) != set(expected.keys()):
            return False
        return all(deterministic_match(actual[k], expected[k], float_tol) for k in expected)
    if isinstance(actual, list) and isinstance(expected, list):
        if len(actual) != len(expected):
            return False
        return all(deterministic_match(a, b, float_tol) for a, b in zip(actual, expected))
    return actual == expected


class EvaluationEngine:
    """Evaluates raw models (no skills) and candidate/active skills on immutable splits."""

    def __init__(
        self,
        execution_engine: ExecutionEngine,
        memory: MemoryStore | None = None,
    ) -> None:
        self.execution_engine = execution_engine
        self.memory = memory

    def verify_skill_unit_tests(self, skill: SkillSpec) -> tuple[bool, list[str]]:
        """Run the skill's embedded deterministic test suite inside the sandbox."""
        errors: list[str] = []
        for tc in skill.test_suite:
            outcome = self.execution_engine.execute_skill(skill, tc.inputs)
            if not outcome.ok:
                errors.append(f"Test '{tc.name}' execution failed: {outcome.error}")
            elif not deterministic_match(outcome.output, tc.expected_output):
                errors.append(
                    f"Test '{tc.name}' mismatch: got {outcome.output}, expected {tc.expected_output}"
                )
        return (len(errors) == 0, errors)

    def evaluate_raw_model(
        self,
        connector: ModelConnector,
        tasks: list[BenchmarkTask],
        *,
        split_label: str = "dev",
        record_traces: bool = True,
    ) -> EvaluationReport:
        """Baseline evaluation: model solves tasks directly WITHOUT the skill system."""
        results: list[TaskEvalResult] = []
        for task in tasks:
            resp = connector.complete(
                ModelRequest(
                    system_prompt="Solve the task and return strictly valid JSON.",
                    user_prompt=f"Task ({task.domain}): {task.description}\nInputs: {task.inputs}",
                    metadata={"task_kind": task.domain, "task_input": task.inputs},
                )
            )
            out = resp.parsed_json if resp.parsed_json is not None else {}
            passed = deterministic_match(out, task.expected_output)
            results.append(
                TaskEvalResult(
                    task_id=task.task_id,
                    domain=task.domain,
                    split=task.split,
                    execution_ok=True,
                    task_passed=passed,
                    output=out,
                    expected=task.expected_output,
                    latency_ms=resp.latency_ms,
                    tokens=resp.usage.total_tokens,
                    cost_usd=resp.cost_usd,
                )
            )
            if record_traces and self.memory:
                self.memory.append_trace(
                    ExecutionTrace(
                        task_id=task.task_id,
                        domain=task.domain,
                        split=task.split,
                        skill_id=None,
                        skill_version=None,
                        model_id=connector.model_id,
                        inputs=task.inputs,
                        output=out,
                        expected_output=task.expected_output,
                        execution_ok=True,
                        task_passed=passed,
                        latency_ms=resp.latency_ms,
                        tokens=resp.usage.total_tokens,
                        cost_usd=resp.cost_usd,
                    )
                )

        summary = summarize_results(
            task_outcomes=[r.task_passed for r in results],
            exec_outcomes=[r.execution_ok for r in results],
            latencies_ms=[r.latency_ms for r in results],
            tokens=[r.tokens for r in results],
            costs_usd=[r.cost_usd for r in results],
        )
        return EvaluationReport(
            split=split_label,
            domain=tasks[0].domain if tasks and len({t.domain for t in tasks}) == 1 else None,
            model_id=connector.model_id,
            skill_id=None,
            skill_version=None,
            metrics=summary,
            results=results,
        )

    def evaluate_skill(
        self,
        skill: SkillSpec,
        tasks: list[BenchmarkTask],
        *,
        connector: ModelConnector | None = None,
        baseline_report: EvaluationReport | None = None,
        split_label: str | None = None,
        record_traces: bool = True,
    ) -> EvaluationReport:
        """Evaluate a specific skill version against immutable benchmark tasks."""
        results: list[TaskEvalResult] = []
        model_id = connector.model_id if connector else "sandbox-deterministic"
        comp = skill.complexity_score()

        batch_outcomes: list[ExecutionOutcome] | None = None
        if skill.kind == SkillKind.CODE and len(tasks) > 1:
            valid_indices: list[int] = []
            valid_inputs: list[dict[str, Any]] = []
            pre_outcomes: dict[int, ExecutionOutcome] = {}
            for idx, task in enumerate(tasks):
                try:
                    jsonschema.validate(instance=task.inputs, schema=skill.input_schema)
                    valid_indices.append(idx)
                    valid_inputs.append(task.inputs)
                except jsonschema.ValidationError as exc:
                    pre_outcomes[idx] = ExecutionOutcome(
                        ok=False,
                        error=f"Input contract violation: {exc.message}",
                        skill_id=skill.skill_id,
                        skill_version=skill.version,
                    )
            if valid_inputs:
                sb_results = self.execution_engine.sandbox.execute_code_batch(
                    code=skill.code or "",
                    inputs_list=valid_inputs,
                    permissions=skill.permissions,
                    limits=skill.resource_limits,
                )
                for idx, sb_res in zip(valid_indices, sb_results):
                    out_obj = ExecutionOutcome(
                        ok=sb_res.ok,
                        output=sb_res.output,
                        error=sb_res.error,
                        latency_ms=sb_res.latency_ms,
                        skill_id=skill.skill_id,
                        skill_version=skill.version,
                    )
                    if out_obj.ok:
                        try:
                            jsonschema.validate(instance=out_obj.output, schema=skill.output_schema)
                        except jsonschema.ValidationError as exc:
                            out_obj.ok = False
                            out_obj.error = f"Output contract violation: {exc.message}"
                    pre_outcomes[idx] = out_obj
            batch_outcomes = [pre_outcomes[i] for i in range(len(tasks))]

        for idx, task in enumerate(tasks):
            outcome = (
                batch_outcomes[idx]
                if batch_outcomes is not None
                else self.execution_engine.execute_skill(
                    skill,
                    task.inputs,
                    connector_override=connector,
                )
            )
            passed = outcome.ok and deterministic_match(outcome.output, task.expected_output)
            results.append(
                TaskEvalResult(
                    task_id=task.task_id,
                    domain=task.domain,
                    split=task.split,
                    execution_ok=outcome.ok,
                    task_passed=passed,
                    output=outcome.output,
                    expected=task.expected_output,
                    error=outcome.error,
                    latency_ms=outcome.latency_ms,
                    tokens=outcome.tokens,
                    cost_usd=outcome.cost_usd,
                )
            )
            if record_traces and self.memory:
                self.memory.append_trace(
                    ExecutionTrace(
                        task_id=task.task_id,
                        domain=task.domain,
                        split=task.split,
                        skill_id=skill.skill_id,
                        skill_version=skill.version,
                        model_id=model_id,
                        inputs=task.inputs,
                        output=outcome.output,
                        expected_output=task.expected_output,
                        execution_ok=outcome.ok,
                        task_passed=passed,
                        error=outcome.error,
                        latency_ms=outcome.latency_ms,
                        tokens=outcome.tokens,
                        cost_usd=outcome.cost_usd,
                    )
                )

        base_outcomes = (
            [r.task_passed for r in baseline_report.results]
            if baseline_report and len(baseline_report.results) == len(results)
            else None
        )
        summary = summarize_results(
            task_outcomes=[r.task_passed for r in results],
            exec_outcomes=[r.execution_ok for r in results],
            latencies_ms=[r.latency_ms for r in results],
            tokens=[r.tokens for r in results],
            costs_usd=[r.cost_usd for r in results],
            skill_reused_flags=[True] * len(results),
            baseline_outcomes=base_outcomes,
            complexities=[comp] * len(results),
        )
        return EvaluationReport(
            split=split_label or (tasks[0].split if tasks else "unknown"),
            domain=tasks[0].domain if tasks and len({t.domain for t in tasks}) == 1 else None,
            model_id=model_id,
            skill_id=skill.skill_id,
            skill_version=skill.version,
            metrics=summary,
            results=results,
        )
