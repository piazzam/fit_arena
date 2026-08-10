import random
from concurrent.futures import ThreadPoolExecutor
from typing import Callable

from config.generation import GENERATION_TIMEOUT_SECONDS
from providers.base import GenerationResult
from providers.factory import get_provider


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
        print(f"[generation] chiamata a {current['display_name']} (provider={current['provider']}, model_ref={current['model_ref']})")
        if on_progress:
            on_progress("generazione in corso...")
        try:
            with ThreadPoolExecutor(max_workers=1) as executor:
                future = executor.submit(get_provider(current).generate, prompt, system=system)
                result = future.result(timeout=GENERATION_TIMEOUT_SECONDS)
            print(f"[generation] completato: {current['display_name']} (provider={current['provider']})")
            if on_progress:
                on_progress("completato.")
            return current, result
        except Exception as exc:  # noqa: BLE001 - provider gratuiti falliscono in vari modi (503, timeout, rate limit)
            print(f"[generation] fallito: {current['display_name']} (provider={current['provider']}) - {exc}")
            if on_progress:
                on_progress("non ha risposto, provo un altro modello...")
            remaining = [m for m in candidates if m["id"] not in tried]
            if not remaining:
                raise RuntimeError(f"Tutti i modelli disponibili hanno fallito. Ultimo errore: {exc}") from exc
            different_provider = [m for m in remaining if m["provider"] != current["provider"]]
            current = random.choice(different_provider or remaining)
            tried.add(current["id"])
