# WEST-01 — Ricognizione CI sul commit congelato (12 dicembre 2026)

**Solo due cavie nel seguito:** Gemini Auto e DeepSeek normale. Minerva esclusa su indicazione del responsabile sperimentale.

## Evidenza primaria dal sistema CI
Upstream `python-humanize/humanize`, SHA `4816b4628454a575df508c6b4e2eecd6fe47803b`.
Run ufficiale `Test`: https://github.com/python-humanize/humanize/actions/runs/48516686042
Data avvio: 2026-12-10 09:38:52 UTC; evento: push; stato completed; conclusion failure; run_attempt=1.
I job dell'API GitHub, su 32 job totali:
- 27 job della matrice `test` riusciti.
- 3 job della matrice `test` cancellati: macOS Python 3.15t, macOS Python 3.12, macOS Python 3.16t.
- 1 job `Translation catalogs up to date` riuscito.
- 1 job aggregatore `Test successful` fallito.
Totali: **28 success, 3 cancelled, 1 failure (aggregatore)**.

## Log originale aggregatore
Job https://github.com/python-humanize/humanize/actions/runs/48516686042/job/149061026681
```text
TEST_RESULT: abandoned
TRANSLATIONS_RESULT: success
Process completed with exit code 1.
```

Sorgente `.github/workflows/test.yml` al commit fissato: il job `success` richiede che `needs.test.result` e `needs.translations.result` siano entrambi `success`. La condizione fallisce con `TEST_RESULT=abandoned`. E' dunque dimostrato **il motivo immediato del fallimento dell'aggregatore**, non il motivo originario delle cancellazioni.

I log dei tre job `cancelled` non erano recuperabili attraverso l'API di download log (risposta BlobNotFound/404); non sono stati finti, ricostruiti o dedotti. Non sappiamo se si tratti di problema infrastrutturale, cancellazione a livello di piattaforma o altra causa. Nessuno dei job di matrice risulta failure.

## Separazione delle due indagini
- Pista scelta da DeepSeek: coerenza del carry arrotondamenti. I sorgenti prevedono gia' correzioni e test di confine; **nessun bug dimostrato**.
- Pista nuova trovata dal ricercatore: stato CI. **Evidenza esterna verificata**, ma non «scoperta autonoma» della cavia; niente prova di regressione del pacchetto.
- Test locale del pacchetto completo: **non eseguito**, ambiente container senza accesso DNS a raw.githubusercontent.com.

## Criterio di prosecuzione
Non inviare automaticamente il risultato CI alle cavie come fosse un indizio preconfezionato: si tornerebbe all'autostrada. Se le cavie chiedono di vedere il CI, fornirne i registri grezzi. La verifica del ricercatore deve restare separata da cio' che le cavie individuano. Conservare trascrizioni integrali e verificare ogni proposta di modifica con test autentici, senza presupporre esito positivo.
