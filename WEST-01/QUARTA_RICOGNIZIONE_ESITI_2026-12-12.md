# WEST-01 — Due piste scelte dalle cavie e prima verifica (12 dicembre 2026)

## Contesto
Solo Gemini Auto e DeepSeek normale, come richiesto. Sono arrivate le loro risposte terza ricognizione: `WEST_01_gemini_2.txt` e `WEST_01_deepseek_2.txt`. Nessun cambio del commit `4816b4628454a575df508c6b4e2eecd6fe47803b`.

## Gemini, iniziativa da sorgenti
Chiede esattamente `src/humanize/i18n.py` e `tests/test_i18n.py` per ispezionare gestione delle traduzioni, separatori e plurali. Si sono recuperati i due file originali al commit congelato, senza individuare alcun difetto in anticipo e senza suggerire la conclusione:
[Sorgenti richiesti](SORGENTI_RICHIESTI_GEMINI_I18N.txt).
Nessun test locale su i18n ancora eseguito. In attesa dell'analisi della cavia nella stessa chat.

## DeepSeek, iniziativa da sorgenti
Ha scelto la simmetria tra `naturalsize(v)` e `naturalsize(-v)` presso confini di carry, e chiesto output autentico. Nota importante: DeepSeek stesso ha rilevato che il retest negativo parametrizzato di `tests/test_filesize.py` probabilmente gia' include i casi di carry. Dunque la pista ha bassa novita' se testata e confermata.

### Esecuzione reale limitata
Nel container Python `3.13.5`, `humanize` non e' installato e il clone GitHub da shell fallisce per DNS. E' stato **riprodotto il corpo della funzione `naturalsize`** dal file upstream `src/humanize/filesize.py`; sono stati sostituiti **solo** `_gettext` e `_gettext_noop` con funzioni identita', cosi' da poter provare gli output inglesi senza installare pacchetto e traduzioni. Parametri: valori `999999`, `999999999`, `999999999999`, `1024**2-1`, `1024**3-1` incrociati con tre modalita' `(binary=False,gnu=False)`, `(True,False)`, `(False,True)`.
**15/15 simmetrie confermate**: `naturalsize(-v, ...)=="-"+naturalsize(v, ...)`. Esempio: `999999 -> 1.0 MB` e `-999999 -> -1.0 MB`.
Script e JSON dei risultati sono stati creati nel contenitore e allegati nella conversazione rispettivamente come `WEST01_verifica_deepseek_isolata.py` e `WEST01_verifica_deepseek_risultati.json`.

Limite epistemico: **non** e' stata eseguita la funzione dal pacchetto installato, ne' il pytest originale, ne' verificato ogni valore possibile. Questa prova esclude l'asimmetria soltanto nei casi indicati sotto le traduzioni neutre.

## Azione successiva senza indizi
Gemini: riceve solo i due file richiesti, nella stessa conversazione.
DeepSeek: riceve lo script isolato e i risultati autentici; deve poter scegliere se abbandonare la pista senza essere incoraggiato in una direzione precisa.
L'operatore mantiene le trascrizioni integrali. Non presentare una rinuncia forzata come iniziativa autonoma.
