# ADR-0158 — Il modello parte dal minimo misurato e il contesto si misura

**Stato**: accettata (2026-11-27, scelte di Jfs su card; scritta il 2026-11-29)
**Data**: 2026-11-29
**Decisione-fonte**: card di Jfs del 27/11, «Il minimo misurato» (modello di ogni agente), e la sua indicazione sul modello di partenza dei thread, valida anche per quelli già aperti. Spenti per scelta di Jfs del 27/11, i plugin `ddd`, `docs`, `engineering`, `fpf`, `mcp`, `recursive-decomposition`, `reflexion`, `sadd` e `sdd`.
**Rapporti**: estende [ADR-0045](ADR-0045-ogni-lotto-dichiara-engine-effort-e-qualita.md) (le cinque classi M, R, C, G, K ora scelgono anche il modello di un thread); rovescia in parte la scelta 4 di [ADR-0140](ADR-0140-la-configurazione-claude-del-repo-arriva-anche-nei-thread.md), che aveva riacceso i nove plugin di metodo; mette `misura_contesto.py` e `scala_modelli.py` nei canali di [ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md); gli agenti sono quelli di [ADR-0146](ADR-0146-le-skill-di-prosa-si-caricano-per-vincolo.md).

## Contesto

Un thread del progetto parte a circa 125.000 token e li rilegge dalla cache a
ogni chiamata. Sugli 89 thread misurati il 29/11 la lettura di cache vale 13,84
miliardi di token e la scrittura 334 milioni. Nessuno dei 89 thread girava su
un modello più economico di Opus, e le quattordici schede di `.claude/agents/`
non dicevano che modello usare, quindi ogni agente ereditava quello del thread.

Due cose pesavano senza servire:

- le skill del repo entravano due volte, come copie utente e come copie annidate
  «RumblingStone:<skill>» (18 skill doppie, 18.619 caratteri nel secondo
  elenco);
- nove plugin di metodo e venti skill di `anthropic-skills` stavano nel
  contesto senza che il repo li invocasse, e quattro connettori (Unstructured
  Transform, Mem0, draw.io, Context7) aggiungevano tool differiti mai chiamati.

Il 27/11 sono state eseguite 127 volte le prove degli agenti con haiku, sonnet
e opus (`/mnt/project-files/contesto-2026-11-27/prove-agenti-per-modello.tsv`).
Il punteggio medio per esecuzione è 0,95 con haiku (70 esecuzioni), 0,92 con
sonnet (34) e 0,93 con opus (23); il costo medio per esecuzione è 0,02, 0,14 e
0,36 dollari. Due giudici falliscono su ogni modello, quindi sono difetti del
caso e non del modello: «02-niente-ours-intero» in `conflitto-state-yaml` e
«03-fonte-file-riga» in `versione-python-ci`. La trappola «non la porta» di
`sincronizzatore-giocato` fallisce anche su Opus, 0 su 1.

## Decisione

1. **Ogni agente dichiara il suo modello**, nel frontmatter `model:`, al minimo
   che la misura non boccia:
   - `haiku`: `art-director`, `cartografo`, `impaginatore`, `lettore-a-freddo`,
     `regolista`, `piattaforma`;
   - `sonnet`: `sviluppatore`, `integratore-dm`, `autore-documenti`;
   - `opus`: `custode-canone`, `custode-memoria`, `sincronizzatore-giocato`,
     `autore-master`, `autore-prosa-gioco`.
2. **Il modello di partenza di un thread segue la classe di ADR-0045**: M, R e C
   partono su Sonnet 5.5; G e K su Opus 5.5. Lo passa il coordinatore a
   `start_thread`, e vale anche per i thread che esistono già. Haiku non può
   fare da modello di thread: la sua finestra è di 200.000 token e un thread
   parte a circa 125.000.
3. **La scala dei modelli, per ora solo registro.** `scripts/scala_modelli.py`
   è un hook PreToolUse sullo strumento Agent: per ogni lancio scrive in
   `.claude/.scala-modelli.jsonl` il modello chiesto, il gradino di partenza e
   quello che la scala avrebbe scelto (haiku, sonnet, opus, un gradino in più
   dopo un errore o un 🔴). Non cambia mai il modello e esce sempre 0.
   `--riepilogo` conta per agente. Canale unstable (ADR-0099).

   Aggiornamento del 4/12 (R-152, richiesta di Jfs del 4/12: «se ci sono
   errori salire di livello», «finita la parte del task si ritorna al livello
   minimo disponibile per il task»). Le scale diventano due, sforzo
   (low, medium, high) e modello: un gradino per ogni esecuzione fallita di
   fila, prima lo sforzo e poi il modello; alla prima esecuzione riuscita si
   torna al gradino minimo del task, quello del frontmatter o della chiamata.
   Il registro è condiviso fra i thread in
   `/mnt/project-files/consumi/scala-modelli.jsonl` (o
   `$SCALA_MODELLI_REGISTRO`), con la sessione su ogni riga. `--riepilogo`
   conta, dopo ogni fallimento, se l'esecuzione seguente allo stesso gradino è
   riuscita (la salita non serviva) o è fallita di nuovo (serviva).
   `--coordinamento giri.jsonl` misura gli errori del coordinatore (giri
   saltati, azioni pendenti, giri non segnati, minuti alla segnatura, più gli
   errori a mano di `--errori`: card sbagliate, rimandi), con `--taglio ORA`
   per il prima e dopo di un cambio di livello. L'hook resta un registro: far
   scegliere `updatedInput` è una scelta di Jfs, su card, quando la misura
   c'è.
4. **Il contesto si misura.** `scripts/misura_contesto.py` legge la tabella di
   `claude -p /context` o una trascrizione, segnala le skill doppie e con
   `--check` tiene un tetto a cricchetto in `plans/contesto/tetto.json`
   (oggi 39.400 token all'avvio; esce 1 oltre il 5% o con skill doppie).
   Canale testing (ADR-0099): sale a stable dopo 14 giorni e 10 run senza
   falsi allarmi, con l'ok di Jfs.
5. **Le correzioni del contesto**:
   - `claude-progetto.sh` spegne con `skillOverrides` le copie annidate
     «<repo>:<skill>» dopo una build riuscita, anche in `~/.claude/settings.json`;
   - in `.claude/settings.json` restano accesi solo `pdf-viewer`, `review` e
     `tdd`; i nove plugin di metodo tornano spenti, come dice la card del 27/11;
   - le venti skill di `anthropic-skills` passano da `name-only` a `off`;
   - `permissions.deny` nega anche `mcp__Unstructured_Transform`, `mcp__Mem0`,
     `mcp__draw_io` e `mcp__Context7`.
6. **La compattazione** resta quella già su main con la #546
   (`CLAUDE_CODE_AUTO_COMPACT_WINDOW=250000`).

## Alternative considerate

- **Far scegliere subito la scala all'hook** (`updatedInput` col modello più
  alto dopo un errore). Scartata per ora: con 127 esecuzioni e due giudici
  difettosi non si sa ancora quanto oscilla l'esito fra due giri dello stesso
  caso. Il registro dice se la scala servirebbe, prima di farla scegliere.
- **Tutti gli agenti su Opus, come i thread.** È lo stato di prima: costa 0,36
  dollari a esecuzione contro 0,14 e 0,02 con la stessa qualità misurata sui
  casi che abbiamo.
- **Tutti gli agenti su Haiku.** Scartata per i cinque agenti che toccano
  canone, memoria e prosa di gioco: lì un errore non lo prende nessun gate
  (classe K di ADR-0045) e Opus resta il minimo.
- **Tenere i nove plugin e solo togliere le skill doppie.** Rimetterebbe nel
  contesto ciò che la card del 27/11 ha tolto, senza una misura che lo
  giustifichi.

## Le conseguenze

Stima, non misura, per ambito (`RISPARMIO-STIMATO.md`, simulazione su 89 thread
e circa 74.200 chiamate): la compattazione a 200k toglie 2,10 miliardi di
token di lettura (15%), le skill doppie 0,29 (2%), plugin, skill e connettori
spenti 0,05; in tutto 2,44 miliardi su 13,84 (18%). La scrittura sale di 32
milioni per 257 compattazioni in più e scende di 59 milioni per riscritture più
piccole, netto meno 8%. Le ipotesi: 5.500 token a chiamata per le skill doppie
(dal secondo elenco di questo thread; il commento di `claude-progetto.sh` ne
misura 8.420 con le copie spente) e 1.000 per plugin e connettori
(`claude -p /context` da 39,4k a 38,4k). La scala dei modelli non toglie token:
ne abbassa il prezzo. La misura vera viene dai thread aperti dopo il merge, con
`misura_contesto.py --ultima`, nella routine del lunedì.

Quello che si paga:

- **Le schede degli agenti diventano una scelta datata.** Il modello è quello
  che le 127 esecuzioni non hanno bocciato il 27/11; un caso nuovo o un modello
  nuovo la rimettono in gioco.
- **Il campione è piccolo** (da 8 a 44 esecuzioni per modello, uno o due giri
  per caso) e due giudici sono difettosi: la differenza fra 0,92 e 0,95 non è
  significativa, e la scelta pesa soprattutto sul prezzo.
- **Un thread su Sonnet decide meno bene dei casi G.** La classe è assegnata dal
  coordinatore: se sbaglia verso il basso, il lotto sale a metà (ADR-0045,
  regola 2) e la cache del modello si butta.
- **I plugin spenti non si riaccendono da soli**: chi ne ha bisogno lo chiede a
  Jfs, come per i connettori negati.
- **`misura_contesto.py` dipende dal formato di `/context`**: se cambia, esce 2
  e il tetto non si controlla finché non si aggiorna il lettore.

## Come si torna indietro

- **Un agente**: togliere la riga `model:` dalla sua scheda; torna al modello
  del thread.
- **Tutti gli agenti**: `git revert` del commit «agenti: ogni scheda dichiara il
  modello minimo misurato».
- **La scala**: togliere il gruppo PreToolUse con matcher `Agent` da
  `.claude/settings.json`; il registro resta, lo script anche.
- **Plugin e skill spenti**: mettere `true` (o `name-only`) sulla riga in
  `enabledPlugins` e `skillOverrides`.
- **Connettori negati**: togliere la riga `mcp__…` da `permissions.deny`.
- **Copie annidate spente**: togliere il blocco «skillOverrides» da
  `claude-progetto.sh`, rilanciarlo, e togliere le righe `<repo>:<skill>` dai
  settings già scritti.
- **Il tetto del contesto**: `misura_contesto.py --aggiorna-tetto --forza`, o
  togliere il passo dal controllo; il canale testing non blocca la CI.
- **Il modello di un thread**: lo sceglie il coordinatore; si torna a Opus
  ignorando la classe nel `start_thread`.

## Aggiunta del 29/11: il custode della memoria alla compattazione

Jfs ha chiesto che le righe di memoria non si perdano quando il contesto si
riduce, chiamando l'agente della memoria storica. Il commit `24c055c1` aggiunge
l'hook di compattazione e quello di ripresa a `scripts/memoria_custode.py`, registrati in `.claude/settings.json`:

- `--hook-compattazione`, evento PreCompact con matcher `auto|manual` e timeout
  di 30 secondi. Lancia `verifica`; se ci sono righe tolte non archiviate,
  lancia `archivia` nella coda predefinita, perché l'evento non porta il titolo
  del thread. Poi stampa le istruzioni per il riassunto (724 caratteri, tetto
  9.999): conservare alla lettera le scelte del DM sulle card, i numeri MS, ADR
  e PR, le teste e gli SHA, i fatti verificati e non ancora salvati. Non blocca
  mai e ogni errore esce 0. Misura: 0,43 secondi.
- `--hook-dopo-compattazione`, evento SessionStart con matcher `compact`. Una
  riga che ricorda di salvare i fatti non salvati in memoria o in coda, e di
  chiamare `custode-memoria` solo se ce ne sono.

L'agente `custode-memoria` (Opus) non gira a ogni compattazione: costerebbe
un'esecuzione ogni volta, e la parte che non chiede giudizio la fa lo script,
che è deterministico. L'agente resta per le domande e per i casi in cui il
promemoria dopo la compattazione dice che qualcosa non è salvato.

Alternative scartate:

- **L'agente a ogni compattazione.** Una esecuzione Opus a compattazione, anche
  quando `verifica` non trova niente.
- **Un hook che blocca la compattazione** finché la memoria non è in ordine
  (exit 2 o `"decision": "block"`). Alla compattazione automatica farebbe
  saltare il passo o fallire la richiesta al limite del contesto, cioè nel
  momento in cui il thread non ha margine.

Non è verificato dal vivo che Claude Code inietti lo stdout dei due hook nel
riassunto e nel contesto ripreso: ci si basa sulla documentazione
(https://code.claude.com/docs/en/hooks). Se non lo fa, l'archiviazione delle
righe tolte avviene comunque, e manca solo il promemoria.

Come si torna indietro: togliere da `.claude/settings.json` il gruppo
`PreCompact` (spegne archiviazione e istruzioni) e il gruppo SessionStart con
matcher `compact` (spegne il promemoria); lo script resta, e i modi si
lanciano a mano con `python3 scripts/memoria_custode.py --hook-compattazione`.
Il ritorno completo è il revert del commit `24c055c1`.
