"""The agent loop: the model asks, your code acts, repeat until it answers.

Agent = LLM + Tools + Loop (+ Memory from Stage 3, Instructions from Stage 4).
"""
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage

BASIC_SYSTEM_PROMPT = (
    "You are an on-call assistant for a data pipeline. "
    "Use the tools to look things up before you answer. Answer briefly."
)


def agent_loop(llm_with_tools, tools_by_name, messages: list, max_steps: int = 6,
               verbose: bool = True) -> str:
    """Run the loop on `messages`, appending every AI and tool message to it."""
    for step in range(1, max_steps + 1):
        ai = llm_with_tools.invoke(messages)
        messages.append(ai)

        if not ai.tool_calls:          # no request -> this is the final answer
            return ai.content

        for call in ai.tool_calls:     # the model asked; our code decides and runs
            if verbose:
                print(f"[step {step}] model asks: {call['name']}({call['args']})")
            tool = tools_by_name.get(call["name"])
            result = tool.invoke(call["args"]) if tool else f"Error: unknown tool {call['name']!r}"
            if verbose:
                first = str(result).splitlines()[0] if result else ""
                print(f"[step {step}] code returns: {first} ...")
            messages.append(ToolMessage(content=str(result), tool_call_id=call["id"]))

    return "Stopped: reached the step limit without a final answer."


def run_agent(llm, tools, question: str, system_prompt: str = BASIC_SYSTEM_PROMPT,
              max_steps: int = 6, verbose: bool = True) -> str:
    """Stage 2: one question, no memory. Every call starts from zero."""
    messages = [SystemMessage(system_prompt), HumanMessage(question)]
    return agent_loop(llm.bind_tools(tools), {t.name: t for t in tools}, messages, max_steps, verbose)
