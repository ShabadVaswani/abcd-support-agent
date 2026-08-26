from __future__ import annotations

from pydantic import BaseModel, Field


class Article(BaseModel):
    title: str
    category: str = Field(description="e.g. billing, account, technical_support")
    tags: list[str]
    related_intents: list[str] = Field(
        description="intent names from config/intents.yaml this article helps resolve"
    )
    body_markdown: str = Field(description="the full article content in Markdown")
