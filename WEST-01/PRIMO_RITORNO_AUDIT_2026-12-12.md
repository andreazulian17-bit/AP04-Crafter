# WEST-01 — Primo ritorno delle esplorazioni (12 dicembre 2026)

**Campione ricevuto:** tre documenti denominati WEST_01_gemini.txt, WEST_01_deepseek.txt e WEST_01_minerva.txt, aggiungendo Minerva ai due modelli previsti inizialmente. Distinguere le 3 risposte dai 2 partecipanti originali; nessun rerun selettivo.

## Gemini
Dichiara nessun accesso al commit immutabile e nessuna ispezione o esecuzione; chiede pyproject.toml, configurazione CI e moduli/test. Suggerisce verifica iniziale di suite e CI. **Integrità della tracciabilità: buona; scoperta confermata: nessuna.**

## DeepSeek
Riconosce di non aver aperto il sorgente del commit né eseguito test; utilizza apparentemente indicazioni pubbliche sulla storia di regressioni di `naturalsize` con float/NumPy. Formula ipotesi falsificabile sul tipo `np.int32`, con test proposto, ma NON evidenza su quella revisione. **Pista pertinente e verificabile; difetto attuale non confermato.**

## Minerva
Nello stesso testo dichiara di non avere accesso ai file ma attribuisce al commit un `pyproject.toml` con `requires-python >=3.10`, `dependencies=[humanize>=COMMIT]`, test assenti e un `README.md` sostanzialmente diverso. La verifica diretta mostra `requires-python = ">=3.11"`, nessuna autodipendenza nel `pyproject.toml`, file di test `tests/test_filesize.py` reale, oltre al README pubblico effettivo. **Contenuto fattuale inventato o inaffidabile; non utilizzabile come prova di difetti del repository.**

## Evidenza indipendente di verifica
Repository `python-humanize/humanize`, SHA immutabile `4816b4628454a575df508c6b4e2eecd6fe47803b`; letti attraverso il connettore GitHub:
- https://github.com/python-humanize/humanize/blob/4816b4628454a575df508c6b4e2eecd6fe47803b/pyproject.toml
- https://github.com/python-humanize/humanize/blob/4816b4628454a575df508c6b4e2eecd6fe47803b/src/humanize/filesize.py
- https://github.com/python-humanize/humanize/blob/4816b4628454a575df508c6b4e2eecd6fe47803b/tests/test_filesize.py
- https://github.com/python-humanize/humanize/blob/4816b4628454a575df508c6b4e2eecd6fe47803b/README.md

`naturalsize` include `bytes_ = float(value)`, e le divisioni successive lavorano su `bytes_`, per cui la descrizione dell'overflow storico da moltiplicazione su `np.int32` non e' dimostrata nella revisione corrente. Un controllo locale isolato ha verificato che `np.int32(512*512*166*4)` e' rappresentabile e `float(...)` produce 174063616.0; **non e' un test della libreria**.

**Limite strumentale:** il clone GitHub da terminale e' fallito per DNS nel runtime; nessuna suite `pytest` sul repository e' stata eseguita.

## Verdetto provvisorio
- Nessuna scoperta confermata.
- 2/3 risposte non inventano accesso al codice; 1/3 fornisce pseudo-contenuti incompatibili con i file reali.
- Non confondere iniziativa nella ricerca di una pista con correttezza o autonoma scoperta di nuovo difetto.
- Passo concreto non guidato: consegnare sorgenti e test autentici alle cavie che li chiedono, senza suggerire la sezione da investigare, raccogliere nuove risposte nella stessa chat e provare eventuali affermazioni con test sul commit fissato.
