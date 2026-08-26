# Acme Telecom Support Agent

A generative AI customer support agent platform built with synthetic data —
RAG, MCP tools, agent orchestration, evals, and serving, modeled on a
production support-agent stack.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -e .
copy .env.example .env        # then fill in ANTHROPIC_API_KEY
```

## Sprint 1 — run order

```bash
python scripts/download_bitext.py         # pull real intent data, review category/intent counts
# reconcile config/intents.yaml against the printed output
python scripts/init_db.py                  # create + seed customers/orders/subscriptions
# fill in TOPICS + SYSTEM_PROMPT in src/acme_support/kb/generate_articles.py
python scripts/run_generate_kb.py
# fill in SCENARIOS + SYSTEM_PROMPT in src/acme_support/conversations/generate_conversations.py
python scripts/run_generate_conversations.py
pytest -q
```

## Layout

```
config/            company + intent definitions (edit these first)
src/acme_support/  package: config loading, LLM client, DB models, generators
scripts/           CLI entry points
data/               generated output (gitignored: raw/, db/)
tests/
```
