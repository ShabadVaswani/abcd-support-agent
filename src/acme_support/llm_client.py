"""Thin wrapper around OpenRouter for bulk synthetic-data generation.

OpenRouter exposes an OpenAI-compatible API, so we use the `openai` SDK with
`base_url` pointed at OpenRouter. That means one API key gives you access to
Claude, GPT, Gemini, Llama, DeepSeek etc. by changing a single model string.

Structured output works by sending the Pydantic model's JSON Schema as a
`response_format` of type `json_schema` with `strict: true`. The provider is
then constrained to emit JSON matching that shape, and we validate it with
Pydantic before returning. If a model/provider ignores the constraint or
returns malformed JSON, `generate_structured` retries.

`generate_many` runs calls concurrently -- you will be making hundreds to
thousands of generation calls in Sprint 1, and doing that serially takes hours.
"""

from __future__ import annotations

import json
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Callable, Iterable, TypeVar

from openai import OpenAI
from pydantic import BaseModel, ValidationError

from acme_support.config import get_settings

T = TypeVar("T", bound=BaseModel)

_client: OpenAI | None = None


def get_client() -> OpenAI:
    global _client
    if _client is None:
        settings = get_settings()
        if not settings.openrouter_api_key:
            raise RuntimeError(
                "OPENROUTER_API_KEY is not set. Copy .env.example to .env and fill it in."
            )
        _client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=settings.openrouter_api_key,
        )
    return _client


def _strict_schema(schema: type[BaseModel]) -> dict:
    """Convert a Pydantic model to a JSON Schema accepted by strict mode.

    Strict structured output requires `additionalProperties: false` on every
    object, and requires that every property be listed in `required`. Pydantic
    does not add either by default, so we walk the schema and patch it.
    """
    root = schema.model_json_schema()

    def patch(node: dict) -> None:
        if not isinstance(node, dict):
            return
        if node.get("type") == "object" or "properties" in node:
            node["additionalProperties"] = False
            if "properties" in node:
                node["required"] = list(node["properties"].keys())
        for value in node.values():
            if isinstance(value, dict):
                patch(value)
            elif isinstance(value, list):
                for item in value:
                    patch(item)

    patch(root)
    for definition in root.get("$defs", {}).values():
        patch(definition)
    return root


def generate_structured(
    system: str,
    user: str,
    schema: type[T],
    model: str | None = None,
    max_tokens: int = 4096,
    temperature: float = 1.0,
    max_attempts: int = 3,
) -> T:
    """Call the model and return a validated instance of `schema`.

    Use for bulk generation where `system` is a fixed prompt template reused
    across many calls (e.g. "you are a KB article writer for Acme Telecom...")
    and `user` carries the per-call variation (the specific topic/scenario).
    """
    settings = get_settings()
    client = get_client()

    last_error: Exception | None = None
    for attempt in range(max_attempts):
        try:
            response = client.chat.completions.create(
                model=model or settings.llm_model,
                max_tokens=max_tokens,
                temperature=temperature,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": schema.__name__,
                        "strict": True,
                        "schema": _strict_schema(schema),
                    },
                },
            )
            content = response.choices[0].message.content
            if not content:
                raise ValueError("model returned empty content")
            return schema.model_validate_json(content)
        except (ValidationError, ValueError, json.JSONDecodeError) as exc:
            # Bad output shape -- worth retrying, the model may get it right.
            last_error = exc
        except Exception as exc:  # network / rate limit / provider error
            last_error = exc
        time.sleep(2**attempt)

    raise RuntimeError(f"generate_structured failed after {max_attempts} attempts") from last_error


R = TypeVar("R")


def generate_many(
    items: Iterable,
    fn: Callable[[object], R],
    max_workers: int = 8,
    on_error: str = "skip",
) -> list[R]:
    """Run `fn` over `items` concurrently, preserving input order.

    `on_error="skip"` drops failed items (and prints why); `on_error="raise"`
    aborts the whole run on the first failure.
    """
    items = list(items)
    results: list[R | None] = [None] * len(items)

    def run(index_item):
        index, item = index_item
        try:
            return index, fn(item)
        except Exception as exc:
            if on_error == "raise":
                raise
            print(f"  ! item {index} failed: {exc}")
            return index, None

    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        for index, value in pool.map(run, enumerate(items)):
            results[index] = value

    return [r for r in results if r is not None]
