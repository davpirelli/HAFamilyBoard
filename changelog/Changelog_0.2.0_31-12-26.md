# Changelog 0.2.0 — 31/12/2026

Vista settimana, cambio sporadico, PIN per le stelline e annunci vocali.

## Logica

### Vista settimana
Nuova card `familyboard-week-card`: sette colonne se c'è spazio, elenco su telefono. Riceve i dati da
una sottoscrizione WebSocket (`websocket.py`) e si aggiorna in tempo reale, anche per giorni che il
sensore di oggi non contiene.

### Cambio sporadico
Dalle card si scelgono le persone per un solo giorno, qualsiasi, anche con una sola squadra. La
rotazione non cambia. `swap_turn` accetta `restore` per tornare al turno previsto. Nella card di oggi
il pulsante con le frecce ora apre la scelta, invece di passare subito all'altra squadra.

### PIN
Facoltativo, da 4 a 8 cifre. Se attivo conta solo il PIN, non l'utente collegato: su un tablet
condiviso l'utente non dice chi sta toccando lo schermo. Blocco di 5 minuti dopo 5 errori, per
utente. Passa da un comando WebSocket e non da un'azione, perché Home Assistant salva i dati delle
azioni nel database.

### Annunci vocali (`announcer.py`)
Altoparlanti (con una voce TTS) e satelliti Assist. Riepilogo a un orario scelto, solo se restano
compiti; promemoria e premi se richiesto; azione `familyboard.announce` per le automazioni.

### Altro
- Impostazioni divise per argomento: genitori e notifiche, PIN, annunci vocali.
- Le card non si ridisegnano più a ogni cambio di posizione delle persone.

## File da caricare sul server

Destinazione: `/config/custom_components/familyboard/`

1. `__init__.py` — nuove azioni, comandi WebSocket e annunci.
2. `announcer.py` — **nuovo**, annunci vocali.
3. `websocket.py` — **nuovo**, dati settimanali e stelline con PIN.
4. `board.py` — PIN e cambio sporadico.
5. `config_flow.py` — impostazioni divise per argomento.
6. `const.py` — nuove costanti.
7. `notifier.py` — promemoria e premi ad alta voce.
8. `sensor.py` — attributo `pin_required`.
9. `services.yaml` — `announce` e `restore`.
10. `strings.json`, `translations/en.json`, `translations/it.json` — testi.
11. `www/familyboard-cards.js` — card compilate.
12. `manifest.json` — versione 0.2.0.

### Note di deploy
- Caricare tutti i file insieme: dipendono l'uno dall'altro.
- Riavviare Home Assistant, poi ricaricare la pagina del browser.
- Da NON sovrascrivere: `/config/.storage/`. Attività, bambini e stelline restano validi.
- Nessuno script SQL. `assets/`, `frontend/`, `dev/`, `tests/` e `changelog/` non vanno caricati.
