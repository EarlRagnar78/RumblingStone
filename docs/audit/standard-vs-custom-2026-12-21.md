# Standard della community o soluzione nostra: censimento del 21/12/2026

Richiesta di Jfs (21/12): configurazione, progettazione e adesione dei plugin seguono le buone pratiche della
community, e in tutto il progetto dove abbiamo fatto una soluzione nostra mentre ne esisteva una già diffusa e
ben provata, si adotta lo standard. Regola già in memoria: ADR-0118 e `feedback-standard-di-fatto` (il custom
resta solo se una misura lo boccia, con il motivo nell'ADR e le fonti citate).

## 0. Cosa mi manca e cosa ho assunto

**Mancava, e ora c'è.** Jfs ha allargato la rete il 21/12 (pypistats.org, agentskills.io, peps.python.org) e le tre fonti sono state lette lo stesso giorno: scaricamenti degli ultimi 30 giorni (§2-bis), PEP 751 e la specifica delle Agent Skills.

**Resta fuori** (e perciò sta tra i limiti, non tra i fatti):
- GitHub fuori dal repo è chiuso (403): stelle, ultimi commit e issue dei progetti candidati **non** sono letti. Come misura di manutenzione ho PyPI (data della prima e dell'ultima versione, numero di rilasci, licenza, dipendenze).
- Gli scaricamenti includono CI, specchi e dipendenze transitive: dicono che un pacchetto è diffuso, non che qualcuno lo sceglie. `jsonschema` e `pluggy` hanno cifre alte anche perché li porta `pytest`, `mcp` o altri.
- Non ho eseguito esperimenti di sostituzione: tutte le colonne «costo» e «rischio» sono stime dal codice letto.

**Ho assunto** che: il DM esegue gli strumenti offline con un bundle di wheel (ADR-0037, ADR-0116,
`bundle_offline.py`); le eccezioni alla sola libreria standard sono state allargate da Jfs il 27/11 («tutte le
librerie standard di fatto»); il thread UX (plugin di `dm.py`, R-234…R-241, ADR-0181) è un caso già deciso e non
si tocca.

## 1. Fase di audit: cosa c'è e cosa è stato misurato

`scripts/` ha 223 voci (circa 85.500 righe Python in `scripts/*.py`, più 10.500 in `dmcore`), 302 file di test, un
`ci.yml` di 1.116 righe e altri 11 workflow (2.796 righe in tutto), 14 agenti e hook su sei eventi in
`.claude/settings.json`. 167 script hanno ognuno il suo `argparse`; 63 chiamano `subprocess`; nessuno importa
`logging` (49 `print` in `dm.py`). Dipendenze: `requirements.txt` con soglie `>=` (nessun lockfile con hash),
Dependabot per pip, Actions e Docker.

Già sullo standard (non si tocca): `ruff`, `pytest` + `xdist`, `uv` in CI (ADR-0099), `typst` e `pdfimpose` da
PyPI (ADR-0116), `simpleeval` (ADR-0112 I1), `scikit-learn`/`scipy` per le metriche (`eval_metriche.py`),
`bm25s`/`sentence-transformers`/`mapie` in `colloca_ml.py`, `pre-commit` come esecutore (ADR-0143), Dependabot,
`graphlib` della libreria standard per il DAG del piano, il formato UVTT per le mappe, LanguageTool per la
lingua, Keep a Changelog per il CHANGELOG. Il thread UX adotta pluggy (ADR-0181).

## 2. Il censimento

**Correzione dopo la prima stesura.** La regola 2 della memoria storica dice di controllare prima se una decisione più
recente c'è già. Rileggendo `plans/adr/` ho trovato tre scelte che il mio primo giro non aveva visto: ADR-0191
(rilascio), ADR-0137 (Lychee) e ADR-0084 con R-282 (`hypothesis`). Le righe 6, 8 e 11 sono corrette di conseguenza.
Se ne esistono altre sulle righe che restano, il confronto con `memoria_storica.py` per ogni nodo è il primo
passo di ciascuno.

Legenda verdetto: **SOSTITUIRE** (standard maturo, costo basso, misura già facile), **MISURARE** (lo standard
esiste ma costo/beneficio non è dimostrato: serve un confronto prima/dopo), **TENERE** (il motivo è scritto e
verificabile). «Righe» è il conto del file oggi.

| # | Componente (righe) | Che cosa fa in casa | Standard equivalente (fonte) | Costo migrazione · rischio | Verdetto |
|---|---|---|---|---|---|
| 1 | `dmcore/config.py::_parse_kv` (65) e `suggest_map.py::parse_yaml_doc` (162) | Due parser YAML «a sottoinsieme» scritti a mano | **PyYAML** `safe_load` (PyPI: MIT, dal 2011, 42 rilasci, ultima 2026-12-15). Già nei requisiti e importato da 21 script; `validate_skills.py` lo usa per le skill | basso · basso (`group.yaml` e i template di mappa sono piccoli, i test d'invarianza li hanno) | **SOSTITUIRE** |
| 2 | `tools_manifest.py::validate` (575 il file) | Valida il manifest con controlli scritti a mano campo per campo, usando lo schema solo per gli enum | **JSON Schema** con `fastjsonschema` (PyPI: BSD-3, dal 2016, ultima 2026-11-01), già adottato da ADR-0112 I2; l'alternativa di riferimento è `jsonschema` (MIT, dal 2012, 109 rilasci) | basso · basso: i controlli semantici (il `use_case` è una domanda) restano codice | **SOSTITUIRE** (un solo validatore in tutto il repo, non un terzo) |
| 3 | `mcp_server.py` (437) | Server MCP su stdio con JSON-RPC a mano: `initialize`, `tools/list`, `tools/call`, `ping` | SDK ufficiale `mcp` (PyPI: MIT, dal 2024-11, 74 rilasci, 2.4.0 del 2026-12-18; Python ≥3.11). Ricerca web: dalla 2.x è la stabile, le API della 1.x cambiano | medio · **medio**: dipende da 14 pacchetti, fra cui `pydantic` (binario compilato), `starlette`, `uvicorn`, `httpx2`, `pyjwt[crypto]` (letto da PyPI il 21/12). ADR-0181 ha già scartato FastAPI proprio per pydantic-core | **MISURARE**: usare l'SDK come **client di conformità nei test** (dipendenza solo di sviluppo) e tenere il server a libreria standard finché la misura del bundle non lo giustifica. È una scelta vera: card |
| 4 | Plugin di `dm.py` (R-236, ADR-0181) | pluggy copiato in `_vendor`, plugin caricati da un elenco in `integrazioni.toml`, **non** dagli entry point | pluggy (PyPI: MIT, dal 2015, 1.7.0 del 2026-10-15) con entry point `importlib.metadata`: è la prassi di pytest e di tox; ADR-0181 lo riconosce («1400+ plugin pytest») | già deciso: una sola divergenza, il caricamento | **caso già deciso, confermato da Jfs il 21/12** sulla card: si tiene l'elenco e si adotta il resto della prassi; gli entry point restano come evoluzione futura, con allowlist. L'ADR-0181 la registra nella #1003 |
| 5 | `lavoro_in_corso.py` (718), `piano_corse.py` (449), `rami_git.py` (112), `milestone_pr.py` (280), `distribuzione_allinea.py`, `sveglia_coordinatore.py`, altri 5: accesso a GitHub | `urllib` a mano in un file, `gh api` in altri: ogni script ha il suo modo di chiamare, paginare e gestire gli errori | `gh` (la CLI ufficiale, già l'unica via in questa sessione) dietro un solo helper; `PyGithub` (PyPI: **LGPL**, 2.11.0) sarebbe una dipendenza con licenza copyleft | medio · basso | **SOSTITUIRE** con un solo helper `gh api` in `dmcore/gitio.py` (c'è già); prima si conta quanti punti di chiamata ci sono |
| 6 | `release_plan.py` (257), `release_notes.py` (87), `release.yml` (244) | Versione e note dalla sezione `## [X.Y.Z]` del CHANGELOG; tag sul primo commit con quella versione. Ripresi da un progetto dello stesso autore | `release-please` (Google), `changesets`, `python-semantic-release` (PyPI: MIT, 10.7.0), `git-cliff` | alto: i messaggi di commit non sono Conventional Commits e il CHANGELOG è scritto a mano | **TENERE, già deciso**: ADR-0191 (accettata il 20/12 su scelta di Jfs) ha messo a confronto release-please e changesets e li ha scartati con il motivo scritto. Non si riapre senza un fatto nuovo |
| 7 | `gate_locale.py` (183) | Legge i `run:` del job `validate` di `ci.yml` e li esegue in locale | `act` (esegue i workflow in locale, richiede Docker) o i soli hook di `pre-commit` | medio · medio | **TENERE**: legge il file vero della CI, quindi non si scosta (ADR-0143, misura: 7 rossi su 12 presi in 45 s). L'esecutore è già `pre-commit` |
| 8 | `validate_docs.py` (970) | Verifica che i percorsi citati nei documenti esistano, i numeri degli ADR, gli alberi | `lychee` (verifica i link, anche file locali con `--offline`; fonte: pagina del progetto letta in ricerca). Binario Rust, non su PyPI | medio · medio | **TENERE, già deciso**: Jfs ha stabilito che Lychee entra «solo se il DM la chiede» (ADR-0137 e MS-0166). Il resto di `validate_docs` (ADR, alberi) non ha equivalente |
| 9 | ADR: numerazione e prenotazione (`adr-prenotati.json`, `--prossimo-adr`) | Numeri progressivi con prenotazione a mano; MS-0401 registra ADR-0180 preso da due rami | MADR e adr-tools usano numeri progressivi; **log4brains** ha cambiato il nome file in `YYYYMMDD-nome` «per evitare i conflitti nei merge di Git» (fonte letta) | alto se si rinumera il passato (185 file citati ovunque), basso solo per i nuovi | **MISURARE**: contare le collisioni vere nel log; l'opzione «data per i nuovi ADR» è una scelta vera, card |
| 10 | `requirements*.txt` con `>=`, `LIBRERIE.toml`, `bundle_offline.py` (159) | Pin a soglia, sha256 delle librerie portate dentro, bundle di wheel | `uv` è già in CI (0.14.0 su PyPI; la CI è fissata a 0.11.32); lockfile con hash | medio · basso | **MISURARE**: lo standard dei lockfile è `pylock.toml` della PEP 751 (letta il 21/12: il file deve chiamarsi `pylock.toml` o `pylock.<nome>.toml`, formato TOML, hash dei file con almeno un algoritmo sicuro, sha256 consigliato; cita fra gli ispiratori PDM, Poetry e uv). Da provare: `uv` che lo produce, contro il bundle attuale |
| 11 | Test dei parser e delle formule | Mutazioni «per convenzione» e test su input fissi; PRATICHE ammette il buco «proprietà e fuzz sui parser: 3 file su 87» | `mutmut` (PyPI: BSD-3, 3.10.0, 2026-12-02) per le mutazioni; `hypothesis` (MPL-2.0, 6.177.1, 2026-12-17) per le proprietà | basso · basso (solo sviluppo) | **SOSTITUIRE** le mutazioni a mano con `mutmut` su formule e parser. `hypothesis` **ha già un nodo**: R-282 (e ADR-0084 lo aveva misurato per le mappe: stessi 3 mutanti su 4 di un generatore a seme fisso, quindi fuori lì): non lo duplico |
| 12 | `validate_skills.py` e `build/sync/compress_skills` | Controllo delle skill contro il formato Agent Skills | `skills-ref` (PyPI 0.1.1, Apache-2.0, **2 rilasci in tutto**, gennaio 2026). La ricerca dice che la specifica lo propone come validatore, e un porting lo definisce «reference implementation meant for demonstration and tooling» | basso · basso | **MISURARE**: aggiungerlo come controllo in più, non bloccante. La specifica (letta il 21/12) chiede `name` (≤64, minuscole, numeri e trattini) e `description` (≤1024), più `license`, `compatibility` (≤500), `metadata`, `allowed-tools`, e le cartelle `scripts/`, `references/`, `assets/`; `skills-ref validate` controlla frontmatter e nomi. Non sostituisce: il nostro valida anche i `references/` e il canone. Da misurare: se il nostro tetto di `compatibility` e i campi opzionali coincidono |
| 13 | `kaggle_attesa.py` (397), `gpu_orchestra.py` (766), `comfyui_batch.py`, `distribuzione_allinea.py`: attese e ripetizioni | `time.sleep` e backoff scritti in ciascuno | `tenacity` (PyPI: Apache-2.0, 9.2.1, ultima 2026-10-07); `backoff` è fermo dal 2022 | basso · basso | **TENERE** `kaggle_attesa` (l'intervallo viene dai tempi misurati, non da un backoff); **MISURARE** il resto: sono pochi `sleep` |
| 14 | `contatore_token.py` (933) | Consumo e finestre a partire dagli istantanee di `get_session` e dall'evento `rate_limit_event` | `ccusage` (npm): legge solo i JSONL locali di Claude Code (ricerca web) | n/d | **TENERE**: l'ingresso è diverso (il coordinatore non ha i log locali dei thread). Il pacchetto PyPI di nome `ccusage` è un altro progetto: non è questo |
| 15 | `memoria_storica.py` (489), `memoria_custode.py` (1.151), `memoria_coda.py` (241), `memoria.py` | Memoria del progetto a tre livelli, con cancello di merge | Nessuno standard: è la memoria del lavoro con l'IA, specifica del progetto | n/d | **TENERE** la struttura. **MISURARE** solo la ricerca per parole, che può usare `bm25s` (già nei requisiti) o SQLite FTS5 |
| 16 | `piano_ripresa.py` (2.769), `sveglia_coordinatore.py` (2.744), `instradamento_agenti.py` (1.194), `colloca_ml.py`, `catena_agenti.py`: orchestrazione | Registro dei nodi in Markdown, DAG, sveglia dei thread, instradamento | Per il DAG: `graphlib` della libreria standard, **già usato**. Per il resto la piattaforma (sub-issues di GitHub, Projects, auto-merge) e altri tracker | **alto** · alto | **MISURARE come ricerca**: è la superficie propria più grande (circa 8.500 righe). **Non ho letto** cosa copre oggi GitHub: limite dichiarato, nodo di ricerca |
| 17 | `render_map_svg.py` (2.117), `compile_map_json.py` (800), `export_uvtt.py` (301), `import_watabou.py` | Pipeline mappe: contratto JSON nostro, render a pergamena, export UVTT | UVTT è già il formato di scambio della community; il render artistico è il prodotto | n/d | **TENERE** (la #998, R-299, studia lo standard della pipeline di mappe e immagini: non duplico) |
| 18 | `export_booklet_typst.py` (1.633), `build_booklet_html.py` (1.014) | Generazione dei booklet | Il compilatore è già lo standard (`typst`); il layout è il prodotto | n/d | **TENERE** |
| 19 | `dm.py` (986) e 167 `argparse` | CLI a sottocomandi | `click` (PyPI: BSD-3, 8.5.1) e `typer` (MIT, 0.29.5) | **molto alto** · medio | **TENERE**: `argparse` è già lo standard della libreria; il thread UX sta già rifacendo il registro dei comandi |
| 20 | Nessun `logging` (49 `print` in `dm.py`) | stdout per i dati, stderr per i messaggi (PRATICHE §2) | `logging` della libreria standard; `structlog` (PyPI 26.1.0) | basso · basso | **TENERE**: il confine stdout/stderr è già la prassi per strumenti a riga di comando non servizi |
| 21 | Segreti nel repo pubblico | Nessuna scansione in CI | La protezione dei push contro i segreti è attiva per default sui repo pubblici (documentazione GitHub letta) | nullo | **nessun codice nostro** da scrivere; `gitleaks` non è su PyPI e non lo adotto |
| 22 | `ambiente.py` (445), `binari.py` (628), `avvia_languagetool.sh` | Installazione con registro e rollback | Il dev container o `uv`; ADR-0113 provò `mise` e fu superata da PyPI | medio · medio | **MISURARE** soltanto se un thread ne ha bisogno: nessun difetto misurato oggi |
| 23 | `.claude/settings.json` e hook | Hook di Claude Code (PreToolUse, Stop, …) | È il meccanismo ufficiale | n/d | **TENERE** |
| 24 | Dependabot e i 12 workflow | Aggiornamenti e CI | Dependabot è lo standard di GitHub | n/d | **TENERE** |

## 2-bis. Adozione: scaricamenti da PyPI negli ultimi 30 giorni (pypistats.org, 21/12/2026)

| Pacchetto | Scaricamenti | Nota |
|---|---|---|
| pyyaml | 1.455 miliardi | già nei requisiti |
| pluggy | 1.349 miliardi | lo porta anche pytest |
| click | 1.148 miliardi | contro `typer` 324 milioni |
| jsonschema | 748 milioni | 5,6 volte `fastjsonschema` (133 milioni); lo porta anche `mcp` |
| tenacity | 433 milioni | |
| mcp | 389 milioni | SDK ufficiale |
| networkx | 310 milioni | |
| pre-commit | 153 milioni | |
| hypothesis | 83,7 milioni | |
| simpleeval | 12,6 milioni | già portato dentro il repo |
| mutmut | 10,5 milioni | |
| bm25s | 1,85 milioni | già nei requisiti |
| python-semantic-release | 1,85 milioni | |
| skills-ref | 0,50 milioni | 2 rilasci in tutto: giovane |
| git-cliff | 0,42 milioni | |

Letture: `mutmut` ha un'adozione un ordine di grandezza sotto `hypothesis` ma è lo strumento più usato per le mutazioni in Python fra quelli provati qui. Per il validatore di schema `jsonschema` è molto più diffuso di `fastjsonschema`, ma ADR-0112 I2 ha scelto il secondo con una misura (492 difetti su 503, binario non necessario): la regola chiede di battere lo standard con una misura, e quella c'è. Si tiene `fastjsonschema`.

## 3. Come leggere la classifica

**Sostituire (4 interventi piccoli, basso rischio):** i due parser YAML a mano (1), il validatore del manifest (2),
l'accesso a GitHub dietro un solo helper (5), le mutazioni con `mutmut` (11).

**Misurare (la maggior parte del valore dubbio):** l'SDK MCP (3), la
numerazione degli ADR (9), il lockfile (10), `skills-ref` (12), la ricerca nella memoria (15) e la ricerca sulla
superficie di orchestrazione (16).

**Tenere (con motivo):** il rilascio (ADR-0191), il controllo dei link (ADR-0137), `gate_locale`, `contatore_token`, la memoria, le pipeline di mappe e booklet, `argparse`,
`print` e hook. Per ognuno la ragione non è «l'abbiamo fatto noi», è un fatto verificabile: l'ingresso è diverso, il
prodotto è il layout, o la libreria standard è già lo standard.

**Avvertenza onesta.** Le righe di una sostituzione sono poche (parser, validatore, helper: meno di 700 righe in
tutto); il grosso del codice proprio (orchestrazione, memoria, mappe, booklet) è specifico del progetto e non ha un
equivalente della community. Non prometto che l'adozione dello standard riduca il debito di manutenzione di più di
qualche punto percentuale. L'unica voce davvero costosa è (16), e su quella non ho ancora una misura.

## 4. Fase di sviluppo: nodi proposti

Padre nell'ondata B (Piattaforma). Ogni figlio ha la sua misura prima/dopo. I numeri sono provvisori: il piano
sul main può averne di nuovi (R-299 è della #998). Le catene sono quelle di `GUIDA-COORDINATORE.md`.

| Nodo | Titolo | Catena | Dip | Milestone proposta |
|---|---|---|---|---|
| R-300 | Standard della community al posto del fatto in casa: censimento e sostituzioni (padre) | `piattaforma` → `autore-documenti` | — | continuo |
| R-301 | PyYAML al posto dei due parser YAML a mano | `sviluppatore` → `autore-documenti` | — | v1.5.0 |
| R-302 | Il manifest dei tool si valida con lo schema (fastjsonschema), restano a mano solo i controlli semantici | `integratore-dm` → `autore-documenti` | — | v1.5.0 |
| R-303 | Un solo helper per GitHub (`gh api`) negli undici script che chiamano GitHub ognuno a modo suo | `sviluppatore` → `autore-documenti` | R-301 | v1.5.0 |
| R-304 | Mutazioni con `mutmut` su formule e parser (le proprietà con `hypothesis` sono R-282) | `sviluppatore` → `autore-documenti` | R-301, R-302 | v1.5.0 |
| R-305 | Server MCP con l'SDK ufficiale accanto a quello a mano, banco di prova in CI, testing, poi stable | `piattaforma`, `integratore-dm` | R-235 | v1.6.0 |
| R-306 | Lockfile con hash (uv) contro il bundle attuale | `piattaforma` → `autore-documenti` | — | continuo |
| R-307 | `skills-ref validate` come controllo in più, non bloccante | `piattaforma` → `autore-documenti` | — | continuo |
| R-308 | Ricerca: cosa copre oggi la piattaforma GitHub del piano, della sveglia e dell'instradamento | `piattaforma` → `autore-documenti` | — | continuo |
| R-309 | Plugin: conformare configurazione e adesione alla prassi della community (esito della card sull'elenco contro gli entry point) | `integratore-dm` → `autore-documenti` | R-236 | v1.6.0 |
| R-310 | Numerazione degli ADR: contare le collisioni vere e, se Jfs lo sceglie, il formato a data per i nuovi | `piattaforma` → `autore-documenti` | — | continuo |

## 5. Fase di validazione: quando un nodo è chiuso

1. **Invarianza**: i test già esistenti passano identici (`config.py`, `suggest_map`, `tools_manifest --check`:
   155 conformi oggi) e, dove tocca l'uscita, un banco prima/dopo sullo stesso input.
2. **Difetti presi**: per i validatori (R-302) il banco di ADR-0112 I2 (492 su 503 difetti): il nuovo non ne prende
   di meno.
3. **Peso**: il bundle offline prima e dopo (byte e numero di pacchetti): una sostituzione che aggiunge una
   dipendenza compilata va in card.
4. **Fonti**: ogni ADR di sostituzione cita le pagine lette (data, URL) e dice quali no.
5. **Solo lettura finché non c'è il via**: nessun nodo parte prima della scelta di Jfs sulle card.

## 6. Decisioni da prendere (card)

1. **Plugin, caricamento** (decisa da Jfs il 21/12): si tiene l'elenco in configurazione (ADR-0181, misurato) e si
   adotta il resto della prassi (hookspec e hookimpl con nome del progetto, controllo delle firme alla
   registrazione, test di contratto, `dm.py doctor`). Gli entry point restano come evoluzione futura da allowlist.
2. **Server MCP** (decisa a parole da Jfs il 21/12, 14:01 e 14:03Z: «misurare prima il bundle»): non si sceglie fra SDK e
   mano; si tiene il lavoro fatto, si mette l'SDK accanto e lo decide la misura. Primo giro (SDK 2.4.0): 176 tool con
   nomi e schemi identici, parità 8 su 8 chiamate (5 di sola lettura, 3 rifiuti con lo stesso codice e messaggio), avvio 0,55 s contro 0,043 s (12,8 volte; 16 nella prima misura),
   bundle di 28 ruote e 10 MB su ciascuna delle quattro piattaforme provate, 4 compilate (cffi, cryptography,
   pydantic_core, rpds_py), scarico di 4 s. Soglie e N nel nodo R-305: 10 run verdi su main in 14 giorni, non prima del
   2027-01-05. Difetto trovato: il server con SDK perde le risposte accodate se lo stdin si chiude subito, quello a mano no.
   La soglia di 3 volte sull'avvio, fissata prima di misurare, è fallita; la sostituisce una soglia assoluta di 1,5 s.
3. **Numerazione degli ADR**: continuare con numeri prenotati o passare alla data per i nuovi.

## 7. Fonti lette

- pypistats.org (API `recent`), PEP 751 (`peps.python.org/pep-0751`) e la specifica Agent Skills (`agentskills.io/specification`), tutte e tre lette il 21/12/2026 dopo che Jfs ha aperto i tre host.
- PyPI JSON API del 21/12/2026 (versione, date, licenza, dipendenze) per: mcp, pluggy, pyyaml, ruamel.yaml,
  python-frontmatter, jsonschema, fastjsonschema, tenacity, backoff, click, typer, python-semantic-release,
  git-cliff, pre-commit, hypothesis, mutmut, cosmic-ray, pygithub, kaggle, kagglehub, skypilot, networkx,
  simpleeval, structlog, nox, tox, skills-ref, mdformat, pymarkdownlnt, uv.
- Ricerche web del 21/12/2026 (risultati letti, non le pagine intere): SDK MCP Python (README v1.x e PyPI), pagina
  della specifica Agent Skills, npm `ccusage`, `release-please` e la sua Action, README di `lychee`, MADR e
  log4brains, documentazione GitHub sulla protezione dei push dai segreti.
- Codice e ADR del repo: ADR-0012, 0037, 0099, 0112, 0116, 0118, 0143, 0181; `PIANO-PRATICHE-DI-INGEGNERIA.md`;
  voci MS-0058, MS-0062, MS-0199, MS-0238, MS-0401.
