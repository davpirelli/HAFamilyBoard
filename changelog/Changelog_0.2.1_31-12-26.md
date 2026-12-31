# Changelog 0.2.1 — 31/12/2026

## Vista settimana su telefono
Sotto i 760 px di larghezza della card i giorni sono affiancati e si scorrono col dito, invece di
formare un lungo elenco. Il giorno successivo resta in parte visibile, per far capire che si può
scorrere. La settimana corrente si apre su oggi e gli aggiornamenti non spostano il giorno in vista.
Con la card larga restano le sette colonne.

## File da caricare sul server

Destinazione: `/config/custom_components/familyboard/`

1. `www/familyboard-cards.js` — card compilate.
2. `manifest.json` — versione 0.2.1.

### Note di deploy
- Caricare i due file insieme: la versione fa scaricare al browser la card nuova.
- Riavviare Home Assistant, poi ricaricare la pagina del browser.
- Nessun file di configurazione da sovrascrivere, nessuno script SQL.
