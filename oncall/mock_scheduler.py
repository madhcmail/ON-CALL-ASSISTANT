"""A fake scheduler (think Airflow) backed by files in data/.

It is the only thing the assistant can see. Swap this module for a real
scheduler client later; the tools in tools.py won't need to change.
"""
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _runs() -> list[dict]:
    return json.loads((DATA_DIR / "runs.json").read_text())


def list_jobs() -> list[str]:
    return sorted({r["job"] for r in _runs()})


def list_runs(job: str, limit: int = 5) -> list[dict]:
    """Most recent runs first."""
    runs = [r for r in _runs() if r["job"] == job]
    runs.sort(key=lambda r: r["started_at"], reverse=True)
    return runs[:limit]


def read_log(job: str, run_id: str) -> str:
    run = next((r for r in _runs() if r["job"] == job and r["run_id"] == run_id), None)
    if run is None:
        raise KeyError(f"No run {run_id!r} for job {job!r}")
    return (DATA_DIR / "logs" / job / f"{run_id}.log").read_text()
