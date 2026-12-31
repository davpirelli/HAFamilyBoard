# Changelog 0.2.2 — 31/12/2026

- **Vista settimana:** ruotando il telefono, o quando cambia la larghezza della card, si torna a oggi.
  Prima si perdeva la posizione.
- **Date in inglese:** "Thu 31" invece di "31 Thu".
- **README:** immagini delle card.

## File da caricare sul server

Destinazione: `/config/custom_components/familyboard/`

1. `www/familyboard-cards.js` — card compilate.
2. `manifest.json` — versione 0.2.2.

### Note di deploy
- Caricare i due file insieme: la versione fa scaricare al browser la card nuova.
- Riavviare Home Assistant, poi ricaricare la pagina del browser.
- Nessun file di configurazione da sovrascrivere, nessuno script SQL.
