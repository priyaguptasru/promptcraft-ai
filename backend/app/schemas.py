from typing import Literal
from pydantic import BaseModel, Field, field_validator


class PromptRequest(BaseModel):
    """Defines and validates incoming JSON requests from the React frontend."""

    user_input: str = Field(
        ...,
        min_length=5,
        max_length=4000,
        description="The user's raw idea, story, or conversational requirement.",
    )
    language: Literal["English", "Hindi"] = Field(
        default="English",
        description="Preferred output language for the generated prompt.",
    )
    is_regenerate: bool = Field(
        default=False,
        description="True when the user clicks Regenerate for a fresh variation.",
    )

    @field_validator("user_input")
    @classmethod
    def check_not_blank(cls, value: str) -> str:
        # Strip extra spaces and make sure the input contains real content
        cleaned = value.strip()
        if len(cleaned) < 5:
            raise ValueError("Please enter at least 5 characters describing your idea.")
        return cleaned


class PromptResponse(BaseModel):
    """Defines the JSON response returned to the React frontend."""

    generated_prompt: str
    language: str
