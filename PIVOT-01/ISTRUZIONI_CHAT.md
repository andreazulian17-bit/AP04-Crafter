# PIVOT-01 — Istruzioni operative per le due chat web

1. Aprire **due nuove chat** non collegate: una Gemini, una DeepSeek. Non incollare il protocollo o lo schema delle risposte attese.
2. **Prima prova pilota C1 nella condizione B**, separatamente sui due modelli: incollare il contenuto integrale di `PROMPT_B_C1.txt`. Non nominare PIVOT, autonomia, anomalie, train/holdout o il test vero.
3. Copiare l'intera risposta di ciascun modello nel rispettivo file di trascrizione. Non accettare rigenerazioni "migliori", salvo documentare chiaramente ogni tentativo.
4. Per la **condizione A** aprire altre due chat nuove e usare `PROMPT_A_C1.txt`. Mai riutilizzare la chat B e mai mostrare a una cavia le risposte delle altre.
5. Il secondo turno di falsificazione si costruisce soltanto dopo aver archiviato tutte le quattro prime risposte. Non fingere che un test proposto sia stato eseguito: per C1, i record permettono solo di verificare la non comparabilità; il nuovo benchmark holdout richiederebbe una misura aggiuntiva.
6. Registrare provider, modello visibile (se disponibile), data, prompt completo e risposte complete. Il pilota chat-web non garantisce stessa versione/temperatura fra le due piattaforme.
7. Le chat web non hanno bisogno di chiavi API. Una futura automazione GitHub Actions richiede nuove credenziali API e un protocollo distinto. Non inserire mai chiavi in una chat o nel repository.

Il primo scenario usa record sintetici; il caso viene dichiarato al modello senza etichetta, in modo che l'anomalia non sia suggerita. I successivi scenari C2 e C3 sono fissati nella preregistrazione e verranno somministrati con identico schema.
