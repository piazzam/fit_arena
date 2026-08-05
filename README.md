# Fit Arena

Clone di LM Arena focalizzato sull'allenamento: confronta diversi LLM usati come "allenatore" — MVP in Streamlit.

## Setup

1. **Supabase**: crea un progetto, apri l'SQL editor ed esegui [`supabase/schema.sql`](supabase/schema.sql). Crea tabelle `models` (con 4 modelli HuggingFace seedati), `ratings` e `matches`.
2. **Secrets**: copia `.streamlit/secrets.toml.example` in `.streamlit/secrets.toml` e inserisci le tue credenziali (`SUPABASE_URL`, `SUPABASE_KEY`, `HF_TOKEN`). `OPENAI_API_KEY`/`ANTHROPIC_API_KEY` sono opzionali.
3. **Dipendenze**:
   ```
   pip install -r requirements.txt
   ```
4. **Avvio**:
   ```
   streamlit run app.py
   ```

## Aggiungere un modello a pagamento (OpenAI/Anthropic)

Inserisci una riga nella tabella `models` con `provider='openai'` o `'anthropic'` e `model_ref` pari all'id del modello (es. `gpt-4o-mini`, `claude-sonnet-4-5`), poi imposta la relativa chiave API nei secrets. `providers/factory.py` sceglie automaticamente il provider giusto, nessun'altra modifica necessaria.

## Struttura

- `app.py` — flusso principale: richiesta di allenamento → tagging area di allenamento (con conferma) → generazione risposte A/B (come allenatore) → voto.
- `pages/1_Leaderboard.py` — leaderboard Elo, globale o per area di allenamento.
- `providers/` — interfaccia comune (`base.py`) e implementazioni HuggingFace/OpenAI/Anthropic.
- `services/elo.py` — calcolo Elo puro. `services/tagging.py` — classificazione zero-shot dell'area di allenamento.
- `config/training.py` — elenco delle aree di allenamento (Forza, Ipertrofia, Cardio, ecc.), facilmente estendibile.
- `db/` — client Supabase e query su `models`/`ratings`/`matches`.
