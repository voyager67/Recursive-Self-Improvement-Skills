"""Contract-validated ExecutionEngine supporting all 4 skill kinds."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

import jsonschema

from rsi_skills.models.connector import ModelConnector, ModelRequest
from rsi_skills.sandbox.executor import SandboxExecutor
from rsi_skills.sandbox.policy import sanitize_untrusted_text
from rsi_skills.skills.registry import SkillRegistry
from rsi_skills.skills.schema import SkillKind, SkillSpec


@dataclass
class ExecutionOutcome:
    ok: bool
    output: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
    latency_ms: float = 0.0
    tokens: int = 0
    cost_usd: float = 0.0
    skill_id: str | None = None
    skill_version: str | None = None
    step_traces: list[dict[str, Any]] = field(default_factory=list)


def _resolve_path(context: dict[str, Any], path: str) -> Any:
    curr: Any = context
    for part in path.split("."):
        if isinstance(curr, dict) and part in curr:
            curr = curr[part]
        else:
            raise KeyError(f"Path '{path}' not found at segment '{part}'.")
    return curr


class ExecutionEngine:
    """Executes code, declarative, model_invocation, and composite skills with schema validation."""

    def __init__(
        self,
        registry: SkillRegistry,
        sandbox: SandboxExecutor,
        connector: ModelConnector | None = None,
    ) -> None:
        self.registry = registry
        self.sandbox = sandbox
        self.connector = connector

    def execute_skill(
        self,
        skill: SkillSpec,
        inputs: dict[str, Any],
        *,
        connector_override: ModelConnector | None = None,
        _depth: int = 0,
    ) -> ExecutionOutcome:
        if _depth > 5:
            return ExecutionOutcome(
                ok=False,
                error="Composite skill nesting depth exceeded (>5).",
                skill_id=skill.skill_id,
                skill_version=skill.version,
            )

        # Validate input contract
        try:
            jsonschema.validate(instance=inputs, schema=skill.input_schema)
        except jsonschema.ValidationError as exc:
            return ExecutionOutcome(
                ok=False,
                error=f"Input contract violation: {exc.message}",
                skill_id=skill.skill_id,
                skill_version=skill.version,
            )

        if skill.kind == SkillKind.CODE:
            outcome = self._run_code(skill, inputs)
        elif skill.kind == SkillKind.DECLARATIVE:
            outcome = self._run_declarative(skill, inputs)
        elif skill.kind == SkillKind.MODEL_INVOCATION:
            outcome = self._run_model(skill, inputs, connector_override or self.connector)
        elif skill.kind == SkillKind.COMPOSITE:
            outcome = self._run_composite(skill, inputs, connector_override, _depth)
        else:
            outcome = ExecutionOutcome(ok=False, error=f"Unsupported skill kind: {skill.kind}")

        outcome.skill_id = skill.skill_id
        outcome.skill_version = skill.version

        # Validate output contract if execution succeeded
        if outcome.ok:
            try:
                jsonschema.validate(instance=outcome.output, schema=skill.output_schema)
            except jsonschema.ValidationError as exc:
                outcome.ok = False
                outcome.error = f"Output contract violation: {exc.message}"
        return outcome

    def _run_code(self, skill: SkillSpec, inputs: dict[str, Any]) -> ExecutionOutcome:
        res = self.sandbox.execute_code(
            code=skill.code or "",
            inputs=inputs,
            permissions=skill.permissions,
            limits=skill.resource_limits,
        )
        return ExecutionOutcome(
            ok=res.ok,
            output=res.output,
            error=res.error,
            latency_ms=res.latency_ms,
        )

    def _run_declarative(self, skill: SkillSpec, inputs: dict[str, Any]) -> ExecutionOutcome:
        """Deterministic rule/mapping interpreter for declarative skills."""
        t0 = time.perf_counter()
        rules = skill.declarative_rules or {}
        out: dict[str, Any] = {}
        try:
            mappings = rules.get("field_transforms", {})
            for out_key, spec in mappings.items():
                src_key = spec.get("source", out_key)
                val = inputs.get(src_key, spec.get("default"))
                for op in spec.get("ops", []):
                    if op == "strip" and isinstance(val, str):
                        val = val.strip()
                    elif op == "lower" and isinstance(val, str):
                        val = val.lower()
                    elif op == "upper" and isinstance(val, str):
                        val = val.upper()
                    elif op == "round2" and isinstance(val, (int, float)):
                        val = round(float(val), 2)
                out[out_key] = val
            if "static_fields" in rules:
                out.update(rules["static_fields"])
            elapsed = (time.perf_counter() - t0) * 1000.0
            return ExecutionOutcome(ok=True, output=out, latency_ms=round(elapsed, 3))
        except Exception as exc:  # noqa: BLE001
            elapsed = (time.perf_counter() - t0) * 1000.0
            return ExecutionOutcome(ok=False, error=str(exc), latency_ms=round(elapsed, 3))

    def _run_model(
        self,
        skill: SkillSpec,
        inputs: dict[str, Any],
        connector: ModelConnector | None,
    ) -> ExecutionOutcome:
        if connector is None:
            return ExecutionOutcome(ok=False, error="No ModelConnector configured.")
        safe_inputs = {
            k: sanitize_untrusted_text(str(v)) if isinstance(v, str) else v
            for k, v in inputs.items()
        }
        try:
            prompt = (skill.prompt_template or "").format(**safe_inputs)
        except KeyError as exc:
            return ExecutionOutcome(ok=False, error=f"Prompt template missing input key: {exc}")

        resp = connector.complete(
            ModelRequest(
                system_prompt=f"Execute skill '{skill.name}'. Return valid JSON matching schema.",
                user_prompt=prompt,
                max_tokens=skill.resource_limits.max_tokens,
                json_schema=skill.output_schema,
                metadata={"task_kind": skill.domain, "task_input": inputs},
            )
        )
        out = resp.parsed_json if resp.parsed_json is not None else {"text": resp.text}
        return ExecutionOutcome(
            ok=True,
            output=out,
            latency_ms=resp.latency_ms,
            tokens=resp.usage.total_tokens,
            cost_usd=resp.cost_usd,
        )

    def _run_composite(
        self,
        skill: SkillSpec,
        inputs: dict[str, Any],
        connector_override: ModelConnector | None,
        depth: int,
    ) -> ExecutionOutcome:
        ctx: dict[str, Any] = {"inputs": inputs, "steps": {}}
        total_lat = 0.0
        total_tok = 0
        total_cost = 0.0
        traces: list[dict[str, Any]] = []
        last_output: dict[str, Any] = {}

        for step in skill.composite_steps:
            child = self.registry.get(step.skill_id, step.skill_version)
            if child is None:
                return ExecutionOutcome(
                    ok=False,
                    error=f"Composite step '{step.step_id}' references missing skill '{step.skill_id}'.",
                    latency_ms=round(total_lat, 3),
                    tokens=total_tok,
                    cost_usd=round(total_cost, 8),
                    step_traces=traces,
                )
            try:
                child_inputs = {
                    k: _resolve_path(ctx, path) for k, path in step.input_mapping.items()
                }
            except KeyError as exc:
                return ExecutionOutcome(
                    ok=False,
                    error=f"Composite step '{step.step_id}' input mapping error: {exc}",
                    latency_ms=round(total_lat, 3),
                    step_traces=traces,
                )
            res = self.execute_skill(
                child,
                child_inputs,
                connector_override=connector_override,
                _depth=depth + 1,
            )
            total_lat += res.latency_ms
            total_tok += res.tokens
            total_cost += res.cost_usd
            traces.append(
                {
                    "step_id": step.step_id,
                    "skill_id": child.skill_id,
                    "skill_version": child.version,
                    "ok": res.ok,
                    "error": res.error,
                }
            )
            if not res.ok:
                return ExecutionOutcome(
                    ok=False,
                    error=f"Composite step '{step.step_id}' ({child.skill_id}@{child.version}) failed: {res.error}",
                    latency_ms=round(total_lat, 3),
                    tokens=total_tok,
                    cost_usd=round(total_cost, 8),
                    step_traces=traces,
                )
            ctx["steps"][step.step_id] = res.output
            last_output = res.output

        return ExecutionOutcome(
            ok=True,
            output=last_output,
            latency_ms=round(total_lat, 3),
            tokens=total_tok,
            cost_usd=round(total_cost, 8),
            step_traces=traces,
        )
