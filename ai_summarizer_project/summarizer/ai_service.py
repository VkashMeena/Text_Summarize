"""
AI Service Layer — keeps API-calling logic separate from Django views.
(Good practice: views.py should stay thin; business logic lives here.)
"""

import os
import requests
from decouple import config

# Groq offers a free tier and uses the same request/response format as OpenAI --
# so this file barely changes if you swap providers later.
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
API_KEY = config("GROQ_API_KEY", default=None)  # reads from .env file automatically

# Roughly 4 characters per token for English text — used to keep requests
# within the model's context window before we even make the API call.
MAX_INPUT_CHARS = 12000

LENGTH_INSTRUCTIONS = {
    "short": "Summarize this in 2-3 concise sentences.",
    "medium": "Summarize this in a single well-structured paragraph.",
    "detailed": "Summarize this in multiple paragraphs, preserving key details, numbers, and structure.",
}


class SummarizerError(Exception):
    """Custom exception so views.py can catch AI-specific failures
    separately from generic Python errors."""
    pass


def build_prompt(text, length):
    instruction = LENGTH_INSTRUCTIONS.get(length, LENGTH_INSTRUCTIONS["medium"])
    return (
        f"{instruction} "
        f"Keep important facts, numbers, and names intact. "
        f"Do not add opinions or information not present in the original text.\n\n"
        f"Text:\n{text}"
    )


def summarize_text(text, length="medium"):
    """
    Sends text to the OpenAI API and returns a summary.
    Raises SummarizerError with a user-friendly message on failure —
    the view never needs to know about requests/HTTP internals.
    """
    if not API_KEY:
        raise SummarizerError(
            "AI service is not configured. Set the GROQ_API_KEY environment variable."
        )

    # Chunking guard: truncate oversized input rather than letting the API reject it
    if len(text) > MAX_INPUT_CHARS:
        text = text[:MAX_INPUT_CHARS]

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "llama-3.3-70b-versatile",  # Groq's free, fast model
        "messages": [
            {"role": "system", "content": "You are a precise, factual summarization assistant."},
            {"role": "user", "content": build_prompt(text, length)},
        ],
        "temperature": 0.3,   # low temperature — factual summarization, not creative writing
        "max_tokens": 500,
    }

    try:
        response = requests.post(GROQ_API_URL, headers=headers, json=payload, timeout=20)
        response.raise_for_status()

    except requests.exceptions.Timeout:
        raise SummarizerError("The AI service took too long to respond. Please try again.")
    except requests.exceptions.HTTPError:
        status = response.status_code
        if status == 401:
            raise SummarizerError("Invalid API key.")
        elif status == 429:
            raise SummarizerError("Rate limit reached. Please wait a moment and try again.")
        else:
            raise SummarizerError(f"AI service returned an error (status {status}).")
    except requests.exceptions.RequestException:
        raise SummarizerError("Could not reach the AI service. Check your internet connection.")

    try:
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, ValueError):
        raise SummarizerError("Received an unexpected response format from the AI service.")
