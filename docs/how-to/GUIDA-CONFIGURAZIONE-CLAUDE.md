# Configurazione di Claude Code nel repo: scelte e ritorno indietro

Questa guida raccoglie le scelte fatte il 2026-11-19 sulla configurazione di
Claude Code per RumblingStone. Per ognuna dice che cosa cambia, con quale
misura è entrata e come si torna indietro, tutta o in parte. Le decisioni
complete stanno negli ADR citati; la storia, nelle voci della memoria storica
(`python3 scripts/memoria_storica.py --adr 140`, `--adr 141`, `--adr 142`,
`--adr 143`, `--adr 146`, `--adr 149`, `--adr 153`, `--adr 158`, `--adr 159`).

## 1. La catena: come la configurazione arriva a una sessione

Nei thread del progetto Claude parte nella cartella che contiene il clone
(`/home/user`), non nel repo. La configurazione del repo ci arriva così:

1. lo script d'avvio dell'ambiente cloud `RumblingStone-corpus` lancia
   `RumblingStone/scripts/claude-progetto.sh "$PWD"`;
2. lo script scrive in `/home/user` un `CLAUDE.md` corto, una copia di
   `.claude/settings.json` (hook a percorso assoluto, regole `Read` ancorate
   con il nome del repo davanti) e `.mcp.json`;
3. lo stesso script scrive anche a livello utente: `~/.claude/settings.json`
   (hook a percorso assoluto, `enabledPlugins`, regole `Read` ancorate rese
   assolute con `//`), la sola voce `rumblingstone-tools` in `~/.claude.json`,
   e costruisce le skill del repo in `~/.claude/skills` prima che la sessione
   parta (circa 8 secondi). `~/.claude/settings.json` si sovrascrive solo se
   manca o se è elencato in `~/.claude/.generato-da-rumblingstone`;
4. le regole di `RumblingStone/.claude/rules/` non vanno copiate: Claude Code
   le carica da sole quando legge un file del repo.

**Il livello utente è quello che conta.** Dal 22/11 circa i thread partono in
`/home/user` ma ignorano `/home/user/.claude/settings.json`: nei log
diagnostici gli hook SessionStart passano da 2 a 1 dal 23/11, e il primo
thread dopo la #510 non aveva né hook del repo, né skill `rumblingstone-*`,
né `rumblingstone-tools`, e aveva accesi tutti i circa 35 plugin dell'account.
Gli agenti arrivavano lo stesso, perché `.claude/agents` è un collegamento
alla cartella del repo. La copia in `/home/user/.claude/settings.json` resta
per le sessioni lanciate a mano in quella cartella. Misura e limiti nella
correzione del 25/11 di ADR-0146.

Un plugin che l'account aggiunge dopo l'ultima revisione di `enabledPlugins`
si accende da solo: va spento con una riga `false` in `.claude/settings.json`.
Il 25/11 sono stati spenti così `superpowers`, `agentic-council`, `ai-mentor`,
`frontend-design` e `skill-creator`.

Il primo hook che la sessione esegue è `.claude/hooks/session-start.sh`
(SessionStart, registrato in `.claude/settings.json`): in background ricostruisce
le skill del repo e le copie per gli altri agenti, scrive l'esito in
`.claude/.skills-sync-status` (`syncing`, `ok <sha>`, `failed`) e nei container
cloud installa gli hook git (`install-git-hooks.sh`, quindi il `pre-push` di
ADR-0143). Non blocca mai la sessione: se fallisce, avvisa ed esce 0.

Chi lavora in locale dalla radice del repo usa direttamente i file del repo;
`claude-progetto.sh` lì non scrive nulla.

**Un container già partito** tiene la copia che c'era al suo avvio. Dopo un
merge che tocca `.claude/settings.json`, `.mcp.json` o lo script, si rilancia:

```bash
RumblingStone/scripts/claude-progetto.sh
```

## 2. Le scelte, una per una

| # | Scelta | ADR, PR, merge | Misura con cui è entrata |
|---|---|---|---|
| 1 | La configurazione del repo arriva nei thread (script, hook che trova il repo dal suo percorso) | ADR-0140, #486, `43be2dce` | hook e `rumblingstone-tools` presenti; contesto iniziale +4.852 token |
| 2 | Dieci connettori dell'account negati con `permissions.deny` (Gmail, Google Drive, Channel3, Clipkit, Mobbin, Microsoft Learn, MDN, Shutterstock, bioRxiv, pg-aiguide) | ADR-0140 punto 4, #486 | da 84 a 58 tool su un server di prova |
| 3 | Plugin dell'account mai usati nel repo spenti con `enabledPlugins: false` | ADR-0140 punto 5, #487, `983791d0` | contesto iniziale da 59.670 a 53.965 token (−9,6%) |
| 4 | Riaccesi i nove plugin di metodo di sviluppo (`sdd`, `sadd`, `engineering`, `reflexion`, `docs`, `fpf`, `ddd`, `recursive-decomposition`, `mcp`) | ADR-0140 punto 5, #488, `a4fbfafd` | costo dichiarato: +2.347 token (+4,3%), scelta del DM; **tornati spenti il 27/11 (scelta 15)** |
| 5 | AGENTS.md diviso in regole `.claude/rules/rs-*.md` che arrivano con i file | ADR-0141, #489, `e1198477` | su uno script −45% di caratteri rispetto ad AGENTS.md intero |
| 6 | `.claudeignore` tradotto in regole `Read(...)` di `permissions.deny` | ADR-0142, #490, `f36785eb` | righe trovate nelle ricerche fino a −39% |
| 7 | I gate bloccanti e veloci della CI girano prima del push (`gate_locale --pre-push` con pre-commit, hook locale); nei thread lo installa l'avvio | ADR-0143 | 7 dei 12 rossi recenti presi in locale, 45 s a push |
| 8 | Hook PreToolUse `vincolo_skill.py`: la prosa di gioco senza `rumblingstone-narrative-style` caricata si ferma; dodici agenti in `.claude/agents/` in tre classi con le skill precaricate; hook UserPromptSubmit e Stop `instradamento_agenti.py` che suggeriscono agente e catena per il lavoro in arrivo, e un PreToolUse che ferma push e PR se la catena scritta nelle istruzioni non è stata chiamata; cricchetto della prosa in CI | ADR-0146 | prima: zero caricamenti di skill su 188 chiamate in cinque thread; l'hook si attiva su circa 200 modifiche su 2.944 ai file di gioco; il cricchetto ne avrebbe fermata 1 su 157; l'instradamento indovina il primo agente in 23 frasi vere su 33 |
| 9 | La configurazione arriva anche a livello utente (`~/.claude/settings.json`, `~/.claude.json`, skill costruite prima dell'avvio); spenti `superpowers`, `agentic-council`, `ai-mentor`, `frontend-design`, `skill-creator` | ADR-0146, correzione del 25/11 (#518) | sessione nuova in `/home/user`: con la configurazione utente hook del repo attivi, `rumblingstone-tools` connesso, 12 plugin; senza, nessun hook del repo e 39 plugin |
| 10 | Il tredicesimo agente, `sincronizzatore-giocato` (Tecnici), porta il giocato sul ramo di gruppo; l'hook UserPromptSubmit aggiunge l'esito di `sincronia_giocato.py --avviso` quando si parla del giocato; il PreToolUse del push diventa anche cancello del canone (push che riscrive un ramo `campaign-group-*`, canone su main, rami morti di `plans/rami-di-gruppo.json`) e il suo matcher comprende gli strumenti MCP di GitHub che scrivono (`push_files`, `create_or_update_file`, `delete_file`, `create_branch`, `merge_pull_request`, `update_pull_request_branch`; anche `--prune` e i refspec a glob) | ADR-0149 | il 21/11 il ramo di gruppo era fermo al 12/10; su `ce345991` la misura dà 1.398 commit di main mancanti da 41 giorni, sette patch ferme e una serata non registrata |
| 11 | Il cancello del push legge la riga «Catena:» anche dalla trascrizione: prima il registro scritto dall'hook UserPromptSubmit, poi l'ultima catena nei messaggi a Claude (testo scritto, righe `isMeta` comprese, mai `tool_result` né `isSidechain`). Il messaggio di avvio di un thread arriva come riga `isMeta` e l'hook del prompt non scatta su di lui. In CI, `documentazione_allineata.py --rispetto-a` boccia la PR che aggiunge un agente, uno script, un workflow o un hook senza citarlo nel suo indice | ADR-0153 | il 27/11 un `git push --dry-run` in un thread con `Catena: sviluppatore → autore-documenti` passava con «nessuna catena scritta nelle istruzioni»; sulla #510 il cancello della documentazione avrebbe trovato 15 elementi scoperti |
| 12 | Il quattordicesimo agente, `custode-memoria` (Tecnici), risponde da memoria del progetto, file storico e coda con `memoria_custode.py cerca`; due hook PreToolUse in testing: `memoria_custode.py --hook-merge` su `Bash\|mcp__github__merge_pull_request` (da Bash solo `gh pr merge` e `gh api .../pulls/N/merge` in `PUT`; il resto esce 0 senza leggere la memoria) esce 2 se una riga tolta dalla memoria del progetto dall'ultima istantanea dello specchio non è archiviata o se `MEMORY.md` supera 16.384 byte, `--hook-scrittura` su Write, Edit e MultiEdit dentro la cartella della memoria avvisa senza bloccare; esiti in `.claude/.custode-memoria.jsonl` | ADR-0151 | il 27/11, togliendo una alla volta le 56 righe di `MEMORY.md`, 12 non erano archiviate; hook di merge con mediana 129 ms (massimo 228), di scrittura 45 ms fuori dalla memoria e 89 ms dentro; con Bash nel matcher (correzione del 27/11) mediana su ogni comando Bash fra 46 e 54 ms, prima 42-47 |
| 13 | Il primo comando slash del repo, `/lavoro-in-corso`, con lo stesso testo in `.claude/commands/` (Claude Code) e in `.opencode/commands/` (OpenCode): rigenera `plans/LAVORO-IN-CORSO.md` con `lavoro_in_corso.py --fetch` e ne fa un riassunto; il `CLAUDE.md` scritto da `claude-progetto.sh` porta la riga che rimanda alla pagina Dal 3/12 la stessa riga rimanda anche al piano di ripresa (`piano_ripresa.py --rientro`, `--ordine`, `--stato`). | ADR-0157, ADR-0161 | il 27/11 la pagina vera ha 8 filoni e mostra 4 PR aperte, 3 rami e 28 cartelle condivise recenti che nessun documento elencava |
| 14 | Il modello minimo misurato: `model:` in ognuna delle quattordici schede di `.claude/agents/` (haiku: `art-director`, `cartografo`, `impaginatore`, `lettore-a-freddo`, `regolista`, `piattaforma`; sonnet: `sviluppatore`, `integratore-dm`, `autore-documenti`; opus: `custode-canone`, `custode-memoria`, `sincronizzatore-giocato`, `autore-master`, `autore-prosa-gioco`); il thread parte su Sonnet 5.5 per le classi M, R e C di ADR-0045 e su Opus 5.5 per G e K, passato dal coordinatore a `start_thread`; `scala_modelli.py` come hook PreToolUse su Agent, solo registro in `.claude/.scala-modelli.jsonl` | ADR-0158 | 127 esecuzioni delle prove degli agenti: punteggio medio 0,95 con haiku, 0,92 con sonnet, 0,93 con opus; costo medio per esecuzione 0,02, 0,14 e 0,36 dollari; due giudici falliscono su ogni modello (difetti del caso) |
| 15 | Un hook PreToolUse sul matcher `Bash`, `piano_ripresa.py --hook`, ferma un `git push` i cui commit non hanno la riga «Nodo: R-nnn» (o «Nodo: nuovo», «Nodo: nessuno (motivo)») | ADR-0161 | la classe `Hook` in `scripts/tests/test_piano_ripresa.py`; il costo è un blocco in più, e la misura mensile (R-114) dice se ne vale la pena; `PIANO_RIPRESA_OFF=1` o un file `.piano-off` lo spengono senza una PR |
| 15 | Il contesto corretto e misurato: `claude-progetto.sh` spegne le copie annidate «<repo>:<skill>» (18 skill doppie) anche in `~/.claude/settings.json`; restano accesi solo `pdf-viewer`, `review` e `tdd` (spenti `ddd`, `docs`, `engineering`, `fpf`, `mcp`, `recursive-decomposition`, `reflexion`, `sadd`, `sdd`); venti skill `anthropic-skills` da `name-only` a `off`; negati `mcp__Unstructured_Transform`, `mcp__Mem0`, `mcp__draw_io`, `mcp__Context7`; `misura_contesto.py` con tetto a cricchetto in `plans/contesto/tetto.json` | ADR-0158 | contesto all'avvio 39,4k token (tetto di oggi); plugin e connettori spenti da 39,4k a 38,4k; stima sullo storico di 89 thread: lettura di cache meno 2,44 miliardi su 13,84 (18%, compattazione compresa), scrittura meno 8%; sono stime, la misura vera viene dai thread aperti dopo il merge |
| 16 | Il custode della memoria alla compattazione: `memoria_custode.py --hook-compattazione` come PreCompact (matcher `auto\|manual`, timeout 30) lancia `verifica` e, se ci sono righe tolte non archiviate, `archivia` nella coda predefinita, poi stampa le istruzioni per il riassunto (scelte del DM sulle card, numeri MS, ADR e PR, teste e SHA, fatti verificati non salvati); `--hook-dopo-compattazione` come SessionStart con matcher `compact` ricorda in una riga di salvare i fatti non salvati. Non bloccano mai e ogni errore esce 0; l'agente `custode-memoria` non gira a ogni compattazione | ADR-0158 | PreCompact 0,43 s, istruzioni di 724 caratteri sotto il tetto di 9.999; l'iniezione dello stdout nel riassunto non è verificata dal vivo, ci si basa sulla documentazione degli hook |
| 17 | Il contesto fisso tiene agganci: `MEMORY.md` da 12.287 a 3.755 byte con le classi A (regola di ogni turno), B (decisione definitiva, sta nell'ADR e in una nota), C (stato aperto), D (chiuso, archiviato e tolto); nuova regola `rs-contenuti-gioco` con la self-check G4 e il «Key DO / DON'T» spostati fuori dal nucleo (15.490 → 13.713 caratteri; master d'arco +395); due cricchetti: `regole_claude.py --check-tetto` (chiave `regole_fisse_caratteri` in `plans/contesto/tetto.json`) e `TETTO_MEMORIA` a 6.656 byte | ADR-0159 | caratteri caricati per compito con `regole_claude.py --misura`; risparmio in token solo stimato (3,5 caratteri per token, circa 3.000 a chiamata), la misura vera viene da `misura_contesto.py --ultima` |
| 18 | Lo Stato del compito: `stato_compito.py hook-stop` come Stop e `stato_compito.py hook-subagent` come SubagentStop escono 2 (fermata bloccata) se il thread ha toccato file del repo e non ha dichiarato, dopo l'ultima modifica, il blocco «Stato: R-nnn · N% (k/n criteri)» calcolato dai criteri del nodo; dopo tre blocchi lasciano passare e registrano «eluso» in `.claude/.stato-compito.jsonl` con un file in `plans/stato-compito/elusi/`; `stato_compito.py hook-push` (PreToolUse su Bash) ferma il `git push` finché quel file non è committato, il passo `elusi` di `piano.yml` boccia la PR finché non è sanato e la sveglia del coordinatore lo mostra come azione `eluso` | R-160 | `scripts/tests/test_stato_compito.py`; `calcola R-160 --esegui` dà 90% (9 di 10 criteri) sul ramo |
| 19 | Il cancello del push ritrova la storia della sessione quando la trascrizione non c'è più: a ogni lettura scrive nel registro `.claude/.uso-agenti.jsonl` l'evento `storia` (agenti chiamati e riga «Nodo:», per `session_id`); se `transcript_path` manca, li rilegge dal registro. La deroga è `--deroga "motivo" --nodo R-nnn` e vale per un nodo, un ramo e una PR (R-384, ADR-0146). Senza trascrizione né registro blocca, come prima; il registro è locale al container | ADR-0146 (aggiornamento del 9/12), R-187 | `scripts/tests/test_instradamento_agenti.py`: 6 test nuovi, 4 falliscono su main |
| 20 | Un hook UserPromptSubmit, `piano_ripresa.py --hook-prompt`, alla prima richiesta di un thread colloca la richiesta nel piano di ripresa (modo base di `--colloca`, timeout 5 s, un marcatore per `session_id`; senza `session_id` non fa niente). Da 0,60 di fiducia scrive il nodo nel piano (non committato), da 0,44 suggerisce ondata, tipo e prossimo id, sotto dice «dubbio». Per la card di Jfs del 10/12 la costante `HOOK_COLLOCA_AZIONE` vale `soglia`; la precisione fuori campione a 0,60 è l'85-87% con IC95 che scende a 0,73, quindi l'80% non è dimostrato. Provato in Claude Code 2.1.341 non autenticato (`session_id` presente, `additionalContext` in trascrizione; con `~/.claude/settings.json` rigenerato partono entrambi gli hook, con quello vecchio uno solo); non è visto che il modello lo usi. Il file utente si riallinea a ogni avvio di sessione (effetto dalla sessione dopo), e il thread che riceve il nodo committa anche la riga di `plans/colloca-esiti.jsonl` | R-139, ADR-0180 | `CollocaHook` e `CollocaHookSoglia` in `scripts/tests/test_piano_ripresa.py`; il costo è una riga di contesto alla prima richiesta, al più 5 s, e un nodo da rileggere quando scrive (circa una richiesta su dieci) |
| 21 | La coda della memoria storica si controlla da sola: `memoria_coda.py --hook-scrittura` come PostToolUse su `Bash\|Edit\|Write\|MultiEdit`; se la chiamata nomina `memoria-storica-coda` controlla con `--complete-dal` 2027-01-04 i file nominati (tutti, se nomina solo la cartella) ed esce 2 con al più 10 difetti. Le voci incomplete datate prima si contano e non bloccano; teste malformate, date non leggibili, nomi di file sbagliati e file senza voci restano errori. In ogni altro caso esce 0 in silenzio | R-151, ADR-0138 | il 24/12 sulla coda vera (110 file, 675 voci): 1868 difetti senza l'opzione, 151 con l'opzione, 303 voci vecchie; hook 0,18 s, 0,06 s se la coda non è nominata |

## 3. Tornare indietro

Per ogni scelta c'è un ritorno completo (revert della PR) e, dove ha senso, un
ritorno parziale. Dopo ogni ritorno: si rilancia `claude-progetto.sh` nei
container già partiti e si fa la verifica della colonna a destra.

| # | Ritorno completo | Ritorno parziale | Verifica |
|---|---|---|---|
| 1 | togliere la riga di `claude-progetto.sh` dallo script d'avvio dell'ambiente (la cambia solo il DM), poi `git revert` del merge di #486 | nessuno | in un thread nuovo `/home/user/CLAUDE.md` non esiste |
| 2 | togliere le righe `mcp__…` da `permissions.deny` in `.claude/settings.json` | togliere la riga di un solo connettore, oppure riaccenderlo per la sessione con `/mcp` | il connettore torna nell'elenco dei tool |
| 3, 4 | `git revert` del merge di #487 o di #488 | in `enabledPlugins` mettere `true` (o `false`) sulla riga del plugin | `claude -p --output-format stream-json --verbose "ok"` dalla cartella dei thread: campo `plugins` dell'evento `init` |
| 5 | `git revert` del merge di #489: tornano il CLAUDE.md che fa leggere AGENTS.md intero e nessuna regola `rs-*` | togliere una regola dalla tabella `SEZIONI` di `scripts/regole_claude.py` mettendo le sue sezioni nel nucleo, poi `python3 scripts/regole_claude.py` | `python3 scripts/regole_claude.py --misura`; in una sessione, leggere un file e chiedere quali `.claude/rules` sono nel contesto |
| 6 | togliere tutte le righe `Read(...)` da `permissions.deny` (o `git revert` della PR) | lasciare leggibile una voce: in `.claudeignore` metterla sotto un commento `# leggibile: motivo`, poi `python3 scripts/claudeignore_deny.py` | aprire con Read un file di quella voce |
| 7 | `git revert` della PR; su una sola macchina `rm .git/hooks/pre-push` | togliere un gate dal hook aggiungendolo a `LENTI` in `scripts/gate_locale.py` con i secondi misurati | `python3 scripts/gate_locale.py --pre-push --elenco` |
| 8 | `git revert` della PR, poi `claude-progetto.sh` nei container già partiti | togliere il gruppo `PreToolUse` da `.claude/settings.json` (spegne l'hook), i gruppi `UserPromptSubmit` e `Stop` (spengono l'instradamento), il gruppo `PreToolUse` con matcher `Bash\|mcp__github__create_pull_request\|…` (spegne il cancello del push e, dalla scelta 10, quello del canone), il passo «Prosa — il testo cambiato non peggiora» da `ci.yml` (spegne il cricchetto), o un solo file da `.claude/agents/`; un tipo di file di prosa nuovo si aggiunge a `PROSA_PURA` in `scripts/vincolo_skill.py` | `python3 scripts/vincolo_skill.py --classe FILE`; in una sessione, `/agents` elenca gli agenti |
| 9 | togliere da `claude-progetto.sh` il blocco «Livello utente», poi `rm ~/.claude/settings.json ~/.claude/.generato-da-rumblingstone` e la voce `rumblingstone-tools` da `~/.claude.json` | riaccendere un plugin con `true` sulla sua riga di `enabledPlugins`; `RS_SALTA_SKILL=1` salta la costruzione delle skill | in `/home/user`, `claude -p --output-format stream-json --verbose "ok"`: campi `plugins` e `mcp_servers` dell'evento `init` |
| 10 | `git revert` della PR, poi `claude-progetto.sh` nei container già partiti | togliere dal matcher del PreToolUse del push i quattro strumenti `mcp__github__…` (il cancello torna sul solo Bash), togliere `.claude/agents/sincronizzatore-giocato.md` (resta lo script), o disattivare il workflow `sincronia-giocato.yml` dalla scheda Actions | `python3 scripts/sincronia_giocato.py --check`; in una sessione, `/agents` elenca tredici agenti |
| 11 | `git revert` della PR | togliere `or catena_dalla_trascrizione(...)` in `decidi_cancello` di `scripts/instradamento_agenti.py` (il cancello torna al solo registro), o il passo «Documentazione — la struttura nuova è citata nel suo indice» da `ci.yml` | `python3 -m pytest scripts/tests/test_instradamento_agenti.py scripts/tests/test_documentazione_allineata.py`; `python3 scripts/documentazione_allineata.py --rispetto-a origin/main` |
| 12 | `git revert` della PR, poi `claude-progetto.sh` nei container già partiti | togliere da `.claude/settings.json` il gruppo PreToolUse con matcher `Bash\|mcp__github__merge_pull_request` (spegne il blocco del merge), o solo `Bash|` dal matcher (il blocco resta sullo strumento MCP) o il comando `memoria_custode.py --hook-scrittura` dal gruppo di Write ed Edit; togliere `.claude/agents/custode-memoria.md` (resta lo script) | `python3 scripts/memoria_custode.py --riepilogo`; in una sessione, `/agents` elenca quattordici agenti |
| 13 | `git revert` della PR, poi `claude-progetto.sh` nei container già partiti | togliere `.claude/commands/lavoro-in-corso.md` o `.opencode/commands/lavoro-in-corso.md` (spegne il comando in un solo strumento; lo script resta), o la riga «Per il lavoro in corso fuori da main» da `claude-progetto.sh` | `python3 scripts/lavoro_in_corso.py --check`; in una sessione, `/lavoro-in-corso` compare fra i comandi |
| 14 | `git revert` del commit «agenti: ogni scheda dichiara il modello minimo misurato» | togliere la riga `model:` da una scheda (torna al modello del thread), o dal `settings.json` il gruppo PreToolUse con matcher `Agent` (spegne la scala; il registro e lo script restano); il thread si riporta su Opus ignorando la classe in `start_thread` | `python3 scripts/scala_modelli.py --riepilogo`; in una sessione, `/agents` mostra il modello di ogni agente |
| 15 | `git revert` del commit che lo aggiunge | togliere da `.claude/settings.json` il comando `piano_ripresa.py --hook`; per spegnerlo subito `PIANO_RIPRESA_OFF=1` o `.piano-off`; i controlli del workflow `piano.yml` si spengono con la variabile del repository `PIANO_OFF=1` | `python3 scripts/piano_ripresa.py --nodo-in` su un messaggio di commit |
| 15 | `git revert` della PR, poi `claude-progetto.sh` nei container già partiti | in `enabledPlugins` mettere `true` sulla riga di un plugin, in `skillOverrides` `name-only` su una skill, togliere la riga `mcp__…` da `permissions.deny` per un connettore; togliere da `claude-progetto.sh` il blocco `skillOverrides` per le copie annidate; `misura_contesto.py --aggiorna-tetto --forza` alza il tetto | `python3 scripts/misura_contesto.py --avvio --check`; `claude -p /context` dalla cartella dei thread |
| 16 | `git revert` del commit «Il custode della memoria archivia prima della compattazione del contesto», poi `claude-progetto.sh` nei container già partiti | togliere da `.claude/settings.json` il gruppo `PreCompact` (spegne archiviazione e istruzioni) o il gruppo SessionStart con matcher `compact` (spegne il promemoria); lo script resta | `python3 scripts/memoria_custode.py --hook-compattazione` a mano esce 0 e stampa le istruzioni; `python3 scripts/memoria_custode.py --riepilogo` |
| 17 | `git revert` della PR | togliere `contenuti-gioco` dalla tabella `SEZIONI` di `scripts/regole_claude.py` (le due sezioni tornano nel nucleo), poi `python3 scripts/regole_claude.py` e `--aggiorna-tetto --forza`; rimettere `TETTO_MEMORIA = 12 * 1024` in `scripts/memoria_storica.py`; le righe tolte da `MEMORY.md` sono nella coda e nello specchio del custode | `python3 scripts/regole_claude.py --check --check-tetto`; `python3 scripts/memoria_storica.py --tetto-memoria DIR` |
| 18 | `git revert` della PR che lo aggiunge | togliere da `.claude/settings.json` i comandi `stato_compito.py hook-stop`, `stato_compito.py hook-subagent` e `stato_compito.py hook-push` (spengono il blocco alla fermata e al push); i passi dello Stato e degli elusi in `piano.yml` si spengono con `PIANO_OFF=1` | `python3 scripts/stato_compito.py calcola R-160` stampa la percentuale dai criteri del nodo |
| 19 | `git revert` della PR | togliere da `storia_sessione` in `scripts/instradamento_agenti.py` la lettura del registro (il cancello torna alla sola trascrizione) | `python3 -m pytest scripts/tests/test_instradamento_agenti.py` |
| 20 | `git revert` della PR | per tornare al solo suggerimento `COLLOCA_HOOK=suggerisce` o la costante `HOOK_COLLOCA_AZIONE`; per spegnerlo `COLLOCA_HOOK=spento`, `PIANO_RIPRESA_OFF=1` o `.piano-off`; un nodo già scritto si toglie con `git checkout -- plans/PIANO-RIPRESA-ORCHESTRATA.md` (o `git revert` se è committato), insieme alla sua riga nel registro; per non riallineare più `~/.claude/settings.json` all'avvio, togliere il blocco «Hook dei thread al passo col repo» da `.claude/hooks/session-start.sh` (il file utente resta com'è); togliere da `.claude/settings.json` il comando `piano_ripresa.py --hook-prompt` lo rimuove del tutto | `python3 -m pytest -q scripts/tests/test_piano_ripresa.py -k "CollocaHook"` |
| 21 | `git revert` della PR, poi `claude-progetto.sh` nei container già partiti | togliere da `.claude/settings.json` il gruppo `PostToolUse` con il comando `memoria_coda.py --hook-scrittura`; lo script resta | `python3 scripts/memoria_coda.py /mnt/project-files/memoria-storica-coda/ --check --complete-dal` |

Due regole valgono per ogni ritorno:

- **AGENTS.md e `.claudeignore` sono le fonti.** Le regole generate si
  rigenerano, non si correggono a mano: `regole_claude.py --check` e
  `claudeignore_deny.py --check` girano nei test e bocciano la deriva.
- **Un ritorno è una PR come le altre**, con la sua riga in
  `plans/CHANGELOG.md`, la voce nella memoria storica e la misura prima e dopo.

### I thread già avviati

Settings e hook si leggono all'avvio della sessione: un thread aperto prima del
merge li prende alla ripresa successiva. Il modello nel frontmatter degli
agenti vale invece subito, perché `.claude/agents/` si legge a ogni lancio. Per
portare un thread già avviato alla configurazione di main, dalla cartella del
repo:

```bash
git fetch origin main && git merge --no-edit origin/main && bash scripts/claude-progetto.sh
```

La sessione headless di Claude Code non legge il `.claude/settings.json` del repo: gli hook arrivano da `~/.claude/settings.json`, che `claude-progetto.sh` scrive all'avvio del container. Quel file veniva generato una volta sola e poi non si riallineava: quello di un container avviato il 10/12 alle 14:21, prima della #789, aveva il solo hook di instradamento, e `--hook-prompt` (numero 20) non partiva. Lo script copiava già l'hook; mancava chi lo rilanciasse.

Ora `.claude/hooks/session-start.sh`, in un container remoto dove `~/.claude/.generato-da-rumblingstone` esiste, rilancia `claude-progetto.sh` con `RS_SALTA_SKILL=1` (la build delle skill l'ha già fatta l'hook). Il rilancio conserva le copie annidate delle skill già spente e non riscrive un file già uguale. Un hook nuovo del repo arriva così ai thread già avviati dalla sessione successiva, senza intervento. Per un container avviato prima, finché la PR non è su main, la riga qui sopra resta il comando da dare una volta.

Il merge porta schede, settings e script; `claude-progetto.sh` rigenera le
regole, spegne le copie annidate delle skill e riscrive i settings di
`~/.claude`. Poi si riprende la sessione. Il modello di partenza del thread non
cambia da qui: lo sceglie il coordinatore.

## 4. Come si misura

| Che cosa | Comando |
|---|---|
| contesto iniziale, plugin, server, skill | `cd /home/user && claude -p --max-turns 1 --output-format stream-json --verbose "Rispondi solo: ok"`: evento `init` e `usage` del `result` |
| ripartizione del contesto | `cd /home/user && claude -p "/context"` |
| contesto all'avvio contro il tetto, skill doppie | `python3 scripts/misura_contesto.py --avvio --check`; sull'ultimo thread, `--ultima` |
| quali agenti la scala dei modelli avrebbe fatto salire | `python3 scripts/scala_modelli.py --riepilogo` |
| regole caricate per compito, e le sempre caricate contro il tetto | `python3 scripts/regole_claude.py --misura`; `--check-tetto` (esce 1 sopra il tetto), `--aggiorna-tetto` (lo abbassa), `--forza` (lo alza) |
| indice della memoria contro il tetto di 6,5 KB | `python3 scripts/memoria_storica.py --tetto-memoria DIR` |
| righe trovate nelle ricerche | `rg -c PAROLA . ` contro la stessa ricerca con le voci di `.claudeignore` come `--ignore-file` |
| uso delle skill di prosa (blocchi, passaggi, promemoria dell'hook) | `python3 scripts/vincolo_skill.py --riepilogo` |
| agenti suggeriti, quanti thread li hanno chiamati, push passati, bloccati e in deroga | `python3 scripts/instradamento_agenti.py --riepilogo` |
| agenti, script, workflow e hook che il loro indice non cita | `python3 scripts/documentazione_allineata.py --debito` |
| se serve un thread di `autore-documenti`, con motivi, lavoro e stima in token | `python3 scripts/documentazione_allineata.py --attiva --json` |

`claude -p` non vede i connettori di claude.ai: il loro peso si misura solo in
un thread vero.

## 5. Cose provate che non funzionano

- **`.claudeignore`**: Claude Code non lo legge. Un file elencato lì si apre
  comunque (prova del 2026-11-19). Per questo esiste la scelta 6.
- **Un RAG o un grafo sulle istruzioni**: scartati, perché una regola
  obbligatoria potrebbe non arrivare. Le regole a percorso sono deterministiche.
- **Il CLAUDE.md senza la riga di `fase1.py`**: le regole arrivano dopo il primo
  file letto, e in prova l'agente aveva risposto senza lanciare `fase1.py`. La
  riga resta nel CLAUDE.md dei thread.
- **Tutti i gate della CI prima del push** (`gate_locale --rapido`, 3 min 11 s):
  su 100 push costa più tempo dei rossi che evita. Il hook tiene solo i gate
  bloccanti sotto i 15 secondi (ADR-0143).
- **Le skill del repo «doppie» come non-problema**: la misura del 19/11 con
  `/context` dava circa 0,7k token, e l'elenco allegato a ogni chiamata ne mostra
  molti di più (stima 5.500, 8.420 con le copie spente). Dal 27/11 le copie
  annidate si spengono (scelta 15) e `misura_contesto.py --check` le segnala.
