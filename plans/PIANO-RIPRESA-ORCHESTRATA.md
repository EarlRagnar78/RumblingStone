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
| `Padre` | dove sta il punto nell'albero: una ondata (A-J) o un altro punto. Un punto senza padre è orfano e `--check` lo rifiuta |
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
| J | Drammaturgia e voce: la voce segue il pilastro guida, le tinte degli archi, la stampa in bozza | un thread per lotto, da `PIANO-RIFORMA-DRAMMATURGIA-E-SKILL` | `autore-documenti` (norme), `integratore-dm` e `impaginatore` (stampa), `autore-prosa-gioco`, `lettore-a-freddo` |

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
  - Stato 2026-12-22: il comando c'è, in canale testing e non bloccante in CI; `--check` esce 0 (tre esecuzioni della suite, nessun doppione). Di novembre è spiegata la parte dovuta al tempo per prova, con la causa trovata per un blocco su tre ([misura](esperimenti/piattaforma-2026-12-22/MISURE.md)). Resta la routine settimanale; R-010 è aperto.
  - Criteri:
    - [x] `--check` dice quante volte i workflow eseguono la suite e perché, ed esce 0 · `python3 scripts/misura_piattaforma.py --check`
    - [x] il comando ha i suoi test · `python3 -m pytest -q scripts/tests/test_misura_piattaforma.py`
    - [x] la misura sul passo pytest di novembre è nel repo, con i suoi limiti · `test -f plans/esperimenti/piattaforma-2026-12-22/MISURE.md`
    - [ ] la routine settimanale lancia il comando sull'ultimo run di `main` e lo confronta col precedente · `non verificabile: la routine settimanale non lo lancia ancora`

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

- [ ] **R-336** Indice di una pagina e rimandi senza «§» nei booklet da stampa
  - Padre: B · Canale: unstable · Resp: `sviluppatore` con `autore-documenti` · Dip: — · Dal: 2026-12-22 · Fonte: Jfs 22/12 nel thread «Chiudere il piano standard stampa» (cmsg_019sykApdKEBBe8D8NJyiFEGKPorvi1roQxoGoYWZxExnE, cmsg_019sykApdKEBBe8D8NJyiFEGNgvvz7d8fLkW11bGeB2PXH, cmsg_019sykApdKEBBe8D8NJyiFEGHSGHfjYQBqJutJ6bMynZZJ) · Budget: 40 · Thread: Chiudere il piano standard stampa · Milestone: v1.6.0
  - Chiusura: l'indice dei booklet porta titoli brevi su due livelli, senza EL né GS; il livello sta accanto al titolo nella pagina; in stampa i rimandi danno la pagina al posto del «§», che resta nei sorgenti (ADR-0198). Il volume d'arco tiene `indice_profondita: 1`.
  - Misura: `python3 scripts/misura_stampa.py --tutti --check`; PDF composti prima e dopo il 22/12. Sessione di Terros 68 → 66 pagine e indice 3 → 1; volume d'arco ARC-07 320 → 320; Drappo del DM 91 → 87 e indice 6 → 3.
  - Criteri:
    - [x] la conversione ha i suoi test, con il rimando ambiguo che si segnala · `python3 -m pytest -q scripts/tests/test_indice_stampa.py`
    - [x] le misure di stampa passano sui tetti, ordine compreso · `python3 scripts/misura_stampa.py --tutti --check`
    - [x] il catalogo dei mostri è allineato senza il master DEF-1 · `python3 scripts/build_monster_catalog.py --check`
    - [ ] Jfs ha letto l'indice stampato · `non verificabile: la risposta sta nella chat`

- [x] **R-169** Un misuratore automatico della qualità editoriale dei booklet, accanto al cieco di Jfs e mai al suo posto
  - Padre: B · Canale: unstable · Resp: `sviluppatore` con `autore-documenti`, Jfs per il fascicolo cieco · Dip: — · Dal: 2026-12-05 · Fonte: Jfs 5/12 11:35, «un misuratore automatico di standard editoriale per i booklet di stampa nello stesso modo del misuratore automatico della qualità della prosa»; ricerca in `plans/esperimenti/giudice-impaginazione-2026-12-05/RICERCA.md` · Card: cmsg_019sykApdKEBBe8D8NJyiFEGQsJWDhcCidGQWWk7eRjmQP, Jfs 5/12 12:03 «Sì, dopo la prova a verità nota» · Budget: 30 · Thread: Misurare in automatico la qualità editoriale dei booklet · Milestone: v1.5.0 · Visto: #965 · 9846d2f5 · 2026-12-20 · azione piano
  - Chiusura: il giudice ha tre strati (ADR-0187): la guardia di `scripts/misura_stampa.py` con i suoi tetti in CI (fuori margine, schede spezzate, pagine corte, sovrapposizioni), i vincoli di leggibilità con fonte (occhio ≥ 1,46 mm, interlinea 1,20-1,45 e ≥ 3 volte l'occhio, 45-66 caratteri per riga, contrasto ≥ 7:1) e il voto cieco di Jfs fra le composizioni che passano i primi due; il modello visivo non decide mai. La quarta guardia, su `text.costs` di `widow` e `orphan` (typst 0.15 le impedisce con ogni valore diverso da `0%`; 0 e 0 sui due booklet dell'arco 07, misurati il 5/12), è in `misura_stampa.py --costi` e gira dentro `--check` prima della compilazione. Soddisfatta nel codice: manca solo la PR, e con lei il Visto per il [x].
  - Misura: `python3 scripts/misura_stampa.py --tutti --check` esce 0 sul tema col default nuovo (corpo 10,8 pt, box in tondo); `python3 scripts/misura_stampa.py --costi` esce 0 sul tema (nessun `text.costs`) e con `#set text(costs: (widow: 0%))` nel tema esce 1. Limiti: la guardia è testuale e non vede un valore preso da una variabile; la misura di vedove e orfane sul PDF resta fuori.
  - Criteri:
    - [x] la ricerca con le misure sui booklet dell'arco 07 è nel repo · `test -f plans/esperimenti/giudice-impaginazione-2026-12-05/RICERCA.md`
    - [x] una guardia fallisce se tema o motore portano `text.costs` di `widow` o `orphan` a `0%` · `python3 scripts/misura_stampa.py --costi`
    - [x] superato dal giudice a tre strati: il giudice VLM a 16 coppie su 20 della prova a verità nota è fallito ed è abbandonato (Qwen3-VL-8B 13/20, 8/20 e 11/20; 27B in media 9/20; bias di posizione), sostituito dal giudice a tre strati · `test -f plans/adr/ADR-0187-il-giudice-dell-impaginazione-ha-tre-strati.md`
    - [x] il fascicolo cieco 3 (22 coppie, 18/12) è votato da Jfs e il default nuovo scelto su card: variante più leggibile 16 a 4 con 2 pari · `grep -n "Fascicolo cieco 3" plans/esperimenti/giudice-impaginazione-2026-12-05/RICERCA.md`
    - [x] la guardia è verde sui 23 manifest col default nuovo: la esegue il job «Misure di stampa dei booklet» della CI, che supera il tempo di un criterio (120 s); qui il test della scheda che la faceva fallire · `python3 -m pytest -q scripts/tests/test_scheda_due_colonne.py`

- [!] **R-016** Serena e Headroom (#548): il thread «Valutare Serena e Headroom per il contesto» è fallito, la PR in bozza è in conflitto e il titolo dice ADR-0159 mentre il file è ADR-0160
  - Padre: B · Ordine: 40 · Milestone: v1.5.0
  - Resp: Jfs (riprendere o chiudere) poi thread di contesto · Dip: — · Dal: 2026-11-29 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGH36hfVn98AvKd1r4yMiFms · Fonte: audit 30/11 §1
  - Chiusura: o la PR è riallineata, con titolo e numero concordi (ADR-0159 è già su main con un altro testo), e unita con la misura di ADR-0160, oppure è chiusa con la voce di coda che dice perché.
  - Misura: `gh api repos/gsamuele78/RumblingStone/pulls/548 --jq '.state+" "+(.merged|tostring)'` non risponde più «open false».

### Standard della community al posto del fatto in casa (richiesta di Jfs del 21/12)

- [ ] **R-300** Dove c'è uno standard della community maturo, lo si adotta: censimento, classifica e una PR per sostituzione
  - Padre: B · Canale: unstable · Resp: `piattaforma`, poi `autore-documenti` · Dip: — · Dal: 2026-12-21 · Fonte: richiesta di Jfs 21/12; rapporto /mnt/project-files/standard-vs-custom-2026-12-21/RAPPORTO.md · Budget: 40 · Milestone: continuo · Thread: Sostituire le soluzioni custom con standard della community
  - Chiusura: il rapporto con 24 componenti classificati (sostituire, misurare, tenere) è letto da Jfs; ogni figlio R-301…R-310 è chiuso con la sua misura prima/dopo, oppure superato con la riga che dice da cosa. Una soluzione nostra resta solo con il motivo misurato nell'ADR-0192 (proposta) e le fonti citate. Il rapporto è solo lettura: nessuna sostituzione parte prima della scelta di Jfs.
  - Misura: `python3 scripts/piano_ripresa.py --check` esce 0 e i dieci figli sono nel piano.
  - Criteri:
    - [ ] i dieci figli sono nel piano · `test "$(grep -c '^- \[.\] \*\*R-30[1-9]\*\*\|^- \[.\] \*\*R-310\*\*' plans/PIANO-RIPRESA-ORCHESTRATA.md)" = 10`
    - [ ] l'ADR-0192 esiste con le alternative e le fonti · `grep -q "Alternative considerate" plans/adr/ADR-0192-*.md`
    - [ ] il rapporto è nel repo con la data delle fonti · `test -s docs/audit/standard-vs-custom-2026-12-21.md`

- [ ] **R-301** PyYAML al posto dei due parser YAML scritti a mano (`dmcore/config.py`, `suggest_map.py`)
  - Padre: R-300 · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: — · Dal: 2026-12-21 · Fonte: richiesta di Jfs 21/12; rapporto /mnt/project-files/standard-vs-custom-2026-12-21/RAPPORTO.md · Budget: 30 · Milestone: v1.5.0 · Thread: Sostituire le soluzioni custom con standard della community
  - Chiusura: `_parse_kv` e `parse_yaml_doc` non ci sono più, `config.py` e `suggest_map.py` leggono con `yaml.safe_load`, e i file `group.yaml` e `map_templates/*.yaml` danno lo stesso risultato di prima su tutti gli esempi del repo.
  - Misura: `python3 -m pytest -q scripts/tests/test_yaml_standard.py` passa; il confronto prima/dopo sugli 11 template dà una sola differenza, ed è una correzione: le chiavi quotate della legenda non portano più le virgolette.
  - Criteri:
    - [x] nessun parser a mano rimasto · `! grep -rnE "def (_parse_kv|parse_yaml_doc)" scripts/dmcore scripts/suggest_map.py`
    - [x] i template di mappa si leggono come prima, tranne le virgolette delle chiavi della legenda (era un difetto) · `python3 -m pytest -q scripts/tests/test_yaml_standard.py`

- [ ] **R-302** Il manifest dei tool si valida contro lo schema con `jsonschema` (scelta di Jfs 21/12), restano a mano solo i controlli semantici
  - Padre: R-300 · Canale: testing · Resp: `integratore-dm`, poi `autore-documenti` · Dip: — · Dal: 2026-12-21 · Fonte: richiesta di Jfs 21/12; card cmsg_019sykApdKEBBe8D8NJyiFEG5vynKabRmswZqyLrTP11iE (risposta: jsonschema, tutte le dipendenze nel bundle, ruote compilate incluse); rapporto /mnt/project-files/standard-vs-custom-2026-12-21/RAPPORTO.md · Budget: 30 · Milestone: v1.5.0 · Thread: Sostituire le soluzioni custom con standard della community
  - Chiusura: `tools_manifest.validate` applica `scripts/schemas/tool_manifest.schema.json` con `jsonschema` (Draft 7); restano codice id unici, `use_case` che sia una domanda e il file del tool; il banco con 22 difetti iniettati prende 22 su 22 (prima 19); `jsonschema` sta in `requirements.txt`, nel registro dei canali (testing) e nel bundle offline.
  - Misura: `python3 -m pytest -q scripts/tests/test_manifest_banco.py scripts/tests/test_tools_manifest.py` passa; misure prima e dopo in `plans/esperimenti/standard-vs-custom-2026-12-21/MISURE-R302.md`.
  - Criteri:
    - [x] il banco con difetti iniettati prende almeno quanto prima (19) · `python3 -m pytest -q scripts/tests/test_manifest_banco.py`
    - [x] le regole sugli enum non sono più copiate nel codice · `! grep -n "cat_enum\|lang_enum\|stab_enum" scripts/tools_manifest.py`
    - [x] il manifest vero conforma allo schema · `python3 scripts/tools_manifest.py --check`
    - [ ] `jsonschema` è promosso a stable (10 run su main e 14 giorni, ADR-0099) · `grep -q '"jsonschema": ("stable"' scripts/binari.py`

- [ ] **R-303** Un solo helper per GitHub (`gh api`) negli undici script che lo chiamano ognuno a modo suo
  - Padre: R-300 · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: R-301 · Dal: 2026-12-21 · Fonte: richiesta di Jfs 21/12; rapporto /mnt/project-files/standard-vs-custom-2026-12-21/RAPPORTO.md · Budget: 30 · Milestone: v1.5.0 · Thread: Sostituire le soluzioni custom con standard della community
  - Chiusura: i punti di chiamata a GitHub (`urllib` in `lavoro_in_corso.py`, `gh` in `piano_corse`, `rami_git`, `milestone_pr`, `distribuzione_allinea`, `sveglia_coordinatore` e gli altri) passano da `dmcore/gh.py` (`gitio.py` resta per git), con paginazione ed errori in un posto solo; i test usano un `gh` finto come oggi. `PyGithub` non entra (licenza LGPL).
  - Misura: `python3 -m pytest -q scripts/tests` passa e il conto dei punti di chiamata a GitHub scende da dieci script (otto con `gh api`, due con `urllib`) a uno, `dmcore/gh.py`; fuori restano `release_notes.py` (usa `gh release`, non `gh api`) e la fonte di terzi in `gpu_orchestra.py`.
  - Criteri:
    - [x] il conto dei punti di chiamata è nel repo prima della modifica · `test -s plans/esperimenti/standard-vs-custom-2026-12-21/chiamate-github-prima.txt`
    - [x] nessun `urllib.request` verso GitHub fuori dall'helper · `! grep -ln "api.github.com" scripts/*.py | grep -v gpu_orchestra` (resta solo la fonte di terzi skypilot di `gpu_orchestra.py`, che non è una nostra chiamata a GitHub)
    - [x] nessuna chiamata `gh api` fuori dall'helper · `! grep -rn '"gh", "api"' scripts --include=*.py | grep -v "tests/\|dmcore/gh.py"`
    - [x] l'helper è provato con un `gh` finto · `python3 -m pytest -q scripts/tests/test_gh.py`

- [ ] **R-304** Mutazioni con `mutmut` su formule e parser, al posto della convenzione a mano (le proprietà con `hypothesis` restano R-282)
  - Padre: R-300 · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: R-301, R-302 · Dal: 2026-12-21 · Fonte: richiesta di Jfs 21/12; rapporto /mnt/project-files/standard-vs-custom-2026-12-21/RAPPORTO.md · Budget: 30 · Milestone: v1.5.0 · Thread: Sostituire le soluzioni custom con standard della community
  - Chiusura: `mutmut` gira su `dmcore/formule.py` e sui parser dei due nodi precedenti; i mutanti sopravvissuti sono contati prima e dopo e quelli che contano diventano test; lo strumento sta fra le dipendenze di sviluppo con il suo canale.
  - Misura: `test -s plans/esperimenti/standard-vs-custom-2026-12-21/mutmut.md`: il file esiste ed è letto da Jfs.
  - Dipendenza da R-302: solo formale per il lavoro fatto. Le mutazioni girano sul parser del manifest com'è su `main` (`tools_manifest.validate`); a R-302 resta aperta solo la promozione di `jsonschema` a stable, che cambia la voce in `binari.CANALI` e non quel codice. Il nodo non si chiude comunque prima di R-302.
  - Criteri:
    - [x] il conto prima e dopo è nel repo · `test -s plans/esperimenti/standard-vs-custom-2026-12-21/mutmut.md`
    - [x] il canale di `mutmut` è nel registro (`binari.CANALI`) ed è fissato fra le dipendenze di sviluppo · `grep -q '"mutmut": ("' scripts/binari.py && grep -q '^mutmut==' requirements-dev.txt`

- [ ] **R-305** Server MCP con l'SDK ufficiale accanto a quello a mano: banco di prova in CI, canale testing, poi stable al posto del server a mano
  - Padre: R-300 · Canale: testing · Resp: `piattaforma` → `integratore-dm` → `review:code-reviewer` → `autore-documenti` · Dip: R-235 · Dal: 2026-12-21 · Fonte: Jfs 21/12, 14:01 e 14:03Z (card …WJ8e… chiusa su «misurare prima il bundle»); rapporto /mnt/project-files/standard-vs-custom-2026-12-21/RAPPORTO.md · Budget: 60 · Milestone: v1.6.0 · Thread: Sostituire le soluzioni custom con standard della community
  - Chiusura: `scripts/mcp_server_sdk.py` (SDK `mcp==2.4.0`, `requirements-mcp-sdk.txt`) serve gli stessi tool dello stesso `dmcore.esecutore` del server a mano; il job `mcp-sdk` della CI misura parità, avvio e costo, e il job `mcp-sdk-bundle` scarica le ruote per quattro piattaforme (manylinux x86_64 e aarch64, macOS arm64, Windows) e conta numero, peso e ruote compilate; tutto non bloccante (canale testing, ADR-0099, `binari.CANALI`).
  - Soglie (scritte prima del passaggio e uguali per ogni run): parità 1,0 su 8 chiamate (5 di sola lettura e 3 rifiuti con codice -32602); avvio dell'SDK fino a `initialize` sotto 1,5 s (mediana di 5); al massimo 4 ruote compilate e 15 MB per piattaforma; nessun peggioramento oltre il 5% di avvio e peso fra run. Il rapporto con il server a mano (16 volte il 21/12: 0,6 s contro 0,04 s) si riporta e non decide: la soglia di 3 volte, fissata prima della misura, è fallita e la sostituisco con quella assoluta, dichiarandolo qui.
  - N: stable al posto del server a mano dopo 10 run verdi consecutivi su main e almeno 14 giorni (ADR-0099), senza falsi allarmi; non prima del 2027-01-05. A quel punto il thread manda al coordinatore testa e misura per il via, e solo dopo cambia il comando in `.mcp.json` e nel manifest e toglie `mcp_server.py` (o lo tiene come ripiego dichiarato). Prima di allora il server a mano resta l'unico stable.
  - Misura: `python3 scripts/misura_mcp_sdk.py tutto --prove 5` esce 0, e `python3 -m pytest -q scripts/tests/test_mcp_sdk.py scripts/tests/test_canali.py` passa.
  - Criteri:
    - [ ] il server con SDK, i requisiti e la voce di canale esistono · `test -f scripts/mcp_server_sdk.py && test -f requirements-mcp-sdk.txt && grep -q '"mcp"' scripts/binari.py`
    - [ ] la misura passa le soglie · `python3 scripts/misura_mcp_sdk.py tutto --prove 3`
    - [ ] i test del banco e del registro passano · `python3 -m pytest -q scripts/tests/test_mcp_sdk.py scripts/tests/test_canali.py`
    - [x] con stdin chiuso subito il server con SDK dà tutte le risposte (python-sdk #2678) · `python3 plans/esperimenti/standard-vs-custom-2026-12-21/banco_stdin.py --giri 10`
    - [ ] dieci run verdi su main in 14 giorni, poi via del coordinatore e sostituzione · `test -s plans/esperimenti/standard-vs-custom-2026-12-21/mcp-sdk-run.md`

- [ ] **R-306** Lockfile con hash (uv) contro il bundle attuale: confronto, poi decisione
  - Padre: R-300 · Canale: unstable · Resp: `piattaforma`, poi `autore-documenti` · Dip: — · Dal: 2026-12-21 · Fonte: richiesta di Jfs 21/12; rapporto /mnt/project-files/standard-vs-custom-2026-12-21/RAPPORTO.md · Budget: 30 · Milestone: continuo · Thread: Sostituire le soluzioni custom con standard della community
  - Chiusura: `uv pip compile --generate-hashes` produce il lock dei requisiti e il confronto con `bundle_offline.py` e `LIBRERIE.toml` dice cosa copre e cosa no; la PEP 751 (`pylock.toml`) è già letta: il confronto dice se `uv` la produce e cosa cambia per il bundle.
  - Misura: `test -s plans/esperimenti/standard-vs-custom-2026-12-21/lockfile.md`: il file esiste ed è letto da Jfs.
  - Criteri:
    - [x] il confronto è nel repo · `test -s plans/esperimenti/standard-vs-custom-2026-12-21/lockfile.md`

- [x] **R-307** `skills-ref validate` come controllo in più sulle skill, non bloccante
  - Padre: R-300 · Canale: unstable · Resp: `piattaforma`, poi `autore-documenti` · Dip: — · Dal: 2026-12-21 · Fonte: richiesta di Jfs 21/12; rapporto /mnt/project-files/standard-vs-custom-2026-12-21/RAPPORTO.md · Budget: 30 · Milestone: continuo · Thread: Sostituire le soluzioni custom con standard della community · Visto: #1053 · 5e0f11f3 · 2026-12-22 · Jfs
  - Chiusura: il validatore di riferimento della specifica Agent Skills gira sulle 18 skill accanto a `validate_skills.py`, con l'elenco delle differenze fra i due e la specifica (letta il 21/12) è il metro: campi `name`, `description`, `compatibility` e cartelle ammesse.
  - Misura: `test -s plans/esperimenti/standard-vs-custom-2026-12-21/skills-ref.md`: il file esiste ed è letto da Jfs.
  - Stato 2026-12-22: la verifica a schema di `validate_skills.py` è un avviso finché `jsonschema` è in testing (ADR-0195, decisione del coordinatore per ADR-0099). Promozione non prima del 2027-01-04; mancano i 14 giorni e i 10 run su `main`, il conto dei falsi allarmi (zero non spiegati), la misura che la piattaforma non peggiora e l'ok del DM. Il passaggio: se i criteri valgono, la verifica diventa bloccante e la parte doppia (il blocco su `description` e simili) si toglie. Scarto aperto da ADR-0099: `tools_manifest.py --check` è già bloccante e dipende da `jsonschema`.
  - Criteri:
    - [x] l'elenco delle differenze è nel repo · `test -s plans/esperimenti/standard-vs-custom-2026-12-21/skills-ref.md`

- [x] **R-308** Ricerca: cosa copre oggi la piattaforma GitHub (sub-issues, Projects, auto-merge) del piano, della sveglia e dell'instradamento
  - Padre: R-300 · Canale: unstable · Resp: `piattaforma`, poi `autore-documenti` · Dip: — · Dal: 2026-12-21 · Fonte: richiesta di Jfs 21/12; rapporto /mnt/project-files/standard-vs-custom-2026-12-21/RAPPORTO.md · Budget: 50 · Milestone: continuo · Thread: Sostituire le soluzioni custom con standard della community · Visto: #1144 · 82a11a12 · 2026-12-28 · azione piano
  - Chiusura: per i circa 8.500 righe di `piano_ripresa.py`, `sveglia_coordinatore.py`, `instradamento_agenti.py`, `colloca_ml.py` e `catena_agenti.py` il rapporto dice, funzione per funzione, se la piattaforma o uno strumento diffuso la copre, con le fonti lette; nessuna sostituzione si propone senza una misura.
  - Misura: `ls docs/audit | grep -qi orchestrazione`: il rapporto sull'orchestrazione è in `docs/audit/`.
  - Stato 2026-12-26: il rapporto è in `docs/audit/orchestrazione-standard.md`. Le 266 definizioni di primo livello sono nominate tutte, con una riga ciascuna in appendice e la fonte del loro blocco; per 11 blocchi su 30 la riga dice «nessuna trovata» e cita le pagine vicine lette, senza query registrate. Nessuna sostituzione proposta. Il nodo resta aperto finché non ha il Visto. MS-0640.
  - Criteri:
    - [x] il rapporto ha una riga per funzione e una fonte per riga · `test -s docs/audit/orchestrazione-standard.md`

- [x] **R-309** Plugin: configurazione e adesione alla prassi della community (pluggy, hookspec, controllo delle firme, test di contratto)
  - Padre: R-300 · Canale: unstable · Resp: `integratore-dm`, poi `autore-documenti` · Dip: R-236 · Dal: 2026-12-21 · Fonte: scelta di Jfs del 21/12 sulla card dei plugin («Ok procedi»: tenere l'elenco e adottare il resto della prassi); richiesta di Jfs 21/12; rapporto /mnt/project-files/standard-vs-custom-2026-12-21/RAPPORTO.md · Budget: 30 · Milestone: v1.6.0 · Thread: Sostituire le soluzioni custom con standard della community · Visto: #1138 · be3eb326 · 2026-12-26 · claude
  - Chiusura: la scelta di Jfs (si tiene l'elenco di `integrazioni.toml`, gli entry point restano come evoluzione futura da allowlist) è registrata in ADR-0193, scritto dalla #1003, e ADR-0181 la richiama; R-236 applica la prassi scelta: nomi degli hook col marcatore del progetto, controllo delle firme alla registrazione, test di contratto per ogni plugin, `dm.py doctor`. Non tocca il lavoro del thread UX: gli passa le righe.
  - Misura: `python3 scripts/dm.py integrazioni --check` esce 0 e `grep -q "entry point" plans/adr/ADR-0181-*.md`.
  - Stato 2026-12-26: `dm.py doctor` e il test di contratto bocciano un nome di hook sbagliato e una firma sbagliata; il doctor di «immagini» controlla anche `mappa_dipinta`. `integrazioni --check`, `abilita` e `disabilita` non controllano le firme; `dm_registra` e `dm_su_sessione_chiusa` sono dichiarati e nessun comando li chiama. MS-0635.
  - Criteri:
    - [x] l'esito è scritto in ADR-0181 · `grep -qi "entry point" plans/adr/ADR-0181-*.md`

- [!] **R-310** Numerazione degli ADR: contare le collisioni vere e, se Jfs lo sceglie, il formato a data per i nuovi
  - Padre: R-300 · Canale: unstable · Resp: `piattaforma`, poi `autore-documenti` · Dip: — · Dal: 2026-12-21 · Fonte: richiesta di Jfs 21/12; rapporto /mnt/project-files/standard-vs-custom-2026-12-21/RAPPORTO.md · Budget: 20 · Milestone: continuo · Card: cmsg_019sykApdKEBBe8D8NJyiFEGWxAwzwhHuSYoESY5BdTX3S · Thread: Sostituire le soluzioni custom con standard della community
  - Chiusura: le collisioni di numero fra rami sono contate dal log (ADR-0180 era già doppio) e Jfs sceglie fra prenotazione e nome a data; se sceglie la data, `validate_docs.py` accetta il formato nuovo senza rinumerare i 185 vecchi.
  - Misura: `test -s plans/esperimenti/standard-vs-custom-2026-12-21/collisioni-adr.md`: il file esiste ed è letto da Jfs.
  - Criteri:
    - [ ] il conto delle collisioni è nel repo · `test -s plans/esperimenti/standard-vs-custom-2026-12-21/collisioni-adr.md`

## 5. Ondata C · Contesto

- [x] **R-020** Lotto 3 effort del thread «Ridurre il consumo di contesto nei thread»
  - Padre: C · Ordine: 38 · Milestone: continuo · Visto: #604 · ef89d534 · 2026-12-24 · claude
  - Resp: thread omonimo · Dip: — · Dal: 2026-11-27 · Fonte: memoria del progetto, stato-aperto
  - Chiusura: soddisfatta nel codice: `effort: low` nel frontmatter dei cinque agenti haiku misurati pari alla baseline (ADR-0165), con il test e la misura in `plans/contesto/effort.json`. Su main con la #604.
  - Misura: banco 2026-11-29 con `prove_skill.py esegui --effort`, 3 casi per cella (5 per `sincronizzatore-giocato`; tabella in `plans/contesto/effort-banco-2026-11-29.tsv`). I cinque agenti a low (`art-director`, `cartografo`, `impaginatore`, `piattaforma`, `regolista`) fanno 1,00 come la baseline a effort di default, a 0,021-0,029 $ per 3 casi contro 0,031-0,112 $. `lettore-a-freddo` a low scende da 1,00 a 0,83 e resta senza effort. `max` non ha mai migliorato su haiku e costa da 10 a 20 volte medium: `autore-documenti` 0,63 per 0,76 $, `custode-canone` 0,00, `sviluppatore` 0,50, `autore-master` 0,67. Gli agenti sonnet e opus non sono stati misurati sul proprio modello a effort diversi e non cambiano. `python3 -m pytest scripts/tests/test_agenti.py scripts/tests/test_agents_conf.py scripts/tests/test_scala_modelli.py -q` passa (23); `gate_locale.py --pre-push` 57 passi, 0 rossi. Limite: n=3, rumore alto. Questione aperta: haiku a medium ha dato 1,00 su `autore-prosa-gioco` e 0,92 su `autore-master`, sotto il loro modello attuale; serve un banco più grande prima di toccare i modelli (R-021 o un nodo successivo).
  - Criteri:
    - [x] i cinque agenti haiku misurati pari alla baseline (`art-director`, `cartografo`, `impaginatore`, `piattaforma`, `regolista`) hanno `effort: low`, e ogni `effort:` ha la sua voce in `plans/contesto/effort.json` · `for a in art-director cartografo impaginatore piattaforma regolista; do grep -qx 'effort: low' .claude/agents/$a.md || exit 1; done; python3 -m pytest -q scripts/tests/test_agenti.py`
    - [x] la #604 è unita su main · `gh api repos/gsamuele78/RumblingStone/pulls/604 --jq .merged | grep -qx true`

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

- [x] **R-117** Uscita compatta degli script usati dai thread
  - Padre: C · Ordine: 39 · Resp: `sviluppatore` · Dip: — · Dal: 2026-12-02 · Fonte: Jfs 2/12 09:05 · Budget: 40 · Milestone: continuo · Visto: #1084 · 0d77c419 · 2026-12-23 · azione piano
  - Chiusura: gli script che i thread lanciano più spesso hanno `--json` o un riepilogo e un tetto di righe; l'elenco viene da `misura_contesto.py`, non a occhio.
  - Misura: `python3 scripts/misura_contesto.py --uscite` dà la classifica; i byte prima e dopo di ogni script fatto sono nei lotti qui sotto.
  - Primo lotto (2026-12-03): `memoria_storica.py` ha un tetto di default (10 voci per testo e `--json`, 50 per `--elenco`; `--limite N`, `--pagina P`, `--limite 0` = tutte). Byte d'uscita prima e dopo: nessun argomento 548.662 → 16.341, `--json` 1.131.465 → 33.477, parola `memoria` 154.407 → 23.888, `--elenco` 23.481 → 4.495; `--tema` non taglia. Limiti: il tetto del server MCP (256 KiB) non cambia; gli altri nove script dell'elenco di `misura_contesto.py` non sono fatti, quindi il nodo resta aperto. Decisione nell'ADR-0127, «Aggiornamento del 2026-12-03».
  - Secondo lotto (2026-12-03): `misura_contesto.py --uscite` classifica gli script per caratteri di uscita nelle trascrizioni locali, attribuendo l'uscita solo ai segmenti di comando che eseguono lo script, con la colonna `in_catena`, l'avviso di taglio e il conteggio di file e righe scartati. `memoria_custode.py cerca` mostra in testo al più 5 risultati per fonte (`--json` resta intero, perché lo legge l'agente `custode-memoria`); `coerenza_campagna.py fatti` mostra 10 blocchi e `contraddizioni_totali` è sempre nel JSON. Codici d'uscita invariati; `--limite` negativo esce 2. Misura su 438 trascrizioni di una sola sandbox, non su un campione di tavolo: prima di correggere l'attribuzione la classifica era sovrastimata (`sveglia_coordinatore` 266.000 caratteri, tutti da `cat` del sorgente, ora fuori dai primi quindici; `verifica_px` da 162.000 a 58.000). Primi dieci dopo la correzione, in caratteri: `memoria_custode` 195.898, `fase1` 151.005, `coerenza_campagna` 123.482, `validate_docs` 77.002, `memoria_storica` 76.897, `sincronia_giocato` 66.695, `misura_craft` 60.571, `verifica_px` 58.150, `tools_manifest` 43.796, `gate_locale` 33.169. Prima e dopo: `memoria_custode cerca tetto` 14.069 → 3.344, `coerenza_campagna fatti` 10.990 → 4.683. Escluse di proposito `sveglia_coordinatore` e `contatore_token`: la loro uscita la legge il coordinatore. Limiti: lo split dei comandi è testuale, non un parser di shell; `xargs`, `find -exec` e `-m` non sono riconosciuti; una catena è attribuita intera al primo script.
  - Terzo lotto (2026-12-09): i quattro candidati sono fatti o scartati con una misura. `fase1.py` ha `--limite N` (default 8, `0` = tutte, negativo esce 2) sull'elenco delle norme misurate, sulle righe 📜 dei bersagli e sui file 🌿 dei rami, con la riga «… e altri K (`--limite 0` per tutti)»; le righe ⛔ si nominano sempre e oltre il tetto perdono solo il dettaglio; `--check` conta comunque ogni bersaglio, e un test lo prova con `--limite 1` e un archivio dopo cinque piani vivi. Byte d'uscita su `07_*/*.md`: 7.130 → 6.336 (corretto il 23/12: i 4.910 del 9/12 nascondevano archivi); su `plans/INDEX.md` 2.945 invariati, perché nessun elenco supera il tetto. `validate_docs.py --sorgenti --json` elencava i 1.708 documenti controllati: ora dà `docs_totali` e l'elenco solo con `--verbose`, 125.579 → 67 byte; senza `--sorgenti` `docs` resta, e il codice d'uscita non cambia. Scartati: `sincronia_giocato` stampa 7 righe e 601 byte (1.361 con `--json`, 333 con `--avviso`), media 1.906 caratteri a chiamata, mai in catena; `misura_craft` stampa da 20 a 98 righe (4.051-6.842 byte) e ogni riga è un arco o una norma che la G2 chiede di vedere sui bersagli veri; il suo massimo di 12.261 caratteri viene da catene (10 chiamate su 18). Classifica del 2026-12-09 su 454 trascrizioni, in caratteri: `fase1` 329.392 (97 chiamate, prima del tetto), `memoria_custode` 202.931, `sveglia_coordinatore` 127.760, `coerenza_campagna` 125.569, `piano_ripresa` 102.306, `validate_docs` 96.112.
  - Quarto lotto (2026-12-09): i tre candidati sopra i 50.000 caratteri sono fatti o scartati con una misura. `piano_ripresa.py` ha `--limite N` (default 10, `0` = tutte, negativo esce 2) su ogni elenco di `--ordine` (pronti, sequenza, attese di Jfs) e di `--rientro`, con la riga «… e altri K (`--limite 0` per tutti)»; nella sequenza il primo nodo pronto resta visibile anche oltre il tetto, e il riepilogo del lunedì in `piano.yml` passa `--limite 0`. Byte d'uscita sul piano di oggi: `--ordine` 11.232 → 3.513 (109 → 38 righe), `--rientro` 10.174 → 2.847 (37 → 11 righe); `--json` resta intero (137.033), perché lo leggono le macchine. Scartati: `verifica_px` stampa 85 byte (3 con `--json`) e `stato_compito` 88 byte con `calcola`, 1.128 con `verifica`, 439 con `--help`; i loro massimi in classifica (26.688 e 17.915) vengono da comandi che nella stessa chiamata leggevano file con `sed` e `cat`, che `misura_contesto.py` attribuisce allo script. Con questo lotto nessuno script sopra i 50.000 caratteri resta senza tetto, salvo `sveglia_coordinatore`, escluso di proposito perché la sua uscita la legge il coordinatore. Corretto il 23/12 dopo una verifica indipendente: un nodo con una PR già su main non passa più per il primo pronto, il tetto di `--rientro` vale per ogni tipo di deviazione e `fase1.py` nomina sempre gli archivi ⛔ (7.130 → 6.336 byte su `07_*/*.md`). Misure dopo la correzione: `--ordine` 141 → 39 righe (16.644 → 3.799 byte), `--rientro` 192 → 22 righe (42.106 → 4.513). La frase sui 50.000 caratteri valeva il 9/12: la classifica del 23/12 (463 trascrizioni) ha due script nuovi sopra i 50.000 caratteri e non esaminati: `memoria` (106.759, 110 chiamate su 135 in catena) e `tools_manifest` (80.761, 33 su 73 in catena).
  - Quinto lotto (2026-12-23): `memoria.py` e `tools_manifest.py` sono scartati con una misura, senza toccare il codice. Lanciati da soli, quando il controllo passa, stampano poco: `memoria.py` 23 byte (42 con `--check`); `tools_manifest.py` 70 con `--check`, 69 con `--ci`, 48 con `--emit-all`, e 1.909 senza argomenti, che è la guida d'uso (uscita 2). Se `--check` fallisce, `tools_manifest.py` stampa una riga per problema, senza tetto: sono le righe da correggere. Nella classifica (466 trascrizioni di una sola sandbox) i due hanno 120.221 e 117.224 caratteri perché `--uscite` assegna l'uscita di tutta la chiamata a uno script solo, e nessuna chiamata li lanciava da soli. `memoria.py`: 139 chiamate, di cui 114 in catena con altri script del repo (89.770 caratteri) e 25 con altri comandi o con `fase1.py` (30.451). `tools_manifest.py`: 80 chiamate, di cui 39 in catena (44.536) e 41 con altri comandi o con `fase1.py` (72.688). La colonna `in_catena` non conta `fase1.py` né i comandi che non sono script del repo; questa divisione viene da un conteggio fatto a parte sulle stesse trascrizioni, e l'attribuzione di `misura_contesto.py` resta com'è. Sopra i 50.000 caratteri c'è anche `rami_git.py`, mai esaminato prima (75.367 in 129 chiamate, massimo 3.501): è scartato, perché in 128 chiamate su 129 il comando scriveva su file e il JSON lo legge `sveglia_coordinatore.py`.
  - Stato 2026-12-23: criteri tutti spuntati; per il [x] mancano la PR con «Chiude: sì» e il `Visto`.
  - Criteri:
    - [x] `fase1.py` ha il tetto `--limite` e `--check` conta ogni bersaglio · `python3 -m pytest -q scripts/tests/test_fase1.py -k "tetto or limite"`
    - [x] `validate_docs.py --sorgenti --json` è compatto e `--verbose` rimette l'elenco · `python3 -m pytest -q scripts/tests/test_validate_docs.py -k verbose`
    - [x] `piano_ripresa.py` ha il tetto su `--ordine` e `--rientro` (quarto lotto) · `python3 -m pytest -q scripts/tests/test_piano_ripresa.py -k "ordine_ha_un_tetto or rientro_ha_un_tetto"`
    - [x] `memoria.py` e `tools_manifest.py` hanno un tetto o sono scartati con una misura (la classifica di `python3 scripts/misura_contesto.py --uscite` e i byte dei due script, scritti nel lotto)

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

- [x] **R-184** Ogni nodo dichiara la sua milestone, e la milestone si calcola dai nodi (ADR-0177)
  - Padre: D · Canale: unstable · Resp: coordinatore con `autore-documenti` · Dip: — · Dal: 2026-12-09 · Fonte: card di Jfs del 9/12 (opzione D, thread «Legare le milestone al piano master»), PROPOSTA-MILESTONE-E-PIANO · Budget: 30 · Milestone: continuo · Visto: #971 · 4adf5c2c · 2026-12-20 · azione piano
  - Chiusura: il campo `Milestone:` (una versione del registro, `continuo` o `da-collocare`) è su tutti i nodi; `milestone.json` ha il criterio `piano` `nodi-fatti` per v1.2.0..v1.5.0; `piano_ripresa.py --check` boccia un nodo aperto senza campo, un valore fuori dal registro e un nodo del ramo campagna su un rilascio; `--milestone [--stati FILE]` dà avanzamento e prontezza per milestone, separati, e le eccezioni (aperti su una milestone rilasciata, da collocare). Scelte di Jfs del 9/12: ondata H in v1.5.0, C e F continuo, G e I continuo (la consigliata, finché la card non ha risposta). Resta fuori, per R-105 e per «Far avanzare il piano in automatico»: il cruscotto del README e il giro della sveglia che legge `--milestone`. Dal 20/12 (ADR-0190, che supera il punto 5 di ADR-0177 solo per le PR, Jfs 20/12): ogni PR ha una milestone di GitHub, messa da `scripts/milestone_pr.py` (unita prima del 23/10 `v1.0.0`, fino al 5/12 `v1.1.0`, dopo la milestone del suo nodo; senza una versione dal nodo, la versione che la contiene scelta dal contenuto) e dal workflow `milestone-pr.yml` per le PR nuove; l'avanzamento del piano sta nella descrizione di ogni milestone (`--descrizioni`, in `milestone.yml`).
  - Misura: `python3 scripts/piano_ripresa.py --check` esce 0 e `python3 -m pytest -q scripts/tests/test_piano_ripresa.py scripts/tests/test_milestone_pronte.py scripts/tests/test_milestone_pr.py` passa; `python3 scripts/piano_ripresa.py --milestone --stati <uscita di milestone_pronte.py --json>` elenca R-031 e R-036 come aperti su v1.1.0, già rilasciata.
  - Criteri:
    - [ ] ogni nodo non fatto ha il campo · `python3 scripts/piano_ripresa.py --check`
    - [ ] il criterio `piano` è nel registro e lo script lo valuta · `python3 scripts/milestone_pronte.py --check --solo-integrita`
    - [ ] le prove del campo, del riepilogo e del criterio passano · `python3 -m pytest -q scripts/tests/test_piano_ripresa.py scripts/tests/test_milestone_pronte.py`
    - [ ] la regola che dà la milestone a una PR è provata · `python3 -m pytest -q scripts/tests/test_milestone_pr.py`
    - [ ] il workflow al merge e la descrizione delle milestone ci sono · `grep -q "milestone_pr.py --pr" .github/workflows/milestone-pr.yml && grep -q "milestone_pr.py --descrizioni" .github/workflows/milestone.yml`

### Interfaccia del DM separata dal motore (ADR-0181)

- [x] **R-234** Il motore del DM ha una porta sola e le interfacce sono adattatori: l'ADR e i nodi
  - Padre: D · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: — · Dal: 2026-12-10 · Fonte: Jfs 10/12 («non un menu ma una UX per il DM, con il motore diviso dall'interfaccia»), ADR-0181 · Budget: 30 · Thread: Progettare la UX del DM separata dal motore · Milestone: continuo · Visto: #792 · 59a9a319 · 2026-12-10 · thread UX del DM
  - Chiusura: ADR-0181 è accettata con le fonti lette e le alternative scartate; i nodi R-235..R-241 sono nel piano con dipendenze e criteri; `PIANO-CICLO-DI-SESSIONE-E-MENU.md` dichiara superata la pausa del menu e rimanda ad ADR-0181. Nessuna implementazione in questa PR. I nodi R-235..R-241 sono sulla milestone v1.6.0 «Interfaccia del DM», scelta da Jfs sulla card del 10/12 (nuova, per non ritardare v1.5.0 Piattaforma).
  - Misura: `python3 scripts/piano_ripresa.py --check` esce 0 e `python3 scripts/validate_docs.py` passa.
  - Criteri:
    - [x] ADR-0181 esiste ed è accettata · `grep -q "Stato\*\*: accettata" plans/adr/ADR-0181-il-motore-del-dm-ha-una-porta-e-le-interfacce-sono-adattatori.md`
    - [x] i sette nodi figli sono nel piano · `test "$(grep -c '^- \[.\] \*\*R-23[5-9]\*\*\|^- \[.\] \*\*R-24[01]\*\*' plans/PIANO-RIPRESA-ORCHESTRATA.md)" = 7`
    - [x] il piano del ciclo cita ADR-0181 · `grep -q "superata" plans/PIANO-CICLO-DI-SESSIONE-E-MENU.md && grep -q "ADR-0181" plans/PIANO-CICLO-DI-SESSIONE-E-MENU.md`

- [x] **R-235** La porta del motore: l'esecutore del manifest esce dal server MCP e la busta JSON ha una versione
  - Padre: R-234 · Canale: unstable · Resp: `integratore-dm`, poi `autore-documenti` · Dip: R-178 · Dal: 2026-12-10 · Fonte: ADR-0181 §1, §8; bozza di ADR-0068 nel §7 di PIANO-CICLO-DI-SESSIONE-E-MENU · Budget: 60 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0 · Visto: #999 · db903c4d · 2026-12-23 · claude
  - Chiusura: `dmcore/esecutore.py` applica le sei difese S-1..S-6 e restituisce una busta JSON con versione; `mcp_server.py` lo usa e non ha più una sua copia; l'uscita dei 179 tool (o quanti il manifest ne conta allora) è identica a prima; `dm.py` ha `--json` su almeno `sistemi`, `doctor` e `bestiario` con stdout di soli dati; i codici di uscita sono nel manifest. Misura prima e dopo dichiarata nella PR. Parte dopo R-178, che tocca lo stesso `mcp_server.py`, e solo quando quel nodo ha davvero esposto `motore` nel server MCP (`grep -q motore scripts/mcp_server.py`). Prima del refactoring il thread salva la foto delle uscite dei tool in `scripts/tests/dati/uscite-tool-prima.json`: è la baseline del banco.
  - Misura: `python3 scripts/mcp_server.py --self-check` esce 0 e `python3 -m pytest -q scripts/tests/test_esecutore.py` passa con il banco prima/dopo.
  - Criteri:
    - [ ] la baseline delle uscite dei tool è nel repo, presa prima del refactoring · `test -s scripts/tests/dati/uscite-tool-prima.json`
    - [ ] l'esecutore è in dmcore e il server MCP non ne ha una copia · `test -f scripts/dmcore/esecutore.py && grep -q "^def esegui" scripts/dmcore/esecutore.py && ! grep -q "^def esegui" scripts/mcp_server.py && grep -q "dmcore.esecutore" scripts/mcp_server.py`
    - [ ] le uscite dei tool sono identiche alla baseline · `python3 -m pytest -q scripts/tests/test_esecutore.py -k invarianza`
    - [ ] `dm.py sistemi --json`, `doctor --json` e `bestiario --json` scrivono solo JSON su stdout · `python3 -m pytest -q scripts/tests/test_esecutore.py -k json_dm`
    - [ ] i codici di uscita sono nel manifest · `python3 scripts/tools_manifest.py --check`

- [x] **R-236** Le integrazioni di `dm.py` si accendono e si spengono da `integrazioni.toml` con schema, e pluggy gestisce gli hook
  - Padre: R-234 · Canale: unstable · Resp: `integratore-dm` con `piattaforma`, poi `autore-documenti` · Dip: R-235, R-312 · Dal: 2026-12-10 · Fonte: ADR-0181 §4; ADR-0193 (entry point bocciati con la misura del 21/12; pluggy per gli hook, non per la scoperta) · Budget: 60 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0 · Visto: #1091 · b82af43a · 2026-12-24 · claude
  - Chiusura: `integrazioni.toml` ha una tabella `[plugin.NOME]` per plugin con `attivo = true|false`, ogni chiave spiegata da un commento con un esempio, e uno schema JSON; una chiave sconosciuta, un tipo sbagliato o un plugin inesistente sono un errore con file e riga. Il caricamento è `importlib.util.spec_from_file_location` solo da cartelle del repo, con controllo di percorso (prova ostile: un modulo fuori dalle cartelle o non in elenco non si carica). pluggy (MIT) entra in `scripts/dmcore/_vendor/` con versione e sha256 in `LIBRERIE.toml`, controllati da un test, con le specifiche `dm_registra`, `dm_verifica`, `dm_su_sessione_chiusa`. `dm.py integrazioni elenca|abilita|disabilita|--check` funzionano; due integrazioni pilota (ComfyUI e la pubblicazione Homebrewery) passano dal nuovo meccanismo con uscite identiche alla foto di R-235. Primo lotto: elenco, schema, caricatore con prova ostile, pluggy fissato e `dm.py integrazioni`; il lotto dei piloti segue, perché i due tool oggi girano dall'esecutore e passarli da un plugin chiede di decidere come un comando di plugin raggiunge l'esecutore.
  - Lotto dei piloti (2026-12-23): un tool del manifest raggiunge il plugin con `strumenti` in `plugin.toml`. ComfyUI sta in `plugins/immagini` (R-317); Homebrewery in `plugins/homebrewery`, con i quattro script di `scripts/homebrew-local/` come tool `system: true`, che MCP e API non espongono. `dm.py hype` a plugin spento esce 2; acceso lancia lo stesso comando di prima (provato con `subprocess` finto; il 23/12 `stop-docker.sh` è stato eseguito con un demone Docker vero, l'installazione non si completa per la rete). MS-0592.
  - Misura: `python3 scripts/dm.py integrazioni --check` esce 0 e `python3 -m pytest -q scripts/tests/test_integrazioni.py` passa, compresa la prova ostile.
  - Criteri:
    - [ ] la scelta fra entry point, importlib e pluggy ha le misure ed è scritta · `ls plans/adr/ADR-0193-*.md && ls plans/esperimenti/plugin-dm-2026-12-21/misura.py`
    - [ ] pluggy è fissato con sha256 e il test lo ricontrolla · `python3 -m pytest -q scripts/tests -k librerie`
    - [ ] il cancello delle integrazioni esce 0 · `python3 scripts/dm.py integrazioni --check`
    - [ ] un modulo non in elenco o fuori dalle cartelle del repo non si carica · `python3 -m pytest -q scripts/tests/test_integrazioni.py -k ostile`
    - [ ] disabilitare un plugin toglie i suoi comandi e riabilitarlo li rimette (provato col plugin d'esempio; ComfyUI e Homebrewery nel lotto dei piloti) · `python3 -m pytest -q scripts/tests/test_integrazioni.py -k abilita`

- [x] **R-237** L'API REST locale: contratto OpenAPI 3.1 generato dal registro e server a libreria standard
  - Padre: R-234 · Canale: unstable · Resp: `sviluppatore` con `integratore-dm`, poi `autore-documenti` · Dip: R-235 · Dal: 2026-12-10 · Fonte: ADR-0181 §3 · Budget: 60 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0 · Visto: #1035 · e002b250 · 2026-12-23 · claude
  - Chiusura: `dm.py api` serve su `127.0.0.1` con token, in sola lettura per difetto; il file OpenAPI 3.1 è generato dal registro e committato, e un cancello in CI boccia il disallineamento; un lavoro lungo risponde 202 con un identificativo e si interroga; un tool che scrive canone è rifiutato; il contratto sta in `docs/tools/openapi.json` (lo scrive `dm.py registro --emit-openapi`, R-315); le soglie di ADR-0181 (`wc -l` di `scripts/api_rotte.py` entro 400, lo script `scripts/tests/carico_api.py` a 20 richieste al secondo per 10 secondi con mediana sotto 200 ms, nessun caso vero che chieda WebSocket) sono misurate e riportate nella PR. Se una fallisce, il nodo propone Starlette con uvicorn con una card.
  - Misura: `python3 scripts/dm.py api --check` esce 0 e `python3 -m pytest -q scripts/tests/test_api.py` passa.
  - Criteri:
    - [ ] il contratto è generato e allineato al manifest · `python3 scripts/dm.py api --check`
    - [ ] un tool che scrive canone è rifiutato in sola lettura · `python3 -m pytest -q scripts/tests/test_api.py -k canone`
    - [ ] un lavoro lungo risponde 202 e si interroga · `python3 -m pytest -q scripts/tests/test_api.py -k lavoro`
    - [ ] una richiesta senza token è rifiutata · `python3 -m pytest -q scripts/tests/test_api.py -k senza_token`
    - [ ] il server si lega solo a 127.0.0.1 · `python3 -m pytest -q scripts/tests/test_api.py -k solo_loopback`
    - [ ] le rotte restano entro 400 righe · `test "$(wc -l < scripts/api_rotte.py)" -le 400`
    - [ ] il carico regge: 20 richieste al secondo, mediana sotto 200 ms · `python3 scripts/tests/carico_api.py --check`

- [x] **R-238** L'interfaccia locale, ripiego senza Foundry: schermate dalle funzioni essenziali, solo via API
  - Padre: R-234 · Canale: unstable · Resp: `sviluppatore` con `piattaforma`, poi `lettore-a-freddo` e `autore-documenti` · Dip: R-237 · Dal: 2026-12-10 · Fonte: ADR-0181 §6; lotti 0c e 1a/1b di PIANO-CICLO-DI-SESSIONE-E-MENU (schemi `--domande` e `--answers`) · Budget: 80 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0 · Visto: #1073 · 48d6d12a · 2026-12-23 · claude
  - Chiusura: un adattatore separato (`interfacce/locale/`) che non importa `dmcore` e parla solo con l'API; htmx fissato con sha256 in `LIBRERIE.toml`; un'interfaccia generica disegna i moduli dagli schemi del contratto, e un tool nuovo del manifest compare senza codice di interfaccia (prova con un tool finto); schermate curate per le funzioni essenziali: preparare la serata, cercare una scheda, leggere lo stato e il cruscotto §0, chiudere la sessione a domande, produrre recap, handout e booklet, rendere una mappa (sei gruppi). I flag `--domande` e `--answers` esistono già in `dm.py`; i lotti 0c e 1b del piano del ciclo, che ne fissano lo schema, non sono nodi del piano master: se non sono fatti, questo nodo scrive lo schema solo per la chiusura a domande e lo dice nella PR. Gira con Foundry spento e senza rete. Il tracker di combattimento è fuori ambito, dichiarato in ADR-0181.
  - Misura: `python3 -m pytest -q scripts/tests/test_interfaccia_locale.py` passa; la ricerca di `import dmcore` nel pacchetto dell'interfaccia non trova nulla.
  - Lotti: 1 fatto (22/12/2026: interfaccia generica con moduli dagli schemi, htmx con sha256, difese di Host e Origin; sono provati `tool_finto`, `senza_rete` e il confine d'importazione); 2 fatto (22/12/2026: sei schermate curate, `leggi_stato`, `cerca_scheda`, `session_wizard --domande` e `--risposte-json`; il criterio `-k essenziali` è verificato, 8 test; la chiusura chiede l'API con `--allow-write`). Una chiusura piena è stata inviata da Chromium headless su un clone usa e getta. L'usabilità non è giudicata da una persona; resta il lavoro lungo, non usato. Due differenze dal testo del nodo, non dette nel corpo della #1073: `session_wizard` aveva già `--answers` (file) e l'interfaccia usa il nuovo `--risposte-json` (le stesse risposte in linea); lo schema a domande esiste solo per la chiusura, perché i lotti 0c e 1b del piano del ciclo non sono fatti.
  - Criteri:
    - [x] l'interfaccia non importa il motore · `! grep -rq "dmcore" interfacce/locale/`
    - [x] un tool finto del manifest compare nell'interfaccia senza codice nuovo · `python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k tool_finto`
    - [x] i sei gruppi di funzioni essenziali hanno ciascuno una schermata provata con risposte registrate · `python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k essenziali`
    - [x] funziona senza rete · `python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k senza_rete`

- [x] **R-239** Il motore di regole si sceglie dall'interfaccia: `motore` nell'API e il selettore
  - Padre: R-234 · Canale: unstable · Resp: `integratore-dm`, poi `autore-documenti` · Dip: R-175, R-178, R-237, R-238 · Dal: 2026-12-10 · Fonte: ADR-0181 §7; richiesta di Jfs del 10/12 (gestione di più motori di regole) · Budget: 40 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0 · Visto: #1079 · 6a2a279b · 2026-12-23 · claude
  - Chiusura: l'API espone l'elenco dei sistemi attivi di `sistemi.py` e il parametro `motore` (srd35, dnd35, pf1e, rumblingstone) come enumerazione del contratto; l'interfaccia mostra un selettore e lo passa ai tool; un valore fuori elenco è rifiutato con un errore del contratto. Parte dopo R-175 e R-178, che definiscono il parametro e lo espongono nel server MCP.
  - Misura: `python3 -m pytest -q scripts/tests/test_api.py -k motore` e `python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k motore` passano.
  - Lotti: 1 fatto (23/12/2026: `GET /v1/motori`, enumerazione `Motore` nel contratto, menu del motore nell'interfaccia, corretto il 403 sui moduli senza JavaScript di #1073). La prova in Chromium è a mano, non in CI; il menu offre i quattro motori anche con un sistema spento; il `--sistema` di `regola_consulta` non è toccato.
  - Criteri:
    - [ ] il contratto ha l'enumerazione dei motori · `python3 scripts/dm.py api --check && python3 -c "import json,sys; e=json.load(open('docs/tools/openapi.json'))['components']['schemas']['Motore']['enum']; sys.exit(e!=['srd35','dnd35','pf1e','rumblingstone'])"`
    - [ ] un motore fuori elenco è rifiutato · `python3 -m pytest -q scripts/tests/test_api.py -k motore_sconosciuto`
    - [ ] l'interfaccia mostra il selettore e lo passa ai tool che lo accettano · `python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k motore`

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

- [x] **R-311** Il registro unico dei comandi: nome, schema, uscita e se scrive, da cui nascono tutte le interfacce
  - Padre: R-234 · Canale: unstable · Resp: `integratore-dm`, poi `autore-documenti` · Dip: R-235 · Dal: 2026-12-21 · Fonte: ADR-0193; richiesta di Jfs del 21/12 (cmsg_019sykApdKEBBe8D8NJyiFEGU1hyFFePEftEtkWPBAtrLD, cmsg_019sykApdKEBBe8D8NJyiFEGC2zi3TEM4pAqFG2KWSPyyv) · Budget: 60 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0 · Visto: #1011 · 5f506bd3 · 2026-12-24 · claude
  - Chiusura: `dmcore/registro.py` ha una voce per ogni comando di `dm.py` e per ogni tool del manifest (nome, schema di ingresso, schema di uscita, `scrive`, plugin di appartenenza); parte dal manifest di R-235 e nessun comando ha due voci. `dm.py registro --json` lo stampa e `dm.py registro --check` esce 0 se il registro e il manifest coincidono. Misura prima e dopo con il banco prima/dopo di R-235: le uscite dei tool restano identiche.
  - Misura: `python3 scripts/dm.py registro --check` esce 0 e `python3 -m pytest -q scripts/tests/test_registro.py` passa.
  - Criteri:
    - [ ] ogni comando di dm.py e ogni tool del manifest è nel registro, una volta sola · `python3 scripts/dm.py registro --check`
    - [ ] le uscite dei tool sono identiche alla foto di prima · `python3 scripts/tests/cattura_uscite_tool.py`
    - [ ] una voce doppia o senza schema è rifiutata · `python3 -m pytest -q scripts/tests/test_registro.py -k ostile`

- [x] **R-312** Il contratto del plugin: `plugin.toml` con schema, esempio e validatore
  - Padre: R-234 · Canale: unstable · Resp: `integratore-dm`, poi `autore-documenti` · Dip: R-311 · Dal: 2026-12-21 · Fonte: ADR-0193; richiesta di Jfs del 21/12 (cmsg_019sykApdKEBBe8D8NJyiFEGU1hyFFePEftEtkWPBAtrLD, cmsg_019sykApdKEBBe8D8NJyiFEGC2zi3TEM4pAqFG2KWSPyyv) · Budget: 40 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0 · Visto: #1015 · 5c80cef9 · 2026-12-24 · claude
  - Chiusura: un plugin è una cartella con `plugin.toml` (nome, versione, capacità, comandi con schema di ingresso e di uscita, legge o scrive, dipendenze esterne, canale). Lo schema JSON sta in `scripts/schemas/plugin.schema.json`, `docs/reference/RIFERIMENTO-PLUGIN-DM.md` ne descrive le chiavi e il plugin di esempio commentato è in `plugin-esempio/`; `dm.py plugin --check CARTELLA` dice per ogni difetto file e riga. Il primo plugin esterno vero, R-299, usa questo contratto; se R-299 parte prima, migra a questo alla sua chiusura.
  - Misura: `python3 -m pytest -q scripts/tests/test_plugin_manifest.py` passa, compresa la prova ostile.
  - Criteri:
    - [ ] lo schema del manifest esiste ed è valido · `python3 scripts/dm.py plugin --schema | python3 -c 'import json,sys; json.load(sys.stdin)'`
    - [ ] il plugin di esempio passa il validatore · `python3 scripts/dm.py plugin --check plugin-esempio`
    - [ ] una chiave sconosciuta o un tipo sbagliato sono rifiutati con file e riga · `python3 -m pytest -q scripts/tests/test_plugin_manifest.py -k ostile`

- [ ] **R-313** Il verificatore di ogni plugin e `dm.py doctor` per plugin, anche via API e MCP
  - Padre: R-234 · Canale: unstable · Resp: `integratore-dm`, poi `lettore-a-freddo` e `autore-documenti` · Dip: R-236 · Dal: 2026-12-21 · Fonte: ADR-0193; richiesta di Jfs del 21/12 (cmsg_019sykApdKEBBe8D8NJyiFEGU1hyFFePEftEtkWPBAtrLD, cmsg_019sykApdKEBBe8D8NJyiFEGC2zi3TEM4pAqFG2KWSPyyv) · Budget: 50 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: ogni plugin espone `dm_verifica()`, che restituisce controlli con stato (`ok`, `avviso`, `errore`), motivo e luogo (file e riga, dipendenza mancante, permesso, porta occupata) e dice anche che cosa non ha controllato. `dm.py doctor` li raccoglie, esce diverso da zero se trova un errore, accetta `--plugin NOME` e `--json`; il contenuto è nel registro, quindi lo ereditano le interfacce generate (R-315); la prova da REST arriva con R-237. Prova con un plugin guasto messo apposta: `doctor` lo segnala nel luogo giusto. Limite dichiarato nella guida: il verificatore non vede un servizio remoto che risponde ma sbaglia, e il doctor esegue il codice dei plugin accesi senza isolarlo.
  - Misura: `python3 -m pytest -q scripts/tests/test_doctor_plugin.py` passa.
  - Criteri:
    - [ ] un plugin guasto è segnalato col luogo giusto · `python3 -m pytest -q scripts/tests/test_doctor_plugin.py -k guasto`
    - [ ] un plugin sano passa e dichiara i controlli saltati · `python3 -m pytest -q scripts/tests/test_doctor_plugin.py -k sano`
    - [ ] `doctor --json` ha la forma del contratto · `python3 -m pytest -q scripts/tests/test_doctor_plugin.py -k json`

- [x] **R-314** I permessi di scrittura dei plugin si applicano e si provano
  - Padre: R-234 · Canale: unstable · Resp: `integratore-dm`, poi `autore-documenti` · Dip: R-311 · Dal: 2026-12-21 · Fonte: ADR-0193; richiesta di Jfs del 21/12 (cmsg_019sykApdKEBBe8D8NJyiFEGU1hyFFePEftEtkWPBAtrLD, cmsg_019sykApdKEBBe8D8NJyiFEGC2zi3TEM4pAqFG2KWSPyyv) · Budget: 40 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0 · Visto: #1019 · a09add9d · 2026-12-24 · claude
  - Chiusura: un comando che scrive ha `scrive: true` nel registro; l'esecutore lo rifiuta in sola lettura e il test di contratto lancia il comando e confronta i file toccati con la dichiarazione, come ha fatto R-235 sui sei tool trovati marcati di sola lettura. Chi scrive canone passa sempre da `dm.py` (ADR-0007) e non da un plugin diretto.
  - Misura: `python3 -m pytest -q scripts/tests/test_permessi_plugin.py` passa.
  - Criteri:
    - [ ] un comando che dichiara di non scrivere e scrive fa fallire il test · `python3 -m pytest -q scripts/tests/test_permessi_plugin.py -k dichiarazione_falsa`
    - [ ] un comando che scrive è rifiutato in sola lettura · `python3 -m pytest -q scripts/tests/test_permessi_plugin.py -k sola_lettura`

- [x] **R-315** REST, MCP e riga di comando generati dal registro, senza endpoint scritti a mano
  - Padre: R-234 · Canale: unstable · Resp: `integratore-dm` con `sviluppatore`, poi `autore-documenti` · Dip: R-311 · Dal: 2026-12-21 · Fonte: ADR-0193; richiesta di Jfs del 21/12 (cmsg_019sykApdKEBBe8D8NJyiFEGU1hyFFePEftEtkWPBAtrLD, cmsg_019sykApdKEBBe8D8NJyiFEGC2zi3TEM4pAqFG2KWSPyyv) · Budget: 60 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0 · Visto: #1024 · dad85f91 · 2026-12-24 · claude
  - Chiusura: il server MCP, il contratto dell'API REST (il server è R-237) e i sottocomandi di `dm.py` si generano dal registro; un cancello in CI boccia il disallineamento fra registro, `openapi.json` e catalogo MCP. Il Dip e il testo di R-237 (contratto generato dal registro e non dal manifest) cambiano in una PR sua: un nodo per PR. Nessuna rotta e nessun tool scritti a mano: aggiungere una voce al registro li fa comparire tutti. Misura prima e dopo: tool e sottocomandi identici alla foto di R-235.
  - Misura: `python3 scripts/dm.py registro --check-interfacce` esce 0.
  - Criteri:
    - [ ] REST, MCP e CLI coincidono col registro · `python3 scripts/dm.py registro --check-interfacce`
    - [ ] una voce nuova del registro compare nelle tre interfacce senza altro codice · `python3 -m pytest -q scripts/tests/test_interfacce.py -k voce_nuova`

- [ ] **R-316** Il test di contratto di ogni plugin: una suite sola, parametrica sui plugin accesi
  - Padre: R-234 · Canale: unstable · Resp: `sviluppatore` con `integratore-dm`, poi `autore-documenti` · Dip: R-312, R-313, R-314 · Dal: 2026-12-21 · Fonte: ADR-0193; richiesta di Jfs del 21/12 (cmsg_019sykApdKEBBe8D8NJyiFEGU1hyFFePEftEtkWPBAtrLD, cmsg_019sykApdKEBBe8D8NJyiFEGC2zi3TEM4pAqFG2KWSPyyv) · Budget: 40 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: `scripts/tests/test_contratto_plugin.py` gira su ogni plugin di `integrazioni.toml`: manifest valido, comandi dichiarati nel registro, verificatore con la forma giusta, nessuna scrittura non dichiarata, plugin spento che non lascia comandi nel registro. Un plugin nuovo entra nella suite senza modificarla.
  - Misura: `python3 -m pytest -q scripts/tests/test_contratto_plugin.py` passa.
  - Criteri:
    - [ ] la suite gira su tutti i plugin accesi · `python3 -m pytest -q scripts/tests/test_contratto_plugin.py`
    - [ ] un plugin spento non lascia comandi nel registro · `python3 -m pytest -q scripts/tests/test_contratto_plugin.py -k spento`

- [ ] **R-317** La migrazione degli strumenti esistenti al registro e ai plugin, a lotti, con la misura prima e dopo
  - Padre: R-234 · Canale: unstable · Resp: `integratore-dm` con `piattaforma`, poi `autore-documenti` · Dip: R-315, R-316 · Dal: 2026-12-21 · Fonte: ADR-0193; richiesta di Jfs del 21/12 (cmsg_019sykApdKEBBe8D8NJyiFEGU1hyFFePEftEtkWPBAtrLD, cmsg_019sykApdKEBBe8D8NJyiFEGC2zi3TEM4pAqFG2KWSPyyv) · Budget: 120 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: i 20 sottocomandi e i tool oggi cablati (ComfyUI, pubblicazione Homebrewery, mappe, stampa) passano al registro e, dove ha senso, a plugin accendibili, un lotto per PR. Ogni lotto lascia identiche le uscite (`cattura_uscite_tool.py`), il tempo di avvio di `dm.py` non peggiora oltre la soglia scritta nel primo lotto, e `doctor` resta verde. Il nodo si chiude quando nel manifest non resta un comando fuori dal registro; i lotti sono dichiarati nella PR.  <!-- validate-docs: futuro -->
  - Misura: `python3 scripts/dm.py registro --check` e `python3 scripts/tests/cattura_uscite_tool.py` escono 0.
  - Lotti: 1 (22/12) il meccanismo `strumenti`, il criterio verificato (`integrazioni --check`), la foto rifatta e il plugin «immagini» con comfyui_batch, gpu_orchestra e kaggle_attesa; restano 23 candidati con la stessa ragione (rete o eseguibile esterno), a lotti. 2 (22/12) il plugin «github» con milestone_pr, milestone_pronte, piano_corse, rami_git, release_notes, lavoro_in_corso, distribuzione_dry_run e distribuzione_allinea (la CLI gh o la REST di GitHub); restano 15 candidati. 3 (22/12) i plugin «asset_cc0» (build_texture_cc0, build_emoji_noto) e «prosa_locale» (avvia_languagetool, banco_prosa_locale); restano 11 candidati, per lo più importati da altri tool o senza un gruppo.
  - Criteri:
    - [ ] nessun comando resta fuori dal registro · `python3 scripts/dm.py registro --check`
    - [ ] le uscite sono identiche alla foto di prima · `python3 scripts/tests/cattura_uscite_tool.py`
    - [ ] `doctor` resta verde · `python3 scripts/dm.py doctor --ci`

- [ ] **R-318** La guida per provare i plugin in locale, con i limiti dichiarati
  - Padre: R-234 · Canale: unstable · Resp: `autore-documenti`, poi `lettore-a-freddo` · Dip: R-313, R-316 · Dal: 2026-12-21 · Fonte: ADR-0193; richiesta di Jfs del 21/12 (cmsg_019sykApdKEBBe8D8NJyiFEGU1hyFFePEftEtkWPBAtrLD, cmsg_019sykApdKEBBe8D8NJyiFEGC2zi3TEM4pAqFG2KWSPyyv) · Budget: 30 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: `docs/how-to/GUIDA-PLUGIN-DI-DM.md` dice come accendere un plugin da `integrazioni.toml`, come scriverne uno dall'esempio, come provarlo senza Foundry né rete, come leggere `doctor`, e che cosa non si può provare in locale (servizi remoti, GPU, Foundry). Le chiavi di `integrazioni.toml` sono spiegate nel file stesso con un esempio ciascuna. Un lettore a freddo accende un plugin seguendo solo la guida.
  - Misura: `non verificabile:` la chiarezza si giudica col lettore a freddo; i criteri controllano che la guida e i limiti esistano.
  - Criteri:
    - [ ] la guida esiste e ha la sezione dei limiti · `grep -q '^## I limiti' docs/how-to/GUIDA-PLUGIN-DI-DM.md`
    - [ ] ogni chiave di integrazioni.toml ha un commento con esempio · `python3 scripts/dm.py integrazioni --check-commenti`

- [ ] **R-268** Le gallerie di Zeth della Scena 5 di DEF-2: i pericoli nelle gallerie e le mappe HF-6 rifatte
  - Padre: R-265 · Milestone: continuo · Canale: unstable · Resp: thread dell'arco con `regolista`, `autore-prosa-gioco`, `custode-canone`, `lettore-a-freddo`, poi `cartografo` · Dip: — · Dal: 2026-12-26 · Fonte: card di Jfs 25/12 e 26/12 («Più pericoli e varietà», «Pericolo a est nello scontro», «Sì, va bene»); R-286 rimanda qui le mappe HF-6 · Budget: 20
  - Chiusura: la Scena 5 di `ARC08-DEF-2` ha i pericoli nelle gallerie approvati dal DM e le mappe delle gallerie (HF-6) sono rifatte sul tracciato nuovo.
  - Misura: `grep -c "pozza" "08_La Battaglia Di Hammerfist/ARC08-DEF-2-TRE-GIORNI-DI-SANGUE.md"` da 0 su main a un valore maggiore di 0; `python3 scripts/validate_modules.py` esce 0.
  - Criteri:
    - [ ] la Scena 5 ha la pozza sotto la Torre Est · `grep -q "pozza sotto la Torre Est" "08_La Battaglia Di Hammerfist/ARC08-DEF-2-TRE-GIORNI-DI-SANGUE.md"`
    - [ ] il master passa i controlli di modulo · `python3 scripts/validate_modules.py`
    - [ ] le mappe HF-6 delle gallerie sono rifatte · `test -f "08_La Battaglia Di Hammerfist/Mappe/gallerie-mine/tavole/approvate-26-12/gallerie-1-insieme.svg"`

- [ ] **R-274** `stato_scena`: lo schema dello stato di una scena e il verificatore, condivisi con ARC-08
  - Padre: R-234 · Canale: unstable · Resp: `sviluppatore` con `cartografo`, poi `autore-documenti` · Dip: nessuna · Dal: 2026-12-16 · Fonte: richiesta di Jfs del 16/12; `docs/audit/ricerca-tavolo-del-dm.md` · Budget: 40 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: `scripts/schemas/stato_scena.schema.json` descrive un momento di una scena: mappa di riferimento, fase, `round`, `ingressi` (celle da cui si parte per la raggiungibilità) e, per ogni token, `id`, nome, fazione, cella `[col, riga]` intera con origine in alto a sinistra (la convenzione di `at` nel contratto e di `lights` in `export_uvtt.py`), più i facoltativi `quota_m`, `iniziativa` (risultato e modificatore totale) e `condizioni`. `scripts/stato_scena.py` verifica uno stato contro il contratto della mappa: cella dentro la mappa, non dentro un muro, nessuna sovrapposizione, accesso raggiungibile da un ingresso, linea di vista fra due celle contro i muri; la quota `quota_m` si confronta con la quota della mappa solo se questa è un numero in metri (il campo `quota` del contratto è testo libero: se non si legge, avviso e non errore, tolleranza 0,5 m); con `--immagine` rifiuta una cella non quadrata oltre il 2% (misura del thread ARC-08 sull'atlante Hammerfist, 30 mappe su 34, nel suo resoconto del 16/12 e non ancora nel repo: qui si rifà). Prima di scrivere lo schema si legge la specifica Universal VTT e si annota come le celle si traducono nelle sue unità. Il thread ARC-08 chiama il verificatore da R-267 e dal verificatore di sovrapposizione 372/1372.
  - Misura: `python3 scripts/stato_scena.py --check` esce 0 e `python3 -m pytest -q scripts/tests/test_stato_scena.py` passa, comprese le prove ostili.
  - Criteri:
    - [x] lo schema esiste e uno stato di esempio lo rispetta · `python3 scripts/stato_scena.py --check`
    - [x] cella fuori mappa, in un muro o sovrapposta sono rifiutate, ciascuna con il suo messaggio · `python3 -m pytest -q scripts/tests/test_stato_scena.py -k rifiuti`
    - [x] l'accesso non raggiungibile e la linea di vista bloccata sono segnalati · `python3 -m pytest -q scripts/tests/test_stato_scena.py -k raggiungibilita`
    - [x] una cella non quadrata oltre il 2% è un errore · `python3 -m pytest -q scripts/tests/test_stato_scena.py -k quadratura`
    - [x] una quota in metri fuori tolleranza è un errore e una quota illeggibile è un avviso · `python3 -m pytest -q scripts/tests/test_stato_scena.py -k quota`
    - [x] le coordinate coincidono con quelle di `export_uvtt.py` (centro cella a +0.5) · `python3 -m pytest -q scripts/tests/test_stato_scena.py -k uvtt_coordinate`
    - [x] i 12 contratti di Hammerfist si caricano come mappa di riferimento · `python3 -m pytest -q scripts/tests/test_stato_scena.py -k contratti_hammerfist`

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

- [ ] **R-296** Quando una milestone è pronta, `milestone.yml` apre da solo la PR di rilascio in bozza, senza mai doppioni
  - Padre: D · Canale: testing · Resp: `piattaforma`, `sviluppatore`, `autore-documenti` · Dip: — · Dal: 2026-12-20 · Fonte: card di Jfs 20/12 «Sì, PR in bozza» (cmsg_019sykApdKEBBe8D8NJyiFEGCHMKa15kUyC3J6YmcbEMQ8), ADR-0100, ADR-0152 · Budget: 20 · Milestone: continuo · Thread: Aprire da sola la PR di rilascio
  - Chiusura: il job `rilascio` di `milestone.yml` prepara `rilascio/vX.Y.Z` con `release_plan.py --prepara` e apre la PR in bozza; una alla volta, nessuna se ce n'è una aperta, se il ramo ha già una PR (anche chiusa) o se la versione ha già tag o sezione. Release-please e changesets sono valutati e non adottati (ADR-0191).
  - Misura: `python3 -m pytest -q scripts/tests/test_rilascio.py`: 35 test, di cui 7 eseguono il passo del workflow con una milestone finta, un `gh` finto e un remoto git locale. Non provato su GitHub.
  - Criteri:
    - [x] decisione, preparazione e passo del workflow provati a secco, con i sette casi senza doppioni · `python3 -m pytest -q scripts/tests/test_rilascio.py`
    - [ ] al primo rilascio vero la PR si apre in bozza e i controlli richiesti partono · `non verificabile: serve una milestone pronta su GitHub`

- [ ] **R-294** Il lettore audio e video del tavolo: la scelta fra il player del browser, libVLC e libmpv, con la misura
  - Padre: R-234 · Canale: unstable · Resp: `sviluppatore` con `piattaforma`, poi `autore-documenti` · Dip: R-279 · Dal: 2026-12-20 · Fonte: richiesta di Jfs del 16/12 («un plugin integrato per playare e fare streaming di audio e video, VLC? customizzato?»); `docs/audit/ricerca-tavolo-del-dm.md` §10; scelta di Jfs del 16/12 (YouTube per ora fuori, nessun mostro) · Budget: 30 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0
  - Chiusura: prima un rapporto in `docs/audit/lettore-audio-video.md` che confronta tre candidati sugli stessi file di prova (mp3, ogg, flac, mp4 h264, webm, un flusso di rete di una radio con licenza che lo permette): formati che suonano, peso aggiunto al repo e all'installazione, licenza letta sul sito del progetto e sul pacchetto, passi per il DM. Candidati: l'elemento `<audio>`/`<video>` del browser (nessuna dipendenza, è quello di R-279), `python-vlc` (LGPL-2.1+, richiede VLC installato) e `python-mpv` (GPL-2.0+ o LGPL-2.1+, richiede libmpv). Il candidato di base è il browser; libVLC o libmpv entrano solo se la misura mostra formati o flussi che il browser non suona e che servono davvero al tavolo, e solo come integrazione accendibile e spegnibile (R-236), mai come dipendenza obbligatoria. Il «plugin integrato» è un pannello nella pagina del tavolo (R-276) con elenco, volume, pausa e scaletta di R-279, non un lettore nostro da mantenere. Scelta di Jfs del 20/12 sullo streaming: per ora solo i flussi in ingresso; il rapporto valuta anche se libVLC e libmpv offrono qualcosa che il browser non ha per quei flussi, e se QUIC o WebTransport lato browser serve davvero su un tavolo locale o è un peso in più (server HTTP/3 e certificato), con la direzione della community letta e citata. Richiesta di Jfs del 20/12: prima cosa fanno davvero gli strumenti, i plugin e le librerie, poi il costo dello streaming su QUIC e WebTransport con i pezzi che usa la community, misurando che cosa manca. Candidato per il lato server: `aioquic` (BSD-3-Clause, 1.10.0 del 19/12, con HTTP/3 e WebTransport dichiarato sperimentale nel suo README), da confrontare con l'elemento audio su HTTP semplice sugli stessi file: dipendenze aggiunte e loro peso, tempo al primo suono, passi per il DM (un certificato HTTPS locale è necessario), e che cosa il browser non fa da solo. Il rapporto elenca per ogni strumento che cosa fa e che cosa manca, senza nulla di nostro dove esiste una libreria. Resta fuori, dichiarato: scaricare o suonare da YouTube (regole lette in R-279), trasmettere agli schermi dei giocatori e trasmettere in diretta dal tavolo. Un file o un flusso senza licenza dichiarata nel registro di R-279 non parte. <!-- validate-docs: futuro -->
  - Misura: `non verificabile:` il valore del confronto si giudica dal rapporto; i criteri controllano che sia scritto e che il divieto regga.
  - Criteri:
    - [ ] il rapporto confronta i tre candidati sugli stessi file e chiude con una decisione · `grep -q "^Decisione:" docs/audit/lettore-audio-video.md`
    - [ ] nessun estrattore né scaricatore di flussi di YouTube entra nel repo · `! grep -rIl "yt_dlp\|youtube_dl\|pytube" scripts/ interfacce/ --include=*.py --include=*.toml`
    - [ ] un candidato diverso dal browser è un'integrazione spenta per difetto · `grep -q "enabled = false" docs/audit/lettore-audio-video.md`

- [x] **R-356** Il server dei tool in sola lettura nega tutto, salvo una lista di ammessi provata
  - Padre: R-234 · Canale: testing · Resp: `integratore-dm`, poi `autore-documenti` · Dip: R-235 · Dal: 2026-12-24 · Fonte: revisioni a freddo del server dei tool nel ramo del nodo (ADR-0200) · Budget: 40 · Thread: Progettare la UX del DM separata dal motore · Milestone: v1.6.0 · Visto: #1089 · 04156837 · 2026-12-24 · azione piano
  - Chiusura: senza `--allow-write` parte solo ciò che `scripts/sola_lettura.toml` elenca, e ogni voce gira in prova su una copia del repo senza cambiare file; nomi senza cartelle, nessun percorso in `.git/` o con `~`, nessun valore testuale che cominci per «-», tool di sistema non esposti, stdin chiuso, albero dei processi fermato da timeout e segnali. La scelta è in ADR-0200.
  - Misura: `python3 -m pytest -q scripts/tests/test_sola_lettura_ammessi.py scripts/tests/test_mcp_sola_lettura.py scripts/tests/test_esecutore.py`; tool che partono senza il permesso: 163 su 184 prima, 75 su 177 dopo.
  - Limiti: la prova non vede i processi non Python fuori dalle cartelle fotografate, i rami non percorsi e le combinazioni di argomenti; un tool ammesso legge qualsiasi file del repo; `taskkill` non è provato su Windows. Restano da riammettere con la loro prova i tool negati di uso comune.
  - Criteri:
    - [x] ogni voce ammessa gira e non lascia traccia, parte 1 di 3 · `python3 -m pytest -q scripts/tests/test_sola_lettura_ammessi.py -k parte_1`
    - [x] ogni voce ammessa gira e non lascia traccia, parte 2 di 3 · `python3 -m pytest -q scripts/tests/test_sola_lettura_ammessi.py -k parte_2`
    - [x] ogni voce ammessa gira e non lascia traccia, parte 3 di 3 · `python3 -m pytest -q scripts/tests/test_sola_lettura_ammessi.py -k parte_3`
    - [x] la lista nega ciò che non nomina · `python3 -m pytest -q scripts/tests/test_sola_lettura_ammessi.py -k TestLista`
    - [x] i rifiuti e i censimenti passano · `python3 -m pytest -q scripts/tests/test_mcp_sola_lettura.py`
    - [x] timeout e segnali fermano l'albero dei processi · `python3 -m pytest -q scripts/tests/test_esecutore.py`
    - [x] la decisione è scritta · `test -f plans/adr/ADR-0200-in-sola-lettura-il-server-dei-tool-nega-tutto-salvo-gli-ammessi.md`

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
  - Avanzamento 24/12 (MS-0604): schede ricontrollate e corrette, cancello `scripts/verifica_copie_pregen.py` in CI. Numeri e percentuali riportati anche in DEF-1 e DEF-2. Tre scelte di regola sono del coordinatore e reversibili: Yrsa Attacco Poderoso +8 ai danni, Postura di Borin 2 al giorno, *Suggestione* di Nala di 2° (CD 16).
  - Avanzamento 25/12 (MS-0623): le sei schede da stampa passano a riquadri e tabelle, con velocità in metri e quadretti, equipaggiamento in tabella, Punto eroe in tabella nella scheda e, per Yrsa, il riquadro «Se vieni da D&D 3.5». Poi, su richiesta del DM delle 07:52, anche attacchi, CA, talenti, tratti, lingue e battaglia passano in tabella, riletti da lettori simulati. Il passaggio a tabelle tiene i numeri di main; su card del DM cambia il Nemico Prescelto di Dara (ranger 8° dell'SRD: orchi +4, giganti +2, draghi niente), coi duelli risimulati. `verifica_copie_pregen.py` legge anche le tabelle, e i criteri sull'attacco di Harbek e sui Talenti cercano le tabelle.
  - Chiusura: le schede giocatore (`ARC08-02` §3, handout 1-4b, carte dei poteri) dicono incantesimi al giorno e CD per Harbek, Nala e Dara, l'equipaggiamento di tutti e sei, e la carta di Harbek ha i domini Protezione e Terra con tanti incantesimi quanti gli slot; i numeri che il conto smentisce (attacco di Harbek +13, Potere Divino +20/+15/+10, Giusto Potere, furtivo di Nala +1d6, TS di Borin) sono corretti. Le scelte di regola che restano (tabella del bardo di Nala, livello d'incantatore di Dara, TS di Harbek e Nala, CA e RD di Giusto Potere) sono su card a Jfs.
  - Misura: incantesimi della carta di Harbek oltre gli slot, da 3 a 0 (prima della PR: Cura Moderate ×3, Gravi ×2 e Critiche ×2 contro 7, 6 e 5 slot); schede giocatore senza riga Equipaggiamento in ARC08-02 §3, da 6 a 0: `grep -c "Equipaggiamento" "08_La Battaglia Di Hammerfist/ARC08-02-SCHEDE-PERSONAGGI-REGOLAMENTO.md"` (da 0 nelle schede degli eroi a 6).
  - Criteri:
    - [ ] la carta di Harbek non ha più i domini Guerra · `! grep -qE "Arma Magica\*\*\* \(1°, dominio\)|Arma Spirituale\*\*\* \(2°, dominio\)" "08_La Battaglia Di Hammerfist/ARC08-15-HANDOUTS-GIOCATORE.md"`
    - [ ] l'handout di Harbek dice +13/+8 · `grep -qF "| +13/+8 | 1d8+5 |" "08_La Battaglia Di Hammerfist/ARC08-15-HANDOUTS-GIOCATORE.md"`
    - [ ] le schede giocatore hanno l'equipaggiamento · `test "$(grep -c "Equipaggiamento" "08_La Battaglia Di Hammerfist/ARC08-02-SCHEDE-PERSONAGGI-REGOLAMENTO.md")" -ge 6`
    - [ ] le sei schede giocatore hanno la riga Talenti · `test "$(grep -c '^| Talento |' "08_La Battaglia Di Hammerfist/ARC08-15-HANDOUTS-GIOCATORE.md")" -ge 6`
    - [ ] le card di Jfs sulle scelte di regola hanno risposta · `non verificabile: la risposta sta nella chat`

- [ ] **R-338** Le mura di Hammerfist nel 372 sono alte 10,5 m e le quote si leggono a colpo d'occhio
  - Padre: E · Ramo: campagna · Resp: `sviluppatore` e `cartografo`, poi `regolista`, `custode-canone` e `autore-documenti` · Dip: — · Dal: 2026-12-22 · Fonte: Jfs 22/12 nel thread «Chiarire il Salto della Fiamma di Tordek» (le quote delle mura non si vedevano nel booklet e al tavolo ha improvvisato; mura a 10,5 m, camminamento largo 3 m in cima, card «Sì, le macerie stringono il passo» per Zog'tar) · Budget: 60 · Thread: Chiarire il Salto della Fiamma di Tordek · Milestone: continuo
  - Chiusura: master, mappa M7-B con il suo contratto JSON, booklet e simulazione di Zog'tar dicono le stesse quote: mura 10,5 m, camminamento 3 m con scale e rampe dal cortile. La scelta supera i 10 m del 9/12. Il passo stretto contro Zog'tar è una regola di tavolo del DM, motivata dalle macerie: non è la soglia SRD dello stretto, perché 3 m bastano a una creatura Grande. Le scene di scontro toccate hanno la riga «Quote». Restano a Jfs le domande aperte di MS-0569.
  - Misura: righe con «**Quote» nei DEF 1, 4 e 5 dell'ARC-07, da 0 su main a 10: `grep -c "\*\*Quote" "07_il Portale Della Forgia Eterna"/ARC07-DEF-[145]-*.md`; booklet e collaudo senza errori. Le lunghezze delle scale (circa 11 m) e il rientro di Thorik (4 round, 5 dalla rampa) sono [INFERRED]; la baseline passa da 68 a 71.
  - Criteri:
    - [x] il master del viaggio scrive il camminamento a 10,5 m · `grep -q "camminamento in cima alle mura (+10,5 m" "07_il Portale Della Forgia Eterna/ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md"`
    - [x] la mappa M7-B mette il camminamento a 10,5 m · `grep -q "camminamento sul colmo +10,5 m" "07_il Portale Della Forgia Eterna/Mappe/ARC07-MAPPE-DEFINITIVO.md"`
    - [x] i DEF 1, 4 e 5 hanno le righe delle quote · `test "$(grep -h '\*\*Quote' "07_il Portale Della Forgia Eterna/ARC07-DEF-1-PIANO-TERRA-TERROS.md" "07_il Portale Della Forgia Eterna/ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md" "07_il Portale Della Forgia Eterna/ARC07-DEF-5-RITORNO-HAMMERFIST.md" | wc -l)" -ge 10`
    - [x] la mappa M7-B passa il collaudo · `python3 scripts/collaudo_mappe.py "07_il Portale Della Forgia Eterna/Mappe/ARC07-MAPPE-DEFINITIVO.md"`
    - [x] il contratto JSON è identico alla griglia · `python3 -m pytest -q scripts/tests/test_contratti_mappe.py`
    - [x] il confronto 372/1372 segue le gru spostate · `python3 -m pytest -q scripts/tests/test_sovrapposizione_372_1372.py`
    - [x] i master restano conformi · `python3 scripts/validate_modules.py`
    - [x] i manifest dei booklet sono validi · `python3 scripts/validate_booklets.py`
    - [x] le marche INFERRED tornano con la baseline · `python3 scripts/inventory_inferred.py --check`
    - [ ] Jfs ha scelto sulle domande aperte (gru, argani, drago a 19,5 m, GS di M7-B, passaggio segreto) · `non verificabile: la risposta sta nella chat`
    - [ ] le quote si leggono a colpo d'occhio al tavolo · `non verificabile: lo dice Jfs dopo una serata col booklet`

- [ ] **R-364** La battaglia campale di Hammerfist: libretto dei giocatori, booklet del DM, simulatore e prova al tavolo
  - Padre: E · Ramo: campagna · Milestone: continuo
  - Resp: thread della battaglia campale con `autore-prosa-gioco`, `regolista`, `custode-canone`, `lettore-a-freddo` e `autore-documenti` · Dip: R-365, R-366, R-367, R-368, R-369, R-373 · Dal: 2026-12-24 · Fonte: Jfs 24/12, MS-0610 · Budget: 200 · Thread: Scrivere il manuale della battaglia campale
  - Avanzamento 24/12: libretto dei giocatori, booklet del DM (ARC08-19), scaramuccia e battaglia media con mappe e fascicoli brevi, in proposta e letti solo da lettori simulati; nessuna prova al tavolo.
  - Chiusura: i nodi figli sono chiusi: i due booklet sono scritti sull'arco esistente, le soglie sono misurate, la prova del 6/1/2027 è stata giocata e i resoconti sono entrati nei testi.
  - Misura: `python3 -m pytest -q plans/esperimenti/battaglia-campale-2026-12-24` passa; la prova al tavolo non è verificabile da un comando.
  - Criteri:
    - [ ] i sei figli sono chiusi · `! grep -qE '^- \[[ ~!]\] \*\*R-(36[5-9]|373)\*\*' plans/PIANO-RIPRESA-ORCHESTRATA.md`

- [ ] **R-365** Urgenze, esiti e posture dell'orda: regole scritte per giocatori e DM
  - Padre: R-364 · Ramo: campagna · Milestone: continuo
  - Resp: thread della battaglia campale con `regolista` e `custode-canone` · Dip: — · Dal: 2026-12-24 · Fonte: Jfs 24/12, MS-0610 · Budget: 60 · Thread: Scrivere il manuale della battaglia campale
  - Avanzamento 24/12: urgenze nel libretto §12 e nel gradino 3; taratura nel simulatore (il secondo e il terzo giorno restano fuori soglia).
  - Chiusura: due urgenze al giorno (una da due eroi) con esito scritto, le posture dell'orda con i loro segnali, orsi delle carogne e fumo sono nel libretto e in ARC08-19, e il DM ha detto sì su ciò che è ancora proposta.
  - Misura: `grep -c "rgenz" "08_La Battaglia Di Hammerfist/ARC08-18-LIBRETTO-BATTAGLIA-CAMPALE.md" "08_La Battaglia Di Hammerfist/ARC08-19-SEGRETI-DELL-ORDA.md"` trova la regola in entrambi i file.
  - Criteri:
    - [x] il libretto dice le urgenze · `grep -q "### Le urgenze" "08_La Battaglia Di Hammerfist/ARC08-18-LIBRETTO-BATTAGLIA-CAMPALE.md"`
    - [x] le posture dell'orda sono nella parte del DM · `grep -qi "tenaglia" "08_La Battaglia Di Hammerfist/ARC08-19-SEGRETI-DELL-ORDA.md"`

- [ ] **R-366** Simulatore e misure della battaglia campale
  - Padre: R-364 · Ramo: campagna · Milestone: continuo
  - Resp: `sviluppatore` con `regolista` · Dip: R-264 · Dal: 2026-12-24 · Fonte: Jfs 24/12, MS-0610 · Budget: 60 · Thread: Scrivere il manuale della battaglia campale
  - Avanzamento 24/12: sim.py, urgenze.py, scaramuccia.py, battaglia_media.py e duello_capitano.py con le misure in plans/esperimenti; senza brecce G1-2 73% bene e 19% a caso con le regole di partenza; urgenze.py gioca il duello col comandante e il terzo giorno ha danno serio 45-48% contro un obiettivo di 10-40: non tutte le soglie passano.
  - Chiusura: il simulatore di riferimento gioca le regole del libretto (compreso il duello col comandante nelle urgenze) e le soglie fissate prima delle misure sono rispettate, oppure lo scarto è accettato dal DM.
  - Misura: `python3 -m pytest -q plans/esperimenti/battaglia-campale-2026-12-24` (96 test il 24/12).
  - Criteri:
    - [x] i test del simulatore passano · `python3 -m pytest -q plans/esperimenti/battaglia-campale-2026-12-24`
    - [ ] le soglie sono rispettate o lo scarto è accettato · non verificabile: il giudizio sta nella chat

- [ ] **R-367** Il libretto dei giocatori della campale (ARC08-18): tutorial a gradini, fogli e regole
  - Padre: R-364 · Ramo: campagna · Milestone: continuo
  - Resp: `autore-prosa-gioco` con `lettore-a-freddo` e `custode-canone` · Dip: R-264, R-365 · Dal: 2026-12-24 · Fonte: Jfs 24/12, MS-0610 · Budget: 40 · Thread: Scrivere il manuale della battaglia campale
  - Avanzamento 24/12: tre giri di lettori simulati, punti oscuri 4/4/11, poi 3/3/3, poi 0/0/0; consegna ai giocatori prevista il 30/12 e non fatta.
  - Avanzamento 25/12: la ferocia normale dell'assedio è **terrificante** (scelta del DM, «Si l orda e feroce e spietata non sono mammolette»): +1 ad AU e DU di ogni reparto dell'orda, già nei numeri stampati di ARC08-18 §10-11 e ARC08-19 §2 e §4, DEF-1 avanguardia e DEF-2 tabelle. Misura 25/12 (`plans/esperimenti/battaglia-campale-2026-12-24/README.md`): senza brecce G1-2 bene / caso 84,8 / 29,8 prima, 70,0 / 12,7 dopo, 70,8 / 13,7 con gli orchi ad AU 9 (RC-004, da confermare col DM). Il grado più duro non è definito: domanda aperta in ARC08-19 §11.
  - Chiusura: i lettori a freddo giocano senza punti oscuri, i giocatori lo hanno ricevuto e le loro critiche sull'italiano e sulle regole sono entrate.
  - Misura: `python3 scripts/validate_prosa.py --documenti "08_La Battaglia Di Hammerfist/ARC08-18-LIBRETTO-BATTAGLIA-CAMPALE.md"` e le risposte dei giocatori, non verificabili da comando.
  - Criteri:
    - [x] il libretto ha i cinque gradini · `grep -q "Gradino 5" "08_La Battaglia Di Hammerfist/ARC08-18-LIBRETTO-BATTAGLIA-CAMPALE.md"`
    - [ ] i giocatori lo hanno letto e risposto · non verificabile: la consegna e le risposte stanno fuori dal repo
    - [x] l'orda del libretto è terrificante, i numeri stampati sono quelli · `grep -q '| \*\*Hobgoblin\*\* | 13 | 23 | 10 |' "08_La Battaglia Di Hammerfist/ARC08-18-LIBRETTO-BATTAGLIA-CAMPALE.md"`

- [ ] **R-368** Il booklet del DM della campale (ARC08-19 e ciò che gli sta intorno)
  - Padre: R-364 · Ramo: campagna · Milestone: continuo
  - Resp: `autore-master` con `regolista`, `custode-canone` e `lettore-a-freddo` · Dip: R-264, R-367 · Dal: 2026-12-24 · Fonte: Jfs 24/12, MS-0610 · Budget: 60 · Thread: Scrivere il manuale della battaglia campale
  - Avanzamento 24/12: ARC08-19 ha chi muove chi, urgenze, comandanti e pause; un lettore simulato l'ha provato. Domanda al DM, dopo il 6/1: il presagio di Dara toglie agli orchi il +1 AU e il −2 DU al primo round? Consigliata: sì, tutti e due.
  - Chiusura: il DM ha un documento unico per arbitrare, con chi muove chi, urgenze, posture, comandanti e pause, e le frasi dell'arco che contraddicono il libretto sono allineate (DEF-1 sulla consegna del libretto, ARC08-19 sul sorvolo, DEF-2 su Dara).
  - Misura: `python3 scripts/validate_modules.py` e la lettura di Jfs, non verificabile da comando.
  - Criteri:
    - [x] ARC08-19 non ha più la domanda aperta sul sorvolo · `! grep -q "è uno solo in tutto" "08_La Battaglia Di Hammerfist/ARC08-19-SEGRETI-DELL-ORDA.md"`
    - [x] DEF-2 non dice più che Dara non è mai del DM · `! grep -q "non è mai del DM" "08_La Battaglia Di Hammerfist/ARC08-DEF-2-TRE-GIORNI-DI-SANGUE.md"`
    - [x] DEF-1 è allineato alla consegna anticipata del libretto · `! grep -q "che i giocatori non hanno ancora" "08_La Battaglia Di Hammerfist/ARC08-DEF-1-OMBRA-SULLA-MONTAGNA.md"`

- [ ] **R-369** Fogli delle perdite e pause fra le sessioni
  - Padre: R-364 · Ramo: campagna · Milestone: continuo
  - Resp: `autore-master` con `regolista` e `impaginatore` · Dip: R-367 · Dal: 2026-12-24 · Fonte: Jfs 24/12, MS-0610 · Budget: 30 · Thread: Scrivere il manuale della battaglia campale
  - Avanzamento 24/12: nel libretto ci sono il foglio delle perdite e il gradino sulla pausa; in ARC08-19 §11 ci sono il rapporto delle perdite e la pausa fra due serate; manca l'impaginazione del booklet del DM.
  - Chiusura: ogni eroe ha il suo foglio delle perdite e il DM il suo, con gli eventi e il rapporto perdite fra una sessione e l'altra, e le pagine stanno nei booklet.
  - Misura: non verificabile: la resa a stampa la giudica Jfs a vista.
  - Criteri:
    - [x] il foglio delle perdite è nel libretto · `grep -q "### Il foglio delle perdite" "08_La Battaglia Di Hammerfist/ARC08-18-LIBRETTO-BATTAGLIA-CAMPALE.md"`
    - [ ] il foglio del DM e le pause sono scritti e impaginati · non verificabile: il testo è in ARC08-19 §11, il booklet del DM non è impaginato

- [ ] **R-373** Prove della campale: letture a freddo, scaramuccia al ponte e tavolo del 6/1/2027
  - Padre: R-364 · Ramo: campagna · Milestone: continuo
  - Resp: thread della battaglia campale con `lettore-a-freddo`, `cartografo` e il DM · Dip: R-367 · Dal: 2026-12-24 · Fonte: Jfs 24/12, MS-0610 · Budget: 40 · Thread: Scrivere il manuale della battaglia campale
  - Avanzamento 24/12: scaramuccia (ARC08-05..07) e battaglia media (ARC08-08, 09) lette a freddo da lettori simulati; fascicoli brevi con le mappe dentro, di 8+3 e 10+4 pagine, congelati per il 6/1 fuori dal repo (cartella di progetto `battaglia-campale/congelati-per-il-6-gennaio`); vittorie simulate della scaramuccia 74/80/86% con scelte buone al 50/60/70; regole di prova, non canone. 25/12: mappe in un booklet a parte, scaramucce A e B con simulatore, media e scaramuccia corrette dopo una prova generale simulata (MS-0633).
  - Avanzamento 1/1/2027: lo stile di mappa v11, scelto il 25/12 per tutte le battaglie campali, è nel repo con sei mappe (`mappe/stile-v11/`, MS-0688); i libretti montano ancora lo stile precedente.
  - Avanzamento 1/1/2027: sui fogli v11 sono nominati gli autori delle icone (CC BY 3.0), MS-0690.
  - Chiusura: la scaramuccia ha la sua mappa disegnata, è giocata al tavolo il 6/1/2027 e il foglio dei resoconti (ARC08-07) è compilato e portato nei testi.
  - Misura: non verificabile: la prova è al tavolo; `python3 scripts/validate_maps.py` dirà se la mappa entra.
  - Criteri:
    - [x] i tre fogli della scaramuccia sono nel repo · `test -f "08_La Battaglia Di Hammerfist/ARC08-05-SCARAMUCCIA-FOGLIO-GIOCATORI.md" && test -f "08_La Battaglia Di Hammerfist/ARC08-06-SCARAMUCCIA-FOGLIO-DM.md" && test -f "08_La Battaglia Di Hammerfist/ARC08-07-SCARAMUCCIA-FOGLIO-RESOCONTI.md"`
    - [ ] la scaramuccia ha la mappa disegnata · non verificabile: la mappa è nel fascicolo dei giocatori, fuori dal repo; nel foglio c'è lo schema
    - [ ] la prova è giocata e i resoconti sono entrati · non verificabile: avviene al tavolo

- [ ] **R-374** Dopo la prova: la storia che segue la campale del 6/1/2027
  - Padre: E · Ramo: campagna · Milestone: continuo
  - Resp: thread dell'arco con `autore-master` e `sincronizzatore-giocato` · Dip: R-373 · Dal: 2026-12-24 · Fonte: Jfs 24/12, MS-0610 · Budget: 30 · Thread: Scrivere il manuale della battaglia campale
  - Avanzamento 24/12: non iniziato.
  - Chiusura: ciò che la prova e le serate della campale cambiano (regole tenute, perdite, esiti) è scritto in ARC08-10 e nelle serate successive, e il giocato è sul ramo di gruppo.
  - Misura: non verificabile: dipende dal tavolo.
  - Criteri:
    - [ ] la prova R-373 è chiusa · `grep -q "^- \[x\] \*\*R-373\*\*" plans/PIANO-RIPRESA-ORCHESTRATA.md`

- [ ] **R-396** Vedute dell'orda in marcia su Hammerfist, dal torrione e dagli spalti, con la sua mappa tattica (ARC-08)
  - Padre: E · Ramo: campagna · Milestone: continuo
  - Resp: thread delle immagini ambientali con `cartografo`, `art-director`, `custode-canone` e `autore-documenti` · Dip: — · Dal: 2026-12-30 · Fonte: Jfs 26/12 e 29/12 nel thread (il coordinatore lo chiamava R-386, numero già preso dalla #1155) · Budget: 60
  - Chiusura: Jfs approva le vedute di un'orda di circa 900 creature in marcia verso Hammerfist, senza accampamento (al massimo fuochi), e la disposizione e le mappe dell'orda usate per disegnarle dicono la stessa cosa.
  - Misura: non verificabile: l'approvazione è di Jfs. Il 31/12 Jfs ha approvato la veduta larga di notte e il cannocchiale sul cavaliere, entrate in `08_La Battaglia Di Hammerfist/immagini/`; la veduta di giorno è in un nuovo giro e il nodo resta aperto.
  - Limiti: la resa è su Kaggle, un lancio ogni 4 ore per tutto il progetto; nei prompt nessun titolo, nome o disegno riconoscibile del film citato da Jfs, che vale solo come effetto di massa.
  - Stato 31/12: le immagini grandi seguono la «regola mista» scelta da Jfs (MS-0675); il volume di tavole di ARC-08 aspetta il parere di Jfs, e il nodo resta aperto.
  - Stato 1/1: il volume di tavole di ARC-08 è approvato da Jfs senza i nomi, con la notte schiarita (MS-0677). Restano la veduta dalle mura e cinque ritratti di alleati.
  - Criteri:
    - [ ] a. disposizione dell'orda in marcia, senza accampamento, controllata sul master e sulle mappe di ARC-08 · `non verificabile: confronto di lettura con il master`
    - [ ] b. mappe tattiche dell'orda rifatte dove dicono accampamento o una disposizione diversa · `non verificabile: scelta di Jfs sulla mappa`
    - [ ] c. due o tre vedute dal punto di tiro del personaggio sul torrione, con le figure contate e i difetti scritti · `non verificabile: scelta di Jfs sulle immagini`
    - [ ] d. una veduta dagli spalti all'alba del Giorno 1, con i reparti fra 60 e 300 m · `non verificabile: scelta di Jfs sulle immagini`

### ARC-09: dal Cerchio a Dauth (richiesta di Jfs del 30/12)

- [ ] **R-422** L'arco 09 approvato il 30/12 è completo e giocabile: rito, anello, Dauth, Sonjak, anime, regia, mappe e handout
  - Padre: E · Canale: unstable · Resp: coordinatore, poi `autore-documenti` · Dip: R-423, R-424, R-425, R-426, R-427, R-428, R-429, R-430, R-431, R-432, R-433 · Dal: 2026-12-30 · Fonte: Jfs 30/12 20:00Z (cmsg_019sykApdKEBBe8D8NJyiFEGAB3jXK71KhSR9nm5xj3Gnr) · Budget: 5 · Milestone: v1.6.0
  - Chiusura: gli undici nodi figli sono chiusi.
  - Misura: non verificabile: oggi mancano gli undici figli.
  - Criteri:
    - [ ] il piano non ha stalli né cicli · `python3 scripts/piano_ripresa.py --check`
    - [ ] nessun figlio resta aperto · `non verificabile: la prova sono i Visti di R-423…R-433`

- [ ] **R-423** Il rito al Cerchio Sacro e il debito di Thorik si giocano da un file solo, senza i testi vecchi che lo contraddicono
  - Padre: R-422 · Canale: unstable · Resp: `custode-canone`, `regolista`, `autore-prosa-gioco`, `lettore-a-freddo`, poi `autore-documenti` · Dip: — · Dal: 2026-12-30 · Fonte: Jfs 30/12 20:00Z (cmsg_019sykApdKEBBe8D8NJyiFEGAB3jXK71KhSR9nm5xj3Gnr); canone del 30/12 censito in R-385 · Budget: 40 · Milestone: v1.6.0
  - Chiusura: scena, visione della candela, zona senza magia, veleno e ondate stanno in `P1C-Debito-della-Radice-SCENA`; i due file P1C vecchi, la timeline P1A, il QUICKSTART §8.5 e le mappe non dicono il contrario; lo stato del debito va sul ramo di gruppo (`sincronizzatore-giocato`).
  - Misura: non verificabile: il testo già scritto è in un ramo locale e arriva con la PR del nodo; oggi manca gli statblocchi legali dei drow, PE e tesoro, la mappa con sette o otto pietre decisa, le conseguenze riportate in P1A e nello stato, la lettura a freddo e la scelta di Jfs sulla taratura.
  - Criteri:
    - [x] la scena c'è · `test -f "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P1C-Debito-della-Radice-SCENA.md"`
    - [ ] nessuna domanda aperta nelle pagine del nodo · `! grep -n "INFERRED" "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P1C-Debito-della-Radice-SCENA.md"`
    - [x] i box passano il controllo di prosa · `python3 scripts/validate_prosa.py "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P1C-Debito-della-Radice-SCENA.md"`
    - [ ] mastini, assassino e Borin non sono più nelle ondate del Cerchio · `! grep -ni "mastin\|assassin\|Borin" "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P1C-Rituale-COMPLETO-SCALE-fight.md"`
    - [x] statblocchi e moduli passano i controlli · `python3 scripts/validate_bestiario.py && python3 scripts/validate_modules.py`
    - [ ] lettura a freddo di un DM e di un giocatore senza rilievi rossi · `non verificabile: la prova è il rapporto di `lettore-a-freddo``
    - [ ] il materiale è su main · `non verificabile: la prova è il Visto del merge`

- [ ] **R-424** L'anello nello Zaino viene reclamato dal doppelganger al Torneo di Dauth, con un colpo che si può giocare e smascherare
  - Padre: R-422 · Canale: unstable · Resp: `custode-canone`, `regolista`, `autore-prosa-gioco`, `lettore-a-freddo`, poi `autore-documenti` · Dip: — · Dal: 2026-12-30 · Fonte: Jfs 30/12 20:00Z (cmsg_019sykApdKEBBe8D8NJyiFEGAB3jXK71KhSR9nm5xj3Gnr) · Budget: 25 · Milestone: v1.6.0
  - Chiusura: `P2B-Torneo-DAUTH-ANELLO-RECLAMATO` ha ascolto, colpo, difese e le tre fini, con lo statblocco del doppelganger come build legale e il rimando dalla Torre.
  - Misura: non verificabile: il testo già scritto è in un ramo locale e arriva con la PR del nodo; la caccia senza anello è scritta in ANELLO-RECLAMATO (sì di Jfs 30/12); la lettura a freddo è fatta (come giocatore solo sul box); oggi manca il collaudo al tavolo delle probabilità di ascolto e la risposta alle domande INFERRED della scheda.
  - Criteri:
    - [x] la traccia c'è · `test -f "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2B-Torneo-DAUTH-ANELLO-RECLAMATO.md"`
    - [x] il doppelganger ha il suo statblocco · `ls Bestiario/png/*[Dd]oppelganger* Bestiario/villain/*[Dd]oppelganger* Bestiario/mostri/*[Dd]oppelganger* 2>/dev/null | grep -q .`
    - [ ] nessuna domanda aperta nelle pagine del nodo · `! grep -n "INFERRED" "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2B-Torneo-DAUTH-ANELLO-RECLAMATO.md" Bestiario/villain/doppelganger-sicario-cr13.md`
    - [x] statblocchi e moduli passano i controlli · `python3 scripts/validate_bestiario.py && python3 scripts/validate_modules.py`
    - [ ] lettura a freddo di un DM e di un giocatore senza rilievi rossi · `non verificabile: la prova è il rapporto di `lettore-a-freddo``
    - [ ] il materiale è su main · `non verificabile: la prova è il Visto del merge`

- [ ] **R-425** Sotto Dauth il pozzo, le scosse, il balor vincolato e la Pietra Chiara si giocano al Giorno 33, con il ritorno dopo Rethmar
  - Padre: R-422 · Canale: unstable · Resp: `custode-canone`, `regolista`, `autore-prosa-gioco`, `lettore-a-freddo`, poi `autore-documenti` · Dip: — · Dal: 2026-12-30 · Fonte: Jfs 30/12 20:00Z (cmsg_019sykApdKEBBe8D8NJyiFEGAB3jXK71KhSR9nm5xj3Gnr) · Budget: 35 · Milestone: v1.6.0
  - Chiusura: `P2B-Torneo-DAUTH-BALOR-SOTTO-DAUTH` ha le tre scosse, il ponte, il patto, i tre round di fuga e la scelta con i suoi costi; il riferimento del Torneo, la Carta C e gli HOOKS rimandano lì.
  - Misura: non verificabile: il testo già scritto è in un ramo locale e arriva con la PR del nodo; oggi manca lo statblocco degli scavatori drow, la riga del balor dal Bestiario, il prezzo della Pietra Chiara sul manuale, la regola di chi appeso fallisce Arrampicarsi, quanta gente in meno arriva a Rethmar, box, PE, tesoro e lettura a freddo.
  - Criteri:
    - [ ] la scena c'è · `test -f "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2B-Torneo-DAUTH-BALOR-SOTTO-DAUTH.md"`
    - [ ] nessuna domanda aperta nelle pagine del nodo · `! grep -n "INFERRED" "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2B-Torneo-DAUTH-BALOR-SOTTO-DAUTH.md"`
    - [ ] i box passano il controllo di prosa · `python3 scripts/validate_prosa.py "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2B-Torneo-DAUTH-BALOR-SOTTO-DAUTH.md"`
    - [ ] la caduta dal ponte ha la sua regola · `grep -qi "cade dal ponte\|caduta dal ponte" "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2B-Torneo-DAUTH-BALOR-SOTTO-DAUTH.md"`
    - [ ] statblocchi e moduli passano i controlli · `python3 scripts/validate_bestiario.py && python3 scripts/validate_modules.py`
    - [ ] lettura a freddo di un DM e di un giocatore senza rilievi rossi · `non verificabile: la prova è il rapporto di `lettore-a-freddo``
    - [ ] il materiale è su main · `non verificabile: la prova è il Visto del merge`

- [ ] **R-426** Sonjak sceglie fra Lolth e Zuggtmoy sul destino di Xilthra, e tutte e due le schede sono pronte
  - Padre: R-422 · Canale: unstable · Resp: `custode-canone`, `regolista`, `autore-prosa-gioco`, `lettore-a-freddo`, poi `autore-documenti` · Dip: — · Dal: 2026-12-30 · Fonte: Jfs 30/12 20:00Z (cmsg_019sykApdKEBBe8D8NJyiFEGAB3jXK71KhSR9nm5xj3Gnr) · Budget: 30 · Milestone: v1.6.0
  - Chiusura: il bivio dei Giorni 35-37 è in `Sonjak.md`; la Matrona fungina ha una scheda ricalcolata con `Boost log:` dentro APL+4; Xilthra è la figlia nella sua scheda e nel sabotaggio dei campi.
  - Misura: non verificabile: il testo già scritto è in un ramo locale e arriva con la PR del nodo; oggi manca la scheda della Matrona, il modello fungino verificato, i due indizi prima di Rethmar nel testo, il sabotaggio dei campi aggiornato e la lettura a freddo.
  - Criteri:
    - [ ] la Matrona ha il suo Boost log · `grep -qi "Boost log" Bestiario/villain/Sonjak/*[Mm]atrona*.md`
    - [ ] Xilthra figlia è nella sua scheda · `grep -qi "figlia" Bestiario/villain/xilthra-velssin-cr13.md`
    - [ ] il sabotaggio dei campi lo dice · `grep -qi "figlia di Sonjak" "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P3-Sabotaggio-Campi-Drow-TESTO.md"`
    - [ ] statblocchi e moduli passano i controlli · `python3 scripts/validate_bestiario.py && python3 scripts/validate_modules.py`
    - [ ] lettura a freddo di un DM e di un giocatore senza rilievi rossi · `non verificabile: la prova è il rapporto di `lettore-a-freddo``
    - [ ] il materiale è su main · `non verificabile: la prova è il Visto del merge`

- [ ] **R-427** Le anime tenute da Lolth si liberano con una missione di una notte, con incontri montati e il prezzo del ritorno
  - Padre: R-422 · Canale: unstable · Resp: `custode-canone`, `regolista`, `autore-prosa-gioco`, `lettore-a-freddo`, poi `autore-documenti`, con `cartografo` · Dip: R-423 · Dal: 2026-12-30 · Fonte: Jfs 30/12 20:00Z (cmsg_019sykApdKEBBe8D8NJyiFEGAB3jXK71KhSR9nm5xj3Gnr) · Budget: 30 · Milestone: v1.6.0
  - Chiusura: `P1C-Anime-di-Lolth-QUEST` ha i tre passaggi con statblocchi, mappa, box, tempo limite, costo del richiamo e la parte del giocatore il cui PG è morto.
  - Misura: non verificabile: il testo già scritto è in un ramo locale e arriva con la PR del nodo; oggi manca gli incontri montati dagli statblocchi SRD, la mappa, i box, PE e tesoro e la lettura a freddo.
  - Criteri:
    - [ ] la missione c'è · `test -f "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P1C-Anime-di-Lolth-QUEST.md"`
    - [ ] ha la sua mappa · `ls "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Mappe"/*Anime* | grep -q .`
    - [ ] nessuna domanda aperta nelle pagine del nodo · `! grep -n "INFERRED" "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P1C-Anime-di-Lolth-QUEST.md"`
    - [ ] statblocchi e moduli passano i controlli · `python3 scripts/validate_bestiario.py && python3 scripts/validate_modules.py`
    - [ ] lettura a freddo di un DM e di un giocatore senza rilievi rossi · `non verificabile: la prova è il rapporto di `lettore-a-freddo``
    - [ ] il materiale è su main · `non verificabile: la prova è il Visto del merge`

- [ ] **R-428** La regia dell'arco 09 ha un calendario solo: due convogli, scene calme fra i colpi e nessun file che si contraddice
  - Padre: R-422 · Canale: unstable · Resp: `custode-canone`, poi `autore-documenti` e `lettore-a-freddo` · Dip: R-423, R-425, R-382 · Dal: 2026-12-30 · Fonte: Jfs 30/12 20:00Z (cmsg_019sykApdKEBBe8D8NJyiFEGAB3jXK71KhSR9nm5xj3Gnr) · Budget: 20 · Milestone: v1.6.0
  - Chiusura: HOOKS, QUICKSTART, riferimento di Dauth e subquest dicono gli stessi giorni (33 lance e mercenari, 36 feriti e civili); Witchcross ha un giorno solo; il titolo di P1C dice 25; ADR-0164 è aggiornato e la questione del convoglio lasciata aperta in R-151 risulta chiusa (due convogli); le tre regole di regia entrano se Jfs le approva. Scrive l'origine rigiocabile dei 300 nani di Dauth: le Shining Axes, compagnia mercenaria di RHoD («Mercenary Gold», contratto di Lord Jarmaath), diventate 300 nella campagna; la paga recuperata è un fatto giocato e sta solo sul ramo di gruppo. Le cifre degli scenari di Rethmar sono quelle di Armate-CALCOLI §6 (card di Jfs del 10/12, R-242): ARMATE-SYNC §3, RETHMAR-STRUTTURA, SINCRONIZZAZIONE e la prosa di `state.md` rimandano lì. Le date dei file P1C e di Nimon's Gap restano a R-382.
  - Misura: non verificabile: il testo già scritto è in un ramo locale e arriva con la PR del nodo; oggi manca l'allineamento di Witchcross, del titolo di P1C, dei box d'arrivo, dell'ADR-0164 e la risposta di Jfs sulle tre regole di regia.
  - Criteri:
    - [ ] il secondo convoglio è scritto negli HOOKS · `grep -q "Secondo convoglio" "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-HOOKS-INTEGRATION-MASTER.md"`
    - [ ] nessun rito al Giorno 21 nei file P1C · `! grep -n "Giorno 21\|Day 21" "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P1C-Rituale-COMPLETO-SCALE.md" "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P1C-Rituale-COMPLETO-SCALE-fight.md"`
    - [ ] rimandi e documenti in pari · `python3 scripts/verifica_rimandi.py && python3 scripts/validate_docs.py`
    - [ ] il materiale è su main · `non verificabile: la prova è il Visto del merge`

- [ ] **R-429** Le scene nuove dell'arco 09 hanno mappe e handout pronti per il tavolo
  - Padre: R-422 · Canale: unstable · Resp: `cartografo`, `autore-prosa-gioco`, `impaginatore`, poi `lettore-a-freddo` · Dip: R-423, R-424, R-425, R-426, R-427 · Dal: 2026-12-30 · Fonte: Jfs 30/12 20:00Z (cmsg_019sykApdKEBBe8D8NJyiFEGAB3jXK71KhSR9nm5xj3Gnr) · Budget: 30 · Milestone: v1.6.0
  - Chiusura: Cerchio Sacro, pozzo e caverna col ponte, piazza del tempio e la Rete hanno la mappa a griglia e il render; i box dei biglietti del round 15 e il sogno sono handout stampabili.
  - Misura: non verificabile: oggi manca tutte le mappe nuove e gli handout.
  - Criteri:
    - [ ] le mappe passano il controllo · `python3 scripts/validate_maps.py`
    - [ ] c'è la mappa del pozzo · `ls "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Mappe"/*[Pp]ozzo* | grep -q .`
    - [ ] ci sono gli handout del Cerchio · `ls "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Immagini-Handout" | grep -qi "cerchio"`
    - [ ] il materiale è su main · `non verificabile: la prova è il Visto del merge`

- [ ] **R-430** Witchcross: il Giorno 24 Hella può portare via la gente, e all'assedio si vede se l'ha fatto
  - Padre: R-422 · Canale: unstable · Resp: `autore-prosa-gioco`, `custode-canone`, `lettore-a-freddo`, poi `autore-documenti` · Dip: — · Dal: 2026-12-30 · Fonte: Jfs 30/12 20:10Z (cmsg_019sykApdKEBBe8D8NJyiFEGFVjdJnDL8uzdQLryUJmkGN), sulle tre bozze · Budget: 15 · Milestone: v1.6.0
  - Chiusura: la scena è in HOOKS-Hella, la mappa P1B non parla più di Nimon's Gap, il costo per il gruppo e il numero dei Servitori in meno hanno una fonte o una scelta di Jfs, e l'esito entra nell'assedio.
  - Misura: non verificabile: il testo già scritto è in un ramo locale e arriva con la PR del nodo; prezzo e Servitori sono scritti (sì di Jfs 30/12: scorta al posto dei campi, 22 invece di 45); oggi manca l'esito nel file dell'assedio.
  - Criteri:
    - [ ] la scena c'è · `grep -q "Witchcross: portare via la gente" "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-HOOKS-Hella-SacredForest.md"`
    - [ ] nessuna domanda aperta nella scena · `! grep -q "INFERRED — Quanto costa" "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-HOOKS-Hella-SacredForest.md"`
    - [ ] il materiale è su main · `non verificabile: la prova è il Visto del merge`

- [ ] **R-431** La Cerimonia delle 100 Asce ha la variante col Re morto, e le 150 lance vengono dai clan scappati prima dell'assedio
  - Padre: R-422 · Canale: unstable · Resp: `custode-canone`, `autore-prosa-gioco`, `lettore-a-freddo`, poi `autore-documenti` · Dip: — · Dal: 2026-12-30 · Fonte: Jfs 30/12 20:10Z (cmsg_019sykApdKEBBe8D8NJyiFEGFVjdJnDL8uzdQLryUJmkGN), sulle tre bozze · Budget: 15 · Milestone: v1.6.0
  - Chiusura: la Cerimonia ha il §7-bis; ARC08-10, Khorn, la subquest di Dauth e le Armate dicono che col Re morto non partono né le lance né i 30; i due flussi D10 (300 mercenari, 150 lance) restano; il raduno dei clan sta nei giorni di marcia di Khorn (appoggio: RHoD, introduzione, Hammerfist Holds, «Clan Muster»).
  - Misura: non verificabile: il testo già scritto è in un ramo locale e arriva con la PR del nodo; favore e raduno dei clan sono scritti (sì di Jfs 30/12); oggi mancano i box di Tempestas e Lythiel coerenti nelle date e il Visto.
  - Criteri:
    - [ ] la variante c'è · `grep -q "Se Re Thorek è morto" "08_La Battaglia Di Hammerfist/Cerimonia-delle-100-Asce.md"`
    - [ ] ARC08-10 non parla più di CD +2 sulle lance · `! grep -q "CD Diplomazia +2" "08_La Battaglia Di Hammerfist/ARC08-10-ESITI-E-CONTINGENZE.md"`
    - [ ] moduli validi · `python3 scripts/validate_modules.py`
    - [ ] il materiale è su main · `non verificabile: la prova è il Visto del merge`

- [ ] **R-432** Thorik non ha più una promessa obbligata sulla difesa di Rethmar
  - Padre: R-422 · Canale: unstable · Resp: `custode-canone`, poi `autore-documenti` · Dip: — · Dal: 2026-12-30 · Fonte: Jfs 30/12 20:10Z (cmsg_019sykApdKEBBe8D8NJyiFEGFVjdJnDL8uzdQLryUJmkGN), sulle tre bozze · Budget: 5 · Milestone: v1.6.0
  - Chiusura: state.md §5, Ushgar e il dossier del DM rigenerato non la citano; che cosa rischia Thorik firmando con Ushgar è deciso.
  - Misura: non verificabile: il testo già scritto è in un ramo locale e arriva con la PR del nodo; oggi manca che cosa rischia Thorik con Ushgar e il dossier rigenerato.
  - Criteri:
    - [ ] la riga è tolta da state.md · `! grep -q "Aegis Fang as proxy" campaign/state.md`
    - [ ] e dal dossier · `! grep -q "Aegis Fang as proxy" campaign/DM-DOSSIER.hb.md`
    - [ ] il materiale è su main · `non verificabile: la prova è il Visto del merge`

- [ ] **R-433** Il Giorno 32 Tordek può salvare Durgan, e le Shining Axes lo seguono a Rethmar
  - Padre: R-422 · Canale: unstable · Resp: `regolista`, `autore-prosa-gioco`, `custode-canone`, `lettore-a-freddo`, poi `autore-documenti` · Dip: — · Dal: 2026-12-30 · Fonte: Jfs 30/12 (cmsg_019sykApdKEBBe8D8NJyiFEGGEchGLcrq6gVguGDLG6Ta1, cmsg_019sykApdKEBBe8D8NJyiFEG9GBuK94csYbziFPe89o4b8, cmsg_019sykApdKEBBe8D8NJyiFEGRQt3YBF6NBz2XPFBFBGRUT) · Budget: 30 · Milestone: v1.6.0
  - Chiusura: la scena del salvataggio, il giuramento di Durgan, la paga e i tre esiti stanno nel finale del Torneo; la Porta 4 da monaco 9 ha la sua riga; il Giorno 32 sta in due serate senza tagliare scelte; le somme di Rethmar dicono il ramo di mezzo.
  - Misura: non verificabile: il testo già scritto è in un ramo locale e arriva con la PR del nodo; scena, paga ed esiti sono scritti (sì di Jfs 30/12); il drago è uno solo e il riparo è a 36 m con le macerie (Jfs 30/12, cmsg_019sykApdKEBBe8D8NJyiFEGSb7K9EyGs4cUKyHaoJV2CW); la Porta 4 per Durgan è di Jfs (cmsg_019sykApdKEBBe8D8NJyiFEG9GBuK94csYbziFPe89o4b8), manca la lettura a freddo.
  - Criteri:
    - [ ] la scena è nel finale · `grep -q "Durgan" "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2B-Torneo-Tordek-PARTE3-Giorno3-Finale-e-Invasione.md"`
    - [ ] la compagnia è nella scheda di Durgan · `grep -q "Bracieri Gemelli" Bestiario/png/dauth-commander-mercenari-nani-cr12.md`
    - [ ] moduli e bestiario validi · `python3 scripts/validate_modules.py && python3 scripts/validate_bestiario.py`
    - [ ] il materiale è su main · `non verificabile: la prova è il Visto del merge`
- [ ] **R-436** Le date di Lythiel e Tempestas, Witchcross e le cifre delle orde dicono una cosa sola
  - Padre: E · Canale: unstable · Resp: `custode-canone`, poi `autore-documenti` e `lettore-a-freddo` · Dip: — · Dal: 2026-12-31 · Fonte: difetti trovati nella revisione dell'ARC-09, coordinatore 31/12 · Budget: 8 · Milestone: v1.6.0
  - Chiusura: HOOKS-Hella usa le date della Cerimonia e del riferimento degli hook; `state.md` mette la caduta di Witchcross verso il Day 35; ARMATE-SYNC riporta le cifre di CALCOLI §6.
  - Misura: su main c31f7d89 HOOKS-Hella manda Lythiel via il Giorno 20 e Tempestas arriva il 22, contro la Cerimonia al 21; `state.md` dà Witchcross sotto minaccia ai Day 22-25; ARMATE-SYNC ha un Worst con un'orda più piccola del Baseline.
  - Limiti: non tocca lo stato di Hella, che su main resta quello di prima del rito di resurrezione (regola del DM del 27/11: il giocato sta sul ramo di gruppo). I trigger dei cinque scenari di ARMATE-SYNC seguono le definizioni di CALCOLI §6.
  - Criteri:
    - [ ] Lythiel parte il Giorno 22 · `grep -q "Giorno 22 vola via" "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-HOOKS-Hella-SacredForest.md"`
    - [ ] Witchcross cade verso il Day 35 · `grep -q "Falls around Day 35" campaign/state.md`
    - [ ] le orde vecchie non ci sono più · `! grep -nE "~7\.400 \||~5\.800 \|" "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P3-BATTAGLIA-FINALE-ARMATE-SYNC.md"`
    - [ ] il materiale è su main · `non verificabile: la prova è il Visto del merge`

## 8. Ondata F · Casi in sospeso e disciplina

- [!] **R-050** #519 (il prompt d'immagine si scrive per il modello che lo esegue, ADR-0150): cieco fatto, chiusa senza unione (MS-0283)
  - Padre: F · Milestone: continuo
  - Resp: Jfs per il cieco, poi `art-director` · Dip: — · Dal: 2026-11-27 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGH36hfVn98AvKd1r4yMiFms · Fonte: audit 30/11 §1
  - Chiusura: il cieco è fatto, la PR è riallineata a main e unita o chiusa.
  - Misura: `gh api repos/gsamuele78/RumblingStone/pulls/519 --jq .state` risponde closed.
  - Criteri:
    - [x] la #519 è chiusa, unita o no · `test "$(gh api repos/gsamuele78/RumblingStone/pulls/519 --jq .state)" = closed`
  - Stato 2026-12-03: il cieco è fatto e la #519 è chiusa senza unione (MS-0283): è entrato solo il fix dei pesi vietati, ADR-0150 no. Il marcatore del nodo resta com'era finché non passa dal `Visto`.
  - Stato 2026-12-25 (Drappo di Tarsilia, pipeline ibrida FLUX 3, MS-0617): Jfs ha approvato la v28, che nel ramo di lavoro ha sostituito `il-drappo.png` e la copia web; non è ancora su main. Regole e correzioni per le altre immagini ambientali: [GUIDA-IMMAGINI §8](../docs/how-to/GUIDA-IMMAGINI.md).
  - Difetti noti della v28 (approvata con questi): 4 teste su 9 fuori scala di oltre il 20% rispetto all'immagine Gemini (la peggiore è il vecchio col libro, +38%); i cavalieri sono circa 6 contro circa 9 di Gemini e stanno in posizioni diverse; il bordo sinistro della barba è netto; un lembo di manica si capisce poco; la donna col velo non ha la fascia bianca; il ragazzo non ha il neo; l'incarnato è meno porcellana. Il master è 864×1536 contro 1536×2752: nel booklet circa 238 dpi effettivi contro i 236 di prima, perché la copia web quasi non cambia.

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
  - Resp: Jfs dà il sì, poi thread «Chiusura piano…» con `impaginatore` · Dip: — · Dal: 2026-11-30 · Card: cmsg_019sykApdKEBBe8D8NJyiFEGJsgDHwotye7a9TmUPTec1P · Fonte: audit 30/11 §4 punto 1 · Thread: Chiudere il piano standard stampa
  - Chiusura: intestazione, `INDEX.md` e `CHANGELOG.md` dicono ✅ nello stesso commit, o il piano dichiara cosa resta.
  - Misura: `grep -n "STANDARD-STAMPA" plans/INDEX.md` mostra ✅ (al 30/11 era ~40% e fermo dal 13/11; il 24/12 è 🟡 ~53%, con il residuo dichiarato nel piano).
  - Criteri:
    - [x] il piano dichiara cosa resta, con le misure del 2026-12-21 · `grep -q "Cosa resta il 2026-12-21" plans/PIANO-STANDARD-STAMPA.md`
    - [x] le tre scelte aperte sono recepite: ADR-0133 da Jfs, D2/I1/I5 e V3 dal coordinatore (2026-12-22, reversibile) · `grep -q "Non perseguiti (scelta del coordinatore" plans/PIANO-STANDARD-STAMPA.md`
    - [ ] le 47 misure del volume sotto soglia (erano 46 il 21/12) hanno un nodo con `autore-prosa-gioco` · non verificabile: il nodo non esiste ancora
  - Nodo proposto (numero da assegnare al coordinatore): «Portare lo standard del volume sotto soglia sui 12 booklet», Resp `autore-prosa-gioco` con la skill di stile (introduzioni S1, descrizioni vicine alle mappe S3, appendici di regione S4), poi `impaginatore` e `lettore-a-freddo`; prima i 2 booklet della serata Notte e Alba (S1 e S3), poi gli altri. Misura: `python3 scripts/misura_distanza_pagine.py --volume --tutti --check` da 47 a 0; prosa passata dal voto cieco (ADR-0093). Sblocca VOL-5.
  - Stato 24/12, righe sotto 7 pt (parte del residuo I2): nel Drappo DM da 29 a 0 ([PIANO-STANDARD-STAMPA](PIANO-STANDARD-STAMPA.md#righe-sotto-7-pt-nodo-r-056-2026-12-24)); Jfs ha approvato le pagine il 24/12 (86 pagine).
  - Difetto residuo: due riquadri larghi salgono sopra il testo che li precede (Drappo DM p. 82, «Rigenerare»; Palio p. 12, «3. Struttura»). `place.flush()` mette il riquadro prima di ciò che segue e non agisce su ciò che precede.
  - Resta: i due riquadri sopra; le righe sotto 7 pt nelle mappe di Abbazia e Palio (standard delle mappe).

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

### Ordine del repo (richiesta di Jfs del 30/12)

Il lavoro entrava su main senza chiudere il suo nodo, e alcuni piani non avevano un nodo che li portasse a chiusura.
I piani che ne hanno già uno restano dov'erano: R-008, R-049, R-056, R-071, R-073.

- [ ] **R-409** Due controlli non bloccanti: un piano aperto senza nodo, e un nodo coi criteri veri e la PR unita senza Visto
  - Padre: G · Resp: `piattaforma` → `sviluppatore` → `autore-documenti` · Dip: — · Dal: 2026-12-30 · Fonte: Jfs 30/12 (cmsg_019sykApdKEBBe8D8NJyiFEGSp4UDMXjQuHt9GNJ1fgDAj); documento «Ordine del repo» del 30/12 · Milestone: continuo
  - Chiusura: `diff_nodo` ammette una PR di Visti a lotto, al massimo 10 nodi, che aggiunge solo righe Visto e caselle già provate, oppure «Resta-aperto:» con la prova che non passa e che cosa manca, con accanto a ogni nodo l'esito della prova rilanciata (l'eccezione sta in ADR-0161). `scripts/piano_ripresa.py --appesi` elenca le due cose con un numero per ciascuna, ha i suoi test e gira in `piano.yml` come avviso che non boccia.
  - Misura: `python3 scripts/piano_ripresa.py --appesi`; oggi l'opzione non esiste.
  - Criteri:
    - [ ] il comando ha i test · `python3 -m pytest -q scripts/tests/test_piano_ripresa.py -k appesi`
    - [ ] il lotto di Visti ha la prova che passa e quella vietata · `python3 -m pytest -q scripts/tests/test_piano_ripresa.py -k lotto_visti`
    - [ ] l'eccezione è nell'ADR del piano · `grep -qi 'lotto di Visti' plans/adr/ADR-0161-*.md`
    - [ ] il passo è in CI · `grep -q -- '--appesi' .github/workflows/piano.yml`

- [ ] **R-410** I Visti arretrati: ogni nodo finito su main ha il suo, o dice perché resta aperto
  - Padre: F · Resp: `autore-documenti`, prove rilanciate prima di ogni Visto · Dip: R-409 · Dal: 2026-12-30 · Fonte: Jfs 30/12 (cmsg_019sykApdKEBBe8D8NJyiFEGSp4UDMXjQuHt9GNJ1fgDAj); documento «Ordine del repo» del 30/12 · Milestone: continuo
  - Chiusura: Ogni nodo con la PR entrata e i criteri spuntati o non verificabili ha il Visto, oppure il motivo per cui resta aperto. I nodi coi criteri tutti a comando si firmano a lotti, al massimo 10 per PR contando anche i «Resta-aperto:» (ADR-0161, «lotto di Visti»); gli altri una PR per nodo.
  - Misura: `python3 scripts/piano_ripresa.py --appesi`: il conto dei nodi da firmare. Partenza del 30/12: circa 55 (22 coi criteri veri, 25 con soli criteri non verificabili, 8 senza criteri).
  - Criteri:
    - [ ] nessun nodo con la PR unita e i criteri a comando resta senza Visto né motivo · `python3 scripts/piano_ripresa.py --appesi --check --senza-prove`

- [ ] **R-411** Piani d'infrastruttura senza nodo: ambiente, pipeline delle mappe, collaudo, resa e asset, mestiere del cartografo
  - Padre: F · Resp: thread «Chiusura piano…», uno alla volta, con `cartografo` o `piattaforma` · Dip: — · Dal: 2026-12-30 · Fonte: Jfs 30/12 (cmsg_019sykApdKEBBe8D8NJyiFEGSp4UDMXjQuHt9GNJ1fgDAj); documento «Ordine del repo» del 30/12 · Milestone: continuo
  - Chiusura: Ognuno dei cinque piani è chiuso in `plans/INDEX.md`, assorbito in un nodo che lo dice, o fermo (⏸) con scritto che cosa lo tiene.
  - Misura: `grep -c . plans/INDEX.md` legge il file; la misura è la colonna Stato delle cinque righe di `plans/INDEX.md`; oggi 0 su 5 chiuse o ferme.
  - Criteri:
    - [ ] nessuna delle cinque righe è ancora aperta · `! grep -E '^\| \[(PIANO-AMBIENTE-RIPRODUCIBILE|PIANO-INTEGRAZIONE-PIPELINE-MAPPE-3-MODALITA|PIANO-COLLAUDO-E-GENERAZIONE-MAPPE|PIANO-RESA-E-ASSET-DELLE-MAPPE|RICERCA-MESTIERE-CARTOGRAFO-E-ILLUSTRATORE)\]' plans/INDEX.md | awk -F'|' '{print $4}' | grep -qE '🟡|🔵' && test $(grep -cE '^\| \[(PIANO-AMBIENTE-RIPRODUCIBILE|PIANO-INTEGRAZIONE-PIPELINE-MAPPE-3-MODALITA|PIANO-COLLAUDO-E-GENERAZIONE-MAPPE|PIANO-RESA-E-ASSET-DELLE-MAPPE|RICERCA-MESTIERE-CARTOGRAFO-E-ILLUSTRATORE)\]' plans/INDEX.md) -ge 5`

- [ ] **R-412** Piani di metodo e di testo senza nodo: banchi, secondo lettore, archi senza testo, marcature, qualità misurabile, schede dei prompt
  - Padre: F · Resp: thread «Chiusura piano…», uno alla volta, con `autore-documenti` · Dip: — · Dal: 2026-12-30 · Fonte: Jfs 30/12 (cmsg_019sykApdKEBBe8D8NJyiFEGSp4UDMXjQuHt9GNJ1fgDAj); documento «Ordine del repo» del 30/12 · Milestone: continuo
  - Chiusura: Ognuno dei sei è chiuso, assorbito o fermo (⏸) col motivo. Il testo di gioco che ne esce passa da `autore-prosa-gioco`.
  - Misura: `grep -c . plans/INDEX.md` legge il file; la misura è la colonna Stato delle sei righe di `plans/INDEX.md`; oggi 0 su 6.
  - Criteri:
    - [ ] nessuna delle sei righe è ancora aperta · `! grep -E '^\| \[(PIANO-PORTARE-IL-MESTIERE-DEI-BANCHI|PIANO-CODA-DEL-SECONDO-LETTORE|RICERCA-ARCHI-SENZA-TESTO|RICERCA-MARCATURE-INFERRED|RICERCA-QUALITA-MISURABILE|RICERCA-SCHEDE-PROMPT)\]' plans/INDEX.md | awk -F'|' '{print $4}' | grep -qE '🟡|🔵' && test $(grep -cE '^\| \[(PIANO-PORTARE-IL-MESTIERE-DEI-BANCHI|PIANO-CODA-DEL-SECONDO-LETTORE|RICERCA-ARCHI-SENZA-TESTO|RICERCA-MARCATURE-INFERRED|RICERCA-QUALITA-MISURABILE|RICERCA-SCHEDE-PROMPT)\]' plans/INDEX.md) -ge 6`

- [!] **R-413** Il piano del Drappo di Tarsilia: le voci che restano aspettano una serata giocata
  - Padre: F · Resp: Jfs per la prova, poi thread «Chiusura piano…» · Dip: — · Dal: 2026-12-30 · Fonte: Jfs 30/12 (cmsg_019sykApdKEBBe8D8NJyiFEGSp4UDMXjQuHt9GNJ1fgDAj); documento «Ordine del repo» del 30/12; 15 caselle aperte nel piano · Milestone: continuo
  - Chiusura: Dopo una prova al tavolo il piano si chiude o taglia le voci che non servono.
  - Misura: `grep -c . plans/INDEX.md` legge il file; la misura è la colonna Stato della riga in `plans/INDEX.md`.
  - Criteri:
    - [ ] la riga non è più aperta · `! grep -E '^\| \[(PIANO-DRAPPO-DI-TARSILIA)\]' plans/INDEX.md | awk -F'|' '{print $4}' | grep -qE '🟡|🔵' && test $(grep -cE '^\| \[(PIANO-DRAPPO-DI-TARSILIA)\]' plans/INDEX.md) -ge 1`

- [!] **R-414** Piani mai avviati: vendibilità, marcatura degli incontri, pipeline ibride. Si parcheggiano o si avviano
  - Padre: F · Resp: Jfs sceglie su card, più avanti · Dip: — · Dal: 2026-12-30 · Fonte: Jfs 30/12 (cmsg_019sykApdKEBBe8D8NJyiFEGSp4UDMXjQuHt9GNJ1fgDAj); documento «Ordine del repo» del 30/12; le prove sulle pipeline ibride stanno in R-288 · Milestone: continuo
  - Chiusura: Jfs ha detto per ciascuno se si parcheggia o si avvia, e `plans/INDEX.md` lo dice.
  - Misura: `grep -c . plans/INDEX.md` legge il file; la misura è la colonna Stato delle tre righe di `plans/INDEX.md`.
  - Criteri:
    - [ ] le tre righe dicono ferme o avviate · `! grep -E '^\| \[(PIANO-VENDIBILITA|PIANO-MARCATURA-DEGLI-INCONTRI|PIANO-PIPELINE-IBRIDE)\]' plans/INDEX.md | awk -F'|' '{print $4}' | grep -qE '🟡|🔵' && test $(grep -cE '^\| \[(PIANO-VENDIBILITA|PIANO-MARCATURA-DEGLI-INCONTRI|PIANO-PIPELINE-IBRIDE)\]' plans/INDEX.md) -ge 3`

- [ ] **R-415** Le PR vecchie si riallineano e si uniscono, o si chiudono: #711 #712 #715 #718 #957 #963 #1044
  - Padre: F · Resp: coordinatore per l'ordine e il sì alle chiusure · Dip: — · Dal: 2026-12-30 · Fonte: Jfs 30/12 (cmsg_019sykApdKEBBe8D8NJyiFEGSp4UDMXjQuHt9GNJ1fgDAj); documento «Ordine del repo» del 30/12; `PIANO-RIPRESA-PR-ABBANDONATE.md` · Milestone: continuo
  - Chiusura: Nessuna delle sette è aperta. Si chiude senza unire solo ciò il cui contenuto è già su main (sì di Jfs del 5/12) o ciò che Jfs nomina.
  - Misura: `gh api` sullo stato delle sette; oggi 7 aperte.
  - Criteri:
    - [ ] le sette non sono più aperte · `for n in 711 712 715 718 957 963 1044; do test "$(gh api repos/gsamuele78/RumblingStone/pulls/$n --jq .state)" = closed || exit 1; done`

- [ ] **R-416** I rami senza una PR aperta hanno un esito scritto: recuperare o superato (32 rami)
  - Padre: F · Resp: `general-purpose` in sola lettura, poi `autore-documenti` · Dip: — · Dal: 2026-12-30 · Fonte: Jfs 30/12 (cmsg_019sykApdKEBBe8D8NJyiFEGSp4UDMXjQuHt9GNJ1fgDAj); documento «Ordine del repo» del 30/12 · Milestone: continuo
  - Chiusura: Il file degli esiti, `ESITI.md` nella cartella `rami-2026-12-30` degli esperimenti (da creare), dà per ogni ramo l'esito con la prova. La cancellazione non è compresa: serve un sì di Jfs che nomini i rami. `campaign-group-rumblingstone-dm-gianfranco` l'ha cancellato Jfs il 30/12 (cmsg_019sykApdKEBBe8D8NJyiFEGKRseL7D2gdMNAGY9vA8RUB): la voce fra i «morti» di `plans/rami-di-gruppo.json` resta e prende la nota «cancellato».
  - Misura: `ls plans/esperimenti`; rami con un esito sul totale, oggi 0 su 32.
  - Criteri:
    - [ ] ogni ramo è nominato nel file degli esiti · `for r in campaign-group-rumblingstone-dm-gianfranco claude/campaign-session-tools-j2dzx1 claude/distribuzione-email-ammesse claude/distribuzione-email-test-puliti claude/document-audit-prd-cleanup-j5ipln claude/gruppo-duello-rubino-nomi claude/gruppo-test-state claude/hammerfist-maps-ultra-clear-9pczfe claude/map-generation-pipeline-7ka5a7 claude/paizo-editorial-components-qky8nv claude/pr-105-raster-generation-bq0efs claude/project-thread-5s3uwh claude/project-thread-65g5a1 claude/project-thread-84sweg claude/project-thread-9mb7pg claude/project-thread-crdmco-r216 claude/project-thread-dk6u1i claude/project-thread-fuv4c0 claude/r117-lotto3-1796828528 claude/r218-gruppo-deathlock claude/r292-conto-per-nome-1797843991 claude/r303-pillow-cve claude/scripts-audit-documentation-u48g28 claude/specchietto-click-durik-179752330521598 claude/stato-dopo-205 claude/stone-audit-best-practices-yver7k claude/visti-r020-r179-r147-r174-1796835255 claude/visti-regole piano/visto-R-006-623 piano/visto-R-030-936 piano/visto-R-030-fine piano/visto-R-238-1073; do grep -qF "$r" plans/esperimenti/rami-2026-12-30/ESITI.md || exit 1; done`

- [x] **R-417** La barra verso la prossima versione nel README, calcolata dal piano
  - Padre: H · Resp: `sviluppatore` → `piattaforma` → `autore-documenti` · Dip: — · Dal: 2026-12-30 · Fonte: Jfs 30/12 (cmsg_019sykApdKEBBe8D8NJyiFEGSfjEf8eubsL62cs7gfqdaA); Jfs 30/12 (cmsg_019sykApdKEBBe8D8NJyiFEGSp4UDMXjQuHt9GNJ1fgDAj); documento «Ordine del repo» del 30/12 · Milestone: continuo · Visto: #1178 · d841c32d · 2026-12-31 · azione piano
  - Chiusura: Il README mostra la prossima versione, la percentuale dei nodi fatti e quelli aperti, con scritto che «nodi fatti» non vuol dire «release pronta»; il blocco è generato e la CI ne controlla la forma.
  - Misura: `python3 scripts/piano_ripresa.py --check-readme`.
  - Criteri:
    - [x] la barra è nel README · `grep -q 'Prossima versione' README.md`
    - [x] i blocchi generati sono in pari col piano · `python3 scripts/piano_ripresa.py --check-readme`

- [ ] **R-418** Le milestone non vanno in stallo: nessun nodo aspetta una release successiva alla sua
  - Padre: G · Resp: `sviluppatore` → `autore-documenti` · Dip: — · Dal: 2026-12-30 · Fonte: regola di Jfs del 30/12 (cmsg_019sykApdKEBBe8D8NJyiFEG7aCphd4adzgZ3yupf44CQ1) · Milestone: continuo
  - Chiusura: `--check` boccia un nodo su una release precedente a quella di una dipendenza aperta e i cicli, avvisa sui nodi `[!]`, sulle dipendenze senza release e sui nodi spostati due volte; il campo `Spostato:` registra gli spostamenti; la regola sta in ADR-0205.
  - Misura: `python3 scripts/piano_ripresa.py --check`.
  - Criteri:
    - [ ] ogni caso ha il suo test · `python3 -m pytest -q scripts/tests/test_piano_ripresa.py -k "Stalli or ciclo"`
    - [ ] il piano non ha stalli né cicli · `python3 scripts/piano_ripresa.py --check`
    - [ ] la regola è nell'ADR · `grep -qi 'stallo' plans/adr/ADR-0205-*.md`

- [ ] **R-419** Il test a tempo dei segnali ai server MCP non cade sotto carico
  - Padre: G · Resp: `sviluppatore` · Dip: — · Dal: 2026-12-30 · Fonte: suite completa del 30/12 con `-n 4`: 3 sottocasi rossi di `test_sigterm_e_sighup_fermano_i_tool_di_ogni_server` («il nipote è ancora vivo»), 52 passati col file da solo · Milestone: continuo
  - Chiusura: l'attesa del test regge una macchina carica senza nascondere un processo che resta vivo; il commento della correzione cita il nodo. Il test non si salta e non si mette in quarantena.
  - Misura: `python3 -m pytest -q -n 4 scripts/tests/test_mcp_sola_lettura.py`; la suite intera con `-n 4`, 3 sottocasi rossi il 30/12.
  - Criteri:
    - [ ] la correzione cita il nodo · `grep -q 'R-419' scripts/tests/test_mcp_sola_lettura.py`
    - [ ] il file passa con 4 processi · `python3 -m pytest -q -n 4 scripts/tests/test_mcp_sola_lettura.py`

- [ ] **R-420** Lotto K: l'incontro tarato sulla composizione del gruppo
  - Padre: E · Resp: `integratore-dm`, poi `regolista` e `autore-documenti` · Dip: — · Dal: 2026-12-30 · Fonte: scelta di Jfs del 13/11 sulla card D5 (parte quando la v1.2.0 è chiusa), voce `generatore-lotto-k` di `plans/adozioni-in-attesa.json` · Milestone: continuo
  - Chiusura: `suggest_encounter` ha un'opzione che tara l'incontro sul gruppo (pressione, non contromisure), dichiara per ogni PG su cosa ha presa e si rifiuta quando non ci riesce; a parità di seme l'uscita è la stessa. Il criterio è quello di `plans/PIANO-GENERATORE-CREATURE-E-PNG.md` §10.
  - Misura: `python3 -m pytest -q scripts/tests -k composizione`.
  - Criteri:
    - [ ] i tre comportamenti hanno i loro test · `python3 -m pytest -q scripts/tests -k composizione`
    - [ ] la voce è chiusa come adottata · `grep -A12 'generatore-lotto-k' plans/adozioni-in-attesa.json | grep -q '"stato": "adottata"'`

- [ ] **R-446** Ogni versione ha un codice e una riga, e una scheda rifatta non perde dati
  - Padre: F · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: — · Dal: 2027-01-01 · Fonte: Jfs 1/1/2027 (cmsg_019sykApdKEBBe8D8NJyiFEGApaiCN3zvYhjRspu5zM8x3), ADR-0209 · Budget: 20 · Milestone: continuo · Collocato-da: hook C-a00e57bc
  - Chiusura: il registro `plans/registro-versioni.json` e la sua pagina sono su main con il controllo in CI; `--senza-riga` elenca ciò che non ha una riga; le liste dei dati obbligatori dei sei eroi bocciano una scheda che perde un dato. Jfs ha risposto sui due dati in sospeso (+4 di Resistere, «Difendere») e sul rapporto settimanale, che resta spento senza il suo sì.
  - Misura: `python3 scripts/registro_versioni.py --check`. Il 1/1, prima del nodo, non c'erano né registro né codici; al caricamento iniziale 77 righe, 13 approvate e non su main.
  - Criteri:
    - [x] a. il registro è valido e la pagina allineata · `python3 scripts/registro_versioni.py --check`
    - [x] b. registro, coda, elenco di ciò che manca e rapporto spento hanno i test · `python3 -m pytest -q scripts/tests/test_registro_versioni.py`
    - [x] c. il controllo dei dati ha i test e le liste vere sono ben formate · `python3 -m pytest -q scripts/tests/test_verifica_dati_scheda.py`
    - [x] d. il controllo del registro gira in CI · `grep -q 'registro_versioni.py --check' .github/workflows/ci.yml`
    - [ ] e. Jfs conferma i due dati in sospeso di `regole.toml` · `non verificabile: la conferma è di Jfs`
    - [ ] f. Jfs decide sul rapporto settimanale e, col sì, il passo entra nell'audit del lunedì · `non verificabile: la scelta è di Jfs e il prompt della routine sta fuori dal repo`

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

- [x] **R-174** Il README e l'indice della documentazione citano ogni cartella di primo livello e ogni modulo di `10-stand-alone/`, e la CI boccia una cartella nuova che nessuno cita
  - Padre: H · Canale: testing · Resp: `sviluppatore` con `autore-documenti` · Dip: — · Dal: 2026-12-05 · Fonte: Jfs 5/12 16:36 (il README non cita le tre stand-alone e dal rilascio 1.1.0 si aspettava la documentazione completa); coordinatore 5/12; ADR-0153 · Budget: 15 · Milestone: v1.5.0 · Visto: #669 · 0116bbde · 2026-12-24 · claude
  - Chiusura: `scripts/documentazione_allineata.py` (ADR-0153) riconosce due tipi nuovi, la cartella di primo livello e il modulo di `10-stand-alone/`, e li cerca nel `README.md` (con `--rispetto-a` per le cartelle aggiunte da una PR, con `--debito` per quelle già scoperte); una cartella si conta citata solo con la barra finale se il nome è corto, e «Calce» non vale per «Calce PF1e». Il README ha la tabella delle cartelle con `10-stand-alone/`, `converters/` e `asset-esterni/`, la sezione «I moduli autonomi» con i quattro moduli, e `docs/INDEX.md` la sezione «Moduli autonomi»; AGENTS.md descrive le stand-alone com'è oggi; `docs/how-to/RILASCIO.md` ha il passo che lancia il controllo prima del tag. Il blocco del README scritto dal bot (#666, #667) non si tocca. Limite dichiarato: il controllo non guarda i file di primo livello (MEMORIA.md, CENSIMENTO-*, PIANO-*.md, sistemi.toml).
  - Misura: prima `--debito` dava 111 con l'estensione e il README fermo (5 lacune: `asset-esterni/`, `converters/` e tre stand-alone), dopo 106 come il tetto di `plans/debito-documentazione.json`; `python3 -m pytest scripts/tests/test_documentazione_allineata.py -q` passa; `python3 scripts/documentazione_allineata.py --debito --check` esce 0.
  - Criteri:
    - [x] il controllo trova cartelle e stand-alone non citate e passa quando sono citate · `python3 -m pytest -q scripts/tests/test_documentazione_allineata.py`
    - [x] il debito resta al tetto dopo l'aggiornamento del README · `python3 scripts/documentazione_allineata.py --debito --check`
    - [x] le regole sempre caricate restano sotto il tetto · `python3 scripts/regole_claude.py --check-tetto`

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

- [ ] **R-295** ARCHITETTURA.md in pari con gli ADR 0174-0183 e con quelli di stampa 0185-0188, diagrammi compresi, e indice e README con i numeri veri
  - Padre: H · Resp: `autore-documenti` · Dip: R-182 · Dal: 2026-12-20 · Fonte: audit settimanale (`documentazione_allineata.py --attiva`, regola c: ARCHITETTURA indietro di 3 ADR); richieste del coordinatore del 14/12 e del 16/12 · Budget: 15 · Milestone: v1.5.0
  - Chiusura: `docs/explanation/ARCHITETTURA.md` cita ognuno degli ADR 0174-0188 (0186 non esiste) con ciò che decidono, ha i diagrammi nuovi (§10.7 il giudice che resta fuori dal flusso, §14.3 dalla richiesta al nodo, alla milestone, alla sveglia, §19.4 la porta del motore e le interfacce), e README e `docs/INDEX.md` dichiarano il numero di diagrammi che il disco ha. Si chiude con il Visto della PR.
  - Misura: ADR del 0174-0188 citati in ARCHITETTURA.md: 1 su 14 su `main` (solo 0184), 14 su 14 con il nodo; diagrammi 33 su `main`, 36 con il nodo; `python3 scripts/documentazione_allineata.py --attiva --json` dà `attiva: true` (regola c) su `main` e `attiva: false` con il nodo.
  - Criteri:
    - [ ] ogni ADR da 0174 a 0188 è citato in ARCHITETTURA.md · `for n in 0174 0175 0176 0177 0178 0179 0180 0181 0182 0183 0184 0185 0187 0188; do grep -q "ADR-$n" docs/explanation/ARCHITETTURA.md || echo manca $n; done`
    - [ ] README e indice dicono i numeri veri · `python3 scripts/validate_docs.py --readme-fatti`
    - [ ] la regola (c) della routine non scatta · `python3 scripts/documentazione_allineata.py --attiva --json`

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
  - Criteri:
    - [x] ogni `Image.open` di `scripts/` e `converters/` dichiara i formati che il repo usa (PNG, JPEG, WEBP; GIF solo nei due convertitori di pagine di terzi) e il TIFF non si apre · `python3 -m pytest -q scripts/tests/test_formati_immagini.py`
    - [x] un avviso di pip-audit escluso porta motivo, prova e data di rientro accanto a `--ignore-vuln` (caso GHSA-rr9w-vmjp-9cg9, rientro entro il 2027-01-22) · `grep -c "GHSA-rr9w-vmjp-9cg9" .github/workflows/ci.yml .github/workflows/dipendenze.yml`
    - [x] ogni passo o job con `continue-on-error` in `ci.yml` porta `# canale: … dal AAAA-MM-GG` (unstable per lo stato di scena, testing per gli altri) · `python3 -m pytest -q scripts/tests/test_canali.py -k non_bloccante`
    - [x] un nodo a cui manca solo il visto di Jfs risulta `ASPETTA JFS`, `--schede-promozione` ne scrive la scheda e `Scheda-ok:` evita il secondo invio (ADR-0099, addendum 2026-12-23) · `python3 -m pytest -q scripts/tests/test_piano_ripresa.py -k "promozi or aspetta_jfs or scheda or ok_deve"`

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
  - Avanzamento 2026-12-26: fatti la cronologia di ADR-0164 nei file (punti 1-4), le incoerenze che ADR-0164 segna chiuse (punto 6) e il controllo delle voci con il suo hook. Restano il +190 (punto 5, card a Jfs), il convoglio da Dauth Day 33 o 36 e l'EL delle scene a livello 13 (punto 6). Il nodo si chiude quando il controllo delle voci gira da main dal 4 gennaio 2027.
  - Misura: `python3 scripts/validate_docs.py` e `python3 scripts/piano_ripresa.py --check` escono 0; `grep -rn "Day 40+\|40+1\|40+2" campaign 00_* 09_*` non trova più la vecchia cronologia nei file toccati.
  - Criteri:
    - [x] L'assedio di Rethmar comincia al Day 43 nelle armate · `git grep -c "Day 43" -- "00_Red Hand Of Doom/Armate-CALCOLI-ESERCITI-DINAMICI.md"`
    - [x] Gli scenari di CALCOLI §6 ricalcolati sono nel QUICKSTART dell'arco 09 · `git grep -nE "7\.990|3\.220" -- campaign/DM-QUICKSTART-ARC09.md`
    - [x] La voce di memoria storica delle cifre delle armate c'è · `git grep -n "^### MS-0297" -- plans/MEMORIA-STORICA.md`
    - [ ] Ogni voce della coda datata dal 2027-01-04 è completa, in tutti i file · `python3 scripts/memoria_coda.py /mnt/project-files/memoria-storica-coda --check --complete-dal`
  - Criterio cambiato il 2026-12-24 su richiesta del coordinatore: prima chiedeva solo la voce del thread di Rethmar, e passava con la coda storta. Ora vale per tutti i file e lo lancia anche un hook a ogni scrittura (ADR-0138, punti 6 e 7). Le voci datate prima stanno in R-372. Il nodo si chiude quando il controllo gira da main.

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
    - [ ] il comando riporta la baseline · `python3 scripts/sovrapposizione_372_1372.py | grep -q "oggetti [0-9]/8 presenti"`
    - [ ] il manifest degli strumenti è allineato · `python3 scripts/tools_manifest.py --check`
    - [ ] le tolleranze (asse 1 colonna, torre nord 4, atrio 2 e 1) sono confermate da Jfs · `non verificabile: la risposta sta nella chat`
- [ ] **R-267** Il cortile del 1372 sulla 2A riprende il cortile del 372: il nucleo sull'asse della Porta Interna, tutti gli oggetti e i quattro edifici
  - Padre: E · Ordine: 94 · Milestone: continuo
  - Resp: `cartografo` con `sviluppatore`, `custode-canone` e `autore-documenti` · Dip: R-266 · Dal: 2026-12-20 · Fonte: Jfs 16/12 (le mappe del 1372 riprendono la mappa e gli oggetti del 372; card S1 «Sull'asse della Porta Interna», S2 «Restano tutti», «Sì, nel cortile allargato») e 20/12 (card «Spostali sul libero vicino») · Budget: 30 · Thread: Rendere giocabile l'ARC-08 a livello AP
  - Chiusura: `plans/esperimenti/r267-cortile-372/innesta_cortile_372.py` stampa sul contratto della 2A il cortile del 372 (`ARC07-CORTILE-INTERNO.json`, 24 × 18 celle) traslato di 48 colonne e 17 righe, così che la porta del nucleo e la statua stiano sull'asse della Porta Interna e il muro nord del nucleo sul bordo della roccia. Aggiunge i quattro edifici del cortile allargato (due caserme a nord, una sala lunga a ovest, una tettoia con tende a est), sposta sul libero vicino le unità che cadono su una cella occupata (a elenco «da → a») e rifà la ritirata. La griglia si ricompila dal contratto; SVG, direttive e rimandi di DEF-2 seguono. La H3-1 ha la stessa stampa (stesso cortile, 24 colonne e 17 righe più a ovest e a nord), con i nani riposizionati attorno alla statua. Sui messaggi di Jfs del 22/12 la H3-1 è derivata dalla 2A (`rifinisci_geometria.py`, PR 975): cinta intatta, nessuna breccia laterale, fianchi uguali a quelli della 2A (cengie di roccia comprese); 200 orchi, un segnalino un individuo (40 e 40 per scala, 40 e 40 in coda nel cortile esterno, 20 e 20 contro le torrette), testa a 12 quadretti dal pianerottolo (round 2), porta che cade al round 4; la coda entra dal round 7 al 12 della scena [INFERRED]. Il 23/12 Jfs approva 2A e H3-1, che entrano nei master con i contratti JSON: H3-1 di 72 × 40, torrette con porte di legno rinforzato di ferro, tunnel in BH21 sulla 2A, porte dei bastioni in AC28 e CN28, torre est del cortile abbattuta. Il muro del 372 è alto 10,5 m con camminamento di 3 m (DM 22/12, supera i 10 m del 9/12; `ARC07` lo allinea un altro thread) e le scale interne salgono al camminamento del muro della Porta Interna in 2A e H3-1. Restano in bozza, da decidere dal DM: il nucleo aperto (muri ovest, est e sud abbattuti, il muro sud è la Porta Interna, 9 m più a sud di quello del 372), la torre nord nel muro del nucleo contro la riga 10 di `ZONE-HAMMERFIST-372-1372.md` e contro B2, altezza e parapetto del muro della Porta Interna nel 1372, i pf del cancello al Giorno 3, il costo di una via vuota prima del round 4 e i guastatori a ovest. Sulla griglia la coda non è al varco al round 4, perché c'è una sola via [INFERRED]. Restano aperti anche: SVG da rigenerare dopo la PR dello standard delle mappe (R-346), simbolo dell'acido della H3-1 ancora quello di main, legenda della 2A in stampa sotto il corpo minimo e due errori di `collaudo_mappe.py` sulla H3-1. La PR 975 porta anche, nei testi, la picchiata di Fauci in sei round (Scena 6): punti aperti in MS-0602; la mappa 2B resta quella di prima.
  - Misura: `python3 scripts/sovrapposizione_372_1372.py --strict`: 7 oggetti su 8 presenti e 1 assente dichiarato (la torre est del cortile), 0 scarti e 0 rilievi non dichiarati, sia sulla 2A sia sulla H3-1; dichiarata anche la larghezza dell'atrio (4 celle contro 2, il portone da 6 m del 1372). Unità spostate sulla 2A: 0 su 17; sulla H3-1 i nani e i quattro PG sono ridisposti attorno alla statua. Il 23/12, sulle mappe approvate: `qualita_mappe.py` su L2 e L3 0 errori, 2A voto 95, H3-1 voto 63; `collaudo_mappe.py` 2 errori, entrambi sulla H3-1 (❔ in AJ04 murato, porta in AI24 non fra due muri); `test_legenda_lunga_va_su_due_colonne` rosso (4,1 pt contro 7; 4,7 pt sul commit 9eff43ba; il prototipo dello standard delle mappe dà 3,8 pt).
  - Criteri:
    - [ ] il contratto e la griglia della 2A coincidono · `python3 -m pytest -q scripts/tests/test_contratti_mappe.py`
    - [ ] i test del verificatore passano · `python3 -m pytest -q scripts/tests/test_sovrapposizione_372_1372.py`
    - [ ] la H3-1 coincide con la 2A salvo le differenze dichiarate · `python3 -m pytest -q scripts/tests/test_h31_finestra_2a.py`
    - [ ] il verificatore non ha rilievi su nessuna delle due mappe · `python3 scripts/sovrapposizione_372_1372.py --strict`
    - [ ] lo script è idempotente · `python3 plans/esperimenti/r267-cortile-372/innesta_cortile_372.py --mappa H3-1 | grep -q "già innestato"`
    - [ ] i quattro edifici e la posizione delle unità sono confermati da Jfs · `non verificabile: la risposta sta nella chat`
    - [ ] Jfs decide su nucleo aperto e porta spostata di 9 m, torre nord e B2, altezza e parapetto del muro della Porta Interna, pf del cancello all'alba del Giorno 3, guastatori a ovest e costo di una via vuota · `non verificabile: la risposta sta nella chat`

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
- [x] **R-292** Regole lato DM complete: condizioni, modelli 3.5, trappole, veleni e malattie, mostri, ambienti, archetipi, tratti, domini, mitico ed epico
  - Padre: D · Resp: thread «Verificare la copertura delle regole 3.5 e PF1e» con `regolista` · Thread: Verificare la copertura delle regole 3.5 e PF1e · Dip: R-221 · Dal: 2026-12-20 · Fonte: audit di copertura del 20/12 (`/mnt/project-files/regole-copertura-2026-12-20/AUDIT-COPERTURA-REGOLE.md`); richiesta di Jfs del 20/12 «completare tutto quello che manca»; via del coordinatore · Milestone: v1.2.0 · Visto: #1007 · f15a665f · 2026-12-30 · thread «Rimettere in ordine piani, PR e rami»
  - Chiusura: ciascuna categoria dell'audit senza dati entra nei plugin come nomi e numeri, con la fonte, in una PR per lotto e nell'ordine dell'audit. Lotto 1 condizioni (3.5: 38, PF1e: 34); poi modelli 3.5 (11), trappole (103 e 47), veleni e malattie, mostri e PNG PF1e (157 senza voce), ambienti e pericoli, archetipi, tratti, domini, incantesimi mitici ed epico; per il 3.5 oltre l'SRD, i manuali misurati sui siti esterni raggiungibili (richiesta di Jfs del 20/12).
  - Lotto 1 (2026-12-20): condizioni in `sistemi/dnd35/dati/condizioni.toml` (38, tutte le voci di «Conditions» dell'SRD) e `sistemi/pf1e/dati/condizioni.toml` (34, tutte quelle del Core Rulebook del PRD), solo nome e numeri (attacco, CA, TS, prove, caratteristiche, velocità, azioni), capacità `regole.condizioni` nel catalogo; le discordanze 3.5/PF1e sono nell'intestazione del file PF1e (blinded, exhausted, grappled, pinned).
  - Lotto 2 (2026-12-20): `sistemi/dnd35/dati/modelli.toml` (11 modelli dell'SRD: celestial, fiendish, half-celestial, half-fiend, half-dragon, ghost, lich, lycanthrope, skeleton, vampire, zombie, con GS per DV, naturale, caratteristiche, difese e tabelle di danno), capacità `regole.modelli` (PF1e punta al suo `modelli.toml` già esistente) e `scripts/dmcore/modelli_35.py` con `gs_con_modello`, `gs_licantropo`, `naturale_con_modello`, `caratteristiche_con_modello`.
  - Lotto 3 (2026-12-20): trappole in `sistemi/dnd35/dati/trappole.toml` (105; il lotto 3 ne aveva 103 perché le due Fire Trap con il nome in corsivo erano state saltate, corretto dal lotto 21; chiave nome e GS perché in 3.5 lo stesso nome compare a GS diversi) e `sistemi/pf1e/dati/trappole.toml` (57, da trap_details di tutti i libri del PRD), solo nome e numeri, generati da `plans/esperimenti/r292-trappole/estrai_trappole.py`, capacità `regole.trappole`. Il criterio sulle trappole si chiude col lotto 4 (veleni e malattie).
  - Lotto 4 (2026-12-20): veleni, malattie e maledizioni in `sistemi/dnd35/dati/veleni_malattie.toml` (28 veleni e 10 malattie delle tabelle dell'SRD) e `sistemi/pf1e/dati/veleni_malattie.toml` (160 veleni, 46 malattie, 11 maledizioni, da `affliction_details` di tutti i libri del PRD), solo nome, via, CD, tiro salvezza, tempi, danni come dadi e prezzo, generati da `plans/esperimenti/r292-veleni-malattie/estrai_veleni_malattie.py`, capacità `regole.veleni_malattie`.
  - Lotto 5 (2026-12-20): `creature_base.toml` di PF1e passa da 1.138 a 1.220 creature: l'estrattore legge ora tutti i `book-*.db` con `creature_details` e non solo i Bestiary 1-4, quindi entrano 43 voci di Mythic Adventures (le varianti «, mythic»), 30 del Monster Codex e 9 di Ultimate Magic. Le voci di prima non cambiano, salvo il gufo gigante (Sag 17 e Car 9, letti dal campo «Sag, Cha» che un libro scrive in un solo campo). Restano fuori, per scelta dichiarata, le creature con livelli di classe o razza superiore (653 voci, i PNG tipo come guardia, bandito e mago da strada: sono personaggi, non creature base) e 13 voci senza dadi vita leggibili (gli elementali generici e l'hobgoblin bombardiere).
  - Lotto 6 (2026-12-20): ambienti e pericoli. `sistemi/dnd35/dati/ambienti.toml` ha 16 tabelle dell'SRD «Wilderness, Weather, and Environment» (muri, porte, terreni di foresta, palude, colline, montagna, deserto e pianura, scontro sott'acqua, assedio, edifici, tempo, vento, oggetti che cadono, perdersi) e 62 pericoli (freddo, caldo, cadute, annegamento, fame e sete, fumo, lava, crolli, valanghe, incendi di foresta, tempeste di sabbia, piene, muffe e melme) con CD, tiri salvezza, intervalli e dadi; `sistemi/pf1e/dati/ambienti.toml` ha 16 tabelle e 50 pericoli dal capitolo Environment del Core Rulebook (le tabelle sono le sezioni «table» del PRD, e non coincidono con quelle dell'SRD: la CD di Scalare del muro in muratura è 20 contro 15, perdersi in foresta 16 contro 15, il vento ha altre colonne). Generati da `plans/esperimenti/r292-ambienti/estrai_ambienti.py`: i valori sono scritti nell'estrattore e ognuno deve ritrovarsi nel testo della sezione, perché un effetto entri in un sistema; dove SRD e PRD scrivono numeri diversi le voci sono due. Capacità `regole.ambienti`. Non coperti: le descrizioni, la parte del Core Rulebook fuori da Environment (clima, terreni del PF1e), i pericoli della Gamemastery Guide.
  - Lotto 7 (2026-12-21): archetipi, tratti e domini di PF1e. `sistemi/pf1e/dati/archetipi.toml` (323 archetipi di tutti i libri con 1.800 capacità: classe, libro, livello e i nomi di ciò che sostituiscono o modificano, 1.105 con la frase «replaces»), `tratti.toml` (298 tratti di Advanced Player's Guide e Ultimate Campaign, 216 con il bonus dichiarato) e `domini.toml` (33 domini del chierico, 66 sottodomini e 13 domini del druido, con dominio associato, poteri con livello e incantesimi per livello 1-9), generati da `plans/esperimenti/r292-archetipi-tratti-domini/estrai_opzioni_classe.py`. Capacità `regole.archetipi`, `regole.tratti` e `regole.domini`; il 3.5 le dichiara non supportate. Non coperti: i 22 domini dell'SRD 3.5 (lavoro aperto), le varianti di classe del 3.5, le descrizioni, i bonus dei tratti scritti senza «+N trait bonus» (82), e 2 archetipi (Totem Warrior, Ex-Antipaladins) che nel PRD sono contenitori senza capacità proprie.
  - Lotto 8 (2026-12-21): mitico ed epico. `sistemi/dnd35/dati/epico.toml` ha i 46 incantesimi epici dell'SRD (CD di Spellcraft, costo di sviluppo in mo, giorni e PE, semi con la loro CD, variazioni di CD dei fattori e moltiplicatori), i 24 semi e le 15 classi epiche (11 base e 4 psioniche: dado vita, punti abilità, ogni quanti livelli il talento bonus e da quale livello, la lista dei talenti bonus, la tabella dal 21 al 30). `sistemi/pf1e/dati/incantesimi_mitici.toml` ha le 276 versioni mitiche di Mythic Adventures con i moltiplicatori di tier che il testo cita (71) e gli usi di potere mitico in più (4). Generati da `plans/esperimenti/r292-mitico-epico/estrai_mitico_epico.py`; capacità `regole.epico` (il PF1e la dichiara non supportata) e `regole.mitico` (il 3.5 idem). Non coperti: i bonus numerici dentro la prosa dei mitici (+2 e simili), le classi di prestigio epiche, i mostri e gli oggetti epici, il livello epico del PF1e, le creature mitiche.
  - Lotto 9 (2026-12-21): tabelle di combattimento, magia ed esplorazione. `sistemi/dnd35/dati/regole_gioco.toml` ha le 25 tabelle dell'SRD (10 di combattimento, 14 di esplorazione, 1 di magia: azioni in combattimento, modificatori di taglia, di attacco e di CA, velocità tattica, penalità del doppio attacco, capacità di carico, effetti dell'ingombro, movimento e distanza, terreno, cavalcature e veicoli, luce, durezza e punti ferita degli oggetti, CD per spezzare) e `sistemi/pf1e/dati/regole_gioco.toml` le 24 del Core Rulebook (7, 13 e 4; in più le prove di concentrazione, le taglie delle creature trasformate e il livello degli incantesimi). Ogni tabella è letta cella per cella con lo stesso lettore del lotto 6; le righe di sezione («One Minute (Local)», «Ship») diventano una colonna «Gruppo» e una cella a cavallo si ripete sulle colonne coperte. Il riscontro è il conto: ogni `<table>` dell'SRD e ogni sezione «table» con intestazione del PRD deve arrivare, e `--check` esce 1 altrimenti. Generati da `plans/esperimenti/r292-regole-gioco/estrai_regole_gioco.py`; capacità `regole.tabelle_gioco`. Non coperti: le regole scritte in prosa (manovre, azioni speciali, durata e bersagli degli incantesimi), per cui resta un criterio aperto; le tabelle di età, altezza e peso (creazione del personaggio) e i diagrammi.
  - Lotto 10 (2026-12-21): abilità e usi. `sistemi/dnd35/dati/abilita_usi.toml` ha le 36 abilità dell'SRD (caratteristica chiave, solo addestrate, penalità di armatura, dalle intestazioni di Skills I e II) e le 40 tabelle (CD per ogni uso, modificatori, prove contrapposte, atteggiamento dei PNG, lingue comuni); `sistemi/pf1e/dati/abilita_usi.toml` le 26 abilità del Core Rulebook (da `skill_attributes`) e 33 tabelle (Skill Ranks, Skill Check Bonuses, Skill Summary e quelle dentro le sezioni delle abilità). Ogni tabella porta l'abilità a cui appartiene (34 e 30; le altre sono generali). Generati da `plans/esperimenti/r292-abilita-usi/estrai_abilita_usi.py` con il lettore del lotto 9 (ora `tabelle_in`); capacità `regole.abilita_usi`. Riscontro: ogni `<table>` e ogni sezione «table» con intestazione deve arrivare e le abilità sono 36 e 26. Non coperti: le abilità dei libri oltre il Core Rulebook, i risultati scritti in prosa (cosa succede con un successo o un fallimento), le abilità psioniche.
  - Lotto 11 (2026-12-21): il 3.5 oltre l'SRD, misurato per manuale. Dei siti 3.5 il container raggiunge realmshelps.net (solo Forgotten Realms), dnd.arkalseif.info e d20pfsrd.com (PF1e); srd.dndtools.org, d20srd.org, fandom e rpgcrossing danno 403. L'indice di arkalseif è una copia statica che ignora `?page=N`: le liste per nome (talenti, incantesimi, mostri, classi) davano solo i primi 20 nomi, quindi il conto per nome sembrava non misurabile. Correzione del 21/12 (rilievo P1 di Codex sulla #988): la pagina N si legge con `index.html%3Fpage=N` (i talenti sono 182 pagine), quindi il conto per nome è raggiungibile e il criterio resta aperto per un lotto proprio. L'indice dei manuali, letto a una pagina sola, ne dava 62; letto intero sono 91 in cinque edizioni (Core 3, Supplementals 49, Eberron 19, Forgotten Realms 19, Dragonlance 1). `plans/esperimenti/r292-oltre-srd/misura_35_oltre_srd.py` li confronta col campo `libro` di `talenti_manuali.toml` e `classi_manuali.toml` e scrive `misura.toml` (solo conti e titoli dei manuali): 47 manuali su 91 hanno almeno una voce nel repo (1.954 voci, più 140 con l'etichetta di edizione di Eberron e Dragonlance), 44 no (prima 30 su 62 e 1.357 voci), fra cui Dungeon Master's Guide II, Elder Evils, Exemplars of Evil, Fiendish Codex I e 11 manuali dei Forgotten Realms (Anauroch, Cormyr, Power of Faerûn, Sons of Gruumsh...). Non copre le regole dentro ciascun manuale. Nessuna capacità nuova: è una misura, non dati di gioco.
  - Lotto 19 (2026-12-21): il conto per nome del 3.5 oltre l'SRD, reso possibile dalla correzione del lotto 18 (le pagine delle liste si leggono con `index.html%3Fpage=N`: talenti 182, incantesimi 255, classi 52). `plans/esperimenti/r292-oltre-srd-nomi/conta_per_nome.py` conta le voci delle edizioni 3.5 (core, supplementals, Eberron, Forgotten Realms, Dragonlance, adventures) e quante hanno il nome nei dati del repo: talenti 2.787 voci e 576 senza nome nel repo (Eberron 356 con 121, Supplementals 1.982 con 1.700); incantesimi 4.105 e 324 senza (Eberron 200 con 52, Forgotten Realms 354 con 228); classi 760 e 250 senza (Supplementals 486 con 381, Forgotten Realms 127 con 58). Il confronto guarda il nome, non il testo. Solo conti e titoli di manuali; i nomi mancanti non sono copiati. I mostri sono solo 47 perché D&D Tools ne ha trascritti pochi: 17 hanno il nome fra le creature base (Core 17 su 18, Eberron 0 su 9, Supplementals 0 su 20); per i mostri dei manuali oltre l'SRD manca una fonte per nome.
  - Lotto 20 (2026-12-21): le regole in prosa di combattimento e di magia del 3.5, come nomi e numeri. `plans/esperimenti/r292-regole-prosa/estrai_regole_prosa_35.py` legge «Special Attacks» di Combat II e il Magic Overview della copia SRD olimot@c7f30a0c e scrive `sistemi/dnd35/dati/regole_prosa.toml`, dichiarato fra i dati di `regole.tabelle_gioco` (nessuna capacità nuova): 13 attacchi speciali (i 12 della tabella del capitolo più Mounted Combat) con tipo d'azione dal primo capoverso (vuoto per Disarm, Grapple, Mounted Combat, Sunder, Trip, Throw Splash Weapon, Turn or Rebuke Undead e Two-Weapon Fighting, dove il primo capoverso non lo dice), se il testo cita l'attacco di opportunità e i modificatori numerici in ordine; le tre portate standard (Close 25 piedi + 5 ogni due livelli, Medium 100 + 10 per livello, Long 400 + 40 per livello); 8 etichette di durata, 4 di bersaglio e 4 tempi di lancio. Nessuna frase dell'SRD è copiata. Il flag dell'attacco di opportunità dice che la frase c'è, non giudica la regola. PF1e non è fatto.
  - Lotto 21 (2026-12-21): correzioni ai dati dei lotti 3 e 15 dai rilievi di Codex sulle PR #977 e #985. Trappole (`estrai_trappole.py`): da 103 a 105 voci, perché le due Fire Trap (GS 3 e GS 5) con il nome in corsivo erano saltate; il tipo magico vale anche per «spell»; l'innesco si legge dopo il tipo e si ripulisce da `_` e parentesi, e i valori ammessi sono location, proximity, spell, timed, touch e visual (prima c'erano 4 «mechanical» sbagliati e residui come «proximity _(alarm)»); la CD di Cercare si legge dalla trappola giusta (7 CD corrette, per esempio Deeper Pit Trap da 25 a 20) e 105 voci su 105 ce l'hanno, mentre la regex ancorata a «; » ne perdeva 2, trovate dal revisore; 3 tipi passano da meccanico a magico (Glyph of Warding (Blast) GS 4, Sepia Snake Sigil Trap GS 4 e un'altra). Epico (`estrai_mitico_epico.py`): la nuova `_clausole_scuola` separa le clausole, quindi Damnation ha i descrittori ["Teleportation", "Mind-Affecting"] al posto di una stringa con `] [`, Demise Unseen ha sottoscuola «Death, Evil» più `scuole_in_piu` ["Illusion (Figment)"], Pestilence e Soul Dominion, prima senza scuola, ora l'hanno; la lista dei talenti bonus si ferma al primo punto seguito da spazio, e Fighter, Rogue e Wizard non portano più prosa. Il refuso della fonte «Spell Penetration Spell Stowaway» è spezzato in due talenti da una tabella chiusa (Wizard epico: 32 → 33 voci). Test: `test_trappole.py` (7) e `test_mitico_epico.py` (11). Restano per i lotti seguenti PF1e e archetipi (#984), Green Slime, Brown Mold e Yellow Mold (#983), #982, #991 e #993.
  - Lotto 22 (2026-12-21): correzioni dai rilievi di Codex su dati PF1e e strumenti. Archetipi (#984): `sostituisce` senza valori (+2, +4, +6) né «as well as», 9 record corretti, 323 archetipi e 1.800 capacità invariati; restano frammenti di livello («3rd», «9th», «15th levels») come limite noto. Ambienti PF1e (#983): Green Slime, Yellow Mold (CD 15, 1d3 Cos a round per 5 round, senza GS: il PRD scrive diverso dal 3.5) e Brown Mold hanno un record con riscontri propri, da 50 a 53 pericoli, e il test che fissava l'omissione è ribaltato. #982 era già a posto su main. Audit (#991): `audit_usabilita.py --sistemi=dnd35,pf1e,dnd5e,pf2e` stampa il quadro per sistema senza toccare il rapporto su disco (40 capacità, 28 con lettore, 12 senza); con `--check` o `--scrivi` e sistemi non predefiniti esce 2. PCGen (#993): `chiave()` unisce le etichette dello stesso manuale, e per Player's Handbook II i talenti nel repo passano da 95 a 109 e le classi da 0 a 4, con 0 collisioni fra manuali diversi. PNG PF1e (#997): l'archetipo tra parentesi non fa più perdere le classi, da 575 a 596 PNG con classi su 655. Test: 36 passati. Voce MS-0514.
  - Lotto 12 (2026-12-21): audit di completezza e usabilità, per chi gioca e per chi masterizza. `plans/esperimenti/r292-audit-usabilita/audit_usabilita.py` incrocia ogni capacità del catalogo (39) con ciò che dichiara ciascun plugin, con gli strumenti del manifest che la chiedono (`sistema.capacita`) e con i moduli di `scripts/` che la nominano, e scrive `AUDIT-USABILITA.md`. Esito: tutte le 39 hanno dati, codice o eredità in almeno un sistema, 28 hanno un lettore e 11 no; le 11 sono tutte `regole.*` (condizioni, trappole, veleni e malattie, ambienti, archetipi, tratti, domini, epico, mitico, tabelle di regole, abilità e CD) e cioè undici delle dodici capacità che questo nodo ha aggiunto (la dodicesima, `regole.modelli`, ha già un modulo che la nomina). Per pubblico: 3 capacità per il giocatore (archetipi, tratti, domini), tutte senza lettore; 13 per il DM, 3 senza lettore; 15 per entrambi, 5 senza lettore; 8 del motore, tutte lette. Sette capacità sono asimmetriche fra 3.5 e PF1e (invocazioni e psionici solo 3.5; archetipi, tratti, domini e mitico solo PF1e; epico solo 3.5). L'audit elenca anche le lacune di contenuto che nessun conto di capacità vede. Conclusione: la completezza dei dati è alta, l'usabilità no: al tavolo nessuno di questi dati si raggiunge se non aprendo il file. Il rimedio è il lotto 13 (comando di consultazione, riferimenti dalle schede e dai moduli, misura che ogni capacità con dati abbia un lettore).
  - Misura: prima, 0 condizioni nei dati (`grep fatigued sistemi` senza risultati); dopo, 38 e 34; `python3 scripts/sistemi.py --check` esce 0; il Bestiario non è toccato (violazioni e non verificabili invariati, 0 e 97).
  - Criteri:
    - [x] le condizioni di 3.5 e PF1e hanno i loro dati, i nomi coincidono con l'SRD e un test · `python3 -m pytest -q scripts/tests/test_condizioni.py`
    - [x] i modelli 3.5 hanno i loro dati e i conti di GS, armatura naturale e caratteristiche (non applicano né disfano un blocco: quello resta fuori dal lotto) · `python3 -m pytest -q scripts/tests/test_modelli_35.py`
    - [x] trappole, veleni e malattie hanno i loro dati · `python3 -m pytest -q scripts/tests/test_trappole.py scripts/tests/test_veleni_malattie.py`
    - [x] le creature base dei libri del PRD entrano nei dati base (lotto 5: da 1.138 a 1.220) · `python3 -m pytest -q scripts/tests/test_creature_base_pf1e_libri.py`
    - [x] l'audit di completezza e usabilità per giocatore e DM è misurato e committato (lotto 12: 39 capacità, 28 con lettore, 11 senza) · `python3 -m pytest -q scripts/tests/test_audit_usabilita.py`
    - [x] i PNG con livelli di classe del PRD entrano nei dati dei PNG (lotto 17: 655 voci, 575 con classi leggibili; capacità `creature.png_livelli`, senza lettore: R-297 ne copre 12) · `python3 -m pytest -q scripts/tests/test_png_con_livelli.py`
    - [x] ambienti e pericoli hanno i loro dati (lotto 6: 16 tabelle per sistema, 62 e 50 pericoli; i pericoli PF1e sono 53 dal lotto 22) · `python3 -m pytest -q scripts/tests/test_ambienti.py`
    - [x] archetipi, tratti e domini PF1e hanno i loro dati (lotto 7: 323, 298 e 112) · `python3 -m pytest -q scripts/tests/test_opzioni_classe_pf1e.py`
    - [x] incantesimi mitici ed epico 3.5 hanno i loro dati (lotto 8: 276, 46, 24 e 15) · `python3 -m pytest -q scripts/tests/test_mitico_epico.py`
    - [x] i 22 domini dell'SRD 3.5 hanno i loro dati (lotto 16: 22 domini, nove incantesimi ciascuno) · `python3 -m pytest -q scripts/tests/test_domini_35.py`
    - [x] le tabelle di combattimento, magia ed esplorazione hanno i loro dati (lotto 9: 25 e 24) · `python3 -m pytest -q scripts/tests/test_azioni_regole.py`
    - [x] le regole di combattimento e di magia scritte in prosa hanno i loro dati come nomi e numeri (lotto 20, 3.5: 13 attacchi speciali con tipo d'azione, attacco di opportunità citato e modificatori; portate close, medium e long con base e incremento per livello; 8 etichette di durata, 4 di bersaglio, 4 tempi di lancio; PF1e resta fuori) · `python3 -m pytest -q scripts/tests/test_regole_prosa_35.py`
    - [x] usi e CD delle abilità hanno i loro dati (lotto 10: 36 e 26 abilità, 40 e 33 tabelle) · `python3 -m pytest -q scripts/tests/test_abilita_usi.py`
    - [x] il 3.5 oltre l'SRD è misurato per manuale sui siti raggiungibili (lotto 11, corretto dal lotto 18: 91 manuali, 47 con dati nel repo) · `python3 -m pytest -q scripts/tests/test_35_oltre_srd.py`
    - [x] il 3.5 oltre l'SRD è misurato per nome per i talenti e le classi, manuale per manuale, dal clone PCGen in sola lettura (lotto 15: 69 manuali; il confronto con il repo è grezzo, i nomi dell'SRD stanno nei file core) · `python3 -m pytest -q scripts/tests/test_pcgen_per_manuale.py`
    - [x] il 3.5 oltre l'SRD è contato per nome per talenti, incantesimi e classi dalle liste paginate di arkalseif, per edizione e per manuale (lotto 19: 2.787 talenti con 2.211 nel repo, 4.105 incantesimi con 3.781, 760 classi con 510; confronto per nome, non per testo) · `python3 -m pytest -q scripts/tests/test_35_per_nome.py`
    - [x] il 3.5 oltre l'SRD è misurato per nome anche per i mostri, nei limiti di ciò che il sito trascrive (lotto 19: 47 voci 3.5 su tre pagine, 17 con nome nelle creature base: Core 17 su 18, Eberron 0 su 9, Supplementals 0 su 20) · `python3 -m pytest -q scripts/tests/test_35_per_nome.py`

- [ ] **R-297** Le regole di R-292 si consultano al tavolo: un comando di sola lettura le legge per il DM e per il giocatore
  - Padre: R-292 · Canale: unstable · Resp: `integratore-dm` con `regolista`, poi `autore-documenti` · Dip: R-292, R-235 · Dal: 2026-12-21 · Fonte: audit di usabilità del lotto 12 (`plans/esperimenti/r292-audit-usabilita/AUDIT-USABILITA.md`, MS-0500); richiesta di Jfs del 20/12 («misuriamo quanto sono davvero utilizzabili e ci coordiniamo col piano per merge e adozione»); via del coordinatore del 21/12 · Budget: 60 · Thread: Verificare la copertura delle regole 3.5 e PF1e · Milestone: v1.6.0
  - Chiusura: le 12 capacità che oggi nessuno legge (le 11 `regole.*`: condizioni, trappole, veleni e malattie, ambienti, archetipi, tratti, domini, epico, mitico, tabelle di regole, abilità e CD; più `creature.png_livelli`, aggiunta dal lotto 17) hanno un lettore. Un comando di consultazione in sola lettura, `dm.py regola <capacità> [chiave]` e lo strumento corrispondente nel manifest, passa dall'esecutore unico di R-235 (`dmcore/esecutore.py`, busta JSON con versione) e non ne duplica la logica: legge i dati con `dmcore.sistemi.dati` e dichiara «non supportato» dove il sistema non ha la capacità. Le schede e i moduli rimandano al comando (la condizione, la CD, la trappola citata si ritrovano con una riga). Il test dell'audit pretende zero capacità con dati e senza lettore. Parte solo quando R-235 ha l'esecutore in `dmcore`. La prova con un giocatore e un DM veri resta a Jfs.
  - Misura: `python3 plans/esperimenti/r292-audit-usabilita/audit_usabilita.py`: capacità senza lettore da 12 a 0 (con lettore da 28 a 40 su 40), prima e dopo dichiarate nella PR. Il rimando dalle schede e dai moduli è chiuso come misura: 0 rimandi in 553 file, e nessun abbinamento automatico regge senza inventare.
  - Criteri:
    - [x] `dm.py regola` esiste, legge le 12 capacità e passa dall'esecutore di R-235 · `python3 -m pytest -q scripts/tests/test_regola_consulta.py`
    - [x] lo strumento è nel manifest con `sistema.capacita` per tutte e 12 · `python3 -m pytest -q scripts/tests/test_regola_manifest.py`
    - [x] nessuna capacità con dati resta senza lettore · `python3 -m pytest -q scripts/tests/test_audit_usabilita.py -k senza_lettore_zero`
    - [x] il rimando dalle schede e dai moduli al comando è misurato (solo la misura: 0 rimandi in 553 file; le guide rimandano al comando e ogni rimando futuro nomina una capacità vera) · `python3 -m pytest -q scripts/tests/test_regola_rimandi.py`
    - [ ] un giocatore e un DM provano il comando al tavolo · `non verificabile: la prova sta a Jfs`

- [ ] **R-298** Estendere il motore a nuovi sistemi: la guida per D&D 5.x e Pathfinder 2e e il riferimento dei dati delle regole di R-292
  - Padre: R-292 · Canale: unstable · Resp: `autore-documenti` con `regolista` · Dip: R-292 · Dal: 2026-12-21 · Fonte: richiesta di Jfs del 20/12 (documentazione dettagliata e come espandere a D&D 5.x e Pathfinder 2e); via del coordinatore · Budget: 40 · Thread: Verificare la copertura delle regole 3.5 e PF1e · Milestone: v1.6.0
  - Chiusura: la guida `docs/how-to/GUIDA-ESTENDERE-A-NUOVI-SISTEMI.md` dice dove 5.x e PF2e escono dalla famiglia d20, quali licenze valgono (da riverificare alla fonte), quale modo ha ognuna delle 39 capacità e la procedura in otto passi; `docs/reference/RIFERIMENTO-DATI-DELLE-REGOLE.md` elenca le dodici capacità `regole.*` con file, conteggi, estrattori, fonti e limiti. Entrambi sono nell'indice dei documenti.
  - Misura: `validate_prosa.py --documenti` senza tic oltre soglia sui due file; `validate_docs.py` senza percorsi inesistenti.
  - Criteri:
    - [ ] i due documenti passano la misura della prosa · `python3 scripts/validate_prosa.py --documenti docs/how-to/GUIDA-ESTENDERE-A-NUOVI-SISTEMI.md docs/reference/RIFERIMENTO-DATI-DELLE-REGOLE.md`
    - [ ] nessun percorso inesistente nei documenti · `python3 scripts/validate_docs.py`
    - [ ] una prova di D&D 5.x o PF2e al tavolo seguendo la guida · `non verificabile: la prova sta a Jfs`


- [ ] **R-319** Ridurre le schede «non verificabili» di `verifica_scheda`: i lettori che leggono i dati delle creature
  - Padre: R-292 · Canale: unstable · Resp: `integratore-dm` con `regolista`, poi `autore-documenti` · Dip: R-292, R-235, R-297 · Dal: 2026-12-21 · Fonte: richiesta di Jfs del 21/12 («aggiungi un job coordinato con il thread padre: dipendono dai lettori delle schede e non dai dati, e ridurle è un lavoro a sé»); audit `AUDIT-DOPO-R292.md` (97 righe su 129 schede, 0 violazioni) · Budget: 40 · Thread: Ridurre le schede non verificabili · Milestone: v1.6.0
  - Chiusura: ogni riga «non verificabile» è classificata come limite del lettore (si sistema) o del dato (manca la fonte: resta dichiarata, mai riempita a memoria). I limiti dei lettori che si possono chiudere con i dati già nei plugin si chiudono, senza falsi verdi. Il numero cala solo dove la regola si ricostruisce da una fonte legale; il resto resta non verificabile e dichiarato.
  - Misura: `python3 scripts/verifica_scheda.py Bestiario/png/druid-bear-ally-cr12.md` prima e dopo, con violazioni a 0 (o spiegate una a una) e non verificabili in calo, per regola.
  - Criteri:
    - [x] il conto prima/dopo per regola è nella PR e nell'audit · `python3 scripts/verifica_scheda.py Bestiario/png/druid-bear-ally-cr12.md`
    - [x] ogni lettore nuovo ha il suo test, col caso che non deve passare · `python3 -m pytest -q scripts/tests/test_verifica_scheda.py scripts/tests/test_danno_naturale.py`
    - [x] i 4 talenti con nome italiano (Critico Poderoso, Specializzazione nello Scudo, Anima Forte, Iniziato della Natura) si abbinano al nome inglese: il primo dal Mephit, gli altri tre dalla fonte data da Jfs il 21/12; restano da valutare i prerequisiti PCGen e la pagina di due manuali · `python3 scripts/verifica_scheda.py Bestiario/png/bothor-malvur-cr6.md`
    - [x] classi di prestigio e amuleto letti: i bonus di BAB e tiri salvezza di una classe di prestigio dichiarati dalla scheda con la fonte (solo se la classe è nel `tipo:` e la somma coincide) e il +N dell'amuleto dei pugni possenti per il colpo senz'armi; 129 schede, violazioni 0, non verificabili da 95 a 87 · `python3 -m pytest -q scripts/tests/test_verifica_scheda.py -k ClasseDiPrestigio`
    - [x] cambio di taglia letto: un passo in su da Medium a Colossal aggiunge l'incremento di armatura naturale e scala il dado dell'attacco naturale, anche con la fonte che scrive «avanzato»; 129 schede, violazioni 0, non verificabili da 87 a 86; due passi o più e un passo in giù restano non verificabili · `python3 -m pytest -q scripts/tests/test_danno_naturale.py -k AvanzataDiUnaTaglia`
    - [ ] i dadi e i GS mancanti entrano nei dati con la pagina del manuale, o la riga resta dichiarata · `non verificabile: manca la pagina del manuale per i dadi e i GS`
    - [ ] gli scarti oggi non verificabili (Tempestas, Myconid Sovereign, Maewen) si chiudono con una build legale, su card di Jfs se cambiano numeri · `non verificabile: la build legale la decide Jfs su card`
- [ ] **R-322** Portare a zero le schede «non verificabili» che si possono provare da fonte legale, a lotti
  - Padre: R-319 · Canale: unstable · Resp: `regolista` con `integratore-dm`, poi `autore-documenti` · Dip: R-319 · Dal: 2026-12-22 · Fonte: richiesta di Jfs del 22/12 («le schede non verificabili non scendono a zero, cosa manca?»); elenco per causa in `/mnt/project-files/schede-non-verificabili-2026-12-22/` (86 righe in 49 schede) · Budget: 40 · Milestone: v1.6.0 · Spostato: v1.2.0→v1.6.0
  - Chiusura: ogni riga non verificabile ha una causa e una soluzione. Si chiudono i limiti del lettore e dei dati con fonte legale; dove la fonte non c'è (githyanki, orog, loxo, abishai azzurro, rocce dei giganti) la riga resta dichiarata con il motivo, per scelta di Jfs del 22/12 («opzione A»). Gli scarti si chiudono con una build legale al GS attuale, su card se cambiano i numeri.
  - Misura: `python3 scripts/verifica_scheda.py --json Bestiario` prima e dopo, violazioni 0, non verificabili in calo per causa. Lotto 1: da 86 a 80. Lotto 2: da 80 a 74. Lotto 3: da 74 a 73. Lotto 4: da 73 a 69. Lotto 5: da 69 a 67; delle 67, 24 aspettano una scelta del DM e 43 non si chiudono senza un manuale che il repo non ha o un dato mancante (classificazione non verificata riga per riga).
  - Criteri:
    - [x] lotto 1: il dado di un attacco naturale segue la taglia in su e in giù lungo la catena dei dadi singoli; lo scudo senza specie si legge dalla voce di scudo della CA; «(For N)» nel nome di un arco non spezza l'attacco · `python3 -m pytest -q scripts/tests/test_danno_lotto1.py scripts/tests/test_danno_naturale.py`
    - [x] lotto 1: la Guardia scelta Myconid ha una build legale a GS 7 · `python3 scripts/verifica_scheda.py Bestiario/mostri/myconid-elite-guard-cr5.md`
    - [ ] lotto 1: le righe senza fonte legale (rocce dei giganti, abishai azzurro, githyanki, orog, loxo) sono dichiarate con il motivo · `non verificabile: la fonte legale non è raggiungibile dal container`
    - [x] lotto 2: base dell'ogre skullcrusher, base dal titolo col nome esatto e variante di GS del DM senza base; il loxo guerriero è Warrior 4 a GS 4 (non è più fra le righe senza fonte legale) · `python3 -m pytest -q scripts/tests/test_base_dal_titolo_esatto.py scripts/tests/test_gs_variante_dm_prima_del_perche.py scripts/tests/test_r322_skullcrusher_base.py`
    - [x] lotto 3: un druido in forma selvatica con soli livelli da PG ha il grado di sfida dei suoi livelli (derivato da due righe dell'SRD: la forma alternativa conserva livelli e privilegi di classe, e il grado viene dai livelli); non vale senza livelli da druido né per le razze fuori dalla fonte · `python3 -m pytest -q scripts/tests/test_r322_lotto3.py`
    - [x] lotto 4: i gradi di abilità e i prerequisiti di classe e di divinità dei talenti si leggono dal `.pcg` citato in testa alla scheda, solo se i livelli di classe coincidono · `python3 -m pytest -q scripts/tests/test_verifica_talenti_pcgen.py`
    - [x] lotto 5: la balista si legge dalla tabella Siege Engines dell'SRD quando non è nella tabella delle armi, con un dado che non scala con chi la serve; i `PREMULT` di razza e regione si leggono dal `.pcg`; ciò che i lettori non capiscono resta non verificabile · `python3 -m pytest -q scripts/tests/test_balista_assedio.py scripts/tests/test_revisione_freddo_r322.py scripts/tests/test_verifica_talenti_pcgen.py`
    - [ ] il resto della composizione dei DV, le razze senza fonte (githyanki, orog, Krusk, gnoll in sella, ogre micelio, Azarr Kul), la scelta del DM su Lorana e Varis, il `PREMULT` con `PREABILITY` di Strong Soul, il gnoll senza export PCGen, i casi Des, Shield Proficiency e Improved Unarmed Strike che cambierebbero numeri e talenti, e i lotti successivi con quanto resta di avanzamento, razze e CA/incantatori/psionici, più i gialli del lotto 2 (attributi del loxo, talenti e fonte dello skullcrusher) · `non verificabile: lavoro non ancora fatto; la misura intera dura oltre 120 s`
- [x] **R-358** La CI confronta le impronte dei sistemi
  - Padre: R-319 · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: — · Dal: 2026-12-24 · Fonte: seguito di R-319 (MS-0593): `impronte.py --confronta` usciva 1 su main senza che nessun controllo lo vedesse · Budget: 10 · Milestone: v1.6.0 · Visto: #1097 · 634cf114 · 2026-12-24 · thread «Portare a zero le schede non verificabili»
  - Chiusura: un passo bloccante del job `validate` di `ci.yml` lancia `impronte.py --confronta`, `gate_locale.py --pre-push` lo eredita, e una riga rossa dice che cosa è cambiato e che cosa fare prima di `--scrivi`. La fotografia committata è rigenerata dopo la prova incrociata.
  - Misura: `python3 plans/esperimenti/sistemi-plugin-2026-11-07/impronte.py --confronta` esce 0 (12 uscite, 5,8-6,0 s).
  - Limiti: Ogni PR che cambia l'uscita di quegli strumenti rigenera `IMPRONTE.json` dopo la prova incrociata, e due PR che lo fanno insieme possono entrare in conflitto su quel file. Sui rami `campaign-group` `update_xp_check` legge `campaign/sessions`, quindi il hook pre-push potrebbe fermare un push dopo una sessione (deduzione non provata).
  - Criteri:
    - [x] il passo è bloccante, entra nel pre-push e il rosso si spiega · `python3 -m pytest -q scripts/tests/test_impronte_sistemi.py`
    - [x] la fotografia committata combacia con le uscite · `python3 plans/esperimenti/sistemi-plugin-2026-11-07/impronte.py --confronta`
    - [x] il passo gira verde su un runner GitHub (#1097, job «Validate skills & scripts», 6 s, 24/12) · `grep -q 'impronte.py --confronta' .github/workflows/ci.yml`
- [ ] **R-375** Le prove di validate_docs non scrivono nel repo
  - Padre: R-161 · Canale: unstable · Resp: `sviluppatore` · Dip: — · Dal: 2026-12-24 · Fonte: coordinatore 24/12, rosso casuale nella suite in parallelo · Budget: 5 · Milestone: v1.6.0
  - Chiusura: i documenti e gli ADR finti di `test_validate_docs.py` stanno in cartelle temporanee (le collisioni di numero in un repo git minimo con la copia del cancello), e una prova rossa se una di quelle prove scrive dentro il repo.
  - Misura: scritture dentro il repo durante le prove di `validate_docs`: da 7 file a 0. Con un ADR finto in `plans/adr/`, `test_misura_documentazione` falliva («il «N ADR» del README non torna con i file»).
  - Ambito: In CI e nel gate il modulo girava in serie (`SCRIVONO_NEL_REPO`), quindi la corsa capitava con `pytest -n auto` senza filtro; ora il modulo torna nel giro parallelo.
  - Limiti: la prova nuova guarda `Path.write_text` delle prove di `validate_docs`, non le altre suite né chi scrive con `open`.
  - Criteri:
    - [x] le prove di `validate_docs` non scrivono nel repo · `python3 -m pytest -q scripts/tests/test_prove_non_scrivono_nel_repo.py`
    - [x] le prove di `validate_docs` restano verdi · `python3 -m pytest -q scripts/tests/test_validate_docs.py`
    - [ ] unita su main con la CI verde · `git cat-file -e origin/main:scripts/tests/test_prove_non_scrivono_nel_repo.py`
- [ ] **R-362** Le note di lavoro non vanno in stampa
  - Padre: R-267 · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: — · Dal: 2026-12-24 · Fonte: coordinatore 24/12, stampa dell'ARC-08 · Budget: 10 · Milestone: v1.6.0
  - Chiusura: `dmcore.testo.leggi_per_la_stampa` toglie le note `[INFERRED…]` e dice quante e da quale file; nei sorgenti restano. I volumi del DM le elencano in fondo, «Scelte ancora da confermare», con la scena; quelli dei giocatori no.
  - Misura: testo da stampa di `ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md` (`leggi_per_la_stampa`): note `[INFERRED…]` da 14 a 0.
  - Limiti: il riscontro scritto a parole («va riscontrato», «da verificare») resta in stampa e il cricchetto lo conta. Il conteggio dell'avviso è per file letto, non per booklet.
  - Criteri:
    - [x] la stampa non porta note `[INFERRED…]` e il sorgente resta com'è · `python3 -m pytest -q scripts/tests/test_note_di_lavoro_fuori_stampa.py`
    - [x] i tetti del cricchetto scendono · `python3 -m pytest -q scripts/tests/test_misura_standard_tavolo.py`
    - [ ] unita su main con la CI verde · `git cat-file -e origin/main:scripts/tests/test_note_di_lavoro_fuori_stampa.py`
- [x] **R-359** Il lettore delle schede non prende i numeri dalle righe di storia
  - Padre: R-319 · Canale: unstable · Resp: `integratore-dm` · Dip: R-358 · Dal: 2026-12-24 · Fonte: questione aperta di MS-0593 · Budget: 20 · Milestone: v1.6.0 · Visto: #1098 · e48ac98f · 2026-12-24 · thread «Portare a zero le schede non verificabili»
  - Chiusura: le righe «Boost log», «Benchmark», «changelog», «era:» e i blocchi `storico` non entrano nelle letture numeriche: `dmcore.testo.senza_storia` le toglie tenendo i numeri di riga, per `estrai`, il lettore delle creature, `derive_statblocks`, `validate_bestiario`, `verifica_scheda` e i recinti dei master. Fonti citate e template dichiarati si leggono ancora dal file com'è. Nessun numero di scheda cambia.
  - Misura: `python3 -m pytest -q scripts/tests/test_numeri_dalla_storia.py`; proposte di `derive_statblocks` da 6 a 3 (Orion, Signore Ventolesto e zog-tar nascevano da righe di storia).
  - Limiti: restano letti una riga di storia senza etichetta, «era:» a capo di un paragrafo senza riga vuota e i valori di prima in una tabella sotto un titolo qualunque. `derive_statblocks` propone ancora numeri per i dossier `[RIMANDO]`, e su skullcrusher legge «barbaro 14» dalla prosa senza effetto sulle uscite scritte. Il riepilogo «Scheda 2: DARA» di `ARC08-01-GUIDA-DM.md` scrive ancora CA 21 contro 20 di `ARC08-02` §3: è contenuto, non toccato.
  - Criteri:
    - [x] il lettore salta le righe di storia e la prova lo dice · `python3 -m pytest -q scripts/tests/test_numeri_dalla_storia.py`
    - [x] le uscite cambiate sono nella fotografia delle impronte · `python3 plans/esperimenti/sistemi-plugin-2026-11-07/impronte.py --confronta`
    - [x] il Bestiario resta valido · `python3 scripts/validate_bestiario.py`
- [ ] **R-320** I dati di D&D 5.x e Pathfinder 2e oltre le condizioni, a lotti, solo nomi e numeri
  - Padre: R-298 · Canale: unstable · Resp: `regolista` con `integratore-dm`, poi `autore-documenti` · Dip: R-298, R-297 · Dal: 2026-12-21 · Fonte: richiesta di Jfs del 21/12 (prova estesa su 5.x e PF2e dopo i lotti di R-292); via del coordinatore delle 14:08; rapporto `/mnt/project-files/regole-copertura-2026-12-20/PROVA-ESTESA-5X-PF2E.md` · Budget: 80 · Thread: Verificare la copertura delle regole 3.5 e PF1e · Milestone: v1.6.0
  - Chiusura: ogni lotto porta una capacità del catalogo per 5.x o per PF2e, con estrattore `--scrivi` e `--check` e cache via variabile (ADR-0126), e misura prima e dopo con l'audit a quattro sistemi. Le fonti sono l'indice di Archives of Nethys (PF2e) e l'API dnd5eapi.co (5.x, SRD 5.2.1 sotto CC-BY-4.0, letta dal PDF il 21/12). Niente testo di regole: solo nomi e numeri. Dove la fonte è d'avventura (Product Identity di Paizo) i nomi non entrano nel repo, che è pubblico: resta il conto per fonte. Prima di far uscire qualcosa dal repo si passa il gate di `rumblingstone-edizione`.
  - Misura: `python3 plans/esperimenti/r292-audit-usabilita/audit_usabilita.py --sistemi=dnd35,pf1e,dnd5e,pf2e`: capacità con dati per sistema, oggi 1 su 40 per 5.x e per PF2e. Lotto 1: condizioni PF2e da 57 stringhe (15 rimandi nel testo, non condizioni) a 42 nomi veri più 1 legacy, e le 14 d'avventura ridotte al conto `avventura_per_fonte`, senza nomi; l'intestazione del lettore dice «44 voci in condizioni 42, legacy 1, avventura_per_fonte 1».
  - Criteri:
    - [x] lotto 1: le condizioni PF2e sono i 42 nomi di Player Core, senza rimandi nel testo, con legacy e avventura a parte · `python3 -m pytest -q scripts/tests/test_prova_nuovi_sistemi.py`
    - [x] lotto 2: i 14 veleni dell'SRD 5.2.1 per 5.x (nome, via, prezzo, CD, tiro salvezza, danni, se la riuscita li dimezza, durata); l'attribuzione CC-BY-4.0 sta in `LICENSES.md`; le abilità di 5.x non entrano, perché `lessico.abilita` è il lessico italiano dei termini ufficiali (ADR-0110) e un elenco inglese lo falserebbe · `python3 -m pytest -q scripts/tests/test_prova_nuovi_sistemi.py -k 5e_veleni`
    - [x] lotto 3: pericoli, malattie e maledizioni per PF2e, con i d'avventura solo come conto per fonte; le abilità restano aperte e entrano solo con i nomi italiani · `python3 -m pytest -q scripts/tests/test_prova_nuovi_sistemi.py -k pf2e_pericoli`
    - [x] lotto 4: le abilità di 5.x (18) e PF2e (17 di Player Core, 17 legacy, 16 d'avventura come conto) come `regole.abilita_usi`, nome e caratteristica chiave, non come `lessico.abilita` · `python3 -m pytest -q scripts/tests/test_prova_nuovi_sistemi.py -k abilita`
    - [ ] una prova di 5.x o PF2e al tavolo · `non verificabile: la prova sta a Jfs`

- [ ] **R-321** I limiti trovati nei dati di 5.x e PF2e di R-320: licenza di Archives of Nethys, trappole di 5e, penalità di armatura di PF2e
  - Padre: R-320 · Canale: unstable · Resp: `regolista` con `autore-documenti`, poi `rumblingstone-edizione` per il gate d'uscita · Dip: R-320 · Dal: 2026-12-21 · Fonte: richiesta di Jfs del 21/12 20:16 (cmsg_019sykApdKEBBe8D8NJyiFEGHtPfKGb452J3msDBH8SDou: «fixi i problemi trovati in una nuova pr, anche con un nodo nuovo») · Budget: 20 · Thread: Verificare la copertura delle regole 3.5 e PF1e · Milestone: v1.6.0
  - Chiusura: ogni limite trovato dalla catena nei lotti di R-320 è scritto dove un lettore lo trova, con la sua ragione vera: la licenza di Archives of Nethys in `LICENSES.md` (Community Use Policy di Paizo, OGL 1.0a, come la pagina Licenses del sito), il motivo per cui `regole.trappole` di 5e non ha dati (l'API 2024 non ha un endpoint delle trappole), la penalità di armatura delle abilità di PF2e come non presente nell'indice. Il gate d'uscita di `rumblingstone-edizione` sui dati PF2e resta a Jfs.
  - Misura: `non verificabile: i limiti sono testo; la prova è il test che li cerca nei file`. Prima: la voce di AoN in `LICENSES.md` non c'è dalla #1010 e il motivo delle capacità non supportate di 5e è il generico «sistema minimo della prova R-298».
  - Criteri:
    - [x] la voce di Archives of Nethys in `LICENSES.md` dice fonte, licenze lette sulla pagina e ciò che resta aperto, e il motivo di `regole.trappole` di 5e è quello vero · `python3 -m pytest -q scripts/tests/test_prova_nuovi_sistemi.py -k licenze_e_limiti`
    - [ ] il gate d'uscita di `rumblingstone-edizione` sui dati PF2e è passato · `non verificabile: lo passa Jfs prima che qualcosa esca dal repo`
    - [ ] la penalità di armatura delle abilità di PF2e è verificata sul Player Core · `non verificabile: l'indice non ha la regola, serve il libro`

- [ ] **R-331** Percorsi pesati nelle mappe: ciò che si raggiunge solo a nuoto, nel pericolo, nel folto o lungo un dirupo
  - Padre: R-265 · Canale: unstable · Resp: `sviluppatore` · Dip: — · Dal: 2026-12-22 · Fonte: richiesta di Jfs del 22/12 nel thread «Verificare il pathfinding nelle mappe»; rapporto `/mnt/project-files/pathfinding-mappe-2026-12-22/RAPPORTO.md`; ADR-0194 · Budget: 30 · Thread: Verificare il pathfinding nelle mappe · Milestone: v1.6.0
  - Chiusura: `collaudo_mappe.py` segnala con quattro avvisi di classe A (`percorso/solo-a-nuoto`, `percorso/solo-nel-pericolo`, `percorso/solo-nel-folto`, `percorso/solo-sul-ciglio`) le unità e gli obiettivi che i PG non raggiungono togliendo dal grafo quel terreno, sul corpus misurato, senza errori E nuovi e senza dipendenze nuove. Stessa BFS del collaudo; deroga con `@deroga`; valgono anche per le mappe strategiche. Il verdetto del DM sulle sette mappe che perdono un punto (derogare o correggere) è un'uscita del nodo, non una condizione. Il lotto B, le opere d'assedio temporanee (passerelle, ponti di barche, scale d'assalto) come costo nel grafo secondo il tipo di attacco, è un nodo-lotto separato che nasce solo dopo una misura: richiesta di Jfs del 22/12, nessun codice finché non c'è un banco che la provi.
  - Misura: `python3 scripts/collaudo_mappe.py` sul corpus di 104 mappe, contro main: errori E da 4 a 4; avvisi da 87 a 94 (3 a nuoto, 2 nel pericolo, 2 nel folto, 0 sul ciglio); voto medio di `qualita_mappe` da 96,404 a 96,337, sette mappe a meno un punto e ancora «buone». Se siano difetti o scelte volute non è verificato.
  - Criteri:
    - [x] i quattro avvisi hanno i loro test, col caso che non deve scattare · `python3 -m pytest -q scripts/tests/test_collaudo_mappe.py -k PercorsiDifficili`
    - [x] nessun errore E nuovo sul corpus · `python3 scripts/collaudo_mappe.py --solo-errori`
    - [ ] il DM decide, per ognuna delle sette mappe, se è una scelta voluta (deroga con motivo) o un difetto (correzione) · `non verificabile: la risposta sta nella chat`
    - [ ] il lotto B ha il suo nodo, con una misura prima del codice · `non verificabile: nasce dopo la misura`
- [ ] **R-333** Correzioni delle mappe ARC-07 e ARC-08 dove il collaudo dei percorsi mostra un difetto vero
  - Padre: R-265 · Canale: unstable · Resp: `cartografo`, poi `custode-canone` e `autore-documenti` · Dip: R-331 · Dal: 2026-12-22 · Fonte: richiesta di Jfs del 22/12 nel thread «Verificare il pathfinding nelle mappe» («Correggi le mappe ovviamente se non hanno senso»; «Prendi in rassegna anche le mappe dell arco 07 per la parte di hammerfist a -1000»); prima e dopo in `/mnt/project-files/pathfinding-mappe-2026-12-22/prima-dopo/INDICE.md` · Budget: 20 · Thread: Verificare il pathfinding nelle mappe · Milestone: v1.6.0
  - Chiusura: le mappe dove l'avviso `percorso/*` o un rilievo 372/1372 è un difetto e non una scelta voluta sono corrette nel JSON e nel master, con il contratto identico, e ognuna ha un prima e un dopo misurato. Un caso di canone o dubbio va su card a Jfs.
  - Misura: `python3 scripts/collaudo_mappe.py` su 104 mappe. Primo lotto (mappa 2A di Hammerfist, piani delle torri calpestabili): avvisi da 88 a 87, errori E da 2 a 2, nessun avviso nuovo. La torre Est era prima sul lato sbagliato e il custode del canone l'ha trovato; ora sta sul lato interno, come la Ovest. Il totale delle baliste (10 sulla mappa, 6 in alcuni testi) è deciso da Jfs il 22/12: 10 ovunque (MS-0556).
  - Criteri:
    - [x] la mappa 2A ha il piano di calpestio delle torri e non segnala più bersagli 🎯 irraggiungibili · `python3 scripts/collaudo_mappe.py "08_La Battaglia Di Hammerfist/Mappe/Hammerfist-L2-REVISED-Ultra-Clear.md"`
    - [x] il contratto JSON della 2A è identico alla griglia · `python3 -m pytest -q scripts/tests/test_contratti_mappe.py`
    - [ ] i dieci rilievi 372/1372 di `sovrapposizione_372_1372.py` sono corretti o dichiarati, con la scelta di Jfs sul canone dove serve · `python3 scripts/sovrapposizione_372_1372.py --strict`
- [ ] **R-337** Due misure di level design nelle metriche profonde di `qualita_mappe`: la ridondanza delle vie fra PG e nemici e il controllo d'area
  - Padre: R-265 · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: R-331 · Dal: 2026-12-22 · Fonte: richiesta di Jfs del 22/12 (usare le prassi della community se migliorano); `/mnt/project-files/pathfinding-mappe-2026-12-22/LEVEL-DESIGN-COMMUNITY.md` · Budget: 10 · Thread: Verificare il pathfinding nelle mappe · Milestone: v1.6.0
  - Chiusura: `qualita_mappe.py --json --profonde` scrive per ogni mappa tattica `ridondanza_vie` e `controllo_pg`, senza soglia, voto o avviso; uscita testuale invariata e JSON identico salvo le due chiavi; lo standard delle mappe dice quando mancano o valgono `null`. Un avviso sulla seconda via resta fuori: nessun playtest dice che le mappe che ne sono prive giochino peggio.
  - Misura: `python3 scripts/qualita_mappe.py --json OUT.json --profonde` su 104 mappe, contro main: prima nessuna delle due chiavi; dopo `controllo_pg` su 65, `ridondanza_vie` numerica su 23 e `null` su 24; uscita testuale identica, voto medio 97 prima e dopo. Senza `plans/` (72 mappe): 39, 17 e 4.
  - Criteri:
    - [x] le due chiavi hanno i loro test, coi casi in cui mancano · `python3 -m pytest -q scripts/tests/test_qualita_mappe_profonde.py`
    - [x] lo standard delle mappe descrive le due chiavi · `grep -n "ridondanza_vie" skills/rumblingstone-mapmaking/references/standard-qualita-mappe.md`
- [ ] **R-340** La verifica standard delle mappe: un comando solo, `verifica_mappe.py`, che blocca in CI ciò che oggi è a zero e avvisa il resto
  - Padre: R-265 · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: R-331 · Dal: 2026-12-22 · Fonte: richiesta di Jfs del 22/12 («magari diventa la verifica standard per le mappe?»); ADR-0196 · Budget: 10 · Thread: Verificare il pathfinding nelle mappe · Milestone: v1.6.0
  - Chiusura: `python3 scripts/verifica_mappe.py` chiama collaudo, qualità e sovrapposizione 372-1372; blocca i rilievi E del collaudo, i quattro `percorso/*` e gli errori di qualità, avvisa il resto, esce 2 quando non ha guardato; la CI lo esegue come passo bloccante e la skill delle mappe lo indica come verifica standard. La promozione di un avviso a blocco resta fuori (ADR-0196, punto 4).
  - Misura: `python3 scripts/verifica_mappe.py`. Prima: nessun comando unico, qualità e sovrapposizione senza blocco in CI. Dopo: 72 mappe in 1288 file, 0 bloccanti, 107 avvisi.
  - Criteri:
    - [x] corpus, blocchi, avvisi ed exit 2 hanno i loro test · `python3 -m pytest -q scripts/tests/test_verifica_mappe.py`
    - [x] il corpus passa · `python3 scripts/verifica_mappe.py`
    - [x] la CI lo esegue come passo bloccante · `grep -n "run: python scripts/verifica_mappe.py$" .github/workflows/ci.yml`
    - [x] la skill delle mappe lo indica come verifica standard · `grep -n "verifica_mappe" skills/rumblingstone-mapmaking/SKILL.md`
    - [ ] Jfs ha letto ADR-0196 e le soglie di blocco · `non verificabile: la risposta sta nella chat`

- [ ] **R-341** I quattro avvisi `percorso/*` dicono quanto è spesso l'ostacolo da attraversare
  - Padre: R-265 · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: R-340 · Dal: 2026-12-22 · Fonte: ADR-0194; il rilievo diceva che un bersaglio si raggiunge solo da quel terreno e non quanto ne va attraversato · Budget: 10 · Thread: Verificare il pathfinding nelle mappe · Milestone: v1.6.0
  - Chiusura: ogni rilievo `percorso/*` porta nel messaggio «almeno N quadretti, M m», con i metri alla scala della griglia, e nel JSON il campo `spessore` (`celle`, `metri`), previsto da `map_findings.schema.json`; codici, celle, classi e deroghe restano quelli di prima. Il costo in movimento e le opere d'assedio restano fuori (ADR-0194, punto 4).
  - Misura: `python3 scripts/collaudo_mappe.py --json OUT.json` su 104 mappe, contro main: 6 rilievi `percorso/*` prima senza spessore e dopo con; codici, celle, classi e deroghe identici; 2 errori e 87 avvisi prima e dopo. `python3 scripts/verifica_mappe.py`: 72 mappe, 0 bloccanti, 107 avvisi prima e dopo.
  - Criteri:
    - [x] messaggio, campo JSON, scala della griglia e via più sottile hanno i loro test · `python3 -m pytest -q scripts/tests/test_collaudo_mappe.py`
    - [x] lo schema dei rilievi descrive `spessore` · `grep -n '"spessore"' scripts/schemas/map_findings.schema.json`
    - [x] il riferimento del collaudo lo dice · `grep -n "spessore" skills/rumblingstone-mapmaking/references/collaudo-mappe.md`
    - [x] il corpus passa come prima · `python3 scripts/verifica_mappe.py`

- [ ] **R-323** Le righe «non verificabili» che nessuna fonte legale prova (githyanki, orog, loxo, abishai azzurro): si cerca la fonte per ciascuna, e dove non si trova la riga resta non verificabile con il motivo scritto
  - Padre: R-292 · Canale: unstable · Resp: `Jfs`, con il coordinatore che porta la card · Dip: R-319 · Dal: 2026-12-22 · Fonte: audit `/mnt/project-files/audit-regole-pg-dm-2026-12-22/AUDIT-PG-DM-TUTTI-I-SISTEMI.md` §1 e §4; richiesta di Jfs (via coordinatore, 22/12: perché le schede non verificabili non scendono a zero) · Budget: 10 · Thread: Verificare la copertura delle regole 3.5 e PF1e · Milestone: v1.6.0
  - Chiusura: scelta di Jfs del 22/12 (messaggio nel thread «Fare l'audit completo lato PG e DM»): per ogni riga che la fonte legale non prova (GS di githyanki, orog e loxo; dadi dell'abishai azzurro) si cerca prima una fonte legale in rete e sui siti; per ognuna che non si trova si accetta la riga come non verificabile con il motivo scritto (soluzione A). Restano da trattare allo stesso modo il lato italiano di tre talenti e gli scarti Tempestas, Myconid Sovereign e Maewen se ancora aperti. Il lavoro lo fa il thread delle non verificabili, dentro R-322 e seguenti; questo nodo registra la scelta e il suo esito riga per riga. Senza una fonte il conteggio delle 86 righe non arriva a zero e il piano non finge che ci arrivi: le righe accettate escono dal conto dei limiti con il motivo dichiarato.
  - Misura: `non verificabile: è una scelta di Jfs; la prova è la card con la risposta`. Prima: `python3 scripts/verifica_scheda.py --json Bestiario` dà 86 righe non verificabili e 0 violazioni (audit del 22/12).
  - Criteri:
    - [ ] per ogni riga il verbale dice se la fonte è stata trovata (con link) o se la riga è accettata con il motivo · `non verificabile: l'esito dipende dalla ricerca delle fonti`
    - [ ] ogni riga accettata porta il motivo nella scheda o nel dato · `non verificabile: dipende dall'esito della ricerca`

- [ ] **R-324** Il lettore dei PG: `verifica_scheda` e `validate_pg` leggono le schede di `PG/schede` e le sei pregenerate di PF1e come schede, ognuna per conto suo
  - Padre: R-292 · Canale: unstable · Resp: `integratore-dm` con `regolista`, poi `autore-documenti` · Dip: R-292 · Dal: 2026-12-22 · Fonte: audit `AUDIT-PG-DM-TUTTI-I-SISTEMI.md` §3 (il file `PREGEN-SEI-SCHEDE-PF1E.md` ha sei PG e `verifica_scheda` ne conta una); richiesta di Jfs (via coordinatore, 22/12) · Budget: 40 · Thread: Verificare la copertura delle regole 3.5 e PF1e · Milestone: v1.6.0
  - Chiusura: le sei pregenerate di PF1e (352 righe in `10-stand-alone/Il-Drappo-di-Tarsilia/PREGEN-SEI-SCHEDE-PF1E.md`) sono lette come sei schede dai due controlli, con le stesse regole delle altre schede PF1e, e i quattro PG del 3.5 restano coerenti. Una violazione vera trovata sulle sei pregenerate si dichiara e non si corregge qui: i numeri di una scheda di gioco sono canone e passano da una card. I PG di 5e e PF2e non esistono e restano fuori.
  - Misura: `python3 scripts/verifica_scheda.py 10-stand-alone/Il-Drappo-di-Tarsilia/PREGEN-SEI-SCHEDE-PF1E.md`. Prima (22/12): «1 schede, 0 violazioni, 3 voci non verificabili». Dopo: 6 schede, con le violazioni e le voci non verificabili dichiarate una per una. `python3 scripts/validate_pg.py`: 4 schede coerenti, che deve restare.
  - Esito (23/12): pregenerate da 1 scheda a 6 (MS-0589). La violazione trovata, iniziativa di Tesio Marca +2 contro +6, è stata corretta nello stesso ramo per la regola del DM di ADR-0118, in deroga alla Chiusura che la lasciava a una card; 0 violazioni, 3 voci non verificabili.
  - Criteri:
    - [x] `verifica_scheda` conta sei schede nel file delle pregenerate · `python3 -m pytest -q scripts/tests/test_verifica_scheda.py -k pregen_pf1e`
    - [x] il caso che non deve passare: una pregenerata con un numero sbagliato è bocciata · `python3 -m pytest -q scripts/tests/test_verifica_scheda.py -k pregen_pf1e_sbagliata`
    - [x] `validate_pg` legge le sei pregenerate senza cambiare l'esito sui quattro PG del 3.5 · `python3 scripts/validate_pg.py`

- [ ] **R-325** Le regole in prosa di PF1e (combattimento, magia, esplorazione) come nomi e numeri, a pari del lotto 20 del 3.5
  - Padre: R-292 · Canale: unstable · Resp: `regolista` con `autore-documenti` · Dip: R-292 · Dal: 2026-12-22 · Fonte: audit `AUDIT-PG-DM-TUTTI-I-SISTEMI.md` §2 (regole in prosa: 3.5 ha 13 voci, PF1e nessuna) e §4; lotto 20 di R-292 · Budget: 40 · Thread: Verificare la copertura delle regole 3.5 e PF1e; Portare a zero le schede non verificabili · Milestone: v1.6.0
  - Chiusura: `sistemi/pf1e/dati/` ha il suo `regole_prosa.toml`, scritto da un estrattore con `--scrivi` e `--check` dal Core Rulebook del PRD (Open Game License, la fonte che il sistema PF1e già usa per condizioni e abilità), con gli attacchi speciali del combattimento (le manovre di combattimento al posto delle prove di lotta del 3.5), le portate degli incantesimi, le etichette di durata, di bersaglio e i tempi di lancio, solo nomi e numeri e mai il testo delle regole. Le differenze dal 3.5 sono scritte nell'intestazione del file, come per le condizioni. Entra come dato di `regole.tabelle_gioco`, senza capacità nuova.
  - Misura: `python3 scripts/dm.py regola tabelle-gioco --sistema pf1e`. Prima: nessuna voce di prosa per PF1e (3.5: 13 attacchi speciali). Dopo: il conto per PF1e, dichiarato nella PR insieme a ciò che il PRD non scrive come numero.
  - Esito (23/12): `dm.py regola tabelle-gioco --sistema pf1e` da 24 voci a 42 (12 attacchi speciali, 3 portate, 3 gruppi di magia; MS-0590). `--check` dell'estrattore esce 0 sulla cache del PRD 76ea4784.
  - Criteri:
    - [x] l'estrattore PF1e ha `--scrivi` e `--check` e il file corrisponde alla fonte · `python3 -m pytest -q scripts/tests/test_regole_prosa_pf1e.py`
    - [x] il lettore `dm.py regola` mostra le voci PF1e · `python3 -m pytest -q scripts/tests/test_regola_consulta.py -k prosa_pf1e`
    - [x] la fonte e la licenza sono in `LICENSES.md` e nel riferimento dei dati delle regole · `python3 scripts/validate_docs.py`

- [ ] **R-326** D&D 5e 2014 (SRD 5.1) accanto alla 2024: la scelta di Jfs è aggiungerla
  - Padre: R-292 · Canale: unstable · Resp: `Jfs`, con il coordinatore che porta la card · Dip: R-320, R-317 · Dal: 2026-12-22 · Fonte: audit `AUDIT-PG-DM-TUTTI-I-SISTEMI.md` §4 (la 5e del repo è solo la 2024, SRD 5.2.1 sotto CC-BY-4.0); richiesta di Jfs (via coordinatore, 22/12) · Budget: 30 · Thread: Verificare la copertura delle regole 3.5 e PF1e · Milestone: continuo
  - Chiusura: Jfs ha scelto il 22/12, sulla card del thread «Fare l'audit completo lato PG e DM», di aggiungere la 5e 2014 (SRD 5.1) accanto alla 2024 già nel repo (la card consigliava di lasciarla fuori; la scelta è sua). Il nodo decide per primo la forma, sistema a sé o variante dei dati della 2024, in base al contratto dei plugin di R-317, poi porta gli stessi dati minimi della 2024 (condizioni, veleni, abilità e usi) con la licenza letta alla fonte (SRD 5.1 è sotto CC-BY-4.0, da riverificare prima di scrivere dati). R-327 e R-328 si scrivono per entrambe le edizioni.
  - Misura: `python3 scripts/dm.py regola --sistema dnd5e`. Prima (22/12): legge solo i dati della 2024 (condizioni 15, veleni 14, abilità 18). Dopo: gli stessi conti per la 2014, dichiarati nella PR.
  - Criteri:
    - [ ] la 2014 ha condizioni, veleni e abilità con estrattore `--scrivi` e `--check` · `non verificabile: la forma dipende dal contratto dei plugin di R-317`
    - [ ] la fonte e la licenza sono in `LICENSES.md` · `python3 scripts/validate_docs.py`

- [ ] **R-327** Creature, incontri, tesoro e punti esperienza per D&D 5e e Pathfinder 2e (capacità `creature.*`, `incontri.*`, `tesoro.*`, `pe.*`)
  - Padre: R-292 · Canale: unstable · Resp: `regolista` con `integratore-dm`, poi `autore-documenti` · Dip: R-326, R-317, R-320 · Dal: 2026-12-22 · Fonte: audit `AUDIT-PG-DM-TUTTI-I-SISTEMI.md` §2 (39 capacità su 40 sono `non_supportato` per 5e e PF2e) e §4; PF2e in deroga, come chiesto da Jfs (via coordinatore, 22/12) · Budget: 80 · Thread: Verificare la copertura delle regole 3.5 e PF1e · Milestone: continuo
  - Chiusura: le capacità `creature.*`, `incontri.*`, `tesoro.*` e `pe.*` hanno dati e lettori per 5e e per PF2e, a lotti, solo nomi e numeri, con licenze lette alla fonte. Non parte prima che R-326 abbia deciso il perimetro della 5e e che i plugin di `dm.py` (R-317) abbiano un contratto stabile: i dati nuovi entrano come plugin e non nel nucleo. PF2e si deroga: nessun lotto di PF2e parte finché Jfs non la rimette in gioco.
  - Misura: `python3 plans/esperimenti/r292-audit-usabilita/audit_usabilita.py --sistemi=dnd35,pf1e,dnd5e,pf2e`: capacità con dati per sistema, prima e dopo nella PR. Oggi 1 su 40 per 5e e per PF2e secondo R-320; l'audit del 22/12 le conta come `non_supportato` per le quattro famiglie di capacità.
  - Criteri:
    - [ ] ogni lotto porta una famiglia di capacità per un sistema, con estrattore `--scrivi` e `--check` · `non verificabile: i lotti si scrivono dopo R-326 e R-317`
    - [ ] il gate d'uscita di `rumblingstone-edizione` è passato prima che i dati escano dal repo · `non verificabile: lo passa Jfs`

- [ ] **R-328** Classi, specie, talenti e incantesimi di D&D 5e e Pathfinder 2e come dati (nomi e numeri)
  - Padre: R-292 · Canale: unstable · Resp: `regolista` con `autore-documenti` · Dip: R-326, R-321 · Dal: 2026-12-22 · Fonte: audit `AUDIT-PG-DM-TUTTI-I-SISTEMI.md` §3 (lato PG: un giocatore di 5e o PF2e non trova classi, specie, talenti e incantesimi) e §4; PF2e in deroga (via coordinatore, 22/12) · Budget: 80 · Thread: Verificare la copertura delle regole 3.5 e PF1e · Milestone: continuo
  - Chiusura: classi, specie, talenti e incantesimi di 5e e di PF2e entrano come nomi e numeri, a lotti, con la licenza di ogni fonte scritta in `LICENSES.md` secondo R-321: SRD 5.2.1 sotto CC-BY-4.0 per la 5e, Archives of Nethys con la Community Use Policy di Paizo e l'OGL 1.0a per PF2e, di cui resta aperto il gate d'uscita. Niente testo di regole.
  - Misura: `python3 plans/esperimenti/r292-audit-usabilita/audit_usabilita.py --sistemi=dnd35,pf1e,dnd5e,pf2e`: capacità con dati per sistema, prima e dopo nella PR.
  - Criteri:
    - [ ] ogni lotto porta un tipo di dato (classi, specie, talenti o incantesimi) per un sistema, con estrattore `--scrivi` e `--check` · `non verificabile: i lotti si scrivono dopo R-326`
    - [ ] la licenza di ogni fonte nuova è in `LICENSES.md` · `python3 scripts/validate_docs.py`

- [ ] **R-329** Il 3.5 oltre l'SRD: talenti, incantesimi, classi e mostri mancanti, per nome e mai per testo
  - Padre: R-292 · Canale: unstable · Resp: `regolista` · Dip: R-292 · Dal: 2026-12-22 · Fonte: audit `AUDIT-PG-DM-TUTTI-I-SISTEMI.md` §2 e §4: 576 talenti, 324 incantesimi, 250 classi e 30 mostri 3.5 oltre l'SRD, dal conto per nome del lotto 19 di R-292 (non rimisurato il 22/12) · Budget: 60 · Thread: Verificare la copertura delle regole 3.5 e PF1e · Milestone: continuo
  - Chiusura: i nomi mancanti si portano dentro per manuale, un lotto per tipo, con numeri solo dove una fonte consultabile li scrive e senza il testo dei manuali, che non è aperto. I 30 mostri sono i meno raggiungibili: la fonte trascrive solo 47 voci su tre pagine, e ciò che nessuna fonte aperta dà resta dichiarato. Prima di ogni lotto si rimisura il conto, perché quello di partenza ha un giorno di età e i nomi dell'SRD stanno nei file core.
  - Misura: `python3 -m pytest -q scripts/tests/test_35_per_nome.py`: i conti per nome prima e dopo, per manuale. Prima: 2.787 talenti con 2.211 nel repo, 4.105 incantesimi con 3.781, 760 classi con 510, 47 voci di mostri con 17 nelle creature base.
  - Criteri:
    - [ ] il conto per nome è rimisurato prima del primo lotto e il numero va nella PR · `python3 -m pytest -q scripts/tests/test_35_per_nome.py`
    - [ ] ogni lotto riduce il divario per un tipo e un gruppo di manuali, senza testo di regole · `non verificabile: i lotti si scrivono dopo la rimisura`

- [ ] **R-397** Le correzioni ai dati PF1e di R-292: bonus dei tratti, frammenti negli archetipi, conti di trappole e domini
  - Padre: R-292 · Canale: unstable · Resp: `regolista` con `integratore-dm`, poi `autore-documenti` · Dip: R-292 · Dal: 2026-12-30 · Fonte: richiesta di Jfs del 30/12 (colmare le regole a poco a poco, per difficoltà crescente), ADR-0204 · Budget: 30 · Milestone: v1.3.0
  - Chiusura: difficoltà 1, fonte PRD in cache. Gli 82 tratti senza bonus ricevono il numero che il PRD scrive, o il motivo per cui non ne ha; i 46 frammenti di livello escono da `sostituisce`; i 57 record di trappole e i 112 domini si riconciliano col PRD, libro per libro, contro i 47 più 1 e i 99 dell'audit del 20/12. Le correzioni passano dagli estrattori e non dai file scritti a mano. Lettore: `dm.py regola` (R-297).
  - Misura: `python3 scripts/dm.py regola tratti --sistema pf1e`, il 30/12: tratti senza bonus 82 su 298; frammenti di livello 46; trappole 57; domini 112. Dopo, il 31/12: senza bonus 66, tutti con motivo (37 col numero del PRD, 29 senza perché il PRD non lo scrive); frammenti 0; trappole 47 più 10 del ranger e 1 haunt; domini 115 (i 99 dell'audit, 13 del druido, 3 del Bestiary 4).
  - Criteri:
    - [x] ogni tratto ha un bonus o un motivo dichiarato · `python3 -m pytest -q scripts/tests/test_opzioni_classe_pf1e.py -k tratti_senza_bonus`
    - [x] nessun frammento di livello in `sostituisce` · `python3 -m pytest -q scripts/tests/test_opzioni_classe_pf1e.py -k frammenti_di_livello`
    - [x] i conti di trappole e domini tornano col PRD, libro per libro · `python3 -m pytest -q scripts/tests/test_conti_prd_pf1e.py`

- [ ] **R-398** Il livello epico del 3.5: oggetti magici epici e progressione delle classi di prestigio epiche
  - Padre: R-292 · Canale: unstable · Resp: `regolista` con `integratore-dm`, poi `autore-documenti` · Dip: R-292 · Dal: 2026-12-30 · Fonte: richiesta di Jfs del 30/12 (colmare le regole a poco a poco, per difficoltà crescente), ADR-0204 · Budget: 30 · Milestone: v1.4.0
  - Chiusura: difficoltà 2, fonte SRD 3.5 `epic/` in cache. Gli oggetti magici epici entrano in `epico.toml` come nomi e numeri, con estrattore `--scrivi` e `--check`; la progressione delle 22 classi di prestigio epiche si confronta con le tabelle dell'SRD e le differenze si correggono. Lettore: `dm.py regola epico`.
  - Misura: `python3 scripts/dm.py regola epico --sistema dnd35`, il 30/12: 0 voci di oggetti magici in `epico.toml`; 22 classi di prestigio epiche presenti per nome, progressione non controllata. Dopo, il 31/12: 120 oggetti, 5 tabelle prezzi, 21 progressioni (12 di prestigio e 9 solo epiche; il ventiduesimo titolo apriva una sezione); errata ELH applicate (25/25 in `errata.toml`).
  - Criteri:
    - [x] gli oggetti magici epici sono nei dati e corrispondono alla fonte · `python3 -m pytest -q scripts/tests/test_epico_oggetti.py`
    - [x] la progressione delle classi di prestigio epiche corrisponde all'SRD · `python3 -m pytest -q scripts/tests/test_epico_prestigio.py`
    - [x] il lettore mostra le voci nuove · `python3 -m pytest -q scripts/tests/test_regola_consulta.py -k oggetti_epici`

- [ ] **R-437** Storia e regole separate nei master DEF
  - Padre: E · Canale: unstable · Resp: `integratore-dm`, `autore-prosa-gioco`, `impaginatore`, `lettore-a-freddo`, poi `autore-documenti` · Dip: — · Dal: 2026-12-31 · Fonte: Jfs 31/12: DEF agnostici al sistema di regole, immagini del repo, si parte dal d20 3.5 giocato e poi PF1e · Budget: 30 · Milestone: continuo
  - Chiusura: ADR-0208 accettata, compositore e cancello sui numeri con test, cancelli di stampa, e DEF-3 di ARC-08 diviso in storia e regole che si compone e si stampa. DEF-4 si scrive già diviso; DEF-1 e DEF-2 dopo il 6/1.
  - Misura: `python3 scripts/componenti.py --check`; lettura a freddo di DEF-3 composto 7 su 10.
  - Criteri:
    - [ ] l'ADR è nel repo · `ls plans/adr/ADR-0208-*.md`
    - [ ] le storie del repo non hanno numeri di sistema · `python3 scripts/componenti.py --check`

- [ ] **R-399** Ambienti e terreni PF1e della GameMastery Guide
  - Padre: R-292 · Canale: unstable · Resp: `regolista` con `integratore-dm`, poi `autore-documenti` · Dip: R-292 · Dal: 2026-12-30 · Fonte: richiesta di Jfs del 30/12 (colmare le regole a poco a poco, per difficoltà crescente), ADR-0204 · Budget: 30 · Milestone: v1.4.0
  - Chiusura: difficoltà 2, fonte `book-gmg.db` del PRD in cache. Tabelle e pericoli entrano in `sistemi/pf1e/dati/ambienti.toml` come nomi e numeri, con la fonte per voce, dall'estrattore degli ambienti. Lettore: `dm.py regola ambienti`.
  - Misura: `python3 scripts/dm.py regola ambienti --sistema pf1e`, il 30/12: 16 tabelle dal Core Rulebook, nessuna voce dalla GameMastery Guide. Dopo: i conti per libro nella PR.
  - Fatto il 31/12: voci da 69 a 119 (1 tabella e 49 pericoli della GameMastery Guide); le errata PF1e arrivano col secondo lotto di R-434.
  - Criteri:
    - [x] le voci della GameMastery Guide corrispondono alla fonte · `python3 -m pytest -q scripts/tests/test_ambienti.py -k gmg`
    - [x] il lettore le mostra · `python3 -m pytest -q scripts/tests/test_regola_consulta.py -k ambienti_gmg`

- [ ] **R-400** I mostri epici 3.5 dell'SRD nelle creature base
  - Padre: R-292 · Canale: unstable · Resp: `regolista` con `integratore-dm`, poi `autore-documenti` · Dip: R-292 · Dal: 2026-12-30 · Fonte: richiesta di Jfs del 30/12 (colmare le regole a poco a poco, per difficoltà crescente), ADR-0204 · Budget: 40 · Milestone: v1.5.0
  - Chiusura: difficoltà 3, fonte SRD 3.5 `epic/` in cache. Le intestazioni di `epic-monsters-a-e.md` e `epic-monsters-g-w.md` che sono creature entrano nelle creature base come numeri; le sezioni di modello si dichiarano e restano fuori. Chiude con il lettore che le usa.
  - Misura: `python3 scripts/sistemi.py --check`, il 30/12: 51 intestazioni su 52 assenti da `creature_base*.toml`, sezioni di modello comprese. Dopo: creature entrate ed escluse una per una, nella PR.
  - Fatto il 31/12: 45 intestazioni su 52 danno 58 creature, 7 escluse col motivo; le legge `verifica_scheda`. Aperte le tabelle per età dei draghi force e prismatici.
  - Criteri:
    - [x] ogni intestazione è una creatura nei dati o un'esclusione motivata · `python3 -m pytest -q scripts/tests/test_mostri_epici.py`
    - [x] un lettore usa almeno una creatura epica · `python3 -m pytest -q scripts/tests/test_mostri_epici.py -k lettore`

- [ ] **R-401** I requisiti di prestigio 3.5 che si riducono a nomi: divinità, lingua, regione, razza
  - Padre: R-292 · Canale: unstable · Resp: `regolista` con `integratore-dm`, poi `autore-documenti` · Dip: R-292 · Dal: 2026-12-30 · Fonte: richiesta di Jfs del 30/12 (colmare le regole a poco a poco, per difficoltà crescente), ADR-0204 · Budget: 40 · Milestone: v1.7.0
  - Chiusura: difficoltà 3, per la v1.7.0. Dalle fonti già usate (PCGen e SRD) i requisiti che sono un nome entrano in `prestigio.toml` e `verifica_scheda` li controlla; il testo dei manuali resta fuori (ADR-0126).
  - Misura: `python3 scripts/verifica_scheda.py --json Bestiario`, il 30/12: 875 requisiti non ridotti a numeri in 431 classi (somma di `non_verificati` in `prestigio.toml`). Dopo, il 31/12: 813 requisiti non ridotti in 422 classi; nessuna violazione nuova sulle schede. Restano «una divinità qualsiasi», «N lingue», i tipi di creatura e le alternative fra regione e gradi.
  - Criteri:
    - [x] i requisiti a nome sono nei dati e il conto dei non verificati cala · `python3 -m pytest -q scripts/tests/test_prestigio_requisiti_nomi.py`
    - [x] `verifica_scheda` li legge, col caso che non deve passare · `python3 -m pytest -q scripts/tests/test_verifica_scheda.py -k requisito_a_nome`

- [ ] **R-402** Oltre l'SRD, per nome: gli incantesimi che mancano
  - Padre: R-329 · Canale: unstable · Resp: `regolista` con `integratore-dm`, poi `autore-documenti` · Dip: R-292 · Dal: 2026-12-30 · Fonte: richiesta di Jfs del 30/12 (colmare le regole a poco a poco, per difficoltà crescente), ADR-0204 · Budget: 40 · Milestone: v1.7.0
  - Chiusura: difficoltà 4, per la v1.7.0. Entrano i soli nomi mancanti, con numeri solo dove una fonte consultabile li scrive, mai il testo. Quelli senza fonte restano dichiarati. Il lettore è quello che già legge la lista 3.5 del tipo.
  - Misura: `python3 -m pytest -q scripts/tests/test_35_per_nome.py`, Mancano 324 nomi: Eberron 148, Forgotten Realms 126, Supplementals 50. Conti del 21/12 (`plans/esperimenti/r292-oltre-srd-nomi/misura.toml`), non rimisurati il 30/12.
  - Fatto il 31/12: conto rimisurato prima del lotto, 324 nomi mancanti su 4.105; dopo, 0 mancanti. 3.929 hanno il nome confermato e 176 vengono da una fonte sola, da confermare. In `liste_incantesimi_nomi.toml` 318 voci: 143 confermate, 175 da confermare. Un livello che viene dal solo sito non fa violazione: `verifica_scheda` lo mette fra i non verificabili col motivo.
  - Corretto il 1/1 (MS-0678): il livello dal solo sito si guarda per classe e incantesimo, non solo per nome.
  - Criteri:
    - [x] il conto è rimisurato prima del lotto e il numero va nella PR · `python3 -m pytest -q scripts/tests/test_35_per_nome.py`
    - [x] il divario del tipo e del gruppo cala e il lettore trova i nomi nuovi · `python3 -m pytest -q scripts/tests/test_oltre_srd_incantesimi.py`

- [ ] **R-403** Oltre l'SRD, per nome: le classi che mancano
  - Padre: R-329 · Canale: unstable · Resp: `regolista` con `integratore-dm`, poi `autore-documenti` · Dip: R-292 · Dal: 2026-12-30 · Fonte: richiesta di Jfs del 30/12 (colmare le regole a poco a poco, per difficoltà crescente), ADR-0204 · Budget: 40 · Milestone: v1.7.0
  - Chiusura: difficoltà 4, per la v1.7.0. Entrano i soli nomi mancanti, con numeri solo dove una fonte consultabile li scrive, mai il testo. Quelle senza fonte restano dichiarate. Il lettore è quello che già legge la lista 3.5 del tipo.
  - Misura: `python3 -m pytest -q scripts/tests/test_35_per_nome.py`, Mancano 250 nomi: Supplementals 105, Forgotten Realms 69, Eberron 52, adventures 12, Core 11, Dragonlance 1. Conti del 21/12 (`plans/esperimenti/r292-oltre-srd-nomi/misura.toml`), non rimisurati il 30/12.
  - Fatto il 31/12: conto rimisurato prima del lotto, 250 nomi mancanti su 760; dopo, 0 mancanti. 518 hanno il nome confermato e 242 restano da confermare. In `classi_nomi.toml` 248 classi: 8 confermate da due fonti, 240 dal solo sito, 39 senza numeri. Dado vita, BAB, tiri salvezza e punti abilità che vengono dal solo sito non entrano nei conti: i verificatori li danno come non verificabili, col motivo.
  - Criteri:
    - [x] il conto è rimisurato prima del lotto e il numero va nella PR · `python3 -m pytest -q scripts/tests/test_35_per_nome.py`
    - [x] il divario del tipo e del gruppo cala e il lettore trova i nomi nuovi · `python3 -m pytest -q scripts/tests/test_oltre_srd_classi.py`

- [ ] **R-404** Oltre l'SRD, per nome: i talenti dei Forgotten Realms e di Dragonlance
  - Padre: R-329 · Canale: unstable · Resp: `regolista` con `integratore-dm`, poi `autore-documenti` · Dip: R-292 · Dal: 2026-12-30 · Fonte: richiesta di Jfs del 30/12 (colmare le regole a poco a poco, per difficoltà crescente), ADR-0204 · Budget: 20 · Milestone: v1.7.0
  - Chiusura: difficoltà 4, per la v1.7.0. Entrano i soli nomi mancanti, con numeri solo dove una fonte consultabile li scrive, mai il testo. Un lotto per i due gruppi, che sono piccoli. Il lettore è quello che già legge la lista 3.5 del tipo.
  - Misura: `python3 -m pytest -q scripts/tests/test_35_per_nome.py`, Mancano 59 nomi: Forgotten Realms 58, Dragonlance 1. Conti del 21/12 (`plans/esperimenti/r292-oltre-srd-nomi/misura.toml`), non rimisurati il 30/12.
  - Fatto il 1/1: conto rimisurato prima del lotto, 59 nomi mancanti (Forgotten Realms 58, Dragonlance 1); dopo, 0. In `talenti_nomi.toml` 59 talenti: 23 confermati da due fonti, 36 dal solo sito. Un requisito che viene dal solo sito non fa violazione; quelli che i dati PCGen scrivono uguali (`confermati_pcgen`) sì.
  - Criteri:
    - [x] il conto è rimisurato prima del lotto e il numero va nella PR · `python3 -m pytest -q scripts/tests/test_35_per_nome.py`
    - [x] il divario del tipo e del gruppo cala e il lettore trova i nomi nuovi · `python3 -m pytest -q scripts/tests/test_oltre_srd_talenti_fr_dl.py`

- [ ] **R-405** Oltre l'SRD, per nome: i talenti di Eberron
  - Padre: R-329 · Canale: unstable · Resp: `regolista` con `integratore-dm`, poi `autore-documenti` · Dip: R-292 · Dal: 2026-12-30 · Fonte: richiesta di Jfs del 30/12 (colmare le regole a poco a poco, per difficoltà crescente), ADR-0204 · Budget: 30 · Milestone: v1.8.0
  - Chiusura: difficoltà 4, per la v1.8.0. Entrano i soli nomi mancanti, con numeri solo dove una fonte consultabile li scrive, mai il testo. Un lotto per il solo Eberron. Il lettore è quello che già legge la lista 3.5 del tipo.
  - Misura: `python3 -m pytest -q scripts/tests/test_35_per_nome.py`, Mancano 235 nomi. Conti del 21/12 (`plans/esperimenti/r292-oltre-srd-nomi/misura.toml`), non rimisurati il 30/12.
  - Fatto il 1/1: conto rimisurato prima del lotto, 235 nomi di Eberron mancanti su 356; dopo, 0 (220 confermati, 136 da confermare). In `talenti_nomi.toml` 233 righe nuove: 97 confermate da due fonti, 136 dal solo sito. Un requisito del solo sito non fa violazione; quelli che i dati PCGen scrivono uguali (`confermati_pcgen`) sì.
  - Criteri:
    - [x] il conto è rimisurato prima del lotto e il numero va nella PR · `python3 -m pytest -q scripts/tests/test_35_per_nome.py`
    - [x] il divario del tipo e del gruppo cala e il lettore trova i nomi nuovi · `python3 -m pytest -q scripts/tests/test_oltre_srd_talenti_eberron.py`

- [ ] **R-406** Oltre l'SRD, per nome: i talenti dei Supplementals
  - Padre: R-329 · Canale: unstable · Resp: `regolista` con `integratore-dm`, poi `autore-documenti` · Dip: R-292 · Dal: 2026-12-30 · Fonte: richiesta di Jfs del 30/12 (colmare le regole a poco a poco, per difficoltà crescente), ADR-0204 · Budget: 40 · Milestone: v1.8.0
  - Chiusura: difficoltà 4, per la v1.8.0. Entrano i soli nomi mancanti, con numeri solo dove una fonte consultabile li scrive, mai il testo. Unearthed Arcana entra al più per nome. Il lettore è quello che già legge la lista 3.5 del tipo.
  - Misura: `python3 -m pytest -q scripts/tests/test_35_per_nome.py`, Mancano 282 nomi. Conti del 21/12 (`plans/esperimenti/r292-oltre-srd-nomi/misura.toml`), non rimisurati il 30/12.
  - Fatto il 1/1: conto rimisurato prima del lotto, 280 nomi dei Supplementals mancanti su 1.982; dopo, 0 (1.766 confermati, 216 da confermare). In `talenti_nomi.toml` 280 righe nuove, 216 dal solo sito; 57 sono di Unearthed Arcana, entrato per solo nome (`solo_nome`).
  - Criteri:
    - [x] il conto è rimisurato prima del lotto e il numero va nella PR · `python3 -m pytest -q scripts/tests/test_35_per_nome.py`
    - [x] il divario del tipo e del gruppo cala e il lettore trova i nomi nuovi · `python3 -m pytest -q scripts/tests/test_oltre_srd_talenti_supplementals.py`

- [ ] **R-407** Il mitico di PF1e oltre gli incantesimi: capacità dei cammini e oggetti mitici, per nome
  - Padre: R-292 · Canale: unstable · Resp: `regolista` con `integratore-dm`, poi `autore-documenti` · Dip: R-292 · Dal: 2026-12-30 · Fonte: richiesta di Jfs del 30/12; PRD PF1e, Mythic Adventures (`book-ma.db`, OGL) · Budget: 30 · Milestone: v1.5.0
  - Chiusura: difficoltà 2. Le capacità dei cammini e quelle universali entrano con nome, cammino e tier, gli oggetti mitici con nome e i numeri scritti. I bonus scritti dentro la prosa restano un limite.
  - Misura: `python3 scripts/dm.py regola mitico --sistema pf1e`. Il 30/12 il lettore dà solo gli incantesimi; la fonte ha 511 voci di tipo «ability» (non tutte di cammino) e 104 oggetti, di cui 2 già nominati nei dati. Il conto per cammino va nella PR.
  - Fatto il 1/1: 339 capacità (di base 10, universali 29, Archmage 47, Champion 51, Guardian 49, Hierophant 46, Marshal 54, Trickster 53) e 104 oggetti mitici in `mitico_cammini.toml`, generati da `estrai_mitico_cammini.py` dal PRD. I bonus scritti dentro la prosa non si estraggono.
  - Criteri:
    - [x] capacità dei cammini e oggetti mitici sono nei dati e il lettore li mostra · `python3 -m pytest -q scripts/tests/test_mitico_cammini_pf1e.py`

- [ ] **R-408** Le varianti di classe di Unearthed Arcana come opzioni spente, nomi e numeri
  - Padre: R-292 · Canale: unstable · Resp: `regolista` con `integratore-dm`, poi `autore-documenti` · Dip: R-292 · Dal: 2026-12-30 · Fonte: scelta di Jfs del 12/11 (varianti di Unearthed Arcana come opzioni spente); richiesta di Jfs del 30/12; dati PCGen 3.5, clone in sola lettura, solo nomi e numeri (`plans/esperimenti/r292-pcgen-conti/`) · Budget: 40 · Milestone: v1.8.0
  - Chiusura: difficoltà 4. Le varianti che PCGen trascrive entrano spente, con il manuale, e un lettore le mostra; quelle che la fonte non ha restano un limite dichiarato. Le classi di Unearthed Arcana già in `classi_manuali.toml` non si duplicano.
  - Misura: `python3 scripts/sistemi.py --check`. Il 30/12 nessuna capacità copre le varianti di classe 3.5; il primo passo conta quante ne ha PCGen e il conto va nella PR.
  - Fatto il 1/1: 58 varianti di classe da PCGen in `varianti_ua.toml`, tutte spente, con classe, pagina e privilegi sostituiti e concessi; `dm.py regola varianti-classe` le mostra (prima nessuna). Le varianti che sono classi intere restano in `classi_manuali` e `classi_nomi`; le formule dei bonus non si estraggono.
  - Criteri:
    - [x] le varianti sono nei dati, spente, e il lettore le mostra · `python3 -m pytest -q scripts/tests/test_varianti_ua.py`

- [ ] **R-434** Errata e FAQ ufficiali di 3.5 e PF1e: elenco, confronto coi dati, schede che cambiano
  - Padre: R-292 · Canale: unstable · Resp: `regolista`, poi `autore-documenti` · Dip: R-292 · Dal: 2026-12-30 · Fonte: domanda di Jfs del 30/12 (errata e FAQ nelle regole), ADR-0206 · Budget: 40 · Milestone: v1.3.0
  - Chiusura: difficoltà 3. Un elenco delle errata e delle FAQ ufficiali raggiungibili, per libro, con data e indirizzo; il confronto con i dati dei due plugin; l'elenco delle schede che cambiano, prima di toccarle. Le correzioni sono lotti successivi. Fonti fornite da Jfs il 30/12, fuori dal repo in `/mnt/project-files/errata-faq-2026-12-30/`: Main FAQ 3.5 del 30/6/2008 (fonte per la colonna FAQ; p. 48 lancia in sella, p. 73 carica in sella, p. 108 zombie), FAQ 3.0 (solo contesto), errata corrige italiana non ufficiale (solo traduzione), raccolta ufficiale delle errata (`3ECollectedErrata.zip`, 53 PDF). Fatto fra il 30 e il 31/12 in locale: errata 3.5 confrontate (tre manuali base e supplementi), 16 righe di correzione in `sistemi/dnd35/errata.toml`, applicate da `scripts/errata_srd.py`; restano le errata PF1e, il dominio Ocean e Dimensional Lock (ADR-0206). Caso di prova: combattere in sella, lancia da cavaliere e carica (FAQ Paizo del 27/3/2014, paizo.com/threads/rzs2qu2f).
  - Misura: `python3 scripts/sistemi.py --check`. Il 30/12 nessuna fonte di errata è dichiarata; su 9 voci a campione ne mancano 6 (ADR-0206). Dopo: conto delle voci confrontate e di quelle mancanti, nella PR.
  - Criteri:
    - [ ] l'elenco delle errata raggiungibili è nel repo, con ciò che non si raggiunge · `python3 -m pytest -q scripts/tests/test_errata_elenco.py`
    - [ ] il confronto coi dati dà voci e schede toccate, col caso di prova della sella · `python3 -m pytest -q scripts/tests/test_errata_confronto.py`

- [ ] **R-435** Nomi italiani 3.5 dei mostri e delle classi di prestigio: abbinamento all'SRD, solo nomi e riferimento
  - Padre: R-292 · Canale: unstable · Resp: `regolista`, poi `autore-documenti` · Dip: R-292 · Dal: 2026-12-30 · Fonte: elenchi italiani caricati da Jfs il 30/12 · Budget: 15 · Milestone: v1.3.0
  - Chiusura: difficoltà 2, dopo R-434. I nomi di `Scheda_Mostri.pdf` (fuori dal repo, `/mnt/project-files/nomi-italiani-35-2026-12-30/`) si abbinano alle creature dell'SRD per GS, tipo e taglia; i casi non univoci restano fuori. L'univocità non prova che la creatura sia la stessa (l'elenco è di un appassionato, del 2004, con voci 3.0): ogni coppia si controlla sul nome prima di entrare in `lessico_it_35.tsv`. Il lato inglese è `Monsters-byName` di Crystal Keep (2006-2007, fuori dal repo, `/mnt/project-files/indici-crystal-keep-2026-12-30/`), che copre anche i manuali fuori SRD; gli altri indici sono un secondo riscontro per talenti, classi, invocazioni ed equipaggiamento, mai fonte primaria. Poi si elencano le classi di prestigio di `Guida_Classi_di_Prestigio.pdf` che mancano. Nel repo entrano nomi, manuale e pagina, mai testo.
  - Misura: `grep -c -i mostr scripts/lessico_it_35.tsv`. Prova del 30/12: 454 righe del Manuale dei Mostri lette, 117 terne GS, tipo e taglia univoche da entrambe le parti. Contro Crystal Keep: 126 terne univoche su 466 righe del Manuale dei Mostri. Ricontrollo del 30/12: i talenti di quell'indice sono già in `scripts/talenti_manuali_35.tsv`, che lo dichiara fra le fonti; le 179 voci d'indice non ritrovate includono titoli di sezione e spezzoni, e per le classi di prestigio (74 su 213) lo stesso: nessuna mancanza è dimostrata. `invocazioni.toml` tiene solo le progressioni per livello, non i nomi delle invocazioni (47 nomi del warlock su 52 non compaiono nei dati). Equipaggiamento non misurato.
  - Lotto, partito dopo la 1.2.0: dentro ogni gruppo GS, tipo e taglia, abbinamento dei mostri per traduzione del nome, con revisione a mano di ogni coppia. Fatto il 31/12: mostri nel lessico da 31 a 91; restano fuori 3 coppie dubbie e 48 gruppi non univoci. Classi di prestigio: le 15 dell'SRD hanno già il nome, nessuna mancanza dimostrata (195 candidate della Guida senza abbinamento inglese).
  - Criteri:
    - [x] le coppie entrate nel lessico sono univoche, controllate sul nome e con la fonte · `python3 -m pytest -q scripts/tests/test_nomi_mostri_it.py`
    - [ ] l'elenco delle classi di prestigio mancanti è nella PR · `non verificabile: è un elenco da leggere`

- [x] **R-421** La tabella dei GS dei mostri e dei draghi in `monsters.md` si genera dai dati dell'SRD
  - Padre: R-292 · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: — · Dal: 2026-12-30 · Fonte: GS scritti a mano sbagliati nella skill `dnd-35-srd` (balor 15 invece di 20, gigante delle colline 6 invece di 7) · Budget: 10 · Milestone: v1.3.0 · Visto: #1176 · a9552c6e · 2026-12-31 · azione piano
  - Chiusura: le sezioni dei GS in `skills/dnd-35-srd/references/monsters.md` sono scritte da `scripts/build_tabella_gs.py` da `creature_base*.toml`; un controllo in CI boccia la tabella quando non coincide più coi dati; le colonne dei draghi prese da fonte ignota non ci sono più.
  - Misura: `python3 scripts/build_tabella_gs.py --check`.
  - Criteri:
    - [x] la tabella coincide coi dati · `python3 scripts/build_tabella_gs.py --check`
    - [x] il generatore ha i suoi test · `python3 -m pytest -q scripts/tests/test_tabella_gs.py`

- [ ] **R-299** Standard di pipeline per ogni mappa e ogni immagine: un plugin di dm.py con manifest dichiarativo, un lanciatore generico per Kaggle e la guida per rifarla in locale
  - Padre: B · Canale: unstable · Resp: `integratore-dm` con `cartografo` e `art-director`, poi `autore-documenti` · Dip: R-235 · Dal: 2026-12-21 · Fonte: Jfs 21/12 06:29 (cmsg_019sykApdKEBBe8D8NJyiFEGQmNnqDiCdyJyJDzDQYso6t, «questo vale per ogni mappa creata e per ogni immagine generata anche utilizzando kaggle») e 07:09 (sì: plugin che estendono le API di dm.py, secondo le buone pratiche della community) · Budget: 80 · Thread: Valutare pipeline ibride per impaginazione e mappe · Milestone: v1.6.0
  - Chiusura: lo schema che R-288 ha provato sulla Stanza della Corona (PR #943, `dm.py mappa-dipinta`, guida GUIDA-MAPPA-DIPINTA della stessa PR) diventa un plugin del motore, registrato dalla porta di R-235 (`dmcore/esecutore.py`, busta JSON con versione) con un manifest dichiarativo: nome, versione, azioni, schema dei parametri, canale, licenze dei pesi. Aggiungere un plugin aggiunge le sue azioni all'API di dm.py senza toccare il nucleo (stesso schema di ADR-0111 per i sistemi di gioco e di ADR-0181 per le interfacce). Il lanciatore Kaggle è generico, non per mappa: kernel e parametri in un JSON con sha256, registro dei lanci in `/mnt/project-files/consumi/kaggle-attesa.jsonl` e regola di una richiesta ogni 4 ore per tutto il progetto, uguali per mappe, immagini di R-050 e ogni altro filone. Una guida dice come rifare la stessa pipeline in locale o su motori simili (stessi parametri, stesso JSON, passi sulla CPU dichiarati come post-elaborazione). Dipende anche da R-288, che oggi sta solo nel ramo della #943: la dipendenza si aggiunge al merge di quella PR, perché il controllo del piano rifiuta un nodo che non esiste su main.
  - Misura: `non verificabile: la misura si scrive con la seconda mappa`; il confronto è con le sei metriche contro gli AP della Stanza della Corona e il gate sugli oggetti (RICERCA di R-288, §17 e §21), e per le immagini di R-050 con parametri, semi e sha256 nello stesso formato.
  - Criteri:
    - [ ] a. il plugin si registra dalla porta di R-235 con il suo manifest e l'esecutore rifiuta un manifest senza versione, schema o licenza dei pesi · `non verificabile: parte dopo il merge di R-235`
    - [ ] b. un secondo plugin di prova si aggiunge senza modificare il nucleo e le sue azioni compaiono in `dm.py` e nel manifest degli strumenti · `non verificabile: parte dopo il merge di R-235`
    - [ ] c. il lanciatore Kaggle generico rispetta la regola delle 4 ore leggendo il registro dei lanci e non spinge nulla senza `--lancia` · `non verificabile: parte dopo il merge di R-235`
    - [ ] d. `dm.py mappa-dipinta` rifà la pipeline su una seconda mappa ARC con il suo contratto JSON (pianta, Canny incorporato e chiavi d'area ricavati senza mani) · `non verificabile: parte dopo il merge della #943`
    - [ ] e. le immagini generate di R-050 e di ogni altro filone scrivono parametri, semi, sha256 e passi di post-elaborazione in un JSON dello stesso schema e passano dal lanciatore · `non verificabile: parte dopo il merge della #943 e di R-235`
    - [ ] f. la guida per rifare la pipeline in locale esiste e un lettore a freddo la segue fino a una mappa · `non verificabile: la prova la fa un lettore a freddo dopo la guida`
    - [ ] g. nessuna mappa dipinta e nessuna immagine esce dal repo senza `PROVENIENZA.txt` e senza il gate d'uscita di `rumblingstone-edizione` · `non verificabile: il gate lo passa chi consegna, con l'ok di Jfs`

- [ ] **R-445** Legenda della MAPPA 5 allineata al testo
  - Padre: E · Canale: unstable · Resp: `cartografo`, poi `custode-canone` e `regolista` · Dip: — · Dal: 2026-12-31 · Fonte: lettore di DEF-3 e coordinatore, 31/12 · Budget: 8 · Milestone: v1.6.0
  - Chiusura: legenda, rotte e titolo della MAPPA 5 dicono ciò che dicono DEF-3, il Bestiario e le decisioni del DM; lo schieramento e il testo dicono la stessa distanza dall'altare.
  - Misura: `non verificabile: confronto a mano fra legenda, DEF-3 e canone`; DEF-3 non è ancora su main. Sulla griglia la prima fila sta a 12 m dall'altare, il canone del 30/10 dice 30.
  - Criteri:
    - [x] a. il titolo della mappa non ha più «REVISED» · `! grep -q "MAPPA 5 REVISED" "08_La Battaglia Di Hammerfist/Mappe/Hammerfist-L3-REVISED-Ultra-Clear.md"`
    - [x] b. il sergente dà +1 di morale entro 3 m, come nel Bestiario · `! grep -rq "Sergente fornisce +1 att" "08_La Battaglia Di Hammerfist"`
    - [ ] c. il DM sceglie la distanza dello schieramento e il testo la segue · `non verificabile: la scelta è di Jfs`

- [ ] **R-440** Ogni immagine e ogni mappa nuova parte da una base approvata: registro unico, prove e controllo
  - Padre: B · Canale: unstable · Resp: `art-director` con `cartografo`, poi `autore-documenti` · Dip: R-299 · Dal: 2026-12-31 · Fonte: Jfs 31/12 12:10 e 12:11 UTC (cmsg_019sykApdKEBBe8D8NJyiFEGF3zw77MZPzmNVa6aBF2xJ9, cmsg_019sykApdKEBBe8D8NJyiFEG4oza6GVGkLLXNup7wiHAyb) · Budget: 20 · Milestone: v1.6.0
  - Chiusura: `docs/reference/basi-approvate.toml` è il solo registro delle basi, una di riferimento per categoria; GUIDA-IMMAGINI §9 dà procedura e prove; `scripts/basi_approvate.py --check` blocca in CI un'immagine o una mappa nuova senza `base: <id>` né `senza base: <motivo>`; il plugin di R-299 legge il registro. Decisione in ADR-0207 (proposta).
  - Misura: `non verificabile: conteggio del 31/12 sul registro`, 23 voci e 10 categorie con un riferimento; mancano ritratto a figura intera, veduta di giorno, tattica di notte, territorio o città.
  - Criteri:
    - [x] a. il registro si legge e nessuna categoria ha due riferimenti · `python3 -c "import tomllib,collections; d=tomllib.load(open('docs/reference/basi-approvate.toml','rb')); c=collections.Counter(b['categoria'] for b in d['base'] if b['stato']=='riferimento'); assert c and max(c.values())==1"`
    - [ ] b. Jfs conferma il foglio delle candidate e `conferma_foglio` lo registra con l'id del messaggio · `non verificabile: la conferma è di Jfs`
    - [ ] c. il controllo esiste, con un test che lo vede fallire su una riga di PROVENIENZA senza base né motivo, su due riferimenti nella stessa categoria e su uno sha256 che non torna; le righe precedenti al nodo stanno in un elenco di esenzione chiuso · `non verificabile: lo script e i suoi test si scrivono nel nodo`
    - [ ] d. il plugin di R-299 scrive nel suo JSON l'id della base o il motivo · `non verificabile: parte dopo R-299`
    - [ ] e. le due vedute a canone sono su main e le loro voci puntano a percorsi che esistono · `non verificabile: aspetta la PR del ramo claude/r396-vedute-canone`

- [ ] **R-288** Pipeline ibride per impaginazione e mappe: le prove che riducono la distanza dagli AP Paizo e Wizards
  - Padre: B · Canale: unstable · Resp: `impaginatore` con `cartografo` e `autore-documenti` · Dip: — · Dal: 2026-12-18 · Fonte: Jfs 18/12 06:29 («la community usa pipeline ibride per il layout e per le mappe: ha senso provarle?») e card risolte il 18/12 09:07-09:08 · Budget: 40 · Thread: Valutare pipeline ibride per impaginazione e mappe · Milestone: continuo
  - Chiusura: ogni prova scelta da Jfs ha il suo esito misurato in `plans/esperimenti/pipeline-ibride-layout-mappe-2026-12-18/RICERCA.md`: P1 embedding visivi (esito: scartata, 11 su 20 contro soglia 16), P2 varianti di struttura su un capitolo (S3 oggi 0% contro 54%, dopo il cieco di R-169 e d'accordo con R-225), P3 confronto coi modelli Typst della community, P4 hero map con ControlNet e gate di fedeltà dei muri. Una prova resta nel repo solo se batte main oltre lo spread e passa il voto cieco di Jfs.
  - Misura: `python3 scripts/misura_distanza_pagine.py --volume --manifest "07_il Portale Della Forgia Eterna/homebrew/sessione-notte-e-alba/ARC07-NOTTE-E-ALBA-BOOKLET.manifest.json"` dà la partenza del 18/12 (S3 0%, S1 2/8, S4 0/4); per P4 la fedeltà dei muri (IoU) e il voto cieco, da scrivere.
  - Criteri:
    - [x] P1 provata sulle 20 coppie e scartata con l'esito scritto · `grep -q "Esito di P1" plans/esperimenti/pipeline-ibride-layout-mappe-2026-12-18/RICERCA.md`
    - [ ] P2: le varianti di un capitolo alzano S3 oltre lo spread con 0 schede spezzate · `non verificabile: parte dopo il voto cieco di Jfs sul fascicolo di R-169`
    - [x] P3: il confronto coi modelli Typst ha le licenze lette alla fonte e l'esito scritto · `grep -q "Esito di P3" plans/esperimenti/pipeline-ibride-layout-mappe-2026-12-18/RICERCA.md`
    - [x] P4: una hero map provata su Kaggle, con l'esito scritto (gate dei muri fallito, voto di Jfs del 18/12: preferisce la dipinta) · `grep -q "Esito di P4" plans/esperimenti/pipeline-ibride-layout-mappe-2026-12-18/RICERCA.md`

- [ ] **R-332** Mappe staccabili senza etichette per le miniature: una selezione dei combattimenti importanti, a scala di gioco, quando la struttura del volume è completa
  - Padre: B · Canale: unstable · Resp: `cartografo` con `impaginatore`, poi `autore-documenti` · Dip: R-299 · Dal: 2026-12-22 · Fonte: Jfs 22/12 07:16 (cmsg_019sykApdKEBBe8D8NJyiFEGHuPSNuTDNPmZo8Fx8BweDU, «opzionale, quando la struttura del booklet e dell'AP è davvero completa e al livello professionale») e coordinatore · Budget: 30 · Thread: Valutare pipeline ibride per impaginazione e mappe · Milestone: v1.6.0
  - Chiusura: nel volume d'arco una selezione delle mappe degli incontri importanti esce anche come pagine staccabili, come le mappe per le miniature in fondo a Red Hand of Doom e agli AP di D&D 5: scala di gioco (quadretto da 1,5 m che corrisponde a 25 mm), nessuna etichetta su stanze e mostri (le chiavi d'area restano sulle mappe del testo e dell'appendice), ogni mappa, o la sola area dello scontro, su uno o più fogli A4 affiancati, con margini di taglio e riferimenti di giunzione. Le pagine vanno ai giocatori: non mostrano porte segrete né trappole (D9, versione `@vista giocatori`; oggi `collaudo_mappe.py` segnala solo gli elementi `solo_master`, cioè la porta segreta) e nemmeno nemici nascosti o segnalini dei nemici. La selezione si sceglie con una misura e non a vista (incontri a GS alto, mappe già dipinte con lo standard di R-299). È opzionale e parte solo quando il volume passa il suo standard di struttura (S1-S5, `misura_distanza_pagine.py --volume`) e la prova P2 di R-288 (mini-mappa e chiavi d'area nella scena) è chiusa. Le mappe dipinte non escono dal repo senza il gate di `rumblingstone-edizione` (R-299, criterio g).
  - Misura: `non verificabile: la misura si scrive con la prima mappa staccabile`; il confronto è con la scala e i margini delle mappe staccabili di Red Hand of Doom, misurate in `/mnt` e mai nel repo.
  - Criteri:
    - [ ] a. il volume d'arco 07 ha le pagine staccabili senza etichette per gli incontri scelti, a scala di gioco, e la stampa misurata non peggiora S1-S5 · `non verificabile: parte dopo R-299 e la prova P2 di R-288`
    - [ ] b. un controllo conta che le pagine staccabili non portino chiavi d'area, nomi di mostri, porte segrete, trappole (D9), nemici nascosti o segnalini dei nemici, e che il quadretto da 1,5 m stampi a 25 mm · `non verificabile: il controllo si scrive con la prima pagina`
    - [ ] c. Jfs rivede la selezione e le pagine · `non verificabile: la rilettura sta a Jfs`


- [ ] **R-290** Il fregio è una linguetta lunga con le parti del capitolo e un nastro nel piede, a destra e a sinistra
  - Padre: B · Canale: testing · Resp: `impaginatore` con `autore-documenti` · Dip: R-287 · Dal: 2026-12-18 · Fonte: Jfs 18/12 (fregio «come quello dei Paizo», «se ci riesce l'intestazione in testa alla pagina non serve più») e 19/12 (card e voce: «meglio quello con la linguetta lunga» a destra e a sinistra, con idee da Trono Cremisi e dal manuale Stirpi) · Budget: 10 · Milestone: v1.5.0
  - Chiusura: `fregio=lunga`, ora il default, disegna nel tema una linguetta di 22,5 pt e il 62 % dell'altezza, a 5 mm dal bordo esterno e dall'alto, specchiata fra pagine destre e sinistre: in alto il numero del capitolo in un medaglione, sotto il titolo del volume ruotato (7 pt, accorciato con «…»), in fondo un quadratino numerato per ogni sottocapitolo di livello 2, il corrente in negativo, a finestra mobile oltre 12; colore per capitolo (cinque). In basso un nastro nel piede col sottocapitolo corrente (o il capitolo) e il numero di pagina in un badge sul lato esterno. La testatina non c'è e il margine alto è 1,9 cm in A4 (2,1 senza fregio); l'A5 non ha il fregio. Restano `destra`, `entrambe` (le tre righe) e `nessuno`; `export_booklet_typst.py --fregio` li sceglie. Decisione in ADR-0189. Dichiarato: i numeri dei quadratini contano le parti del capitolo e non sono i § del testo; i sottotitoli lunghi si accorciano con «…» nel nastro.
  - Misura: sul volume ARC07 320 pagine contro 322 di main con `fregio=nessuno`; `python3 scripts/misura_fregio.py VOLUME.pdf --base MAIN.pdf --check` dà testo uguale a main, 0 righe perse, 0 pagine con qualcosa sotto la linguetta, 2,3 pt dal testo, 5 mm dal bordo, 5 colori (misura rifatta il 20/12 sul tema finale); `python3 -m pytest -q scripts/tests/test_misura_fregio.py scripts/tests/test_booklets.py scripts/tests/test_tabella_colonna.py` passa (102 prove); `python3 scripts/misura_stampa.py --tutti --check` sui 22 booklet: esce 0, nessuno dei 22 sopra i tetti (corsa del 20/12 con il tema a linguetta lunga). Non misurato: A5.
  - Criteri:
    - [ ] la linguetta è su destre e sinistre, ha un quadratino per parte del capitolo e il nastro porta il numero di pagina e il sottocapitolo · `python3 -m pytest -q scripts/tests/test_misura_fregio.py -k Lungo`
    - [ ] il corpo comincia più in alto che con `fregio=nessuno` e il sottocapitolo non passa al capitolo dopo (varianti a tre righe) · `python3 -m pytest -q scripts/tests/test_misura_fregio.py -k Compilato`
    - [ ] il testo del volume non cambia e la linguetta non tocca il testo · `python3 scripts/misura_fregio.py VOLUME.pdf --base MAIN.pdf --check` (richiede il PDF: non in CI, vale come misura a mano)
    - [ ] nessun booklet supera i tetti di stampa, e nessun testo del fregio è sotto 7 pt · `python3 scripts/misura_stampa.py --tutti --check`
    - [ ] Jfs rivede le pagine (destra e sinistra, prima pagina di capitolo, capitolo con più di 12 parti, sottocapitolo lungo nel nastro, tabella a tutta pagina) e il voto cieco dice se il fregio aiuta a ritrovarsi · `non verificabile: la rilettura e il voto stanno a Jfs e al DM`
- [ ] **R-345** Nei booklet le tabelle dentro le citazioni si impaginano come tabelle, e la testata non resta sola in fondo alla colonna
  - Padre: B · Canale: testing · Resp: `impaginatore` · Dip: — · Dal: 2026-12-22 · Fonte: Jfs 2026-12-18 e 19 (tabelle dei booklet contro gli AP) e controllo del 22/12 sui PDF dei 23 manifest · Budget: 10 · Milestone: v1.5.0
  - Chiusura: `export_booklet_typst.py` passa da `md_to_typ` le righe di tabella dentro una citazione (resta il riquadro, la tabella è di colonna); il tema ripete la testata (`table.header(repeat: true)`), così Typst non la lascia senza righe. Resta una tabella con le barre in PALIO-BOOKLET, spezzata nel sorgente di `09_` e non in una citazione.
  - Misura: sui PDF costruiti dai manifest, sopra il tema con la linguetta lunga: pagine con la testata sola 37 → 0, pagine con le barre `|` a vista 5 → 1, pagine totali 1446 invariate; `python3 -m pytest -q scripts/tests/test_tabelle_citazione.py` e `python3 scripts/misura_stampa.py --tutti --check`.
  - Criteri:
    - [ ] la tabella dentro una citazione diventa una tabella nel riquadro · `python3 -m pytest -q scripts/tests/test_tabelle_citazione.py`
    - [ ] nessun booklet supera i tetti di stampa · `python3 scripts/misura_stampa.py --tutti --check`
    - [ ] Jfs rivede le pagine con le tabelle · `non verificabile: la rilettura sta a Jfs`

- [ ] **R-335** I booklet hanno il piè di pagina scelto da Jfs: targa col numero, filo d'oro, booklet a sinistra e capitolo a destra, una tinta per capitolo
  - Padre: B · Canale: testing · Resp: `impaginatore` · Dip: R-345 · Dal: 2026-12-22 · Fonte: scelte di Jfs del 22/12 sulle prove (variante C, targa antica, bandella col filo d'oro) · Budget: 10 · Milestone: v1.5.0
  - Chiusura: `fregio=piede` è il default del tema (ADR-0197): linguetta solo sulle destre, numero nella colonna del fregio, una tinta per capitolo su linguetta, bandella e targa; `misura_stampa` esige il piè (`pagine_senza_pie`, tetto 0).
  - Misura: `python3 scripts/misura_stampa.py --tutti --check`; sui 22 manifest il piè c'è dalla pagina 2, tranne le carte da tavolo e le schede PG del Drappo, che hanno un modello proprio; contrasto del testo sulla tinta almeno 7,09:1. In bianco e nero le tinte non si distinguono.
  - Criteri:
    - [ ] il numero sta nella targa e il piè si riconosce · `python3 -m pytest -q scripts/tests/test_misura_fregio.py`
    - [ ] nessun booklet senza piè o sopra i tetti di stampa · `python3 scripts/misura_stampa.py --tutti --check`
    - [ ] Jfs rivede le pagine stampate · `non verificabile: la rilettura sta a Jfs`

- [ ] **R-350** Nei booklet un titolo non resta in fondo alla colonna senza il suo contenuto
  - Padre: B · Canale: testing · Resp: `impaginatore` · Dip: R-335 · Dal: 2026-12-22 · Fonte: Jfs 2026-12-22 sulla prova completa del booklet di Terros · Budget: 10 · Milestone: v1.5.0
  - Chiusura: il `show heading` del tema ridà al titolo un blocco `sticky`; segnalibri e rimandi restano quelli di prima.
  - Misura: `python3 -m pytest -q scripts/tests/test_titoli_in_colonna.py`; sui 22 manifest col piè su tutti i titoli spariscono il rientro di prima riga e quello del primo paragrafo sotto; contro main bd8a4e9d i titoli in fondo colonna vanno da 95 a 8, le pagine da 1440 a 1435, con segnalibri identici.
  - Limite dichiarato: 7 titoli restano sotto la propria tabella o mappa salita in cima alla pagina (volume d'arco 07, pp. 96, 99 e 302; serata Resurrezione p. 35; sessione Terros p. 47; Palio p. 42; abbazia p. 7); l'ottavo è la pagina divisoria «Appendice: le mappe». Mandare il float in fondo pagina li curava ma sbagliava 7 numeri dell'indice dell'abbazia.
  - Seguito possibile: una direttiva nei sorgenti per i soli 7 casi. Non provata, non in questo nodo.
  - Criteri:
    - [x] il titolo ha sotto il suo testo nella stessa colonna e il segnalibro punta alla sua pagina · `python3 -m pytest -q scripts/tests/test_titoli_in_colonna.py`
    - [x] un numero lungo nel medaglione di un titolo («0-bis») sta su una riga · `python3 -m pytest -q scripts/tests/test_medaglione.py`
    - [x] nessun booklet supera i tetti di stampa · `python3 scripts/misura_stampa.py --tutti --check`
    - [ ] Jfs rivede le pagine · `non verificabile: la rilettura sta a Jfs`

- [x] **R-353** Le regole 3.5 sulle scale stanno nel riferimento di combattimento della skill SRD
  - Padre: D · Resp: `regolista`, poi `autore-documenti` · Dip: — · Dal: 2026-12-23 · Fonte: SRD 3.5, d20srd.org/srd/dungeons.htm, «Stairs» · Budget: 5 · Milestone: continuo · Visto: #1065 · ea856259 · 2026-12-23 · azione piano
  - Chiusura: `skills/dnd-35-srd/references/combat.md` ha la sezione «Stairs» (scale dolci, ripide e a chiocciola) con la fonte.
  - Misura: intestazioni «### Stairs» nel file, da 0 su f164df0bd a 1: `grep -c "^### Stairs" skills/dnd-35-srd/references/combat.md`. Il testo è stato confrontato con la pagina SRD il 2026-12-23.
  - Limiti: la tabella «Movement and Terrain» dello stesso file non cita fonti. Le righe «Steep slope/rubble» (2 quadretti) e «Dense undergrowth» (4 quadretti) non sono nella pagina Dungeons; stanno in d20srd.org/srd/wilderness.htm con condizioni che la tabella non dice (il pendio ripido costa solo in salita, per le macerie vale «dense rubble», il sottobosco da 4 l'SRD lo chiama «heavy»). Non corrette in questo nodo. `scripts/fase1.py` esce con `NotImplementedError` se riceve un percorso assoluto: annotato, non corretto.
  - Criteri:
    - [x] la sezione è nel file · `grep -q "^### Stairs" skills/dnd-35-srd/references/combat.md`
    - [x] la sezione dice la sua fonte · `grep -q "d20srd.org/srd/dungeons.htm" skills/dnd-35-srd/references/combat.md`
    - [x] la skill resta valida · `python3 scripts/validate_skills.py`

- [ ] **R-352** Un blocco fuori stampa (`storico`, `consegna`, `apparato`) chiuso male ferma la stampa con file e riga, invece di tagliare il PDF con i controlli verdi
  - Padre: B · Canale: testing · Resp: `sviluppatore` con `autore-documenti` · Dip: — · Dal: 2026-12-23 · Fonte: assegnazione del coordinatore dopo un PDF sceso da 55 a 21 pagine con i controlli verdi (MS-0576) · Budget: 10 · Milestone: v1.5.0
  - Chiusura: in `scripts/dmcore/testo.py` la regola dei blocchi a righe non scavalca una chiusura dello stesso nome e `difetti_blocchi` ferma le due catene di stampa e `validate_booklets`; le due forme ammesse stanno in `docs/how-to/GUIDA-BOOKLET-E-PDF.md` §4-bis. Si aprono a parte: gli HTML committati di ARC-07, già non allineati ai sorgenti; i blocchi nei sorgenti fuori dai manifest (`storico` mai chiuso in `Arco-Post-Hammerfist-P3-BATTAGLIA-FINALE-ARMATE-SYNC.md` riga 207 e in questo piano nel punto del 2026-11-25; `apparato` chiuso in modo ambiguo in `REVISIONE-ARC07-DEF-4-VIAGGIO-MILLE-ANNI-r1.md` righe 2971-2976; marche citate fra apici inversi in `plans/esperimenti/def4-giro4/def4-giro4-DM.md` riga 5, che il controllo non conta).
  - Misura: `python3 -m pytest -q scripts/tests/test_blocchi_non_chiusi.py` e `python3 scripts/validate_booklets.py` (22 manifest verdi, testo stampato invariato).
  - Criteri:
    - [x] un blocco non chiuso o chiuso in modo ambiguo è un errore con file e riga · `python3 -m pytest -q scripts/tests/test_blocchi_non_chiusi.py`
    - [x] i sorgenti dei booklet non hanno difetti di blocco · `python3 scripts/validate_booklets.py`

- [ ] **R-354** Nelle schede PG la linguetta del margine esterno non copre il testo
  - Padre: B · Canale: testing · Resp: `impaginatore` · Dip: R-335 · Dal: 2026-12-23 · Fonte: thread dei booklet, pagine 3 e 5 delle schede del Drappo (difetto già presente prima di R-335) · Budget: 2 · Milestone: v1.5.0
  - Chiusura: il margine esterno di `scheda-pg.typ` lascia il posto alla linguetta (1,4 cm) e le schede restano una pagina a testa.
  - Misura: `python3 -m pytest -q scripts/tests/test_schede_pg_linguetta.py`; sugli altri booklet la linguetta non copre testo (controllate le 22 stampe: solo il suo numero nel medaglione).
  - Criteri:
    - [x] nessuna riga di testo sotto la linguetta, 6 pagine · `python3 -m pytest -q scripts/tests/test_schede_pg_linguetta.py`
    - [x] le schede restano entro i tetti di stampa · `python3 scripts/misura_stampa.py 10-stand-alone/Il-Drappo-di-Tarsilia/homebrew/DRAPPO-SCHEDE-PG.manifest.json --check`
    - [ ] Jfs rivede le schede · `non verificabile: la rilettura sta a Jfs`

- [ ] **R-355** Nei booklet i titoli dentro un riquadro e quelli di quinto e sesto livello non si stampano coi «###»
  - Padre: B · Resp: `sviluppatore` · Dip: — · Dal: 2026-12-23 · Fonte: visto nel thread «Chiudere il piano standard stampa» su Terros p. 43 · Budget: 8 · Thread: Chiudere il piano standard stampa · Milestone: v1.6.0
  - Chiusura: `scripts/export_booklet_typst.py` riconosce i titoli fino a sei cancelletti, e dentro una citazione li stampa in neretto senza metterli in indice.
  - Misura: «##» nel testo dei PDF composti con `--all`, main 295b8929 contro il ramo: Notte e Alba 10 → 0, Serata Resurrezione 10 → 0, Terros 1 → 0, volume d'arco 11 → 0, Mille Anni 10 → 0, Drappo prop 14 → 0; pagine invariate. Elenchi citati, sui 22 manifest con `--all`: voci stampate in linea 103 → 0 (su 117; una voce ripetuta in più volumi conta ogni volta), pagine 1436 → 1437 (+1 nel volume d'arco, 321 → 322).
  - Limiti: un elenco annidato in una citazione esce a un solo livello; un numero diverso da 1 apre un elenco solo a inizio capoverso, come in CommonMark.
  - Criteri:
    - [x] la conversione ha i suoi test · `python3 -m pytest -q scripts/tests/test_titolo_nel_riquadro.py`

- [ ] **R-346** I simboli delle mappe si leggono: chi è chi, quanto è grande e da che parte si sale
  - Padre: B · Canale: unstable · Resp: `sviluppatore` con `cartografo`, poi `autore-documenti` · Dip: — · Dal: 2026-12-22 · Fonte: commenti di Jfs sulle immagini delle mappe del 22 e 23/12 · Budget: 80 · Thread: Chiudere RENDER-MAPPE e altri tre piani (cmsg_019sykApdKEBBe8D8NJyiFEGJwZUDzeiWbbBh7aQ4VG1Wc) · Milestone: v1.6.0
  - Chiusura: con `@stile simboli` una mappa disegna segnalini, taglie, scale, torrette, porte, soffi, quote a fasce e scritte di ADR-0201; senza, il suo SVG non cambia di un byte. Dei master la accendono per ora le quattro mappe dell'assedio approvate (2A, H3-1, 3Y, 3Z; PR #1109) e M7-B del cortile 372, in copia del DM e dei giocatori (MS-0616); le altre arrivano dopo il prima e dopo.
  - Misura: `python3 scripts/validate_maps.py` (73 SVG a pergamena, 36 a pianta, 149 da stampa allineate con il renderer nuovo) e le prove dei criteri.
  - Criteri:
    - [x] a. senza la direttiva il disegno è quello di prima · `python3 -m pytest -q scripts/tests/test_stile_opt_in.py`
    - [x] b. taglie, segni, scale, porte, soffi e scritte · `python3 -m pytest -q scripts/tests/test_simboli_mappe.py`
    - [x] c. segnalino dorato per pregenerati, Re e Madre Dagmar, nota per le Cantatrici · `python3 -m pytest -q scripts/tests/test_segni_eroi.py`
    - [x] f. rosa dei venti, NORD e SUD nel margine e tavole con legenda a parte · `python3 -m pytest -q scripts/tests/test_rosa_venti.py`
    - [x] g. congegni e scena sul terreno · `python3 -m pytest -q scripts/tests/test_direttive_congegno.py`
    - [ ] d. Jfs approva lo stile e le mappe di ARC-08 lo accendono · `non verificabile: la risposta sta nella chat`
    - [ ] e. la libreria di posa delle etichette è messa al banco (ADR-0192) · `non verificabile: banco non ancora scritto`
  Aperto (2026-12-24): sulla 3Z, passata allo stile, la freccia della diversione hobgoblin (L09) finisce sopra Dara come nella resa approvata e ha la sua `@deroga freccia/bloccata`; `collaudo_mappe.py` sul master di L3 dà 0 errori.
  Aperto (2026-12-25): la M7-B vera è dentro, con le copie approvate da Jfs il 24/12 e la discesa dal fianco ovest scelta il 25/12. La prosa di DEF-4 sulla discesa la corregge il thread dell'ARC-08.
  Aperto (2026-12-25): ripristinate le balestre della Torre Est sulla 2A e aggiunta la copia del DM della 3Z (MS-0631). `ARC08-DEF-2` mette veterani alla Torre Est, la 2A solo balestrieri: decide il DM.

- [ ] **R-377** La legenda delle mappe corrisponde al disegno, e un controllo lo pretende
  - Padre: B · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: — · Dal: 2026-12-25 · Fonte: definizione del coordinatore del 25/12, per le mappe di ARC-08 · Budget: 20 · Thread: Chiudere RENDER-MAPPE e altri tre piani (cmsg_019sykApdKEBBe8D8NJyiFEGJwZUDzeiWbbBh7aQ4VG1Wc) · Milestone: v1.6.0
  - Chiusura: `qualita_mappe.py` segnala simboli e ruoli senza voce, voci senza cella, coordinate fuori griglia e `@ruolo` senza pedina; `verifica_mappe.py` blocca le mappe nuove o modificate; le altre stanno in un elenco.
  - Misura: `python3 scripts/verifica_mappe.py`; il 25/12, su main 730377bb, 72 mappe: 3 falliscono (una voce senza cella ciascuna), 0 simboli senza voce, 0 coordinate fuori griglia, 0 ruoli senza pedina.
  - Criteri:
    - [x] a. i quattro rilievi mordono e tacciono · `python3 -m pytest -q scripts/tests/test_qualita_mappe.py`
    - [x] b. una mappa in elenco avvisa, e blocca di nuovo se cambia · `python3 -m pytest -q scripts/tests/test_qualita_mappe.py -k noto`
    - [x] c. il corpus passa con 0 bloccanti · `python3 scripts/verifica_mappe.py`

- [ ] **R-378** Gli script shell passano shellcheck sia con la versione della CI sia con la 0.12
  - Padre: B · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: — · Dal: 2026-12-25 · Fonte: shellcheck 0.12 in locale contro 0.9.0 della CI, MS-0625 · Budget: 5 · Milestone: v1.6.0
  - Chiusura: i cinque script non hanno più i sei avvisi della 0.12: quattro `grep -q` sotto `pipefail` leggono l'uscita da una variabile, due `cp -r` sono `cp -R`.
  - Misura: `git ls-files '*.sh' | grep -v '^scripts/Old/' | xargs shellcheck -S warning`; il 25/12 la 0.12 dà 6 avvisi su ef8dd52c e 0 dopo la correzione, la 0.9.0 esce 0 dopo.
  - Criteri:
    - [x] a. il comando della CI esce 0 con shellcheck 0.9.0 e 0.12 · `git ls-files '*.sh' | grep -v '^scripts/Old/' | xargs shellcheck -S warning`
    - [x] b. le prove degli script della 4050 passano · `python3 -m pytest -q scripts/tests/test_prove_4050*.py`
    - [ ] c. la correzione è su main · `non verificabile: la prova è il Visto del merge`

- [ ] **R-379** Importare `render_map_blender` non sostituisce il renderer già caricato, e le prove delle mappe passano in qualunque ordine
  - Padre: B · Canale: unstable · Resp: `sviluppatore` · Dip: — · Dal: 2026-12-25 · Fonte: 22 prove rosse (12 nomi) su main f4b12430 eseguendo insieme i quindici moduli delle mappe, MS-0627 · Budget: 5 · Milestone: v1.6.0
  - Chiusura: `_carica()` di `render_map_blender.py` riusa un modulo già importato dallo stesso file. Prima ne metteva in `sys.modules` una seconda copia: `render_map_pianta`, importato più tardi, leggeva `STILE` da quella, mentre le prove lo impostavano sulla prima.
  - Misura: `python3 -m pytest -q scripts/tests/test_simboli_mappe.py scripts/tests/test_render_map_blender.py`; il 25/12 su f4b12430 le due insieme davano 22 falliti, dopo la correzione 0.
  - Criteri:
    - [x] a. il driver non sostituisce i moduli già importati · `python3 -m pytest -q scripts/tests/test_render_map_blender.py -k non_sostituisce`
    - [x] b. i quindici moduli delle mappe passano in parallelo · `python3 -m pytest -q -n auto scripts/tests/test_{resa_mappe,simboli_mappe,stile_per_mappa,contratti_mappe,collaudo_mappe,composizione_mappe,mappe_muri_e_copertura,verifica_mappe,genera_fogli_salita,export_map_png,confronta_mappe,qualita_mappe,misura_mappe_schede,render_map_blender,memoria_storica}.py`
    - [ ] c. la correzione è su main · `non verificabile: la prova è il Visto del merge`

- [ ] **R-381** Il cancello della catena vede le chiamate Agent anche quando la trascrizione non le contiene
  - Padre: B · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: — · Dal: 2026-12-26 · Fonte: difetto visto sulle PR #1136 e successive; numero dato dal coordinatore il 26/12 · Budget: 10 · Milestone: v1.6.0
  - Chiusura: in una sessione dove il file della trascrizione non riporta le chiamate Agent, `instradamento_agenti.py` le legge da una traccia scritta al momento della chiamata, senza allentare il controllo: una catena non eseguita resta fermata.
  - Misura: il 26/12 tre chiamate Agent erano nel registro di `scala_modelli.py` e il cancello le dava mancanti, perciò è servita una deroga; dopo, prova rossa e verde nei due versi.
  - Criteri:
    - [x] le prove del cancello coprono la trascrizione senza chiamate · `python3 -m pytest -q scripts/tests -k "instradamento and trascrizione"`
  - Stato 2026-12-26: criterio chiuso, il nodo resta aperto fino al Visto. Le tracce valgono solo se la trascrizione non si legge; limiti in ADR-0146, voce MS-0643.

- [ ] **R-382** Gli scontri del Rituale e delle missioni prima dell'assedio sono tarati sul 13° livello, e il rito di Hella e la caduta di Nimon's Gap hanno una data sola
  - Padre: B · Canale: unstable · Resp: `regolista`, `custode-canone`, `autore-documenti` (`autore-prosa-gioco` per il box del messaggero elfico) · Dip: R-151 · Dal: 2026-12-26 · Fonte: questione aperta di R-151 (MS-0635), coordinatore 26/12 · Budget: 20 · Milestone: v1.6.0
  - Chiusura: (1) in `Arco-Post-Hammerfist-P1C-Rituale-COMPLETO-SCALE.md`, `P1C-Rituale-COMPLETO-SCALE-fight`, nei file del Torneo di Dauth e nel Sabotaggio dei campi drow ogni scontro porta un LI ricalcolato per un gruppo di 13°, oppure dichiara perché resta più basso; il tetto è LI ≤ livello del gruppo +4 e ogni potenziamento ha il suo `Boost log:`. (2) Il rito di Hella è fra il Day 25 e il Day 30 (`campaign/state.md` r. 60, `DM-QUICKSTART-ARC09` r. 130), non al Day 21; con lui si spostano le date che ne dipendono (r. 821 e 1022). (3) La caduta di Nimon's Gap ha una data sola: `HOOKS-INTEGRATION-MASTER`, `P1A` e `ARMATE-SYNC` dicono Day 20, `P1C-Rituale` dice Day 26 e `P1B-Cerchio-Treant-COMPLETO-maps` r. 64 fa arrivare l'orda al Day 26. Nessuna fonte di canone la nomina, ma il registro della marcia fa cadere Talar verso il Day 22 e Nimon's Gap viene prima: consigliato il Day 20, da confermare a Jfs su card. (4) Le forze dell'orda in `P3-BATTAGLIA-FINALE-RETHMAR-STRUTTURA` (r. 12), in `P3-BATTAGLIA-FINALE-ARMATE-SYNC` (r. 13, 41-44, 69-73) e il minimo di `Armate-SINCRONIZZAZIONE-CAMPAGNA` (r. 101) coincidono con i cinque scenari di `Armate-CALCOLI-ESERCITI-DINAMICI` §6.
  - Misura: su main fa2b7e9b `P1C-Rituale` porta «EL 9» (r. 220), «EL 11» (r. 302) e «EL 12» (r. 536), il rito al Day 21 (r. 2, 172, 174, 727, 993, 1027-1036) e due conti diversi per Nimon's Gap, quattro giorni (r. 993) e cinque (r. 1036).
  - Limiti: non tocca gli scontri di Lhesper e del Palio, che non sono stati misurati uno per uno.
  - Criteri:
    - [ ] a. il Rituale dichiara la taratura sul 13° · `grep -qE "(APL|livello) 13" "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P1C-Rituale-COMPLETO-SCALE.md"`
    - [x] b. nel Rituale non c'è più il rito al Day 21 · `test "$(grep -c "Day 21" "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P1C-Rituale-COMPLETO-SCALE.md")" = 0`
    - [x] c. nessun file dell'arco fa cadere Nimon's Gap al Day 26, né conta quattro o cinque giorni dal rito alla caduta · `test "$(grep -rhE "Nimon's Gap.*(Day 26|giorni)|Day 26.*Nimon's Gap|cadono 5 giorni" --include=*.md "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist" | wc -l)" = 0`
    - [ ] d. le forze vecchie dell'orda sono sparite dall'assedio · `test "$(grep -rhE "~?(5[.]800|7[.]200|7[.]400)" --include="*P3-BATTAGLIA-FINALE*.md" "09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist" | wc -l)" = 0`
    - [ ] e. la correzione è su main · `non verificabile: la prova è il Visto del merge`

- [ ] **R-383** Il riallineo del ramo di gruppo non dà un falso rosso sulla data del dossier, e la memoria dice come cercare le voci nate sul ramo
  - Padre: B · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: — · Dal: 2026-12-26 · Fonte: riallineo del ramo di gruppo, coordinatore 26/12 · Budget: 8 · Milestone: v1.6.0
  - Chiusura: (1) `sincronia_giocato.py --dopo-merge` (S7) ignora, nel solo dossier del DM, la riga generata «Generato il AAAA-MM-GG · … · fonte: campaign/state.md», e vede ancora ogni altra riga persa o corretta. (2) Quando esiste `plans/MEMORIA-STORICA-GRUPPO.md`, `MEMORIA.md` dice quante voci ha e con quale comando si cercano; su main l'uscita non cambia.
  - Misura: sul riallineo vero (ramo di gruppo 12786b09, main fa2b7e9b) `python3 scripts/sincronia_giocato.py --dopo-merge` esce 1 con una riga prima della correzione ed esce 0 dopo.
  - Limiti: l'esclusione vale per quella sola riga di quel file. Le voci del gruppo restano in un file a parte, con numeri propri.
  - Criteri:
    - [x] a. S7 ignora la sola data di generazione del dossier · `python3 -m pytest -q scripts/tests/test_sincronia_giocato.py`
    - [x] b. la memoria ha la riga delle voci del gruppo quando il file c'è · `python3 -m pytest -q scripts/tests/test_memoria.py`
    - [ ] c. la correzione è su main · `non verificabile: la prova è il Visto del merge`

- [ ] **R-384** La deroga del cancello della catena vale per un nodo, un ramo e una PR
  - Padre: B · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: R-381 · Dal: 2026-12-26 · Fonte: questione aperta di R-381 (MS-0643) · Budget: 10 · Milestone: v1.6.0
  - Chiusura: `--deroga "motivo" --nodo R-nnn` lega la deroga al nodo, al ramo e al commit; la prima PR la consuma e dopo passano i soli push di correzione di quella PR. La regola intera e i limiti sono in ADR-0146, nota del 26/12.
  - Misura: `python3 -m pytest -q scripts/tests/test_instradamento_agenti.py -k prima_pr_passa`; su a937821b (R-381) una deroga valeva per tutta la sessione, anche per catene successive, dopo la seconda PR è fermata.
  - Criteri:
    - [x] a. la prima PR passa e la seconda è bloccata · `python3 -m pytest -q scripts/tests/test_instradamento_agenti.py -k prima_pr_passa`
    - [x] b. nessun percorso è più largo di prima: altro ramo, altro nodo, deroga vecchia o scaduta e trascrizione assente si fermano · `python3 -m pytest -q scripts/tests/test_instradamento_agenti.py`
    - [ ] c. la correzione è su main · `non verificabile: la prova è il Visto del merge`

- [ ] **R-385** Le conseguenze a lunga gittata si censiscono, si provano e hanno una scena che le riscuote, a partire dal debito della radice
  - Padre: B · Canale: unstable · Resp: `custode-canone`, `regolista`, poi `autore-documenti` · Dip: — · Dal: 2026-12-26 · Fonte: richiesta di Jfs del 26/12, thread «Censire le conseguenze a lunga gittata» · Budget: 12 · Milestone: v1.6.0
  - Chiusura: (1) Fauci riconosce solo l'ascia di Thorik nei master e nelle tabelle di riporto (card di Jfs del 26/12). (2) La scena del debito e le contraddizioni di peso 3 si scrivono dopo le card di Jfs.
  - Misura: censimento del 26/12, 247 conseguenze uniche, 145 create e mai riscosse, 34 contraddittorie, prova del formato «torna in / viene da» 0 su 3 per intero (`non verificabile`: lettura una tantum, dati fuori dal repo).
  - Limiti: il censimento è una lettura una tantum e non ha un controllo automatico; le copie `.hb.md` si allineano alla prossima rigenerazione dei booklet.
  - Criteri:
    - [x] a. nessun master o tabella di ARC-07 e ARC-08 dice che Fauci riconosce il gruppo · `! grep -rn "vi ha visti e riconosciuti\|Fauci \*\*vi riconosce" --include=*.md --exclude=*.hb.md --exclude-dir=_ARCHIVIO "07_il Portale Della Forgia Eterna" "08_La Battaglia Di Hammerfist"`
    - [ ] b. la scena del debito è approvata da Jfs · `non verificabile: la prova è la scelta di Jfs`
    - [ ] c. la correzione è su main · `non verificabile: la prova è il Visto del merge`

- [ ] **R-348** Nei booklet da stampa i titoli non portano simboli, nel testo restano solo quelli che dicono qualcosa e lo stacco ha il rombo solo dove non segue un titolo
  - Padre: B · Resp: `sviluppatore`, poi `autore-documenti` · Dip: R-355 · Dal: 2026-12-23 · Fonte: commenti di Jfs sulle pagine di Terros e scelta della versione «leggera» e del separatore «A, rombo e due punti» · Budget: 20 · Milestone: v1.6.0
  - Chiusura: le regole stanno in `scripts/typst/simboli.json`, nel tema e in `export_booklet_typst.py`; `misura_stampa.py --check` ha cinque tetti a zero (`simboli_nei_titoli`, `spunte_nel_testo`, `icone_fuori_elenco`, `pie_in_prima_pagina`, `fiorellini`). I master non cambiano. La scelta è in ADR-0199 e lo standard intero in `docs/reference/RIFERIMENTO-STANDARD-DI-STAMPA.md`.
  - Misura: `python3 scripts/misura_stampa.py --tutti --check`; sui 22 manifest, main 295b8929 contro il ramo: righe di titolo con un simbolo 237 → 0 (16 booklet), segnalibri con un simbolo 211 → 0, pagine 1436 → 1430, stacchi 604 di cui 36 col rombo e 568 con lo spazio.
  - Limiti: spunte e sigle si controllano sul sorgente typst e non sul PDF, dove sono disegni; le righe tutte in monospazio o nelle legende SVG non entrano nel controllo delle icone; un simbolo citato per nome resta disegnato solo nella forma «marcati X».
  - Criteri:
    - [x] la conversione e il controllo hanno i loro test · `python3 -m pytest -q scripts/tests/test_simboli_stampa.py`
    - [x] la prima pagina senza piè e il frontespizio senza fiorellino hanno i loro test · `python3 -m pytest -q scripts/tests/test_prima_pagina_stampa.py`
    - [x] nessun booklet supera i tetti di stampa · `python3 scripts/misura_stampa.py --tutti --check`
    - [ ] Jfs rivede le prove prima e dopo · `non verificabile: la rilettura sta a Jfs`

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

- [x] **R-363** Il controllo «italiano, non traduttese» sulla prosa dei booklet: lettori a freddo con una regola fissata prima della prova
  - Padre: B · Canale: unstable · Resp: `autore-documenti` · Dip: — · Dal: 2026-12-24 · Fonte: richieste di Jfs del 24/12 (misurare e ridurre l'inglese tradotto; standard solo se la misura migliora davvero) · Budget: 10 · Thread: Portare a zero le schede non verificabili · Milestone: v1.5.0 · Visto: #1111 · 6e5ffd7a · 2026-12-25 · azione piano
  - Chiusura: l'esito della regola a due lettori sui read-aloud delle serate 1-2 (superata, bocciata o non valutabile) è scritto nel nodo e nella memoria storica. Il nodo non adotta uno standard da sé.
  - Misura: densità di frasi segnate per 1.000 parole prima e dopo nello stesso giro, due giri, e scelte di tre giudici ciechi su 20 coppie. non verificabile: la fanno agenti lettori, non un comando del repo.
  - Regola provata e bocciata, «basta un lettore» (frase segnata se la segna almeno uno dei quattro): sul testo congelato del libretto campale la densità per 1.000 parole cala da 14,3 a 10,4 (-27%) nel primo giro e da 19,2 a 15,7 (-18%) nel secondo, sotto la soglia del 50%. I tre giudici ciechi scelgono la nuova 15, 14 e 15 volte su 20 nel primo giro, 12, 14 e 13 nel secondo, sotto le 14 richieste. Esito: non passa.
  - Regola «due lettori», fissata il 24/12 alle 19:59 UTC prima di vedere testi nuovi: una frase è segnata se la segnano almeno due dei quattro lettori (consegne e modelli invariati). Passa se in entrambi i giri la densità per 1.000 parole cala almeno del 50% rispetto a «prima» nello stesso giro e ognuno dei tre giudici ciechi sceglie la nuova almeno 14 volte su 20. Testo di prova: i read-aloud delle serate 1-2, mai usati. Un solo tentativo, nessuna terza regola. Se non passa, il metodo resta un aiuto alla rilettura.
  - Perdita dichiarata prima della prova, sul campione annotato di 199 frasi: con due lettori si trova il 78% dei calchi (intervallo 69-85) contro l'87% con uno; sui calchi veri il 34% (20-53, 10 su 29) contro il 62%. Due calchi veri su tre non si vedono. In cambio le frasi segnate per errore su avventure italiane scendono da 5 su 40 a 1 su 40.
  - Lettura della prova, scritta il 24/12 alle 23:16 UTC e comunicata al coordinatore prima di lanciare i lettori: «prima» è il testo delle serate fermato a e5c90b4d, «dopo» è lo stesso testo riscritto con l'elenco dei lettori, soglie invariate. Contro 8bc8a530 i read-aloud cambiavano solo in 7 frasi, troppo poche per le 20 coppie. Se le frasi riscritte sono meno di 20, la prova non è valutabile e il numero non si abbassa.
  - Esito: **non valutabile**. Nei read-aloud di DEF-1 e DEF-2 (184 frasi, 2873 parole) due lettori su quattro segnano 17 frasi (5,9 per 1.000 parole), meno delle 20 coppie richieste. La prova non si fa e non si ritenta, nessuno standard: il controllo resta un aiuto alla rilettura, e le frasi segnate da due lettori si correggono comunque.
  - La passata si fa sempre (Jfs, 24/12 alle 23:36 UTC): una volta su ogni testo di gioco nuovo o riscritto, prima della stampa, fuori i testi congelati dal voto cieco. Non blocca una PR e non promette una soglia. Come si fa: i quattro lettori (lessico; sintassi; pronomi, possessivi e quantificatori; voce, cioè la frase che al tavolo nessuno direbbe) leggono a freddo le frasi numerate; si correggono quelle segnate da due, quelle di uno solo se il difetto è evidente. La riga sta in `italiano-nativo.md` §8 e in `docs/how-to/GUIDA-BOOKLET-E-PDF.md` §9. L'elenco è in `/mnt/project-files/italiano-2026-12-24/controllo/serate/ELENCO.md`.
  - Per riusare il metodo: le istruzioni dei quattro lettori sono `p-lessico.txt`, `p-ordine.txt`, `p-pronomi.txt` e `p-voce.txt` nella stessa cartella `controllo/serate/` (lessico, sintassi e pronomi su Sonnet, voce su Opus, senza skill). Vanno cambiati il percorso del file di frasi e il loro numero.
  - Limiti: sul libretto già visto la regola a due lettori darebbe -89% e -59%, ma è scelta dopo quei dati e non vale come prova; i giudici del secondo giro (12, 14, 13) lo boccerebbero comunque. Il numero assoluto non si usa (lo stesso «prima» ha dato 17,1 e 5,9): vale solo il confronto prima e dopo nello stesso giro, con il confronto cieco a tre come prova principale. Costo di un booklet: quattro lettori e tre giudici per giro, due giri, prima della stampa e non a ogni modifica; i token non sono misurati. Consegne e dati stanno fuori dal repo, in `/mnt/project-files/italiano-2026-12-24/controllo/`.
  - Criteri:
    - [x] la regola, le soglie e la perdita sono scritte nel nodo prima della prova · `grep -q 'fissata il 24/12 alle 19:59 UTC' plans/PIANO-RIPRESA-ORCHESTRATA.md`
    - [x] l'esito sui read-aloud delle serate 1-2 è scritto qui: non valutabile, nessuno standard · `grep -q 'La prova non si fa e non si ritenta' plans/PIANO-RIPRESA-ORCHESTRATA.md`

## 9-septies. Ondata J · Drammaturgia e voce

Richiesta di Jfs del 2026-12-28: le skill non impongono più una voce sola a ogni scena. Il dettaglio dei lotti sta in
[PIANO-RIFORMA-DRAMMATURGIA-E-SKILL](PIANO-RIFORMA-DRAMMATURGIA-E-SKILL.md); qui ci sono ordine, dipendenze e prove.
Vicini: R-363 (italiano, non traduttese), R-046 (voto cieco sul salto), R-040 (ARC-08 al 14°).

- [x] **R-386** Il piano sulla drammaturgia è nel repo e una prova su ARC-07 dice che cosa migliora
  - Padre: J · Resp: `autore-documenti` · Dip: — · Dal: 2026-12-28 · Fonte: Jfs 28/12 in chat, `PIANO-RIFORMA-DRAMMATURGIA-E-SKILL.md` §7-bis · Budget: 10 · Milestone: continuo · Visto: #1155 · c1a3394d · 2026-12-30 · thread «Rimettere in ordine piani, PR e rami»
  - Chiusura: piano, nodi e registri sono su main, con l'esito della prova e le pagine prima e dopo.
  - Misura: `python3 scripts/piano_ripresa.py --check` esce 0; cinque box: al giro 1 il testo nuovo è scelto 1 volta su 5, al giro 2, coi fatti rimessi, 3 su 4; pilastro riconosciuto in 2 su 5 prima e dopo. Moradin e l'orizzonte nuovi, approvati da Jfs, sono in `ARC07-DEF-1`.
  - Criteri:
    - [x] a. l'esito è scritto, con i limiti · `test -s plans/esperimenti/riforma-drammaturgia-2026-12-28/ESITO.md`
    - [x] b. il piano è su main · `non verificabile: la prova è il Visto del merge`

- [ ] **R-387** L1: la voce di una scena segue il pilastro che la guida, e i sensi sono il pavimento comune
  - Padre: J · Resp: `autore-documenti`, rilettura di `custode-canone` · Dip: R-386 · Dal: 2026-12-28 · Fonte: Jfs 28/12 in chat, `PIANO-RIFORMA-DRAMMATURGIA-E-SKILL.md` §6 e §6-bis · Budget: 20 · Milestone: continuo
  - Chiusura: le righe 1-5, 3-bis, 3-ter, 11-14 e 17-19 di §6 sono nelle skill (17-19: il box non anticipa, da qui arriva?, niente modi di dire inventati; la 18 e la 19 ci sono dal 2026-12-28), con *Voice* su nove profili e *Resa* sui sette che hanno una voce. Se R-391 dà torto alle voci nuove, si annulla. Prima di aggiungere testo si libera spazio: i references obbligatori più il caso di prova devono stare in 32.768 token (`test_i_casi_veri_stanno_in_32k`), e dal 2026-12-28 il margine è di pochi token.
  - Misura: `grep -c 'Voice\*\*' skills/rumblingstone-narrative-style/references/style-pillars.md`, oggi 0.
  - Criteri:
    - [ ] a. nessuna norma viva impone una voce sola · `! grep -rq 'always Salvatore' skills/rumblingstone-narrative-style/references/style-pillars.md`
    - [ ] b. skill e registro delle norme in ordine · `python3 scripts/validate_skills.py && python3 scripts/validate_norme_editoriali.py`

- [ ] **R-388** L3: `misura_craft` conta tutte le etichette dei pilastri, la stampa le toglie tutte, e `--tavolozza` controlla che le tinte ruotino
  - Padre: J · Canale: unstable · Resp: `sviluppatore`, poi `autore-documenti` · Dip: R-386 · Dal: 2026-12-28 · Fonte: Jfs 28/12 in chat, `PIANO-RIFORMA-DRAMMATURGIA-E-SKILL.md` §3 e §8 · Budget: 20 · Milestone: v1.6.0
  - Chiusura: una lista sola di etichette, letta da `misura_craft.py` e da `dmcore/testo.py`; un test per ogni forma e per ogni riga della tabella di `--tavolozza`; `--anticipazioni` avvisa quando un box nomina ciò che entra in scena dopo.
  - Misura: oggi la stampa lascia passare le 11 etichette del *Drappo*, e `misura_craft` non conta le forme «Game of Thrones lead» e «lead: …»; le 13 parentesi che non sono etichette devono restare.
  - Criteri:
    - [ ] a. la tavolozza si controlla da riga di comando · `python3 scripts/misura_craft.py --tavolozza`
    - [ ] b. le prove delle etichette sono verdi · `python3 -m pytest -q scripts/tests -k 'etichett and pilastr'`
    - [ ] c. il controllo sulle anticipazioni si lancia da riga di comando · `python3 scripts/misura_craft.py --anticipazioni "07_il Portale Della Forgia Eterna/ARC07-DEF-1-PIANO-TERRA-TERROS.md"`

- [ ] **R-389** L3-bis: due stampe, la bozza con le etichette e la definitiva che le toglie tutte
  - Padre: J · Canale: unstable · Resp: `integratore-dm`, poi `impaginatore` e `autore-documenti` · Dip: R-388 · Dal: 2026-12-28 · Fonte: Jfs 28/12 in chat, `PIANO-RIFORMA-DRAMMATURGIA-E-SKILL.md` §3-bis · Budget: 20 · Milestone: v1.6.0
  - Chiusura: `dm.py volume … --stampa --bozza` stampa le etichette con «BOZZA» su ogni pagina; senza opzione esce la definitiva, uguale a quella di prima fuori dal *Drappo*.
  - Misura: `python3 scripts/validate_corredo.py --stampa` e le quattro prove di §3-bis; un volume di ARC-07 compilato nei due modi e guardato da Jfs.
  - Criteri:
    - [ ] a. l'opzione esiste · `python3 scripts/export_booklet_typst.py --help | grep -q -- --bozza`
    - [ ] b. Jfs ha guardato i due PDF · `non verificabile: scelta di Jfs`

- [ ] **R-390** L2: la tavolozza degli archi è in `state.md` §7.T, e un gruppo nuovo la trova vuota da riempire
  - Padre: J · Ramo: campagna · Resp: `sincronizzatore-giocato`, poi `autore-documenti` · Dip: R-386 · Dal: 2026-12-28 · Fonte: Jfs 28/12 in chat, `PIANO-RIFORMA-DRAMMATURGIA-E-SKILL.md` §5 · Budget: 10 · Milestone: continuo
  - Chiusura: la tabella di §5 è sul ramo di gruppo col diff confermato da Jfs (ADR-0007); `state-blank.md` e `varieta-fra-archi.md` sono su main.
  - Misura: `grep -c '§7.T' campaign/templates/state-blank.md`, oggi 0.
  - Criteri:
    - [ ] a. il modello ha la sezione · `grep -q '§7.T' campaign/templates/state-blank.md`
    - [ ] b. Jfs ha confermato le tinte, prima di tutto 02, 03 e 05 · `non verificabile: scelta di Jfs`

- [ ] **R-391** L4: il pilota su ARC-07 dice se le voci nuove si sentono e piacciono
  - Padre: J · Resp: `autore-prosa-gioco`, `lettore-a-freddo`, voto di Jfs · Dip: R-387, R-389 · Dal: 2026-12-28 · Fonte: Jfs 28/12 in chat, `PIANO-RIFORMA-DRAMMATURGIA-E-SKILL.md` §8, L4 · Budget: 20 · Milestone: continuo
  - Chiusura: Jfs ha votato i due box rimasti (contratto di Artemis, ritorno alla Sala) e 3-5 coppie nuove alla cieca, scritte da zero con le righe *Voice*; l'esito dice se R-387 resta o si annulla.
  - Misura: non verificabile: la fanno lettori e il voto di Jfs. Soglia: pilastro riconosciuto dalla maggioranza di almeno tre lettori in 3 casi su 5; la prova del 28/12, con un lettore, è a 2 su 5.
  - Criteri:
    - [ ] a. voto di Jfs scritto nel nodo · `non verificabile: scelta di Jfs`
    - [ ] b. nessun fatto cambiato nei box nuovi · `non verificabile: lo elenca un lettore a freddo, o misura_fedelta_nli.py dove c'è torch`

- [ ] **R-392** L4-bis: lo scontro che non si vince diventa un tipo di scena, provato in ARC08-DEF-3
  - Padre: J · Resp: `autore-master`, `regolista`, `autore-documenti` · Dip: R-387 · Dal: 2026-12-28 · Fonte: Jfs 28/12 in chat, `PIANO-RIFORMA-DRAMMATURGIA-E-SKILL.md` §6-quater, D5 · Budget: 20 · Milestone: continuo
  - Chiusura: gli otto punti del formato sono compilati su una scena vera, e la norma entra nella skill nella stessa PR; al massimo uno per arco.
  - Misura: `python3 scripts/validate_norme_editoriali.py`; dry-run con almeno un esito in cui il gruppo ottiene l'obiettivo e uno in cui lo perde, tutti e due giocabili; EL e `Boost log:` dichiarati.
  - Criteri:
    - [ ] a. la norma è registrata · `python3 scripts/validate_norme_editoriali.py`
    - [ ] b. il dry-run è scritto · `non verificabile: lo fa rumblingstone-playtest, che lascia un file con la data`

- [ ] **R-393** L5: i master nuovi nascono con tinta, scheda di chi scrive e matrice delle scelte
  - Padre: J · Resp: `autore-master`, `lettore-a-freddo` · Dip: R-391 · Dal: 2026-12-28 · Fonte: Jfs 28/12 in chat, `PIANO-RIFORMA-DRAMMATURGIA-E-SKILL.md` §8, L5 · Budget: 40 · Milestone: continuo
  - Chiusura: il primo master nuovo dopo R-391 passa il ciclo di ADR-0075 con tinta, scheda e matrice; nessuna riscrittura in blocco degli archi giocati. Se R-391 boccia le voci, il nodo si chiude come superato.
  - Misura: non verificabile: dipende dal voto di R-391 e dal master che il suo piano aprirà per primo.
  - Criteri:
    - [ ] a. il master ha superato lettore e playtester a freddo · `non verificabile: due rapporti datati, come vuole ADR-0075`

- [ ] **R-394** Le due regole nuove dell'indagine: «so che cosa sta per fare» e l'osservazione gratuita del primo round
  - Padre: J · Resp: `autore-documenti` con `regolista` · Dip: R-386 · Dal: 2026-12-28 · Fonte: Jfs 28/12 in chat, `PIANO-RIFORMA-DRAMMATURGIA-E-SKILL.md` §6-ter, D6 · Budget: 10 · Milestone: continuo
  - Chiusura: le due regole sono in `registro-e-ricompense.md` §5, distinte fra loro, e la prima scena che le usa è indicata in `PIANO-INDAGINE-E-DEDUZIONE.md`.
  - Misura: `grep -rl Acume 0*/ 10-stand-alone/ campaign/`, il 28/12 nessun file di gioco.
  - Criteri:
    - [ ] a. la quarta scelta è scritta · `grep -q 'so che cosa sta per fare' skills/rumblingstone-indagine/references/registro-e-ricompense.md`
    - [ ] b. la CD 15 dei due dettagli in più è provata al tavolo · `non verificabile: lo dice una serata giocata`

- [ ] **R-395** Le incoerenze di canone trovate preparando il piano hanno un piano loro
  - Padre: J · Ramo: campagna · Resp: `custode-canone`, poi `autore-documenti`; le scelte sono di Jfs · Dip: R-386 · Dal: 2026-12-28 · Fonte: Jfs 28/12 in chat, `PIANO-RIFORMA-DRAMMATURGIA-E-SKILL.md` §9 · Budget: 10 · Milestone: continuo
  - Chiusura: gli otto punti di §9 (Fauci, Regiarix, livelli, stato degli archi, il capo della Scala d'Ossa) sono chiusi o portati a Jfs con una card, senza doppioni di R-040, R-042 e R-151.
  - Misura: non verificabile: gli esiti sono scelte di Jfs. Punti aperti in §9 il 28/12: otto.
  - Criteri:
    - [ ] a. ogni punto di §9 ha un esito o una card · `non verificabile: scelte di Jfs`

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
| «excuses»: perché un pacchetto non migra | `piano_ripresa.py --promozioni` stampa per ogni nodo PRONTO o il motivo del blocco; il job giornaliero lo mette nel riepilogo | sì |
| Bodhi: chi può dare karma riceve la richiesta | a un nodo a cui manca solo il visto `--promozioni` dice `ASPETTA JFS`; `--schede-promozione` scrive la scheda, che una sessione Claude manda in chat (ADR-0099, addendum 2026-12-23) | in parte: GitHub Actions non scrive in chat |
| migrazione automatica | lo script non cambia il canale e non unisce niente: scrive `Promozione: data` sul nodo in una PR in bozza, e la PR passa dalla coda di merge del coordinatore | in parte, di proposito: ADR-0099 vuole l'ok del DM |

I valori di N vengono da Debian perché sono lo standard di fatto (regola 6 di AGENTS.md) e il repo non ha ancora una misura propria dei falsi allarmi: R-114 dirà se vanno cambiati. Per stable vale il maggiore fra l'età dell'urgenza e 14 giorni. Il job `promozioni` di `piano.yml` gira una volta al giorno (quattro orari di riserva, l'ora non è garantita) e a richiesta; le corse su `main` sono quelle del workflow `piano.yml`, quindi per componenti che non toccano il piano il numero è un indizio, non una prova, e il bloccante vero resta `Ok: Jfs`.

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
