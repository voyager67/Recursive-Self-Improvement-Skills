"""Formal Skill Lifecycle state machine and transition guards."""

from __future__ import annotations

from rsi_skills._compat import copy_model
from rsi_skills.skills.schema import SkillSpec, SkillStatus


class LifecycleTransitionError(ValueError):
    """Raised when an invalid or unverified skill lifecycle transition is attempted."""


ALLOWED_TRANSITIONS: dict[SkillStatus, set[SkillStatus]] = {
    SkillStatus.DRAFT: {SkillStatus.CANDIDATE, SkillStatus.RETIRED},
    SkillStatus.CANDIDATE: {SkillStatus.ACTIVE, SkillStatus.RETIRED, SkillStatus.DRAFT},
    SkillStatus.ACTIVE: {SkillStatus.DEPRECATED, SkillStatus.ROLLED_BACK, SkillStatus.RETIRED},
    SkillStatus.DEPRECATED: {SkillStatus.RETIRED, SkillStatus.ACTIVE},
    SkillStatus.ROLLED_BACK: {SkillStatus.RETIRED, SkillStatus.CANDIDATE},
    SkillStatus.RETIRED: set(),
}


class SkillLifecycleManager:
    """Enforces safe promotion, deprecation, rollback, and retirement of skills."""

    @staticmethod
    def can_transition(current: SkillStatus, target: SkillStatus) -> bool:
        return target in ALLOWED_TRANSITIONS.get(current, set())

    @staticmethod
    def transition(
        skill: SkillSpec,
        target: SkillStatus,
        *,
        verified_sandbox: bool = False,
        verified_regression: bool = False,
        reason: str = "",
    ) -> SkillSpec:
        if not SkillLifecycleManager.can_transition(skill.status, target):
            raise LifecycleTransitionError(
                f"Illegal transition for {skill.skill_id}@{skill.version}: "
                f"{skill.status.value} -> {target.value}"
            )
        if target == SkillStatus.ACTIVE:
            if not verified_sandbox:
                raise LifecycleTransitionError(
                    f"Cannot activate {skill.skill_id}@{skill.version}: sandbox validation required."
                )
            if not verified_regression:
                raise LifecycleTransitionError(
                    f"Cannot activate {skill.skill_id}@{skill.version}: regression gate required."
                )
            if skill.permissions.requires_human_approval:
                raise LifecycleTransitionError(
                    f"Cannot auto-activate {skill.skill_id}@{skill.version}: "
                    "requires explicit human approval."
                )
        updated = copy_model(skill, deep=True)
        updated.status = target
        if reason:
            updated.creation_rationale = (
                f"{updated.creation_rationale} | [{target.value}] {reason}".strip(" |")
            )
        return updated
