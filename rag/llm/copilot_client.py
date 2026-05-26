import os

from rag.config import get_config

_cfg = get_config()
_llm = _cfg["llm"]

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


def generate_with_copilot(
    prompt: str,
    *,
    temperature: float | None = None,
    max_tokens: int | None = None,
    model: str | None = None,
) -> str:
    """Central AI generation. Uses OpenAI when API key exists, else mock mode."""
    temp = temperature if temperature is not None else _llm["temperature_narrative"]
    tokens = max_tokens if max_tokens is not None else _llm["max_tokens"]
    model_name = model or _llm["model"]

    if not OPENAI_API_KEY:
        return (
            "MOCK AI RESPONSE\n\n"
            "Set OPENAI_API_KEY to enable full generation.\n\n"
            f"Prompt preview:\n{prompt[:400]}..."
        )

    try:
        from openai import OpenAI

        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an expert in Integrated Project Planning (IPP), "
                        "software development lifecycle, and enterprise documentation. "
                        "Generate structured, professional, implementation-ready content. "
                        "Never copy verbatim from reference examples; adapt to the project context."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            temperature=temp,
            max_tokens=tokens,
        )
        return response.choices[0].message.content or ""
    except Exception as e:
        return f"AI GENERATION FAILED: {e}"
