"""Exact mathematical metric formulas required by Phase VIII (Section 10.2)."""

from __future__ import annotations

import math
from typing import Sequence

import numpy as np
from pydantic import BaseModel


class MetricSummary(BaseModel):
    """Comprehensive metric summary for an experimental evaluation run."""

    sample_size: int
    task_success_rate: float
    skill_execution_success_rate: float
    ci95_low: float
    ci95_high: float
    avg_latency_ms: float
    p95_latency_ms: float
    total_tokens: int
    total_cost_usd: float
    cost_per_successful_task_usd: float | None
    skill_reuse_rate: float
    regression_rate: float
    avg_skill_complexity: float
    failure_recovery_rate: float


def wilson_ci95(successes: int, total: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """Wilson score 95% confidence interval for binomial proportions."""
    if total <= 0:
        return (0.0, 0.0)
    p = successes / total
    denom = 1.0 + (z * z) / total
    center = (p + (z * z) / (2.0 * total)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * total)) / total)) / denom
    return (round(max(0.0, center - half), 4), round(min(1.0, center + half), 4))


def compute_absolute_improvement(candidate_score: float, baseline_score: float) -> float:
    return round(candidate_score - baseline_score, 4)


def compute_relative_improvement(candidate_score: float, baseline_score: float) -> float | None:
    if baseline_score <= 0.0:
        return None
    return round((candidate_score - baseline_score) / baseline_score, 4)


def compute_generalization_ratio(held_out_score: float, dev_score: float) -> float | None:
    if dev_score <= 0.0:
        return None
    return round(held_out_score / dev_score, 4)


def compute_transferability(target_model_score: float, source_model_score: float) -> float | None:
    if source_model_score <= 0.0:
        return None
    return round(target_model_score / source_model_score, 4)


def compute_cost_per_success(total_cost_usd: float, successful_tasks: int) -> float | None:
    if successful_tasks <= 0:
        return None
    return round(total_cost_usd / successful_tasks, 8)


def summarize_results(
    *,
    task_outcomes: Sequence[bool],
    exec_outcomes: Sequence[bool],
    latencies_ms: Sequence[float],
    tokens: Sequence[int],
    costs_usd: Sequence[float],
    skill_reused_flags: Sequence[bool] | None = None,
    baseline_outcomes: Sequence[bool] | None = None,
    complexities: Sequence[int] | None = None,
    recovered_flags: Sequence[bool] | None = None,
) -> MetricSummary:
    n = len(task_outcomes)
    successes = sum(1 for x in task_outcomes if x)
    exec_ok = sum(1 for x in exec_outcomes if x)
    tsr = round(successes / n, 4) if n else 0.0
    esr = round(exec_ok / n, 4) if n else 0.0
    lo, hi = wilson_ci95(successes, n)

    lat_arr = np.array(latencies_ms, dtype=float) if latencies_ms else np.array([0.0])
    avg_lat = round(float(np.mean(lat_arr)), 3)
    p95_lat = round(float(np.percentile(lat_arr, 95)), 3)

    tot_tok = int(sum(tokens))
    tot_cost = round(float(sum(costs_usd)), 8)
    cps = compute_cost_per_success(tot_cost, successes)

    reuse = (
        round(sum(1 for f in skill_reused_flags if f) / len(skill_reused_flags), 4)
        if skill_reused_flags
        else 0.0
    )

    reg_rate = 0.0
    if baseline_outcomes is not None and len(baseline_outcomes) == n:
        prev_ok = sum(1 for b in baseline_outcomes if b)
        regressions = sum(
            1 for b, c in zip(baseline_outcomes, task_outcomes) if b and not c
        )
        reg_rate = round(regressions / prev_ok, 4) if prev_ok > 0 else 0.0

    avg_comp = round(float(np.mean(complexities)), 2) if complexities else 0.0

    rec_rate = 0.0
    if recovered_flags is not None and len(recovered_flags) > 0:
        rec_rate = round(sum(1 for r in recovered_flags if r) / len(recovered_flags), 4)

    return MetricSummary(
        sample_size=n,
        task_success_rate=tsr,
        skill_execution_success_rate=esr,
        ci95_low=lo,
        ci95_high=hi,
        avg_latency_ms=avg_lat,
        p95_latency_ms=p95_lat,
        total_tokens=tot_tok,
        total_cost_usd=tot_cost,
        cost_per_successful_task_usd=cps,
        skill_reuse_rate=reuse,
        regression_rate=reg_rate,
        avg_skill_complexity=avg_comp,
        failure_recovery_rate=rec_rate,
    )
