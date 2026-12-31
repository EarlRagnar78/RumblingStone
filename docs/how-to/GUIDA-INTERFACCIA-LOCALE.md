# Guida: l'interfaccia locale del DM, senza Foundry e senza rete

> Forma: **how-to** (Diátaxis). Il perché della scelta è nell'ADR-0181 §6; l'API su cui poggia è
> descritta in `docs/reference/RIFERIMENTO-API-LOCALE.md`. Questa guida copre R-238 (le sei schermate
> delle funzioni essenziali e l'interfaccia generica, che offre ogni tool del catalogo) e R-239 (il
> selettore del motore di regole).

L'interfaccia locale è un sito che gira sul tuo computer. Chiede all'API l'elenco dei tool, disegna
un modulo per ciascuno dallo schema dei suoi parametri e ti mostra l'uscita. Non conosce il motore:
un tool nuovo del manifest compare da solo, con il suo modulo.

## Come si avvia

Due terminali, dalla radice del repo, con lo stesso `DM_API_TOKEN`. Il comando che genera il token
ne crea uno nuovo ogni volta, quindi eseguilo una volta sola e salvalo in un file leggibile solo da
te, fuori dal repo:

```bash
(umask 077; python3 -c 'import secrets; print(secrets.token_urlsafe(32))' > ~/.dm_api_token)
```

Primo terminale, l'API:

```bash
export DM_API_TOKEN=$(cat ~/.dm_api_token)
python3 scripts/dm.py api                    # 127.0.0.1:8765, sola lettura
```

Secondo terminale, l'interfaccia:

```bash
export DM_API_TOKEN=$(cat ~/.dm_api_token)
python3 -m interfacce.locale                 # http://127.0.0.1:8766/
```

Apri `http://127.0.0.1:8766/` nel browser. Con `--api http://127.0.0.1:PORTA` indichi un'API su
un'altra porta, con `--porta N` scegli la porta dell'interfaccia (0 la lascia al sistema, e
l'indirizzo compare nel terminale). Un indirizzo che non sia 127.0.0.1 o localhost è rifiutato.

## Se non parte

L'interfaccia controlla l'API appena si avvia. Quando esce con «non parto», il resto della riga dice
perché:

| Messaggio dopo «non parto:» | Che cosa fare |
|---|---|
| `serve un token valido` | Il token è diverso da quello dell'API: ripeti l'`export` dal file nel secondo terminale. |
| `l'API non risponde` | L'API è spenta o sta su un'altra porta: avviala, oppure usa `--api`. |
| `Address already in use` | La porta 8766 è occupata: aggiungi `--porta 0` o scegline un'altra. |

Se invece compare «manca DM_API_TOKEN», in quel terminale la variabile è vuota o più corta di 16
caratteri.

## Le schermate delle funzioni essenziali

La pagina iniziale le elenca sopra l'elenco dei tool. Ogni schermata raccoglie i moduli che servono a
un momento del lavoro, e ogni modulo ha il suo riquadro di esito.

| Indirizzo | A che cosa serve |
|---|---|
| `/schermata/serata` | Proporre incontro, tesoro e griglia, e controllare il corredo da stampare. |
| `/schermata/scheda` | Cercare una creatura, un PNG o un antagonista nel Bestiario e aprirne la scheda. |
| `/schermata/stato` | Leggere il cruscotto §0 di `campaign/state.md`, che compare subito, o un'altra sezione. |
| `/schermata/chiusura` | Rispondere alle domande di fine sessione, che scrivono il log. |
| `/schermata/materiali` | Produrre recap, handout e booklet. |
| `/schermata/mappa` | Disegnare una mappa, controllare le griglie, esportare per il tavolo virtuale. |

La chiusura chiede l'API con `--allow-write`, perché `session_wizard` è un tool che scrive. In sola
lettura la schermata non chiama l'API: dice di riavviarla così e di riavviare l'interfaccia. Il flag
abilita tutti i tool che scrivono, non solo la chiusura.

```bash
python3 scripts/dm.py api --allow-write
```

L'invio scrive il log e lo committa sul ramo di gruppo (`campaign/group.yaml`). Da un altro ramo,
quando il gruppo è configurato, o da `main`, l'esito è «non riuscito» e il log non viene scritto.

Un campo lasciato vuoto prende il valore predefinito del wizard; i giocatori sono quelli dell'ultima
sessione. Nei campi lunghi ogni riga diventa una voce del log, nel riassunto un paragrafo. Un modulo
senza titolo né riassunto è rifiutato (400) e non scrive niente. Il wizard rifiuta anche una data o
un numero di sessione non validi, con codice di uscita 2.

Durante l'invio il bottone resta disattivato. Senza JavaScript questa protezione manca: un secondo
invio scrive una seconda sessione, numerata dopo la prima, con un secondo commit. Prima di reinviare
controlla il log con `git log --oneline -3`.

Fino alla correzione di R-239 senza JavaScript ogni modulo riceveva 403 e non partiva: il codice di
R-238 (#1073) inviava `Referrer-Policy: no-referrer`, che fa mandare `Origin: null` al browser. Ora
l'intestazione è `same-origin`.

## Il motore di regole

La pagina iniziale ha il menu «Motore di regole» con `srd35`, `dnd35`, `pf1e` e `rumblingstone`,
e accanto i sistemi attivi di `sistemi.toml`. Scegli una voce e premi «Usa questo motore»: nei tool
che hanno `motore` come elenco di valori ammessi il campo arriva già selezionato, e puoi cambiarlo
prima di eseguire. Oggi quel tool è `verifica_scheda`. La voce «(nessuno)» toglie la scelta, e il
motore lo decide il file.

La scelta sta nel cookie `motore` (`HttpOnly`, `SameSite=Strict`, senza scadenza propria: dura
quanto la sessione del browser). Un valore fuori elenco è rifiutato con 400.

Limiti:

- Il menu offre i quattro motori anche se un sistema è spento in `sistemi.toml`, perché l'elenco
  viene dal manifest dei tool. Funzionano anche con il sistema spento: con `attivi = ["dnd35"]`,
  `verifica_scheda` con `pf1e` e con `rumblingstone` dà la stessa uscita di prima (misura del
  23/12/2026).
- Il `--sistema` di `regola_consulta` è un altro asse (quale sistema consultare) e il menu non lo
  tocca.

## Come si usa

1. L'elenco dei tool ha una casella di ricerca che filtra per nome e descrizione.
2. Un tool ha un modulo. I campi seguono lo schema: testo, numero (intero o decimale), casella da
   spuntare, menu per i valori ammessi, una riga per voce dove il parametro è una lista o si può
   ripetere (un menu a scelta multipla, se i valori sono fissi), JSON dove è un oggetto. Un asterisco segna i campi obbligatori.
3. «Esegui» manda il modulo e mostra stato, durata, codice di uscita e uscita del tool. Con htmx si
   sostituisce solo il riquadro sotto il modulo; senza JavaScript il modulo parte come un form normale
   e la pagina si ricarica con l'esito. Anche un errore
   compare lì: campo sbagliato, tool sconosciuto, argomento troppo lungo per lanciare il tool. Un
   modulo oltre 256 KiB mostra «Richiesta non valida.».

La barra in alto dice se l'API è in sola lettura. In sola lettura parte solo ciò che
`scripts/sola_lettura.toml` elenca: gli altri tool restano in elenco e l'esito dice che non sono
ammessi. Nelle schermate questo vale, fra gli altri, per recap, handout, booklet, disegno ed
esportazione delle mappe. Tutto questo parte se l'API è stata avviata con `--allow-write`, e il DM
tiene l'occhio sopra (ADR-0007).

### Attivare mappe e booklet dal server

Per usare `render_map_svg`, `export_uvtt`, `export_map_png`, `build_booklet_html` ed
`export_booklet_typst` dal server, avvialo con il permesso:

```bash
python3 scripts/dm.py api --allow-write          # API e interfaccia locale
python3 scripts/mcp_server.py --allow-write      # client MCP (o "--allow-write" in coda agli args di .mcp.json)
```

Il permesso vale per tutta la sessione del server e per tutti i tool, anche quelli che scrivono canone.
I file escono dentro il repo, e `--browser` e `--inkscape` dal server non si passano. Da riga di
comando mappe e booklet funzionano senza permessi.

L'interfaccia legge quella modalità solo all'avvio. Se riavvii l'API con `--allow-write`, riavvia anche
l'interfaccia, altrimenti la barra continua a dire «sola lettura».

## Che cosa difende

- Il token dell'API resta nel processo dell'interfaccia: il browser non lo riceve mai.
- Solo loopback. L'intestazione `Host` deve essere `127.0.0.1:PORTA` o `localhost:PORTA`, altrimenti 403
  (DNS rebinding). Un POST con un `Origin` diverso dal proprio è rifiutato: un altro sito aperto nello
  stesso browser non può far eseguire un tool.
- Ogni testo che viene dall'API, descrizioni comprese, passa da `html.escape`. La politica
  `Content-Security-Policy: default-src 'self'` vieta script e stili esterni; htmx gira con
  `allowEval` spento.
- La sola libreria portata dentro è htmx 2.0.4 (0BSD), con sha256 in `interfacce/locale/LIBRERIE.toml`.

## Che cosa è provato e che cosa no

L'interfaccia non usa ancora il lavoro lungo dell'API (`Prefer: respond-async`): un tool che dura
oltre il tempo massimo della richiesta finisce in errore.

La prova automatica parla con un'API vera su una porta libera e con un tool finto, ma non apre un
browser. htmx e il modulo sono stati provati a parte in Chromium headless con Playwright: un comando
riuscito, un errore 403 mostrato nel riquadro dell'esito e un parametro ripetibile. È stata inviata anche una
chiusura piena, su un clone usa e getta nel ramo `campaign-group-prova`: una sola richiesta POST, il
log scritto e committato nel clone, i giocatori presi dall'ultima sessione, nessun errore JavaScript
e il repo vero intatto. Il selettore e l'invio dei moduli con e senza JavaScript sono stati verificati a mano in Chromium:
la CI non apre un browser, quindi questa verifica non si ripete da sola. L'usabilità delle
pagine non l'ha ancora giudicata una persona. Il tracker di combattimento e i dadi al tavolo restano
fuori dal ripiego (ADR-0181 §6): senza Foundry il tavolo usa i booklet.

## Come si prova

```bash
python3 -m pytest -q scripts/tests/test_interfaccia_locale.py
python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k tool_finto   # un tool nuovo compare da solo
python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k motore       # il selettore del motore
python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k essenziali   # le sei schermate, risposte registrate
python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k senza_rete   # non esce da 127.0.0.1
```
