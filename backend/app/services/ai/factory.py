from app.core.config import get_settings
from app.services.ai.base import AIProvider


class ProviderFactory:
    """Factory to return provider based on AI_PROVIDER env var."""

    def __init__(self, provider: str):
        self.provider = provider

    def ai_provider(self):
        if self.provider == "ollama":
            from app.services.ai.ollama import OllamaProvider

            return OllamaProvider()
        elif self.provider == "cloud":
            from app.services.ai.cloud import CloudProvider

            return CloudProvider()
        else:
            raise ValueError(f"Unknown provider: {self.provider}")


def get_ai_provider() -> AIProvider:
    settings = get_settings()
    return ProviderFactory(settings.ai_provider).ai_provider()