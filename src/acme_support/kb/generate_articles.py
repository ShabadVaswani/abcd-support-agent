"""Generate the Acme Telecom help-center article set.

Plumbing (loop, LLM calls, saving to disk) is wired up below. What's left for
you to design is the actual content strategy:

  - TOPICS: the list of (topic, category) pairs to generate articles for.
    Aim for 150-300 articles covering every intent in config/intents.yaml,
    plus general FAQ/how-to content. Vary specificity (e.g. not just "Billing"
    but "How to dispute a charge on your Acme Telecom invoice").
  - SYSTEM_PROMPT: the instructions that shape article quality/style/grounding.
    This is the prompt whose quality determines your Sprint 2 retrieval eval
    numbers, so iterate on it — look at a handful of generated articles before
    committing to a wording.

Run with: python scripts/run_generate_kb.py
"""

from __future__ import annotations

import json
from pathlib import Path

from acme_support.config import DATA_DIR, load_company_config
from acme_support.kb.schemas import Article
from acme_support.llm_client import generate_structured

KB_OUTPUT_DIR = DATA_DIR / "kb"

# TODO: replace with a real topic list derived from config/intents.yaml and
# config/company.yaml. Each entry becomes one user-prompt call.
TOPICS: list[tuple[str, str]] = [
    # (topic, category)
    # ("How to check your order status", "orders"),
]

# TODO: iterate on this — it's the single highest-leverage prompt in Sprint 1.
SYSTEM_PROMPT = """\
TODO: You are a technical writer producing help-center articles for {company_name}.
Ground every article in the company's actual products and policies (provided
below). Write in a neutral, factual support-article tone. Do not invent
policy details that aren't specified.

Company context:
{company_context}
"""


def build_system_prompt() -> str:
    company = load_company_config()
    return SYSTEM_PROMPT.format(
        company_name=company["name"],
        company_context=json.dumps(company, indent=2),
    )


def generate_article(topic: str, category: str, system_prompt: str) -> Article:
    user_prompt = f"Write a help-center article about: {topic}\nCategory: {category}"
    return generate_structured(system=system_prompt, user=user_prompt, schema=Article)


def main() -> None:
    if not TOPICS:
        raise SystemExit(
            "TOPICS is empty — fill it in (see TODO in generate_articles.py) before running."
        )

    KB_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    system_prompt = build_system_prompt()

    for i, (topic, category) in enumerate(TOPICS):
        article = generate_article(topic, category, system_prompt)
        out_path = KB_OUTPUT_DIR / f"{i:04d}_{article.category}.json"
        out_path.write_text(article.model_dump_json(indent=2), encoding="utf-8")
        print(f"[{i + 1}/{len(TOPICS)}] wrote {out_path.name}")


if __name__ == "__main__":
    main()
