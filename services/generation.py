import logging
import random
from concurrent.futures import ThreadPoolExecutor
from typing import Callable

from config.generation import GENERATION_TIMEOUT_SECONDS
from providers.base import GenerationResult
from providers.factory import get_provider

logger = logging.getLogger(__name__)


def generate_with_fallback(
    model: dict,
    prompt: str,
    system: str,
    candidates: list[dict],
    exclude_ids: set[str],
    on_progress: Callable[[str], None] | None = None,
) -> tuple[dict, GenerationResult]:
    """Genera una risposta con `model`. Se la chiamata fallisce o supera il timeout,
    ritenta con un altro modello attivo (preferendo un provider diverso), finché non
    ne restano di disponibili. Ritorna il modello effettivamente usato col risultato.

    `on_progress` riceve solo messaggi generici (nessun nome di modello/provider, per
    non rivelare all'utente chi sta generando prima del voto alla cieca). I dettagli
    reali (modello, provider, esito) vengono stampati su stdout per debug da riga di
    comando."""
    tried = set(exclude_ids) | {model["id"]}
    current = model

    while True:
        logger.info(
            "chiamata a %s (provider=%s, model_ref=%s)",
            current["display_name"], current["provider"], current["model_ref"],
        )
        if on_progress:
            on_progress("generazione in corso...")

        # Niente `with ThreadPoolExecutor(...) as executor:`: allo scope-exit chiamerebbe
        # shutdown(wait=True), che blocca finché il thread non finisce DAVVERO - vanificando
        # il timeout sotto, perché future.result(timeout=...) solleva l'eccezione ma poi si
        # resterebbe comunque bloccati sull'uscita del `with` in attesa della chiamata reale
        # (che su un modello lento può durare molto più di GENERATION_TIMEOUT_SECONDS).
        # shutdown(wait=False) lascia il thread abbandonato a finire per conto suo.
        executor = ThreadPoolExecutor(max_workers=1)
        try:
            future = executor.submit(get_provider(current).generate, prompt, system=system)
            result = future.result(timeout=GENERATION_TIMEOUT_SECONDS)
            logger.info("completato: %s (provider=%s)", current["display_name"], current["provider"])
            if on_progress:
                on_progress("completato.")
            return current, result
        except Exception as exc:  # noqa: BLE001 - provider gratuiti falliscono in vari modi (503, timeout, rate limit)
            # str(exc) è vuoto per concurrent.futures.TimeoutError: senza type(exc).__name__
            # un timeout finiva loggato come "fallito: ... - " senza nessun motivo visibile.
            logger.warning(
                "fallito: %s (provider=%s) - %s: %s",
                current["display_name"], current["provider"], type(exc).__name__, exc or "nessun dettaglio",
            )
            if on_progress:
                on_progress("non ha risposto, provo un altro modello...")
            remaining = [m for m in candidates if m["id"] not in tried]
            if not remaining:
                raise RuntimeError(f"Tutti i modelli disponibili hanno fallito. Ultimo errore: {exc}") from exc
            different_provider = [m for m in remaining if m["provider"] != current["provider"]]
            current = random.choice(different_provider or remaining)
            tried.add(current["id"])
        finally:
            executor.shutdown(wait=False)
