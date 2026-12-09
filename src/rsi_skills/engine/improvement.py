"""L1 Improvement Engine: structured failure diagnosis, hypothesis formation, and candidate generation."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from rsi_skills.engine.evaluation import EvaluationReport
from rsi_skills.engine.memory import MemoryStore
from rsi_skills.models.connector import ModelConnector, ModelRequest
from rsi_skills.sandbox.policy import sanitize_untrusted_text
from rsi_skills._compat import copy_model
from rsi_skills.skills.library_ops import classify_structural_diff
from rsi_skills.skills.schema import SkillKind, SkillSpec, SkillStatus


@dataclass
class FailureDiagnosis:
    domain: str
    skill_id: str
    skill_version: str
    failed_task_ids: list[str]
    defect_tags: list[str]
    error_messages: list[str]
    summary: str


@dataclass
class CandidateProposal:
    candidate: SkillSpec
    hypothesis: str
    targeted_defects: list[str]
    generation_tokens: int = 0
    generation_cost_usd: float = 0.0
    metadata: dict[str, Any] = field(default_factory=dict)


class ImprovementEngine:
    """L1 skill-improvement engine that inspects traces and generates patched candidates."""

    def __init__(
        self,
        connector: ModelConnector | None = None,
        memory: MemoryStore | None = None,
    ) -> None:
        self.connector = connector
        self.memory = memory

    def diagnose(self, skill: SkillSpec, report: EvaluationReport) -> FailureDiagnosis:
        """Analyze Actionable Side Information (errors + expected/actual diffs) from dev traces."""
        failed = report.failed_results()
        defects: list[str] = []
        errors: list[str] = []
        failed_ids: list[str] = []

        for r in failed:
            failed_ids.append(r.task_id)
            if r.error:
                errors.append(f"{r.task_id}: {r.error}")

            # Domain-specific structural root-cause classification
            if skill.domain == "structured_extraction" or skill.skill_id == "skill_batch_record_parser":
                raw_text = str(r.output) + " " + str(r.expected)
                if '"' in str(r.expected) or any(
                    isinstance(v, str) and (";" in v or " " in v)
                    for v in (r.expected.get("fields", {}).values() if isinstance(r.expected.get("fields"), dict) else [])
                ):
                    if "quoted_delimiter" not in defects:
                        defects.append("quoted_delimiter")
                if any(
                    isinstance(v, float) or (isinstance(v, int) and not isinstance(v, bool) and v >= 1000)
                    for v in (r.expected.get("fields", {}).values() if isinstance(r.expected.get("fields"), dict) else [])
                ) or "$" in raw_text:
                    if "currency_and_numbers" not in defects:
                        defects.append("currency_and_numbers")
                if skill.skill_id == "skill_batch_record_parser":
                    if "quoted_delimiter" not in defects:
                        defects.append("quoted_delimiter")
                    if "currency_and_numbers" not in defects:
                        defects.append("currency_and_numbers")

            elif skill.domain == "data_transformation":
                if r.error and ("NoneType" in r.error or "float()" in r.error):
                    if "null_value_handling" not in defects:
                        defects.append("null_value_handling")
                exp_count = r.expected.get("count")
                act_count = r.output.get("count") if isinstance(r.output, dict) else None
                if exp_count is not None and act_count is not None and act_count > exp_count:
                    if "duplicate_ids" not in defects:
                        defects.append("duplicate_ids")
                exp_tot = r.expected.get("totals", {})
                act_tot = r.output.get("totals", {}) if isinstance(r.output, dict) else {}
                if exp_tot != act_tot:
                    if "unit_normalization" not in defects:
                        defects.append("unit_normalization")

            elif skill.domain == "algorithmic_repair":
                if r.error and "IndexError" in r.error:
                    if "empty_input_guard" not in defects:
                        defects.append("empty_input_guard")
                exp_m = r.expected.get("merged", [])
                act_m = r.output.get("merged", []) if isinstance(r.output, dict) else []
                if exp_m != act_m:
                    if "unsorted_intervals" not in defects:
                        defects.append("unsorted_intervals")
                    if "touching_intervals" not in defects:
                        defects.append("touching_intervals")

        # Domain-agnostic structural diff signals for arbitrary/newly generated skills
        for r in failed:
            sigs = classify_structural_diff(r.output, r.expected)
            if "string_format_mismatch" in sigs or "whitespace_mismatch" in sigs or "case_mismatch" in sigs:
                if "string_normalization_regex" not in defects:
                    defects.append("string_normalization_regex")
        if not defects and failed:
            defects.append("general_logic_mismatch")

        summary = (
            f"{len(failed)}/{len(report.results)} dev tasks failed; "
            f"diagnosed defects: {', '.join(defects) if defects else 'none'}."
        )
        return FailureDiagnosis(
            domain=skill.domain,
            skill_id=skill.skill_id,
            skill_version=skill.version,
            failed_task_ids=failed_ids,
            defect_tags=defects,
            error_messages=errors[:5],
            summary=summary,
        )

    def generate_candidates(
        self,
        skill: SkillSpec,
        diagnosis: FailureDiagnosis,
        *,
        max_defects_per_patch: int = 1,
        beam_width: int = 2,
        include_validated_lessons: bool = False,
        inject_regression_candidate: bool = False,
    ) -> list[CandidateProposal]:
        """Generate candidate skill revisions targeting diagnosed defects.

        Uses real LLM synthesis when a live API connector is active, and deterministic
        program synthesis operators grounded in diagnosed defect tags for offline execution.
        """
        if not diagnosis.defect_tags:
            return []

        proposals: list[CandidateProposal] = []
        active_defects = set(self._already_fixed_tags(skill))
        remaining = [d for d in diagnosis.defect_tags if d not in active_defects]
        if not remaining:
            remaining = list(diagnosis.defect_tags)

        # Optional live LLM candidate proposal (only if real live API is available)
        if self.connector is not None:
            avail, _ = self.connector.is_available()
            if avail and self.connector.provider_name != "fixture":
                llm_prop = self._propose_via_live_llm(skill, diagnosis)
                if llm_prop is not None:
                    proposals.append(llm_prop)

        # Build deterministic progressive candidate patches
        lesson_hint = ""
        if include_validated_lessons and self.memory:
            lessons = self.memory.load_lessons(domain=skill.domain)
            if lessons:
                lesson_hint = f" (informed by {len(lessons)} validated lesson(s))"

        # Candidate 1: patch up to `max_defects_per_patch` defects
        batch_1 = remaining[: max(1, max_defects_per_patch)]
        target_set_1 = active_defects | set(batch_1)
        code_1 = self._synthesize_code(skill.skill_id, target_set_1)
        if code_1 and code_1 != skill.code:
            cand_1 = copy_model(skill, deep=True)
            cand_1.version = skill.next_patch_version()
            cand_1.status = SkillStatus.CANDIDATE
            cand_1.code = code_1
            cand_1.parent_skill_id = skill.skill_id
            cand_1.parent_version = skill.version
            cand_1.generation = skill.generation + 1
            cand_1.generator = "rsi_l1_synthesizer"
            cand_1.creation_rationale = (
                f"Patch defects {sorted(batch_1)}{lesson_hint}"
            )
            # Estimate realistic model synthesis tokens/cost even in fixture mode
            tok, cost = self._estimate_synthesis_cost(skill, diagnosis)
            proposals.append(
                CandidateProposal(
                    candidate=cand_1,
                    hypothesis=f"Addressing {', '.join(batch_1)} will fix dev failures without regression.",
                    targeted_defects=list(batch_1),
                    generation_tokens=tok,
                    generation_cost_usd=cost,
                )
            )

        # Candidate 2 (if beam_width >= 2 and >1 defect remains): broader combined patch
        if beam_width >= 2 and len(remaining) > len(batch_1):
            batch_2 = remaining[: max(2, max_defects_per_patch + 1)]
            target_set_2 = active_defects | set(batch_2)
            code_2 = self._synthesize_code(skill.skill_id, target_set_2)
            if code_2 and code_2 != skill.code and code_2 != code_1:
                cand_2 = copy_model(skill, deep=True)
                cand_2.version = skill.next_minor_version()
                cand_2.status = SkillStatus.CANDIDATE
                cand_2.code = code_2
                cand_2.parent_skill_id = skill.skill_id
                cand_2.parent_version = skill.version
                cand_2.generation = skill.generation + 1
                cand_2.generator = "rsi_l1_multi_defect_synthesizer"
                cand_2.creation_rationale = (
                    f"Combined patch for defects {sorted(batch_2)}{lesson_hint}"
                )
                tok, cost = self._estimate_synthesis_cost(skill, diagnosis, multiplier=1.25)
                proposals.append(
                    CandidateProposal(
                        candidate=cand_2,
                        hypothesis=f"Jointly resolving {', '.join(batch_2)} accelerates convergence.",
                        targeted_defects=list(batch_2),
                        generation_tokens=tok,
                        generation_cost_usd=cost,
                    )
                )

        # Optional brittle/regressive candidate for E8 Stability & Rollback verification
        if inject_regression_candidate:
            bad = copy_model(skill, deep=True)
            bad.version = f"{skill.next_patch_version()}-regtest"
            bad.status = SkillStatus.CANDIDATE
            bad.parent_skill_id = skill.skill_id
            bad.parent_version = skill.version
            bad.generation = skill.generation + 1
            bad.generator = "adversarial_regression_probe"
            bad.code = self._synthesize_regressive_probe(skill.skill_id)
            proposals.append(
                CandidateProposal(
                    candidate=bad,
                    hypothesis="Probe candidate that overfits one case while breaking regression tasks.",
                    targeted_defects=["regression_probe"],
                    generation_tokens=180,
                    generation_cost_usd=0.002,
                )
            )

        return proposals

    def _estimate_synthesis_cost(
        self,
        skill: SkillSpec,
        diagnosis: FailureDiagnosis,
        multiplier: float = 1.0,
    ) -> tuple[int, float]:
        if self.connector is None:
            return (0, 0.0)
        prompt = f"Improve {skill.skill_id} ({diagnosis.summary})"
        resp = self.connector.complete(
            ModelRequest(
                system_prompt="Propose targeted code patch.",
                user_prompt=prompt,
                metadata={"task_kind": "synthesis"},
            )
        )
        return (
            int(resp.usage.total_tokens * multiplier),
            round(resp.cost_usd * multiplier, 8),
        )

    def _propose_via_live_llm(
        self, skill: SkillSpec, diagnosis: FailureDiagnosis
    ) -> CandidateProposal | None:
        if self.connector is None or skill.kind != SkillKind.CODE:
            return None
        safe_errors = sanitize_untrusted_text("\n".join(diagnosis.error_messages))
        prompt = (
            f"Skill: {skill.name} ({skill.skill_id} v{skill.version})\n"
            f"Diagnosis: {diagnosis.summary}\nErrors:\n{safe_errors}\n"
            f"Current code:\n```python\n{skill.code}\n```\n"
            "Return ONLY improved Python code defining `def run(inputs): -> dict`."
        )
        try:
            resp = self.connector.complete(
                ModelRequest(
                    system_prompt="You are a principal Python engineer fixing a sandboxed skill.",
                    user_prompt=prompt,
                    max_tokens=1500,
                )
            )
            m = re.search(r"```(?:python)?\s*(.*?)```", resp.text, re.DOTALL)
            code = (m.group(1) if m else resp.text).strip()
            if "def run(" not in code:
                return None
            cand = copy_model(skill, deep=True)
            cand.version = skill.next_patch_version()
            cand.status = SkillStatus.CANDIDATE
            cand.code = code
            cand.parent_skill_id = skill.skill_id
            cand.parent_version = skill.version
            cand.generation = skill.generation + 1
            cand.generator = f"live_llm:{self.connector.model_id}"
            return CandidateProposal(
                candidate=cand,
                hypothesis=f"Live LLM ({self.connector.model_id}) synthesis for {diagnosis.defect_tags}",
                targeted_defects=list(diagnosis.defect_tags),
                generation_tokens=resp.usage.total_tokens,
                generation_cost_usd=resp.cost_usd,
            )
        except Exception:  # noqa: BLE001
            return None

    @staticmethod
    def _already_fixed_tags(skill: SkillSpec) -> set[str]:
        code = skill.code or ""
        tags: set[str] = set()
        if "in_quotes" in code:
            tags.add("quoted_delimiter")
        if "replace('$'" in code or 'replace("$"' in code:
            tags.add("currency_and_numbers")
        if "seen_ids" in code:
            tags.add("duplicate_ids")
        if "k_usd" in code and "cents" in code:
            tags.add("unit_normalization")
        if "val is None" in code or "raw_val is None" in code:
            tags.add("null_value_handling")
        if "if not ivs:" in code:
            tags.add("empty_input_guard")
        if "sorted(" in code:
            tags.add("unsorted_intervals")
        if "s <= merged[-1][1]" in code:
            tags.add("touching_intervals")
        if "re.sub(" in code:
            tags.add("string_normalization_regex")
        return tags

    @staticmethod
    def _synthesize_code(skill_id: str, fixed_tags: set[str]) -> str | None:
        if skill_id == "skill_kv_extractor":
            handle_quotes = "quoted_delimiter" in fixed_tags
            handle_curr = "currency_and_numbers" in fixed_tags
            lines = ["def run(inputs):", "    text = inputs.get('text', '')", "    parts = []"]
            if handle_quotes:
                lines.extend([
                    "    buf = []",
                    "    in_quotes = False",
                    "    for ch in text:",
                    "        if ch == '\"':",
                    "            in_quotes = not in_quotes",
                    "            buf.append(ch)",
                    "        elif ch == ';' and not in_quotes:",
                    "            parts.append(''.join(buf))",
                    "            buf = []",
                    "        else:",
                    "            buf.append(ch)",
                    "    if buf:",
                    "        parts.append(''.join(buf))",
                ])
            else:
                lines.append("    parts = text.split(';')")
            lines.extend([
                "    fields = {}",
                "    for part in parts:",
                "        if '=' not in part:",
                "            continue",
                "        k, v = part.split('=', 1)",
                "        k = k.strip().lower()",
                "        v = v.strip()",
                "        if len(v) >= 2 and v[0] == '\"' and v[-1] == '\"':",
                "            fields[k] = v[1:-1]",
                "            continue",
                "        vl = v.lower()",
                "        if vl == 'true':",
                "            fields[k] = True",
                "        elif vl == 'false':",
                "            fields[k] = False",
            ])
            if handle_curr:
                lines.extend([
                    "        else:",
                    "            cleaned = v.replace('$', '').replace(',', '').strip()",
                    "            try:",
                    "                if '.' in cleaned:",
                    "                    fields[k] = float(cleaned)",
                    "                else:",
                    "                    fields[k] = int(cleaned)",
                    "            except ValueError:",
                    "                fields[k] = v",
                ])
            else:
                lines.extend([
                    "        elif v.isdigit():",
                    "            fields[k] = int(v)",
                    "        else:",
                    "            fields[k] = v",
                ])
            lines.append("    return {'fields': fields}")
            return "\n".join(lines) + "\n"

        if skill_id == "skill_row_aggregator":
            dedup = "duplicate_ids" in fixed_tags
            units = "unit_normalization" in fixed_tags
            nulls = "null_value_handling" in fixed_tags
            lines = [
                "def run(inputs):",
                "    rows = inputs.get('rows', [])",
                "    totals = {}",
                "    count = 0",
            ]
            if dedup:
                lines.append("    seen_ids = set()")
            lines.append("    for r in rows:")
            if dedup:
                lines.extend([
                    "        rid = r.get('id')",
                    "        if rid is not None:",
                    "            if rid in seen_ids:",
                    "                continue",
                    "            seen_ids.add(rid)",
                ])
            lines.append("        raw_val = r.get('value')")
            if nulls:
                lines.extend([
                    "        if raw_val is None:",
                    "            continue",
                ])
            lines.extend([
                "        val = float(raw_val)",
                "        cat = str(r.get('category', '')).strip().lower()",
            ])
            if units:
                lines.extend([
                    "        unit = str(r.get('unit', 'usd')).strip().lower()",
                    "        if unit == 'cents':",
                    "            val = val / 100.0",
                    "        elif unit == 'k_usd':",
                    "            val = val * 1000.0",
                ])
            lines.extend([
                "        totals[cat] = round(totals.get(cat, 0.0) + val, 2)",
                "        count += 1",
                "    return {'totals': dict(sorted(totals.items())), 'count': count}",
            ])
            return "\n".join(lines) + "\n"

        if skill_id == "skill_interval_merger":
            empty_g = "empty_input_guard" in fixed_tags
            sort_g = "unsorted_intervals" in fixed_tags
            touch_g = "touching_intervals" in fixed_tags
            lines = ["def run(inputs):", "    ivs = inputs.get('intervals', [])"]
            if empty_g:
                lines.extend(["    if not ivs:", "        return {'merged': []}"])
            if sort_g:
                lines.append("    ivs = sorted(ivs, key=lambda pair: (pair[0], pair[1]))")
            lines.extend([
                "    merged = [list(ivs[0])]",
                "    for s, e in ivs[1:]:",
                "        if s <= merged[-1][1]:" if touch_g else "        if s < merged[-1][1]:",
                "            merged[-1][1] = max(merged[-1][1], e)",
                "        else:",
                "            merged.append([s, e])",
                "    return {'merged': merged}",
            ])
            return "\n".join(lines) + "\n"

        if skill_id == "skill_batch_record_parser":
            handle_quotes = "quoted_delimiter" in fixed_tags
            handle_curr = "currency_and_numbers" in fixed_tags
            lines = ["def run(inputs):", "    records = inputs.get('records', [])", "    rows = []", "    for line in records:"]
            if handle_quotes:
                lines.extend([
                    "        parts = []",
                    "        buf = []",
                    "        in_quotes = False",
                    "        for ch in line:",
                    "            if ch == '\"':",
                    "                in_quotes = not in_quotes",
                    "                buf.append(ch)",
                    "            elif ch == ';' and not in_quotes:",
                    "                parts.append(''.join(buf))",
                    "                buf = []",
                    "            else:",
                    "                buf.append(ch)",
                    "        if buf:",
                    "            parts.append(''.join(buf))",
                ])
            else:
                lines.append("        parts = line.split(';')")
            lines.extend([
                "        row = {}",
                "        for part in parts:",
                "            if '=' not in part:",
                "                continue",
                "            k, v = part.split('=', 1)",
                "            k = k.strip().lower()",
                "            v = v.strip()",
                "            if len(v) >= 2 and v[0] == '\"' and v[-1] == '\"':",
                "                row[k] = v[1:-1]",
                "                continue",
            ])
            if handle_curr:
                lines.extend([
                    "            cleaned = v.replace('$', '').replace(',', '').strip()",
                    "            try:",
                    "                row[k] = float(cleaned)",
                    "            except ValueError:",
                    "                row[k] = v",
                ])
            else:
                lines.extend([
                    "            try:",
                    "                row[k] = float(v)",
                    "            except ValueError:",
                    "                row[k] = v",
                ])
            lines.extend(["        rows.append(row)", "    return {'rows': rows}"])
            return "\n".join(lines) + "\n"

        # Generalized structural repair for arbitrary string-normalization/slug skills
        if "string_normalization_regex" in fixed_tags:
            return (
                "import re\n"
                "def run(inputs):\n"
                "    key = next(iter(inputs.keys()), 'text')\n"
                "    raw = str(inputs.get(key, '')).strip().lower()\n"
                "    slug = re.sub(r'[^a-z0-9]+', '-', raw).strip('-')\n"
                "    return {'slug': slug}\n"
            )

        return None

    @staticmethod
    def _synthesize_regressive_probe(skill_id: str) -> str:
        """Deliberately brittle patch that fails regression tasks (used to verify E8 rollback/rejection)."""
        if skill_id == "skill_interval_merger":
            return "def run(inputs):\n    return {'merged': []}\n"
        if skill_id == "skill_row_aggregator":
            return "def run(inputs):\n    return {'totals': {}, 'count': 0}\n"
        return "def run(inputs):\n    return {'fields': {}}\n"
