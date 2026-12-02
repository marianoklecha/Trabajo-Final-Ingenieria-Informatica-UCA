import os
import time

from openai import OpenAI, APIError, APIConnectionError, RateLimitError

from anthropic_client import call_model as _call_anthropic_model
from config import (
    PROVIDERS,
    TEMPERATURE,
    MAX_TOKENS,
    MAX_RETRIES,
    RATE_LIMIT_WAIT_SECONDS,
    RETRY_BACKOFF_SECONDS,
)

_clients = {}


def _client_for(provider_key):
    if provider_key not in _clients:
        provider = PROVIDERS[provider_key]
        api_key = os.environ.get(provider["api_key_env"])
        if not api_key:
            raise EnvironmentError(
                f"Set the {provider['api_key_env']} environment variable before "
                f"running (add it to your .env file)."
            )
        _clients[provider_key] = OpenAI(api_key=api_key, base_url=provider["base_url"])
    return _clients[provider_key]


def call_model(messages, model_info):
    if model_info["provider"] == "anthropic":
        return _call_anthropic_model(messages, model_info)

    client = _client_for(model_info["provider"])
    max_tokens = model_info.get("max_tokens", MAX_TOKENS)
    last_answer, last_finish_reason = None, None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = client.chat.completions.create(
                model=model_info["id"],
                messages=messages,
                temperature=TEMPERATURE,
                max_tokens=max_tokens,
            )
            choice = response.choices[0]
            last_answer = choice.message.content or ""
            last_finish_reason = choice.finish_reason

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