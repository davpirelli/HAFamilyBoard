# Changelog 0.1.0 — 30/12/2026

Prima versione di FamilyBoard: compiti a turno e stelline.

## Logica

### Turni (`rotation.py`)
Il turno è calcolato dalla data d'inizio, senza contatori salvati: riavvii e giorni saltati non
sfasano la rotazione. Con "ogni volta" su sette giorni i turni si invertono da soli la settimana
dopo. Con attività ogni N settimane contano solo le settimane attive, altrimenti con due squadre
toccherebbe sempre alla stessa.

### Stato (`board.py`)
Unico punto che modifica compiti fatti, scambi e stelline, salvati in `.storage`. Lo scambio vale per
un solo giorno. Storico: 60 giorni per i compiti, 50 movimenti per bambino.

Ogni modifica alla configurazione ricarica l'integrazione: le azioni arrivate in quel momento
attendono la fine, e le scritture in corso vengono completate prima di rileggere i dati.

### Permessi
Le azioni sulle stelline controllano l'utente lato server: solo i genitori, più le automazioni. La
card nasconde i pulsanti agli altri, ma è solo estetica.

### Notifiche (`notifier.py`)
Promemoria a chi è di turno, premio ai genitori, tramite l'app Companion dei dispositivi collegati
alla persona. Il pulsante "Fatto" completa il compito del giorno in cui è partita la notifica.

### Card (`frontend/`)
Sorgenti JS e Sass compilati con Vite in un solo file. Home Assistant può sostituire
`window.customElements` all'avvio, facendo perdere le card registrate prima: la registrazione aspetta
che l'app sia pronta. Il file viene caricato come risorsa Lovelace o, se le risorse
sono in YAML, con `add_extra_js_url`; mai in entrambi i modi. Home Assistant legge i moduli solo al
caricamento della pagina: dopo aver aggiunto l'integrazione va ricaricata, altrimenti compare
"Custom element not found". Lo ricorda anche il messaggio di fine configurazione.

### Icona (`brand/`)
Casa, stellina e spunta: famiglia, premi e compiti. HACS richiede almeno `brand/icon.png`. Il
sorgente vettoriale è `assets/icon.svg`.

### Ambiente di sviluppo (`dev/`)
Home Assistant in Docker sulla porta 8124, con il plugin montato dalla cartella del progetto e tre
persone di esempio. La porta diversa permette di tenerlo acceso insieme a quello di AvoidBlackout.
Serve solo per lo sviluppo: HACS non lo richiede.

## File da caricare sul server

Destinazione: `/config/custom_components/familyboard/`

1. `__init__.py` — avvio, azioni e caricamento delle card.
2. `board.py` — stato di compiti e stelline.
3. `calendar.py` — calendario dei turni.
4. `config_flow.py` — configurazione da interfaccia.
5. `const.py` — costanti.
6. `entity.py` — base delle entità.
7. `event.py` — entità evento.
8. `manifest.json` — versione 0.1.0.
9. `notifier.py` — notifiche.
10. `rotation.py` — calcolo dei turni.
11. `sensor.py` — sensori.
12. `services.yaml` — descrizione delle azioni.
13. `strings.json`, `translations/en.json`, `translations/it.json` — testi.
14. `www/familyboard-cards.js` — card compilate.
15. `brand/icon.png`, `brand/icon@2x.png` — icona dell'integrazione.

### Note di deploy
- Caricare l'intera cartella insieme: i file dipendono l'uno dall'altro.
- Serve Home Assistant 2025.4 o successivo.
- Riavviare Home Assistant, poi aggiungere l'integrazione da Impostazioni > Dispositivi e servizi
  e ricaricare la pagina del browser.
- Da NON sovrascrivere: `/config/.storage/familyboard.*`, che contiene compiti fatti e stelline.
- Nelle versioni successive aumentare `version` in `manifest.json` a ogni modifica delle card,
  altrimenti il browser usa quelle in cache.
- Nessuno script SQL. `assets/`, `frontend/`, `dev/`, `tests/` e `changelog/` non vanno caricati.
