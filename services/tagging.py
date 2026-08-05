import streamlit as st
from huggingface_hub import InferenceClient

from config.training import TAGGING_THRESHOLD, TAGGING_TOP_K, TRAINING_FOCUS_AREAS, ZERO_SHOT_MODEL


def classify_training_focus(text: str) -> list[str]:
    """Ritorna le aree di allenamento predette (score >= soglia) per la richiesta, come
    pre-selezione da confermare/modificare dall'utente. In caso di errore ritorna lista vuota."""
    client = InferenceClient(token=st.secrets["HF_TOKEN"])
    try:
        results = client.zero_shot_classification(
            text,
            candidate_labels=TRAINING_FOCUS_AREAS,
            multi_label=True,
            model=ZERO_SHOT_MODEL,
        )
    except Exception:
        return []

    top = sorted(results, key=lambda r: r.score, reverse=True)[:TAGGING_TOP_K]
    return [r.label for r in top if r.score >= TAGGING_THRESHOLD]
