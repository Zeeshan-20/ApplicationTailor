from pydantic import BaseModel, Field


class EvaluatorOutput(BaseModel):
    feedback: str = Field(description="Short, concrete feedback on the letter")
    criteria_met: bool = Field(
        description="True only if every statement in the letter is supported by the profile "
        "or the posting, the letter covers the main requirements and is about one page long"
    )