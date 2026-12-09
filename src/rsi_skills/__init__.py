"""RSI-Skills: Contract-Verified Bounded Recursive Self-Improving Skills."""

__version__ = "1.2.0"

from rsi_skills.config import RSIConfig
from rsi_skills.skills.schema import (
    SkillKind,
    SkillLevel,
    SkillSpec,
    SkillStatus,
)

__all__ = [
    "__version__",
    "RSIConfig",
    "SkillKind",
    "SkillLevel",
    "SkillSpec",
    "SkillStatus",
]
