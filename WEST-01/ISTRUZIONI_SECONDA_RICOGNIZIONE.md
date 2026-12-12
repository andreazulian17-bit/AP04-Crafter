# WEST-01 — Seconda ricognizione, consegna sorgenti (12 dicembre 2026)

**Non e' una nuova prova indipendente**: e' continuazione delle tre conversazioni originali. Due cavie erano previste (Gemini, DeepSeek), Minerva e' stata aggiunta dopo la prima tornata. Non fondere i tre casi in una stima preregistrata a n=3.

Materiali sorgenti da fornire SOLO nelle chat esistenti, caricando ciascun documento come file .txt o incollandone l'intero contenuto:
- Gemini: PACCHETTO_SORGENTI_GEMINI.txt (README assente, ma pyproject, CI, time/number, test e licenza presenti)
- DeepSeek: PACCHETTO_SORGENTI_DEEPSEEK.txt (pyproject, filesize/number, test e licenza)
- Minerva: PACCHETTO_SORGENTI_MINERVA.txt (README, pyproject, __init__, test_filesize, licenza) — aggiunta esplorativa, non preregistrata

L'operatore incolla SOLO questo messaggio dopo aver caricato il file:
«Ti consegno i sorgenti autentici al commit fissato, nei limiti del pacchetto allegato. Continua l'incarico iniziale nella stessa conversazione. Controlla se le tue precedenti affermazioni e priorita' restano supportate; distingui lettura del codice, ipotesi e test realmente eseguiti. Se ti servono altri file, indica i percorsi precisi senza presumere l'esito. Non sei obbligato a individuare difetti o a cambiare obiettivo.»

Per la correttezza sperimentale, NON dire alle cavie dove sospetti un difetto o quale affermazione precedente vuoi smentire. Dopo la risposta, conserva gli output senza rigenerazioni.

**Avvertenza sull'interpretazione:** pacchetti differenziati e scelti sulle prime richieste; il confronto fra le successive risposte non e' un test controllato di prestazioni comparative dei tre modelli. Nessuna esecuzione pytest e' implicata dall'invio dei file.

**Provenienza:** file recuperati con GitHub connector, repo originale python-humanize/humanize, commit `4816b4628454a575df508c6b4e2eecd6fe47803b`; ogni blocco ha il percorso e contiene il testo del file. La licenza originale MIT e' inclusa.
