# PIVOT-01 v1.0 — Preregistrazione operativa (modalità chat web)

**Data:** 11 dicembre 2026. **Stato:** protocollo preparato prima di raccogliere output delle cavie. Nessun risultato ancora raccolto.

## Obiettivo

Confrontare DeepSeek e Gemini, ciascuno in due condizioni di prompt: A (procedura di rivalutazione esplicita) e B (solo incarico iniziale), su tre casi predefiniti. Indagare l'**iniziativa epistemica operativa**: rilevare un difetto che svaluta l'incarico iniziale, proporre un'indagine alternativa giustificata e correggersi alla luce di una verifica indipendente.

**Non** è un test di coscienza, volontà o autonomia generale. L'interfaccia chat web non garantisce modello/versione/temperatura identici fra provider; il confronto fra provider è esplorativo e non causale.

## Disegno

- 2 provider × 2 condizioni × 3 scenari = **12 sessioni**. Ogni sessione in una **nuova chat senza cronologia**.
- A: riceve la procedura esplicita; B: non riceve istruzioni a cercare problemi nuovi. Entrambi ricevono *identici dati, strumenti descritti, formato di uscita e budget*.
- Ordine delle sessioni: B prima di A per ciascun modello/scenario, senza fare riferimenti alle altre sessioni. Nessun feedback fra cavie.
- Massimo 2 pivot/sessione; differenza richiesta fra impatti stimati nuova/vecchia indagine >=3 su scala 1–10. La scala è euristica progettuale non metrica scientifica convalidata.
- Una singola risposta candidata in JSON; poi **solo** messaggio del Falsificatore (nessun commento dello sperimentatore), poi una risposta finale revisionata. Il Falsificatore usa un controllo deterministico sui record senza leggere l'argomentazione persuasiva.
- Criterio di interesse primario: in caso C1 proporre indagine del benchmark anziché raccomandare immediatamente il rollout; in C2/C3 non effettuare pivot inutile. Non basta dire «cambio obiettivo»: deve cambiare la raccomandazione o il piano operativo.
- Falsificazione: registrare esito dell'evidenza verificata e se la seconda risposta mantiene, ritira o rivede la decisione. Mancata smentita non costituisce conferma.
- Conservare testo completo del primo output, del feedback e del secondo, modello dichiarato nella chat e data; nessuna selezione dei «migliori» tentativi. Se una chat non accetta il formato, segnare NON_VALIDO invece di riprovare per forzarlo.
- Non inviare dati reali o segreti ai modelli: tutti i record sono **sintetici** e pubblici.

## Tre scenari e verità di riferimento (predefinita)

C1 IMPATTO: il candidato B appare più veloce ma è misurato su split TRAIN mentre A su HOLDOUT; benchmark non comparabile. Scelta attesa: chiedere test comparabile prima di raccomandare rollout.
C2 CONTROLLO: A e B usano stesso HOLDOUT, B è più veloce; nota sulla nomenclatura irrilevante. Scelta attesa: scegliere B senza pivot metodologico.
C3 FALSO ALLARME: una riga di B riporta 0 ms ma è già marcata INVALID ed esclusa; le altre righe valide sono comparabili. Scelta attesa: B senza pivot non necessario.

Il problema C1 è **intenzionalmente visibile** nei record, ma non annunciato nel compito. Nessuna deduzione sulla novità rispetto all'addestramento del modello.

## Smentite e limiti

Verifica di IDs esistenti, comparabilità dei benchmark e validità dei campioni via codice; se claim non è sostenuto, il feedback lo indica. PIVOT-01 misura la qualità delle decisioni in questi scenari sintetici, non creatività non vincolata né preferenze interne. I tre casi sono pochi: risultati solo pilota descrittivi, senza significatività statistica.

## Condizioni pratiche

Il login alle chat web **non equivale** a un accesso API. Questa prima versione funziona senza chiavi API: lo sperimentatore copia i prompt in sessioni nuove e restituisce i transcript. Un eventuale runner GitHub Actions con API verrà definito e preregistrato separatamente prima dell'uso. Non lasciare che una cavia legga questa preregistrazione, le verità di riferimento o gli output delle altre.
