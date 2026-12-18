"""One place to create the chat model, so every stage uses the same one."""
import os

from dotenv import load_dotenv

load_dotenv()


def get_llm(temperature: float = 0):
    provider = os.getenv("LLM_PROVIDER", "groq").lower()
    key_name = {"groq": "GROQ_API_KEY", "openai": "OPENAI_API_KEY"}.get(provider)
    if key_name and not os.getenv(key_name):
        raise SystemExit(f"{key_name} is not set. Copy .env.example to .env in the repo root and add your key.")
    if provider == "groq":
        from langchain_groq import ChatGroq

        return ChatGroq(model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"), temperature=temperature)
    if provider == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-5-mini"), temperature=temperature)
    raise ValueError(f"Unknown LLM_PROVIDER: {provider!r} (use groq or openai)")
