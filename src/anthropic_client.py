import os
import time

from anthropic import Anthropic, APIError, APIConnectionError, RateLimitError

from config import (
    ANTHROPIC_API_KEY_ENV,
    TEMPERATURE,
    MAX_TOKENS,
    MAX_RETRIES,
    RATE_LIMIT_WAIT_SECONDS,
    RETRY_BACKOFF_SECONDS,
)

_client = None

def _get_client():
    global _client
    if _client is None:
        api_key = os.environ.get(ANTHROPIC_API_KEY_ENV)
        if not api_key:
            raise EnvironmentError(
                f"Set the {ANTHROPIC_API_KEY_ENV} environment variable before "
                f"running (add it to your .env file)."
            )
        _client = Anthropic(api_key=api_key)
    return _client


def call_model(messages, model_info):
    client = _get_client()
    max_tokens = model_info.get("max_tokens", MAX_TOKENS)
    last_answer, last_finish_reason = None, None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = client.messages.create(
                model=model_info["id"],
                max_tokens=max_tokens,
                temperature=TEMPERATURE,
                messages=messages,
            )
            last_answer = response.content[0].text if response.content else ""

            if response.stop_reason == "max_tokens":
                last_finish_reason = "length"
            else:
                last_finish_reason = response.stop_reason

            if last_finish_reason != "length":
                return last_answer, last_finish_reason

            max_tokens *= 2
            print(f"  answer got cut off -- retrying with max_tokens={max_tokens}")

        except RateLimitError as error:
            print(f"  rate limited (attempt {attempt}/{MAX_RETRIES}) -- "
                  f"waiting {RATE_LIMIT_WAIT_SECONDS}s for the quota to reset")
            time.sleep(RATE_LIMIT_WAIT_SECONDS)

        except (APIConnectionError, APIError) as error:
            wait_seconds = RETRY_BACKOFF_SECONDS * attempt
            print(f"  retry {attempt}/{MAX_RETRIES} ({error}) -- waiting {wait_seconds}s")
            time.sleep(wait_seconds)

    if last_answer is not None:
        print("  still cut off after all retries -- saving it flagged for review")
        return last_answer, last_finish_reason

    raise RuntimeError("The API kept failing after several retries.")