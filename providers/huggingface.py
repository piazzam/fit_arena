import time

from huggingface_hub import InferenceClient

from config.generation import MAX_TOKENS
from providers.base import GenerationResult, LLMProvider


class HuggingFaceProvider(LLMProvider):
    """Genera risposte tramite il router di HuggingFace Inference Providers
    (dispatch automatico verso i provider gratuiti disponibili per ogni modello)."""

    def __init__(self, model_ref: str, token: str, max_tokens: int = MAX_TOKENS, retries: int = 1):
        super().__init__(model_ref)
        self._client = InferenceClient(token=token)
        self.max_tokens = max_tokens
        self.retries = retries

    def generate(self, prompt: str, system: str | None = None) -> GenerationResult:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        last_error: Exception | None = None
        for attempt in range(self.retries + 1):
            try:
                completion = self._client.chat_completion(
                    messages=messages,
                    model=self.model_ref,
                    max_tokens=self.max_tokens,
                )
                choice = completion.choices[0]
                return GenerationResult(text=choice.message.content, truncated=choice.finish_reason == "length")
            except Exception as exc:  # noqa: BLE001 - provider gratuiti falliscono in modi vari (503, rate limit)
                last_error = exc
                if attempt < self.retries:
                    time.sleep(2)
        raise RuntimeError(f"Errore generazione con {self.model_ref}: {last_error}") from last_error
