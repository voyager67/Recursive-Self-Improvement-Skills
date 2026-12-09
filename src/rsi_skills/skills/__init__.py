"""Formal skill schema, lifecycle state machine, versioned registry, and library governance."""

from rsi_skills.skills.library_ops import (
    CapabilityGap,
    CompositeLiftReport,
    ConsolidationReport,
    SkillLibraryManager,
)
from rsi_skills.skills.lifecycle import LifecycleTransitionError, SkillLifecycleManager
from rsi_skills.skills.registry import SkillRegistry
from rsi_skills.skills.schema import (
    CompositeStep,
    PerformanceSnapshot,
    PermissionSet,
    ResourceLimits,
    SkillKind,
    SkillLevel,
    SkillSpec,
    SkillStatus,
    SkillTestCase,
)

__all__ = [
    "CapabilityGap",
    "CompositeLiftReport",
    "CompositeStep",
    "ConsolidationReport",
    "LifecycleTransitionError",
    "PerformanceSnapshot",
    "PermissionSet",
    "ResourceLimits",
    "SkillKind",
    "SkillLevel",
    "SkillLibraryManager",
    "SkillLifecycleManager",
    "SkillRegistry",
    "SkillSpec",
    "SkillStatus",
    "SkillTestCase",
]
