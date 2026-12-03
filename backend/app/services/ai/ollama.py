import json
import httpx

from app.core.config import get_settings
from app.services.ai.base import Insight


class OllamaProvider:
    async def generate_insight(self, context: dict) -> Insight:
        settings = get_settings()
        prompt = (
            "Generate a short insight based on this context:\n"
            f"{json.dumps(context, ensure_ascii=False)}"
        )

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{settings.ollama_base_url.rstrip('/')}/api/generate",
                json={
                    "model": settings.ollama_model,
                    "prompt": prompt,
                    "stream": False,
                },
            )
        response.raise_for_status()

        payload = response.json()
        generated_text = payload.get("response")
        if not isinstance(generated_text, str):
            raise ValueError("Ollama response had no generated text")

        return {
            "summary": generated_text,
            "strengths": [],
            "recommendations": [],
            "caveats": [],
        }