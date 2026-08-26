from __future__ import annotations

from pydantic import BaseModel, Field


class Turn(BaseModel):
    role: str = Field(description='"customer" or "agent"')
    content: str


class GroundTruth(BaseModel):
    intent: str
    required_tools: list[str] = Field(
        default_factory=list, description="tool names that must be called to resolve this correctly"
    )
    correct_resolution: str = Field(description="what a correct final agent response should achieve")
    should_escalate_to_human: bool = False


class Conversation(BaseModel):
    persona: str = Field(description="short description of the customer, e.g. mood/context")
    intent: str
    difficulty: str = Field(description='"easy" | "medium" | "hard"')
    turns: list[Turn]
    ground_truth: GroundTruth
