"""Stage 1 · LinkedIn Part 1 · LLM vs agent

3 AM. orders_daily fails. All you have is the alert text.

A plain LLM can only guess from the text you paste. It has no way to look at
the logs, compare the last good run, or check anything. This script shows that
on purpose, so Stage 2 has something to fix.

Run:  python -m stages.stage1_llm_vs_agent
"""
from oncall.llm import get_llm

ALERT = "ALERT 03:01 orders_daily failed (exit code 1). 0 rows loaded into warehouse.orders."


def ask_plain_llm(llm, question: str) -> str:
    # Course pattern: one system message + one user message, no tools.
    response = llm.invoke([
        ("system", "You are an on-call assistant for a data pipeline. Answer briefly."),
        ("user", question),
    ])
    return response.content


def main():
    llm = get_llm()

    print("=== 1. The LLM sees only the alert ===")
    print(ask_plain_llm(llm, f"{ALERT}\nWhy did it fail?"))

    print("\n=== 2. Ask for something only the logs can tell you ===")
    print(ask_plain_llm(llm, f"{ALERT}\nWhat is the exact error on line 42 of the log?"))

    print(
        "\nNotice: answer 1 is a list of possible causes, and answer 2 is either "
        "'I can't see your logs' or a made-up error. Same model, no access. "
        "Stage 2 gives it a tool so it can check instead of guess."
    )


if __name__ == "__main__":
    main()
