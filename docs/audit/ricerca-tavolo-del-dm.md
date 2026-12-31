# Il tavolo del DM: mappa, token, quota, iniziativa e dadi

Data: 2026-12-16 · Richiesta di Jfs del 16/12 (caricare una mappa di gioco, salvare a fine serata la posizione dei token, la quota e l'iniziativa corrente al posto delle foto, più un lanciatore di dadi con modificatori «non così iper complicato») · Estende [ADR-0181](../../plans/adr/ADR-0181-il-motore-del-dm-ha-una-porta-e-le-interfacce-sono-adattatori.md), dove Foundry VTT è l'interfaccia al tavolo e l'interfaccia locale è il ripiego.

Sola ricerca e progetto: nessun codice cambiato. Le pagine web e i repository sono stati letti il 16/12/2026 (date di push, stelle e versioni sono di quel giorno); dove una fonte non è stata letta, la tabella lo dice.

## Assunzioni e cosa manca

- Si gioca in presenza con uno schermo o un tablet del DM. Jfs ha scelto il 16/12 la pagina minimale nostra (A); la nebbia di Dungeon Revealer (A+B) si prova solo in testing e dopo che A è in stable.
- Il sistema di riferimento resta il 3.5; per il PF1e le regole dei modificatori si leggono dal suo PRD in R-275, non si assumono uguali.
- Non so se Foundry è già installato da Jfs con licenza (R-240 lo richiede per il collaudo). La ricerca vale in entrambi i casi.
- Non ho letto la specifica Universal VTT: il formato è stato misurato sui dodici `.dd2vtt` dello zip `Hammerfist_Atlante_Completo_v2.zip` (in `/mnt/project-files/`, fuori dal repo) e su `scripts/export_uvtt.py`.
- Fantasy Grounds non è stato letto: il confronto di semplicità con Foundry e Fantasy Grounds è il primo passo di R-276 e fino ad allora è dichiarato `non letto`.

## 1. Cosa abbiamo già

| Pezzo | Dove | Cosa fa oggi |
|---|---|---|
| Contratto JSON della mappa | `scripts/schemas/tactical_map.schema.json`, 12 contratti in `08_La Battaglia Di Hammerfist/Mappe/fortezza-json/` | `map_size` in colonne e righe, `units` con `at: [col, riga]` interi, `lights`, muri nelle griglie |
| Export UVTT | `scripts/export_uvtt.py` | muri, porte e luci in unità di griglia, centro cella a `+0.5` |
| Render SVG | `scripts/render_map_svg.py` | disegna la griglia: è lo sfondo naturale di una pagina di tavolo |
| Esecutore e API | R-235, R-237 (aperti) | un'unica porta sui tool del manifest (182 il 16/12), poi un'API locale |
| Interfaccia locale | R-238 (aperto) | sei schermate essenziali, solo via API |
| Stato di campagna | `campaign/state.md`, `dm.py` chiusura a domande | non conosce posizioni, quote o iniziativa: oggi stanno nelle foto |

Un limite che pesa sul progetto: il giocato vive solo sul ramo di gruppo (`campaign-group-<gruppo>`), mai su main. Lo stato salvato a fine serata ci va per la pipeline esistente; su main restano solo gli schieramenti preparati.

## 2. Le soluzioni della community, lette e misurate

Regola applicata: si parte dallo standard di fatto, una soluzione nostra entra solo se la misura boccia le altre.

| Candidato | Licenza e stato | Cosa dà | Cosa non dà | Esito |
|---|---|---|---|---|
| Foundry VTT | proprietario, 50 USD una tantum ([licenza](https://foundryvtt.com/article/license/)); si installa in locale | scene, token con `x`, `y`, `elevation` ([TokenDocument v14](https://foundryvtt.com/api/classes/foundry.documents.TokenDocument.html): `MOVEMENT_FIELDS`), combat tracker con iniziativa ([articolo](https://foundryvtt.com/article/combat/)), dadi con formule | nulla nel formato del repo; per il 3.5 il sistema è archiviato dal 2022 (ADR-0181) | **Principale al tavolo**: posizione, quota, iniziativa e dadi sono già suoi. Serve solo portarne lo stato fuori (R-277) |
| Owlbear Rodeo 2.0 | l'app è un servizio ospitato; l'SDK delle estensioni è MIT, ultimo push 2024-12-03 ([sdk](https://github.com/owlbear-rodeo/sdk)); il sorgente della 1.0 è «per uso non commerciale» e senza licenza ([legacy](https://github.com/owlbear-rodeo/owlbear-rodeo-legacy), ultimo push 2023-12-05) | estensioni con `OBR.scene.items` e metadati di scena ([API della scena](https://docs.owlbear.rodeo/extensions/apis/scene/)) | gira solo online; l'estensione va ospitata su un sito ([guida](https://docs.owlbear.rodeo/extensions/tutorial-sharing-your-extension/hosting-your-extension/)); i dati stanno sui loro server | **Scartato come base**: un ripiego che non funziona senza rete non è un ripiego. Resta un adattatore possibile, fuori dal piano |
| Dungeon Revealer | ISC, attivo (ultimo push 2026-12-10, 473 stelle, release 1.17.1), si autoospita in locale ([repo](https://github.com/dungeon-revealer/dungeon-revealer)) | mappa, nebbia, schermo dei giocatori, token con etichetta, colore e dimensione, chat con dadi | niente tracker di combattimento ([scheda di ElfHosted](https://docs.elfhosted.com/app/dungeonrevealer/)); la scheda del README dice che i token hanno etichetta, colore e dimensione (non ho letto il codice, quindi quota e iniziativa mancano «per quanto documentato»); il formato in cui salva i dati non l'ho letto | **Non adottato come base** (il nostro stato non ci starebbe), **candidato a una scelta di Jfs** se vuole nebbia e schermo ai giocatori (card) |
| MapTool (RPTools) | AGPL-3.0, Java, attivo (ultimo push 2026-12-16, 942 stelle) ([repo](https://github.com/RPTools/maptool)) | VTT desktop gratuito per giocare in presenza o a distanza: token con direzione, luce, proprietà, condizioni e pannello dell'iniziativa ([articolo di opensource.com](https://opensource.com/article/19/6/how-use-maptools)); linguaggio di macro che può chiamare funzioni REST se si abilita un permesso che le stesse impostazioni sconsigliano per macro non fidate ([preferenze](https://wiki.rptools.info/index.php/MapTool_Preferences)) | richiede una JVM e ha una sua interfaccia ricca; la licenza AGPL non permette di incorporarne il codice nei nostri moduli; il formato dei suoi file di campagna non l'ho letto | **Spunto per l'interfaccia** (pannello dell'iniziativa e stati dei token), **non componente**: aggiornato e ridotto al necessario, come chiede Jfs |
| Universal VTT (`.dd2vtt`/`.uvtt`) | formato aperto di scambio, versione `0.3` nei dodici file dello zip | muri, porte, luci, griglia, immagine | nei dodici file misurati non ci sono token, quota né iniziativa (specifica non letta) | Già coperto da `export_uvtt.py`; non è un formato di stato |
| `avrae/d20` (Python) | MIT, 1.1.2, wheel `py3-none-any` da 20 KB, ultimo rilascio 2021-07-08 ([PyPI](https://pypi.org/project/d20/)) | notazione `NdM`, `kh`/`kl`, somme, albero del tiro | dipende da `lark-parser ~=0.9.0` (pacchetto abbandonato e diverso da `lark`) e da `cachetools` | **Candidato del confronto in R-275**, con la dipendenza vecchia come punto debole |
| `rpg-dice-roller` (JS) | MIT, 5.5.4, 584 KB scompattato, dipende da `mathjs` (intervallo `^15.2.0`, ultima 15.3.0, Apache-2.0, 9,5 MB scompattato) e `random-js` ([npm](https://www.npmjs.com/package/@dice-roller/rpg-dice-roller)); push 2026-12-14 | notazione molto completa: `4d10kh2`, `!`, `cs`, `cf`, gruppi ([modificatori](https://dice-roller.github.io/documentation/guide/notation/modifiers.html)) | peso dell'albero di dipendenze per un tiro; la dimensione del bundle per il browser non è misurata | **Candidato solo se il tiro deve girare nel browser**; per un tiro lato motore è eccessivo |
| `dice` (Python) | 4.0.0, wheel `py3-none-any`, dipende da `pyparsing>=2.4.1`, campo licenza vuoto su PyPI | notazione | licenza non dichiarata | Scartato finché la licenza non è letta |

Jfs ha chiesto di riusare ciò che esiste e segue le buone pratiche invece di rifarlo. Il risultato: per ogni pezzo c'è uno standard che si usa tal quale (Foundry per il tavolo completo, UVTT per lo scambio delle mappe, `export_uvtt.py` già nostro, una libreria per i dadi se la misura la premia, file con licenza per l'audio) e solo la parte che nessuno fa nel nostro formato, cioè `stato_scena` con il suo verificatore, è scritta da noi.

La notazione di riferimento è quella che Roll20 e Foundry condividono (`NdM`, `kh`/`kl`, `+`/`-`), descritta anche dal [wiki di Roll20](https://wiki.roll20.net/Dice_Roller): il lanciatore si scrive su quel sottoinsieme, non su una sintassi inventata.

I modificatori nel 3.5 hanno una regola precisa ([SRD, «Stacking»](https://www.d20srd.org/srd/theBasics.htm)): «modifiers ... stack ... if they come from different sources and have different types (or no type at all), but do not stack if they have the same type or come from the same source ... only the best bonus and worst penalty applies. Dodge bonuses and circumstance bonuses however, do stack with one another unless otherwise specified». La voce sulla circostanza precisa che si somma anche con altre circostanze se la fonte è diversa. La regola vale anche per le penalità. Nel PF1e di norma le penalità si sommano (fonte secondaria, un thread Paizo che cita il Core Rulebook p. 13; il PRD non era raggiungibile): non è la stessa regola. Per questo il lanciatore, per difetto, somma in chiaro i modificatori con la loro etichetta, che è la forma semplice che Jfs chiede, e applica la regola dei tipi solo se il sistema la dichiara.

L'iniziativa nel 3.5 ([SRD](https://www.d20srd.org/srd/combat/initiative.htm)): tiro di Destrezza con il suo modificatore; a parità agisce chi ha il modificatore totale più alto, e se ancora pari si ritira. Il round di sorpresa esiste solo se alcuni ma non tutti sono consapevoli degli avversari: chi non lo è non agisce e resta impreparato. Il punteggio si conserva per tutto lo scontro anche se non si può agire. Un tracker che ordina solo per risultato sbaglia le parità.

## 3. Raccomandazione

Tre pezzi, nell'ordine in cui conviene farli.

1. **Un dato nostro, `stato_scena`.** Un file JSON per momento (`schieramento_iniziale`, `ondata_2`, fine serata): mappa di riferimento, fase, token con `id`, nome, fazione, cella `[col, riga]` intera con origine in alto a sinistra (come `at` del contratto), e campi facoltativi `quota_m`, `iniziativa`, `condizioni`, `round`. Un verificatore lo controlla contro il contratto della mappa: cella dentro la mappa, non dentro un muro, nessuna sovrapposizione, accesso raggiungibile, cella quadrata entro il 2% (il thread ARC-08 ha misurato 30 mappe su 34 dell'atlante Hammerfist fuori soglia, nel suo resoconto del 16/12 e non ancora nel repo: R-274 rifà la misura). Lo stesso verificatore serve ad ARC-08 (R-267), che lo chiamerà invece di scriverne uno.
2. **Foundry resta il tavolo, e il suo stato esce.** Dentro Foundry posizione, quota, iniziativa e dadi sono già nativi e non si riscrivono. Il modulo di R-240 importa la scena; R-277 aggiunge il verso opposto: a fine serata un gesto salva lo stato di Foundry nel formato `stato_scena`, così le foto non servono più e lo stato entra nel repo come ogni altro dato.
3. **Un tavolo minimale nel ripiego locale.** Una pagina dell'interfaccia di R-238: legge il contratto della mappa, disegna la griglia (lo SVG che già produciamo), lascia trascinare i token con aggancio alla cella, accetta quota e iniziativa, ordina l'iniziativa con la regola 3.5 e salva il file. Niente nebbia, niente schermo dei giocatori, niente tracker di combattimento completo (fuori ambito, come già dichiarato in ADR-0181). Il lanciatore di dadi è un tool del manifest (R-275), quindi compare anche qui senza codice di interfaccia.

4. **Un'integrazione audio locale** (sezione 6): musica di fondo per serata, playlist e scaletta di effetti da file con licenza nota, e effetti che partono quando un token entra in un'area, calcolati dal confronto fra due `stato_scena` successivi.

Cosa si scarta e perché, in una riga: costruire un'app web completa con trascinamento, nebbia e schermo ai giocatori («Strada A» del messaggio di Jfs) rifa Dungeon Revealer e Foundry; l'adattatore Owlbear non gira senza rete.

## 4. I nodi

| Nodo | Cosa | Dipende da |
|---|---|---|
| R-274 | `stato_scena`: schema e verificatore | nessuno |
| R-275 | Lanciatore di dadi, tool del manifest | R-235 |
| R-276 | Il tavolo nel ripiego locale, con la misura dei passi contro Foundry e Fantasy Grounds | R-238, R-274, R-275, R-278 |
| R-277 | Foundry ⇄ `stato_scena` | R-240, R-274 |
| R-278 | Caricare una mappa esterna (UVTT o immagine con griglia) nel contratto | R-274 |
| R-279 | Audio locale: libreria con licenze, scaletta di serata | R-238 |
| R-280 | Audio da eventi: un token entra in un'area | R-274, R-276, R-279 |
| R-281 | Prova A+B con Dungeon Revealer, solo in testing e dopo che R-276 è in stable | R-276 |
| R-282 | Prova di `hypothesis` sui verificatori nuovi (priorità bassa) | R-274 |
| R-283 | Prova di `playwright-python` sulla pagina del tavolo (priorità bassa) | R-276 |
| R-284 | Prova di `python-slugify` al posto delle cinque `slug` (priorità bassa) | nessuno |
| R-285 | Prova di `bandit` sul server locale (priorità bassa) | R-235 |

Milestone v1.6.0 per tutti, con `Padre: R-234`. R-274 può partire subito perché non tocca il motore, e il thread ARC-08 lo usa per le sue griglie. Il numero iniziale (R-270..R-273) era già prenotato da ARC-08: i nodi sono stati rinumerati.

## 5. Piano in tre fasi

**Audit.** Fatto qui: stato dei candidati, licenze e date, regole 3.5 su modificatori e iniziativa, formato delle coordinate. Da leggere nei nodi, prima di scrivere codice: la specifica Universal VTT (R-274), il modello dati di `Combat` e `Combatant` di Foundry e il sistema di coordinate di `Scene` con il suo padding (R-277), la regola dei modificatori nel PRD del PF1e (R-275).

**Realizzazione.** R-274, poi R-275 e R-278 in parallelo, poi R-276, R-277 e l'audio (R-279, R-280) quando le loro dipendenze sono su main. Ogni nodo ha i suoi criteri con comando nel piano master.

**Validazione.** Prove automatiche per tutto ciò che non gira dentro Foundry (schema, verificatore, dadi con seme, distribuzione, stacking, pagina locale con risposte registrate); la semplicità si misura in passi, contro Foundry e Fantasy Grounds, con una prova registrata; per il lato Foundry un esperimento dichiarato `non verificabile:` in CI e verificato da Jfs nel collaudo di R-241, con una serata in cui lo stato salvato sostituisce le foto.

## 6. L'audio: playlist, effetti, eventi dai token, YouTube

Richiesta di Jfs: musica di fondo per serata, playlist ed effetti da scaletta o da eventi dati dallo spostamento dei token in certe aree, come l'app Pocket Bard, più la possibilità di suonare musica in streaming da YouTube come fa NewPipe, tutto come plugin locale del DM.

| Candidato | Licenza e stato | Cosa dà | Esito |
|---|---|---|---|
| Foundry, Playlists e Ambient Sounds | proprietario | playlist con volume ambiente; suoni a raggio che si sentono quando un token controllato da un giocatore entra nell'area, con attenuazione e muri ([Ambient Sounds](https://foundryvtt.com/article/ambient-sound/), [Playlists](https://foundryvtt.com/article/playlists/)); moduli come Audio Console esistono nel catalogo, non letti | Dentro Foundry non si riscrive niente; la nostra scaletta si mappa sulle sue playlist |
| Pocket Bard | app proprietaria per iOS, Android e desktop, con [termini propri](https://www.pocketbard.app/terms-of-service.html); funzioni e prezzi non letti | il modello d'uso che Jfs cita: musica adattiva e effetti già pronti | Riferimento di semplicità, non componente |
| Elemento audio del browser; `howler.js` | howler MIT, ultimo push 2025-11-23, 25490 stelle ([repo](https://github.com/goldfire/howler.js)) | riproduzione, volume, dissolvenza, loop | L'elemento nativo basta per iniziare; howler solo se la misura lo giustifica |
| File con licenza nota | Freesound, archive.org, raccolte CC0 e CC-BY (non lette una per una) | una libreria locale legale, con attribuzione dove richiesta | Il registro delle licenze è obbligatorio e un file senza licenza è rifiutato |
| YouTube, player incorporato | [Developer Policies](https://developers.google.com/youtube/terms/developer-policies), lette il 16/12 | il player ufficiale, visibile nella pagina | Ammesso solo se resta visibile; non serve a una musica di fondo discreta |
| YouTube, estrazione dell'audio (stile NewPipe) | NewPipe è GPL-3.0, attivo (push 2026-12-15, 41459 stelle); `yt-dlp` è Unlicense, attivo (push 2026-12-14) ([NewPipe](https://github.com/TeamNewPipe/NewPipe), [yt-dlp](https://github.com/yt-dlp/yt-dlp)) | scaricano o estraggono lo stream senza il player ufficiale | **Non si integra** nel repo: le Developer Policies vietano di «download, import, backup, cache, or store copies of YouTube audiovisual content» senza approvazione scritta, di rendere il contenuto disponibile offline, di «promote separately the audio or video components» e di creare funzioni che suonano da un «background player, meaning a player that is not displayed in the page»; le Developer Policies valgono per chi usa le API, e non ho letto i Termini di servizio di YouTube per l'uso senza API, ma NewPipe e `yt-dlp` non passano dal canale ufficiale |

Jfs ha indicato [awesome-music](https://github.com/noteflakes/awesome-music) come fonte (letta il 16/12). È una lista di strumenti per fare e annotare musica (editor, MIDI, notazione, live coding), non per riprodurla a un tavolo. Per la riproduzione ne esce un solo nome utile, `howler.js`, che avevamo già; `PortAudio` è di basso livello e `audio.js` è un involucro per l'elemento audio dei vecchi browser. Niente di più entra: aggiungere librerie di sintesi o di notazione farebbe crescere il repo senza servire a una scaletta di tracce.

In breve: l'audio locale con file di licenza nota si fa e segue la prassi della community; lo streaming da YouTube dentro il nostro strumento, come lo fa NewPipe, no, perché estrarre l'audio o suonarlo da un lettore nascosto è esattamente ciò che le regole di YouTube vietano e un repo pubblico non deve portarlo. Un'alternativa onesta è un link che apre il lettore ufficiale di YouTube in una finestra visibile: funziona, ma è una finestra in più e non parte da sola. Il perimetro di YouTube lo ha deciso Jfs il 16/12 (sezione 9).

L'evento «token entra in un'area» non ha bisogno di un secondo tracciamento: le aree sono le `regions` del contratto della mappa, la posizione dei token è in `stato_scena`, e l'evento è la differenza fra due stati successivi (R-280).

## 7. Dalla lista best-of: cose utili anche in altri ambiti del repo

[best-of](https://github.com/best-of-lists/best-of) è un elenco di liste ordinate per punteggio di qualità (lette il 16/12: best-of-python, best-of-python-dev, best-of-web-python e best-of-mkdocs sono le pertinenti; molte righe portano il marcatore di lista non aggiornata, quindi i punteggi sono un'indicazione e non una misura nostra). Confrontata con `requirements-dev.txt` e con i `scripts/`, la lista conferma ciò che il repo ha già (ruff, pytest, pytest-xdist, pip-audit, rich, jsonschema, pydantic) e indica poche cose che mancano. Nessuna è adottata qui: ciascuna è una proposta da misurare in un nodo suo.

| Proposta | Licenza (dalla lista) | Perché potrebbe servire | Cosa verificare prima |
|---|---|---|---|
| `hypothesis` (test basati su proprietà, punteggio 33) | MPL-2.0 | I verificatori nuovi (`stato_scena`, dadi, formule) hanno invarianti naturali: una cella valida resta valida dopo il salvataggio, la somma dei dadi sta fra minimo e massimo. Oggi nessun test del repo la usa (0 file) | La licenza MPL-2.0 è compatibile con il pacchetto; il tempo aggiunto alla CI |
| `playwright-python` (punteggio 34) | Apache-2 | Provare la pagina del tavolo (R-276) in un browser vero invece di sole richieste HTTP; l'ambiente di lavoro ha già Chromium e Playwright | Se `pytest` con richieste HTTP basta; il peso in CI; non è in `requirements-dev.txt` |
| `python-slugify` (punteggio 32) | MIT | Il repo ha 5 funzioni `slug` in `scripts/` (conteggio del 16/12 con `grep`): ADR-0111 le conta come duplicazione | Da quali dipendenze arriva la trasliterazione e con che licenza (non letto): se è GPL, non entra |
| `bandit` (punteggio 30) | Apache-2 | Controllo di sicurezza sul codice Python, utile all'esecutore e al server locale (R-235, R-237) | Che cosa dicono già le regole di `ruff` selezionate in `ruff.toml` |

Il 16/12 il coordinatore ha deciso di misurarle tutte e quattro, in coda ai nodi del tavolo (R-282..R-285): ognuna si adotta solo se la misura contro lo stato attuale lo giustifica, altrimenti il nodo chiude con `Decisione: non adottata`. Sulla licenza di `python-slugify` (letta il 16/12): MIT, con dipendenza per difetto `text-unidecode` 1.3, «GPL o GPLv2+, oppure Artistic License» a scelta, quindi non solo GPL; la dipendenza facoltativa `Unidecode` è solo GPL e non entra. Il nodo R-284 non si chiude per la licenza.

Scartate dopo la lettura, con il motivo: `mkdocs-material` (la documentazione è già in markdown con il suo validatore, e un generatore di sito è un peso in più), `pylint` e le sue estensioni (GPL), `pydantic` per gli schemi del manifest (già bocciato in ADR-0112 per il pacchetto compilato). Registrate come idee senza nodo: se Jfs ne vuole una, si apre il nodo con la sua misura.

## 8. Da rivedere se

- Jfs vuole nebbia di guerra e schermo ai giocatori sul ripiego: è R-281, in testing, dopo che il tavolo A è in stable e con un esperimento sul formato di Dungeon Revealer, prima di scrivere nulla.
- Il confronto di R-275 premia `rpg-dice-roller` perché il tiro deve girare nel browser.
- Foundry non è disponibile o non è comprato: R-277 resta fermo e il ripiego locale diventa l'unico tavolo, con i limiti detti sopra.
- YouTube cambia le sue regole o concede un'approvazione scritta: si riapre la sezione 6.

## 9. Scelte di Jfs

Il perimetro del ripiego è deciso il 16/12: pagina minimale nostra, A+B solo in testing e dopo A stabile. Il perimetro di YouTube è deciso il 16/12: solo file con licenza e un link; il lettore incorporato entra solo se resta piccolo e non fa crescere il repo, e per ora YouTube resta fuori. Jfs ha chiesto di usare le soluzioni minime delle liste awesome che risolvono il problema (sezioni 6 e 7).

## 10. Il lettore audio e video (richiesta di Jfs del 16/12, dopo la ricerca)

Jfs chiede un plugin integrato per riprodurre audio e video e fare streaming, citando VLC «customizzato». Letto il 20/12: `python-vlc` 3.0.21203 è LGPL-2.1+ (PyPI, caricato il 2024-10-07) ed è un legame verso VLC, che va installato a parte; `python-mpv` 1.0.8 è GPL-2.0+ o LGPL-2.1+ (PyPI, 2025-04-25); `mpv` è GPL-2.0+ per difetto e LGPL-2.1+ se compilato con `-Dgpl=false` ([README](https://github.com/mpv-player/mpv)). Nel repo non entrano né binari né sorgenti di questi lettori: al più una dipendenza facoltativa dichiarata. Lo standard di partenza resta l'elemento audio e video del browser, che R-279 usa già e non aggiunge peso. Un VLC «customizzato» sarebbe un lettore nostro da mantenere: va contro «senza creare un mostro». Il confronto sugli stessi file è il nodo R-294.

Jfs ha risposto il 20/12: per ora solo i flussi in ingresso, cioè suonare un flusso di rete con licenza (una radio che lo permette). Chiede di valutare anche che VLC e le sue librerie possano già fare streaming e che QUIC possa velocizzare il tutto, con il solo browser lato client, se ha senso e se è la direzione della community. Letto il 20/12: la guida di VLC allo streaming esiste ma la pagina principale è del 2002-2006, con la versione nuova ancora in lavorazione ([wiki VideoLAN](https://wiki.videolan.org/Documentation:Streaming_HowTo/)); la trasmissione ai giocatori resta fuori, come lo schermo dei giocatori in R-281. WebTransport, il pezzo del browser che usa QUIC, è Baseline 2026 dal marzo 2026 e richiede un contesto sicuro, cioè HTTPS ([MDN](https://developer.mozilla.org/en-US/docs/Web/API/WebTransport_API)). Quel che MDN non dice, e quindi resta da misurare in R-294: se per suonare un flusso in ingresso su un tavolo locale serva qualcosa più dell'elemento audio su HTTP. L'ipotesi di partenza è di no, perché QUIC aiuta a spedire dati da un server verso il browser e qui il server è il portatile del DM; la ipotesi si controlla, non si afferma. Il 20/12 Jfs ha chiesto di misurare quanto costa lo streaming su QUIC e WebTransport con i pezzi che usa la community. Letto su PyPI e nel README di `aioquic`: BSD-3-Clause, 1.10.0 del 19/12/2026, stack QUIC e HTTP/3 in Python, WebTransport dichiarato sperimentale, dipendenze `cryptography`, `pyopenssl`, `pylsqpack` e `certifi`. È il candidato lato server del confronto in R-294, con l'elemento audio su HTTP semplice come riferimento.

Documentazione da aggiornare: `plans/PIANO-RIPRESA-ORCHESTRATA.md` (nodi R-274..R-277), `plans/CHANGELOG.md`, `plans/MEMORIA-STORICA.md` (voce nuova), `docs/INDEX.md`, `docs/reference/RIFERIMENTO-MAPPE.md` (`stato_scena`, quando R-274 è su main), `scripts/tools.manifest.json` (tool dei dadi, con R-275), e la guida sulle integrazioni (`integrazioni.toml`) quando arriva l'audio (R-279).
