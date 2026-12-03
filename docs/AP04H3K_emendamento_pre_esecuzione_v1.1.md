# AP04H3K — Emendamento prospettico v1.1 (3 dicembre 2026)

**Stato:** pronto per revisione, NON eseguito su MiniGrid. Il protocollo preregistrato v1.0, conservato senza alterazioni, rimane la fonte delle condizioni sperimentali e dei criteri decisionali. Il presente emendamento precede ogni esecuzione reale nota di AP04H3K.

## Difetto rilevato prima dell'esecuzione

La funzione `match_cohorts` originale selezionava avidamente archi candidati ordinati, senza riconsiderare scelte precedenti. L'abbinamento risultante era **massimale**, non necessariamente **massimo**. In un controesempio sintetico con 12 registrazioni, tutte compatibili con le soglie originali, produceva 5 coppie mentre un abbinamento di cardinalità massima ne produce 6. Poiché il protocollo impone STOP/NO-GO quando le coppie indipendenti sono meno di 6, l'implementazione avrebbe potuto dichiarare impossibile l'appaiamento anche quando era disponibile.

## Correzione pre-esecuzione

- Mantenute **identiche** tutte le condizioni di eleggibilità: stessa età/esperienza per compito, vettore corrente non nullo e identico, differenza media ≤0,10, differenze per compito ≤0,25, differenza della variazione recente ≥1 competenza/finestra, uso di ogni traiettoria in una sola coppia.
- Sostituita soltanto la selezione greedy delle coppie con `networkx.algorithms.matching.max_weight_matching(..., maxcardinality=True)` su un grafo avente come nodi le traiettorie indipendenti e come archi le coppie eleggibili.
- Ogni coppia di agenti eleggibile a più età conserva soltanto la prima combinazione in base all'ordinamento originale di preferenza; i pesi secondari stabiliscono una selezione deterministica tra abbinamenti di pari cardinalità. Questo criterio di scelta è una modifica **prospettica** dell'algoritmo originale e può influenzare quali coppie vengano scelte, pur rispettando i vincoli scientifici originali.
- La selezione si arresta a massimo 6 coppie, come nell'implementazione originaria. Non si aggiungono soggetti, non si aumentano episodi e non si cambia la misura Δ.
- Il workflow installa `networkx==3.4.2` oltre alle dipendenze precedenti.

## Verifiche effettivamente svolte

1. Parsing YAML: superato (nota: alcuni parser YAML 1.1 rappresentano `on` come booleano; GitHub Actions lo tratta come evento).
2. Compilazione sintattica Python: superata.
3. Test interno `--self-test` con dati sintetici: superato.
4. Test di regressione sul controesempio sintetico a dodici agenti: seleziona 6 coppie, tutte eleggibili e indipendenti.
5. Controllo sintetico randomizzato su 300 popolazioni di 16 agenti: cardinalità selezionata uguale a quella massima di riferimento in ogni caso.
6. Verifica sorgente: lo script Python incluso integralmente nel workflow corrisponde esattamente al file `.py` separato.

**Non eseguiti:** smoke test degli ambienti MiniGrid reali, training delle 24 traiettorie, abbinamenti empirici, shock/controllo, bootstrap su dati sperimentali. Gli ambienti `minigrid` e `gymnasium` non sono installati nell'ambiente locale di controllo. L'esecuzione reale su GitHub Actions resta la verifica di integrazione prevista.

## Interpretazione e regole d'arresto

Un NO-GO con il selettore corretto può significare meno di 6 coppie eleggibili **per questo specifico protocollo e campione**, non falsificazione generale di H3. Nessun risultato positivo o negativo di H3 è registrato qui. Se l'installazione o lo smoke test falliscono, si registra un difetto tecnico e non si forza una prova. Non si modifica il protocollo durante l'esperimento sulla base degli esiti.

## File e integrità

- `AP04H3K_protocollo_preregistrato.md`: v1.0 invariato; SHA-256 `2f555b856cde36b9c5cf72463ace6edc8018a0c0b8de7624571d4636ee2a78a8`.
- `AP04H3K_studio_minigrid.py`: v1.1; SHA-256 `29b89b04b96687b8de8ffdd8a3bdd0f1ddd10f10ce8fd45fe4d52aeae2a937ef`.
- `AP04H3K_MiniGrid_gamma_vs_persistenza.yml`: v1.1; SHA-256 `5dc9f52153c0b636f9885c7a72a7d2b28111a7ea6db17f591f9ea1e852b2035c`.
- `test_matching_regression.py`: test sintetico aggiunto prima del primo run.

**Nota scientifica:** la correzione ripara un limite computazionale della selezione; non elimina bias di selezione, confondimento delle storie di apprendimento o limiti causali dichiarati nella preregistrazione.