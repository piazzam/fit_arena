"""Modulo di branding Fit Arena.

Identità visiva: due colori "da duello" (corallo per lo slot A, teal per lo slot B) che
richiamano il meccanismo di confronto cieco al centro del prodotto — non sono i colori del
logo, sono un dispositivo funzionale riusato ovunque l'interfaccia mostra un confronto
testa a testa. Razionale completo in BRAND.md, non ripeterlo qui nei commenti.

Import sempre le costanti da qui, mai hex hardcoded in app_pages/: un domani un ritocco
palette resta in un solo punto (qui + .streamlit/config.toml) invece che sparso in giro.
Chiamare setup_brand() per prima cosa in app.py, prima di qualunque altro comando
Streamlit — stesso vincolo di st.set_page_config in generale.
"""

from pathlib import Path
from typing import Literal

import streamlit as st

# --- Palette (valori "light"; le varianti dark sono gestite via CSS
# prefers-color-scheme in _CSS_BASE, non da queste costanti — Streamlit non espone un
# modo affidabile per leggere il tema attivo lato server prima del render) ------------
PAPER = "#FAF6F0"
INK = "#16191C"
SAND = "#EFE6D8"
MUTED = "#6B7280"
CORAL = "#C64E36"  # slot A / accento primario
TEAL = "#1D8E86"  # slot B / accento secondario

CHART_COLORS = [CORAL, TEAL, "#B08D57", "#4A5A6B"]

_ASSETS_DIR = Path(__file__).parent / "assets"
_FAVICON_PATH = _ASSETS_DIR / "badge.svg"

_FONT_IMPORT_URL = (
    "https://fonts.googleapis.com/css2?"
    "family=Space+Grotesk:wght@500;700&"
    "family=Inter:wght@400;500;600&"
    "family=IBM+Plex+Mono:wght@500;600&display=swap"
)

_CSS_BASE = f"""
<style>
@import url('{_FONT_IMPORT_URL}');

:root {{
  --fa-paper: {PAPER};
  --fa-ink: {INK};
  --fa-sand: {SAND};
  --fa-muted: {MUTED};
  --fa-coral: {CORAL};
  --fa-teal: {TEAL};
}}

@media (prefers-color-scheme: dark) {{
  :root {{
    --fa-paper: {INK};
    --fa-ink: #F5F1EA;
    --fa-sand: #1E2428;
    --fa-muted: #9AA3AC;
    --fa-coral: #FF8F73;
    --fa-teal: #4FD6CB;
  }}
}}

html, body, [class*="css"] {{
  font-family: 'Inter', sans-serif;
  font-size: 17px;
}}

h1, h2, h3, .fa-display {{
  font-family: 'Space Grotesk', sans-serif;
  font-weight: 700;
  letter-spacing: -0.01em;
}}

.fa-mono, .fa-elo {{
  font-family: 'IBM Plex Mono', monospace;
  font-variant-numeric: tabular-nums;
}}

/* Leggibilità: i default di Streamlit sono pensati per dashboard dense di widget,
   troppo piccoli per testo lungo da leggere con attenzione (piani di allenamento,
   domande di voto) - alziamo corpo, label e input di un passo. */
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li {{
  font-size: 1.05rem;
  line-height: 1.65;
}}

[data-testid="stCaptionContainer"] {{
  font-size: 0.95rem;
}}

[data-testid="stWidgetLabel"] p {{
  font-size: 1.05rem;
  font-weight: 500;
}}

[data-testid="stTextArea"] textarea {{
  font-size: 1.05rem;
}}

[data-testid="stRadio"] label p {{
  font-size: 1.02rem;
}}

.stButton button {{
  font-size: 1rem;
  padding: 0.5rem 1.3rem;
}}

.fa-wordmark {{
  font-family: 'Space Grotesk', sans-serif;
  font-weight: 700;
  font-size: 1.6rem;
  letter-spacing: -0.01em;
}}
.fa-wordmark .fa-w-fit {{ color: var(--fa-coral); }}
.fa-wordmark .fa-w-arena {{ color: var(--fa-teal); }}

/* Badge di slot: usato prima del voto (etichetta "A"/"B") e dopo (nome modello svelato) -
   il colore resta identico in entrambi i casi, è il filo conduttore, vedi BRAND.md. */
.fa-slot-badge {{
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  padding: 0.15rem 0.65rem;
  border-radius: 999px;
  font-family: 'Space Grotesk', sans-serif;
  font-weight: 600;
  font-size: 0.85rem;
  color: white;
}}
.fa-slot-badge.slot-a {{ background: var(--fa-coral); }}
.fa-slot-badge.slot-b {{ background: var(--fa-teal); }}

/* Colonna di risposta in una battaglia: card con bordo superiore colorato, non solo
   una riga di testo libera sullo sfondo - rende le due risposte due blocchi confrontabili
   a colpo d'occhio invece di un muro di testo unico.
   Nota: queste classi puntano a st.container(key=...), non a <div> HTML aperti a mano -
   un <div> aperto in un st.markdown e chiuso in un altro NON avvolge gli elementi
   Streamlit nel mezzo (ogni st.markdown/st.write vive nel proprio contenitore isolato),
   quindi l'unico modo affidabile di stilare un blocco multi-elemento e st.container(key=)
   con la classe st-key-<key> generata automaticamente da Streamlit. */
.st-key-fa-slot-a-card, .st-key-fa-slot-b-card {{
  border-top: 4px solid transparent;
  border-radius: 0.75rem;
  background: var(--fa-sand);
  padding: 1rem 1.1rem 1.25rem;
}}
.st-key-fa-slot-a-card {{ border-top-color: var(--fa-coral); }}
.st-key-fa-slot-b-card {{ border-top-color: var(--fa-teal); }}

/* Riquadro di testo scorrevole per la risposta (altezza fissata via st.container(height=..)
   lato Python): le due risposte restano confrontabili anche se una e molto piu lunga
   dell'altra, e i controlli di voto restano raggiungibili senza uno scroll infinito oltre
   due piani di allenamento interi. */
.st-key-fa-slot-a-text, .st-key-fa-slot-b-text {{
  margin-top: 0.6rem;
  padding: 0.6rem 0.85rem;
  background: var(--fa-paper);
  border-radius: 0.5rem;
}}

/* Riepilogo della richiesta sopra il confronto: separato visivamente ma non in primo
   piano, cosi lo sguardo va prima alle due risposte, non al testo del prompt. */
.st-key-fa-recap {{
  margin-bottom: 1.5rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid var(--fa-sand);
}}

/* Card per ciascuna domanda di voto: separa visivamente le due domande indipendenti
   (qualita / tono) cosi non sembrano un'unica domanda ripetuta due volte. */
.st-key-fa-vote-quality, .st-key-fa-vote-tone {{
  background: var(--fa-sand);
  border-radius: 0.75rem;
  padding: 1rem 1.1rem 0.5rem;
}}

/* Badge rank #1 in classifica - unico uso "libero" del corallo fuori dal contesto A/B,
   intenzionale: vedi BRAND.md, sezione classifica */
.fa-rank-first {{
  background: var(--fa-coral);
  color: white;
  border-radius: 999px;
  padding: 0.05rem 0.5rem;
  font-family: 'IBM Plex Mono', monospace;
  font-weight: 600;
}}
</style>
"""


def setup_brand() -> None:
    """Page config + iniezione CSS globale. Chiamare per prima in app.py."""
    st.set_page_config(
        page_title="Fit Arena",
        page_icon=str(_FAVICON_PATH),
        layout="wide",
    )
    st.markdown(_CSS_BASE, unsafe_allow_html=True)


def wordmark(size_rem: float = 1.6) -> None:
    """Wordmark come testo live stilizzato (non immagine): nitido, selezionabile,
    indipendente dal tema."""
    st.markdown(
        f'<span class="fa-wordmark" style="font-size:{size_rem}rem">'
        f'<span class="fa-w-fit">Fit</span> <span class="fa-w-arena">Arena</span>'
        f"</span>",
        unsafe_allow_html=True,
    )


def slot_badge_html(label: str, slot: Literal["a", "b"]) -> str:
    """HTML del badge colorato per uno slot di confronto (a=corallo, b=teal).
    Ritorna una stringa, non fa il render da sola: componila dentro l'st.markdown della
    colonna chiamante, così il layout resta a carico di chi chiama, non di questo modulo."""
    return f'<span class="fa-slot-badge slot-{slot}">{label}</span>'


def slot_card_key(slot: Literal["a", "b"]) -> str:
    """Key per lo st.container() che fa da card di una colonna di battaglia (bordo
    superiore colorato). Uso tipico:
        with st.container(key=slot_card_key("a")):
            ... contenuto colonna (badge, risposta, ecc.) ...
    Lo stile (classe st-key-<key>) e definito in _CSS_BASE.
    """
    return f"fa-slot-{slot}-card"


def slot_text_key(slot: Literal["a", "b"]) -> str:
    """Key per lo st.container(height=...) che ospita il testo scorrevole della
    risposta all'interno della card di uno slot. Vedi slot_card_key per l'uso tipico."""
    return f"fa-slot-{slot}-text"


def rank_badge_html(rank: int) -> str:
    """Badge per la posizione in classifica. Solo il rank 1 usa lo stile evidenziato
    (fa-rank-first); dal 2 in poi resta testo semplice in fa-mono, deciso in
    app_pages/leaderboard.py, non qui."""
    if rank == 1:
        return f'<span class="fa-rank-first">#{rank}</span>'
    return f'<span class="fa-mono">#{rank}</span>'
