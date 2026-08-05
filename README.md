# Fit Arena

Fit Arena is an [LM Arena](https://lmarena.ai/)-style blind comparison tool, focused on
fitness coaching: it pits two LLMs against each other as "virtual personal trainers"
and lets the user vote on the better response. Votes feed an Elo rating per model,
computed both globally and per training focus area (strength, hypertrophy, cardio, etc.).

Built as a Streamlit MVP with a hosted Postgres database as the backend.

Note: the app's UI and generated coaching responses are in Italian (the target
audience for this MVP); this README and the codebase are in English.

## How it works

1. The user describes what kind of training help they want (e.g. "give me an 8-week
   leg strength program, 3 sessions/week").
2. A zero-shot classifier (`facebook/bart-large-mnli`) tags the request with one or
   more training focus areas; the user confirms or adjusts the tags.
3. Two active models are picked at random and asked to answer the same prompt in
   parallel, each acting as a certified personal trainer.
4. The user votes on two independent axes — training quality (exercises, structure,
   technical correctness) and tone (clarity, style) — without knowing which model is
   which.
5. Elo ratings for both models are updated per category and per scope (global +
   confirmed focus areas) and persisted to the database.
6. The leaderboard page shows rankings globally or filtered by training focus area.

## Project structure

- [`app.py`](app.py) — main flow: training request → focus-area tagging (with
  confirmation) → parallel A/B response generation → voting.
- [`pages/1_Leaderboard.py`](pages/1_Leaderboard.py) — Elo leaderboard, global or
  filtered by training focus area.
- [`providers/`](providers) — common interface (`base.py`) plus HuggingFace, OpenAI,
  and Anthropic implementations; `factory.py` picks the right one based on a model's
  `provider` field in the database.
- [`services/elo.py`](services/elo.py) — pure Elo rating calculation.
  [`services/tagging.py`](services/tagging.py) — zero-shot classification of the
  training focus area.
- [`config/training.py`](config/training.py) — list of training focus areas
  (Strength, Hypertrophy, Cardio, etc.), easy to extend.
  [`config/generation.py`](config/generation.py) — generation settings (e.g. max
  tokens).
- [`db/`](db) — database client and queries against `models` / `ratings` / `matches`.
  Schema and provisioning are managed internally and are not part of this public repo.
- [`brand.py`](brand.py) — visual identity (colors, typography, layout) and its
  Streamlit implementation.

## Setup

1. **Database**: provision a Postgres database with `models`, `ratings`, and
   `matches` tables (see `db/ratings.py` for the expected columns/queries). Schema
   setup is managed internally and not included in this public repo.
2. **Secrets**: create `.streamlit/secrets.toml` (git-ignored) with your credentials:
   ```toml
   SUPABASE_URL = "..."
   SUPABASE_KEY = "..."
   HF_TOKEN = "..."
   # optional, only needed for paid providers
   OPENAI_API_KEY = "..."
   ANTHROPIC_API_KEY = "..."
   ```
3. **Dependencies**:
   ```
   pip install -r requirements.txt
   ```
4. **Run**:
   ```
   streamlit run app.py
   ```

## Adding a paid model (OpenAI/Anthropic)

Insert a row into the `models` table with `provider='openai'` or `'anthropic'` and
`model_ref` set to the provider's model id (e.g. `gpt-4o-mini`,
`claude-sonnet-4-5`), then set the corresponding API key in your secrets.
`providers/factory.py` picks the right provider automatically — no other code
changes needed.
