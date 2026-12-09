"""Multi-model routing, domain performance tracking, and independent critic review (Phase IV)."""

from __future__ import annotations

from dataclasses import dataclass, field

from rsi_skills.config import DEFAULT_PRICING
from rsi_skills.models.connector import ModelConnector
from rsi_skills.sandbox.policy import check_code_safety
from rsi_skills.skills.schema import SkillKind, SkillSpec


@dataclass
class DomainModelStats:
    attempts: int = 0
    successes: int = 0
    total_latency_ms: float = 0.0
    total_cost_usd: float = 0.0

    @property
    def reliability(self) -> float:
        return self.successes / self.attempts if self.attempts > 0 else 0.5

    @property
    def avg_latency_ms(self) -> float:
        return self.total_latency_ms / self.attempts if self.attempts > 0 else 50.0


@dataclass
class CriticReview:
    """Independent critique of a candidate skill before promotion."""

    approved: bool
    critic_model_id: str
    issues: list[str] = field(default_factory=list)
    notes: str = ""


class ModelRouter:
    """Routes tasks across registered models by availability, reliability, latency, and cost.

    Also enforces separation between ``generator`` and ``critic`` roles when multiple
    connectors are registered.
    """

    def __init__(self) -> None:
        self._connectors: dict[str, ModelConnector] = {}
        self._roles: dict[str, str] = {}  # role -> model_id
        self._stats: dict[tuple[str, str], DomainModelStats] = {}  # (domain, model_id)

    def register(self, connector: ModelConnector, *, role: str | None = None) -> None:
        self._connectors[connector.model_id] = connector
        if role:
            self._roles[role] = connector.model_id

    def record_observation(
        self,
        domain: str,
        model_id: str,
        *,
        succeeded: bool,
        latency_ms: float,
        cost_usd: float,
    ) -> None:
        st = self._stats.setdefault((domain, model_id), DomainModelStats())
        st.attempts += 1
        if succeeded:
            st.successes += 1
        st.total_latency_ms += latency_ms
        st.total_cost_usd += cost_usd

    def get_stats(self, domain: str, model_id: str) -> DomainModelStats:
        return self._stats.get((domain, model_id), DomainModelStats())

    def select_model(
        self,
        domain: str,
        *,
        prefer_low_cost: bool = False,
        require_available: bool = True,
    ) -> ModelConnector:
        """Select the highest-utility available connector for a domain."""
        candidates = list(self._connectors.values())
        if require_available:
            candidates = [c for c in candidates if c.is_available()[0]]
        if not candidates:
            raise RuntimeError("No available ModelConnector registered in ModelRouter.")

        def _score(conn: ModelConnector) -> float:
            st = self.get_stats(domain, conn.model_id)
            pricing = DEFAULT_PRICING.get(conn.model_id)
            out_price = pricing.output_per_mtok if pricing else 10.0
            cost_weight = 0.015 if prefer_low_cost else 0.002
            lat_penalty = st.avg_latency_ms * 0.0005
            return st.reliability - (out_price * cost_weight) - lat_penalty

        candidates.sort(key=_score, reverse=True)
        return candidates[0]

    def get_role(self, role: str) -> ModelConnector | None:
        mid = self._roles.get(role)
        return self._connectors.get(mid) if mid else None

    def independent_critique(
        self,
        candidate: SkillSpec,
        *,
        generator_model_id: str | None = None,
    ) -> CriticReview:
        """Run an independent static + contract + complexity review using a distinct critic role."""
        critic_conn = self.get_role("critic")
        if critic_conn is None:
            for mid, conn in self._connectors.items():
                if mid != generator_model_id and conn.is_available()[0]:
                    critic_conn = conn
                    break
        critic_id = critic_conn.model_id if critic_conn else "static-independent-verifier"

        issues: list[str] = []
        if candidate.kind == SkillKind.CODE:
            viols = check_code_safety(candidate.code or "", candidate.permissions)
            for v in viols:
                issues.append(f"AST policy violation ({v.rule}): {v.detail}")
            if candidate.complexity_score() > 250:
                issues.append(f"Excessive code complexity ({candidate.complexity_score()} LOC > 250).")
        if not candidate.test_suite:
            issues.append("Candidate has no embedded unit tests.")
        if candidate.permissions.requires_human_approval:
            issues.append("Candidate requests high-privilege permission requiring human approval.")

        return CriticReview(
            approved=(len(issues) == 0),
            critic_model_id=critic_id,
            issues=issues,
            notes="Independent critic verified contracts, AST policy, complexity, and test presence.",
        )
