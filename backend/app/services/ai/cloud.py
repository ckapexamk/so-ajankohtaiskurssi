from app.services.ai.base import Insight


class CloudProviderError(RuntimeError):
    """Raise If CloudProvider has not been configured."""


class CloudProvider:
    """Configure env vars AI_API_KEY, AI_PROVIDER"""

    async def generate_insight(self, context: dict) -> Insight:
        raise CloudProviderError(
            "not configured"
        )