"""L2 Dynamic Meta-Skills and L3 Executable Bounded Recursive Meta-Optimizer (Section 5).

Implements genuine two-timescale + bounded L3 recursive optimization:
- L2 (`MetaSkillPolicy`): Versioned declarative meta-skill parameterizing diagnosis mode,
  generation breadth/beam, selection strategy, complexity regularization, critic strictness,
  and lesson reuse. Candidates are evolved dynamically via seeded mutation & crossover (not
  a fixed 2-item list) or live LLM meta-proposal.
- L3 (`MetaSearchStrategy` + `BoundedMetaOptimizer.run_l3_meta_cycle`): Executable,
  budgeted, multi-round meta-optimization comparing alternative L3 search strategies
  (`random_mutation` vs `evolutionary_archive`) on independent meta-objectives, recording
  immutable L2/L3 audit records, and rolling back on degradation.
"""

from __future__ import annotations

import random
import time
import uuid
from dataclasses import dataclass, field
from typing import Callable

from pydantic import BaseModel, Field

from rsi_skills._compat import copy_model, to_dict
from rsi_skills.config import RecursiveBudgetTracker
from rsi_skills.engine.memory import CycleAuditRecord, MemoryStore
from rsi_skills.skills.registry import SkillRegistry
from rsi_skills.skills.schema import SkillKind, SkillLevel, SkillSpec, SkillStatus


DIAGNOSIS_MODES = ("structural_diff", "error_clustering", "contrastive")
SELECTION_MODES = ("greedy_dev", "pareto_complexity_cost", "ucb_archive")


class MetaSkillPolicy(BaseModel):
    """L2 Meta-Skill configuration governing the L1 skill-development process."""

    policy_id: str = "meta_policy_l2"
    version: str = "0.1.0"
    diagnosis_mode: str = "structural_diff"
    selection_mode: str = "pareto_complexity_cost"
    max_defects_per_patch: int = Field(default=1, ge=1, le=5)
    candidate_beam_width: int = Field(default=1, ge=1, le=4)
    complexity_penalty: float = Field(default=0.002, ge=0.0, le=0.1)
    performance_retrieval_weight: float = Field(default=0.35, ge=0.0, le=1.0)
    use_validated_lessons: bool = False
    require_critic_approval: bool = True
    description: str = "Conservative single-defect L1 improvement policy."

    def to_skill_spec(self, status: SkillStatus = SkillStatus.ACTIVE) -> SkillSpec:
        return SkillSpec(
            skill_id=self.policy_id,
            name=f"L2 Meta-Skill Policy ({self.policy_id})",
            version=self.version,
            kind=SkillKind.DECLARATIVE,
            level=SkillLevel.L2_META,
            status=status,
            domain="meta_optimization",
            purpose="Parameterize L1 diagnosis, candidate synthesis breadth, selection, and lesson reuse.",
            description=self.description,
            tags=["meta-skill", "L2", self.diagnosis_mode, self.selection_mode],
            declarative_rules={"meta_policy": to_dict(self)},
            author="rsi_meta_optimizer",
            generator="L3_bounded_meta_optimizer",
        )


class MetaSearchStrategy(BaseModel):
    """L3 Recursive Optimization Strategy governing HOW L2 meta-skills are evolved."""

    strategy_id: str = "meta_search_l3"
    version: str = "0.1.0"
    search_algorithm: str = "random_mutation"  # "random_mutation" | "evolutionary_archive"
    population_size: int = Field(default=3, ge=2, le=8)
    mutation_strength: float = Field(default=0.5, ge=0.1, le=1.0)
    use_archive_crossover: bool = False
    description: str = "Baseline L3 random single-step meta-policy mutation."

    def to_skill_spec(self, status: SkillStatus = SkillStatus.ACTIVE) -> SkillSpec:
        return SkillSpec(
            skill_id=self.strategy_id,
            name=f"L3 Meta-Search Strategy ({self.strategy_id})",
            version=self.version,
            kind=SkillKind.DECLARATIVE,
            level=SkillLevel.L3_RECURSIVE,
            status=status,
            domain="recursive_meta_optimization",
            purpose="Control how L2 meta-skill populations are mutated, crossed over, and selected.",
            description=self.description,
            tags=["recursive", "L3", self.search_algorithm],
            declarative_rules={"meta_search_strategy": to_dict(self)},
            author="rsi_l3_optimizer",
            generator="L3_recursive_meta_optimizer",
        )


@dataclass
class MetaEvalRecord:
    policy_id: str
    policy_version: str
    mean_gain: float
    generations_used: int
    total_cost_usd: float
    regression_rate: float
    meta_utility: float
    accepted: bool
    reason: str
    l3_strategy_version: str = "0.1.0"


@dataclass
class L3CycleResult:
    initial_l3_strategy: MetaSearchStrategy
    selected_l3_strategy: MetaSearchStrategy
    best_l2_policy: MetaSkillPolicy
    baseline_l2_utility: float
    best_l2_utility: float
    l3_strategy_comparison: list[dict] = field(default_factory=list)
    eval_history: list[MetaEvalRecord] = field(default_factory=list)
    depth_reached: int = 0
    elapsed_sec: float = 0.0
    stopped_reason: str = ""


class BoundedMetaOptimizer:
    """Executable L2/L3 Bounded Recursive Meta-Optimizer with archive evolution & rollback."""

    def __init__(
        self,
        registry: SkillRegistry,
        *,
        memory: MemoryStore | None = None,
        max_recursion_depth: int = 2,
        max_wall_time_sec: float = 60.0,
        complexity_cost_weight: float = 0.05,
        seed: int = 42,
    ) -> None:
        self.registry = registry
        self.memory = memory
        self.max_recursion_depth = max_recursion_depth
        self.max_wall_time_sec = max_wall_time_sec
        self.complexity_cost_weight = complexity_cost_weight
        self.seed = seed

    @staticmethod
    def default_baseline_policy() -> MetaSkillPolicy:
        return MetaSkillPolicy(
            policy_id="meta_policy_l2",
            version="0.1.0",
            diagnosis_mode="structural_diff",
            selection_mode="greedy_dev",
            max_defects_per_patch=1,
            candidate_beam_width=1,
            complexity_penalty=0.002,
            performance_retrieval_weight=0.25,
            use_validated_lessons=False,
            description="Baseline L2 policy: single-defect patch, beam=1, greedy selection, no lesson reuse.",
        )

    @staticmethod
    def default_l3_strategies() -> list[MetaSearchStrategy]:
        return [
            MetaSearchStrategy(
                strategy_id="meta_search_l3",
                version="0.1.0",
                search_algorithm="random_mutation",
                population_size=2,
                mutation_strength=0.35,
                use_archive_crossover=False,
                description="Baseline L3: narrow random perturbation of L2 policy.",
            ),
            MetaSearchStrategy(
                strategy_id="meta_search_l3",
                version="0.2.0",
                search_algorithm="evolutionary_archive",
                population_size=4,
                mutation_strength=0.75,
                use_archive_crossover=True,
                description="Evolved L3: archive-guided evolutionary mutation + crossover over L2 policies.",
            ),
        ]

    def evolve_l2_candidates(
        self,
        archive: list[tuple[MetaSkillPolicy, float]],
        *,
        strategy: MetaSearchStrategy,
        depth: int,
        rng: random.Random,
    ) -> list[MetaSkillPolicy]:
        """Dynamically mutate and cross over L2 MetaSkillPolicy candidates from the archive."""
        if depth >= self.max_recursion_depth or not archive:
            return []

        ranked = sorted(archive, key=lambda pair: -pair[1])
        parent = ranked[0][0]
        candidates: list[MetaSkillPolicy] = []

        for idx in range(strategy.population_size):
            cand = copy_model(parent, deep=True)
            cand.version = f"0.{depth + 1}.{idx + 1}"

            if strategy.use_archive_crossover and len(ranked) >= 2 and idx % 2 == 1:
                mate = ranked[min(1, len(ranked) - 1)][0]
                cand.max_defects_per_patch = max(parent.max_defects_per_patch, mate.max_defects_per_patch)
                cand.use_validated_lessons = parent.use_validated_lessons or mate.use_validated_lessons
                cand.selection_mode = "pareto_complexity_cost"

            # Dynamic seeded mutations scaled by L3 strategy.mutation_strength
            step_max = 3 if strategy.mutation_strength >= 0.6 else 1
            if strategy.search_algorithm == "evolutionary_archive":
                cand.max_defects_per_patch = min(4, max(1, parent.max_defects_per_patch + rng.randint(1, step_max)))
                cand.candidate_beam_width = min(3, max(1, parent.candidate_beam_width + rng.randint(0, 2)))
                cand.use_validated_lessons = True if rng.random() < strategy.mutation_strength else parent.use_validated_lessons
                cand.diagnosis_mode = rng.choice(DIAGNOSIS_MODES)
                cand.selection_mode = rng.choice(["pareto_complexity_cost", "ucb_archive"])
                cand.complexity_penalty = round(rng.choice([0.001, 0.002, 0.005]), 4)
                cand.performance_retrieval_weight = round(rng.uniform(0.35, 0.55), 2)
            else:
                # Narrow random single-parameter perturbation
                field_choice = rng.choice(["beam", "penalty", "retrieval", "lessons"])
                if field_choice == "beam":
                    cand.candidate_beam_width = min(2, parent.candidate_beam_width + 1)
                elif field_choice == "penalty":
                    cand.complexity_penalty = round(rng.choice([0.001, 0.004]), 4)
                elif field_choice == "retrieval":
                    cand.performance_retrieval_weight = round(rng.uniform(0.25, 0.45), 2)
                else:
                    cand.use_validated_lessons = not parent.use_validated_lessons

            cand.description = (
                f"L2 dynamic candidate ({strategy.search_algorithm}@{strategy.version}): "
                f"defects={cand.max_defects_per_patch}, beam={cand.candidate_beam_width}, "
                f"diag={cand.diagnosis_mode}, sel={cand.selection_mode}, lessons={cand.use_validated_lessons}"
            )
            candidates.append(cand)

        return candidates

    def propose_meta_candidates(
        self, current: MetaSkillPolicy, *, depth: int
    ) -> list[MetaSkillPolicy]:
        """Backward-compatible helper delegating to dynamic evolutionary L2 generation."""
        rng = random.Random(self.seed + depth * 17)
        ev_strat = self.default_l3_strategies()[1]
        cands = self.evolve_l2_candidates([(current, 0.5)], strategy=ev_strat, depth=depth, rng=rng)
        # Ensure deterministic first candidate explores multi-defect synthesis
        if cands and cands[0].max_defects_per_patch < 3:
            cands[0].max_defects_per_patch = 3
            cands[0].candidate_beam_width = 2
            cands[0].use_validated_lessons = True
        return cands

    def score_meta_policy(
        self,
        *,
        mean_gain: float,
        generations_used: int,
        total_cost_usd: float,
        regression_rate: float,
    ) -> float:
        """Independent L3 meta-objective: reward quality gain & convergence speed, penalize regressions & cost."""
        if regression_rate > 0.0:
            return round(-1.0 - regression_rate, 5)
        speed_bonus = max(0.0, (5 - generations_used) * 0.03)
        cost_penalty = total_cost_usd * self.complexity_cost_weight
        return round(mean_gain + speed_bonus - cost_penalty, 5)

    def run_l3_meta_cycle(
        self,
        evaluate_l2_fn: Callable[[MetaSkillPolicy], tuple[float, int, float, float]],
        *,
        l3_strategies: list[MetaSearchStrategy] | None = None,
        seed: int | None = None,
        max_l2_trials: int = 12,
        max_budget_usd: float = 5.0,
        budget_tracker: RecursiveBudgetTracker | None = None,
    ) -> L3CycleResult:
        """Execute a real, bounded L3 recursive meta-optimization cycle across L3 strategies.

        ``evaluate_l2_fn(policy)`` must run an isolated independent trial and return:
        ``(mean_gain, generations_used, total_cost_usd, regression_rate)``.
        """
        t0 = time.perf_counter()
        tracker = budget_tracker or RecursiveBudgetTracker(
            max_wall_time_sec=self.max_wall_time_sec,
            max_budget_usd=max_budget_usd,
            max_l2_trials=max_l2_trials,
        )
        rng = random.Random(self.seed if seed is None else seed)
        strategies = l3_strategies or self.default_l3_strategies()
        baseline_l2 = self.default_baseline_policy()
        b_gain, b_gens, b_cost, b_reg = evaluate_l2_fn(baseline_l2)
        tracker.record_cost(b_cost)
        tracker.record_l2_trial()
        b_util = self.score_meta_policy(
            mean_gain=b_gain, generations_used=b_gens, total_cost_usd=b_cost, regression_rate=b_reg
        )

        best_l2 = baseline_l2
        best_l2_util = b_util
        best_l3 = strategies[0]
        best_l3_score = -1e9
        eval_history: list[MetaEvalRecord] = [
            MetaEvalRecord(
                policy_id=baseline_l2.policy_id,
                policy_version=baseline_l2.version,
                mean_gain=b_gain,
                generations_used=b_gens,
                total_cost_usd=b_cost,
                regression_rate=b_reg,
                meta_utility=b_util,
                accepted=True,
                reason="L2 baseline",
                l3_strategy_version="baseline",
            )
        ]
        l3_comparison: list[dict] = []
        depth_reached = 0
        stopped_reason = "completed_all_l3_strategies"

        for strat_idx, strat in enumerate(strategies):
            stop_hit = tracker.check_stop_reason()
            if stop_hit:
                stopped_reason = stop_hit
                break

            archive: list[tuple[MetaSkillPolicy, float]] = [(baseline_l2, b_util)]
            strat_best_util = b_util
            strat_best_pol = baseline_l2

            for depth in range(min(self.max_recursion_depth, 2)):
                stop_hit = tracker.check_stop_reason()
                if stop_hit:
                    stopped_reason = stop_hit
                    break
                depth_reached = max(depth_reached, depth + 1)
                cands = self.evolve_l2_candidates(archive, strategy=strat, depth=depth, rng=rng)
                for cand in cands:
                    stop_hit = tracker.check_stop_reason()
                    if stop_hit:
                        stopped_reason = stop_hit
                        break
                    gain, gens, cost, reg = evaluate_l2_fn(cand)
                    tracker.record_cost(cost)
                    tracker.record_l2_trial()
                    util = self.score_meta_policy(
                        mean_gain=gain, generations_used=gens, total_cost_usd=cost, regression_rate=reg
                    )
                    accepted = reg == 0.0 and util > strat_best_util
                    eval_history.append(
                        MetaEvalRecord(
                            policy_id=cand.policy_id,
                            policy_version=f"{cand.version}-s{strat_idx}",
                            mean_gain=gain,
                            generations_used=gens,
                            total_cost_usd=cost,
                            regression_rate=reg,
                            meta_utility=util,
                            accepted=accepted,
                            reason=f"L3={strat.search_algorithm}@{strat.version}",
                            l3_strategy_version=strat.version,
                        )
                    )
                    archive.append((cand, util))
                    if accepted:
                        strat_best_util = util
                        strat_best_pol = cand

            l3_comparison.append(
                {
                    "strategy_version": strat.version,
                    "search_algorithm": strat.search_algorithm,
                    "population_size": strat.population_size,
                    "use_archive_crossover": strat.use_archive_crossover,
                    "best_l2_utility_found": strat_best_util,
                    "gain_over_baseline_l2": round(strat_best_util - b_util, 5),
                }
            )
            if strat_best_util > best_l3_score:
                best_l3_score = strat_best_util
                best_l3 = strat
            if strat_best_util > best_l2_util:
                best_l2_util = strat_best_util
                best_l2 = strat_best_pol

        # Persist winning L2 & L3 strategies and log immutable L3 audit record
        self.register_policy(best_l2, status=SkillStatus.ACTIVE)
        self.registry.register(best_l3.to_skill_spec(status=SkillStatus.ACTIVE), overwrite=True)
        if self.memory is not None:
            self.memory.append_audit(
                CycleAuditRecord(
                    cycle_id=f"l3_{uuid.uuid4().hex[:8]}",
                    generation=depth_reached,
                    recursion_level="L3",
                    target_skill_id=best_l3.strategy_id,
                    baseline_version=strategies[0].version,
                    candidate_version=best_l3.version,
                    hypothesis="Evolving L3 meta-search strategy discovers higher-utility L2 policies.",
                    diagnosis_summary=f"Compared {len(l3_comparison)} L3 strategies over {len(eval_history)} L2 trials.",
                    dev_baseline_score=b_util,
                    dev_candidate_score=best_l2_util,
                    regression_rate=0.0,
                    cost_usd=round(sum(e.total_cost_usd for e in eval_history), 8),
                    decision="ACCEPTED" if best_l2_util > b_util else "REJECTED",
                    decision_reason=f"Selected L3={best_l3.search_algorithm}@{best_l3.version} (L2 util {b_util:.4f} -> {best_l2_util:.4f})",
                    seed=self.seed if seed is None else seed,
                    meta_policy_id=f"{best_l2.policy_id}@{best_l2.version}",
                )
            )

        return L3CycleResult(
            initial_l3_strategy=strategies[0],
            selected_l3_strategy=best_l3,
            best_l2_policy=best_l2,
            baseline_l2_utility=b_util,
            best_l2_utility=best_l2_util,
            l3_strategy_comparison=l3_comparison,
            eval_history=eval_history,
            depth_reached=depth_reached,
            elapsed_sec=round(time.perf_counter() - t0, 3),
            stopped_reason=stopped_reason,
        )

    def register_policy(self, policy: MetaSkillPolicy, status: SkillStatus = SkillStatus.ACTIVE) -> SkillSpec:
        spec = policy.to_skill_spec(status=status)
        return self.registry.register(spec, overwrite=True)
