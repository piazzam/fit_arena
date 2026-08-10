import queue
import random
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait

import streamlit as st

import brand
from config.training import FALLBACK_FOCUS, TRAINING_FOCUS_AREAS
from db.ratings import apply_match_result, get_active_models
from services.generation import generate_with_fallback
from services.tagging import classify_training_focus

brand.setup_brand()

DEFAULT_STATE = {
    "stage": "input",
    "prompt": "",
    "predicted_tags": [],
    "confirmed_tags": [],
    "pair": None,       # tuple(model_a_row, model_b_row)
    "responses": None,  # (response_a, response_b)
    "elo_deltas": None,
    "fallback_notes": [],
}

for key, value in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = value


def reset():
    for key, value in DEFAULT_STATE.items():
        st.session_state[key] = value
    st.session_state.pop("vote_quality", None)
    st.session_state.pop("vote_tone", None)


brand.wordmark()
st.caption(
    "Chiedi consiglio al tuo allenatore virtuale, confronta le risposte di due modelli "
    "e vota il migliore."
)

if st.session_state.stage == "input":
    st.markdown("#### Scrivi la tua richiesta di allenamento")
    prompt = st.chat_input(
        "Es: Dammi una scheda per aumentare la forza sulle gambe in 8 settimane, 3 sedute a settimana."
    )
    if prompt:
        if not prompt.strip():
            st.warning("Scrivi una richiesta prima di continuare.")
        else:
            st.session_state.prompt = prompt
            with st.spinner("Classificazione in corso..."):
                st.session_state.predicted_tags = classify_training_focus(prompt)
            st.session_state.stage = "tagging"
            st.rerun()

elif st.session_state.stage == "tagging":
    with st.container(key="fa-recap"):
        st.markdown(f"**Richiesta:** {st.session_state.prompt}")

    st.markdown("#### Conferma l'area di allenamento")
    selected = st.multiselect(
        "Aree rilevate — conferma o modifica (puoi selezionarne più di una)",
        options=TRAINING_FOCUS_AREAS,
        default=st.session_state.predicted_tags,
    )

    col1, col2 = st.columns(2)
    with col1:
        if st.button("← Modifica richiesta"):
            reset()
            st.rerun()
    with col2:
        if st.button("Conferma e genera risposte", type="primary"):
            active_models = get_active_models()
            if len(active_models) < 2:
                st.error("Servono almeno 2 modelli attivi nella tabella `models` per generare un confronto.")
            else:
                st.session_state.confirmed_tags = selected or [FALLBACK_FOCUS]
                st.session_state.pair = tuple(random.sample(active_models, 2))
                st.session_state.stage = "generating"
                st.rerun()

elif st.session_state.stage == "generating":
    model_a, model_b = st.session_state.pair
    system_prompt = (
        "Sei un personal trainer esperto e certificato. Rispondi in italiano come un allenatore: "
        "dai consigli di allenamento pratici, sicuri, personalizzati e basati su evidenze scientifiche. "
        "Se mancano informazioni rilevanti (livello, obiettivi, eventuali infortuni) puoi segnalarlo, "
        "ma fornisci comunque indicazioni concrete e utilizzabili. "
        f"La richiesta riguarda: {', '.join(st.session_state.confirmed_tags)}."
    )
    progress_queue: queue.Queue[str] = queue.Queue()

    def make_on_progress(label: str):
        def _on_progress(message: str) -> None:
            progress_queue.put(f"{label}: {message}")
        return _on_progress

    try:
        active_models = get_active_models()
        with st.status("Generazione dei consigli in corso...", expanded=True) as status:
            with ThreadPoolExecutor(max_workers=2) as executor:
                future_a = executor.submit(
                    generate_with_fallback, model_a, st.session_state.prompt, system_prompt,
                    active_models, {model_b["id"]}, make_on_progress("Allenatore A"),
                )
                future_b = executor.submit(
                    generate_with_fallback, model_b, st.session_state.prompt, system_prompt,
                    active_models, {model_a["id"]}, make_on_progress("Allenatore B"),
                )
                pending = {future_a, future_b}
                while pending:
                    _, pending = wait(pending, timeout=0.5, return_when=FIRST_COMPLETED)
                    while not progress_queue.empty():
                        status.write(progress_queue.get_nowait())
                used_model_a, result_a = future_a.result()
                used_model_b, result_b = future_b.result()
            status.update(label="Generazione completata", state="complete")

        fallback_notes = []
        if used_model_a["id"] != model_a["id"]:
            fallback_notes.append(
                "⚠️ Allenatore A: il modello scelto non ha risposto, è stato sostituito con un altro."
            )
        if used_model_b["id"] != model_b["id"]:
            fallback_notes.append(
                "⚠️ Allenatore B: il modello scelto non ha risposto, è stato sostituito con un altro."
            )
        st.session_state.fallback_notes = fallback_notes
        st.session_state.pair = (used_model_a, used_model_b)
        st.session_state.responses = (result_a, result_b)
        st.session_state.stage = "battle"
        st.rerun()
    except Exception as exc:  # noqa: BLE001 - provider gratuiti possono fallire in vari modi
        st.error(f"Errore durante la generazione: {exc}")
        if st.button("Riprova"):
            st.session_state.stage = "tagging"
            st.rerun()

elif st.session_state.stage == "battle":
    with st.container(key="fa-recap"):
        st.markdown(f"**Richiesta:** {st.session_state.prompt}")
        st.caption(f"Area di allenamento: {', '.join(st.session_state.confirmed_tags)}")

    for note in st.session_state.fallback_notes:
        st.warning(note)

    st.markdown("#### Confronta le due proposte")

    result_a, result_b = st.session_state.responses
    col1, col2 = st.columns(2)
    with col1:
        with st.container(key=brand.slot_card_key("a")):
            st.markdown(brand.slot_badge_html("Allenatore A", "a"), unsafe_allow_html=True)
            with st.container(key=brand.slot_text_key("a"), height=420):
                st.write(result_a.text)
            if result_a.truncated:
                st.caption("⚠️ Risposta troncata: il modello ha raggiunto il limite di lunghezza (max_tokens) prima di finire.")
    with col2:
        with st.container(key=brand.slot_card_key("b")):
            st.markdown(brand.slot_badge_html("Allenatore B", "b"), unsafe_allow_html=True)
            with st.container(key=brand.slot_text_key("b"), height=420):
                st.write(result_b.text)
            if result_b.truncated:
                st.caption("⚠️ Risposta troncata: il modello ha raggiunto il limite di lunghezza (max_tokens) prima di finire.")

    st.divider()
    st.markdown("#### Vota")
    st.caption(
        "Le due domande sono indipendenti: puoi preferire un allenatore per gli esercizi "
        "e un altro per come si esprime."
    )

    VOTE_OPTIONS = ["A", "Pareggio", "B"]
    VOTE_CODES = {"A": "a", "Pareggio": "tie", "B": "b"}

    vote_col1, vote_col2 = st.columns(2)
    with vote_col1:
        with st.container(key="fa-vote-quality"):
            quality_choice = st.radio(
                "💪 Qualità dell'allenamento — esercizi proposti, struttura, correttezza tecnica",
                options=VOTE_OPTIONS,
                index=None,
                horizontal=True,
                key="vote_quality",
            )
    with vote_col2:
        with st.container(key="fa-vote-tone"):
            tone_choice = st.radio(
                "💬 Tono della risposta — chiarezza, stile, leggibilità del testo",
                options=VOTE_OPTIONS,
                index=None,
                horizontal=True,
                key="vote_tone",
            )

    if st.button(
        "Conferma voti",
        type="primary",
        disabled=quality_choice is None or tone_choice is None,
    ):
        model_a, model_b = st.session_state.pair
        st.session_state.elo_deltas = apply_match_result(
            prompt=st.session_state.prompt,
            training_tags=st.session_state.confirmed_tags,
            model_a_id=model_a["id"],
            model_b_id=model_b["id"],
            response_a=result_a.text,
            response_b=result_b.text,
            response_a_truncated=result_a.truncated,
            response_b_truncated=result_b.truncated,
            winner_quality=VOTE_CODES[quality_choice],
            winner_tone=VOTE_CODES[tone_choice],
        )
        st.toast("Voto registrato")
        st.session_state.stage = "result"
        st.rerun()

elif st.session_state.stage == "result":
    model_a, model_b = st.session_state.pair
    st.markdown(
        f'{brand.slot_badge_html(model_a["display_name"], "a")} '
        f'{brand.slot_badge_html(model_b["display_name"], "b")}',
        unsafe_allow_html=True,
    )
    st.caption("Elo aggiornato per ogni ambito in cui rientra la richiesta.")

    category_labels = {"quality": "Qualità dell'allenamento", "tone": "Tono della risposta"}
    for category, scopes in st.session_state.elo_deltas.items():
        st.markdown(f"#### {category_labels.get(category, category)}")
        for scope, deltas in scopes.items():
            st.markdown(
                f'<div class="fa-vote-card">'
                f'<strong>{scope}</strong><br>'
                f'{model_a["display_name"]}: '
                f'<span class="fa-elo">{deltas["a_before"]:.0f} → {deltas["a_after"]:.0f}</span> · '
                f'{model_b["display_name"]}: '
                f'<span class="fa-elo">{deltas["b_before"]:.0f} → {deltas["b_after"]:.0f}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )

    if st.button("Nuova richiesta", type="primary"):
        reset()
        st.rerun()
