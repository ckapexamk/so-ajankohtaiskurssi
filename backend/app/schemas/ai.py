from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class AIRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    period: Literal["week", "month"]
    focus: str | None = Field(default=None, min_length=1, max_length=200)


class AIResponse(BaseModel):
    summary: str = ""
    strengths: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    caveats: list[str] = Field(default_factory=list)