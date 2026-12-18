# On-call assistant for a data pipeline

An AI on-call assistant for data pipelines. When a scheduled job fails, it
investigates the way an on-call engineer would: it checks the run history, reads
the logs, compares the failed run with the last good one, and explains the cause
and a fix in plain English.

It is read-only by design. It can look, but it can't restart, rerun or change
anything without human approval.

Running example: `orders_daily` fails at 3 AM because the upstream file switched
`order_date` from `2026-12-17` to `17/12/2026`.

## Stage map

| Stage | LinkedIn part | Date | What the assistant gains | Course source | Status |
|---|---|---|---|---|---|
| 1 | LLM vs agent | posted | Plain LLM only guesses from the alert text | Session 1 | Done |
| 2 | Tools | Dec 18 | Read-only `get_run_status`, `get_run_logs` + agent loop | Session 1, Session 2 | Done |
| 3 | Memory | Dec 19 | Short-term (conversation resent each call) + long-term incident notes | Session 1 | Next |
| 4 | Instructions | Dec 22 | System prompt: read-only, cite log lines, "I don't know", Cause · Evidence · Fix | Session 2 (RTCO, structured output) | |
| 5 | RAG | Dec 24 | Answers from team runbooks it has never seen | RAG session, notebook | |
| 6 | Embeddings | Dec 26 | "late data" finds "delayed ingestion" (HuggingFace MiniLM) | RAG session, notebook | |
| 7 | Chunking | Dec 29 | Runbook split so "do NOT restart" stays with its context | Chunking Strategies | |
| 8 | Full loop | Dec 31 | `restart_job` behind human approval in code; end-to-end incident | All | |

## Layout

```
oncall/            shared code that grows each stage
  llm.py           get_llm(): Groq (default, like the course) or OpenAI
  mock_scheduler.py  fake scheduler reading data/
  tools.py         Stage 2 read-only tools
  agent.py         the loop: model asks, code acts, repeat
  (memory.py, prompts.py, rag.py, actions.py arrive in Stages 3–8)
stages/            one runnable script per LinkedIn part
data/              runs.json + logs/ (mock pipeline); runbooks/ arrives in Stage 5
tests/             offline tests with a scripted fake model, no API key needed
```

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # add GROQ_API_KEY
python -m stages.stage1_llm_vs_agent
python -m stages.stage2_tools
pytest -q                       # works without a key
```

## Safety rule (from Part 2 onward)

The assistant is read-only. It has no tool that can restart, rerun or change a
job. When an action tool arrives in Stage 8, the approval check lives in code,
so the model can't skip it.
