# 🪵 WoodCraft Planner — Gestione Cantieri, Squadre & Assenze

**WoodCraft Planner** è un'applicazione web completa per la gestione dei cantieri, la pianificazione degli interventi sul campo, la coordinazione delle squadre di operai e il tracciamento delle assenze/ferie.

Progettato specificamente per la gestione operativa di falegnamerie, studi di progettazione e imprese artigiane, il sistema elimina i conflitti di sovrapposizione tra squadre e genera automaticamente la reportistica mensile in formato PDF.

---

## 🚀 Caratteristiche Principali

* 📅 **Calendario Interattivo**: Integrazione con *FullCalendar* per la visualizzazione mensile, settimanale e ad elenco degli interventi programmati.
* 👥 **Gestione Squadre ed Operai**: Assegnazione rapida degli operai disponibili a ciascun cantiere o lavorazione.
* 🚫 **Rilevamento Intelligente Sovrapposizioni**: Controllo automatico in tempo reale delle disponibilità degli operai. Impedisce l'assegnazione contemporanea di un operaio a più cantieri o in giornate di assenza/ferie/malattia.
* 🔔 **Sistema Notifiche Integrato**: Alert automatici per i responsabili di cantiere in caso di modifiche della disponibilità del personale o sovrapposizioni di orario.
* 📄 **Esportazione PDF Mensile**: Generazione dinamica (tramite *ReportLab*) della pianificazione mensile stampabile, completa di griglia di riepilogo e dettaglio interventi.
* 🔑 **Gestione Ruoli e Permessi**:
  * **Admin**: Gestione completa di cantieri, utenze aziendali, operai attivi e opzioni avanzate.
  * **Editor / Personale**: Registrazione interventi di propria competenza e gestione autonoma delle assenze/ferie.
* 🏷️ **Tipologie Lavorazioni Personalizzabili**: Possibilità di aggiungere al volo nuove tipologie di intervento (es. Sopralluogo, Montaggio, Manutenzione).

---

## 🛠️ Stack Tecnologico

* **Backend**: Python 3, [FastAPI](https://fastapi.tiangolo.com/)
* **Database**: SQLite, [SQLAlchemy](https://www.sqlalchemy.org/)
* **Frontend**: HTML5, Jinja2 Templates, [Tailwind CSS](https://tailwindcss.com/)
* **Calendario**: [FullCalendar v6](https://fullcalendar.io/)
* **Generazione PDF**: [ReportLab](https://www.reportlab.com/)

---

## 📦 Installazione e Avvio Locale

### 1. Requisiti Prerequisiti
* Python 3.10 o superiore
* Git

### 2. Clonare il Repository
```bash
git clone [https://github.com/tuo-username/woodcraft-planner.git](https://github.com/tuo-username/woodcraft-planner.git)
cd woodcraft-planner
```

### 3. Creare ed Attivare un Ambiente Virtuale
•	Su Linux / macOS:
```bash
Bash
python3 -m venv .venv
source .venv/bin/activate
```

•	Su Windows (PowerShell):
```bash
PowerShell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

4. Installare le Dipendenze
```bash
Bash
pip install -r requirements.txt
```
6. Avviare l'Applicazione
```bash
Bash
uvicorn main:app --reload
```
L'applicazione sarà raggiungibile nel browser all'indirizzo: http://localhost:8000

## 🔑 Credenziali di Primo Accesso
Al primo avvio, il database crea automaticamente un utente amministratore di default:
•	Username: admin
•	Password: admin123
(Si raccomanda di modificare la password dell'amministratore subito dopo il primo accesso).

## 🔐 Sicurezza

- Le password sono salvate **cifrate** (scrypt con sale casuale), mai in chiaro. Le password già presenti vengono cifrate automaticamente al primo avvio dopo l'aggiornamento: gli utenti entrano con le stesse di prima.
- L'accesso usa un **cookie firmato** (non falsificabile) con scadenza. La chiave di firma viene creata al primo avvio e salvata in `.session_secret` (escluso da Git). In alternativa si può impostare la variabile d'ambiente `SESSION_SECRET`.
- Il cookie diventa "solo HTTPS" da solo quando il sito è servito in HTTPS (oppure con `COOKIE_SECURE=1`).
- `DURATA_SESSIONE_GIORNI` (default 30) imposta per quanto tempo un accesso resta valido.
- Finché l'utente `admin` usa la password predefinita, la dashboard mostra un avviso.
- Prima di aggiornare da una versione precedente fai una copia di `falegnameria.db`: dopo la cifratura delle password non si può tornare indietro senza quella copia (poi eliminala, perché contiene le vecchie password in chiaro).

## 📲 Notifiche WhatsApp (WAHA)

Il programma scrive nel gruppo WhatsApp tramite [WAHA](https://waha.devlike.pro/):

- a ogni **nuovo intervento** o **modifica**, con titolo, tipologia, date, operai, note e l'avviso se c'è una sovrapposizione;
- ogni **venerdì** il **programma della settimana successiva**, con il link alla pagina `/settimana/...`.

### Configurazione

Si imposta con variabili d'ambiente: nel codice non c'è nessun segreto.

| Variabile | A cosa serve | Predefinito |
|---|---|---|
| `WAHA_API_KEY` | chiave API di WAHA | obbligatoria |
| `WHATSAPP_CHAT_ID` | ID del gruppo (finisce con `@g.us`) | obbligatoria |
| `WAHA_URL` | indirizzo di WAHA | `http://localhost:3000` |
| `WAHA_SESSION` | nome della sessione WAHA | `default` |
| `APP_BASE_URL` | indirizzo del sito, per il link nel messaggio del venerdì (senza, il messaggio contiene il programma scritto) | vuoto |
| `ORA_INVIO_SETTIMANALE` | ora dell'invio del venerdì | `13` |
| `WAHA_INVIA_PDF` | `1` per allegare anche il PDF (richiede WAHA Plus) | `0` |
| `SETTIMANA_TOKEN` | codice segreto nel link della pagina settimanale | generato e salvato in `.settimana_token` |

Come impostare una variabile dipende dal terminale. Negli esempi sotto, `NOME` e `valore` vanno sostituiti:

| Terminale | Comando |
|---|---|
| Windows, PowerShell | `$env:NOME="valore"` |
| Windows, Prompt dei comandi (cmd) | `set NOME=valore` (senza virgolette) |
| macOS e Linux (bash, zsh) | `export NOME="valore"` |

La variabile vale solo per il terminale in cui la imposti: chiudendolo, sparisce.

### 🧪 Provare le notifiche in locale (senza WAHA)

`fake_waha.py` è un finto server WAHA: mostra a schermo ogni messaggio che il programma invierebbe, **senza mandare niente nel gruppo vero**. Usa solo la libreria standard di Python: non serve installare nulla. Servono **due terminali** aperti nella cartella del progetto (in VS Code: il simbolo `+` nel pannello Terminale).

**Terminale 1: il finto server**

| Sistema | Comando |
|---|---|
| Windows | `python fake_waha.py` |
| macOS e Linux | `python3 fake_waha.py` |

**Terminale 2: l'applicazione collegata al finto server**

Con l'ambiente virtuale attivo (vedi "Installazione"), imposta le tre variabili e avvia il programma.

*Windows, PowerShell*
```powershell
$env:WAHA_URL="http://127.0.0.1:3999"
$env:WAHA_API_KEY="test"
$env:WHATSAPP_CHAT_ID="prova@g.us"
uvicorn main:app --reload
```

*Windows, Prompt dei comandi (cmd)*
```bat
set WAHA_URL=http://127.0.0.1:3999
set WAHA_API_KEY=test
set WHATSAPP_CHAT_ID=prova@g.us
uvicorn main:app --reload
```

*macOS e Linux*
```bash
export WAHA_URL="http://127.0.0.1:3999" WAHA_API_KEY="test" WHATSAPP_CHAT_ID="prova@g.us"
uvicorn main:app --reload
```

**Cosa provare**

1. **Messaggio per un nuovo intervento:** apri `http://localhost:8000`, aggiungi un evento (con delle note) e guarda il Terminale 1: compare il messaggio com'è nel gruppo. Lo stesso vale per la modifica di un evento. Nel Terminale 2 vedi `✅ WhatsApp: sendText inviato al gruppo`.
2. **Messaggio del venerdì, senza aspettare venerdì.** In un terzo terminale, con le stesse variabili impostate e un giorno qualsiasi della settimana da inviare (senza data usa la settimana prossima):

   | Sistema | Comando |
   |---|---|
   | Windows | `python main.py --invia-settimana 2026-11-09` |
   | macOS e Linux | `python3 main.py --invia-settimana 2026-11-09` |

   Per vedere la versione con il link imposta prima `APP_BASE_URL` (per esempio `https://cantieri.esempio.it`); senza, il messaggio contiene il programma scritto giorno per giorno.
3. **Invio del PDF:** imposta `WAHA_INVIA_PDF` a `1` prima del comando precedente. Il finto server mostra l'invio del file e lo salva nella cartella `fake_waha_files/`.
4. **Errori:** prova il comportamento quando WAHA non risponde, avviando il finto server con le opzioni qui sotto.

| Opzione di `fake_waha.py` | Cosa fa |
|---|---|
| `--port 4000` | usa un'altra porta (poi cambia anche `WAHA_URL`) |
| `--key test` | rifiuta (errore 401) le richieste con una chiave API diversa, come il WAHA vero |
| `--fail 2` | i primi 2 invii falliscono con errore 500: il programma riprova fino a 3 volte, e al terzo tentativo il messaggio arriva |
| `--salva-file cartella` | dove salvare i PDF ricevuti |

Per fermare il finto server premi `CTRL+C`.

**Attenzione:** non usare la porta `3000` per le prove. Se hai un tunnel SSH aperto verso il server (quello della dashboard di WAHA), la porta 3000 del tuo computer arriva al WAHA vero e i messaggi finirebbero nel gruppo reale. Per questo il finto server usa la `3999`.

**Problemi comuni**

- *`python` non viene trovato:* su macOS e Linux usa `python3`; su Windows prova `py`.
- *"Address already in use":* la porta 3999 è occupata. Avvia il finto server con `--port 4000` e imposta `WAHA_URL` a `http://127.0.0.1:4000`.
- *Nel Terminale 1 non compare niente:* le variabili vanno impostate **nello stesso terminale in cui avvii il programma**. Se mancano `WAHA_API_KEY` o `WHATSAPP_CHAT_ID`, all'avvio il programma scrive un avviso e non invia nulla.
- *`❌ Invio WhatsApp fallito`:* il finto server non è avviato, o la porta in `WAHA_URL` non coincide con quella del finto server.
- *Compare "on_event is deprecated" lanciando `--invia-settimana`:* è solo un avviso di FastAPI, non un errore: il messaggio parte comunque.

### Passare al WAHA vero

Quando le prove vanno bene, in un terminale nuovo imposta le variabili vere: `WAHA_API_KEY` (la chiave generata da WAHA), `WHATSAPP_CHAT_ID` (l'ID del gruppo) e, se WAHA non gira sulla stessa macchina del programma, `WAHA_URL`. Le variabili del finto server non restano impostate.

## 📜 Licenza
Questo progetto è distribuito sotto licenza Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0).
È possibile consultare, modificare, forkarlo e riutilizzarlo per scopi personali o interni, ma ne è espressamente vietata la rivendita o lo sfruttamento commerciale diretto. Per ulteriori dettagli, consultare il file LICENSE.
