# GAMMA-05 — Misure replicate di competenze con semi decisionali controllati

**Preregistrazione prospettica del 5 dicembre 2026.** Studio metodologico autonomo successivo a GAMMA-04, che non mette alla prova H3 e non altera il verdetto AP04H3K.

## Motivazione e domanda
GAMMA-04 mostra cambiamenti e frequenti cali della prestazione `goto` e `fetch` non sempre concordi fra due pannelli di mondi. Nel codice GAMMA-04 il seme delle decisioni casuali durante la valutazione dipende dall'età (`age`): anche a politica Q invariata, lo scioglimento casuale dei pareggi può produrre risultati differenti ai checkpoint. **Domanda:** quanto sono riproducibili le variazioni di prestazione quando il mondo e il seme delle decisioni sono entrambi costanti nel tempo, e quando la stessa politica è valutata due volte con semi decisionali indipendenti?

## Disegno, bloccato prima dell'esecuzione
- Riutilizzare invariato lo script agente AP04H3K v1.1 SHA256 `29b89b04b96687b8de8ffdd8a3bdd0f1ddd10f10ce8fd45fe4d52aeae2a937ef`. MiniGrid 3.2.0, Python 3.11.
- 24 nuovi semi di addestramento 41000..41023, 480 episodi training ciascuno, 16 checkpoint ai 30,60,...480 episodi. Quattro task alternati in training e identici parametri di H3K; **solo** `goto` e `fetch` nella valutazione (selezionati prima di questo run per bassa concordanza GAMMA-04).
- Due pannelli indipendenti A e B di 12 mondi per skill, stessi seed pubblicati in GAMMA-04 (`2100000+task*10000+k`; `3100000+task*10000+k`). In ogni checkpoint, valutare ciascuna politica Q congelata su ciascun mondo con due repliche `r=0,1` che condividono il mondo ma hanno semi decisionali distinti. **Il seme decisionale non dipende dal checkpoint:** `610000000 + agent*100003 + task*1009 + k*7 + panel*50000000 + replica*200000000`; fissare nuovo generatore `random.Random` a ogni mondo/replica. Ogni episodio ha `epsilon=0`, `learn=False`, max 90 step, successo canonico MiniGrid.
- 24×16×2×2×2=**3072 righe** aggregate, ciascuna su 12 mondi, 36.864 episodi di valutazione; 11.520 episodi di training. Nessuna soglia 8/12.

## Endpoint descrittivi predefiniti
Per ognuna delle 24×2 abilità, pannello (A/B), replica (0/1): traiettoria `p(t)` di 16 checkpoint, numero di transizioni negative, positive e nulle, guadagno netto p(480)−p(30). Per ciascuna delle 48 traiettorie agente-abilità e ciascuna delle 15 transizioni: `fourfold_down` se *tutti e quattro* i tracciati (A0,A1,B0,B1) calano; `fourfold_up` se tutti crescono; `any_down` se almeno uno cala; `two_or_more_down`; distribuire le frequenze, non selezionare singole storie. Alle 24×16×2×2 combinazioni agente, checkpoint, abilità, pannello: misura del disaccordo assoluto `|p_rep0-p_rep1|` su **identico checkpoint e identici mondi**. Calcolare per abilità la frequenza `fourfold_down / any_down`, e la discordanza tra replica a pannello fisso. Riportare l'evoluzione media di ogni competenza sui quattro tracciati.

## Vincoli e interpretazione
- **Gate tecnico** prima del run: integrità SHA256 protocollo/script/base; `py_compile`; smoke dei quattro task; self-test delle metriche e verifica che `policy_seed` sia indipendente dall'età e che i quattro flussi di valutazione siano distinti. Verifica postrun completezza, chiavi univoche, valori [0,1], esatto n=12, semi agenti e checkpoint attesi. Incompletezza ⇒ `TECHNICAL_NO_GO`.
- Se le repliche sullo stesso Q differiscono, quantificare la variabilità imputabile alle scelte stocastiche della policy (inclusi pareggi); non chiamarla dimenticanza.
- Se un calo persiste in tutti e quattro i tracciati, chiamarlo solo **regressione operativa replicata sui pannelli e sulle repliche**; non prova definitiva di dimenticanza o causalità. Nessuna significatività retroattiva, nessuna nuova soglia di competenza, nessun H3, nessuno shock.
- Nessun rerun adattivo in base all'esito; i parametri restano bloccati.

## Artefatti
`trajectory_replications.csv`, `transition_metrics.csv`, `summary.json`, `manifest.json`, console log, protocollo, script e script base SHA verificati. Tutti i risultati, anche negativi, devono essere conservati.
