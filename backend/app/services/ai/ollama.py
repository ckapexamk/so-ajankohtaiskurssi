import json
import httpx
import logging

from pydantic import ValidationError

from app.core.config import get_settings
from app.services.ai.base import Insight
from app.schemas.ai import AIResponse


class OllamaUnavailable(RuntimeError):
    pass


logger = logging.getLogger(__name__)

class OllamaProvider:
    async def generate_insight(self, context: dict) -> Insight:
        settings = get_settings()

        prompt = (
            "Generate a short insight from the context below. "
            "Return only JSON with these fields: summary (string), strengths "
            "(list of strings), recommendations (list of strings), and caveats "
            "(list of strings). Do not include Markdown fences.\n"
            f"{json.dumps(context, ensure_ascii=False)}"
        )
        try:
            async with httpx.AsyncClient(timeout=settings.ollama_timeout_seconds) as client:
                response = await client.post(
                    f"{settings.ollama_base_url.rstrip('/')}/api/generate",
                    json={
                        "model": settings.ollama_model,
                        "prompt": prompt,
                        "stream": False,
                        "format": AIResponse.model_json_schema(),
                    },
                )
        except httpx.TimeoutException as exc:
            raise OllamaUnavailable("Ollama timed out.") from exc
        except httpx.ConnectError as exc:
            raise OllamaUnavailable("Could not connect to Ollama.") from exc
        except httpx.TransportError as exc:
            raise OllamaUnavailable("Ollama request failed or was interrupted.") from exc
        
        response.raise_for_status()

        payload = response.json()
        raw_text = payload.get("response")
        if not isinstance(raw_text, str):
            raise ValueError("Ollama response had no generated text")

        generated_text = strip_markdown(raw_text)
        try:
            insight = AIResponse.model_validate_json(generated_text)
        except ValidationError as exc:
            logger.warning("Ollama returned invalid JSON: %s", exc)
            return AIResponse().model_dump()

        return insight.model_dump()


def strip_markdown(text: str) -> str:
    lines = text.strip().splitlines()
    if (
        len(lines) >= 2
        and lines[0].strip().startswith("```")
        and lines[-1].strip() == "```"
    ):
        return "\n".join(lines[1:-1]).strip()
    return text.strip()