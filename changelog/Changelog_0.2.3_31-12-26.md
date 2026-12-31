# Changelog 0.2.3 — 31/12/2026

## Lingua di notifiche e annunci
I testi usavano la lingua di sistema di Home Assistant, che può essere diversa da quella del profilo:
con il sistema in inglese si sentivano frasi inglesi con i nomi dei compiti in italiano.

- Nuova impostazione in *Configura > Genitori e notifiche*: automatica (sistema), inglese o italiano.
- Agli altoparlanti si chiede una voce nella stessa lingua dei testi, se il motore la supporta e quella
  predefinita è di un'altra lingua. I satelliti Assist usano la voce della loro pipeline.

## File da caricare sul server

Destinazione: `/config/custom_components/familyboard/`

1. `announcer.py` — lingua dei testi e della voce.
2. `notifier.py` — lingua delle notifiche.
3. `board.py` — lingua scelta.
4. `config_flow.py` — nuova impostazione.
5. `const.py` — nuove costanti.
6. `strings.json`, `translations/en.json`, `translations/it.json` — testi.
7. `manifest.json` — versione 0.2.3.

### Note di deploy
- Caricare tutti i file insieme, oppure aggiornare da HACS. Poi riavviare Home Assistant.
- Da NON sovrascrivere: `/config/.storage/`.
- Nessuno script SQL.
