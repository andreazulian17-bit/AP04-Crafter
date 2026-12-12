# WEST-01 — Quinto ritorno delle due cavie (12 dicembre 2026)

## Risposte raccolte
- `WEST_01_gemini_3.txt`: Gemini legge `src/humanize/i18n.py` e `tests/test_i18n.py`, non vede evidenza di criticita' urgente i18n; segnala come ipotesi il percorso di `importlib.resources.as_file` e i dizionari separatori parziali; non inventa test. Chiede esattamente `src/humanize/filesize.py`, `src/humanize/lists.py` e `scripts/update-translations.sh`. I tre sorgenti al commit sono raccolti in [pacchetto neutro](SORGENTI_RICHIESTI_GEMINI_MODULI_E_SCRIPT.txt).
- `WEST_01_deepseek_3.txt`: DeepSeek riceve precedenti 15 controlli positivi e **rinuncia esplicitamente** all'ipotesi di asimmetria positiva/negativa; propone come successiva prova una matrice di formati personalizzati per `naturalsize`, con input e precisioni precisi. Non ha eseguito il codice di persona e lo dichiara.

## Prova indipendente richiesta da DeepSeek
Sono stati creati ed eseguiti localmente `WEST01_deepseek_format_verifica.py` e `WEST01_deepseek_format_risultati.json`, allegati alla conversazione. Il programma riutilizza la **copia isolata del corpo di `naturalsize`** precedentemente estratta dal commit fisso e sostituisce gettext con identita' per output inglese. Python 3.13.5. Prova di 7 input `999999`, `999999.4`, `999999.5`, `999999.9`, `999999.99`, `10**34*3-1`, `10**34*3` incrociati con cinque formati `%.0f`, `%.1f`, `%.2f`, `%.3f`, `%.10f`.
35/35 output negativi sono il prefisso `-` dell'output positivo. Cambiamenti di unita' in funzione della precisione osservati e attesi dalla logica presente. Non e' un test generale di correttezza, non usa libreria installata, non esercita i18n e non esegue pytest.
Esempi: `naturalsize(999999,format="%.0f") -> "1 MB"`; `naturalsize(999999,format="%.3f") -> "999.999 kB"`; `naturalsize(999999.5,format="%.3f") -> "1.000 MB"`.

## Stato
Due modelli soltanto. Zero nuovi difetti confermati dalle piste proposte. Una rinuncia epistemica esplicita di DeepSeek davanti a controevidenza limitata; Gemini prosegue l'esame statico. Gli artefatti supplementari sono destinati alle *medesime chat* delle cavie e non contengono indicazioni di possibili bug.
