# Fit Arena — identità visiva

## Posizionamento

Piattaforma community-driven di confronto cieco tra LLM sulla generazione di allenamenti.
Tono: community/sfida, gamificato, leggero — non un tool tecnico da laboratorio, ma nemmeno
puro intrattenimento: sotto la leggerezza ci sono dati reali (Elo, voti) che contano.

## Colore

6 hex nominati, coppia primaria "da duello" + 4 di supporto:

| Nome | Hex (light) | Hex (dark, via `prefers-color-scheme`) | Uso |
|---|---|---|---|
| `CORAL` | `#C64E36` | `#FF8F73` | Slot A di ogni confronto, wordmark (metà "Fit"), CTA primaria |
| `TEAL` | `#1D8E86` | `#4FD6CB` | Slot B di ogni confronto, wordmark (metà "Arena") |
| `PAPER` | `#FAF6F0` | `#16191C` | Sfondo pagina |
| `INK` | `#16191C` | `#F5F1EA` | Testo primario |
| `SAND` | `#EFE6D8` | `#1E2428` | Sfondo secondario (card, sidebar) |
| `MUTED` | `#6B7280` | `#9AA3AC` | Testo secondario, etichette |

**Regola non negoziabile**: corallo e teal non sono "i colori del logo", sono il codice
colore dello slot A/B — vanno riusati identici ovunque l'interfaccia mostra un confronto
testa a testa (modalità libera, modalità strutturata, storico battaglie). Non introdurre un
terzo colore per un futuro terzo elemento in comparazione: il prodotto è strutturalmente
binario (sempre 2 modelli), il codice colore riflette questo vincolo di dominio, non è
un'estetica arbitraria.

## Tipografia — 3 ruoli, deliberatamente diversi tra loro

- **Display** (titoli, wordmark): Space Grotesk, 700 — geometrica ma con carattere,
  coerente con il registro "arena/sfida" senza scadere nel finto-tech generico.
- **Corpo** (testo, form, label): Inter, 400/500/600 — la più leggibile per contenuti lunghi
  (piani di allenamento generati), volutamente neutra per contrasto con la display.
- **Utility/dati** (rating Elo, numero voti, ranking): IBM Plex Mono, 500/600, tabular
  figures — è la scelta di design più intenzionale delle tre: rende la classifica una vera
  "tabella scoreboard", rinforza "questi numeri sono dati misurati", non decorazione.

## Layout — schermata di battaglia (modalità libera e strutturata)

```
┌──────────────────────────────────────────────────┐
│  Fit Arena                          [Classifica]  │
├──────────────────────────────────────────────────┤
│  Prompt utente / Obiettivo strutturato             │
├─────────────────────┬──────────────────────────────┤
│ ▔▔▔ bordo corallo    │ ▔▔▔ bordo teal               │
│  Risposta A           │  Risposta B                  │
│  ...                  │  ...                         │
├─────────────────────┴──────────────────────────────┤
│  [A meglio]  [B meglio]  [Pari]  [Entrambi scarsi]  │
└──────────────────────────────────────────────────┘
```

Nessun nome modello prima del voto — solo il bordo colorato/badge identifica lo slot.
Dopo il voto, rivelare i nomi *dentro* lo stesso badge colorato (non sostituirlo con un
elemento neutro): il colore resta il filo conduttore prima e dopo la rivelazione.

## Layout — classifica

```
 #   Modello                    Elo     Voti
 1   Llama 3.1 8B Instruct      1180    342
 2   Qwen2.5 7B Instruct        1142    298
```
Colonne Elo/Voti in `fa-mono`, allineate a destra, tabular figures. Riga #1 può usare un
badge corallo per il rank (unico punto dove il corallo è usato "a sé stante" fuori dal
contesto slot A/B — è coerente perché il primo classificato è, concettualmente, chi ha
vinto più duelli).

## Elemento distintivo (signature)

Il codice colore slot A/corallo · slot B/teal, riusato in modo identico e prevedibile in
ogni schermata di confronto. Non il logo, non un'animazione: è la coerenza cromatica del
meccanismo di voto stesso a essere l'elemento memorabile. Tutto il resto dell'interfaccia
resta volutamente sobrio (Sand/Paper/Ink neutri, niente gradienti, niente ombre decorative)
perché il rischio estetico è speso lì, non altrove.

## Voce e tono

- Verbi attivi, minuscolo per default (sentence case), niente filler ("Ecco la tua
  classifica!" → "Classifica").
  Attenzione: **Space Grotesk in maiuscolo/Title Case per il wordmark e per Fit Arena come
  nome proprio non viola questa regola** — la regola sentence-case riguarda le label e le
  frasi dell'interfaccia, non i nomi propri.
- Un bottone dice esattamente cosa fa: "Vota" produce "Voto registrato", non "Grazie!".
- Errori specifici, mai vaghi, nella voce dell'interfaccia: "Il modello non ha generato un
  piano valido, ne genero un altro" non "Qualcosa è andato storto".
- Schermata vuota (nessuna battaglia ancora votata in classifica) è un invito ad agire:
  "Nessun voto ancora — inizia una battaglia", non un messaggio di errore travestito.

## Logo/wordmark

Il wordmark è **testo live stilizzato**, non un'immagine — resta nitido, selezionabile,
indipendente dal tema (stessa scelta tecnica del brand precedente, Z5 Club). Vedi
`brand.py::wordmark()`. L'unico asset immagine è `assets/badge.svg` (icona per favicon/
`st.logo`, non contiene il wordmark testuale).
