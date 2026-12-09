"""Deterministic local fixture model adapter for reproducible offline testing.

IMPORTANT: This adapter is explicitly marked ``is_live_api=False`` and is NEVER
represented as a live proprietary API call. It provides realistic, deterministic
capability profiles and Dec 2026 cost modeling so the entire recursive skill
lifecycle and E1-E10 benchmark suite can be audited without paid credentials.
"""

from __future__ import annotations

import hashlib
import json
import re
from typing import Any

from rsi_skills.config import ProviderSettings
from rsi_skills.models.connector import (
    ModelConnector,
    ModelRequest,
    ModelResponse,
    TokenUsage,
    estimate_cost_usd,
)


class DeterministicFixtureConnector(ModelConnector):
    """Offline deterministic model fixture supporting multi-model capability profiles."""

    PROFILE_SPECS: dict[str, dict[str, Any]] = {
        "fixture-base-weak": {
            "raw_accuracy_bias": 0.30,
            "latency_base_ms": 18.0,
            "output_tokens_base": 95,
            "handles_edge_cases": False,
        },
        "fixture-astra-sim": {
            "raw_accuracy_bias": 0.55,
            "latency_base_ms": 34.0,
            "output_tokens_base": 140,
            "handles_edge_cases": False,
        },
        "fixture-fable-5.2-sim": {
            "raw_accuracy_bias": 0.62,
            "latency_base_ms": 42.0,
            "output_tokens_base": 160,
            "handles_edge_cases": True,
        },
    }

    def __init__(self, settings: ProviderSettings, seed: int = 42) -> None:
        super().__init__(settings)
        self.seed = seed
        self.profile = self.PROFILE_SPECS.get(
            settings.model_id,
            self.PROFILE_SPECS["fixture-base-weak"],
        )

    def is_available(self) -> tuple[bool, str]:
        return True, f"Deterministic local fixture ({self.model_id}; NOT a live API)"

    def complete(self, request: ModelRequest) -> ModelResponse:
        """Produce deterministic, seeded responses for direct-model and model-skill tasks."""
        in_tokens = max(24, (len(request.system_prompt) + len(request.user_prompt)) // 4)
        out_tokens = int(self.profile["output_tokens_base"])
        usage = TokenUsage(input_tokens=in_tokens, output_tokens=out_tokens)

        task_kind = request.metadata.get("task_kind", "")
        task_input = request.metadata.get("task_input")
        result_obj = self._solve_heuristically(task_kind, task_input, request.user_prompt)

        text = json.dumps(result_obj, sort_keys=True)
        # Deterministic simulated latency
        h = int(hashlib.sha256(f"{self.seed}:{request.user_prompt}".encode()).hexdigest()[:8], 16)
        latency = float(self.profile["latency_base_ms"]) + (h % 15) * 0.5

        return ModelResponse(
            provider=self.provider_name,
            model_id=self.model_id,
            text=text,
            parsed_json=result_obj,
            usage=usage,
            latency_ms=round(latency, 3),
            cost_usd=estimate_cost_usd(self.model_id, usage),
            is_live_api=False,
            raw_status="fixture_deterministic",
        )

    def _solve_heuristically(
        self, task_kind: str, task_input: Any, prompt: str
    ) -> dict[str, Any]:
        """Simulates a raw LLM solving tasks *without* verified code skills.

        Intentionally exhibits realistic LLM failure modes on tricky edge cases
        (escaped delimiters, negative/currency symbols, cycle detection, multi-step
        chaining), which validated code/composite skills can overcome.
        """
        if not isinstance(task_input, dict):
            return {"response": prompt[:120], "model": self.model_id}

        handles_edges = bool(self.profile["handles_edge_cases"])

        if task_kind == "structured_extraction":
            raw = str(task_input.get("text", ""))
            # Naive regex misses escaped quotes / comma-separated thousands unless handles_edges
            pairs: dict[str, Any] = {}
            for m in re.finditer(r"(\w+)\s*=\s*([^\s;]+)", raw):
                k, v = m.group(1).lower(), m.group(2).strip('",')
                if handles_edges and v.startswith("$"):
                    try:
                        pairs[k] = float(v.replace("$", "").replace(",", ""))
                        continue
                    except ValueError:
                        pass
                pairs[k] = v
            return {"fields": pairs}

        if task_kind == "data_transformation":
            rows = task_input.get("rows", [])
            # Naive aggregation: skips deduplication or unit normalization
            totals: dict[str, float] = {}
            for r in rows:
                cat = str(r.get("category", "unknown")).lower()
                raw_v = r.get("value")
                val = float(raw_v) if raw_v is not None else 0.0
                totals[cat] = round(totals.get(cat, 0.0) + val, 2)
            return {"totals": totals, "count": len(rows)}

        if task_kind == "algorithmic_repair":
            if "intervals" in task_input:
                ivs = sorted(task_input["intervals"])
                # Off-by-one / missing merge on touching intervals for weaker models
                if not ivs:
                    return {"merged": []}
                if not handles_edges:
                    return {"merged": ivs}
                merged = [list(ivs[0])]
                for s, e in ivs[1:]:
                    if s < merged[-1][1]:  # bug: fails on touching s == merged[-1][1]
                        merged[-1][1] = max(merged[-1][1], e)
                    else:
                        merged.append([s, e])
                return {"merged": merged}
            if "expression" in task_input:
                # Naive left-to-right ignores operator precedence
                expr = str(task_input["expression"])
                tokens = expr.split()
                if len(tokens) == 3 and tokens[1] in {"+", "-", "*"}:
                    a, op, b = float(tokens[0]), tokens[1], float(tokens[2])
                    val = a + b if op == "+" else (a - b if op == "-" else a * b)
                    return {"result": round(val, 4)}
                return {"result": 0.0}
            return {"result": None}

        if task_kind == "workflow_composition":
            # Raw model attempts single-shot parse+aggregate and drops malformed/duplicate records
            lines = task_input.get("records", [])
            return {"summary": {}, "valid_count": len(lines)}

        return {"echo": task_input}
