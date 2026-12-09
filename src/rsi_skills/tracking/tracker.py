"""Experiment tracker for recording configs, seeds, model versions, results, and artifacts."""

from __future__ import annotations

import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class ExperimentTracker:
    """Persists reproducible experiment records in JSON format."""

    def __init__(self, output_dir: Path | str) -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def save_run(self, experiment_id: str, payload: dict[str, Any]) -> Path:
        enriched = {
            "experiment_id": experiment_id,
            "recorded_at": datetime.now(timezone.utc).isoformat(),
            "environment": {
                "python_version": sys.version.split()[0],
                "platform": platform.platform(),
            },
            **payload,
        }
        out_path = self.output_dir / f"{experiment_id}.json"
        out_path.write_text(json.dumps(enriched, indent=2, default=str), encoding="utf-8")
        return out_path
