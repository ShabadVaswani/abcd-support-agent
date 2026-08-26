# abcd-support-agent

A customer support AI agent built on the [ABCD dataset](https://github.com/asappresearch/abcd):
retrieval, tool calling, agent routing, guardrails, and evaluation.

Taught as a series of notebooks. Each one states an objective, then gives you
code with a deliberate bug in it. You fix the bug, run the cell, and move on.

## The data

[ABCD](https://github.com/asappresearch/abcd) (Action-Based Conversations
Dataset, ASAPP, MIT licence) is 10,042 human-to-human support conversations
for a single online clothing retailer, averaging 22 turns each.

Why this dataset over the alternatives:

- **One company.** Real conversations and generated help articles describe the
  same business, so retrieval has something relevant to find.
- **Real multi-turn dialogue.** Written by crowdworkers, not templated.
- **Fully annotated**, with 10 flows and 55 subflows. The annotations get
  hidden first so you can label a stratified sample yourself and measure
  agreement, then revealed and used as ground truth.
- **Actions are already a tool inventory.** `verify-identity`,
  `pull-up-account`, `offer-refund`, `update-order`, `subscription-status`,
  each with declared slots.
- **Policy is included.** `guidelines.json` is the agent policy document the
  conversations were produced under.

Its limits: no CSAT field, and the domain is apparel retail.

## Layout

```
notebooks/          the teaching surface, self-contained enough for Colab
src/abcd_support/   code that outgrew a notebook
scripts/            CLI entry points
data/               downloaded and derived data (gitignored)
tests/
```

Notebooks lead. When a function stops being interesting to retype, it moves
into `src/abcd_support/` or `notebooks/support_utils.py`.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -e .
copy .env.example .env         # then add your OpenRouter key
```

LLM calls go through [OpenRouter](https://openrouter.ai), so one key reaches
Claude, GPT, Gemini and others by changing `LLM_MODEL`. Any model you pick has
to support `response_format`, since `generate_structured` relies on strict
JSON schema output.

## Status

Sprint 1, in progress. Notebook sequence is still being designed.

The first commit in this repo (`85cda0c`) contains an earlier approach built
around a fictional telecom company with fully synthetic data, including a
written guide at `docs/sprint1-guide.html`. It was abandoned in favour of real
conversations. Nothing in the current tree depends on it.
