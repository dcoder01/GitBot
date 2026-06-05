# Sends the prompt to Gemini and returns the response text.

import time
from google.genai import types

from rag.clients import get_gemini
from rag.config  import GEMINI_MODEL, TEMPERATURE, MAX_OUTPUT_TOKENS, RETRIES, RETRY_WAIT_BASE


def generate(prompt: str) -> str:
    """
    Calls Gemini with the given prompt.
    Retries on 429 (rate limit) and 503 (overloaded) with exponential backoff.
    """
    client = get_gemini()

    for attempt in range(1, RETRIES + 1):
        try:
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=TEMPERATURE,
                    max_output_tokens=MAX_OUTPUT_TOKENS,
                )
            )
            return response.text

        except Exception as e:
            err = str(e)
            is_retryable = (
                any(code in err for code in ["429", "503"]) or
                any(word in err.lower() for word in ["quota", "unavailable", "overloaded"])
            )

            if is_retryable and attempt < RETRIES:
                wait = RETRY_WAIT_BASE * attempt
                print(f"[generator] Retrying in {wait}s... (attempt {attempt}/{RETRIES}): {err[:80]}")
                time.sleep(wait)
            else:
                raise

    return "Sorry, I was unable to generate a response. Please try again."