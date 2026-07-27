"""Model registry — routes tasks to appropriate LLM providers."""

from shared.config.settings import settings

MODELS = {
    "reasoning": {
        "primary": {"provider": "gemini", "model": "gemini-2.5-flash"},
        "fallback": {"provider": "groq", "model": "llama-3.3-70b-versatile"},
    },
    "summarization": {
        "primary": {"provider": "gemini", "model": "gemini-2.5-flash"},
        "fallback": {"provider": "groq", "model": "llama-3.3-70b-versatile"},
    },
    "classification": {
        "primary": {"provider": "groq", "model": "llama-3.3-70b-versatile"},
        "fallback": {"provider": "gemini", "model": "gemini-2.5-flash"},
    },
}


def get_model_for_task(task_type: str) -> dict:
    return MODELS.get(task_type, MODELS["reasoning"])["primary"]
