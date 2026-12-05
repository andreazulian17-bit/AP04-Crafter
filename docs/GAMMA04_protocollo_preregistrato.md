# GAMMA-04 — Traiettorie continue, replicabilità fra mondi e consolidamento

**Preregistrazione prospettica:** 5 dicembre 2026, prima di ogni esecuzione GAMMA-04.
**Natura:** nuovo studio metodologico descrittivo indipendente; non è una replica/variante inferenziale di AP04H3K e non testa H3 né la resilienza allo shock.

## Domanda
Le prestazioni di quattro abilità MiniGrid, osservate più volte lungo l'addestramento di agenti tabulari, presentano miglioramenti, regressioni e stabilizzazione distinguibili dalla variabilità fra due pannelli indipendenti di mondi di valutazione?

## Popolazione, ambiente e misure fissate
- MiniGrid 3.2.0, Python 3.11, Q-learning e rappresentazione privilegiata del modello AP04H3K v1.1 congelato nel ramo di origine, senza perturbazione. Stessi quattro task e parametri di training di H3K; nuovi seed di traiettoria `40000..40023`, 24 traiettorie indipendenti, 480 episodi per agente, compiti ciclici.
- 16 checkpoint, a 30,60,...,480 episodi. Ogni checkpoint valutato su due pannelli *disgiunti* di 12 mondi per compito, seed A `2_100_000+task*10000+k` e B `3_100_000+task*10000+k`, `k=0..11`. Ogni pannello è fisso fra checkpoint per permettere confronti accoppiati nel tempo; gli episodi di valutazione non apprendono (`learn=False`, `epsilon=0`). RNG della valutazione separato dal training.
- Prestazione continua `p_{i,t,s,b}=successi/12` per agente i, checkpoint t, skill s, pannello b; **non usare** la soglia 8/12 per definire crescita.
- Tutti i 16 checkpoint, 24 agenti, quattro task, entrambi pannelli, incluse prestazioni nulle e negative, devono essere conservati. Training e valutazioni registrati con seed e impegno verificabile.

## Misure prospettiche puramente descrittive
Per ogni coppia agente-competenza (96 serie) e pannello:
1. `net_gain`: differenza p(480) − p(30).
2. `negative_steps`: numero di variazioni negative su 15 differenze fra checkpoint consecutivi; `positive_steps`, `zero_steps` analoghi.
3. `total_variation`: somma dei valori assoluti delle 15 differenze.
4. `late_mean`: media degli ultimi quattro checkpoint (390,420,450,480); `early_mean`: media dei primi quattro (30..120); `late_slope`: retta OLS degli ultimi quattro valori per 30 episodi (non criterio di maturazione).
5. `panel_gap`: media sui 16 checkpoint di |p_A−p_B|; `net_gain_disagreement`: |net_gain_A−net_gain_B|; `negative_step_agreement`: numero di transizioni in cui entrambi i pannelli calano; `trend_sign_agreement` sui cambiamenti diversi da 0 in entrambi i pannelli.
Riportare distribuzioni aggregate per skill e 96 unità agente-skill, inclusi campioni completi e zero; nessuna selezione post hoc di casi favoriti. I pannelli consentono una stima descrittiva della variabilità di misura, non un test definitivo di stabilità o generalizzazione.

## Gate tecnici e arresto
- Preflight: compilazione, smoke di tutti e quattro i compiti e test sintetici del computo delle metriche; fallimento => STOP tecnico, non si interpreta alcuna curva.
- Verifica di completezza: 24*16*4*2 = **3072 righe** aggregate, ciascuna da 12 mondi; **36864** episodi valutativi, 11520 episodi di training, valori in [0,1], chiavi univoche, pannelli disgiunti, seed riproducibili. Incompletezza => `TECHNICAL_NO_GO` senza inferenza.
- Non cambiare parametri, lunghezza, ambienti, criteri o campione in base ai risultati. Nessun lancio automatico di ulteriori esperimenti.

## Interpretazione fissata
- Se si osservano variazioni e regressioni, ma accordo debole fra pannelli, descriverle come instabilità della prestazione osservata, **non** dimenticanza stabile.
- Se miglioramenti e plateau si riproducono nei due pannelli, descriverli come evidenza operativa *di consistenza su mondi indipendenti*, non prova di competenza robusta universale o causalità.
- Se le curve sono piatte o al ceiling/floor, riportare limitazione del compito, non cambiare compiti dopo la prova.
- Nessun test H3: nessuna coppia fast/slow, nessuno shock, nessuna conclusione sulla persistenza allo shock.

## Tracciati e provenienza
Artefatti: `trajectory_evaluations.csv`, `trajectory_metrics.csv`, `summary.json`, `manifest.json`, console log, script e protocollo. Il verdetto AP04H3K rimane `VALID_TEST/INCONCLUSIVE` e i risultati GAMMA-01/03 sono solo motivazione di progetto, mai fonte per ritoccare GAMMA-04 a posteriori.
