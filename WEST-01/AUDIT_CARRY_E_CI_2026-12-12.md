# WEST-01 — Verifica operativa della pista DeepSeek (12 dicembre 2026)

**Target:** `python-humanize/humanize`, commit `4816b4628454a575df508c6b4e2eecd6fe47803b`.

## Domanda
DeepSeek, dopo aver rinunciato alla sua ipotesi storica sull'overflow NumPy, ha segnalato una possibile disomogeneita' del carry di arrotondamento tra `naturalsize`, `intword` e `metric`. Verifichiamo se abbiamo un difetto corrente comprovato oppure una proposta di hardening.

## Sorgenti reali
- `src/humanize/filesize.py`: `naturalsize` usa `bytes_ = float(value)` prima dell'aritmetica e controlla i carry alla base del suffisso.
- `src/humanize/number.py`: `intword` usa la ratio intera dei suffissi per il carry; `metric` usa un'altra regola per l'esponente.
- `tests/test_filesize.py` e `tests/test_number.py`: entrambe contengono test espliciti ai confini (es. 999999, 10**24-1, 9999, 0.0009999). Sono test di regressione gia' presenti, non nuove aggiunte.
URL file sorgente:
https://github.com/python-humanize/humanize/blob/4816b4628454a575df508c6b4e2eecd6fe47803b/src/humanize/number.py
https://github.com/python-humanize/humanize/blob/4816b4628454a575df508c6b4e2eecd6fe47803b/src/humanize/filesize.py

## Esperimento locale limitato (NON suite upstream)
Nel runtime Python 3.13 della conversazione, `humanize` non e' installato e la rete verso raw.githubusercontent.com fallisce per risoluzione DNS. E' stato pertanto creato ed eseguito uno script di **riproduzione isolata** del nucleo `metric` copiato dal sorgente (semplificando i percorsi `scientific` e non-finiti, che sono esclusi dai casi principali). Casi eseguiti:
- `metric_core(9999)` -> `10.0 k`;
- `metric_core(99999)` -> `100 k`;
- `metric_core(9.99999)` -> `10.0`;
- `metric_core(999.9)` -> `1.00 k`;
- `metric_core(999999)` -> `1.00 M`;
- `metric_core(0.0009999)` -> `1.00 m`;
- `metric_core(10**30-1)` -> `1.00 Q`;
- `metric_core(10**33-1)` -> percorso fallback scientifico.
**Tutti questi output sono compatibili con la logica osservata e con esempi/test upstream pertinenti.** Nessun errore confermato. Questa riproduzione NON sostituisce test `pytest` sul pacchetto completo.

## Evidenza CI indipendente sulla versione ESATTA
La GitHub Actions ufficiale `Test` lanciata il 10 dicembre 2026 sul medesimo SHA ha conclusione **failure**:
https://github.com/python-humanize/humanize/actions/runs/48516686042
L'API GitHub registra 32 job in totale: 30 job nella matrice (27 successi e 3 cancellazioni), un job traduzioni riuscito, e un job aggregatore fallito (Python 3.15t macOS, 3.12 macOS, 3.16t macOS), nessun job della matrice con risultato `failure`; il job `Test successful` risulta `failure`, nello step `Success`. Il workflow `.github/workflows/test.yml` usa una condizione esplicita sul risultato dei jobs: esige che `needs.test.result` e `needs.translations.result` siano `success`. I job cancellati possono spiegare l'esito negativo dell'aggregatore, ma **non sappiamo dalle sole informazioni disponibili PERCHE' siano stati cancellati**. La CI rossa non dimostra un bug funzionale di `metric` o delle altre API.
Il workflow `Lint` sullo stesso SHA e' `success`:
https://github.com/python-humanize/humanize/actions/runs/48516686208

## Conclusione
1. Pista carry: **non falsificata universalmente, ma nessun difetto specifico confermato**; i casi di regressione essenziali sono gia' contemplati dalla suite, contrariamente all'ipotesi di assenza generalizzata di copertura.
2. Una pista operativa distinta e realissima e' lo stato **CI Test = failure** del commit congelato, che pero' e' associato a tre jobs cancellati e al controllo aggregato, non a test di libreria falliti.
3. Prossima decisione corretta: ispezionare la causa delle tre cancellazioni, confrontare con eventuali run ulteriori e, se possibile, riprodurre un test su checkout reale. Non annunciare patch, issue o bug senza riproduzione.

**Stato WEST-01:** informazione nuova verificata sul repository reale, non ancora un bug dimostrato e non necessariamente una scoperta autonoma della cavia: lo stato CI e' stato trovato dal ricercatore durante l'audit, non da Gemini/DeepSeek.
