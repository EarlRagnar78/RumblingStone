# ADR-0181 — Il motore del DM ha una porta sola, e le interfacce sono adattatori che si accendono e si spengono

**Stato**: accettata (2026-12-10, scelta di Jfs: «esattamente questa è la direzione che vorrei»)
**Data**: 2026-12-10
**Decisione-fonte**: Jfs, 2026-12-10, nel thread «Progettare la UX del DM separata dal motore». Chiede una UX per il DM e non un menu, con il motore diviso dall'interfaccia (se ha senso con un'API REST), plugin e integrazioni di `dm.py` facili da abilitare e disabilitare, e la messa in pratica delle buone pratiche d'ingegneria. Alle idee valutate qui risponde: Foundry VTT come interfaccia principale del tavolo, interfaccia locale come ripiego quando Foundry non c'è, e conferma la direzione intera.
**Glossario**: UVTT è il formato di mappa con muri e luci che Foundry importa; il banco è il confronto automatico dell'uscita di prima con quella di dopo; S-1..S-6 sono le sei difese del server MCP (docstring di `scripts/mcp_server.py`); i lotti 0a, 0c, 1b, 3a, 3b e 4a sono quelli di `PIANO-CICLO-DI-SESSIONE-E-MENU`; «non verificabile» è la dicitura del piano master per un punto che non si prova da CI; i canali unstable, testing e stable sono quelli di ADR-0099. La richiesta nasce nel thread «Progettare la UX del DM separata dal motore» del progetto (messaggi di Jfs del 10/12/2026, 16:37-16:43 UTC), non nel repo.
**Rapporti**: supera la pausa di Jfs del 27/11 sul menu (`PIANO-CICLO-DI-SESSIONE-E-MENU` Fase 3, lotti 3a e 3b); rispetta [ADR-0002](ADR-0002-cli-unica-dm-orchestratore.md) (`dm.py` resta l'ingresso della riga di comando), [ADR-0012](ADR-0012-standard-ingegneria-tool-verificabile.md) e [ADR-0030](ADR-0030-server-mcp-sui-tool.md) (il manifest dei tool e il server MCP); continua [ADR-0111](ADR-0111-il-sistema-di-gioco-e-un-plugin-di-dati.md) e [ADR-0112](ADR-0112-il-motore-e-agnostico-e-le-regole-d20-sono-dati-e-formule.md) (i sistemi di gioco sono plugin di dati); entra con i canali di [ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md) e la regola delle librerie dentro il pacchetto; segue [ADR-0179](ADR-0179-le-decisioni-su-uno-standard-citano-la-fonte-letta.md) per le fonti. Nodo R-234 e figli R-235..R-241 di `PIANO-RIPRESA-ORCHESTRATA`.

## Contesto

Misurato su `main` 540a5b16 il 2026-12-10:

- `scripts/dm.py` ha 943 righe e 20 sottocomandi, scrive 45 `print(` e nessuna uscita JSON. Orchestra gli script lanciandoli come processi.
- `scripts/mcp_server.py` (437 righe) espone 179 tool dal manifest `scripts/tools.manifest.json`, ognuno con uno schema di ingresso, con sei difese (solo allowlist, niente shell, schema, percorsi confinati, sola lettura, tempo e taglia). Oggi è l'unica porta strutturata verso gli strumenti, ma parla solo MCP su stdio.
- `scripts/dmcore/` tiene la logica pura (per esempio `sistemi.py`, `schede.py`, `statedata.py`, `tabelle.py`). I sistemi di gioco sono già plugin di dati con `sistemi.toml` e un cancello `sistemi.py --check` (ADR-0111, ADR-0112).
- Non esiste un menu, un'interfaccia grafica o un'API HTTP. Il piano del ciclo di sessione ha il menu fermo al 15% e rimanda l'interfaccia grafica a un §6 di due righe.
- Il repo è curato da una persona sola, gira sul portatile del DM spesso senza rete, e per ADR-0037 e ADR-0112 le librerie oltre la standard entrano dentro il pacchetto, intere, con versione e sha256.

La domanda di Jfs ha tre parti: separare il motore dall'interfaccia, rendere i plugin di `dm.py` accendibili e spegnibili, e capire se esistono idee migliori di un'interfaccia nostra.

## Fonti lette

Lette il 2026-12-10, con quello che se ne è ricavato. Ciò che non si è letto è dichiarato.

| Fonte | Che cosa se ne è ricavato | Non letto |
|---|---|---|
| Cockburn, «Hexagonal architecture», https://alistair.cockburn.us/hexagonal-architecture/ | L'intento: «Allow an application to equally be driven by users, programs, automated test or batch scripts, and to be developed and tested in isolation from its eventual run-time devices and databases». Un evento arriva a una porta, un adattatore lo converte in una chiamata, e l'applicazione «is blissfully ignorant of the nature of the input device». Il difetto che cura: la logica che si infiltra nel codice dell'interfaccia | le varianti successive (onion, clean) |
| FastAPI, «Features», https://fastapi.tiangolo.com/features/ | Basato su OpenAPI e su JSON Schema; interfaccia di prova generata (Swagger UI, ReDoc); validazione tramite Pydantic; costruito su Starlette | la guida all'installazione senza pydantic-core compilato |
| PyPI, metadati JSON di `fastapi` 0.166.0 (MIT, wheel `py3-none-any`) | Dipendenze dichiarate non opzionali: starlette, anyio, pydantic>=2.9, typing-extensions, typing-inspection, annotated-doc, opentelemetry-api | il peso di FastAPI da solo |
| PyPI, metadati JSON di `starlette` 1.10.0 (BSD-3, wheel `py3-none-any`) | Dipende solo da anyio e typing-extensions | — |
| PyPI, metadati JSON di `litestar` 2.25.0 (MIT) | Dipendenze dichiarate: anyio, click, httpx, msgspec, multidict, polyfactory, pyyaml, rich e altre | — |
| pluggy, https://pluggy.readthedocs.io/en/latest/ e PyPI 1.7.0 (MIT, wheel `py3-none-any`, nessuna dipendenza) | «The pytest plugin system»; sostiene 1400+ plugin di pytest; hookspec e hookimpl; registrazione per nome; caricamento da entry point setuptools solo se lo si chiede (`load_setuptools_entrypoints`) | le funzioni avanzate (wrapper, ordinamento) oltre l'elenco |
| htmx, `LICENSE` su GitHub e pagina https://htmx.org | Licenza Zero-Clause BSD (la API di GitHub dice «NOASSERTION», il testo è 0BSD); «~14k min.gz'd, dependency-free» secondo il sito | misura del peso reale del file che si incorporerebbe |
| Foundry VTT, licenza https://foundryvtt.com/article/license/ (versione 11.293, 2023) | Software proprietario di Foundry Gaming LLC; solo un'istanza ospitata accessibile ad altri per licenza; i pacchetti (sistemi, moduli) si possono scrivere, vendere e distribuire purché pensati per l'uso con una copia licenziata | il testo completo dell'ultima versione della EULA se diversa dalla 11.293 |
| Foundry VTT, https://foundryvtt.com/purchase/ | Licenza software a 50,00 USD, acquisto singolo | se serve un abbonamento per servizi accessori |
| Foundry VTT, https://foundryvtt.com/article/installation/ | Si installa sul proprio computer («"self-host" your Foundry VTT games directly on your own computer») con l'applicazione desktop, oppure con l'installatore Node.js per Linux, macOS e Windows; si apre il browser su `http://127.0.0.1:30000`. Non serve un servizio online per ospitare la partita | se l'attivazione della chiave richiede rete e per quanto resta valida offline |
| Sistema PF1e per Foundry, https://gitlab.com/foundryvtt_pathfinder1e/foundryvtt-pathfinder1 | Software sotto GPLv3, contenuto sotto OGL 1.0a; commit di pochi giorni fa | la compatibilità con la versione corrente di Foundry |
| Sistema D35E per Foundry (GitHub `Rughalt/D35E`, dati della API) | Licenza GPL-3.0; **archiviato**, ultimo push 2022-01-17 | un eventuale sistema 3.5 più recente: un thread Reddit del 2025 ne cita uno, non l'ho verificato |
| Misura locale, container di lavoro: pluggy 1.6.0 | importazione 47,5 ms; una chiamata di hook 1,29 µs; 64 KB su disco | misura su Windows |
| Misura locale, dimensioni installate | pydantic 1.850 KB + pydantic-core 4.916 KB (wheel `cp313-manylinux`, binario compilato per piattaforma) + starlette 263 KB + anyio 527 KB + uvicorn 288 KB + h11 102 KB + click 437 KB: 8.383 KB. Il resto della catena (fastapi, typing-extensions e altro) non è sommato | — |

La mappa interna di ADR-0112 (indagine I3) aveva già bocciato gli entry point per i plugin di gioco: «accettano `os:system` e collidono in `sys.modules`», e vinto `importlib.spec_from_file_location` (12 liste ostili su 12 rifiutate). Quella misura vale anche qui.

## Alternative considerate

| Opzione | A favore | Contro | Esito |
|---|---|---|---|
| **Porta sola sul manifest, adattatori attorno (scelta)** | il manifest ha già 179 schemi e sei difese; nessuna riscrittura del motore | l'esecutore oggi vive dentro `mcp_server.py` e va estratto | adottata |
| Menu testuale (lotti 3a e 3b) | nessuna dipendenza | non separa niente; Jfs chiede una UX | superato |
| FastAPI come server | standard di fatto per OpenAPI in Python; MIT; documentazione e test client | circa 8,4 MB nelle sole voci misurate, con un binario compilato per piattaforma (pydantic-core) che non è una wheel `py3-none-any`, quindi non si copia in `_vendor` come simpleeval; i modelli Pydantic duplicherebbero gli schemi che il manifest ha già; apre una dipendenza permanente | bocciato dalla misura sul pacchetto |
| Starlette da sola con uvicorn | pura Python, BSD-3, con anyio, uvicorn e h11 sono 1.180 KB (263, 527, 288 e 102), più typing-extensions e click, tutti `py3-none-any` | sei o più pacchetti da fissare per servire una decina di rotte su loopback | riserva: entra solo se il server a libreria standard fallisce una soglia del nodo R-237 |
| Litestar | OpenAPI integrato | catena più larga (msgspec, multidict, httpx, rich), con estensioni compilate | scartata |
| **Server a libreria standard (`http.server`), contratto OpenAPI generato dal manifest (scelta per la v1)** | zero dipendenze; il contratto è lo standard (OpenAPI 3.1), l'implementazione no; gli schemi sono già JSON Schema | niente asincrono nativo né WebSocket: i lavori lunghi si fanno con 202 più interrogazione ripetuta | adottata |
| Plugin con entry point | ciò che usa pytest | serve `pip install` dove la skill gira; misurati accettare `os:system` e collisioni | bocciati (ADR-0112 I3) |
| **pluggy, caricato da un elenco in configurazione e non dagli entry point (scelta, a condizione)** | standard di fatto (1400+ plugin pytest); MIT, 64 KB, nessuna dipendenza; verifica la firma degli hook alla registrazione | un'altra libreria da fissare e un modello (hookspec) da imparare; per cinque integrazioni con un'implementazione ciascuna il guadagno sul registro minimo è piccolo, e la misura I3 di ADR-0112 non ne ha trovato (pluggy pari a importlib, 12/12) | candidata: si copia in `_vendor` solo se il confronto di R-236 mostra un guadagno (Decisione 4) |
| Registro a mano di ADR-0111/0112 esteso alle integrazioni | nessuna libreria nuova; stesso formato TOML | il controllo delle firme e l'ordine degli hook andrebbero riscritti | riserva |
| Foundry VTT come interfaccia **principale** del tavolo | ha già mappe, token, tracker, giocatori remoti; sistema PF1e attivo | proprietario e a pagamento (50 USD); il sistema 3.5 verificato è archiviato; non è software libero, mentre il repo preferisce il libero | adottato come principale per scelta di Jfs, con ripiego |
| Interfaccia web locale come **ripiego** | funziona senza licenza e senza rete; stesso contratto dell'API | va mantenuta da una persona sola | adottata |
| htmx con pagine servite dal lato server | licenza 0BSD, nessuna dipendenza, nessuna catena di build | le pagine HTML vivrebbero nel server: un secondo livello di presentazione | adottato nell'adattatore dell'interfaccia, mai dentro l'API |
| App pesante (Electron, Tauri) | aspetto nativo | catena di build e binari per piattaforma da tenere per una persona sola | scartata |
| Streamlit, Gradio, NiceGUI | rapidi da scrivere | trascinano un grafo di dipendenze e legano l'interfaccia al processo del motore, cioè il contrario di ciò che Jfs chiede | scartati |
| Terminale a schermo intero (Textual) | leggero | è un menu, e Jfs ha detto «non un menu» | scartato |
| GraphQL o gRPC | tipizzati | strumenti diversi da quelli di OpenAPI per i client e la documentazione; nessun vantaggio sui 179 tool a schema fisso | scartati |
| Solo MCP | già c'è | pensato per gli agenti su stdio, non per un browser | resta come adattatore, non come porta |

## Decisione

**Il motore ha una porta sola. Ogni interfaccia, dalla riga di comando al modulo di Foundry, è un adattatore che la chiama e non ne ha logica.**

1. **Porta.** L'esecutore del manifest esce da `mcp_server.py` e va in `dmcore/` (R-235). Riceve il nome di un tool e un oggetto di parametri, applica le sei difese già in vigore (S-1 allowlist, S-2 niente shell, S-3 schema, S-4 percorsi, S-5 sola lettura, S-6 tempo e taglia) e restituisce una busta JSON con versione. Chi scrive canone resta fermo per ADR-0007 anche via API. L'uscita di dati va su stdout, i messaggi su stderr, i codici di uscita sono dichiarati nel manifest (la bozza di ADR-0068 nel §7 del piano del ciclo, punti 3-5, passa qui). I contratti cambiano solo aggiungendo, e chi li legge ignora ciò che non conosce.
2. **Adattatori.** Cinque, tutti sopra la stessa porta: la riga di comando `dm.py`, il server MCP per gli agenti e l'API REST (adattatori diretti), più, sopra l'API e mai dentro il motore, l'interfaccia locale e il modulo di Foundry. Percorsi: contratto in `interfacce/api/openapi.json`, interfaccia locale in `interfacce/locale/`, modulo di Foundry in `interfacce/foundry/`.
3. **API REST (R-237).** Contratto OpenAPI 3.1 generato dal manifest e committato; un cancello in CI boccia il disallineamento fra file e manifest. Server a libreria standard su `127.0.0.1`, con token, in sola lettura per difetto. Un lavoro lungo risponde `202` con un identificativo e si interroga; uscita e stato si leggono dal lavoro. Starlette con uvicorn entra solo se il nodo misura una di queste soglie fallita: servono WebSocket o flusso di eventi per un caso vero, oppure il file delle rotte (`scripts/api_rotte.py`) supera le 400 righe, oppure lo script di carico del repo (`scripts/tests/carico_api.py`, 20 richieste al secondo per 10 secondi) fallisce o supera 200 ms di mediana.
4. **Plugin e integrazioni di `dm.py` (R-236).** Le cose che si accendono e si spengono sono le integrazioni (ComfyUI, Homebrewery, Kaggle, Canva, esportazione per Foundry). Un file `integrazioni.toml`, stesso formato TOML di `sistemi.toml`, dichiara per ciascuna: modulo, abilitata o no, e le capacità che dichiara (rete, scrittura di canone, GPU). Il caricamento è un elenco in configurazione risolto con `importlib.util.spec_from_file_location` da cartelle del repo, mai da entry point e mai da percorsi arbitrari. Il dispatch degli hook è pluggy **a condizione**: la regola di `LIBRERIE.toml` (ADR-0112, D1) ammette una libreria solo se la misura mostra che migliora, e finora la misura la mette pari a `importlib` (indagine I3). Il primo passo di R-236 scrive le due integrazioni pilota con un registro minimo di circa quaranta righe e con pluggy (si userebbe la 1.7.0; la misura locale di 47,5 ms e 1,29 µs è sulla 1.6.0 e si rifà) e confronta errori di firma presi alla registrazione, righe di codice e ordine degli hook. Se pluggy non vince su almeno uno, non entra e resta il registro nel formato di ADR-0111. Se vince, si copia in `scripts/dmcore/_vendor/` con versione e sha256 in `LIBRERIE.toml`. Comandi: `dm.py integrazioni elenca`, `abilita NOME`, `disabilita NOME`, `--check`. I sistemi di gioco restano dati (ADR-0111); le integrazioni sono codice del repo, non terze parti: l'ADR non apre un mercato di plugin.
5. **Foundry VTT, principale al tavolo.** Un modulo di Foundry (JavaScript, repo o cartella a parte, licenza aperta) chiama l'API per importare scene da UVTT (già esportato da `export_uvtt.py`), consegnare handout e, per il PF1e, popolare gli attori. Per il 3.5 il solo sistema verificato è archiviato dal 2022: finché non se ne trova uno mantenuto, il modulo copre scene e handout, non gli attori 3.5. Foundry è proprietario e a licenza a pagamento (50 USD una tantum, secondo la pagina di acquisto), si installa in locale (desktop o Node.js, `http://127.0.0.1:30000`) e non richiede un servizio online per ospitare la partita. L'API e il modulo restano software libero e non dipendono dalla licenza per funzionare: un tavolo senza Foundry non perde niente del motore.
6. **Interfaccia locale, ripiego senza Foundry (R-238).** Un adattatore a parte che parla solo con l'API e non importa `dmcore`. Pagine con htmx (0BSD, un file fissato con sha256) e un'interfaccia generica che disegna i moduli dagli schemi del contratto, così un tool nuovo del manifest compare senza codice di interfaccia. Funzioni essenziali coperte senza Foundry: preparare la serata (corredo, incontri, mappe), cercare una scheda di creatura o PNG, leggere lo stato di campagna e il cruscotto §0, chiudere la sessione a domande, produrre recap, handout e booklet, rendere una mappa. Il tracker di combattimento e i dadi al tavolo restano fuori dal ripiego: senza Foundry il tavolo usa i booklet stampati e le mappe come oggi. È un limite dichiarato, non una dimenticanza.
7. **Scelta del motore dall'interfaccia (R-239).** Il parametro `motore` di R-175 (srd35, dnd35, pf1e, rumblingstone) e l'elenco dei sistemi attivi di `sistemi.py` entrano nell'API come enumerazione; l'interfaccia mostra un selettore che passa il valore ai tool.
8. **Metodo.** Contratto prima, nucleo puro, test a strati (§5.0 del piano del ciclo): ogni nodo porta un banco che confronta l'uscita di prima con quella di dopo, come le 12 impronte di ADR-0111.

## Le conseguenze

Si paga:

- un refactoring dell'esecutore, che oggi è dentro il server MCP, con il rischio di cambiare il comportamento delle sei difese. Il banco è `mcp_server.py --self-check` più il confronto delle uscite dei 179 tool prima e dopo;
- tre cose nuove da mantenere da una persona sola: il contratto, il modulo di Foundry e l'interfaccia locale. L'interfaccia generica dagli schemi riduce il codice di interfaccia, ma non lo azzera;
- una libreria fissata di sicuro (htmx, 0BSD) e una a condizione (pluggy, MIT);
- un secondo livello di presentazione (le pagine HTML) che vive nell'adattatore e non nel motore;
- la dipendenza dal modo in cui il modulo di Foundry raggiunge `127.0.0.1` dal browser (CORS, contenuto misto se Foundry va in HTTPS): è il primo punto di R-240, e se non si risolve il modulo diventa un esportatore di file e non un client.

Si guadagna:

- interfaccia e UX cambiabili senza toccare il motore, perché parlano il contratto;
- un solo elenco di tool per MCP, API e riga di comando, e uno schema che nasce una volta;
- integrazioni che si accendono e si spengono con un comando, con capacità dichiarate e controllate;
- un tavolo che funziona anche senza Foundry e senza rete.

Il costo del piano è visibile: sette nodi nuovi (R-235..R-241) in coda al programma delle regole, perché R-239 aspetta R-175 e R-178 che toccano gli stessi file del server MCP.

**Da rivedere se**: la misura di R-237 fallisce una delle tre soglie (allora Starlette); l'esperimento di R-240 mostra che il modulo di Foundry non può chiamare l'API (allora solo esportatore); un sistema 3.5 mantenuto per Foundry compare e la mappa degli attori diventa possibile; il confronto di R-236 fra pluggy e il registro minimo non dà a pluggy nessun vantaggio (allora non entra, e le integrazioni restano sul registro); la licenza di Foundry cambia in modo che i moduli di terzi non si possano distribuire; il repo passa a più di una persona (allora si riapre la questione di Pydantic e dei modelli tipizzati).

## Piano in tre fasi

**Audit.** Già fatto per questo ADR: dimensioni e dipendenze (tabella delle fonti), stato di `dm.py` (943 righe, 20 sottocomandi, 0 JSON), manifest (179 tool), sistemi di Foundry per 3.5 e PF1e. Prerequisiti dei nodi: R-175 e R-178 chiusi prima di toccare `mcp_server.py` (R-235); gli schemi `--domande` e `--answers` del lotto 0c del piano del ciclo, necessari alla chiusura a domande dell'interfaccia (dentro R-238).

**Realizzazione.** R-235 porta e contratto, poi in parallelo R-236 (integrazioni) e R-237 (API); R-238 interfaccia locale; R-239 selettore del motore; R-240 modulo di Foundry; R-241 collaudo al tavolo con entrambe le interfacce. Il dettaglio e i criteri sono nel piano master.

**Validazione.** Per nodo: banco di invarianza (uscite uguali prima e dopo sui 179 tool), cancello del contratto in CI, prove di sicurezza (il tool che scrive canone è rifiutato dall'API in sola lettura, un modulo non in elenco non si carica), scenari dell'interfaccia con risposte registrate, e il collaudo di R-241 cronometrato contro i circa 10 minuti del Playbook (§2) e i 15 del piano del ciclo (rischi), con una sessione senza Foundry e una con.

## Nota del 2026-12-26 (R-309): come si scoprono i plugin

La scelta di Jfs del 21/12 è in [ADR-0193](ADR-0193-dm-py-e-un-nucleo-piccolo-con-plugin-accesi-da-un-file.md): si tiene l'elenco di `integrazioni.toml`, e gli entry point restano un'evoluzione futura, in cui partono solo i plugin nominati nell'elenco. La decisione qui sopra resta com'è; sulla scoperta dei plugin e su pluggy vale ADR-0193.
