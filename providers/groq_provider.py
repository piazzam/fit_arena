from groq import Groq

from config.generation import MAX_TOKENS
from providers.base import GenerationResult, LLMProvider


class GroqProvider(LLMProvider):
    """Modelli open-source (Llama, Mixtral, Gemma, Qwen, DeepSeek, ...) serviti da Groq.
    Attivalo aggiungendo una riga in `models` con provider='groq' e impostando
    GROQ_API_KEY nei secrets."""

    def __init__(self, model_ref: str, api_key: str, max_tokens: int = MAX_TOKENS):
        super().__init__(model_ref)
        self._client = Groq(api_key=api_key)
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
