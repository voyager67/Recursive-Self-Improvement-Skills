"""Formal machine-readable Skill Schema for RSI-Skills (Pydantic v1 & v2 compatible)."""

from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, root_validator, validator

from rsi_skills._compat import json_schema_of, to_dict

SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$")
SKILL_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{1,127}$")


class SkillKind(str, Enum):
    CODE = "code"
    DECLARATIVE = "declarative"
    MODEL_INVOCATION = "model_invocation"
    COMPOSITE = "composite"


class SkillLevel(str, Enum):
    L0_TASK = "L0"
    L1_IMPROVEMENT = "L1"
    L2_META = "L2"
    L3_RECURSIVE = "L3"


class SkillStatus(str, Enum):
    DRAFT = "draft"
    CANDIDATE = "candidate"
    ACTIVE = "active"
    DEPRECATED = "deprecated"
    RETIRED = "retired"
    ROLLED_BACK = "rolled_back"


class PermissionSet(BaseModel):
    """Least-privilege capability permissions for a skill."""

    allow_network: bool = False
    allow_filesystem_read: bool = False
    allow_filesystem_write: bool = False
    allow_subprocess: bool = False
    allowed_imports: list[str] = Field(
        default_factory=lambda: [
            "re",
            "json",
            "math",
            "statistics",
            "collections",
            "itertools",
            "functools",
            "datetime",
            "decimal",
            "heapq",
            "bisect",
            "string",
        ]
    )
    requires_human_approval: bool = False


class ResourceLimits(BaseModel):
    """Per-invocation resource limits."""

    timeout_sec: float = Field(default=3.0, gt=0.05, le=30.0)
    max_memory_mb: int = Field(default=128, ge=32, le=1024)
    max_cpu_sec: int = Field(default=2, ge=1, le=30)
    max_tokens: int = Field(default=2048, ge=64, le=65536)


class SkillTestCase(BaseModel):
    """Deterministic unit test embedded with a skill specification."""

    name: str
    inputs: dict[str, Any]
    expected_output: dict[str, Any]
    description: str = ""


class CompositeStep(BaseModel):
    """Single step in a composite skill DAG."""

    step_id: str
    skill_id: str
    skill_version: str | None = None
    input_mapping: dict[str, str] = Field(
        default_factory=dict,
        description="Maps child skill input key -> dot-path in {'inputs', 'steps.<id>'}.",
    )


class PerformanceSnapshot(BaseModel):
    """Recorded evaluation point in a skill's performance history."""

    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    split: str
    model_id: str
    task_success_rate: float = Field(ge=0.0, le=1.0)
    execution_success_rate: float = Field(ge=0.0, le=1.0)
    regression_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    avg_latency_ms: float = Field(default=0.0, ge=0.0)
    total_tokens: int = Field(default=0, ge=0)
    cost_usd: float = Field(default=0.0, ge=0.0)
    sample_size: int = Field(default=0, ge=0)
    notes: str = ""


class ModelCompatibility(BaseModel):
    """Tracks observed compatibility and optional adaptation metadata per model."""

    model_id: str
    compatible: bool = True
    observed_success_rate: float | None = Field(default=None, ge=0.0, le=1.0)
    notes: str = ""


class SkillSpec(BaseModel):
    """Formal, versioned, machine-readable skill specification."""

    skill_id: str = Field(..., min_length=2, max_length=128)
    name: str = Field(..., min_length=2, max_length=128)
    version: str = Field(default="0.1.0")
    kind: SkillKind
    level: SkillLevel = SkillLevel.L0_TASK
    status: SkillStatus = SkillStatus.DRAFT
    domain: str = Field(..., min_length=2, max_length=64)
    purpose: str
    description: str
    tags: list[str] = Field(default_factory=list)

    input_schema: dict[str, Any] = Field(default_factory=lambda: {"type": "object"})
    output_schema: dict[str, Any] = Field(default_factory=lambda: {"type": "object"})
    preconditions: list[str] = Field(default_factory=list)
    expected_capability: str = ""

    code: str | None = None
    declarative_rules: dict[str, Any] | None = None
    prompt_template: str | None = None
    composite_steps: list[CompositeStep] = Field(default_factory=list)

    dependencies: list[str] = Field(default_factory=list)
    model_requirements: list[str] = Field(default_factory=list)
    permissions: PermissionSet = Field(default_factory=PermissionSet)
    resource_limits: ResourceLimits = Field(default_factory=ResourceLimits)

    test_suite: list[SkillTestCase] = Field(default_factory=list)
    evaluation_metrics: list[str] = Field(
        default_factory=lambda: ["task_success_rate", "execution_success_rate", "latency_ms"]
    )

    parent_skill_id: str | None = None
    parent_version: str | None = None
    derived_from: list[str] = Field(default_factory=list)
    rollback_version: str | None = None
    author: str = "system"
    generator: str = "manual"
    generation: int = Field(default=0, ge=0)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    creation_rationale: str = ""
    performance_history: list[PerformanceSnapshot] = Field(default_factory=list)
    known_limitations: list[str] = Field(default_factory=list)
    compatibility: list[ModelCompatibility] = Field(default_factory=list)

    @validator("skill_id")
    def _validate_skill_id(cls, v: str) -> str:  # noqa: N805
        if ".." in v or "/" in v or "\\" in v or not SKILL_ID_RE.match(v):
            raise ValueError(f"Unsafe or invalid skill_id (no path traversal allowed): {v!r}")
        return v

    @validator("version")
    def _validate_semver(cls, v: str) -> str:  # noqa: N805
        if not SEMVER_RE.match(v):
            raise ValueError(f"Invalid semantic version: {v!r}")
        return v

    @root_validator(skip_on_failure=True)
    def _validate_kind_payload(cls, values: dict[str, Any]) -> dict[str, Any]:  # noqa: N805
        kind = values.get("kind")
        code = values.get("code")
        declarative_rules = values.get("declarative_rules")
        prompt_template = values.get("prompt_template")
        composite_steps = values.get("composite_steps") or []

        if kind == SkillKind.CODE and not (code and str(code).strip()):
            raise ValueError("kind='code' requires non-empty 'code' defining run(inputs).")
        if kind == SkillKind.DECLARATIVE and not declarative_rules:
            raise ValueError("kind='declarative' requires non-empty 'declarative_rules'.")
        if kind == SkillKind.MODEL_INVOCATION and not (
            prompt_template and str(prompt_template).strip()
        ):
            raise ValueError("kind='model_invocation' requires non-empty 'prompt_template'.")
        if kind == SkillKind.COMPOSITE and len(composite_steps) < 2:
            raise ValueError("kind='composite' requires at least 2 composite_steps.")
        return values

    def content_hash(self) -> str:
        """Deterministic SHA-256 hash of the skill's executable/behavioral payload."""
        h = hashlib.sha256()
        h.update(self.kind.value.encode("utf-8"))
        h.update((self.code or "").encode("utf-8"))
        h.update(str(self.declarative_rules or "").encode("utf-8"))
        h.update((self.prompt_template or "").encode("utf-8"))
        h.update(str([to_dict(s) for s in self.composite_steps]).encode("utf-8"))
        return h.hexdigest()[:16]

    def complexity_score(self) -> int:
        """Simple, deterministic complexity measure."""
        if self.kind == SkillKind.CODE and self.code:
            return sum(
                1 for ln in self.code.splitlines() if ln.strip() and not ln.strip().startswith("#")
            )
        if self.kind == SkillKind.DECLARATIVE and self.declarative_rules:
            return len(str(self.declarative_rules)) // 25 + 1
        if self.kind == SkillKind.MODEL_INVOCATION and self.prompt_template:
            return len(self.prompt_template.split())
        if self.kind == SkillKind.COMPOSITE:
            return len(self.composite_steps) * 5
        return 1

    def next_patch_version(self) -> str:
        major, minor, patch = (int(x) for x in self.version.split("-")[0].split("."))
        return f"{major}.{minor}.{patch + 1}"

    def next_minor_version(self) -> str:
        major, minor, _ = (int(x) for x in self.version.split("-")[0].split("."))
        return f"{major}.{minor + 1}.0"

    @classmethod
    def export_json_schema(cls) -> dict[str, Any]:
        return json_schema_of(cls)
