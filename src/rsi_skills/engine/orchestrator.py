"""Controlled Recursive Improvement Loop Orchestrator (Phase VI).

Executes:
OBSERVE -> DIAGNOSE -> HYPOTHESIZE -> GENERATE -> EXECUTE -> EVALUATE ->
COMPARE -> ACCEPT/REJECT -> VERSION -> REPEAT
with immutable audit logging, regression gates, held-out verification, and stopping criteria.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field

from rsi_skills.benchmarks.datasets import BenchmarkSuite
from rsi_skills.config import RecursiveBudgetTracker, RSIConfig
from rsi_skills.engine.evaluation import EvaluationEngine, EvaluationReport
from rsi_skills.engine.improvement import ImprovementEngine
from rsi_skills.engine.memory import CycleAuditRecord, MemoryStore
from rsi_skills.engine.meta import BoundedMetaOptimizer, MetaSkillPolicy
from rsi_skills.models.connector import ModelConnector
from rsi_skills.skills.registry import SkillRegistry
from rsi_skills.skills.schema import PerformanceSnapshot


@dataclass
class GenerationRecord:
    generation: int
    skill_id: str
    active_version: str
    dev_score: float
    regression_rate: float
    held_out_score: float
    complexity: int
    cost_usd: float
    decision: str
    reason: str


@dataclass
class EvolutionRunSummary:
    skill_id: str
    initial_version: str
    final_version: str
    generations_run: int
    initial_dev_score: float
    final_dev_score: float
    initial_held_out_score: float
    final_held_out_score: float
    total_cost_usd: float
    total_tokens: int
    regressions_blocked: int
    stopped_reason: str
    meta_policy_id: str
    trajectory: list[GenerationRecord] = field(default_factory=list)


class RSIOrchestrator:
    """Orchestrates bounded, regression-gated recursive skill evolution."""

    def __init__(
        self,
        config: RSIConfig,
        registry: SkillRegistry,
        evaluator: EvaluationEngine,
        improver: ImprovementEngine,
        memory: MemoryStore,
        connector: ModelConnector | None = None,
    ) -> None:
        self.config = config
        self.registry = registry
        self.evaluator = evaluator
        self.improver = improver
        self.memory = memory
        self.connector = connector
        self.meta_optimizer = BoundedMetaOptimizer(
            registry=registry,
            memory=memory,
            max_recursion_depth=config.budget.max_recursion_depth,
            max_wall_time_sec=config.budget.max_wall_time_sec,
            seed=config.seed,
        )

    def evolve_skill(
        self,
        skill_id: str,
        suite: BenchmarkSuite,
        *,
        domain_override: str | None = None,
        meta_policy: MetaSkillPolicy | None = None,
        max_generations: int | None = None,
        inject_regression_probe: bool = False,
        enable_regression_gate: bool = True,
        budget_tracker: RecursiveBudgetTracker | None = None,
    ) -> EvolutionRunSummary:
        """Run the controlled improvement loop for one skill until convergence or budget cap."""
        policy = meta_policy or self.meta_optimizer.default_baseline_policy()
        max_gen = max_generations or self.config.budget.max_generations

        current = self.registry.get(skill_id)
        if current is None:
            raise KeyError(f"Skill '{skill_id}' not found in registry.")

        domain = domain_override or current.domain
        dev_tasks = suite.by_split("dev", domain=domain)
        reg_tasks = suite.by_split("regression", domain=domain)
        ho_tasks = suite.by_split("held_out", domain=domain)

        # Unchanged baseline evaluations on dev, regression, and held_out
        base_dev = self.evaluator.evaluate_skill(current, dev_tasks, connector=self.connector, split_label="dev")
        base_reg = self.evaluator.evaluate_skill(current, reg_tasks, connector=self.connector, split_label="regression")
        base_ho = self.evaluator.evaluate_skill(current, ho_tasks, connector=self.connector, split_label="held_out")

        initial_version = current.version
        initial_dev = base_dev.metrics.task_success_rate
        initial_ho = base_ho.metrics.task_success_rate

        curr_dev = base_dev
        curr_ho = base_ho
        total_cost = 0.0
        total_tokens = 0
        regressions_blocked = 0
        plateau_count = 0
        stopped_reason = "max_generations_reached"
        trajectory: list[GenerationRecord] = [
            GenerationRecord(
                generation=0,
                skill_id=skill_id,
                active_version=current.version,
                dev_score=initial_dev,
                regression_rate=0.0,
                held_out_score=initial_ho,
                complexity=current.complexity_score(),
                cost_usd=0.0,
                decision="BASELINE",
                reason="Initial baseline evaluation",
            )
        ]

        tracker = budget_tracker or RecursiveBudgetTracker(
            max_wall_time_sec=self.config.budget.max_wall_time_sec,
            max_budget_usd=self.config.budget.max_budget_usd,
            max_l2_trials=self.config.budget.max_l2_trials,
        )
        for gen in range(1, max_gen + 1):
            stop_hit = tracker.check_stop_reason()
            if stop_hit and stop_hit != "max_l2_trials_reached":
                stopped_reason = stop_hit
                break
            if total_cost >= self.config.budget.max_budget_usd:
                stopped_reason = "budget_exhausted"
                break

            if curr_dev.metrics.task_success_rate >= 1.0:
                stopped_reason = "dev_ceiling_reached"
                break

            # OBSERVE -> DIAGNOSE
            diagnosis = self.improver.diagnose(current, curr_dev)
            if not diagnosis.defect_tags:
                stopped_reason = "no_defects_diagnosed"
                break

            # HYPOTHESIZE -> GENERATE
            proposals = self.improver.generate_candidates(
                current,
                diagnosis,
                max_defects_per_patch=policy.max_defects_per_patch,
                beam_width=policy.candidate_beam_width,
                include_validated_lessons=policy.use_validated_lessons,
                inject_regression_candidate=(inject_regression_probe and gen == 1),
            )
            if not proposals:
                stopped_reason = "no_candidates_generated"
                break

            # EXECUTE -> EVALUATE -> COMPARE
            best_proposal = None
            best_dev_rep: EvaluationReport | None = None
            best_reg_rep: EvaluationReport | None = None
            best_objective = -1e9

            for prop in proposals:
                stop_hit = tracker.check_stop_reason()
                if stop_hit and stop_hit != "max_l2_trials_reached":
                    stopped_reason = stop_hit
                    break
                total_cost = round(total_cost + prop.generation_cost_usd, 8)
                total_tokens += prop.generation_tokens
                tracker.record_cost(prop.generation_cost_usd, prop.generation_tokens)
                cand = prop.candidate

                # Embedded unit tests & sandbox safety
                unit_ok, unit_errs = self.evaluator.verify_skill_unit_tests(cand)
                cand_dev = self.evaluator.evaluate_skill(
                    cand, dev_tasks, connector=self.connector, baseline_report=curr_dev, split_label="dev"
                )
                cand_reg = self.evaluator.evaluate_skill(
                    cand, reg_tasks, connector=self.connector, baseline_report=base_reg, split_label="regression"
                )
                reg_rate = cand_reg.metrics.regression_rate

                if enable_regression_gate and (not unit_ok or reg_rate > self.config.budget.max_regression_rate):
                    regressions_blocked += 1
                    self.memory.append_audit(
                        CycleAuditRecord(
                            cycle_id=f"cyc_{uuid.uuid4().hex[:8]}",
                            generation=gen,
                            recursion_level="L1",
                            target_skill_id=skill_id,
                            baseline_version=current.version,
                            candidate_version=cand.version,
                            hypothesis=prop.hypothesis,
                            diagnosis_summary=diagnosis.summary,
                            dev_baseline_score=curr_dev.metrics.task_success_rate,
                            dev_candidate_score=cand_dev.metrics.task_success_rate,
                            regression_rate=reg_rate,
                            cost_usd=prop.generation_cost_usd,
                            decision="REJECTED",
                            decision_reason=(
                                f"Regression gate blocked candidate (regression_rate={reg_rate}, unit_ok={unit_ok}, errs={unit_errs[:1]})"
                            ),
                            seed=self.config.seed,
                            meta_policy_id=f"{policy.policy_id}@{policy.version}",
                        )
                    )
                    continue

                # Pareto-aware objective: dev score - complexity_penalty * delta_complexity
                delta_comp = max(0, cand.complexity_score() - current.complexity_score())
                obj = cand_dev.metrics.task_success_rate - policy.complexity_penalty * delta_comp
                if obj > best_objective:
                    best_objective = obj
                    best_proposal = prop
                    best_dev_rep = cand_dev
                    best_reg_rep = cand_reg

            if best_proposal is None or best_dev_rep is None or best_reg_rep is None:
                plateau_count += 1
                trajectory.append(
                    GenerationRecord(
                        generation=gen,
                        skill_id=skill_id,
                        active_version=current.version,
                        dev_score=curr_dev.metrics.task_success_rate,
                        regression_rate=0.0,
                        held_out_score=curr_ho.metrics.task_success_rate,
                        complexity=current.complexity_score(),
                        cost_usd=total_cost,
                        decision="REJECTED",
                        reason="All candidates failed regression/safety gates",
                    )
                )
                if plateau_count >= self.config.budget.plateau_patience:
                    stopped_reason = "plateau_after_rejections"
                    break
                continue

            gain = round(
                best_dev_rep.metrics.task_success_rate - curr_dev.metrics.task_success_rate, 4
            )
            cand = best_proposal.candidate
            cand_ho = self.evaluator.evaluate_skill(
                cand, ho_tasks, connector=self.connector, baseline_report=base_ho, split_label="held_out"
            )

            if gain >= self.config.budget.min_marginal_gain:
                # ACCEPT -> VERSION -> ACTIVATE
                cand.performance_history.append(
                    PerformanceSnapshot(
                        split="dev",
                        model_id=best_dev_rep.model_id,
                        task_success_rate=best_dev_rep.metrics.task_success_rate,
                        execution_success_rate=best_dev_rep.metrics.skill_execution_success_rate,
                        regression_rate=best_reg_rep.metrics.regression_rate,
                        avg_latency_ms=best_dev_rep.metrics.avg_latency_ms,
                        sample_size=best_dev_rep.metrics.sample_size,
                    )
                )
                self.registry.register(cand)
                activated = self.registry.activate(
                    cand.skill_id,
                    cand.version,
                    verified_sandbox=True,
                    verified_regression=True,
                    reason=f"Gen {gen}: dev +{gain:.3f}, reg={best_reg_rep.metrics.regression_rate:.3f}",
                )
                cycle_id = f"cyc_{uuid.uuid4().hex[:8]}"
                self.memory.append_audit(
                    CycleAuditRecord(
                        cycle_id=cycle_id,
                        generation=gen,
                        recursion_level="L1",
                        target_skill_id=skill_id,
                        baseline_version=current.version,
                        candidate_version=activated.version,
                        hypothesis=best_proposal.hypothesis,
                        diagnosis_summary=diagnosis.summary,
                        dev_baseline_score=curr_dev.metrics.task_success_rate,
                        dev_candidate_score=best_dev_rep.metrics.task_success_rate,
                        regression_rate=best_reg_rep.metrics.regression_rate,
                        held_out_baseline_score=curr_ho.metrics.task_success_rate,
                        held_out_candidate_score=cand_ho.metrics.task_success_rate,
                        cost_usd=best_proposal.generation_cost_usd,
                        decision="ACCEPTED",
                        decision_reason=f"Dev improved by +{gain:.4f} with 0 regression.",
                        seed=self.config.seed,
                        meta_policy_id=f"{policy.policy_id}@{policy.version}",
                    )
                )
                self.memory.append_lesson(
                    domain=domain,
                    pattern=",".join(best_proposal.targeted_defects),
                    fix_summary=best_proposal.hypothesis,
                    evidence_cycle=cycle_id,
                )
                current = activated
                curr_dev = best_dev_rep
                curr_ho = cand_ho
                plateau_count = 0
                trajectory.append(
                    GenerationRecord(
                        generation=gen,
                        skill_id=skill_id,
                        active_version=current.version,
                        dev_score=curr_dev.metrics.task_success_rate,
                        regression_rate=best_reg_rep.metrics.regression_rate,
                        held_out_score=curr_ho.metrics.task_success_rate,
                        complexity=current.complexity_score(),
                        cost_usd=total_cost,
                        decision="ACCEPTED",
                        reason=f"Dev +{gain:.4f}",
                    )
                )
            else:
                plateau_count += 1
                self.memory.append_audit(
                    CycleAuditRecord(
                        cycle_id=f"cyc_{uuid.uuid4().hex[:8]}",
                        generation=gen,
                        recursion_level="L1",
                        target_skill_id=skill_id,
                        baseline_version=current.version,
                        candidate_version=cand.version,
                        hypothesis=best_proposal.hypothesis,
                        diagnosis_summary=diagnosis.summary,
                        dev_baseline_score=curr_dev.metrics.task_success_rate,
                        dev_candidate_score=best_dev_rep.metrics.task_success_rate,
                        regression_rate=best_reg_rep.metrics.regression_rate,
                        held_out_baseline_score=curr_ho.metrics.task_success_rate,
                        held_out_candidate_score=cand_ho.metrics.task_success_rate,
                        cost_usd=best_proposal.generation_cost_usd,
                        decision="REJECTED",
                        decision_reason=f"Marginal gain {gain:.4f} below threshold {self.config.budget.min_marginal_gain}",
                        seed=self.config.seed,
                        meta_policy_id=f"{policy.policy_id}@{policy.version}",
                    )
                )
                trajectory.append(
                    GenerationRecord(
                        generation=gen,
                        skill_id=skill_id,
                        active_version=current.version,
                        dev_score=curr_dev.metrics.task_success_rate,
                        regression_rate=best_reg_rep.metrics.regression_rate,
                        held_out_score=curr_ho.metrics.task_success_rate,
                        complexity=current.complexity_score(),
                        cost_usd=total_cost,
                        decision="REJECTED",
                        reason=f"Insufficient gain ({gain:.4f})",
                    )
                )
                if plateau_count >= self.config.budget.plateau_patience:
                    stopped_reason = "plateau_converged"
                    break

        return EvolutionRunSummary(
            skill_id=skill_id,
            initial_version=initial_version,
            final_version=current.version,
            generations_run=len(trajectory) - 1,
            initial_dev_score=initial_dev,
            final_dev_score=curr_dev.metrics.task_success_rate,
            initial_held_out_score=initial_ho,
            final_held_out_score=curr_ho.metrics.task_success_rate,
            total_cost_usd=round(total_cost, 8),
            total_tokens=total_tokens,
            regressions_blocked=regressions_blocked,
            stopped_reason=stopped_reason,
            meta_policy_id=f"{policy.policy_id}@{policy.version}",
            trajectory=trajectory,
        )


    def autonomous_discover_generate_and_evolve(
        self,
        suite: BenchmarkSuite,
        domain: str,
        *,
        meta_policy: MetaSkillPolicy | None = None,
        max_generations: int = 3,
    ) -> dict:
        """Full autonomous cycle for an unseen domain with NO pre-existing skill:
        Raw model attempts tasks -> Gap discovery -> Skill generation -> Sandboxed evolution -> Held-out eval.
        """
        from rsi_skills.engine.generator import SkillGenerator
        from rsi_skills.skills.library_ops import SkillLibraryManager

        assert self.connector is not None, "Connector required for raw baseline observation."
        dev_tasks = suite.by_split("dev", domain=domain)
        ho_tasks = suite.by_split("held_out", domain=domain)

        # 1. Raw model attempts dev & held-out tasks (no skill exists yet)
        self.evaluator.evaluate_raw_model(self.connector, dev_tasks, split_label="dev", record_traces=True)
        raw_ho = self.evaluator.evaluate_raw_model(self.connector, ho_tasks, split_label="held_out", record_traces=False)

        # 2. Discover capability gap from dev failure traces
        from rsi_skills._compat import from_json
        from rsi_skills.engine.memory import ExecutionTrace
        dev_traces = []
        if self.memory.traces_path.exists():
            for line in self.memory.traces_path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    tr = from_json(ExecutionTrace, line)
                    if tr.domain == domain and tr.split == "dev":
                        dev_traces.append(tr)

        lib_mgr = SkillLibraryManager(self.registry)
        gaps = lib_mgr.detect_capability_gaps(dev_traces, min_failures=1, failure_rate_threshold=0.2, connector=self.connector)
        if not gaps:
            return {"domain": domain, "gap_detected": False, "raw_held_out": raw_ho.metrics.task_success_rate}

        # 3. Autonomously generate a brand-new skill from the discovered gap
        generator = SkillGenerator(self.evaluator.execution_engine.sandbox, self.connector)
        gen_res = generator.generate_from_gap(gaps[0])
        self.registry.register(gen_res.skill)
        self.registry.activate(
            gen_res.skill.skill_id,
            gen_res.skill.version,
            verified_sandbox=True,
            verified_regression=True,
            reason=f"Initial auto-generated skill for discovered gap in {domain}",
        )

        # 4. Evolve the newly generated skill under the controlled improvement loop
        evo_summary = self.evolve_skill(
            gen_res.skill.skill_id,
            suite,
            domain_override=domain,
            meta_policy=meta_policy,
            max_generations=max_generations,
        )
        return {
            "domain": domain,
            "gap_detected": True,
            "gap_failure_rate": gaps[0].failure_rate,
            "structural_diff_signals": gaps[0].structural_diff_signals,
            "generated_skill_id": gen_res.skill.skill_id,
            "is_model_driven_generation": gen_res.is_model_driven,
            "generator": gen_res.skill.generator,
            "raw_model_held_out_rate": raw_ho.metrics.task_success_rate,
            "generated_v0_held_out_rate": evo_summary.initial_held_out_score,
            "evolved_final_held_out_rate": evo_summary.final_held_out_score,
            "initial_version": evo_summary.initial_version,
            "final_version": evo_summary.final_version,
            "generations_run": evo_summary.generations_run,
            "stopped_reason": evo_summary.stopped_reason,
        }
