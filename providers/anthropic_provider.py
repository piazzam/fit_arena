from anthropic import Anthropic

from config.generation import MAX_TOKENS
from providers.base import GenerationResult, LLMProvider


class AnthropicProvider(LLMProvider):
    """Pronto per modelli di frontiera Anthropic (es. claude-sonnet). Attivalo aggiungendo
    una riga in `models` con provider='anthropic' e impostando ANTHROPIC_API_KEY nei secrets."""

    def __init__(self, model_ref: str, api_key: str, max_tokens: int = MAX_TOKENS):
        super().__init__(model_ref)
        self._client = Anthropic(api_key=api_key)
        self.max_tokens = max_tokens

    def generate(self, prompt: str, system: str | None = None) -> GenerationResult:
        response = self._client.messages.create(
            model=self.model_ref,
            system=system or "",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=self.max_tokens,
        )
        return GenerationResult(text=response.content[0].text, truncated=response.stop_reason == "max_tokens")
