from typing import Protocol, TypedDict


class Insight(TypedDict):
    """Stuctured insight dictionary"""

    summary: str
    strengths: list[str]
    recommendations: list[str]
    caveats: list[str]



class AIProvider(Protocol):
    """AI provider interface"""

    async def generate_insight(self, context: dict) -> Insight:
        """Generate an insight from context"""
        ...
