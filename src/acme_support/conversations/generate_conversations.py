"""Generate synthetic customer support conversations with ground-truth labels.

This is your Sprint 8 eval gold set, so the ground_truth fields need to be
genuinely correct, not just plausible-sounding. Plumbing is wired below; you
still need to design:

  - SCENARIOS: persona x intent x difficulty combinations to sample from.
    Cross config/intents.yaml against a small set of personas (frustrated,
    confused, straightforward, non-native speaker, etc.) and difficulties.
  - SYSTEM_PROMPT: instructions for producing a realistic multi-turn
    conversation AND correctly filling out ground_truth. Consider seeding
    with real Bitext utterances (data/raw/bitext.csv) as few-shot style
    reference so phrasing looks like real customer language, and referencing
    ABCD's action-based structure for how required_tools should be justified.

Run with: python scripts/run_generate_conversations.py
"""

from __future__ import annotations

from acme_support.config import DATA_DIR, load_company_config, load_intents_config
from acme_support.conversations.schemas import Conversation
from acme_support.llm_client import generate_structured

CONVERSATIONS_OUTPUT_DIR = DATA_DIR / "synthetic_conversations"

# TODO: build this from config/intents.yaml + a persona list + difficulty levels.
SCENARIOS: list[dict] = [
    # {"intent": "check_order_status", "persona": "...", "difficulty": "easy"},
]

# TODO: iterate on this — ground_truth quality depends entirely on this prompt.
SYSTEM_PROMPT = """\
TODO: You are generating realistic customer support conversations for
{company_name}, a telecom company. Given a persona, intent, and difficulty,
produce a multi-turn conversation between a customer and a support agent,
plus accurate ground_truth about what correct resolution looks like.

Company context:
{company_context}
"""


def build_system_prompt() -> str:
    company = load_company_config()
    return SYSTEM_PROMPT.format(
        company_name=company["name"],
        company_context=company["description"],
    )


def generate_conversation(scenario: dict, system_prompt: str) -> Conversation:
    user_prompt = (
        f"Intent: {scenario['intent']}\n"
        f"Persona: {scenario['persona']}\n"
        f"Difficulty: {scenario['difficulty']}"
    )
    return generate_structured(system=system_prompt, user=user_prompt, schema=Conversation)


def main() -> None:
    if not SCENARIOS:
        raise SystemExit(
            "SCENARIOS is empty — fill it in (see TODO in generate_conversations.py) before running."
        )

    CONVERSATIONS_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    system_prompt = build_system_prompt()

    for i, scenario in enumerate(SCENARIOS):
        conversation = generate_conversation(scenario, system_prompt)
        out_path = CONVERSATIONS_OUTPUT_DIR / f"{i:05d}_{conversation.intent}.json"
        out_path.write_text(conversation.model_dump_json(indent=2), encoding="utf-8")
        print(f"[{i + 1}/{len(SCENARIOS)}] wrote {out_path.name}")


if __name__ == "__main__":
    main()
