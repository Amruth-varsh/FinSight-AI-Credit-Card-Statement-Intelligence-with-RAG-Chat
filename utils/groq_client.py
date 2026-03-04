"""
groq_client.py — Shared Groq API client with retry logic.

Provides a singleton Groq client, exponential-backoff retry wrapper,
and a helper to strip markdown fences from LLM JSON responses.
"""

import os
import time
import traceback
from groq import Groq
from dotenv import load_dotenv

load_dotenv(override=True)

MODEL = "llama-3.3-70b-versatile"
_client = None


def get_client() -> Groq:
    """Lazily create and return a shared Groq client."""
    global _client
    if _client is None:
        api_key = os.getenv("GROQ_API_KEY")
        if api_key:
            api_key = api_key.strip().strip("'").strip('"')
        if not api_key:
            raise ValueError(
                "GROQ_API_KEY not found. Make sure your .env file exists at the "
                "credit-card-assistant/ root with: GROQ_API_KEY=gsk_..."
            )
        _client = Groq(api_key=api_key)
    return _client


def strip_markdown_json(text: str) -> str:
    """Strip ```json ... ``` or ``` ... ``` wrappers if the LLM adds them."""
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        lines = lines[1:] if lines[0].startswith("```") else lines
        lines = lines[:-1] if lines and lines[-1].strip() == "```" else lines
        text = "\n".join(lines).strip()
    return text


def call_groq(prompt: str, max_tokens: int = 1024, label: str = "") -> str:
    """
    Call Groq API with up to 3 retries and exponential backoff.

    Args:
        prompt:     The full prompt string.
        max_tokens: Maximum tokens for the response.
        label:      Human-readable label for log messages.

    Returns:
        Raw text response from the model.
    """
    client = get_client()
    max_retries = 3

    for attempt in range(1, max_retries + 1):
        try:
            completion = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=0.1,
            )
            return completion.choices[0].message.content
        except Exception as e:
            print(f"  [{label}] Error on attempt {attempt}: {e}")
            if attempt < max_retries:
                wait = 2 ** attempt
                print(f"  [{label}] Retrying in {wait}s ...")
                time.sleep(wait)
            else:
                print(f"  [{label}] Full traceback:\n{traceback.format_exc()}")
                raise RuntimeError(
                    f"Groq API call failed after {max_retries} attempts.\n"
                    f"Original error: {e}"
                )
