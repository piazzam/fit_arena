from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class GenerationResult:
    text: str
    truncated: bool  # True se il modello si è fermato per aver raggiunto max_tokens


class LLMProvider(ABC):
    """Interfaccia comune a tutti i provider di modelli (gratuiti e a pagamento)."""

    def __init__(self, model_ref: str):
        self.model_ref = model_ref

    @abstractmethod
    def generate(self, prompt: str, system: str | None = None) -> GenerationResult:
        """Genera una risposta testuale per il prompt dato."""
        raise NotImplementedError
