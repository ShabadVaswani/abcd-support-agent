from acme_support.conversations.schemas import Conversation, GroundTruth, Turn
from acme_support.kb.schemas import Article


def test_article_schema_round_trip():
    article = Article(
        title="How to reset your password",
        category="account",
        tags=["password", "login"],
        related_intents=["reset_password"],
        body_markdown="# How to reset your password\n\n...",
    )
    parsed = Article.model_validate_json(article.model_dump_json())
    assert parsed == article


def test_conversation_schema_round_trip():
    conversation = Conversation(
        persona="frustrated customer, second time contacting support",
        intent="request_refund",
        difficulty="medium",
        turns=[
            Turn(role="customer", content="I want a refund for my last order."),
            Turn(role="agent", content="I can help with that — can you share your order ID?"),
        ],
        ground_truth=GroundTruth(
            intent="request_refund",
            required_tools=["lookup_order", "issue_refund"],
            correct_resolution="Refund issued after verifying order eligibility.",
            should_escalate_to_human=False,
        ),
    )
    parsed = Conversation.model_validate_json(conversation.model_dump_json())
    assert parsed == conversation
