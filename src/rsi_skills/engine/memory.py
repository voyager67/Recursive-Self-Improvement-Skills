"""Append-only execution trace store, immutable cycle audit logs, and validated lessons."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field
from rsi_skills._compat import from_json, to_json


class ExecutionTrace(BaseModel):
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    task_id: str
    domain: str
    split: str
    skill_id: str | None
    skill_version: str | None
    model_id: str
    inputs: dict[str, Any]
    output: dict[str, Any]
    expected_output: dict[str, Any] | None = None
    execution_ok: bool
    task_passed: bool
    error: str | None = None
    latency_ms: float = 0.0
    tokens: int = 0
    cost_usd: float = 0.0


class CycleAuditRecord(BaseModel):
    """Immutable record of every recursive improvement cycle decision."""

    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    cycle_id: str
    generation: int
    recursion_level: str  # "L1" | "L2" | "L3"
    target_skill_id: str
    baseline_version: str
    candidate_version: str
    hypothesis: str
    diagnosis_summary: str
    dev_baseline_score: float
    dev_candidate_score: float
    regression_rate: float
    held_out_baseline_score: float | None = None
    held_out_candidate_score: float | None = None
    cost_usd: float = 0.0
    decision: str  # "ACCEPTED" | "REJECTED" | "ROLLED_BACK"
    decision_reason: str
    seed: int = 42
    meta_policy_id: str = "default"


class MemoryStore:
    """Append-only JSONL persistence for traces, audit logs, and validated lessons."""

    def __init__(self, root_dir: Path | str) -> None:
        self.root_dir = Path(root_dir)
        self.memory_dir = self.root_dir / "memory"
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        self.traces_path = self.memory_dir / "execution_traces.jsonl"
        self.audit_path = self.memory_dir / "cycle_audit.jsonl"
        self.lessons_path = self.memory_dir / "validated_lessons.jsonl"

    def append_trace(self, trace: ExecutionTrace) -> None:
        with self.traces_path.open("a", encoding="utf-8") as fh:
            fh.write(to_json(trace) + "\n")

    def append_audit(self, record: CycleAuditRecord) -> None:
        with self.audit_path.open("a", encoding="utf-8") as fh:
            fh.write(to_json(record) + "\n")

    def append_lesson(self, domain: str, pattern: str, fix_summary: str, evidence_cycle: str) -> None:
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "domain": domain,
            "pattern": pattern,
            "fix_summary": fix_summary,
            "evidence_cycle": evidence_cycle,
        }
        with self.lessons_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry) + "\n")

    def load_audit_records(self) -> list[CycleAuditRecord]:
        if not self.audit_path.exists():
            return []
        records: list[CycleAuditRecord] = []
        for line in self.audit_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                records.append(from_json(CycleAuditRecord, line))
        return records

    def load_lessons(self, domain: str | None = None) -> list[dict[str, Any]]:
        if not self.lessons_path.exists():
            return []
        lessons = [
            json.loads(line)
            for line in self.lessons_path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        if domain:
            return [ls for ls in lessons if ls.get("domain") == domain]
        return lessons
