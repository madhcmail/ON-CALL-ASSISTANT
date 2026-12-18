"""Offline tests: no API key needed. A scripted fake model stands in for the LLM."""
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from oncall import mock_scheduler
from oncall.agent import run_agent
from oncall.tools import READ_ONLY_TOOLS, get_run_logs, get_run_status


class ScriptedModel(GenericFakeChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


def test_latest_orders_run_failed_and_previous_succeeded():
    runs = mock_scheduler.list_runs("orders_daily")
    assert runs[0]["status"] == "failed"
    assert runs[1]["status"] == "success"


def test_failed_log_shows_date_format_change():
    log = get_run_logs.invoke({"job": "orders_daily", "run_id": "orders_daily_2026-12-18"})
    assert "does not match format '%Y-%m-%d'" in log
    good = get_run_logs.invoke({"job": "orders_daily", "run_id": "orders_daily_2026-12-17"})
    assert "Sample order_date values: 2026-12-16" in good


def test_unknown_job_and_run_are_handled():
    assert "Known jobs" in get_run_status.invoke({"job": "nope"})
    assert get_run_logs.invoke({"job": "orders_daily", "run_id": "x"}).startswith("Error")


def test_tools_are_read_only():
    names = {t.name for t in READ_ONLY_TOOLS}
    assert names == {"get_run_status", "get_run_logs"}
    assert not any(w in n for n in names for w in ("restart", "rerun", "delete", "write"))


def test_agent_loop_runs_requested_tools_then_answers():
    script = iter([
        AIMessage(content="", tool_calls=[{"name": "get_run_status", "args": {"job": "orders_daily"}, "id": "c1"}]),
        AIMessage(content="", tool_calls=[{"name": "get_run_logs",
                                           "args": {"job": "orders_daily", "run_id": "orders_daily_2026-12-18"},
                                           "id": "c2"}]),
        AIMessage(content="Upstream changed order_date to DD/MM/YYYY."),
    ])
    model = ScriptedModel(messages=script)
    answer = run_agent(model, READ_ONLY_TOOLS, "Why did orders_daily fail?", verbose=False)
    assert "DD/MM/YYYY" in answer


def test_agent_stops_at_step_limit():
    looping = iter([AIMessage(content="", tool_calls=[{"name": "get_run_status",
                                                         "args": {"job": "orders_daily"}, "id": f"c{i}"}])
                    for i in range(10)])
    answer = run_agent(ScriptedModel(messages=looping), READ_ONLY_TOOLS, "?", max_steps=3, verbose=False)
    assert answer.startswith("Stopped")
