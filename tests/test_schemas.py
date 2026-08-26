from abcd_support.kb.schemas import Article


def test_article_schema_round_trip():
    article = Article(
        title="How to recover your password",
        category="account_access",
        tags=["password", "login", "account"],
        related_intents=["recover_password"],
        body_markdown="## How to recover your password\n\n...",
    )
    parsed = Article.model_validate_json(article.model_dump_json())
    assert parsed == article
