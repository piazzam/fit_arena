from openai import OpenAI

from config.generation import MAX_TOKENS
from providers.base import GenerationResult, LLMProvider

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"


class OpenRouterProvider(LLMProvider):
    """Gateway a modelli multipli (OpenAI, Anthropic, Meta, DeepSeek, ...) via OpenRouter,
    con API compatibile OpenAI. Attivalo aggiungendo una riga in `models` con
    provider='openrouter' e model_ref nel formato 'org/model' (es. 'deepseek/deepseek-chat'),
    impostando OPENROUTER_API_KEY nei secrets."""

    def __init__(self, model_ref: str, api_key: str, max_tokens: int = MAX_TOKENS):
        super().__init__(model_ref)
        self._client = OpenAI(api_key=api_key, base_url=OPENROUTER_BASE_URL)
        self.max_tokens = max_tokens

    def generate(self, prompt: str, system: str | None = None) -> GenerationResult:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        response = self._client.chat.completions.create(
            model=self.model_ref,
            messages=messages,
            max_tokens=self.max_tokens,
        )
        choice = response.choices[0]
        return GenerationResult(text=choice.message.content, truncated=choice.finish_reason == "length")
