import streamlit as st

import brand
from config.training import TRAINING_FOCUS_AREAS
from db.ratings import get_leaderboard

brand.setup_brand()

brand.wordmark()
st.caption("Classifica")

category_labels = {"quality": "Qualità dell'allenamento", "tone": "Tono della risposta"}
category = st.selectbox("Categoria", options=list(category_labels.keys()), format_func=lambda c: category_labels[c])

scope_labels = {"global": "Globale", **{area: area for area in TRAINING_FOCUS_AREAS}}
scope = st.selectbox("Ambito", options=list(scope_labels.keys()), format_func=lambda s: scope_labels[s])

rows = get_leaderboard(scope, category)

FEATURE_BADGES = [
    ("has_reasoning", ":material/psychology: Ragionamento"),
    ("has_web_search", ":material/travel_explore: Ricerca web"),
    ("has_tool_use", ":material/build: Tool use"),
]

if not rows:
    st.info("Nessuna battaglia ancora votata per questa combinazione — inizia una battaglia dalla pagina Fit Arena.")
else:
    rows = sorted(rows, key=lambda r: r["elo"], reverse=True)

    header_cols = st.columns([1, 4, 2, 2, 2, 2, 2])
    for col, label in zip(header_cols, ["#", "Modello", "Elo", "Partite", "Vittorie", "Pareggi", "Sconfitte"]):
        col.markdown(f"**{label}**")

    for i, row in enumerate(rows):
        model = row["models"]
        cols = st.columns([1, 4, 2, 2, 2, 2, 2])
        cols[0].markdown(brand.rank_badge_html(i + 1), unsafe_allow_html=True)
        cols[1].write(model["display_name"])
        badges = [label for field, label in FEATURE_BADGES if model.get(field)]
        if badges:
            cols[1].caption(" · ".join(badges))
        cols[2].markdown(f'<span class="fa-elo">{round(row["elo"])}</span>', unsafe_allow_html=True)
        cols[3].markdown(f'<span class="fa-mono">{row["games_played"]}</span>', unsafe_allow_html=True)
        cols[4].markdown(f'<span class="fa-mono">{row["wins"]}</span>', unsafe_allow_html=True)
        cols[5].markdown(f'<span class="fa-mono">{row["ties"]}</span>', unsafe_allow_html=True)
        cols[6].markdown(f'<span class="fa-mono">{row["losses"]}</span>', unsafe_allow_html=True)
