"""Stage 2 · Tools. Read-only on purpose.

A tool is a function you wrote plus a description the model can read.
The model picks a tool and fills in the inputs. Your code runs it.
There is no restart, rerun or write tool here: an action tool arrives in
Stage 8, behind a human approval check that lives in code, not in the prompt.
"""
import json

from langchain_core.tools import tool

from oncall import mock_scheduler


@tool
def get_run_status(job: str, limit: int = 5) -> str:
    """List the most recent runs of a pipeline job, newest first, with status,
    start/end time and rows loaded. Use it to find the failed run and the last
    successful run. Example job: orders_daily."""
    runs = mock_scheduler.list_runs(job, limit)
    if not runs:
        return f"No runs found for job {job!r}. Known jobs: {', '.join(mock_scheduler.list_jobs())}"
    return json.dumps(runs, indent=2)


@tool
def get_run_logs(job: str, run_id: str) -> str:
    """Fetch the full log of one run of a pipeline job. Get run_id from
    get_run_status. Compare a failed run's log with the last successful run's
    log to spot what changed."""
    try:
        return mock_scheduler.read_log(job, run_id)
    except KeyError as e:
        return f"Error: {e}"


READ_ONLY_TOOLS = [get_run_status, get_run_logs]
