# ADR-0193 — `dm.py` è un nucleo piccolo con un registro, e i plugin si accendono da un file e si verificano uno per uno

**Stato**: accettata (2026-12-21, scelta di Jfs: «Ok procedi» sul caricamento con elenco in `integrazioni.toml` e un manifest per plugin)
**Data**: 2026-12-21
**Decisione-fonte**: Jfs, 2026-12-21, nel thread «Progettare la UX del DM separata dal motore». Vuole che `dm.py` si estenda con plugin, che ogni plugin aggiunga le sue API a quelle di `dm.py`, che si accendano e si spengano da un file di configurazione spiegato con esempi, che ognuno abbia un verificatore che dice a `dm.py` se funziona e dove sono gli errori, e che tutto sia documentato per la prova in locale con i limiti dichiarati. Adotta «il meglio» dell'idea con le correzioni e le verifiche, e vuole la soluzione verificata, testata e integrata nel piano.
**Glossario**: il registro è l'elenco unico dei comandi che `dm.py` sa eseguire (nome, schema di ingresso, schema di uscita, se scrive); il manifest di un plugin è il file che dichiara che cosa il plugin aggiunge al registro; il verificatore è la funzione che ogni plugin espone per dire se sta in piedi; la busta è l'uscita JSON versionata dell'esecutore (R-235); un entry point è la voce con cui un pacchetto Python installato dichiara un oggetto da caricare.
**Rapporti**: sviluppa [ADR-0181](ADR-0181-il-motore-del-dm-ha-una-porta-e-le-interfacce-sono-adattatori.md) §1 e §4 (porta sola, `integrazioni.toml`, pluggy «a condizione»); applica ADR-0192 (ancora su un ramo, non su main) (standard maturo prima) e [ADR-0112](ADR-0112-il-motore-e-agnostico-e-le-regole-d20-sono-dati-e-formule.md) I3 (come si caricano i moduli); rispetta [ADR-0002](ADR-0002-cli-unica-dm-orchestratore.md) (`dm.py` resta l'ingresso della riga di comando).

## Contesto

Dopo R-235 il motore ha una porta sola: `scripts/dmcore/esecutore.py` esegue una voce del manifest `scripts/tools.manifest.json` (175 tool) con sei difese e restituisce una busta JSON versionata; il server MCP è un adattatore sopra di lei. Quello che non c'è ancora è un registro unico da cui nascano tutte le interfacce. Oggi `dm.py` ha 20 sottocomandi scritti a mano, il manifest elenca i tool a parte, e un'integrazione nuova (mappe e immagini, R-299; il lettore audio e video, R-294; Foundry, R-240) dovrebbe toccare tre posti. I nodi R-236..R-239 prevedono un `integrazioni.toml` con pluggy, un'API REST, un'interfaccia locale e un selettore del motore, ma non dicono come un plugin dichiara ciò che aggiunge, come si sa se è sano, né chi garantisce che l'API, il server MCP e la riga di comando restino la stessa cosa.

## Fonti lette

Lette per intero la pagina indicata, non a memoria.

- Python Packaging User Guide, «Entry points specification» (packaging.python.org/en/latest/specifications/entry-points/). Un entry point è una voce gruppo/nome/riferimento a un oggetto, registrata nel file `entry_points.txt` della cartella `.dist-info` di un pacchetto installato; il nome del gruppo porta il prefisso del progetto. Ne segue che un entry point esiste solo dopo l'installazione di un pacchetto.
- Documentazione di pluggy 1.x (pluggy.readthedocs.io). È il sistema di plugin di pytest, usato anche da tox, devpi e Kedro. Il progetto host dichiara le specifiche degli hook (`HookspecMarker`), i plugin le implementano (`HookimplMarker`), il `PluginManager` le chiama tutte e ne raccoglie i risultati. Registra i plugin con `register()` da un oggetto o da un modulo qualunque; `load_setuptools_entrypoints` è un caricatore in più, non un obbligo. Licenza MIT. La 1.6.0 è installata dove gira la CI.
- Flutter, «Flutter CLI reference» (docs.flutter.dev/reference/flutter-cli): `flutter doctor` «show information about the installed tooling».
- Homebrew, «Manpage» (docs.brew.sh/Manpage): `brew doctor` «check your system for potential problems» ed esce con stato diverso da zero se ne trova; `--list-checks` fa girare i controlli uno alla volta.
- Home Assistant, azione `homeassistant.check_config` (home-assistant.io/actions/homeassistant.check_config/): controlla i file di configurazione senza applicarli. Letta solo nell'estratto della ricerca, la pagina intera non è stata aperta.
- MkDocs, «Plugins» (www.mkdocs.org/dev-guide/plugins/) e «Configuration» (www.mkdocs.org/user-guide/configuration/): i plugin sono pacchetti che si registrano con un entry point del gruppo `mkdocs.plugins`, ma non partono per il solo fatto di essere installati: devono stare nell'elenco `plugins:` del file di configurazione, ogni plugin ha l'opzione booleana `enabled` (dalla 1.6) e `plugins: []` li spegne tutti. La stessa pagina avverte che installare un plugin significa eseguire il codice che l'autore ha messo nel pacchetto, «there's no attempt at sandboxing».
- ADR-0112 I3 e il suo rapporto di novembre: gli entry point accettavano `os:system` e facevano collidere i nomi in `sys.modules`; `importlib.util.spec_from_file_location` ne rifiutava 12 su 12 con un controllo di percorso.

## Misura

`plans/esperimenti/plugin-dm-2026-12-21/misura.py` genera N plugin finti, li carica con tre strade e prova tre casi ostili. Eseguita con N = 10 e N = 50, Python 3.13, pluggy 1.6.0.

| Prova | importlib da cartella | pluggy sopra importlib | entry point |
|---|---|---|---|
| carica 10 plugin | 2,4 ms | 1,3 ms | 37,5 ms |
| carica 50 plugin | 7,6 ms | 5,1 ms | 27,2 ms |
| plugin trovati in un clone senza installazione | 10/10 | 10/10 | **0** |
| voce che punta a `os:system` | rifiutata dal controllo di percorso | rifiutata | **caricata** |

I tempi sono tutti sotto la soglia che un DM nota e non decidono niente; i valori sono quelli del file `risultati.txt` della cartella dell'esperimento; una prova a freddo fatta a mano ha dato per gli entry point fino a 118 ms su 10 plugin, segno che i millisecondi cambiano da una corsa all'altra e non si leggono come vantaggio di una strada sull'altra. Decidono le due righe in grassetto. Dove il motore gira (la skill, un clone fresco) non c'è un `pip install` da fare, e la decisione D1 di `PIANO-MOTORE-AGNOSTICO-D20` (ADR-0112) vuole le librerie portate dentro il pacchetto: un entry point, per esistere, richiede proprio quell'installazione. E accetta qualunque riferimento senza chiedere da dove viene.

**Limite della misura:** carica plugin finti di poche righe. Non misura un plugin vero con dipendenze pesanti (un lettore audio, un renderer), dove il costo sta nel plugin e non nel caricatore. Non prova la concorrenza.

## Alternative considerate

1. **Entry point (`importlib.metadata`), la strada di pytest per i plugin di terzi.** È lo standard per chi pubblica pacchetti su PyPI. Bocciata qui perché richiede l'installazione di ogni plugin e non filtra da dove si carica (misura sopra); sarebbe la scelta giusta se i plugin fossero distribuiti come pacchetti, e non lo sono. Si riapre se un giorno lo saranno.
2. **Solo `importlib` e un dizionario, senza pluggy.** Funziona e costa 14 righe. Bocciata per la parte che serve davvero, cioè più plugin che reagiscono allo stesso evento (`doctor`, la registrazione dei comandi, la chiusura di sessione): ordine di chiamata, risultati raccolti, un hook mancante che non rompe, una specifica verificabile. Sono le cose che pluggy ha già e che andrebbero riscritte.
3. **Pluggy come caricatore completo, con `load_setuptools_entrypoints`.** Bocciata come sopra per la parte di scoperta; di pluggy si tiene il gestore degli hook, non il caricatore.
4. **Un framework più grande (stevedore, Click con plugin).** Non misurati: aggiungono una dipendenza e un modello di installazione per un problema che il repo risolve con un file e una cartella. Dichiarato come non provato, non come bocciato.

## Decisione

1. **Un registro unico.** Ogni comando di `dm.py`, ogni tool del server MCP e ogni rotta dell'API REST è una voce dello stesso registro: nome, schema di ingresso, schema di uscita (la busta), se scrive, a quale plugin appartiene. REST/OpenAPI, MCP e riga di comando si generano dal registro e nessuno scrive un endpoint a mano. Il registro parte dal manifest esistente: R-235 ha già reso l'esecutore la sola via per eseguire.
2. **Il nucleo resta piccolo.** `dmcore` contiene registro, esecutore, lettura della configurazione e controllo di salute. Tutto il resto, comprese le integrazioni che oggi sono cablate, è un plugin.
3. **Un plugin è una cartella nel repo** con un file `plugin.toml` (nome, versione, capacità, schema di ingresso e di uscita di ogni comando, se legge o scrive, dipendenze esterne), un modulo con gli hook pluggy e un verificatore. Si carica con `importlib.util.spec_from_file_location`, **solo da cartelle del repo**, con il controllo di percorso misurato sopra. Gli entry point non si usano.
4. **Pluggy gestisce gli hook, non la scoperta.** Specifiche minime: `dm_registra(registro)`, `dm_verifica()`, `dm_su_sessione_chiusa(esito)`. Un plugin implementa quelle che gli servono; un hook mancante non è un errore.
5. **Accensione da un file.** `integrazioni.toml`, modellato su `sistemi.toml`, con ogni plugin su una tabella `[plugin.<nome>]` e `attivo = true|false`, e ogni chiave spiegata da un commento con un esempio. Il file ha uno schema JSON; una chiave sconosciuta, un tipo sbagliato o un plugin che non esiste sono un errore con file e riga. La spiegazione non è dentro il codice.
6. **Il verificatore di ogni plugin** restituisce un elenco di controlli con stato (`ok`, `avviso`, `errore`), il motivo e il luogo (file e riga, dipendenza mancante, permesso negato, porta occupata). `python3 scripts/dm.py doctor` li raccoglie, li espone con `--json` e con lo stesso contenuto anche via API e via MCP, e si comporta come `brew doctor`: esce diverso da zero se trova un problema. Un controllo alla volta, come `brew doctor --list-checks`.
7. **I permessi di scrittura si applicano, non si dichiarano soltanto.** Un comando che scrive deve avere nel registro `scrive: true`; l'esecutore lo rifiuta in sola lettura (S-5), e il test di contratto lancia il comando e confronta i file toccati con la dichiarazione. R-235 ha già trovato sei tool che dichiaravano il falso.
8. **Test di contratto per ogni plugin**, nello stesso schema: il manifest è valido, i comandi dichiarati stanno nel registro, il verificatore gira e restituisce la forma giusta, i comandi non dichiarati come scriventi non toccano file, il plugin spento non lascia comandi nel registro.
9. **Prova locale documentata, con i limiti.** Una guida dice come accendere un plugin, come provarlo senza Foundry né rete, che cosa il verificatore non vede (per esempio un servizio remoto che risponde ma sbaglia), e quali plugin esistono solo come dichiarazione.

## L'evoluzione prevista, non da costruire ora

Se un giorno i plugin si distribuiranno come pacchetti, gli entry point diventano una seconda fonte di scoperta sul modello di MkDocs, con una regola che non cambia: si accendono solo i plugin nominati in `integrazioni.toml`, e un pacchetto installato ma non elencato non parte. Così la scoperta può allargarsi senza che il file di configurazione smetta di essere l'unico interruttore. Oggi non c'è nessun pacchetto da distribuire, quindi nessun codice per gli entry point viene scritto; la decisione va riaperta con una nuova misura quando il caso si presenta.

## Le conseguenze

Quello che si guadagna: un solo posto dove una capacità nuova entra; REST, MCP e riga di comando che non possono divergere perché nascono dalla stessa voce; un plugin spento che sparisce davvero; un `doctor` che dice dove si rompe invece di un traceback; un'estensione a R-299 (mappe e immagini) che non tocca il nucleo.

Quello che si paga:

- **Una migrazione lunga.** I 20 sottocomandi e i 175 tool esistenti vanno ricondotti al registro uno per volta, con la misura prima e dopo di R-235 (`cattura_uscite_tool.py`). Finché non è finita, il registro e il manifest convivono e il rischio è averne due.
- **Una dipendenza in più,** pluggy (MIT), portata dentro il pacchetto come vuole la D1 di `PIANO-MOTORE-AGNOSTICO-D20`, con versione e checksum fissati. È il costo di non riscrivere il coordinamento degli hook.
- **Una superficie da difendere.** Caricare codice da cartelle del repo vale finché il repo è fidato. Un plugin è codice che gira con i permessi di chi lancia `dm.py`: il controllo di percorso e il flag `scrive` limitano gli errori, non fermano un plugin ostile messo apposta nel repo. Il limite resta scritto nella guida.
- **Un verificatore può mentire per omissione.** Dice che cosa ha controllato, non che tutto vada bene; per questo l'esito riporta anche i controlli saltati.
- **Gli entry point restano fuori finché i plugin non diventano pacchetti.** Se un giorno qualcuno ne vorrà distribuire uno fuori dal repo, entrano come seconda fonte secondo la sezione precedente, con una nuova misura.

## Addendum del 22/12/2026 (R-317): come si divide in plugin e che cosa fa lo spegnimento

Jfs ha chiesto con che criterio i tool vanno nei plugin e che cosa succede spegnendo e riaccendendo un plugin. Il criterio non era scritto: il primo plugin («immagini») era stato scelto dal nome del piano, e con «hype_homebrew» dentro era sbagliato. Ora è scritto e si verifica.

**Fonti lette.** Il Common Closure Principle e il Common Reuse Principle di Martin (gli elementi che cambiano per la stessa ragione e si usano insieme stanno insieme), nella raccolta di principles-wiki.net; i contratti `forbidden`, `layers` e `independence` di Import Linter (documentazione 1.2.1 e 2.7), che dicono in modo verificabile quale gruppo di moduli non può importarne un altro. Per spegnere e riaccendere: `PluginManager.unregister`, `set_blocked` e `unblock` di pluggy 1.6 (registrazione e rimozione degli hook, nessun ripristino di stato), e `deactivate` con `context.subscriptions` e `workspaceState` di VS Code (cleanup allo spegnimento, stato che sopravvive in un archivio persistente).

**Decisione, il criterio.** Un tool entra in un plugin se sono vere tre cose, e `dm.py integrazioni --check` le controlla ogni volta:

1. il tool è nel manifest ed è di un plugin solo;
2. nessun altro script importa quel tool (grafo degli import letto con `ast`, niente si esegue): spento il plugin non si rompe nient'altro;
3. il manifest dà al tool una ragione per stare in un plugin di servizio: usa la rete o un eseguibile esterno che non sia `git`, `python3` o `bash`.

Import Linter non entra: i contratti chiedono pacchetti importabili e i tool sono script piatti in `scripts/` con `sys.path`; la misura è la stessa (archi fra insiemi di moduli) e sono trenta righe di `ast`. Il controllo non classifica da solo: boccia le scelte sbagliate e elenca i tool che hanno la stessa ragione e sono ancora nel nucleo (23 al primo lotto), che sono i candidati dei lotti seguenti.

**Decisione, spegnere e riaccendere.** Lo stato di un plugin è un interruttore nel file `integrazioni.toml`, non memoria di processo: ogni lancio di `dm.py` rilegge i file. Spento, il plugin non carica codice e i suoi tool escono dal registro, dal catalogo MCP e dall'API. Riacceso, rientrano da `plugin.toml` e dal manifest com'erano, perché `plugin.toml` e la configurazione non si toccano: `imposta` riscrive solo la riga `attivo`. Chi tiene risorse proprie (un processo, un file di blocco) le chiude in `dm_su_spegnimento`, che parte mentre il plugin è ancora acceso, e riparte da zero in `dm_su_accensione`. Un hook che fallisce è un avviso: non impedisce l'interruttore, come `deactivate` in VS Code.

**Quello che si paga.** Un server MCP o un'API già avviati hanno letto il catalogo all'avvio: lo spegnimento vale dal prossimo avvio, come in pluggy e in pytest, e non a caldo come in VS Code. I file che un plugin ha scritto restano dove sono: spegnere non li cancella.

## Piano in tre fasi

**Audit.** Misurare quanti dei 20 sottocomandi e dei 175 tool hanno già schema, flag di scrittura e codici d'uscita nel manifest; elencare le integrazioni cablate (mappe, immagini, audio e video, Foundry); verificare che R-235 sia unita.

**Sviluppo.** Nell'ordine: registro e generazione di REST/MCP/CLI; contratto di `plugin.toml` e schema di `integrazioni.toml`; caricatore con controllo di percorso e pluggy; `doctor` per plugin; permessi di scrittura applicati; migrazione degli strumenti esistenti a lotti, uno per PR; primo plugin esterno R-299; guida di prova locale. Un nodo per PR.

**Validazione.** Per ogni lotto: `cattura_uscite_tool.py` identico prima e dopo; test di contratto del plugin; prova ostile (percorso fuori dal repo, chiave sconosciuta, plugin che dichiara di non scrivere e scrive); `doctor` verde sul repo e rosso, con il luogo giusto, su un plugin guasto messo apposta; misura del tempo di avvio di `dm.py` prima e dopo, con soglia dichiarata nel nodo.
