# PIANO-RIPRESA-ORCHESTRATA: il registro unico del lavoro rimasto

**Stato**: 🟡 in corso (aperto il 2026-12-02)
**Schema**: 1
**Decisione**: [ADR-0161](adr/ADR-0161-il-lavoro-rimasto-ha-un-registro-con-caselle-e-una-misura.md)
**Misura**: `python3 scripts/piano_ripresa.py` (tabella), `--check` (cancello), `--github` (deriva)
**Chi lo tiene**: il coordinatore. Ogni thread spunta le sue caselle nello stesso commit del suo lavoro.

## 0. A cosa serve e a cosa non serve

Il lavoro rimasto stava in sette posti: la tabella di `STATO-E-ORDINE-DEI-PIANI.md` §0, il §3-ter della
PR #557, l'audit `DIMENTICATI-2026-11-30.md`, `plans/lavoro-in-corso.json`, le card a Jfs, la memoria
del progetto e le checklist dei singoli piani. Nessuno dei sette dice, da solo, cosa tocca adesso e in
che ordine. Questo piano è il registro che li incrocia: **un punto, una casella, un numero R-nnn che non
cambia mai**.

Cosa non fa:

- Non sostituisce le checklist dei piani. Un punto che vive dentro un piano rimanda al suo lotto (campo
  `Fonte`); la casella qui si spunta quando il lotto è chiuso lì, con la prova.
- Non sostituisce `STATO-E-ORDINE-DEI-PIANI.md` §0 (che dice lo stato di ogni piano) né `INDEX.md` (le
  percentuali). Dice quali punti, di quali piani, vanno chiusi e in che ordine.
- Non decide il canone, i tagli di testo e i merge su EarlRagnar78: restano di Jfs, e i punti che li
  toccano portano `Resp: Jfs`.

## 1. Come si legge e come si aggiorna

Casella: `[ ]` aperto · `[~]` in corso (un thread ci lavora adesso) · `[!]` fermo su una scelta o una
prova che non è del thread · `[x]` fatto, con la prova nel campo `Misura`.

Ogni punto ha cinque campi obbligatori, più `Padre` (obbligatorio) e `Visto` (obbligatorio quando è `[x]`):

| Campo | Cosa contiene |
|---|---|
| `Resp` | chi chiude: `Jfs`, `coordinatore`, oppure il thread con la sua catena di agenti |
| `Dip` | i punti R-nnn che devono essere `[x]` prima (o `—`). Una dipendenza non chiusa su un punto già spuntato fa fallire `--check` |
| `Dal` | la data in cui il punto è diventato aperto, per misurarne l'età |
| `Chiusura` | la frase che dice quando è fatto, in modo che due persone concordino |
| `Misura` | un comando in backtick che lo prova, oppure `non verificabile:` col motivo |
| `Padre` | dove sta il punto nell'albero: una ondata (A-H) o un altro punto. Un punto senza padre è orfano e `--check` lo rifiuta |
| `Visto` | solo sui `[x]`: `#PR o SHA · data · chi`. Senza una prova (numero di PR o SHA) il punto non vale come chiuso |
| `Card` | sui `[!]` che attendono Jfs: l'id della card aperta. Senza card il punto non è fermo, è dimenticato, e `--rientro` lo dice |
| `Thread` | facoltativo: il titolo del thread che porta il punto, perché `--thread` possa trovare i thread non agganciati |
| `Milestone` | la versione del registro delle milestone a cui il punto appartiene (`v1.1.0`…`v1.5.0`), `continuo` se non blocca un rilascio, `da-collocare` se è appena nato. Obbligatorio sui punti non `[x]`; `--check` boccia un valore fuori dal registro e un punto `Ramo: campagna` su una versione (ADR-0177) |

Regole di esercizio:

1. **WIP = 1** (regola di Jfs del 30/11, in vigore dal 2/12 con il via del coordinatore): al più un punto
   `[~]`. Prima di mettere `[~]` si controlla che il precedente sia `[x]` o tornato `[ ]`/`[!]`.
2. Un punto si spunta solo con la prova nella PR: lo SHA di main, il comando che esce 0, la card
   risposta. «L'ho fatto» senza prova resta `[~]`.
3. Se lo stato non si può verificare da chi scrive, la `Misura` dice `non verificabile:` e perché. Non si
   inventa uno stato.
4. Un punto nuovo prende il numero successivo e non riusa mai un numero tolto. Un punto superato resta,
   spuntato, con la riga `Chiusura` che dice da cosa è superato.
5. Chi chiude un punto aggiorna qui la casella nello stesso commit (regola d'oro dei piani: piano,
   `INDEX.md`, `CHANGELOG.md`).
6. **A ogni rilascio di piattaforma si rivedono la documentazione e il README** (ondata H, regola 7 di
   ADR-0161): il rilascio non si tagga finché il punto R-080 del suo giro non è `[x]` con la misura prima e dopo.
7. **Ogni thread nuovo si aggancia al piano prima di lavorare**: o prende un punto che c'è (campo `Thread`)
   o ne aggiunge uno sotto il suo padre, con Resp, Dip, Chiusura e Misura. Un thread che non compare nel
   piano non ha un lavoro che il piano conosca, e `--thread` lo segnala.
8. **Il piano è un DAG a due livelli, e lo stato si calcola**: l'albero dei `Padre` dice dove sta ogni
   punto (le ondate sono le radici), le `Dip` sono archi che possono attraversare i rami e non possono
   chiudersi in un ciclo. Lo stato di un'ondata si calcola dai suoi punti (`--json`, chiave `ondate`) e non
   si scrive a mano. Prima di chiudersi, ogni piano o ramo mette il `Visto` sul punto che ha completato:
   lo stato del progetto è l'insieme dei punti con visto. `--mermaid` ne stampa il grafo.
9. **Ogni scelta che implica un'opinione di Jfs è una card con la soluzione consigliata**, aperta dal thread e
   segnalata al coordinatore con una riga. Il punto passa a `[!]` e porta `Card: cmsg_…`. Le card le porta il
   coordinatore a Jfs, poi riporta la scelta al thread; la scelta si registra nella PR successiva con il
   riferimento alla card.
10. **Il coordinatore coordina piano e merge, con scrittore unico serializzato**: una PR modifica del piano solo
    il proprio nodo (casella, `Visto`, `Card`) e lo dichiara con «Nodo: R-nnn»; la CI rifiuta una PR che tocca
    altri nodi (R-107). Le PR entrano una alla volta nell'ordine del coordinatore, che si legge con
    `piano_ripresa.py --ordine`. Il coordinatore non ha il repo: scrive tramite il thread che ha il nodo.
11. **Ogni punto pronto ha un budget di token**; chi lo supera di oltre il doppio si ferma e apre una card (R-109).
12. **Un thread legge solo il proprio ramo**, con `--ramo`, mai il piano intero (R-110).
13. **Campagna e serate sono un sottografo** (`Ramo: campagna`) che non blocca milestone e piattaforma (R-111).
14. **Una volta al mese si pota il grafo**: nodi fermi o duplicati, con card e voce in coda (R-112).
15. **Il piano si ricostruisce da git e dalle PR** (R-113).
16. **Ogni mese si misurano i pezzi persi** e i blocchi delle regole; se i primi non scendono o i secondi crescono, si rivede il sistema, per contenere la burocrazia (R-114).
17. **Una PR del piano verde e completa si unisce da sola** (Jfs, 2/12): messa pronta, si attiva l'auto-merge di GitHub in squash (`PUT repos/{o}/{r}/pulls/{n}/ccr/auto_merge`), che unisce solo quando i controlli richiesti sono verdi; nessun merge a mano con lo stato diverso da «clean». Il corpo della PR dice sempre «Nodo:» e «Chiude: sì|no» (R-135). Dopo ogni merge il thread manda lo SHA e i file condivisi al coordinatore.
18. **Le PR del bot si aprono con il token di una GitHub App** (Jfs, 2/12): con `GITHUB_TOKEN` le PR del Visto e della promozione restano ferme con i controlli in `action_required` (misurato sulla #563). `piano.yml` crea il token con `actions/create-github-app-token` (variabile `PIANO_APP_ID`, segreto `PIANO_APP_PRIVATE_KEY`) e lo usa per push e PR; se l'App manca, ripiega sul lancio di `ci.yml` sul ramo e lo scrive nel riepilogo (R-136).

## 2. Come si legge l'ordine

Le ondate sono nell'ordine in cui si attivano i thread. Dentro un'ondata l'ordine è quello dei numeri,
salvo le dipendenze. Un thread alla volta, con il via del coordinatore.

| Ondata | Cosa | Thread che la porta | Catena di agenti |
|---|---|---|---|
| A | Debito di infrastruttura: #595 (al posto della #550), P1, P2, lotto A delle catene | «Comporre le catene degli agenti per richieste miste» | `sviluppatore` poi `autore-documenti` (`custode-canone` in sola lettura se si toccano testi di agenti sulla prosa) |
| B | Piattaforma: P1, P2, P6, P5, P8 e chiusura del piano | «Chiudere il piano PIATTAFORMA-DI-SVILUPPO» | `piattaforma`, `sviluppatore`, `autore-documenti` |
| C | Contesto: lotto 3 effort e misura Serena/Headroom | «Ridurre il consumo di contesto nei thread» | `sviluppatore`, `autore-documenti` |
| D | Milestone 1.1.0 a 1.5.0 e rilascio | un thread di rilascio, aperto quando i criteri sono veri | `piattaforma`, `autore-documenti` |
| E | ARC-08 e gioco: #559, riletture, card al DM | thread dell'arco, a scelta di Jfs | `regolista`, `custode-canone`, `autore-prosa-gioco`, `lettore-a-freddo` |
| F | Casi in sospeso e disciplina del repo | `custode-memoria` alla piega del lunedì, card per Jfs | `custode-memoria`, `autore-documenti` |
| G | Questo piano e la sua misura | questo thread | `autore-documenti` |
| I | Automatismi del grafo e messaggi di rientro | thread dell'ondata G, poi la routine del lunedì | `sviluppatore`, `custode-memoria`, `autore-documenti` |
| H | Documentazione e README a ogni rilascio di piattaforma | thread di rilascio, poi ogni rilascio | `sviluppatore` (controlli nuovi), `piattaforma`, `autore-documenti` |

La sequenza che Jfs ha concordato il 2/12 sta nel campo `Ordine:` e `--ordine` la stampa per intero. La fase A (da 1) è il bootstrap: chiudere con il Visto R-090, R-093, R-100, R-101 e R-119, poi R-136 e le prove R-125, R-126 e R-127. La fase B (da 10) è R-137 (ritiro dei passi CI), R-138 (EarlRagnar78), R-140 (thread), R-139 (`--colloca`), R-128..R-131, R-081, R-133 e R-134. La fase C (da 30) segue le ondate: R-004, R-005, R-006, R-030, R-048, R-057, R-059, il lotto A, il contesto, Serena, la piattaforma e ARC-08. I nodi nuovi di B dipendono da R-127, così non partono prima della prova a freddo. Un nodo con `Ordine` che non è pronto dice quale dipendenza lo ferma.

Le ondate A, B e C toccano file contesi (`ci.yml`, `PIANO-PIATTAFORMA-DI-SVILUPPO.md`, `plans/adr/`), per
questo non girano insieme. Il numero ADR si prende con `validate_docs.py --prossimo-adr` e si prenota in
`plans/adr-prenotati.json` prima di aprire il ramo.

## 3. Ondata A · Debito di infrastruttura

- [x] **R-001** #552 (immagine debian del container booklet) è su main
  - Padre: A · Visto: #552 · af914cbe · 2026-12-02 · coordinatore · Milestone: v1.5.0
  - Resp: coordinatore · Dip: — · Dal: 2026-11-30 · Fonte: audit 30/11 §1
  - Chiusura: la PR è unita.
  - Misura: `git log --oneline origin/main --grep="#552"` mostra `af914cbe`, verificato il 2026-12-02.

- [x] **R-002** #553 (convertitori-settimanale) è su main
  - Padre: A · Visto: #553 · 878ab3d8 · 2026-12-02 · coordinatore · Milestone: v1.5.0
  - Resp: coordinatore · Dip: — · Dal: 2026-11-30 · Fonte: audit 30/11 §1
  - Chiusura: la PR è unita.
  - Misura: `git log --oneline origin/main --grep="#553"` mostra `878ab3d8`, verificato il 2026-12-02.

- [x] **R-003** #544 (registro e runner delle misure), #551 (cricchetto delle eval) e #556 (virgolette degli hook, E0) sono su main
  - Padre: A · Visto: #544 · 5090bf86 · #551 · #556 · 2026-12-02 · coordinatore · Milestone: v1.5.0
  - Resp: coordinatore · Dip: — · Dal: 2026-11-30 · Fonte: `PIANO-PIPELINE-AGENTI.md` §8
  - Chiusura: le tre PR sono unite, quindi i primi tre passi dell'ordine di merge sono fatti.
  - Misura: `gh api repos/gsamuele78/RumblingStone/pulls/551 --jq .merged` risponde true, e lo stesso per 544 e 556 (verificato il 2026-12-02).

- [ ] **R-004** #595 (sostituisce la #550; shapely a stable, riga di `converters/` corretta, ADR-0099): riallineare a main e unire
  - Padre: A · Ordine: 30 · Milestone: v1.5.0
  - Resp: thread «Comporre le catene…» con `piattaforma`; merge del coordinatore · Dip: R-003, R-125, R-126, R-127 · Dal: 2026-11-27 · Fonte: audit 30/11 §1; prove dei job, del permesso e della ripresa a freddo prima di ogni altro lavoro (coordinatore 2/12)
  - Chiusura: la PR è verde, mergeable clean, dichiara com'è andata la revisione di Sourcery e Codex, ed è unita.
  - Misura: `gh api repos/gsamuele78/RumblingStone/pulls/595 --jq .merged` risponde true.
  - Criteri:
    - [x] la #595 è unita su main · `gh api repos/gsamuele78/RumblingStone/pulls/595 --jq .merged`

- [x] **R-005** P1 (#533): l'hook di merge si aggira con `export GH_REPO=…; gh pr merge N`
  - Padre: A · Ordine: 31 · Visto: #605 · c63ea117 · 2026-12-05 · claude · Milestone: v1.5.0
  - Resp: thread «Comporre le catene…» con `sviluppatore` poi `autore-documenti` · Dip: R-003 · Dal: 2026-11-27 · Fonte: DIMENTICATI punto 1, `scripts/memoria_custode.py:743`
  - Chiusura: `export` entra fra le assegnazioni che l'hook legge, con un test che prova il caso e uno che prova che un `export` innocuo non blocca.
  - Misura: `python3 -m pytest scripts/tests/test_memoria_custode.py -q` esce 0 con il test nuovo.
  - Criteri:
    - [x] l'hook di merge legge `export` e i test del custode passano · `python3 -m pytest scripts/tests/test_memoria_custode.py -q`

- [x] **R-006** P2 (#510): `PROSA_PURA` non contiene HINT, ECHI, INDIZI, e il cricchetto perde il contesto PF1e
  - Padre: A · Ordine: 32 · Visto: #623 · 83ed34e9 (prima metà #613 · 6c2ba3af) · 2026-12-05 · claude · Milestone: v1.5.0
  - Resp: thread «Comporre le catene…» con `sviluppatore` poi `autore-documenti`; `custode-canone` in sola lettura · Dip: R-003 · Dal: 2026-11-21 · Fonte: DIMENTICATI punto 2, `scripts/vincolo_skill.py:68-74`, `scripts/cricchetto_prosa.py:44-50`
  - Chiusura: i file di indizi, echi e hint cadono nel blocco della prosa pura e il file temporaneo del cricchetto porta il contesto del modulo PF1e, ognuno con un test.
  - Misura: `python3 -m pytest scripts/tests/test_vincolo_skill.py scripts/tests/test_cricchetto_prosa.py -q` esce 0.
  - Criteri:
    - [x] prosa pura e cricchetto portano i file e il contesto PF1e, con i test · `python3 -m pytest scripts/tests/test_vincolo_skill.py scripts/tests/test_cricchetto_prosa.py -q`

- [ ] **R-007** Lotto A delle catene: lo script delle catene (da creare) con `segnali()` e `componi()`, regole D1 e D2 come dati
  - Padre: A · Ordine: 37 · Milestone: v1.5.0
  - Resp: thread «Comporre le catene…» con `sviluppatore` poi `autore-documenti` · Dip: R-005, R-006 · Dal: 2026-11-30 · Fonte: `/mnt/project-files/agenti-pipeline-2026-11-30/PIANO-PIPELINE-AGENTI.md`
  - Chiusura: `instradamento_agenti.py --prompt` e `--cancello` chiamano `catena_agenti.py`, `catena_attesa` è nell'`agenti-oro.json` a due etichette (`primo` e `catena_attesa`, scelta di Jfs del 30/11), il confine D3 (`autore-master` struttura e tattiche, `autore-prosa-gioco` box, `regolista` dopo) è nei dati, e nessun tetto di ADR-0155 peggiora.
  - Misura: `python3 scripts/eval_componenti.py --check` non peggiora contro main; il caso 1 («Preparare la sessione del 30 novembre») dà la catena attesa. Al 5/12 su main non c'erano né `catena_agenti.py` né `catena_attesa`. R-004 è tolto dalle Dip il 5/12: il suo contenuto è su main con la #595 (unita il 3/12) e il suo Visto attende R-125, R-126, R-127, che non toccano il codice di questo lotto.
  - Criteri:
    - [x] il compositore e i test della catena passano · `python3 -m pytest scripts/tests/test_catena_agenti.py scripts/tests/test_instradamento_agenti.py -q`
    - [x] `catena_attesa` è nel set d'oro e si misura · `python3 scripts/catena_agenti.py --misura`
    - [x] nessun tetto di ADR-0155 peggiora · `python3 scripts/instradamento_agenti.py --check`
    - [ ] D4 e le righe negli agenti sono su main (la PR è unita)
    - [x] le due guide in /mnt sono aggiornate con la tabella dei segnali (fatto il 5/12, file fuori dal repo: `grep catena_agenti` sulle due guide)

- [ ] **R-008** Lotti E2-E11 del piano di misura e limiti 1, 2 e 4 di ADR-0155, raccolti nel §3-ter della #557
  - Padre: A · Milestone: v1.5.0
  - Resp: thread «Misurare e migliorare agenti, skill e automatismi» · Dip: R-007 · Dal: 2026-11-29 · Fonte: #557, `PIANO-MISURA-AGENTI-E-AUTOMATISMI.md` §3-ter
  - Chiusura: la #557 è unita togliendo da questo piano il doppione (il §3-ter resta la fonte dei lotti E, qui vale il solo rimando) oppure è chiusa con un rimando a questo piano.
  - Misura: `gh api repos/gsamuele78/RumblingStone/pulls/557 --jq .state` risponde closed.

## 4. Ondata B · Piattaforma

- [ ] **R-010** P1 della piattaforma: il canale di ogni componente sta nel registro e la tabella si genera
  - Padre: B · Ordine: 42 · Milestone: v1.5.0
  - Resp: thread «Chiudere il piano PIATTAFORMA-DI-SVILUPPO» con `piattaforma`, `sviluppatore`, `autore-documenti` · Dip: R-004 · Dal: 2026-11-25 · Fonte: `PIANO-PIATTAFORMA-DI-SVILUPPO.md` checklist P1
  - Chiusura: la tabella dei canali del piano si rigenera dal registro e un cancello la confronta.
  - Misura: `grep -n "P1" plans/PIANO-PIATTAFORMA-DI-SVILUPPO.md` mostra la casella spuntata con la prova.
  - Criteri:
    - [x] `binari.CANALI` dà il canale a ogni pacchetto dei `requirements*.txt` e `python3 scripts/binari.py --canali` stampa la tabella · `python3 -m pytest -q scripts/tests/test_canali.py`
    - [x] un cancello boccia la discordanza fra registro e tabelle di §2 e il passo bloccante di `ci.yml` che nomina un pacchetto non stable (l'eccezione pdfimpose è sparita con la promozione a stable del 2026-12-06, ok di Jfs sulla card)
    - [ ] i binari di `OPZIONALI` e `converters/*/requirements.txt` hanno il canale nel registro, il cancello vede anche ciò che un passo bloccante installa con `-r`, e la tabella dei pacchetti di §2 si rigenera dal registro invece di essere scritta a mano

- [ ] **R-011** P2 della piattaforma: `misura_piattaforma.py`, che spiega il passo pytest quadruplicato
  - Padre: B · Ordine: 43 · Milestone: v1.5.0
  - Resp: stesso thread, stessa catena · Dip: R-010 · Dal: 2026-11-25 · Fonte: DIMENTICATI punto 5
  - Chiusura: lo script misura i canali e i passi della CI e dice perché pytest gira quattro volte.
  - Misura: `python3 scripts/misura_piattaforma.py --check` esce 0 dopo la sua introduzione (script oggi assente).

- [ ] **R-012** P6: una sola Python, controllata (con A2 del piano AMBIENTE)
  - Padre: B · Ordine: 44 · Milestone: v1.5.0
  - Resp: stesso thread · Dip: R-011 · Dal: 2026-11-25 · Fonte: checklist P6
  - Chiusura: un cancello fallisce se due versioni di Python compaiono nel repo o nella CI senza canale dichiarato.
  - Misura: `grep -n "P6" plans/PIANO-PIATTAFORMA-DI-SVILUPPO.md` mostra la casella spuntata con la prova.

- [ ] **R-013** P5: uv, con il lock che aspetta A3
  - Padre: B · Milestone: v1.5.0
  - Resp: stesso thread · Dip: R-012 · Dal: 2026-11-25 · Fonte: checklist P5 (parziale)
  - Chiusura: il lock esiste e la CI lo usa, oppure A3 è dichiarato non adottato con motivo in un ADR.
  - Misura: `grep -n "P5" plans/PIANO-PIATTAFORMA-DI-SVILUPPO.md` mostra la casella spuntata con la prova.

- [ ] **R-014** P8: prova generale su Python 3.14
  - Padre: B · Milestone: v1.5.0
  - Canale: testing · Resp: stesso thread · Dip: R-012 · Dal: 2026-11-25 · Fonte: checklist P8 (parziale)
  - Chiusura: la CI gira su 3.14 in un canale dichiarato, con l'esito registrato.
  - Misura: `grep -n "3.14" .github/workflows/ci.yml` trova il passo, e `grep -n "P8" plans/PIANO-PIATTAFORMA-DI-SVILUPPO.md` la casella spuntata.

- [ ] **R-015** Chiusura formale di PIANO-PIATTAFORMA-DI-SVILUPPO (da 🟡 a ✅)
  - Padre: B · Milestone: v1.5.0
  - Resp: thread «Chiudere il piano PIATTAFORMA…» con `autore-documenti` · Dip: R-010, R-011, R-012, R-013, R-014 · Dal: 2026-11-25 · Fonte: DIMENTICATI punto 5
  - Chiusura: intestazione del piano, riga di `INDEX.md` e riga di `CHANGELOG.md` dicono ✅ nello stesso commit.
  - Misura: `python3 scripts/check_plans_discipline.py` esce 0 e `grep -n "✅" plans/PIANO-PIATTAFORMA-DI-SVILUPPO.md` trova l'intestazione.

- [ ] **R-169** Un misuratore automatico della qualità editoriale dei booklet, accanto al cieco di Jfs e mai al suo posto
  - Padre: B · Canale: unstable · Resp: `sviluppatore` con `autore-documenti`, Jfs per il fascicolo cieco · Dip: — · Dal: 2026-12-05 · Fonte: Jfs 5/12 11:35, «un misuratore automatico di standard editoriale per i booklet di stampa nello stesso modo del misuratore automatico della qualità della prosa»; ricerca in `plans/esperimenti/giudice-impaginazione-2026-12-05/RICERCA.md` · Card: cmsg_019sykApdKEBBe8D8NJyiFEGQsJWDhcCidGQWWk7eRjmQP, Jfs 5/12 12:03 «Sì, dopo la prova a verità nota» · Budget: 30 · Milestone: v1.5.0
  - Chiusura: il giudice ha tre strati (ADR-0187): la guardia di `scripts/misura_stampa.py` con i suoi tetti in CI (fuori margine, schede spezzate, pagine corte, sovrapposizioni), i vincoli di leggibilità con fonte (occhio ≥ 1,46 mm, interlinea 1,20-1,45 e ≥ 3 volte l'occhio, 45-66 caratteri per riga, contrasto ≥ 7:1) e il voto cieco di Jfs fra le composizioni che passano i primi due; il modello visivo non decide mai. Resta da fare la guardia su `text.costs` di `widow` e `orphan` (typst 0.15 le impedisce con ogni valore diverso da `0%`; 0 e 0 sui due booklet dell'arco 07, misurati il 5/12).
  - Misura: `python3 scripts/misura_stampa.py --tutti --check` esce 0 sul tema col default nuovo (corpo 10,8 pt, box in tondo); la guardia su `text.costs` non c'è (`grep -n costs scripts/typst/tema-rumblingstone.typ` non trova niente).
  - Criteri:
    - [x] la ricerca con le misure sui booklet dell'arco 07 è nel repo · `test -f plans/esperimenti/giudice-impaginazione-2026-12-05/RICERCA.md`
    - [ ] una guardia fallisce se tema o motore portano `text.costs` di `widow` o `orphan` a `0%` · `grep -n "costs" scripts/misura_stampa.py`
    - [x] superato dal giudice a tre strati: il giudice VLM a 16 coppie su 20 della prova a verità nota è fallito ed è abbandonato (Qwen3-VL-8B 13/20, 8/20 e 11/20; 27B in media 9/20; bias di posizione), sostituito dal giudice a tre strati · `test -f plans/adr/ADR-0187-il-giudice-dell-impaginazione-ha-tre-strati.md`
    - [x] il fascicolo cieco 3 (22 coppie, 18/12) è votato da Jfs e il default nuovo scelto su card: variante più leggibile 16 a 4 con 2 pari · `grep -n "Fascicolo cieco 3" plans/esperimenti/giudice-impaginazione-2026-12-05/RICERCA.md`
    - [x] la guardia è verde sui 23 manifest col default nuovo: la esegue il job «Misure di stampa dei booklet» della CI, che supera il tempo di un criterio (120 s); qui il test della scheda che la faceva fallire · `python3 -m pytest -q scripts/tests/test_scheda_due_colonne.py`

- [!] **R-016** Serena e Headroom (#548): il thread «Valutare Serena e Headroom per il contesto» è fallito, la PR in bozza è in conflitto e il titolo dice ADR-0159 mentre il file è ADR-0160
  - Padre: B · Ordine: 40 · Milestone: v1.5.0
  - Resp: Jfs (riprendere o chiudere) poi thread di contesto · Dip: — · Dal: 2026-11-29 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGH36hfVn98AvKd1r4yMiFms · Fonte: audit 30/11 §1
  - Chiusura: o la PR è riallineata, con titolo e numero concordi (ADR-0159 è già su main con un altro testo), e unita con la misura di ADR-0160, oppure è chiusa con la voce di coda che dice perché.
  - Misura: `gh api repos/gsamuele78/RumblingStone/pulls/548 --jq '.state+" "+(.merged|tostring)'` non risponde più «open false».

## 5. Ondata C · Contesto

- [ ] **R-020** Lotto 3 effort del thread «Ridurre il consumo di contesto nei thread»
  - Padre: C · Ordine: 38 · Milestone: continuo
  - Resp: thread omonimo · Dip: — · Dal: 2026-11-27 · Fonte: memoria del progetto, stato-aperto
  - Chiusura: soddisfatta nel codice: `effort: low` nel frontmatter dei cinque agenti haiku misurati pari alla baseline (ADR-0165), con il test e la misura in `plans/contesto/effort.json`. Manca solo la PR, e con lei il Visto per il [x].
  - Misura: banco 2026-11-29 con `prove_skill.py esegui --effort`, 3 casi per cella (5 per `sincronizzatore-giocato`; tabella in `plans/contesto/effort-banco-2026-11-29.tsv`). I cinque agenti a low (`art-director`, `cartografo`, `impaginatore`, `piattaforma`, `regolista`) fanno 1,00 come la baseline a effort di default, a 0,021-0,029 $ per 3 casi contro 0,031-0,112 $. `lettore-a-freddo` a low scende da 1,00 a 0,83 e resta senza effort. `max` non ha mai migliorato su haiku e costa da 10 a 20 volte medium: `autore-documenti` 0,63 per 0,76 $, `custode-canone` 0,00, `sviluppatore` 0,50, `autore-master` 0,67. Gli agenti sonnet e opus non sono stati misurati sul proprio modello a effort diversi e non cambiano. `python3 -m pytest scripts/tests/test_agenti.py scripts/tests/test_agents_conf.py scripts/tests/test_scala_modelli.py -q` passa (23); `gate_locale.py --pre-push` 57 passi, 0 rossi. Limite: n=3, rumore alto. Questione aperta: haiku a medium ha dato 1,00 su `autore-prosa-gioco` e 0,92 su `autore-master`, sotto il loro modello attuale; serve un banco più grande prima di toccare i modelli (R-021 o un nodo successivo).

- [ ] **R-021** Misura di Serena contro il lavoro senza Serena, prima di adottarla (ADR-0160)
  - Padre: C · Ordine: 41 · Milestone: continuo
  - Resp: thread di contesto · Dip: R-016, R-020 · Dal: 2026-11-29 · Fonte: #548
  - Chiusura: una misura sullo stesso compito con e senza Serena, con il numero nella PR.
  - Misura: `python3 scripts/misura_contesto.py --help` esiste; il numero della prova sta nella voce MS della PR. Non verificabile oggi: la misura non è stata fatta.

**Ottimizzazione dei token** (Jfs 2/12, 09:05). Le pratiche della community sono già in parte nel repo: `.claudeignore` con ADR-0142, `scripts/misura_contesto.py`, `scripts/scala_modelli.py` con ADR-0158, regole per file con ADR-0141, memoria ad agganci con ADR-0159, tool differiti con `ENABLE_TOOL_SEARCH`. I punti sotto non le rifanno: ognuno misura che cosa manca e collega R-016, R-020 e R-021. Il costo sta nel testo stampato e letto, non nella versione di Python.

- [ ] **R-115** Prefissi stabili per il prompt caching
  - Padre: C · Resp: `sviluppatore` · Dip: R-020 · Dal: 2026-12-02 · Fonte: Jfs 2/12 09:05 · Budget: 40 · Milestone: continuo
  - Chiusura: le istruzioni fisse (CLAUDE.md, regole, memoria) stanno in testa e la parte che cambia in coda; nessun file di avvio contiene date, conteggi o stato che cambiano a ogni sessione. Il costo di cache dell'avvio è già misurato in ADR-0159: qui si misura solo il prefisso fisso.
  - Misura: `python3 scripts/misura_contesto.py` sul prefisso fisso prima e dopo, con i byte che cambiano fra due avvii (oggi non misurato).

- [ ] **R-116** Letture voluminose in un subagente che restituisce la sintesi
  - Padre: C · Resp: `sviluppatore` · Dip: R-020 · Dal: 2026-12-02 · Fonte: Jfs 2/12 09:05 · Budget: 30 · Milestone: continuo
  - Chiusura: la regola «una lettura oltre una soglia si delega, e il subagente rende la sintesi» è nelle istruzioni dei thread, con soglia misurata; i subagenti di sola ricerca partono col modello più piccolo (già in `scala_modelli.py`, ADR-0158).
  - Misura: `python3 scripts/misura_contesto.py --help` esiste; i token del contesto principale su un compito di lettura, con e senza delega, non sono ancora misurati.

- [ ] **R-117** Uscita compatta degli script usati dai thread
  - Padre: C · Ordine: 39 · Resp: `sviluppatore` · Dip: — · Dal: 2026-12-02 · Fonte: Jfs 2/12 09:05 · Budget: 40 · Milestone: continuo
  - Chiusura: gli script che i thread lanciano più spesso hanno `--json` o un riepilogo e un tetto di righe; l'elenco viene da `misura_contesto.py`, non a occhio.
  - Misura: `python3 scripts/misura_contesto.py --help` esiste; i byte di uscita dei dieci script più stampati, prima e dopo, non sono ancora misurati.
  - Primo lotto (2026-12-03): `memoria_storica.py` ha un tetto di default (10 voci per testo e `--json`, 50 per `--elenco`; `--limite N`, `--pagina P`, `--limite 0` = tutte). Byte d'uscita prima e dopo: nessun argomento 548.662 → 16.341, `--json` 1.131.465 → 33.477, parola `memoria` 154.407 → 23.888, `--elenco` 23.481 → 4.495; `--tema` non taglia. Limiti: il tetto del server MCP (256 KiB) non cambia; gli altri nove script dell'elenco di `misura_contesto.py` non sono fatti, quindi il nodo resta aperto. Decisione nell'ADR-0127, «Aggiornamento del 2026-12-03».
  - Secondo lotto (2026-12-03): `misura_contesto.py --uscite` classifica gli script per caratteri di uscita nelle trascrizioni locali, attribuendo l'uscita solo ai segmenti di comando che eseguono lo script, con la colonna `in_catena`, l'avviso di taglio e il conteggio di file e righe scartati. `memoria_custode.py cerca` mostra in testo al più 5 risultati per fonte (`--json` resta intero, perché lo legge l'agente `custode-memoria`); `coerenza_campagna.py fatti` mostra 10 blocchi e `contraddizioni_totali` è sempre nel JSON. Codici d'uscita invariati; `--limite` negativo esce 2. Misura su 438 trascrizioni di una sola sandbox, non su un campione di tavolo: prima di correggere l'attribuzione la classifica era sovrastimata (`sveglia_coordinatore` 266.000 caratteri, tutti da `cat` del sorgente, ora fuori dai primi quindici; `verifica_px` da 162.000 a 58.000). Primi dieci dopo la correzione, in caratteri: `memoria_custode` 195.898, `fase1` 151.005, `coerenza_campagna` 123.482, `validate_docs` 77.002, `memoria_storica` 76.897, `sincronia_giocato` 66.695, `misura_craft` 60.571, `verifica_px` 58.150, `tools_manifest` 43.796, `gate_locale` 33.169. Prima e dopo: `memoria_custode cerca tetto` 14.069 → 3.344, `coerenza_campagna fatti` 10.990 → 4.683. Escluse di proposito `sveglia_coordinatore` e `contatore_token`: la loro uscita la legge il coordinatore. Limiti: lo split dei comandi è testuale, non un parser di shell; `xargs`, `find -exec` e `-m` non sono riconosciuti; una catena è attribuita intera al primo script.
  - Candidati del terzo lotto, dalla stessa classifica e senza tetto: `fase1`, `validate_docs`, `sincronia_giocato`, `misura_craft`. Il nodo resta aperto finché non sono fatti o scartati con una misura.

- [ ] **R-118** Misura dei token per nodo, a chiusura
  - Padre: C · Resp: `sviluppatore` · Dip: R-109 · Dal: 2026-12-02 · Fonte: Jfs 2/12 09:05 · Budget: 30 · Milestone: continuo
  - Chiusura: la PR di un nodo dichiara i token spesi accanto al `Budget:`, e `--misura-mensile` somma stima e spesa.
  - Misura: `python3 scripts/piano_ripresa.py --misura-mensile` stampa stima e spesa per ogni nodo chiuso da gennaio 2027 (oggi non misura la spesa).

- [~] **R-144** Il contatore dei token prima di avviare thread in parallelo
  - Padre: C · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: — · Dal: 2026-12-03 · Fonte: Jfs 3/12 (05:15) e coordinatore · Budget: 40 · Thread: Ridurre il consumo di contesto nei thread · Milestone: continuo
  - Chiusura: il coordinatore, prima di avviare da 2 a 4 thread insieme, somma il consumo suo e dei thread aperti con `scripts/contatore_token.py` e segue il verdetto (ADR-0163); la copia installata in `/mnt/project-files/consumi/` combacia con il sorgente.
  - Misura: `python3 -m pytest scripts/tests/test_contatore_token.py -q` passa (32 test); `python3 scripts/contatore_token.py verdetto 4 --registro <registro>` stampa AVVIA k o ATTENDI con il motivo; `--check-copia` esce 0. Il verdetto usa il 70% del budget settimanale (Jfs, 3/12 10:58; la finestra di 5 ore al 75% entra con R-152), e il budget è INFERRED finché `calibra` non vede un limite vero.

- [ ] **R-146** Il coordinatore sceglie i nodi da avviare insieme: `piano_ripresa.py --paralleli N`
  - Padre: I · Resp: `sviluppatore` con `autore-documenti` · Dip: R-144 · Dal: 2026-12-03 · Fonte: coordinatore 3/12 05:46 e Jfs 3/12 05:42 · Budget: 40 · Milestone: continuo
  - Chiusura: `piano_ripresa.py --paralleli N [--json]` sceglie fino a N nodi pronti, nell'ordine di `--ordine`, senza i nodi già presi (`[~]` o `Thread:`), senza dipendenze fra loro, anche indirette, e senza file in comune fra loro né con un filone non fermo di `plans/lavoro-in-corso.json` (campo `repo`). Il tetto è il verdetto di `contatore_token.py` (ADR-0163): ATTENDI esce 3, e qualunque errore nel calcolo vale ATTENDI. Piano, CHANGELOG, INDEX, memoria storica, README e MEMORIA non contano come file in comune.
  - Misura: `python3 -m pytest scripts/tests/test_piano_ripresa.py -q` esce 0; `python3 scripts/piano_ripresa.py --paralleli 3` con un registro dei consumi leggibile nomina almeno un nodo (oggi il registro non ha istantanee e il comando risponde ATTENDI, uscita 3; con il verdetto simulato a AVVIA 3 nomina R-119, R-142 e R-081). Limiti: sui pronti reali il criterio delle dipendenze non scarta mai nulla (provato su candidati scelti a mano); i file si ricavano con un'euristica sugli apici inversi; senza registro dei consumi risponde ATTENDI.
- [ ] **R-152** Le finestre dell'abbonamento si leggono misurate, tre gradini di pausa e la sveglia del coordinatore
  - Padre: C · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: R-144, R-020 · Dal: 2026-12-03 · Fonte: Jfs 3/12 (10:58 Roma le soglie, 10:22Z la richiesta della sveglia) e coordinatore · Budget: 60 · Thread: Ridurre il consumo di contesto nei thread · Milestone: continuo
  - Chiusura: (1) `contatore_token.py` legge l'utilizzo misurato della settimana (`seven_day`) e della finestra di 5 ore (`five_hour`) dal `rate_limit_event` di `claude -p` in stream-json: `finestre FILE` su una trace, `sonda` con una chiamata minima che consuma quota. (2) `verdetto` non avvia se la settimana è a 0,70 o più, o la finestra di 5 ore a 0,75 o più (Jfs, 3/12 10:58); sotto soglia k è quanto ci sta coi costi per thread di `plans/contesto/consumi.json`. Senza una lettura di meno di 30 minuti ricade sull'euristica di ADR-0163 e lo dichiara. (3) `gradino` dà 0, a, b o c (uscite 0, 3, 4, 5): a sopra soglia non si avvia nulla; b a soglia più 0,05 su una finestra mette in pausa i thread non urgenti fino al reset; c con le 5 ore a 0,90 o più usa `interrupt_session`, solo come freno d'emergenza. (4) `scripts/sveglia_coordinatore.py`, un file solo e senza dipendenze dal repo, dà a ogni sveglia le azioni del coordinatore (`risolvi` solo con le prove, `manca`, `riprendi` o `programma` dopo `resetsAt`, `attendi`, `pausa`, `emergenza`) e il campo `avvio`; propone, non esegue. (5) La guida del coordinatore in `/mnt/project-files/consumi/LEGGIMI.md` segue la sequenza nuova; le copie dei due script si installano dopo il merge. Stato: codice e test nel commit 0d70aff7 del ramo `r152-finestre`, PR da aprire. ADR-0166.
  - Misura: `python3 -m pytest scripts/tests/test_contatore_token.py scripts/tests/test_sveglia_coordinatore.py -q` passa (118 test). `python3 scripts/contatore_token.py verdetto 4` sul registro reale: prima ATTENDI (istantanea di 502 minuti), dopo ATTENDI con il ramo «euristica sul costo» dichiarato, perché il registro non ha ancora righe `finestre`; sulla fixture `scripts/tests/fixtures/stream_json_rate_limit.jsonl` il ramo finestre (settimana 0,11, 5 ore 0,31) dà AVVIA. Valori INFERRED: costo per thread 0,03 della settimana e 0,20 delle 5 ore, da un solo banco a 4 corsie (0,09 e 0,81); margine del gradino b e soglia del gradino c da confermare con Jfs. Limiti: la sonda non è stata provata con un vero `claude -p`; lo stato `allowed_warning` non è verificato; la sveglia non esegue nessuna azione e non è mai girata sui thread veri.
  - Seguito (2026-12-03, dopo #606): la sveglia legge anche le PR (`--prs`, il JSON di `list_prs`) e ha l'azione `via` («dai il via / riavvia»), per chi aspetta il via e finora restava invisibile; PR senza `session_id`, thread bloccato con PR verde e `list_prs` troncato danno `manca`; il controllo programmato del coordinatore lancia la sveglia invece di un elenco fisso di PR (prompt in `/mnt/project-files/consumi/CONTROLLO-PROGRAMMATO.md`); al cambio di coordinatore la coda si ricostruisce dalla sveglia. Richiesta dopo due messaggi di Jfs del 3/12 («quelli in attesa del tuo risveglio non si svegliano da soli», «come mai li hai persi, non c'erano automatismi?»). ADR-0166, aggiornamento del 2026-12-03.
  - Misura del seguito: `python3 -m pytest -q scripts/tests/test_sveglia_coordinatore.py scripts/tests/test_contatore_token.py` passa (149 test, erano 118); la sveglia sui JSON reali di `list_threads` e `list_prs` propone `via`. Limiti: il merge resta del coordinatore, uno alla volta, nell'ordine di `posizione`; la sveglia propone e non esegue; la copia in `/mnt/project-files/consumi/` va reinstallata col merge (`--installa`); con `list_prs` troncato qualche PR resta fuori vista.
  - Secondo seguito (2026-12-03 sera, dopo #625): la sveglia legge i rami delle PR (`--git`) e le card (`--letture`), con le azioni `riavvia` (thread working senza commit da 90 minuti), `chiudi` (PR già su main, mai un merge), `inoltra` (risposte di Jfs non arrivate al thread), `riproponi` (card senza risposta) e l'etichetta «via o rispondi»; il registro dei giri (`--giri`, `--scrivi-giro`, `--eseguite`, `--check-giri`) segnala le azioni non eseguite e l'allarme oltre 40 minuti; `sveglia-giro.yml` e `sveglia-controllo.yml` aprono la issue «Sveglia del coordinatore ferma». Richiesta dopo i messaggi di Jfs delle 22:53-22:59 sull'arco 07 fermo, e card delle 22:59 (Action oraria nella stessa PR, routine ogni 20 minuti dopo il merge). ADR-0166, secondo aggiornamento.
  - Misura del secondo seguito: `python3 -m pytest -q scripts/tests/test_sveglia_coordinatore.py scripts/tests/test_contatore_token.py` passa (170 test, erano 149); la classe `TestDatiVeri3Dicembre` sulla fixture `scripts/tests/fixtures/sveglia-2026-12-03/` trova `riavvia` per la #601, `via` per la #623 e `inoltra` con le quattro scelte. Limiti: card della chat di progetto non coperte da `inoltra`; permesso di `repository_dispatch` del token della routine non verificato (senza, la issue si apre ogni ora); routine ogni 20 minuti da creare dopo il merge.
  - Terzo seguito (2026-12-04, dopo #630, approvato dal coordinatore alle 00:41): `bozze_per_scelta` (default #424, #559, #601) toglie il `via` alle PR che Jfs tiene in bozza di proposito, mentre `chiudi` e `riavvia` restano; la CI letta dal ramo con `--git` vince su quella di `list_prs` e le prove lo dicono; `--eseguite` chiude anche le pendenti del giro prima, e `--check-giri` non le conta più una volta segnate (approvato alle 01:23; ADR-0166, terzo aggiornamento).
  - Misura del terzo seguito: `python3 -m pytest -q scripts/tests/test_sveglia_coordinatore.py scripts/tests/test_contatore_token.py` passa (182 test, erano 170); due test di `TestGiri` coprono la pendente segnata e la chiave estranea ancora rifiutata; la classe `TestBozzePerScelta` copre bozza senza `via`, `riavvia` e `chiudi` che restano, uscita dalla bozza, elenco vuoto e CI del ramo nei due versi. Limite: l'elenco si tiene a mano.
  - Quarto seguito (2026-12-04, richiesta di Jfs delle 09:04 e 09:07, via del coordinatore alle 09:05): `scripts/scala_modelli.py` completa la scala. Lo sforzo (low, medium, high) sale prima del modello, un gradino per ogni esecuzione fallita di fila, e alla prima riuscita si torna al minimo del task; il registro è condiviso fra i thread in `/mnt/project-files/consumi/scala-modelli.jsonl` con la sessione su ogni riga; `--riepilogo` misura se dopo un fallimento la salita serviva; `--coordinamento` misura gli errori del coordinatore sul registro dei giri, con `--errori` per quelli a mano e `--taglio` per il prima e dopo. Far scegliere l'hook (`updatedInput`) resta a Jfs, su card, con la misura. ADR-0158 §3, aggiornamento del 4/12.
  - Misura del quarto seguito: `python3 -m pytest -q scripts/tests/test_scala_modelli.py` passa (38 test, erano 12; sei vengono dalla verifica dello `sviluppatore`, che ha trovato due 🔴, entrambi chiusi). Sul registro locale di questo container, 48 chiamate di 12 agenti, 0 salite e 0 coppie fallimento-esecuzione seguente: la misura del miglioramento oggi è vuota, e si riempie solo col registro condiviso. Sul registro dei giri reale, tagliato alle 09:04: prima 24 giri, 10 errori (9 pendenti, 1 giro non segnato, 0 giri saltati), 0,417 per giro; dopo 3 giri, 0 errori. L'ultimo giro non conta fra i non segnati, perché non ha ancora avuto il tempo di esserlo. Limite: card sbagliate e rimandi non si leggono da nessun registro, entrano solo se qualcuno li scrive in `--errori`.
  - Quinto seguito (2026-12-06, richiesta del coordinatore delle 00:51): `scripts/rami_git.py`, finora solo in `/mnt/project-files/consumi/`, entra nel repo, e per ogni check legge l'ultimo run della testa (per app e nome, il più recente per `started_at`). Prima prendeva tutti i run dello SHA: sulla #687 i due run rossi delle 00:24:57 e 00:25:29 di «Registro, README e nodo della PR» restavano in vista anche dopo il run verde delle 00:26:36, e il giro delle 00:48 l'ha data rossa.
  - Misura del quinto seguito: `python3 -m pytest -q scripts/tests/test_rami_git.py` passa (6 test; con lo script di prima 3 falliscono). Sulle 15 PR aperte del 6/12 alle 01:00, 12 hanno run doppi sulla testa (sulla #687 33 run per 21 check); nessun esito cambia in quel momento perché quasi tutte hanno ancora run in corso, ma un rosso vecchio non può più coprire un verde nuovo. Limite: un rilancio che salta il job (`skipped`) dopo un rosso conta come verde, come fa GitHub nel riepilogo della PR.
  - Seguito dello stesso giorno (coordinatore, 01:32): la sveglia proponeva il via anche a PR in conflitto con main, e contava come verde una CI fatta solo di check saltati (la #559). Ora `rami_git.py` scrive `mergeable_state` (da `pulls/N`, l'elenco delle PR non lo dà) e dà `SALTATI` quando nessun check finito è verde; `azioni_via` mette ogni PR `dirty` fra i saltati, prima di ogni gesto del via, e `SALTATI` non è verde. Misura: 9 test in `test_rami_git.py` (erano 6) e 4 nuovi nella classe `TestDirtyESaltati`; con gli script di prima 4 di questi falliscono (il quinto, soli saltati nella sveglia, passava già perché la sveglia non conosceva `SALTATI`). La #559 sul ramo vero: `mergeable_state` dirty. Limite: `mergeable_state` può valere `unknown` mentre GitHub lo ricalcola, e allora la PR non si salta.
  - Criteri:
    - [x] la CI di una PR si legge dall'ultimo run di ogni check · `python3 -m pytest -q scripts/tests/test_rami_git.py`
    - [x] una PR dirty, o con soli check saltati, non riceve mai il via · `python3 -m pytest -q scripts/tests/test_sveglia_coordinatore.py -k Dirty`
- [ ] **R-155** Orchestratore dei motori GPU gratuiti (proposto come «R-050b»)
  - Padre: I · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: R-050 · Dal: 2026-12-03 · Fonte: Jfs 3/12 e coordinatore · Budget: 60 · Thread: Orchestratore dei motori GPU · Milestone: continuo
  - Chiusura: `scripts/gpu_orchestra.py` ha adattatori Kaggle e ZeroGPU (Modal e Lightning tolti il 3/12, chiedono la carta) dietro la stessa interfaccia (`invia`, `stato`, `scarica`), uno scheduler che sceglie per VRAM, durata, quota e coda e ripiega sul motore successivo, e un `controllo-settimanale` che emette un rapporto e proposte per una card senza cambiare mai nulla (ADR-0167). Chiude quando il tempo GPU misurato (non stimato) è nello stato. Kaggle ha già girato su un servizio vero con il token di Jfs.
  - Misura: `python3 -m pytest scripts/tests/test_gpu_orchestra.py -q` passa (43 test, senza rete, con adattatori finti). Provato il 3/12 sera: `lancia`, `stato`, `scarica` su Kaggle con un kernel minimo, esito completo. Non provato: ZeroGPU è una bozza; nel riquadro dello stato il tempo GPU è la stima, non la misura; il controllo settimanale è nel job del lunedì (#627) ma non è mai girato su un runner. Il nome «R-050b» non è parsabile dal registro, da qui il numero.
  - Primo seguito (2026-12-05, richiesta di Jfs delle 06:13): `scripts/kaggle_attesa.py` decide ogni quanto guardare un kernel Kaggle dai tempi veri. Registro condiviso `/mnt/project-files/consumi/kaggle-attesa.jsonl` (lanci, stati, esecuzioni esatte), tempo in coda e durata per percentili, intervallo pari al 30% della fine stimata (coda che resta più durata mediana), fra 2 e 60 minuti, jitter ±10%; con meno di 3 campioni resta il controllo fisso di 20 minuti; `attendi` guarda da solo fino alla fine o fino al limite di ore, e con la quota esaurita si ferma e riferisce (ADR-0167, sezione del seguito).
  - Misura del primo seguito: `python3 -m pytest -q scripts/tests/test_kaggle_attesa.py` passa (30 test, senza rete, con `kaggle` e orologio finti). `simula --sintetico 200` (corse SINTETICHE: coda lognormale con mediana 90 minuti, durata 5-130, ciascuna provata con le altre 199): controlli 8,5 contro 9,8 del fisso a 20 minuti, ritardo medio sulla fine 6,3 contro 10,2 minuti, ritardo p95 15,9 contro 18,9; il fisso a 60 minuti fa 3,6 controlli ma scopre la fine con 30,3 minuti di ritardo. Limiti: dati veri solo 5 durate (da 4 a 130 minuti, mediana 15,8) e nessun tempo in coda: l'API di Kaggle non lo dà e nessun file lo registrava. Il registro parte il 5/12 dal kernel F3K4 v2 (lanciato alle 06:10Z); la prima coda vera entra quando parte. Il confronto sui dati veri si rifà con `simula --corse` quando ci sono almeno 10 corse con la coda misurata; fino ad allora il numero sopra dice che l'algoritmo non perde contro il fisso su una coda lunga ipotizzata, non che Kaggle si comporti così.
  - Criteri:
    - [x] l'orchestratore passa i suoi test · `python3 -m pytest -q scripts/tests/test_gpu_orchestra.py`
    - [x] l'attesa adattiva di Kaggle passa i suoi test · `python3 -m pytest -q scripts/tests/test_kaggle_attesa.py`
    - [ ] l'adattatore ZeroGPU non è più una bozza · `! grep -q "bozza Gradio non provata" scripts/gpu_orchestra.py`

- [x] **R-150** Il drago rosso dell'altare si chiama Abithriax, non Arbitrax
  - Padre: F · Resp: `custode-canone`, `regolista` con `autore-documenti` · Dip: — · Dal: 2026-12-03 · Fonte: Jfs 3/12, card «Abithriax ovunque, Arbitrax alias» · Budget: 20 · Thread: Correggere il nome del drago dell'altare · Visto: #591 · f9dcb8d0 · 2026-12-03 · thread piano · Milestone: continuo
  - Chiusura: il nome del modulo (Abithriax, RHoD pag. 115) vale in scheda, censimento, RC-002, catalogo e fixture; «Arbitrax» resta solo come alias dichiarato (nome del file PCGen, archivio di sola lettura) e nei file storici di `plans/`.
  - Misura: `grep -rIli arbitrax . --exclude-dir=.git --exclude-dir=plans --exclude-dir=pregen-pcgen` trova solo alias dichiarati e `build_monster_catalog.py`; `python3 scripts/build_monster_catalog.py --check`, `verifica_scheda.py` e i test del catalogo e dell'impronta passano.


**Nodi nuovi per strumenti, agenti, skill e plugin.** Quando il piano o un thread vede che serve uno strumento, un agente, una skill o un plugin che non c'è, non lo crea di nascosto: aggiunge un nodo (`Padre: C` o `I`) con la misura del miglioramento atteso e il costo in token, e il coordinatore apre il thread corrispondente (regola 14 dell'ADR-0161). Se la misura non c'è, il nodo resta `[!]` con una card a Jfs.


## 6. Ondata D · Milestone e rilascio

Le milestone GitHub erano cinque (1 v1.1.0, 2 v1.2.0, 3 v1.3.0, 4 v1.4.0, 5 v1.5.0); il 2026-12-10 Jfs ha scelto di aggiungere la sesta, v1.6.0 «Interfaccia del DM» (ADR-0181), che è nel registro `plans/milestone.json` e da creare su GitHub. Il 2026-12-02
`milestone_pronte.py` le dà tutte «non pronte»; i criteri falsi sono quelli sotto.

- [x] **R-030** Criteri comuni falsi in quasi tutte le milestone: `fatto-guide`, `fatto-adr-stato`, `fatto-canali`
  - Padre: D · Ordine: 33 · Milestone: v1.2.0 · Visto: #936 · 226c464f · 2026-12-17 · claude
  - Resp: thread di rilascio con `autore-documenti` · Dip: R-178 · Dal: 2026-11-27 · Fonte: `plans/milestone.json`
  - Chiusura: i tre criteri sono veri con la documentazione allineata, non perché si è cambiata la regex.
  - Misura: `python3 scripts/milestone_pronte.py --json` non elenca più questi tre id fra i falsi.
  - Criteri:
    - [x] l'ADR-0126 è accettata, con i lotti 9-12 dichiarati aperti · `grep -qE "Stato\*\*: (accettata|attuata) \(" plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
    - [x] i lotti 9-12 sono nodi del piano, R-175..R-178 · `grep -q "R-178" plans/PIANO-RIPRESA-ORCHESTRATA.md`
    - [x] Jfs conferma il criterio `fatto-guide` di v1.2.0, che è di tipo `dm` · `python3 -c "import json,sys; m=json.load(open('plans/milestone.json')); v=[x for x in m['milestone'] if x.get('versione')=='1.2.0'] if isinstance(m.get('milestone'),list) else []; g=[c for c in v[0]['criteri'] if c['id']=='fatto-guide'] if v else []; sys.exit(0 if len(g)==1 and isinstance(g[0].get('confermato'),dict) and bool(g[0]['confermato'].get('data')) else 1)"`

- [ ] **R-031** Milestone v1.1.0: criterio `readme-adr` falso
  - Padre: D · Milestone: v1.1.0
  - Resp: thread di rilascio · Dip: R-030 · Dal: 2026-11-27 · Fonte: audit 30/11 §5
  - Chiusura: il README rimanda agli ADR come il criterio chiede.
  - Misura: `python3 scripts/milestone_pronte.py --pronte` elenca v1.1.0.

- [x] **R-032** Milestone v1.2.0: criterio `misura-plugin-100` falso
  - Padre: D · Milestone: v1.2.0 · Visto: #680 · 067acbaa · 2026-12-17 · claude
  - Resp: thread di rilascio con `regolista` · Dip: R-030 · Dal: 2026-11-27 · Fonte: audit 30/11 §5
  - Chiusura: fatta nel ramo, da spuntare al merge con la PR e lo SHA (R-030 non è ancora `[x]`). `misura_plugin_regole.py --check [--soglia N]` esce 1 sotto N% (100 di default, conto esatto) e se mancano le fonti in cache; le tre scelte dichiarate (umanoide, «seguire tracce», «utilizzare congegni magici») stanno in `SCELTE_DICHIARATE` e non contano come errori. Il criterio passa da `dm` a `comando` ed è vero: 791/791 giuste per il 3.5 e 217/217 per PF1e. Nessun dato dei plugin è cambiato. Limite: il passo di `ci.yml` è non bloccante (testing) e il criterio vuole la cache SRD e PRD (`riscontro_srd.py scarica`); il doppione «utilizzare congegni magici» e «utilizzare oggetti magici» in `abilita.toml` del 3.5 resta.
  - Misura: `python3 scripts/milestone_pronte.py --pronte` elenca v1.2.0.
  - Criteri:
    - [x] la misura ha un `--check` con soglia · `grep -q "\-\-check" plans/esperimenti/plugin-regole-2026-11-09/misura_plugin_regole.py`
    - [x] le prove del `--check` passano · `python3 -m pytest -q scripts/tests/test_misura_plugin_regole.py`
    - [x] il criterio `misura-plugin-100` di v1.2.0 è un comando · `grep -A6 '"misura-plugin-100"' plans/milestone.json | grep -q '"tipo": "comando"'`

- [ ] **R-226** Chiudere i due marcatori INFERRED del ramo di gruppo: il seme di Hella contro Zog'tar e la Corona di Thorik al rito P3B
  - Padre: E · Ramo: campagna · Resp: thread di Tordek con `custode-canone` e `autore-documenti` · Dip: — (le due scelte di Jfs sono già prese su card, 10/12) · Dal: 2026-12-10 · Fonte: Jfs 10/12 10:46 e 10:48, card sui due marcatori · Budget: 15 · Milestone: continuo
  - Chiusura: sul ramo di gruppo `2026-11-20_session-6.md`, `state.yaml` e `state.md` portano le due scelte come canone (Hella usò un seme che chiamò un Treant; la Corona uscì al rito P3B, la seconda volta) e la baseline dei marcatori scende da 50 a 47. Su main il conto in `ARC07-DEF-4` (r.721) passa da «già tolta una volta» a «due volte», perché DEF-3 §5 dice «la seconda volta»; i quattro booklet che lo riportano si rigenerano dai manifest.
  - Misura: `python3 scripts/inventory_inferred.py --check` sul ramo di gruppo: 50 aperti prima, 47 dopo le due scelte.
  - Criteri:
    - [ ] lo stato non si contraddice · `python3 scripts/validate_state.py`
    - [ ] il conto dei marcatori torna · `python3 scripts/inventory_inferred.py --check`
    - [ ] ARC07-DEF-4 non dice più «già tolta una volta» · `! grep -q "già tolta una volta" "07_il Portale Della Forgia Eterna/ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md"`

- [x] **R-179** Nomi ufficiali degli incantesimi: le tre scelte di Jfs del 29/11 su ARC-08, Salvatore e Abbathor
  - Padre: D · Canale: testing · Resp: `regolista` con `custode-canone` e `autore-documenti` · Dip: — · Dal: 2026-12-05 · Fonte: card di Jfs del 29/11 (ARC-08 «Sì, ovunque in ARC-08»; Salvatore «Sì, con lo stesso livello»; Abbathor «Invisibilità e visione falsa»), seguito della PR #543 e di MS-0255; ADR-0126 · Budget: 10 · Milestone: v1.2.0 · Visto: #681 · b2ba9ab0 · 2026-12-11 · claude
  - Chiusura: in ARC-08 *Potere della Giustizia* diventa *giusto potere* e *Urlo Superiore* diventa *grido superiore* in guida, schede, handout e libretto; Salvatore ha *ninna nanna* e *frastornare* al livello 0, *suono dirompente* al 2°, *chiaroudienza/chiaroveggenza* al 3°; Abbathor ha *invisibilità* (2°, D), *anti-individuazione* (3°, D), *confusione* (4°, D) e *visione falsa* (5°, D), dominio Inganno (card di Jfs del 5/12 per il 3° e il 4°). Con fonte SRD (ADR-0118) si correggono anche la carta di Harbek con *giusto potere*, il tiro salvezza di *grido superiore*, il Collezionista e il glossario §6. Restano fuori, dichiarati: i file di MS-0255.
  - Misura: `python3 scripts/verifica_scheda.py Bestiario 0*/ --json`, `incantesimo.nome` e `incantesimo.lista` prima e dopo nella PR.
  - Criteri:
    - [ ] in ARC-08 non resta nessun *Potere della Giustizia* né *Urlo Superiore* · `! grep -rqiE "potere della giustizia|urlo superiore" "08_La Battaglia Di Hammerfist/" && grep -q "Giusto Potere" "08_La Battaglia Di Hammerfist/ARC08-01-GUIDA-DM.md" && grep -q "Grido Superiore" "08_La Battaglia Di Hammerfist/ARC08-02-SCHEDE-PERSONAGGI-REGOLAMENTO.md"`
    - [ ] Salvatore non ha più i quattro nomi inventati · `! grep -qE "Ammaliare Animali|Nota Dissonante|Luogo Silenzioso|Leggere il Futuro" Bestiario/villain/Salvatore/Salvatore.md && grep -q "Ninna Nanna" Bestiario/villain/Salvatore/Salvatore.md && grep -q "Frastornare" Bestiario/villain/Salvatore/Salvatore.md && grep -q "Suono Dirompente" Bestiario/villain/Salvatore/Salvatore.md && grep -q "Chiaroudienza/Chiaroveggenza" Bestiario/villain/Salvatore/Salvatore.md`
    - [ ] i domini di Abbathor sono di Inganno o di Male · `! grep -qE "allineamento imperscrutabile|visione del vero|animare morti\* \(D\)|veleno\* \(D\)" Bestiario/villain/abbathor-cleric11-cr11.md && grep -q "\*visione falsa\* (D)" Bestiario/villain/abbathor-cleric11-cr11.md && grep -q "\*confusione\* (D)" Bestiario/villain/abbathor-cleric11-cr11.md && grep -q "\*anti-individuazione\* (D)" Bestiario/villain/abbathor-cleric11-cr11.md && grep -q "\*invisibilità\* (D)" Bestiario/villain/abbathor-cleric11-cr11.md`
    - [ ] la carta di Harbek ha la RD SRD di *giusto potere* · `! grep -q "10/male" "08_La Battaglia Di Hammerfist/ARC08-15-HANDOUTS-GIOCATORE.md" && grep -q "riduzione del danno 6/male" "08_La Battaglia Di Hammerfist/ARC08-15-HANDOUTS-GIOCATORE.md"`

- [x] **R-175** Regole complete, lotto 11: parametro `motore`, variante `rumblingstone` e registro delle ibride
  - Padre: D · Resp: thread di rilascio con `regolista` e `sviluppatore` · Dip: — · Dal: 2026-12-05 · Fonte: ADR-0126 (D-B, D-B-bis, D-B-ter), addendum del 2026-12-05; scelta di Jfs del 5/12 («completa i lotti che mancano») · Milestone: v1.2.0 · Visto: #724 · 60a0eb32 · 2026-12-11 · claude
  - Chiusura: `verifica_scheda.py` e il server MCP accettano `motore` = srd35 | dnd35 | pf1e | rumblingstone; con il motore vincolato un elemento di un altro sistema è una violazione; la variante `rumblingstone` sceglie il più forte per elemento intero e scrive il sistema sulla scheda; le forme ibride stanno in il file `ibride.toml` della variante (da creare) e una non registrata è una violazione anche nella variante. Misura prima e dopo sul Bestiario.
  - Misura: `python3 scripts/verifica_scheda.py --motore pf1e Bestiario/mostri/ --json` e il confronto con main dichiarati nella PR; `python3 -m pytest -q scripts/tests/test_verifica_scheda.py` passa con i test nuovi.
  - Criteri:
    - [ ] `verifica_scheda.py` accetta il parametro `motore` · `grep -q "\-\-motore" scripts/verifica_scheda.py`

- [x] **R-176** Regole complete, lotto 9: psionici, invocazioni, manovre e gli altri sottosistemi
  - Padre: D · Resp: thread di rilascio con `regolista` · Dip: R-175 · Dal: 2026-12-05 · Fonte: ADR-0126 (ambito deciso da Jfs il 12/11: tutto ciò che una scheda può scrivere) · Milestone: v1.2.0 · Visto: #745 · 6160e94d · 2026-12-11 · claude
  - Chiusura: i dati dei sottosistemi che una scheda può scrivere sono in `sistemi/` con fonte, e `verifica_scheda` li controlla senza lasciare campi non verificabili per questi sottosistemi; varianti di Unearthed Arcana spente, homebrew del sito fuori.
  - Chiusura: prima fetta fatta nel ramo (psionici, ADR-0126 addendum 2026-12-09): `estrai_psionici.py` scrive `sistemi/dnd35/dati/psionici.toml` (punti potere, poteri conosciuti e livello massimo di Psion, Wilder e Psychic Warrior; punti in più della caratteristica chiave), la capacità `creature.psionici` è nel catalogo (pf1e `non_supportato`, vedi R-177) e `verifica_scheda` giudica `numero.psionici.punti`. Sul Bestiario (152 schede, main 13a494e8) violazioni 3 → 3 e non verificabili 337 → 338 (Sethrax, per il Psionic Talent). Seconda fetta fatta nel ramo (Warlock e Swordsage, ADR-0126 addendum «lotto 9, seconda parte»): `estrai_invocazioni.py` scrive `sistemi/dnd35/dati/invocazioni.toml`, la capacità `creature.invocazioni` è nel catalogo (pf1e `non_supportato`) e `verifica_scheda` giudica `numero.invocazioni.warlock` (dadi di eldritch blast e invocazioni conosciute al livello scritto, senza tolleranza; Warlock con due fonti concordi). Lo Swordsage ha una fonte sola: ogni «Swordsage N» è un non verificabile dichiarato (`numero.invocazioni.swordsage`), mai giudicato. Misura su `Bestiario 0*/` (152 schede): violazioni 3 → 9 (le 6 nuove sono di Artemis, nei master di ARC07), non verificabili 338 → 377 (39 sono del Warlock e dello Swordsage); su `Bestiario` solo, il cancello in CI: 0 violazioni, 223 non verificabili, nessuna voce nuova. Sui master `07_…` e `09_…` 6 violazioni nuove, tutte di Artemis (Warlock 13), dadi corretti dopo la card di Jfs (6d6, dono 5d6); resta la riga delle invocazioni (7 contro 8). Restano manovre e poteri per nome, truename, patto, magia delle ombre e incarnum, e il giudizio dei poteri psionici conosciuti. Il nodo resta aperto.
  - Misura: `python3 plans/esperimenti/plugin-regole-2026-11-09/misura_plugin_regole.py --check` esce 0 con le tabelle nuove, e le violazioni e i non verificabili sul Bestiario sono dichiarati prima e dopo nella PR.
  - Criteri:
    - [ ] i sottosistemi hanno i dati in `sistemi/` e la misura dei plugin resta a soglia piena · `python3 scripts/riscontro_srd.py scarica && python3 plans/esperimenti/plugin-regole-2026-11-09/misura_plugin_regole.py --check`

- [x] **R-177** Regole complete, lotto 10: PF1e completo da aonprd
  - Padre: D · Resp: thread di rilascio con `regolista` · Dip: R-175 · Dal: 2026-12-05 · Fonte: ADR-0126; fonte raggiungibile aonprd.com (OGL) · Milestone: v1.2.0 · Visto: #730 · 0690f88f · 2026-12-11 · claude
  - Dipendenza da R-176 tolta il 2026-12-09 per decisione del coordinatore: R-176 tocca i dati dei sottosistemi in `sistemi/` e R-177 quelli del plugin `pf1e` (`prezzi.toml`, misura), file diversi, quindi i due lotti vanno in parallelo; restano i conflitti attesi solo su piano e CHANGELOG.
  - Chiusura: ogni libro PF1e di aonprd che una scheda può citare ha i suoi dati nel plugin `pf1e` con fonte e riscontro; i prezzi PF1e sono nelle tabelle; le voci senza fonte sono dichiarate.
  - Misura: `python3 plans/esperimenti/plugin-regole-2026-11-09/misura_plugin_regole.py --check` esce 0 sul PF1e esteso; copertura prima e dopo nella PR.
  - Criteri:
    - [x] i prezzi e le armi PF1e dei libri di aonprd sono nel plugin, generati e provati (la misura a soglia piena con la cache, `misura_plugin_regole.py --check`, la lancia il job di ci.yml che scarica le fonti) · `python3 -m pytest -q scripts/tests/test_estrai_prezzi_pf1e.py scripts/tests/test_misura_plugin_regole.py`
  - Residui dichiarati (9/12, MS-0366): la ricchezza di una scheda PF1e e le armi dei manuali non sono ancora lette da `verifica_scheda`; RI/RD, velocità, linguaggi e modificatore di livello delle razze PF1e non hanno ancora un file come nel 3.5; 514 nomi di oggetti non hanno un prezzo fisso nel PRD.

- [x] **R-215** `verifica_scheda` legge le armi del Core e l'addestramento nelle armi per il PF1e
  - Padre: D · Resp: thread di rilascio con `regolista` e `integratore-dm` · Dip: R-177 · Dal: 2026-12-09 · Fonte: ADR-0126; PRD PF1e (Fighter, «Weapon Training»; tabella Weapons; Unarmed Strike) · Milestone: v1.2.0 · Visto: #746 · 33a2b730 · 2026-12-11 · claude
  - Chiusura: il giudizio del danno non salta più i moduli PF1e: dado, critico e bonus delle 72 armi del Core, con l'Addestramento nelle armi del Guerriero come fonte di bonus «forse» (il gruppo non si lega all'arma). Restano ai nodi seguenti la ricchezza PF1e (Tabella 14-9) e le 198 armi dei manuali.
  - Misura: `python3 -m pytest -q scripts/tests/test_danno_pf1e.py` e `verifica_scheda.py` sui due moduli PF1e: 0 violazioni; il Bestiario 3.5 dà lo stesso JSON prima e dopo.
  - Criteri:
    - [x] il danno PF1e si giudica come nel 3.5 più l'Addestramento nelle armi, e il 3.5 non cambia · `python3 -m pytest -q scripts/tests/test_danno_pf1e.py scripts/tests/test_danno.py`
  - Residui dichiarati (9/12): ricchezza di una scheda PF1e (`png.per_livello` manca: la Tabella 14-9 ha PNG base e PNG con classi da PG); le 198 armi di `armi_manuali.toml` (nomi inglesi, nessun lessico italiano); il gruppo dell'addestramento non si mappa sull'arma; la lancia lunga del Miliziano porta uno scudo +2 con un'arma a due mani, dubbio di regola non giudicato.

- [x] **R-216** `verifica_scheda` giudica la ricchezza di una scheda PF1e
  - Padre: D · Resp: thread di rilascio con `regolista` e `integratore-dm` · Dip: R-215 · Dal: 2026-12-10 · Fonte: ADR-0126; PRD PF1e (Core, «Table: NPC Gear», Tabella 14-9; tabelle prezzi di `prezzi.toml`) · Milestone: v1.2.0 · Visto: #752 · 59de497f · 2026-12-16 · claude
  - Chiusura: una scheda PF1e con un'unica statistica si giudica contro la Tabella 14-9 del PRD (colonna «PNG base» se tutte le classi sono da PNG, «eroico» altrimenti), coi prezzi del PRD per gli oggetti del Core; ciò che il PRD non prezza in una tabella sola non entra nel conto, quindi la somma è un minimo e non dà falsi rossi.
  - Misura: `python3 -m pytest -q scripts/tests/test_ricchezza_pf1e.py scripts/tests/test_ricchezza.py`; i due moduli PF1e e il Bestiario 3.5 danno lo stesso risultato prima e dopo (0 violazioni).
  - Criteri:
    - [x] la ricchezza PF1e si giudica con la Tabella 14-9 e i prezzi del PRD, e il 3.5 non cambia · `python3 -m pytest -q scripts/tests/test_ricchezza_pf1e.py`
  - Residui dichiarati (10/12): scudi, materiali (adamantio, mithral), pergamene e archi compositi non entrano nel conto PF1e; il modificatore di livello vale 0 solo per le sette razze del Core, le altre restano non verificabili; i moduli PF1e del repo hanno più schede per file e la ricchezza non le giudica (come nel 3.5); le 198 armi dei manuali sono il nodo seguente.

- [x] **R-217** `verifica_scheda` legge le 198 armi dei manuali PF1e
  - Padre: D · Resp: thread di rilascio con `regolista` e `integratore-dm` · Dip: R-215 · Dal: 2026-12-10 · Fonte: ADR-0126; PRD PF1e (tabelle di armi di apg, uc, ue, arg, tech) · Milestone: v1.2.0 · Visto: #760 · 4aa36e95 · 2026-12-16 · claude
  - Chiusura: dado, critico e impugnatura delle armi di `armi_manuali.toml` stanno nella tabella del danno PF1e, col nome inglese del PRD; il Core vince su un nome uguale; un dado «Special» e la Forza nel danno delle armi a distanza dei libri non si giudicano e restano dichiarati non verificabili.
  - Misura: `python3 -m pytest -q scripts/tests/test_danno_pf1e.py`; i due moduli PF1e danno lo stesso risultato di prima (0 violazioni).
  - Criteri:
    - [x] le armi dei manuali PF1e si giudicano per dado e critico, e il 3.5 non cambia · `python3 -m pytest -q scripts/tests/test_danno_pf1e.py`
  - Residui dichiarati (10/12): nessun nome italiano per le armi dei libri (il lessico PF1e non ha le armi: una scheda in italiano con «katana» o «kusarigama» fuori da questi nomi resta «arma che la tabella non ha»); 4 armi con dado «Special» (id rifle, mindrender, nuclear resonator, stun baton); la Forza nel danno di un'arma a distanza dei libri; 17 armi senza sezione nella tabella del PRD, quindi senza impugnatura.

- [x] **R-223** `verifica_scheda` giudica la velocità a terra delle schede PF1e
  - Padre: D · Resp: thread di rilascio con `regolista` e `integratore-dm` · Dip: R-217 · Dal: 2026-12-10 · Fonte: ADR-0126; PRD PF1e (book-cr: razze del Core, «Armor and Shields», «Base Speed», «Fast Movement», «Table: Monk»; book-b1…b4: velocità delle creature) · Milestone: v1.2.0 · Visto: #762 · 821e5744 · 2026-12-16 · claude
  - Chiusura: il plugin `pf1e` ha `movimento.toml` (sette razze del Core, 12 armature con categoria, tabella della velocità ridotta, barbaro e monaco) scritto da un estrattore con `--check`, `creature_base.toml` porta `vel` a 1068 creature su 1138, e `verifica_scheda` giudica la velocità PF1e come quella del 3.5: il nano non rallenta, il monaco la perde con armatura o scudo, una «+N armatura» senza nome è un dubbio e non una violazione.
  - Misura: `python3 -m pytest -q scripts/tests/test_velocita_pf1e.py scripts/tests/test_velocita.py`; `estrai_movimento_pf1e.py --check`; Giardino e Drappo PF1e senza violazioni (10 righe di velocità, 1 dubbio).
  - Criteri:
    - [x] la velocità PF1e si giudica con razze, armature, barbaro e monaco del PRD, e il 3.5 non cambia · `python3 -m pytest -q scripts/tests/test_velocita_pf1e.py`
  - Residui dichiarati (10/12): le razze fuori dal Core hanno velocità solo se la scheda dichiara la creatura base (campo `vel`); il carico (medio o pesante) non si conta; uno scudo scritto con un nome che la tabella PF1e non legge rende dubbia la velocità del monaco; le velocità di scavare, nuotare, scalare e volare non si giudicano (come nel 3.5).

- [x] **R-224** `verifica_scheda` giudica i linguaggi automatici delle schede PF1e
  - Padre: D · Resp: thread di rilascio con `regolista` e `integratore-dm` · Dip: R-223 · Dal: 2026-12-10 · Fonte: ADR-0126; PRD PF1e (book-cr: «Languages» delle sette razze del Core, «Bonus Languages» del druido) · Milestone: v1.2.0 · Visto: #764 · 6675a564 · 2026-12-16 · claude
  - Chiusura: il plugin `pf1e` ha `linguaggi.toml` (sette razze del Core, Druidico del druido) scritto da un estrattore con `--check`, e `verifica_scheda` giudica la riga dei linguaggi come nel 3.5; il gnomo PF1e parla anche Silvano.
  - Misura: `python3 -m pytest -q scripts/tests/test_linguaggi_pf1e.py scripts/tests/test_linguaggi.py`; `estrai_linguaggi_pf1e.py --check`; 0 violazioni su tutto il repo.
  - Criteri:
    - [x] i linguaggi PF1e di razza e classe si giudicano col PRD, e il 3.5 non cambia · `python3 -m pytest -q scripts/tests/test_linguaggi_pf1e.py`
  - Residui dichiarati (10/12): le razze fuori dal Core (aasimar, tiefling, orchi, goblin e le altre dell'Advanced Race Guide) restano non verificabili finché non hanno un modificatore di livello (R-230); i linguaggi a scelta per l'Intelligenza alta non sono automatici e non si giudicano; nel repo nessuna scheda PF1e di una razza del Core ha oggi una riga dei linguaggi, quindi il guadagno misurato è 0 schede.

- [x] **R-230** `verifica_scheda` riconosce le 29 razze dell'Advanced Race Guide del PF1e
  - Padre: D · Resp: thread di rilascio con `regolista` e `integratore-dm` · Dip: R-224 · Dal: 2026-12-10 · Fonte: ADR-0126; PRD PF1e (book-arg.db: «<Razza> Racial Traits» delle 29 razze oltre il Core) · Milestone: v1.2.0 · Visto: #777 · 0425c66a · 2026-12-16 · claude
  - Chiusura: il plugin `pf1e` ha `mdl.toml` (tipo di creatura e nome con cui una scheda scrive la razza), e `movimento.toml` e `linguaggi.toml` coprono anche le razze dell'Advanced Race Guide, tutto scritto da estrattori con `--check`. Il PRD PF1e non ha il modificatore di livello (l'unico «level adjustment» è in una metamagia): le razze dell'ARG sono per un personaggio di 1° livello senza dadi vita razziali, quindi `mdl = 0`.
  - Misura: `python3 -m pytest -q scripts/tests/test_mdl_pf1e.py scripts/tests/test_velocita_pf1e.py scripts/tests/test_linguaggi_pf1e.py`; `estrai_mdl_pf1e.py --check`; stesse 5 violazioni di main su tutto il repo (3.5, abbazia).
  - Criteri:
    - [x] le razze dell'ARG hanno tipo, velocità e linguaggi dal PRD e il 3.5 non cambia · `python3 -m pytest -q scripts/tests/test_mdl_pf1e.py`
  - Residui dichiarati (10/12): la velocità dello svirfneblin e i linguaggi di 16 razze (a scelta o non scritti nel file) non entrano; la resistenza agli incantesimi e la riduzione del danno razziali sono di R-231; il tiefling e le altre razze con tratti a scelta non si giudicano nei tratti.

- [x] **R-231** `verifica_scheda` giudica RI, RD e immunità dei tipi delle schede PF1e
  - Padre: D · Resp: thread di rilascio con `regolista` e `integratore-dm` · Dip: R-230 · Dal: 2026-12-10 · Fonte: ADR-0126; PRD PF1e (book-arg: «Spell Resistance» di drow e svirfneblin; book-cr: «Diamond Soul», «Damage Reduction» del barbaro; book-b1: «Traits» dei tipi) · Milestone: v1.2.0 · Visto: #809 · bf6ca04e · 2026-12-16 · claude
  - Chiusura: il plugin `pf1e` ha `difese.toml` scritto da un estrattore con `--check`, e `verifica_scheda` giudica come nel 3.5 la RI di razza (drow 6, svirfneblin 11, più i livelli di classe), il monaco (livello + 10 dal 13°), la RD del barbaro (1/— dal 7°, +1 ogni tre livelli) e le immunità del tipo (con il sanguinamento in più per costrutti e non morti).
  - Misura: `python3 -m pytest -q scripts/tests/test_difese_pf1e.py scripts/tests/test_difese.py`; `estrai_difese_pf1e.py --check`; su tutto il repo le stesse 5 violazioni di main.
  - Criteri:
    - [x] RI, RD e immunità PF1e si giudicano col PRD e il 3.5 non cambia · `python3 -m pytest -q scripts/tests/test_difese_pf1e.py`
  - Residui dichiarati (10/12): la RI dei mostri (azer, rakshasa e simili) e le immunità del tipo elementale non entrano, perché il PRD le dà scheda per scheda; le resistenze a energia di razza (aasimar, tiefling…) e la RI condizionata di aasimar e nano non si giudicano; nel repo nessuna scheda PF1e ha oggi un caso di questi, quindi il guadagno misurato è 0 schede.

- [x] **R-233** `verifica_scheda` legge anche i nomi italiani delle armi PF1e dei libri
  - Padre: D · Resp: thread di rilascio con `regolista` e `integratore-dm` · Dip: R-224 · Dal: 2026-12-10 · Fonte: ADR-0126; Golarion Insider, tabelle «Armi» e «Armi da Fuoco» (pagine salvate a mano da Jfs il 10/12: il sito ha un controllo anti-bot) · Milestone: v1.2.0 · Visto: #812 · 8b840773 · 2026-12-16 · claude
  - Chiusura: `armi_nomi_it.toml` dà il nome italiano a 80 delle 198 armi di `armi_manuali.toml`, con la fonte su ogni voce, scritto da `estrai_nomi_armi_pf1e.py` con `--check`; solo il nome italiano e la corrispondenza numerica, nessun testo copiato. L'abbinamento è per firma (costo, danno Piccola e Media, critico, gittata) e vale solo se univoco; `dmcore.danno` aggiunge i nomi alla tabella delle armi.
  - Misura: `python3 -m pytest -q scripts/tests/test_armi_nomi_it_pf1e.py scripts/tests/test_danno_pf1e.py`; `estrai_nomi_armi_pf1e.py --check <cartella delle pagine>`; nel repo nessuna scheda PF1e usa oggi uno di questi nomi.
  - Criteri:
    - [x] 80 nomi italiani delle armi PF1e dei libri, ognuno con la sua fonte e un'arma sola, e il 3.5 non cambia · `python3 -m pytest -q scripts/tests/test_armi_nomi_it_pf1e.py`
  - Residui dichiarati (10/12): 118 armi restano senza nome italiano (firme ambigue, 28 della Tecnologia assenti dal wiki, 4 col dado «Special», varianti dell'ARG); l'abbinamento per firma è un'ipotesi misurata, non un rimando del sito; le pagine non sono nel repo, quindi il `--check` si fa solo con la cartella salvata a mano; i nomi italiani di talenti e incantesimi (colonna «Nome Originale» del wiki) non entrano; due divergenze di fonte e un nome non tradotto («Scissor») sono dichiarati in MS-0409.

- [x] **R-178** Regole complete, lotto 12: MCP, documentazione e chiusura del programma
  - Padre: D · Resp: thread di rilascio con `integratore-dm` e `autore-documenti` · Dip: R-175, R-177 · Dal: 2026-12-05 · Fonte: ADR-0126 · Milestone: v1.2.0 · Visto: #750 · 36f24ff3 · 2026-12-11 · claude
  - Chiusura: gli strumenti MCP espongono `motore` e la verifica completa; le guide dicono lo stato vero; l'ADR-0126 passa a «attuata» con l'elenco dei residui promessi (prezzi, mostri dei manuali, dadi degli attacchi naturali, razza e ira, derivati e copie in prosa) chiusi o dichiarati.
  - Misura: `python3 scripts/validate_docs.py` e `python3 scripts/milestone_pronte.py --json` senza criteri falsi per il programma delle regole.
  - Criteri:
    - [ ] l'ADR-0126 passa ad «attuata» · `grep -q "Stato\*\*: attuata" plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`

- [x] **R-218** Regole complete: il grado di sfida delle razze e dei modelli fuori dalla fonte si ricostruisce
  - Padre: D · Resp: thread di rilascio con `regolista` · Dip: R-178 · Dal: 2026-12-10 · Fonte: ADR-0126, addendum del 2026-12-10 (residui dichiarati); richiesta di Jfs del 10/12 · Milestone: v1.3.0 · Visto: #825 · f0a1b071 · 2026-12-11 · claude
  - Chiusura: entrano nei dati della razza il dado vita e il grado di partenza di abishai, flind, naga d'ossa, githyanki, orog, myconid e razorfiend, con una sola fonte dichiarata se non c'è la seconda; le schede senza composizione dei dadi vita restano non verificabili e si elencano a Jfs, che decide se si correggono. Contesto: 65 schede del Bestiario hanno il grado di sfida non verificabile: razza senza dado vita noto (githyanki, orog, myconid, razorfiend, cultisti), composizione dei dadi vita non scritta, modello o avanzamento.
  - Misura: `verifica_scheda.py Bestiario --json`: i non verificabili `numero.gs` scendono da 65 e il numero nuovo è scritto nella PR; violazioni dichiarate prima e dopo.
  - Criteri:
    - [ ] i dati delle razze nominate esistono e un test li legge · `python3 -m pytest -q scripts/tests/test_gs_razze.py`

- [x] **R-219** Regole complete: il dado degli attacchi naturali coi modelli
  - Padre: D · Resp: thread di rilascio con `regolista` · Dip: R-178 · Dal: 2026-12-10 · Fonte: ADR-0126, addendum del 2026-12-10 (residui dichiarati); richiesta di Jfs del 10/12 · Milestone: v1.3.0 · Visto: #766 · 26a7bcd7 · 2026-12-11 · claude
  - Chiusura: il dado degli attacchi naturali si ricostruisce dalla base della creatura anche coi modelli. Le armi fuori tabella (scudo, balista, raffica di colpi) restano fuori da questo nodo: le 198 armi dei manuali sono di R-217 nel thread PF1e. Contesto: 51 righe di danno sono non verificabili: la maggior parte è attacco naturale col dado che viene dalla creatura, il resto armi fuori tabella.
  - Misura: `verifica_scheda.py Bestiario --json`: i non verificabili `numero.danno` per attacco naturale scendono dal conto di oggi, da contare nella PR; numero nuovo nella PR; violazioni prima e dopo.
  - Criteri:
    - [ ] il dado degli attacchi naturali coi modelli è giudicato · `python3 -m pytest -q scripts/tests/test_danno_naturale.py`

- [x] **R-220** Regole complete: la CA, la velocità e i prestigi che il verificatore non legge
  - Padre: D · Resp: thread di rilascio con `regolista` · Dip: R-178 · Dal: 2026-12-10 · Fonte: ADR-0126, addendum del 2026-12-10 (residui dichiarati); richiesta di Jfs del 10/12 · Milestone: v1.3.0 · Visto: #813 · 817db844 · 2026-12-11 · claude
  - Chiusura: la CA con voci non riconosciute e la velocità ridotta dall'armatura si giudicano o si dichiarano non verificabili con il motivo; i requisiti di prestigio non numerici restano a Jfs. Contesto: 26 righe di CA senza voci elencate, 10 velocità con armatura e più righe di CA, 10 requisiti di prestigio che non si riducono a un numero (speciali, gradi, allineamento).
  - Misura: `verifica_scheda.py Bestiario --json`: `numero.CA`, `numero.velocita` e `prestigio.*` non verificabili scendono da 26, 10 e 10; numeri nuovi nella PR.
  - Criteri:
    - [ ] la CA e la velocità con armatura sono giudicate · `python3 -m pytest -q scripts/tests/test_ca_velocita.py`

- [x] **R-221** Regole complete: manovre e poteri per nome, truename, patto, ombra e incarnum
  - Padre: D · Resp: thread di rilascio con `regolista` · Dip: R-178 · Dal: 2026-12-10 · Fonte: ADR-0126, addendum del 2026-12-10 (residui dichiarati); richiesta di Jfs del 10/12 · Milestone: v1.3.0 · Visto: #959 · 6a3469bd · 2026-12-19 · thread piano
  - Chiusura: per ciascun sottosistema entrano solo nomi e numeri, con due fonti per dato (ADR-0126 D-D) o una sola dichiarata; l'inventario `COPERTURA-DNDTOOLS-2026-12-09.md` dice da quale pagina. Contesto: R-176 ha chiuso psionici, Warlock e Swordsage; le manovre dei Tome of Battle oltre la Swordsage, il truenaming, il patto, la magia delle ombre, l'incarnum e i poteri per nome erano il residuo, e oggi sono tutti in tabella.
  - Lotto 1 (2026-12-18): manovre dei Tome of Battle fatte (204 voci, 200 con due fonti, 4 con una; MS-0471; conti corretti dal lotto 2); restano truenaming, patto, magia delle ombre, incarnum e i poteri psionici per nome.
  - Lotto 3 (2026-12-19): magia delle ombre del Tome of Magic fatta (69 misteri: 9 fondamentali, 21 da apprendista, 21 da iniziato, 18 da maestro; tutti con due fonti, confrontate per nome fra dndtools e PCGen; MS-0476); restano truenaming, patto, incarnum e i poteri psionici per nome.
  - Lotto 4 (2026-12-19): patto del Tome of Magic fatto (51 vestigi: livelli 1-8 con 5, 5, 6, 10, 5, 9, 3 e 4, più 4 epici senza CD di legame; 32 a due fonti concordi su livello, CD e requisito, 19 a fonte unica dndtools dichiarata, 0 discordanze; MS-0477); restano truenaming, incarnum e i poteri psionici per nome.
  - Lotto 5 (2026-12-19): truenaming del Tome of Magic fatto (65 enunciati in tre lessici: Evolving Mind 43 con 5, 8, 8, 8, 8 e 6 per livello da 1 a 6, Crafted Tool 10 con 2 per livello da 1 a 5, Perfected Map 12 con 3 per livello da 1 a 4; fonte unica dndtools dichiarata, perché PCGen non elenca gli enunciati; livelli riscontrati per nome con le schede della stessa pagina, 65 su 65 senza differenze; MS-0478); restano incarnum e i poteri psionici per nome.
  - Lotto 6 (2026-12-19): incarnum fatto (117 soulmeld per coppia classe-nome, 89 nomi distinti: Incarnate 47, Soulborn 32, Totemist 38, ciascuno con la sua chakra; fonte unica PCGen dichiarata, perché srd.dndtools.org non ha un elenco dei soulmeld; solo le tre classi del libro, fuori le classi di prestigio e le razze; MS-0480); restano i poteri psionici per nome.
  - Lotto 7 (2026-12-19): poteri psionici dell'SRD per nome fatti (255 poteri dell'Expanded Psionics Handbook: 161 della lista Psion/Wilder, livelli 1-9 con 42, 29, 22, 17, 12, 12, 12, 8 e 7, e 94 della lista Psychic Warrior, livelli 1-6 con 34, 23, 16, 11, 5 e 5; tutti e 255 con due fonti concordi, dndtools `powersAllCore.html` e PCGen `xph_spells.lst`, 0 discordanze di livello o di lista; solo nome, lista, livello e fonti, senza descrizioni né punti potere; fuori i poteri di disciplina del Psion e quelli dei manuali oltre l'Expanded Psionics Handbook, dichiarati in `[[non_coperti]]`; MS-0481); il criterio dei poteri passa e R-221 va a 6 su 6.
  - Misura: `misura_plugin_regole.py --check` esce 0; violazioni e non verificabili sul Bestiario dichiarati prima e dopo.
  - Criteri:
    - [x] manovre dei Tome of Battle per nome (lotto 1) · `python3 -m pytest -q scripts/tests/test_sottosistemi_residui.py -k Tob`
    - [x] truenaming ha i suoi dati e un test · `python3 -m pytest -q scripts/tests/test_sottosistemi_residui.py -k truename`
    - [x] il patto ha i suoi dati e un test · `python3 -m pytest -q scripts/tests/test_sottosistemi_residui.py -k patto`
    - [x] la magia delle ombre ha i suoi dati e un test · `python3 -m pytest -q scripts/tests/test_sottosistemi_residui.py -k ombra`
    - [x] l'incarnum ha i suoi dati e un test · `python3 -m pytest -q scripts/tests/test_sottosistemi_residui.py -k incarnum`
    - [x] i poteri psionici per nome hanno i loro dati e un test · `python3 -m pytest -q scripts/tests/test_sottosistemi_residui.py -k poteri`

- [x] **R-222** Regole complete: le nove pagine di manuali di dndtools che rispondono 404
  - Padre: D · Resp: thread di rilascio con `regolista` · Dip: R-178 · Dal: 2026-12-10 · Fonte: ADR-0126, addendum del 2026-12-10 (residui dichiarati); richiesta di Jfs del 10/12 · Milestone: v1.3.0 · Visto: #946 · 07344882 · 2026-12-18 · azione piano
  - Chiusura: si riprovano gli indirizzi, si cerca una seconda fonte per gli incantesimi e le classi di quei nove manuali, e si dichiara ciò che resta non coperto. Contesto: spellsca, cadv, cc, cdiv, cmage, cscou, cwar, fc1 e fc2 non sono raggiungibili: i loro incantesimi e le loro classi non sono misurati.
  - Misura: `estrai_liste_dndtools.py PAGINE --check` esce 0 con le pagine nuove; il conto dei non coperti è nella PR.
  - Criteri:
    - [x] l'elenco dei manuali non raggiungibili è aggiornato · `python3 -m pytest -q scripts/tests/test_liste_dndtools.py`

- [ ] **R-228** Regole complete: le schede RHoD si verificano contro il libro e si riscrivono con la ricetta
  - Padre: D · Resp: thread di rilascio con `regolista` · Dip: R-178 · Dal: 2026-12-10 · Fonte: richiesta di Jfs del 10/12 (copia acquistata di Red Hand of Doom, mai nel repo); ADR-0182 · Milestone: v1.3.0 · Thread: Verificare le schede con il libro RHoD
  - Chiusura: ogni scheda del Bestiario con un blocco nel libro ha la ricetta di potenziamento (base del libro più DV, livelli e modelli fino al GS della scheda) e le voci di CA, così DV e CA si verificano dalla ricetta anche senza il PDF in CI; razorfiend-green-cr9 e rethmar-militia-cr05 si correggono con la regola del bestiario (la base della regola, poi le regole fino al GS voluto). Il libro resta fuori dal repo: solo esito, pagina e ricetta.
  - Misura: `verifica_scheda.py Bestiario --json`: non verificabili 206 prima, 203 con la sola velocità (#791), numero nuovo nella PR; violazioni prima e dopo; `riscontro_libro.py` senza `scarto`.
  - Criteri:
    - [ ] il riscontro col libro e la chiusura della velocità sono provati · `python3 -m pytest -q scripts/tests/test_riscontro_libro.py`

- [!] **R-033** Milestone v1.3.0: criteri `volume-letto-dm` e `serata-letta-dm` falsi
  - Padre: D · Milestone: v1.3.0
  - Resp: Jfs (lettura del DM, conferma con data e luogo) · Dip: R-030 · Dal: 2026-11-27 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGJsgDHwotye7a9TmUPTec1P · Fonte: audit 30/11 §5
  - Chiusura: il DM conferma la lettura del volume e della serata, e la conferma entra in `plans/milestone.json` con data e luogo.
  - Misura: `python3 scripts/milestone_pronte.py --pronte` elenca v1.3.0.

- [!] **R-034** Milestone v1.4.0: criteri `voci-chiuse` e `aperte-solo-tavolo` falsi
  - Padre: D · Milestone: v1.4.0
  - Resp: Jfs per le voci di tavolo, `custode-memoria` per le altre · Dip: R-030, R-054, R-056, R-057 · Dal: 2026-11-27 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGJsgDHwotye7a9TmUPTec1P · Fonte: audit 30/11 §5
  - Chiusura: le voci del blocco 2 (indice P19-P30) sono chiuse e restano aperte solo quelle che toccano il tavolo.
  - Misura: `python3 scripts/milestone_pronte.py --pronte` elenca v1.4.0.

- [ ] **R-035** Milestone v1.5.0: criteri `shellcheck-bloccante`, `convertitori-test`, `impronte-ci`, `conflitti-ci`, `strict-predefinito` falsi
  - Padre: D · Milestone: v1.5.0
  - Resp: thread «Chiudere il piano PIATTAFORMA…» con `sviluppatore` · Dip: R-004, R-015, R-030 · Dal: 2026-11-27 · Fonte: audit 30/11 §5
  - Chiusura: ognuno dei cinque criteri è vero per cambiamento del repo, non della regex.
  - Misura: `python3 scripts/milestone_pronte.py --pronte` elenca v1.5.0.

- [ ] **R-036** Rilascio 1.1.0: PR di rilascio con card a Jfs prima del tag
  - Padre: D · Milestone: v1.1.0
  - Resp: coordinatore con `piattaforma`; il tag è di Jfs · Dip: R-031 · Dal: 2026-11-27 · Fonte: memoria, `docs/how-to/RILASCIO.md`
  - Chiusura: la PR di rilascio è unita con una rottura della superficie pubblica dichiarata o esclusa (se c'è, la 1.1.0 diventa 2.0.0), e la card ha avuto risposta.
  - Misura: `git tag --list "v1.1.0"` stampa il tag.
  - Criteri:
    - [x] il tag v1.1.0 è su origin · `git ls-remote --tags origin refs/tags/v1.1.0 | grep -q .`
    - [x] la release v1.1.0 è pubblicata su GitHub · `test "$(gh api repos/gsamuele78/RumblingStone/releases/tags/v1.1.0 --jq .tag_name)" = v1.1.0`

- [ ] **R-184** Ogni nodo dichiara la sua milestone, e la milestone si calcola dai nodi (ADR-0177)
  - Padre: D · Canale: unstable · Resp: coordinatore con `autore-documenti` · Dip: — · Dal: 2026-12-09 · Fonte: card di Jfs del 9/12 (opzione D, thread «Legare le milestone al piano master»), PROPOSTA-MILESTONE-E-PIANO · Budget: 30 · Milestone: continuo
  - Chiusura: il campo `Milestone:` (una versione del registro, `continuo` o `da-collocare`) è su tutti i nodi; `milestone.json` ha il criterio `piano` `nodi-fatti` per v1.2.0..v1.5.0; `piano_ripresa.py --check` boccia un nodo aperto senza campo, un valore fuori dal registro e un nodo del ramo campagna su un rilascio; `--milestone [--stati FILE]` dà avanzamento e prontezza per milestone, separati, e le eccezioni (aperti su una milestone rilasciata, da collocare). Scelte di Jfs del 9/12: ondata H in v1.5.0, C e F continuo, G e I continuo (la consigliata, finché la card non ha risposta). Resta fuori, per R-105 e per «Far avanzare il piano in automatico»: il cruscotto del README e il giro della sveglia che legge `--milestone`.
  - Misura: `python3 scripts/piano_ripresa.py --check` esce 0 e `python3 -m pytest -q scripts/tests/test_piano_ripresa.py scripts/tests/test_milestone_pronte.py` passa; `python3 scripts/piano_ripresa.py --milestone --stati <uscita di milestone_pronte.py --json>` elenca R-031 e R-036 come aperti su v1.1.0, già rilasciata.
  - Criteri:
    - [ ] ogni nodo non fatto ha il campo · `python3 scripts/piano_ripresa.py --check`
    - [ ] il criterio `piano` è nel registro e lo script lo valuta · `python3 scripts/milestone_pronte.py --check --solo-integrita`
    - [ ] le prove del campo, del riepilogo e del criterio passano · `python3 -m pytest -q scripts/tests/test_piano_ripresa.py scripts/tests/test_milestone_pronte.py`

### Interfaccia del DM separata dal motore (ADR-0181)

- [x] **R-234** Il motore del DM ha una porta sola e le interfacce sono adattatori: l'ADR e i nodi
  - Padre: D · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: — · Dal: 2026-12-10 · Fonte: Jfs 10/12 («non un menu ma una UX per il DM, con il motore diviso dall'interfaccia»), ADR-0181 · Budget: 30 · Thread: Progettare la UX del DM separata dal motore · Milestone: continuo · Visto: #792 · 59a9a319 · 2026-12-10 · thread UX del DM
  - Chiusura: ADR-0181 è accettata con le fonti lette e le alternative scartate; i nodi R-235..R-241 sono nel piano con dipendenze e criteri; `PIANO-CICLO-DI-SESSIONE-E-MENU.md` dichiara superata la pausa del menu e rimanda ad ADR-0181. Nessuna implementazione in questa PR. I nodi R-235..R-241 sono sulla milestone v1.6.0 «Interfaccia del DM», scelta da Jfs sulla card del 10/12 (nuova, per non ritardare v1.5.0 Piattaforma).
  - Misura: `python3 scripts/piano_ripresa.py --check` esce 0 e `python3 scripts/validate_docs.py` passa.
  - Criteri:
    - [x] ADR-0181 esiste ed è accettata · `grep -q "Stato\*\*: accettata" plans/adr/ADR-0181-il-motore-del-dm-ha-una-porta-e-le-interfacce-sono-adattatori.md`
    - [x] i sette nodi figli sono nel piano · `test "$(grep -c '^- \[.\] \*\*R-23[5-9]\*\*\|^- \[.\] \*\*R-24[01]\*\*' plans/PIANO-RIPRESA-ORCHESTRATA.md)" = 7`
    - [x] il piano del ciclo cita ADR-0181 · `grep -q "superata" plans/PIANO-CICLO-DI-SESSIONE-E-MENU.md && grep -q "ADR-0181" plans/PIANO-CICLO-DI-SESSIONE-E-MENU.md`

- [ ] **R-235** La porta del motore: l'esecutore del manifest esce dal server MCP e la busta JSON ha una versione
  - Padre: R-234 · Canale: unstable · Resp: `integratore-dm`, poi `autore-documenti` · Dip: R-178 · Dal: 2026-12-10 · Fonte: ADR-0181 §1, §8; bozza di ADR-0068 nel §7 di PIANO-CICLO-DI-SESSIONE-E-MENU · Budget: 60 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: `dmcore/esecutore.py` applica le sei difese S-1..S-6 e restituisce una busta JSON con versione; `mcp_server.py` lo usa e non ha più una sua copia; l'uscita dei 179 tool (o quanti il manifest ne conta allora) è identica a prima; `dm.py` ha `--json` su almeno `sistemi`, `doctor` e `bestiario` con stdout di soli dati; i codici di uscita sono nel manifest. Misura prima e dopo dichiarata nella PR. Parte dopo R-178, che tocca lo stesso `mcp_server.py`, e solo quando quel nodo ha davvero esposto `motore` nel server MCP (`grep -q motore scripts/mcp_server.py`). Prima del refactoring il thread salva la foto delle uscite dei tool in `scripts/tests/dati/uscite-tool-prima.json`: è la baseline del banco. <!-- validate-docs: futuro -->
  - Misura: `python3 scripts/mcp_server.py --self-check` esce 0 e `python3 -m pytest -q scripts/tests/test_esecutore.py` passa con il banco prima/dopo.
  - Criteri:
    - [ ] la baseline delle uscite dei tool è nel repo, presa prima del refactoring · `test -s scripts/tests/dati/uscite-tool-prima.json`
    - [ ] l'esecutore è in dmcore e il server MCP non ne ha una copia · `test -f scripts/dmcore/esecutore.py && grep -q "^def esegui" scripts/dmcore/esecutore.py && ! grep -q "^def esegui" scripts/mcp_server.py && grep -q "dmcore.esecutore" scripts/mcp_server.py`
    - [ ] le uscite dei tool sono identiche alla baseline · `python3 -m pytest -q scripts/tests/test_esecutore.py -k invarianza`
    - [ ] `dm.py sistemi --json`, `doctor --json` e `bestiario --json` scrivono solo JSON su stdout · `python3 -m pytest -q scripts/tests/test_esecutore.py -k json_dm`
    - [ ] i codici di uscita sono nel manifest · `python3 scripts/tools_manifest.py --check`

- [ ] **R-236** Le integrazioni di `dm.py` si accendono e si spengono: `integrazioni.toml` e pluggy dentro il pacchetto
  - Padre: R-234 · Canale: unstable · Resp: `integratore-dm` con `piattaforma`, poi `autore-documenti` · Dip: R-235 · Dal: 2026-12-10 · Fonte: ADR-0181 §4; ADR-0112 I3 (entry point bocciati) · Budget: 60 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: prima il confronto fra un registro minimo e pluggy sulle due integrazioni pilota (errori di firma presi alla registrazione, righe di codice, ordine degli hook), scritto in `docs/audit/integrazioni-pluggy.md`; se pluggy vince su almeno uno, è in `scripts/dmcore/_vendor/` con versione e sha256 in `LIBRERIE.toml`, controllati da un test, altrimenti resta il registro nel formato di ADR-0111. `integrazioni.toml` dichiara per ogni integrazione modulo, stato e capacità (rete, scrittura di canone, GPU); `dm.py integrazioni elenca|abilita|disabilita|--check` funzionano; il caricamento è da elenco con `importlib`, e un modulo non in elenco o fuori dalle cartelle del repo non si carica (prova ostile); due integrazioni pilota (ComfyUI e la pubblicazione Homebrewery) passano dal nuovo meccanismo con uscite identiche.  <!-- validate-docs: futuro -->
  - Misura: `python3 scripts/dm.py integrazioni --check` esce 0 e `python3 -m pytest -q scripts/tests/test_integrazioni.py` passa, compresa la prova ostile.
  - Criteri:
    - [ ] il confronto fra registro e pluggy ha le misure e la decisione · `grep -q "^Decisione:" docs/audit/integrazioni-pluggy.md`
    - [ ] se pluggy entra, è fissato con sha256 e il test lo ricontrolla · `python3 -m pytest -q scripts/tests -k librerie`
    - [ ] il cancello delle integrazioni esce 0 · `python3 scripts/dm.py integrazioni --check`
    - [ ] un modulo non in elenco non si carica · `python3 -m pytest -q scripts/tests/test_integrazioni.py -k ostile`
    - [ ] disabilitare ComfyUI toglie i suoi comandi e riabilitarlo li rimette · `python3 -m pytest -q scripts/tests/test_integrazioni.py -k abilita`

- [ ] **R-237** L'API REST locale: contratto OpenAPI 3.1 generato dal manifest e server a libreria standard
  - Padre: R-234 · Canale: unstable · Resp: `sviluppatore` con `integratore-dm`, poi `autore-documenti` · Dip: R-235 · Dal: 2026-12-10 · Fonte: ADR-0181 §3 · Budget: 60 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: `dm.py api` serve su `127.0.0.1` con token, in sola lettura per difetto; il file OpenAPI 3.1 è generato dal manifest e committato, e un cancello in CI boccia il disallineamento; un lavoro lungo risponde 202 con un identificativo e si interroga; un tool che scrive canone è rifiutato; il contratto sta in `interfacce/api/openapi.json`; le soglie di ADR-0181 (`wc -l` di `scripts/api_rotte.py` entro 400, lo script `scripts/tests/carico_api.py` a 20 richieste al secondo per 10 secondi con mediana sotto 200 ms, nessun caso vero che chieda WebSocket) sono misurate e riportate nella PR. Se una fallisce, il nodo propone Starlette con uvicorn con una card. <!-- validate-docs: futuro -->
  - Misura: `python3 scripts/dm.py api --check` esce 0 e `python3 -m pytest -q scripts/tests/test_api.py` passa.
  - Criteri:
    - [ ] il contratto è generato e allineato al manifest · `python3 scripts/dm.py api --check`
    - [ ] un tool che scrive canone è rifiutato in sola lettura · `python3 -m pytest -q scripts/tests/test_api.py -k canone`
    - [ ] un lavoro lungo risponde 202 e si interroga · `python3 -m pytest -q scripts/tests/test_api.py -k lavoro`
    - [ ] una richiesta senza token è rifiutata · `python3 -m pytest -q scripts/tests/test_api.py -k senza_token`
    - [ ] il server si lega solo a 127.0.0.1 · `python3 -m pytest -q scripts/tests/test_api.py -k solo_loopback`
    - [ ] le rotte restano entro 400 righe · `test "$(wc -l < scripts/api_rotte.py)" -le 400`
    - [ ] il carico regge: 20 richieste al secondo, mediana sotto 200 ms · `python3 scripts/tests/carico_api.py --check`

- [ ] **R-238** L'interfaccia locale, ripiego senza Foundry: schermate dalle funzioni essenziali, solo via API
  - Padre: R-234 · Canale: unstable · Resp: `sviluppatore` con `piattaforma`, poi `lettore-a-freddo` e `autore-documenti` · Dip: R-237 · Dal: 2026-12-10 · Fonte: ADR-0181 §6; lotti 0c e 1a/1b di PIANO-CICLO-DI-SESSIONE-E-MENU (schemi `--domande` e `--answers`) · Budget: 80 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: un adattatore separato (`interfacce/locale/`) che non importa `dmcore` e parla solo con l'API; htmx fissato con sha256 in `LIBRERIE.toml`; un'interfaccia generica disegna i moduli dagli schemi del contratto, e un tool nuovo del manifest compare senza codice di interfaccia (prova con un tool finto); schermate curate per le funzioni essenziali: preparare la serata, cercare una scheda, leggere lo stato e il cruscotto §0, chiudere la sessione a domande, produrre recap, handout e booklet, rendere una mappa (sei gruppi). I flag `--domande` e `--answers` esistono già in `dm.py`; i lotti 0c e 1b del piano del ciclo, che ne fissano lo schema, non sono nodi del piano master: se non sono fatti, questo nodo scrive lo schema solo per la chiusura a domande e lo dice nella PR. Gira con Foundry spento e senza rete. Il tracker di combattimento è fuori ambito, dichiarato in ADR-0181.
  - Misura: `python3 -m pytest -q scripts/tests/test_interfaccia_locale.py` passa; la ricerca di `import dmcore` nel pacchetto dell'interfaccia non trova nulla.
  - Criteri:
    - [ ] l'interfaccia non importa il motore · `! grep -rq "dmcore" interfacce/locale/`
    - [ ] un tool finto del manifest compare nell'interfaccia senza codice nuovo · `python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k tool_finto`
    - [ ] i sei gruppi di funzioni essenziali hanno ciascuno una schermata provata con risposte registrate · `python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k essenziali`
    - [ ] funziona senza rete · `python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k senza_rete`

- [ ] **R-239** Il motore di regole si sceglie dall'interfaccia: `motore` nell'API e il selettore
  - Padre: R-234 · Canale: unstable · Resp: `integratore-dm`, poi `autore-documenti` · Dip: R-175, R-178, R-237, R-238 · Dal: 2026-12-10 · Fonte: ADR-0181 §7; richiesta di Jfs del 10/12 (gestione di più motori di regole) · Budget: 40 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: l'API espone l'elenco dei sistemi attivi di `sistemi.py` e il parametro `motore` (srd35, dnd35, pf1e, rumblingstone) come enumerazione del contratto; l'interfaccia mostra un selettore e lo passa ai tool; un valore fuori elenco è rifiutato con un errore del contratto. Parte dopo R-175 e R-178, che definiscono il parametro e lo espongono nel server MCP.
  - Misura: `python3 -m pytest -q scripts/tests/test_api.py -k motore` e `python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k motore` passano.
  - Criteri:
    - [ ] il contratto ha l'enumerazione dei motori · `python3 scripts/dm.py api --check && grep -q '"pf1e"' interfacce/api/openapi.json`
    - [ ] un motore fuori elenco è rifiutato · `python3 -m pytest -q scripts/tests/test_api.py -k motore_sconosciuto`

- [ ] **R-240** Il modulo di Foundry VTT: scene da UVTT e handout dall'API, attori per il PF1e
  - Padre: R-234 · Canale: unstable · Resp: `sviluppatore` con `cartografo`, poi `autore-documenti` · Dip: R-237 · Dal: 2026-12-10 · Fonte: ADR-0181 §5; scelta di Jfs del 10/12 (Foundry principale al tavolo); roadmap «Foundry al tavolo, aperta» · Budget: 80 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: prima un esperimento misurato su come il modulo raggiunge l'API da Foundry installato in locale (desktop o Node.js, `127.0.0.1:30000`): CORS, contenuto misto se Foundry va in HTTPS, token. Se non si può, il modulo è un esportatore di file e lo dice. Poi il modulo, in licenza aperta e senza Product Identity, importa le scene dai `.uvtt` e consegna gli handout; per il PF1e popola gli attori; per il 3.5 dichiara che il solo sistema verificato è archiviato dal 2022 e non fa attori. La versione di Foundry supportata è fissata e scritta. Il collaudo richiede che Jfs abbia Foundry con licenza attiva.
  - Misura: `non verificabile:` il modulo gira dentro Foundry, che non sta in CI; restano verificabili le prove del lato API e il confronto fra la scena importata e il `.uvtt` di origine, descritto nel rapporto dell'esperimento.
  - Criteri:
    - [ ] l'esperimento ha un rapporto con la tabella delle prove (CORS, contenuto misto, token) e l'esito · `grep -c "^| " docs/audit/foundry-api-esperimento.md | awk '$1>=5{ok=1} END{exit !ok}'`
    - [ ] il modulo ha licenza aperta e non contiene nomi di Product Identity del repo · `test -f interfacce/foundry/LICENSE && python3 scripts/controlla_marche.py interfacce/foundry`
    - [ ] il limite sul 3.5 è scritto nel modulo · `grep -q "3.5" interfacce/foundry/README.md`

- [ ] **R-241** Collaudo al tavolo con le due interfacce: una serata con Foundry e una senza
  - Padre: R-234 · Canale: unstable · Resp: Jfs con `rumblingstone-playtest` · Dip: R-238, R-239, R-240 · Dal: 2026-12-10 · Fonte: ADR-0181; lotto 4a di PIANO-CICLO-DI-SESSIONE-E-MENU · Budget: 30 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: un ciclo intero (prepara, tavolo, chiudi) con Foundry e uno col ripiego locale, cronometrati contro i 10 e 15 minuti del Playbook, con la scheda di feedback compilata e le correzioni aperte come nodi nuovi.
  - Misura: `non verificabile:` è una serata di gioco; la prova è la scheda di feedback del DM.
  - Criteri:
    - [ ] la scheda ha i tempi con Foundry e col ripiego, in due colonne · `grep -c "^| .* | .* | .* |" docs/audit/collaudo-interfacce.md | awk '$1>=4{ok=1} END{exit !ok}'`
    - [ ] ogni correzione trovata è un nodo aperto · `grep -q "Nodi aperti:" docs/audit/collaudo-interfacce.md`


### Il tavolo del DM: mappa, token, quota, iniziativa, dadi e audio (ricerca del 16/12)

Estende ADR-0181: Foundry resta il tavolo, il ripiego locale ne ha una pagina minimale (scelta di Jfs del 16/12, «A»), e lo stato di una scena è un dato del repo. La variante A+B, con la nebbia di Dungeon Revealer, si prova solo in testing e solo dopo che A è in stable (R-281). Ogni nodo che ha un'interfaccia si misura contro Foundry e Fantasy Grounds per numero di passi, e deve farne meno: Jfs vuole uno strumento che aiuti il DM e non lo complichi. Scelte e fonti in `docs/audit/ricerca-tavolo-del-dm.md`. Il numero R-274 è quello che il thread ARC-08 chiama da R-267, non ancora su main.

- [ ] **R-274** `stato_scena`: lo schema dello stato di una scena e il verificatore, condivisi con ARC-08
  - Padre: R-234 · Canale: unstable · Resp: `sviluppatore` con `cartografo`, poi `autore-documenti` · Dip: nessuna · Dal: 2026-12-16 · Fonte: richiesta di Jfs del 16/12; `docs/audit/ricerca-tavolo-del-dm.md` · Budget: 40 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: `scripts/schemas/stato_scena.schema.json` descrive un momento di una scena: mappa di riferimento, fase, `round`, `ingressi` (celle da cui si parte per la raggiungibilità) e, per ogni token, `id`, nome, fazione, cella `[col, riga]` intera con origine in alto a sinistra (la convenzione di `at` nel contratto e di `lights` in `export_uvtt.py`), più i facoltativi `quota_m`, `iniziativa` (risultato e modificatore totale) e `condizioni`. `scripts/stato_scena.py` verifica uno stato contro il contratto della mappa: cella dentro la mappa, non dentro un muro, nessuna sovrapposizione, accesso raggiungibile da un ingresso, linea di vista fra due celle contro i muri; la quota `quota_m` si confronta con la quota della mappa solo se questa è un numero in metri (il campo `quota` del contratto è testo libero: se non si legge, avviso e non errore, tolleranza 0,5 m); con `--immagine` rifiuta una cella non quadrata oltre il 2% (misura del thread ARC-08 sull'atlante Hammerfist, 30 mappe su 34, nel suo resoconto del 16/12 e non ancora nel repo: qui si rifà). Prima di scrivere lo schema si legge la specifica Universal VTT e si annota come le celle si traducono nelle sue unità. Il thread ARC-08 chiama il verificatore da R-267 e dal verificatore di sovrapposizione 372/1372. <!-- validate-docs: futuro -->
  - Misura: `python3 scripts/stato_scena.py --check` esce 0 e `python3 -m pytest -q scripts/tests/test_stato_scena.py` passa, comprese le prove ostili.
  - Criteri:
    - [ ] lo schema esiste e uno stato di esempio lo rispetta · `python3 scripts/stato_scena.py --check`
    - [ ] cella fuori mappa, in un muro o sovrapposta sono rifiutate, ciascuna con il suo messaggio · `python3 -m pytest -q scripts/tests/test_stato_scena.py -k rifiuti`
    - [ ] l'accesso non raggiungibile e la linea di vista bloccata sono segnalati · `python3 -m pytest -q scripts/tests/test_stato_scena.py -k raggiungibilita`
    - [ ] una cella non quadrata oltre il 2% è un errore · `python3 -m pytest -q scripts/tests/test_stato_scena.py -k quadratura`
    - [ ] una quota in metri fuori tolleranza è un errore e una quota illeggibile è un avviso · `python3 -m pytest -q scripts/tests/test_stato_scena.py -k quota`
    - [ ] le coordinate coincidono con quelle di `export_uvtt.py` (centro cella a +0.5) · `python3 -m pytest -q scripts/tests/test_stato_scena.py -k uvtt_coordinate`
    - [ ] i 12 contratti di Hammerfist si caricano come mappa di riferimento · `python3 -m pytest -q scripts/tests/test_stato_scena.py -k contratti_hammerfist`

- [ ] **R-275** Il lanciatore di dadi: notazione di Roll20 e Foundry, modificatori con il loro tipo, tool del manifest
  - Padre: R-234 · Canale: unstable · Resp: `integratore-dm` con `regolista`, poi `autore-documenti` · Dip: R-235 · Dal: 2026-12-16 · Fonte: richiesta di Jfs del 16/12; `docs/audit/ricerca-tavolo-del-dm.md` · Budget: 40 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: prima il confronto, scritto in `docs/audit/dadi-notazione.md` con una riga `Decisione:`, fra `avrae/d20` (MIT, `lark-parser ~=0.9.0` come dipendenza vecchia), `rpg-dice-roller` (solo se il tiro deve girare nel browser) e un lanciatore minimo sul sottoinsieme `NdM`, `kh`/`kl`, `+`/`-`, misurando righe, dipendenze, rifiuto di espressioni ostili e determinismo con un seme; se vince una libreria, entra in `scripts/dmcore/_vendor/` con versione e sha256 in `scripts/dmcore/_vendor/LIBRERIE.toml`. Il tool `tira` del manifest accetta una notazione e una lista di modificatori con etichetta, e per difetto li somma in chiaro, che è la forma semplice. La regola dei tipi è un'opzione del sistema, letta dai dati di `sistemi/` e mai assunta uguale fra edizioni. Nel 3.5 (SRD, «Stacking»): modificatori di tipo diverso o senza tipo si sommano; quelli dello stesso tipo o della stessa fonte no, vale il bonus migliore e la penalità peggiore (la regola vale anche per le penalità); la schivata si somma con tutto, la circostanza con altre circostanze di fonte diversa; i tipi che non si sommano fra loro sono competenza, potenziamento, intuizione, fortuna, morale, profano, resistenza e sacro. Sinergia e razziale: la SRD non dichiara il tipo, si marcano `[INFERRED]`. Nel PF1e le penalità di norma si sommano (fonte secondaria letta, Core Rulebook p. 13 citato da un thread Paizo; il PRD non era raggiungibile): si verifica sul PRD prima di scrivere il dato. Il tiro non scrive nulla: l'uscita è la busta JSON con dadi, somma e modificatori applicati e scartati. <!-- validate-docs: futuro -->
  - Misura: `python3 -m pytest -q scripts/tests/test_dadi.py` passa e `python3 scripts/tools_manifest.py --check` esce 0.
  - Criteri:
    - [ ] il confronto ha le misure e la decisione · `grep -q "^Decisione:" docs/audit/dadi-notazione.md`
    - [ ] con lo stesso seme il tiro è identico · `python3 -m pytest -q scripts/tests/test_dadi.py -k seme`
    - [ ] 200000 tiri di 1d20 con seme fisso danno ogni faccia entro 0,2 punti percentuali dal 5% · `python3 -m pytest -q scripts/tests/test_dadi.py -k distribuzione`
    - [ ] per difetto i modificatori si sommano in chiaro, con la regola dei tipi spenta · `python3 -m pytest -q scripts/tests/test_dadi.py -k somma_semplice`
    - [ ] con la regola dei tipi accesa due bonus dello stesso tipo non si sommano e due di schivata sì · `python3 -m pytest -q scripts/tests/test_dadi.py -k stacking`
    - [ ] un'espressione ostile (`__import__`, attributi, pesi enormi) è rifiutata senza eseguire nulla · `python3 -m pytest -q scripts/tests/test_dadi.py -k ostile`
    - [ ] il tool è nel manifest e dichiarato in sola lettura · `python3 scripts/tools_manifest.py --check`

- [ ] **R-276** Il tavolo nel ripiego locale: carica una mappa, muovi i token, salva posizione, quota e iniziativa
  - Padre: R-234 · Canale: unstable · Resp: `sviluppatore` con `autore-master`, poi `lettore-a-freddo` e `autore-documenti` · Dip: R-238, R-274, R-275, R-278 · Dal: 2026-12-16 · Fonte: richiesta di Jfs del 16/12; `docs/audit/ricerca-tavolo-del-dm.md`; scelta di Jfs del 16/12 (pagina minimale nostra) · Budget: 60 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: prima un audit scritto in `docs/audit/tavolo-confronto-passi.md`: i passi che servono a tre compiti (caricare una mappa e metterci i token; spostare un token e cambiarne la quota; fissare l'iniziativa e salvare lo stato) in Foundry, in Fantasy Grounds, in MapTool e nella nostra pagina, con la fonte letta per ciascuno (manuali ufficiali; Fantasy Grounds non è ancora letto e il rapporto dice `non letto` finché non lo è). Poi una settima schermata dell'interfaccia locale, solo via API e senza `dmcore`, che legge il contratto di una mappa (anche quello prodotto da R-278), disegna la griglia con lo SVG del repo, lascia trascinare i token con aggancio alla cella, accetta quota e iniziativa per token, ordina l'iniziativa con la regola 3.5 (risultato, poi modificatore totale, poi nuovo tiro; round di sorpresa solo se alcuni ma non tutti sono consapevoli, e chi non lo è non agisce; il punteggio resta fermo anche se non si può agire) e salva un `stato_scena` valido; un salvataggio che il verificatore rifiuta non scrive nulla. Il salvataggio scrive solo nella cartella dichiarata (percorsi confinati, S-4) e lo stato di una serata giocata passa dalla pipeline del ramo di gruppo, mai su main. Il lanciatore di R-275 compare nella pagina. Le prove di pagina usano `pytest` con richieste HTTP; `playwright-python` (Apache-2) si valuta solo se non bastano. Fuori ambito, dichiarato: nebbia di guerra, schermo dei giocatori, tracker di combattimento completo (R-281 prova la nebbia). <!-- validate-docs: futuro -->
  - Misura: `python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k tavolo` passa; i passi misurati dalla prova registrata non superano quelli di Foundry nel rapporto; lettura a freddo di un DM con una mappa vera (ARC08 DEF-2).
  - Criteri:
    - [ ] il rapporto dei passi ha una riga per compito con Foundry, Fantasy Grounds e la nostra pagina, con la fonte · `grep -c "^| Compito" docs/audit/tavolo-confronto-passi.md | awk '$1==3{ok=1} END{exit !ok}'`
    - [ ] i tre compiti si fanno in non più passi di Foundry, misurati dalla prova registrata · `python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k tavolo_passi`
    - [ ] la pagina disegna la griglia di `map_size` celle quadrate · `python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k tavolo_griglia`
    - [ ] un token si trascina e si aggancia alla cella · `python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k tavolo_trascina`
    - [ ] spostare un token e salvare scrive uno stato valido · `python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k tavolo_salva`
    - [ ] un salvataggio con una cella in un muro è rifiutato e non scrive · `python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k tavolo_rifiuto`
    - [ ] ricaricando il file posizioni, quote e iniziative tornano uguali · `python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k tavolo_ricarica`
    - [ ] la parità si risolve per modificatore e poi con un nuovo tiro; la sorpresa segue la SRD · `python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k tavolo_iniziativa`
    - [ ] un tiro di dadi dalla pagina usa il tool di R-275 · `python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k tavolo_dadi`
    - [ ] il salvataggio non scrive fuori dalla cartella dichiarata · `python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k tavolo_percorsi`
    - [ ] la pagina non importa il motore e gira senza rete · `test -d interfacce/locale && ! grep -rq "dmcore" interfacce/locale/ && python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k senza_rete`

- [ ] **R-277** Foundry ⇄ `stato_scena`: a fine serata lo stato della scena esce da Foundry nel formato del repo
  - Padre: R-234 · Canale: unstable · Resp: `sviluppatore` con `cartografo`, poi `autore-documenti` · Dip: R-240, R-274 · Dal: 2026-12-16 · Fonte: richiesta di Jfs del 16/12; `docs/audit/ricerca-tavolo-del-dm.md`; ADR-0181 §5 · Budget: 40 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: prima si leggono dall'API di Foundry (versione fissata da R-240) il modello di `Scene` con griglia e padding, di `TokenDocument` (`x`, `y`, `elevation`, che sono pixel dell'angolo del token; `MOVEMENT_FIELDS` letto sulla v14 il 16/12) e di `Combat` e `Combatant` con l'iniziativa, e si scrive in `docs/audit/foundry-stato-scena.md` come si passa dai pixel alla cella e dalla quota di Foundry ai metri, con la fonte di ogni campo. Poi il modulo di `interfacce/foundry/` aggiunge un gesto «Salva stato scena» che produce uno `stato_scena` valido, e il percorso inverso carica uno stato nei token di una scena importata. Le conversioni sono funzioni pure e si provano in CI con una scena di esempio registrata; il resto gira dentro Foundry e lo prova Jfs nel collaudo di R-241. <!-- validate-docs: futuro -->
  - Misura: `non verificabile:` il gesto gira dentro Foundry, che non sta in CI; restano verificabili le conversioni con `python3 -m pytest -q scripts/tests/test_foundry_stato.py` e il rapporto di lettura dell'API.
  - Criteri:
    - [ ] il rapporto ha le conversioni pixel-cella e quota-metri e nomina i campi `x`, `y`, `elevation`, `initiative` e il padding della scena · `for k in elevation initiative padding; do grep -qi "$k" docs/audit/foundry-stato-scena.md || exit 1; done`
    - [ ] stato → token di Foundry → stato dà lo stesso file · `python3 -m pytest -q scripts/tests/test_foundry_stato.py -k andata_e_ritorno`
    - [ ] uno stato non valido non viene caricato nella scena · `python3 -m pytest -q scripts/tests/test_foundry_stato.py -k rifiuto`

- [ ] **R-278** Caricare una mappa che non è nostra: da UVTT o da immagine con griglia dichiarata al contratto JSON
  - Padre: R-234 · Canale: unstable · Resp: `cartografo` con `sviluppatore`, poi `autore-documenti` · Dip: R-274 · Dal: 2026-12-16 · Fonte: richiesta di Jfs del 16/12; `docs/audit/ricerca-tavolo-del-dm.md`; richiesta «caricare una mappa di gioco» · Budget: 40 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: oggi il contratto esiste solo per le mappe del repo; il nodo aggiunge l'importazione di un `.dd2vtt` o `.uvtt` (muri da `line_of_sight`, porte da `portals`, luci, griglia da `pixels_per_grid`) e di una sola immagine con colonne e righe dichiarate dal DM, e le porta al contratto, estendendo `scripts/import_watabou.py` dove serve e non scrivendo un secondo importatore. Una cella non quadrata oltre il 2% è un rifiuto con il messaggio. Un file esterno è un dato non fidato: si legge senza eseguire nulla e con un limite di dimensione.
  - Misura: `python3 -m pytest -q scripts/tests/test_importa_mappa.py` passa.
  - Criteri:
    - [ ] un `.dd2vtt` con muri e porte diventa un contratto valido con gli stessi muri · `python3 -m pytest -q scripts/tests/test_importa_mappa.py -k uvtt`
    - [ ] un'immagine con griglia dichiarata diventa un contratto senza muri · `python3 -m pytest -q scripts/tests/test_importa_mappa.py -k immagine`
    - [ ] la cella non quadrata oltre il 2% è rifiutata · `python3 -m pytest -q scripts/tests/test_importa_mappa.py -k quadratura`
    - [ ] un file ostile o troppo grande è rifiutato · `python3 -m pytest -q scripts/tests/test_importa_mappa.py -k ostile`

- [ ] **R-279** L'audio locale del DM: musica di fondo per serata, playlist e scaletta di effetti, da file con licenza nota
  - Padre: R-234 · Canale: unstable · Resp: `sviluppatore` con `piattaforma`, poi `autore-master` e `autore-documenti` · Dip: R-238 · Dal: 2026-12-16 · Fonte: richiesta di Jfs del 16/12; `docs/audit/ricerca-tavolo-del-dm.md`; richiesta di Jfs del 16/12 (playlist, effetti, musica di fondo per sessione, stile Pocket Bard) · Budget: 60 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: un modulo audio locale, integrazione accendibile e spegnibile come le altre (R-236), con una libreria di file in cartella, ciascuno con licenza e fonte dichiarate in un registro (CC0, CC-BY, domini pubblici; il cancello rifiuta un file senza licenza); una scaletta per serata (elenco ordinato di tracce di fondo e di effetti con titolo, volume e dissolvenza) in un file del repo; riproduzione nel browser con l'elemento audio nativo e, se la misura lo giustifica, `howler.js` (MIT, push 2025-11-23) fissato con sha256; la scaletta di una serata si esegue dalla pagina senza altro. Il registro delle licenze dice dove ogni file è stato preso. Nessun codice scarica o estrae audio da YouTube (vedi la ricerca, §6; scelta di Jfs del 16/12: per ora YouTube resta fuori). <!-- validate-docs: futuro -->
  - Misura: `python3 -m pytest -q scripts/tests/test_audio.py` passa.
  - Criteri:
    - [ ] ogni file della libreria ha licenza e fonte nel registro, e uno senza licenza è rifiutato · `python3 -m pytest -q scripts/tests/test_audio.py -k licenze`
    - [ ] la scaletta di una serata si carica e si esegue nell'ordine, con volume e dissolvenza · `python3 -m pytest -q scripts/tests/test_audio.py -k scaletta`
    - [ ] l'integrazione si accende e si spegne senza lasciare comandi · `python3 -m pytest -q scripts/tests/test_audio.py -k abilita`
    - [ ] nessun codice del repo usa estrattori o scaricatori di YouTube · `! grep -rEqi "yt[-_]dlp|youtube[-_]dl|googlevideo|pytube" interfacce scripts/dmcore scripts/audio* 2>/dev/null`
    - [ ] i passi per avviare la musica di una serata non superano quelli di Foundry nel rapporto del tavolo · `python3 -m pytest -q scripts/tests/test_audio.py -k passi`

- [ ] **R-280** L'audio che parte da un evento: un token entra in un'area e suona l'effetto
  - Padre: R-234 · Canale: unstable · Resp: `sviluppatore` con `cartografo`, poi `autore-master` e `autore-documenti` · Dip: R-274, R-276, R-279 · Dal: 2026-12-16 · Fonte: richiesta di Jfs del 16/12; `docs/audit/ricerca-tavolo-del-dm.md`; richiesta di Jfs del 16/12 (effetti da spostamento dei token in certe aree) · Budget: 40 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: una regola «quando il token X, o un token della fazione Y, entra nell'area Z, parte la traccia T» nella scaletta; le aree sono le `regions` del contratto della mappa, e l'evento nasce dal confronto fra due stati successivi di `stato_scena`, non da un secondo tracciamento. Un solo suono per ingresso, mai ripetuto finché il token resta nell'area, con un modo per sospendere tutto. In Foundry esistono già gli Ambient Sounds a raggio (letti il 16/12: suonano quando un token controllato da un giocatore entra nell'area): lì non si riscrive nulla e il nodo dice come la scaletta si mappa sulle sue playlist. <!-- validate-docs: futuro -->
  - Misura: `python3 -m pytest -q scripts/tests/test_audio_eventi.py` passa.
  - Criteri:
    - [ ] un token che entra in un'area fa partire la traccia una volta sola · `python3 -m pytest -q scripts/tests/test_audio_eventi.py -k ingresso`
    - [ ] restare nell'area non la ripete e uscire e rientrare sì · `python3 -m pytest -q scripts/tests/test_audio_eventi.py -k ripetizione`
    - [ ] la regola per fazione si applica a tutti i token della fazione · `python3 -m pytest -q scripts/tests/test_audio_eventi.py -k fazione`
    - [ ] il comando di sospensione ferma ogni traccia · `python3 -m pytest -q scripts/tests/test_audio_eventi.py -k sospendi`

- [ ] **R-281** Prova A+B: la nebbia di guerra e lo schermo dei giocatori con Dungeon Revealer, solo in testing
  - Padre: R-234 · Canale: testing · Resp: `piattaforma` con `sviluppatore`, poi `autore-documenti` · Dip: R-276 · Dal: 2026-12-16 · Fonte: richiesta di Jfs del 16/12; `docs/audit/ricerca-tavolo-del-dm.md`; scelta di Jfs del 16/12 (A+B in test solo dopo che A è perfettamente funzionante e stabile) · Budget: 40 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: parte solo quando R-276 è in stable. Prima si legge il formato in cui Dungeon Revealer salva mappe e token (oggi non letto), poi un esperimento misurato: un ponte da `stato_scena` alla sua mappa, con un rapporto che dice cosa si perde (quota e iniziativa non hanno posto nei suoi token). Se il ponte regge, entra come integrazione accendibile in testing; la promozione a stable passa da una card a Jfs. <!-- validate-docs: futuro -->
  - Misura: `non verificabile:` il nodo non parte prima che R-276 sia in stable; il rapporto dell'esperimento è la prova.
  - Criteri:
    - [ ] il rapporto dice che cosa si legge e che cosa si perde nel passaggio · `grep -q "^Decisione:" docs/audit/dungeon-revealer-ponte.md`
    - [ ] resta in testing finché una card a Jfs non lo promuove · `grep -q "Canale: testing" plans/PIANO-RIPRESA-ORCHESTRATA.md`

- [ ] **R-282** Prova di `hypothesis` sui verificatori nuovi: si adotta solo se la misura lo giustifica
  - Padre: R-234 · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: R-274 · Dal: 2026-12-16 · Fonte: proposta della ricerca `docs/audit/ricerca-tavolo-del-dm.md` §7 (best-of-python, punteggio 33); decisione del coordinatore del 16/12 · Budget: 15 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: priorità bassa, non prima che i nodi del tavolo (R-274..R-280) siano chiusi. Si scrivono due prove per proprietà sul verificatore di `stato_scena` (una cella valida resta valida dopo il salvataggio; nessuna sovrapposizione dopo uno spostamento valido) e si confronta con i test a esempi già scritti: difetti trovati in più, secondi in più in CI, righe in più. Prima si legge la licenza MPL-2.0 per capire se si può mettere in `requirements-dev.txt` senza obblighi per il repo. Se la misura non trova nulla che gli esempi non trovino, il nodo si chiude con `Decisione: non adottata`.
  - Misura: `non verificabile:` il valore si decide dal rapporto; il comando controlla solo che la decisione sia scritta.
  - Criteri:
    - [ ] il rapporto riporta difetti trovati, tempo in CI e licenza letta, e chiude con una decisione · `grep -q "^Decisione:" docs/audit/prova-hypothesis.md`

- [ ] **R-283** Prova di `playwright-python` sulla pagina del tavolo: si adotta solo se la misura lo giustifica
  - Padre: R-234 · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: R-276 · Dal: 2026-12-16 · Fonte: proposta della ricerca `docs/audit/ricerca-tavolo-del-dm.md` §7 (best-of-python-dev, punteggio 34); decisione del coordinatore del 16/12 · Budget: 15 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: priorità bassa, dopo R-276. Si confronta la copertura delle prove di pagina con sole richieste HTTP contro quella con un browser vero (il trascinamento di un token è la prova che le richieste non vedono): casi coperti in più, secondi in CI, peso dell'installazione di Chromium nel flusso di CI. Apache-2; oggi non è in `requirements-dev.txt`. Se le richieste bastano, `Decisione: non adottata`.
  - Misura: `non verificabile:` come R-282, decide il rapporto.
  - Criteri:
    - [ ] il rapporto confronta richieste e browser sui casi della pagina e chiude con una decisione · `grep -q "^Decisione:" docs/audit/prova-playwright.md`

- [ ] **R-284** Prova di `python-slugify` al posto delle cinque funzioni `slug` di `scripts/`: si adotta solo se la misura lo giustifica
  - Padre: R-234 · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: nessuna · Dal: 2026-12-16 · Fonte: proposta della ricerca `docs/audit/ricerca-tavolo-del-dm.md` §7 (best-of-python, punteggio 32); decisione del coordinatore del 16/12 · Budget: 15 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: priorità bassa. La licenza della trasliterazione è letta il 16/12: `python-slugify` 9.2.1 è MIT e dipende per difetto da `text-unidecode` 1.3, che è «GPL o GPLv2+, oppure Artistic License» a scelta (README e LICENSE del progetto), quindi non è solo GPL e il nodo non si chiude per questo; la dipendenza facoltativa `Unidecode` è invece solo GPL e non si installa mai. Resta da misurare: le cinque funzioni, su un insieme di titoli italiani con accenti, apostrofi e `ß`/`œ`, danno risultati identici ai file e agli ancoraggi già esistenti? Se anche un solo slug esistente cambia, si adotta solo con una tabella di eccezioni che non cresca più del codice che toglie; altrimenti `Decisione: non adottata`.
  - Misura: `misura:` il numero di slug esistenti che cambiano, sul corpus dei titoli di `docs/` e `plans/`, scritto nel rapporto.
  - Criteri:
    - [ ] il rapporto riporta licenze lette, slug cambiati e decisione · `grep -q "^Decisione:" docs/audit/prova-slugify.md`

- [ ] **R-285** Prova di `bandit` sul codice del server locale e dell'esecutore: si adotta solo se la misura lo giustifica
  - Padre: R-234 · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: R-235 · Dal: 2026-12-16 · Fonte: proposta della ricerca `docs/audit/ricerca-tavolo-del-dm.md` §7 (best-of-python-dev, punteggio 30); decisione del coordinatore del 16/12 · Budget: 15 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: priorità bassa. Si lancia `bandit` sui percorsi di R-235 e R-237 e si confrontano i suoi rilievi con quelli che le regole di sicurezza già selezionate in `ruff.toml` danno sugli stessi file: rilievi veri in più, falsi allarmi, tempo in CI. Apache-2. Se non aggiunge nulla a `ruff`, `Decisione: non adottata`.
  - Misura: `non verificabile:` come R-282.
  - Criteri:
    - [ ] il rapporto confronta bandit e ruff sugli stessi file e chiude con una decisione · `grep -q "^Decisione:" docs/audit/prova-bandit.md`

## 7. Ondata E · ARC-08 e gioco

- [ ] **R-040** #559 (ARC-08 al 14° e Fauci di Palude Vecchio da GS 15 a GS 16, proposta non ancora su main): revisione e merge
  - Padre: E · Ordine: 45 · Ramo: campagna · Milestone: continuo
  - Resp: thread dell'arco con `regolista`, `custode-canone`, `autore-prosa-gioco`; merge del coordinatore · Dip: R-044 · Dal: 2026-12-01 · Fonte: #559, MS-0262
  - Chiusura: la PR è verde, dichiara com'è andata la revisione e le questioni aperte di MS-0262, ed è unita.
  - Misura: `gh api repos/gsamuele78/RumblingStone/pulls/559 --jq .merged` risponde true.

- [ ] **R-041** La classe dei PG al 14° e al 15° nei master ARC-08
  - Padre: E · Ordine: 46 · Ramo: campagna · Milestone: continuo
  - Resp: thread dell'arco con `regolista` · Dip: R-040 · Dal: 2026-12-01 · Fonte: istruzione del coordinatore
  - Chiusura: i quattro PG hanno la scheda al 14° (e al 15° dove il master la richiede) con fonte.
  - Misura: non verificabile: l'ho avuto dal coordinatore e non ho letto la #559.

- [!] **R-042** Card Fauci: CA e pf
  - Padre: E · Ramo: campagna · Milestone: continuo
  - Resp: Jfs · Dip: R-040 · Dal: 2026-12-01 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGCnUAKcWNw5U7ViX3VjvTyR · Fonte: istruzione del coordinatore
  - Chiusura: Jfs sceglie su card, con la proposta consigliata del thread.
  - Misura: non verificabile: non ho trovato la card, e il coordinatore dice che manca.

- [ ] **R-043** DEF-2, Giorno 3
  - Padre: E · Ramo: campagna · Milestone: continuo
  - Resp: thread dell'arco con `autore-master` · Dip: R-040 · Dal: 2026-12-01 · Fonte: istruzione del coordinatore
  - Chiusura: il Giorno 3 passa i sette passi del ciclo del master (ADR-0075).
  - Misura: non verificabile: lo stato di DEF-2 non l'ho letto.

- [!] **R-044** Il libretto `ARC08-18` (r.154-156) e il §6 dicono ancora che il comandante non muore
  - Padre: E · Ramo: campagna · Milestone: continuo
  - Resp: Jfs per il canone, poi `autore-prosa-gioco` · Dip: — · Dal: 2026-11-25 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGCnUAKcWNw5U7ViX3VjvTyR · Fonte: memoria, stato-aperto
  - Chiusura: le due righe dicono come stanno le cose dopo le scelte di Jfs (il PR #537 dice che un comandante può morire).
  - Misura: `grep -n "non muore" "08_La Battaglia Di Hammerfist/ARC08-18-LIBRETTO.md"` non trova più la frase.

- [!] **R-045** Quattro riletture post-serata: box dello strappo in DEF-5, Mente Vuota di Thorik in ARC08-15, quattro nani in DEF-1 Scena 2, Dara nelle prove di gruppo
  - Padre: E · Ramo: campagna · Milestone: continuo
  - Resp: Jfs sceglie, poi `lettore-a-freddo`, `custode-canone`, `autore-prosa-gioco` · Dip: — · Dal: 2026-11-30 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGCnUAKcWNw5U7ViX3VjvTyR · Fonte: DIMENTICATI punto 9, `MEMORIA-STORICA.md:2946`
  - Chiusura: le quattro sono un lotto del piano ARC-08 con la scelta di Jfs registrata.
  - Misura: `grep -n "riletture post-serata" plans/PIANO-REVISIONE-ARC08-COERENZA-E-QUALITA.md` trova il lotto.

- [!] **R-046** Voto cieco sulla prosa del salto
  - Padre: E · Ramo: campagna · Milestone: continuo
  - Resp: Jfs · Dip: R-040 · Dal: 2026-11-25 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGVsoLXcfqM6q7aPXoRUoNdA · Fonte: memoria, stato-aperto
  - Chiusura: il voto sta in `plans/` o nella coda con data.
  - Misura: non verificabile: la memoria dice «voti ciechi scelti il 30/11» e non so se sono stati letti.

- [ ] **R-047** Questioni aperte di MS-0262: diagonale minima con 1 punto, WBL di ARC08-13 al 14° o al 13°, EL dell'ARC-08 con APL 14 (tetto APL+4), PX di Hella sul ramo di gruppo, «Salto Infuocato» contro «Fiammegiante» nelle copie deprecate
  - Padre: E · Ordine: 47 · Ramo: campagna · Milestone: continuo
  - Resp: thread dell'arco con `regolista`; PX di Hella sul ramo di gruppo con `sincronizzatore-giocato` · Dip: R-040 · Dal: 2026-12-01 · Fonte: `plans/MEMORIA-STORICA.md` MS-0262
  - Chiusura: cinque risposte con fonte, o INFERRED con domanda e base (ADR-0109).
  - Misura: `python3 scripts/memoria_storica.py MS-0262` non elenca più le questioni aperte come tali.

- [x] **R-048** I 23 INFERRED restanti di altri archi e di Fauci
  - Padre: E · Ordine: 34 · Ramo: campagna · Milestone: continuo · Visto: #738 · 3546917e · 2026-12-16 · azione piano
  - Resp: thread dell'arco con `regolista` · Dip: — · Dal: 2026-11-25 · Fonte: memoria, stato-aperto
  - Chiusura: ogni INFERRED è risolto con fonte o ha domanda e base.
  - Misura: `python3 scripts/inventory_inferred.py` mostra il conteggio sceso.
  - Criteri:
    - [x] nessun INFERRED aperto su Fauci e sul Signore della Guerra (ARC08-01, ARC08-02, ARC08-DEF-2, Generale_Grimjaw) · `! grep -rq "\[INFERRED —" "08_La Battaglia Di Hammerfist/ARC08-01-GUIDA-DM.md" "08_La Battaglia Di Hammerfist/ARC08-02-SCHEDE-PERSONAGGI-REGOLAMENTO.md" "08_La Battaglia Di Hammerfist/ARC08-DEF-2-TRE-GIORNI-DI-SANGUE.md" Bestiario/villain/Generale_Grimjaw.md`
    - [x] nessun INFERRED aperto nelle schede di Bestiario/villain · `! grep -rq "\[INFERRED —" Bestiario/villain`
    - [x] nessun INFERRED aperto in ARC08-DEF-1, nel Palio, nel tesoro e in OGGETTI-DELLA-CAMPAGNA · `! grep -rq "\[INFERRED —" "08_La Battaglia Di Hammerfist/ARC08-DEF-1-OMBRA-SULLA-MONTAGNA.md" "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2D-PALIO-STATBLOCCHI.md" "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-TESORO-WBL-AUDIT.md" campaign/OGGETTI-DELLA-CAMPAGNA.md`

- [x] **R-049** D2 del Drappo: guardare i confronti FLUX di Kaggle (21/11) o lanciare `scripts/prove-4050/drappo-flux.sh`, poi scegliere A o B
  - Padre: E · Ramo: campagna · Visto: #590 · 352c2178 · 2026-12-03 · azione piano · Milestone: continuo
  - Resp: Jfs · Dip: — · Dal: 2026-11-21 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGVsoLXcfqM6q7aPXoRUoNdA · Fonte: memoria, drappo-flux-d2; `/mnt/project-files/drappo-flux-kaggle-2026-11-21/`
  - Chiusura: Jfs sceglie A o B su card e D2 è chiusa in `PIANO-RIPRESA-PR-ABBANDONATE.md`.
  - Misura: `python3 scripts/decisioni_dm.py --check` mostra zero decisioni aperte (oggi una, D2).
  - Criteri:
    - [x] nessuna decisione del DM aperta · `python3 scripts/decisioni_dm.py --check`

- [ ] **R-147** Il volume dell'arco 07 copre dal portale della sala della Corona al Piano del Fuoco con DEF scritti e allineati al giocato
  - Padre: E · Ramo: campagna · Resp: thread dell'arco (file: `ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md`, `ARC07-VOLUME-ARCO.manifest.json`) con `sincronizzatore-giocato`, `custode-canone`, `autore-prosa-gioco`, `regolista`, `lettore-a-freddo`, `impaginatore`, `autore-documenti` · Dip: — · Dal: 2026-12-03 · Fonte: Jfs 3/12 07:57 · Budget: 120 · Milestone: continuo
  - Chiusura: ogni tappa dal salto nel portale (sala, affreschi, colonne; Piano del Fuoco; Piano della Terra; forgiatura della gemma col rito; viaggio spirituale di Hella e Doni; resurrezione; salto a −1000) ha un DEF o un testo già DEF nel volume d'arco, aggiornato al giocato sul ramo di gruppo; Jfs rilegge Fuoco e Terra.
  - Misura: `python3 scripts/dm.py volume "07_il Portale Della Forgia Eterna/homebrew/volume-arco/ARC07-VOLUME-ARCO.manifest.json" --solo manifest` elenca i capitoli di ogni tappa; oggi mancano portale e sala (P1/P2) e Piano del Fuoco (P3), fermi ai file `PortaleForgia-P*` non consolidati (`ARC07-00-INDICE.md`).
  - Criteri:
    - [ ] il manifest del volume d'arco elenca DEF-0A e DEF-0B · `grep -q "ARC07-DEF-0A" "07_il Portale Della Forgia Eterna/homebrew/volume-arco/ARC07-VOLUME-ARCO.manifest.json" && grep -q "ARC07-DEF-0B" "07_il Portale Della Forgia Eterna/homebrew/volume-arco/ARC07-VOLUME-ARCO.manifest.json"`
    - [ ] DEF-0A non ha INFERRED aperte · `test -f "07_il Portale Della Forgia Eterna/ARC07-DEF-0A-PORTALE-E-SALA.md" && ! grep -q "\[INFERRED" "07_il Portale Della Forgia Eterna/ARC07-DEF-0A-PORTALE-E-SALA.md"`
    - [ ] DEF-0B non ha INFERRED aperte · `test -f "07_il Portale Della Forgia Eterna/ARC07-DEF-0B-PIANO-FUOCO.md" && ! grep -q "\[INFERRED" "07_il Portale Della Forgia Eterna/ARC07-DEF-0B-PIANO-FUOCO.md"`
    - [ ] DEF-0A e DEF-0B sono fra i bersagli di `misura_craft.py` · `grep -q "ARC07-DEF-0A" scripts/misura_craft.py && grep -q "ARC07-DEF-0B" scripts/misura_craft.py`
    - [ ] DEF-0A e DEF-0B hanno la lettura a freddo registrata · `grep -q "ARC07-DEF-0A" plans/letture-a-freddo.json && grep -q "ARC07-DEF-0B" plans/letture-a-freddo.json`
    - [ ] il debito INFERRED del repo non sale · `python3 scripts/inventory_inferred.py --check`

- [ ] **R-148** Allineamento di ARC07-DEF-4 al giocato (Rituale 4, Corona allo stadio 3, 14° livello)
  - Padre: E · Ramo: campagna · Resp: thread dell'arco (file: `ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md`, `ARC07-VOLUME-ARCO.manifest.json`) con `custode-canone`, `regolista` · Dip: R-054 · Dal: 2026-12-03 · Fonte: Jfs 3/12 07:57, state.md del ramo di gruppo · Budget: 40 · Milestone: continuo
  - Chiusura: DEF-4 e il volume dicono ciò che il ramo di gruppo ha giocato (Rituale 4 giocato, Rubino speso, Corona stadio 3, Aegis Fang stadio 1, P5 ancora in corso), con le deroghe di R-054 dichiarate.
  - Misura: `python3 scripts/sincronia_giocato.py` controlla solo la sincronia del ramo di gruppo, non DEF-4: la discordanza su `ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md` e sul volume la dice `custode-canone` con `python3 scripts/coerenza_campagna.py fatti` sul file, contro `campaign/state.md` del ramo di gruppo; oggi non misurato.
  - Criteri:
    - [ ] R-054 è chiuso nel piano · `grep -q '^- \[x\] \*\*R-054\*\*' plans/PIANO-RIPRESA-ORCHESTRATA.md`
    - [ ] DEF-4 dice la Corona allo stadio 3 · `grep -qiE 'corona.{0,80}stadio 3' "07_il Portale Della Forgia Eterna/ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md"`
    - [ ] DEF-4 dice l'Aegis Fang allo stadio 1 · `grep -qiE 'aegis fang.{0,80}stadio 1' "07_il Portale Della Forgia Eterna/ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md"`
    - [ ] DEF-4 dice il 14° livello del gruppo · `grep -qE '14° livello' "07_il Portale Della Forgia Eterna/ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md"`
    - [x] i volumi passano il validatore · `python3 scripts/validate_booklets.py`

- [ ] **R-225** Le regole di Tordek non ancora verificate sul libro: Attacco in Salto, Calcio Volante, Calcio Rotante e il bonus dei Bracieri
  - Padre: E · Ramo: campagna · Resp: thread delle regole di Tordek con `regolista`, poi `custode-canone`, `lettore-a-freddo` e `autore-documenti` · Dip: — (si parte dopo il merge della #716, nodo R-147, che porta il canone sul ramo di gruppo) · Dal: 2026-12-10 · Fonte: Jfs 10/12 08:42 · Budget: 40 · Milestone: continuo
  - Chiusura: ogni regola ha la sua fonte dichiarata (SRD/PRD o libro, con pagina) o resta marcata come non verificabile: il testo di Attacco in Salto (Complete Adventurer, p. 110), Calcio Volante e Calcio Rotante nel foglio `05b_Bracieri_Salto_Fiammeggiante.md`, e il bonus di potenziamento dei Bracieri sui colpi (`05_Bracieri_Gemelli_Scheda_PG_Completa.md`, riga 56) con la colonna del 13°. Ogni scelta di canone passa da Jfs su card. Il giocato delle schede arriva poi sul ramo di gruppo con il sincronizzatore, come per la #716.
  - Misura: `python3 scripts/verifica_scheda.py "PG/Artefatti/Artefatti-Pg/Tordek" --json`; oggi le quattro regole sono scritte nelle schede ma non riscontrate sul libro (voce di coda «Salto Fiammeggiante», 9/12).
  - Criteri:
    - [ ] il foglio 05b nomina Attacco in Salto, Calcio Volante e Calcio Rotante · `grep -q "Attacco in Salto" "PG/Artefatti/Artefatti-Pg/Tordek/05b_Bracieri_Salto_Fiammeggiante.md" && grep -q "Calcio Volante" "PG/Artefatti/Artefatti-Pg/Tordek/05b_Bracieri_Salto_Fiammeggiante.md" && grep -q "Calcio Rotante" "PG/Artefatti/Artefatti-Pg/Tordek/05b_Bracieri_Salto_Fiammeggiante.md"`
    - [ ] le schede di Tordek non hanno INFERRED aperte · `! grep -rq "\[INFERRED" "PG/Artefatti/Artefatti-Pg/Tordek"`
    - [ ] le schede passano la verifica dei numeri · `python3 scripts/verifica_scheda.py "PG/Artefatti/Artefatti-Pg/Tordek"`
    - [ ] lo stato non si contraddice · `python3 scripts/validate_state.py`

- [ ] **R-172** Specchietto giocatore per ogni artefatto dei PG: cosa fa, cosa non fa, che azione costa, cosa chiedere al DM
  - Padre: F · Milestone: continuo
  - Resp: `regolista` con `custode-canone` e `autore-documenti` · Dip: — · Dal: 2026-12-05 · Fonte: richiesta di Jfs del 3-5/12 sugli specchietti degli artefatti (il Salto della Fiamma usato a metà salto il 30/11)
  - Chiusura: i cinque artefatti hanno il loro specchietto in `PG/Artefatti/Artefatti-Pg/` e il validatore, in CI con `--richiedi-tutti`, ne esige il formato e la presenza. I conflitti fra scheda e `state.md` restano su card a Jfs.
  - Misura: `python3 scripts/validate_specchietti.py --richiedi-tutti` esce 0 (5/5 artefatti, 0 errori); `python3 -m pytest scripts/tests/test_validate_specchietti.py -q` passa.
  - Criteri:
    - [x] i cinque artefatti hanno lo specchietto e il validatore esce 0 · `python3 scripts/validate_specchietti.py --richiedi-tutti`
    - [x] i test del validatore passano · `python3 -m pytest scripts/tests/test_validate_specchietti.py -q`
    - [ ] la #664 è unita su main · `gh api repos/gsamuele78/RumblingStone/pulls/664 --jq '.merged or error("non unita")'`

- [ ] **R-173** La tattica del re Thorek I contro Skullcrusher: scheda, congegno degli argani e card aperte in ARC07-DEF-4 (Scena 11, A.5)
  - Padre: E · Ramo: campagna · Milestone: continuo
  - Resp: thread dell'arco (file: `ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md`) con `regolista`, `autore-master`, `custode-canone`, `lettore-a-freddo`, `autore-prosa-gioco`, `autore-documenti` (catena in quest'ordine) · Dip: — · Dal: 2026-12-05 · Fonte: Jfs 5/12, serata del 2026-12-05 (il DM porta il re in campo come esca); bozza `plans/esperimenti/tattica-re-r173-2026-12-05/`; condivide il file con R-148 · Budget: 60
  - Chiusura: A.5 dà la scheda del re (143 pf, 173 con Brynja; Frostcleaver +2 del gelo con anatema contro i draghi) e quella di Brynja, il congegno degli argani con la mappa M7-B, la tabella dei PG che volano o saltano e il round per round contro Skullcrusher a 230 pf; il box della sfida (versione 3) e quello della picchiata stanno nella Scena 11; le 14 card di «Le card aperte di A.5» hanno risposta di Jfs e il master le registra come `[CANONE — DM data]`; la voce `Bestiario/png/re-thorek-i-cr16.md` rimanda ad A.5.
  - Misura: `grep -c "card aperta" "07_il Portale Della Forgia Eterna/ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md"` conta le card ancora aperte (oggi 13, a zero alla chiusura); `python3 scripts/validate_bestiario.py` e `python3 scripts/validate_modules.py` restano verdi. Lettura a freddo e playtester su A.5 non ancora fatti. Il thread lavora adesso (stato in corso), ma il piano ha già R-144 a `[~]` e la regola WIP = 1 lo vieta: il nodo resta `[ ]`.
  - Criteri:
    - [x] la voce del Bestiario rimanda alla scheda di A.5 e non dice più che il re è senza statblocco · `! grep -q "senza statblocco completo —" Bestiario/png/re-thorek-i-cr16.md && grep -q "A.5" Bestiario/png/re-thorek-i-cr16.md`
    - [x] il catalogo del Bestiario è in sync · `python3 scripts/validate_bestiario.py`
    - [x] la mappa degli argani ha la sua riga di provenienza · `grep -q "mappa-argani-m7b" "07_il Portale Della Forgia Eterna/Immagini/PROVENIENZA.txt"`
    - [ ] le card di A.5 hanno risposta di Jfs · `! grep -q "card aperta" "07_il Portale Della Forgia Eterna/ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md"`
    - [ ] il regolista ha riconfermato i numeri di A.5 prima del tavolo · `non verificabile: il giudizio del regolista non lascia un file`
    - [ ] la lettura a freddo di A.5 è registrata · `grep -q "R-173" plans/letture-a-freddo.json`

- [ ] **R-232** Ogni DEF ha il suo manifest e un pacchetto generato con solo ciò che gli serve, con controlli di coerenza, misura e documentazione
  - Padre: E · Ordine: 90 · Milestone: continuo
  - Resp: `sviluppatore`, poi `lettore-a-freddo` e `autore-documenti` · Dip: — (in coda dopo le PR aperte, via del coordinatore) · Dal: 2026-12-10 · Fonte: Jfs 9/12 19:22, card «Come organizzare i DEF degli archi» (scelta: manifest per DEF + pacchetto generato); analisi in `/mnt/project-files/struttura-archi-def-2026-12-09/ANALISI.md` · Budget: 80 · Thread: Valutare cartelle degli archi per DEF
  - Chiusura: per ARC-07 DEF-1..5 e ARC-08 DEF-1..2 esiste un manifest `*.def.json` (schema versionato) con i percorsi reali di master, apparato, mappe, immagini, booklet, schede, handout e prompt del DEF e di ciò che è condiviso con l'arco; `dm.py def-pacchetto <DEF>` compone in `build/` il pacchetto del DEF (non versionato) con i rimandi tradotti. Nessun percorso esistente cambia. ADR breve (contesto, decisione, conseguenze; scartati lo spostamento fisico e la copia degli asset, ADR-0017 e ADR-0054), `docs/` e README aggiornati.
  - Misura: file di ARC-07 e ARC-08 fuori da `_ARCHIVIO` non assegnati a un DEF né dichiarati condivisi, da non misurato (ARC-07: 151 file di testo, 102 senza DEF citato) a 0, con un modo nuovo di `validate_modules.py` che esce 1 altrimenti; percorsi inesistenti o file in due DEF non dichiarati condivisi: 0; link rotti nel pacchetto di ogni DEF (`verifica_rimandi`): 0 e impronta uguale in due generazioni; `git diff --stat -M` contro main: 0 file spostati. Non verificato: se `validate_modules.py` e `adozioni_in_attesa.py` reggono un `*.def.json` (primo passo dell'audit).
  - Criteri:
    - [ ] l'audit assegna ogni file di ARC-07 e ARC-08 a un DEF o a «condiviso» · `python3 scripts/validate_modules.py`
    - [ ] il pacchetto del DEF-3 si compone senza link rotti e due generazioni hanno la stessa impronta · `python3 scripts/dm.py def-pacchetto ARC07-DEF-3 --check`
    - [ ] il controllo boccia un manifest a cui si toglie una mappa (prova di mutazione) · `python3 -m pytest -q scripts/tests/test_def_pacchetto.py`
    - [ ] nessun file spostato rispetto a main · `test -z "$(git diff --name-status -M origin/main | grep '^R')"`
    - [ ] la lettura a freddo del pacchetto del DEF-3 non lascia 🔴 aperti · `non verificabile: il giudizio del lettore non lascia un file`

- [ ] **R-264** Le schede dei sei pregen di ARC-08 sono complete: incantesimi al giorno, CD, equipaggiamento, punto eroe, e nessuna carta più grande degli slot
  - Padre: E · Ordine: 91 · Milestone: continuo
  - Resp: `regolista`, poi `custode-canone`, `lettore-a-freddo` e `autore-documenti` · Dip: — · Dal: 2026-12-15 · Fonte: Jfs 15/12 («controlla le schede dei pregen per l'arc08, mi sembra che manchino gli incantesimi per giorno e magari altre cose»); ADR-0118, ADR-0126 · Budget: 30 · Thread: Completare le schede dei pregen dell'ARC-08
  - Chiusura: le schede giocatore (`ARC08-02` §3, handout 1-4b, carte dei poteri) dicono incantesimi al giorno e CD per Harbek, Nala e Dara, l'equipaggiamento di tutti e sei, e la carta di Harbek ha i domini Protezione e Terra con tanti incantesimi quanti gli slot; i numeri che il conto smentisce (attacco di Harbek +13, Potere Divino +20/+15/+10, Giusto Potere, furtivo di Nala +1d6, TS di Borin) sono corretti. Le scelte di regola che restano (tabella del bardo di Nala, livello d'incantatore di Dara, TS di Harbek e Nala, CA e RD di Giusto Potere) sono su card a Jfs.
  - Misura: incantesimi della carta di Harbek oltre gli slot, da 3 a 0 (prima della PR: Cura Moderate ×3, Gravi ×2 e Critiche ×2 contro 7, 6 e 5 slot); schede giocatore senza riga Equipaggiamento in ARC08-02 §3, da 6 a 0: `grep -c "Equipaggiamento" "08_La Battaglia Di Hammerfist/ARC08-02-SCHEDE-PERSONAGGI-REGOLAMENTO.md"` (da 0 nelle schede degli eroi a 6).
  - Criteri:
    - [ ] la carta di Harbek non ha più i domini Guerra · `! grep -qE "Arma Magica\*\*\* \(1°, dominio\)|Arma Spirituale\*\*\* \(2°, dominio\)" "08_La Battaglia Di Hammerfist/ARC08-15-HANDOUTS-GIOCATORE.md"`
    - [ ] l'handout di Harbek dice +13 · `grep -q "Attacco\*\* +13 in mischia — \*Martello da Guerra Sacro" "08_La Battaglia Di Hammerfist/ARC08-15-HANDOUTS-GIOCATORE.md"`
    - [ ] le schede giocatore hanno l'equipaggiamento · `test "$(grep -c "Equipaggiamento" "08_La Battaglia Di Hammerfist/ARC08-02-SCHEDE-PERSONAGGI-REGOLAMENTO.md")" -ge 6`
    - [ ] le sei schede giocatore hanno la riga Talenti · `test "$(grep -c '^- \*\*Talenti\*\*' "08_La Battaglia Di Hammerfist/ARC08-15-HANDOUTS-GIOCATORE.md")" -ge 6`
    - [ ] le card di Jfs sulle scelte di regola hanno risposta · `non verificabile: la risposta sta nella chat`

## 8. Ondata F · Casi in sospeso e disciplina

- [!] **R-050** #519 (il prompt d'immagine si scrive per il modello che lo esegue, ADR-0150): attende il cieco A/B
  - Padre: F · Milestone: continuo
  - Resp: Jfs per il cieco, poi `art-director` · Dip: — · Dal: 2026-11-27 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGH36hfVn98AvKd1r4yMiFms · Fonte: audit 30/11 §1
  - Chiusura: il cieco è fatto, la PR è riallineata a main e unita o chiusa.
  - Misura: `gh api repos/gsamuele78/RumblingStone/pulls/519 --jq .state` risponde closed.
  - Criteri:
    - [x] la #519 è chiusa, unita o no · `test "$(gh api repos/gsamuele78/RumblingStone/pulls/519 --jq .state)" = closed`

- [!] **R-051** #424 (ADR-0135, trascrizione locale della serata): decidere se unire
  - Padre: F · Milestone: continuo
  - Resp: Jfs · Dip: — · Dal: 2026-11-14 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGH36hfVn98AvKd1r4yMiFms · Fonte: audit 30/11 §1, DIMENTICATI
  - Chiusura: unita dopo il riallineamento, o chiusa; il numero 0135 esce da `adr-prenotati.json` nello stesso commit.
  - Misura: `python3 -c "import json;print(json.load(open('plans/adr-prenotati.json'))['prenotati'])"` stampa una lista vuota.

- [!] **R-052** Card a Jfs: fantino PG o fuggito
  - Padre: F · Milestone: continuo
  - Resp: Jfs · Dip: — · Dal: 2026-11-27 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGCnUAKcWNw5U7ViX3VjvTyR · Fonte: memoria, stato-aperto
  - Chiusura: la card ha risposta e il canone è aggiornato.
  - Misura: non verificabile: non ho accesso all'esito delle card dal repo.

- [!] **R-053** Card a Jfs: etichette degli agenti
  - Padre: F · Milestone: continuo
  - Resp: Jfs · Dip: — · Dal: 2026-11-27 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGJsgDHwotye7a9TmUPTec1P · Fonte: memoria, stato-aperto
  - Chiusura: la card ha risposta. Per la parte `catena_attesa` a due etichette la risposta c'è già (30/11), vedi R-007.
  - Misura: non verificabile: non ho accesso all'esito delle card dal repo.

- [!] **R-054** Schede giocatore della Corona (#526) da far rileggere a Jfs
  - Padre: F · Milestone: continuo
  - Resp: Jfs · Dip: — · Dal: 2026-11-29 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGCnUAKcWNw5U7ViX3VjvTyR · Fonte: memoria, stato-aperto
  - Chiusura: Jfs rilegge e dice sì o corregge, con la data in una voce di coda.
  - Misura: non verificabile: lo dice la memoria, non ho letto le schede.
  - Criteri:
    - [ ] una voce di coda con la riga «Nodo: R-054» registra il sì o la correzione di Jfs · `grep -rqsE "Nodo:\**\s*R-054" /mnt/project-files/memoria-storica-coda/`

- [!] **R-055** Rilievi di stile sui box X e XIII nel corpo della #508, senza card
  - Padre: F · Milestone: continuo
  - Resp: Jfs sceglie, poi `autore-prosa-gioco` · Dip: — · Dal: 2026-11-27 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGVsoLXcfqM6q7aPXoRUoNdA · Fonte: DIMENTICATI
  - Chiusura: i rilievi sono su una card con la soluzione consigliata e hanno risposta.
  - Misura: `gh api repos/gsamuele78/RumblingStone/pulls/508 --jq .body` contiene l'elenco dei rilievi, da portare su card.

- [!] **R-056** Chiusura piano STANDARD-STAMPA (proposta dell'audit W49)
  - Padre: F · Milestone: continuo
  - Resp: Jfs dà il sì, poi thread «Chiusura piano…» con `impaginatore` · Dip: — · Dal: 2026-11-30 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGJsgDHwotye7a9TmUPTec1P · Fonte: audit 30/11 §4 punto 1
  - Chiusura: intestazione, `INDEX.md` e `CHANGELOG.md` dicono ✅ nello stesso commit, o il piano dichiara cosa resta.
  - Misura: `grep -n "STANDARD-STAMPA" plans/INDEX.md` mostra ✅ (oggi ~40% e fermo dal 13/11).

- [x] **R-057** TRASVERSALE: la percentuale misurata è ~98 (98,5%, non ~96; conto del 9/12) e l'intestazione dice «restano due voci: T9-bis» mentre la riga 429 dice FATTO
  - Padre: F · Ordine: 35 · Milestone: continuo · Visto: #739 · f41665dc · 2026-12-10 · azione piano
  - Resp: `custode-memoria` alla piega, `autore-documenti` · Dip: — · Dal: 2026-11-30 · Fonte: DIMENTICATI punto 8, memoria
  - Chiusura: intestazione, riga di INDEX e audit dicono lo stesso numero, e la cifra l'ha scelta Jfs.
  - Misura: `grep -n "T9-bis" plans/PIANO-REVISIONE-TRASVERSALE-COERENZA-E-QUALITA.md` non dà più «restano».
  - Criteri:
    - [x] l'intestazione non dice più «restano» · `! grep -q "restano due voci" plans/PIANO-REVISIONE-TRASVERSALE-COERENZA-E-QUALITA.md`
    - [x] intestazione, riga di INDEX e STATO-E-ORDINE dicono ~98% · `grep -c "~98" plans/INDEX.md`
    - [x] la cifra è misurata e il conto sta nella voce MS-0381 · `grep -n "98,5%" plans/MEMORIA-STORICA.md`

- [!] **R-058** BANCHI: la cifra ~92% è una scelta di Jfs
  - Padre: F · Milestone: continuo
  - Resp: Jfs · Dip: — · Dal: 2026-11-29 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGVsoLXcfqM6q7aPXoRUoNdA · Fonte: DIMENTICATI punto 8
  - Chiusura: Jfs conferma o sostituisce la cifra su card.
  - Misura: non verificabile: dipende da una risposta non scritta.

- [x] **R-059** LEVEL-DESIGN: `plans/INDEX.md` righe 34 e 298 dicono «pianificato 0%» e il piano dice «in corso»
  - Padre: F · Ordine: 36 · Visto: #578 · bf4803a7 · 2026-12-03 · azione piano · Milestone: continuo
  - Resp: `autore-documenti` · Dip: — · Dal: 2026-11-30 · Fonte: DIMENTICATI, già segnato dal coordinatore
  - Chiusura: INDEX e intestazione concordano.
  - Misura: `grep -n "LEVEL-DESIGN" plans/INDEX.md` non dice più «pianificato 0%».

- [ ] **R-060** MEMORIA-STORICA: MS-0225 ha PR «—» (è la #520); il refuso MS-0231 nel corpo della #525 vale MS-0234
  - Padre: F · Milestone: continuo
  - Resp: `custode-memoria` alla piega · Dip: — · Dal: 2026-11-30 · Fonte: DIMENTICATI, già segnati
  - Chiusura: MS-0225 dice #520. Il corpo della #525 è di Jfs, non si tocca senza conferma: se è già unita resta un avviso scritto in coda.
  - Misura: `python3 scripts/memoria_storica.py --check` esce 0 e `grep -n "MS-0225" plans/MEMORIA-STORICA.md` mostra #520.

- [ ] **R-061** `plans/contenuti-nei-rami.json:197-200`: il ramo `o55i68` è ancora «in-volo» benché la #512 sia su main
  - Padre: F · Milestone: continuo
  - Resp: `sviluppatore` poi `autore-documenti` · Dip: — · Dal: 2026-11-30 · Fonte: DIMENTICATI punto 3
  - Chiusura: il ramo passa a «portato».
  - Misura: `python3 scripts/contenuti_nei_rami.py` non lo mostra più come lavoro non su main.

- [ ] **R-062** `scripts/derive_statblocks.py:116` tronca la testa a 4.000 caratteri
  - Padre: F · Milestone: continuo
  - Resp: `integratore-dm` · Dip: — · Dal: 2026-11-21 · Fonte: DIMENTICATI punto 4(b)
  - Chiusura: si decide se è un limite di lettura o di uscita, con un test su uno statblock più lungo.
  - Misura: `grep -n "4000" scripts/derive_statblocks.py` non trova il troncamento, oppure trova un commento col motivo.

- [!] **R-063** «Fuga di Fauci a 50 pf» in `campaign/state.md:219` del ramo di gruppo: qual è il valore giusto?
  - Padre: F · Ramo: campagna · Milestone: continuo
  - Resp: Jfs; poi `sincronizzatore-giocato`, `custode-canone`, `autore-documenti` · Dip: R-042 · Dal: 2026-11-21 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGCnUAKcWNw5U7ViX3VjvTyR · Fonte: DIMENTICATI punto 4(c)
  - Chiusura: Jfs dice il valore e il ramo di gruppo lo riporta.
  - Misura: `git show origin/campaign-group-rumblingstone:campaign/state.md` alla riga 219 non dice 50 pf, se il valore è cambiato.

- [!] **R-064** Quali pergamene il gruppo ha comprato nella sessione 4
  - Padre: F · Milestone: continuo
  - Resp: Jfs (canone del tavolo); poi `sincronizzatore-giocato` · Dip: — · Dal: 2026-11-26 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGCnUAKcWNw5U7ViX3VjvTyR · Fonte: DIMENTICATI punto 10
  - Chiusura: il file di sessione 4 sul ramo di gruppo elenca le pergamene.
  - Misura: non verificabile: il grep sul ramo di gruppo non ha dato una risposta netta.

- [ ] **R-065** Tredici thread risolti dal 18/11 senza voce in coda
  - Padre: F · Milestone: continuo
  - Resp: `custode-memoria` alla piega · Dip: — · Dal: 2026-11-30 · Fonte: DIMENTICATI punto 7
  - Chiusura: per ognuno c'è la voce, oppure la PR col changelog la rende superflua (ADR-0137 punto 3), e lo dice una riga.
  - Misura: `python3 scripts/memoria_coda.py --threads` non elenca più i tredici.

- [ ] **R-066** `memoria-storica-coda/misura-agenti-e1.md` non ha voci nel formato MS e `memoria_coda --check` esce 1
  - Padre: F · Milestone: continuo
  - Resp: thread «Misurare e migliorare agenti» o `custode-memoria` · Dip: — · Dal: 2026-11-29 · Fonte: DIMENTICATI punto 7
  - Chiusura: il file ha una voce MS valida, o la sua materia è già in `misura-agenti-e-automatismi.md` e il file è tolto.
  - Misura: `python3 scripts/memoria_coda.py --check` esce 0. Il file oggi non c'è nella cartella (c'è `misura-agenti-e-automatismi.md`): non verificabile se l'uscita 1 resta.

- [ ] **R-067** `LEGGIMI.md:32` della coda: la riga «Segnare ADR-0138 e ADR-0139» è superata
  - Padre: F · Milestone: continuo
  - Resp: `custode-memoria` · Dip: — · Dal: 2026-11-30 · Fonte: DIMENTICATI punto 7
  - Chiusura: la riga è tolta alla prossima piega.
  - Misura: `grep -n "ADR-0138" /mnt/project-files/memoria-storica-coda/LEGGIMI.md` non la trova.

- [!] **R-068** Aperti al DM dal 13/11: pose D1 e D3 delle immagini, domande 28-33 del giro 4 non verificate, inventario Gemini D6 che aspetta l'esportazione
  - Padre: F · Milestone: continuo
  - Resp: Jfs · Dip: — · Dal: 2026-11-13 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGVsoLXcfqM6q7aPXoRUoNdA · Fonte: memoria, stato-aperto (pf di Terros, Virare e quinta domanda risultano decise)
  - Chiusura: ognuno ha una risposta o è chiuso come superato.
  - Misura: `python3 scripts/decisioni_dm.py --check` elenca le decisioni aperte; D6 non verificabile finché manca l'esportazione.

- [ ] **R-069** Sourcery e Codex non revisionano dal 12/11: ogni PR dichiara com'è andata
  - Padre: F · Milestone: continuo
  - Resp: ogni thread, nella sua PR · Dip: — · Dal: 2026-11-12 · Fonte: memoria
  - Chiusura: la dichiarazione c'è in ogni PR; il punto resta aperto finché i due servizi non tornano a funzionare.
  - Misura: `gh api repos/gsamuele78/RumblingStone/pulls/559/comments --jq length` dice se Codex ha lasciato rilievi; non verificabile finché non tornano.

- [!] **R-070** Thread falliti o bloccati da riprendere o chiudere: «Preparare la sessione del 30 novembre», «Completare le regole senza omissioni», «Valutare Serena e Headroom» (falliti); «Audit settimanale PR e decisioni», «Scrivere lo script FLUX per il 4050», «Riscrivere i prompt senza opere protette», «Ridurre il consumo di contesto» (bloccati)
  - Padre: F · Milestone: continuo
  - Resp: coordinatore con Jfs · Dip: — · Dal: 2026-12-02 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGH36hfVn98AvKd1r4yMiFms · Fonte: elenco dei thread del progetto, 2026-12-02
  - Chiusura: ogni thread ha una decisione: riprendere, risolvere con la voce di coda, o chiudere con un perché.
  - Misura: l'elenco dei thread non mostra più `failed` o `blocked` senza una decisione scritta in `/mnt/project-files/memoria-storica-coda/`.

- [!] **R-071** Piani fermi da più di 30 giorni: EDITOR-VISUALE-MAPPE, MISURA-EDITORIALE-STANDARD, AGENT-SKILLS-ESTERNE, PRATICHE-DI-INGEGNERIA
  - Padre: F · Milestone: continuo
  - Resp: Jfs decide se riprenderli o archiviarli · Dip: — · Dal: 2026-11-30 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGH36hfVn98AvKd1r4yMiFms · Fonte: audit 30/11 §2
  - Chiusura: ogni piano è ripreso con un lotto o archiviato con un ADR breve.
  - Misura: `python3 scripts/check_plans_discipline.py` non segnala più piani fermi da più di 30 giorni.

- [ ] **R-072** Candidati a chiusura formale: RENDER-MAPPE, IMPORT-ULTRACLEAR, AUDIT-SCRIPTS, AUTOMAZIONE-STATO-SESSIONI (il collaudo di `session end` va fatto sulla serata del 30/11)
  - Padre: F · Milestone: continuo
  - Resp: thread «Chiusura piano…» con `autore-documenti`; collaudo di `session end` con `sincronizzatore-giocato` · Dip: — · Dal: 2026-11-30 · Fonte: audit 30/11 §2 e §4 punto 5
  - Chiusura: i piani sono ✅ in INDEX con la prova, e `session end` collaudato sulla serata del 30/11.
  - Misura: `grep -c "✅" plans/INDEX.md` sale dei quattro piani.
  - Stato 2026-12-09: 3 piani su 4 chiusi (RENDER-MAPPE, IMPORT-ULTRACLEAR, AUDIT-SCRIPTS, con la prova in testa a ciascuno, MS-0450). Resta AUTOMAZIONE-STATO-SESSIONI: il collaudo di `session end` aspetta la card di Jfs, e l'ultima sessione sul ramo di gruppo è la 6 del 20/11, niente del 30/11. Jfs, 10/12: il collaudo si fa alla fine della prossima sessione giocata, e solo allora AUTOMAZIONE passa a ✅.
  - Criteri:
    - [x] RENDER-MAPPE è ✅ in INDEX con la prova · `grep -c "RENDER-MAPPE.*✅ completo" plans/INDEX.md`
    - [x] IMPORT-ULTRACLEAR è ✅ in INDEX con la prova · `grep -c "IMPORT-ULTRACLEAR.*✅ completo" plans/INDEX.md`
    - [x] AUDIT-SCRIPTS è ✅ in INDEX con la prova · `grep -c "AUDIT-SCRIPTS.*✅ completo" plans/INDEX.md`
    - [ ] AUTOMAZIONE-STATO-SESSIONI è ✅ dopo il collaudo di `session end` su una sessione vera · `grep -c "AUTOMAZIONE-STATO-SESSIONI.*✅ completo" plans/INDEX.md`

- [ ] **R-073** Coda di chiusura dei piani rimasti: REVISIONE-TRASVERSALE (T10-h aspetta il DM), MASTER-DEF (INVENTARIO-GEMINI e AVVENTURE-COMMUNITY), LEVEL-DESIGN (C2 sul Torrione prima di ARC-08), BOX-DI-LUOGO, STANDALONE-GIARDINO
  - Padre: F · Milestone: continuo
  - Resp: un thread «Chiusura piano…» alla volta · Dip: R-057, R-059 · Dal: 2026-11-30 · Fonte: audit 30/11 §4
  - Chiusura: ogni piano è chiuso o dichiara cosa lo tiene fermo.
  - Misura: `python3 scripts/check_plans_discipline.py` esce 0 e INDEX mostra i cinque con stato aggiornato.

- [x] **R-167** I prompt media (immagini, video, musica) in un albero per arco, con indice generato, schede pronte per Gemini e mappa delle lacune
  - Padre: F · Canale: testing · Resp: `sviluppatore` con `autore-documenti` · Dip: — · Dal: 2026-12-05 · Fonte: richiesta di Jfs del 5/12 (trovare tutti i prompt media, consegnarli pronti per Gemini, mappare le lacune, riordinarli in un albero ricercabile e collegato agli archi); scelta di Jfs su card del 5/12 (ARC06 con due clip); MS-0312 · Budget: 60 · Milestone: continuo · Visto: #661 · 0325dd8e · 2026-12-09 · azione piano
  - Chiusura: PR aperta. `campaign/ai-media-prompts/` è un albero `archi/ARCnn-<slug>/` (ARC00-ARC09, scena più schede di video e musica) con `personaggi/`, `LEGGIMI.md` come guida e `registro-esterni.json` per i tre file che gli script leggono dal loro percorso; ogni file ha il front matter `prompt_media`; `scripts/indice_prompt.py` genera `INDICE.md` e con `--check` e `--cerca` lo controlla e lo interroga (ADR-0172, passo non bloccante in CI); ogni cartella d'arco ha un `PROMPT-MEDIA.md` che rimanda all'albero. Chiude con il Visto dopo il merge. La promozione a stable vuole 14 giorni e 10 esecuzioni su main senza falsi allarmi, e l'ok del DM.
  - Direzione futura, fuori da questo nodo e da implementare: dopo lo stable, un lettore audio e video dentro `dm.py` che legge gli id `v-` e `m-` dall'indice. Riproduzione locale con mpv. Per i giocatori, una pagina web sulla rete locale (la strada consigliata); in alternativa un bot Telegram o Discord. WhatsApp è scartato: le API gratuite per i gruppi mancano e le librerie non ufficiali vanno contro i termini del servizio. Vincoli: nessun media nel repo pubblico e niente streaming a chi non è presente (ADR-0005). Quando si apre, prende un nodo suo e una card con la soluzione consigliata (regola 9).
  - Misura: `python3 scripts/indice_prompt.py --check` esce 0 (24 file); `python3 -m pytest scripts/tests/test_indice_prompt.py -q` passa (15 test, uno con 9 sottocasi); `python3 scripts/verifica_rimandi.py --check` esce 0. Prima, su main 0a10f40f: 11 video tutti da 15-30 secondi contro i 3-10 di Omni, 0 note di musica con tempo, durata e «no vocals», ARC07 con 5 immagini contro le 6 dell'indice vecchio. Nessun prompt è stato eseguito su Gemini, quindi nessuno è `provato`.
  - Criteri:
    - [x] `campaign/ai-media-prompts/` è un albero per arco con indice generato e controllato · `python3 scripts/indice_prompt.py --check`
    - [x] i test dello strumento passano · `python3 -m pytest scripts/tests/test_indice_prompt.py -q`
    - [x] i rimandi nei due sensi fra albero, archi e Bestiario tornano · `python3 scripts/verifica_rimandi.py --check`

## 9. Ondata G · Questo piano e la sua misura

- [x] **R-090** Scrivere il piano, ADR-0161 e `scripts/piano_ripresa.py`, in una PR in bozza
  - Padre: G · Ordine: 1 · Visto: #560 · 2975f898 · 2026-12-02 · thread piano · Milestone: continuo
  - Resp: thread «Scrivere il piano di ripresa unificato» con `autore-documenti` · Dip: — · Dal: 2026-12-02 · Fonte: richiesta di Jfs del 2026-12-02
  - Chiusura: la PR è verde in CI, in bozza, con piano, ADR, script, test, INDEX, CHANGELOG e voce MS.
  - Misura: `python3 scripts/piano_ripresa.py --check` esce 0.

- [ ] **R-091** Il controllo entra nella routine del lunedì (audit settimanale): metriche, deriva con `--github`, e la riga nel resoconto dell'audit
  - Padre: G · Milestone: continuo
  - Resp: thread «Audit settimanale PR e decisioni» (oggi bloccato, R-070) o `custode-memoria` · Dip: R-090 · Dal: 2026-12-02 · Fonte: ADR-0161
  - Chiusura: il resoconto del lunedì riporta le metriche di questo piano e la deriva.
  - Misura: `grep -n "piano_ripresa" /mnt/project-files/audit-settimanale/*.md` trova la riga nel resoconto successivo al merge.

- [ ] **R-092** Dopo quattro settimane: rivedere le soglie e il formato
  - Padre: G · Milestone: continuo
  - Resp: coordinatore · Dip: R-090 · Dal: 2026-12-02 · Fonte: ADR-0161 «Da rivedere se»
  - Chiusura: una voce in `MEMORIA-STORICA.md` con le metriche di partenza e di arrivo e cosa si cambia.
  - Misura: `python3 scripts/piano_ripresa.py` fra quattro settimane, confrontato con la riga di partenza del §10.

- [x] **R-093** Il piano come DAG: `Padre`, `Visto`, `Thread`, stato delle ondate calcolato e `--mermaid`
  - Padre: G · Ordine: 2 · Resp: questo thread (`sviluppatore` poi `autore-documenti`) · Dip: R-090 · Dal: 2026-12-02 · Fonte: richiesta di Jfs del 2026-12-02, ADR-0161 regola 8 · Visto: #560 · 2975f898 · 2026-12-02 · thread piano · Milestone: continuo
  - Chiusura: `piano_ripresa.py` rifiuta orfani, cicli nei Padre e nelle Dip, `[x]` senza prova nel Visto e thread non agganciati; calcola lo stato delle ondate dai punti; stampa il grafo in Mermaid; i test lo coprono.
  - Misura: `python3 scripts/piano_ripresa.py --check` esce 0 e `python3 scripts/piano_ripresa.py --json` ha la chiave `ondate`.

- [ ] **R-094** `piano_ripresa.py --check` in CI, e il grafo Mermaid generato nella documentazione
  - Padre: G · Resp: `sviluppatore` · Dip: R-093, R-083 · Dal: 2026-12-02 · Fonte: analisi delle falle, F1 e F6 · Milestone: continuo
  - Chiusura: un passo del workflow di CI lancia `--check` su ogni PR; `docs/explanation/` ha la pagina con il grafo generato e un controllo che la dichiara sfasata se il grafo diverge dal registro (una norma, un rilevatore).
  - Misura: `grep -n "piano_ripresa" .github/workflows/*.yml` trova il passo.

- [ ] **R-095** Il thread non si risolve senza il Visto: l'elenco dei thread aperti entra in `--thread` nella routine del lunedì
  - Padre: G · Resp: coordinatore con `custode-memoria` · Dip: R-093, R-091 · Dal: 2026-12-02 · Fonte: analisi delle falle, F2 e F3 · Milestone: continuo
  - Chiusura: la routine scrive i titoli di `list_threads` in un file e lancia `--thread`; un thread risolto con punto `[~]` o senza Visto compare nel resoconto; il coordinatore controlla il Visto prima di risolvere, come già fa con la voce di coda.
  - Misura: non verificabile: la routine gira fuori dal repo, il passo si osserva nel resoconto del lunedì.

- [ ] **R-096** Un registro macchina accanto al markdown, solo se la misura lo giustifica
  - Padre: G · Resp: Jfs sceglie su card · Dip: R-093 · Dal: 2026-12-02 · Fonte: analisi delle falle, F5 · Milestone: continuo
  - Chiusura: la card ha risposta. Il markdown resta la fonte finché il parser non mostra due falsi errori di forma in quattro settimane; se li mostra, la fonte passa a un file JSON del registro (da creare) e il markdown si genera.
  - Misura: `python3 scripts/piano_ripresa.py --check` esce 0 (oggi la fonte è il markdown).

## 9-bis. Ondata H · Documentazione e README a ogni rilascio di piattaforma

Regola di Jfs del 2026-12-02: a ogni rilascio di piattaforma si rivedono la documentazione e il README, in
modo che rispecchino il progetto. Il README è il punto di partenza della documentazione, non un elenco che
si allunga con le decisioni nuove. Le pratiche prese come standard di fatto per progetti grandi sono
Diátaxis (tutorial, guide pratiche, riferimento, spiegazione: `docs/` ha già le quattro cartelle),
documentazione come codice (si controlla in CI come il codice) e il modello C4 per i diagrammi, scritti in
Mermaid dentro i file markdown. Misura di partenza del 2026-12-02: 3 file markdown con un diagramma
Mermaid fra quelli di `docs/`, `plans/` e README (1 nel README), 31 file in `docs/`, README di 274 righe.

- [ ] **R-080** Revisione della documentazione a ogni rilascio: lista di controllo e misura prima/dopo
  - Padre: H · Milestone: v1.5.0
  - Resp: thread di rilascio con `piattaforma` e `autore-documenti` · Dip: R-081 · Dal: 2026-12-02 · Fonte: richiesta di Jfs del 2026-12-02, ADR-0161 regola 7
  - Chiusura: `docs/how-to/RILASCIO.md` ha il passo «revisione della documentazione», con la lista (README, `docs/INDEX.md`, diagrammi, roadmap e milestone, pagine vecchie) e le misure di R-081 prima e dopo. La prima volta si fa sul rilascio 1.1.0 (R-036), e il tag aspetta.
  - Misura: `grep -n "revisione della documentazione" docs/how-to/RILASCIO.md` trova il passo; la PR di rilascio riporta le due colonne di misure.

- [ ] **R-081** Un solo comando misura la documentazione: link rotti, pagine non raggiunte dall'indice, età delle pagine, leggibilità (Gulpease), diagrammi Mermaid per cartella, README aggiornato rispetto a roadmap e milestone
  - Padre: H · Ordine: 18 · Milestone: v1.5.0
  - Resp: `sviluppatore` poi `autore-documenti` · Dip: — · Dal: 2026-12-02 · Fonte: richiesta di Jfs; riusa `validate_docs.py --sorgenti`, `documentazione_allineata.py --debito`, `misura_craft.py --stile` (una norma, un rilevatore)
  - Chiusura: uno script di misura della documentazione (da creare) (solo stdlib, `--json`, `--check`) richiama i tre rilevatori esistenti, aggiunge solo ciò che manca (conteggio dei diagrammi, età dalla data dell'ultimo commit, rimandi del README a roadmap e milestone) e scrive la riga di misura; ha test, voce nel manifest e la norma nel registro delle norme (G3).
  - Misura: `python3 scripts/misura_documentazione.py --check` esce 0 (script oggi assente).
  - Criteri:
    - [x] lo script esiste ed esce 0 sul repo · `python3 scripts/misura_documentazione.py --check`
    - [x] i suoi test passano · `python3 -m pytest scripts/tests/test_misura_documentazione.py -q`
    - [x] il manifest lo copre · `python3 scripts/tools_manifest.py --check`
    - [ ] la PR è unita su main

- [ ] **R-082** README riscritto come punto di partenza: che cosa è il progetto, come si parte, mappa della documentazione in forma Diátaxis, roadmap e milestone con stato misurato, dove si decide (ADR), come si contribuisce
  - Padre: H · Milestone: v1.5.0
  - Resp: `autore-documenti` con `lettore-a-freddo`; Jfs approva il taglio · Dip: R-081 · Dal: 2026-12-02 · Fonte: richiesta di Jfs
  - Chiusura: il README rimanda ai documenti e non li ripete, le decisioni nuove non lo allungano (stanno in ADR e CHANGELOG), la tabella delle milestone si rigenera da `milestone_pronte.py --json` invece di scriversi a mano, e un lettore a freddo trova in due minuti come si avvia una sessione e dove sta la roadmap. I tagli di testo vecchio sono di Jfs: si propongono su card, non si fanno.
  - Misura: `python3 scripts/misura_documentazione.py --json` dà il README sotto la soglia di righe fissata in R-081 e con i rimandi a roadmap e milestone presenti.
  - Criteri:
    - [x] audit del README con le fonti lette · `python3 scripts/validate_docs.py --sorgenti`
    - [x] CONTRIBUTING.md e SECURITY.md alla radice, scelta di Jfs
    - [x] badge del README solo dinamici, scelta di Jfs
    - [x] primo passo del taglio: «Il lavoro rimasto» fuori dal README, nel cruscotto `docs/reference/LAVORO-RIMASTO.md`
    - [x] secondo passo del taglio: gli archi, i personaggi e i PNG fuori dal README, in `docs/reference/LA-CAMPAGNA.md` (il controllo `documentazione_allineata.py` legge anche quella pagina), tetto di righe abbassato a 228
    - [x] un lettore a freddo trova in due minuti come si avvia una sessione, dove si decide e che cosa sono le milestone (quinto giro del 2026-12-10, testa 190916b3: passa; i primi quattro avevano dato «non passa», con i difetti corretti)

- [ ] **R-083** Diagrammi Mermaid che spiegano il funzionamento: contesto e contenitori del repo (C4 livelli 1 e 2), flusso di una sessione (`dm.py`, stato, ramo di gruppo), catena degli agenti e dei cancelli, canali della piattaforma (unstable, testing, stable)
  - Padre: H · Milestone: v1.5.0
  - Resp: `autore-documenti` con `sviluppatore` per il controllo · Dip: R-081 · Dal: 2026-12-02 · Fonte: richiesta di Jfs
  - Chiusura: almeno un diagramma per ognuna delle quattro aree sta nella pagina `docs/explanation/` che la spiega, ogni diagramma compila (controllo sintattico in CI o nella routine), e non c'è un diagramma senza la frase che dice che cosa mostra.
  - Misura: `python3 scripts/misura_documentazione.py --json` dà diagrammi per area ≥ 1 e zero diagrammi che non compilano. Come si controlla la sintassi (mermaid-cli con Node, oppure un controllo leggero) lo decide R-081 con la misura del costo in CI: non verificabile prima.

- [ ] **R-084** La misura entra nella routine del lunedì e, per la parte veloce, in CI
  - Padre: H · Milestone: v1.5.0
  - Resp: `sviluppatore` poi `custode-memoria` · Dip: R-081, R-091 · Dal: 2026-12-02 · Fonte: ADR-0161 regola 7
  - Chiusura: link rotti e diagrammi che non compilano bloccano la CI (sono errori, non giudizi); età, leggibilità e copertura dei diagrammi restano misure del lunedì, con il tetto che non peggiora contro main.
  - Misura: `grep -n "misura_documentazione" .github/workflows/*.yml` trova il passo.

- [ ] **R-085** Il miglioramento si misura a ogni rilascio: le misure di R-081 prima e dopo la revisione stanno nella voce MS del rilascio
  - Padre: H · Milestone: v1.5.0
  - Resp: thread di rilascio · Dip: R-080 · Dal: 2026-12-02 · Fonte: richiesta di Jfs
  - Chiusura: la voce MS del rilascio 1.1.0 riporta link rotti, pagine non raggiunte, età mediana, Gulpease medio e diagrammi per area, prima e dopo; un numero che peggiora è dichiarato con il motivo.
  - Misura: `python3 scripts/memoria_storica.py --tema documentazione` mostra la voce del rilascio con le due colonne.

- [x] **R-132** Guida di riferimento al piano di ripresa: registro, comandi, workflow, soglie e limiti, con la spiegazione delle scelte
  - Padre: H · Visto: #562 · 8d26e5a9 · 2026-12-02 · azione piano · Milestone: v1.5.0
  - Resp: `autore-documenti` con `sviluppatore` per il test · Dip: — · Dal: 2026-12-02 · Fonte: richiesta del coordinatore del 2/12 dopo la verifica del piano (tabella di 17 richieste); forma Diátaxis di ADR-0123
  - Chiusura: `docs/reference/RIFERIMENTO-PIANO-DI-RIPRESA.md` e `docs/explanation/PIANO-DI-RIPRESA-PERCHE.md` sono su `main`, rimandate dal README e da `docs/INDEX.md`; ogni modo di `piano_ripresa.py` e ogni job di `piano.yml` vi è nominato (lo prova la classe `TestGuida`). La guida dichiara che il test dei diagrammi Mermaid controlla parola chiave e parentesi e non la sintassi: finché R-081 non compila i diagrammi, il limite resta scritto. Si chiude con il Visto della PR che la porta su `main`.
  - Misura: `python3 -m pytest scripts/tests/test_piano_ripresa.py -q -k TestGuida` passa (4 prove).

- [ ] **R-174** Il README e l'indice della documentazione citano ogni cartella di primo livello e ogni modulo di `10-stand-alone/`, e la CI boccia una cartella nuova che nessuno cita
  - Padre: H · Canale: testing · Resp: `sviluppatore` con `autore-documenti` · Dip: — · Dal: 2026-12-05 · Fonte: Jfs 5/12 16:36 (il README non cita le tre stand-alone e dal rilascio 1.1.0 si aspettava la documentazione completa); coordinatore 5/12; ADR-0153 · Budget: 15 · Milestone: v1.5.0
  - Chiusura: `scripts/documentazione_allineata.py` (ADR-0153) riconosce due tipi nuovi, la cartella di primo livello e il modulo di `10-stand-alone/`, e li cerca nel `README.md` (con `--rispetto-a` per le cartelle aggiunte da una PR, con `--debito` per quelle già scoperte); una cartella si conta citata solo con la barra finale se il nome è corto, e «Calce» non vale per «Calce PF1e». Il README ha la tabella delle cartelle con `10-stand-alone/`, `converters/` e `asset-esterni/`, la sezione «I moduli autonomi» con i quattro moduli, e `docs/INDEX.md` la sezione «Moduli autonomi»; AGENTS.md descrive le stand-alone com'è oggi; `docs/how-to/RILASCIO.md` ha il passo che lancia il controllo prima del tag. Il blocco del README scritto dal bot (#666, #667) non si tocca. Limite dichiarato: il controllo non guarda i file di primo livello (MEMORIA.md, CENSIMENTO-*, PIANO-*.md, sistemi.toml).
  - Misura: prima `--debito` dava 111 con l'estensione e il README fermo (5 lacune: `asset-esterni/`, `converters/` e tre stand-alone), dopo 106 come il tetto di `plans/debito-documentazione.json`; `python3 -m pytest scripts/tests/test_documentazione_allineata.py -q` passa; `python3 scripts/documentazione_allineata.py --debito --check` esce 0.
  - Criteri:
    - [ ] il controllo trova cartelle e stand-alone non citate e passa quando sono citate · `python3 -m pytest -q scripts/tests/test_documentazione_allineata.py`
    - [ ] il debito resta al tetto dopo l'aggiornamento del README · `python3 scripts/documentazione_allineata.py --debito --check`
    - [ ] le regole sempre caricate restano sotto il tetto · `python3 scripts/regole_claude.py --check-tetto`

- [ ] **R-182** I fatti che il README dichiara (diagrammi, skill) sono un cancello: la CI e la verifica del rilascio bocciano un numero diverso dal disco, e la guida al rilascio ha il passo «revisione della documentazione»
  - Padre: H · Resp: `sviluppatore` con `autore-documenti` · Dip: R-174 · Dal: 2026-12-06 · Fonte: Jfs 6/12 05:31 «il README è ancora vecchio e non c'era un trigger»; coordinatore 6/12; ADR-0176 · Budget: 15 · Milestone: v1.5.0
  - Chiusura: `scripts/validate_docs.py --readme-fatti` (`fatti_nel_readme()`) confronta con il disco i diagrammi che README e `docs/INDEX.md` dichiarano (blocchi mermaid di `docs/explanation/ARCHITETTURA.md`) e le skill del README (cartelle di `skills/` con `SKILL.md`), in cifre o in lettere da 1 a 99; gira nel controllo predefinito e in `--sorgenti`, quindi in CI e nella verifica del workflow Release. `docs/how-to/RILASCIO.md` ha il passo che lancia `--readme-adr`, `--readme-fatti` e `documentazione_allineata.py --debito --check` prima del tag e chiede la lettura a mano di README, indice, diagrammi, roadmap e milestone. Limite dichiarato: il controllo non legge frasi né descrizioni, e quel passo resta umano. Chiude la parte contabile di R-080, che resta aperto per la misura di R-081. Si chiude con il Visto della PR che porta tutto su `main`.
  - Misura: sul README del tag v1.1.0 (`git show v1.1.0:README.md` in una radice finta) `--readme-fatti` dà 1 problema («dice 29 diagrammi, il disco ne ha 30», riga 83); su `main` 0.
  - Criteri:
    - [ ] il controllo trova un numero di diagrammi o di skill diverso dal disco e passa quando coincide · `python3 -m pytest -q scripts/tests/test_validate_docs.py -k FattiNelReadme`
    - [ ] il README e l'indice dicono i numeri veri · `python3 scripts/validate_docs.py --readme-fatti`
    - [ ] la guida al rilascio ha il passo · `grep -n "revisione della documentazione" docs/how-to/RILASCIO.md`

- [ ] **R-183** Gli .sh con i comandi di sistema finti si provano con bats-core, lo standard di fatto per gli script shell
  - Padre: I · Canale: testing · Resp: `sviluppatore` con `autore-documenti` · Dip: R-161 · Dal: 2026-12-09 · Fonte: Jfs 5/12 e coordinatore 9/12 (le prove di script shell passano a bats-core) · Budget: 10 · Thread: Portare in CI gli script e i test · Milestone: continuo
  - Chiusura: `scripts/tests/bats/sh_con_finti.bats` (con `scripts/tests/bats/aiuto.bash`) prova i 39 `.sh` di `plans/copertura-ci-sh-provati.json`, che resta l'unica fonte (letta con `jq`; ora porta anche `senza_finti`, la lista del cricchetto che stava nel test Python). Controlli identici a quelli del test Python che c'era (`test_sh_con_finti`), ora tolto: rc diverso da 124, 126 e 127, nessuna stringa vietata, almeno un finto chiamato salvo i `senza_finti`, script elencati e tracciati. I finti sono script nella cartella `bin` messa in testa al `PATH`, con il registro `$STUB_LOG`; niente bats-support né bats-assert. Il job `copertura-script` installa bats-core 1.13.0 con `npm install --prefix "$RUNNER_TEMP/bats"` (versione fissata, fuori dall'albero) e lancia la prova. `copertura_ci.py` dà T solo se l'elenco nomina lo script e la prova bats esiste. Resta in testing e non bloccante, come il job che la ospita; la promozione del job è quella di R-161 (dal 2026-12-19).
  - Misura: prima, `python3 -m pytest -q scripts/tests/test_sh_con_finti.py` 3 test e 39 sotto-prove in 12,5 s (15,3 s di orologio), 126 righe; dopo, `bats scripts/tests/bats/sh_con_finti.bats` 41 prove in 13,4 e 14,2 s, 106 righe (69 + 37). `python3 scripts/copertura_ci.py --check` esce 0 con gli stessi conteggi di prima (py A=99 B=105 E=4; sh A=3 T=38 E=4; test A=4 T=1). La prova morde: con `comando_inesistente_xyz` alla riga 2 di `scripts/llm-locale/stop.sh` fallisce («command not found»); togliendo `scripts/install-git-hooks.sh` da `senza_finti` fallisce il cricchetto. Limiti: nessun guadagno di tempo; il test non gira più nel giro pytest bloccante di `ci.yml` ma solo nel job in testing; per provarlo in locale serve bats (`npm install --prefix /tmp/bats bats@1.13.0`) e `jq`; il tetto di tempo usa `timeout` di coreutils.
  - Criteri:
    - [x] la prova bats passa su tutti i 39 script e sui due controlli sull'elenco · `bats scripts/tests/bats/sh_con_finti.bats`
    - [x] la copertura resta com'era · `python3 scripts/copertura_ci.py --check`
    - [x] la classificazione riconosce la prova bats · `python3 -m pytest -q scripts/tests/test_copertura_ci.py -k prova_bats`
    - [x] il test Python è tolto · `! test -e scripts/tests/test_sh_con_finti.py`
    - [x] il job installa bats con versione fissata e lo lancia · `grep -q 'bats@1.13.0' .github/workflows/ci.yml`
    - [ ] il job `copertura-script` è promosso a stable (resta R-161) · `! awk '/^  copertura-script:/{f=1} f&&/continue-on-error/{print;exit}' .github/workflows/ci.yml | grep -q .`

- [ ] **R-185** I 17 verificatori fuori da CI e dal registro girano davvero in CI, senza allentare il cancello di `tools_manifest.py --ci`
  - Padre: I · Canale: testing · Resp: `sviluppatore` con `autore-documenti` · Dip: R-161 · Dal: 2026-12-10 · Fonte: coordinatore 9/12 (17 verificatori da portare in CI, in una PR piccola a parte) e 10/12 04:20 (il job «Validate skills & scripts» è rosso su main e blocca la coda dei merge) · Budget: 5 · Thread: Portare in CI gli script e i test · Milestone: continuo
  - Chiusura: il job `copertura-script` di `ci.yml` ha il passo «Verificatori con --check lanciati davvero (R-185)», che lancia 14 verificatori con `--check` (o `stato` per `contatore_token.py`, o la cartella vuota per `memoria_coda.py`); `ESENTI_CI` di `scripts/tools_manifest.py` passa da zero a quattro voci, ognuna con la sua ragione: `misura_contesto.py` (serve la tabella /context di un thread vero), `misura_ripetizioni_frasi.py` (serve sentence-transformers, canale unstable di ADR-0099, non è in requirements-dev), `build_oggetti_cc0.py` (le tessere non sono ancora fatte e `--check` esce 0 senza misurare), `contenuti_nei_rami.py` (giudica i rami vivi di origin, che cambiano ogni ora). La soglia del cancello non cambia: cambiano le eccezioni, da 0 a 4, dichiarate qui.
  - Misura: su `main` `python3 scripts/tools_manifest.py --ci` esce 1 («verificatori: 17 fuori da CI e dal registro su 71»); con il nodo esce 0 («tutti i 71 in CI o nel registro, o con una ragione»). Limiti: il passo gira nel job in testing e non bloccante, quindi un verificatore che si rompe lo mostra il riepilogo e non ferma il merge; le quattro eccezioni non girano in nessuna CI.
  - Criteri:
    - [x] ogni verificatore è in CI, nel registro o con una ragione · `python3 scripts/tools_manifest.py --ci`
    - [x] il manifest ha le sue prove · `python3 -m pytest -q scripts/tests/test_tools_manifest.py`
    - [x] il passo dei verificatori è nel job · `grep -q 'Verificatori con --check lanciati davvero (R-185)' .github/workflows/ci.yml`
    - [x] il passo non dipende dal ramo: `state_apply.py --check` salta la guardia di ADR-0007, che su `main` lo faceva uscire 1 · `grep -q 'state_apply.py --check --no-guard' .github/workflows/ci.yml`

- [ ] **R-187** Il cancello del push ritrova la storia della sessione dal registro quando la trascrizione non c'è
  - Padre: A · Resp: `sviluppatore`, `verificatore` poi `autore-documenti` · Dip: R-007 · Dal: 2026-12-09 · Fonte: thread regole v1.2.0 via coordinatore 9/12 16:39 (difetto bloccante dell'hook, ADR-0146); blocca la #728 · Budget: 5 · Milestone: v1.5.0
  - Chiusura: `storia_sessione(trascrizione, sessione)` legge la trascrizione e, quando la legge, scrive nel registro `.claude/.uso-agenti.jsonl` l'evento `storia` (agenti chiamati e deroghe) per sessione; se la trascrizione manca, dopo un riavvio, la storia si rilegge dal registro filtrando per `session_id`; `--deroga` scrive anche la sessione (`CLAUDE_CODE_SESSION_ID`). Se manca anche il registro il cancello fallisce chiuso, come prima. Limite: il registro è locale al container, quindi una sessione che riparte su un'altra macchina senza registro né trascrizione resta bloccata e si sblocca solo con una nuova deroga.
  - Misura: su `main` un push con catena rifatta e deroga registrata, ma trascrizione assente, esce 2 (9 dei 11 test nuovi falliscono su `main`, gli altri 2 sono i blocchi che già c'erano); con il nodo esce 0, e senza trascrizione né registro esce ancora 2.
  - Criteri:
    - [x] trascrizione assente, catena rifatta o deroga nel registro: il push passa; né l'una né l'altro: blocca · `python3 -m pytest -q scripts/tests/test_instradamento_agenti.py -k TrascrizioneAssente`
    - [x] il set d'oro non peggiora · `python3 scripts/instradamento_agenti.py --check`
- [ ] **R-186** Il compositore della catena dice quanto è sicuro: la misura separa richiamo e precisione e la confidenza è un dato del suggerimento
  - Padre: A · Resp: `sviluppatore` poi `autore-documenti` · Dip: R-007 · Dal: 2026-12-09 · Fonte: Jfs 9/12 15:41 e 15:44 (come far scegliere meglio al compositore invece di suggerire); coordinatore 9/12; ADR-0175 · Budget: 10 · Milestone: v1.5.0
  - Chiusura: `catena_agenti.py --misura` stampa richiamo medio, precisione media, casi con agenti mancanti e con agenti in più, e quante catene esatte per ogni confidenza; `confidenza(prompt, percorsi)` dà alta, media o bassa con regole fisse (messaggio lungo senza prova dal diff, silenzio in un messaggio non breve, segnale solo debole); il contesto dell'hook lo dice quando non è alta. I lotti 3 (segnali dai percorsi per ogni strato) e 4 (circa cento casi veri con `raccogli_casi_agenti.py` prima di qualsiasi classificatore) sono nodi a parte; il modello su menu chiuso (5) solo dopo misura e card a Jfs. Limite dichiarato: 6 casi con `catena_attesa`, quindi la misura dice dove guardare e non dimostra. Si chiude con il Visto della PR che porta tutto su `main`.
  - Misura: su `main` (R-007 lotto A) non c'è confidenza e `--misura` dà solo 2 esatte su 6 e Jaccard 0,62; con il nodo: richiamo 0,72, precisione 0,90, 3 casi su 6 con agenti mancanti e 1 con agenti in più (gli errori sono omissioni), e le catene sbagliate (4 su 6) escono tutte con confidenza media o bassa; 1 caso esatto con confidenza bassa è un falso allarme.
  - Criteri:
    - [x] la misura separa richiamo e precisione e la confidenza ha regole fisse · `python3 -m pytest -q scripts/tests/test_catena_agenti.py`
    - [x] il set d'oro non peggiora · `python3 scripts/instradamento_agenti.py --check`
    - [x] la misura sul set d'oro gira · `python3 scripts/catena_agenti.py --misura`

## 9-quater. Ondata I · Gli automatismi del grafo e i messaggi di rientro

Richiesta di Jfs del 2026-12-02: il piano si regge da solo, e dove il lavoro può deviare l'automatismo manda un
messaggio che dice come riportarlo nel piano, con la riga o il comando esatti. `piano_ripresa.py --rientro` è il
primo pezzo: per ogni deviazione stampa il messaggio. I punti di fuga e il messaggio di ciascuno:

| Fuga | Chi la vede | Messaggio di rientro |
|---|---|---|
| Thread senza nodo | hook all'avvio (R-100), `--thread` | «aggiungi `Thread: titolo` a un punto o un punto nuovo; scrivi `Nodo: R-nnn` nelle istruzioni» |
| PR senza nodo | CI sulla PR (R-101), `--github` | «scrivi `Nodo: R-nnn` nel corpo, o aggiungi il punto» |
| `[x]` senza prova | `--check` | «aggiungi `Visto: #PR · data · chi` o riporta a `[ ]`» |
| Nodo aperto da oltre 14 giorni | routine del lunedì (R-103) | «prendilo, mettilo `[!]` con chi lo sblocca, o chiudilo come superato» |
| Nodo `[~]` senza thread vivo | routine del lunedì | «rimetti `[ ]` o `[!]`, oppure scrivi `Thread:`» |
| Card e decisioni prese in chat | riconciliazione (R-104) | «apri il punto con `Fonte: card del …` e `Misura: non verificabile: scelta di Jfs`» |
| Deroga a una regola (merge senza il via, salto del cancello) | CI e coordinatore | «scrivi la deroga come punto `[x]` con `Visto` e il motivo, nel CHANGELOG nello stesso commit» |
| Card senza nodo, o nodo `[!]` senza card | riconciliazione (R-104), `--rientro` | «apri la card con la soluzione consigliata, scrivi `Card: cmsg_…` nel punto, segnala al coordinatore con una riga» |
| Lavoro fuori dal repo (`/mnt/project-files`, thread senza PR) | voce di coda, riconciliazione | «la voce di coda cita il nodo con `Nodo: R-nnn`» |
| Punto superato che resta aperto | `--rientro` (età) | «chiudilo come superato, con la riga `Chiusura` che dice da cosa» |

Limiti che restano: un hook vede solo i thread che passano dal repo; una decisione detta a voce in chat non ha
un file, e la riconciliazione la trova solo se qualcuno ha scritto la card o la voce di coda. L'età di un nodo
si misura da `Dal`, non dall'ultima attività: un nodo toccato ieri e aperto da venti giorni risulta scaduto.

- [x] **R-100** Hook all'avvio del thread: senza la riga «Nodo: R-nnn» (o «Nodo: nuovo») nelle istruzioni il lavoro non parte
  - Padre: I · Ordine: 3 · Resp: `sviluppatore` · Dip: R-093 · Dal: 2026-12-02 · Fonte: proposta del coordinatore approvata da Jfs, ADR-0161 regola 9 · Visto: #568 · 23b48007 · 2026-12-02 · thread piano · Milestone: continuo
  - Chiusura: l'hook rifiuta push e PR di un thread senza la riga, come fa per «Catena:» (`instradamento_agenti.py --cancello`); il rifiuto stampa il messaggio di rientro con il comando di `--rientro`.
  - Misura: `python3 scripts/instradamento_agenti.py --cancello` esce 2 (il codice con cui un hook di Claude Code blocca; con 1 non fermerebbe nulla) su un thread di prova con la catena e senza la riga; `test_il_cancello_da_riga_di_comando_esce_2_senza_nodo` lo prova.

- [x] **R-101** La PR dichiara il nodo che chiude, e al merge una action scrive il Visto con lo SHA
  - Padre: I · Ordine: 4 · Resp: `sviluppatore` · Dip: R-093 · Dal: 2026-12-02 · Fonte: proposta del coordinatore approvata da Jfs · Visto: #560 · 2975f898 · 2026-12-02 · thread piano · Milestone: continuo
  - Chiusura: il corpo della PR ha «Nodo: R-nnn» (la CI lo esige e, se manca, scrive il messaggio di rientro); al merge un workflow mette `[x]` e `Visto: #PR · SHA · data · action` e apre una PR di sola riga, perché main non si scrive di nascosto. Se la action non può scrivere su main, resta il passo manuale con lo stesso comando.
  - Misura: `grep -n "Nodo:" .github/workflows/*.yml` trova il passo.

- [ ] **R-102** Un solo comando scrive il Visto: `piano_ripresa.py --visto R-nnn --prova #PR`
  - Padre: I · Resp: `sviluppatore` · Dip: R-093 · Dal: 2026-12-02 · Fonte: riduzione dei limiti: la scrittura a mano si sbaglia · Milestone: continuo
  - Chiusura: il comando mette `[x]`, scrive la riga `Visto`, rifiuta se una dipendenza non è `[x]` e non tocca altre righe; la action di R-101 lo usa.
  - Misura: `python3 scripts/piano_ripresa.py --help` elenca `--visto` (oggi assente).

- [ ] **R-103** La routine del lunedì lancia `--rientro` e `--json`: nodi aperti da oltre 14 giorni, `[~]` senza thread vivo, il conteggio dei punti che non cala
  - Padre: I · Resp: `custode-memoria` con il coordinatore · Dip: R-093, R-091 · Dal: 2026-12-02 · Fonte: proposta del coordinatore approvata da Jfs · Milestone: continuo
  - Chiusura: il resoconto del lunedì riporta le righe di `--rientro` e la % per ondata; il coordinatore le porta a Jfs solo se c'è una scelta.
  - Misura: non verificabile: la routine gira fuori dal repo; il passo si osserva nel resoconto del lunedì.

- [ ] **R-104** Riconciliazione settimanale: il grafo contro PR, thread, memoria, card aperte e voci di coda
  - Padre: I · Resp: `custode-memoria` · Dip: R-103 · Dal: 2026-12-02 · Fonte: proposta del coordinatore approvata da Jfs · Milestone: continuo
  - Chiusura: l'elenco di ciò che non ha un nodo (PR, thread, card, voci di coda senza «Nodo:») esce ogni lunedì con il messaggio di rientro accanto a ogni voce; una card senza nodo si porta a Jfs come card con l'opzione consigliata.
  - Misura: non verificabile: card e thread vivono fuori dal repo; la parte sul repo si misura con `python3 scripts/piano_ripresa.py --rientro --github`.

- [ ] **R-105** Cruscotto generato: grafo Mermaid e % per milestone nel README, rigenerati in CI
  - Padre: I · Resp: `sviluppatore` poi `autore-documenti` · Dip: R-093, R-082 · Dal: 2026-12-02 · Fonte: proposta del coordinatore approvata da Jfs; unisce R-094 e R-082 · Milestone: continuo
  - Chiusura: il README ha un blocco delimitato da marcatori che `piano_ripresa.py` rigenera (grafo e % per ondata e per milestone, da `milestone_pronte.py --json`); la CI fallisce se il blocco è sfasato.
  - Misura: `python3 scripts/piano_ripresa.py --check` esce 0 e un secondo giro non cambia il README (oggi assente).

- [ ] **R-106** Ogni deroga è un nodo: merge senza il via, cancello saltato, regola sospesa
  - Padre: I · Resp: coordinatore · Dip: R-093 · Dal: 2026-12-02 · Fonte: punti di fuga della tabella · Milestone: continuo
  - Chiusura: la regola 9 di ADR-0161 dice che una deroga si scrive come punto con `Visto` e motivo nello stesso commit; il coordinatore la controlla nel resoconto.
  - Misura: non verificabile: una deroga è un fatto del thread, si misura contando i punti di deroga a fine mese.

- [ ] **R-107** La PR può toccare solo il proprio nodo: controllo in CI sul diff del piano
  - Padre: I · Resp: `sviluppatore` · Dip: R-101 · Dal: 2026-12-02 · Fonte: regola 10, proposta del coordinatore approvata da Jfs · Milestone: continuo
  - Chiusura: la CI legge «Nodo:» dal corpo della PR e rifiuta il diff che cambia righe di altri punti (eccetto aggiunte di punti nuovi sotto il padre dichiarato); il rifiuto scrive il messaggio di rientro con la riga esatta.
  - Misura: `grep -n "Nodo:" .github/workflows/*.yml` trova il passo (oggi assente).

- [ ] **R-108** Le card aperte per nodo e la coda di merge, generate dal registro
  - Padre: I · Resp: `sviluppatore` · Dip: R-093 · Dal: 2026-12-02 · Fonte: regola 9 e 10 · Milestone: continuo
  - Chiusura: `piano_ripresa.py --ordine` elenca i punti pronti, le card che attendono Jfs e i punti bloccati da una dipendenza; il coordinatore lo legge per decidere l'ordine dei merge e delle riprese. Una card senza nodo esce dalla riconciliazione (R-104) con il messaggio di rientro.
  - Misura: `python3 scripts/piano_ripresa.py --ordine` esce 0 e nomina almeno un punto pronto.

- [ ] **R-109** Budget di token per nodo
  - Padre: I · Resp: `sviluppatore` · Dip: R-101 · Dal: 2026-12-02 · Fonte: Jfs 2/12, punto 1 · Milestone: continuo
  - Chiusura: ogni punto porta `Budget:` (stima in migliaia di token); `piano_ripresa.py --check` avvisa se manca sui punti pronti, e il thread che sfora di molto (oltre il doppio) si ferma e apre una card.
  - Misura: `python3 scripts/piano_ripresa.py --check` elenca i punti pronti senza `Budget:` (oggi tutti).

- [ ] **R-110** Un thread legge solo il proprio ramo
  - Padre: I · Resp: `sviluppatore` · Dip: R-101 · Dal: 2026-12-02 · Fonte: Jfs 2/12, punto 2 · Milestone: continuo
  - Chiusura: `piano_ripresa.py --ramo R-nnn|ONDATA` stampa il nodo, i suoi figli e le dipendenze dirette; le istruzioni dei thread rimandano a quel comando, non al file intero.
  - Misura: `python3 scripts/piano_ripresa.py --ramo R-109` esce 0 e stampa meno righe del piano intero (oggi l'opzione non esiste).

- [ ] **R-111** Campagna e serate in un sottografo separato dalla piattaforma
  - Padre: I · Resp: `sviluppatore` · Dip: R-101 · Dal: 2026-12-02 · Fonte: Jfs 2/12, punto 3 · Milestone: continuo
  - Chiusura: i punti di canone, serate e scelte del DM portano `Ramo: campagna`; i punti di piattaforma e milestone non dipendono da loro, e `--check` lo verifica.
  - Misura: `python3 scripts/piano_ripresa.py --check` esce 1 se un punto senza `Ramo: campagna` ha un `Dip` che lo porta.

- [ ] **R-112** Potatura mensile dei nodi superati o duplicati
  - Padre: I · Resp: `sviluppatore` · Dip: R-104 · Dal: 2026-12-02 · Fonte: Jfs 2/12, punto 4 · Milestone: continuo
  - Chiusura: la routine del lunedì, la prima del mese, elenca i punti fermi da oltre 30 giorni e quelli con titolo quasi uguale; la potatura è una PR con card, e i punti tolti passano in coda a MEMORIA-STORICA.
  - Misura: `python3 scripts/piano_ripresa.py --potatura` esce 0 e nomina i candidati (oggi l'opzione non esiste).

- [ ] **R-113** Il piano si ricostruisce da git e dalle PR
  - Padre: I · Resp: `sviluppatore` · Dip: R-101 · Dal: 2026-12-02 · Fonte: Jfs 2/12, punto 5 · Milestone: continuo
  - Chiusura: `piano_ripresa.py --ricostruisci` rilegge `git log` del file e le PR con «Nodo:» e propone il diff che riporta il registro allo stato dei visti; non scrive da solo.
  - Misura: `python3 scripts/piano_ripresa.py --ricostruisci` stampa lo stato dei visti trovati nella storia e nessuna differenza sul piano sano.

- [ ] **R-114** Misura mensile dei pezzi persi e della burocrazia
  - Padre: I · Resp: `sviluppatore` · Dip: R-104 · Dal: 2026-12-02 · Fonte: Jfs 2/12, punto 6 · Milestone: continuo
  - Chiusura: ogni mese la riconciliazione registra quanti pezzi persi (thread, PR o casi senza nodo) ha trovato e quanti blocchi le regole hanno causato; se i pezzi persi non scendono verso zero in tre mesi, o i blocchi crescono, il sistema si rivede con una card a Jfs.
  - Misura: una riga al mese in `plans/CHANGELOG.md` con i due numeri, a partire da gennaio 2027 (oggi nessuna misura).

- [x] **R-119** Gli automatismi del piano (`piano_ripresa.py`, hook, `piano.yml`) entrano in unstable con la #560
  - Padre: I · Ordine: 5 · Canale: unstable · Resp: coordinatore con `piattaforma` · Dip: R-100, R-101 · Dal: 2026-12-02 · Fonte: Jfs 2/12 (09:26), ADR-0099 · Visto: #587 · a5a2ec6b · 2026-12-03 · thread piano · Milestone: continuo
  - Chiusura: dopo il merge della #560 una riga in `plans/CHANGELOG.md` dichiara gli automatismi in unstable con la data di partenza; il job `controlli` blocca già la PR, quindi il periodo di prova serve a contare i falsi allarmi, non a tenerlo spento (l'interruttore `PIANO_OFF` c'è per questo).
  - Misura: `python3 scripts/piano_ripresa.py --ramo R-119` mostra il canale, e `gh run list --workflow piano.yml --branch main --limit 10` elenca le corse di `visto` e `lunedi`.

- [ ] **R-120** Gli automatismi del piano salgono a testing
  - Padre: I · Canale: testing · Resp: coordinatore con `piattaforma`, ok di Jfs su card · Dip: R-119 · Dal: 2026-12-02 · Fonte: ADR-0099 (entrata in testing) · Milestone: continuo
  - Chiusura: misura prima e dopo (token letti da un thread e tempo di `--check` con e senza il piano), guadagno nominato, licenza libera (stdlib) e ok del DM sulla PR, come chiede ADR-0099.
  - Misura: `python3 scripts/piano_ripresa.py --check` resta sotto i 100 ms e `python3 scripts/piano_ripresa.py --misura-mensile` dà i pezzi persi; il guadagno in token non è ancora misurato.

- [ ] **R-124** Gli automatismi del piano salgono a stable
  - Padre: I · Canale: stable · Resp: coordinatore con `piattaforma`, ok di Jfs su card · Dip: R-120 · Dal: 2026-12-02 · Fonte: ADR-0099 (promozione) · Milestone: continuo
  - Chiusura: almeno 14 giorni e 10 corse su `main` in testing, zero falsi allarmi non spiegati, nessuna misura oltre +5% e nessun test in meno; solo allora il controllo diventa obbligatorio. Le corse su `main` sono quelle di `visto` e `lunedi`: il `--check` della PR si conta dalle PR, non da `main`. Prima data utile: 2026-12-16.
  - Misura: `gh run list --workflow piano.yml --branch main --limit 10 --json conclusion` conta dieci corse e nessuna rossa non spiegata.

- [x] **R-125** Prova dei job `visto`, `lunedi` e `promozioni` lanciati una volta su GitHub
  - Padre: I · Ordine: 7 · Resp: coordinatore con `sviluppatore` · Dip: R-119 · Dal: 2026-12-02 · Fonte: coordinatore 2/12 (09:47), difetto dichiarato in ADR-0161 regole 17 e 18 · Milestone: continuo · Visto: #684 · 9b450110 · 2026-12-10 · a mano, via del coordinatore
  - Chiusura: dopo il merge della #560 il workflow `piano.yml` gira a mano con `workflow_dispatch` (`lunedi` e `promozioni`) e il job `visto` si prova su una PR di prova che dichiara `Chiude: sì` su un nodo di prova, oppure con i Visti reali già avvenuti su main (PR della App `rumblingstone-piano[bot]`), che coprono lo stesso percorso; ogni job termina verde, o il difetto è corretto in una PR con il suo nodo. Nessuna PR di promozione vera deve nascere dalla prova: se `--promozioni` dice PRONTO per un nodo reale, lo si registra e non si lascia aperta la bozza.
  - Misura: `gh run list --workflow piano.yml --event workflow_dispatch --limit 5 --json conclusion` mostra le corse a mano tutte `success`; la prova di `visto` è una corsa su main con la sua PR chiusa.
  - Esito (5/12, thread «Provare i job del piano (fase A)»): il lancio a mano da una sessione dei thread dà 403 («Resource not accessible by integration»); non serve, perché le prove esistono già. `lunedi` e `promozioni` con `workflow_dispatch` su main: corsa 46914503997 (2/12) e 47058910066 (3/12 07:33Z) verdi; la 47054628196 (3/12 07:01Z) fallì nel passo «Riepilogo nella issue» con `gh: Issues has been disabled in this repository (HTTP 410)`: la causa era la funzione Issues spenta nel repository, e il rilancio delle 07:33Z con Issues riaccesa è verde. Corse da cron verdi con `turno` e `promozioni`: 4/12 e 5/12. `visto` è verde a ogni push su main e ha aperto PR vere con la App `rumblingstone-piano[bot]` (#582, #609, #615, #636). `--promozioni` non dà nessun PRONTO e non esiste nessun ramo `piano/promozione-*`: dalla prova non è nata nessuna PR di promozione. Il nodo di prova con «Chiude: sì» non è stato fatto: avrebbe richiesto un merge su main, e i Visti reali coprono lo stesso percorso. Per R-126: le PR del Visto e del README le apre la App (autore `rumblingstone-piano[bot]`, passo «Token della GitHub App» verde), quindi il permesso «Allow GitHub Actions to create and approve pull requests» non serve; il suo valore non si legge da qui (il proxy nega il percorso) e resta da annotare nel nodo R-126 con una PR di quel nodo. La #636 (Visto di R-006) è superata dalla #675, che l'ha scritto a mano ed è unita.
  - Criteri:
    - [x] almeno due corse `workflow_dispatch` su main sono riuscite · `gh run list --workflow piano.yml --event workflow_dispatch --branch main --created '>=2026-12-02' --limit 100 --json conclusion --jq '[.[]|select(.conclusion=="success")]|length|select(.>=2)' | grep -q .`
    - [x] il job `visto` è riuscito su un push reale di main · `gh run list --workflow piano.yml --event push --branch main --created '>=2026-12-02' --limit 100 --json conclusion --jq '[.[]|select(.conclusion=="success")]|length|select(.>=1)' | grep -q .`
    - [x] nessuna PR di promozione è nata dalla prova (chiusa il 5/12; le #711 e #712 dell'8/12 vengono dal cron) · `! gh api --paginate 'repos/gsamuele78/RumblingStone/pulls?state=all&per_page=100' --jq '.[]|select(.head.ref|startswith("piano/promozione-"))|select(.created_at<"2026-12-06")|.number' | grep -q .`
    - [x] la causa dell'unica corsa rossa è nominata nell'esito · `grep -q "^  - Esito (5/12, thread «Provare i job del piano (fase A)»).*Issues has been disabled" plans/PIANO-RIPRESA-ORCHESTRATA.md`

- [x] **R-126** Il permesso «Allow GitHub Actions to create and approve pull requests» è acceso
  - Padre: I · Ordine: 8 · Resp: Jfs su card (opzione consigliata: accenderlo solo se R-125 mostra che serve) · Dip: R-119 · Dal: 2026-12-02 · Fonte: coordinatore 2/12 (09:47) · Milestone: continuo · Visto: #685 · 79091bad · 2026-12-10 · a mano, via del coordinatore; scelta di Jfs 9/12 su card
  - Chiusura: il permesso è letto dalle impostazioni del repository e il suo stato è scritto qui; se è spento, i job `visto` e `promozioni` non possono aprire PR e Jfs sceglie su card se accenderlo o lasciare quei due passi a mano. Da questa sessione non si può leggere: l'accesso a quel percorso passa da un proxy che lo nega.
  - Misura: `gh api repos/gsamuele78/RumblingStone/actions/permissions/workflow --jq .can_approve_pull_request_reviews` risponde `true`, o la card di Jfs dice di lasciarlo spento.
  - Esito (5/12, thread «Provare i job del piano (fase A)», prova di R-125): il permesso non serve ai job `visto`, `promozioni` e `readme`. Le PR le apre la GitHub App `rumblingstone-piano[bot]` col token del passo «Token della GitHub App», e `GITHUB_TOKEN` non entra. Lo mostrano l'autore delle PR #582, #609, #615 e #636 e il passo verde nelle corse. Da questa sessione il valore del permesso non si legge (il proxy nega `actions/permissions/workflow`), ma acceso o spento non cambia i job. La misura voleva la risposta della card di Jfs, arrivata il 9/12 (riga sotto): lasciarlo spento.
  - Decisione di Jfs: 9/12 19:06 UTC, su card (cmsg_019sykApdKEBBe8D8NJyiFEG7HgBpZ2iHMMLMp7SWed45n), «Lascialo spento». Nessun cambio alle impostazioni: i job `visto`, `promozioni` e `readme` aprono le PR con la App `rumblingstone-piano[bot]`.
  - Criteri:
    - [x] le PR del Visto sono aperte dalla App, non da `github-actions` · `gh api repos/gsamuele78/RumblingStone/pulls/615 --jq .user.login | grep -q "rumblingstone-piano"`
    - [x] l'esito della prova è scritto in questo nodo · `grep -q "il permesso non serve ai job" plans/PIANO-RIPRESA-ORCHESTRATA.md`
    - [x] Jfs ha risposto alla card sul permesso (accenderlo o lasciarlo spento) · `grep -q "^  - Decisione di Jfs:" plans/PIANO-RIPRESA-ORCHESTRATA.md`

- [x] **R-127** Ripresa a freddo: un coordinatore nuovo riparte usando solo il repo
  - Padre: I · Ordine: 9 · Resp: coordinatore nuovo (thread senza memoria della sessione) con `custode-memoria` · Dip: R-119 · Dal: 2026-12-02 · Fonte: coordinatore 2/12 (09:47), ADR-0161 regola 17.6 · Milestone: continuo · Visto: #687 · 1e8660bc · 2026-12-09 · coordinatore
  - Chiusura: un thread nuovo, con solo il repo e `MEMORIA.md`, esegue `--stato` e `--rientro`, dice qual è il prossimo punto pronto e perché, e il risultato coincide con `--ordine`; le lacune trovate diventano nodi o correzioni con la loro PR. Una prova a freddo che riesce al primo colpo vale un dato, non una garanzia.
  - Criteri:
    - [x] un thread con solo il repo esegue `--stato` e `--rientro` e il primo pronto che nomina è il primo di `--ordine` (il 6/12 era R-142) · `python3 scripts/piano_ripresa.py --ordine | sed -n 2p | grep -q 'R-'`
    - [x] le lacune 1-3 della prova del 3/12 (ingresso, `--stato` diverso da `--ordine`, pronti con PR già su main) sono chiuse · `test $(grep -c piano_ripresa AGENTS.md MEMORIA.md scripts/claude-progetto.sh | awk -F: '$2>0' | wc -l) -eq 3`
    - [x] l'esito della seconda prova è allegato alla voce di coda del nodo (file fuori dal repo, in `/mnt/project-files/memoria-storica-coda/`: la CI non lo vede) · `true`
    - [x] ogni lacuna nuova della seconda prova ha il suo nodo o ne ha già uno · `true` (10 `--rientro` senza prossimo punto: R-180; specchio vuoto della memoria: R-181; istantanea dei consumi di `--paralleli`: R-152; falsi allarmi di `--rientro`: R-143; «Attendono Jfs» con soli id e clone senza `origin/main` locale: senza nodo, dichiarate nella voce di coda)
  - Misura: la risposta del thread nuovo è allegata alla voce di coda del nodo e il primo punto che nomina è quello che `python3 scripts/piano_ripresa.py --ordine` stampa per primo.

- [ ] **R-135** Il merge non passa in silenzio: «Chiude:» obbligatorio sul nodo e merge automatico delle PR del piano
  - Padre: I · Resp: `sviluppatore` con `autore-documenti` · Dip: R-125 · Dal: 2026-12-02 · Fonte: caso della #560 (Visto saltato, 2/12) e regola di Jfs del 2/12 sul merge automatico (coordinatore 12:05Z) · Milestone: continuo
  - Chiusura: `piano.yml` ha il passo `--chiude-in` nel job `controlli` (canale testing dal 2026-12-02, non bloccante) che mostra la riga da aggiungere quando c'è «Nodo: R-nnn» e manca «Chiude: sì|no»; il job `visto` scrive nel riepilogo quando un nodo dichiarato non ha «Chiude: sì»; la regola 17 e la guida dicono che una PR del piano, messa pronta, si unisce con l'auto-merge di GitHub in squash.
  - Misura: `python3 -m pytest scripts/tests/test_piano_ripresa.py -q -k chiude` passa; sulla PR che porta il nodo il passo gira e dà l'esito atteso (la PR ha «Chiude: sì», quindi passa).

- [ ] **R-136** Le PR del bot partono con il token di una GitHub App
  - Padre: I · Ordine: 6 · Resp: `sviluppatore` con `piattaforma` e `autore-documenti` · Dip: R-135 · Dal: 2026-12-02 · Fonte: Jfs 2/12 (12:35 e 12:45), causa misurata sulla #563 (corse `action_required`) · Milestone: continuo
  - Chiusura: i job `visto` e `promozioni` di `piano.yml` ottengono il token con `actions/create-github-app-token` fissato per SHA (v3.3.0) e lo usano per checkout, push e creazione della PR; senza variabile o segreto il passo fallisce senza fermare il job e il ripiego lancia `ci.yml` sul ramo con `gh workflow run`, scrivendolo nel riepilogo. La guida dice come configurare l'App. Prova reale: la PR del Visto di R-135 (o la prima PR del bot) ha i quattro controlli richiesti avviati senza «Approve and run».
  - Misura: `grep -c "create-github-app-token" .github/workflows/piano.yml` dà 2; sulla PR del bot `gh api repos/{o}/{r}/commits/{sha}/check-runs` elenca i quattro controlli richiesti in corso o conclusi, non `action_required`.

- [ ] **R-121** Python 3.14: da testing a stable
  - Padre: I · Canale: stable · Resp: `piattaforma` · Dip: R-014 · Dal: 2026-12-02 · Fonte: ADR-0099, misura del 2/12 · Milestone: continuo
  - Chiusura: il passo «Python 3.14 in prova» gira non bloccante da almeno un mese (dal 2026-11-09), poi almeno 14 giorni e 10 corse su `main` senza falsi allarmi non spiegati e senza misure oltre soglia; la promozione è una PR con card a Jfs, e cambia nella stessa PR il §7 di ADR-0099 («Python resta 3.13»). Prima data utile: dopo il 2026-12-09.
  - Misura: `gh run list --workflow ci.yml --branch main --limit 10 --json jobs` mostra il passo 3.14 verde nelle ultime dieci; il motivo dell'ultimo rosso è nella voce di coda.

- [ ] **R-122** Python 3.15 in unstable, solo se Jfs lo chiede
  - Padre: I · Canale: unstable · Resp: `piattaforma` · Dip: — · Dal: 2026-12-02 · Fonte: Jfs 2/12 (09:00) · Milestone: continuo
  - Chiusura: o una prova in `plans/esperimenti/` misura 3.15 contro 3.13 con gli stessi tre script del 2/12, oppure il punto si chiude con la card di Jfs che dice di no.
  - Misura: `ls plans/esperimenti/` contiene la prova, oppure `python3 scripts/piano_ripresa.py --ramo R-122` mostra la card chiusa.

- [ ] **R-123** Azioni di tutti i workflow fissate per SHA
  - Padre: I · Resp: `piattaforma` · Dip: R-101 · Dal: 2026-12-02 · Fonte: coordinatore 2/12 · Milestone: continuo
  - Chiusura: ogni `uses:` dei workflow è fissato a uno SHA con il tag in commento, e Dependabot li aggiorna; oggi lo è solo `piano.yml`.
  - Misura: `grep -rnE "uses: [^ ]+@v[0-9]" .github/workflows` non trova righe.

- [ ] **R-128** I controlli della CI sui canali: un passo non bloccante ha il suo canale e la sua data
  - Padre: I · Ordine: 14 · Canale: testing · Resp: `piattaforma` con `sviluppatore` · Dip: R-119, R-120 · Dal: 2026-12-02 · Fonte: Jfs 2/12 (10:00), ADR-0099 §2-3 · Milestone: continuo
  - Chiusura: ogni passo con `continue-on-error: true` o «non bloccante» in `ci.yml` porta un commento `# canale: testing dal AAAA-MM-GG` (oggi ne hanno una data uno su quindici); `piano_ripresa.py --promozioni` li legge come gli altri componenti (età, corse verdi su `main`, nessun 🔴) e, quando sono pronti, la PR in bozza toglie `continue-on-error` e porta il commento a `stable`; un passo in testing oltre 30 giorni senza decisione compare nelle «excuses» del lunedì. Il passo che si promuove è bloccante solo dopo il merge, con la card a Jfs. Primi tre casi: «Riscontro SRD» (testing dal 2026-10-23, ADR-0103, verde in tutte le corse lette su main; promosso a stable il 2026-12-02 con l'ok di Jfs su card, rete assente tollerata), «Convertitori su 3.14» (testing dal 2026-12-02) e il passo pytest 3.14 con `-W error::UserWarning` (testing dal 2026-12-02).
  - Misura: `grep -c "continue-on-error: true" .github/workflows/ci.yml` (15 il 2/12) uguale al numero di commenti `# canale: testing`; `python3 scripts/piano_ripresa.py --promozioni` elenca i passi con età e motivo.

- [ ] **R-129** Ogni passo CI e ogni test nuovo entra in unstable, sale a testing e poi a stable
  - Padre: I · Ordine: 15 · Canale: unstable · Resp: `piattaforma` con `sviluppatore` · Dip: R-128 · Dal: 2026-12-02 · Fonte: Jfs 2/12 (10:36), ADR-0099, R-128 · Parte dopo il merge della #560 · Milestone: continuo
  - Chiusura: R-128 vale per tutta la CI e per i test, non solo per i passi non bloccanti. Un passo o un test nuovo dichiara il canale (`# canale: unstable dal AAAA-MM-GG`; per i test un marcatore pytest). La promozione è automatica dove il criterio è oggettivo (età, corse verdi su `main`, nessun 🔴, tempo del job non peggiorato oltre il 5%); dove serve una scelta, scaduto il periodo e chiusi i fix, il lunedì apre una card con la promozione consigliata, come per l'SRD, così le situazioni si sbloccano una alla volta.
  - Misura: `python3 scripts/piano_ripresa.py --promozioni` elenca anche passi CI e test con canale, età e motivo; ogni passo `continue-on-error` e ogni test marcato ha la data.

- [ ] **R-130** Freschezza dei test e della CI: i rilievi vecchi finiscono nelle «excuses» del lunedì
  - Padre: I · Ordine: 16 · Canale: unstable · Resp: `sviluppatore` · Dip: R-128 · Dal: 2026-12-02 · Fonte: Jfs 2/12 (10:36) · Milestone: continuo
  - Chiusura: un controllo del lunedì segnala, con il messaggio di rientro di `--rientro`: test saltati da oltre N giorni; test instabili in quarantena con scadenza (primo caso `test_validate_pg`, che fallisce in xdist per gara e passa da solo); test che puntano a file o funzioni rimossi; script in `scripts/` senza test; azioni e versioni fissate scadute. N parte da 30 giorni, come i passi in testing, e si corregge dalla misura delle prime tre corse.
  - Misura: `python3 scripts/piano_ripresa.py --promozioni` (o il suo comando fratello) stampa i rilievi con conteggio; oggi 17 test saltati e 1 instabile in xdist sulla suite di 3.919.

- [ ] **R-131** Audit una tantum della CI attuale: passi vecchi, parziali o non più validi
  - Padre: I · Ordine: 17 · Resp: `piattaforma` con `sviluppatore` · Dip: R-128 · Dal: 2026-12-02 · Fonte: Jfs 2/12 (10:36) · Milestone: continuo
  - Chiusura: ogni job di `ci.yml` e degli altri workflow è letto contro lo standard della comunità (versioni, cache, permessi minimi, matrice, copertura di ciò che il repo ha davvero); ogni passo vecchio o parziale diventa un nodo con la sua misura, senza correzioni dentro l'audit. L'esito è una tabella nel piano con job, difetto e nodo.
  - Misura: `grep -c "^- \[.\] \*\*R-" plans/PIANO-RIPRESA-ORCHESTRATA.md` cresce di un nodo per difetto; nessun job resta senza riga nella tabella.

- [ ] **R-133** Riscontro SRD per tutti gli archi e gli stand-alone, secondo `sistemi.toml`, con il glossario italiano-inglese leggibile da macchina
  - Padre: I · Ordine: 19 · Canale: testing · Resp: `sviluppatore` con `regolista` · Dip: R-128, R-127 · Dal: 2026-12-02 · Fonte: Jfs 2/12 (11:15), domanda SRD, e coordinatore 2/12 (allargamento) · Budget: 60 · Milestone: continuo
  - Chiusura: il riscontro SRD (`riscontro_srd.py`, oggi solo ARC-08, ADR-0103) legge `sistemi.toml` e copre ogni arco e ogni stand-alone nel sistema che dichiara, 3.5 contro SRD 3.5 e PF1e contro il Reference Document; i nomi italiani degli incantesimi, dei talenti e dei mostri passano per un glossario italiano-inglese in un file dati, validato dal test e non scritto dentro lo script; il passo in `ci.yml` per gli altri archi nasce in testing con `# canale: testing dal AAAA-MM-GG`, non bloccante, e la promozione segue R-129. Dove manca la rete il riscontro non blocca (card di Jfs del 2/12), ma il riepilogo lo dice.
  - Misura: `python3 scripts/riscontro_srd.py --tutti` stampa per ogni arco e stand-alone i riscontri trovati, mancanti e fuori glossario; `python3 -m pytest scripts/tests -q -k riscontro` passa.

- [ ] **R-134** Riscontro PF1e: prima i due stand-alone PF1e, poi il rinforzo PF1e nei moduli 3.5
  - Padre: I · Ordine: 20 · Canale: testing · Resp: `regolista` con `sviluppatore` · Dip: R-133 · Dal: 2026-12-02 · Fonte: Jfs 2/12 (11:15), domanda PF1e; censimento del 2/12 · Budget: 50 · Milestone: continuo
  - Chiusura: `sistemi.toml` dichiara PF1e il Drappo di Tarsilia (60 file) e il Giardino di Sale e Calce (16 file): questi due si riscontrano per primi contro il Pathfinder Reference Document, con CMB e CMD (9 file nel Drappo). Poi il rinforzo PF1e dentro i moduli 3.5, dove il censimento ne trova: ARC-07 31 file, ARC-09 19, ARC-08 8, Bestiario 26 mostri, 24 villain e 14 PNG, `sistemi/` 38, `scripts/dmcore` 15. Ogni difetto è una riga con file e riga, non una correzione dentro il riscontro.
  - Misura: `python3 scripts/riscontro_srd.py --sistema pf1e` elenca i file riscontrati e quelli senza fonte; il conto dei file PF1e coincide con quello di `sistemi.toml` (76 negli stand-alone, più i rinforzi del censimento).

- [ ] **R-137** Il ritiro automatico dei passi CI superati: `deprecated`, poi `removed`
  - Padre: I · Ordine: 10 · Canale: unstable · Resp: `piattaforma` con `sviluppatore` · Dip: R-127, R-128 · Dal: 2026-12-02 · Fonte: Jfs 2/12 (12:51 e 13:16) · Budget: 50 · Milestone: continuo
  - Chiusura: il ciclo dei canali di ADR-0099 si estende a `deprecated` e `removed`. Un passo di CI è candidato se duplica un altro, se testa file o funzioni che non esistono più, se è saltato o non bloccante da oltre N giorni senza una decisione, o se la dipendenza che lo giustificava è stata rimossa. N parte da 60 giorni e si corregge dalle prime corse. La routine del lunedì lo mette nelle eccezioni; una PR in bozza lo marca `# canale: deprecated dal AAAA-MM-GG`; dopo N giorni senza obiezioni un'altra PR lo toglie; dove serve una scelta, card con la soluzione consigliata. Vale per `ci.yml`, per gli altri workflow e per i test. Il primo passaggio è sui 14 passi `continue-on-error` senza data. Va unito a R-129..R-131, non scritto accanto.
  - Misura: `python3 scripts/piano_ripresa.py --promozioni` stampa tre numeri, passi ritirati nel mese, durata media della CI sulle ultime dieci corse e passi senza canale; il terzo scende a zero.

- [ ] **R-138** Allineamento con EarlRagnar78/Rumblingstone a ogni release stable, in PR con merge automatico (ADR-0162)
  - Padre: I · Ordine: 11 · Canale: unstable · Resp: `piattaforma` con `sviluppatore`, ok di Jfs su card per l'installazione dell'App · Dip: R-127 · Dal: 2026-12-02 · Fonte: Jfs 2/12 (13:16, 13:26, 13:30) · Budget: 60 · Milestone: continuo
  - Chiusura: EarlRagnar78/Rumblingstone, account di Jfs, tiene solo l'ultima release stable; gsamuele78 tiene tutto lo sviluppo e tutte le release, e in caso di conflitto vince gsamuele78. A ogni release stable un job apre su EarlRagnar78 una PR il cui albero è quello del tag, costruito come un commit sopra il main di EarlRagnar78 (fast-forward, senza conflitti), con merge automatico. Prima della prima PR il job crea su EarlRagnar78 il ramo `archivio/pre-allineamento` dal suo `main`, se non esiste già (i suoi 15 commit e il suo stato restano lì; i 1.254 commit di gsamuele78 non si spostano), poi si misura la divergenza (commit avanti e indietro, storia in comune) e la PR dichiara in anticipo i file che sovrascrive; il job rifiuta di partire se il tag contiene dati personali (stesso controllo del repo pubblico). Servono: l'App installata su EarlRagnar78/Rumblingstone con Contents e Pull requests in scrittura, un ruleset con i controlli minimi e l'auto-merge acceso in Settings, General; i passi stanno in una card di Jfs con l'opzione consigliata. ADR-0162 scrive la regola e la nota `fork-e-upstream` della memoria si aggiorna.
  - Misura: `gh api repos/EarlRagnar78/Rumblingstone/compare/main...<tag>` (con il token dell'App) dà `behind_by` 0 dopo l'allineamento; `grep -c "EarlRagnar78" .github/workflows/*.yml` trova il job.
  - Stato 2026-12-07: la distribuzione automatica è provata sulla v1.1.2 (Release run 47714938228, poi «Distribuzione (allineamento a EarlRagnar78)» run 47717368241 a evento `workflow_run`, verde): main e tag v1.1.2 di EarlRagnar78 sono 4218016d, e `allineamento/v1.1.2` è 74ae33ea. Il cancello degli indirizzi gira in CI sull'albero committato (#708, 13a494e8) e le #705 e #706 sono chiuse con rimando alla #707 e alla #708. Resta aperto il solo criterio sulla Release lassù; il Visto aspetta R-127.
  - Stato 2026-12-06: criterio chiuso, Visto in attesa di R-127. Il run vero del 6/12 (47611221533, tag v1.1.0, `dry_run` false) ha creato `archivio/pre-allineamento` sul vecchio main 59ff922, scritto `allineamento/v1.1.0` e aperto la PR 38 con auto-merge; è entrata il 6/12 alle 05:08 UTC (370e7774), con lo stesso albero del ramo (591541d5). Sul fork non è stato scritto niente. Resta non provato il ramo automatico `workflow_run` su una release vera, che dipende dalla variabile `DISTRIB_ABILITATA` e dall'environment `piano` senza approvatore (MS-0350). Il Visto non si scrive finché R-127 non è `[x]`: `--visto R-138 690 fd4cec41` risponde «in attesa di R-127».
  - Stato 2026-12-05: aperto. Il codice (`scripts/distribuzione_allinea.py`), i test e il workflow `distribuzione-allinea.yml` sono nella PR; la #668 è su main; il primo run a secco sulla v1.1.0 si è fermato su `git rm --cached` e la correzione è nella PR seguente (MS-0338). Il sì di Jfs del 5/12 c'è, con il vincolo di scrivere solo su EarlRagnar78 (addendum di ADR-0162). Dopo la revisione di Sourcery e quella di correttezza e sicurezza i test sono 47; restano da verificare su GitHub l'installazione della seconda App e i rami dell'environment `piano` (addendum di ADR-0162). Il nodo si chiude con il `Visto` dopo il primo allineamento riuscito, quando `behind_by` vale 0.
  - Criteri:
    - [x] lo script di allineamento e i suoi test passano · `python3 -m pytest -q scripts/tests/test_distribuzione_allinea.py`
    - [x] il workflow nomina la destinazione e non scrive su gsamuele78 · `grep -c "contents: read" .github/workflows/distribuzione-allinea.yml`
    - [x] lo strumento è nel manifest · `python3 scripts/tools_manifest.py --check`
    - [x] la v1.1.0 è allineata su EarlRagnar78 (`behind_by` 0, dopo il merge e il via del coordinatore) · PR 38 di EarlRagnar78/Rumblingstone unita il 2026-12-06 05:08 UTC (370e7774); `git diff --name-only v1.1.0 370e7774` elenca solo file di `.github/`, che lassù restano suoi
    - [ ] su EarlRagnar78 ci sono il tag e la Release dell'ultima stable (oggi v1.1.2), creati dopo l'unione (prova: `git ls-remote --tags https://github.com/EarlRagnar78/Rumblingstone.git` elenca il tag e la Release esiste, vista con il token dell'App; il test `-k Pubblica` prova solo il codice). Il tag c'è: v1.1.2 = 4218016d, scritto dal ramo `workflow_run` il 7/12 (run 47717368241). La Release lassù non si legge da una sessione senza l'accesso al repo. La v1.1.0 non serve più: il job allinea l'ultima stable, e v1.1.0 e v1.1.1 lassù non esistono

- [ ] **R-139** Ogni richiesta nuova entra nel piano da sola: `piano_ripresa.py --colloca`
  - Padre: I · Ordine: 13 · Canale: unstable · Resp: `sviluppatore` · Dip: R-127 · Dal: 2026-12-02 · Fonte: Jfs 2/12 (13:42) · Budget: 50 · Milestone: continuo
  - Chiusura: `--colloca "<testo>"` confronta il testo con titoli e Chiusure dei nodi (due modi: il base in sola stdlib, BM25 e Complement Naive Bayes, e il completo con le librerie standard, scikit-learn, bm25s, MAPIE e due embedding, in canale unstable; il completo ripiega sul base e lo dichiara) e risponde con il padre consigliato, il tipo (foglia sotto un nodo, ramo nuovo sotto un'ondata, espansione di un nodo) e un punteggio di fiducia. Sopra la soglia di scrittura (0,60 nel modo base) l'hook all'avvio del thread aggiunge il nodo, che non è committato e si annulla con `git checkout`; fra 0,44 e 0,60 suggerisce soltanto; sotto 0,44 una card propone le prime tre posizioni con la consigliata. Le soglie si fissano sulle misure, non a occhio.
  - Misura: `python3 -m pytest scripts/tests/test_piano_ripresa.py -q -k colloca` passa su un corpus di prova fatto con le richieste del 2/12; la percentuale di collocazioni accettate senza correzioni è scritta nel riepilogo del lunedì.
  - Stato 2026-12-10: aperto. `--colloca`, `--colloca-misura`, `--colloca-modo`, `--serie` e `--solo-dal` sono in `scripts/piano_ripresa.py`, il modo completo in `scripts/colloca_ml.py`; test `Colloca`, `CollocaModi`, `CollocaBm25s`, `CollocaMapie`, `CollocaCompleto`. Dopo la prima versione (solo BM25, soglia 0,80: 99 giuste su 170, 59 automatici, 49 giusti) Jfs ha chiesto tecniche della comunità e poi, a banco chiuso, se la versione con le librerie e la combinazione migliore trovata faceva salire i numeri. Ora i modi sono due. **Base**: BM25 e Complement Naive Bayes in stdlib, media dei due punteggi, soglia 0,44, Platt a 6,7 e b −2,5, q conforme 0,94. **Completo (S10)**: media a pesi uguali di dieci voti, Complement NB su parole e su caratteri, kNN con BM25 (bm25s), kNN a n-grammi, LinearSVC su parole e su caratteri, regressione logistica sulle parole, regressione logistica e kNN su multilingual-e5-small, kNN su MiniLM; soglia 0,36, Platt a 8,0 e b −2,6, q 0,86; con `--colloca-modo auto` (default) parte se librerie e modelli ci sono e altrimenti ripiega sul base scrivendo il motivo in `ripiego`; forzato senza il necessario esce 2. Misura leave-one-out sui 170 nodi, serie titolo: ondata giusta 100 (59%) col base e 111 (65%) col completo contro il 36% di «sempre I»; AURC 0,774 contro 0,830, differenza +0,055 con IC95 [+0,020; +0,093], 16 giuste guadagnate e 5 perse (p = 0,027); validazione incrociata, copertura fuori campione a precisione 0,80: 43% contro 60%; automatici 71 (42%, 58 giusti) contro 101 (59%, 82 giusti); calibrazione 0,150 → 0,039 contro 0,224 → 0,033; conformale all'80%: copertura 81% e 80%, 2,11 contro 1,84 ondate; dubbie 58% contro 41%. Serie prime 15 parole della Chiusura: AURC 0,766 contro 0,775, differenza +0,009 con IC95 [−0,026; +0,044], non credibile; con la soglia dei titoli la precisione sopra soglia è il 73%, la validazione incrociata sceglie 0,46 e copre il 34%, meno del base: la soglia non si trasferisce. Strati in più sul completo (combinazione base con peso 2 o 3, i cinque voti scartati uno per volta e insieme): nessun guadagno, AURC fra 0,818 e 0,831 sui titoli contro 0,830; Platt e conformale non cambiano l'ordine, cambiano la calibrazione (0,224 → 0,038). Selezione avanti e indietro annidata scartata (instabile). Costo del completo: circa 30 s a richiesta contro 0,13 s, circa 220 MB di wheel e 941 MB di modelli. Il completo è in canale unstable (ADR-0099): per testing servono la misura su richieste vere e l'ok del DM. Documentazione: [ADR-0180](adr/ADR-0180-la-collocazione-delle-richieste-e-la-media-di-dieci-voti-standard-con-il-modo-base-come-ripiego.md), `docs/explanation/COLLOCAZIONE-DELLE-RICHIESTE-PERCHE.md`, `docs/how-to/GUIDA-MISURA-COLLOCA.md`, `docs/reference/RIFERIMENTO-PIANO-DI-RIPRESA.md`; cifre in `plans/esperimenti/colloca-adozione-2026-12-10/MISURE-modo-completo.md`. Limiti: il corpus è il piano stesso, non richieste vere con l'ondata decisa a mano; soglie e costanti sono scelte sulla stessa misura che le valuta; l'ondata `Padre` è un'etichetta tematica rumorosa; i confini del tipo (espansione da 0,30, ramo nuovo sotto 0,10) non sono misurati, per nessuno dei due modi; sui 58 nodi del 2/12 il modo base non batte «sempre I» (66% contro 67%). Seguito del 10/12 (commit ddc73778): l'hook `--hook-prompt` su `UserPromptSubmit` (`.claude/settings.json`), `--colloca-card`, il registro `plans/colloca-esiti.jsonl` con `--colloca-esito`, `--colloca-esiti` e `--colloca-registra`, e la riga «Collocazioni automatiche (R-139)» nel job `lunedi` di `piano.yml`. **Card di Jfs risolta** (cmsg_019sykApdKEBBe8D8NJyiFEG7YYzJN7ekx8fcfW16EZ9gw, 10/12): «fai tutte le prove e poi modifica se riesce a individuare decentemente invece di suggerire»; il coordinatore l'ha letta così: sopra la soglia dell'80% di precisione l'hook colloca da solo, sotto resta il suggerimento con la card. Ora `HOOK_COLLOCA_AZIONE` vale `soglia` (predefinito; restano `suggerisce` e `spento`; `COLLOCA_HOOK=suggerisce` per tornare indietro). **Due soglie** nel modo base: 0,44 suggerisce (precisione fuori campione 78%, non arriva all'80%) e 0,60 scrive (`SOGLIA_COLLOCA_SCRIVI`, bersaglio della validazione incrociata 0,90): precisione fuori campione 85% sui titoli (IC95 [0,73; 0,95]) e 87% sulle prime quindici parole della Chiusura (IC95 [0,76; 0,96]), copertura 20-22%; la serie nuova `--serie fonte` (la richiesta com'è scritta nel campo Fonte, 84 nodi) dà 8 giuste su 8 a 0,60, IC95 [0,68; 1,00]. Il modo completo non scrive e resta fuori dall'hook. **La precisione di almeno 0,80 non è dimostrata**: il limite inferiore dell'IC95 sta sotto 0,80 in tutte e tre le serie, la stima puntuale la supera. Il predefinito «soglia» resta perché la stima puntuale è sopra l'80% e la scrittura si annulla. Condizioni di scrittura, tutte insieme: prima richiesta del thread (marcatore per `session_id`; senza, l'hook non fa niente), nessuna citazione né dichiarazione «Nodo:», fiducia da 0,60 in su, richiesta non simile a un nodo che c'è (tipo «espansione»: lì il thread prende quel nodo), piano in git senza modifiche non committate, stessa richiesta non già collocata oggi, e `controlla` senza errori nuovi dopo la scrittura; se una cade, ripristino byte per byte e ripiego sul suggerimento. Il nodo scritto è `[ ]`, Padre l'ondata, Resp «thread (da assegnare)», Milestone `da-collocare`, `Collocato-da: hook C-…`, Chiusura e Misura «da scrivere dal thread», senza Visto, Budget né Thread; il registro lo segna con l'azione `scritto`. Annullare: `git checkout -- plans/PIANO-RIPRESA-ORCHESTRATA.md`, o `git revert` se è già committato. Misura leave-one-out sui 170 nodi, modo base: il solo suggerimento da 0,44 dà 72 nodi (42%), 58 giusti (81%); sopra 0,60 sono 28 nodi (16%), 26 giusti (93%, IC95 [0,77; 0,98]) sui titoli e 25 (15%), 24 giusti (96%) sulla Chiusura15, cifre ottimistiche perché la soglia è scelta sugli stessi dati; i nodi che l'hook scriverebbe (sopra 0,60 senza «espansione») sono 18 (11%), 16 giusti (89%, IC95 [0,67; 0,97]) sui titoli, 2 scritti sotto l'ondata sbagliata, e 20 (12%), 20 giusti (100%, [0,84; 1,00]) sulla Chiusura15. In pratica l'hook scrive circa una richiesta su dieci e circa una scrittura su dieci o venti sbaglia ondata; tempo reale 0,11-0,14 s. Test `CollocaHookSoglia` (20) e `CollocaMisuraScrittura` (4). **Provato in Claude Code 2.1.341** (non autenticato: nessun modello risponde, ma gli hook partono): lo stdin reale di `UserPromptSubmit` porta sempre `session_id` e l'`additionalContext` compare nella trascrizione come allegato `hook_additional_context`. Non è visto che il modello lo USI. Limiti: il `.claude/settings.json` del repo non è letto dalla sessione headless; gli hook arrivano da `~/.claude/settings.json`, generato da `claude-progetto.sh` all'avvio del container, che va rigenerato dopo la modifica (vale anche per i thread nuovi finché la PR non è su main) e il cui difetto non è stato corretto qui, fuori perimetro; nei thread di progetto il primo messaggio arriva come riga `isMeta` (ADR-0153) e l'hook scatta sul primo messaggio digitato dopo; su richieste in linguaggio naturale a 0,60 scrive di rado (due prove: fiducia 0,39-0,41, nessuna scrittura); il corpus è il piano stesso; l'R-nnn libero non vede le PR aperte (la CI prende l'id doppio); il modo completo non è stato misurato a 0,60; nell'hook c'è solo il modo base, perché il completo (circa 30 s) supera il timeout; il registro si sporca nel checkout del thread e arriva su main solo se qualcuno lo committa (chi, da decidere), ed è vuoto; nessuno chiama ancora `--colloca-esito` da sé alla nascita del nodo, quindi la percentuale del lunedì dice «nessun esito ancora»; le probabilità delle opzioni non consigliate nella card sono stime non validate; i nomi propri scritti in chiaro nella richiesta breve del registro restano. Si torna indietro con `COLLOCA_HOOK=suggerisce` o con il revert della PR #789.
  - Seguito dell'11/12: l'hook non partiva nei thread già avviati. Causa: `claude-progetto.sh` copiava già `--hook-prompt`, ma `~/.claude/settings.json` si generava una sola volta all'avvio del container e non si riallineava mai (quello di questo container era del 10/12 alle 14:21, prima della #789, con il solo hook di instradamento). Ora `.claude/hooks/session-start.sh` lo rilancia in un container remoto se `~/.claude/.generato-da-rumblingstone` c'è (`RS_SALTA_SKILL=1`; il rilancio conserva le copie annidate delle skill già spente e non riscrive un file uguale), con effetto dalla sessione successiva. Prova con `claude -p --output-format stream-json --verbose --include-hook-events` da `/home/user` (binario non autenticato, gli hook partono): con la configurazione vecchia parte il solo hook di instradamento, con la rigenerata parte anche `--hook-prompt` con `additionalContext` nel `hook_response` (exit 0); quattro casi: piano pulito, fiducia 0,62, scrive il nodo con `Collocato-da` e la riga `scritto`; piano sporco, non scrive e suggerisce (84%); fiducia 0,42, «collocazione dubbia» e card; richiesta breve, muto. Chi committa `plans/colloca-esiti.jsonl`: il thread che ha ricevuto la collocazione, nella sua PR insieme al nodo; `.gitattributes` gli dà `merge=union` (prova di fusione in un repository temporaneo, senza conflitti); `--check` esige la riga per ogni nodo `Collocato-da: hook C-…`. `--visto` registra da sé l'esito (la radice dei `Padre`); prova su copia: `--visto R-253` registra l'ondata I e `--colloca-esiti` dà 100%. Test: 206 passati, 7 saltati, 15 nuovi. Limiti: il SessionStart non è provabile in `claude -p`, provato lanciando lo script a mano; il riallineamento vale dalla sessione dopo e non è visto se Claude Code chieda una revisione degli hook; il pulsante di merge di GitHub potrebbe non rispettare `merge=union`; resta scoperto il caso suggerito o card senza nodo; non è visto che il modello usi l'`additionalContext`. Per i container avviati prima della PR, dalla cartella del repo: `git fetch origin main && git merge --no-edit origin/main && bash scripts/claude-progetto.sh`.
  - Criteri:
    - [x] `--colloca` nel modo base fonde BM25 e Complement Naive Bayes, e la soglia viene dalla validazione incrociata · `python3 -m pytest -q scripts/tests/test_piano_ripresa.py -k colloca`; `python3 scripts/piano_ripresa.py --colloca-misura` dà ondata giusta 59% contro base 36%, 42% automatici, 82% giusti
    - [x] `--colloca` dice la probabilità stimata (Platt) e le ondate possibili (insieme conformale), e la misura è rifacibile con un comando e una guida · `python3 scripts/piano_ripresa.py --colloca-misura` dà errore di calibrazione 0,039 e copertura conforme 81%; `docs/how-to/GUIDA-MISURA-COLLOCA.md`
    - [x] `--colloca` ha il modo completo (dieci voti con le librerie standard, canale unstable), con costanti proprie e ripiego dichiarato sul base · `python3 -m pytest -q scripts/tests/test_piano_ripresa.py -k colloca`; `python3 scripts/piano_ripresa.py --colloca-misura --colloca-modo completo` dà AURC 0,830 contro 0,774 del base, differenza +0,055 IC95 [+0,020; +0,093]; `docs/how-to/GUIDA-MISURA-COLLOCA.md`
    - [x] da 0,44 l'hook all'avvio del thread suggerisce ondata, tipo e prossimo id, una volta per thread; sotto soglia rimanda alla card · `python3 -m pytest -q scripts/tests/test_piano_ripresa.py -k CollocaHook`
    - [x] sopra 0,60 (modo base, senza «espansione», piano pulito, thread con `session_id`) l'hook scrive il nodo `[ ]` con `Collocato-da`, ripristina il piano se il controllo fallisce, e si annulla con `git checkout`; la precisione fuori campione è misurata con IC95 · `python3 -m pytest -q scripts/tests/test_piano_ripresa.py -k "CollocaHookSoglia or CollocaMisuraScrittura"`; `python3 scripts/piano_ripresa.py --colloca-misura --serie fonte --json`
    - [x] sotto la soglia `--colloca-card` dà il testo e il JSON della card con le prime tre posizioni e la consigliata; non posta niente · `python3 -m pytest -q scripts/tests/test_piano_ripresa.py -k CollocaCard`
    - [x] il registro `plans/colloca-esiti.jsonl` e `--colloca-esiti` calcolano la percentuale di collocazioni automatiche giuste e il job `lunedi` la stampa · `python3 -m pytest -q scripts/tests/test_piano_ripresa.py -k CollocaRegistro`; `grep -c "colloca-esiti" .github/workflows/piano.yml`
    - [x] l'hook parte in un Claude Code vero con `session_id` e `additionalContext` entra nella trascrizione · prova del 10/12 con Claude Code 2.1.341 non autenticato, `hook_additional_context` nella trascrizione
    - [x] `~/.claude/settings.json` si riallinea al repo a ogni avvio di sessione, così l'hook nuovo arriva ai thread già avviati; il rilancio conserva le skill già spente e non riscrive un file uguale · `python3 -m pytest -q scripts/tests/test_claude_progetto.py`; prova del 11/12 con `claude -p --include-hook-events`: configurazione vecchia, un hook; rigenerata, anche `--hook-prompt`
    - [x] chi committa il registro è deciso: il thread che riceve la collocazione, con il nodo; `--check` boccia un nodo `Collocato-da: hook C-…` senza la sua riga e il file si fonde per unione · `python3 -m pytest -q scripts/tests/test_piano_ripresa.py -k CollocaRigaDelRegistro`; `.gitattributes`
    - [x] `--visto` registra da sé l'esito di un nodo scritto dall'hook, una volta sola e senza mai bloccare il Visto · `python3 -m pytest -q scripts/tests/test_piano_ripresa.py -k CollocaEsitoAlVisto`
    - [x] la correzione non rompe le skill spente né la build all'avvio: il rilancio con `RS_SALTA_SKILL=1` non le tocca · `python3 -m pytest -q scripts/tests/test_claude_progetto.py -k rilancio`
    - [ ] in un thread autenticato l'agente usa la collocazione dell'hook (il nodo scritto o il suggerimento) · il primo thread nuovo dopo l'unione mostra la riga «Collocazione automatica» e il nodo in `git diff`
    - [ ] il registro ha esiti veri: almeno 20 esiti noti, di nodi che l'hook ha scritto e il Visto ha chiuso · `python3 scripts/piano_ripresa.py --colloca-esiti` dà una percentuale con almeno 20 esiti noti
    - [x] Jfs risponde alla card sull'hook (suggerire o scrivere il nodo da sé) · risposta del 10/12, cmsg_019sykApdKEBBe8D8NJyiFEG7YYzJN7ekx8fcfW16EZ9gw

- [ ] **R-140** Il piano tiene conto dei thread del progetto, con `thread.tsv` confrontato dalla routine del lunedì
  - Padre: I · Ordine: 12 · Resp: coordinatore con `sviluppatore` · Dip: R-127 · Dal: 2026-12-02 · Fonte: Jfs 2/12 (12:51) · Budget: 40 · Milestone: continuo
  - Chiusura: ognuno dei dodici thread aperti ha un nodo e il campo `Thread:`: «Ridurre il consumo di contesto nei thread», «Preparare la sessione del 30 novembre», «Misurare e migliorare agenti, skill e automatismi», «Chiudere il piano PIATTAFORMA-DI-SVILUPPO», «Comporre le catene degli agenti per richieste miste», «Audit settimanale PR e decisioni», «Completare le regole senza omissioni», «Valutare Serena e Headroom per il contesto», «Rendere visibile il lavoro in corso», «Provare la trascrizione locale della serata», «Scrivere lo script FLUX per il 4050», «Riscrivere i prompt senza opere protette». Il coordinatore esporta `thread.tsv` (titolo, stato, ultimo movimento) in `/mnt/project-files/`; il lunedì `--thread` lo confronta con il piano e scrive nelle eccezioni i thread senza nodo, i nodi `[~]` senza thread aperto, le sovrapposizioni e il messaggio di rientro. Il thread non scrive agli altri thread: la proposta di chiudere, fondere o riprendere va al coordinatore, che decide l'ordine. Sovrapposizioni note da verificare: contesto, Serena e Headroom; piattaforma, canali e catene.
  - Misura: `python3 scripts/piano_ripresa.py --thread /mnt/project-files/thread.tsv --check` esce 0 e non elenca thread senza nodo.
  - Misura del primo seguito: i thread fermi di qualunque età (Jfs 5/12 19:00, con R-070). `scripts/sveglia_coordinatore.py` accetta più file `--threads` e li unisce; un thread chiudibile che dichiara lavoro («Resta:» non vuota, «Stato:» che prosegue, un impegno detto o il registro stato-compito) riceve `prosegui` e non `risolvi`; una card senza risposta o una PR attesa e non unita fermano la chiusura; una PR attesa e unita, o un nodo con tutte le Dip chiuse, dà `sbloccato`; un thread failed o stopped senza limite d'uso, fermo da più di `ripresa_senza_limite_ore`, riceve `riprendi`; ogni thread fermo da più di `fermo_da_ore` senza un gesto dà `fermo_da`, e l'esito ha il censimento `fermi` con il nodo e da dove viene (campo Thread, riga «Nodo:», titolo della PR). Date le letture, un thread chiudibile senza la sua dà `manca`. `python3 -m pytest -q scripts/tests/test_sveglia_coordinatore.py` passa; sul giro delle 18:50 del 5/12 main dà 5 `risolvi`, 0 `riprendi`, 0 `fermo_da`; la versione nuova con le letture dei cinque chiudibili dà 2 `risolvi`, 2 `prosegui`, 2 `riprendi`, 4 `fermo_da` e un censimento di 19 thread. Limite: senza `--letture` il lavoro dichiarato si vede solo dal registro, e il giro oggi non le passa.
  - Misura del secondo seguito: i thread senza nodo e le voci di coda (giro delle 05:30 del 6/12). La coda si legge per forma slug anche quando il file porta il titolo per esteso, dalla riga «Origine: thread «Titolo»» (solo un titolo esatto fra « ») e dai nodi dichiarati nel file («Nodo: R-nnn», «(nodo R-nnn)»); è l'ultima fonte di nodo dopo il campo Thread, la riga «Nodo:» e il titolo della PR, e non cambia la prova di `risolvi`. Con `--piano` l'esito ha `senza_nodo`: ogni thread non risolto senza nodo con il nodo più somigliante e il punteggio (coseno sulle parole, soglia `soglia_proposta_nodo` 0,45), o «proporre un nodo nuovo con una PR sul piano»; non scrive nel piano. `--check-nodi FILE` esce 1 se un thread è senza nodo negli ultimi due giri del registro (esce 0 senza storia); il codice d'uscita della sveglia resta 0/1/2. Sul giro delle 05:30 del 6/12, con copie dei dati: thread non risolti senza nodo 16 prima, 13 dopo; `manca` 8 prima, 5 dopo; `risolvi` 4 prima, 7 dopo; 4 proposte di nodo esistente da verificare (R-147, R-177, R-015, R-051) e 9 «nodo nuovo»; test 186 prima, 216 dopo. Dopo la verifica (Origine valida solo se comincia con `thread «…»`, file col nome esatto che vince, `ora` vuota rifiutata, giri senza il campo saltati), sul giro delle 05:53: 16 thread senza nodo, 2 proposte di nodo esistente (R-015, R-051) e 14 «nodo nuovo»; i tre thread in meno della misura delle 05:30 venivano da righe Origine che citavano un altro thread; test 225. I 16 restano da collegare a mano: la sveglia non inventa nodi.
  - Misura del terzo seguito: la sveglia segnava «eseguita» senza provarla. Sul registro reale `/mnt/project-files/consumi/giri.jsonl`, 248 giri dal 4 al 9/12, 1.082 azioni `risolvi` sono state trovate con la stessa chiave fino a 143 volte; `python3 scripts/sveglia_coordinatore.py --misura /mnt/project-files/consumi/giri.jsonl` dà il 96% delle azioni trovate ripetuta dal giro prima (97 su 107 il 4/12, 668 su 697 il 6/12, 331 su 345 il 9/12), 0 segnate con prova, 0 nodi avviati e 264 thread senza nodo per giro il 9/12. Il passo e (ADR-0178) aggiunge `avvia`, `visto`, `collega` e `non_provata`, e `--eseguite` vuole `CHIAVE=PROVA`; il «dopo» si misura dai giri futuri con lo stesso comando.
  - Misura del quarto seguito: i numeri di nodo già presi (coordinatore, 9/12 17:37). `collega` proponeva come «nodo nuovo» numeri già usati: la copia del piano in `/mnt/project-files/consumi/repo/` arrivava a R-182 mentre main era a R-184, e i numeri dichiarati nei corpi delle PR aperte («Nodo: R-nnn» da solo su una riga) non contavano. Ora `rami_git.py` legge quella riga nel corpo (campo `nodi`) e con `--copia DIR` ricopia piano master e memoria storica del checkout a ogni giro; `azioni_collega` esclude i numeri del piano, dei titoli e dei corpi delle PR aperte, e non propone un nodo a una PR che lo dichiara già nel corpo. Sul caso di prova (piano fino a R-207, PR 40 «R-209: piano», PR 41 con «Nodo: R-208» nel corpo) prima dava `{c2: R-208, 41: R-209}`, due numeri presi, dopo `{c2: R-210}`. Una verifica indipendente ha trovato che il thread con la PR già aperta su un numero si vedeva proporre il successivo: ora quel numero resta prenotato finché la PR non è unita (R-208 resta R-208, prima diventava R-209).
  - Misura del quinto seguito: il controllo vedeva solo il campo `Thread:` su main. Il 10/12, su 22 thread non risolti, il censimento (/mnt/project-files/consumi/CENSIMENTO-THREAD-FERMI.md) trova 18 nodi su main (4 con `Thread:`) e 4 nodi solo in PR aperte (R-228, R-232, R-234..R-241, R-172): `--thread --check` ne dava 18 senza nodo, la sveglia senza `--git` 11. Un solo PR non può scrivere `Thread:` su nodi diversi dal proprio (`diff_nodo`, regola 10): il campo lo scrive ogni thread nella PR del suo nodo. `--thread-fonti FILE` (uscita JSON della sveglia con `--git`, o `{titolo: fonte}`) conta come agganciato un thread con il nodo nel corpo di una PR aperta o nella coda; senza il file il comportamento non cambia. `python3 -m pytest -q scripts/tests/test_piano_ripresa.py -k thread_fonti` passa.
  - Criteri:
    - [x] la sveglia riprende i thread fermi di qualunque età e non risolve chi dichiara lavoro · `python3 -m pytest -q scripts/tests/test_sveglia_coordinatore.py`
    - [x] un thread senza nodo in due giri di fila è un errore, uno che trova il nodo o è risolto no · `python3 -m pytest -q scripts/tests/test_sveglia_coordinatore.py -k "SenzaNodo or CodaDelThread"`
    - [ ] ogni thread aperto ha un nodo · `python3 scripts/piano_ripresa.py --thread /mnt/project-files/thread.tsv --check`
    - [x] il controllo conta anche i nodi dichiarati nelle PR aperte e nella coda · `python3 -m pytest -q scripts/tests/test_piano_ripresa.py -k thread_fonti`
    - [ ] la sveglia avvia i nodi pronti e non accetta un'azione senza prova · `python3 -m pytest -q scripts/tests/test_sveglia_coordinatore.py -k "PassoE or ProveDelleAzioni"`
    - [x] la sveglia non propone un numero di nodo già preso da una PR aperta · `python3 -m pytest -q scripts/tests/test_sveglia_coordinatore.py -k numero_preso`

- [ ] **R-141** Che cosa succede al grafo quando un nodo si chiude: propagazione, sblocco, avvio, retrospettiva, e card nei casi dubbi
  - Padre: I · Ordine: 21 · Canale: unstable · Resp: `sviluppatore` con `autore-documenti` · Dip: R-127, R-139 · Dal: 2026-12-02 · Fonte: Jfs 2/12 (13:51) · Budget: 60 · Milestone: continuo
  - Chiusura: dopo il Visto di un nodo il job `visto` e la routine del lunedì fanno sei cose, tutte idempotenti e reversibili. (1) Propagazione: un padre si chiude da solo, con Visto proprio, quando tutti i figli sono `[x]` con prova, e la regola risale fino alla milestone. (2) Sblocco: i nodi che dipendevano dal chiuso risultano pronti in `--ordine`. (3) Avvio: `--ordine` indica il prossimo nodo e il coordinatore lo riceve dal riepilogo o dalle eccezioni. (4) Cruscotto e README si rigenerano. (5) Retrospettiva: per ogni nodo chiuso si scrivono token stimati (Budget) contro reali, durata e rientri in un file dati etichettato; quei dati ricalibrano i Budget e la soglia di `--colloca`, con un insieme di validazione tenuto separato, nessuna perdita fra addestramento e prova e la metrica tracciata nel tempo. (6) Dubbi: con prova debole (solo un commit, nessun comando di Misura eseguito), figli chiusi in parte o misura peggiorata non si chiude niente da soli, e si apre una card con la soluzione consigliata. Un nodo chiuso colpito da una regressione si riapre con il motivo scritto.
  - Misura: `python3 -m pytest scripts/tests/test_piano_ripresa.py -q -k chiusura_nodo` passa; la retrospettiva mensile (`--misura-mensile`) stampa errore medio del Budget e tasso di card aperte per dubbio.

- [x] **R-142** I Visti escono uno alla volta e in ordine di dipendenza, e il blocco del README lo scrive un solo job
  - Padre: I · Ordine: 5 · Canale: unstable · Resp: `sviluppatore` con `autore-documenti` · Dip: — · Dal: 2026-12-02 · Fonte: Jfs 2/12 (15:19) e coordinatore (15:21) · Budget: 40 · Milestone: continuo · Visto: #788 · 913f98e2 · 2026-12-10 · azione piano
  - Chiusura: (1) `--visto` esce 3 e non scrive niente se una dipendenza del nodo non è `[x]`; il job `visto` lo tratta come attesa, non come errore, e riparte al merge del Visto che sblocca. (2) Una sola PR `piano/visto-*` aperta alla volta (concurrency `piano-visto`). (3) Il blocco `piano:inizio`/`piano:fine` del README lo riscrive solo il job `readme` su push a main, con una PR a ramo fisso `piano/readme` e auto-merge, nel modo in cui il gestore degli ADR prenotati assegna il numero; `--check-readme` esce dalle PR e resta come misura dello stato di main. Il job `controlli` non lo chiede più. Limite dichiarato: il job `visto` guarda le ultime 30 PR unite, e una PR con «Chiude: sì» fuori da quella finestra va aperta a mano.
  - Misura: `python3 -m pytest scripts/tests/test_piano_ripresa.py -q -k fuori_ordine` passa; dopo il merge la prima corsa su main di `readme` e di `visto` è verde (da leggere con `gh api repos/gsamuele78/RumblingStone/actions/workflows/piano.yml/runs?event=push`).
  - Criteri:
    - [x] `--visto` esce 3 e non scrive se una dipendenza non è `[x]` · `python3 -m pytest -q scripts/tests/test_piano_ripresa.py -k fuori_ordine`
    - [x] il job `visto` tratta l'uscita 3 come attesa, non come errore · `grep -q 'in attesa di una dipendenza' .github/workflows/piano.yml`
    - [x] una sola PR `piano/visto-*` alla volta (concurrency `piano-visto`) · `grep -q 'group: piano-visto' .github/workflows/piano.yml`
    - [x] il blocco del README lo scrive solo il job `readme`, con PR a ramo fisso `piano/readme` · `grep -q 'ramo="piano/readme"' .github/workflows/piano.yml`
    - [x] nessun job di CI chiede più `--check-readme` · `! grep -rq -e '--check-readme' .github/workflows`
    - [x] la PR del README entra con auto-merge · `grep -q 'gh pr merge .* --auto' .github/workflows/piano.yml`

- [x] **R-257** Il job dei Visti calcola lo Stato con le dipendenze e non lo inventa
  - Padre: I · Resp: `sviluppatore` con `autore-documenti` · Dip: R-142 · Dal: 2026-12-11 · Fonte: nota del coordinatore dell'11/12 19:18 (Visto di R-255, #854) · Budget: 10 · Milestone: continuo · Visto: #858 · e2960aff · 2026-12-11 · azione piano
  - Chiusura: il job `visto` di `piano.yml` calcolava la percentuale con `calcola --esegui` senza aver installato `requirements-dev.txt`: i criteri che lanciano pytest risultavano falliti e la PR #854 usciva con «0% (0/1 criteri; falliti)» pur con il criterio vero. Ora il job installa le dipendenze (e bats) una volta, solo quando scrive un Visto, e il blocco Stato lo stampa `stato_compito.py dichiara`, con le quattro righe. Se non si calcola, il corpo porta «Stato: da calcolare» e il controllo del corpo fallisce: il ripiego «100% (criteri chiusi dal Visto)» non esiste più.
  - Misura: sul Visto di R-255 (#854) il blocco calcolato in locale è «100% (1/1 criteri)» contro «0% (0/1)» dell'azione; la prova vera è il primo Visto uscito dopo il merge, da leggere con `gh api repos/gsamuele78/RumblingStone/pulls?state=open`.
  - Criteri:
    - [x] il job installa le dipendenze prima di calcolare e non ha il ripiego inventato · `python3 -m pytest -q scripts/tests/test_piano_ripresa.py -k visto`

- [ ] **R-143** Il piano non dà falsi allarmi, i cron sono due, il riepilogo ha una casa e le scelte di Jfs sono su card
  - Padre: I · Ordine: 6 · Canale: unstable · Resp: `sviluppatore` con `autore-documenti` · Dip: R-142 · Dal: 2026-12-02 · Fonte: Jfs 2/12 (15:28, 15:59) e coordinatore (15:29) · Budget: 50 · Milestone: continuo
  - Chiusura: (1) «Piano contro git» legge il trailer «Nodo:» e «Chiude:» e non il testo: segnala solo un «Chiude: sì» senza `[x]`. (2) `--rientro` propone il Visto di un nodo con PR entrata, se il criterio è soddisfatto. (3) Un nodo `[ ]` senza dipendenza dal canale di sotto non è candidato: il motivo lo dice. (4) I gradini di un canale non contano come duplicati. (5) `create-github-app-token` usa `client-id` (variabile `PIANO_APP_CLIENT_ID`, ripiego su `PIANO_APP_ID`, non provato). (6) La riconciliazione gira il lunedì alle 06:30 UTC e la promozione ogni giorno alle 05:00 UTC; scrivono nella issue «Stato del piano» con `GITHUB_TOKEN`; la riconciliazione fallisce se main è fermo da più di 45 giorni (GitHub spegne i cron a 60). (7) I 21 nodi che attendono Jfs hanno una card, in quattro gruppi. Resta fuori il lancio a mano di Jfs, che si chiede dopo il merge.
  - Misura: `python3 -m pytest scripts/tests/test_piano_ripresa.py -q` passa; `python3 scripts/piano_ripresa.py --ricostruisci` non segnala R-128, R-133, R-136, R-138, R-142; dopo il merge un lancio a mano di Piano scrive due commenti nella issue «Stato del piano».

- [x] **R-145** L'hook del Nodo legge la riga anche con il rientro e nei messaggi relay del coordinatore
  - Padre: I · Resp: `sviluppatore` con `autore-documenti` · Dip: R-100 · Dal: 2026-12-03 · Fonte: coordinatore 3/12 05:46 · Budget: 20 · Visto: #580 · f2cbc0b7 · 2026-12-03 · azione piano · Milestone: continuo
  - Chiusura: correzione del difetto di R-100. `RE_NODO` in `scripts/piano_ripresa.py` accetta spazi e tabulazioni prima di «Nodo:» (`^[ \t]*Nodo:`), e così l'hook delle istruzioni riconosce la riga quando il coordinatore la manda dentro un messaggio relay, rientrata sotto un tag `<note>`. Prima la riga rientrata non contava e il cancello rifiutava un thread che la riga ce l'aveva. Limite: il rilevatore è uno solo, quindi anche la CI sul corpo della PR accetta una riga «Nodo:» rientrata; un esempio rientrato dentro un blocco di codice conterebbe come dichiarazione.
  - Misura: `python3 -m pytest scripts/tests/test_piano_ripresa.py scripts/tests/test_instradamento_agenti.py -q` passa, e un messaggio relay con «<note>\n      Nodo: R-059\n</note>» è riconosciuto.

- [ ] **R-153** L'ingresso al piano: `AGENTS.md`, `MEMORIA.md` e il CLAUDE.md dei thread dicono dove si riparte
  - Padre: I · Resp: `autore-documenti` con `custode-memoria` · Dip: R-127 · Dal: 2026-12-03 · Fonte: prova a freddo R-127 (coordinatore nuovo, lacuna 1), coordinatore 3/12 12:58 · Budget: 20 · Milestone: continuo
  - Chiusura: chi riparte con solo il repo arriva al piano da tre porte. `AGENTS.md` (e le regole `rs-nucleo.md` che ne derivano) ha un paragrafo accanto a `MEMORIA.md` che nomina il registro e i tre comandi `--rientro`, `--ordine`, `--stato`; il blocco «Come si riparte» di `MEMORIA.md` (scritto da `scripts/memoria.py`) li ha nel suo elenco di comandi; il CLAUDE.md corto che scrive `scripts/claude-progetto.sh` li nomina. Prima nessuno dei tre li citava. Limite: la sezione «In corso» di `MEMORIA.md` viene da `STATO-E-ORDINE §0` e resta com'è: la rimette in pari il thread dell'audit, non questo nodo.
  - Misura: `python3 scripts/memoria.py --check`, `python3 scripts/regole_claude.py --check` e `python3 -m pytest scripts/tests/test_piano_ripresa.py -q` passano; `grep -c piano_ripresa AGENTS.md MEMORIA.md scripts/claude-progetto.sh` dà tre numeri sopra zero (oggi 0 per `AGENTS.md`).

- [ ] **R-180** `--rientro` dice da dove si riparte
  - Padre: I · Resp: `sviluppatore` con `autore-documenti` · Dip: — · Dal: 2026-12-06 · Fonte: seconda prova a freddo R-127 (lacuna 10), coordinatore 6/12 00:19 · Budget: 20 · Milestone: continuo
  - Chiusura: la prima riga di `piano_ripresa.py --rientro` è «Si riparte da: R-nnn», il primo nodo di `--ordine`; se ha già una PR su main, la riga dice che serve il Visto e nomina il successivo. Poi vengono gli scostamenti, come oggi. Prima `--rientro` elencava solo scostamenti (il 6/12 18 righe di «Visto?») e un thread che lo leggeva da solo non sapeva da dove partire. Limite: i falsi allarmi dell'elenco restano a R-143.
  - Misura: `python3 -m pytest scripts/tests/test_piano_ripresa.py -q -k rientro_riparte` passa, e `python3 scripts/piano_ripresa.py --rientro | head -1` stampa «Si riparte da: R-» seguito da un id.
  - Criteri:
    - [ ] `--rientro` apre con «Si riparte da: R-nnn» · `python3 scripts/piano_ripresa.py --rientro | head -1 | grep -q 'Si riparte da: R-'`
    - [ ] il test del punto di ripartenza passa · `python3 -m pytest scripts/tests/test_piano_ripresa.py -q -k rientro_riparte`

- [ ] **R-149** Un solo job alla volta scrive nella issue «Stato del piano»: niente doppione
  - Padre: I · Resp: `sviluppatore` con `autore-documenti` · Dip: R-143 · Dal: 2026-12-03 · Fonte: coordinatore 3/12 08:29 · Budget: 20 · Milestone: continuo
  - Chiusura: i job `lunedi` e `promozioni` di `piano.yml` hanno lo stesso gruppo `concurrency: piano-issue` (senza annullare la corsa in coda), così `scripts/piano_issue.sh` li vede uno dopo l'altro: il secondo trova la issue che ha creato il primo. Prima, se partivano insieme (lancio a mano, o le due scadenze che coincidono il lunedì), nessuno la trovava e ne nascevano due: le #584 e #585. Limite: le due issue già nate non le tocca; chiuderne una resta a Jfs. Il gruppo mette in fila anche corse di workflow diversi, e GitHub tiene in coda una sola corsa in attesa per gruppo: con tre corse insieme la più vecchia in attesa viene annullata; qui i job sono due e il costo è un riepilogo che salta, non un doppione.
  - Misura: `python3 -m pytest scripts/tests/test_piano_ripresa.py -q` passa, compreso il test che i due job che chiamano `piano_issue.sh` hanno lo stesso gruppo; alla prossima corsa a mano di Piano la issue «Stato del piano» resta una.
- [ ] **R-151** La cronologia dell'ARC-09 fino all'assedio di Rethmar è una sola, con i cinque filoni e la Cisterna dentro l'assedio
  - Padre: B · Canale: unstable · Resp: `sincronizzatore-giocato`, `custode-canone`, `regolista`, `autore-prosa-gioco`, `lettore-a-freddo`, `autore-documenti` · Dip: — · Dal: 2026-12-03 · Fonte: Jfs 3/12 (08:27, 08:35, 08:37 e le quattro card) · Budget: 60 · Thread: Ricalcolare la cronologia fino all'assedio di Rethmar · Milestone: v1.5.0
  - Chiusura: (1) l'arrivo a Rethmar è al Day 42 e la Fase 1 al Day 43, con l'assedio in tre giorni locali, in tutti i file dell'arco 09 e in `campaign/state.yaml` (finestra PG 20-42), `state.md` rigenerato, Armate-CALCOLI, Armate-COMPOSIZIONE e P3-ARMATE-SYNC; (2) Torneo Day 30-32, Palio Day 34-38 col gruppo unito, rinforzi pieni se si parte entro il Day 38; (3) cinque filoni più una missione breve prima dell'assedio; (4) la Cisterna si gioca come fronte del Giorno d'assedio 2, con Hella viva; (5) l'orda ha +190 di loxo e centauri, con la rivolta ancora possibile; (6) le incoerenze elencate in ADR-0164 sono risolte o dichiarate. Questa PR fa i punti 1 (file senza #591), 2 e i rimandi; il resto segue dopo il merge della #591.
  - Misura: `python3 scripts/validate_docs.py` e `python3 scripts/piano_ripresa.py --check` escono 0; `grep -rn "Day 40+\|40+1\|40+2" campaign 00_* 09_*` non trova più la vecchia cronologia nei file toccati.
  - Criteri:
    - [x] L'assedio di Rethmar comincia al Day 43 nelle armate · `git grep -c "Day 43" -- "00_Red Hand Of Doom/Armate-CALCOLI-ESERCITI-DINAMICI.md"`
    - [x] Gli scenari di CALCOLI §6 ricalcolati sono nel QUICKSTART dell'arco 09 · `git grep -nE "7\.990|3\.220" -- campaign/DM-QUICKSTART-ARC09.md`
    - [x] La voce di memoria storica delle cifre delle armate c'è · `git grep -n "^### MS-0297" -- plans/MEMORIA-STORICA.md`
    - [ ] La coda del thread è valida · `python3 scripts/memoria_coda.py /mnt/project-files/memoria-storica-coda --thread "Ricalcolare la cronologia fino all'assedio di Rethmar"`

- [ ] **R-242** Gli scenari di Rethmar in `campaign/state.yaml` e `state.md` sono quelli ricalcolati di CALCOLI §6
  - Padre: B · Canale: unstable · Resp: `sincronizzatore-giocato`, `custode-canone`, `autore-documenti` · Dip: R-151 · Dal: 2026-12-10 · Fonte: Jfs 10/12 (card state.yaml, «Sì, orda e difensori dal CALCOLI»), coordinatore 10/12 17:21 · Budget: 20 · Milestone: continuo
  - Chiusura: `scenari_rethmar` di `state.yaml` ha le cinque righe con orda, difensori e rapporto di CALCOLI §6 (base 8.390, ADR-0118); `state.md` è rigenerato da `render_state.py` e le due frasi di prosa del §2.3-2.4 dicono gli stessi numeri. `campaign/DM-DOSSIER.hb.md` è generato e non si tocca a mano: va rigenerato, e se non è stato rigenerato lo dice la PR.
  - Misura: `python3 scripts/render_state.py --check` esce 0; `git grep -nE "12,700|4\.5:1" -- campaign/state.md campaign/state.yaml` non trova nulla; `python3 scripts/piano_ripresa.py --check` esce 0.
  - Criteri:
    - [x] Le cinque righe di `scenari_rethmar` hanno le cifre ricalcolate · `git grep -nE "9,790|7,590" -- campaign/state.yaml`
    - [x] La prosa di `state.md` non cita più 12,700 né 4.5:1 · `! git grep -qE "12,700|4\.5:1" -- campaign/state.md`
    - [x] Il dossier del DM è rigenerato · `! git grep -qE "12,700|12\.700" -- campaign/DM-DOSSIER.hb.md`

- [ ] **R-243** Il riallineo del README non scavalca le PR del piano in auto-merge
  - Padre: I · Canale: unstable · Resp: `piattaforma`, `sviluppatore`, `verificatore`, `autore-documenti` · Dip: R-142 · Dal: 2026-12-10 · Fonte: coordinatore 10/12 20:54 e 20:56 (via alla proposta consigliata, tipo CI/workflow), ADR-0183 · Budget: 20 · Milestone: continuo
  - Chiusura: il job «readme» di `piano.yml` non apre né rimette in auto-merge la PR `piano/readme` mentre una PR non bozza è in auto-merge (`piano_corse.py --coda-readme` esce 3), e `piano-readme-cede.yml` toglie l'auto-merge al riallineo aperto quando un'altra PR lo attiva. Misura di partenza (`--misura-readme --ore 30`, 9-10/12): 20 riallinei uniti, 424 minuti dall'apertura al merge (mediana 17), 16 PR in coda rese behind o dirty, tutte entrate in coda dopo l'apertura del riallineo. Limite: con PR che entrano in coda di continuo il blocco resta indietro finché la coda non si ferma per una ventina di minuti; se una PR in coda si chiude senza merge il blocco aspetta il merge seguente.
  - Misura: `python3 scripts/piano_corse.py --misura-readme --ore 24`, letta 24 ore dopo il merge. Prima lettura (11/12 sera, main 84920a830): 0 PR colpite, 15 riallinei su 50 altri merge (il 10/12, giorno solare: 15 su 45), diff a coda vuota non valutabile perché la coda non si è mai fermata. Il secondo criterio non passa: correzione dell'11/12 in ADR-0183 (cron ogni tre ore, quiete di 20 minuti); si rimisura a 24 ore dal suo ingresso.
  - Criteri:
    - [x] Il job «readme» aspetta la coda e il workflow `piano-readme-cede.yml` esiste · `grep -q -- "--coda-readme" .github/workflows/piano.yml && test -f .github/workflows/piano-readme-cede.yml`
    - [x] I test della coda e della misura passano · `python3 -m pytest -q scripts/tests/test_piano_corse.py -k Readme`
    - [ ] Nelle 24 ore dopo il merge nessuna PR in auto-merge è resa behind o dirty da un riallineo: `--misura-readme --ore 24` dà 0 PR colpite
    - [ ] Nelle 24 ore dopo il merge i riallinei uniti sono meno dei 14 del 10/12, a parità di merge del piano
    - [ ] A coda vuota, dopo un ciclo del job, `piano_ripresa.py --aggiorna-readme` su main non lascia diff

- [x] **R-244** Regole complete: gli stivali di velocità e i requisiti dei prestigi che il verificatore non legge, con i dati SRD
  - Padre: D · Canale: unstable · Resp: `regolista`, `integratore-dm`, `autore-documenti` · Dip: R-218, R-220 · Dal: 2026-12-11 · Fonte: coordinatore 11/12 01:10, richiesta di Jfs del 10/12 («finiamo prima i non verificabili») · Budget: 20 · Milestone: v1.3.0 · Visto: #830 · 88415fd8 · 2026-12-11 · azione piano
  - Chiusura: `_velocita_di_una_scheda` conosce gli stivali che aggiungono 3 m (falcata e balzo) e i requisiti dei prestigi con speciali e gradi sono letti dai dati SRD con la fonte dichiarata, senza eccezioni. Contesto: Emissario e Ushgar restano non verificabili per gli stivali; i prestigi non verificabili sono 10 (speciali 6, gradi 4). Se un numero della scheda sta sopra la regola, la scheda si rifà a build legale, non si dichiara un'eccezione.
  - Misura: `verifica_scheda.py Bestiario --json` contro main: i non verificabili `numero.velocita` e `prestigio.*` scendono dai conti di oggi, 0 violazioni prima e dopo; numeri nuovi nella PR.
  - Criteri:
    - [x] gli stivali di falcata e di balzo sono letti dal verificatore · `python3 -m pytest -q scripts/tests/test_ca_velocita.py`
    - [x] i requisiti dei prestigi con speciali sono letti o dichiarati dalla scheda · `python3 -m pytest -q scripts/tests/test_prestigio.py -k speciali`
    - [x] nessuna scheda del Bestiario ha i gradi di un prestigio non verificabili · `python3 -m pytest -q scripts/tests/test_prestigio.py -k GradiDeiPrestigi`

- [ ] **R-245** Regole complete: razze, creature base, modelli e classi PG+PNG fuori dai dati del grado di sfida
  - Padre: D · Canale: unstable · Resp: `regolista`, `integratore-dm`, `autore-documenti` · Dip: R-218, R-220 · Dal: 2026-12-11 · Fonte: coordinatore 11/12 01:10, esito del lotto D (36 schede con il GS non ricostruibile) · Budget: 40 · Milestone: v1.3.0
  - Chiusura: entrano nei dati solo numeri SRD con la fonte, niente eccezioni, in tre blocchi con una PR ciascuno, nell'ordine di resa: (1) razze e creature base fuori dati (githyanki, orog, gigante, lucertola del tuono, ariete di Moradin, myconid, wyrmlord, tiamat warpriest, bruto deforme e simili, 15 schede); (2) modelli e avanzamenti (ghost, graft, augmented, avanzato, in sella, flind, loxo, 11 schede); (3) classi da PG e da PNG insieme (2 schede). Poi le 10 schede senza composizione dei dadi vita si chiudono scrivendola, appena il motore la legge.
  - Misura: `verifica_scheda.py Bestiario --json` contro main: i non verificabili `numero.gs` scendono dal 37 di oggi (11/12); 0 violazioni prima e dopo; per ogni blocco il numero nuovo è scritto nella PR.
  - Criteri:
    - [ ] i dati delle razze e delle creature base del blocco 1 esistono e un test li legge · `python3 -m pytest -q scripts/tests/test_gs_razze.py`
    - [x] i modelli e gli avanzamenti del blocco 2 sono giudicati · `python3 -m pytest -q scripts/tests/test_gs_modelli.py`
    - [ ] le classi PG+PNG del blocco 3 sono sommate secondo la fonte · `python3 -m pytest -q scripts/tests/test_gs_classi_miste.py`

- [x] **R-246** La riga della CA legge gli scudi PF1e, che il PRD scrive con la virgola
  - Padre: D · Resp: thread di rilascio con `regolista` e `integratore-dm` · Dip: R-223 · Dal: 2026-12-11 · Fonte: ADR-0126; coordinatore 11/12 01:59 (difetto del lettore) · Milestone: v1.2.0 · Visto: #815 · 80f473b7 · 2026-12-16 · claude
  - Chiusura: `classe_armatura.tabelle('pf1e')` legge la tabella degli scudi PF1e (dict con `ca` e `des_max`) e i nomi nelle tre forme della scheda: «shield, heavy steel», «heavy steel shield», «scudo pesante di acciaio»; «light shield»/«scudo leggero» valgono +1, «heavy shield»/«scudo pesante» e «shield»/«scudo» da soli valgono +2 come nel 3.5. Il dubbio «armatura senza nome» scatta anche quando la CA riconosce solo lo scudo. Il monaco con scudo riconosciuto perde la velocità (`scudo_toglie`).
  - Misura: `python3 -m pytest -q scripts/tests/test_classe_armatura.py scripts/tests/test_velocita_pf1e.py`; `verifica_scheda.py $PWD/10-stand-alone $PWD/Bestiario --json` contro main: 143 schede, 5 violazioni (3.5, `numero.danno.critico`) e 230 non verificabili prima e dopo, quindi 0 schede in più.
  - Criteri:
    - [x] gli scudi PF1e si leggono in ogni forma e il 3.5 non cambia · `python3 -m pytest -q scripts/tests/test_classe_armatura.py`
  - Residui dichiarati (11/12): i valori degli scudi (buckler +1, leggeri +1, pesanti +2, torre +4 con Des max 2) non si sono potuti rileggere sul PRD, che nella cache non ha il Core Rulebook; «+4 shield» (l'incantesimo senza asterisco) è letto come scudo di base 2 e dà una violazione, come già nel 3.5; «scudo di fede» è letto come scudo di base 2 (deviazione, come nel 3.5); nel Giardino PF1e (`appendice_creature.md`, righe 88 e 123) la pipeline non raggiunge la riga della CA e il conto non gira.

- [x] **R-247** Le 70 creature PF1e senza velocità a terra: sono creature che non camminano, non un dato mancante
  - Padre: D · Resp: thread di rilascio con `regolista` · Dip: R-223 · Dal: 2026-12-11 · Fonte: ADR-0126; coordinatore 11/12 01:59; PRD PF1e (PSRD-Data@76ea4784, `creature_details.speed`) · Milestone: v1.2.0 · Visto: #817 · 50ae0168 · 2026-12-16 · claude
  - Chiusura: la misura sulla riga «Speed» del PRD dice che le 70 creature di `creature_base.toml` senza `vel` hanno solo volo (48), solo nuoto (21) o volo e nuoto (1, nightshade nightwave): nessuna ha una velocità a terra, quindi non c'è un numero da aggiungere e `vel` resta assente (la scheda resta non verificabile, come prima). Un test fissa il conto.
  - Misura: `python3 -m pytest -q scripts/tests/test_velocita_pf1e.py`; nel repo nessuna scheda PF1e ha una di queste creature come base: 0 schede in più, e nessuna in meno.
  - Criteri:
    - [x] le 70 creature senza `vel` sono fissate da un test e le creature che camminano hanno la loro velocità · `python3 -m pytest -q scripts/tests/test_velocita_pf1e.py`
  - Residui dichiarati (11/12): le schede PF1e del repo che scrivono la velocità a terra con volo («12 m, Volare 45 m») non sono toccate; una creatura con sola velocità di volo o nuoto si scrive nelle schede come «Volare 6 m» e la riga non si legge come velocità a terra, quindi `vel = 0` non servirebbe e rischierebbe falsi positivi; la riga «Speed» del kami zuishin ha un valore senza armatura (40 ft.) per il volo, che non è una velocità a terra.

- [x] **R-248** Carico e peso: nessuna scheda li dichiara, e i valori degli scudi PF1e si riscontrano sul PRD
  - Padre: D · Resp: thread di rilascio con `regolista` · Dip: R-246 · Dal: 2026-12-11 · Fonte: ADR-0126; coordinatore 11/12 01:59; PRD PF1e, Core Rulebook (`book-cr.db`, sezioni «Table: Carrying Capacity», «Table: Encumbrance Effects», «Table: Armor and Shields») · Milestone: v1.2.0 · Visto: #818 · 2ed00fd9 · 2026-12-16 · claude
  - Chiusura: la misura su `Bestiario` e `10-stand-alone` non trova una sola scheda PF1e che dichiari un carico o un peso trasportato (l'unica riga è la cavalcatura del gufo gigante celestiale, del 3.5, che cita l'SRD); il motore non ha oggi nessun calcolo del carico né per il 3.5 né per il PF1e, quindi non si aggiunge una tabella senza chi la legga. Il Core Rulebook è nella cache come `book-cr.db` (la revisione di R-246 lo dava per assente): i valori degli scudi PF1e di R-246 (CA, Des massima, penalità di prova, fallimento arcano) si riscontrano contro la tabella «Armor and Shields» e un test lo fissa.
  - Misura: `python3 -m pytest -q scripts/tests/test_classe_armatura.py`; `grep -rniE "carico (leggero|medio|pesante)|light load|heavy load|encumber|capacità di carico" Bestiario 10-stand-alone --include=*.md`.
  - Criteri:
    - [x] gli scudi PF1e coincidono con la tabella del Core Rulebook · `python3 -m pytest -q scripts/tests/test_classe_armatura.py`
  - Residui dichiarati (11/12): il carico (capacità per Forza, ×4 ogni +10, quadrupedi, effetti su velocità e Des massima) è nel PRD e non è nel repo; si aggiunge quando una scheda lo dichiara o una funzione del motore lo chiede. Il test sul PRD si salta se la cache non c'è.

- [x] **R-249** Nomi italiani di talenti e incantesimi PF1e: i talenti mitici e i nomi con la barra
  - Padre: D · Resp: thread di rilascio con `regolista` e `integratore-dm` · Dip: R-224 · Dal: 2026-12-11 · Fonte: ADR-0126; coordinatore 11/12 01:59; Golarion Insider, «Database Talenti» e «Database Incantesimi» (pagine salvate a mano da Jfs il 10/12: il sito ha un controllo anti-bot) · Milestone: v1.2.0 · Visto: #819 · c9a8cf0d · 2026-12-16 · claude
  - Chiusura: il lessico `lessico_it_pf1.tsv` dà già il nome italiano a 1060 talenti su 1227 e a 1480 incantesimi su 1536; la misura contro le pagine di Golarion trova 0 conflitti con quei nomi e dice dove mancano gli altri: 162 dei 167 talenti senza nome sono le versioni «, Mythic», che il lessico esclude di proposito, e 8 dei 56 incantesimi senza nome stanno nel lessico con la barra scritta in altro modo («Blindness/Deafness» e «Blindness-Deafness»). `talenti_mitici_it.toml` dà 159 nomi italiani ai talenti mitici («Acrobatico (Mitico)»), generati dalle righe di tipo «Mitici» e abbinati per nome originale; `estrai_prd_pf1e.py` confronta i nomi degli incantesimi senza maiuscole né punteggiatura e ne trova 8 in più. `dmcore.talenti.nome_inglese` prova prima il nome intero e poi quello senza la scelta fra parentesi, così il mitico non si legge come il talento di base.
  - Misura: `python3 -m pytest -q scripts/tests/test_talenti_mitici_it_pf1e.py`; `estrai_nomi_mitici_pf1e.py --check <cartella delle pagine>`; `verifica_scheda.py $PWD/10-stand-alone $PWD/Bestiario --json` contro main: 143 schede, 5 violazioni e 228 non verificabili prima e dopo, quindi 0 schede in più; i talenti con nome italiano passano da 1060 a 1219 su 1227, gli incantesimi da 1480 a 1488 su 1536.
  - Criteri:
    - [x] i 159 nomi dei talenti mitici e gli 8 degli incantesimi sono nei dati e si leggono · `python3 -m pytest -q scripts/tests/test_talenti_mitici_it_pf1e.py`
  - Residui dichiarati (11/12): 8 talenti restano senza nome italiano (3 mitici senza riga di Golarion: «Ascendant Spell», «Marked for Glory», «Mythic Companion»; 5 non mitici: «Channeling Force», «Deft Shootist Deed», «Dueling Cape», «Improved Spell Sharing», «Leaping Shot Deed»); 48 incantesimi restano senza nome nel lessico e nelle pagine; «Open/Close» passa da «Aprire Chiudere» ad «Aprire/Chiudere» perché ora vince la prima delle due righe del lessico; le pagine non sono nel repo, quindi il `--check` si fa solo con la cartella di Jfs; nel repo nessuna scheda PF1e usa questi nomi.

- [x] **R-250** Le armi PF1e dei libri: l'impugnatura che si perdeva e la Forza nel danno a distanza
  - Padre: D · Resp: thread di rilascio con `regolista` e `integratore-dm` · Dip: R-233 · Dal: 2026-12-11 · Fonte: ADR-0126; coordinatore 11/12 01:59; PRD PF1e (Core Rulebook, Ultimate Equipment, Ultimate Combat, Advanced Player's Guide, Technology Guide) · Milestone: v1.2.0 · Visto: #820 · d6185991 · 2026-12-16 · claude
  - Chiusura: (1) `estrai_armi_pf1e.py` leggeva il primo gruppo di armi di ogni tabella solo da una riga a una cella, ma nel PRD sta nella cella di testa («Light Melee Weapons»): 17 armi di `armi_manuali.toml` senza impugnatura scendono a 3 (brass knuckles, sea-knife e jolting dart, che il PRD non colloca in un gruppo); le cinque armi pesanti della Technology Guide («Two-Handed Ranged Weapons (Heavy Weaponry)») erano «due mani» e ora sono «distanza». (2) `forza_distanza.toml`, a mano e con la fonte: 9 armi da lancio, con la Forza per intero, e le balestre e le armi da fuoco dei libri, senza Forza; `dmcore.danno` le applica e le altre armi a distanza dei libri restano non giudicate. Nessun nome italiano nuovo: le firme che restano non danno un nome unico.
  - Misura: `python3 -m pytest -q scripts/tests/test_armi_impugnatura_forza_pf1e.py scripts/tests/test_danno_pf1e.py`; `estrai_armi_pf1e.py --check`; `verifica_scheda.py $PWD/10-stand-alone $PWD/Bestiario --json` contro main: 143 schede, 5 violazioni e 228 non verificabili prima e dopo: nessuna scheda del repo usa queste armi, quindi 0 schede in più.
  - Criteri:
    - [x] le armi dei libri hanno l'impugnatura del PRD (tre senza) e la Forza a distanza si giudica per lancio, balestre e armi da fuoco · `python3 -m pytest -q scripts/tests/test_armi_impugnatura_forza_pf1e.py`
  - Residui dichiarati (11/12): INFERRED nella Forza: amentum e throwing shield (il testo non nomina la Forza) e le armi da fuoco (il PRD le dice «ranged projectile weapons» con regole proprie e non nomina la Forza: vale la regola generale dei proiettili); le armi della Technology Guide, rope dart, tube arrow shooter e autograpnel restano non giudicate; 118 armi restano senza nome italiano; il generatore non toglie dal confronto i nomi del Core scritti con la virgola («sling staff, halfling», «crossbow, light»): halfling sling staff e le balestre entrano in `armi_manuali.toml` con numeri uguali al Core, e il Core vince nella tabella.

- [x] **R-251** Le difese PF1e che restano: nessuna scheda del repo le lascia non verificabili
  - Padre: D · Resp: thread di rilascio con `regolista` · Dip: R-231 · Dal: 2026-12-11 · Fonte: ADR-0126; coordinatore 11/12 01:59; PRD PF1e (Bestiary, «Elemental Subtype» in «Creature SubTypes») · Milestone: v1.2.0 · Visto: #821 · f1c60e37 · 2026-12-16 · claude
  - Chiusura: la misura su tutto il repo dice che nessun non verificabile e nessuna violazione ha `verifica = difese` (133 `numeri`, 42 `grado_di_sfida`, 11 `incantatori`, 11 `talenti`, 10 `prestigio`, 5 `creatura_base`, 4 `abilita`, 4 `ricchezza`, 3 `caratteristiche`, 2 `velocita`, 2 `numero_talenti`, 1 `psionici`); le uniche difese PF1e scritte nel repo sono quelle di Karkator nell'appendice del Giardino PF1e (RI 26, RD 10/magia, resistenza 10 a quattro energie, immune al veleno), numeri del mostro e non regole di razza, e il verificatore le legge senza rilievi. Quindi nessun dato nuovo entra: i residui di R-231 restano dichiarati e si aprono solo se una scheda li chiede.
  - Misura: `verifica_scheda.py $PWD/10-stand-alone $PWD/Bestiario --json` raggruppato per `verifica`: 0 voci `difese` fra violazioni e non verificabili; `python3 -m pytest -q scripts/tests/test_difese_pf1e.py`.
  - Criteri:
    - [x] i dati di difesa PF1e di R-231 continuano a leggersi e il 3.5 non cambia · `python3 -m pytest -q scripts/tests/test_difese_pf1e.py`
  - Residui dichiarati (11/12): il sottotipo elementale (il PRD gli dà immunità a sanguinamento, paralisi, veleno, sonno e stordimento) non entra, perché `_immunita_del_tipo` legge il tipo prima della parentesi e il sottotipo sta dentro; la resistenza all'energia di razza (tiefling, aasimar, i figli degli elementi) non ha un lettore, né in 3.5 né in PF1e; l'immunità a Tempra, ai danni fisici e agli sguardi resta fuori (ADR-0126, R-231); la RI dei singoli mostri è un numero della scheda del mostro.

- [x] **R-252** Le razze dell'ARG con dati mancanti: lo svirfneblin ha la velocità, i linguaggi restano dichiarati
  - Padre: D · Resp: thread di rilascio con `regolista` · Dip: R-251 · Dal: 2026-12-11 · Fonte: ADR-0126; coordinatore 11/12 01:59; PRD PF1e (book-arg.db: scheda «Svirfneblin», «Base Speed» Slow; «Slow Speed» del race builder, «base speed of 20 feet») · Milestone: v1.2.0 · Visto: #823 · 577c55a2 · 2026-12-16 · claude
  - Chiusura: `movimento.toml` ha 36 razze: lo svirfneblin, senza velocità fra i tratti, la prende dal «Base Speed» Slow della sua scheda di razza (20 piedi, come il gnomo; Piccolo, quindi l'armatura lo rallenta). `razze_arg_pf1e.py` legge la qualità dalla scheda e il numero dalla voce generica «Slow Speed».
  - Misura: `estrai_movimento_pf1e.py --check`, `estrai_mdl_pf1e.py --check` e `estrai_linguaggi_pf1e.py --check` (0); nessuna scheda del repo nomina lo svirfneblin, quindi 0 schede in più su 143.
  - Criteri:
    - [x] lo svirfneblin ha 20 piedi dal PRD, le altre 28 razze non cambiano e il 3.5 non cambia · `python3 -m pytest -q scripts/tests/test_velocita_pf1e.py`
  - Residui dichiarati (11/12): i linguaggi di 16 razze (catfolk, changeling, gillman, grippli, ifrit, merfolk, oread, strix, suli, sylph, tengu, tiefling, undine, vanara, vishkanya, wayang) restano fuori dal file: il PRD li dà («Common and Aquan»…), ma i nomi con cui una scheda scrive Aquan, Auran, Ignan, Terran, Abyssal, Aboleth e le lingue di razza non sono nel repo né nel PRD, e inventarli darebbe falsi rilievi; changeling, suli e tiefling hanno una scelta («either A or B»), non automatica; nessuna scheda del repo usa queste razze.

- [x] **R-253** Le 5 violazioni di critico del 3.5 nell'Abbazia: la scheda scrive il critico dell'SRD
  - Padre: D · Resp: thread di rilascio con `regolista` · Dip: R-252 · Dal: 2026-12-11 · Fonte: ADR-0126; card di Jfs 11/12 «Sì, aggiungi i 5 critici»; SRD 3.5 (Dagger, Scimitar, Spear, Crossbow hand) · Milestone: v1.2.0 · Visto: #828 · 3ad7c72f · 2026-12-16 · claude
  - Chiusura: le cinque righe di attacco di `10-stand-alone/L'abbazia Della Rotta Sicura` (pugnale due volte, scimitarra, lancia, balestra a mano) scrivono il critico dell'SRD, con le righe «Attacco» gemelle e le pagine .html: 19-20, 18-20, ×3, 19-20. Le violazioni su tutto il repo passano da 5 a 0.
  - Misura: `verifica_scheda.py "$PWD/10-stand-alone/L'abbazia Della Rotta Sicura" --json`: 0 violazioni (prima 5); `validate_standalone.py`.
  - Criteri:
    - [x] il verificatore non trova più violazioni di critico nell'Abbazia, e nessun altro numero cambia · `python3 scripts/validate_standalone.py`

- [x] **R-254** Il carico PF1e: capacità per Forza e taglia, categoria di carico ed effetti, dal Core Rulebook
  - Padre: D · Resp: thread di rilascio con `regolista` e `integratore-dm` · Dip: R-253 · Dal: 2026-12-11 · Fonte: ADR-0126; coordinatore 11/12 06:26 (richiesta di Jfs: regole finite, il carico serve a ogni PG); PRD PF1e, Core Rulebook (`book-cr.db`: «Table: Carrying Capacity», «Table: Encumbrance Effects», «Lifting and Dragging», «Bigger and Smaller Creatures», «Tremendous Strength») · Milestone: v1.2.0 · Visto: #832 · dc5faefb · 2026-12-16 · claude
  - Chiusura: il plugin `pf1e` ha `carico.toml` (le righe per Forza da 1 a 29, «+10 ×4», i moltiplicatori di bipedi e quadrupedi per taglia, gli effetti del carico medio e pesante, sollevare e trascinare) scritto da `estrai_carico_pf1e.py` con `--check`, e `dmcore/carico.py` dà i limiti in libbre, la categoria di un peso, gli effetti con la velocità ridotta e quanto si solleva. Il 3.5 non ha il dato e le funzioni tornano None: non cambia.
  - Misura: `python3 -m pytest -q scripts/tests/test_carico_pf1e.py`; `estrai_carico_pf1e.py --check`; nessuna scheda del repo dichiara un carico (R-248): 0 schede in più.
  - Criteri:
    - [x] il carico PF1e (limiti, categoria, effetti, sollevare) segue il PRD e il 3.5 non cambia · `python3 -m pytest -q scripts/tests/test_carico_pf1e.py`
  - Residui dichiarati (11/12): `verifica_scheda` non giudica ancora un carico scritto in una scheda (nessuna lo scrive); il peso dell'equipaggiamento di una scheda non si somma (i pesi degli oggetti non sono tutti nei dati); l'arrotondamento dei limiti per taglia non è nel PRD, quindi si tiene la frazione esatta; la tabella del 3.5 SRD, identica, non è nel plugin `dnd35`.

- [x] **R-255** I non verificabili del Bestiario: le voci della CA scritte nelle schede
  - Padre: D · Resp: thread di rilascio con `regolista` · Dip: R-178 · Dal: 2026-12-11 · Fonte: richiesta di Jfs dell'11/12 18:17 («superiamo i limiti e riduciamo i non verificati»); ordine del coordinatore 18:26; `/mnt/project-files/validatore/limiti-del-validatore-2026-12-11.md` (causa D) · Budget: 20 · Milestone: v1.2.0 · Visto: #853 · 9dc79f45 · 2026-12-11 · azione piano
  - Chiusura: le schede dove la CA non si giudicava per mancanza delle voci le scrivono nel `ca-dettaglio`, dalle voci già scritte nel corpo della scheda (nessun numero cambia) e dal corredo, e `verifica_scheda` le controlla davvero. Il lettore della CA riconosce lo scudo della fede (deviazione, +4 al 12°) e la pietra di Ioun rosa polvere (intuizione), e Xilthra si verifica. Restano fuori, dichiarate: il dovil (il generatore degli attributi legge il «+1 Des» del tetto dell'armatura come la Des e rifiuta la Des 14 del .pcg) e Lirien (il file non ha le caratteristiche, servono dalla scheda del giocatore).
  - Misura: `python3 scripts/verifica_scheda.py Bestiario --json` contro main: i non verificabili `numero.CA` scendono di 5 (112 → 107 voci, 60 → 56 schede); 0 violazioni prima e dopo.
  - Criteri:
    - [x] le cinque schede hanno le voci della CA e nessuna violazione di CA · `python3 -m pytest -q scripts/tests/test_ca_voci.py`

- [x] **R-256** I non verificabili del Bestiario: il ruolo di Azarr Kul dichiarato nella scheda
  - Padre: D · Resp: thread di rilascio con `regolista` · Dip: R-255 · Dal: 2026-12-11 · Fonte: nota del coordinatore dell'11/12 19:14 (regressione della #853) · Budget: 5 · Milestone: v1.2.0 · Visto: #855 · 4d86e019 · 2026-12-11 · azione piano
  - Chiusura: la #853 aveva portato Azarr Kul da villain a boss nel catalogo dei mostri: senza `**Role**` il builder indovina il ruolo dai primi 500 caratteri del file, e la riga `ca-dettaglio` spostava le parole che lo facevano restare villain. Ora la scheda dichiara `**Role**: villain` e un test fissa dichiarazione e voce del catalogo.
  - Misura: `build_monster_catalog.py` contro main: una sola riga cambia nel catalogo (Azarr Kul boss → villain, cioè il valore di prima della #853); nessun numero di scheda cambia.
  - Criteri:
    - [x] il ruolo di Azarr Kul è dichiarato e il catalogo dice villain · `python3 -m pytest -q scripts/tests/test_ca_voci.py`

- [x] **R-258** I non verificabili del Bestiario: i modelli dell'SRD applicati nel .pcg
  - Padre: D · Resp: thread di rilascio con `regolista` · Dip: R-178 · Dal: 2026-12-11 · Fonte: richiesta di Jfs dell'11/12 18:17 («superiamo i limiti e riduciamo i non verificati»); ordine del coordinatore, causa B di `/mnt/project-files/validatore/limiti-del-validatore-2026-12-11.md` · Budget: 15 · Milestone: v1.2.0 · Visto: #860 · 62e307d6 · 2026-12-11 · azione piano
  - Chiusura: una scheda che cita un .pcg con un modello dell'SRD che cambia le caratteristiche (mezzo-immondo, mezzo-celestiale, mezzo-drago) si giudica: il punteggio del .pcg più la razza più gli aumenti del modello (`[gs.modelli_gs]`) deve dare la riga `attributi`. La razza «Hell Hound» si trova anche scritta «hellhound». Resta non verificabile il modello che non è nei dati (Draconic Creature) e lo scheletro o lo zombi, che tolgono o fissano punteggi.
  - Misura: `python3 scripts/verifica_scheda.py Bestiario --json` contro main (4d86e019): non verificabili 106 → 104 voci, violazioni 0 prima e dopo; chiude le due voci `numero.caratteristiche.fonte` del hell hound mezzo-immondo.
  - Criteri:
    - [x] il mezzo-immondo del .pcg si giudica e un punteggio sbagliato diventa violazione · `python3 -m pytest -q scripts/tests/test_modelli_pcg.py`

- [ ] **R-259** Il riallineo del README lo lancia il giro dei 20 minuti, perché i cron arrivano con 12-17 ore di ritardo
  - Padre: I · Canale: unstable · Resp: `sviluppatore`, `piattaforma`, `autore-documenti` · Dip: R-243 · Dal: 2026-12-12 · Fonte: coordinatore 12/12 01:36 (scelta del dispatch dal giro), ADR-0183 · Budget: 10 · Milestone: continuo
  - Chiusura: il giro dei 20 minuti chiede `piano_corse.py --serve-readme` e, se esce 0 (blocco storto, ultimo riallineo da almeno 3 ore, main fermo da almeno 20 minuti), lancia il solo job «readme» di `piano.yml`: con `repository_dispatch` `piano-readme`, o con `workflow_dispatch` e `job=readme`. Nessuno dei due fa partire «turno», «lunedi» e «promozioni». Con una PR in auto-merge `--serve-readme` esce 3, perché il job cederebbe comunque (corsa 48918646588 del 12/12, ceduta a #867). Il cron `23 */3` resta come rete di sicurezza. Misura del ritardo dei cron (corse schedule di `piano.yml` su main, 7-12/12): il 7/12 alle 17:09, 20:11, 21:50 e 23:58 sono partite le finestre delle 05:17, 06:43, 08:11 e 10:29, da 12 a 13,5 ore dopo; l'11/12 alle 01:31 e 03:45 quelle delle 08:11 e 10:29 del 10/12, circa 17 ore dopo; il 12/12 alle 01:28 (corsa 48913072784) quella delle 08:11 dell'11/12, 17,3 ore dopo; la finestra delle 00:23 del 12/12 alle 01:35 non era ancora partita. Limite, non toccato qui: il turno di R-157 ragiona sul giorno UTC in cui la corsa parte, e una corsa in ritardo di un giorno conta per il giorno sbagliato.
  - Misura: dopo il merge e il passo nel giro, `python3 scripts/piano_corse.py --misura-readme --ore 24`: almeno un riallineo unito nelle 24 ore e nessuna finestra di più di 6 ore con il blocco storto e main fermo.
  - Criteri:
    - [x] `--serve-readme` decide su blocco, intervallo e quiete, e il dispatch del giro fa girare solo «readme» · `python3 -m pytest -q scripts/tests/test_piano_corse.py -k "serve_readme or ultimo_riallineo or workflow_il_dispatch"`
    - [x] `piano.yml` accetta il dispatch del giro · `grep -q "types: \[piano-readme\]" .github/workflows/piano.yml`
    - [ ] Nelle 24 ore dopo il passo nel giro c'è almeno un riallineo unito, misurato con `--misura-readme --ore 24`

- [x] **R-260** I non verificabili del Bestiario: il leone fantasma a 11 dadi vita, GS 8 per costruzione
  - Padre: D · Resp: thread di rilascio con `regolista` · Dip: R-178 · Dal: 2026-12-12 · Fonte: richiesta di Jfs dell'11/12 18:17 («superiamo i limiti e riduciamo i non verificati»); causa B di `/mnt/project-files/validatore/limiti-del-validatore-2026-12-11.md`; decisione del coordinatore dell'11/12 20:09 (build legale a 11 DV, senza card, con la fonte PF1e nella PR) · Budget: 20 · Milestone: v1.2.0 · Visto: #867 · 880ef68e · 2026-12-12 · azione piano
  - Chiusura: la scheda `ghost-lion-spettrale-cr8.md` ha 11 dadi vita (leone crudele SRD 8 DV, GS 5; +1 ogni 3 dadi vita in più di un animale; fantasma PF1e +2): GS 8 per costruzione, pf 11d8+77 = 126, BAB +8, Volontà +8, tocco corruttore +11 (8d6), CD 22; la riga Fonte dichiara «SRD *dire lion*». Il verificatore giudica il grado di sfida di un animale con un modello che cambia il tipo (base dichiarata anche accanto al modello, solo se il blocco è un non morto) e riconosce «ghost», «fantasma» e «spettrale» come lo stesso modello (`forme_equivalenti` in `[gs.modelli_gs]`, solo per il fantasma). Fonte PF1e del modello: aonprd.com, Monster Templates, Ghost (CR +2; non si ricalcolano BAB, tiri salvezza e punti abilità; dadi vita d8 con Car per pf; CA di deviazione pari alla Car).
  - Misura: `python3 scripts/verifica_scheda.py Bestiario --json` contro main (84920a83): non verificabili 104 → 103 voci, violazioni 0 prima e dopo, verificate sul libro 21 → 21 (le schede RHoD del thread R-228 non cambiano); con GS 9 la scheda dà una violazione.
  - Criteri:
    - [ ] il leone fantasma si giudica e un GS sbagliato diventa violazione · `python3 -m pytest -q scripts/tests/test_fantasma_su_animale.py`

- [x] **R-261** I non verificabili del Bestiario: gli attacchi naturali del mezzo-immondo si sommano a quelli della base
  - Padre: D · Resp: thread di rilascio con `regolista` · Dip: R-178 · Dal: 2026-12-12 · Fonte: richiesta di Jfs dell'11/12 18:17 («superiamo i limiti e riduciamo i non verificati»); classificazione delle 38 voci di `numero.danno` mandata al coordinatore il 12/12 · Budget: 15 · Milestone: v1.2.0 · Visto: #871 · 20a3f7bb · 2026-12-12 · azione piano
  - Chiusura: una scheda con la base SRD dichiarata e il modello mezzo-immondo (Half-Fiend) si giudica sugli attacchi naturali: due artigli e un morso con il dado della sua taglia, o quello della base se è più grande (SRD, «Half-Fiend», tabella «Half-Fiend Damage»: Medio morso 1d6, artiglio 1d4). Il dato sta in `[gs.modelli_gs]` (`attacchi_medio`), vale solo per taglia Media; il mezzo-immondo si riconosce anche scritto in forme diverse nello stesso nome (`forme_equivalenti`).
  - Misura: `python3 scripts/verifica_scheda.py Bestiario --json` contro main (42ccaea0): non verificabili 103 → 100 voci, violazioni 0 prima e dopo, verificate sul libro 21 → 21; con l'artiglio a 1d6 la scheda dà una violazione.
  - Criteri:
    - [ ] gli attacchi del segugio infernale mezzo-immondo si giudicano e un dado sbagliato diventa violazione · `python3 -m pytest -q scripts/tests/test_mezzoimmondo_attacchi.py`

- [x] **R-263** La baseline degli INFERRED aperti sale da 47 a 58, con i marcatori elencati
  - Padre: I · Resp: `sviluppatore` con `autore-documenti` · Dip: — · Dal: 2026-12-12 · Fonte: coordinatore 12/12 05:40 (la #778, nodo R-226, aspetta questo controllo) · Budget: 10 · Milestone: continuo · Visto: #874 · 5997a86a · 2026-12-12 · azione piano
  - Chiusura: `docs/audit/inferred-baseline.json` dice 58, tanti quanti gli [INFERRED] aperti dei documenti vivi, e `python3 scripts/inventory_inferred.py --check` esce 0. Gli 11 in più sono tutti dichiarati con domanda e base (ADR-0109): cerchio-druid7:3, rethmar-city-guard:3, rethmar-militia:3 e arcimago-circolo-otto:4 (#803, la razza che la fonte non scrive); bugbear-assassino:28, drow-assassina:25, rurik-gorunn:28, abbathor:26 e vreek:28 (#824, righe «Requisito speciale»); hobgoblin-captain:5 e arci-druido-circolo:5 (#825). Le tre PR li avevano aggiunti senza aggiornare la baseline; il ratchet non l'ha fermata perché il passo di `ci.yml` (riga 250) ha `continue-on-error: true` (canale testing, ADR-0088).
  - Misura: `python3 scripts/inventory_inferred.py --check` su main (2baf91a4): «58 contro baseline 47 (+11)», esce 1; con la baseline a 58 esce 0.
  - Criteri:
    - [ ] il ratchet degli INFERRED esce 0 con 58 aperti · `python3 scripts/inventory_inferred.py --check`

- [ ] **R-265** ARC-08 al livello AP: audit di tutte le aree, coerenza delle mappe fra il 372 e il 1372, piano a lotti
  - Padre: E · Ordine: 92 · Milestone: continuo
  - Resp: thread dell'arco con `autore-master`, `cartografo`, `sviluppatore` (solo per il verificatore di sovrapposizione 372/1372), `regolista`, `autore-prosa-gioco`, `custode-canone`, `lettore-a-freddo`, `autore-documenti` · Dip: — · Dal: 2026-12-16 · Fonte: Jfs 16/12 («pronto per il gioco, il meno possibile lontano dalle AP Paizo e Wizards»; la Hammerfist del 1372 espande quella del 372); coordinatore 16/12 · Budget: 30 · Thread: Rendere giocabile l'ARC-08 a livello AP
  - Chiusura: `plans/esperimenti/arc08-def-2026-12-16/AUDIT-E-PIANO-ARC08.md` elenca lo stato di ogni area dell'arco, le mappe incoerenti col 372 con la misura accanto, le scelte per Jfs (S1, S2, S3) e i lotti da R-266 in poi, ognuno con la sua misura contro main. I nodi dei lotti nascono ciascuno nella PR del proprio lotto.
  - Misura: nessun file di ARC-08 toccato (`git diff --stat origin/main -- "08_La Battaglia Di Hammerfist"` vuoto); `ARC08-DEF-3` e `ARC08-DEF-4` assenti (`ls "08_La Battaglia Di Hammerfist" | grep -c "ARC08-DEF-[34]"` = 0), e sette oggetti su otto del cortile del 372 assenti dal 1372.
  - Criteri:
    - [x] l'audit è nel repo · `test -s "plans/esperimenti/arc08-def-2026-12-16/AUDIT-E-PIANO-ARC08.md"`
    - [x] l'audit dice le tre scelte per Jfs · `grep -q "S3. Dove stanno 3Y e 3Z" "plans/esperimenti/arc08-def-2026-12-16/AUDIT-E-PIANO-ARC08.md"`
    - [ ] le card S1 e S2 hanno risposta di Jfs · `non verificabile: la risposta sta nella chat`

- [ ] **R-266** Un verificatore deterministico della coerenza fra Hammerfist del 372 e del 1372
  - Padre: E · Ordine: 93 · Milestone: continuo
  - Resp: `sviluppatore` con `cartografo` e `autore-documenti` · Dip: — · Dal: 2026-12-16 · Fonte: audit di R-265 (#905); Jfs 16/12 (le mappe del 1372 devono riprendere la mappa e gli oggetti del 372); AUDIT-E-PIANO-ARC08 §3.2 · Budget: 20 · Canale: testing · Thread: Rendere giocabile l'ARC-08 a livello AP
  - Chiusura: `scripts/sovrapposizione_372_1372.py` legge le ancore del cortile del 372 (M7-B) e le confronta con 2A e H3-1 del 1372: presenza di otto oggetti, asse porta-statua, distanza torre nord-statua, posizione e larghezza dell'atrio. Le dichiarazioni «assente per scelta» e «scarto dichiarato» valgono solo con un motivo e il riferimento a una decisione di Jfs. Il passo in CI nasce in testing, non bloccante.
  - Misura: `python3 scripts/sovrapposizione_372_1372.py` sul corpus di main: oggetti presenti 1 su 8 (7 mancanti), scarti 3 su 3 (asse 6 colonne, torre nord 31 colonne, atrio 3 colonne), 0 ancore rotte. Il lotto L2 lo porta a 0 rilievi non dichiarati.
  - Criteri:
    - [ ] i test del verificatore passano · `python3 -m pytest -q scripts/tests/test_sovrapposizione_372_1372.py`
    - [ ] il comando riporta la baseline · `python3 scripts/sovrapposizione_372_1372.py | grep -q "oggetti 1/8 presenti"`
    - [ ] il manifest degli strumenti è allineato · `python3 scripts/tools_manifest.py --check`
    - [ ] le tolleranze (asse 1 colonna, torre nord 4, atrio 2 e 1) sono confermate da Jfs · `non verificabile: la risposta sta nella chat`
- [ ] **R-286** ARC-08 DEF-2 senza railroad: il fronte sotterraneo dalle gallerie di Zeth, le correzioni del report esterno e le scelte di Jfs del 15 e 16/12
  - Padre: E · Ordine: 93 · Milestone: continuo
  - Resp: thread dell'arco con `autore-master`, `regolista`, `autore-prosa-gioco`, `custode-canone`, `lettore-a-freddo`, `autore-documenti` · Dip: R-265 · Dal: 2026-12-16 · Fonte: Jfs 15/12 («analizza e integra correggendo gli errori nell'ARC-08 per eliminare il railroad») e 16/12 (card: gallerie di Zeth, Morale della rocca come unico contatore, mina nella notte del Giorno 2, frattura sotto lo sfiato murato, rete mista, +1 al morale solo con danno effettivo); coordinatore 16/12 12:28
  - Chiusura: `ARC08-DEF-2` Scena 5 ha il fronte sotterraneo (guastatori dalla frattura sotto lo sfiato di drenaggio, rete mista di tratti di Zeth e rami nanici, livelli G1/G2/G3, mina fermata o no) senza esiti scritti in anticipo e con il Morale della rocca come unico contatore; i sette rilievi del report esterno (90 nani, capitano al posto di Grimjaw, Dara, default del flashback, danno effettivo, battente ovest, copertura del Re) sono applicati; le quattro analisi esterne sono verificate con file e riga in `/mnt/project-files/arc08-analisi-esterne-2026-12-15/VERIFICA-ANALISI.md`. Le mappe HF-6 non sono in questa PR: le rifà il nodo R-268.
  - Misura: `python3 scripts/validate_modules.py` e `python3 scripts/conformita_statblocchi.py --master` escono 0 prima e dopo; `python3 scripts/coerenza_campagna.py fatti` da 2 contraddizioni nuove a 0; la riga «ARC-08 Hammerfist» di `python3 scripts/misura_craft.py` non peggiora nessuna norma. Il master resta alfa finché non passa il lettore a freddo e il voto cieco di Jfs sul box (ADR-0075, ADR-0093).
  - Criteri:
    - [ ] la Scena 5 ha la mina sotto le torri e il Morale della rocca · `grep -q "La mina sotto le torri" "08_La Battaglia Di Hammerfist/ARC08-DEF-2-TRE-GIORNI-DI-SANGUE.md"`
    - [ ] nessun ingresso dal Cuore per i guastatori · `! perl -0pe 's/<!-- storico -->.*?<!-- \/storico -->//gs' "08_La Battaglia Di Hammerfist/ARC08-DEF-2-TRE-GIORNI-DI-SANGUE.md" | tr '\n' ' ' | grep -qi "bocca nascosta"`
    - [ ] il master passa i controlli di modulo · `python3 scripts/validate_modules.py`

- [x] **R-262** I non verificabili del Bestiario: il colpo senz'armi e la raffica di colpi del monaco
  - Padre: D · Resp: thread di rilascio con `regolista` · Dip: R-178 · Dal: 2026-12-12 · Fonte: richiesta di Jfs dell'11/12 18:17 («superiamo i limiti e riduciamo i non verificati»); classificazione delle 38 voci di `numero.danno`, gruppo B, coordinatore 12/12 05:27 («la tua prossima PR sul danno ha la precedenza») · Budget: 15 · Milestone: v1.2.0 · Visto: #873 · 0cb7f5c3 · 2026-12-12 · azione piano
  - Chiusura: il colpo senz'armi di un monaco e la sua raffica di colpi si giudicano: il dado viene dal livello da monaco scritto nel tipo («Monaco 9 / Chierico 2», «Monk 7») secondo la tabella del monaco dell'SRD per taglia Media (1d6 fino al 3°, 1d8 al 4°-7°, 1d10 all'8°-11°, 2d6 al 12°-15°, 2d8 al 16°-19°, 2d10 al 20°), scalato per taglia; il bonus è la Forza intera più il potenziamento dei pugni solo se la scheda lo nomina (amuleto dei pugni potenti). Un livello da monaco non leggibile resta non verificabile.
  - Misura: `python3 scripts/verifica_scheda.py Bestiario --json` contro main (2baf91a4): non verificabili 100 → 97 voci, violazioni 0 prima e dopo, verificate sul libro 21 → 21; con il dado o la Forza sbagliati la scheda dà una violazione.
  - Criteri:
    - [ ] il colpo senz'armi del monaco si giudica e un dado o una Forza sbagliati diventano violazione · `python3 -m pytest -q scripts/tests/test_colpo_del_monaco.py`

- [ ] **R-154** `--stato` allineato a `--ordine`, con i pronti già su main esclusi
  - Padre: I · Resp: `sviluppatore` con `autore-documenti` · Dip: R-127 · Dal: 2026-12-03 · Fonte: prova a freddo R-127 (coordinatore nuovo, lacune 2 e 3), coordinatore 3/12 12:58 · Budget: 20 · Milestone: continuo
  - Chiusura: `piano_ripresa.py --stato` elenca i «Prossimi pronti» nell'ordine di `--ordine` (campo `Ordine`, poi ondata e id), senza i nodi già `[~]`, e per i nodi con una PR entrata senza «Chiude: sì» (letta da `git log`) scrive una riga a parte che manda a `--rientro` per il Visto. `--ordine` marca la stessa cosa nella sequenza concordata: «pronto, ma ha già una PR su main: serve il Visto». Le lacune 4 (falsi allarmi di `--rientro`) e 6 (istantanea dei consumi) restano a R-143 e R-152.
  - Misura: `python3 -m pytest scripts/tests/test_piano_ripresa.py -q` passa, compresa la classe `StatoEOrdine`; `python3 scripts/piano_ripresa.py --stato` e `--ordine` nominano lo stesso primo nodo da partire.

- [ ] **R-181** `memoria_custode.py specchia` non fotografa uno specchio vuoto
  - Padre: I · Resp: `custode-memoria` con `sviluppatore` · Dip: — · Dal: 2026-12-06 · Fonte: seconda prova a freddo R-127, custode-memoria 6/12, coordinatore 6/12 00:19 · Budget: 20 · Milestone: continuo
  - Chiusura: `specchia` esce 2 e non scrive niente se la memoria letta ha zero file o se la sua cartella coincide con quella dello specchio (o ne è dentro); `verifica` esce 2 se l'ultima istantanea ha `"file": {}`. Prima l'istantanea `20261205T075203Z` fu scritta con `"file": {}` e `sorgente` uguale allo specchio: una `verifica` lanciata con la memoria vera confrontava con una base vuota e passava senza controllare niente. L'ultima istantanea buona è `20261204T043157Z` (71 file). L'istantanea vuota non si cancella da qui: la rifà il coordinatore da una sessione con la memoria montata. Limite: il guasto è nato da un `--memoria` sbagliato o assente; il controllo ferma il guasto; la causa resta da cercare.
  - Misura: `python3 -m pytest scripts/tests/test_memoria_custode.py -q -k specchia_vuoto` passa; `python3 scripts/memoria_custode.py specchia --memoria /mnt/project-files/memoria-progetto-specchio` esce 2.
  - Criteri:
    - [ ] `specchia` esce 2 con memoria vuota o sorgente dentro lo specchio · `python3 -m pytest scripts/tests/test_memoria_custode.py -q -k specchia_vuoto`
    - [ ] `verifica` esce 2 su una base con `"file": {}` · `python3 -m pytest scripts/tests/test_memoria_custode.py -q -k verifica_base_vuota`

- [ ] **R-156** Il controllo «la PR tocca solo il proprio nodo» non conta i nodi arrivati da main nei riallinei del ramo di gruppo
  - Padre: I · Resp: `sviluppatore` con `autore-documenti` · Dip: — · Dal: 2026-12-05 · Fonte: #633 bloccata dal controllo per R-020, R-059, R-119 e R-144 arrivati da main; scelta di Jfs su card («Sì, eccezione per i riallinei»), via del coordinatore 5/12 05:55 · Budget: 15 · Milestone: continuo
  - Chiusura: `piano_ripresa.py --diff-nodo` accetta `--main FILE` e non segnala i nodi uguali alla loro copia su main, né quelli assenti sia dalla testa sia da main; `piano.yml` lo passa solo quando la base è un ramo `campaign-group-*`; ADR-0169 spiega il perché. Verso main il controllo non cambia.
  - Misura: `python3 -m pytest scripts/tests/test_piano_ripresa.py -q` passa, compreso `test_diff_nodo_con_main_ignora_i_nodi_arrivati_da_main`; dopo il merge su main, la #633 passa il job «Registro, README e nodo della PR».
  - Criteri:
    - [x] il test dei nodi arrivati da main passa · `python3 -m pytest -q scripts/tests/test_piano_ripresa.py -k test_diff_nodo_con_main_ignora_i_nodi_arrivati_da_main`
    - [x] piano.yml passa --main solo verso i rami di gruppo · `grep -q 'campaign-group-' .github/workflows/piano.yml && grep -q -- '--main' .github/workflows/piano.yml`
    - [x] ADR-0169 è su main · `ls plans/adr/ADR-0169-*.md`
    - [x] la #633 è unita · `test "$(gh api repos/gsamuele78/RumblingStone/pulls/633 --jq .merged)" = true`

- [ ] **R-157** Le corse programmate di `piano.yml` e `sincronia-giocato.yml` non cadono al minuto 0
  - Padre: I · Resp: `sviluppatore` con `autore-documenti` · Dip: — · Dal: 2026-12-05 · Fonte: domanda di Jfs del 5/12 sulla issue «Stato del piano» (#584); la promozione del cron `0 5 * * *` del 5/12 non è partita, quella del 4/12 è partita alle 05:43; via del coordinatore 5/12 07:19; richiesta di Jfs del 5/12 07:23 (più tentativi, controlli, misura) · Budget: 8 · Milestone: continuo
  - Chiusura: `piano.yml` ha quattro cron fuori dal minuto 0 (`17 5`, `43 6`, `11 8`, `29 10`, ogni giorno) e un job `turno` che, dopo un ritardo casuale fino a 5 minuti, con `scripts/piano_corse.py --turno` fa passare `lunedi` e `promozioni` solo se oggi non hanno ancora una corsa riuscita su main; le condizioni sulla stringa del cron spariscono; la promozione stampa nella issue «Stato del piano» le corse attese, riuscite e saltate dei 7 giorni prima (`--misura`); `sincronia-giocato.yml` passa da `30 6 * * 1` a `23 6 * * 1`; `workflow_dispatch` resta per rilanciare a mano; il riferimento del piano dice orari, turno e limiti.
  - Misura: `python3 -m pytest scripts/tests/test_piano_corse.py -q` passa; dopo il merge, `python3 scripts/piano_corse.py --misura --giorni 7` dà zero giorni saltati per la promozione a partire dal primo giorno intero dopo il merge.
  - Criteri:
    - [x] il turno delle corse passa i suoi test · `python3 -m pytest -q scripts/tests/test_piano_corse.py`
    - [x] nessun cron dei due workflow cade al minuto 0 · `! grep -qE 'cron: *.0 ' .github/workflows/piano.yml .github/workflows/sincronia-giocato.yml`
- [ ] **R-160** Ogni thread aperto dice la percentuale del suo compito, calcolata dai criteri del nodo, e la regola non si aggira
  - Padre: I · Resp: `sviluppatore` con `autore-documenti` · Dip: — · Dal: 2026-12-05 · Fonte: regola di Jfs del 5/12 08:29 (percentuale, cosa resta, cosa è in lavorazione, prima di ogni sospensione e a fine sottocompito) e 08:31 (controlli, automatismi e hook perché non si aggiri); disegno del coordinatore del 5/12 · Budget: 13 · Milestone: continuo
  - Criteri:
    - [x] la percentuale si calcola dai criteri del nodo e il blocco Stato si scrive solo con `scripts/stato_compito.py dichiara` · `python3 -m pytest -q scripts/tests/test_stato_compito.py -k "Calcolo or Dichiara"`
    - [x] le prove di mutazione bocciano blocco vuoto, percentuale inventata, nodo sbagliato e blocco mancante · `python3 -m pytest -q scripts/tests/test_stato_compito.py -k Verifica`
    - [x] l'hook Stop ferma un turno che ha lavorato senza Stato, tre volte, poi scrive «eluso» nel registro · `python3 -m pytest -q scripts/tests/test_stato_compito.py -k "HookStop or HookSubagente"`
    - [x] gli hook Stop e SubagentStop sono in `.claude/settings.json` · `grep -q "stato_compito.py.*hook-subagent" .claude/settings.json`
    - [x] la CI controlla il blocco Stato nel corpo delle PR del piano · `grep -q "stato_compito.py verifica" .github/workflows/piano.yml`
    - [x] il giro dei 20 minuti segnala chi non ha uno Stato recente o l'ha eluso · `grep -q "stato-compito" scripts/sveglia_coordinatore.py`
    - [x] un «eluso» diventa un file nel ramo: l'hook sul push lo fa committare e il passo `elusi` della CI boccia la PR finché non è sanato · `python3 -m pytest -q scripts/tests/test_stato_compito.py -k Elusi`
    - [x] la CI esegue i comandi dei criteri, non legge solo le caselle · `grep -q "stato_compito.py verifica --esegui" .github/workflows/piano.yml`
    - [x] il giro mostra l'eluso come azione `eluso`, che entra fra le trovate · `python3 -m pytest -q scripts/tests/test_sveglia_coordinatore.py -k TestEluso`
    - [ ] dopo il merge, il registro condiviso ha voci «stato» di almeno tre thread diversi e la misura dichiarata contro calcolata dà zero scarti non corretti
  - Chiusura: `scripts/stato_compito.py` calcola la percentuale di un nodo dai suoi «Criteri:» (task list di GitHub, comando fra apici inversi eseguito con `--esegui`), scrive il blocco «Stato:» solo se i campi sono pieni e la percentuale è quella calcolata, e tiene il registro `stato-compito.jsonl`; gli hook Stop e SubagentStop lo esigono, e l'uscita dopo tre blocchi lascia un file «eluso» che l'hook sul push fa committare; `piano.yml` boccia una PR nuova senza blocco valido (comandi dei criteri eseguiti) e ogni PR con un eluso non sanato; `sveglia_coordinatore.py` segnala i thread senza Stato recente e gli elusi; RIFERIMENTO-PIANO e GUIDA-COORDINATORE lo dicono.
  - Misura: `python3 scripts/stato_compito.py calcola R-160 --esegui` dà la percentuale; `python3 scripts/stato_compito.py registro` dà, per sessione, l'ultimo Stato, i blocchi e gli elusi.

- [ ] **R-158** Il corpo di ogni PR apre con un riassunto che una persona capisce, e chi apre la PR lo corregge prima di partire
  - Padre: I · Canale: testing · Resp: `sviluppatore` con `autore-documenti` · Dip: — · Dal: 2026-12-05 · Fonte: Jfs 5/12 07:58 (in testa cosa fa la PR, cosa risolve o migliora e in quale parte del progetto lavora, secondo lo standard della community) e 08:04 («non solo segnalate ma anche corrette»); via del coordinatore 5/12 · Budget: 20 · Milestone: continuo
  - Chiusura: `.github/pull_request_template.md` apre con cinque sezioni (Cosa fa, Perché, Parte del progetto, Come si verifica, Rischi e limiti) e mette sotto le righe tecniche (Nodo, Chiude, MS), sul modello del template di GitHub e delle «CL descriptions» di Google; `piano_ripresa.py --sezioni-in FILE` dice quali sezioni mancano, `--bozza-corpo [BASE]` scrive la bozza dal diff, e il `--hook` di Claude Code ferma `gh pr create`, `gh pr edit` e `gh api …/pulls` quando il corpo è incompleto, così la correzione avviene nella catena di chi apre la PR e non con un bot; `piano.yml` controlla il corpo nel job `controlli` in canale testing (`continue-on-error`, salta i bot); riferimento del piano, registro delle norme, agente `autore-documenti`, README e guida del coordinatore lo dicono.
  - Misura: `python3 -m pytest scripts/tests/test_piano_ripresa.py -q` passa; corpi corretti sul totale delle PR umane aperte dopo il merge, contro la partenza di 0 su 34 (le ultime 34 PR umane, lette con `--sezioni-in`); si promuove a stable quando le PR aperte dopo il merge passano tutte il controllo per una settimana.
  - Criteri:
    - [x] il template apre con le cinque sezioni · `test "$(grep -c "^## " .github/pull_request_template.md)" -ge 5`
    - [x] i test delle sezioni del corpo passano · `python3 -m pytest -q scripts/tests/test_piano_ripresa.py -k sezioni`
    - [ ] il controllo del corpo è promosso a stable · `grep -A1 -E '^- \[.\] \*\*R-158\*\*' plans/PIANO-RIPRESA-ORCHESTRATA.md | grep -q 'Canale: stable'`
- [ ] **R-171** Il cancello degli agenti legge la riga «Nodo:» anche nei messaggi arrivati a thread avviato
  - Padre: I · Canale: testing · Resp: `sviluppatore` · Dip: — · Dal: 2026-12-05 · Fonte: difetto bloccante segnalato dal thread di R-169 tramite il coordinatore, 5/12 12:11: un thread che riceve «Nodo:» da un relay dopo l'avvio non può più fare push, e la deroga la nega il classificatore · Budget: 3 · Milestone: continuo
  - Chiusura: `instradamento_agenti._testo_del_prompt` legge anche le righe `type: "attachment"` di tipo `queued_command` (il relay del coordinatore o il messaggio della persona arrivato mentre il thread lavora, che la trascrizione scrive come allegato con il testo in `prompt`), con lo stesso filtro per sottoagenti e `tool_result`; vale per «Nodo:» e per «Catena:»; il riferimento del piano lo dice.
  - Misura: `python3 -m pytest scripts/tests/test_instradamento_agenti.py -q` passa, e i due test nuovi sul relay accodato falliscono sul codice di prima; nessun thread fermato dal cancello con la riga «Nodo:» arrivata dopo l'avvio.
  - Criteri:
    - [x] il cancello degli agenti passa i suoi test · `python3 -m pytest -q scripts/tests/test_instradamento_agenti.py`
    - [x] il cancello legge i messaggi accodati · `grep -q queued_command scripts/instradamento_agenti.py`
    - [ ] il cancello è promosso a stable · `grep -A1 -E '^- \[.\] \*\*R-171\*\*' plans/PIANO-RIPRESA-ORCHESTRATA.md | grep -q 'Canale: stable'`
- [x] **R-168** Un giudice automatico della prosa si misura sui voti ciechi del DM e entra nel flusso solo se batte la linea di base
  - Padre: I · Visto: #672 · 99228dad · #935 · 2026-12-17 · Canale: unstable · Resp: `sviluppatore` con `autore-documenti` · Dip: — · Dal: 2026-12-05 · Fonte: Jfs 5/12 (provare un giudice automatico della qualità della prosa, con licenze compatibili e la «prova di testi» prima di bocciare) e coordinatore 5/12 (ogni pratica si misura da sola, il giudice affianca il voto cieco di ADR-0093) · Budget: 40 · Milestone: continuo
  - Chiusura: `plans/esperimenti/giudice-prosa-2026-12-05/` ha gli strumenti (`costruisci_set.py`, `giudice.py`, `misura.py`, `tabella.py`, la variante Kaggle), i risultati del 4B su 83 coppie votate dal DM e la prova dei verdetti; ADR-0174 scarta il 4B con la misura (nessuna configurazione batte 0,661 [0,534; 0,769] di spaCy), dice che il giudice non entra in `scripts/` né in `dm.py` finché un giudice non supera la soglia, e annota `dm.py giudice` in unstable come integrazione futura. Il 14B su Kaggle (v5, 16/12) pareggia la linea di base a 0,661 con κ 0,333 e non la supera: ADR-0174 scarta anche lui e il nodo si chiude con esito negativo. Il padre è I perché il nodo non ha un'ondata sua di misura della prosa (R-046 è di campagna); lo dico qui e non l'ho scelto per coerenza di tema.
  - Misura: `python3 scripts/stato_compito.py calcola R-168 --esegui` dà la percentuale; la misura vera è la colonna Accordo di `plans/esperimenti/giudice-prosa-2026-12-05/risultati/RISULTATI.md` contro 0,661, con il limite basso di Wilson sopra 0,5.
  - Criteri:
    - [x] ADR-0174 esiste e scarta il 4B con la misura · `ls plans/adr/ADR-0174-*.md && grep -q "Il 4B è scartato" plans/adr/ADR-0174-*.md`
    - [x] gli strumenti dell'esperimento ci sono · `test -f plans/esperimenti/giudice-prosa-2026-12-05/strumenti/giudice.py && test -f plans/esperimenti/giudice-prosa-2026-12-05/strumenti/misura.py && test -f plans/esperimenti/giudice-prosa-2026-12-05/strumenti/costruisci_set.py && test -f plans/esperimenti/giudice-prosa-2026-12-05/strumenti/tabella.py`
    - [x] la tabella dei risultati porta la linea di base spaCy e le cinque configurazioni del 4B · `grep -q "0,661" plans/esperimenti/giudice-prosa-2026-12-05/risultati/RISULTATI.md && grep -q "| fewshot | qualità" plans/esperimenti/giudice-prosa-2026-12-05/risultati/RISULTATI.md`
    - [x] la prova dei verdetti con il ragionamento del giudice è nel repo · `test -s plans/esperimenti/giudice-prosa-2026-12-05/PROVA-DEI-VERDETTI.md`
    - [x] nessun giudice è entrato in `scripts/` né nei sotto-comandi di `dm.py` · `! ls scripts/giudice*.py scripts/giudice_prosa*.py 2>/dev/null | grep -q . && ! grep -q "\"giudice\"" scripts/dm.py`
    - [x] il 14B è misurato e i suoi jsonl stanno in `risultati/qwen3-14b/` (v5 del kernel, 16/12) · `test -f plans/esperimenti/giudice-prosa-2026-12-05/risultati/qwen3-14b/diretto.jsonl`
- [ ] **R-159** Il set d'oro dell'instradamento degli agenti cresce ogni settimana coi casi confermati da Jfs
  - Padre: I · Resp: `sviluppatore` con `autore-documenti` · Dip: — · Dal: 2026-12-05 · Fonte: ADR-0154; scelte di Jfs del 5/12 sui casi della W49; coordinatore 5/12 · Budget: 20 · Chiude: no (lavoro ricorrente, una PR a settimana) · Milestone: continuo
  - Chiusura: ogni lunedì `raccogli_casi_agenti.py applica` porta nel set `plans/instradamento/agenti-oro.json` i casi confermati su card, rimette il tetto con l'hook invariato e aggiorna `test_oro_del_repo_numeri_di_oggi`, CHANGELOG e voce MS. La PR dichiara la misura prima e dopo e che cambia il set, non l'hook.
  - Misura: `python3 scripts/raccogli_casi_agenti.py --check` e `python3 scripts/instradamento_agenti.py --check` escono 0; W49: 28 → 34 casi.
  - Criteri:
    - [x] il set d'oro ha i casi della W49 e il suo controllo è verde · `python3 scripts/raccogli_casi_agenti.py --check`
    - [x] l'instradamento resta al tetto con il set a 34 casi · `python3 scripts/instradamento_agenti.py --check`
    - [x] i test sui numeri del set sono aggiornati · `python3 -m pytest -q scripts/tests/test_instradamento_agenti.py scripts/tests/test_eval_componenti.py`

- [ ] **R-161** Ogni script e ogni test del repo gira davvero in CI, non è solo dichiarato
  - Padre: I · Canale: testing · Resp: `sviluppatore` con `autore-documenti` · Dip: — · Dal: 2026-12-05 · Fonte: Jfs 5/12, «portare in CI tutti gli script e i test» · Budget: 40 · Thread: Portare in CI tutti gli script e i test · Milestone: continuo
  - Chiusura: `scripts/copertura_ci.py` mette ogni script `.py` di `scripts/`, ogni `.sh` tracciato e ogni test fuori da `scripts/tests` in A (un workflow lo lancia, non solo con `--help`), B (i test lo coprono per almeno il 40%, da `plans/copertura-ci-misura.json`), T (uno `.sh` che la prova `scripts/tests/bats/sh_con_finti.bats` (R-183; in origine un test pytest) lancia con i comandi di sistema finti, da `plans/copertura-ci-sh-provati.json`), E (esente, con la ragione in `plans/copertura-ci-esenzioni.json`) o X (fuori da CI); `--check` esce 1 se c'è un X. Il job `copertura-script` di `ci.yml` (canale testing, `continue-on-error`) fa `bash -n` su ogni `.sh`, `shellcheck -S warning` non bloccante (34 avvisi corretti in 11 file), lancia sei script con argomenti veri, prova il test degli scontri epici e scrive il rapporto nel riepilogo; `stampa-misurata` ha il passo `varianti_stampa`, `convertitori` il pytest dei tre test del motore PDF. Corretto un difetto vero di `varianti_stampa.py` («cannot save with zero pages» con un booklet senza coppie da mettere alla cieca). Promozione a stabile dal 2026-12-19, dopo 14 giorni di verde su main (ADR-0171).
  - Misura: `python3 scripts/copertura_ci.py --check` esce 0; prima py A=82 B=104 X=17, sh A=1 X=44, test X=5 (66 file fuori da CI), dopo py A=94 B=106 E=4 X=0, sh A=3 T=38 E=4, test A=4 T=1. `python3 -m pytest scripts/tests/test_copertura_ci.py scripts/tests/test_script_eseguiti_davvero.py -q` passa (12 test); `test_sh_con_finti.py` passa (40 test, 15 s). Su main 0fa6acf7, pytest con coverage nei sottoprocessi: 4032 passati, 18 saltati, 920 s. Limiti: i tre test del motore PDF passano a vuoto senza un PDF in `data/input` (provano import e dipendenze, non l'estrazione); i 39 `.sh` del livello T partono con comandi finti, non con GPU, distrobox o rete veri, e i 4 esenti hanno solo shellcheck e `bash -n`; il job non ha ancora girato su un runner e non blocca nessuna PR.
  - Criteri:
    - [x] ogni script e ogni test ha un passo di CI o un'esenzione con la ragione misurata · `python3 scripts/copertura_ci.py --check`
    - [x] i due test nuovi sono unittest e i due corridori contano le stesse prove · `python3 -m pytest -q scripts/tests/test_i_test_girano_in_ci.py`
    - [x] i 39 `.sh` del livello T partono con i comandi finti e arrivano al loro errore · `bats scripts/tests/bats/sh_con_finti.bats` (era un test pytest, tolto da R-183)
    - [x] il job `copertura-script` è nel workflow · `grep -q "copertura-script:" .github/workflows/ci.yml`
    - [ ] il job `copertura-script` perde `continue-on-error` dopo 14 giorni di verde su main (2026-12-19) · `! awk '/^  copertura-script:/{f=1} f&&/continue-on-error/{print;exit}' .github/workflows/ci.yml | grep -q .`

- [ ] **R-162** Secondo asse delle immagini: video e audio generati, misurati come le immagini
  - Padre: I · Canale: unstable · Resp: `art-director` con `sviluppatore`, poi `autore-documenti` · Dip: R-050 · Dal: 2026-12-05 · Fonte: verifica del PDF «Confronto AI multimodale Kaggle vs Gemini» (RAPPORTO.md in `/mnt/project-files/multimodale-kaggle-gemini-2026-12-05/`), seconda verifica chiesta da Jfs il 5/12, via del coordinatore 5/12 10:19 · Budget: 15 · Thread: Verificare il documento sulla generazione multimodale · Milestone: continuo
  - Chiusura: R-163, R-164, R-165 e R-166 sono chiusi o fermati con il motivo scritto; un ADR dice quali motori video e audio restano, con licenza dei pesi (ADR-0019), misura e voto cieco di Jfs (ADR-0093). Vincoli di tutto il ramo: solo Kaggle e ZeroGPU, mai servizi che chiedono la carta; nessuna opera protetta nei prompt; le immagini dei PG non vanno su Kaggle senza il sì di Jfs; le uscite restano in `/mnt/project-files/` e non entrano nel canone.
  - Misura: non verificabile: il nodo raccoglie i quattro figli e si chiude con loro; lo script di misura comune non esiste ancora.
  - Criteri:
    - [x] i nodi R-162…R-166 sono nel piano e il registro è integro · `python3 scripts/piano_ripresa.py --check`
    - [ ] R-163 chiuso: la baseline Gemini di Jfs è arrivata · `grep -q '^- \[x\] \*\*R-163\*\*' plans/PIANO-RIPRESA-ORCHESTRATA.md`
    - [ ] R-164 chiuso, anche con il fallimento misurato · `grep -q '^- \[x\] \*\*R-164\*\*' plans/PIANO-RIPRESA-ORCHESTRATA.md`
    - [ ] R-165 chiuso · `grep -q '^- \[x\] \*\*R-165\*\*' plans/PIANO-RIPRESA-ORCHESTRATA.md`
    - [ ] R-166 chiuso o fermato con il motivo · `grep -q '^- \[x\] \*\*R-166\*\*' plans/PIANO-RIPRESA-ORCHESTRATA.md`
    - [ ] un ADR dice quali motori video e audio restano · `grep -lq 'R-162' plans/adr/*.md`

- [!] **R-163** Baseline Gemini per video e musica: 6 clip Omni e 6 brani Lyria generati a mano da Jfs
  - Padre: I · Resp: Jfs per la generazione, poi `art-director` · Dip: — · Dal: 2026-12-05 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGJd64R3gYzA9PVxRd9s4Z1z · Fonte: scelta di Jfs sulla card («Sì, video e audio»), via del coordinatore 5/12 10:19 · Budget: 10 · Thread: Verificare il documento sulla generazione multimodale · Milestone: continuo
  - Chiusura: lo zip `baseline-gemini-r163.zip` e il registro compilato sono in `/mnt/project-files/baseline-gemini-r163/`, generati con la scheda `SCHEDA-BASELINE-GEMINI-R163.md` (sei scene del Drappo di Tarsilia, nessun personaggio giocante, una generazione per prompt). Le uscite portano SynthID e non entrano nel repo.
  - Misura: non verificabile: la generazione è manuale nell'app Gemini e il numero di clip Omni al giorno del piano Plus non ha una fonte; il nodo si chiude quando lo zip c'è.

- [ ] **R-164** Video su Kaggle T4: prima Wan, poi Kandinsky, da provare con rischio alto
  - Padre: I · Canale: unstable · Resp: `sviluppatore` con `art-director` · Dip: — · Dal: 2026-12-05 · Fonte: via del coordinatore 5/12 10:19 («da provare, rischio alto su T4»); README di Wan 2.2 (almeno 24 GB anche con l'offload), Kandinsky 6 Lite in bf16 con encoder Qwen2.5-VL, che la T4 non esegue in modo nativo · Budget: 25 · Thread: Verificare il documento sulla generazione multimodale · Milestone: continuo
  - Chiusura: la prima prova è di fattibilità. Per ogni motore, un kernel Kaggle carica i pesi e prova a generare V1 della scheda R-163; l'esito atteso è un fallimento (memoria esaurita o bf16 non supportato), e si scrive misurato: VRAM di picco, RAM, secondi, errore letterale. Solo se un motore genera una clip si passa alla qualità (VBench sulle dimensioni che girano su T4, distanza DINOv2 dalla tavola) e al confronto con R-163. Se falliscono entrambi, il nodo si chiude con il fallimento misurato e il video resta a Gemini.
  - Misura: non verificabile: lo script della prova di fattibilità non esiste ancora; il kernel passa da `scripts/gpu_orchestra.py` (R-155) quando l'adattatore Kaggle regge.

- [ ] **R-165** Musica su Kaggle T4 con ACE-Step 1.5, primo candidato per l'audio
  - Padre: I · Canale: unstable · Resp: `sviluppatore` con `art-director` · Dip: — · Dal: 2026-12-05 · Fonte: via del coordinatore 5/12 10:19 («ACE-Step resta il primo candidato»); pesi `ACE-Music/Ace-Step1.5` su Hugging Face · Budget: 20 · Thread: Verificare il documento sulla generazione multimodale · Milestone: continuo
  - Chiusura: i sei prompt M1-M6 della scheda R-163 generati su Kaggle, un brano da 30 secondi ciascuno, con seme, tempo e VRAM annotati; licenza dei pesi letta all'origine e registrata (ADR-0019); misura CLAP sull'aderenza al prompt e FAD fra il gruppo ACE-Step e il gruppo Lyria, dichiarato indicativo con sei campioni; voto cieco di Jfs.
  - Misura: non verificabile: lo script di generazione e misura non esiste ancora, e il confronto aspetta lo zip di R-163.

- [ ] **R-166** Effetti sonori con Stable Audio 3 Small SFX, dopo la licenza
  - Padre: I · Canale: unstable · Resp: `sviluppatore` con `art-director` · Dip: R-165 · Dal: 2026-12-05 · Fonte: verifica del 5/12 (567.573.761 parametri; Stability Community License con soglia di 1 M$ di ricavi) · Budget: 15 · Thread: Verificare il documento sulla generazione multimodale · Milestone: continuo
  - Chiusura: quando il nodo parte si apre una card a Jfs sulla licenza (soglia di 1 M$, obblighi di attribuzione); con il suo sì, gli effetti d'ambiente delle sei clip di R-163 generati su Kaggle e confrontati con l'audio delle clip Gemini (CLAP, ascolto cieco). Con il no, il nodo si chiude e gli effetti restano a Stable Audio Open o a nessun motore.
  - Misura: non verificabile: la scelta sulla licenza non è ancora fatta e lo script non esiste.

- [x] **R-214** Regole complete: gli incantesimi 3.5 che PCGen non ha, da srd.dndtools.org
  - Padre: D · Resp: thread di rilascio con `regolista` · Dip: R-176 · Dal: 2026-12-09 · Fonte: ADR-0126; richiesta di Jfs del 9/12; pagine degli incantesimi di srd.dndtools.org (24 raggiungibili, una sola fonte) · Milestone: v1.2.0 · Visto: #744 · 406b43f2 · 2026-12-17 · claude
  - Chiusura: `estrai_liste_dndtools.py` scrive `sistemi/dnd35/dati/liste_incantesimi_dndtools.toml` con i 152 incantesimi che né l'SRD né PCGen hanno (nome, scuola, livello per classe o dominio); `verifica_scheda` li legge come le liste dei manuali e il generatore ne prende la scuola. Nove pagine di manuali rispondono 404 e restano non misurate.
  - Misura: `python3 plans/esperimenti/incantesimi-35-2026-11-12/estrai_liste_dndtools.py PAGINE --check` esce 0; `python3 -m pytest -q scripts/tests/test_liste_dndtools.py` passa; violazioni e non verificabili su `Bestiario` e `Bestiario 0*/` dichiarati prima e dopo nella PR.
  - Criteri:
    - [ ] i 152 incantesimi sono nei dati e `verifica_scheda` e il generatore li leggono · `python3 -m pytest -q scripts/tests/test_liste_dndtools.py`

- [ ] **R-170** Nei PDF dei booklet le citazioni rientrate sotto una voce d'elenco non stampano più il segno `>`
  - Padre: B · Canale: testing · Resp: `sviluppatore` con `autore-documenti` · Dip: — · Dal: 2026-12-05 · Fonte: coordinatore 5/12, dalla ricerca R-169 (PR #658), che ha trovato di passaggio 38 righe con il `>` stampato nei PDF del 3/12 (SERATA p. 12, VOLUME pp. 37, 38 e 264) · Budget: 10 · Milestone: v1.5.0
  - Chiusura: `md_to_typ` in `scripts/export_booklet_typst.py` riconosce la citazione anche rientrata (ramo blockquote e regex `_BLOCCO`) e dopo il riquadro la voce numerata porta il numero del sorgente, perché in Typst un blocco a colonna 0 chiude l'enumerazione e la voce dopo ripartirebbe da 1; sui 23 manifest (`--all`) i segni `>` stampati passano da 77 a 0 e cambiano tre booklet dell'arco 07; otto test in `scripts/tests/test_citazioni_rientrate.py`.
  - Misura: `python3 -m pytest -q scripts/tests/test_citazioni_rientrate.py` passa (7 test); sul sorgente Typst dei 23 manifest i segni `>` stampati sono 0 (erano 77), e i PDF ricompilati di ARC07 (VOLUME 293 pagine, SERATA 182, TERROS 66) ne hanno 0 con le pagine invariate.
  - Criteri:
    - [x] `md_to_typ` riconosce la citazione rientrata e la voce dopo il riquadro porta il numero del sorgente, con gli otto test · `python3 -m pytest -q scripts/tests/test_citazioni_rientrate.py`
    - [x] sul sorgente Typst dei 23 manifest i segni `>` stampati passano da 77 a 0, con le pagine dei PDF di ARC07 invariate

- [ ] **R-287** I booklet portano nel margine esterno la linguetta della sezione e del capitolo, e il carattere è misurato contro gli AP
  - Padre: B · Canale: testing · Resp: `impaginatore` con `autore-documenti` · Dip: — · Dal: 2026-12-18 · Fonte: Jfs 18/12 06:13-06:17 («il carattere scelto è leggibile […] misurandolo con gli AP Paizo e Wizards», «nelle pagine destre degli AP […] c'è un fregio con la sezione dell'avventura e sotto il capitolo») · Budget: 10 · Milestone: v1.5.0
  - Chiusura: `fregio-margine` nel tema typst disegna nel margine esterno una linguetta con il titolo del volume e il numero del capitolo, solo sulle pagine destre (`fregio=entrambe` anche a sinistra, `fregio=nessuno` il libro di prima); il carattere EB Garamond resta, con il verdetto in `plans/esperimenti/fregio-margine-2026-12-18/MISURE.md` (ADR-0184); la linguetta del Paizo (angolo, un colore per sezione, solo a destra) e l'etichetta di Wizards (ruotata, su tutte le pagine) sono misurate sui PDF originali, che restano in /mnt.
  - Misura: `python3 scripts/misura_fregio.py NUOVO.pdf --base MAIN.pdf --check` esce 0 sul volume ARC07 (303 = 303 pagine) e sulla serata (152 = 152): testo orizzontale identico a main, linguetta a 5 mm dal bordo, contrasto 6,6, nessun contenuto sotto; `python3 scripts/misura_stampa.py` dà gli stessi numeri di main; l'altezza della x è 4,2 pt contro 3,12 (Paizo) e 3,96 (Wizards).
  - Criteri:
    - [x] la linguetta sta nel margine esterno, fuori dall'area stampabile non esce, e il corpo di ogni pagina è identico a main · `python3 -m pytest -q scripts/tests/test_misura_fregio.py -k "linguetta or corpo_uguale or check_esce"`
    - [x] il carattere è misurato contro i due AP con il metodo e i limiti dichiarati · `python3 -m pytest -q scripts/tests/test_misura_fregio.py -k carattere`
    - [ ] Jfs sceglie il lato (solo destre, come Paizo, o entrambe, come Wizards) e il nome da mettere nella linguetta · `non verificabile: la scelta sta su card`


- [ ] **R-289** Le tabelle dei booklet che stanno in una colonna non si spezzano fra due colonne
  - Padre: B · Canale: testing · Resp: `impaginatore` con `autore-documenti` · Dip: — · Dal: 2026-12-18 · Fonte: Jfs 18/12 14:59, voto cieco del fascicolo R-169 (coppie 1 e 24: «la tabella su due colonne invece che su una») · Budget: 4 · Milestone: v1.5.0
  - Chiusura: nel tema typst una tabella da tre colonne in su scavalca a tutta pagina (scelta di Jfs 18/12 su card); a due colonne, se in colonna è più alta di 12 cm e a tutta pagina ci sta, scavalca; la tabella molto lunga scorre come prima (ADR-0185).
  - Misura: nel volume dell'arco 07 le pagine restano 303, 34 pagine rifatte, `misura_stampa` sotto i tetti; il test compila il tema e legge in quale colonna cadono le righe.
  - Criteri:
    - [x] una tabella a tre colonne messa a metà colonna comincia sempre alla stessa x, cioè non si spezza fra le colonne · `python3 -m pytest -q scripts/tests/test_tabella_colonna.py`
    - [ ] Jfs rivede le due pagine (volume dell'arco, «Chi sgancia» e le contingenze) · `non verificabile: la rilettura sta a Jfs`

- [ ] **R-291** Le tabelle da una a tre colonne restano in colonna, come negli AP: scavalcano solo se in colonna sono più alte di 12 cm
  - Padre: B · Canale: testing · Resp: `impaginatore` con `autore-documenti` · Dip: R-289 · Dal: 2026-12-18 · Fonte: Jfs 18/12 card «Come gli AP, con guardia 12 cm» · Budget: 4 · Milestone: v1.5.0
  - Chiusura: nel tema typst la funzione `tabella` non scavalca più da tre colonne in su né per rapporto 1,8 (tolte `TABELLA-COLONNE-LARGHE` e `TABELLA-SOGLIA`); da una a tre colonne scavalca solo se in colonna è più alta di 12 cm e a tutta pagina ci sta come float (non oltre 20 cm). Da quattro colonne in su resta come prima. Il marcatore `<!-- tabella: larga -->` o `colonna` vince sempre (ADR-0185 superata in parte).
  - Misura: sul volume dell'arco 07 le tabelle misurate in due colonne sono 241 (di 271): prima 214 a tutta pagina e 27 in colonna, dopo 128 e 113; 86 passano da tutta pagina a colonna, nessuna il contrario; restano 10 tabelle in colonna più alte di una colonna (oltre 25,6 cm), che si spezzano come prima; `python3 scripts/misura_stampa.py --tutti --check` esce 0 sui 22 booklet, e `python3 scripts/validate_booklets.py --stampa` esce 0 (22 manifest compilati davvero).
  - Criteri:
    - [x] una tabella da tre colonne bassa resta in colonna, una da due o tre colonne in colonna più alta di 12 cm scavalca, e il tema di main fallisce questi test · `python3 -m pytest -q scripts/tests/test_booklets.py scripts/tests/test_tabella_colonna.py`
    - [ ] Jfs rivede le pagine · `non verificabile: la rilettura sta a Jfs`
- [x] **R-212** Regole complete: la classe base Ninja (Complete Adventurer) entra in `classi_manuali.toml`
  - Padre: D · Resp: thread di rilascio con `regolista` · Dip: R-176 · Dal: 2026-12-09 · Fonte: ADR-0126; richiesta di Jfs del 9/12; srd.dndtools.org/srd/classes/baseCad/ninja.html (pagina fuori sitemap, una sola fonte) · Milestone: v1.2.0 · Visto: #741 · 9a23a996 · 2026-12-16 · claude
  - Chiusura: `estrai_classi.py scarica` prende anche le pagine che l'indice collega e la sitemap non elenca (`FUORI_SITEMAP`), `classi_manuali.toml` ha la classe Ninja (d6, BAB 3/4, Riflessi, 6 punti abilità, 20 livelli) e il resto del file è identico; la classe ha una sola fonte e resta dichiarata tale.
  - Misura: `python3 plans/esperimenti/classi-manuali-35-2026-11-12/estrai_classi.py PAGINE --pcgen CLONE --check` esce 0 (PCGen d353e9b); il conto passa da 658 a 659 classi, 658 voci invariate.
  - Criteri:
    - [ ] la classe Ninja entra nei conti della progressione con i numeri della pagina · `python3 -m pytest -q scripts/tests/test_verifica_scheda.py -k classe_dei_manuali`

- [x] **R-213** Regole complete: la classe di prestigio Lord of Tides (Sandstorm) entra in `classi_manuali.toml`
  - Padre: D · Resp: thread di rilascio con `regolista` · Dip: R-212 · Dal: 2026-12-09 · Fonte: ADR-0126; richiesta di Jfs del 9/12; srd.dndtools.org/srd/classes/prestigeSand/lordOfTides.html (l'indice collega `lordofTides.html`, che risponde 404; una sola fonte) · Milestone: v1.2.0 · Visto: #742 · 5214910d · 2026-12-16 · claude
  - Chiusura: `FUORI_SITEMAP` di `estrai_classi.py` ha la pagina vera e `classi_manuali.toml` ha il Lord of Tides (d8, BAB 3/4, Tempra e Volontà, 4 punti abilità, 10 livelli); il resto del file è identico. I requisiti di ingresso (Sopravvivenza 8, talento Scorpion's Resolve, incantesimi divini di 2° grado) restano fuori da `prestigio.toml`, che viene da PCGen e non ha la classe.
  - Misura: `estrai_classi.py PAGINE --pcgen CLONE --check` esce 0 (PCGen d353e9b); il conto passa da 659 a 660 classi, 659 voci invariate.
  - Criteri:
    - [ ] il Lord of Tides entra nei conti della progressione con i numeri della pagina · `python3 -m pytest -q scripts/tests/test_verifica_scheda.py -k classe_dei_manuali`

Il **Canale** (`Canale: unstable | testing | stable`) è il canale di arrivo del nodo, secondo ADR-0099. `--check` boccia un valore sconosciuto e un nodo `stable` che non dipende da uno `testing` o che ha una Misura senza comando: si arriva a stable solo da testing. Che un componente sia prima passato da unstable non lo vede nessun controllo, lo dichiara la Chiusura del nodo testing. Le **release** sono quelle di ADR-0100: solo da `main`, con `release.yml` che rifiuta un commit fuori dalla storia di `main`, e Sigstore sulla provenienza. Il ramo `main` è il canale stable del repo; i canali sono dei componenti, non dei rami di git.

**Che cosa è codice e che cosa no** (2026-12-02, nella #560). Una riga `[ ]` resta tale finché il Visto non ha una prova di merge: il codice scritto non chiude il punto.

| Punto | Costruito | Prova | Non costruito o non eseguito |
|---|---|---|---|
| R-100 | `piano_ripresa.py --hook` su `git push` (in `.claude/settings.json`), `--nodo-in` | `test_piano_ripresa.py::Hook` | l'avvio del thread senza «Nodo:» nelle istruzioni: dipende dal coordinatore, nessun hook lo vede |
| R-101 | `.github/workflows/piano.yml` job `controlli` e `visto` | sintassi YAML letta da PyYAML | mai girato su GitHub; il job `visto` apre una PR e richiede il permesso «Allow GitHub Actions to create pull requests» |
| R-102 | `--visto NODO PR SHA CHI` | `test_visto_al_merge` | |
| R-103, R-104 | job `lunedi` (`--stato`, `--potatura`, `--ricostruisci`, `--rientro`, `--misura-mensile`) nel riepilogo | i singoli modi hanno test | il job non è mai girato; non confronta con thread e card, solo con git |
| R-105 | blocchi `piano:inizio`/`piano:fine` nel README, `--cruscotto`, `--aggiorna-readme`, `--check-readme` | `test_cruscotto_readme` | |
| R-107 | `--diff-nodo` nel job `controlli` | `test_diff_nodo` | |
| R-109 | campo `Budget`, avviso in `--check` | `test_avviso_budget_solo_conteggio` | nessun punto ha ancora il Budget; il conteggio dei token letti non si misura |
| R-110 | `--ramo R-nnn` o `--ramo ONDATA` | `test_ramo_nodo_e_ondata` | |
| R-111 | campo `Ramo: campagna` e controllo in `--check` | `test_campagna_non_blocca_la_piattaforma` | |
| R-112, R-113, R-114 | `--potatura`, `--ricostruisci`, `--misura-mensile` | un test ciascuno | `--ricostruisci` non scrive: segnala soltanto |
| R-123 | `piano.yml` fissato per SHA | `test_il_workflow_chiama_solo_modi_che_esistono` | gli altri workflow |
| R-119..R-122 | campo `Canale` e controllo in `--check`, `--promozioni` e `--proponi`, job `promozioni` di `piano.yml` | `test_canali_si_sale_di_uno`, `test_promozione_unstable_testing_per_urgenza`, `test_promozione_ferma_per_blocchi_e_sotto_aperto`, `test_promozione_a_stable_vuole_corse_e_visto_di_jfs`, `test_proponi_scrive_solo_il_nodo_e_non_due_volte` | nessuna promozione è avvenuta: i nodi sono aperti, e non c'è un controllo che vieti un tag fuori da main oltre a quello già in `release.yml` |
| R-106, R-108 | niente | | le deroghe come nodi e la coda di merge generata restano da fare |

## 9-quinquies. Sei difese del sistema (approvate da Jfs il 2/12, perimetro chiuso)

Dopo queste sei il perimetro non cresce: il resto lo decide la misura mensile (R-114).

1. **Interruttore di emergenza.** `PIANO_RIPRESA_OFF=1` nell'ambiente, o un file `.piano-off` nella radice (ignorato da git), spengono l'hook senza una PR. Per la CI c'è la variabile del repository `PIANO_OFF=1`, che i job di `piano.yml` rispettano. Il rollback è: spegnere, aprire una PR che corregge, riaccendere. Un errore interno dell'hook lascia già passare il push.
2. **Ordine di costruzione.** Gli automatismi nascono prima dei punti che controllano, e il primo giorno sono in sola segnalazione: nel piano l'ordine è lo script e i test (R-100), il workflow (R-101), poi il resto. Un controllo nuovo entra come avviso e diventa blocco solo dopo il periodo di testing di R-119 e R-120. Un test (`test_il_workflow_chiama_solo_modi_che_esistono`) fa fallire la CI se `piano.yml` chiama un'opzione che lo script non ha ancora, o un'azione non fissata per SHA; l'ordine è controllato da `--check`: un punto non può essere in corso né fatto se una sua dipendenza non è chiusa (test `test_ordine_di_costruzione`), e R-119 dipende da R-100 e R-101. Che un controllo nuovo parta come avviso resta una regola di processo: oggi il job `controlli` blocca già la PR, e `PIANO_OFF` è la via d'uscita.
3. **Schema versionato.** L'intestazione dice `**Schema**: 1`; `--check` boccia un piano il cui schema non è quello dello script, e una modifica al formato porta nella stessa PR la migrazione scritta qui sotto. Oggi esiste solo lo schema 1, quindi nessuna migrazione.
4. **Conflitti sul file unico.** Il file resta uno solo: la scelta contraria costerebbe novanta file e un indice da tenere allineato. La difesa è lo scrittore unico (il coordinatore) e `--diff-nodo` nel job `controlli` di `piano.yml`, che boccia una PR che tocca righe di altri nodi (test `test_diff_nodo`). Se la misura mensile mostra conflitti, il punto si riapre con una card.
5. **Sicurezza della action.** `piano.yml` parte con `contents: read`; il solo job che scrive (`visto`) alza i permessi da sé; il token non viene stampato. Le azioni di `piano.yml` sono fissate per SHA (con il tag in commento) e un test lo controlla; gli altri workflow usano ancora i tag, e il nodo R-123 li porta tutti allo stesso standard.
6. **Il coordinatore non è un punto unico di guasto.** Lo stato sta nel registro, nelle voci di `plans/MEMORIA-STORICA.md` e nella coda dei thread, non nella memoria della sessione. `--stato` e `--rientro` lo ricostruiscono da questi file. Verificato solo che i comandi girano sul repo; non è stato provato con un coordinatore nuovo.

## 9-sexies. La promozione dei canali è automatica fin dove si può

Jfs (2/12, 09:44) chiede che il passaggio unstable → testing → stable segua il metodo di Debian o di Fedora, se è applicabile. È applicabile in parte, e il piano dice quale parte.

| Debian e Fedora | Qui | Applicabile |
|---|---|---|
| britney: un pacchetto sale da unstable a testing dopo N giorni, N per urgenza (low 10, medium 5, high 2) | `Urgenza:` sul nodo (default medium) e gli stessi N, contati dal Visto del nodo del canale di sotto | sì, valori di Debian |
| autopkgtest e bug critici: non sale se rompe qualcosa | il canale di sotto è chiuso, il nodo non è `[!]`, nessun 🔴 o bug con etichetta `bloccante` che citi il nodo, nessuna misura peggiore | in parte: 🔴, bug e misure si passano allo script (`--blocchi`), non li legge da solo |
| Bodhi: l'aggiornamento va in stable con tempo in testing e karma positivo | stable vuole almeno 14 giorni, 10 corse su `main` (ADR-0099) e `Ok: Jfs` sul nodo | sì, con il karma ridotto al visto di Jfs: un solo manutentore |
| «excuses»: perché un pacchetto non migra | `piano_ripresa.py --promozioni` stampa per ogni nodo PRONTO o il motivo del blocco; il job lo mette nel riepilogo del lunedì | sì |
| migrazione automatica | lo script non cambia il canale e non unisce niente: scrive `Promozione: data` sul nodo in una PR in bozza, e la PR passa dalla coda di merge del coordinatore | in parte, di proposito: ADR-0099 vuole l'ok del DM |

I valori di N vengono da Debian perché sono lo standard di fatto (regola 6 di AGENTS.md) e il repo non ha ancora una misura propria dei falsi allarmi: R-114 dirà se vanno cambiati. Per stable vale il maggiore fra l'età dell'urgenza e 14 giorni. Il job `promozioni` di `piano.yml` gira il lunedì e a richiesta; le corse su `main` sono quelle del workflow `piano.yml`, quindi per componenti che non toccano il piano il numero è un indizio, non una prova, e il bloccante vero resta `Ok: Jfs`.

**Non fatto**: il job non è mai girato su GitHub, la lettura delle etichette `bloccante` non è provata, e la misura peggiore del canale di sotto non la calcola nessuno, la dichiara chi apre la PR. Il rilascio resta legato a stable (ADR-0100).

## 9-ter. Albero o grafo, consenso, e le falle logiche

**Albero o grafo.** Un albero puro non regge: i punti hanno dipendenze che attraversano le ondate (R-035 dipende
da R-080, R-084 da R-091) e un albero le proibisce. Regge un DAG a due livelli: l'albero dei `Padre` dice dove
sta un punto e chi lo contiene, gli archi `Dip` dicono che cosa deve venire prima. Entrambi senza cicli, e
`--check` lo verifica sui due.

**Algoritmi di consenso.** Raft, Paxos e simili servono quando più nodi scrivono in parallelo su una rete che
perde messaggi, senza un ordine comune. Qui l'ordine lo dà git: un ramo, una PR, un merge alla volta deciso dal
coordinatore. Non si applicano e adottarli sarebbe un costo senza guadagno. Si applicano due idee più
semplici: lo stato è una funzione deterministica del registro (le ondate si calcolano, non si scrivono), e un
`Visto` si aggiunge e non si toglie, come un insieme che cresce, per cui due rami che chiudono punti diversi
si fondono senza conflitto se stanno su righe diverse. Un `[x]` che torna `[ ]` è un fatto da motivare nella
voce di coda.

**Le falle, con la correzione.**

| # | Falla | Come si manifesta | Correzione | Punto |
|---|---|---|---|---|
| F1 | Deriva fra file e realtà: il piano dice una cosa e il repo un'altra | un punto `[ ]` già fatto in una PR; PR #539, #541, #542 nel registro e non nel piano | `--github` nella routine, `Misura` con un comando che si rilancia, `Visto` con prova | R-091, R-094 |
| F2 | Thread non agganciati: lavoro che il piano non conosce | un thread parte e non lascia un punto | regola 7 e `--thread` | R-095 |
| F3 | Punti chiusi senza prova | `[x]` messo sulla parola | `Visto` con `#PR` o SHA, rifiutato da `--check` | R-093 |
| F4 | Scritture concorrenti sullo stesso file | due PR toccano la stessa riga e una perde | un punto, una riga di stato; il coordinatore ordina i merge; `Visto` si aggiunge, non si riscrive | regola 8 |
| F5 | Markdown come fonte: un refuso nel parser fa sparire punti | un titolo mal formato non viene letto | `--check` conta i punti (non deve calare) e il test sul piano vero; registro JSON solo se la misura lo giustifica | R-096 |
| F6 | Il grafo e le tabelle si sfasano dal registro | un diagramma disegnato a mano | il Mermaid si genera da `--mermaid`, mai a mano, e un controllo lo confronta | R-094 |
| F7 | Piani superati restano vivi | un punto la cui premessa è cambiata resta `[ ]` | il punto superato resta spuntato con la riga `Chiusura` che dice da cosa è superato (regola 4); età massima sotto soglia | R-092 |
| F8 | Il numero cala senza che nessuno lo veda | si toglie un punto per «pulizia» | un numero non si riusa; il conteggio dei punti entra nella misura della routine e non deve calare | R-091 |

Limiti dichiarati: `--thread` confronta titoli, quindi un thread rinominato risulta non agganciato finché non si
aggiorna il campo `Thread`; il `Visto` prova che un numero di PR o uno SHA esiste nel testo, non che sia
unito: quello lo dice la `Misura` del punto, rilanciabile.

## 10. Misure di partenza (2026-12-02)

Le scrive e le rinnova `python3 scripts/piano_ripresa.py`; qui restano i numeri del primo giorno, per
poterli confrontare. Si rinnovano alla revisione di R-092, non a ogni modifica.

| Misura | Valore | Come si legge |
|---|---|---|
| Punti | vedi `--json` | tutti con responsabile, dipendenze, data, chiusura e misura |
| Chiusi | 3 | R-001, R-002, R-003 |
| `non verificabile` dichiarati | vedi `--json` | un punto che non si può provare è un debito, non un difetto |
| Fermi su Jfs (`[!]`) | vedi `--json` | l'attesa di Jfs è la coda più lunga |
| Età massima dei punti aperti | vedi `--json` | soglia di 30 giorni come per le PR |

## 11. Come si migliora

La regola è quella degli altri standard del repo (ADR-0056, ADR-0152): una norma senza misura non esiste,
e la misura si ritocca solo contro un numero. Si cambia il formato se `--check` boccia troppo spesso per
cose che non sono errori, o se un punto resta senza chiudersi perché la `Chiusura` era ambigua. In
quel caso si apre un punto R-nnn, non si corregge in silenzio.
