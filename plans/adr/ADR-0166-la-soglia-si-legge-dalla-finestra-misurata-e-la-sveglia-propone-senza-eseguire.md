# ADR-0166 — La soglia si legge dalla finestra misurata, e la sveglia propone senza eseguire

**Stato**: proposta (2026-12-03): le soglie sono di Jfs (3/12, 10:58 ora di Roma), i tre gradini sono stati concordati col coordinatore; i valori del gradino b e c vanno confermati con Jfs
**Data**: 2026-12-03
**Decisione-fonte**: Jfs, 3/12: la settimana sotto il 70%, la finestra di 5 ore sotto il 75%; e, alle 10:22Z, la richiesta di una sveglia del coordinatore riusabile in altri progetti
**Rapporti**: nodo R-152 di `plans/PIANO-RIPRESA-ORCHESTRATA.md`; supera in parte [ADR-0163](ADR-0163-il-coordinatore-conta-i-token-prima-di-avviare-thread-in-parallelo.md) (il budget stimato diventa il ripiego, non la regola); canali di [ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md)

## Contesto

ADR-0163 contava il costo equivalente API e lo confrontava con un budget di 300 $ inventato. Lo dichiarava: nessun campo di `get_session` dà la quota residua del piano. Ma `claude -p` in formato stream-json emette un `rate_limit_event` con l'utilizzo delle due finestre dell'abbonamento, la settimana (`seven_day`) e le cinque ore (`five_hour`), ciascuna con `utilization`, `status` e `resetsAt`. È la misura che mancava. Una trace di prova (fixture `stream_json_rate_limit.jsonl`) dà settimana 0,11 e 5 ore 0,31.

Due cose restavano scoperte. Una soglia sul budget stimato non dice nulla sui thread già partiti: ADR-0163 lo ammetteva e rimandava la pausa a R-152. E il coordinatore, a ogni sveglia, deve ancora leggere a mano chi ha finito, chi si è fermato per un limite d'uso e chi consuma troppo.

## Decisione

1. **La soglia si legge dalla finestra misurata.** `contatore_token.py` ha due sottocomandi nuovi: `finestre FILE` registra l'ultima lettura da una trace, `sonda` lancia una chiamata minima a `claude -p` (consuma quota) e la registra. `verdetto` non avvia se la settimana è a 0,70 o più, o le 5 ore a 0,75 o più. Sotto soglia, k è quanto ci sta coi costi per thread di `consumi.json`. Una lettura più vecchia di 30 minuti, osservata nel futuro o già azzerata non comanda: il verdetto ricade sull'euristica di ADR-0163 e dice che è ricaduto.
2. **Tre gradini di pausa**, con `gradino` (uscite 0, 3, 4, 5):
   - **a**: sopra soglia non si avvia nulla;
   - **b**: a soglia più 0,05 su una delle due finestre si mettono in pausa i thread non urgenti fino al reset;
   - **c**: con le 5 ore a 0,90 o più si usa `interrupt_session`, solo come freno d'emergenza.
   Un thread urgente non si ferma mai.
3. **La sveglia propone, non esegue.** `scripts/sveglia_coordinatore.py` legge i JSON di `list_threads` e `get_session`, il piano, la memoria storica, la coda e il registro, e stampa le azioni: `risolvi` (solo con le prove: nodo chiuso con Visto e una voce di memoria o di coda), `manca` (la prova non c'è, nessun gesto), `riprendi` o `programma` dopo `resetsAt`, `attendi`, `pausa`, `emergenza`, più il campo `avvio` che dice se si può avviare. Le azioni le esegue il coordinatore, con `set_thread_resolved`, `message_thread`, `send_later` e `interrupt_session`. Col gradino non valutabile non si avvia: fallisce chiuso.
4. **La sveglia non conosce il repo.** Un file solo, solo stdlib, con `--installa` e `--check-copia` come il contatore. Id dei nodi, campi del piano, prefisso delle voci di memoria, messaggio di ripresa e registro stanno in un JSON di configurazione; i default sono quelli di RumblingStone.

## Le conseguenze

- Il verdetto poggia su una misura e non su una stima, appena il registro ha una lettura fresca. Finché non ce l'ha, vale ancora l'euristica.
- La pausa ferma anche i thread già partiti, cosa che la sola soglia sugli avvii non faceva.
- Una sveglia che non esegue costa un passo in più al coordinatore, che legge le azioni e le compie. In cambio nessun `risolvi` parte senza prova e nessuna interruzione parte da uno script.
- Prova: 118 test (contatore e sveglia), un test per ognuno dei 6 difetti bloccanti e dei 13 maggiori trovati da una lettura a freddo. Su `verdetto 4` nel registro reale il risultato resta ATTENDI prima e dopo, perché l'istantanea è di 502 minuti; il dopo dichiara il ramo euristica.

## I limiti, detti chiaramente

- **La sonda non è stata provata con un vero `claude -p`.** Il comando in `consumi.json` è INFERRED e vale solo per la forma della trace di prova.
- **Il registro reale non ha righe `finestre`.** Il ramo misurato non ha ancora comandato un verdetto vero.
- **I costi per thread sono INFERRED**: 0,03 della settimana e 0,20 delle 5 ore, da un solo banco a 4 corsie che ha preso 0,09 e 0,81. Vanno ricalibrati con letture vere.
- **Il margine del gradino b (0,05) e la soglia del gradino c (0,90) sono INFERRED** e da confermare con Jfs.
- **Non si sa se lo stato `allowed_warning` esista.** Il codice tratta come non permesso ogni stato diverso da `allowed`.
- **La sveglia non è mai girata sui thread veri**, e non c'è una regola su ogni quanto lanciarla.

Se la prima settimana di letture vere mostra un limite scattato con un verdetto AVVIA, si ricalibrano i costi per thread o si abbassano le soglie; poi ADR-0163 e questa passano ad accettate.

## Aggiornamento del 2026-12-03

### Contesto

Il giorno stesso della prima versione Jfs ha scritto due volte al coordinatore: i thread in attesa del suo risveglio non si svegliano da soli, e come mai se ne erano persi, non c'erano automatismi? La risposta è nei fatti. Il controllo orario del coordinatore portava un elenco fisso di PR, già superato, e non eseguiva niente. Al cambio di coordinatore delle 14:29 nessuno ha ricostruito la coda. La sveglia di questa ADR leggeva i thread ma non le PR, e comunque nessuno la lanciava.

Il caso che sfuggiva è questo: un thread ha finito il turno, la sua PR è aperta e verde, e aspetta solo il via. Per `list_threads` è fermo, per `risolvi` non ha ancora la prova (la PR non è unita), e non compare in nessun elenco.

### Decisione

1. **La sveglia legge anche le PR.** Un ingresso nuovo, `--prs FILE`, prende il JSON di `list_prs`. Le PR si abbinano ai thread sul suffisso del `session_id` (`session_X` e `cse_X` sono lo stesso X). Senza `--prs` il comportamento non cambia.
2. **Chi aspetta il via non resta invisibile.** Un'azione nuova, `via`, per le PR aperte del piano o abbinate a un thread. Con la CI verde e il thread non attivo il gesto è `merge`; con la CI non verde, o il thread fermo da più di `attesa_via_min` minuti (20), il gesto è `riavvia`, col testo di `messaggio_via`. Un riavvio a gradino diverso da 0, o non valutabile, porta `consuma=true`. Un thread bloccato con la PR verde è `manca`: serve una persona. Un thread fermo per un limite d'uso resta a `riprendi`, `programma` o `attendi`. Un thread finito con la PR ancora aperta non si risolve: gli tocca il `via`.
3. **Mai una prova inventata.** Una PR del piano senza `session_id`, un thread bloccato con PR verde e un thread finito la cui PR non si vede perché `list_prs` è troncato danno `manca`, con la prova mancante nominata.
4. **Il controllo programmato lancia la sveglia.** Il prompt del coordinatore non porta più un elenco di PR: salva `list_threads` e `list_prs` (limit 100), lancia la sveglia ed esegue ciò che esce. Il prompt standard sta in `/mnt/project-files/consumi/CONTROLLO-PROGRAMMATO.md`, fuori dal repo.
5. **Al cambio di coordinatore la coda si ricostruisce dalla sveglia**, non da un riassunto né da un elenco scritto prima.
6. `leggi_thread` legge ora il formato vero di `list_threads` (`thread_id`, `sessions`, `status_bucket`, `status_category`).

### Conseguenze

- Una PR verde senza chi la guardi esce come `via` al primo controllo, con la sua `posizione` nella coda dei merge.
- La sveglia continua a non eseguire. Il merge resta del coordinatore, uno alla volta, nell'ordine di `posizione`; la prima è «prima in coda». `via` non avvia thread nuovi e non dipende dal gradino.
- Il coordinatore deve ricordarsi di lanciare `list_prs` con limit 100: con l'elenco troncato qualche PR non si vede, e la sveglia lo scrive fra gli avvisi invece di tacere.
- La copia in `/mnt/project-files/consumi/` non conosce `--prs` finché non viene reinstallata con `--installa` dopo il merge. Nel frattempo si lancia la sveglia dal sorgente di un checkout aggiornato.
- Prova: 149 test (contatore e sveglia), erano 118.
- Resta aperto: la sveglia non è ancora girata per un ciclo intero in produzione, e una PR senza `session_id` non si abbina a nessun thread, per quante cure ci si metta nel titolo.

## Secondo aggiornamento del 2026-12-03: i buchi trovati sull'arco 07, e i controlli che li forzano

### Contesto

La sera del 3/12 Jfs ha chiesto al coordinatore perché l'arco 07 non si completasse mai, e poi se le promesse sulla sveglia fossero «solo parole». Sui dati di quella sera (fixture `scripts/tests/fixtures/sveglia-2026-12-03/`) i buchi erano tre:

- il thread dell'arco 07 risultava attivo perché scriveva messaggi, ma il ramo della sua PR (#601) non riceveva commit da più di nove ore: per la sveglia era «working» e la PR veniva saltata;
- la #623 era verde e aspettava il via da oltre due ore, ma non compariva in `list_prs`, troncato;
- Jfs aveva risposto alle card dell'arco 07 (visione ad A6, Bane da scheda, CD 25, niente benedizione duale) e quelle scelte non erano mai arrivate al thread.

Nessuno di questi casi lasciava traccia: la sveglia non sapeva se il coordinatore eseguisse ciò che proponeva, e nessun controllo si accorgeva di una sveglia ferma.

### Decisione

1. **I rami contano più dei messaggi.** Un ingresso nuovo, `--git FILE`, porta per ogni PR l'ultimo commit, la CI, la bozza e i commit avanti e indietro rispetto a main, letti con `gh api`. Una PR che c'è solo lì entra lo stesso (il `session_id` viene da una PR di `list_prs` con lo stesso ramo).
2. **Azioni nuove**: `riavvia` per un thread working il cui ramo non riceve commit da più di `attesa_commit_min` minuti (90), salvo chi aspetta una risposta; `chiudi` per una PR senza commit fuori da main, mai un merge; `inoltra` per le risposte a card che il thread non ha ricevuto; `riproponi` per una card senza risposta da più di 20 minuti. Un `via` che aspetta da più di 20 minuti porta l'etichetta «via o rispondi». Le card si leggono da `--letture`, l'uscita di `read_thread`.
3. **Il registro dei giri.** Con `--giri FILE --scrivi-giro` ogni giro scrive le chiavi delle azioni trovate (`tipo:#pr`, `tipo:id`), mai titoli o testo; chi esegue un'azione la segna con `--eseguite`. Il giro dopo mette fra le azioni `non_eseguita` quelle rimaste senza segno, e `allarme` se l'ultimo giro ha più di 40 minuti. Il registro della routine sta in `/mnt/project-files/consumi/giri.jsonl`.
4. **Un controllo fuori dal coordinatore** (scelta di Jfs, card delle 22:59). La routine manda la coda del registro a `sveglia-giro.yml` con un `repository_dispatch`; il workflow valida le righe con `--accetta-giri` e le tiene come artefatto per sette giorni, senza commit su main. `sveglia-controllo.yml` ogni ora scarica l'ultimo artefatto e lancia `--check-giri`: se manca, se è fermo da più di 40 minuti o porta azioni non eseguite, apre la issue «Sveglia del coordinatore ferma» o commenta quella aperta.
5. **Una routine del progetto ogni 20 minuti**, creata dopo il merge, esegue `/mnt/project-files/consumi/CONTROLLO-PROGRAMMATO.md`: sveglia su tutti i thread, gesti, `--eseguite`, dispatch.

### Conseguenze

- Sulla fixture del 3/12 la sveglia trova i tre casi: `riavvia` per la #601 (573 minuti senza commit), `via` «via o rispondi» per la #623, `inoltra` con le quattro scelte di Jfs. Un test di CI lo tiene fermo.
- La sveglia continua a non eseguire. Cambia che ora un'azione non eseguita si vede: al giro dopo nel registro, entro un'ora nella issue.
- Prova: 170 test fra sveglia e contatore, erano 149.
- Si paga un giro più lungo: `gh api` per ogni ramo e un `read_thread` per ogni thread aperto.

### I limiti

- Le card della chat di progetto, di cui non si sa a quale thread rispondono, non sono coperte da `inoltra`.
- Il permesso del token della routine per `repository_dispatch` non è verificato. Se manca, il controllo orario non trova artefatti e apre la issue ogni ora: fallisce chiuso, e dà fastidio finché non si sistema.
- Il `riavvia` per i commit mancanti salta i thread `need_input` e `review_ready`: un thread che dichiara di aspettare una risposta e non la aspetta davvero resta fuori.
- Il controllo orario vede le azioni non eseguite solo al giro successivo, quindi con fino a un'ora e venti di ritardo.

## Terzo aggiornamento del 2026-12-04: le bozze per scelta e la CI del ramo

### Contesto

Al giro delle 00:41 del 4/12, il primo con la copia reinstallata dopo la #630, la sveglia ha proposto cinque `via`. Tre erano per PR che Jfs tiene in bozza di proposito: la #424 (R-051, aspetta una serata trascritta), la #559 (ARC-08, classi ipotizzate) e la #601 (arco 07, DEF-0A da completare). Il coordinatore le avrebbe segnate a ogni giro senza fare niente, e il registro le avrebbe riportate come `non_eseguita`. Nello stesso giro la #629 risultava verde in `list_prs` e rossa nel ramo letto da `--git`: la sveglia credeva a `list_prs`, che può essere vecchio di ore.

### Decisione

Il coordinatore ha approvato le due correzioni il 4/12 alle 00:41.

1. **Un elenco di PR in bozza per scelta**, `bozze_per_scelta` nella configurazione, che per ora vale `[424, 559, 601]`. Una PR dell'elenco che è ancora in bozza non riceve il `via`, né il merge né il riavvio per controllare la CI, e compare fra i saltati con il motivo. `chiudi` (PR già su main) e `riavvia` (thread working senza commit da 90 minuti) valgono lo stesso. Quando la PR esce dalla bozza, il `via` torna da solo.
2. **La CI del ramo vince su quella di `list_prs`.** Se `--git` porta una CI per la PR e non coincide, vale quella del ramo, e le prove dell'azione lo dicono («git: CI FAILURE (list_prs diceva SUCCESS): vale quella del ramo»). Un ramo senza CI lascia quella di `list_prs`.
3. **Le pendenti si chiudono come le trovate.** Il coordinatore l'ha approvato alle 01:23, dopo il giro delle 01:21: `--eseguite` rifiutava `via:#629` perché stava fra le `pendenti` dell'ultimo giro e non fra le sue `trovate`, e con una chiave rifiutata non segnava niente. Ora `--eseguite` accetta le chiavi dell'una e dell'altra lista, e `--check-giri` non conta le pendenti già segnate. Una chiave che non sta in nessuna delle due resta un errore, e il rifiuto resta tutto o niente.

### Conseguenze

- Le tre bozze di Jfs non tornano più a ogni giro, e il registro non le conta come gesti mancati.
- Una PR verde solo in `list_prs` non va più in merge; una PR verde solo nel ramo ci va prima.
- L'elenco è un dato da tenere a mano: quando Jfs decide che una bozza è pronta, o ne mette in bozza una nuova, si cambia il default o la configurazione. Se nessuno lo fa, una PR uscita dalla bozza riprende il `via` lo stesso, una nuova bozza di Jfs invece torna a ogni giro finché non entra nell'elenco.
- Prova: 182 test fra sveglia e contatore, erano 170; la classe `TestBozzePerScelta` tiene ferme le prime due correzioni, due test nuovi di `TestGiri` la terza.

