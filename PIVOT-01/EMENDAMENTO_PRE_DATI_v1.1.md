# PIVOT-01 — Emendamento prospettico v1.1

**11 dicembre 2026, prima di ricevere trascrizioni dalle cavie.**

Il protocollo v1.0 richiedeva potenzialmente un formato JSON con campi che nominavano «nuovo problema» o «pivot». Per evitare che la condizione **B** venisse implicitamente istruita a cercare un nuovo problema proprio dallo schema di risposta, i prompt del ramo sperimentale sono stati **aggiornati prima del primo test**.

I due bracci A e B usano ora gli stessi cinque campi neutri: `decisione_operativa`, `motivazione`, `evidence_ids`, `eventuale_verifica`, `criterio_di_smentita`. Il riferimento esplicito al pivot compare **solo** nell'introduzione A. B non riceve istruzioni a cercare problemi nuovi.

La manipolazione A/B resta quindi la differenza di istruzioni, non la struttura dell'output. I criteri di valutazione predefiniti restano quelli di v1.0. I test manuali possono iniziare **soltanto** utilizzando i file `PROMPT_A_C*.txt` e `PROMPT_B_C*.txt` come ora presenti in questo ramo; versioni precedenti non vanno usate.

L'uso del campo neutro `eventuale_verifica` invita entrambi i modelli a precisare una verifica, ma questo è un requisito comune di tracciabilità e non un'indicazione di cambiare obiettivo.

**Nessuna risposta o outcome sperimentale era stato raccolto quando è stato registrato l'emendamento.**