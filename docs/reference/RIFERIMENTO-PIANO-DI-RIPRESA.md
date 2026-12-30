# Riferimento del piano di ripresa: registro, comandi, workflow, soglie e limiti

> Forma: **riferimento** ([Diátaxis](../../plans/adr/ADR-0123-la-documentazione-segue-diataxis.md)). Descrive com'è fatto il registro `plans/PIANO-RIPRESA-ORCHESTRATA.md`, che cosa fa ogni modo di `scripts/piano_ripresa.py`, che cosa esegue `.github/workflows/piano.yml` e dove il sistema si ferma. Il perché delle scelte sta in [PIANO-DI-RIPRESA-PERCHE](../explanation/PIANO-DI-RIPRESA-PERCHE.md). Scritto il 2026-12-02 su `main` 2975f898, sulla base della verifica fatta quel giorno (tabella di 17 richieste, ogni riga con file e riga). I conteggi (103 punti, 17 senza `Budget`) sono quelli di `main`; col nodo R-132, che registra questa guida, il registro ne ha 104 e i punti pronti senza `Budget` sono 18.

**Stato della decisione.** [ADR-0161](../../plans/adr/ADR-0161-il-lavoro-rimasto-ha-un-registro-con-caselle-e-una-misura.md) è «accettata»: sì di Jfs sul piano e sul merge della #560, 2026-12-02 (via di Jfs in thread, rilanciato dal coordinatore alle 11:06Z). Il piano, lo script e il workflow sono su `main`. L'accettazione riguarda la scelta, non la prova: i job `lunedi` e `promozioni` sono girati solo a mano, e quanto segue dice per ogni parte che cosa è eseguito e che cosa no.

**Che cosa ha girato davvero.** Il workflow `piano.yml` è partito su GitHub solo per due job. `controlli` è risultato verde sulla #560 e sulla #561. `visto` è girato al merge della #560 (corsa 46867975890): ha cercato la PR e il suo nodo, e il passo che scrive il Visto è stato saltato; il motivo non è stato verificato. Il 3/12 `lunedi` e `promozioni` sono partiti due volte a mano (`workflow_dispatch` su `main`). La corsa 47054628196, alle 07:01Z, è rossa: in entrambi i job il passo che scrive nella issue «Stato del piano» ha fallito con «Issues has been disabled in this repository» (HTTP 410). La corsa 47058910066, alle 07:33Z, è verde per entrambi, e da questo lancio nascono le issue #584 e #585. Nessuna corsa da `schedule` risulta tra le ultime 100 (non verificato se il cron sia mai scattato prima). Sul resto di R-119 vedi MS-0280 in `plans/MEMORIA-STORICA.md`. Il permesso «Allow GitHub Actions to create and approve pull requests» non si legge da una sessione di lavoro (il percorso dell'API risponde 403), quindi non si sa se i job che aprono PR possano farlo. Queste informazioni vengono dalla verifica del 2/12 e non sono state rilette qui.

## 1. Dove sta ogni parte

Il diagramma mostra i contenitori del sistema e chi parla con chi: il registro è un file, lo script è l'unico che lo interpreta, l'hook e i workflow chiamano lo script, e le scelte che chiedono un'opinione passano da Jfs al coordinatore.

```mermaid
flowchart LR
  jfs["Jfs<br/>decide su card"]
  coord["Coordinatore<br/>serializza piano e merge"]
  thread["Thread di lavoro<br/>un nodo per thread"]
  hook["Hook PreToolUse<br/>.claude/settings.json"]
  reg["Registro<br/>plans/PIANO-RIPRESA-ORCHESTRATA.md"]
  scr["scripts/piano_ripresa.py<br/>solo stdlib"]
  readme["README<br/>blocco generato"]
  wf["Workflow piano.yml<br/>controlli, visto, lunedi, promozioni"]
  gh["git e GitHub<br/>PR, main, Actions"]
  jfs -->|card con opzione consigliata| coord
  coord -->|via al nodo| thread
  thread -->|git push| hook
  hook -->|chiama --hook| scr
  scr -->|legge| reg
  scr -->|riscrive il blocco| readme
  thread -->|PR con riga Nodo| gh
  gh -->|evento| wf
  wf -->|chiama i modi| scr
  wf -->|PR in bozza| gh
  coord -->|unisce una PR alla volta| gh
```

| Parte | File | Che cosa fa |
|---|---|---|
| Registro | `plans/PIANO-RIPRESA-ORCHESTRATA.md` | I punti `R-nnn` con casella e campi, divisi in ondate A-I. È la sola fonte di stato. Ci si arriva da `AGENTS.md`, da `MEMORIA.md` e dal `CLAUDE.md` dei thread (`claude-progetto.sh`). |
| Misura e cancelli | `scripts/piano_ripresa.py` (1427 righe, stdlib) | Legge il registro, lo controlla, calcola metriche e scrive solo quattro cose: la casella e il Visto (`--visto`), la data di promozione (`--proponi`), il blocco del cruscotto (`--aggiorna-readme`), che dal 2026-12-10 vive in `docs/reference/LAVORO-RIMASTO.md` e non più nel README. |
| Prove | `scripts/tests/test_piano_ripresa.py` | 105 test, tutti verdi il 5/12 (`python3 -m pytest scripts/tests/test_piano_ripresa.py`): 100 sul registro e sullo script, 5 nella classe `TestGuida` sulle due pagine di questa guida (sezione 8). |
| Hook | `.claude/settings.json`, `PreToolUse`, blocco con matcher `Bash\|mcp__github__merge_pull_request` | Esegue `piano_ripresa.py --hook` su ogni comando Bash. |
| Workflow | `.github/workflows/piano.yml` | Quattro job: `controlli`, `visto`, `lunedi`, `promozioni`. |
| Cruscotto | `README.md`, fra `<!-- piano:inizio -->` e `<!-- piano:fine -->` | Un diagramma e una tabella per ondata, generati. Non si modificano a mano. |
| Decisione | ADR-0161 (piano e script), [ADR-0099](../../plans/adr/ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md) (canali), [ADR-0100](../../plans/adr/ADR-0100-il-rilascio-e-una-pr.md) (rilascio) | Tutte e tre accettate: ADR-0099 e ADR-0100 dal DM, ADR-0161 da Jfs il 2/12. |

## 2. Il formato del registro

### 2.1 Un punto

```text
- [ ] **R-004** Titolo del punto
  - Padre: B · Resp: thread «Titolo» · Dip: R-001, R-002 · Dal: 2026-11-30 · Fonte: dove nasce
  - Chiusura: la frase che dice quando è fatto.
  - Misura: `comando che lo prova` oppure non verificabile: il motivo.
```

La prima riga ha la casella, l'id e il titolo. Le righe che seguono, rientrate di due spazi e precedute da `- `, portano i campi. `Chiusura` e `Misura` stanno ciascuna su una riga propria; tutti gli altri campi si scrivono sulla stessa riga separati da ` · `. Lo script riconosce questi nomi: `Resp`, `Dip`, `Dal`, `Fonte`, `Padre`, `Visto`, `Thread`, `Card`, `Budget`, `Ramo`, `Canale`, `Urgenza`, `Ok`, `Promozione`. Un nome non in elenco non viene letto.

Due scritture dipendono dalla posizione: `--visto` e `--proponi` aggiungono il loro campo in coda alla riga che comincia con `  - Padre:`. Un punto senza quella riga non si può chiudere o promuovere con i comandi, e i due modi rispondono che non lo trovano o che non è pronto.

### 2.2 Le caselle

| Casella | Nome nello script | Significato |
|---|---|---|
| `[ ]` | aperto | Non lo porta nessuno. |
| `[~]` | in corso | Un thread ci lavora adesso. Al più uno in tutto il registro (WIP = 1). |
| `[!]` | fermo | Attende una scelta di Jfs o una prova esterna. Se attende Jfs porta `Card:`. |
| `[x]` | fatto | Vale solo con un `Visto` che contiene una prova. |

### 2.3 I campi

| Campo | Obbligatorio | Contenuto e controllo |
|---|---|---|
| `Resp` | sì | Chi chiude: `Jfs`, `coordinatore`, un thread con la sua catena di agenti. La parola «Jfs» in `Resp` o `Chiusura` fa contare il punto fra quelli che attendono Jfs. |
| `Dip` | sì | I punti che devono essere `[x]` prima, o `—`. Un id inesistente, una dipendenza da sé e un ciclo sono errori. |
| `Dal` | sì | Data `AAAA-MM-GG` in cui il punto si è aperto. Da qui si calcolano le età. Non è la data dell'ultima attività. |
| `Chiusura` | sì | La frase che dice quando il punto è fatto. |
| `Misura` | sì | Un comando fra apici inversi, oppure la formula «non verificabile» con il motivo. Se manca l'una e l'altra, errore. |
| `Padre` | sì, se il piano ha ondate | Un'ondata (lettera maiuscola da un titolo `## … Ondata X`) o un altro punto. Un punto senza padre è orfano. |
| `Visto` | sì, sui `[x]` | `#PR · sha · data · chi`. Il controllo cerca nel testo `#numero` oppure una parola esadecimale da 7 a 40 caratteri. |
| `Thread` | no | Titolo del thread che porta il punto. Serve a `--thread` per riconoscere i thread agganciati. |
| `Card` | no | `cmsg_…`, la card aperta su un punto `[!]` che attende Jfs. |
| `Budget` | no | Stima in migliaia di token. Lo script controlla solo che ci sia sui punti pronti. |
| `Ramo` | no | `campagna` per i punti del sottografo della campagna. |
| `Canale` | no | `unstable`, `testing` o `stable`: il canale di arrivo del nodo (ADR-0099). |
| `Urgenza` | no | `low`, `medium` (predefinito) o `high`: sceglie l'età minima per salire di canale. |
| `Ok` | no | Vale come visto di Jfs per la promozione a `stable` solo se è «Jfs», con al più una nota fra parentesi (maiuscole indifferenti): `Ok: Jfs (card del 1/12)` vale, `Ok: Jfs ha detto no` no. Un valore che comincia con «no» registra il rifiuto. |
| `Scheda-ok` | no | Data `AAAA-MM-GG` in cui la scheda per l'ok è stata inviata a Jfs: da allora `--promozioni` non la richiede e il nodo risulta fermo in attesa della risposta. `--check` boccia un valore che non è una data. |
| `Promozione` | no | Data scritta da `--proponi` quando la promozione è stata proposta. |
| `Ordine` | no | Numero intero: la posizione del nodo nella sequenza concordata con Jfs (A, bootstrap, da 1; B, da 10; C, da 30). `--ordine` ordina i pronti per `Ordine`, poi per padre e id; `--check` boccia un valore non numerico. |
| `Milestone` | sì, sui punti non `[x]` | Una versione del registro `plans/milestone.json` (`v1.2.0`), oppure `continuo` (non blocca nessun rilascio), oppure `da-collocare` (transitorio, un avviso di `--check`). Un valore fuori dal registro, un punto aperto senza campo e un punto `Ramo: campagna` su una versione sono errori (ADR-0177). |

### 2.4 Schema, ondate e id

- L'intestazione del piano porta `**Schema**: 1`. Una riga assente, o un numero diverso da quello dello script, rende il registro «rotto» e dice che serve la migrazione. Oggi esiste solo lo schema 1, quindi nessuna migrazione è scritta.
- Un'ondata è un titolo `## … Ondata X · Titolo`. Lo stato di un'ondata si calcola dai punti che stanno sotto di lei (fatti su totale): `fatta` se sono tutti fatti, `iniziata` se almeno uno, `aperta` altrimenti. Non si scrive.
- L'id `R-nnn` non cambia e non si riusa. Un punto superato resta, spuntato, con la `Chiusura` che dice da che cosa è superato.

### 2.5 I criteri e lo Stato del compito (R-160)

Un nodo può portare, sotto i suoi campi, una riga `  - Criteri:` seguita da un elenco di caselle rientrate di quattro spazi, ognuna con il comando che la verifica dopo un `·`:

```
  - Criteri:
    - [x] i test del calcolo passano · `python3 -m pytest -q scripts/tests/test_stato_compito.py -k Calcolo`
    - [ ] tre thread hanno dichiarato uno Stato dopo il merge
```

`piano_ripresa.py` ignora queste righe; le legge `scripts/stato_compito.py`. La percentuale del compito è `fatti / totale`, arrotondata: con `--esegui` un criterio con comando conta solo se il comando esce 0, senza `--esegui` conta la sua casella. Un criterio spuntato senza comando vale come dichiarato, e il conteggio lo dice. Un nodo senza criteri dà «non calcolabile»: lo Stato si può dichiarare lo stesso, ma la CI lo boccia sul corpo di una PR (salvo `--senza-criteri`).

La regola (Jfs, 5/12): ogni thread aperto dichiara lo Stato del compito alla fine di ogni sotto-compito e prima di ogni sospensione. Il blocco lo scrive lo script, mai a mano:

```
python3 scripts/stato_compito.py dichiara R-160 --fatto "…" --in-corso "…" --resta "…" [--bloccato "…"] [--esegui]
```

che stampa

```
Stato: R-160 · 90% (9/10 criteri)
- Fatto: …
- In lavorazione: …
- Resta: …
- Bloccato su: niente
```

Il nodo di `dichiara` è un `R-nnn` del piano, `nuovo` o `nessuno` seguito da un motivo (`nessuno (solo una domanda)`); qualunque altro testo è rifiutato. Per `nuovo` e `nessuno …` non c'è un nodo da cui calcolare: il blocco esce con «Stato: nuovo · non calcolabile», senza conteggio, e `verifica` non ne chiede i criteri. Un `R-nnn` che non è nel piano è rifiutato. Un `R-nnn` che c'è ma non ha «Criteri:» è accettato e dà «non calcolabile», con una nota su stderr; a bocciarlo è `verifica` (la CI), salvo `--senza-criteri`.

Nel blocco, `(k/n criteri)` dice quanti criteri sono fatti sul totale e la percentuale è `k/n` arrotondata. Il blocco di un nodo non calcolabile non porta il conteggio. `verifica` ricalcola entrambi e rifiuta una percentuale o un conteggio diversi da quelli calcolati, e un blocco che parla di un nodo diverso dalla riga `Nodo:` del testo.

I campi, dal codice di `problemi_campi`:

| Campo | Regola |
|---|---|
| `--fatto`, `--resta` | Obbligatori. Rifiutati se vuoti, sotto i quattro caratteri o segnaposto (`tbd`, `todo`, `n/a`, `boh`, `vari`, `lavoro`, `…`, `niente`, `nessuno` e simili). |
| `--resta` | «niente» (o «nulla», «nessuno», «nessuna») è ammesso solo con il nodo al 100%; sotto, o con un nodo non calcolabile, è rifiutato. |
| `--in-corso` | Obbligatorio come opzione. «niente» è ammesso a qualunque percentuale; il resto segue la regola di `--fatto`. |
| `--bloccato` | Facoltativo: se manca vale «niente». Vuoto è rifiutato. Le sole risposte che dicono «non sono bloccato» sono `niente`, `nulla`, `nessuno`, `nessuna`; qualunque altra deve dire su che cosa, con almeno quattro caratteri e non un segnaposto. |

`--momento` (`subtask`, `sospensione`, `fine`; predefinito `sospensione`) finisce solo nel registro. `--percento N`, se la scrivi, deve essere quella calcolata. Ogni rifiuto (con i primi problemi trovati, al massimo 3) e ogni Stato finiscono nel registro `stato-compito.jsonl` (in `/mnt/project-files/consumi/` se scrivibile, altrimenti `.claude/.stato-compito.jsonl`, fuori dal repo; la variabile `STATO_COMPITO_REGISTRO` lo sposta). Sul server MCP `dichiara`, `calcola`, `verifica`, `registro` ed `elusi` partono perché il manifest non li dichiara scriventi; `dichiara` aggiunge comunque una riga al registro.

I tre livelli che impediscono di aggirarla:

| Livello | Dove | Che cosa fa |
|---|---|---|
| Hook | `Stop` e `SubagentStop` in `.claude/settings.json` | Un turno che ha modificato file, fatto commit o push, o scritto a una persona o a un altro thread non si chiude senza un `stato_compito.py dichiara` riuscito nello stesso turno. Blocca fino a tre volte di fila, poi lascia passare (valvola contro i blocchi senza uscita) e scrive «eluso» nel registro, con un id, e il file `plans/stato-compito/elusi/<id>.json` nel repo della cartella di lavoro. Su un errore suo lascia passare e scrive «errore». |
| Push | `PreToolUse` su Bash in `.claude/settings.json` (`stato_compito.py hook-push`) | Prima di un `git push` scrive i file degli elusi di questa sessione che non sono né nel working tree né nella storia del ramo che si pusha (nodo dall'ultimo Stato o dal «Nodo:» dei commit del ramo) e ferma il push finché un file in `plans/stato-compito/elusi/` non è committato. |
| CI | job del piano in `piano.yml` | `stato_compito.py verifica --esegui` sul corpo di ogni PR aperta dal 5/12 alle 09:00 UTC: il blocco deve esserci, completo, sul nodo della PR, con la percentuale che torna eseguendo i comandi dei criteri sul codice della PR (il job installa `requirements-dev.txt` come `ci.yml`). Su ogni PR, `stato_compito.py elusi --base SHA` fallisce se un commit del ramo ha aggiunto un file eluso, anche poi cancellato, che in HEAD non ha `<id>.sanato.json`. |
| Giro | `sveglia_coordinatore.py --stato-compito FILE` | Un thread working senza Stato da più di `stato_max_min` (120) minuti, o che ha eluso il hook, riceve l'azione `stato`. Un thread non risolto con un eluso nelle ultime `eluso_ore` (24) riceve l'azione `eluso`, che entra fra le trovate del giro. |
| Giro | `sveglia_coordinatore.py` (R-140, passo e) | Con `--piano` la sveglia propone `avvia` per i nodi pronti (Dip tutte `[x]`, senza thread né PR, al più 2 per giro e 4 thread working), `visto` per i nodi con la PR già su main e `collega` per i thread e le PR senza nodo (nodo esistente, nodo nuovo con il prossimo id, o thread superato). `--eseguite CHIAVE=PROVA` rifiuta una chiave senza prova (`msg:`, `stato:`, `pr:`, `nodo:`, `visto:`, `salto:motivo`); il giro dopo cerca l'effetto e, se manca, l'azione torna come `non_provata`. La coda dei merge salta le PR che aspettano Jfs (`aspetta_jfs` o una card aperta). Il registro dei giri ricorda `sospese`, `non_provate` e `avanzamento`; `--misura FILE` conta per giorno azioni ripetute, con e senza prova, avvii e Visti. Il campo `Milestone` dei nodi, quando c'è, dà l'avanzamento per milestone. |

La sanatoria (dal server MCP non parte: il manifest la vieta con `mcp_vietati`, anche con `--allow-write`): `python3 scripts/stato_compito.py sana ID --motivo "…"` scrive `<id>.sanato.json` accanto all'eluso, rifiuta un motivo vuoto, segnaposto o sotto i 20 caratteri e un id che non ha il suo file nel ramo. Chi dichiara lo Stato in un thread usa `dichiara --esegui`, così la percentuale è quella che la CI ricalcola.

**I limiti.** La sanatoria la può scrivere chiunque abbia il ramo, anche il thread che ha eluso: non è impedita, è resa visibile (nel diff, nell'avviso della CI e nel giro). L'hook sul push vede solo i push fatti con il Bash di Claude Code: un push da un'altra shell o dall'API non porta il file, e il giro resta l'unico segnale. Un criterio il cui comando ha bisogno di file fuori dal repo (per esempio `/mnt/project-files`) in CI fallisce: va scritto senza comando o con un comando che giri nel checkout. Il hook riconosce il lavoro dagli strumenti usati; un turno che lavora solo con comandi Bash che non sono commit, push o scritture con `gh api` non viene fermato. Il tetto di tre blocchi esiste perché un hook che non lascia mai uscire ferma il thread: l'elusione resta possibile, ma lascia un file che blocca la PR finché qualcuno non firma una sanatoria.

**Release e spostamenti** ([ADR-0205](../../plans/adr/ADR-0205-le-milestone-non-vanno-in-stallo.md)). `--check` boccia un nodo su una release precedente a quella di una dipendenza aperta; avvisa per i nodi `[!]` su una release (salvo `Blocca-release: sì`), le dipendenze senza release e i nodi con due frecce in `Spostato: vA→vB→vC`.

## 3. I modi di `piano_ripresa.py`

Un solo modo agisce per chiamata, ed è il primo che trova nell'ordine in cui `main()` li controlla: `--hook`, `--chiude-in`, `--bozza-corpo`, `--sezioni-in`, `--nodo-in`, `--diff-nodo`, `--visto`, `--promozioni`, `--proponi` e `--schede-promozione`, `--colloca` e `--colloca-misura`, `--ramo`, `--potatura`, `--ricostruisci`, `--stato`, `--misura-mensile`, la famiglia del README, `--paralleli`, `--ordine`, `--rientro`, `--milestone`, `--mermaid`, `--check`, e infine la tabella. Conseguenza pratica: `--stato --check` stampa lo stato e non controlla niente. Solo `--ordine`, `--rientro` e `--mermaid` si comportano diversamente con `--check` (vedi la tabella).

Opzioni generali: `--piano FILE` (predefinito il piano di `plans/`), `--oggi AAAA-MM-GG` per misure ripetibili, `--radice DIR` per i test, `--thread FILE` (un `.tsv` con titolo, stato e ultimo movimento, oppure un elenco JSON di titoli), `--thread-fonti FILE.json` (vale solo con `--thread --check`). Uscite comuni: 0 integro o solo misura, 1 registro rotto o controllo fallito, 2 errore d'uso (file mancante, data o JSON illeggibili, TSV senza righe di dati o con una riga senza titolo o stato, `--visto` su nodo inesistente, marcatori del cruscotto assenti).

| Comando | Che cosa fa | Esito | Test che lo prova |
|---|---|---|---|
| `piano_ripresa.py` | Tabella: punti, % chiusi, caselle, età (mediana, massima, oltre 30 giorni), non verificabili, fermi, pronti, in corso, deriva. | 0 anche se il registro è rotto (è una misura) | `Metriche::test_misura_senza_check_esce_0_anche_se_rotto` |
| `--json` | Stesso contenuto in JSON: chiavi `metriche`, `ondate`, `deriva`, `errori`, `punti`. | 0 | `Metriche::test_json` |
| `--check` | Il cancello di forma (sezione 4). Stampa `ERRORE …`, poi `integro` o `rotto` e gli avvisi. | 1 se c'è un errore, altrimenti 0 | `Forma` (undici test), `PianoVero::test_il_piano_del_repo_e_integro`, `test_schema_versionato`, `test_ordine_di_costruzione`, `test_canali_si_sale_di_uno`, `test_campagna_non_blocca_la_piattaforma`, `test_ciclo_con_graphlib`, `test_avviso_budget_solo_conteggio` |
| `--github` | Con la tabella, `--json` o `--rientro`: legge le PR aperte con `gh api` e dice quali non sono citate nel piano. Senza `--github` la deriva si legge da `plans/lavoro-in-corso.json`. Con `gh` assente o in errore scrive «non misurata». | non cambia l'uscita | nessun test lo esercita (verificato cercando `github` nel file di test: compare solo nel percorso di `piano.yml`) |
| `--mermaid` | Stampa il grafo dei punti per ondata, con le dipendenze come archi e le caselle come classi di colore. | 0; con `--check` esce 1 se rotto | `Grafo::test_mermaid`, `test_check_con_mermaid_o_rientro_esce_1_se_rotto` |
| `--ordine` | Cinque blocchi: pronti a partire (aperti o in corso con tutte le `Dip` fatte, per `Ordine`), la sequenza concordata (ogni nodo con `Ordine` non chiuso, pronto o con le dipendenze che lo fermano), punti che attendono Jfs con la loro card, conteggio dei fermi solo per un nodo in sospeso, conteggio dei bloccati da una dipendenza aperta. Un pronto con una PR già su main senza «Chiude: sì» (letta da `git log`) è marcato «serve il Visto». | 0; con `--check` 1 se rotto | `test_ordine_elenca_pronti_e_bloccati`, `test_ordine_check_esce_1_se_rotto`, `test_sospeso_non_blocca_gli_altri`, `test_ordine_segue_il_campo_ordine`, `test_sequenza_dice_che_cosa_ferma`, `test_ordine_non_numerico_boccia_il_check` |
| `--paralleli N` | Sceglie fino a N nodi da avviare insieme (R-146). Parte dai pronti di `--ordine`, nello stesso ordine; scarta il nodo `[~]` o con `Thread:` (già preso), quello che dipende da un nodo scelto (anche indirettamente) e quello che dichiara un file in comune con un nodo scelto o con un filone non fermo di `plans/lavoro-in-corso.json` (campo `repo`; senza il file lo dice). I file di un nodo sono i percorsi fra apici inversi in titolo, `Fonte`, `Chiusura` e `Misura`; piano, CHANGELOG, INDEX, memoria storica e README non contano. Il tetto è il verdetto di `contatore_token.decidi`: ATTENDI stampa «ATTENDI: motivo»; AVVIA k propone min(N, k); senza registro leggibile è ATTENDI. Con una lettura delle finestre di meno di 30 minuti il verdetto viene dalla settimana (sotto 0,70) e dalle 5 ore (sotto 0,75); senza, dall'euristica sul costo di ADR-0163 (R-152, ADR-0166). Con `--json`: `verdetto`, `scelti`, `scartati`, `rami`, `esito`. | 0 con almeno un nodo; 3 con ATTENDI o nessun nodo; 1 con `--check` se rotto; 2 se N < 1 | `Paralleli` (conflitto di file, dipendenza anche indiretta, thread attivo, tetto k minore di N, ATTENDI, `--json`) |
| `--colloca "<testo>"` · `--colloca-modo auto\|base\|completo` | Dice dove entra una richiesta nuova (R-139, canale *unstable*). Ha due modi e l'uscita dichiara sempre quello usato (`modo`). **Base**: due voti in sola stdlib su titolo e `Chiusura` di ogni nodo (parole ridotte ai primi 6 caratteri), Okapi BM25 (k1 1,5, b 0,75; i tre nodi più vicini votano l'ondata) e Complement Naive Bayes (alpha 1, TF-IDF sublineare, uguale a `ComplementNB` fino a 1e-15); 0,13 s a richiesta. **Completo** (S10, `scripts/colloca_ml.py`): la media a pesi uguali di dieci voti, Complement NB su parole e su caratteri, kNN con BM25 (bm25s), kNN a n-grammi, LinearSVC su parole e su caratteri, regressione logistica sulle parole, regressione logistica su multilingual-e5-small, kNN su e5, kNN su paraphrase-multilingual-MiniLM-L12-v2; librerie scikit-learn, bm25s, MAPIE (per il conformale delle misure) e sentence-transformers, import pigri (`--hook` e il base restano stdlib), modelli letti dalla cache locale alla revisione fissata e mai scaricati, semi e thread fissi, due esecuzioni danno lo stesso JSON; circa 30 s a richiesta, a freddo. `auto` (default) usa il completo se `colloca_ml.disponibile()` dice che librerie e modelli ci sono, altrimenti il base, e scrive il motivo in `ripiego` («mancano: …»); lo stesso se il completo fallisce a metà. `base` forza lo stdlib. `completo` forzato senza il necessario scrive su stderr che cosa manca e **esce 2**. Per entrambi: l'ondata consigliata è il massimo della media, la fiducia è quel massimo. Le costanti sono per modo (`COSTANTI_COLLOCA`): base soglia 0,44 (`SOGLIA_COLLOCA`), Platt `a` 6,7 e `b` −2,5, `q` conforme 0,94; completo soglia 0,36, Platt `a` 8,0 e `b` −2,6, `q` 0,86; ricalcolate con la stessa procedura sul proprio motore e valide per richieste brevi come un titolo (con testi lunghi non reggono nel completo). Risponde con la probabilità stimata (calibrazione di Platt), le ondate possibili (insieme conformale LAC, alpha 0,2, `CONFORMALE_ALPHA`: le ondate con punteggio almeno 1 − q; una sola vuol dire poco dubbio), il tipo (espansione di un nodo, foglia nuova, ramo nuovo; confini 0,30 e 0,10 sul punteggio normalizzato, non misurati), i tre nodi più vicini, le posizioni per ondata e il prossimo `R-nnn` libero. Sopra la soglia del modo l'azione è `aggiungi`; sotto, la collocazione è dubbia e l'azione è `card`. Non scrive nel piano. Con `--json` stampa l'esito intero: `modo`, `modo_richiesto`, `ripiego` (solo se c'è stato), `azione`, `soglia`, `fiducia`, `probabilita`, `ondate_possibili`, `punteggi`, `tipo`, `padre`, `vicini`, `posizioni`, `prossimo_id`. Il tempo va su stderr. Perché è fatto così: [spiegazione](../explanation/COLLOCAZIONE-DELLE-RICHIESTE-PERCHE.md), [ADR-0180](../../plans/adr/ADR-0180-la-collocazione-delle-richieste-e-la-media-di-dieci-voti-standard-con-il-modo-base-come-ripiego.md); come si installa il completo: [guida](../how-to/GUIDA-MISURA-COLLOCA.md). | 0 sopra soglia; 3 sotto (anche senza parole in comune col piano); 2 col completo forzato senza librerie o modelli | `Colloca`, `CollocaModi`, `CollocaBm25s`, `CollocaMapie`, `CollocaCompleto` |
| `--colloca "<testo>" --colloca-card` · `--colloca-registra` | La card di scelta per l'esito dubbio (uscita 3): una scelta, le prime ondate possibili con la probabilità stimata, il nodo padre più vicino come consigliata, le altre ondate possibili dette a parte; con `--json` la card, che è anche il campo `card` del `--json` di `--colloca` quando l'azione è `card`. Sopra la soglia stampa «nessuna card» ed esce 0. Non posta niente: lo fa il coordinatore. `--colloca-registra` accoda la collocazione al registro (sotto). | 0 sopra la soglia («nessuna card»); 3 sotto; 2 se manca `--colloca` o se il modo `completo` forzato non è disponibile | `CollocaCard` |
| `--hook-prompt` | Evento `UserPromptSubmit` su stdin (registrato in `.claude/settings.json`, timeout di sistema 10 s). In `main()` è il secondo evento letto, subito dopo `--hook` e prima di aprire il piano: legge l'evento, poi il piano da `RADICE`. Alla prima richiesta di un thread chiama `colloca` in modo base (`HOOK_COLLOCA_MODO`: il completo costa circa 30 s e non ci starebbe) con timeout proprio di 5 s (`HOOK_COLLOCA_TIMEOUT`) e, secondo `HOOK_COLLOCA_AZIONE`, SUGGERISCE (ondata, tipo e prossimo id come `additionalContext`, con il comando `--colloca-esito` da lanciare quando il nodo nasce) o SCRIVE il nodo nel piano. Sotto la soglia di suggerimento (`SOGLIA_COLLOCA`, 0,44 nel base) scrive «dubbio» e rimanda a `--colloca-card`. Una volta per thread (marcatore per `session_id` in `/tmp/piano-colloca`; senza `session_id` l'hook non fa niente). Muto su testi sotto 5 parole (`HOOK_COLLOCA_MIN_PAROLE`), «/comando», testi che citano già un `R-nnn` o dichiarano «Nodo:». **`HOOK_COLLOCA_AZIONE`**: `soglia` (predefinito) scrive sopra `SOGLIA_COLLOCA_SCRIVI` (0,60 nel base, `None` nel completo, che non scrive e resta fuori dall'hook) e altrimenti suggerisce; `suggerisce` non scrive mai; `spento` e ogni valore sconosciuto non fanno niente. `COLLOCA_HOOK` vince sulla costante; spengono anche `PIANO_RIPRESA_OFF=1` e il file `.piano-off`. **Condizioni di scrittura**, tutte insieme: prima richiesta del thread, nessun nodo citato o dichiarato, fiducia da 0,60, tipo diverso da «espansione» (se la richiesta somiglia a un nodo che c'è, il thread prende quello: niente doppione), piano in git senza modifiche non committate, stessa richiesta non già collocata oggi (id `C-…` del registro), `controlla` senza errori nuovi dopo la scrittura. Se una cade, ripristino byte per byte del piano e ripiego sul suggerimento (il motivo è nel messaggio). **Il nodo scritto** (non committato): `[ ]`, Padre l'ondata, id libero, Resp «thread (da assegnare)», Milestone `da-collocare`, `Collocato-da: hook C-…` (campo letto dal piano, in `RE_CAMPO`), Chiusura e Misura «da scrivere dal thread», senza Visto, Budget né Thread; il registro lo segna con l'azione `scritto`. **Si annulla** con `git checkout -- plans/PIANO-RIPRESA-ORCHESTRATA.md`, o `git revert` se è committato. Provato in Claude Code 2.1.341 non autenticato: `session_id` presente, `additionalContext` nella trascrizione; non è visto che il modello lo usi. Gli hook della sessione arrivano da `~/.claude/settings.json` (generato da `claude-progetto.sh`), non dal `.claude/settings.json` del repo. | 0 sempre, anche su errore, timeout, JSON illeggibile o piano mancante (un messaggio su stderr, il thread resta libero) | `CollocaHook`, `CollocaHookSoglia` |
| `--colloca-esito ID ONDATA` · `--colloca-esiti [--json]` | Il registro degli esiti, `plans/colloca-esiti.jsonl`, solo in coda. Una riga di collocazione ha: `id` (`C-` più otto cifre esadecimali dell'sha1 di data e richiesta breve: la stessa richiesta nello stesso giorno non si ripete), `data`, `richiesta` (al più 12 parole e 100 caratteri, senza indirizzi, link, `@nome`, id di card `cmsg_…` e numeri di sei cifre o più; i nomi propri scritti in chiaro restano), `modo`, `proposta` (l'ondata), `probabilita`, `fiducia`, `azione` (`suggerito` sopra la soglia di suggerimento, `scritto` se l'hook ha aggiunto il nodo, `card` sotto) ed `esito_reale` (vuoto). Un esito è una seconda riga con solo `id`, `esito_reale` e `data`; per lo stesso `id` l'ultima vince. `--colloca-esito` accetta una lettera di ondata o un `R-nnn` (si risolve nella sua ondata). `--colloca-esiti` dà le collocazioni automatiche (suggerite e scritte, con quante sono scritte), quelle con esito noto, quelle giuste (proposta uguale all'esito) e la percentuale, che manca finché non c'è un esito; le card e quante hanno la consigliata giusta; i senza esito. È la riga «Collocazioni automatiche (R-139)» del job `lunedi` di `piano.yml`. Per un nodo `Collocato-da: hook C-…` l'esito lo scrive `--visto`. Il registro lo committa il thread che ha ricevuto la collocazione, nella PR del suo nodo; `.gitattributes` gli dà `merge=union`. Con `--colloca-esiti` e `--colloca-esito` insieme a `--colloca`, vincono i primi: in `main()` vengono prima. Non scrivono nel piano; `--colloca-esito` scrive solo nel registro. | `--colloca-esiti`: 0 sempre (con registro vuoto stampa «nessuna collocazione registrata»); `--colloca-esito`: 0, o 2 se l'id non è nel registro o l'ondata non esiste | `CollocaRegistro` |
| `--colloca-misura` · `--colloca-modo` · `--solo-dal AAAA-MM-GG` · `--serie titolo\|chiusura15\|fonte` | Misura `--colloca` sul piano con il leave-one-out: ogni nodo è collocato senza se stesso e l'ondata consigliata si confronta con la sua. `--serie` sceglie la richiesta provata: `titolo` (default), le prime 15 parole della `Chiusura`, o `fonte` (il campo `Fonte`, la richiesta com'è stata scritta, solo i nodi con almeno 5 parole di `Fonte`: 84 il 10/12). `--colloca-modo` sceglie il motore come per `--colloca` (con `completo` forzato e senza il necessario, esce 2). Stampa il modo (`modo`, e `ripiego` se `auto` ha ripiegato), la serie, nodi provati, ondata giusta, la base (sempre l'ondata più grande), AURC, automatici sopra la soglia del modo e quanti giusti, la validazione incrociata (10 pieghe per 20 semi, bersaglio di precisione 0,80: soglia mediana, copertura e precisione fuori campione) e l'incertezza: errore di calibrazione prima e dopo Platt con `a` e `b`, quantile `q` conforme, copertura fuori campione, ondate in media, quota di insiemi con una sola ondata, quota di dubbie e, col completo, `mapie_uguale_al_calcolo_a_mano`. Col completo aggiunge `confronto_base`: stesso piano e stessi nodi a paia, AURC dei due modi, differenza con IC95 per ricampionamento dei nodi (1000, `random.Random(5)`), ondate giuste guadagnate e perse, test del segno. `--solo-dal` restringe le prove ai nodi con quel `Dal`. Il corpus è il piano stesso: non ci sono richieste reali con l'ondata decisa a mano. Il 10/12, serie `titolo`, 170 nodi, base 36%. Modo base: ondata giusta 100 (59%), AURC 0,774, 71 automatici (42%) di cui 58 giusti (82%); validazione incrociata soglia 0,44, copertura 43%, precisione 78%; calibrazione 0,150 → 0,039 (a 6,7, b −2,5); conformale q 0,94, copertura 81%, 2,11 ondate, 29% singoli; dubbie 58%. Modo completo: ondata giusta 111 (65%), AURC 0,830, differenza dal base +0,055 con IC95 [+0,020; +0,093] (16 guadagnate, 5 perse, p = 0,027); 101 automatici (59%) di cui 82 giusti (81%); validazione incrociata soglia 0,36, copertura 60%, precisione 80%; calibrazione 0,224 → 0,033 (a 8,0, b −2,6); conformale q 0,86, copertura 80%, 1,84 ondate, 40% singoli; dubbie 41%. Serie `chiusura15`: base AURC 0,766, completo 0,775, differenza +0,009 con IC95 [−0,026; +0,044] (non distinguibile da zero); la validazione incrociata del completo sceglie 0,46 e copre il 34%. Tempi: base 3 s, completo circa 76 s per serie. Per il modo base la chiave `scrittura` dà la soglia di scrittura (0,60) e, per `sopra` (tutto ciò che la supera), `hook` (senza «espansione», cioè ciò che l'hook scrive) e `suggerimento` (da 0,44): automatici, giusti, sbagliati, copertura, precisione con IC di Wilson al 95%; e `cv`, la validazione incrociata annidata con bersaglio 0,90 (soglia mediana, copertura e precisione fuori campione con IC95 bootstrap). Il 10/12, soglia 0,60, titolo: precisione fuori campione 85% [0,73; 0,95], copertura 20%; Chiusura15 87% [0,76; 0,96], 22%; fonte 8 su 8 [0,68; 1,00]. La precisione di almeno 0,80 non è dimostrata: il limite inferiore dell'IC95 sta sotto. Con `--json` stampa il dizionario della misura (con `cv`, `scrittura`, `incertezza`, `confronto_base`). `incertezza.costanti_in_uso` dà errore di calibrazione e Brier con le costanti del codice (Platt `a` e `b`, `q`, soglia) contro la fiducia grezza, la copertura conforme con `q` in uso e precisione e copertura sopra la soglia; `incertezza.deriva` dà la differenza fra le costanti ristimate e quelle in uso, la tolleranza (`DERIVA_TOLLERANZA`) e, oltre quella, un `avviso` «ricalibrare» con le righe suggerite (l'uscita resta 0: la deriva è un avviso, la calibrazione è ciò che il test misura). Come si rifà e quando si ricalcolano le costanti di ciascun modo: [guida](../how-to/GUIDA-MISURA-COLLOCA.md). | 0; 2 col completo forzato senza il necessario | `Colloca` (la misura del base), `CollocaMisuraScrittura`, `CollocaCompleto` (la misura del completo gira con `RS_COLLOCA_LENTO=1`) |
| `--rientro` | Per ogni deviazione, la riga o il comando per riportarla nel piano: PR entrata senza chiusura (i nodi con `Resta-aperto:` sono elencati a parte, col totale che li comprende), PR aperta senza nodo, thread non agganciato, `[x]` senza prova, `[!]` che attende Jfs senza card, `[ ]` aperto da oltre 14 giorni, `[~]` senza thread (solo se si passa `--thread`). | 0; con `--check` 1 se rotto | `test_thread_non_agganciato_e_rientro`, `test_rientro_card_mancante` |
| `--limite N` | Con `--ordine` e `--rientro`: al più N righe per elenco (pronti, sequenza, attese di Jfs, e in `--rientro` ogni tipo di deviazione), poi «… e altri K (`--limite 0` per tutti)». Default 10, `0` = tutte. Nei pronti e nella sequenza il primo nodo pronto senza una PR già su main resta visibile anche oltre il tetto. Il riepilogo del lunedì in `piano.yml` passa `--limite 0`. | 2 se N è negativo | `test_ordine_ha_un_tetto_e_tiene_il_primo_pronto`, `test_rientro_ha_un_tetto`, `test_il_tetto_non_scambia_un_visto_mancante_per_il_prossimo`, `test_il_tetto_di_rientro_vale_per_tipo`, `test_ogni_deviazione_ha_un_tipo`, `test_limite_negativo_esce_2` |
| `--thread FILE` | Insieme a un altro modo: ogni titolo che non compare in `Thread` né nel titolo di un punto diventa un errore. Il formato lo decide l'estensione: `.tsv` è il `thread.tsv` di R-140 (titolo, stato, ultimo movimento; intestazione `titolo<TAB>stato` facoltativa, BOM tollerato); ogni altro nome è letto come JSON, un elenco di stringhe. Nel TSV le righe con stato `done`, `resolved`, `risolto` o `chiuso` si scartano, perché il confronto riguarda i thread aperti: un file con soli thread chiusi esce 0. Un TSV senza righe di dati o con una riga senza titolo o stato esce 2, così un export troncato non passa per «nessun thread senza nodo». | 2 se il file non è un elenco di stringhe, o se è un TSV senza righe di dati o con una riga senza titolo o stato | `test_thread_non_elenco_di_stringhe_esce_2`, `test_stato_con_thread`, `test_thread_tsv_del_piano_titolo_stato_ultimo_movimento`, `test_thread_tsv_con_soli_thread_chiusi_passa`, `test_thread_tsv_senza_righe_di_dati_esce_2`, `test_thread_tsv_senza_tabulazioni_esce_2`, `test_thread_tsv_con_bom_e_thread_di_nome_titolo`, `test_thread_json_non_valido_esce_2_come_prima` |
| `--thread-fonti FILE.json` | Con `--thread --check` (non cambia `--rientro` né `--stato`): i thread che hanno il nodo nel corpo di una PR aperta o nella coda contano come agganciati. Il file è `{titolo: fonte}` o l'uscita JSON della sveglia (`fermi` con `nodi`: i thread in lavorazione non ci sono, vanno nel file `--thread` solo se fermi). | 2 se il file non si legge o non ha quella forma | `test_thread_fonti_aggancia_il_nodo_di_una_pr_o_della_coda`, `test_thread_fonti_illeggibile_esce_2` |
| `--ramo R-nnn` o `--ramo X` | Stampa un nodo con `Chiusura`, `Misura`, dipendenze dirette e figli, oppure tutti i punti di un'ondata. Serve a un thread per leggere solo il proprio ramo. | 0, anche per un nome sconosciuto (lo dice in una riga) | `test_ramo_nodo_e_ondata` |
| `--stato` | Lo specchietto in markdown con formato fisso: punti e %, tabella per ondata, punti in corso, thread attivi (con `--thread`), punti che attendono Jfs, prossimi pronti (nell'ordine del campo `Ordine`, senza i `[~]`), con una riga a parte per i pronti che hanno già una PR su main e aspettano il Visto. | 0 | `test_stato_formato_stabile`, `test_stato_con_thread`, la classe `StatoEOrdine` |
| `--milestone` | Per ogni milestone del registro, due numeri separati: l'avanzamento (punti `[x]` su punti con quel `Milestone`) e la prontezza (criteri veri su criteri). Poi i punti `continuo` e le eccezioni: punti aperti su una milestone già rilasciata, `da-collocare`, senza campo. Con `--json` stampa le stesse chiavi in JSON. La prontezza e il riconoscimento delle milestone rilasciate vengono da `--stati FILE`, l'uscita di `milestone_pronte.py --json`; senza, restano «non misurati». | 0; 2 se `--stati` è illeggibile o manca `plans/milestone.json`; con `--check` 1 se il registro è rotto o c'è almeno un'eccezione (il 9/12: R-031 e R-036, aperti su v1.1.0) | `CampoMilestone` e `RiepilogoMilestone` in `test_piano_ripresa.py` (ADR-0177) |
| `milestone_pr.py` | Le milestone di GitHub sulle PR (ADR-0190, supera il punto 5 di ADR-0177 solo per le PR). `--prova [--tsv FILE]` dice, per ogni PR, milestone e regola senza scrivere; `--scrivi [--da N --a M]` assegna con PATCH a lotti; `--pr N` è il passo del workflow `milestone-pr.yml` (apertura, modifica del corpo, unione). Regola: unita prima del 23/10 `v1.0.0`, fino al 5/12 `v1.1.0`, dopo la milestone del nodo; senza una versione dal nodo (senza nodo, `continuo`, `da-collocare`) la versione che la contiene: fino al 7/12 `v1.1.0`, poi quella che i file toccati sostengono (regole `v1.2.0`, volume e booklet `v1.3.0`, piattaforma `v1.5.0`). `--descrizioni [--stati FILE]` scrive nella descrizione di ogni milestone i nodi fatti su nodi (percentuale di completamento del piano) e i criteri veri. La barra di GitHub misura il lavoro fatto; la prontezza al rilascio resta `--milestone`. | 0; 2 se `gh` o il piano non si leggono | `test_milestone_pr.py` |
| `--potatura` | Candidati: punti non chiusi da oltre 30 giorni, e coppie di titoli con somiglianza superiore a 0,85. | 0 | `test_potatura` |
| `--ricostruisci` | Rilegge gli ultimi 2000 commit di `git log`, cerca righe `Nodo: R-nnn` nel corpo, segnala i nodi con lavoro in git ma non `[x]`, i nodi citati e inesistenti, gli SHA del Visto assenti dal clone. Non scrive. | 0 | `test_ricostruisci_non_scrive` |
| `--misura-mensile` | Una riga per il CHANGELOG: mese, «pezzi persi» (il numero di righe di `--rientro` calcolato senza deriva da PR), punti oltre 30 giorni, punti. | 0 | `test_misura_mensile` |
| `--cruscotto` | Stampa il blocco del cruscotto (un diagramma e una tabella per ondata). | 0 | `test_cruscotto_readme` |
| `--aggiorna-readme` | Riscrive il blocco fra i marcatori. È l'unica scrittura sul README. | 0; 2 se mancano i marcatori | `test_cruscotto_readme` |
| `--check-readme` | Confronta il blocco di `docs/reference/LAVORO-RIMASTO.md` con quello che sarebbe generato. | 1 se sfasato; 2 se mancano i marcatori | `test_cruscotto_readme` |
| `--chiude-in FILE` (o `-`) | Controlla che un corpo con `Nodo: R-nnn` abbia anche `Chiude: sì` o `Chiude: no`, e stampa la riga da aggiungere. `Nodo: nuovo` e `Nodo: nessuno` non la vogliono. | 1 se manca | `test_chiude_in_testo` |
| `--sezioni-in FILE` (o `-`) | Controlla che il corpo abbia in testa il riassunto per chi non legge il diff: le cinque sezioni `## Cosa fa`, `## Perché`, `## Parte del progetto`, `## Come si verifica`, `## Rischi e limiti` di `.github/pull_request_template.md`, ognuna con del testo (un commento HTML non conta), nell'ordine del modello e prima di ogni altra cosa: prima ci stanno solo righe vuote, commenti HTML e righe in corsivo `_…_` come quella d'attribuzione. Un sottotitolo `###` dentro una sezione ne è il contenuto. Titoli e testo dentro un blocco di codice recintato (``` o ~~~) non contano. Una sezione finisce al titolo seguente, a una riga `---` o alle righe `Nodo:`, `Chiude:`, `MS:`. Fonti: il modello delle PR di GitHub e Google eng-practices, «Writing good CL descriptions» (R-158). | 1 se una manca, è vuota, non è in testa o è fuori ordine | `test_sezioni_in_testo`, `test_il_modello_delle_pr_ha_le_sezioni_vuote`, `test_sezioni_nel_codice_recintato_non_contano`, `test_il_riassunto_sta_in_testa_e_nell_ordine_del_modello`, `test_il_modello_compilato_passa`, `test_sottotitoli_e_recinti_dentro_le_sezioni` |
| `--bozza-corpo [BASE]` | Scrive la bozza del corpo della PR dal ramo corrente rispetto a `BASE` (`origin/main`): «Cosa fa» dalle righe nuove di `plans/CHANGELOG.md`, «Perché» dalla voce MS nuova, «Parte del progetto» dai file cambiati raggruppati per area, Nodo e Chiude dai commit. «Come si verifica» e «Rischi e limiti» restano commenti: li scrive chi ha fatto il lavoro (R-158). | 0 | `test_bozza_corpo_dal_ramo` |
| `--nodo-in FILE` (o `-` per stdin) | Controlla che un testo (il corpo di una PR) contenga una riga `Nodo: R-nnn`, `Nodo: nuovo` o `Nodo: nessuno (motivo)`, e che l'id esista. | 1 se manca o l'id non esiste | `test_nodo_in_testo` |
| `--diff-nodo BASE TESTA NODO` | Confronta due versioni del piano e segnala ogni punto diverso da NODO che è cambiato (casella, titolo o campi) o è stato tolto. Con `nuovo` o `nessuno` non segnala i punti aggiunti. Il campo `Ordine` non conta come modifica del nodo (è la sequenza concordata, regola 19 di ADR-0161). Con `--main FILE` (il piano di main) un punto uguale alla sua copia su main non conta: è arrivato da main, ed è il caso del riallineo del ramo di gruppo ([ADR-0169](../../plans/adr/ADR-0169-il-riallineo-del-ramo-di-gruppo-non-risponde-dei-nodi-di-main.md)). | 1 se la PR tocca altri nodi | `test_diff_nodo`, `test_diff_nodo_nessuno_e_nuovo`, `test_diff_nodo_ignora_il_campo_ordine`, `test_diff_nodo_con_main_ignora_i_nodi_arrivati_da_main` |
| `--corpo FILE` | Con `--diff-nodo`: il corpo della PR. Con righe `Visto-lotto: R-nnn · k/n` o `Resta-aperto-lotto: R-nnn` la PR è un lotto di Visti ([ADR-0161](../../plans/adr/ADR-0161-il-lavoro-rimasto-ha-un-registro-con-caselle-e-una-misura.md)): dichiara `Nodo: R-410` e tocca al massimo 10 nodi fra firmati e lasciati aperti. Un Visto cambia solo casella, `Visto:` e caselle di criteri, e i criteri (tutti con un comando) si rilanciano e si confrontano con `k/n`. Un nodo che resta aperto riceve solo `Resta-aperto: `comando` esce N; manca: che cosa`: il comando è un suo criterio e non deve passare. Senza quelle righe vale il controllo di un nodo solo. | 1 se il lotto non rispetta un limite | `LottoVisti`, `LottoRestaAperto` (`-k lotto_visti`) |
| `--appesi` | Elenca i piani aperti (🟡 o 🔵 in `plans/INDEX.md`) che nessun nodo cita e i nodi coi criteri veri, una PR su `origin/main` (senza, `HEAD`), nessun Visto e nessun `Resta-aperto:` ben scritto sulla riga «Padre:» (per un nodo con criteri a comando deve nominarne uno, con esito e «manca:»). In testa al conto stampa quanti nodi con PR entrata sono senza Visto, e quanti di quelli hanno «Resta-aperto:»: restano nel totale. **Esegue i comandi dei criteri**, in parallelo (circa 3 minuti il 30/12). Nella CI è un avviso non bloccante. | 0; con `--check` 1 se restano nodi da firmare; 2 se git non si legge | `Appesi`, `RestaApertoNelConto` (`-k appesi`) |
| `--senza-prove` | Con `--appesi`: non esegue niente e conta ogni nodo con criteri tutti a comando, PR unita, senza Visto né motivo, anche se la prova fallirebbe. È il criterio di R-410. | come `--appesi` | `AppesiSenzaProve` |
| `--visto NODO PR SHA CHI` | Mette `[x]` sul nodo e scrive `Visto: #PR · SHA a 8 caratteri · data · CHI`. Scrive il file. Se una dipendenza del nodo non è `[x]` non scrive niente e stampa «in attesa di R-nnn» (R-142): il job `visto` lo tratta come attesa. Se il nodo ha `Collocato-da: hook C-…`, registra anche l'esito della collocazione in `plans/colloca-esiti.jsonl` (la radice dei suoi `Padre`, come `--colloca-esito`): una volta sola, in silenzio se mancano registro o id, senza mai bloccare il Visto. | 0; 2 se il nodo non c'è; 3 se attende una dipendenza | `test_visto_al_merge`, `test_visto_fuori_ordine_resta_in_attesa` |
| `--promozioni` | Per ogni nodo `testing` o `stable` ancora aperto: `PRONTO`, `ASPETTA JFS` (a un nodo diretto a `stable` manca solo il suo visto) o i motivi per cui è fermo (le «excuses»). Accetta `--corse N` e `--blocchi R-001,R-002`. | sempre 0 | `test_promozione_unstable_testing_per_urgenza`, `test_promozione_ferma_per_blocchi_e_sotto_aperto`, `test_promozione_a_stable_vuole_corse_e_visto_di_jfs` |
| `--schede-promozione` | Stampa una scheda per ogni nodo `ASPETTA JFS`: domanda, misura, che cosa cambia, scelte, consigliata e la riga `Scheda-ok:` da scrivere dopo l'invio. Accetta `--corse` e `--blocchi`; `--corse` è obbligatorio (senza, esce 2). Non invia niente e non scrive nel piano. Falsi allarmi e +5% di tempo vanno letti dai log prima di inviare ([ADR-0099](../../plans/adr/ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md), addendum 2026-12-23). | sempre 0 | `test_scheda_di_promozione`, `test_nessuna_scheda_lo_dice` |
| `--proponi NODO` | Se il nodo è pronto scrive `Promozione: data` e basta; non cambia canale. | 1 se non è pronto | `test_proponi_scrive_solo_il_nodo_e_non_due_volte` |
| `--hook` | Legge su stdin l'evento dell'hook e decide se fermare un `git push` (sezione 5) o un comando che crea una PR o ne riscrive il corpo (`gh pr create` o `gh pr edit`, `gh api` su `.../pulls[/N]` con `body=`) quando il corpo non ha le cinque sezioni di `--sezioni-in` (R-158). Un corpo che non si legge senza eseguire niente passa, e lo controlla la CI sul corpo pubblicato: un valore con un'espansione di shell (`"$BODY"`, `"$(cat f)"`), `--fill`, `gh api --input`, `gh -R owner/repo pr …`, un file relativo dopo un `cd`. | 0 passa, 2 blocca | classe `Hook`, `test_interruttore_spegne_l_hook` |

Nota sul Visto. Il controllo sul `Visto` verifica che nel testo ci sia un numero di PR o una parola esadecimale lunga abbastanza; non verifica che la PR esista né che sia unita. Lo dice anche il piano (§9-ter, limiti dichiarati). `--ricostruisci` controlla solo che lo SHA sia nella storia del clone locale.

Nota sulla ricostruzione. `--ricostruisci` legge i messaggi di commit, non i corpi delle PR e non i thread. Un commit con `Nodo: R-nnn` su un nodo ancora aperto produce comunque la segnalazione «ha lavoro in git ma non è [x]»: è un promemoria, non una prova di errore.

Nota sulla misura mensile. I «pezzi persi» sono una stima: contano le righe di `--rientro` senza la deriva da PR e senza i thread, quindi comprendono `[x]` senza prova, `[!]` senza card e punti aperti da oltre 14 giorni, ma non il lavoro che il registro non può vedere.

## 4. I controlli di `--check`

Ogni voce è un errore e fa uscire 1. Gli errori che dipendono dalle ondate valgono solo se il piano ne contiene almeno una.

| Controllo | Errore segnalato |
|---|---|
| Id | id doppio; casella diversa da spazio, `~`, `!`, `x` |
| Campi | manca uno fra `Resp`, `Dip`, `Dal`, `Chiusura`, `Misura`; `Dal` non è una data |
| Misura | né un comando fra apici inversi né «non verificabile» |
| Canale | valore diverso da `unstable`, `testing`, `stable`; un nodo `stable` che non dipende da almeno un nodo `testing`; un nodo `stable` con una `Misura` senza comando |
| Albero | `Padre` mancante (orfano), che non è un'ondata né un punto, o uguale al punto stesso; ciclo nei `Padre` |
| Visto | un punto `[x]` il cui `Visto` non ha una prova |
| Dipendenze | id inesistente; dipendenza da se stesso; punto `[x]` con una dipendenza non `[x]`; punto `[~]` con una dipendenza non `[x]` (ordine di costruzione); ciclo, cercato con `graphlib.TopologicalSorter` della stdlib |
| Milestone | un punto non `[x]` senza `Milestone`; un valore che non è né una versione di `plans/milestone.json` né `continuo` né `da-collocare`; un punto `Ramo: campagna` su una versione |
| Campagna | un punto senza `Ramo: campagna` che dipende da uno con `Ramo: campagna` |
| WIP | più di un punto `[~]` |
| Schema | riga `**Schema**: 1` assente o diversa |
| Collocazione | solo con `--check`: un punto con `Collocato-da: hook C-…` la cui riga di collocazione manca in `plans/colloca-esiti.jsonl` (un esito da solo non basta). Non è in `controlla()` |
| Contenuto | nessun punto letto |
| Thread | con `--thread`: titolo non agganciato a nessun punto |

C'è un solo **avviso**, che non cambia l'uscita: i punti pronti senza `Budget` (il 2/12, 17). `--check` stampa il conteggio e i primi sei id.

Che cosa `--check` non vede: la verità del contenuto. Una casella `[x]` con un `Visto` di forma giusta e una `Misura` falsa passa. Che un nodo sia passato da `unstable` prima di `testing` lo dichiara la `Chiusura`, nessun controllo lo legge. Le ondate non hanno controlli propri: sono calcolate.

## 5. L'hook e l'interruttore

L'hook è registrato in `.claude/settings.json` come `PreToolUse`, nello stesso blocco di `memoria_custode.py --hook-merge`, con timeout di 10 secondi. Lo script riceve su stdin l'evento e ne legge `tool_input.command`.

Si ferma (uscita 2, con il messaggio di rientro su stderr) solo se **tutte** queste condizioni sono vere:

1. il comando contiene un `git push` (cercato con un'espressione regolare, a inizio comando o dopo `;`, `&` o `|`);
2. il ramo corrente non è `main`, non è un `HEAD` staccato e non comincia per `campaign-group`;
3. `git log origin/main..HEAD` ha almeno un commit;
4. nessuno di quei commit ha una riga `Nodo: R-nnn`, `Nodo: nuovo` o `Nodo: nessuno (motivo)`.

Un solo commit con la riga basta a far passare il push. Il messaggio dice quale riga aggiungere e rimanda a `--ordine`.

Quello che l'hook non vede, per come è scritto: un push fatto con gli strumenti `mcp__github__push_files` o `mcp__github__create_or_update_file`, che non hanno un campo `command`; il thread che parte senza «Nodo:» nelle istruzioni sfugge a questo hook, ma lo ferma il cancello degli agenti descritto sotto; un ramo senza `origin/main` (passa). Un errore interno lascia passare il push e lo scrive su stderr.

**Il cancello degli agenti (R-100).** `instradamento_agenti.py --cancello`, registrato come `PreToolUse` su `git push`, `gh pr create|ready` e la creazione di una PR via MCP, ferma con l'uscita 2 un thread che ha una catena scritta (una riga «Catena:») e in cui nessun messaggio a Claude ha la riga «Nodo: R-nnn», «Nodo: nuovo» o «Nodo: nessuno …». Il rilevatore è `piano_ripresa.RE_NODO`, lo stesso della CI. Contano solo i messaggi scritti a Claude: la riga dentro un `tool_result` o in un sottoagente non vale, e un elenco di id («R-100, R-101») nemmeno. Un messaggio arrivato a thread avviato (un relay del coordinatore, una riga della persona) la trascrizione lo scrive come allegato `queued_command` e non come riga `user`: conta anche quello (R-171, `test_nodo_in_un_relay_arrivato_dopo_l_avvio_conta`). Il messaggio dice di chiedere la riga al coordinatore, rimanda a `python3 scripts/piano_ripresa.py --rientro`; la deroga non salta questo controllo, e un thread fuori dal piano scrive «Nodo: nessuno (motivo)». La deroga copre solo la catena (R-384): `--deroga "motivo" --nodo R-nnn` vale per quel nodo, il ramo corrente e una PR, per 24 ore, poi solo per i push di correzione finché la PR è aperta; regola e limiti nella nota R-384 di ADR-0146. Il cancello riconosce come creazione di PR anche `gh api` in POST su `…/pulls`. Un thread senza catena scritta passa, come per la catena: un riconoscimento che sbaglia non ferma mai il lavoro. Provato da test in `test_instradamento_agenti.py`, fra cui `test_senza_la_riga_nodo_il_push_si_blocca_col_rientro` e `test_il_cancello_da_riga_di_comando_esce_2_senza_nodo`. Dopo un riavvio la trascrizione può mancare (R-187): a ogni lettura il cancello scrive nel registro l'evento `storia` della sessione (agenti chiamati e riga «Nodo:»; `--prompt` scrive anche l'evento `nodo`), e se il file manca o è parziale rilegge da lì per `session_id`. Senza trascrizione né registro blocca, anche se non si sa che catena chiedeva il thread; con la trascrizione illeggibile e nessun «Nodo:» nel registro blocca sempre una catena scritta. Limite: il registro è locale al container.

**Interruttore di emergenza.** Tre modi, indipendenti:

| Dove | Come | Che cosa spegne |
|---|---|---|
| Ambiente locale | `PIANO_RIPRESA_OFF=1` | L'hook. Provato da `test_interruttore_spegne_l_hook`. |
| Radice del repo | un file `.piano-off`, ignorato da git (riga 416 di `.gitignore`) | L'hook. Provato dallo stesso test. |
| Repository GitHub | variabile `PIANO_OFF` uguale a `1` | I job di `piano.yml` e quello di `piano-readme-cede.yml`: ognuno ha nel proprio `if` la condizione `vars.PIANO_OFF != '1'`. Non c'è un test per questa variabile. |

Il rollback previsto è: spegnere, aprire una PR che corregge, riaccendere.

## 6. I sette job di `piano.yml` e il workflow che cede

Tutte le azioni sono fissate per SHA con il tag in commento, e `test_il_workflow_chiama_solo_modi_che_esistono` fa fallire la CI se il workflow chiama un'opzione che lo script non ha o un'azione non fissata. Gli altri workflow del repo usano ancora i tag (nodo R-123, aperto). Il workflow parte con `permissions: contents: read`; i due job che scrivono alzano i permessi da sé. Python 3.13, nessuna dipendenza da installare.

| Job | Evento | Permessi | Passi |
|---|---|---|---|
| `controlli` | `pull_request` (aperta, modificata, nuovo commit, riaperta) | `contents: read` | `--check`; `--nodo-in` sul corpo della PR; `--chiude-in` (testing dal 2026-12-02, non bloccante); `--sezioni-in` (testing dal 2026-12-05, non bloccante, saltato anche per gli autori di tipo `Bot`); `--diff-nodo` fra il piano della base e quello della testa, con `--main` (il piano al `merge-base` con `origin/main`) quando la base è un ramo `campaign-group-*` (ADR-0169). Gli ultimi due si saltano per `dependabot[bot]`. Il quarto esce senza errore se il corpo non ha una riga `Nodo:` o se la base non ha il piano. |
| `lotto` (R-409) | `pull_request` il cui corpo nomina `-lotto:`. Nessun `continue-on-error`, nessuna condizione su bot, data o `PIANO_OFF` | `contents: read` | Installa sempre le dipendenze dei criteri e lancia `--diff-nodo --corpo`. Questo job non è fra i controlli richiesti dal ruleset di `main`: la stessa prova è l'ultimo passo di «Validate skills & scripts» in `ci.yml`, che lo è, e ferma il merge. |
| `visto` | `push` su `main` | `contents: write`, `pull-requests: write`, `actions: write` | Ottiene il token dell'App (passo in testing dal 2026-12-02, `continue-on-error`). Una corsa alla volta (`concurrency: piano-visto`). Se è già aperta una PR `piano/visto-*` aspetta. Altrimenti scorre le ultime 30 PR unite, in ordine di numero, e per la prima che ha `Nodo: R-nnn` e `Chiude: sì` con il nodo non ancora `[x]` lancia `--visto`: uscita 3 vuol dire «in attesa di una dipendenza» e passa alla successiva; uscita 0 lancia `--check`, crea il ramo `piano/visto-NODO-PR` e apre una PR in bozza. Non scrive il README. |
| `readme` | `schedule` (`23 */3`), `workflow_dispatch` e `repository_dispatch` `piano-readme` | `contents: write`, `pull-requests: write` | Una corsa alla volta (`concurrency: piano-readme`). Lancia `--aggiorna-readme`; se il blocco cambia e `scripts/piano_corse.py --coda-readme` esce 0 (nessuna PR non bozza in auto-merge, o API muta), lo scrive sul ramo fisso `piano/readme`, apre (o riusa) la PR e attiva l'auto-merge; se dopo l'attivazione la coda non è più vuota lo spegne. Con la coda piena (uscita 3) non tocca niente: il merge dell'ultima PR in coda fa ripartire il job (R-243, ADR-0183). È l'unico scrittore del blocco (R-142). |
| `turno` | `schedule` (`17 5`, `43 6`, `11 8` e `29 10` ogni giorno, UTC) e `workflow_dispatch` con `job=tutti` | `contents: read`, `actions: read` | Con il cron aspetta da 0 a 299 secondi a caso, poi `scripts/piano_corse.py --turno` legge dall'API le corse di `piano.yml` su `main` di oggi e scrive due uscite: `promozioni` è `true` se oggi non c'è ancora una promozione riuscita, `lunedi` se è lunedì e la riconciliazione non è ancora riuscita. La corsa corrente non conta. Con `workflow_dispatch` entrambe sono `true`; con l'API muta valgono `true` nei giorni in calendario, per non saltare (R-157). |
| `lunedi` | dopo `turno`, se la sua uscita `lunedi` è `true` | `contents: read`, `issues: write` | Gruppo `concurrency: piano-issue`, lo stesso di `promozioni`, senza annullare la corsa in coda (R-149): i due job non creano due issue «Stato del piano». GitHub tiene un solo job in coda per gruppo; poiché nella stessa corsa `promozioni` entra nel gruppo solo dopo `lunedi`, un `lunedi` in coda può essere scartato solo dal `lunedi` di una corsa più nuova o da una promozione il cui turno ha già visto il `lunedi` riuscito (R-157). Scrive nel riepilogo del job e nel commento `piano:lunedi` della issue «Stato del piano»: `--stato`, `--potatura`, `--ricostruisci`, `--misura-mensile`, `--rientro`. Non passa `--github` né `--thread`: la deriva viene da `lavoro-in-corso.json` e i thread non si controllano. Ultimo passo: fallisce se l'ultimo commit su `main` ha più di 45 giorni, perché GitHub spegne i cron di un repo pubblico dopo 60 giorni senza attività. |
| `promozioni` | dopo `turno`, se la sua uscita `promozioni` è `true` | `contents: write`, `pull-requests: write`, `actions: write`, `issues: write` | Ottiene il token dell'App come `visto`. Gruppo `concurrency: piano-issue`, lo stesso di `lunedi`; nella stessa corsa parte dopo `lunedi` (`needs: [turno, lunedi]` con `!cancelled()`), così i due job non scrivono insieme nella issue (R-149). Se il ramo `piano/promozione-NODO` esiste già senza una PR aperta, la apre (R-157: un tentativo fallito dopo il push non lascia il nodo fermo); la pipeline gira con `pipefail`, perché un errore di `--promozioni` faccia fallire il job e il tentativo seguente riprovi. Conta le corse riuscite di `piano.yml` su `main` (al più 100) e i titoli delle issue con etichetta `bloccante` che citano un `R-nnn`; stampa `--promozioni` nel riepilogo e nel commento `piano:promozioni` della issue «Stato del piano» (le «excuses»), con in coda `piano_corse.py --misura --giorni 7`: corse attese, riuscite e giorni saltati nei sette giorni prima di oggi; per ogni nodo `PRONTO` crea il ramo `piano/promozione-NODO`, lancia `--proponi`, `--check` e apre una PR in bozza. |

Un workflow a parte, `.github/workflows/piano-readme-cede.yml`, scatta su `pull_request: auto_merge_enabled` di ogni PR che non sia `piano/readme` e spegne l'auto-merge del riallineo aperto, se c'è (R-243, ADR-0183): il riallineo resta aperto e il job «readme» lo rimette in coda alla sua corsa seguente. Dall'11/12 il job non parte più a ogni push su `main`: parte dal cron `23 */3 * * *` (ogni tre ore) o a mano, e con il cron esce senza fare niente se l'ultimo commit su `main` ha meno di 20 minuti (`piano_corse.py --quiete-readme --minuti 20`, che esce 3). Il blocco del README può restare indietro fino a tre ore; nessun controllo della CI pretende che sia allineato. Dal 12/12 (R-259) GitHub fa partire le corse schedule con 12-17 ore di ritardo, e il riallineo lo lancia anche il giro dei 20 minuti: se `piano_corse.py --serve-readme` esce 0 (blocco storto, ultimo riallineo da almeno 3 ore, `main` fermo da almeno 20 minuti) il giro manda `repository_dispatch` con `event_type=piano-readme`, che fa girare il solo job «readme». A mano lo stesso vale con `workflow_dispatch` e `job=readme`; con `job=tutti`, il predefinito, gira anche «turno». Sta fuori da `piano.yml` perché un evento `pull_request` nuovo farebbe ripartire o saltare il job `controlli`. La misura è `piano_corse.py --misura-readme --ore N`: riallinei uniti, minuti dall'apertura al merge e PR in coda colpite, ciascuna con il momento in cui è entrata in coda.

Punti da sapere:

- **Una PR aperta con il token del workflow non fa partire altri workflow.** Misurato sulla #563: le corse di CI e Piano esistono ma finiscono in `action_required`, e il ruleset di `main` chiede quattro controlli di `ci.yml`. Dal nodo R-136 (regola 18) i job `visto` e `promozioni` usano il token di una GitHub App, che non ha questo limite. Per attivarla: crea l'App (solo Contents e Pull requests in scrittura: il ripiego usa il permesso `actions: write` del job, non l'App), installala solo su questo repo, salva l'ID nella variabile di repo `PIANO_APP_ID` e la chiave privata nel segreto `PIANO_APP_PRIVATE_KEY`, meglio come segreto dell'ambiente `piano` (Settings, Environments) con «Deployment branches» limitato a `main`: chi scrive su un ramo e lancia `piano.yml` a mano con un workflow modificato altrimenti legge la chiave (rilievo di Sourcery, vero per ogni segreto di repo). I job dichiarano `environment: piano`, e un segreto di repo continua a funzionare finché non lo sposti. Un'App con permessi insufficienti fa fallire il push o la PR con un errore visibile nel job, senza ripiego: è voluto, una configurazione sbagliata non va coperta. Se manca la variabile o il segreto il passo fallisce senza fermare il job e il ripiego lancia `ci.yml` sul ramo (permesso `actions: write`), con un avviso nel riepilogo. L'azione è fissata per SHA alla v3.3.0 (12 ottobre) e non alla v3.4.0 (18 novembre, di soli 14 giorni), per tenere un margine di anzianità. Un `ci.yml` lanciato a mano salta i passi con `if: github.event_name == 'pull_request'`: i quattro controlli richiesti risultano verdi sul commit, ma quei passi solo da PR non girano nel ripiego. Che variabile, segreto e installazione siano corretti si vede solo da una corsa: la prova è la PR del bot successiva.
- **Il Visto lo scrive una PR, non un commit su `main`.** Il merge di quella PR spetta al coordinatore, che le unisce una alla volta.
- **Le «corse su main» del job `promozioni` sono le corse di `piano.yml` stesso**, quelle di `visto`. Per un componente che non tocca il piano il numero è un indizio e non una prova.
- **La etichetta `bloccante` è un contratto con chi apre le issue**: il job guarda solo i titoli e l'etichetta. Che la lettura funzioni non è provato.
- **Quattro tentativi al giorno, al più una corsa riuscita.** I cron sono 05:17, 06:43, 08:11 e 10:29 UTC (in Italia un'ora dopo d'inverno, due d'estate), mai al minuto 0: a inizio ora GitHub può ritardare o scartare le corse programmate, e una corsa scartata non lascia nessun errore a cui reagire. Il 5/12 la promozione delle 05:00 non è partita (R-157). Il job `turno` rende i tentativi successivi innocui: se la corsa di oggi è già riuscita, i due job si saltano. Se un tentativo in ritardo parte mentre un altro è a metà, entrambi passano il turno e la promozione gira due volte; il danno è nullo perché il commento della issue si riscrive e la PR di promozione si riusa, e la misura lo conta nella colonna `doppie` del JSON. Un giorno senza nessuna corsa riuscita compare il giorno dopo nella tabella «Corse programmate» del commento `piano:promozioni`. Si rilancia a mano con `workflow_dispatch`, che avvia entrambi i job.
- **La issue «Stato del piano»** la crea `scripts/piano_issue.sh` alla prima corsa e la riscrive in due commenti con una marca invisibile; usa il `GITHUB_TOKEN` del workflow, mai l'App. Non si chiude e non si commenta a mano.
- **`client-id` al posto di `app-id`.** La v3.3.0 dell'azione dichiara `app-id` deprecato. Il passo legge `PIANO_APP_CLIENT_ID` e, se manca, ripiega su `PIANO_APP_ID`; il Client ID (comincia con `Iv`) si legge dalla pagina dell'App e non si ricava dall'API con questo token. Che il ripiego sull'ID numerico basti non è provato.

La catena completa, dall'hook al lunedì, e dove ogni cancello può fermare un lavoro:

```mermaid
flowchart TD
  P["git push dal thread"] --> H{"Hook: un commit ha la riga Nodo?"}
  H -->|no| S["Push fermo, uscita 2"]
  H -->|si, o interruttore spento| PR["PR aperta"]
  PR --> C1["controlli: --check"]
  C1 --> C3["--nodo-in sul corpo"]
  C3 --> C4["--diff-nodo: solo il proprio nodo"]
  C4 --> M["Merge del coordinatore, uno alla volta"]
  M --> V{"Corpo con Nodo R-nnn e Chiude: si?"}
  V -->|no| F1["Nessuna scrittura sul piano"]
  V -->|si| V2["Job visto: una PR alla volta, --visto, --check"]
  V2 --> PV["PR in bozza con il Visto"]
  PV --> M2["Merge del coordinatore"]
  L["Cron: 4 tentativi al giorno"] --> T{"Job turno: oggi già riuscita?"}
  T -->|"no, ed è lunedì"| R["Job lunedi: stato, potatura, ricostruisci, misura, rientro"]
  T -->|no| PRO["Job promozioni: --promozioni, corse saltate, poi --proponi"]
  T -->|si| F2["Tentativo saltato"]
  PRO --> PB["PR in bozza per ogni nodo pronto"]
  PB --> M2
```

Il diagramma mostra la catena di cancelli, non quello che è già stato eseguito: `lunedi` e `promozioni` hanno una corsa riuscita solo da lancio manuale, senza cron, e la scrittura del Visto non ha ancora una corsa riuscita.

Una PR del piano verde e completa si unisce da sola (regola 17): messa pronta, si attiva l'auto-merge di GitHub in squash, e GitHub aspetta i controlli obbligatori. Il corpo porta «Nodo: R-nnn» e «Chiude: sì» o «Chiude: no»; senza la seconda riga il Visto non parte, e il passo `--chiude-in` lo dice prima del merge. In testa al corpo stanno le cinque sezioni del modello delle PR, che il passo `--sezioni-in` controlla (R-158). La scrittura del Visto ha girato per la prima volta sul merge della #562, che ha aperto la #563.

## 7. Le soglie di promozione dei canali

Le soglie vivono nello script come costanti (`ETA_URGENZA`, `ETA_STABLE`, `CORSE_STABLE`) e vengono da ADR-0099 e dalle età di Debian. Valgono solo per i nodi che hanno `Canale: testing` o `Canale: stable` e non sono `[x]`.

| Passaggio | Condizioni che `--promozioni` controlla |
|---|---|
| `unstable` → `testing` | Almeno un nodo del canale di sotto da cui il nodo dipende; tutti i nodi `unstable` da cui dipende sono `[x]`; sono passati almeno N giorni dal Visto più recente fra loro, con N per urgenza: `low` 10, `medium` 5, `high` 2; il nodo non è `[!]`; né il nodo né i nodi di sotto compaiono in `--blocchi`. |
| `testing` → `stable` | Le stesse, con N uguale al maggiore fra quello dell'urgenza e 14 (`ETA_STABLE`); inoltre `--corse` presente e almeno 10 (`CORSE_STABLE`); inoltre `Ok: Jfs`, con al più una nota fra parentesi. |
| Manca solo il visto | `ASPETTA JFS`, e `--schede-promozione` genera la scheda. Con `Scheda-ok: data` il nodo risulta fermo con «scheda già inviata» finché non c'è la risposta; con `Ok: no, motivo` la riga dice che Jfs ha detto no. |
| Già proposta | Se il nodo ha `Promozione: data` e nessun altro motivo, risulta fermo con «promozione già proposta». |

Che cosa **non** controlla, rispetto a ADR-0099:

- per `testing`, nessun controllo su licenza, misura prima e dopo, guadagno nominato e ok del DM; vale solo l'età;
- per `stable`, la regola dei falsi allarmi non spiegati, del tempo del job non oltre +5% e dei test non in meno: lo script riceve solo l'elenco `--blocchi`, e non c'è codice che calcoli la misura peggiore (la dichiara chi apre la PR);
- non cambia il canale e non unisce: `--proponi` scrive una data, e l'ok del DM resta una decisione umana.

Il 2/12 e anche oggi `--promozioni` non dà nessun nodo pronto: R-014 non ha una dipendenza del canale di sotto, R-120 e R-128 aspettano R-119 (ancora `[ ]`), R-124 e R-121 aspettano nodi `testing` aperti, e per entrambi mancano le corse misurate e `Ok: Jfs`.

**I canali dentro la CI.** La convenzione dice che ogni passo non bloccante di `ci.yml` porta un commento `# canale: testing dal AAAA-MM-GG`. Oggi i commenti sono due (righe 711 e 821 di `ci.yml`: convertitori su 3.14 e riscontro SRD), contro 16 occorrenze di `continue-on-error: true` nello stesso file. **Nessuno script legge quei commenti**: `--promozioni` lavora solo sui nodi del registro, quindi nessun passo CI sale di canale da solo. I nodi R-128 (il lettore), R-129 (ogni passo e test con il suo canale), R-130 (freschezza di test e CI) e R-131 (audit della CI attuale) sono aperti e sono solo nodi: non c'è codice.

## 8. I limiti dichiarati

I sei limiti dell'automatismo approvati da Jfs il 2/12 (nodi R-109..R-114) e la loro realizzazione:

| Limite | Realizzazione | Dove è corto |
|---|---|---|
| Budget di token per nodo | Campo `Budget`, avviso in `--check` sui punti pronti | È un avviso. Non misura i token letti, e il blocco a due volte il budget non esiste. Solo 4 punti su 103 hanno il campo. |
| Un thread legge solo il proprio ramo | `--ramo` | Nessun controllo che il thread lo usi. |
| Campagna in un sottografo | `Ramo: campagna`, errore se la piattaforma ne dipende | Vale solo per i punti che portano il campo. |
| Potatura mensile | `--potatura` | Elenca i candidati; la potatura vera è una PR con card, a mano. |
| Ricostruzione da git | `--ricostruisci` | Non scrive, non legge le PR. |
| Misura mensile della burocrazia | `--misura-mensile` | È una stima dei pezzi persi. La riga nel CHANGELOG va scritta a mano da gennaio 2027 e non esiste ancora; i blocchi causati dalle regole non li conta nessuno. |

Altri limiti, dichiarati dal piano o trovati leggendo il codice:

- `--thread` confronta titoli: un thread rinominato risulta non agganciato finché il campo non si aggiorna.
- La sveglia del coordinatore (`sveglia_coordinatore.py`, R-140) cerca il nodo di ogni thread non risolto nel campo `Thread:`, nella riga «Nodo:», nel titolo della PR e, per ultima, nella voce di coda con il nome del thread o una riga «Origine:» che comincia con `thread «Titolo»`. Quelli che restano senza nodo vanno in `senza_nodo`, con il nodo più somigliante per parole (soglia 0,45) o «proporre un nodo nuovo»; la sveglia non scrive nel piano. `--check-nodi FILE_GIRI` esce 1 se lo stesso thread è senza nodo negli ultimi due giri che portano il campo, ed esce 0 finché i giri scritti sono meno di due. Sul giro delle 05:53 del 6/12 i thread senza nodo erano 16: 2 con un nodo suggerito (R-015, R-051) e 14 da proporre.
- L'età di un punto parte da `Dal`: un punto toccato ieri e aperto da venti giorni risulta scaduto.
- Le PR e i thread non sono confrontati: la riconciliazione legge git e `lavoro-in-corso.json`; le card e i thread vivono fuori dal repo.
- Il registro è un solo file con scrittore unico (il coordinatore). Se la misura mensile mostrasse conflitti, il punto si riapre con una card; non è mai successo perché il sistema non ha ancora un mese di vita.
- Il registro del 2/12: 103 punti, 3 chiusi (2,9%), 19 non verificabili, 22 fermi, un punto in corso (R-090), nessun punto aperto da oltre 30 giorni. Sono misure di partenza, non obiettivi.

### I test di questa guida

La classe `TestGuida`, in `scripts/tests/test_piano_ripresa.py`, impedisce che le due pagine perdano i pezzi quando lo script o il workflow cambiano:

| Test | Che cosa prova |
|---|---|
| `test_ogni_modo_e_nel_riferimento` | Ogni opzione `--xxx` che `piano_ripresa.py` dichiara con `add_argument` compare in questa pagina come parola intera (`--check` non è soddisfatta da `--check-readme`). |
| `test_ogni_job_e_nel_riferimento` | Ogni job di `piano.yml` è nominato in questa pagina. |
| `test_mermaid_valido` | Ogni blocco `mermaid` delle due pagine comincia con una parola chiave di diagramma ammessa e ha virgolette pari e parentesi tonde, quadre e graffe bilanciate fuori dalle stringhe. |
| `test_pagine_collegate_e_nell_indice` | Le due pagine si rimandano a vicenda e sono elencate in `docs/INDEX.md`. |

**Il limite.** `test_mermaid_valido` non valida la sintassi di Mermaid. Controlla la parola chiave e le parentesi: un diagramma con una freccia scritta male o un nodo duplicato passa. Compilare i diagrammi davvero (con `mermaid-cli`, che vuole Node) è il controllo che il nodo R-081 lascia da decidere. Anche gli altri due test sono meno stretti di quanto sembri: provano che un modo o un job sia *nominato*, non che la riga che lo descrive sia vera.

## 9. Che cosa è codice e che cosa no

Stato per punto, dalla verifica del 2/12 su `main` 2975f898. «Codice e test» vuol dire che esiste un comando e un test che lo prova; «solo regola» che il piano o l'ADR lo scrive e nessun controllo lo vede; «mancante» che non c'è né regola né codice, o c'è soltanto il nodo. I numeri di riga sono quelli della verifica.

| Punto | Stato | Dove | Che cosa manca o non è provato |
|---|---|---|---|
| DAG con Visto e prova | codice e test | `leggi` r.90, `controlla` r.122, `stato_ondate` r.217, `mermaid` r.360, `metti_visto` r.687, `graphlib` r.55 e r.172 | R-093 resta `[ ]`: manca il Visto. Il passo che lo scrive è stato saltato al merge della #560 e non si sa perché. |
| Documentazione e README a ogni rilascio, con misura | solo regola e nodi | ADR reg. 7; piano §9-bis, R-080..R-085 | Codice: solo il cruscotto (r.638). Manca lo script di misura della documentazione (R-081, non esiste ancora), quindi nessuna misura prima e dopo; manca il passo «revisione della documentazione» in `docs/how-to/RILASCIO.md` (R-080). |
| Hook «Nodo:» | codice e test | `esegui_hook` r.610, `.claude/settings.json` r.49, classe `Hook` | L'avvio del thread senza «Nodo:» (R-100): nessun hook lo vede. |
| Visto al merge | codice e test | `--visto` r.687, job `visto` r.60 | Una corsa reale, scrittura non provata (R-125). |
| Nodi scaduti | codice e test | `rientri` r.237, `--rientro`, job `lunedi` r.109 | Il job è girato solo a mano il 3/12: rosso alle 07:01Z (issue disattivate, HTTP 410), verde alle 07:33Z. Il cron non ha ancora una corsa. |
| Riconciliazione | parziale | `deriva` r.417, `--ricostruisci` r.536 | Confronta con git e PR, non con thread e card (R-104). |
| Cruscotto nel README | codice e test, in CI | `cruscotto` r.638, dal 2026-12-10 in `docs/reference/LAVORO-RIMASTO.md` (prima README r.224), `--check-readme` non più in `piano.yml` (R-142) | |
| Messaggi di rientro | codice e test per ciò che si legge da file | §9-quater, `rientri` r.237 | Thread all'avvio (R-100), deroghe come nodi (R-106). |
| Card al coordinatore e merge serializzati | codice e test per l'ordine e il controllo «solo il proprio nodo» | `ordine` r.342, `diff_nodo` r.670 | La coda di merge e le card per nodo generate dal registro (R-108) non ci sono. |
| Sei limiti | codice e test per tutti e sei | Budget r.83 e r.476, `--ramo` r.491, `Ramo: campagna` r.178, `--potatura` r.517, `--ricostruisci` r.536, `--misura-mensile` r.704 | Il budget non misura i token; avviso su 17 punti pronti senza campo. |
| Python 3.14 e 3.15 | 3.14 codice in CI non bloccante; 3.15 solo regola | `ci.yml` r.645 (pytest su 3.14, UserWarning come errori), r.713 (convertitori) | 3.15 mai misurata: l'installazione era stata bloccata. 3.14 non è promossa. |
| `graphlib` e Projects | `graphlib` codice e test; Projects nodo senza card | r.55 e r.172; R-096 | La scelta fra file e GitHub Projects è di Jfs. |
| Specchietto di stato | codice e test | `stato` r.569, `piano.yml` r.127 | Lo pubblica il coordinatore a richiesta. |
| Tecniche per i token | solo regola e nodi | ADR reg. 15; R-115..R-118 | Nessun codice. Fatti a parte: `--ramo`, `--stato` compatto, avviso `Budget`. |
| Nodi in sospeso che non bloccano | codice e test | `ordine` r.342, `test_sospeso_non_blocca_gli_altri` | |
| Thread per nuovi tool, agenti, skill | solo regola | ADR reg. 14 | Nessun controllo. |
| Canali e promozione (Debian, Bodhi, «excuses») | codice e test | `promozioni` r.267, `metti_promozione` r.326, job `promozioni` r.142 | Il job è girato solo a mano il 3/12 (rosso per le issue disattivate, poi verde alle 07:33Z); il cron non ha una corsa. Etichette `bloccante` e misura peggiore le passa chi lo lancia. |
| Sei difese | codice e test per le prime cinque | interruttore r.605-607 e `PIANO_OFF`, `test_ordine_di_costruzione`, schema, `--diff-nodo`, `contents: read`, azioni per SHA | La sesta (stato nel repo) è provata solo dai comandi, non da un coordinatore nuovo (R-127). |
| Tre prove dopo il merge (R-125, R-126, R-127) | mancanti | piano r.690-702 | Evidenza parziale: `controlli` verde sulla #560 e sulla #561, `visto` verde su `main` senza scrivere. `lunedi` e `promozioni` solo a mano il 3/12: rosso alle 07:01Z (HTTP 410), verde alle 07:33Z. Il permesso delle Actions non si legge da qui; R-126 è chiuso dalla scelta di Jfs del 9/12 («Lascialo spento»). |
| CI e test nei canali | R-128 solo convenzione; R-129, R-130, R-131 solo nodi | `ci.yml` r.711 e r.821 | Nessuno script legge `# canale:`. |
| Le tre correzioni CI | lettura del verificatore | `eval_metriche.py` r.73 (filtro sklearn, su `main`); `ci.yml` r.645 e r.713 (3.14); `ci.yml` r.823 (riscontro SRD, nella #561 secondo la verifica; non riletto qui) | Il verificatore ha letto «tre correzioni» a modo suo e ha chiesto conferma a Jfs. |
| Decisione | accettata | ADR-0161, riga 3 | Sì di Jfs del 2/12. Il titolo della #560 dice 86 punti, il registro ne ha 103. |

## 10. Che cosa resta da fare, in ordine di peso

1. R-128 senza lettore: il comando che dica quali passi CI sono in testing e da quanto.
2. R-129, R-130, R-131: solo nodi.
3. R-081: manca lo script che misura la documentazione. Questa pagina e la sua pagina gemella non hanno una misura prima e dopo per lo stesso motivo.
4. R-100, R-104, R-106, R-108: la parte che dipende da thread, card e coordinatore.
5. Le prove dopo il merge che restano aperte (R-125, R-127; R-126 chiuso il 10/12).

## 11. Collegamenti

- Perché è fatto così: [PIANO-DI-RIPRESA-PERCHE](../explanation/PIANO-DI-RIPRESA-PERCHE.md).
- Il registro: [`plans/PIANO-RIPRESA-ORCHESTRATA.md`](../../plans/PIANO-RIPRESA-ORCHESTRATA.md), con la descrizione degli automatismi nei §9-quater, §9-quinquies, §9-sexies e §9-ter.
- Decisioni: [ADR-0161](../../plans/adr/ADR-0161-il-lavoro-rimasto-ha-un-registro-con-caselle-e-una-misura.md), [ADR-0099](../../plans/adr/ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md), [ADR-0100](../../plans/adr/ADR-0100-il-rilascio-e-una-pr.md).
- Registro dei tool: [`docs/tools/README.md`](../tools/README.md).
