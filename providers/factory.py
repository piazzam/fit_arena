import streamlit as st

from providers.anthropic_provider import AnthropicProvider
from providers.base import LLMProvider
from providers.groq_provider import GroqProvider
from providers.huggingface import HuggingFaceProvider
from providers.openai_provider import OpenAIProvider
from providers.openrouter_provider import OpenRouterProvider


def get_provider(model_row: dict) -> LLMProvider:
    """Costruisce il provider corretto per la riga `models` fornita."""
    provider = model_row["provider"]
    model_ref = model_row["model_ref"]

    if provider == "huggingface":
        return HuggingFaceProvider(model_ref, token=st.secrets["HF_TOKEN"])
    if provider == "groq":
        return GroqProvider(model_ref, api_key=st.secrets["GROQ_API_KEY"])
    if provider == "openai":
        return OpenAIProvider(model_ref, api_key=st.secrets["OPENAI_API_KEY"])
    if provider == "anthropic":
        return AnthropicProvider(model_ref, api_key=st.secrets["ANTHROPIC_API_KEY"])
    if provider == "openrouter":
        return OpenRouterProvider(model_ref, api_key=st.secrets["OPENROUTER_API_KEY"])

    raise ValueError(f"Provider non supportato: {provider}")
