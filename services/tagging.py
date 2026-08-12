import logging
import time

import streamlit as st
from huggingface_hub import InferenceClient

from config.training import TAGGING_THRESHOLD, TAGGING_TOP_K, TRAINING_FOCUS_AREAS, ZERO_SHOT_MODEL

logger = logging.getLogger(__name__)


def classify_training_focus(text: str) -> list[str]:
    """Ritorna le aree di allenamento predette (score >= soglia) per la richiesta, come
    pre-selezione da confermare/modificare dall'utente. In caso di errore ritorna lista vuota."""
    client = InferenceClient(token=st.secrets["HF_TOKEN"])
    logger.info("Classificazione avviata (modello=%s, etichette=%d)", ZERO_SHOT_MODEL, len(TRAINING_FOCUS_AREAS))
    start = time.monotonic()
    try:
        results = client.zero_shot_classification(
            text,
            candidate_labels=TRAINING_FOCUS_AREAS,
            multi_label=True,
            model=ZERO_SHOT_MODEL,
        )
    except Exception:
        logger.exception("Classificazione fallita dopo %.1fs", time.monotonic() - start)
        return []

    elapsed = time.monotonic() - start
    top = sorted(results, key=lambda r: r.score, reverse=True)[:TAGGING_TOP_K]
    tags = [r.label for r in top if r.score >= TAGGING_THRESHOLD]
    logger.info("Classificazione completata in %.1fs -> %s (punteggi: %s)", elapsed, tags, {r.label: round(r.score, 2) for r in top})
    return tags
