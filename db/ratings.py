from datetime import datetime, timezone

from config.providers import ENABLED_PROVIDERS
from db.supabase_client import get_client
from services.elo import compute_elo

DEFAULT_ELO = 1500.0
CATEGORIES = ("quality", "tone")


def get_active_models() -> list[dict]:
    """Modelli attivi il cui provider è abilitato in `config/providers.ENABLED_PROVIDERS`."""
    client = get_client()
    res = client.table("models").select("*").eq("active", True).execute()
    return [m for m in res.data if m["provider"] in ENABLED_PROVIDERS]


def _get_rating(client, model_id: str, scope: str, category: str) -> dict:
    res = (
        client.table("ratings")
        .select("*")
        .eq("model_id", model_id)
        .eq("scope", scope)
        .eq("category", category)
        .execute()
    )
    if res.data:
        return res.data[0]
    return {
        "model_id": model_id,
        "scope": scope,
        "category": category,
        "elo": DEFAULT_ELO,
        "games_played": 0,
        "wins": 0,
        "losses": 0,
        "ties": 0,
    }


def _upsert_rating(client, model_id: str, scope: str, category: str, new_elo: float, previous: dict, result: str) -> None:
    row = {
        "model_id": model_id,
        "scope": scope,
        "category": category,
        "elo": new_elo,
        "games_played": previous["games_played"] + 1,
        "wins": previous["wins"] + (1 if result == "win" else 0),
        "losses": previous["losses"] + (1 if result == "loss" else 0),
        "ties": previous["ties"] + (1 if result == "tie" else 0),
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    client.table("ratings").upsert(row, on_conflict="model_id,scope,category").execute()


def apply_match_result(
    prompt: str,
    training_tags: list[str],
    model_a_id: str,
    model_b_id: str,
    response_a: str,
    response_b: str,
    winner_quality: str,
    winner_tone: str,
    response_a_truncated: bool = False,
    response_b_truncated: bool = False,
) -> dict:
    """Aggiorna l'Elo per lo scope 'global' e per ciascuna area di allenamento taggata,
    separatamente per le categorie 'quality' e 'tone', e salva il match."""
    client = get_client()
    scopes = ["global"] + training_tags
    winners = {"quality": winner_quality, "tone": winner_tone}
    elo_deltas: dict = {}

    for category, winner in winners.items():
        score_a = {"a": 1.0, "b": 0.0, "tie": 0.5}[winner]
        a_result = "win" if winner == "a" else ("loss" if winner == "b" else "tie")
        b_result = "win" if winner == "b" else ("loss" if winner == "a" else "tie")

        elo_deltas[category] = {}
        for scope in scopes:
            rating_a = _get_rating(client, model_a_id, scope, category)
            rating_b = _get_rating(client, model_b_id, scope, category)
            new_a, new_b = compute_elo(rating_a["elo"], rating_b["elo"], score_a)

            _upsert_rating(client, model_a_id, scope, category, new_a, rating_a, a_result)
            _upsert_rating(client, model_b_id, scope, category, new_b, rating_b, b_result)

            elo_deltas[category][scope] = {
                "a_before": rating_a["elo"], "a_after": new_a,
                "b_before": rating_b["elo"], "b_after": new_b,
            }

    client.table("matches").insert(
        {
            "prompt": prompt,
            "training_tags": training_tags,
            "model_a_id": model_a_id,
            "model_b_id": model_b_id,
            "response_a": response_a,
            "response_b": response_b,
            "response_a_truncated": response_a_truncated,
            "response_b_truncated": response_b_truncated,
            "winner_quality": winner_quality,
            "winner_tone": winner_tone,
            "elo_deltas": elo_deltas,
        }
    ).execute()

    return elo_deltas


def get_leaderboard(scope: str, category: str) -> list[dict]:
    client = get_client()
    res = (
        client.table("ratings")
        .select("*, models(display_name, slug, provider, has_reasoning, has_web_search, has_tool_use)")
        .eq("scope", scope)
        .eq("category", category)
        .order("elo", desc=True)
        .execute()
    )
    return res.data
