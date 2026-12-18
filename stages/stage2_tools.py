"""Stage 2 · LinkedIn Part 2 · Tools

Same 3 AM failure, but now the model can ask for the logs.
Watch the trace: the model never touches the scheduler. It asks for
get_run_status / get_run_logs, and our code runs them and sends results back.

Run:  python -m stages.stage2_tools
"""
from oncall.agent import run_agent
from oncall.llm import get_llm
from oncall.tools import READ_ONLY_TOOLS

QUESTION = "Why did the orders_daily load fail last night?"


def main():
    answer = run_agent(get_llm(), READ_ONLY_TOOLS, QUESTION)
    print("\n=== Answer ===")
    print(answer)


if __name__ == "__main__":
    main()
