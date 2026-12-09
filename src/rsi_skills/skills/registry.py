"""Versioned, file-backed Skill Registry with retrieval, rollback, and retirement."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Iterable

from rsi_skills._compat import from_dict, to_json
from rsi_skills.skills.lifecycle import SkillLifecycleManager
from rsi_skills.skills.schema import SkillLevel, SkillSpec, SkillStatus


def _tokenize(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9_]+", text.lower()) if len(t) > 1}


class SkillRegistry:
    """Persistent, versioned storage and retrieval engine for SkillSpec objects."""

    def __init__(self, root_dir: Path | str) -> None:
        self.root_dir = Path(root_dir)
        self.skills_dir = self.root_dir / "skills"
        self.skills_dir.mkdir(parents=True, exist_ok=True)
        self._index: dict[str, dict[str, SkillSpec]] = {}
        self._load_all()

    def _skill_path(self, skill_id: str, version: str) -> Path:
        safe_id = re.sub(r"[^a-zA-Z0-9_.-]", "_", skill_id)
        safe_ver = re.sub(r"[^a-zA-Z0-9_.-]", "_", version)
        return self.skills_dir / safe_id / f"{safe_ver}.json"

    def _load_all(self) -> None:
        self._index.clear()
        if not self.skills_dir.exists():
            return
        for path in sorted(self.skills_dir.glob("*/*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            spec = from_dict(SkillSpec, data)
            self._index.setdefault(spec.skill_id, {})[spec.version] = spec

    def register(self, skill: SkillSpec, *, overwrite: bool = False) -> SkillSpec:
        """Persist a skill version. Refuses silent overwrites by default for immutability."""
        versions = self._index.setdefault(skill.skill_id, {})
        if skill.version in versions and not overwrite:
            raise ValueError(
                f"Skill {skill.skill_id}@{skill.version} already exists. "
                "Bump version instead of mutating an existing version."
            )
        path = self._skill_path(skill.skill_id, skill.version)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(to_json(skill, indent=2), encoding="utf-8")
        versions[skill.version] = skill
        return skill

    def get(self, skill_id: str, version: str | None = None) -> SkillSpec | None:
        """Fetch a specific version or the active (or latest) version of a skill."""
        versions = self._index.get(skill_id)
        if not versions:
            return None
        if version is not None:
            return versions.get(version)
        # Prefer ACTIVE version
        active = [s for s in versions.values() if s.status == SkillStatus.ACTIVE]
        if active:
            return sorted(active, key=lambda s: _semver_key(s.version))[-1]
        return sorted(versions.values(), key=lambda s: _semver_key(s.version))[-1]

    def list_versions(self, skill_id: str) -> list[SkillSpec]:
        versions = self._index.get(skill_id, {})
        return sorted(versions.values(), key=lambda s: _semver_key(s.version))

    def list_skills(
        self,
        *,
        domain: str | None = None,
        status: SkillStatus | None = None,
        level: SkillLevel | None = None,
        latest_only: bool = True,
    ) -> list[SkillSpec]:
        result: list[SkillSpec] = []
        for skill_id, versions in sorted(self._index.items()):
            candidates: Iterable[SkillSpec]
            if latest_only:
                chosen = self.get(skill_id)
                candidates = [chosen] if chosen else []
            else:
                candidates = versions.values()
            for spec in candidates:
                if domain and spec.domain != domain:
                    continue
                if status and spec.status != status:
                    continue
                if level and spec.level != level:
                    continue
                result.append(spec)
        return result

    def find_duplicate(self, candidate: SkillSpec, *, similarity_threshold: float = 0.85) -> SkillSpec | None:
        """Detect exact payload duplicates or high-overlap active skills in the same domain."""
        cand_hash = candidate.content_hash()
        cand_tokens = _tokenize(f"{candidate.name} {candidate.purpose} {' '.join(candidate.tags)}")
        for existing in self.list_skills(domain=candidate.domain, latest_only=True):
            if existing.skill_id == candidate.skill_id:
                continue
            if existing.status == SkillStatus.RETIRED:
                continue
            if existing.content_hash() == cand_hash:
                return existing
            ex_tokens = _tokenize(f"{existing.name} {existing.purpose} {' '.join(existing.tags)}")
            if cand_tokens and ex_tokens:
                jaccard = len(cand_tokens & ex_tokens) / len(cand_tokens | ex_tokens)
                if jaccard >= similarity_threshold:
                    return existing
        return None

    def retrieve(
        self,
        query: str,
        *,
        domain: str | None = None,
        level: SkillLevel = SkillLevel.L0_TASK,
        top_k: int = 3,
        performance_weight: float = 0.35,
        include_candidates: bool = False,
    ) -> list[tuple[SkillSpec, float]]:
        """Rank skills by lexical match, domain/tag fit, and historical success rate."""
        q_tokens = _tokenize(query)
        scored: list[tuple[SkillSpec, float]] = []
        allowed_statuses = {SkillStatus.ACTIVE}
        if include_candidates:
            allowed_statuses.add(SkillStatus.CANDIDATE)

        for spec in self.list_skills(domain=domain, level=level, latest_only=True):
            if spec.status not in allowed_statuses:
                continue
            doc_tokens = _tokenize(
                f"{spec.skill_id} {spec.name} {spec.purpose} {spec.description} {' '.join(spec.tags)}"
            )
            overlap = len(q_tokens & doc_tokens) / max(len(q_tokens), 1)
            domain_bonus = 0.25 if (domain and spec.domain == domain) else 0.0
            perf = 0.5
            if spec.performance_history:
                perf = spec.performance_history[-1].task_success_rate
            score = (1.0 - performance_weight) * (overlap + domain_bonus) + performance_weight * perf
            scored.append((spec, round(score, 4)))

        scored.sort(key=lambda pair: (-pair[1], pair[0].complexity_score()))
        return scored[:top_k]

    def activate(
        self,
        skill_id: str,
        version: str,
        *,
        verified_sandbox: bool,
        verified_regression: bool,
        reason: str = "",
    ) -> SkillSpec:
        """Promote a candidate version to ACTIVE and deprecate the previously ACTIVE version."""
        spec = self.get(skill_id, version)
        if spec is None:
            raise KeyError(f"Skill {skill_id}@{version} not found.")

        prev_active = [
            s
            for s in self.list_versions(skill_id)
            if s.status == SkillStatus.ACTIVE and s.version != version
        ]
        rollback_ver = prev_active[-1].version if prev_active else spec.rollback_version

        activated = SkillLifecycleManager.transition(
            spec,
            SkillStatus.ACTIVE,
            verified_sandbox=verified_sandbox,
            verified_regression=verified_regression,
            reason=reason,
        )
        activated.rollback_version = rollback_ver
        self.register(activated, overwrite=True)

        for old in prev_active:
            dep = SkillLifecycleManager.transition(
                old,
                SkillStatus.DEPRECATED,
                reason=f"Superseded by v{version}",
            )
            self.register(dep, overwrite=True)

        return activated

    def rollback(self, skill_id: str, reason: str = "Regression detected") -> SkillSpec:
        """Roll back the currently ACTIVE version to its recorded rollback_version."""
        current = self.get(skill_id)
        if current is None or current.status != SkillStatus.ACTIVE:
            raise ValueError(f"No ACTIVE version of {skill_id} to roll back.")
        if not current.rollback_version:
            raise ValueError(f"Skill {skill_id}@{current.version} has no rollback_version.")
        target = self.get(skill_id, current.rollback_version)
        if target is None:
            raise ValueError(f"Rollback target {skill_id}@{current.rollback_version} missing.")

        rolled = SkillLifecycleManager.transition(current, SkillStatus.ROLLED_BACK, reason=reason)
        self.register(rolled, overwrite=True)

        restored = SkillLifecycleManager.transition(
            target,
            SkillStatus.ACTIVE,
            verified_sandbox=True,
            verified_regression=True,
            reason=f"Restored via rollback from v{current.version}: {reason}",
        )
        self.register(restored, overwrite=True)
        return restored

    def retire(self, skill_id: str, version: str | None = None, reason: str = "Retired") -> SkillSpec:
        spec = self.get(skill_id, version)
        if spec is None:
            raise KeyError(f"Skill {skill_id} not found.")
        retired = SkillLifecycleManager.transition(spec, SkillStatus.RETIRED, reason=reason)
        self.register(retired, overwrite=True)
        return retired

    def export_agent_skill(
        self, skill_id: str, dest_dir: Path | str, version: str | None = None
    ) -> Path:
        """Export a skill into the portable Agent Skills folder format (SKILL.md + skill.json)."""
        spec = self.get(skill_id, version)
        if spec is None:
            raise KeyError(f"Skill {skill_id} not found.")
        folder = Path(dest_dir) / spec.skill_id
        folder.mkdir(parents=True, exist_ok=True)
        skill_md = (
            f"---\n"
            f"name: {spec.skill_id}\n"
            f"description: {spec.description}\n"
            f"version: {spec.version}\n"
            f"level: {spec.level.value}\n"
            f"kind: {spec.kind.value}\n"
            f"status: {spec.status.value}\n"
            f"---\n\n"
            f"# {spec.name}\n\n"
            f"- **Domain**: `{spec.domain}`\n"
            f"- **Purpose**: {spec.purpose}\n"
            f"- **Version**: `{spec.version}` (`{spec.status.value}`)\n"
            f"- **Generator**: `{spec.generator}` (generation {spec.generation})\n\n"
            f"This portable Agent Skills bundle pairs human/agent instructions (`SKILL.md`) "
            f"with the formal contract-verified executable specification (`skill.json`).\n"
        )
        (folder / "SKILL.md").write_text(skill_md, encoding="utf-8")
        (folder / "skill.json").write_text(to_json(spec, indent=2), encoding="utf-8")
        return folder


def _semver_key(version: str) -> tuple[int, int, int, str]:
    base, *rest = version.split("-", 1)
    parts = [int(p) for p in base.split(".")]
    while len(parts) < 3:
        parts.append(0)
    return (parts[0], parts[1], parts[2], rest[0] if rest else "")
