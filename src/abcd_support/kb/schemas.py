from __future__ import annotations

from pydantic import BaseModel, Field


class Article(BaseModel):
    """A help-centre article, used as the retrieval corpus from Sprint 2 on.

    ABCD ships `guidelines.json`, but at ~100KB it is too small to evaluate
    retrieval against. So the corpus is generated, grounded in those
    guidelines so it describes the same company the conversations do.
    """

    title: str
    category: str = Field(
        description="an ABCD flow, e.g. account_access, order_issue, subscription_inquiry"
    )
    tags: list[str]
    related_intents: list[str] = Field(
        description="ABCD subflows this article helps resolve, e.g. recover_password"
    )
    body_markdown: str = Field(description="the full article content in Markdown")
