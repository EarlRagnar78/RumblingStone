# 🗄️ MEMORIA STORICA — quello che la memoria corta non tiene più

> **Cos'è** ([ADR-0127](adr/ADR-0127-la-memoria-corta-archivia-nel-repo-prima-di-togliere.md)).
> La memoria del progetto, quella che ogni sessione d'agente legge all'avvio,
> ha un limite di dimensione: tiene solo regole, stato aperto, ambiente e
> puntatori. Quando una sua riga esce (PR unita, canone ormai nel repo,
> questione chiusa), i fatti che non stanno altrove finiscono **qui**, una
> voce per riga. Questo file non ha limite, non si riassume e non si
> riscrive: si aggiunge in coda. Serve a chi lavora su una regressione o
> rivede una soluzione già adottata e ha bisogno di sapere *che cosa si
> sapeva allora*.
>
> **Non è il canone e non è il changelog.** Il canone sta nei file della
> campagna e nei piani; i lotti chiusi stanno in [`CHANGELOG.md`](CHANGELOG.md),
> che porta qui; le decisioni in [`adr/`](adr/); la memoria del lavoro
> generata in [`MEMORIA.md`](../MEMORIA.md). Una voce dice cosa la memoria
> riportava a quella data e dove il fatto si ritrova nel repo; dove non si
> ritrova, lo dice nel campo **Solo qui**.

## Come si legge

```bash
python3 scripts/memoria_storica.py --pr 242        # la storia di una PR
python3 scripts/memoria_storica.py --adr 93        # di un ADR
python3 scripts/memoria_storica.py --tema prosa    # di un tema (campo Temi)
python3 scripts/memoria_storica.py Skullcrusher Virata   # parole, tutte
python3 scripts/memoria_storica.py --da 2026-10-19 --a 2026-10-20 --elenco
python3 scripts/memoria_storica.py --json --pr 380 # per un agente
```

Lo stesso strumento è esposto dal server MCP del repo (`memoria_storica`,
sola lettura). I filtri si sommano; maiuscole e accenti non contano.

## Come si scrive una voce

Tre regole (ADR-0127, ADR-0137, ADR-0138):

- **Addendum del changelog, obbligatorio in CI**: una PR che aggiunge righe a
  [`CHANGELOG.md`](CHANGELOG.md) aggiunge anche almeno una voce qui, con le
  decisioni, le misure, le questioni aperte e i rimandi che la riga non
  tiene. `check_plans_discipline.py` boccia la PR se manca.
- **Prima di togliere una riga dalla memoria del progetto** (fuori dal repo,
  la CI non la vede) si controlla che i suoi fatti siano qui; se mancano, si
  copia la riga com'era in una voce nuova, nello stesso giro di lavoro.

- **A fine di ogni blocco di lavoro che non finisce in una PR** (scelta su
  card, dato verificato, file solo nella cartella condivisa, thread che si
  risolve) il thread scrive la voce, con la testa `### MS-???? · data · titolo`,
  nel suo file della coda `/mnt/project-files/memoria-storica-coda/`.
  `python3 scripts/memoria_coda.py DIR --thread "Titolo"` esce 1 se manca;
  `--piega` la porta qui col numero e col campo `Coda`. Una voce piegata non
  ha una riga del changelog: la sua origine è la card o il thread.

Si aggiunge in coda col numero dopo l'ultimo e si fa girare
`python3 scripts/memoria_storica.py --check` (la CI fa lo stesso).

```markdown
### MS-NNNN · AAAA-MM-GG · Titolo breve, cercabile

- **Data:** AAAA-MM-GG            (la data del fatto principale; uguale al titolo)
- **PR:** #380 #379               (oppure —)
- **ADR:** ADR-0126               (oppure —)
- **Temi:** regole motore         (parole singole, minuscole, separate da spazi)
- **Origine:** memoria del progetto, riga tolta il AAAA-MM-GG
- **Testo:** la riga della memoria, intera
- **Trovato nel repo:** `#380` → `plans/CHANGELOG.md` · …   (facoltativo)
- **Fuori dal repo:** percorsi della cartella condivisa         (facoltativo)
- **Note di memoria:** `nome-nota`                              (facoltativo)
- **Solo qui:** i fatti che non si ritrovano altrove             (facoltativo)
- **Coda:** `nome-del-file-di-coda`      (lo scrive `memoria_coda.py --piega`)
```

Niente dati personali (nomi dei giocatori, macchine del DM, nomi utente):
quelli restano nelle note di memoria (scelta del DM del 2026-11-12).

## Da dove vengono le voci MS-0001…MS-0067

Il 2026-11-12 la memoria del progetto è stata ridotta da circa 25 KB a 8 KB
togliendo la cronologia delle PR unite. Le sue 67 righe sono state
confrontate con il repo e con le note di memoria e archiviate qui, una per
voce, col testo intero; «Jfs» è scritto «il DM» come nel resto del repo, e
tre righe hanno dati personali tolti: il DM ha scelto il 2026-11-12 di lasciarli fuori dal repo (MS-0005,
MS-0006, MS-0009).

Misura del recupero: dei **165 riferimenti** distinti delle 67 righe (PR,
SHA, ADR, percorsi della cartella condivisa) **127** si trovavano già nel
repo, **24** solo nelle note di memoria (fuori dal repo), **14** da nessuna
parte; dei 150 fatti di contenuto controllati con una ricerca testuale, **24**
non si trovavano nel repo. Ora sono tutti qui. La ricerca è testuale: un
riferimento «trovato nel repo» vuol dire che la stringa c'è in quel file, non
che il file racconti tutto il fatto; un fatto «solo qui» può esistere nel
repo scritto con altre parole.

## Voci

### MS-0001 · 2026-10-11 · Python 3.13 ovunque e i PR di Dependabot

- **Data:** 2026-10-11
- **PR:** #228 #231 #236
- **ADR:** —
- **Temi:** piattaforma dipendenze
- **Origine:** memoria del progetto, riga 1 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Python: 3.13 ovunque (D7 di AMBIENTE-RIPRODUCIBILE, vale anche per Dependabot). #231 (CI a 3.13) e #236 (i 6 aggiornamenti di Dependabot della #228, portati a mano perché Dependabot non riusciva a rigenerarla) fuse su main il 2026-10-11. La #228 è stata chiusa come superata il 2026-10-23. I commenti `@dependabot` postati da Claude arrivano con l'@ neutralizzata, quindi un recreate lo deve scrivere il DM.
- **Trovato nel repo:** `#228` → `plans/CHANGELOG.md` · `#231` → `plans/CHANGELOG.md` · `#236` → `plans/CHANGELOG.md`

### MS-0002 · 2026-10-24 · Chiusura della PR #99 e schede dei PG

- **Data:** 2026-10-24
- **PR:** #99 #289 #291
- **ADR:** ADR-0007
- **Temi:** pr schede-pg
- **Origine:** memoria del progetto, riga 2 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** PR #99 chiusa il 2026-10-24 (scelta A del DM): echi §1-bis, nota Golarion e inventory_inferred.py riportati con la #289 (d8b2985); 4g rifatto come 4g-1/4g-2, 4h scartato (ADR-0007). 4g-2 prima parte #291 unita il 2026-10-26 (b92f1f1).
- **Trovato nel repo:** `#99` → `plans/CHANGELOG.md` · `#289` → `plans/STATO-E-ORDINE-DEI-PIANI.md` · `#291` → `plans/STATO-E-ORDINE-DEI-PIANI.md` · `ADR-0007` → `plans/adr/ADR-0007-scritture-canone-triplo-vincolo.md` · `b92f1f1` → `plans/esperimenti/promozioni-2026-11-08/lista.tsv` · `d8b2985` → `plans/esperimenti/promozioni-2026-11-08/lista.tsv`
- **Note di memoria:** `pr99-e-schede-pg`

### MS-0003 · 2026-10-10 · Piano recupero incompiuti: #232 e #233

- **Data:** 2026-10-10
- **PR:** #72 #99 #216 #232 #233
- **ADR:** —
- **Temi:** piani adr memoria
- **Origine:** memoria del progetto, riga 3 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Piano recupero incompiuti: #232 e #233 fuse il 2026-10-10. #233 ha portato la #216 (chiusa come portata, ADR memoria = 0087), le voci #72 nel registro rami, e D7: numeri ADR prenotati in plans/adr-prenotati.json (0088 alla #99), modello ADR con alternative e «Da rivedere se», .github/pull_request_template.md. Aperte al DM: D3-D6 di RECUPERO.
- **Trovato nel repo:** `#72` → `plans/CHANGELOG.md` · `#99` → `plans/CHANGELOG.md` · `#216` → `plans/CHANGELOG.md` · `#232` → `plans/CHANGELOG.md` · `#233` → `plans/STATO-E-ORDINE-DEI-PIANI.md`

### MS-0004 · 2026-10-12 · Routine settimanale del lunedì

- **Data:** 2026-10-12
- **PR:** —
- **ADR:** —
- **Temi:** routine audit
- **Origine:** memoria del progetto, riga 4 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Routine settimanale lunedì 06:47 UTC: PR, piani aperti (plans/INDEX.md, REGISTRO-LOTTI.md), changelog. Dal 2026-10-12 pubblica anche la coda dei piani per urgenza e avvia un thread «Chiusura piano …» alla volta.
- **Solo qui:** Routine settimanale lunedì 06:47 UTC

### MS-0005 · 2026-10-11 · Push dal computer del DM

- **Data:** 2026-10-11
- **PR:** —
- **ADR:** —
- **Temi:** ambiente git
- **Origine:** memoria del progetto, riga 5 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Push locale dal computer del DM: usare `gh auth setup-git`; il gestore delle credenziali del desktop proponeva un vecchio utente. *[Sistema operativo, desktop e nome del gestore esclusi: dati personali, fuori dal repo per scelta del DM del 2026-11-12.]*

### MS-0006 · 2026-10-11 · LLM locale per la prosa bocciato (ADR-0089)

- **Data:** 2026-10-11
- **PR:** #234
- **ADR:** ADR-0089
- **Temi:** prosa llm
- **Origine:** memoria del progetto, riga 6 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** LLM locale per la prosa (ADR-0089, PR #234): gemma4 e4b bocciato il 2026-10-11 (voto 40/42%, cieco 0/10 vs B-con). Prossima prova possibile: gemma4:12b-it-qat sul portatile del DM, poi 26B su un'altra macchina del DM *[modelli delle macchine esclusi: dati personali, fuori dal repo per scelta del DM del 2026-11-12]*. Avvio: start.sh poi prova.sh; dopo un riavvio il box impiega minuti.
- **Trovato nel repo:** `#234` → `plans/CHANGELOG.md` · `ADR-0089` → `plans/adr/ADR-0089-un-llm-locale-per-la-prosa-si-misura-prima.md`

### MS-0007 · 2026-10-12 · Ramo della partita del primo tavolo

- **Data:** 2026-10-12
- **PR:** #235 #237 #240
- **ADR:** ADR-0090
- **Temi:** campagna ramo-di-gruppo
- **Origine:** memoria del progetto, riga 7 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Partita del primo tavolo: ramo `campaign-group-rumblingstone` (ADR-0090, PR #237 unita il 2026-10-12), il vecchio `-dm-gianfranco` non riceve più main. Patch della serata 2026-09-25 in /mnt/project-files/sessione-2026-09-25/. PR #235 pozioni unita il 2026-10-11. PR #240 (rune di Balvar nel Bestiario allineate al master) unita su main il 2026-10-14.
- **Trovato nel repo:** `#235` → `plans/CHANGELOG.md` · `#240` → `plans/CHANGELOG.md` · `ADR-0090` → `plans/adr/ADR-0090-la-partita-riparte-su-un-ramo-di-gruppo-nuovo.md`
- **Fuori dal repo:** `/mnt/project-files/sessione-2026-09-25/` (cartella condivisa del progetto)
- **Note di memoria:** `ramo-di-gruppo-campagna`
- **Solo qui:** `#237`

### MS-0008 · 2026-10-12 · Tattiche DEF-4 canone e Seme di Varis

- **Data:** 2026-10-12
- **PR:** #238
- **ADR:** —
- **Temi:** canone arc07 booklet
- **Origine:** memoria del progetto, riga 8 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** PR #238 unita il 2026-10-12: tattiche DEF-4 [INFERRED] diventate canone; Seme di Varis (da DEF-1 §6-bis) è capitolo II del booklet DM (77 pp). Canone: Seme nello zaino di Tordek, lo identifica Artemis con la pergamena del re (UOM CD 21, 1 tacca) perché Brynja e Kettra non sanno usarla; le pozioni le identificano Brynja e Kettra. Aperta: quale versione delle pozioni del re in Scena 4 per gruppi futuri.
- **Trovato nel repo:** `#238` → `plans/CHANGELOG.md`

### MS-0009 · 2026-11-05 · Tavolo e registro PX

- **Data:** 2026-11-05
- **PR:** #312
- **ADR:** —
- **Temi:** campagna tavolo px
- **Origine:** memoria del progetto, riga 9 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Tavolo: chi gioca quale PG è nella nota di memoria `registro-px-gruppo` *[nomi dei giocatori esclusi: dati personali, fuori dal repo per scelta del DM del 2026-11-12]*. PX e livelli: vedi Registro PX (PR #312).
- **Trovato nel repo:** `#312` → `plans/esperimenti/p16-inferred-2026-11-04/ARC09-DECISIONI.md`

### MS-0010 · 2026-10-18 · Schede PNG e villain (ADR-0091)

- **Data:** 2026-10-18
- **PR:** #241
- **ADR:** ADR-0091
- **Temi:** schede-png canone
- **Origine:** memoria del progetto, riga 10 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Schede PNG/villain: ADR-0091 (PR #241 unita su main il 2026-10-18): statblocco Difesa/Attacco/Statistiche/Capacità speciali/Tattiche, dossier a sezioni fisse, numeri solo nello statblocco. Tutte convertite; i 5 dossier di gruppo restano come sono. Tempestas = Bardo 12 / Stormsinger 2, 70 anni; Ozyrrandion drago verde adulto GS 14, ora nel sanctum di Zalkatar (scontro unico EL 16, volta ≥15 m). Cantitrici chieriche 8/barde 4 GS 12, Dana Chierica 12/Cantante Divina 3. Con #241 tutti gli INFERRED di contenuto sono chiusi (numeri da script ora [GENERATO]). Canone da applicare dal DM sul ramo di gruppo: Belkram morendo redento dice «sono in pace» e riconosce Thorik degno degli avi e portatore della Corona.
- **Trovato nel repo:** `#241` → `plans/CHANGELOG.md` · `ADR-0091` → `plans/adr/ADR-0091-la-scheda-del-png-ha-una-forma.md`

### MS-0011 · 2026-10-18 · Versione più potente e terrificante

- **Data:** 2026-10-18
- **PR:** —
- **ADR:** —
- **Temi:** regole preferenze
- **Origine:** memoria del progetto, riga 11 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Preferenzal DM (2026-10-18): versione più potente e terrificante, nell'ordine D&D 3.5, PF1e, SRD, con fonte e divergenza dall'SRD. Dal 9/11: solo se il numero si ricostruisce da una scheda legale.
- **Note di memoria:** `feedback-numeri-piu-forti-calcolati`

### MS-0012 · 2026-10-15 · Lettore e playtester completo, Bane di Thorik

- **Data:** 2026-10-15
- **PR:** #239
- **ADR:** —
- **Temi:** arc07 canone piani
- **Origine:** memoria del progetto, riga 12 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** PR #239 unita il 2026-10-15: PIANO-LETTORE-E-PLAYTESTER completo (ARC-07 DEF-1…DEF-5 al ciclo del master; DEF-5 senza INFERRED, D90-D92). Canone: Thorik ha il Bane contro Fauci di Aegis Fang dall'affresco A7 (serata 2026-09-25); patch di state.md §6 per il ramo di gruppo in /mnt/project-files/sessione-2026-10-15/, la applical DM. Prossimo: A3 di PIANO-MASTER-DEF (canone ARC-08 contro il tavolo), poi S1.
- **Trovato nel repo:** `#239` → `plans/CHANGELOG.md`
- **Fuori dal repo:** `/mnt/project-files/sessione-2026-10-15/` (cartella condivisa del progetto)
- **Solo qui:** patch state.md §6 in /mnt/project-files/sessione-2026-10-15/

### MS-0013 · 2026-10-18 · Domande developer dell'alto livello (ADR-0092)

- **Data:** 2026-10-18
- **PR:** #244
- **ADR:** ADR-0092
- **Temi:** misura qualita
- **Origine:** memoria del progetto, riga 13 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** PR #244 unita il 2026-10-18: domande developer dell'alto livello (ADR-0092), D1-D3 decise, default in CI (da ARC-08 in poi; i master ARC-07 restano invariati per D2). Misura: 13 → 24 rilievi sui 9 moduli, 6½ degli 11 nuovi sono difetti veri.
- **Trovato nel repo:** `#244` → `plans/PIANO-AVVENTURE-COMMUNITY-2026-10.md` · `ADR-0092` → `plans/adr/ADR-0092-le-domande-dell-alto-livello.md`
- **Note di memoria:** `ricerca-avventure-community`

### MS-0014 · 2026-10-18 · Quattro creature dalla WE RHoD

- **Data:** 2026-10-18
- **PR:** #247 #248
- **ADR:** —
- **Temi:** bestiario canone arc09
- **Origine:** memoria del progetto, riga 14 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** PR #247 e #248 unite il 2026-10-18: 4 creature ispirate alla WE RHoD (abishai azzurro GS 11, Spezzamente GS 12, Lucertola del tuono GS 10, Furia della Mano GS 10) canone in Bestiario/mostri/ senza INFERRED, usate in ARC-09 (tabella viaggio Day 31-42 e battaglia finale). D2 archivi chiusa per queste creature.
- **Trovato nel repo:** `#247` → `plans/CHANGELOG.md` · `#248` → `plans/STATO-E-ORDINE-DEI-PIANI.md`

### MS-0015 · 2026-10-18 · Giro developer/playtester/DM su ARC-07

- **Data:** 2026-10-18
- **PR:** #245
- **ADR:** —
- **Temi:** arc07 giro srd
- **Origine:** memoria del progetto, riga 15 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** PR #245 unita il 2026-10-18: giro developer/playtester/DM su ARC-07 DEF-1…5 (plans/esperimenti/giro-arc07-2026-10-18/), 29 decisioni DM applicate (scelta «Tutte»), righe di scala + «Se lo divinano», 9 discrepanze SRD corrette (VERIFICA-SRD.md). Fauci GS 12 (file -cr12), voce Treant di Adamantio. Aperti: patch state.md Cintura in /mnt/project-files/giro-arc07-2026-10-18/PATCH-STATE-MD.md (la applical DM); pf di Terros 345 vs 348 con Robustezza.
- **Trovato nel repo:** `#245` → `plans/CHANGELOG.md`
- **Fuori dal repo:** `/mnt/project-files/giro-arc07-2026-10-18/PATCH-STATE-MD.md` (cartella condivisa del progetto)
- **Note di memoria:** `srd-in-rete`

### MS-0016 · 2026-10-23 · Corpus della prosa italiana

- **Data:** 2026-10-23
- **PR:** #279
- **ADR:** —
- **Temi:** prosa corpus
- **Origine:** memoria del progetto, riga 16 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Corpus prosa: PDF, box e script in /mnt/project-files/corpus-prosa/ (mai nel repo); config per PDF = carattere del read-aloud. 2026-10-23 (PR #279, nota §7): +Dragons' Lair (download senza login, 21 avventure) e Chimera «Dove le profezie sbagliano» → 2.335 box IT, 34 titoli. Fasce --stile confermate (16 titoli: -mente med 6,1‰, gerundio 1,7‰). Need Games/Isola Illyon/Liber Liber fuori rete; archive.org raggiungibile ma non usato (copie non verificabili).
- **Fuori dal repo:** `/mnt/project-files/corpus-prosa/` (cartella condivisa del progetto)
- **Solo qui:** `#279` · 2026-10-23 PR #279 +Dragons' Lair 21 avventure e Chimera → 2.335 box IT, 34 titoli

### MS-0017 · 2026-10-19 · Rifacimento ARC-07 e cieco 8 a 8

- **Data:** 2026-10-19
- **PR:** #246 #249 #251
- **ADR:** —
- **Temi:** prosa cieco arc07
- **Origine:** memoria del progetto, riga 17 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** PR #249 unita su main il 2026-10-18 (rifacimento 5 DEF ARC-07 + giro2). Cieco del DM: 8 a 8 su 16, miglioramento non dimostrato. PR #251 unita il 2026-10-19 (prima della #246, fuori ordine): le 8 vecchie vincitrici rimesse intatte, lezione applicata agli altri box (dettagli sensoriali, nomi noti, monologhi interi; box impoveriti da 26 a 2 falsi positivi con ciclo_prosa.box_impoveriti della #246). Nomi noti rimessi = lettura della norma §2-ter, non voto (cieco diviso: coppie 5 vs 6, 10). Le 55 decisioni G2 applicate come «Tutte». Una PR in conflitto con main non fa partire la CI: guardare mergeable_state.
- **Trovato nel repo:** `#246` → `plans/CHANGELOG.md` · `#249` → `plans/CHANGELOG.md` · `#251` → `plans/PIANO-MASTER-DEF-ARC08-ARC09-STANDALONE.md`

### MS-0018 · 2026-10-19 · Riscrittura ARC-07 misurata contro le versioni di prima

- **Data:** 2026-10-19
- **PR:** #246 #249 #251
- **ADR:** —
- **Temi:** prosa arc07 regole
- **Origine:** memoria del progetto, riga 18 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** 2026-10-19 Il DM: rendere standard (#246 su main) e poi ricominciare la riscrittura di ARC-07 con tutte le norme nuove, misurando contro le versioni precedenti (tag prima-rifacimento-arc07, #249=2ee82472, #251=e0ce0e6). Ogni box nuovo entra solo se verdetto_misurato/box_impoveriti non lo peggiora; cieco nuovo su campione nuovo.
- **Trovato nel repo:** `#246` → `plans/CHANGELOG.md` · `#249` → `plans/CHANGELOG.md` · `#251` → `plans/PIANO-MASTER-DEF-ARC08-ARC09-STANDALONE.md` · `2ee82472` → `plans/esperimenti/a3-arc08/AUDIT-GIRI-STANDARD-2026-10-18.md` · `e0ce0e6` → `plans/esperimenti/giro3-arc07-2026-10-19/cancello.py`

### MS-0019 · 2026-10-19 · La prosa migliora solo se il DM la sceglie alla cieca (ADR-0093)

- **Data:** 2026-10-19
- **PR:** #246 #251
- **ADR:** ADR-0093
- **Temi:** prosa cieco adr
- **Origine:** memoria del progetto, riga 19 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** PR #246 unita il 2026-10-19 (ADR-0093, ancora «proposta»): la prosa migliora solo se il DM la sceglie alla cieca (14/20 riproporzionato). Decide prima la misura (§2-ter read-aloud-adulti: meno dettagli sensoriali o monologo spezzato = perde), al cieco solo le indecise + 4 controlli. ciclo_prosa.box_impoveriti è standard. Primo cieco ARC-07 8 a 8; dopo #251 resta 1 box su 26 (DEF-4 Scena 4, Thorgrim).
- **Trovato nel repo:** `#246` → `plans/CHANGELOG.md` · `#251` → `plans/PIANO-MASTER-DEF-ARC08-ARC09-STANDALONE.md` · `ADR-0093` → `plans/adr/ADR-0093-la-prosa-migliora-se-la-sceglie-il-dm-alla-cieca.md`

### MS-0020 · 2026-10-19 · Giro 3 ARC-07 e box congelati

- **Data:** 2026-10-19
- **PR:** #252
- **ADR:** —
- **Temi:** prosa cieco arc07
- **Origine:** memoria del progetto, riga 20 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** PR #252 (giro 3 ARC-07) unita il 2026-10-19 (8a6b1e1). Cieco del DM: nuova 5, vecchia 4 (soglia 7/9): non dimostrato; le 4 vecchie vincitrici rimesse e i 9 box votati in giro3/misure/CONGELATI.json (25 congelati totali). -mente ancora 0,6‰ vs 3,8-13,4‰ umano.
- **Trovato nel repo:** `#252` → `plans/esperimenti/giro4-arc07-2026-10-19/cancello.py` · `8a6b1e1` → `plans/CHANGELOG.md`

### MS-0021 · 2026-10-19 · Giro 4: DEF-4/DEF-5 per la serata

- **Data:** 2026-10-19
- **PR:** #254
- **ADR:** —
- **Temi:** arc07 serata giro
- **Origine:** memoria del progetto, riga 21 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** PR #254 (giro 4, 2026-10-19): DEF-4/DEF-5 per la serata sullo stato del ramo di gruppo; 6 letture a freddo, correzioni, regia con risorse del gruppo e tacche in volo; numeri senza fonte INFERRED con domande in plans/esperimenti/giro4-arc07-2026-10-19/DECISIONI-DM.md (+ DEF-5/). PDF serata in /mnt/project-files/sessione-notte-e-alba/. Skullcrusher resta file -cr12 col GS 14 nella Source; ERRATA §2.3 e ARC08-11-PONTE-ARRIVO da aggiornare.
- **Trovato nel repo:** `#254` → `plans/CHANGELOG.md`
- **Fuori dal repo:** `/mnt/project-files/sessione-notte-e-alba/` (cartella condivisa del progetto)

### MS-0022 · 2026-10-19 · Giro finale DEF-4/DEF-5 e simulazione del duello

- **Data:** 2026-10-19
- **PR:** #256
- **ADR:** —
- **Temi:** arc07 skullcrusher serata
- **Origine:** memoria del progetto, riga 22 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** PR #256 unita il 2026-10-19 (22162fc): giro finale su DEF-4/DEF-5 e booklet della serata (42/48 rilievi corretti, domande 28-33 in giro4/DECISIONI-DM.md). Il DM: Skullcrusher Adulto GS 14 + 2 wyvern (non il Vecchio). Simulazione duello in giro4/finale/SIMULAZIONE-DUELLO.md (~8 round, prima versione senza Risonanza/Ali e Passo d'Ombra; rifatta con tutti gli artefatti). validate_booklets --stampa boccia rimandi «(Dnn)» nel testo stampato.
- **Solo qui:** `#256` · `22162fc` · PR #256 unita 2026-10-19 (22162fc) 42/48 rilievi

### MS-0023 · 2026-10-19 · Duello con Skullcrusher il Vecchio e Zog'tar

- **Data:** 2026-10-19
- **PR:** #242 #257
- **ADR:** —
- **Temi:** arc07 skullcrusher canone
- **Origine:** memoria del progetto, riga 23 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** PR #257 unita il 2026-10-19 (45d1fcf): scelte del DM dopo simulazioni con tutti gli artefatti. Duello ARC-07 = Skullcrusher Vecchio + 2 wyvern EL 17 (D60 esteso al 13°), Virata al posto di Ghermire («la passata e il nome»: colpisce solo chi ha un nome, D71); la presa in bocca con caduta è di Fauci contro Thorik in ARC-08 (thread PR #242). Zog'tar: guardie che aiutano la CA, sacerdote nella tenda, >20 cariche di bacchetta = una tacca. Aperti: nome falso/silenzio, Virata da riscontrare su d20srd.
- **Trovato nel repo:** `#242` → `plans/CHANGELOG.md`
- **Solo qui:** `#257` · `45d1fcf` · PR #257 unita 2026-10-19 (45d1fcf) Skullcrusher Vecchio + 2 wyvern EL 17

### MS-0024 · 2026-10-19 · Skullcrusher sente i nomi attraverso la Catena

- **Data:** 2026-10-19
- **PR:** #258
- **ADR:** —
- **Temi:** arc07 skullcrusher canone
- **Origine:** memoria del progetto, riga 24 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** PR #258 unita il 2026-10-19 (7f508b9): Skullcrusher non chiede i nomi, li sente attraverso la Catena (runa gemella del corno di Grask fuori dalla tenda); chi non ha sentito lo chiama per epiteto; regia allineata al Vecchio EL 17. Aperto [INFERRED]: portata del sussurro. PDF finali in /mnt/project-files/sessione-notte-e-alba/.
- **Trovato nel repo:** `#258` → `plans/STATO-E-ORDINE-DEI-PIANI.md`
- **Fuori dal repo:** `/mnt/project-files/sessione-notte-e-alba/` (cartella condivisa del progetto)
- **Solo qui:** `7f508b9`

### MS-0025 · 2026-10-20 · Fauci in ARC-08: presa in bocca

- **Data:** 2026-10-20
- **PR:** #242
- **ADR:** ADR-0095
- **Temi:** arc08 fauci canone
- **Origine:** memoria del progetto, riga 25 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** PR #242 unita il 2026-10-20 (thread «Chiusura piano LETTORE-PLAYTESTER · F4»; standard del giro = ADR-0095, perché 0094 era già usato). Fauci in ARC-08: presa in bocca (presa migliorata, CA normale, niente AdO), solleva Thorik senza sforzo, Scalare CD 25 sul collo; cicatrice ancestrale da Aegis Fang, Fauci riconosce l'ascia e chiama Thorik «Portatore» (i nomi sono di Skullcrusher). Regola della casa PF1e Called Shots solo per questo scontro: occhio −10, ala −2. Aperti: D4-D6 (flashback pregen, risposte A3, censimento versioni), cosa succede sul collo, discesa da ala colpita (proposti 22,5 m).
- **Trovato nel repo:** `#242` → `plans/CHANGELOG.md` · `ADR-0095` → `plans/adr/ADR-0095-il-giro-ha-correzione-verifica-e-seconda-passata.md`

### MS-0026 · 2026-10-28 · Mappe a scala reale e barile sulla tenda

- **Data:** 2026-10-28
- **PR:** #261 #262 #292 #296
- **ADR:** —
- **Temi:** mappe arc07
- **Origine:** memoria del progetto, riga 26 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Mappe a scala reale (2026-10-21): PR #261 tenda di Zog'tar e campo, PR #262 altre 13 mappe ARC-07/09; simbolo 🎪 per i teli. PR #292 unita il 2026-10-28 (0a67e19): barile sulla tenda di Zog'tar, M7-C e M7-H; B16-B21 decise; B22-B25 decise dal DM il 2026-10-29 e unite con la PR #296 (21d4a8a), nessun INFERRED nel documento.
- **Trovato nel repo:** `#261` → `plans/esperimenti/barile-zogtar-2026-10-24/genera_mappe.py` · `#292` → `CHANGELOG.md` · `#296` → `CHANGELOG.md` · `0a67e19` → `plans/esperimenti/promozioni-2026-11-08/lista.tsv` · `21d4a8a` → `plans/esperimenti/promozioni-2026-11-08/lista.tsv`
- **Note di memoria:** `mappe-scala-reale`
- **Solo qui:** `#262`

### MS-0027 · 2026-10-21 · Skill scrittura-italiana come eccezione (ADR-0097)

- **Data:** 2026-10-21
- **PR:** #260
- **ADR:** ADR-0097
- **Temi:** prosa adr contratto-seme
- **Origine:** memoria del progetto, riga 27 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** PR #260 unita il 2026-10-21 (e639efa, ADR-0097 accettata): skill esterna scrittura-italiana (CC BY-SA, commit e397599, mai nel repo) usata solo come eccezione via references/scrittura-italiana-eccezione.md (documenti-regole in gioco, testi non capiti, Gulpease <60); colonna `Gulp.` in misura_craft --stile. Cieco DEF-4/DEF-5: nuova 10, vecchia 3 (soglia esatta); perse le 2 del «grigio» di Zog'tar. Handout DM/giocatore del contratto del Seme in /mnt/project-files/contratto-seme/; dissolvi superiore = regola 3.5 (CD 20, l'anticipo speso resta), scritto nella clausola 8; handout da portare in ARC07-HANDOUTS.
- **Trovato nel repo:** `#260` → `plans/CHANGELOG.md` · `ADR-0097` → `plans/adr/ADR-0097-scrittura-italiana-entra-come-eccezione.md` · `e397599` → `plans/adr/ADR-0097-scrittura-italiana-entra-come-eccezione.md`
- **Fuori dal repo:** `/mnt/project-files/contratto-seme/` (cartella condivisa del progetto)
- **Solo qui:** `e639efa`

### MS-0028 · 2026-10-22 · Ricerca sulla qualità misurabile

- **Data:** 2026-10-22
- **PR:** #264
- **ADR:** —
- **Temi:** prosa misura qualita
- **Origine:** memoria del progetto, riga 28 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** PR #264 (2026-10-22, lotto 7 di AVVENTURE-COMMUNITY): ricerca sulla qualità misurabile (plans/RICERCA-QUALITA-MISURABILE-2026-10.md). 17 misure di prosa provate sui 38 voti ciechi del DM: nessuna lo prevede (vincono le versioni con più possessivi, p 0,057), quindi niente cancelli di prosa nuovi. 7a: `cieco_versioni` accetta etichette del perché (`7 B goffo spiega`, dieci da LAMP/TTCW). 7b: D18-D21 in domande_developer (domanda della scena, scelta con conseguenza, presagio del boss, rete indizi marcata `<!-- conclusione C1 -->`/`<!-- indizio C1 -->`), cancello solo sui master nuovi, 30 residui. 7c fronti/orologi in attesa del DM.
- **Trovato nel repo:** `#264` → `plans/STATO-E-ORDINE-DEI-PIANI.md`

### MS-0029 · 2026-10-23 · Rete del container: Hugging Face

- **Data:** 2026-10-23
- **PR:** —
- **ADR:** —
- **Temi:** ambiente rete
- **Origine:** memoria del progetto, riga 29 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Hugging Face dal container: funziona dal 2026-10-22, ma con HF_HUB_DISABLE_XET=1. Dal 2026-10-23 l'ambiente apre anche xethub, pytorch, SRD 3.5/PF1e, LanguageTool, Debian, typst.Ricerca web: se Firecrawl manca, WebSearch/WebFetch/curl via proxy.
- **Note di memoria:** `hugging-face-rete` · `ricerca-web-senza-firecrawl`

### MS-0030 · 2026-10-23 · Stanza contro spaCy

- **Data:** 2026-10-23
- **PR:** #264 #270
- **ADR:** —
- **Temi:** prosa sintassi misura
- **Origine:** memoria del progetto, riga 30 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** PR #270 unita il 2026-10-23 nel ramo della #264, su main con la #264 (bfe0e39): Stanza contro spaCy (anche spaCy lg, peggio del md; tratti esterni Stanza + perplessità Qwen2.5-0.5B in sintassi/stanza/tratti-esterni.json). Stanza non vince (precisione dei calchi 87% contro 90%, calibrazione più debole, 50-100 volte più lento), quindi misura_sintassi resta con spaCy. Su 54 coppie votate nessuna misura sintattica passa Bonferroni. Segnalato: in riscrittura/ESITO-VOTO.md B08 la vince N, non V.
- **Trovato nel repo:** `#264` → `plans/STATO-E-ORDINE-DEI-PIANI.md` · `#270` → `plans/STATO-E-ORDINE-DEI-PIANI.md` · `bfe0e39` → `plans/STATO-E-ORDINE-DEI-PIANI.md`

### MS-0031 · 2026-10-22 · Watabou dal container

- **Data:** 2026-10-22
- **PR:** —
- **ADR:** —
- **Temi:** mappe citta
- **Origine:** memoria del progetto, riga 31 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Watabou pilotabile dal container dal 2026-10-22: piante Rethmar/Dauth/Channathgate in /mnt/project-files/mappe-valle-2026-10-22/watabou/.
- **Fuori dal repo:** `/mnt/project-files/mappe-valle-2026-10-22/watabou/` (cartella condivisa del progetto)
- **Note di memoria:** `watabou-generatore`

### MS-0032 · 2026-10-22 · Città della valle e taglie

- **Data:** 2026-10-22
- **PR:** #269 #271 #272
- **ADR:** —
- **Temi:** mappe citta canone
- **Origine:** memoria del progetto, riga 32 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Città della valle (PR #269, #271, #272 su main il 2026-10-22): entrano solo le piante del generatore nostro, non Watabou. Taglie scelte dal DM per reggere l'orda di ~10.000: Rethmar capitale ~18.000 ab., 110 ha, mura 4,3 km senza fossato; Dauth ~7.000, 42 ha, murata sullo sperone; Channathgate città aperta ~25.000, 250 ha, la più popolosa. Aperta: guarnigione nanica di Dauth.
- **Trovato nel repo:** `#269` → `plans/STATO-E-ORDINE-DEI-PIANI.md` · `#271` → `plans/STATO-E-ORDINE-DEI-PIANI.md` · `#272` → `plans/STATO-E-ORDINE-DEI-PIANI.md`

### MS-0033 · 2026-11-09 · Piattaforma a tre canali

- **Data:** 2026-11-09
- **PR:** #273 #353 #359
- **ADR:** ADR-0099
- **Temi:** piattaforma ci
- **Origine:** memoria del progetto, riga 33 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Piattaforma (ADR-0099, PR #273): tre canali Debian, Python 3.13. PR #353 unita il 2026-11-08 (125e535): ruff, uv, converters/ stable; xdist in testing fino al 22/11; ruleset da aggiornare dal DM. Job Python 3.14 non bloccante dal 2026-11-09 (#359).
- **Trovato nel repo:** `#273` → `plans/CHANGELOG.md` · `#353` → `plans/esperimenti/promozioni-2026-11-08/MISURE.md` · `#359` → `plans/esperimenti/python-314-2026-11-09/MISURE.md` · `ADR-0099` → `plans/adr/ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md`
- **Note di memoria:** `piattaforma-promozioni-stable` · `piattaforma-di-sviluppo`
- **Solo qui:** `125e535`

### MS-0034 · 2026-10-23 · Rilascio v1.0.0

- **Data:** 2026-10-23
- **PR:** #275
- **ADR:** —
- **Temi:** rilasci documentazione
- **Origine:** memoria del progetto, riga 34 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Rilasci: PR #275 unita il 2026-10-23, v1.0.0 pubblicata (skill riproducibili, SHA256SUMS, Sigstore). Rilasciare = PR con `## [X.Y.Z]` in CHANGELOG.md e `__version__`; ogni cambio di superficie pubblica va in «Non rilasciato». Architettura in docs/ARCHITETTURA.md (20 diagrammi Mermaid, poi 26).
- **Trovato nel repo:** `#275` → `plans/CHANGELOG.md`

### MS-0035 · 2026-10-23 · Merge passato al thread padre

- **Data:** 2026-10-23
- **PR:** —
- **ADR:** —
- **Temi:** regole pr
- **Origine:** memoria del progetto, riga 35 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Regolal DM 2026-10-23: a CI verde il thread figlio avvisa i thread interessati e passa il merge al thread padre, che tiene la lista delle PR aperte.
- **Note di memoria:** `chiusura-pr-dai-thread-figli`

### MS-0036 · 2026-10-23 · Pipeline prova-1, modello di preferenza e lotto 7

- **Data:** 2026-10-23
- **PR:** #285 #286
- **ADR:** ADR-0102
- **Temi:** prosa misura canone
- **Origine:** memoria del progetto, riga 36 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** 2026-10-23 voto DM pipeline prova-1: pipeline 4/orig 1/pari 1 (non dimostrato); modello di preferenza passa SOGLIA (0,661 su 59, 5/5 in prospettiva) → `migliora` tiene l'originale se la migliore < 0,5. Aperta per il DM: i voti ciechi premiano i possessivi, contro italiano-nativo §1. ADR-0102 va al thread schede PNG. Poi PR #285 unita il 2026-10-23 (f2da2512): lotto 7 chiuso, D4 schede ARC-08 al Bestiario (nella #286), D5 possessivo vietato solo su corpo/cose addosso, D6 fronti e orologi canone da ARC-08 (`ARCnn-FRONTI.yaml` in CI, orologio a tempo con `unita`).
- **Trovato nel repo:** `#286` → `plans/CHANGELOG.md` · `ADR-0102` → `plans/adr/ADR-0102-lo-stile-delle-piante-e-i-generatori-delle-citta-nel-repo.md`
- **Solo qui:** `#285` · `f2da2512` · PR #285 unita 2026-10-23 (f2da2512) lotto 7 chiuso

### MS-0037 · 2026-10-23 · P15 chiuso: CHANGELOG a 5 colonne

- **Data:** 2026-10-23
- **PR:** #283
- **ADR:** —
- **Temi:** piani ci
- **Origine:** memoria del progetto, riga 37 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** PR #283 unita il 2026-10-23: P15 chiuso (intestazioni piani = INDEX, CHANGELOG a 5 colonne con controllo in check_plans_discipline.py, RECUPERO D3/D4 spostate in RIPRESA-PR D2/D11; §4 a 14 aperte).
- **Trovato nel repo:** `#283` → `plans/CHANGELOG.md`

### MS-0038 · 2026-10-23 · Inventario Gemini/AI Studio

- **Data:** 2026-10-23
- **PR:** #284
- **ADR:** —
- **Temi:** inventario
- **Origine:** memoria del progetto, riga 38 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Inventario Gemini/AI Studio contro il repo: PR #284 unita il 2026-10-23, D1-D6 al DM.
- **Note di memoria:** `inventario-gemini-aistudio`
- **Solo qui:** `#284` · Inventario Gemini PR #284

### MS-0039 · 2026-10-24 · Archi senza testo: censimento e decisioni

- **Data:** 2026-10-24
- **PR:** #287 #290
- **ADR:** —
- **Temi:** archi censimento
- **Origine:** memoria del progetto, riga 39 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** PR #287 unita il 2026-10-23 (censimento file non markdown archi 00-10, arco 05 trascritto). D1-D12 decise dal DM il 2026-10-24, PR #290 unita (b1500ca1): cronaca corretta, P28 chiuso, testi altrui in */_testi-altrui/, P30 aperto su P30-a.
- **Trovato nel repo:** `#287` → `plans/STATO-E-ORDINE-DEI-PIANI.md`
- **Note di memoria:** `archi-senza-testo`
- **Solo qui:** `#290` · `b1500ca1` · D1-D12 decise 2026-10-24, PR #290 (b1500ca1) P28 chiuso, _testi-altrui, P30-a

### MS-0040 · 2026-10-29 · Personaggi in posa con l'AI (ADR-0104)

- **Data:** 2026-10-29
- **PR:** —
- **ADR:** ADR-0015 ADR-0104
- **Temi:** immagini adr
- **Origine:** memoria del progetto, riga 40 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Personaggi in posa con l'AI (2026-10-29): esiste già catena testo-solo (ADR-0015/0019, GUIDA-IMMAGINI, comfyui_batch), manca posa/identità da immagine; ADR-0104 proposta, D1-D4 al DM.
- **Trovato nel repo:** `ADR-0015` → `plans/adr/ADR-0015-standard-prompt-immagine.md` · `ADR-0104` → `plans/PIANO-STANDARD-STAMPA.md`
- **Note di memoria:** `immagini-personaggi-in-posa`

### MS-0041 · 2026-10-31 · Standard di stampa (ADR-0105, ADR-0106)

- **Data:** 2026-10-31
- **PR:** #295 #298
- **ADR:** ADR-0105 ADR-0106
- **Temi:** stampa booklet mappe
- **Origine:** memoria del progetto, riga 41 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Standard di stampa: PR #295 unita il 2026-10-29 (fe93e5b; ADR-0105 con D5 = appendice delle creature + tattica nell'incontro). PR #298 unita il 2026-10-31 (ae8d1884): ADR-0106, ogni mappa in pianta da stampa, nessun disegno a caratteri stampato nei booklet (validate_booklets), schemi da render_schemi.py. Piano STANDARD-STAMPA ancora in corso.
- **Trovato nel repo:** `#295` → `plans/CHANGELOG.md` · `#298` → `plans/CHANGELOG.md` · `ADR-0105` → `plans/adr/ADR-0105-ogni-creatura-esce-nello-stesso-riquadro.md` · `ADR-0106` → `plans/adr/ADR-0106-ogni-mappa-si-stampa-in-pianta.md` · `fe93e5b` → `plans/esperimenti/promozioni-2026-11-08/lista.tsv`
- **Note di memoria:** `riquadro-creature-booklet`
- **Solo qui:** `ae8d1884`

### MS-0042 · 2026-10-30 · Cuore della Montagna: schieramento dei nani

- **Data:** 2026-10-30
- **PR:** —
- **ADR:** —
- **Temi:** mappe arc08 canone
- **Origine:** memoria del progetto, riga 42 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Cuore della Montagna (2026-10-30): 90 nani schierati verso la porta (centro pesante, ali piegate), numeri invariati; allineata anche ARC-08 MAPPA 5.
- **Note di memoria:** `cuore-montagna-nani`

### MS-0043 · 2026-10-31 · Regola: vince la decisione senza regressione

- **Data:** 2026-10-31
- **PR:** —
- **ADR:** —
- **Temi:** regole decisioni
- **Origine:** memoria del progetto, riga 43 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Regolal DM 2026-10-31: tra decisioni che si superano vince quella senza regressione misurabile, i dubbi vanno a card con la consigliata. Voci ⬜ dell'indice §0 lavorate un thread alla volta.
- **Note di memoria:** `decisioni-superate-regressione`

### MS-0044 · 2026-11-02 · Stand alone Il Giardino di Sale e Calce

- **Data:** 2026-11-02
- **PR:** #301
- **ADR:** —
- **Temi:** stand-alone
- **Origine:** memoria del progetto, riga 44 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Stand alone «Il Giardino di Sale e Calce» dalla chat Gemini: PR #301 unita il 2026-11-02 (2cf8a0d): modulo 3.5 a Rethmar e PF1e a Qasr al-Milah; resta un tavolo vero.
- **Trovato nel repo:** `#301` → `plans/CHANGELOG.md` · `2cf8a0d` → `plans/esperimenti/promozioni-2026-11-08/lista.tsv`
- **Note di memoria:** `standalone-giardino-sale-calce`

### MS-0045 · 2026-11-01 · Drappo e Palio misurati

- **Data:** 2026-11-01
- **PR:** #302
- **ADR:** —
- **Temi:** stand-alone misura
- **Origine:** memoria del progetto, riga 45 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Drappo/Palio misurati (2026-11-01): il Drappo deriva dal Palio, 0 frasi in comune, 62% dell'impianto condiviso; PR #302 unita (229adc6) con lo spostamento del Drappo in 10-stand-alone/Il-Drappo-di-Tarsilia e i rimandi nei due sensi.
- **Trovato nel repo:** `#302` → `plans/CHANGELOG.md` · `229adc6` → `plans/esperimenti/promozioni-2026-11-08/lista.tsv`
- **Note di memoria:** `drappo-palio-genealogia`

### MS-0046 · 2026-11-03 · Fork e upstream EarlRagnar78

- **Data:** 2026-11-03
- **PR:** #33
- **ADR:** —
- **Temi:** fork git
- **Origine:** memoria del progetto, riga 46 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Fork: gsamuele78/RumblingStone è fork di EarlRagnar78/RumblingStone. Il DM (2026-11-02): PR dal fork verso EarlRagnar78, in conflitto vince il fork; merge su EarlRagnar78 solo col sì del DM e a fork stabile. Il 2026-11-03 la PR #33 su EarlRagnar78 (59ff922) ha riallineato i due main, alberi identici.
- **Trovato nel repo:** `#33` → `plans/adr/ADR-0075-il-ciclo-del-master-vale-per-ogni-piano.md`
- **Note di memoria:** `fork-e-upstream`
- **Solo qui:** `59ff922` · 59ff922

### MS-0047 · 2026-11-03 · Serata del 2026-11-02 e booklet v5

- **Data:** 2026-11-03
- **PR:** #305
- **ADR:** —
- **Temi:** serata booklet arc07
- **Origine:** memoria del progetto, riga 47 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Serata 2026-11-02 (il DM): si riparte dal volo sul campo, pozioni di Kettra fatte, si rigioca lo sgancio del barile. PR #305: barile cucito in DEF-4 Scene 6/9/10/11 + Echo Ledger, riga in DEF-5, regia «dal barile al drago», colophon v2. PDF in /mnt/project-files/sessione-2026-11-02/. Ramo di gruppo fermo alla sessione 4 (25/09): patch Bane (10-15), Cintura (10-18) e canone Belkram mai applicate. In locale typst 0.15.1 va scaricato nello scratchpad (install in /usr/local/bin negato). Poi (2026-11-03) booklet v5 con cap. II «Chi c'è stanotte» (chi è/vuole/aspetto/ritratto/scheda + mappe M7-C/M7-H), barile cap. III, manifest `"schede": "entrambe"` (scheda nel capitolo E appendice, il DM lo vuole); CI verde su 651cf82.
- **Trovato nel repo:** `#305` → `plans/CHANGELOG.md`
- **Fuori dal repo:** `/mnt/project-files/sessione-2026-11-02/` (cartella condivisa del progetto)
- **Solo qui:** `651cf82` · PDF /mnt/project-files/sessione-2026-11-02/ · 651cf82

### MS-0048 · 2026-11-02 · Booklet pronto solo dopo lettura da DM

- **Data:** 2026-11-02
- **PR:** —
- **ADR:** —
- **Temi:** regole booklet
- **Origine:** memoria del progetto, riga 48 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Feedback del DM 2026-11-02: booklet pronto solo dopo lettura da DM scena per scena.
- **Note di memoria:** `booklet-letto-da-dm`

### MS-0049 · 2026-11-03 · Usabilità al tavolo (ADR-0107, ADR-0108)

- **Data:** 2026-11-03
- **PR:** #305 #306
- **ADR:** ADR-0107 ADR-0108
- **Temi:** booklet adr usabilita
- **Origine:** memoria del progetto, riga 49 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Usabilità al tavolo: PR #306 unita il 2026-11-03 (47489fb) con dentro la #305. ADR-0107 e ADR-0108 accettate: chi_si_incontra+entrambe in 6 booklet (Terros escluso), cancelli in ogni skill, NLI provata e non adottata. Card al DM: 4 conti dei master all'SRD.
- **Trovato nel repo:** `#305` → `plans/CHANGELOG.md` · `#306` → `plans/CHANGELOG.md` · `ADR-0107` → `plans/adr/ADR-0107-chi-si-incontra-sta-nel-capitolo.md` · `ADR-0108` → `plans/adr/ADR-0108-i-cancelli-deterministici-stanno-in-ogni-skill.md` · `47489fb` → `plans/esperimenti/promozioni-2026-11-08/lista.tsv`
- **Note di memoria:** `usabilita-al-tavolo`

### MS-0050 · 2026-11-03 · Documentazione dopo la #306

- **Data:** 2026-11-03
- **PR:** #306 #307 #308 #309
- **ADR:** —
- **Temi:** documentazione
- **Origine:** memoria del progetto, riga 50 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Documentazione dopo la #306: PR #307 unita il 2026-11-03 (90db0f7), allineata a #308 e #309 (ARCHITETTURA 26 diagrammi, §10.1/§11-§13/§16/§18/§19; README 107 ADR; GUIDA-BOOKLET-E-PDF). Ogni PR che aggiunge una riga a plans/CHANGELOG.md rigenera MEMORIA.md.
- **Trovato nel repo:** `#306` → `plans/CHANGELOG.md` · `#307` → `plans/CHANGELOG.md` · `#308` → `plans/CHANGELOG.md` · `#309` → `plans/CHANGELOG.md` · `90db0f7` → `plans/esperimenti/promozioni-2026-11-08/lista.tsv`

### MS-0051 · 2026-11-03 · Tecnica scartata: rifarla con configurazione rigorosa

- **Data:** 2026-11-03
- **PR:** #308 #309
- **ADR:** —
- **Temi:** regole misura
- **Origine:** memoria del progetto, riga 51 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Feedback del DM 2026-11-03: una tecnica scartata va rifatta con configurazione rigorosa e rimisurata; ciò che un controllo trova si corregge e il controllo diventa cancello (PR #308, PR #309 unita 008c07c, NLI fedeltà in ciclo_prosa).
- **Trovato nel repo:** `#308` → `plans/CHANGELOG.md` · `#309` → `plans/CHANGELOG.md` · `008c07c` → `plans/esperimenti/promozioni-2026-11-08/lista.tsv`
- **Note di memoria:** `feedback-configurazione-rigorosa`

### MS-0052 · 2026-11-07 · P16 marcature INFERRED da 240 a 25

- **Data:** 2026-11-07
- **PR:** #310 #311 #313
- **ADR:** —
- **Temi:** inferred marcature
- **Origine:** memoria del progetto, riga 52 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** P16 marcature INFERRED: 240 → 25 aperte (#310, #311 unite; #313 con i lotti 3-5 unita il 2026-11-07). Le 25 restanti sono righe di regole. Termine ufficiale «Sbilanciare», mai «sgambetto».
- **Trovato nel repo:** `#310` → `Bestiario/pregen-pcgen/Myconid Sovereign - Monster Stat Block - Kassoon.com_files/js.js` · `#311` → `plans/esperimenti/p16-inferred-2026-11-04/ARC07-DECISIONI.md` · `#313` → `plans/CHANGELOG.md`
- **Note di memoria:** `p16-marcature-inferred`

### MS-0053 · 2026-11-04 · Card chiuse solo se risolte

- **Data:** 2026-11-04
- **PR:** —
- **ADR:** —
- **Temi:** regole card
- **Origine:** memoria del progetto, riga 53 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Regolal DM 2026-11-04: card chiuse solo se già fatte/risolte/superate (con prova).
- **Note di memoria:** `card-solo-se-risolte`

### MS-0054 · 2026-11-05 · Registro PX completato al 25/09

- **Data:** 2026-11-05
- **PR:** #312
- **ADR:** —
- **Temi:** campagna px
- **Origine:** memoria del progetto, riga 54 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Registro PX = CalcoloPuntiEperienza-current.ods (+ campaign/REGISTRO-PX.md), completato fino al 25/09 con le card del DM del 2026-11-05 (PR #312): Th/To/Ar al 14° fermi a 104.999, Hella 86.354 passa nella notte di DEF-4. Storia giocata archi 00-06 in plans/esperimenti/p16-inferred-2026-11-04/STORIA-ARCHI-00-06.md.
- **Trovato nel repo:** `#312` → `plans/esperimenti/p16-inferred-2026-11-04/ARC09-DECISIONI.md`
- **Note di memoria:** `registro-px-gruppo`
- **Solo qui:** STORIA-ARCHI-00-06.md

### MS-0055 · 2026-11-05 · Indice §0 al 4-5 novembre

- **Data:** 2026-11-05
- **PR:** #300 #310 #311 #312
- **ADR:** ADR-0114
- **Temi:** piani inferred
- **Origine:** memoria del progetto, riga 55 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Indice §0 (2026-11-04/05): #300 unita (8d4bb89, P17/P18/P26); P16 con #310 (ARC-08 109→11), #311 (mare a 520 m, ARC-07 70→1), #312 (fcf6642): 61 aperte sul repo. RECUPERO D5 rifatta col criterio del DM: 2 card aperte. Card «guida agenti» ritirata l'8/11: superata da ADR-0114 (esempi in evals/, testo letto = dato).
- **Trovato nel repo:** `#310` → `Bestiario/pregen-pcgen/Myconid Sovereign - Monster Stat Block - Kassoon.com_files/js.js` · `#311` → `plans/esperimenti/p16-inferred-2026-11-04/ARC07-DECISIONI.md` · `#312` → `plans/esperimenti/p16-inferred-2026-11-04/ARC09-DECISIONI.md` · `ADR-0114` → `plans/adr/ADR-0114-ogni-prompt-ha-una-scheda-e-le-sue-prove.md` · `8d4bb89` → `plans/esperimenti/p16-inferred-2026-11-04/ARC08-DECISIONI.md` · `fcf6642` → `plans/esperimenti/p16-inferred-2026-11-04/ARC09-DECISIONI.md`
- **Solo qui:** `#300` · #300 unita (8d4bb89, P17/P18/P26) · Card guida agenti ritirata l'8/11 superata da ADR-0114

### MS-0056 · 2026-11-07 · Standard marcature INFERRED (ADR-0109)

- **Data:** 2026-11-07
- **PR:** #314
- **ADR:** ADR-0109
- **Temi:** inferred adr
- **Origine:** memoria del progetto, riga 56 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Standard marcature INFERRED (2026-11-07, PR #314): ADR-0109, A/B 11 meglio/4 peggio, P16 a 0, migrazione ACCEPTED→CANONE e controlla_marche.py fatti; resta card statblock potenziati.
- **Trovato nel repo:** `#314` → `plans/PIANO-SISTEMI-DI-GIOCO-PLUGIN.md` · `ADR-0109` → `plans/adr/ADR-0109-una-marcatura-sola-e-il-dm-decide-il-canone.md`
- **Note di memoria:** `standard-marcature-inferred`

### MS-0057 · 2026-11-09 · Regolamenti plugin e motore (ADR-0111, ADR-0112)

- **Data:** 2026-11-09
- **PR:** #355 #361
- **ADR:** ADR-0111 ADR-0112
- **Temi:** motore plugin
- **Origine:** memoria del progetto, riga 57 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Regolamenti plugin ADR-0111 e motore ADR-0112: tutto su main (L0-L8, F0-F6, #355, #361 19c8670); piano chiuso il 9/11.
- **Trovato nel repo:** `#361` → `plans/esperimenti/plugin-regole-2026-11-09/RAPPORTO.md` · `ADR-0111` → `plans/adr/ADR-0111-il-sistema-di-gioco-e-un-plugin-di-dati.md` · `ADR-0112` → `plans/adr/ADR-0112-il-motore-e-agnostico-e-le-regole-d20-sono-dati-e-formule.md`
- **Note di memoria:** `regolamenti-plugin-cronologia` · `sistemi-di-gioco-plugin`
- **Solo qui:** `#355` · `19c8670`

### MS-0058 · 2026-11-08 · Regola: si parte dallo standard di fatto

- **Data:** 2026-11-08
- **PR:** —
- **ADR:** —
- **Temi:** regole dipendenze
- **Origine:** memoria del progetto, riga 58 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Regolal DM 2026-11-08 (codice, mappe, storia, editoria, booklet): si parte dallo standard de facto, il fatto in casa entra solo se la misura boccia lo standard (motivo nell'ADR); librerie dentro il pacchetto (modello iemod-fetch). Librerie oltre la stdlib solo se standard di fatto e la misura dice che migliorano (D1 del motore: simpleeval e fastjsonschema dentro; pydantic fuori perché non prende un difetto in più).
- **Note di memoria:** `feedback-standard-di-fatto`

### MS-0059 · 2026-11-07 · Termini ufficiali, razze PF1e e oggetti unici

- **Data:** 2026-11-07
- **PR:** #314 #315 #316 #317 #318 #319
- **ADR:** ADR-0110
- **Temi:** regole lessico canone
- **Origine:** memoria del progetto, riga 59 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** 2026-11-07: #315, #314, #316 (ADR-0110) e #318 (eae2126: fase 5 ARC-07/08, 37 razze PF1e tipo «razza» per il plugin #317) unite. A/B rifatta C10/C11/C16: 2 inventati non marcati contro 15/12. Oggetti unici in campaign/OGGETTI-DELLA-CAMPAGNA.md (esito `campagna` del controllo). Schede dei 152 termini sconosciuti con scelta del DM: artifact K9QvJMTuxvwK7mBPxF2fuD (db: termini, scelte); PR #319 le applica. Criterio Il DM: termine sconosciuto → SRD → 3.5 → PF1e.
- **Trovato nel repo:** `#314` → `plans/PIANO-SISTEMI-DI-GIOCO-PLUGIN.md` · `#315` → `skills/forgotten-realms-lore/references/fr-feats.md` · `#316` → `plans/PIANO-SISTEMI-DI-GIOCO-PLUGIN.md` · `#318` → `plans/PIANO-SISTEMI-DI-GIOCO-PLUGIN.md` · `#319` → `plans/PIANO-PIATTAFORMA-DI-SVILUPPO.md` · `ADR-0110` → `plans/adr/ADR-0110-i-termini-ufficiali-hanno-una-tabella-e-un-cancello.md` · `eae2126` → `plans/esperimenti/promozioni-2026-11-08/lista.tsv`
- **Note di memoria:** `fonti-nomi-italiani-regole`
- **Solo qui:** `#317` · 152 termini sconosciuti artifact K9QvJMTuxvwK7mBPxF2fuD; PR #319

### MS-0060 · 2026-11-07 · Indici dei talenti 3.5/PF1e

- **Data:** 2026-11-07
- **PR:** #319 #328
- **ADR:** —
- **Temi:** regole talenti
- **Origine:** memoria del progetto, riga 60 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Talenti 3.5/PF1e (#319-#328, 2026-11-07): indici tsv, sconosciuti 0, cricchetto CI a 0.
- **Trovato nel repo:** `#319` → `plans/PIANO-PIATTAFORMA-DI-SVILUPPO.md`
- **Note di memoria:** `talenti-indici-2026-11-07`
- **Solo qui:** `#328` · Talenti #319-#328 indici tsv sconosciuti 0 cricchetto

### MS-0061 · 2026-11-08 · Prompt a schede (ADR-0114)

- **Data:** 2026-11-08
- **PR:** #339 #343
- **ADR:** ADR-0114
- **Temi:** prompt skill
- **Origine:** memoria del progetto, riga 61 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Standard dei prompt a schede: PR #339 unita il 2026-11-08 (d0cc674, ADR-0114): GUIDA-SCHEDE-PROMPT, 54 prove in skills/*/evals/, prove_skill.py. Lotto 2: PR #343 unita (A/B 32→30 inventati; ADR-0114 accettata). Resta: avvisi check_schede bloccanti dopo 2 settimane.
- **Trovato nel repo:** `ADR-0114` → `plans/adr/ADR-0114-ogni-prompt-ha-una-scheda-e-le-sue-prove.md` · `d0cc674` → `plans/esperimenti/promozioni-2026-11-08/lista.tsv`
- **Note di memoria:** `standard-prompt-a-schede`
- **Solo qui:** `#339` · `#343` · PR #339 (d0cc674 ADR-0114) 54 prove skills/*/evals, prove_skill.py; lotto 2 PR #343 A/B 32→30 · #343

### MS-0062 · 2026-11-08 · Strumenti binari da PyPI (ADR-0116)

- **Data:** 2026-11-08
- **PR:** #338 #341 #342
- **ADR:** ADR-0113 ADR-0116
- **Temi:** piattaforma strumenti
- **Origine:** memoria del progetto, riga 62 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Strumenti binari: ADR-0113 (mise, #338/#341) superata da ADR-0116 (PR #342, 29056bf): typst e pdfimpose da PyPI, mise/Renovate/strumenti.py tolti, bundle_offline.py nel rilascio. Check richiesti su main = Validate + Build skill packages.
- **Trovato nel repo:** `#338` → `plans/adr/ADR-0113-gli-strumenti-binari-si-installano-da-un-lockfile.md` · `#341` → `plans/CHANGELOG.md` · `#342` → `plans/CHANGELOG.md` · `ADR-0113` → `plans/adr/ADR-0113-gli-strumenti-binari-si-installano-da-un-lockfile.md` · `ADR-0116` → `plans/adr/ADR-0116-typst-si-installa-da-pypi.md` · `29056bf` → `plans/esperimenti/promozioni-2026-11-08/MISURE.md`
- **Note di memoria:** `strumenti-binari-lockfile`

### MS-0063 · 2026-11-08 · Roadmap unica del motore

- **Data:** 2026-11-08
- **PR:** —
- **ADR:** —
- **Temi:** roadmap
- **Origine:** memoria del progetto, riga 63 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Roadmap unica: /mnt/project-files/roadmap-motore-2026-11-08/DECISIONI-E-ROADMAP.md.
- **Fuori dal repo:** `/mnt/project-files/roadmap-motore-2026-11-08/DECISIONI-E-ROADMAP.md` (cartella condivisa del progetto)
- **Solo qui:** Roadmap unica DECISIONI-E-ROADMAP.md

### MS-0064 · 2026-11-10 · Merge del 10 novembre e blocco 1

- **Data:** 2026-11-10
- **PR:** #363 #364 #365 #366 #367 #368
- **ADR:** ADR-0118 ADR-0120 ADR-0122
- **Temi:** pr motore
- **Origine:** memoria del progetto, riga 64 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** 2026-11-10 su main: #364 (ADR-0118), #363, #365, #367, #366, #368 (f65d78e, ADR-0120 «d» eufonica in testing fino al 24/11). Blocco 1 chiuso; prossimo 1-bis standard del volume (ADR-0122).
- **Trovato nel repo:** `#363` → `plans/CHANGELOG.md` · `#364` → `plans/CHANGELOG.md` · `#365` → `plans/CHANGELOG.md` · `ADR-0118` → `plans/adr/ADR-0118-un-numero-entra-solo-se-la-regola-lo-calcola.md` · `ADR-0120` → `plans/adr/ADR-0120-la-d-eufonica-si-misura-con-una-regex-tarata-su-languagetool.md` · `f65d78e` → `plans/adr/ADR-0121-un-plugin-di-regole-si-misura-contro-la-fonte.md`
- **Note di memoria:** `thread-padre-pr` · `blocco1-scelte-8-11`
- **Solo qui:** `#366` · `#367` · `#368` · `ADR-0122` · 2026-11-10 #364 #363 #365 #367 #366 #368 (f65d78e ADR-0120) · #367 · Blocco 1 chiuso; prossimo 1-bis standard del volume ADR-0122

### MS-0065 · 2026-11-10 · Milestone v1.1.0-v1.5.0

- **Data:** 2026-11-10
- **PR:** —
- **ADR:** —
- **Temi:** roadmap milestone
- **Origine:** memoria del progetto, riga 65 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Milestone GitHub v1.1.0…v1.5.0 fissate il 2026-11-10.
- **Note di memoria:** `milestone-roadmap`
- **Solo qui:** Milestone GitHub v1.1.0…v1.5.0 fissate 2026-11-10

### MS-0066 · 2026-11-10 · Regole PF1e del cancello e regole complete

- **Data:** 2026-11-10
- **PR:** #363 #369 #372 #375
- **ADR:** ADR-0119 ADR-0121
- **Temi:** regole motore plugin
- **Origine:** memoria del progetto, riga 66 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Regole PF1e del cancello (ADR-0119, #363): 14 conti in prova, promozione proposta 23/11. Audit plugin regole (ADR-0121): 3.5 605/606, PF1e 217/217; completamento = v1.2.0. Regole complete 3.5/PF1e: lotti 1-5 su main (#369, #372-#375, ultimo 0f70d7c), tre limiti ADR-0121 chiusi.
- **Trovato nel repo:** `#363` → `plans/CHANGELOG.md` · `#372` → `Bestiario/pregen-pcgen/Myconid Sovereign - Monster Stat Block - Kassoon.com_files/js.js` · `ADR-0119` → `plans/adr/ADR-0119-le-regole-pf1e-del-cancello-vengono-dal-prd.md` · `ADR-0121` → `plans/adr/ADR-0121-un-plugin-di-regole-si-misura-contro-la-fonte.md`
- **Solo qui:** `#369` · `#375` · `0f70d7c` · Regole complete lotti 1-5 (#369 #372-#375, 0f70d7c)

### MS-0067 · 2026-11-12 · Verifica schede via MCP, coerenza, regole senza omissioni

- **Data:** 2026-11-12
- **PR:** #378 #379 #380
- **ADR:** ADR-0124 ADR-0125 ADR-0126
- **Temi:** regole motore coerenza
- **Origine:** memoria del progetto, riga 67 di 67 (versione prima della riduzione del 2026-11-12)
- **Testo:** Verifica schede via MCP (ADR-0124, PR #378 unita il 2026-11-12, 43656328): violazioni 34 → 7, le 7 al DM. Coerenza della storia (ADR-0125, PR #379): +4 difetti su 35, parafrasi 1/18. Regole senza omissioni (ADR-0126, 12 lotti): lotto 1 = PR #380.
- **Trovato nel repo:** `#378` → `plans/CHANGELOG.md` · `#379` → `plans/esperimenti/regole-senza-omissioni-2026-11-12/INVENTARIO-E-PIANO.md` · `#380` → `plans/esperimenti/regole-senza-omissioni-2026-11-12/INVENTARIO-E-PIANO.md` · `ADR-0124` → `plans/adr/ADR-0124-le-regole-si-verificano-in-python-e-l-llm-riceve-regola-e-controesempio.md` · `ADR-0125` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md` · `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`

### MS-0068 · 2026-11-12 · La memoria storica nel repo e l'addendum del changelog

- **Data:** 2026-11-12
- **PR:** —
- **ADR:** ADR-0127
- **Temi:** memoria regole ci
- **Origine:** addendum della riga del 2026-11-12 «la memoria storica nel repo (ADR-0127)» in `plans/CHANGELOG.md`
- **Testo:** Richiesta del DM: verificare che la riduzione della memoria del progetto (da circa 25 KB a 8 KB, 2026-11-12) non avesse perso niente, salvare il resto nel repo collegato al changelog, farne un meccanismo che eviti la saturazione e si possa leggere quando serve, e obbligare tutte le sessioni «tipo changelog, tipo addendum». Fatto: MS-0001…MS-0067 con le 67 righe della memoria lunga; `scripts/memoria_storica.py` (lettore e `--check`, nel server MCP); addendum in `check_plans_discipline.py` (riga del changelog senza voce nuova = PR bocciata); regola in AGENTS.md, nel modello delle PR, nella skill rumblingstone-plans e nell'intestazione della memoria del progetto. Misura: riferimenti delle 67 righe nel repo da 127/165 a 165/165; fatti di contenuto non trovati da 24 a 0. Delle 67 righe 53 nascevano da una PR (l'addendum le avrebbe prese), 14 no (regole, ambiente, routine, roadmap, scelte in chat): per queste resta solo la regola. Deciso dal DM (card del 2026-11-12): i dati personali tolti da MS-0005, MS-0006, MS-0009 restano fuori dal repo, nelle note di memoria. Notato durante la verifica: ADR-0104 (personaggi in posa) è citato come «proposta» ma il file non esiste in `plans/adr/`; ADR-0123 è usato sia dal ramo della #371 sia dai commit locali della #370.
- **Trovato nel repo:** `ADR-0127` → `plans/adr/ADR-0127-la-memoria-corta-archivia-nel-repo-prima-di-togliere.md`

### MS-0069 · 2026-11-12 · ADR-0126 lotto 1: cumulo dei bonus, niente tolleranza

- **Data:** 2026-11-12
- **PR:** #380
- **ADR:** ADR-0126 ADR-0124
- **Temi:** regole motore
- **Origine:** voce scritta dopo il merge, per la riga del 2026-11-12 «ADR-0126 … lotto 1» in `plans/CHANGELOG.md` (la PR è entrata prima dell'addendum)
- **Testo:** PR #380 unita il 2026-11-12 (merge b23fd0d0). Programma «regole senza omissioni» in 12 lotti, chiesto dal DM; lotto 1 = cumulo dei bonus per tipo (`bonus.cumulo`, `dmcore.bonus`), tiri salvezza e attacco senza tolleranza in `verifica_scheda` (`--tolleranza` per tornare indietro). Misura: errori messi apposta visti 55% → 79% (701 → 1.007 su 1.279), TS +2 visti 1/362 → 286/362; 22 numeri senza sorgente chiusi (16 in 14 schede con la sorgente scelta dal DM: mantello della resistenza o bonus razziale). Prossimo: lotto 1-bis (CA 3.5, oggetti col prezzo). Il DM ha scelto anche: variante della campagna per elemento intero, motore dichiarabile e vincolabile, forme ibride solo nella variante e registrate.
- **Trovato nel repo:** `#380` → `plans/CHANGELOG.md` (riga senza numero di PR) · `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** lo SHA del merge b23fd0d0 e il numero #380 accanto alla riga del changelog

### MS-0070 · 2026-11-12 · Coerenza della storia contro state.yaml

- **Data:** 2026-11-12
- **PR:** #379
- **ADR:** ADR-0125
- **Temi:** coerenza storia regole
- **Origine:** voce scritta dopo il merge, per le due righe ADR-0125 del 2026-11-12 in `plans/CHANGELOG.md` (la PR è entrata prima dell'addendum)
- **Testo:** PR #379 unita il 2026-11-12 (merge c2cc7756), dopo la #380. Verificatore deterministico della storia con àncora su `state.yaml`; scelta del DM «solo le regole precise, in testing»: `coerenza_campagna.py fatti --state` con S1 arrivo dell'orda, S5 portatore, S6 modifiche permanenti, S7 echi armati senza scena; «chi sa cosa» fra i non verificabili; S2-S4 restano in laboratorio. Misura: +4 incoerenze su 35 del corpus storico, mutanti S1/S5/S6 9/9, parafrasi 0/9 (1/18 nel prototipo), 0 violazioni su main. Il server MCP ora passa le opzioni di un sottocomando. Segue la PR del grafo degli eventi (Prolog/clingo equivalenti a Python; RAG col modello locale 3B: 0 rilievi veri su 23); prova sulla GPU locale ancora da fare. Aperti al DM: i 5 file di ARC-09 tarati per l'11°-12°.
- **Trovato nel repo:** `#379` → `plans/CHANGELOG.md` · `ADR-0125` → `plans/adr/` (file ADR-0125)
- **Solo qui:** lo SHA del merge c2cc7756; il seguito sul grafo degli eventi e l'esito del RAG col modello locale

### MS-0071 · 2026-11-12 · ADR-0126 lotto 1-bis: classe armatura del 3.5

- **Data:** 2026-11-12
- **PR:** #382
- **ADR:** ADR-0126
- **Temi:** regole motore schede
- **Origine:** voce scritta dopo il merge, per la riga del 2026-11-12 «ADR-0126, lotto 1-bis» in `plans/CHANGELOG.md` (la PR è entrata prima dell'addendum)
- **Testo:** PR #382 unita il 2026-11-12 (merge 66ce69b6, base c2cc7756). `dmcore.classe_armatura` ricostruisce la CA del 3.5 dalle voci (armature e scudi dalla tabella, bonus per tipo, contatto, sprovvista); sensi della razza e CD delle capacità dentro `verifica_scheda`; banco `muta_ca.py`; 18 schede corrette per la CA e 10 per la scurovisione (27 file del Bestiario toccati, impronta delle creature rigenerata); `_dv` somma i dadi vita di più classi. Misura: errori di CA messi apposta visti 0/379 → 377/379; scarti veri nel Bestiario 31 → 0. Limiti: 28 schede su 145 senza voci di CA restano non verificabili; scurovisione vista solo per le razze in tabella (10/25); gli oggetti col prezzo, annunciati per il 1-bis, passano al lotto 8.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** il numero #382 e lo SHA del merge 66ce69b6 accanto alla riga del changelog; lo spostamento degli oggetti col prezzo dal lotto 1-bis al lotto 8 rispetto a quanto annunciato in memoria

### MS-0072 · 2026-11-12 · Documentazione della v1.1.0 e docs/ in Diátaxis

- **Data:** 2026-11-12
- **PR:** #371 (e #381)
- **ADR:** ADR-0123 ADR-0117 ADR-0111 ADR-0112
- **Temi:** documentazione piattaforma
- **Origine:** addendum delle due righe del 2026-11-10 in `plans/CHANGELOG.md` (passo della documentazione della milestone v1.1.0; ADR-0123)
- **Testo:** PR #371, passo della documentazione della milestone v1.1.0 chiesto dal DM il 2026-11-09: `dm.py sistemi`, ARCHITETTURA §19 (motore e plugin) e §20 (da dove viene un fatto), guida pratica dei sistemi di gioco e riferimento dei plugin (20 capacità al 2026-11-12). Card del DM del 2026-11-10: Diátaxis scelta «Riorganizzare docs/ subito» (alternativa B, contro la consigliata «regola per le nuove più etichette»), ADR-0117 accettata. `docs/` in `tutorials/`, `how-to/`, `reference/`, `explanation/`; le sezioni spostate tengono il numero e lasciano un rimando, così «GUIDA-MAPPE §5.1.2» negli ADR vecchi resta vero; `docs/tools/` e `docs/audit/` restano dove sono (superficie pubblica e registri della CI). Misura: file in una forma sola 5/14 → 15/21; link e percorsi rotti 0 → 0; ancore verso file del repo 0 rotte su 20. Restano misti 6 file, elencati in `plans/esperimenti/documentazione-2026-11-10/MISURA-DIATAXIS.md`. ADR-0123 era conteso col thread del volume dei booklet: il coordinatore l'ha lasciato alla #371 (precedente del 10/11), il volume rinumera. Sourcery e Codex non hanno revisionato la PR (budget esaurito). La #381, su cui la #371 si è riallineata, è entrata con il merge ba8b8edf (base 66ce69b6), che MS-0068 non riporta.
- **Trovato nel repo:** `ADR-0123` → `plans/adr/ADR-0123-la-documentazione-segue-diataxis.md` · misura → `plans/esperimenti/documentazione-2026-11-10/MISURA-DIATAXIS.md` · traslochi → `docs/guides/README.md`
- **Solo qui:** la contesa del numero 0123 e come si è chiusa; lo SHA del merge della #381 (ba8b8edf); l'assenza di revisione dei bot sulla #371

### MS-0073 · 2026-11-12 · I limiti della d eufonica misurati seminando

- **Data:** 2026-11-12
- **PR:** #377
- **ADR:** ADR-0120 ADR-0037
- **Temi:** lingua prosa cancelli piattaforma
- **Origine:** addendum della riga del 2026-11-11 «Punto 4, seguito: i limiti della *d* eufonica» in `plans/CHANGELOG.md`
- **Testo:** PR #377, chiesta dal DM l'11/11 nel thread delle scelte dell'8/11: «si può vedere come superare i limiti, c'è un modo deterministico affidabile misurando il miglioramento?». Col corpus a zero contare i rilievi non distingue un rilevatore che legge da uno cieco, quindi la misura è un banco di semina: errori noti messi in una copia in memoria di ogni file di contenuto, e si conta quanti ne trova il rilevatore, posto per posto. Richiamo della regex 98,38% → 100% su 3.944 semi (692 file), rilievi nel codice 1 → 0, falsi 0; LanguageTool 84,25% perché svuota le tabelle. I 64 semi persi stavano in righe rientrate che per CommonMark sono prosa: `validate_lingua.py` ora legge 1.309 righe in più con tutti i suoi controlli. Card del DM del 12/11: «Parser CommonMark (markdown-it-py)» contro «Regola del repo, solo stdlib», scelta la prima (la consigliata); la regola stdlib resta come ripiego dichiarato. `<!-- sic -->` marca una citazione alla lettera. Il canale della d eufonica non cambia: testing fino al 2026-11-24. Sourcery e Codex non hanno revisionato la PR oltre la guida automatica (budget esaurito).
- **Trovato nel repo:** `ADR-0120` → `plans/adr/ADR-0120-la-d-eufonica-si-misura-con-una-regex-tarata-su-languagetool.md` (emendamento del 2026-11-11) · misura → `plans/esperimenti/d-eufonica-limiti-2026-11-11/RISULTATO.md` · libreria → `requirements.txt`, `LICENSES.md`
- **Solo qui:** il testo della domanda del DM e della card; il metodo riusabile (quando un cancello è a zero il miglioramento si misura seminando errori noti); le 184 righe che la regola stdlib classifica in altro modo stanno quasi tutte in un file d'archivio di ARC-08 coi recinti di codice rotti, non corretto

### MS-0074 · 2026-11-12 · ADR-0126 lotto 2: armi e danno

- **Data:** 2026-11-12
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole motore schede
- **Origine:** addendum della riga del 2026-11-12 «ADR-0126, lotto 2» in `plans/CHANGELOG.md`
- **Testo:** Lotto 2 del programma «regole senza omissioni». Capacità `creature.armi` (72 armi dell'SRD da «Table: Weapons», nomi italiani dal lessico, scala del dado per taglia) e `dmcore.danno`; `verifica_scheda` giudica dado, bonus e critico delle armi della tabella. Misura: errori messi apposta visti 0/364 → 336/364. Corrette 11 schede del Bestiario: 12 critici non scritti = numero della tabella; githyanki d'élite 1d10+3 → 1d10+4 (il più forte ricostruibile, ADR-0118). Non corretti e lasciati al DM 4 scarti di ARC-07: giavellotti di Zog'tar 1d8+13 (è il danno in Ira Superiore, Forza 36, e la riga non lo dice; fuori dall'Ira sarebbe +10), spadone delle guardie senza 19-20, martello runico di Balvar senza x3 nel master e nel Bestiario. Provato e tolto: correggere il master di ARC-07 e riallineare le copie con `componenti.py --includi` rompe le impronte dei manifest dei booklet (`ARC07-SERATA-RESURREZIONE-BOOKLET`, `ARC07-MILLE-ANNI-VOLUME`), `test_corredo` e `test_copertura_scene` (la copia di Balvar): chi lo farà deve rigenerare quelli nella stessa PR. Il PF1e eredita la capacità: le 72 armi del manuale base coincidono 72 su 72 (PSRD-Data). «Specialista del martello» (livello di sostituzione del chierico nano, Races of Stone) è una sorgente di +2 ai danni col martello da guerra, riscontrata nei dati PCGen: spiega Morlin e Ainin. Questioni aperte: attacchi naturali (lotto 5), armi dei manuali, danno aggiuntivo. Avviso mandato al thread della #370 per hobgoblin-captain-cr8 (critico aggiunto alla spada lunga).
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** il riscontro PCGen su «specialista del martello»; quali test si rompono toccando il master di ARC-07

### MS-0075 · 2026-11-12 · Grafo degli eventi, Prolog e RAG per «chi sa cosa»

- **Data:** 2026-11-12
- **PR:** #383
- **ADR:** ADR-0125
- **Temi:** coerenza storia regole
- **Origine:** voce scritta con la PR, per la riga del 2026-11-12 «Punti chiave, grafo degli eventi, Prolog e RAG» in `plans/CHANGELOG.md`
- **Testo:** Domanda del DM del 12/11: punti chiave nel tempo, grafo degli eventi, Prolog e RAG, tutto insieme e misurato. Laboratorio `plans/esperimenti/grafo-eventi-2026-11-12/`. Misura: i giorni si ricavano da state.yaml solo per 6 righe su 31 di §4; Python, SWI-Prolog e clingo danno violazioni identiche (29/29 sui mutanti, 6/6 su main), quindi il motore logico non entra; la regola ricorsiva trova 3 catene rotte in §4; il RAG (BM25 + e5-small + Qwen2.5-3B su CPU) recupera 8 parafrasi su 11 ma su main dà 0 rilievi veri su 23, quindi non entra; regole + RAG: parafrasi 0/11 → 5/11 con 42 rilievi in più. Correzione in corsa: la Cerimonia delle 100 Asce è al Day 21, non al 19; numeri invariati. Due correzioni alla #379 dalla revisione automatica arrivata dopo il merge: S1 dichiarata non verificabile se manca `giorno_arrivo`, `STATE` letto alla chiamata; gli altri 8 rilievi restano come limiti dichiarati nella PR. Decisione del DM (card): i giorni di §4 li propone il thread e li conferma lui riga per riga; T1 e T2 entrano in `coerenza_campagna --state` solo dopo. Aperti al DM: le 31 righe di `PROPOSTA-GIORNI-CHI-SA-COSA.md` e D1-D4 (D1: la lettera di Brenna usa «Custodi Eterni» ed è datata al Day 21 e al Giorno 22 nello stesso file); `ARC07-DEF-1-PIANO-TERRA-TERROS.md:69`; la prova del lettore con 7B e 12B via Ollama sulla RTX 4050 (6 GB di VRAM: il 12B non ci sta tutto).
- **Trovato nel repo:** `ADR-0125` → `plans/adr/` (file ADR-0125) · il laboratorio → `plans/esperimenti/grafo-eventi-2026-11-12/ESITO.md`
- **Solo qui:** il criterio per riprovare il lettore (90% di SÌ giusti, 5% col PNG sbagliato, 70% di precisione su main) accanto alla decisione di non adottarlo; l'errore di lettura dello stato della PR (controlli verdi ma PR in conflitto dopo #382 e #381)

### MS-0076 · 2026-11-12 · ADR-0126 lotto 3: incantatori

- **Data:** 2026-11-12
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole motore schede
- **Origine:** addendum della riga del 2026-11-12 «ADR-0126, lotto 3» in `plans/CHANGELOG.md`
- **Testo:** Lotto 3 del programma «regole senza omissioni». Capacità `creature.incantatori` (tabelle delle classi che lanciano, 3.5 dall'SRD e PF1e dal PRD, solo numeri) e `dmcore.magia`; `verifica_scheda` giudica incantesimi al giorno, conosciuti, livello massimo e CD. Errori messi apposta visti 0/616 → 376/616. Trovati 40 scarti veri in 9 file, non corretti: slot e incantesimi preparati sono scelta del DM. La tabella PF1e del bardo (card del 2026-11-09) esce come forma ibrida dichiarata, non come violazione.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** il costruttore non calcola gli incantesimi bonus (`dmcore.tabelle` dà solo la griglia della classe): gli slot delle schede sono scritti a mano, ed è lì che nascono gli scarti (ur-vrax ne ha uno in più a ogni livello); una riga della lista che nomina «incantesimi» (immunità agli incantesimi) veniva presa per intestazione

### MS-0077 · 2026-11-12 · genera_creatura dichiara le capacità che legge

- **Data:** 2026-11-12
- **PR:** #376
- **ADR:** ADR-0111, ADR-0121
- **Temi:** regole motore plugin
- **Origine:** addendum della riga del 2026-11-12 «Regole complete, coda del lotto 3» in `plans/CHANGELOG.md`
- **Testo:** Segnalazione del thread della documentazione (#371): `creature.talenti` era nel catalogo e nei due plugin, ma nessuno strumento la dichiarava, quindi la matrice di `dm.py sistemi` non la mostrava e il cancello non controllava che un sistema attivo la coprisse. Misura con una spia su `dmcore.sistemi.capacita` durante 288 generazioni: `genera_creatura` legge `creature.costruzione`, `creature.talenti` e `formule.regole`; su main ne dichiarava 1 su 3, dopo 3 su 3. `formule.regole` è uscita dalla misura, non dalla segnalazione. Nella prima versione della PR (10/11) le righe dei sistemi di prova erano mie; nel frattempo le hanno portate su main le PR di ADR-0126, quindi nel merge ho tenuto le loro. Effetto sul sistema di prova non d20 (`test_prova_non_d20`): `genera_creatura` passa da «nessuna capacità coperta» a «in parte», perché il d10 copre `formule.regole`, ma rifiuta comunque la generazione. Il censimento è aggiornato: nessuna 17 → 16. La CI della prima versione era rossa per la riga di CHANGELOG mancante e la PR è rimasta ferma due giorni senza che me ne accorgessi.
- **Trovato nel repo:** la misura → `plans/esperimenti/regole-complete-2026-11-10/misura_capacita_dichiarate.py`
- **Solo qui:** `creature.incantesimi` e `creature.statistiche_per_gs` sono dichiarate, ma la spia non le vede passare da `capacita()`, perché vengono lette per altra via. Va controllato prima di toglierle. Gli altri strumenti col blocco `sistema` non sono stati spiati.

### MS-0078 · 2026-11-12 · ADR-0126 lotto 3-bis: classi di prestigio

- **Data:** 2026-11-12
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole motore schede
- **Origine:** addendum della riga del 2026-11-12 «ADR-0126, lotto 3-bis» in `plans/CHANGELOG.md`
- **Testo:** Lotto 3-bis del programma «regole senza omissioni». Capacità `creature.prestigio` (requisiti d'ingresso delle classi di prestigio: 493 classi 3.5 dall'SRD e dai tag PRE di PCGen, 10 PF1e dal PRD, solo nomi e numeri) e `dmcore.prestigio`; `verifica_scheda` giudica bonus di attacco base delle altre classi, gradi, talenti, razza, allineamento e livello d'incantesimo contro il personaggio prima dell'ingresso. Requisiti tolti apposta dalle 8 schede vere: 30 su 30. Trovate e non corrette 3 violazioni in 2 schede del Bestiario (Blackguard 10 senza altre classi; Ladro 4 / Assassino 5 con Nascondersi 8).
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** il 40% dei requisiti 3.5 (877 su 2.178) non si riduce a un numero e resta solo contato: chi vuole chiuderli deve leggere i manuali, i tag di PCGen li danno come testo libero (PRETEXT) che non si copia; PCGen scrive la stessa classe in più libri (6 con requisiti diversi) e l'Assassino del suo file della Guida del DM è una variante, per questo le 15 classi dell'SRD si leggono dall'SRD; l'alias delle classi di `dmcore.talenti` è bidirezionale (cleric ↔ chierico), una mappa costruita passandoci dentro i nomi inglesi li rovescia in italiano; l'estrattore dei gradi del lotto 1 saltava Spellcraft per un titolo senza `<small>`, e nessun test lo vedeva perché nessuno contava le 38 abilità; `verifica_scheda` non può importare `dmcore.progressione` senza far salire il censimento A2 (le chiamate passano da `dmcore.prestigio.bab_di`).

### MS-0079 · 2026-11-12 · ADR-0126 lotto 4: numero dei talenti

- **Data:** 2026-11-12
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole motore schede
- **Origine:** addendum della riga del 2026-11-12 «ADR-0126, lotto 4» in `plans/CHANGELOG.md`
- **Testo:** Lotto 4 del programma «regole senza omissioni». `verifica_scheda.numero_talenti` (regola `numero.talenti`) conta i talenti scritti contro quelli che spettano per dadi vita, talenti bonus di classe e razza umana; fuori dal conto i concessi dalla classe e quelli dichiarati accanto al nome. Un talento in più o in meno messo apposta: 101 su 127. Quindici schede del Bestiario fuori conto, non corrette.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** il conto esisteva già nel generatore (`dmcore.talenti.quanti`) ma le chiavi dei talenti bonus 3.5 sono in italiano («guerriero») e la lettura delle schede dà le classi in inglese: senza alias il guerriero 8 risultava con 3 talenti invece di 8; `quanti` somma anche i «concessi» (Seguire Tracce, Scrivere Pergamene), che una scheda può scrivere o no, per questo il verificatore li toglie dai scritti invece di aggiungerli agli attesi; i dadi vita di `verifica_talenti.leggi` sono la somma dei gruppi letti e per un mostro con una classe possono essere solo i livelli (minotauro 6 + barbaro 1 dava 1): serve `dv_totali`; un nome sconosciuto alla lettura va contato come talento, altrimenti ogni scheda con un talento dei manuali esce dal controllo (al primo giro il banco dava 91 su 127 per questo).

### MS-0080 · 2026-11-12 · ADR-0126 lotto 4: effetti dei talenti sulle abilità

- **Data:** 2026-11-12
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole motore schede
- **Origine:** addendum della riga del 2026-11-12 «ADR-0126, lotto 4, seconda parte» in `plans/CHANGELOG.md`
- **Testo:** Seconda parte del lotto 4 del programma «regole senza omissioni». Nel conto dei gradi di `verifica_scheda` il bonus di un talento d'abilità va solo alle abilità che il talento nomina, col numero del plugin (`effetti_talenti.toml` di 3.5 e PF1e, capacità `creature.gradi`, generati da `estrai_effetti_talenti.py`). Banco `muta_effetti_talenti.py`: 44 errori su 44 visti, prima 0; 2 controlli in regola, nessuno segnato a torto; il Bestiario resta a 72 violazioni.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** degli effetti dei talenti sui numeri, pf, tiri salvezza, iniziativa, attacco e danno erano già nei conti (`conformita_statblocchi`, `dmcore.danno`): mancavano solo le abilità; il margine di prima scattava su una parola nel testo, e «furtivo» di «attacco furtivo» o «agile» in una frase bastavano; il banco tocca solo 10 schede perché solo quelle nominano un talento d'abilità; Autoipnosi manca da `gradi.toml` (l'estrattore dei gradi legge la tabella riassuntiva delle abilità, che non ha le psioniche fuori da Psicraft e Usare Oggetti Psionici).

### MS-0081 · 2026-11-12 · ADR-0126 lotto 3-ter: avanzamento d'incantatore delle classi di prestigio

- **Data:** 2026-11-12
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole motore schede
- **Origine:** addendum della riga del 2026-11-12 «ADR-0126, lotto 3-ter» in `plans/CHANGELOG.md`
- **Testo:** Lotto 3-ter del programma «regole senza omissioni». `prestigio.toml` (3.5 e PF1e) ha per ogni classe di prestigio i livelli che danno +1 livello d'incantatore a una classe che si aveva già (`avanza`); `dmcore.prestigio.avanzamento` fa il conto e `verifica_scheda` ha la regola `numero.incantesimi.livello_incantatore`. Banco `muta_avanzamento.py`: 12 liste troppo alte su 12 viste, prima 0; 6 controlli, nessuno segnato a torto; il Bestiario resta a 72 violazioni.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** in PCGen l'avanzamento è il tag `ADD:SPELLCASTER|Arcane/Divine/ANY` sulle righe di livello, con `REPEATLEVEL` per «ogni N livelli»; `BONUS:PCLEVEL` è un altro meccanismo (stirpi, psionici) e non si legge; l'assenza del tag non prova che la classe non avanzi, per questo una classe dei manuali senza `avanza` è un dubbio e una dell'SRD no; tre classi hanno avanzamenti diversi in due libri (`avanza = { diverge = true }`); il confronto fra i libri per `diverge` dei requisiti esclude `avanza`, altrimenti i requisiti di molte classi sarebbero diventati dubbi; senza livello scritto la lista di un «Chierico 3 / Loremaster 2» si giudicava da chierico di 3°.

### MS-0082 · 2026-11-12 · Cancello del riferimento dei plugin

- **Data:** 2026-11-12
- **PR:** —
- **ADR:** ADR-0111, ADR-0123
- **Temi:** documentazione plugin cancelli
- **Origine:** addendum della riga del 2026-11-12 «Cancello del riferimento dei plugin» in `plans/CHANGELOG.md`
- **Testo:** Il §5 di `docs/reference/RIFERIMENTO-PLUGIN-DI-SISTEMA.md` (una riga per capacità: chi la chiede, file dati di dnd35 e pf1e) è rimasto indietro quattro volte il 2026-11-12, dopo le #376, #386, #388 e #390, ed è stato riallineato a mano con le #387 e #389. `scripts/tests/test_riferimento_plugin.py` lo confronta con catalogo, manifest e `sistema.toml`: sulle teste di main dopo quelle quattro PR avrebbe dato 5, 6, 15 e 17 disaccordi, su 591dd927 zero. Costo: una PR di regole che cambia una capacità, chi la chiede o i suoi file è rossa finché non aggiorna la riga.
- **Trovato nel repo:** `scripts/tests/test_riferimento_plugin.py`
- **Solo qui:** `creature.armi` e `creature.incantatori` mancavano dal §5 già prima della #376 (lotti 2 e 3 di ADR-0126); le parentesi della colonna «chi la chiede» sono note e il test le ignora, quindi «— (la legge verifica_scheda)» conta come nessuno strumento.

### MS-0083 · 2026-11-13 · ADR-0129: il volume da stampa è PDF/UA-1

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0129, ADR-0032
- **Temi:** stampa booklet accessibilita document-ai
- **Origine:** addendum della riga del 2026-11-13 «ADR-0129: il volume da stampa è PDF/UA-1» in `plans/CHANGELOG.md`
- **Testo:** Prima tecnica della richiesta del DM del 2026-11-13 (document AI, explainable AI, AI generativa con standard e librerie standard di fatto, misurate). veraPDF 1.28.2 profilo ua1 sui 19 booklet: main 837876d6 0/19 conformi e 132 controlli falliti (7.3-1 ×78 figure senza alt, 7.4.2-1 ×9 titoli che saltano un livello, 5-1 ×19 e 7.1-10 ×19 di typst, 7.21.5-1 ×7 font); ramo 17/19 e 7. Misure di stampa identiche su tutte le chiavi, pagine identiche al pixel salvo 4 pagine d'indice in 3 booklet.
- **Trovato nel repo:** `plans/esperimenti/pdfua-2026-11-13/MISURE.md` · `plans/adr/ADR-0129-il-volume-da-stampa-e-pdf-ua-1.md`
- **Solo qui:** `hide(heading(...))` toglie il titolo dall'albero dei tag e typst con ua-1 si ferma su «the first heading must be of level 1»; la prima prova col titolo trasparente passava PDF/UA ma metteva il testo due volte (fuori_margine 0 → 6 nelle schede PG, titolo doppio nel testo estratto), quindi è stata scartata; la testatina interrogava ogni titolo di livello 1 e con il titolo visibile taggato mostrava il titolo grande in rosso, da qui `outlined: true` nella query. repo1.maven.org ha risposto 429, lo specchio repo.maven.apache.org no. I glifi su Unifont dipendono dai font della macchina: su un'altra il 7.21.5-1 può cambiare.
### MS-0084 · 2026-11-12 · Standard del volume, booklet di serata, taglia spazio e portata

- **Data:** 2026-11-12
- **PR:** #370
- **ADR:** ADR-0122 ADR-0128
- **Temi:** stampa booklet schede mappe
- **Origine:** voce scritta con la PR, per le righe STANDARD-STAMPA del 2026-11-10, 11 e 12 in `plans/CHANGELOG.md`
- **Testo:** Misura del volume S1-S5 contro *Burnt Offerings* e *Red Hand of Doom* (canale testing; linea di base 10 booklet del DM, 36 misure sotto soglia). Booklet di serata «La Notte e l'Alba» per `sezioni`: 158 → 122 pagine, 32 → 24 schede stampate una volta sola, con «Il foglio della serata» di una pagina (pagina unica di sessione, dal «Lazy DM») e una scheda da tavolo in testa alle Scene 6-11, scelta dal DM il 2026-11-12 fra i candidati della community. Taglia, spazio e portata in ogni scheda (ADR-0128, proposta; il DM ha voluto l'SRD su tutte e cinque le schede dubbie: la frusta non minaccia, il cavaliere senza lancia minaccia 1,5 m). Pedine delle mappe collegate alle schede: 41 su 110, taglie discordi 4 → 0. Tre misure di lettura in prova nate dai giri dei tre lettori (sigle morte, righe brevi incomplete, titoli rovinati). Corretto nell'esportatore il «;» che spariva dopo un grassetto in ogni PDF. Giudizio del developer sulle schede da tavolo: sotto gli AP, perché «In scena», «In tre righe» e scheda ripetevano le stesse cose; il DM ha chiesto la fusione il 2026-11-12 e nella serata i tre strati sono un blocco solo (il riassunto resta nel master fra i segni `senza-scheda` per gli altri volumi). Giro al cieco fra le due versioni: DM e redattore scelgono la fusa, il developer la sceglie al secondo giro, dopo la riga «Succede», e la tiene «peggio degli AP, di poco». CI rossa su 81403a04: `validate_corredo --stampa`, 98 righe sovrapposte in due volumi; causa, l'interazione fra la riga di taglia, spazio e portata (ADR-0128) e la CA spiegata del lotto 1-bis (#382), che hanno allungato la scheda di Skullcrusher Vecchio fin sopra una tabella messa a fondo pagina (difetto dei float di Typst 0.15); la correzione nel tema è generale: ogni tabella che scavalca sta in cima.
- **Trovato nel repo:** `ADR-0122` e `ADR-0128` → `plans/adr/` · `plans/esperimenti/standard-volume-2026-11-10/` · `plans/esperimenti/taglia-portata-2026-11-10/` · `docs/audit/stampa-booklet.json` · `docs/audit/mappe-schede.json`
- **Solo qui:** l'ADR di taglia e portata è nato 0123, poi 0127, infine 0128, perché i primi due numeri erano di altre PR; le 17 misure di prosa della community restano non adottate; ripetizioni mai misurate, contate il 2026-11-13 su domanda del DM (passi di almeno 8 parole identiche, dalla seconda volta): serata 12,3% delle parole contro l'1,2% di *Burnt Offerings* e lo 0,5% dell'estratto di *Red Hand of Doom*; circa 3.700 parole sono le copie volute in appendice, circa 5.200 stanno nel corpo e non sono toccate qui; aperti 69 pedine senza scheda, pedine non in scala nel disegno, 4 card del DM sul volume (VOL-3)

### MS-0085 · 2026-11-12 · ADR-0126 coda del lotto 3: i fatti di una scheda in JSON

- **Data:** 2026-11-12
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole motore schede coerenza
- **Origine:** addendum della riga del 2026-11-12 «ADR-0126, coda del lotto 3» in `plans/CHANGELOG.md`
- **Testo:** `verifica_scheda --fatti` (funzione `fatti`) stampa per file talenti, incantesimi e capacità speciali con nome canonico e riga, più inizio e fine di ogni «Tattiche» e «Descrizione». L'aveva chiesto il thread della coerenza della storia per la regola S8 (prosa contro scheda). Non giudica ed esce 0. Misura su `Bestiario 0*/`: 186 file, 486/508 talenti canonici, 626/688 incantesimi canonici, 214 capacità speciali, 265 «Tattiche» in 111 file, 120 «Descrizione».
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** la prima stesura passava dal lettore delle schede e su un file che quello non riconosce non dava nulla, quindi ora la riga «Talenti» si legge anche da sola. Fuori da una scheda riconosciuta «1° …» è spesso un elenco di prosa (stanze, passi): la riga conta solo se almeno un nome è un incantesimo noto, e così 14 falsi sono usciti. Una sezione aperta da un titolo si chiude al titolo dopo, perché dentro ha i suoi grassetti («**Round 1**»); una aperta da un'etichetta in grassetto si chiude all'etichetta dopo. Limiti: solo la prima riga «Talenti» del file; 62 incantesimi in italiano senza canonico perché il dizionario dell'SRD non li ha; capacità speciali solo con la sigla fra parentesi.

### MS-0086 · 2026-11-13 · Le ripetizioni dei booklet hanno una misura

- **Data:** 2026-11-13
- **PR:** #395
- **ADR:** ADR-0122 ADR-0099
- **Temi:** stampa booklet misure
- **Origine:** voce scritta con la PR, per la riga STANDARD-STAMPA del 2026-11-13 in `plans/CHANGELOG.md`
- **Testo:** Il DM, vista la serata di 125 pagine, ha chiesto se c'erano ripetizioni non misurate. C'erano. `misura_stampa.parole_ripetute` conta le parole che stanno in un passo di almeno 8 parole già stampato prima (w-shingling, lo standard di fatto per i quasi-duplicati), dalla seconda volta e senza le testatine. È in prova: avvisa e non ferma. Serata «La Notte e l'Alba» 12,3% (8.842 parole su 72.041) contro l'1,2% di *Burnt Offerings* e lo 0,5% dell'estratto di *Red Hand of Doom*. Nella serata 3.665 parole sono le copie in appendice (schede e mappe), 5.177 stanno nel corpo: le schede d'entrata «in breve» ristampate a ogni scena, pezzi delle schede del capitolo II ridetti nelle scene, la legenda delle mappe a ogni mappa. Dei 20 booklet tre superano il 10%, tredici stanno sopra il 5%.
- **Trovato nel repo:** `scripts/misura_stampa.py` · `docs/audit/stampa-booklet.json` · `docs/audit/volume-booklet.json` (riferimenti S6) · `scripts/tests/test_misure_in_prova.py`
- **Solo qui:** nessuna soglia, perché una parte delle copie è voluta e il confronto con gli AP non è alla pari (gli AP non ristampano le schede in appendice); tolte tutte le copie del corpo la serata scenderebbe a circa il 5%, non all'1%; i passi sotto le 22 parole pesano 3.906 parole su 5.177 del corpo e sono in gran parte righe di statistiche, non prosa; quali copie togliere lo decide il DM.
### MS-0087 · 2026-11-13 · S8: le tattiche di una scheda contro la scheda

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0125
- **Temi:** coerenza storia schede regole
- **Origine:** voce scritta con la PR, per la riga del 2026-11-13 «ADR-0125, aggiunta S8» in `plans/CHANGELOG.md`
- **Testo:** `coerenza_campagna.py fatti --tattiche` (funzione `verifica_tattiche`) legge i fatti di `verifica_scheda --fatti` e segnala un incantesimo in corsivo o un talento che le «Tattiche» nominano e la scheda non ha, né fra i fatti né scritto altrove nel file. Canale testing, esce 0. Su main 0 violazioni su 220 menzioni in 60 schede. Mutanti (`muta_tattiche.py`, 569): 181 su 183 e 178 su 180 nelle due famiglie da vedere, 0 falsi su 26 controlli; incantesimo senza corsivo 0 su 60, talento di una parola in minuscolo 0 su 60, talento di più parole in minuscolo 60 su 60.
- **Trovato nel repo:** `ADR-0125` → `plans/adr/` (file ADR-0125, «Aggiunta del 2026-11-13») · il banco → `plans/esperimenti/coerenza-storia-2026-11-12/ESITO.md`
- **Solo qui:** la prima corsa dava 9 violazioni, tutte false: `lessico_regole.norma` toglie il contenuto delle parentesi, dove una scheda scrive incantesimi preparati e pozioni (5), quindi il confronto «scritto altrove» usa un normalizzatore suo; «la Corona» risolta come talento dei manuali (una parola sola conta solo se il talento è nei dati del sistema); una nota di correzione del DM dentro le Tattiche (le righe «>» non si leggono); «contro *polvere luccicante*» (incantesimo di chi attacca); l'incantesimo del padrone passato con condividere incantesimi. Leggere gli incantesimi senza corsivo è stato provato e scartato: 32 menzioni in più su main, 2 segnalazioni e tutte e due false. Sui master degli archi 4 segnalazioni su 4 false, perché la tattica rimanda a una scheda in un altro file: S8 legge solo il Bestiario.

### MS-0088 · 2026-11-13 · ADR-0126 lotto 5: la creatura base

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole motore schede
- **Origine:** addendum della riga del 2026-11-13 «ADR-0126, lotto 5, prima parte» in `plans/CHANGELOG.md`
- **Testo:** Prima parte del lotto 5 del programma «regole senza omissioni». Capacità `creature.base` nel plugin 3.5: 409 creature dell'SRD con dadi vita razziali, armatura naturale, attacchi naturali col dado, modificatore di livello; più la tabella dei draghi veri per taglia. `verifica_scheda` confronta dadi vita razziali, armatura naturale e dado degli attacchi naturali con la base, solo dove la scheda la dichiara nella fonte. Bestiario: non verificabili 321 → 297, violazioni 72 → 73.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** i blocchi dell'SRD in cache sono tabelle HTML dentro il Markdown: con più colonne i nomi stanno nella prima riga, con una creatura sola la tabella parte dal tipo e il nome è il titolo sopra (senza questo caso se ne leggevano 157 su 409). Dedurre la base dal sottotipo dava due violazioni false sul flind, che è «umanoide (gnoll)». Il colore del drago deve stare accanto alla parola «drago»: la lucertola del tuono «progenie azzurra di Tiamat (drago)» è di tipo drago ma non è un drago vero, e con il colore sciolto veniva presa. Le righe `tipo:` in italiano («Drago Enorme … drago nero») vanno lette prima di tradurre il tipo, altrimenti «drago nero» diventa «dragon nero» e non si riconosce. Nel conto del danno il nome `base` era già una variabile locale: il parametro si chiama `creatura`. Il test `test_nessuna_capacita_pf1e_resta_non_supportata` non lascia dichiarare `non_supportato` in PF1e, e i sistemi di prova in `scripts/tests/dati/` devono coprire ogni capacità del catalogo: per questo i dati PF1e (1138 creature dei Bestiary 1-4 di PSRD-Data) sono entrati nella stessa PR.
### MS-0089 · 2026-11-13 · ADR-0130: le emoji del volume vengono dal repo

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0130 ADR-0129 ADR-0020
- **Temi:** stampa booklet font accessibilita document-ai
- **Origine:** addendum della riga del 2026-11-13 «ADR-0130: le emoji del volume da stampa vengono dal repo» in `plans/CHANGELOG.md`
- **Testo:** Seconda tecnica della richiesta del DM del 2026-11-13. Il DM vuole le emoji a colori, con i font nel repo se la licenza è compatibile e lo standard di fatto della community, senza problemi per typst e veraPDF. Su main 80 caratteri (3.172 occorrenze) uscivano da font di sistema: Noto Color Emoji, FreeSans, Inter, Unifont. Unifont lasciava non conformi il Palio e Terros (7 controlli 7.21.5-1). Con Noto Color Emoji 2.051 CBDT nel repo e l'export coi soli font del repo: veraPDF 18/20 → 20/20, 7 → 0; pagine uguali (985); 83 pagine con ► e ⬦ in un altro tratto.
- **Trovato nel repo:** `plans/adr/ADR-0130-le-emoji-del-volume-vengono-dal-repo.md` · `plans/esperimenti/glifi-2026-11-13/MISURE.md` · `scripts/fonts/README.md`
- **Solo qui:** la prima scelta era il Noto vettoriale COLRv1 di Google Fonts (5 MB, tolta la tabella SVG): typst non disegna i glifi COLR dentro le immagini SVG, «⏳» spariva dalla legenda della Sala della Forgia e due booklet uscivano non conformi. Noto Sans Symbols 2 intero cambiava le etichette SVG del Palio («DC 2 4» con le cifre di un altro font); ridotto ai soli simboli rompeva «⏳»; i font interni di typst coprono già i 13 simboli. GitHub raw di googlefonts/noto-emoji e jsDelivr sono bloccati nel container: il CBDT viene da deb.debian.org (sha256 del .deb 03141cd5…). Una corsa che esporta e misura i 20 booklet in un solo comando fa uccidere il worker per memoria (exit 137): va in uno script in background. Twemoji Mozilla passa veraPDF ma cambia lo stile; OpenMoji è CC BY-SA, incompatibile; le icone (game-icons.net, Material) sono una scelta di stile al DM, con card aperta (consigliata: Noto a colori).

### MS-0090 · 2026-11-13 · Serata più corta con la pagina fitta, e le copie rimesse

- **Data:** 2026-11-13
- **PR:** #399
- **ADR:** ADR-0122
- **Temi:** stampa booklet misure
- **Origine:** voce scritta con la PR, per la seconda riga STANDARD-STAMPA del 2026-11-13 in `plans/CHANGELOG.md`
- **Testo:** Alla card «quali copie togliere» il DM ha risposto: pagine più fitte, schede d'entrata ripetute e copie del corpo, insieme. Fatte tutte e tre, il DM ha visto il PDF e ha bocciato le copie una volta sola: le schede di PNG, mostri, villain e gregari si leggono peggio accorpate. Resta una chiave di manifest, `"pagina": "fitta"`: A4 con corpo 9,6 pt (quello dell'A5), interlinea 0,56em, margini alto e basso più stretti, spenta per tutti gli altri booklet. Serata «La Notte e l'Alba»: 125 → 114 pagine, 561 → 614 parole per pagina, schede e righe per il tavolo in ogni scena come prima.
- **Trovato nel repo:** `scripts/typst/tema-rumblingstone.typ` (`pagina`) · `scripts/schemas/booklet_manifest.schema.json` · `docs/audit/stampa-booklet.json` · `ADR-0122` → `plans/adr/`
- **Solo qui:** la chiave `"copie": "una-volta"` (riga per il tavolo e scheda in breve una volta sola, poi un rimando con le pagine) è stata scritta, misurata e tolta nella stessa PR: non accorciava (113 pagine con e senza, a margini laterali stretti) e portava i numeri di Zog'tar da 5 a 13 pagine di distanza in mediana. Non riproporla senza una misura diversa. I margini laterali stretti (1,8 e 1,3 cm) facevano 113 pagine ma `misura_stampa` contava 2.337 righe fuori margine e 12 emoji delle mappe salivano sopra i 2 cm, a 72 dpi: tornati a 2,0 e 1,5 cm come gli altri booklet, al prezzo di una pagina. La stima di «circa 100 pagine» data sulla card era sbagliata: tabelle, schede, mappe e scene a pagina nuova non si stringono con il corpo. La misura delle ripetizioni contava come copia la testatina dei capitoli corti: corretta, i riferimenti scendono a 1,1% e 0,4%. Nel corpo della serata restano circa 1.100 parole di frasi dette due volte fra regia e scene, non toccate, e due schede intere di Skullcrusher (capitolo II e capitolo X).


### MS-0091 · 2026-11-13 · Decisioni del DM sulle schede: tagli, prestigio, talenti, Zog'tar

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole schede canone
- **Origine:** addendum della riga del 2026-11-13 «ADR-0126, decisioni del DM sulle card del 13/11» in `plans/CHANGELOG.md`
- **Testo:** Il DM ha risposto a otto card nel thread delle regole. Quattro risposte si scrivono subito: i giavellotti di Zog'tar fanno 1d8+13 in Ira e 1d8+10 fuori; spadone delle guardie 19-20 e martello di Balvar x3; lo gnoll guerriero ha armatura naturale +1 come l'SRD; la pattuglia si dà il fiancheggiamento ai due lati opposti del PG. Le altre quattro chiedevano una proposta, approvata lo stesso giorno: tagli degli incantesimi di quattro incantatori, drow Ladro 5 / Assassino 4, cavaliere di Abbathor ex-Paladino 7 / Guardia Nera 3, Dovil a livello d'incantatore 6 con Scrivere Pergamene al posto di Incidere Rune, Rurik con la pietra ioun arancione, tredici schede riportate al numero di talenti dei loro dadi vita. Misura: violazioni 73 → 30, non verificabili 297 → 293; nel Bestiario restano due sole violazioni (Salvatore).
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** le decisioni erano in elenco nel testo del thread dal 12/11 e il DM non le trovava: sono arrivate tutte in due minuti appena messe su card con scheda, file e riga. Le «sette violazioni vecchie» di talenti, rigiudicate dopo i lotti 3-5, erano due. Una riga del master ripetuta nei booklet si corregge nel master e poi si rigenerano i `.hb.md` con `build_booklet_html.py <manifest> --format hb` (il test dei manifest lo chiede); gli HTML dei booklet in repo erano già indietro rispetto ai manifest e non sono stati rigenerati qui. Cambiare la CA di una scheda del Bestiario cambia la fixture `impronta-creature.json` (`impronta_creature.py --scrivi`); cambiarne il titolo cambia l'id nel catalogo (`build_monster_catalog.py`). La prima card su Abbathor (Guerriero 6 / Guardia Nera 4) era sbagliata: Nascondersi è incrociata e i 5 gradi arrivano al 7° livello. Due schede «fuori conto» erano un errore del controllo (mezzelfi letti come umani). Il controllo cerca i nomi dei talenti in tutto il testo: una nota che nomina il talento tolto lo fa ricontare (lotta dell'ogre), quindi le note lo descrivono senza nominarlo. Persuasive nell'SRD dà Raggirare e Intimidire, non Diplomazia. Koth aveva una nota «si tengono tutti e cinque, come chiede il DM»: la superano le card del 13/11.

### MS-0092 · 2026-11-13 · ADR-0126 lotto 5: il grado di sfida

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole schede plugin
- **Origine:** addendum della riga del 2026-11-13 «ADR-0126, lotto 5 seconda parte: il grado di sfida» in `plans/CHANGELOG.md`
- **Testo:** Il grado di sfida scritto nel blocco si confronta con quello che danno i livelli di classe, la razza e la creatura base. Classe da PG pari al livello e classe da PNG un grado sotto nel 3.5, uno e due sotto in PF1e; drow, duergar e svirfneblin +1 con classi da PG; goblin −2 e coboldo −3 con classi da PNG; creatura base con livelli dentro la forbice fra tutti non associati e tutti associati. Misura: violazioni 30 → 33, non verificabili 293 → 371. Tre scarti veri vanno al DM: due duergar con classi da PG scritti senza il +1 e il goblin combattente a 1/2 invece di 1/3.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** la lettura della scheda rende «1/2» come 1, quindi il grado si legge dalla riga del blocco. I dadi di una classe che la lettura non conosce finiscono al tipo come dadi razziali: si tolgono quando il tipo nomina la classe. «Mezzorco» conteneva «mezzo» e passava per un modello: le parole dei modelli sono espressioni regolari. La regola generale di PG e PNG del 3.5 non è nell'SRD ma nel manuale del DM: nel repo solo i numeri, e i blocchi dell'SRD la confermano. Githyanki e orog hanno la loro riga in manuali fuori dai dati e restano dubbi.


### MS-0093 · 2026-11-13 · Pagina fitta: le schede tengono l'interlinea di prima

- **Data:** 2026-11-13
- **PR:** #402
- **ADR:** ADR-0122
- **Temi:** stampa booklet schede
- **Origine:** voce scritta con la PR, per la terza riga STANDARD-STAMPA del 2026-11-13 in `plans/CHANGELOG.md`
- **Testo:** Il DM ha letto la serata a 114 pagine e ha trovato le schede di PG, PNG, villain e mostri «tutte attaccate». Confronto con i PDF del 2 e del 12 novembre: corpo delle schede uguale (8,8 pt), ma l'interlinea della pagina fitta (0,56em) entrava anche nelle schede, e il passo di riga scendeva da 11,2 a 10,6 pt in appendice e da 12,0 a 11,1 pt nelle schede in breve dei capitoli. Ora `statblocco` fissa l'interlinea del tema: 11,2 e 11,7 pt. La serata resta di 114 pagine.
- **Trovato nel repo:** `scripts/typst/tema-rumblingstone.typ` (`statblocco`) · `docs/audit/stampa-booklet.json` · `ADR-0122` → `plans/adr/`
- **Solo qui:** rispetto al 2 novembre le schede portano anche più righe (taglia, spazio e portata di ADR-0128, i sensi interi): quella parte di «attaccato» non viene dall'interlinea e resta. Le schede in breve nei capitoli non hanno le fasce Difesa/Attacco dell'appendice: proposto al DM, non fatto. Confronti in `/mnt/project-files/serata-corta-2026-11-13/`.

### MS-0094 · 2026-11-13 · ADR-0126 lotto 5: i fatti scheda per scheda

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole schede coerenza
- **Origine:** addendum della riga del 2026-11-13 «ADR-0126, lotto 5 terza parte: i fatti scheda per scheda» in `plans/CHANGELOG.md`
- **Testo:** `verifica_scheda --fatti` dà una voce per scheda del file (`blocchi`: titolo, righe di inizio e fine, talenti) e la regola S8 giudica le «Tattiche» di ogni scheda contro quella scheda anche nei file che ne hanno più d'una. Misura: talenti dati da `--fatti` 500 → 748 su 595 file; S8 sul Bestiario 60 → 65 schede lette e 220 → 246 menzioni, sempre 0 violazioni.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** i cinque file del Bestiario saltati per «più schede» non avevano due schede: la seconda riga «Talenti» era una nota citata con «>» o la stessa scheda riscritta più sotto, e tre file con il recinto senza talenti li hanno in prosa sotto un altro titolo. Aggiungere una chiave a ogni voce dei fatti rompeva i test che confrontano le voci intere: il blocco di una riga si chiede a `blocco_di`. Provata sugli archi, S8 dà 33 segnalazioni fra negazioni («senza Estrazione Rapida») e booklet generati: lì serve una lettura una per una prima di farne una misura.

### MS-0095 · 2026-11-13 · ADR-0126 lotto 6: le abilità di classe

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole schede abilità
- **Origine:** addendum della riga del 2026-11-13 «ADR-0126, lotto 6 prima parte: le abilità di classe e il margine dei gradi» in `plans/CHANGELOG.md`
- **Testo:** il plugin 3.5 sa quali abilità sono di quale classe (38 classi), quali aggiungono cinque domini, quali danno sinergia e i bonus delle sette razze dell'SRD. `verifica_scheda` giudica le abilità fuori classe (massimo dimezzato, costo doppio, regola `gradi.massimo.fuori_classe`) e conta il margine vero per le sette razze. Misura: violazioni 33 → 33; banco, ogni abilità +4 da sola 10 → 16 su 162.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** il guadagno è piccolo perché 86 schede su 130 non scrivono la riga delle abilità coi numeri e fra le 18 con soltanto classi note solo 6 sono di una razza dell'SRD. Nell'SRD l'elenco delle abilità di classe del mago finisce con un rimando al capitolo 4 e quello dell'arciere arcano ha un punto in mezzo: l'elenco si taglia su virgole e punti, non sulla fine della frase. Le sinergie non stanno solo nella riga «Synergy»: si prendono da ogni frase «If you have 5 or more ranks in».

### MS-0096 · 2026-11-13 · ADR-0126 lotto 6: la penalità di armatura alla prova

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole schede abilità
- **Origine:** addendum della riga del 2026-11-13 «ADR-0126, lotto 6 seconda parte: la penalità di armatura alla prova» in `plans/CHANGELOG.md`
- **Testo:** il plugin 3.5 ha la penalità alla prova di dodici armature e sei scudi dell'SRD e le nove abilità che la subiscono (Nuotare doppia). `verifica_scheda` legge armatura e scudo dalla riga della CA e aggiunge la penalità ai gradi minimi, contando ogni oggetto perfetto. Misura: violazioni 33 → 33; 62 schede con un'armatura riconosciuta; banco, tutte +6 18 → 20 su 32.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** nella tabella dell'SRD lo scudo torre è «+4» con una nota in apice «3»: tolti i tag diventava +43, e gli apici vanno tolti prima. L'armatura si riconosce dal bonus e dalla Des massima, che nella tabella non si ripetono mai, così i nomi italiani del plugin non servono una seconda volta. I gradi dichiarati fra parentesi li scrive abilità per abilità una scheda sola del Bestiario: non se ne fa una regola.

### MS-0097 · 2026-11-13 · Pagina fitta abbandonata: la serata torna com'era il 12 novembre

- **Data:** 2026-11-13
- **PR:** #406
- **ADR:** ADR-0122
- **Temi:** stampa booklet schede
- **Origine:** voce scritta con la PR, per la quarta riga STANDARD-STAMPA del 2026-11-13 in `plans/CHANGELOG.md`
- **Testo:** Dopo aver visto la serata a 114 pagine con le schede rimesse larghe (MS-0093), il DM ha scelto la versione del 12 novembre e ha chiesto di abbandonare la versione stretta per tutto. La chiave `"pagina": "fitta"` è tolta da manifest, tema, esportatore, schema e validatore: nessun booklet la usava oltre alla serata. La serata torna a 125 pagine, corpo 10,2 pt, con lo stesso passo di riga delle schede del 12 novembre.
- **Trovato nel repo:** `scripts/typst/tema-rumblingstone.typ` · `docs/audit/stampa-booklet.json` · `ADR-0122` → `plans/adr/`
- **Solo qui:** in un giorno il DM ha bocciato tre modi di accorciare la serata: le schede accorpate (MS-0090), le schede strette (MS-0093) e la pagina fitta intera (questa voce). La lunghezza della serata non si riduce stringendo la pagina né togliendo le schede dalle scene: non riproporlo. Resta di quella giornata solo la misura delle ripetizioni corretta sulle testatine. Il testo della serata non è identico a quello del 12 novembre: porta le correzioni alle schede entrate dopo (#400 e seguenti).

### MS-0098 · 2026-11-13 · ADR-0126 lotto 7: la velocità a terra

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole schede
- **Origine:** addendum della riga del 2026-11-13 «ADR-0126, lotto 7 prima parte: la velocità a terra» in `plans/CHANGELOG.md`
- **Testo:** il plugin 3.5 ha `movimento.toml` (velocità delle sette razze dell'SRD, categoria delle armature, velocità ridotta, movimento veloce di barbaro e monaco) e `verifica_scheda` ha la verifica `velocita`: la velocità scritta di chi ha soltanto livelli di classe deve tornare con razza, classe e armatura. Misura: violazioni 33 → 33; 18 schede giudicate su 100; banco 15 su 18 per verso, su main 0.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** la prima lista delle parole che rendono dubbia una velocità aveva «mount» e «carico», e quasi ogni scheda dei nani ha «mountain» nell'ambiente: 8 mutazioni su 18 sfuggivano per questo. La lista ora ha solo gli oggetti e gli incantesimi che cambiano davvero la velocità, più la nota scritta nella riga stessa. Un umano con dadi vita razziali non esiste: la prova «chi ha dadi vita razziali» non si scrive su una scheda di prova umana.

### MS-0099 · 2026-11-13 · ADR-0126 lotto 7: resistenza agli incantesimi e riduzione del danno

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole schede
- **Origine:** addendum della riga del 2026-11-13 «ADR-0126, lotto 7 seconda parte: resistenza agli incantesimi e riduzione del danno» in `plans/CHANGELOG.md`
- **Testo:** il plugin 3.5 ha `difese.toml` (sei razze dell'SRD con la RI «N + livelli di classe», monaco, RD del barbaro per livello) e `verifica_scheda` ha la verifica `difese` (regole `numero.RI`, `numero.RD`). Misura: violazioni 33 → 34 (RI del Collezionista, 27 contro 38, in attesa del DM); 8 RI giudicate su 26 e 3 RD su 4; banco 6 su 6 e 3 su 3 per verso, su main 0.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** i livelli di classe letti dal nome delle classi non bastano: il Trickster Arcano della drow non veniva letto e la RI attesa veniva 19 invece di 21. Si contano i dadi vita oltre quelli della razza. Il nome della razza nel titolo non basta: «Cultista Rakshasa» è un umanoide, e conta il tipo della scheda. I sensi delle razze non si sono fatti perché `conformita_statblocchi` li controlla già.

### MS-0100 · 2026-11-13 · ADR-0126 lotto 7: le immunità del tipo

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole schede
- **Origine:** addendum della riga del 2026-11-13 «ADR-0126, lotto 7 terza parte: le immunità del tipo» in `plans/CHANGELOG.md`
- **Testo:** `difese.toml` ha `[difese.immunita]` (le immunità che l'SRD dà a sette tipi di creatura) e la verifica `difese` ha la regola `tratti.immunita`: la scheda scrive «tratti dei …» o tutte le immunità del tipo. Misura: violazioni 34 → 37 (deathlock, leone spettrale e leone crudele scheletrico senza i tratti dei non morti, in attesa del DM); 18 schede in regola su 21; banco 16 su 18, su main 0.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** i miconidi scrivono «tratti vegetali», senza «dei»: la formula deve accettarla, altrimenti quattro schede giuste diventano violazioni. La parola «mente» da sola combacia con gli avverbi («completamente»): va cercata come parola intera. La scheda di prova dei test ha Int 10, quindi un costrutto di prova non è mai «senza mente» se non glielo si toglie.

### MS-0101 · 2026-11-13 · ADR-0126 lotto 7: i linguaggi automatici

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole schede
- **Origine:** addendum della riga del 2026-11-13 «ADR-0126, lotto 7 quarta parte: i linguaggi automatici» in `plans/CHANGELOG.md`
- **Testo:** il plugin 3.5 ha `linguaggi.toml` (linguaggi automatici delle sette razze dell'SRD, Druidico del druido) e `verifica_scheda` ha la verifica `linguaggi` (regola `tratti.linguaggi`), solo per chi scrive la riga dei linguaggi. Misura: violazioni 37 → 37; 7 schede giudicate su 24; banco 13 su 13, su main 0. Il lotto 7 è chiuso.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** il numero dei linguaggi non si conta di proposito. Le schede dei PNG hanno linguaggi regionali (Chondathan, Illuskan, Shaaran) che l'SRD non conosce e non scrivono i gradi di Parlare Linguaggi: un conto darebbe violazioni che sono scelte del DM. Chi non scrive la riga non è una violazione, perché il blocco 3.5 non la prevede.

### MS-0102 · 2026-11-13 · ADR-0126 lotto 8: il valore dell'equipaggiamento

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole schede
- **Origine:** addendum della riga del 2026-11-13 «ADR-0126, lotto 8 prima parte: il valore dell'equipaggiamento» in `plans/CHANGELOG.md`
- **Testo:** il plugin 3.5 ha `oggetti.toml` (623 prezzi degli oggetti magici dell'SRD, prezzo del potenziamento, valore dell'equipaggiamento di un PNG per livello) e `verifica_scheda` ha la verifica `ricchezza` (regola `equipaggiamento.valore`). Misura: violazioni 37 → 37, non verificabili 372 → 374; banco 24 violazioni e 88 non verificabili su 112, su main 0.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** la tabella dei PNG (DMG 3.5, Tabella 4-23) non è nell'SRD: nel repo stanno solo i venti numeri, riscontrati su realmshelps.net. La somma è un minimo di proposito: si contano solo gli oggetti dal prezzo certo, così una violazione è sicura e sotto la tabella non si dice niente. 88 schede su 112 del banco restano non verificabili perché il plugin non ha il modificatore di livello delle razze dei mostri: è il resto del lotto 5 e alzerebbe questa misura più di ogni altra aggiunta.

### MS-0103 · 2026-11-13 · ADR-0126 lotto 5: il modificatore di livello delle razze senza dadi vita

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole schede
- **Origine:** addendum della riga del 2026-11-13 «ADR-0126, lotto 5 quarta parte: il modificatore di livello delle razze senza dadi vita razziali» in `plans/CHANGELOG.md`
- **Testo:** il plugin 3.5 ha `mdl.toml` (dieci razze che l'SRD presenta come combattenti di 1° livello, con il loro modificatore di livello) e la verifica `ricchezza` lo usa per il livello effettivo. Misura: violazioni 37 → 37, non verificabili 374 → 374; banco della ricchezza: violazioni 24 → 57, non verificabili 88 → 55.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** `creature_base.toml` non ha queste razze perché nell'SRD non hanno dadi vita razziali: il loro blocco è un combattente di 1° livello, ma la riga «Level Adjustment» c'è. Una scheda che nomina un modello (mezzo-drago, vampiro, immondo) non si giudica: il modello cambia il modificatore e il plugin non ha ancora i modelli.

### MS-0104 · 2026-11-13 · ADR-0126 lotto 8: capacità speciali, pozioni, pergamene, bacchette

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole schede
- **Origine:** addendum della riga del 2026-11-13 «ADR-0126, lotto 8 seconda parte: capacità speciali, pozioni, pergamene, bacchette» in `plans/CHANGELOG.md`
- **Testo:** `oggetti.toml` ha le capacità speciali di armi, armature e scudi e i prezzi delle pergamene; la verifica `ricchezza` legge i nomi italiani dal lessico e conta capacità speciali, pozioni, pergamene e bacchette con le cariche scritte. Misura: violazioni 37 → 37; valore riconosciuto nel Bestiario 224.000 → 267.830 mo; banco, seconda prova: 41 → 57 su 125.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** la prima versione cercava le capacità in tutto il tratto fino alla virgola e prendeva «Cerchio Sacro» (il nome di un arco di Lythiel) per la capacità «sacra»: 2.000 mo diventavano 18.000. Per questo una capacità conta solo se sta attaccata al nome dell'arma o al bonus. La somma deve restare un minimo sicuro: nel dubbio non si conta.
### MS-0105 · 2026-11-13 · ADR-0126: RI del Collezionista 38 e tratti dei non morti a tre schede

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole schede
- **Origine:** addendum della riga del 2026-11-13 «ADR-0126, due decisioni del DM sulle card delle difese» in `plans/CHANGELOG.md`
- **Testo:** il DM ha scelto sulle card la RI 38 dell'SRD per il Collezionista (27 del rakshasa + 11 livelli di classe) e la riga «Tratti dei non morti» per deathlock, leone spettrale e leone crudele scheletrico. Le quattro schede sono corrette e `IN_ATTESA` di `test_difese.py` è vuoto. Misura: violazioni 37 → 33.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** le due card erano rimaste aperte dalle PR dei lotti 7 seconda e terza parte; le schede non si toccano senza la risposta del DM, quindi fino a oggi stavano nell'elenco in attesa. La RI 27 era quella del rakshasa base: la regola dell'SRD la alza di uno per livello di classe.
### MS-0106 · 2026-11-13 · ADR-0131: il volume da stampa è anche PDF/A-2a

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0131 ADR-0129 ADR-0130
- **Temi:** stampa booklet archiviazione document-ai
- **Origine:** addendum della riga del 2026-11-13 «ADR-0131: il volume da stampa è anche PDF/A-2a» in `plans/CHANGELOG.md`
- **Testo:** Terza tecnica della richiesta del DM del 2026-11-13 («continua con le prossime che mancano e che misurate migliorano»). `export_booklet_typst` chiede a typst PDF/A-2a insieme a PDF/UA-1. veraPDF 1.28.2 sui 20 booklet, main 683480af: PDF/A-2a 0/20 e 544 controlli falliti (6.2.10-2 ×484 trasparenza senza intento d'uscita, 6.6.4-1 ×20 e 6.6.2.3.1 ×40 metadati XMP); ramo 20/20 e 0. PDF/UA-1 resta 20/20, pagine 985 = 985, testo estratto identico, peso 75,2 → 75,3 MB.
- **Trovato nel repo:** `plans/adr/ADR-0131-il-volume-da-stampa-e-anche-pdf-a-2a.md` · `plans/esperimenti/pdfa-2026-11-13/MISURE.md` · `scripts/tests/test_pdfua.py` (TestPdfA)
- **Solo qui:** typst 0.15.2 rifiuta PDF/A-4 con PDF/UA-1 («mutually incompatible»: A-4 vuole PDF 2.0, UA-1 PDF 1.7); A-2a, 2b, 2u e 3a si combinano. 86 pagine su 985 hanno pixel diversi a 40 dpi, al più 3 livelli su 255 e in media 1: è l'intento d'uscita sRGB, non si vede. Ghostscript `-dPDFA` scartato senza misura perché rifà il PDF e perde i tag. La voce è nata MS-0105 ed è diventata MS-0106 al riallineo, dopo la #414 delle regole.

### MS-0107 · 2026-11-13 · ADR-0091: le schede nell'ordine di Burnt Offerings

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0091
- **Temi:** schede stampa booklet
- **Origine:** riga del 2026-11-13 «ADR-0091, aggiornamento: le schede nell'ordine delle AP PF1e» in `plans/CHANGELOG.md`
- **Testo:** Jfs, 2026-11-13 20:21: confrontare le schede con Pathfinder 1e e Red Hand of Doom, «secondo me si è perso qualcosa, manca ad esempio la voce dell'equipaggiamento». Misura su 205 schede: Equipaggiamento 46 (34 delle 90 con livelli di classe), Linguaggi 26, Qualità speciali 15, nessuna separa l'equipaggiamento da combattimento. Sulla card ha scelto «Voci mancanti, ordine PF1e»: Tattiche fra Attacco e Statistiche. 99 schede riordinate, pagine dei booklet 985 → 985.
- **Trovato nel repo:** `ADR-0091` → `plans/adr/ADR-0091-la-scheda-del-png-ha-una-forma.md`
- **Solo qui:** la consigliata sulla card era tenere l'ordine di prima, e Jfs ha scelto l'altro. Il secondo passo automatico ha spostato la sola etichetta «Tattiche» in tre schede che hanno le tattiche in paragrafi numerati (i due Ghaurush, Zin'thara): `sezioni_leggibili` si ferma alla prima riga vuota seguita da un paragrafo, quindi quelle si spostano a mano. In appendice la scheda di chi ha la riga breve nel capitolo esce senza Tattiche: è voluto (ADR-0107), non una perdita.

### MS-0108 · 2026-11-13 · ADR-0126 lotto 8: adamantio, mithral, bastoni con le cariche

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole schede
- **Origine:** addendum della riga del 2026-11-13 «ADR-0126, lotto 8 terza parte: adamantio, mithral, bastoni con le cariche» in `plans/CHANGELOG.md`
- **Testo:** `oggetti.toml` ha il costo in più di adamantio e mithral per categoria; la verifica `ricchezza` lo somma al potenziamento e conta i bastoni con le cariche scritte. Misura: violazioni 33 → 33, non verificabili 374 → 375; banco, terza prova: 1 → 52 su 125. Nella stessa PR le risposte di Jfs a cinque card del 13/11 (thread dell'audit): duergar con classi da PG a GS 2 e 8 con i file rinominati, goblin combattente di 1° a GS 1/3, tre righe di Balvar rimesse intere (Jfs non ha scelto la consigliata «tieni i tagli»), Terros 348 pf, «Virare» al posto di «Virata».
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** «scudo pesante» sta anche fra le armi del plugin: la prima versione contava uno «scudo pesante di adamantio» come un'arma di adamantio (3.000 mo), ma la tabella dell'SRD non prezza uno scudo di adamantio. Un nome che è anche scudo o armatura non prende il prezzo dell'arma. Il bastone del fuoco di Ghaurush (10 cariche, 3.550 mo) porta la sua scheda sopra la tabella di 1.300 mo: resta non verificabile perché la razza non ha un modificatore di livello noto.
### MS-0109 · 2026-11-13 · Piano di recupero: D5 chiusa e lotto L4, il registro delle adozioni prende i lotti interni

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0076
- **Temi:** piani decisioni adozioni registro
- **Origine:** riga del 2026-11-13 «L4 · I piani fermi, una casella alla volta (e D5 chiusa)» in `plans/CHANGELOG.md`
- **Testo:** Jfs ha risposto voce per voce alla quinta domanda del piano di recupero sulle card del thread audit (13/11, 23:40-23:50): convertitori e shellcheck nel blocco piattaforma v1.5.0; frecce sulle mappe in attesa di un caso vero; dossier di ARC-09 dopo ARC-07 al tavolo; Foundry quando lo usa; carte del Drappo subito in un thread a parte; riassunto del Drappo dopo una serata; whisper.cpp in prova su una serata; carta del cielo sì per ARC-09; template PF1e sì col thread delle regole; incontri tarati alla chiusura della v1.2.0; Blockbench in attesa. Due card nel thread del piano: il registro prende solo le condizioni misurabili (R-6), e Blockbench aspetta una serie ComfyUI vera.
- **Trovato nel repo:** `plans/PIANO-RECUPERO-DECISIONI-E-REVISIONI-INCOMPIUTE-2026-10.md` (R-6, D5, L4) · `plans/adozioni-in-attesa.json` · `scripts/adozioni_in_attesa.py`
- **Solo qui:** la prima condizione di Blockbench («lo script per le serie ComfyUI su main») era vera dal 2026-09-05 (`scripts/comfyui_batch.py`, 494174ce): la riga di RICERCA-TOOL-LGM §3.3 che lo diceva «non fatto» era ferma da settembre. Le cinque attese lasciate fuori dal registro non hanno nessun allarme: le trova solo la routine del lunedì leggendo i piani. La soglia di 3 righe per «serie vera» e shellcheck nella v1.5.0 sono deduzioni del thread, non risposte di Jfs. La voce è nata MS-0108 ed è diventata MS-0109 al riallineo, dopo la #417 delle regole; il numero MS-0118 assegnato prima non è servito, perché la PR è entrata prima delle altre in coda.

### MS-0110 · 2026-11-14 · RICERCA-TOOL-LGM-2026 §3.1: la carta del cielo di Zalkatar

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0005 ADR-0019
- **Temi:** arc09 handout immagini indagine
- **Origine:** riga del 2026-11-14 «§3.1, la carta del cielo come handout» in `plans/CHANGELOG.md`
- **Testo:** Jfs, 2026-11-13: «Sì, per ARC-09» alla carta del cielo come indizio; sulla card della pista ha scelto la Torre invisibile, «dove cammina» (consigliata). Stellarium 23.4 da apt gira nel container con Xvfb e Mesa software; uno script `.ssc` dà un PNG 1400×1400. Cultura del cielo `rumblingstone` con dieci figure sopra le posizioni reali (Hipparcos); stella-chiave HIP 81833 nel Sigillo, allo zenit a latitudine 38,922, sul meridiano alle 00:04 UT del 2000-06-01 a longitudine 0 (= mezzanotte del 30 Mirtul, giorno 152). Handout 7 con nota DM a tre strati.
- **Trovato nel repo:** `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-HANDOUTS.md` (handout 7) · `09_…/Immagini-Handout/carta-del-cielo/PROVENIENZA.txt`
- **Solo qui:** la voce è nata MS-0108 ed è diventata MS-0110 al riallineo, dopo la #417 e la #421. La 23.4 di Ubuntu non ha il plugin SkyCultureMaker citato nel §3.1: la cultura del cielo è scritta a mano nei file `.fab`. Il segno di selezione è l'unico modo trovato per cerchiare la stella: `MarkerMgr.markerEquatorial` non disegna nulla nella 23.4, e il segno è animato (due lanci differiscono in 36×36 pixel). A mezzanotte esatta la stella è a un grado dal meridiano, quindi lo script usa le 00:04. Il punto di consegna l'ha deciso Jfs sulla card il 2026-11-14 («tutte e due»: il mago dei piromanti drow, e Sethrax come seconda occasione); anche la distanza del passo, un grado a sud (circa 110 km), l'ha decisa Jfs sulla seconda card: nessun `[INFERRED]` resta nell'handout. Il dossier delle piste di ARC-09 è fermo fino alla fine di ARC-07 al tavolo.

### MS-0111 · 2026-11-13 · B3: le carte da tavolo del Drappo prima della serata

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0020 ADR-0129 ADR-0131
- **Temi:** stampa drappo standalone tavolo
- **Origine:** riga del 2026-11-13 «Voce B3 della ricerca sul modulo pubblicabile: le carte da tavolo del Drappo» in `plans/CHANGELOG.md`
- **Testo:** Jfs ha scelto «Subito» sulla card delle carte da tavolo del Drappo di Tarsilia (voce B3 di `plans/RICERCA-COSA-SERVE-A-UN-MODULO-PUBBLICABILE.md`), contro la consigliata di aspettare una serata vera come diceva il §5. Fatte nella catena typst dei booklet: 36 carte 63 × 88 mm in quattro fogli A4, PDF/UA-1 e PDF/A-2a conformi con veraPDF 1.28.2 (0 controlli falliti); misura_stampa delle carte senza errori. La voce B3 resta 🟡 finché una serata non dice quali carte servono.
- **Trovato nel repo:** `10-stand-alone/Il-Drappo-di-Tarsilia/homebrew/README.md` (Le carte da tavolo) · `docs/reference/RIFERIMENTO-BOOKLET.md` §1.2-bis · `scripts/tests/test_carte_tavolo.py`
- **Solo qui:** la voce è nata MS-0108 sul ramo ed è diventata MS-0111 al riallineo dopo #417, #421 e #422 (il coordinatore aveva detto prima MS-0116, poi corretto: il check vuole numeri consecutivi). Gli scudi della serie Golarion portano nel cartiglio il motto del Palio («Pungo solo chi mi assale» per l'Istrice): sulle carte le scritte si tolgono alla lettura e il cartiglio resta vuoto, perché copiare gli SVG avrebbe fatto copie vecchie (CONTRADE §7). La griglia delle Lunghezze sul segnaposto è una scelta di disegno, non una regola: le regole dicono «su un foglio a vista, una riga per contrada».

### MS-0112 · 2026-11-13 · ADR-0132: le copie delle immagini tengono la provenienza

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0132 ADR-0019
- **Temi:** immagini provenienza booklet ai-generativa
- **Origine:** addendum della riga del 2026-11-13 «ADR-0132: le copie delle immagini tengono la dichiarazione di provenienza» in `plans/CHANGELOG.md`
- **Testo:** Quarta tecnica della richiesta del DM del 2026-11-13. 28 master del repo hanno un manifesto C2PA firmato (Google per il Drappo e Durik, OpenAI per tre ritratti di Hella) con la sorgente digitale IPTC; le copie `web/` che vanno nei booklet la perdevano alla ricompressione. `provenienza_immagini.py` la riscrive nella copia come XMP IPTC senza ricomprimere. Copie etichettate 0 → 28 su 28; immagini JPEG nei 20 PDF 0 → 36 su 89; pixel e pagine identici.
- **Trovato nel repo:** `plans/adr/ADR-0132-le-copie-delle-immagini-tengono-la-provenienza.md` · `plans/esperimenti/provenienza-immagini-2026-11-13/MISURE.md` · `scripts/provenienza_immagini.py`
- **Solo qui:** Gemini mette il manifesto C2PA in un blocco di testo del PNG («Raw profile type app11») scritto in esadecimale, con un'intestazione che ha cifre sue: cercare «c2pa» nei byte del file ne trovava 18 su 28, e togliere tutti i caratteri non esadecimali sfasava la decodifica; si tengono solo le righe lunghe di esadecimale. Typst incorpora il JPEG così com'è, quindi l'XMP arriva dentro il PDF. Firmare le copie con c2pa-python scartato: chiede un certificato della lista di fiducia C2PA. Una prima corsa di misura è stata buttata perché l'export girava nella cartella di lavoro mentre cambiavo ramo: le misure lunghe vanno in un worktree a parte. Le 24 copie senza manifesto (20 di ARC-07, 4 ritratti dei PG) restano senza etichetta: dichiararle è una scelta del DM.

### MS-0113 · 2026-11-14 · ADR-0091: le voci che mancavano in sei schede di ARC07-DEF-4

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0091
- **Temi:** schede stampa booklet regole
- **Origine:** riga del 2026-11-14 «ADR-0091, le voci che mancavano nelle schede di ARC07-DEF-4» in `plans/CHANGELOG.md`
- **Testo:** seconda PR della scelta del DM «Voci mancanti, ordine PF1e» (2026-11-13). Linguaggi, Qualità speciali e «Altro equipaggiamento» in sei schede, solo da ciò che la scheda usa già o che l'SRD 3.5 dà alla razza. La serata Notte e Alba passa da 125 a 126 pagine e il booklet completo da 158 a 159: la scheda di Balvar si spezza su due pagine, e il DM l'ha accettato sulla card del 2026-11-14.
- **Trovato nel repo:** `ADR-0091` → `plans/adr/ADR-0091-la-scheda-del-png-ha-una-forma.md` · `docs/audit/stampa-booklet.json`
- **Solo qui:** bastano quattro righe in più nelle schede di guardie e sacerdote per spezzare Balvar, prima ancora che le sue tre righe tornino intere. `verifica_scheda` legge l'equipaggiamento solo da una riga che comincia con «Equipaggiamento»: non vede né la voce dentro le Statistiche (la forma di ADR-0091) né «Altro equipaggiamento», quindi la misura di `ricchezza` non si muove; detto al thread delle regole. `linguaggi.toml` ha solo le razze dei PG: per hobgoblin e orco i linguaggi automatici stanno nelle voci dei mostri dell'SRD. Sulla card avevo scritto «due pagine affiancate» senza verificarlo, e l'ho corretto subito dopo. La riga 994 di questo file è storia e non si corregge, anche dove l'audit del 2026-11-13 la trova superata. Nella stessa PR le righe ferme trovate dall'audit del 2026-11-13: P09 e inventario Gemini in STATO-E-ORDINE, casella VOL-3 del piano di stampa.

### MS-0114 · 2026-11-14 · ADR-0134: l'equipaggiamento standard dai Codex PF1e entro il valore del 3.5

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0134, ADR-0126
- **Temi:** regole schede equipaggiamento
- **Origine:** riga del 2026-11-14 «ADR-0134 e ADR-0126, lotto 8 quarta parte: l'equipaggiamento standard» in `plans/CHANGELOG.md`
- **Testo:** Jfs, 2026-11-13 sera: l'equipaggiamento standard di mostri e PNG non si inventa, si prende dalle tabelle dei manuali in modo deterministico; sulla card ha scelto «Codex PF1e, livello effettivo». Nel repo entrano i 454 PNG dei due Codex, la Tabella 14-9, il prezzo base degli oggetti comuni, la regola «Improving Monsters» e il registro delle regole custom con la voce RC-001. Sette schede vere risultano sopra la Tabella 4-23 (Avarthel, Bothor e Malvur, il comandante dei mercenari di Dauth, il blackguard e il chierico di Abbathor, Krusk, Ur-Vrax): Jfs ha risposto «Tieni e dichiara» alle sette card il 2026-11-14 e ogni scheda porta la riga «Equipaggiamento sopra la tabella: scelta del DM», senza cambiare numeri. Misura: violazioni 30 → 30 (37 senza le dichiarazioni), non verificabili 372 → 374; banco, quarta prova 0 → 50 su 118.
- **Trovato nel repo:** `ADR-0134` → `plans/adr/ADR-0134-l-equipaggiamento-standard-viene-dai-codex-pf1e-entro-il-valore-del-3-5.md`; `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** le sette schede sopra la tabella non vengono dal prezzo base ma dal leggere l'equipaggiamento dove le schede lo scrivevano già, dentro la riga delle Statistiche: prima la verifica non lo vedeva. Una scheda scrive l'equipaggiamento due volte (recinto e prosa) e la prima versione l'avrebbe contato doppio. La quarta riga della Tabella 14-9 nel PRD somma 1.750 mo nelle categorie contro un totale di 1.650. Il thread del volume ha segnalato le forme non lette; Durin non risulta sopra la tabella con la misura di oggi.

### MS-0115 · 2026-11-14 · RICERCA-TOOL-LGM-2026 §3.1: la carta del cielo con Stellarium 26.2

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0005 ADR-0019
- **Temi:** arc09 handout immagini indagine
- **Origine:** riga del 2026-11-14 «§3.1, la carta del cielo passa a Stellarium 26.2» in `plans/CHANGELOG.md`
- **Testo:** Jfs, 2026-11-14: «usalo e aggiorna Stellarium se migliora il risultato ed il miglioramento è misurabile». Misura: due lanci dello stesso script davano 619 pixel diversi con la 23.4 (la stella-chiave segnata dalla selezione, che è animata) e ne danno 0 con la 26.2 e un segno fisso (`MarkerMgr.markerEquatorial`). Sulla card del 2026-11-14 Jfs ha scelto «Sì, con il parallelo»: il plugin ArchaeoLines traccia la declinazione 38,922, il parallelo della stella-chiave.
- **Trovato nel repo:** `09_…/Immagini-Handout/carta-del-cielo/PROVENIENZA.txt` · `09_…/Immagini-Handout/carta-del-cielo/carta-del-cielo-zalkatar.ssc` · handout 7 in `Arco-Post-Hammerfist-HANDOUTS.md`
- **Solo qui:** la voce è nata MS-0114 ed è diventata MS-0115 al riallineo dopo la #425. SkyCultureMaker, il plugin nominato nel §3.1, c'è nella 26.2 ma è solo a finestre: non ha comandi da script, quindi `index.json` è scritto a mano e il plugin non migliora alcuna misura. La 26.2 rifiuta i `.fab` («Failed to find index.json») e non ha più `core.setSkyLanguage`. Senza schermo restava appesa a `quitStellarium` finché in `config.ini` non ci sono il luogo fisso, `automatic_updates_enabled=false` e `flag_search_online=false`. L'AppImage legge `/usr/share/stellarium` se c'è una 23.4 installata da apt. ArchaeoLines accende di suo tutte le sue linee: vanno spente una per una; l'etichetta del parallelo non compare nell'immagine. Fra 23.4 e 26.2 senza segno cambiano circa 25.000 pixel di disegno, senza differenze che si vedano.

### MS-0116 · 2026-11-14 · ADR-0133: la scheda a tutta pagina va su due colonne

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0133
- **Temi:** schede stampa booklet typst
- **Origine:** riga del 2026-11-14 «ADR-0133, la scheda a tutta pagina va su due colonne dentro il riquadro» in `plans/CHANGELOG.md`
- **Testo:** terza PR dello standard delle schede. Nelle pagine a una colonna il corpo della scheda esce su due colonne pari dentro il riquadro, come le colonne dei manuali PF1e e 3.5. Scelta del DM sulla card del 2026-11-13, in prova fino al 2026-11-28.
- **Trovato nel repo:** `ADR-0133` → `plans/adr/ADR-0133-la-scheda-a-tutta-pagina-va-su-due-colonne.md` · `scripts/tests/test_scheda_due_colonne.py`
- **Solo qui:** in typst un blocco di altezza fissa con dentro `columns(2)` si spezza da sé a pagina girata e le colonne riprendono: provato con una scheda di 4000 parole, nessuna parola persa. L'altezza del blocco è metà del corpo misurato a mezza larghezza più 16 pt, perché le fasce non si dividono mai a metà esatta. La misura delle righe lunghe non è nel repo: conta le righe dentro i riquadri col fondo del tema larghi più di metà pagina che contengono la fascia DIFESA; un primo conto per corpo del carattere prendeva anche piedi e colophon e dava 80 righe invece di 11. Durante la misura ho usato `git stash` per provare che il test fallisce senza la modifica mentre `misura_stampa` girava: ho fermato e rifatto la misura da capo. Il worktree di confronto aveva ancora la modifica della prova: fermato e rifatto anche quello. Il DM ha visto la prova con la soglia a 6 cm, e la soglia è rimasta quella.

### MS-0117 · 2026-11-13 · I giorni di «chi sa cosa» in state.yaml e la regola T2

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0125
- **Temi:** coerenza storia canone state
- **Origine:** voce scritta con la PR, per la riga del 2026-11-13 «Canone di «chi sa cosa»» in `plans/CHANGELOG.md`
- **Testo:** Il DM ha risposto a D1-D4 della proposta dei giorni e alla riga 69 di ARC07-DEF-1. `conoscenze[]` ha `dal_giorno` e `informato_da`; 27 righe su 33 hanno un giorno: dei 27 proposti il DM ne ha confermati 22 su card («Sì, tranne i 5 a fiducia bassa») e i cinque dedotti senza fonte restano senza giorno (Sonjak su Sal, Ghostlord, Xal'thor sui Bracieri, il Collezionista su Therysol, Therysol sulla cella di Dauth). Il Collezionista sa dei Custodi e degli artefatti dalla sua gilda, dal Giorno 22 (card del DM). Lettera di Brenna: Thorik comandante, niente «Custodi Eterni», consegna al Giorno 22; Brenna sa della vittoria dal Giorno 19 (uccelli) e di Lorana di persona. Norro conosce il titolo dal Giorno 23. DEF-1 r.69: «I Rumbling Stones». `coerenza_campagna fatti --state` ha T2; su main 0 violazioni.
- **Trovato nel repo:** `ADR-0125` → `plans/adr/` (file ADR-0125, «i giorni di chi sa cosa e la regola T2») · la proposta → `plans/esperimenti/grafo-eventi-2026-11-12/PROPOSTA-GIORNI-CHI-SA-COSA.md`
- **Solo qui:** T1 non è entrata perché state.yaml non ha chiave del fatto, alias e finestre dei file; T2 senza chiave del fatto confronta i PNG e non i fatti. Brenna non ha `informato_da: tempestas`: col giorno 19 sarebbe stata una catena rotta, perché Tempestas ha la sua prima riga al 21, e il DM ha messo gli uccelli come fonte della vittoria. Zalkatar ha il giorno 26 scritto, uguale a quello di Sethrax che lo informa nello stesso giorno. Le righe 6 e 17 (Conte Valerius) restano doppie: nessuna risposta del DM. Per la riga del Collezionista il canone non dava una fonte sola: Sonjak non sa delle tre gemme e Mira non ha legami con la gilda, quindi è andata a card. Il dossier del DM rigenerato porta anche i livelli degli archi che erano rimasti indietro dal 17/10. Il coordinatore aveva prenotato MS-0114: il cancello vuole la sequenza, quindi il numero si rifà al riallineo.

### MS-0118 · 2026-11-14 · Generatore, lotto J: i sette modelli semplici di PF1e

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0034
- **Temi:** generatore creature modelli pf1e
- **Origine:** riga del 2026-11-14 «Lotto J, i modelli semplici di PF1e» in `plans/CHANGELOG.md`
- **Testo:** Jfs ha autorizzato il lotto J sulla card del 2026-11-13 («Sì, col thread delle regole»). Il generatore applica al blocco finito i sette modelli semplici del Bestiary di PF1e senza cambiare il GS scritto: i numeri stanno in `sistemi/pf1e/dati/modelli.toml` con la fonte per riga, il conto in `scripts/dmcore/modelli.py`, l'opzione è `--template`. `--piu-cattivi` è `--template advanced`. Gli archetipi di classe restano fuori.
- **Trovato nel repo:** `ADR-0034` → `plans/adr/ADR-0034-generare-dalle-tabelle.md`
- **Solo qui:** il vecchio conto del modello Avanzato lasciava ferma l'iniziativa e scriveva «+2 Advanced» nel dettaglio della CA invece di alzare Destrezza e armatura naturale; l'ha trovato il test del conto esatto. `pf-dado` registra i dadi e i bonus che non vengono dalla Costituzione, quindi un modello non lo tocca: cambia il bonus nella riga del tipo. I dadi di danno seguono le tabelle delle armi del Core Rulebook; da 2d6 in su le tabelle delle armi e degli attacchi naturali divergono, e un dado che la tabella non ha resta com'è e viene dichiarato. Per disfare un modello serve la traccia di ciò che ha fatto: il passo dei dadi all'ingiù non è l'inverso di quello all'insù.

### MS-0119 · 2026-11-14 · Regole, lotto 7 quinta parte: linguaggi di hobgoblin, orco, drow, duergar

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole linguaggi razze verifica-scheda
- **Origine:** riga del 2026-11-14 «lotto 7 quinta parte» in `plans/CHANGELOG.md`
- **Testo:** La verifica `linguaggi` giudica anche nove razze senza dadi vita razziali, coi linguaggi automatici che l'SRD scrive nel capitolo dei mostri. L'ha chiesto il thread del volume. Schede giudicate nel Bestiario 7 → 14 su 24, banco 13 → 27 su 27, nessuna violazione e nessuna scheda toccata.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** le razze coi dadi vita razziali (bugbear, gnoll, ogre, troll) restano fuori apposta: la riga dell'SRD è per il personaggio giocante. Un test vecchio dava il drow come «razza fuori dalla tabella» ed è stato girato.

### MS-0120 · 2026-11-14 · Regole, lotto 6 terza parte: razze dei mostri, taglia e velocità nelle abilità

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole abilità razze saltare verifica-scheda
- **Origine:** riga del 2026-11-14 «lotto 6 terza parte» in `plans/CHANGELOG.md`
- **Testo:** Il margine dei gradi contato voce per voce vale anche per nove razze senza dadi vita razziali. Entrano il +4 di taglia a Nascondersi dei Piccoli e il modificatore della velocità a Saltare. Una violazione nuova, vera: Bothor e Malvur hanno Saltare +6 dove la regola dà +2. Il DM ha risposto «Correggi a +2» sulla card e la scheda è corretta.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** la prima estrazione dava «hide = 1» ai Piccoli, perché l'espressione prendeva il «+1» dell'attacco nella stessa frase; l'ha mostrato il diff del file dati. Le schede di prova dei talenti erano un orco barbaro tarato sul margine fisso: ora sono uno gnoll.

### MS-0121 · 2026-11-14 · Regole, lotto 7 sesta parte: velocità di hobgoblin, orco, drow, duergar

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole velocità razze armature verifica-scheda
- **Origine:** riga del 2026-11-14 «lotto 7 sesta parte» in `plans/CHANGELOG.md`
- **Testo:** La verifica `velocita` giudica anche nove razze senza dadi vita razziali: schede giudicate 18 → 34. Due violazioni vere, su card al DM: la Furia della Mano a 12 m con un'armatura media e il bladebearer hobgoblin con il nome dell'armatura sbagliato rispetto alla fonte PCGen. Il DM ha risposto sulle card: corazza di mithral per la Furia (resta a 12 m), giaco di maglia +1 per il bladebearer.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** due schede di hobgoblin regolari scrivono 6 m senza scomporre la CA: la prima versione le dava per violazioni, ed erano solo armature non nominate. Da lì la regola del dubbio. La correzione diretta del nome dell'armatura del bladebearer è stata fermata: una scheda si cambia solo con la risposta del DM, anche quando è un errore di trascrizione.

### MS-0122 · 2026-11-14 · Regole, lotto 8 quinta parte: la ricchezza di un file con più schede

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole ricchezza equipaggiamento master verifica-scheda
- **Origine:** riga del 2026-11-14 «lotto 8 quinta parte» in `plans/CHANGELOG.md`
- **Testo:** `ricchezza` giudica scheda per scheda anche i file con più schede. Prima usciva senza dire niente, e ARC07-DEF-4 non era controllato contro la Tabella 4-23. Una violazione vera: Durin Rocciadura ha 6.137 mo di equipaggiamento contro i 5.600 di un PNG di 6°. Il DM ha scelto sulla card del 14/11 lo scudo pesante perfetto al posto del +1: CA 22 → 21, valore sotto il tetto, tre booklet rigenerati.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** nella #425 era stato scritto che le schede allungate di ARC07-DEF-4 non davano violazioni nuove: era vero solo perché non erano lette. L'ha notato il thread del volume, ed è stato detto a Jfs. Una misura che tace va controllata: tace perché è in regola o perché non guarda?

### MS-0123 · 2026-11-14 · Regole, lotti 6 e 7: velocità, linguaggi e abilità di un file con più schede

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole velocita linguaggi abilita master verifica-scheda
- **Origine:** riga del 2026-11-14 «lotti 6 e 7: velocità, linguaggi e abilità di un file con più schede» in `plans/CHANGELOG.md`
- **Testo:** `velocita`, `linguaggi` e `abilita` giudicano scheda per scheda i file con più schede, con la stessa funzione di `ricchezza` (`_scheda_per_scheda`). Violazioni 30 → 30, non verificabili 383 → 384. Nei 5 master con più recinti `velocita` legge 11 schede (prima 0), `linguaggi` 3 (prima 0), `abilita` 11 (prima 5).
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** il guadagno è piccolo e va detto: nessuna violazione nuova, e 13 schede su 30 dei master non si leggono perché il recinto non ha attributi o GS. Per misurare contro la versione di prima serve un worktree pulito: `git worktree add` su una cartella rimasta da una prova vecchia non la aggiorna, e la prima misura confrontava con un commit di giorni fa (54 violazioni invece di 30).
### MS-0124 · 2026-11-14 · ADR-0134: il corredo delle schede PCGen e i Codex come complemento

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0134
- **Temi:** schede equipaggiamento regole bestiario
- **Origine:** riga del 2026-11-14 «ADR-0134, regola RC-001 applicata alle prime undici schede del Bestiario» in `plans/CHANGELOG.md`
- **Testo:** undici schede di `Bestiario/mostri/` hanno le voci «Equipaggiamento da combattimento» e «Altro equipaggiamento». Il corredo è quello della riga «Possessions» dell'export PCGen; dai Codex PF1e entrano solo uso limitato e attrezzatura, entro la Tabella 4-23 al livello effettivo. Nessun numero di scheda cambia.
- **Trovato nel repo:** `ADR-0134` → `plans/adr/ADR-0134-l-equipaggiamento-standard-viene-dai-codex-pf1e-entro-il-valore-del-3-5.md` · `campaign/REGOLE-CUSTOM.md`
- **Solo qui:** l'audit dell'equipaggiamento guardava solo i file .md e dava 24 schede senza corredo: dodici lo avevano nell'export PCGen (riga «Possessions», o righe EQUIPNAME nel .pcg). Tolto quello, il PNG dei Codex aggiunge poco: armi e armature doppiano quelle della scheda, mantelli e anelli cambierebbero i numeri. Tre export stanno sopra il tetto (duergar chierico 3, Ainin, orco regular) e l'orco regular non torna con la scheda confermata il 18/10: decisioni del DM, fuori da questa PR. Scrivere il mantello della resistenza nel corredo fa rifare a `genera_attributi.py --rigenera --scrivi` la marca della Saggezza (hobgoblin regular), e dopo va riscritta l'impronta delle creature. `ricchezza` somma un minimo: i valori nelle note delle schede sono contati a mano coi prezzi dell'SRD.

### MS-0125 · 2026-11-14 · Regole, lotto 8 sesta parte: merci, proiettili, pezzi doppi e arco composito

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole ricchezza prezzi oggetti merci proiettili arco-composito verifica-scheda
- **Origine:** riga del 2026-11-14 «lotto 8 sesta parte: merci, proiettili, pezzi doppi e arco composito nei prezzi 3.5» in `plans/CHANGELOG.md`
- **Testo:** `ricchezza` conta le merci dell'SRD 3.5, i proiettili, le armi a più pezzi, lo scudo d'acciaio, la mezza armatura, le pozioni con la forza nel nome e l'arco composito con la Forza scritta. I dati li genera `estrai_oggetti.py` in `oggetti.toml` (`merci`, `ammo`, `scudi_acciaio`, `arco_forza`). Elenco dei Codex del thread del volume: 0 → 63 voci col prezzo su 96. Nel repo 472 → 489 voci col prezzo. Violazioni 30 → 30, non verificabili 384 → 384.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** il guadagno sul repo di oggi è di 17 voci: il lavoro serve alle schede che il thread del volume riempie dai Codex. Errori trovati per strada e corretti: gli shuriken prezzati come arma e non come proiettili, «unholy water» letta come acqua santa, «pozione di scudo della fede +2» letta come scudo +2, «arco lungo composito (+1 For)» contato 100 mo invece di 200. Le 33 voci che ha solo PF1e non si prezzano dall'SRD 3.5 e vanno a card.

### MS-0126 · 2026-11-14 · Regole, lotto 5 quinta parte: i draghi veri per colore e categoria d'età

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole draghi creatura-base grado-di-sfida armatura-naturale verifica-scheda
- **Origine:** riga del 2026-11-14 «lotto 5 quinta parte: i draghi veri per colore e categoria d'età» in `plans/CHANGELOG.md`
- **Testo:** `creature_base.toml` ha le 120 voci dei draghi veri dell'SRD 3.5 per colore ed età, generate da `estrai_creature_base.py`. `verifica_scheda` giudica armatura naturale e grado di sfida di un drago che dichiara colore ed età. Violazioni 30 → 33, non verificabili 376 → 380. Le tre violazioni nuove (Arbitrax due, Tyrgarun una) sono su card al DM.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** la prima versione dava tre violazioni false su Skullcrusher: ha «Avanzato» nel tipo (+2 di armatura naturale, canone del DM) e ora un modello dichiarato esce «non verificabile». Dadi vita diversi dall'età non sono una violazione perché i draghi crescono dentro l'età. L'adulto rosso dell'SRD ha Sag 19, più del maturo: è così nella fonte e i dati generati non si correggono a mano.

### MS-0127 · 2026-11-14 · Regole, lotto 5 sesta parte: il grado di sfida di chi avanza per dadi vita

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole grado-di-sfida avanzamento dadi-vita draghi verifica-scheda
- **Origine:** riga del 2026-11-14 «lotto 5 sesta parte: il grado di sfida di chi avanza per dadi vita» in `plans/CHANGELOG.md`
- **Testo:** `gs.atteso` conta i dadi vita aggiunti a una base dichiarata con la tabella dell'SRD 3.5 (`[gs.avanzamento]`: +1 ogni 4, 3 o 2 dadi vita per tipo, +1 se cresce di taglia). Violazioni 33 → 34, non verificabili 380 → 378. Ozyrrandion è a posto a GS 14; Tyrgarun diventa violazione (18 contro 19) sulla scheda già a card.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** la regola non si applica a una base trovata per nome. Flind (Manuale dei Mostri II) e ogre Skullcrusher (Races of Faerûn) hanno «gnoll» e «ogre» nel nome ma sono mostri loro: contarli come avanzati avrebbe dato due violazioni false (flind GS 1 invece di 3).

### MS-0128 · 2026-11-14 · ADR-0134: le quattro decisioni del DM sul corredo

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0134
- **Temi:** schede equipaggiamento regole bestiario
- **Origine:** riga del 2026-11-14 «ADR-0134, regola RC-001: le quattro decisioni del DM sulle card del 14/11» in `plans/CHANGELOG.md`
- **Testo:** duergar chierico 3 e Ainin tengono il corredo dell'export sopra la Tabella 4-23, dichiarato come scelta del DM; per l'orco regular vale la scheda del 18/10 e non il .pcg; il mantello della resistenza +1 dei Codex entra nel goblin incursore su worg e nel Portalame, coi tiri salvezza +1.
- **Trovato nel repo:** `ADR-0134` → `plans/adr/ADR-0134-l-equipaggiamento-standard-viene-dai-codex-pf1e-entro-il-valore-del-3-5.md` · `campaign/REGOLE-CUSTOM.md`
- **Solo qui:** il «sì» agli oggetti che alzano CA e tiri salvezza tocca in pratica solo il mantello della resistenza +1: l'anello e l'amuleto del Bloodfire Sorcerer Kulkorzhul li ha già, il mantello non entra nel chierico della Mano del Destino (5.567 + 1.000 supera 5.600), la cintura della forza del gigante +2 nel 3.5 non esiste a quel prezzo (punto 7 della regola: DM). Il monaco «Pugno del Destino» resta fuori da questa PR: il suo Riflessi +8 ha un +1 che la scheda non spiega e la scheda è in mano al thread delle regole per la velocità. La riga «Equipaggiamento sopra la tabella: … DM» è quella che `verifica_scheda.ricchezza` riconosce. La scheda dell'orco regular non aveva `voci:` nello statblocco: aggiunte.

### MS-0129 · 2026-11-14 · Regole: le tre risposte del DM su monaco, Arbitrax e Tyrgarun

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole schede variante-del-dm regole-custom draghi grado-di-sfida velocita verifica-scheda
- **Origine:** riga del 2026-11-14 «le tre risposte del DM sulle card» in `plans/CHANGELOG.md`
- **Testo:** il DM ha risposto alle tre card del 2026-11-14. Monaco «Pugno del Destino»: velocità 15 m, «Hobgoblin» nel titolo. Arbitrax: variante del DM, +24 di armatura naturale e GS 15 restano, voce RC-002 delle regole custom. Tyrgarun: molto vecchio, GS 19. `verifica_scheda` accetta una variante dichiarata nella scheda se porta il numero della scheda e «DM», una voce RC o un ADR. Misura contro main 99c09bb6: violazioni 34 → 30, non verificabili 378 → 375.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** la prima forma della dichiarazione cercava il numero in tutta la riga, e «15 contro il 13» faceva passare anche una scheda che scrivesse 13: ora conta solo il primo numero dopo i due punti. Il file di Tyrgarun è stato rinominato in `tyrgarun-blue-very-old-cr19.md`: `extract_statblocks.py --check` boccia un blocco con GS 19 in un file «cr18»; le citazioni vive seguono, quelle storiche no. Il GS «16–17» a terra della Fase 4 e la riga «Boost log» della scheda non sono stati toccati: restano al DM.

### MS-0130 · 2026-11-14 · ADR-0134: il corredo dell'Hobgoblin Bladebearer

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0134
- **Temi:** schede equipaggiamento regole bestiario
- **Origine:** riga del 2026-11-14 «ADR-0134, regola RC-001: il corredo dell'Hobgoblin Bladebearer» in `plans/CHANGELOG.md`
- **Testo:** il Bladebearer ha il corredo dei suoi due export PCGen (Build A nello statblocco, Build B in nota) più una pozione di cura ferite moderate e il mantello della resistenza +1 del «Troglodyte Champion»; tiri salvezza +1.
- **Trovato nel repo:** `ADR-0134` → `plans/adr/ADR-0134-l-equipaggiamento-standard-viene-dai-codex-pf1e-entro-il-valore-del-3-5.md` · `campaign/REGOLE-CUSTOM.md`
- **Solo qui:** la doppia ascia orchesca +1 dell'export ha una testa sola incantata («Axe, Orc Double +1;-»): 60 mo + 600 del perfetto sulle due teste + 2.000 = 2.660 mo; il verificatore la legge come un'ascia +1 da 2.306. Con pozione e mantello la Build A arriva a 7.160 su 7.200: non c'è più posto per niente. La cintura della forza del gigante +2 dei Codex (4.000 mo come i guanti del potere dell'ogre) non entra in nessuna delle schede che la avrebbero dal loro PNG: supera il tetto ovunque, quindi non serve una decisione del DM. Lythiel sta a circa 23.800 mo su 9.400 per l'amuleto della salute +4 che tiene i suoi pf 60: card al DM.

### MS-0131 · 2026-11-14 · Regole, lotto 5 settima parte: il grado di sfida dei modelli dell'SRD

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole grado-di-sfida modelli scheletro zombi mezzo-immondo celestiale verifica-scheda conformita
- **Origine:** riga del 2026-11-14 «lotto 5 settima parte: il grado di sfida dei modelli dell'SRD» in `plans/CHANGELOG.md`
- **Testo:** `gs.atteso` conta dieci modelli dell'SRD 3.5 con `[gs.modelli_gs]`: aumento per soglie di dadi vita (celestiale, immondo, mezzo-celestiale, mezzo-immondo), aumento fisso (mezzo-drago, lich, vampiro, fantasma), grado dai dadi vita (scheletro, zombi). Violazioni 30 → 31, non verificabili 375 → 372 contro main ce805024. Nella stessa PR `conformita_statblocchi` smette di leggere una voce di equipaggiamento come attacco.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** `vampir\w*(?!\s+spawn)` non esclude «vampire spawn», perché `\w*` torna indietro di una lettera: serve `\b` prima del lookahead. L'SRD scrive «Hellhound» nel blocco sotto il titolo «Hell Hound»: `[gs.nomi_base]` in `gs.toml` porta i nomi delle schede alle chiavi dei dati. Il gufo gigante celestiale resta non verificabile perché avanza anche per dadi vita e la sua fonte nomina un modello. Lo Skeletal Dire Lion scrive «2x HD», ma il modello scheletro non raddoppia i dadi vita: lo fa lo zombi.

### MS-0132 · 2026-11-14 · Regole, lotto 5 ottava parte: la base dichiarata con un modello che non ne cambia i numeri

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole creatura-base modelli celestiale immondo avanzamento dadi-vita gufo-gigante verifica-scheda
- **Origine:** riga del 2026-11-14 «lotto 5 ottava parte: la base dichiarata con un modello che non ne cambia i numeri» in `plans/CHANGELOG.md`
- **Testo:** `creature_base.dichiarata` accetta una fonte che nomina celestiale o immondo, la base fra parentesi e i nomi di `[gs.nomi_base]`; `verifica_scheda.creatura_base` accetta i dadi vita di un avanzamento che la fonte dichiara. Violazioni 31 = 31, non verificabili 372 → 369 contro main 2ade1d5c: il gufo gigante celestiale è giudicato per intero e in regola.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** la prima versione faceva dichiarare la base a ogni fonte col nome della creatura accanto a un modello, e l'Ogre Skullcrusher (Races of Faerûn, «Ogre» nel percorso del file citato) prendeva una violazione falsa sul grado di sfida: la base si dichiara solo dopo «SRD», «MM» o «Monster Manual». `_recinti_del_master` non vede un blocco senza `ca:` e `ts:`: una scheda di prova troppo corta non arriva mai a `_base_del_blocco`. Il massimo della riga «Advancement» non è nei dati.

### MS-0133 · 2026-11-14 · ADR-0134: Lythiel senza l'amuleto e i tiri salvezza del monaco

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0134
- **Temi:** schede equipaggiamento regole bestiario png
- **Origine:** riga del 2026-11-14 «ADR-0134, regola RC-001: due decisioni del DM sulle card del 14/11» in `plans/CHANGELOG.md`
- **Testo:** Lythiel perde l'amuleto della salute +4 (Cos 13, pf 44, Tempra +8, Concentrazione +7); il Monaco «Pugno del Destino» prende il mantello della resistenza +1 e passa a +8/+8/+8.
- **Trovato nel repo:** `ADR-0134` → `plans/adr/ADR-0134-l-equipaggiamento-standard-viene-dai-codex-pf1e-entro-il-valore-del-3-5.md` · `campaign/REGOLE-CUSTOM.md`
- **Solo qui:** sulla card di Lythiel il DM aveva tre scelte (tenere il corredo sopra il tetto come scelta del DM, amuleto +2, via l'amuleto) e ha scelto la terza contro la consigliata: l'amuleto era entrato il 16/10 solo per far tornare i pf 60 della scheda. La soglia di morale di Lythiel («sotto 20 pf») non è stata toccata: su 44 pf è quasi la metà, prima era un terzo. Sul monaco le scelte erano regola più mantello (+8/+8/+8), numeri dell'export più mantello (+8/+9/+8), niente mantello; il +8 ai Riflessi dell'export PCGen resta senza spiegazione.

### MS-0134 · 2026-11-14 · Regole: lo Skeletal Dire Lion ha 16 dadi vita e grado di sfida 7

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole grado-di-sfida scheletro skeletal-dire-lion ghostlord decisione-dm
- **Origine:** riga del 2026-11-14 «risposta del DM sulla card dello Skeletal Dire Lion» in `plans/CHANGELOG.md`
- **Testo:** il DM ha scelto sulla card del 2026-11-14 di tenere i 16 dadi vita e di portare il grado di sfida a 7. La scheda toglie «2x HD», il file diventa `skeletal-dire-lion-cr7.md`, `IN_ATTESA` del grado di sfida torna vuoto. Violazioni 31 → 30 contro main e88959fd.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** nel tipo non si può scrivere «avanzato» né ripetere «scheletro» accanto a «skeleton»: `gs.modello_noto` vede un avanzamento o un secondo modello e il grado torna non verificabile. Restano al DM il livello d'incontro delle due righe del viaggio verso Cannath Vale che usano questi leoni e l'armatura naturale +4 (lo scheletro Grande dell'SRD ha +2).

### MS-0135 · 2026-11-14 · A6: il dossier delle piste di ARC-09

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** —
- **Temi:** indagine piste ARC-09 torre-invisibile zalkatar sonjak collezionista ghaurush zin-thara carta-del-cielo travaso gate
- **Origine:** riga del 2026-11-14 «A6, il dossier delle piste di ARC-09» in `plans/CHANGELOG.md`
- **Testo:** `Arco-Post-Hammerfist-DOSSIER-DELLE-PISTE.md` riscrive come piste i tre misteri di ARC-09: la torre che cammina (congegno, A1-A7), il «dottore» che compra i drow (B1-B6, pista morale senza bonus) e le due lettere di Sonjak (C1-C7). Gate «dopo ARC-07» tolto da Jfs il 2026-11-14 nel progetto, superando la sua card D5 del 2026-11-13. Tre scelte nuove a Jfs su card: S1 piromanti in scena fissa, S2 effetto delle lettere uguale a Zin'thara voltata, S3 lettere nella trattativa di Ghaurush al posto del Seme-Mercato.
- **Trovato nel repo:** `plans/PIANO-TRAVASO-DRAPPO-CAMPAGNA.md` §A6 · `skills/rumblingstone-indagine`
- **Solo qui:** il nodo più forte della pista della torre (la carta del cielo) stava su una voce di tabella d% al 15% per giornata; le lettere di Ghaurush stanno su un villain il cui esito di default è la fuga; il ramo «Sonjak tradisce la Mano Rossa» non aveva effetto scritto; l'handout 7 rimandava a un §4.3 della sub-quest di Artemis che non esiste (è §4.1); `P2A-Torre-PARTE1` §1 chiama ancora Artemis «alleata/PNG chiave», lasciato com'è. Saraah è marcata `[NON-CREATURA]` come Thorgrim: persona senza numeri in nessun file, e `test_bestiario_h` ne elenca le schede. «CS» delle schede di Ghaurush e Zin'thara non è definito altrove nel repo. Jfs ha deciso le tre card il 2026-11-14, tutte sulla consigliata: S1 scena fissa dei piromanti fra G22 e G26 sulla strada vera; S2 le lettere valgono come Zin'thara voltata (−1 CS Fase 0, non si sommano ai registri); S3 Ghaurush vende le lettere al posto del Seme-Mercato, chi le prende rinuncia alla tregua.

### MS-0136 · 2026-11-14 · ADR-0134: il corredo del Fantino Cavaliere del Palio

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0134
- **Temi:** schede equipaggiamento regole palio
- **Origine:** riga del 2026-11-14 «ADR-0134, regola RC-001: il corredo del Fantino Cavaliere del Palio» in `plans/CHANGELOG.md`
- **Testo:** il Fantino Cavaliere ha giaco di maglia +1, nerbo, una pozione di cura ferite moderate e due di contrastare elementi; 1.650 mo su 5.600.
- **Trovato nel repo:** `ADR-0134` → `plans/adr/ADR-0134-l-equipaggiamento-standard-viene-dai-codex-pf1e-entro-il-valore-del-3-5.md` · `campaign/REGOLE-CUSTOM.md`
- **Solo qui:** sulla card il DM aveva tre scelte (armatura leggera e pozioni; le stesse più il mantello della resistenza +1 del «Troglodyte Champion», TS +8/+7/+5; nessun corredo) e ha scelto la prima. La scheda dice solo «armatura leggera da corsa»: il giaco di maglia +1 (1.250 mo) è l'armatura leggera meno cara che dà +5; anche il cuoio borchiato +2 (4.175 mo) lo darebbe. Il tetto è contato sul 6° livello della classe; la scheda dichiara GS 8 e «Cavaliere-ish», quindi il livello effettivo non è certo. Sulla card la pozione era chiamata «resistere agli elementi»: il nome del lessico è «contrastare elementi».

### MS-0137 · 2026-11-14 · ARC-07/08: nuovi nomi e appellativi degli Eroi di Hammerfist e della Madre Superiora

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** —
- **Temi:** arc08 arc07 nomi pregen eroi-di-hammerfist decisione-dm
- **Origine:** riga del 2026-11-14 «Nomi degli Eroi di Hammerfist scelti dal DM» in `plans/CHANGELOG.md`
- **Testo:** il DM ha scelto sulle card del 2026-11-14 (21:37 e 22:17-22:18): Borin Ferropugno diventa Borin Giuraferro, «Colui che non arretra» (era «Il Martello di Hammerfist»); Thorin Runaforte diventa Harbek Runaforte, «Custode dell'Ultima Runa» (era «La Voce di Moradin»); Dara Occhiolesto prende «Morte dai Picchi» (era «L'Occhio delle Montagne»); Nala Cantapietre prende «Il Sorriso prima della Lama» (era «La Lama Nascosta»); la Madre Superiora Dana Forgiapietra diventa Dagmar Forgiapietra, detta Dana. Schede rinominate `Borin_Giuraferro.md` e `Harbek_Runaforte.md`; quella della Madre resta `Dana_Forgiapietra.md`, col nome d'uso.
- **Trovato nel repo:** `Bestiario/png/Borin_Giuraferro.md`, `Bestiario/png/Harbek_Runaforte.md`, `Bestiario/png/Dana_Forgiapietra.md` (vecchi nomi nei blocchi storico)
- **Solo qui:** con Harbek cade l'avviso dei tre nomi simili (A10, D2); resta quello Thorik/Thorek. Il file della Madre non si rinomina perché il registro dei nomi di `misura_craft.py` prende i nomi dai file del Bestiario: senza «Dana» il voto della corsa A-senza-1/S06 cambiava (box_un_nome) e `voto_scrittura --check` cadeva. Restano coi vecchi nomi, per scelta: esperimenti, scritture, archivi, registri, fixture di test congelate, i caduti «Borin Manodura» e «Dara Passolesto, occhio delle montagne» della Cerimonia delle 100 Asce (altri nani). Nell'ARC-09 (P1B, P1C) «Borin» porta Aegis Fang, quindi è un segnaposto per Thorik e non il pregen: non toccato, da decidere a parte. Non scritti perché le card sono aperte: cosa fare se un giocatore non vuole guidare un eroe, la rosa allargata.

### MS-0138 · 2026-11-14 · Regole: l'armatura naturale dei modelli dell'SRD

- **Data:** 2026-11-14
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole armatura-naturale modelli scheletro mezzo-immondo mezzo-drago lich vampiro zombi
- **Origine:** riga del 2026-11-14 «lotto 5 nona parte» in `plans/CHANGELOG.md`
- **Testo:** le voci di `[gs.modelli_gs]` portano la chiave `naturale` con la riga «Armor Class» dei modelli dell'SRD; il controllo sta dentro `creatura_base`. Il controllo ha trovato lo Skeletal Dire Lion (+4 contro il +2 dello scheletro Grande); il DM ha scelto sulla card del 2026-11-15 «+2 come l'SRD, CA 13» e la scheda è corretta nella stessa PR. Misura contro main fc5c1a8e: violazioni 30 = 30, non verificabili 368 → 369; schede con modello giudicate sull'armatura naturale 0 → 2.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** la base è nota solo per le razze fatte di livelli di classe (0, coboldo +1); altrove si giudica il minimo del modello. Una CA scritta come «contatto 11, alla sprovvista 16» non è un conto e non dà violazione. Azarr Kul finale, Therysol e il Ghostlord non sono giudicati perché il tipo non nomina il modello. `naturale_razze` sta dentro `[gs.modelli_gs]`, non in `[gs]`.

### MS-0139 · 2026-11-15 · ARC-09: il Borin di P1B e P1C è il pregen Borin Giuraferro, col martello

- **Data:** 2026-11-15
- **PR:** —
- **ADR:** —
- **Temi:** arc09 pregen borin aegis-fang eroi-di-hammerfist decisione-dm
- **Origine:** riga del 2026-11-15 «ARC-09, scelta del DM sulla card del 15/11» in `plans/CHANGELOG.md`
- **Testo:** in P1B (Cerchio dei Treant) e P1C (Rituale) un «Borin» impugnava Aegis Fang, l'ascia di Thorik. Il DM ha scelto sulla card del 15/11 che sia il pregen Borin Giuraferro col *Martello da Guerra degli Avi +2*; la consigliata era Thorik. I poteri dell'ascia sono tolti e sostituiti dalle capacità della scheda di Borin (ARC08-01 §PNG giocabili).
- **Trovato nel repo:** i due file di ARC-09, col vecchio testo riassunto nel blocco storico.
- **Solo qui:** la scelta tocca il D14, che dà Borin «campione di Re Thorek a Hammerfist» dopo la battaglia: in ARC-09 viaggia col gruppo. Se Borin muore nel flashback le due scene vanno rifatte per il PG che prende il suo posto. Thorik, che porta Aegis Fang, in quelle scene non ha un posto scritto (in P1B c'è un «PG4», in P1C «PG2» e «PG3»). La carica fermata si regge sulla regola SRD del percorso libero della carica, non su un potere.

### MS-0140 · 2026-11-15 · ADR-0134: il corredo del Fantino Ladro e della Drow Chierica di Lolth del Palio e del Collezionista

- **Data:** 2026-11-15
- **PR:** —
- **ADR:** ADR-0134
- **Temi:** schede equipaggiamento regole palio
- **Origine:** riga del 2026-11-15 «ADR-0134, regola RC-001: il corredo del Fantino Ladro e della Drow Chierica di Lolth del Palio e del Collezionista» in `plans/CHANGELOG.md`
- **Testo:** il Fantino Ladro ha cuoio borchiato +1, anello di protezione +1, nerbo con aghi, arnesi da scasso e una pozione di cura ferite moderate; 3.505 mo su 9.400. La Drow Chierica di Lolth ha armatura completa +1, scudo pesante di acciaio, mantello della resistenza +1, perla del potere 1°, pugnale e balestra leggera; 4.709 mo su 12.000. Il Collezionista ha cinque pozioni, una bacchetta di scudo, anello di protezione +1 e mantello della resistenza +2: CA 26, tiri salvezza +13/+12/+15, 9.060 mo.
- **Trovato nel repo:** `ADR-0134` → `plans/adr/ADR-0134-l-equipaggiamento-standard-viene-dai-codex-pf1e-entro-il-valore-del-3-5.md` · `campaign/REGOLE-CUSTOM.md`
- **Solo qui:** sulla card il DM aveva tre scelte (armatura, anello e pozione; le stesse più il mantello della resistenza +1 del «Trapsmith», TS +5/+11/+4, 4.505 mo; nessun corredo) e ha scelto la prima. La scheda non nomina l'armatura: cuoio borchiato +1 (1.175 mo) più anello di protezione +1 (2.000 mo) è una lettura della CA 19 con Des 18, non l'unica possibile. Il veleno del nerbo (CD 14, 1d2 Des) non ha un nome nella scheda e non è contato nel valore. Come per il Fantino Cavaliere, il corredo sta anche nella riga Statistiche perché il booklet non stampa le `voci:` delle schede con Statistiche scritta a mano. Per la Drow Chierica le scelte erano quattro (questa; la stessa più il talismano della saggezza +2 con Sag 20, 8.709 mo; il corredo del «Drow Priest», che è un Chierico 5, più un anello di protezione +1, 5.133 mo; nessun corredo) e il DM ha scelto la prima. La scheda dà solo CA 22, pf 63 e Sag 18: la Destrezza 12 che fa tornare la CA è una lettura, non un dato. Il tetto è 12.000 mo al 9° livello di classe, 21.000 se si conta il modificatore di livello +2 dei drow. Per il Collezionista le scelte erano quattro (questa; mantello del Carisma +2 al posto di quello della resistenza, Car 22 e CD +1; solo pozioni e bacchetta, 3.060 mo; niente) e il DM ha scelto la prima. Dal «Lucky Mage» non entrano l'amuleto dell'armatura naturale, perché al collo c'è già l'Amuleto dell'Eclissi Planare, e la fascia del Carisma, che nel 3.5 è un mantello. Le pozioni di volare e di invisibilità e la bacchetta di scudo doppiano incantesimi che conosce già. Il suo livello effettivo è 25 (18 DV più il modificatore +7 del rakshasa): la Tabella 4-23 si ferma al 20°. Il benchmark della scheda lo dava a CA −8 dalla riga del GS 18; ora è −7.

### MS-0141 · 2026-11-15 · Le prove sul portatile con la RTX 4050 hanno uno script ciascuna

- **Data:** 2026-11-15
- **PR:** —
- **ADR:** ADR-0089 · ADR-0125
- **Temi:** prove-4050 gpu ollama llm-locale coerenza immagini gemini
- **Origine:** riga del 2026-11-15 «Prove sul portatile con la RTX 4050» in `plans/CHANGELOG.md`
- **Testo:** il DM ha chiesto se i thread che aspettano la prova sul suo ASUS (RTX 4050 da 6 GB, 16 GB di RAM, Bazzite) avessero istruzioni e script pronti. L'inventario del 15/11: pronta solo la prosa col 12B (`scripts/llm-locale/`); trascrizione pronta ma solo nella PR #424 in bozza; lettore della coerenza senza file delle domande; immagini in posa con la pipeline solo nei file del progetto e un profilo GPU da 10 GB; nessuno strumento per importare le chat di Gemini esportate. Ora ogni prova ha uno script in `scripts/prove-4050/`, la guida è `docs/how-to/GUIDA-PROVE-PORTATILE-4050.md` e i risultati tornano come archivio caricato nel thread.
- **Trovato nel repo:** `docs/how-to/GUIDA-PROVE-PORTATILE-4050.md` · `scripts/prove-4050/` · `scripts/importa_gemini.py` · `plans/esperimenti/immagini-posa-4050-2026-11-15/LEGGIMI.md`
- **Solo qui:** le domande del lettore sono state generate nel container con torch su CPU e `intfloat/multilingual-e5-small` (recupero 3,5 minuti sul repo). Il lettore va lanciato con `LLM_CTX=4096`, perché col contesto di serie di 32k token il 7B non starebbe tutto nei 6 GB: è una stima dal peso del modello, non una misura. Le tre manopole delle immagini (`RS_COMFY_ARGS`, `RS_LIBERA`, `RS_VLM_DEVICE`) non sono mai girate su una GPU. Il formato di Takeout per «App Gemini» non è documentato: il lettore è scritto sui campi noti di «La mia attività» e provato su campioni sintetici. Le schede con decodifica vincolata (tecnica 3 di Document AI) non hanno ancora una prova da lanciare.

### MS-0142 · 2026-11-15 · ARC-07: la tattica di Skullcrusher diventa dinamica, e la misura del duello

- **Data:** 2026-11-15
- **PR:** —
- **ADR:** ADR-0118
- **Temi:** arc07 skullcrusher tattiche drago simulazione barile decisione-dm
- **Origine:** riga del 2026-11-15 «ARC-07 DEF-4 Scena 11, la tattica di Skullcrusher» in `plans/CHANGELOG.md`
- **Testo:** Jfs ha chiesto perché il drago attacchi solo nel cortile, che cosa faccia coi PG in volo o invisibili e perché li attacchi se ne sa solo il nome. Audit: «Chi sceglie» era già dinamico sul chi ma non sul dove; r.2403 («cala dove sta il re») non reggeva, perché dalla piana l'orda non vede il cortile. Otto card, tutte scelte sulla consigliata: porta principale e re; tabella «Dove sono i PG all'alba»; *vedere invisibilità* al corno; B13 secondo l'SRD; chi colpisce l'orda dall'alto subito dopo la Catena; alla prima paura esita; inchiodato attacca chi tiene la corda (com'era); *dissolvi* solo su chi in aria lo minaccia.
- **Trovato nel repo:** `07_il Portale Della Forgia Eterna/ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md` Scena 11 e Appendice A.1 · `07_il Portale Della Forgia Eterna/ARC07-BARILE-SULLA-TENDA.md` B13 · `plans/esperimenti/duello-skullcrusher-2026-11-15/`
- **Solo qui:** la simulazione (20.000 duelli per tattica) stima i bonus d'attacco di Thorik (+22) e Tordek (+23 in ira), che la carta del 05/11 non porta, e lascia fuori Durik, gli evocati e le pozioni: le morti sono un tetto. Con la CA 40 i due combattenti in mischia contano poco e la Catena (CA 44) si spezza nel 4-6% dei duelli: il DM non ha cambiato questi numeri. Il motivo per cui il drago va sui PG non è il nome, che è solo la componente di *colpo accurato*: è la Corona di Thorik (per lui un re), il barile della notte e il fatto che stanno fra lui e la porta. Il 50 minuti di *vedere invisibilità* in A.1 era il numero dell'Adulto. Sullo stesso metodo il thread «Rivedere le tattiche di tutti i draghi».

### MS-0143 · 2026-11-15 · Le tattiche di Fauci di Palude e di Tyrgarun, simulate e scelte dal DM

- **Data:** 2026-11-15
- **PR:** #450
- **ADR:** —
- **Temi:** draghi tattiche fauci tyrgarun arbitrax regiarix vaereth simulazione decisione-dm arc08 arc09
- **Origine:** riga del 2026-11-15 «Tattiche dei draghi, richiesta del DM del 15/11» in `plans/CHANGELOG.md`
- **Testo:** il DM ha chiesto tattiche da creature più intelligenti del gioco per tutti i draghi tranne Skullcrusher: carattere, obiettivi, cosa sanno dei PG, adattamento all'ambiente e allo stato dei PG, simulate. Inventario: Fauci, Arbitrax, Ozyrrandion, Regiarix, il drago rosso dei Githyanki di Vaereth, Tyrgarun, l'Avatar di Tiamat. Sulle card del 15/11 il DM ha scelto per Fauci la tattica nuova con la fuga a 112 pf, per Tyrgarun la tattica da stregone nelle Fasi 1-3 con la condizione scritta per la Fase 4, e per Arbitrax il bruto col difetto d'orgoglio, con la percezione cieca al posto della «vista cieca». Le schede di Regiarix e del drago rosso di Vaereth sono rifatte sull'SRD, come ha scelto il DM.
- **Trovato nel repo:** `plans/esperimenti/tattiche-draghi-2026-11-15/` (proposta, simulatore, esiti) · `08_La Battaglia Di Hammerfist/ARC08-02-SCHEDE-PERSONAGGI-REGOLAMENTO.md` §1 · `Bestiario/villain/Tyrgarun/tyrgarun-blue-very-old-cr19.md`
- **Solo qui:** la misura ha detto che un drago più astuto uccide meno PG, non di più: la leva dei morti è la soglia di fuga. Il Mythal toglie a Tyrgarun il volo ma non il soffio da 20d8, quindi il «GS 16-17» a terra non reggeva. Con resistere all'energia 30 dei PG il canone di Arbitrax non uccideva nessuno in 20.000 prove. Regiarix giovane adulto (GS 9, l'età delle Armate, che però gli davano GS 10) abbassa Rhest da EL 13 a circa 11-12; il titolo del file diceva CR 13. Il drago di Vaereth non ha nome nelle fonti. Gli incantesimi conosciuti di tutti e due e i talenti sono scelte di questa revisione o del DM, non fonte. Corrompere acqua sulle cisterne di Hammerfist e l'oscurità sulle balliste sono nella proposta, non nella scheda. Non si sa se Artemis abbia un'invocazione per vedere l'invisibile.

### MS-0144 · 2026-11-15 · Zog'tar sulla breccia dell'alba separa e finisce, e sa che i nani volano

- **Data:** 2026-11-15
- **PR:** —
- **ADR:** —
- **Temi:** tattiche villain zogtar arc07 simulazione barile balvar
- **Origine:** riga del 2026-11-15 «Tattiche di villain e PNG, primo gruppo (ARC-07)» in `plans/CHANGELOG.md`
- **Testo:** il DM ha chiesto di rivedere le tattiche di villain e PNG con lo schema dei draghi (carattere, cosa sanno dei PG, ambiente, stato dei PG, simulazione). Primo gruppo: Zog'tar sulla breccia (ARC07-DEF-4 Scena 10). Sulle card del 15/11 il DM ha scelto «separa e finisce» (Occhio su Tordek, Colpo Terrificante che butta Thorik nel cortile, attacco completo −5/+10 su chi resta) e Balvar e il sacerdote al campo all'alba, come DEF-4. Corrette nel BARILE §8 le righe che li mettevano sulla collina e sulla breccia, e le cure del sacerdote, che la sua scheda non ha. In ARC08-02 §1 la tattica di Gorthak diceva ancora «tre attacchi» e «Furia fino alla morte»: allineata al canone del 04/11 di ARC08-DEF-2 (due randelli, un round di Furia, poi la fuga). Grimjaw e Gorthak in ARC08-DEF-2 hanno già lo schema (vuole, sa, teme, ambiente) e non sono stati riscritti.
- **Trovato nel repo:** `07_il Portale Della Forgia Eterna/ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md` (Scena 10) · `07_il Portale Della Forgia Eterna/ARC07-BARILE-SULLA-TENDA.md` (§8) · `plans/esperimenti/tattiche-2026-11-15/LEGGIMI-ZOGTAR.md`
- **Solo qui:** 20.000 prove per riga, seme 1372. Stretto sul camminamento (CA 20) Zog'tar muore il 99-100% delle volte in circa 3 round, con qualunque tattica. Un PG muore nell'11% delle prove col solo Colpo su chi ha davanti, nel 28% con «separa e finisce», nel 32% con l'attacco pieno; fuori dal camminamento 33%, 69% e 73%. I bonus d'attacco di Thorik e Tordek sono stimati (con +4 cambia di 1-6 punti). Fuori dal modello: le guardie, le balestre dell'orda, Re Thorek, i PG che scendono alle spalle, la vulnerabilità alla luce divina (non ha un numero). Il DM ha scelto l'opzione più letale sapendo che pesa sul duello col drago che segue. 264 pf all'alba = 249 (mediana del barile) + 15 di riposo SRD.

### MS-0145 · 2026-11-15 · Ozyrrandion tentatore, l'Avatar di Tiamat sul Mythal, l'oscurità di Fauci su di sé

- **Data:** 2026-11-15
- **PR:** —
- **ADR:** —
- **Temi:** draghi tattiche ozyrrandion tiamat fauci mythal decisione-dm arc08 arc09
- **Origine:** riga del 2026-11-15 «Tattiche dei draghi, seconde card del DM del 15/11» in `plans/CHANGELOG.md`
- **Testo:** dopo la #450 restavano tre proposte senza card; il DM ha scelto la consigliata su tutte e tre. Ozyrrandion parte informato (Sethrax al Torneo, Zalkatar e l'Anello di Artemis) e a metà scontro, sotto 150 pf o con Zalkatar in difficoltà, offre ai PG di tradirlo: offerta vera a metà. L'Avatar di Tiamat attacca chi tiene il Mythal, la sua sola debolezza. Fauci non corrompe le cisterne, che toccherebbero la trama dell'assedio. Il DM aveva scelto l'oscurità sulle baliste; alla verifica era sbagliata (l'occultamento va a chi sta nell'area, quindi ai serventi, e le baliste a +10 colpiscono la CA 37 solo col 20 naturale), e su una seconda card il DM ha scelto l'oscurità su un sasso che Fauci tiene durante l'assedio, lasciato cadere prima della picchiata su Thorik.
- **Trovato nel repo:** `Bestiario/villain/ozyrrandion-drago-verde-cr14.md` (Tattiche) · `Bestiario/villain/Avatar_Tiamat/avatar-tiamat-cr17.md` (Tattiche, round 2) · `08_La Battaglia Di Hammerfist/ARC08-02-SCHEDE-PERSONAGGI-REGOLAMENTO.md` §1 (Tattiche)
- **Solo qui:** nessuna simulazione: per Ozyrrandion senza Zalkatar nel modello il numero direbbe poco, per l'Avatar cambia solo il bersaglio. Thorik non si può ammaliare per la Corona (Volontà Adamantina e vuoto mentale permanente, `campaign/state.md`). L'oscurità dà il 20% di mancare e nell'SRD 3.5 anche contro la scurovisione; in PF1e la scurovisione la attraversa, e vale la 3.5. *Oscurità profonda* non è nella scheda e darebbe lo stesso 20%. La soglia dei 150 pf per l'offerta di Ozyrrandion è una scelta di questa revisione, non del DM. Resta aperto: Artemis ha un'invocazione per vedere l'invisibile?

### MS-0146 · 2026-11-15 · Xal'thor con l'esplosione mentale a volontà, Kragar con una tattica che sbilancia anche il nano

- **Data:** 2026-11-15
- **PR:** —
- **ADR:** —
- **Temi:** tattiche villain xalthor kragar torneo dauth arc09 simulazione decisione-dm
- **Origine:** riga del 2026-11-15 «Tattiche di villain e PNG, ARC-09 lotto 1 (Torneo di Dauth)» in `plans/CHANGELOG.md`
- **Testo:** il DM ha chiesto di misurare le tattiche del dossier di ARC-09 e di adottare quelle che migliorano. Sulle card del 15/11 ha scelto l'esplosione mentale di Xal'thor a volontà, come l'illithid dell'SRD (ADR-0118), al posto della «ricarica 1d4 round» della scheda, e di scrivere subito la tattica di Kragar, che non ne aveva. La tattica proposta per Kragar diceva di non sbilanciare Tordek per la stabilità del nano e di disarmarlo, e di fare un passo indietro per tenere la portata: la misura l'ha smentita sulle due cose, e il testo adottato sbilancia anche il nano.
- **Trovato nel repo:** `Bestiario/villain/Xal_thor/Xal_thor/Xal_thor.md` (Mind Blast) · `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2B-Torneo-Tordek-BATTLE-STATS-e-VILLAIN-ICONICI.md` (§1, Tattiche) · `plans/esperimenti/tattiche-2026-11-15/duelli_arc09.py`
- **Solo qui:** 20.000 prove per riga, seme 1372, Tordek da solo con i numeri della carta del 05/11 (al Torneo sarà più alto: il confronto fra tattiche è relativo). Kragar si arrende sempre in circa 2 round; Tordek finisce con 79 pf se Kragar lo sbilancia, 81 con soli attacchi completi, 86 se prova a disarmarlo. Il passo indietro non serve: la catena chiodata minaccia anche a 1,5 m e Tordek si avvicina con un passo di 1,5 m. Xal'thor contro Tordek: Tordek muore nel 15% dei duelli con la ricarica, nel 24% a volontà. Se Xal'thor segue il suo obiettivo (Tordek vivo, convinto ad aprire il portale) e usa la suggestione invece di estrarre il cervello, Tordek non muore mai ed è convinto nel 35% dei duelli: il DM l'ha scelto sulla card del 15/11. Danza delle Catene e Pioggia di Ferri non sono SRD: segnalate, non toccate.

### MS-0147 · 2026-11-15 · Zalkatar che non scende mai in mischia, Xilthra con una scheda legale al posto dell'Ombra Drow

- **Data:** 2026-11-15
- **PR:** —
- **ADR:** —
- **Temi:** tattiche villain zalkatar xilthra torre sabotaggio arc09 simulazione decisione-dm scheda-legale
- **Origine:** riga del 2026-11-15 «Tattiche di villain e PNG, ARC-09 lotto 2» in `plans/CHANGELOG.md`
- **Testo:** secondo lotto del dossier delle tattiche di ARC-09. Sulle card del 15/11 il DM ha scelto che Zalkatar resti in alto e non scenda mai in mischia, e che Xilthra Vel'ssin abbia prima una scheda legale e poi la tattica (Sag 20 con 69 pf; il dominio dell'Inganno al posto dell'«Ombra Drow»). Le due versioni d'arco di Xilthra avevano tre errori: l'Ombra Drow non è una classe dell'SRD né di PF1e, *dictum* è un incantesimo legale di 7° che una chierica di Lolth non lancia, e 13 livelli di classe su un drow fanno GS 14, non 13.
- **Trovato nel repo:** `Bestiario/villain/xilthra-velssin-cr13.md` · `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2A-Torre-PARTE4-STATBLOCCHI-Zalkatar.md` (Fasi, Tattiche) · `…-P3-Sabotaggio-Campi-Drow-STATBLOCCHI.md` §4 · `…-Upscale-CR12.md` · `plans/esperimenti/tattiche-2026-11-15/profili_villain.py` (scontri `zalkatar-sanctum` e `xilthra-corte`)
- **Solo qui:** 20.000 prove per riga, seme 1372, PG della carta del 05/11. Zalkatar senza Ozyrrandion: con le fasi di prima muore nell'81% dei casi e nessun PG muore; restando in alto muore nel 65% e almeno un PG muore nel 40% dei combattimenti, che durano 6,8 round invece di 4,4. Xilthra senza scorta e senza arcieri: l'abbozzo (95 pf, CA 25) muore sempre in 1,2 round; la scheda legale con la tattica fugge col Patto nel 47% dei casi, e mettere *influenza sacrilega* prima del *comando superiore* è misurato meglio dell'ordine contrario (PG all'81% dei pf invece dell'88%). Da sola Xilthra non uccide nessun PG: la scorta, che il modello non contiene, è la minaccia vera. Nella scheda la pietra di Ioun resta «non verificabile» perché il lettore della CA non conosce il bonus cognitivo; l'*amuleto di armatura naturale* della proposta è stato tolto perché il collo lo occupa l'*amuleto della saggezza*.

### MS-0148 · 2026-11-15 · Il duello di Karruk sui gradini uccide quasi sempre il campione

- **Data:** 2026-11-15
- **PR:** —
- **ADR:** —
- **Temi:** tattiche villain karruk zarim rethmar torneo arc09 simulazione duello
- **Origine:** riga del 2026-11-15 «Tattiche di villain e PNG, ARC-09 lotto 3» in `plans/CHANGELOG.md`
- **Testo:** terzo lotto del dossier delle tattiche di ARC-09. La tattica scritta di Karruk per il duello sui gradini della breccia (Carta 13) è risultata la migliore di tre: entrare in ira solo quando il campione lo ferisce e usare l'Attacco Poderoso solo contro una CA sotto 25. Non si cambia; nella scheda entra un avviso per il DM, perché il duello così è quasi sempre mortale per il campione. Due incoerenze sono andate al DM su card e il 15/11 sera ha scelto le consigliate: Zarim non estrae il cervello a Tordek e non lo ammalia, perché Xal'thor lo vuole vivo; Karruk non prova a spezzare Aegis Fang, perché un artefatto non si spezza coi mezzi normali.
- **Trovato nel repo:** `Bestiario/villain/Wyrmlord_Karruk/wyrmlord-karruk-cr13.md` (Tattiche, Misura) · `Bestiario/villain/Zarim/zarim-illithid-luogotenente-cr12.md` (Round 2 e 3, Cosa sa dei PG, Misura) · `plans/esperimenti/tattiche-2026-11-15/duelli_arc09.py` (duello di Karruk) · `plans/esperimenti/tattiche-2026-11-15/profili_villain.py` (scontro `zarim-torneo`)
- **Solo qui:** 20.000 prove per riga, seme 1372, campioni coi numeri della carta del 05/11, senza la scorta e senza il razorfiend. Contro Thorik il campione muore nel 79% dei duelli con la tattica scritta e con l'ira al primo turno, nel 57% con l'Attacco Poderoso sempre a −5; Karruk ripiega nel 5%. Contro Tordek il campione muore nel 76-77% in tutte e tre. Zarim senza le ondate è ucciso nel 54-55% dei casi e non uccide nessun PG, sia che salti Tordek sia che no: la scelta su Tordek è di coerenza, non di forza.
### MS-0149 · 2026-11-15 · Eroi di Hammerfist: rosa a sei, eroe al DM sullo sfondo, Cantitrici e capi con nome

- **Data:** 2026-11-15
- **PR:** —
- **ADR:** —
- **Temi:** arc08 arc07 pregen eroi-di-hammerfist cantitrici decisione-dm schede pf1e
- **Origine:** riga del 2026-11-15 «Eroi di Hammerfist, scelte del DM sulle card del 15/11» in `plans/CHANGELOG.md`
- **Testo:** il DM ha scelto sulle card del 15/11: due eroi nuovi (Ragnhild Mantoferro, Maga 10/Maestra del Sapere 3; Yrsa Portastendardo, Cavaliera 12 PF1e dell'Ordine del Drago), il loro destino (Ragnhild incide la Runa dei Custodi Eterni, Yrsa porta lo stendardo alla Cerimonia), l'eroe rifiutato mosso dal DM sullo sfondo, i nomi delle cinque Cantitrici, due capi dei novanta con nome e gesto (Hrolf e Yrsa), cognomi degli altri eroi invariati.
- **Trovato nel repo:** ARC08-01 §PNG giocabili, ARC08-02 §3, ARC08-10 §5.6 e §6.1, ARC07-DEF-5 (comparse e colpo al re), schede nel Bestiario.
- **Solo qui:** sono proposte del thread, non scelte del DM, le tre righe di tattica per ogni eroe, il conto dei bonus con un eroe mosso dal DM e la soglia «tre o quattro rifiuti → §5.5» (marcate come proposta in ARC08-10). La specializzazione in Invocazione di Ragnhild e il nome «Ragnhild» (proposto dal thread audit perché «Sigrun» è la guida delle Cantitrici) non hanno avuto una card a parte. Yrsa è una scheda PF1e in un arco 3.5: BMC, DMC e Percezione restano di PF1e. I pf seguono la convenzione del cancello dei numeri (dado medio arrotondato per difetto, senza massimo al 1° livello): 84 e 114.

### MS-0150 · 2026-11-15 · Regole: le caratteristiche che i modelli dell'SRD cambiano

- **Data:** 2026-11-15
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole caratteristiche modelli scheletro zombi mezzo-immondo mezzo-drago lich vampiro fantasma
- **Origine:** riga del 2026-11-15 «lotto 5 decima parte» in `plans/CHANGELOG.md`
- **Testo:** le voci di `[gs.modelli_gs]` portano la chiave `caratteristiche` con la riga «Abilities» dei modelli dell'SRD; il controllo sta dentro `creatura_base` (regola `numero.caratteristiche.modello`). Ha trovato lo Skeletal Dire Lion: Des 15 e Car 10 del leone vivo contro Des 17 e Car 1 dello scheletro; il DM ha scelto sulla card del 2026-11-15 «Des 17 e Car 1 come l'SRD» e la scheda è corretta nella stessa PR (CA 13 → 14, Riflessi +7 → +8). Misura: violazioni 30 = 30, non verificabili 369 → 371; schede con modello giudicate sulle caratteristiche 0 → 5.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** gli aumenti si giudicano solo sopra la base che la fonte dichiara, con la stessa taglia e senza livelli di classe, e solo come minimo. Il segugio infernale «mezzo-immondo» ha i numeri del modello draconico (For 15, Cos 15, Car 8, sottotipo dragonblood): visto a mano, il controllo non lo dice perché la fonte è un file PCGen e non dichiara la base. Il DM ha scelto sulla card «Rifarlo mezzo-immondo dall'SRD»: si fa in una PR sua.

### MS-0151 · 2026-11-15 · Regole: la velocità delle creature coi dadi vita razziali

- **Data:** 2026-11-15
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole velocita creature-base ogre barbaro armatura dadi-vita-razziali
- **Origine:** riga del 2026-11-15 «lotto 7 settima parte» in `plans/CHANGELOG.md`
- **Testo:** `creature_base.toml` del 3.5 porta `vel`, la velocità a terra senza armatura dalla riga «Speed» dell'SRD (378 creature su 409). La verifica `velocita` la usa per chi dichiara la base nella fonte. Ha trovato l'Ogre Frantumapietra: 12 m scritti contro 10,5 m (ogre 40 piedi, barbaro +10, cotta di maglia media che riduce 50 a 35); il DM ha scelto sulla card del 2026-11-15 «10,5 m come l'SRD» e la scheda è corretta nella stessa PR. Nella stessa PR la verifica `ricchezza` prende come livello il massimo fra classi lette e dadi vita dichiarati: una classe ignota («Diviner 5» di Dovil) non abbassa più il livello. Misura: violazioni invariate.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** un'assegnazione a tupla `razza, tabella[razza[0]] = razza[0], razza[1]` usa la `razza` già riassegnata: va scritta in due righe. Il file `misure-velocita.json` era fermo a prima di due correzioni del DM, quindi il passaggio 34 → 42 del banco non è tutto di questo pezzo. PF1e non rigenerato.

### MS-0152 · 2026-11-15 · «Chi sa cosa»: una riga per il Conte Valerius e tre giorni nuovi

- **Data:** 2026-11-15
- **PR:** —
- **ADR:** ADR-0125
- **Temi:** stato campagna conoscenze chi-sa-cosa doppione decisione-dm coerenza-storia
- **Origine:** riga del 2026-11-15 «"Chi sa cosa", dopo la #419» in `plans/CHANGELOG.md`
- **Testo:** il DM ha scelto di tenere una sola riga per il Conte Valerius: resta quella che dice che non sa né della Corona né di Sal. Sulle cinque righe senza giorno ha dato il 23 a Sonjak su Sal, lo 0 al Ghostlord e il 19 a Xal'thor sui Bracieri; le due su Therysol restano senza giorno. Righe 33 → 32, non verificabili 6 → 3, T2 sempre a 0
- **Trovato nel repo:** `campaign/state.yaml` (sezione `conoscenze`) · `scripts/tests/test_state_data.py` · `scripts/tests/test_anagrafica_png.py`
- **Solo qui:** una card del 14/11 chiedeva se la lettera di Brenna fosse già consegnata al tavolo citando la sessione del 3 maggio; quel file è marcato «scritto in anticipo, non giocato», quindi la risposta non è stata applicata e nessun testo è cambiato. Prima di citare un file di `campaign/sessions` come cronaca va letta la testata. Il test dell'anagrafica legge ancora `conoscenze` per posizione (indice 19 → 18): togliere una riga lo sposta

### MS-0153 · 2026-11-15 · I draghi e il See the Unseen di Artemis: chi lo sa e chi lo scopre

- **Data:** 2026-11-15
- **PR:** —
- **ADR:** —
- **Temi:** draghi tattiche artemis invisibilita tyrgarun ozyrrandion fauci conoscenza decisione-dm arc08 arc09
- **Origine:** riga del 2026-11-15 «Tattiche dei draghi contro il See the Unseen di Artemis» in `plans/CHANGELOG.md`
- **Testo:** alla domanda aperta delle MS-0143 e 0145 il DM ha risposto che Artemis vede l'invisibile, ma che non tutti i draghi lo sanno, e ha chiesto di adeguare le tattiche. L'invocazione è *See the Unseen* (`07_il Portale Della Forgia Eterna/PortaleForgia-P1-REVISED-Corretta.md` r.249, con *Voidsense*). Fra i draghi usano l'invisibilità solo Tyrgarun e Ozyrrandion. Tyrgarun non lo sa e lo scopre in battaglia; lo sa dall'inizio solo se Ozyrrandion è fuggito dalla Torre e combatte con lui. Ozyrrandion lo sa da Zalkatar solo se Sethrax è fuggito dal Torneo col seme, come dice il blocco di Zalkatar (`P2A-Torre-PARTE4-STATBLOCCHI-Zalkatar.md` r.67); altrimenti lo scopre al primo colpo. Fauci non usa l'invisibilità, e l'invocazione non attraversa la sua oscurità.
- **Trovato nel repo:** `Bestiario/villain/Tyrgarun/tyrgarun-blue-very-old-cr19.md` (Tattiche, Fasi 1-3) · `Bestiario/villain/ozyrrandion-drago-verde-cr14.md` (Il tentatore) · `08_La Battaglia Di Hammerfist/ARC08-02-SCHEDE-PERSONAGGI-REGOLAMENTO.md` §1
- **Solo qui:** chi sa che cosa è dedotto da questa revisione, non scritto dal DM caso per caso: per Tyrgarun che i suoi informatori di Hammerfist non abbiano visto Artemis contro un invisibile; per Ozyrrandion che Zalkatar, quando sa del gruppo, gli passi anche questo. La condizione su Sethrax l'ha segnalata il thread dei villain. La frase canone del 15/11 («Zalkatar ha studiato l'Anello di Artemis») andrebbe letta con la stessa condizione: non l'ho toccata, è una scelta del DM. Arbitrax, Regiarix, il drago di Vaereth e l'Avatar non usano l'invisibilità, quindi per loro non cambia nulla. Skullcrusher ha il suo thread. Il testo di *See the Unseen* (Complete Arcane) non è SRD: vale la descrizione del repo (scurovisione, invisibili, eterei).
### MS-0154 · 2026-11-15 · ADR-0134: il corredo di sette schede (Dovil, Drow Assassina, Duergar mago/ladro, Maewen, Varis, Tempestas, Therysol)

- **Data:** 2026-11-15
- **PR:** —
- **ADR:** ADR-0134
- **Temi:** schede equipaggiamento regole drow duergar png
- **Origine:** riga del 2026-11-15 «ADR-0134, regola RC-001: il corredo di sette schede» in `plans/CHANGELOG.md`
- **Testo:** la Drow Assassina di Lolth ha giaco di maglia in mithral +1, anello di protezione +1, mantello della resistenza +2, spada corta +1, balestra a mano, veleno drow e tre dosi di sangue nero di Lolth; 10.510 mo su 12.000 senza i veleni. Duergar mago/ladro: anello di protezione +1, spada corta +1, collana delle palle di fuoco con una sfera da 4d6, pozione di cura ferite moderate, pergamena di invisibilità (≤6.410 su 9.400). Maewen: anello di protezione +2, mantello della resistenza agli incantesimi, amuleto dei pugni potenti +1 (104.000 su 21.000, sopra la tabella). Varis: giaco di cuoio borchiato +1, pugnale +1, anello dello scudo mentale, borsa conservante tipo I, bacchetta di charme su persone (5 cariche), sigillo di autenticità Non SRD (14.052 su 9.400, sopra la tabella). Tempestas: giaco di maglia +2, anello di protezione +1, spada corta +1, lira della tempesta e mantello d'ombra Non SRD (8.560 su 45.000). Therysol: amuleto dell'armatura naturale +1, anello di protezione +1, mantello del carisma +4, quattro perle del potere, balestra leggera perfetta, lente (30.435 su 9.400, sopra la tabella).
- **Trovato nel repo:** `ADR-0134` → `plans/adr/ADR-0134-l-equipaggiamento-standard-viene-dai-codex-pf1e-entro-il-valore-del-3-5.md` · `campaign/REGOLE-CUSTOM.md`
- **Solo qui:** sulla card il DM aveva tre scelte (solo ciò che la scheda usa; lo stesso più una pozione di cura ferite gravi dal «Sacred Killer» dei Codex, Ladro 6 / Assassino 2 / Chierico 1, 11.260 mo; nessun corredo) e ha scelto la prima. La balestra a mano è contata normale (100 mo), anche se l'attacco a distanza +13 della scheda torna solo con una balestra perfetta o con un bonus che la scheda non scrive: non toccato. I veleni non hanno prezzo nel conto. Nello stesso giro Dovil (`underdark-dovil-runecaster-cr7.md`) ha la scelta del DM (il corredo dell'export PCGen, 5.865 mo su 7.200) e all'inizio non si poteva scrivere: `verifica_scheda.ricchezza` leggeva 2 livelli invece di 7 (non riconosceva «Diviner 5») e faceva cadere `test_ricchezza.py`. Col fix della #446 (3ff97fad) la patch dà 0 violazioni ed entra in questa PR: armatura completa, spadone +1, anello di protezione +1, libro degli incantesimi. Varis: la card diceva 10.575 mo per la sola tabella in prosa; il giaco +1 e il pugnale +1 che la CA 16 e l'attacco già usavano non erano nella tabella e portano il valore a 14.052. Tempestas: l'anello +1 non era nella prosa ma la CA conta «+1 deviazione». Therysol: il verificatore legge 2 dadi vita (non riconosce «Acolita 6») e non conosce il modificatore di livello del modello draconico: giudizio non verificabile, non violazione. La collana del Duergar non ha un prezzo nel lessico (una sola sfera rimasta): il conto la tiene fuori.

### MS-0155 · 2026-11-16 · PIANO-RECUPERO chiuso: L2, L5 e L6, il registro dei rami di nuovo a zero

- **Data:** 2026-11-16
- **PR:** —
- **ADR:** —
- **Temi:** piani recupero registro-rami contenuti-nei-rami decisioni-dm chiusura-piano drappo
- **Origine:** riga del 2026-11-16 «L2, L5 e L6: il piano si chiude» in `plans/CHANGELOG.md`
- **Testo:** il piano di recupero delle decisioni perse (aperto il 2026-10-10) si chiude con tutti i lotti ✅. L5 era chiudibile dal 24/10: la #106 chiusa senza merge quel giorno, RIPRESA-PR D11 decisa l'8/11. L2: R-3 misurato su `91a4f1be` con `--fetch`, dieci rami di `origin` con commit che `main` non raggiunge, quattro di PR fuse (#66, #120, #92, #51), tutti con commit precedenti all'ultimo merge (squash); l'unico successivo, `e5cf5177` del 20/07, è della #52 chiusa senza merge. Test nuovo per la regola R-2. L6: `contenuti_nei_rami --fetch --check` aveva 9 file senza posto, tutti della #424 (trascrizione whisper, bozza dal 14/11), registrata «in volo»; la #99 passa a «superato» (4g-2 fatta con la #313) e la #216 a «portato» (fusa il 10/10). Dopo: 476 riferimenti, 41 file mai arrivati, 0 senza posto. `decisioni_dm`: 324 decisioni in 25 piani, 1 aperta. In STATO §0 la riga P07 elencava sette decisioni aperte (ne resta una) e P21 dava ⬜ L2 e L4.
- **Trovato nel repo:** `plans/PIANO-RECUPERO-DECISIONI-E-REVISIONI-INCOMPIUTE-2026-10.md` §5 L2, L5, L6 · `plans/contenuti-nei-rami.json` · `scripts/tests/test_contenuti_nei_rami.py`
- **Solo qui:** la memoria del progetto dava rosso `contenuti_nei_rami --check` per tre file del ramo `vyifoi`: il 16/11 quel ramo non c'era più e il rosso era della #424. L'unica decisione aperta del repo è RIPRESA-PR D2, l'arte del Drappo: il metodo l'ha scelto il DM l'8/11 (2-3 tavole FLUX.2 klein accanto alle Gemini), ma in `scripts/prove-4050/` non c'è uno script per il Drappo; card a Jfs il 16/11 con la consigliata «script FLUX per il portatile 4050 in un thread a parte». Il criterio di §6 «la routine del lunedì non trova una riga di §2.5» si verifica solo al giro del 23/11.

### MS-0156 · 2026-11-16 · D2 del Drappo: lo script FLUX.2 klein per il portatile 4050

- **Data:** 2026-11-16
- **PR:** #461
- **ADR:** —
- **Temi:** drappo immagini flux comfyui prove-4050 licenze decisioni-dm ripresa-pr
- **Origine:** riga del 2026-11-16 «D2, collaudo dell'arte del Drappo: lo script per il portatile 4050» in `plans/CHANGELOG.md`
- **Testo:** il DM ha scelto sulla card del 16/11 di scrivere prima lo script e poi decidere la D2 guardando. Pesi scelti per la RTX 4050 da 6 GB: `black-forest-labs/FLUX.2-klein-4b-fp8` (4,07 GB, sha256 97ed34fe…), `Comfy-Org/Flux-2-Klein-4B` per Qwen3-4B fp4 (3,85 GB, 3eab03a7…) e VAE (0,34 GB, 868fe7b3…), tutti Apache 2.0 al 16/11. BFL dichiara ~13 GB di VRAM in bf16; la RTX 4050 (Ada) calcola fp8 ma non fp4 (ComfyUI disattiva nvfp4 sotto la capacità 10 e decomprime). ComfyUI al commit `0df1646`, lo stesso di immagini-posa-4050, ha già i nodi di FLUX.2. FLUX.2 [dev] e [klein] 9B sono sotto FLUX Non-Commercial License: aggiunti a `PESI_VIETATI`.
- **Trovato nel repo:** `scripts/prove-4050/drappo-flux.sh` · `scripts/prove-4050/drappo_flux.py` · `scripts/comfyui_batch.py` (`flux2-klein-4b`, `workflow_flux2`) · `docs/how-to/GUIDA-PROVE-PORTATILE-4050.md` §3-bis · `plans/PIANO-RIPRESA-PR-ABBANDONATE.md` D2
- **Solo qui:** prova completa su CPU nel container il 16/11 (4 core, 15 GB): ritratto-vanna in 553 s, PNG da 1,7 MB, RAM di ComfyUI al picco 13.387 MiB (su CPU in fp32, quindi più che sulla GPU); ComfyUI ha caricato 4.254 MB di transformer, 3.670 MB di codificatore e 321 MB di VAE. Corretto lì un errore: ComfyUI rifiuta `--lowvram` insieme a `--cpu`. Che entri nei 6 GB della 4050 è una stima sulla carta (5-6 GB al picco), non una misura; il vincolo più probabile è la RAM (≈8,3 GB di pesi, desktop a 11 GB su 16). Il confronto non è alla pari: le Gemini sono scelte tra più tentativi, il collaudo usa due semi senza scarto, prompt scritti per SDXL, e a cfg 1 il negativo non entra nel calcolo.

### MS-0157 · 2026-11-17 · Ozyrrandion informato sui PG solo se Sethrax è fuggito

- **Data:** 2026-11-17
- **PR:** —
- **ADR:** —
- **Temi:** tattiche draghi ozyrrandion zalkatar sethrax canone decisioni-dm coerenza
- **Origine:** riga del 2026-11-17 «Ozyrrandion parte informato sui PG solo se Sethrax è fuggito dal Torneo col seme» in `plans/CHANGELOG.md`
- **Testo:** la #451 (MS-0145) aveva scritto che Ozyrrandion «è il solo drago che parte informato», da Sethrax al Torneo e da Zalkatar. Il blocco di Zalkatar (r.67) dice invece che Zalkatar sa del gruppo solo se Sethrax è fuggito col seme; la #457 (MS-0153) aveva già messo la condizione sul *See the Unseen*, non sulla frase d'apertura. Il DM ha scelto sulla card del 17/11 la consigliata: la condizione vale per tutto quello che il drago sa dei PG. Se Sethrax è stato catturato, Ozyrrandion legge il gruppo nel primo round, come Zalkatar.
- **Trovato nel repo:** `Bestiario/villain/ozyrrandion-drago-verde-cr14.md` r.50 · `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2A-Torre-PARTE4-STATBLOCCHI-Zalkatar.md` r.67
- **Solo qui:** che quello che Zalkatar ha studiato dell'Anello di Artemis arrivi al drago solo con Sethrax fuggito è una mia lettura della card, che parlava dei PG in generale.

### MS-0158 · 2026-11-17 · Sethrax ha un primo round solo; Azarr Kul e Ushgar già al meglio

- **Data:** 2026-11-17
- **PR:** —
- **ADR:** —
- **Temi:** tattiche villain sethrax torneo azarr-kul ushgar ghaurush rethmar arc09 coerenza decisioni-dm simulazione
- **Origine:** riga del 2026-11-17 «Tattiche di villain e PNG, ARC-09 lotto 4 (Sethrax, Azarr Kul, Ushgar)» in `plans/CHANGELOG.md`
- **Testo:** il primo round di Sethrax dopo lo smascheramento era scritto in due modi: il Bestiario e lo statblocco completo lo fanno teletrasportare al piedistallo dell'Orbe con *Psionic Dimension Door* dopo *Mental Barrier*; PARTE3 lo faceva correre a piedi. PARTE3 stessa rimanda allo statblocco. Il DM ha scelto sulla card del 15/11 la consigliata: vale il Bestiario, e PARTE3 è allineata con una riga di storico. Nello stesso lotto Azarr Kul e Ushgar sono stati misurati sul motore comune: per tutti e due la tattica scritta è la migliore di tre e non cambia; Azarr Kul ha ora una riga su cosa sa dei PG (`[INFERRED]`). Ghaurush non si misura, perché il motore non ha muri né nebbie: le sue schede hanno già una tattica che tiene conto di Hella e dell'Anello di Artemis.
- **Trovato nel repo:** `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2B-Torneo-Tordek-PARTE3-Giorno3-Finale-e-Invasione.md` r.124 · `Bestiario/villain/Sethrax_il_Velato/Sethrax.md` (Round 1) · `Bestiario/villain/Azarr_Kul/azarr-kul-final-cr17.md` (Tattiche, Misura) · `Bestiario/villain/Ushgar_Occhio_Reso/ushgar-occhio-reso-cr13.md` (Tattiche, Misura) · `plans/esperimenti/tattiche-2026-11-15/profili_villain.py` (scontri `azarr-kul-rethmar`, `ushgar-carica`)
- **Solo qui:** la scelta non è stata misurata col simulatore: nel primo round Sethrax non attacca il party, quindi il rischio per i PG non cambia. Il teletrasporto lo espone sul piedistallo a un attacco preparato, che è l'occasione di cattura su cui conta MS-0157 per Ozyrrandion. Numeri, 20.000 prove, seme 1372, PG della carta del 05/11. Azarr Kul (pre-buff, senza Avatar, erinni e luogotenenti, contingenza della parola del ritorno): con la tattica scritta Azarr Kul è ucciso nel 30% dei casi e almeno un PG muore nel 76%; aprendo con *ferire* su Thorik è ucciso nel 52% e un PG muore nel 75%; con *ferire* su Hella al round 2 un PG muore nell'80%, ma i PG finiscono con il 58% dei pf invece del 48%. Ushgar da solo muore sempre, in 1,8 round: un PG muore nel 5% degli scontri se punta Hella, nel 2% se punta Artemis in volo, nell'1% con l'Attacco Poderoso solo contro CA 22 o meno.

### MS-0159 · 2026-11-17 · I villain senza duello di ARC-09 completano lo schema

- **Data:** 2026-11-17
- **PR:** —
- **ADR:** —
- **Temi:** tattiche villain collezionista ghostlord valerius palio sonjak arc09 schema decisioni-dm
- **Origine:** riga del 2026-11-17 «Tattiche di villain e PNG, ARC-09 lotto 5, villain senza duello» in `plans/CHANGELOG.md`
- **Testo:** ultimo lotto del dossier delle tattiche di ARC-09. Per i villain che non si misurano col simulatore si è controllato il cancello delle tattiche e si sono riempiti i punti dello schema che mancavano. Il Collezionista aveva gli esiti `[DA SCRIVERE]`: il DM ha scelto sulla card del 17/11 di scriverli dai quattro patti di §Con i PG. Il Ghostlord e i sicari di Sonjak al Palio hanno ora cosa sanno dei PG. Valerius l'aveva già.
- **Trovato nel repo:** `Bestiario/villain/Il_Collezionista_Rakshasa/Il_Collezionista_Rakshasa.md` §Esiti possibili · `Bestiario/villain/Ghostlord/Ghostlord.md` §Cosa sa dei PG · `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2D-PALIO-STATBLOCCHI.md` §3.1, §3.2
- **Solo qui:** i patti del Collezionista sono scritti per l'anno −1000, mentre il dossier lo mette nel master DEF-04/05 del Torneo. Gli esiti valgono per la scena dei patti; il loro peso al Torneo va deciso quando si fonde quel master. Il ratchet degli `[INFERRED]` era rosso su main da prima (10 contro 7) per le marche nude dei lotti 3-4: qui tutte le marche delle tattiche hanno domanda e base, e la baseline sale a 16 di proposito (14 nei sorgenti, 2 copie nel booklet del Palio generato, dove stanno in un commento e non si stampano).
### MS-0160 · 2026-11-17 · Regole: il segugio infernale rifatto mezzo-immondo dall'SRD

- **Data:** 2026-11-17
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole modelli mezzo-immondo hell-hound armatura-naturale creature-base decisioni-dm
- **Origine:** riga del 2026-11-17 «lotto 5 undicesima parte» in `plans/CHANGELOG.md`
- **Testo:** `hell-hound-mezzoimmondo-cr4.md` portava i numeri del modello draconico di Races of the Dragon sotto il nome «mezzo-immondo». Il DM ha scelto sulla card del 2026-11-15 di rifarlo dall'SRD: segugio infernale più mezzo-immondo, For 17 Des 17 Cos 15 Int 10 Sag 10 Car 8, CA 19, artigli 1d4+3 e morso 1d8+1 secondario, soffio CD 14, volo 12 m, punire il bene, *oscurità* e *dissacrare*, GS 4. I 14 punti abilità in più vanno in Acrobazia 3, Intimidire 3 e Scalare 1 (card del 2026-11-17). La verifica `creatura_base` giudica ora l'armatura naturale dei modelli sopra la base che la fonte dichiara, se ha la stessa taglia. Misura: violazioni 34 = 34, non verificabili 388 → 387.
- **Trovato nel repo:** `ADR-0126` → `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md`
- **Solo qui:** la card diceva Acrobazia +6, ma Saltare con 5 gradi dà +2 di sinergia: nella scheda è +8, e la nota lo dice. Il .pcg mezzo-immondo spendeva solo 42 punti e aveva Enlarge Breath (fuori SRD) al posto di Correre. I dadi degli attacchi naturali coi modelli restano non verificabili.

### MS-0161 · 2026-11-17 · Tecnica 3 di Document AI: la prova della decodifica vincolata per il 4050

- **Data:** 2026-11-17
- **PR:** #466
- **ADR:** —
- **Temi:** document-ai decodifica-vincolata ollama schema-json tattiche genera-creatura s8 prove-4050 decisioni-dm
- **Origine:** riga del 2026-11-17 «Tecnica 3, decodifica vincolata delle «Tattiche»: la prova per il portatile 4050» in `plans/CHANGELOG.md`
- **Testo:** il DM ha scelto sulla card del 17/11 «Sì, quando accendi l'ASUS»: la tecnica 3 si prova sulla RTX 4050 ed entra solo se migliora. Ragionamento: `genera_creatura.py` fa già i numeri da tabelle, quindi il vincolo serve solo sul testo che rimanda alla scheda, cioè le «Tattiche» che nominano incantesimi o talenti assenti (S8, ADR-0125). La prova confronta, sullo stesso modello (`qwen2.5:7b` di serie), il testo libero con il JSON vincolato dal campo `format` di Ollama, in cui l'azione è un enum delle voci della scheda. Regola del verdetto in `PIANO.md`: meno S8 per scheda, tutte le risposte valide, copertura almeno l'80% del libero.
- **Trovato nel repo:** `scripts/prove-4050/schede-vincolate.sh` · `plans/esperimenti/decodifica-vincolata-2026-11-17/PIANO.md` · `plans/esperimenti/decodifica-vincolata-2026-11-17/schede_vincolate.py` · `scripts/tests/test_prove_4050.py` (`TestSchedeVincolate`) · `docs/how-to/GUIDA-PROVE-PORTATILE-4050.md` §3-ter
- **Solo qui:** S8 vede un incantesimo solo in corsivo, quindi sul braccio libero può contare meno errori di quelli che ci sono: per questo c'è il conto `fuori_lista`. Trovato preparando il campione e non corretto qui: `genera_creatura.py` scrive il talento *Incantesimi focalizzati* con «(bene, caos, legge o male)» invece di una scuola. Le altre tecniche del thread: 1 glifi #398, 2 PDF/A-2a #416, 4 provenienza IPTC #418, 5 andata e ritorno del testo misurata il 13/11 senza margine.

### MS-0162 · 2026-11-17 · Le marche ristampate nei booklet generati non sono debito nuovo

- **Data:** 2026-11-17
- **PR:** —
- **ADR:** —
- **Temi:** inferred marcature ratchet inventory_inferred booklet generati copie baseline
- **Origine:** riga del 2026-11-17 «`inventory_inferred` non conta due volte la marca ristampata in un file generato» in `plans/CHANGELOG.md`
- **Testo:** con la #465 il booklet del Palio ristampava le due marche `[INFERRED]` dei sicari e della chierica, e il ratchet le contava due volte: la baseline saliva a 16 invece che a 14. Ora un file che dichiara in testa `<!-- GENERATO da scripts/` mette le marche già presenti in un sorgente nella classe «copie», che il ratchet non sorveglia.
- **Trovato nel repo:** `scripts/inventory_inferred.py` (`e_generato`, classe «copie») · `scripts/tests/test_inventory_inferred.py`
- **Solo qui:** la copia si riconosce dal testo della marca, spazi normalizzati. Se il sorgente cambia la marca e il booklet non è rigenerato, la vecchia marca nel booklet torna fra gli aperti finché non lo si rigenera: è voluto, perché il booklet non allineato è già un errore di `validate_booklets`.

### MS-0163 · 2026-11-17 · Il generatore scrive la scuola di Incantesimi focalizzati

- **Data:** 2026-11-17
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** generatore talenti incantesimi lessico scuole spell-focus decisioni-dm
- **Origine:** riga del 2026-11-17 «ADR-0126, il generatore: Incantesimi focalizzati con la scuola» in `plans/CHANGELOG.md`
- **Testo:** il lessico dava a Spell Focus il nome «Incantesimi focalizzati (bene, caos, legge o male)», che è il talento degli allineamenti del Libro delle Imprese Eroiche; nel 2026-11-11 (D3 dell'esito del verificatore Prolog) `talenti._per_chiave` aveva tolto la parentesi per la ricerca, ma il generatore la stampava. Ora il nome è «Incantesimi focalizzati» e la scuola è quella con più incantesimi sul blocco (tabella `[scuole]` dall'SRD 3.5, dal PRD per l'APG). Un mostro senza incantesimi prende il talento seguente del ruolo (card del DM del 17/11). Sull'impronta: nome sbagliato 234 → 0, senza scuola 312 → 0.
- **Trovato nel repo:** `scripts/genera_creatura.py` (`scuola_prevalente`, `incantesimi_del_blocco`) · `sistemi/dnd35/dati/liste_incantesimi.toml` `[scuole]`
- **Solo qui:** la regola di parità (vince la scuola dell'incantesimo di livello più alto) è mia, non del DM.

### MS-0164 · 2026-11-17 · Il kit unico delle prove 4050 per quattro sistemi

- **Data:** 2026-11-17
- **PR:** #469
- **ADR:** ADR-0136
- **Temi:** prove-4050 kit distrobox wsl2 debian cachyos bazzite windows ollama whisper fleurs verifica decisioni-dm
- **Origine:** riga del 2026-11-17 «Kit unico delle prove sulla RTX 4050» in `plans/CHANGELOG.md`
- **Testo:** il DM ha chiesto il 17/11 un kit unico per tutte le prove in sospeso sull'ASUS, con installazione, configurazione e verifica automatiche, per Bazzite, Debian 13, «chaucy os» (letto come CachyOS) e Windows. Per Windows ha scelto sulla card la consigliata, WSL2 con Ubuntu 24.04. Il kit riusa senza cambiarle le prove dei thread (lettore, decodifica vincolata, FLUX del Drappo, immagini in posa, prosa) e aggiunge la parte GPU della trascrizione, coi parametri chiesti da quel thread. Coordinato col coordinatore: nessun thread ha cambiato nomi di file di uscita.
- **Trovato nel repo:** `scripts/prove-4050/kit.sh` · `scripts/prove-4050/prove.json` · `scripts/prove-4050/installa.sh` · `scripts/prove-4050/installa-windows.ps1` · `scripts/prove-4050/ospite.sh` · `scripts/prove-4050/verifica.py` · `scripts/prove-4050/trascrizione-gpu.sh` · `scripts/tests/test_prove_4050.py` (`TestKitMultiSistema`, `TestVerifica`) · `docs/how-to/GUIDA-PROVE-PORTATILE-4050.md` («Il kit in un comando», §4)
- **Solo qui:** prova di `trascrizione-gpu.sh` sulla CPU del container (4 thread, RS_SENZA_BOX=1, RS_WHISPER_BACKEND=cpu): FLEURS it_it/dev, 40 righe, 646 s di audio, large-v3-turbo-q8_0, `-l it -mc 0`, riferimento = colonna 3 del TSV. Prima corsa col VAD silero-v6.2.0: 8,6% di parole sbagliate (87 su 1.012), 1.217 s con la suite dei test accanto. Il thread della trascrizione ha chiarito che il VAD perde 62 parole nei buchi (q8_0: 2,3% senza, 8,6% con; q5_0: 5,8% senza, 6,1% con) e ha chiesto di toglierlo: seconda corsa senza VAD, 2,3% (23 su 1.012) in 249 s, 2,6 volte il tempo reale. `verifica.py` segna ko sopra il 3,3%. Trovati e corretti per strada: `gpu_foto` fermava ogni prova sotto `set -e` dove nvidia-smi manca (su WSL2 sta fuori dal PATH), e `-np` di whisper-cli nascondeva le righe che dicono su quale dispositivo gira. Non provati: box su Debian 13 e CachyOS, `--driver`, CUDA in WSL2 (CUDA 12.0 di Ubuntu con g++-12), `installa-windows.ps1`, ogni prova sulla 4050. ADR-0135 della #424 non era prenotato: prenotato qui.

### MS-0165 · 2026-11-18 · La nota di Incantesimi focalizzati solo quando cambia la scelta

- **Data:** 2026-11-18
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** generatore talenti spell-focus impronte conto rumore
- **Origine:** riga del 2026-11-18 «ADR-0126, il generatore: la nota «niente Incantesimi focalizzati» nel conto» in `plans/CHANGELOG.md`
- **Testo:** dopo la #468 (MS-0163) il conto di ogni blocco senza incantesimi diceva «niente Incantesimi focalizzati», anche quando il ruolo non l'avrebbe mai preso. Il coordinatore ha visto due rossi nuovi in `impronte.py --confronta` (genera_creatura_gs7 e gs14): la sola differenza con ea63a192 era quella riga. Ora `applica_talenti` rifà la scelta senza esclusioni, su copie dello stato e del generatore casuale, e scrive la nota solo se la scelta senza esclusioni avrebbe preso il talento.
- **Trovato nel repo:** `scripts/genera_creatura.py` (`applica_talenti`) · `scripts/tests/test_talenti.py` (`Focalizzati`)
- **Solo qui:** sull'impronta delle 720 creature 484 note tolte e 156 restano, e null'altro cambia; `impronte.py --confronta` torna ai 3 rossi di prima (suggest_encounter, conformita_statblocchi, derive_statblocks).

### MS-0166 · 2026-11-18 · La memoria storica si ritrova per PR e si confronta con la memoria delle sessioni

- **Data:** 2026-11-18
- **PR:** —
- **ADR:** ADR-0137 ADR-0127
- **Temi:** memoria-storica memoria processo audit thread card
- **Origine:** riga del 2026-11-18 «ADR-0137, la memoria storica a ogni blocco di lavoro» in `plans/CHANGELOG.md`
- **Testo:** audit dell'obbligo di ADR-0127 a sei giorni dalla nascita. Imposto da un cancello: voce MS per ogni PR col changelog (88 PR su 90 unite dal 12/11; #387 e #389 toccano solo `docs/`) e forma del file (165 voci). Solo regola scritta: archiviare prima di togliere una riga dalla memoria delle sessioni; nessuna voce su 98 è nata così, né da una scelta su card o da un thread senza PR. Il campo PR resta «—» in 82 voci su 98 perché la voce precede il numero: ora `--pr` lo ricava dal merge, solo per le voci nate da una riga del changelog (le 67 righe portate in blocco dalla #381 non diventano «della» #381); PR ritrovate 37 → 90 su 90, di cui #387 e #389 solo citate in MS-0082. Righe della memoria delle sessioni con PR, ADR, SHA o percorsi che il repo non ha: 84 su 408 controllabili. Il confronto con le regole del progetto di dottorato del DM (lettura a inizio conversazione, cercare prima di chiedere, controllo delle decisioni superate, diario a fine di ogni blocco, decisioni una volta sola, discordanze segnalate) dice che qui mancano l'ordine di ricerca prima di chiedere e la voce a fine blocco fuori dalle PR.
- **Trovato nel repo:** `scripts/memoria_storica.py` (`pr_dai_merge`, `confronta_memoria`) · `plans/adr/ADR-0137-la-memoria-storica-si-scrive-a-ogni-blocco-di-lavoro-non-solo-al-merge.md`
- **Solo qui:** fatti decisi su card trovati solo nella memoria delle sessioni al 18/11: rilascio 1.1.0 dopo le promozioni del 22-24/11 con card prima del tag; Lychee per le ancore solo su richiesta del DM. 21 righe della memoria rimandano solo a `/mnt/project-files/`. Il confronto dà falsi positivi su nomi di codice fra apici inversi (per esempio `goto`) e non controlla le 311 righe in prosa. Lo SHA 48871bd citato nella nota degli strumenti binari non è un oggetto di git.

### MS-0167 · 2026-11-18 · Kit 4050: quattro errori trovati rileggendo, prima del primo giro

- **Data:** 2026-11-18
- **PR:** —
- **ADR:** ADR-0136
- **Temi:** prove-4050 kit distrobox box-appeso vulkan scheda-integrata powershell bom verifica
- **Origine:** riga del 2026-11-18 «Kit delle prove 4050, rilettura a caccia di errori chiesta dal DM il 18/11» in `plans/CHANGELOG.md`
- **Testo:** il DM ha chiesto il 18/11 di controllare che non ci fossero errori nel kit unito con la #469. CI verde, Codex senza rilievi, Sourcery senza budget: i tre errori sono venuti dalla rilettura. Il box spento che resta appeso su `distrobox enter` era già noto dal 2026-10-10 per `llm-locale` (`box_pronto`), ma il kit non lo applicava ai box `comfyui` e `whisper`. La verifica della trascrizione guardava solo se il log nominava la NVIDIA. Lo script di Windows era senza BOM e non guardava l'uscita di `installa.sh`. Un quarto errore l'ha visto il thread «Preparare le prove sul portatile RTX 4050»: il giorno ricalcolato a ogni script divideva in due cartelle un giro che passa la mezzanotte (`PROVE_GIORNO`).
- **Trovato nel repo:** `scripts/prove-4050/ospite.sh` (`box_avvia`, `nel_box`) · `scripts/prove-4050/verifica.py` (`VRAM_WHISPER_MIB`) · `scripts/prove-4050/trascrizione-gpu.sh` (`vram-durante.txt`) · `scripts/tests/test_prove_4050.py` (`test_box_spento_si_accende_senza_restare_appesi`, `test_trascrizione_sulla_scheda_integrata_e_ko`, `test_script_windows_con_bom`)
- **Solo qui:** la soglia di 400 MiB è una stima mia (il modello q8_0 pesa circa 870 MB), non una misura sulla 4050: se al primo giro la memoria sale meno con la GPU giusta, va abbassata. Divisione dei file col thread «Preparare le prove sul portatile RTX 4050», che ha avuto la stessa richiesta: a lui `lettore-coerenza.sh`, `prosa.sh`, `immagini.sh`, `leggi_ollama.py`, `importa_gemini.py`; `drappo-flux.sh` e `schede-vincolate.sh` non toccati. Controllati e trovati a posto: `kit.sh`, `comune.sh`, `controlla.sh`, `riporta.sh`, `prove.json`.

### MS-0168 · 2026-11-18 · Decodifica vincolata: tre errori dello script corretti prima della misura

- **Data:** 2026-11-18
- **PR:** #473
- **ADR:** —
- **Temi:** document-ai decodifica-vincolata tattiche prova-4050 ollama S8
- **Origine:** riga del 2026-11-18 «Tecnica 3, decodifica vincolata: tre errori dello script della prova corretti prima della misura» in `plans/CHANGELOG.md`
- **Testo:** il DM ha chiesto il 18/11 di ricontrollare la prova della #466 (MS-0161) prima di lanciarla. Il braccio libero perdeva violazioni S8 per l'impaginazione (grassetto, elenco numerato, titoli): 1 su 4 trovate, ora 4 su 4. Il tetto di 700 token troncava il JSON pieno del vincolato: ora 1500 e le troncate si contano. Un campo non testuale faceva cadere lo script. La regola del verdetto è rimasta quella scritta prima.
- **Trovato nel repo:** `plans/esperimenti/decodifica-vincolata-2026-11-17/schede_vincolate.py` (`valido_libero`, `in_markdown`, `GETTONI`) · `plans/esperimenti/decodifica-vincolata-2026-11-17/PIANO.md` · `scripts/tests/test_prove_4050.py` (`TestSchedeVincolate`)
- **Solo qui:** `verifica_scheda` tratta una riga che comincia col grassetto come l'inizio di una sezione: chi scrive tattiche da un modello deve togliere il grassetto prima di S8. Non è provato che l'Ollama del portatile rispetti `maxLength` dello schema.

### MS-0169 · 2026-11-12 · Regola di merge: una PR entra senza un nuovo sì se verde, dichiarata e misurata

- **Data:** 2026-11-12
- **PR:** —
- **ADR:** —
- **Temi:** merge regole processo coordinatore thread
- **Origine:** regola del DM nella chat di progetto (2026-11-12), tenuta solo nella memoria delle sessioni; archiviata dal thread «Rendere obbligatoria la memoria storica»
- **Testo:** una PR di un thread entra su main senza un nuovo sì del DM se valgono tutte e tre: CI verde e mergeable clean; tutti i problemi e le misure dichiarati senza omissioni; un miglioramento misurato contro main. Se manca una condizione non entra e si dice quale. I merge sono in coda unica: il coordinatore li ordina uno alla volta e avvisa i thread che toccano gli stessi file; il thread manda testa e misura prima, SHA e file condivisi dopo, e unisce la sua PR al via del coordinatore. Il thread padre dell'audit tiene la lista delle PR e non unisce più. Restano del DM: canone, tagli di testo, merge verso il repo a monte.
- **Solo qui:** imparato il 2026-11-16: il «via» del coordinatore non è il sì del DM; il merge lo copre questa regola, e lo stato mergeable si legge solo dopo aver tolto la bozza. Prima di unire: grep dei segni di conflitto e `impronte.py --confronta` (non è in CI).
- **Coda:** `rendere-obbligatoria-la-memoria-storica`

### MS-0170 · 2026-11-13 · Le decisioni del DM vanno sempre su card, con scheda, file e riga

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** —
- **Temi:** card decisioni processo coordinatore
- **Origine:** richiesta del DM del 2026-11-13 nel thread delle regole e addendum alle istruzioni di progetto del 2026-11-15
- **Testo:** il 13/11 il DM non trovava nel testo dei messaggi le decisioni che gli venivano chieste: da allora ogni scelta va su una card con la soluzione consigliata e con il nome della scheda, il file e la riga. Dal 15/11 ogni thread che apre una card la segnala subito al coordinatore con una riga; il coordinatore le raccoglie e le porta al DM nel canale, così si gestiscono in un punto solo, e il thread va avanti con ciò che non dipende dalla scelta. Una card si chiude solo con una prova.
- **Coda:** `rendere-obbligatoria-la-memoria-storica`

### MS-0171 · 2026-11-13 · Il rilascio 1.1.0 aspetta le promozioni a stable

- **Data:** 2026-11-13
- **PR:** —
- **ADR:** ADR-0099
- **Temi:** rilascio v110 canali card
- **Origine:** scelta del DM su una card del thread dell'audit settimanale (2026-11-13)
- **Testo:** il rilascio 1.1.0 si fa dopo le promozioni dei canali a stable previste per il 22-24/11 (xdist in testing fino al 22/11, «d» eufonica fino al 24/11). La PR di rilascio parte allora, con una card al DM prima del tag. Rilasciare vuol dire una PR con `## [1.1.0]` in `CHANGELOG.md` e `__version__`.
- **Solo qui:** il controllo delle ancore con Lychee non si adotta di iniziativa: solo se il DM lo chiede (stessa data, stessa riga della memoria).
- **Coda:** `rendere-obbligatoria-la-memoria-storica`

### MS-0172 · 2026-11-13 · Document AI: una tecnica per PR, con misura contro main

- **Data:** 2026-11-13
- **PR:** #398 #416 #418
- **ADR:** ADR-0132
- **Temi:** document-ai xai metodo misura
- **Origine:** indicazione del DM del 2026-11-13 nel thread «Applicare Document AI e Explainable AI», tenuta solo nella memoria delle sessioni
- **Testo:** le tecniche di Document AI si provano una per PR, ognuna con una misura contro main, ed entrano solo se la misura migliora. Per l'Explainable AI il margine stimato è poco. Entrate così: font a colori del repo, PDF/A-2a, provenienza IPTC nelle copie web. Prossima in lista al 13/11: andata e ritorno del testo dei booklet.
- **Coda:** `rendere-obbligatoria-la-memoria-storica`

### MS-0173 · 2026-11-18 · La voce di memoria storica è obbligatoria anche senza PR, con un cancello

- **Data:** 2026-11-18
- **PR:** #471
- **ADR:** ADR-0137 ADR-0138
- **Temi:** memoria-storica coda card thread cancello
- **Origine:** due scelte del DM del 2026-11-18: card nel thread «Rendere obbligatoria la memoria storica» e messaggio nella chat di progetto
- **Testo:** sulla card il DM ha scelto la consigliata: ogni thread scrive la voce in un file suo nella coda `/mnt/project-files/memoria-storica-coda/` e la routine del lunedì la porta nel repo. Nella chat ha poi detto di aggiungere le righe alle istruzioni di progetto (lo ha fatto il coordinatore) e ha chiesto «il cancello di verifica per il punto 3 per superare dall'inizio il limite trovato»: da qui `scripts/memoria_coda.py` (forma delle voci, thread risolti senza voce, piega numerata). Termine di confronto: le regole di memoria del suo progetto di dottorato; di quelle sono entrate qui cercare prima di chiedere, controllare che un documento non sia superato, la voce a fine di ogni blocco e la segnalazione delle discordanze.
- **Solo qui:** il repo del dottorato contiene solo documenti, nessuna configurazione di memoria: il confronto è stato fatto sul testo delle regole incollato dal DM.
- **Coda:** `rendere-obbligatoria-la-memoria-storica`

### MS-0174 · 2026-11-18 · Il cancello della coda della memoria storica

- **Data:** 2026-11-18
- **PR:** —
- **ADR:** ADR-0138 ADR-0137
- **Temi:** memoria-storica coda cancello thread routine
- **Origine:** riga del 2026-11-18 «ADR-0138, il cancello della coda della memoria storica» in `plans/CHANGELOG.md`
- **Testo:** richiesta del DM del 18/11 dopo la scelta della coda per thread: un cancello per il punto 3 di ADR-0137, che era solo regola. `scripts/memoria_coda.py` controlla la forma delle voci in coda (`--check`), dice se un thread ha la sua voce (`--thread`, `--threads` con l'elenco dei thread risolti) e porta le voci nel file storico numerandole (`--piega`), solo se il risultato passa `memoria_storica.py --check`; quest'ultimo ora boccia in CI una testa `### MS-` che non si legge. Prima piega: MS-0169…MS-0173, cinque scelte del DM che stavano solo nella memoria delle sessioni.
- **Trovato nel repo:** `scripts/memoria_coda.py` · `scripts/tests/test_memoria_coda.py` · `plans/adr/ADR-0138-la-coda-della-memoria-storica-ha-un-cancello.md`
- **Solo qui:** misura del 18/11: 13 thread risolti dal 12/11 al 17/11, nessuno con una voce sua; il controllo parte dal 18/11 e non li conta. Il cancello non parte da solo (la CI non vede la cartella condivisa né i thread), non vede una card chiusa in un thread aperto e non giudica il contenuto oltre i 40 caratteri del Testo. Comandi per il coordinatore: `python3 scripts/memoria_coda.py /mnt/project-files/memoria-storica-coda/ --thread "Titolo"` prima di risolvere; per la routine `--check`, `--threads elenco.json`, `--piega` e poi `memoria_storica.py --confronta-memoria`.

### MS-0175 · 2026-10-11 · LLM locale: il DM ha scelto la prova del 12B, mai eseguita

- **Data:** 2026-10-11
- **PR:** #234
- **ADR:** ADR-0089
- **Temi:** llm-locale prosa card prove-4050
- **Origine:** card dell'11/10 nel thread «LLM locale per la prosa» e chiusura del thread del 15/11
- **Testo:** dopo la bocciatura del modello da 4B (voto 40/42%, cieco 0 su 10) il DM ha scelto sulla card «Prova il 12B» (la consigliata) al posto di fermare la linea. La prova non è mai stata eseguita: il thread si è chiuso il 15/11 con la prova in sospeso, e da allora appartiene alle prove sul portatile con la GPU da 6 GB (`scripts/prove-4050/`, riga P04 di `plans/STATO-E-ORDINE-DEI-PIANI.md`). Questione aperta: finché l'archivio dei risultati non viene caricato, ADR-0089 resta senza il confronto fra 4B e 12B, e la bocciatura vale solo per il 4B.
- **Trovato nel repo:** `plans/adr/ADR-0089-un-llm-locale-per-la-prosa-si-misura-prima.md` · `scripts/llm-locale/`
- **Coda:** `llm-locale-per-la-prosa`

### MS-0176 · 2026-10-29 · Immagini in posa: licenze ammesse e niente servizi a pagamento

- **Data:** 2026-10-29
- **PR:** —
- **ADR:** ADR-0015 ADR-0019
- **Temi:** immagini licenze comfyui kaggle
- **Origine:** thread «Immagini dei personaggi in posa con l'AI», risposte del DM del 2026-10-29 e card dello stesso giorno
- **Testo:** due scelte del DM che valgono per ogni lavoro sulle immagini. (1) Le licenze con soglia di fatturato (uso commerciale sotto 5 milioni di dollari, come FLUX 3 Klein) sono usabili, con quattro vincoli: revisione umana, dichiarazione che l'immagine è fatta con l'AI, nessun addestramento sulle uscite, la licenza può essere revocata. (2) Non si paga: solo GPU locale da almeno 10 GB o Kaggle gratuito (scelto su card), mai servizi a pagamento lanciati in automatico; come ultima via automatica il profilo «sola CPU» (SD1.5 con LCM-LoRA, 12-15 minuti a scena, 16 GB di RAM), buono per bozze di posa e non per il tavolo. Licenze verificate quel giorno: non commerciali OpenPose CMU, InsightFace (InstantID, PuLID, IP-Adapter FaceID), Qwen-Image-2.1, FLUX.2 klein 9B; Apache 2.0 DWPose, Qwen-Image-Edit-2511, FLUX.2 klein 4B, Z-Image-Turbo, MOSS-Image. La regola del DM: chi non ha una GPU adeguata usa la migliore via gratuita in rete, mai una a pagamento; il profilo «sola CPU» l'ha chiesto il DM. Ordine di priorità (le pagine con un'illustrazione erano il 17% contro il 40% dei moduli Paizo presi a confronto): prima i ritratti scontornati dei PNG con scheda intera, poi PNG ricorrenti e cattivi, per ultime le scene coi PG.
- **Fuori dal repo:** `/mnt/project-files/immagini-personaggi/pipeline-2026-10-29/` (sei fasi, banco di misura, backend GPU locale → Kaggle → CPU) e `prove-2026-10-29/`
- **Solo qui:** i pesi ripubblicati da terzi perdono l'etichetta di licenza, quindi il registro dei pesi punta sempre all'origine. Misure del banco su CPU: riconosce un altro PG e le scritte, non riconosce una mano rovinata (0,78); le due scene di prova bocciate per identità (0,33 e 0,50) con la posa a 0,996.
- **Coda:** `immagini-dei-personaggi-in-posa-con-l-ai`

### MS-0177 · 2026-10-31 · Immagini in posa: la prova con Gemini si fa a mano, e non è mai stata misurata

- **Data:** 2026-10-31
- **PR:** —
- **ADR:** —
- **Temi:** immagini gemini card
- **Origine:** card del 2026-10-31 nel thread «Immagini dei personaggi in posa con l'AI»
- **Testo:** sulla card il DM ha scelto la prova a mano dall'app, gratis (la consigliata), contro la via automatica da circa 4 dollari. Il piano del DM non include crediti per l'API, quindi la via automatica sarebbe a pagamento e richiede un sì esplicito. Come seconda fonte a mano il DM ha indicato ChatGPT gratuito. Pronti e mai usati: lo script automatico con tetto di spesa e 14 casi (8 PG in posa, 3 ritratti di PNG, 3 seconde pose) e i prompt per la prova a mano con busti e scheletri. Questione aperta: le immagini fatte a mano non sono mai state caricate, quindi il confronto con SD1.5 e con gli originali non esiste. La licenza commerciale delle uscite di Gemini non è stata verificata.
- **Fuori dal repo:** `/mnt/project-files/immagini-personaggi/pipeline-2026-10-29/gemini/` (`gemini_ritratti.py`, `casi_gemini.json`, `PROMPT-A-MANO.md`)
- **Coda:** `immagini-dei-personaggi-in-posa-con-l-ai`

### MS-0178 · 2026-11-08 · Immagini in posa: revisione con gli standard di fatto, ADR-0115 mai prenotato

- **Data:** 2026-11-08
- **PR:** —
- **ADR:** ADR-0115 ADR-0114
- **Temi:** immagini adr standard-di-fatto
- **Origine:** thread «Immagini dei personaggi in posa con l'AI», revisione dell'8/11 dopo l'allineamento del coordinatore
- **Testo:** la proposta (prima ADR-0104, numero mai prenotato e poi usato da altri) prende il numero ADR-0115 e cambia in tre punti per la regola dello standard di fatto: la posa si misura con l'OKS di COCO al posto del coseno degli arti; lo scontorno passa a rembg al posto di BiRefNet a mano; il giudice dei glitch scritto da noi resta solo se batte VQAScore. In più i nodi ComfyUI vanno fissati a un commit e il prompt dell'immagine sta nella scheda di ADR-0015. Stato delle decisioni: D2 chiusa, D3 chiusa in parte, D1 (prima PR leggera, senza generazione in CI) e D4 aperte al DM. Questione aperta: ADR-0115 non è in `plans/adr-prenotati.json` e il file dell'ADR non esiste, ma il repo lo cita come proposta in `plans/esperimenti/immagini-posa-4050-2026-11-15/LEGGIMI.md` riga 10 e in `scripts/prove-4050/immagini.sh` riga 3; chi riprende il lavoro deve prenotare un numero libero e correggere i due rimandi.
- **Solo qui:** nessuna delle tre sostituzioni (OKS, rembg, VQAScore) è stata misurata: sono scelte di metodo, non risultati.
- **Coda:** `immagini-dei-personaggi-in-posa-con-l-ai`

### MS-0179 · 2026-11-12 · La revisione dei bot non è una condizione di merge

- **Data:** 2026-11-12
- **PR:** #379 #381
- **ADR:** ADR-0127
- **Temi:** merge revisione sourcery codex regola
- **Origine:** messaggi del coordinatore nel thread «Salvare la memoria storica nel repo», 2026-11-12
- **Testo:** sulla #379 la revisione di Sourcery è arrivata otto minuti dopo il merge con 2 rilievi veri su 10. Il coordinatore ha prima chiesto di aspettare la revisione sulla #381, poi ha ritirato la condizione: la revisione dei bot non fa parte della regola di merge del DM del 12/11, e col budget dei bot esaurito per due giorni avrebbe fermato tutta la coda. Da allora ogni PR dichiara nel corpo se Sourcery e Codex hanno revisionato, e i rilievi veri di una revisione arrivata dopo il merge vanno in una PR di seguito. È una regola del coordinatore, non una scelta del DM su card.
- **Solo qui:** dal 12/11 i due bot di fatto non revisionano; nessuna misura dice quanti rilievi veri si sono persi così.
- **Coda:** `salvare-la-memoria-storica-nel-repo`

### MS-0180 · 2026-11-15 · Il bug dei tag PDF/UA di typst 0.15.1 dipende dall'impaginazione

- **Data:** 2026-11-15
- **PR:** #448
- **ADR:** ADR-0129
- **Temi:** typst pdfua stampa booklet diagnosi
- **Origine:** thread «Rendere dinamica la tattica di Skullcrusher», intoppo in CI sulla #448
- **Testo:** la stampa del booklet della serata falliva in CI per un errore interno di typst 0.15.1 sui tag di accessibilità («tags weren't properly closed»), che compare solo quando un'interruzione di pagina cade in un certo punto. Il motore lo riportava con un messaggio fuorviante, come se il binario typst non fosse nel PATH. A spostare la pagina era il capoverso di B13, diventato più lungo; è stato diviso in tre senza cambiare parole. Il bug può tornare con qualunque modifica che sposti le pagine di un booklet. Come si trova: applicare i pezzi del diff uno alla volta al `.typ` di main finché la compilazione cade.
- **Solo qui:** il messaggio sbagliato del motore non è stato corretto; chi vede «typst non nel PATH» in CI con typst installato deve pensare prima a questo bug.
- **Coda:** `rendere-dinamica-la-tattica-di-skullcrusher`

### MS-0181 · 2026-11-18 · Il ricontrollo delle prove 4050: sette errori negli script di lettore, immagini e Gemini

- **Data:** 2026-11-18
- **PR:** —
- **ADR:** —
- **Temi:** prove-4050 comfyui lowvram immagini lettore ollama gemini takeout ricontrollo errori
- **Origine:** riga del 2026-11-18 «Prove sulla RTX 4050, ricontrollo chiesto dal DM il 18/11» in `plans/CHANGELOG.md`
- **Testo:** il DM ha chiesto il 18/11 di ricontrollare gli errori e correggerli, a questo thread (#447) e a quello del kit (#469). I due thread si sono divisi i file: qui lettore, prosa, immagini, la pipeline delle immagini, `leggi_ollama.py` e `importa_gemini.py`; al thread del kit il resto. L'errore più grave: `immagini.sh --profilo cpu`, che la guida dà come confronto col 29/10 «sulla GPU», passava a ComfyUI `--cpu` e `--lowvram` insieme. Stanno nello stesso gruppo esclusivo e ComfyUI esce subito; lo script aspettava sei minuti e diceva «non parte». Lo stesso errore era già stato trovato in `drappo_flux.py` (commit 03ca93f7) e non riportato qui. Ora il profilo leggero gira sulla GPU (`RS_COMFY_DEVICE=gpu`) e senza `--lowvram`.
- **Trovato nel repo:** `scripts/prove-4050/immagini.sh` · `plans/esperimenti/immagini-posa-4050-2026-11-15/dati/esegui_gpu.py` (`argomenti_comfy`, `avvia`) · `plans/esperimenti/grafo-eventi-2026-11-12/leggi_ollama.py` · `scripts/importa_gemini.py` (`ora_iso`, `_di_gemini`) · `scripts/tests/test_prove_4050_correzioni.py`
- **Solo qui:** niente di tutto questo è girato su una GPU: le correzioni sono provate con server finti e leggendo gli argomenti. Controllato e trovato a posto: le 636 domande del lettore sono lunghe al massimo 981 caratteri, quindi il contesto 4096 del kit non le taglia. Tolto anche un rimando a «ADR-0115 (proposta)» in `immagini.sh` e nel LEGGIMI delle immagini: il numero non è prenotato e il file non esiste, l'aveva scritto questo thread nella #447 senza controllarlo (trovato dal thread della memoria storica). Segnalato dal thread FLUX e verificato sulla fonte: `immagini.sh` e `scripts/comfyui-local/setup-distrobox.sh` installavano PyTorch dall'indice cu124, che si ferma alla 2.6.0 (`pip install --dry-run` del 18/11: torch 2.6.0+cu124, torchvision 0.21.0); il README del ComfyUI fissato (0df1646) dà la 2.7 come minimo e `main.py` avvisa sotto la 2.8. Ora cu126 (lo stesso dry-run: torch 2.14.1+cu126, torchvision 0.29.1), e un venv con la 2.6 viene aggiornato. Tolto torchaudio, aggiunto per errore in questa stessa PR: su cu126 è fermo alla 2.11 e avrebbe riportato indietro torch. Segnalato al thread del kit e non toccato: `comune.sh` calcola il giorno a ogni script, e un `kit.sh tutte` che passa la mezzanotte (il giro stimato supera le sei ore) divide i risultati su due cartelle (corretto dal thread del kit nella #474, MS-0167).

### MS-0182 · 2026-11-18 · D2 del Drappo: quattro difetti dello script FLUX trovati al ricontrollo

- **Data:** 2026-11-18
- **PR:** —
- **ADR:** —
- **Temi:** drappo immagini flux comfyui prove-4050 pillow c2pa pytorch regressione
- **Origine:** riga del 2026-11-18 «D2, collaudo dell'arte del Drappo: quattro difetti dello script trovati al ricontrollo» in `plans/CHANGELOG.md`
- **Testo:** il DM ha chiesto il 18/11 di ricontrollare tutto il thread. La prova su CPU del 16/11 (MS-0156) aveva usato solo ritratto-vanna, l'unica delle tre Gemini di serie che Pillow apre senza ritocchi: tavola-la-ruota e il-drappo hanno il manifesto C2PA in un blocco di testo oltre `PngImagePlugin.MAX_TEXT_CHUNK` e davano `ValueError`, dopo le generazioni e prima di `riepilogo.json`. Trovato rifacendo la prova su CPU con il-drappo (593 s, RAM di ComfyUI al picco 12.962 MiB). Gli altri tre: clone di ComfyUI condiviso con `esegui_gpu.py`, che clona i nodi ControlNet e IP-Adapter solo se la cartella non esiste (ora `ComfyUI-flux`); indice PyTorch `cu124` fermo al 2.6.0, mentre ComfyUI `0df1646` sotto la 2.8 ripiega sul vecchio ModelPatcher e avverte che le stime di VRAM non sono affidabili (ora `cu126`, 2.14.1 al 18/11); `set -o pipefail` che chiudeva `drappo-flux.sh` prima dell'esito.
- **Trovato nel repo:** `scripts/prove-4050/drappo_flux.py` (`affianca`, `prepara`, `torch_vecchio`) · `scripts/prove-4050/drappo-flux.sh` · `scripts/tests/test_prove_4050.py` (`TestDrappoFlux`) · `docs/how-to/GUIDA-PROVE-PORTATILE-4050.md` §3-bis
- **Solo qui:** `immagini.sh` e `scripts/comfyui-local/setup-distrobox.sh` installavano anch'essi PyTorch da `cu124`: segnalato al coordinatore, corretti da un'altra PR prima di questa (`RS_TORCH_INDEX`, che ora legge anche `drappo-flux.sh`). Nella prova su CPU FLUX klein ha mancato il soggetto di il-drappo (uno stendardo bianco appeso sopra una corsa, non il drappo dipinto come oggetto): è un solo seme su CPU, con prompt scritti per SDXL, e non decide la D2. Corrette anche due affermazioni fatte al DM nel thread: FLUX.2 [dev] (64 GB) non entra intero in una L40S da 48 GB, e Qwen-Image non entra nelle GPU da 16 GB di Kaggle.

### MS-0183 · 2026-11-18 · La scuola di tutti gli incantesimi delle liste PF1e

- **Data:** 2026-11-18
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** generatore talenti incantesimi scuole spell-focus pf1e prd ricontrollo
- **Origine:** riga del 2026-11-18 «ADR-0126, ricontrollo di Incantesimi focalizzati» in `plans/CHANGELOG.md`
- **Testo:** il DM ha chiesto il 18/11 di ricontrollare #468 e #470. Cancelli e impronta erano verdi; il difetto rimasto era quello dichiarato nella #468: 912 voci su 8548 delle liste PF1e senza scuola. Su 945 PNG a classi, 693 incantesimi su 5553 restavano fuori dal conto, 168 blocchi sceglievano la scuola su una parte sola e 59 perdevano il talento. Ora `[scuole]` sta anche in `liste_incantesimi.toml` del PF1e, 1536 incantesimi dal PRD: 0 senza scuola e 0 blocchi parziali. Incantesimi focalizzati passa da 621 a 665, tutti con la scuola: tornano i 44 che l'alchimista perdeva.
- **Trovato nel repo:** `plans/esperimenti/sistemi-plugin-2026-11-07/estrai_prd_pf1e.py` (`liste_incantesimi`) · `scripts/genera_creatura.py` (`_scuole_per_nome`) · `scripts/tests/test_talenti.py` (`Focalizzati`)
- **Solo qui:** fra SRD 3.5 e PRD i 598 nomi comuni hanno la stessa scuola, per questo la tabella di ricerca è una sola per i due sistemi. I 5 incantesimi «universal» non danno scuola. L'impronta delle 720 creature non cambia: i PNG PF1e a classi non ci sono dentro.

### MS-0184 · 2026-11-18 · RICERCA-TOOL-LGM-2026 §3.1: la carta del cielo passa dal 30 Mirtul al 30 Flamerule

- **Data:** 2026-11-18
- **PR:** —
- **ADR:** ADR-0005 ADR-0019
- **Temi:** arc09 handout immagini calendario canone
- **Origine:** riga del 2026-11-18 «§3.1, ricontrollo della carta del cielo chiesto dal DM» in `plans/CHANGELOG.md`
- **Testo:** Jfs, 2026-11-18: «ricontrolla se ci sono errori e fixali». Il ricontrollo ha trovato che i file di ARC-09 dicono «fine Mirtul» per il Giorno 30, mentre la decisione del DM del 2026-07-12 fissa Giorno di Marcia 1 = 1 Flamerule. Sulla card Jfs ha scelto «30 Flamerule: rifaccio la carta». Carta rifatta: 2000-07-31 00:05:45 UT a longitudine 0, stella-chiave HIP 102098 allo zenit a latitudine 45,281.
- **Trovato nel repo:** `09_…/Immagini-Handout/carta-del-cielo/PROVENIENZA.txt` · handout 7 in `Arco-Post-Hammerfist-HANDOUTS.md` · A4 in `Arco-Post-Hammerfist-DOSSIER-DELLE-PISTE.md`
- **Solo qui:** la voce è nata MS-0166 ed è diventata MS-0184 al riallineo su main 4588bc5f. Vicino all'ascensione retta giusta non c'è una stella alla declinazione di prima (38,9°): per questo cambiano anche la latitudine e il parallelo, che ora passa per l'angolo ovest del Sigillo e non più per l'Anello. I «circa nove gradi» del 22 del mese restano giusti: otto notti più il grado e mezzo che manca a mezzanotte esatta. Il primo lancio di Stellarium dopo aver copiato una cultura del cielo nuova differisce dai successivi di un livello di grigio in circa 1800 pixel, quasi tutti fuori dall'orizzonte; i quattro lanci dopo sono identici. Gli altri «Mirtul» di ARC-09 (HOOKS, INTEGRATION-MASTER, Cerimonia, Tempestas) non sono toccati qui: li prende il thread della coerenza della storia.

### MS-0185 · 2026-11-18 · Le impronte rosse dal 14/11 erano dati, provato incrociando codice e dati

- **Data:** 2026-11-18
- **PR:** —
- **ADR:** ADR-0111
- **Temi:** impronte banco-invarianza regressione prova-incrociata audit indice piani
- **Origine:** riga del 2026-11-18 «Correzioni dall'audit del 18/11» in `plans/CHANGELOG.md`
- **Testo:** l'audit del 18/11 trovava `impronte.py --confronta` rosso su suggest_encounter, conformita_statblocchi e derive_statblocks dal 16/11, con le impronte ferme a 2f48498b (14/11). Prima di rigenerarle si è provato che il comportamento degli strumenti non è cambiato: due worktree incrociati, uno coi dati del 14/11 e i `*.py` di `scripts/` e `sistemi/` di main, l'altro coi dati di main e il codice del 14/11. Il primo ridà le impronte del 14/11, il secondo quelle di main, per 11 strumenti su 12. Il dodicesimo, validate_bestiario, è rosso in tutti e due perché `build_monster_catalog.py` tiene nel codice l'elenco dei nomi degli Eroi di Hammerfist, cambiati dal DM: il catalogo generato non torna se si mescolano codice e dati di date diverse. Su main non cambia. Le differenze dei tre rossi: catalogo da 390 a 392 voci (Ragnhild, Yrsa, Saraah, lo scheletro di leone crudele GS 7, Tyrgarun molto vecchio), una scheda in più verificabile, il corredo RC-001 dell'hobgoblin regolare.
- **Trovato nel repo:** `plans/esperimenti/sistemi-plugin-2026-11-07/impronte.py` · `plans/esperimenti/sistemi-plugin-2026-11-07/IMPRONTE.json`
- **Solo qui:** il metodo della prova (dati vecchi e codice nuovo, poi il contrario, con i file YAML e TSV di `scripts/` dalla parte dei dati) serve a ogni futura rigenerazione del banco. Residuo, non corretto qui perché è codice fuori dal perimetro: la scheda dell'hobgoblin regolare torna (Warrior 3 base Vol +1, Sag 9 −1, mantello della resistenza +1 = Vol +1), ma `conformita_statblocchi` (`talenti()`) legge anche la «Volontà di Ferro» della riga della variante «Combattente GS2» e si aspetta +3; lo conta fra gli «uguali alla fonte» con Vol +1≠3 (prima del corredo RC-001, +1≠2).

### MS-0186 · 2026-11-18 · Kit 4050: sandbox Flatpak al primo giro, installazione interrotta al secondo

- **Data:** 2026-11-18
- **PR:** —
- **ADR:** ADR-0136
- **Temi:** prove-4050 kit flatpak sandbox ospite verifica primo-giro asus pulisci box-a-meta installazione-interrotta stty terminale-grezzo scaletta
- **Origine:** riga del 2026-11-18 «Kit delle prove 4050, primo giro del DM sull'ASUS» in `plans/CHANGELOG.md`
- **Testo:** il 18/11 sera il DM ha lanciato il kit sull'ASUS (main 1295e3a8) e ha caricato il log nel thread «Preparare le prove sul portatile RTX 4050». Il kit vedeva «sistema: altro 25.08» in modo box, senza nvidia-smi, distrobox e podman; il prompt era `sh-5.3$`. 25.08 è la versione del runtime Freedesktop: il terminale era quello di un'applicazione Flatpak, non quello di Bazzite. Il kit ora lo riconosce e si ferma con le istruzioni. Lo stesso log ha mostrato che la verifica chiamava «non fatta» il lettore, che invece era stato lanciato ed era uscito con 3. Al secondo giro, dal terminale del sistema, il kit ha riconosciuto Bazzite e la 4050; il DM ha però dovuto spegnere la macchina mentre il box `comfyui` si inizializzava e ha chiesto come ripartire pulito («non c'è nemmeno questa opzione»). Aggiunti `kit.sh pulisci` (conferma, poi toglie i box; modelli, pesi e risultati stanno fuori dai box e restano) e in `installa.sh` il giro che toglie e rifà un box il cui log non ha mai scritto «container_setup_done». Al terzo giro l'installazione è arrivata in fondo e `controlla` e `lettore-coerenza` sono andate; spento Ollama, il terminale restava in modalità grezza e la verifica usciva a scaletta: `kit.sh` ora fa `stty sane` (`terminale_a_posto`), solo se l'uscita è un terminale.
- **Trovato nel repo:** `scripts/prove-4050/ospite.sh` (`rs_sandbox`, `rs_ferma_se_sandbox`, `box_a_meta`, `box_togli`) · `scripts/prove-4050/kit.sh` (`pulisci`) · `scripts/prove-4050/installa.sh` · `scripts/prove-4050/comune.sh` · `scripts/prove-4050/verifica.py` · `scripts/tests/test_prove_4050.py` (`test_sandbox_flatpak_ferma_subito`, `test_prova_lanciata_e_mai_partita_e_ko`, `test_box_rimasto_a_meta_si_riconosce`, `test_pulisci_chiede_conferma_e_lascia_i_dati`, `test_terminale_rimesso_a_posto_dopo_il_server`)
- **Solo qui:** la sandbox era una deduzione del thread «Preparare le prove sul portatile RTX 4050» dal log; il secondo giro dall'host l'ha confermata (riferito dal coordinatore). A mano, prima di `pulisci`: `distrobox rm --force comfyui whisper`, poi `kit.sh installa`. Un box acceso col log vuoto (driver dei log spento) non viene giudicato a metà, per non rifarlo a ogni `installa`. `pulisci` e `box_a_meta` sono provati solo con podman e distrobox finti. Non riconosciuti di proposito: un terminale dentro un Distrobox o un toolbox (lì `/run/.containerenv` c'è, ma c'è anche nei container dove girano i test) e Snap. `flatpak-spawn --host` funziona solo se l'applicazione ha il permesso `org.freedesktop.Flatpak`.

### MS-0187 · 2026-11-19 · Il talento di una variante non è della scheda: falso positivo di conformita_statblocchi

- **Data:** 2026-11-19
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** conformita statblocchi talenti variante hobgoblin falso-positivo impronte audit
- **Origine:** riga del 2026-11-19 «`conformita_statblocchi`: il talento di una riga di variante» in `plans/CHANGELOG.md`
- **Testo:** residuo dichiarato in MS-0185. L'hobgoblin regolare usciva fra gli «uguali alla fonte» con Vol +1≠3. La scheda è giusta: Warrior 3 base Vol +1, Sag 9 −1, mantello della resistenza +1, totale +1. Lo strumento contava anche la Volontà di Ferro, scritta solo nella riga della variante «Combattente GS2» («Volontà di Ferro al posto di Arma Focalizzata»). `talenti()` ora salta le righe di variante. Lo stesso talento falso arrivava a `genera_attributi` da `tetti_dai_ts` e produceva sulla scheda l'avviso «Sag al più 5 ricavata da Vol +1 (base +4)»; con `--rigenera` la riga `[GENERATO]` perde l'avviso, le caratteristiche non cambiano. Il coordinatore ha chiesto la correzione come PR a parte dopo la #476, con un test che fallisce su main.
- **Trovato nel repo:** `scripts/dmcore/lettura_creatura.py` (`talenti`, `VARIANTE`) · `scripts/tests/test_conformita_statblocchi.py` (`test_il_talento_di_una_variante_non_e_della_scheda`)
- **Solo qui:** la CI ha fermato la prima testa su `test_impronta_creature`: la fixture va rigenerata in un commit suo che dice le chiavi (18, tutte dell'hobgoblin regolare o dei riepiloghi; taratura sulle fonti 1,24 → 1,21, Sag 1,38 → 1,19). In locale quel test non era stato lanciato. Provata e scartata la strada più larga, togliere le righe di variante in `senza_note()`: faceva comparire un falso «da correggere» su Ghaurush Cenerevento (CA della variante «Cenere Piena», +22≠26), perché altri lettori usano quella riga. Le righe di variante nel Bestiario sono 5 (Koth, Ghaurush, Kulkorzhul war adept, duergar mago-ladro, hobgoblin regolare); solo quella dell'hobgoblin nomina un talento che il conto conosce.
### MS-0188 · 2026-11-18 · ADR-0134: ricontrollo del corredo di dieci schede, quattro note corrette

- **Data:** 2026-11-18
- **PR:** —
- **ADR:** ADR-0134
- **Temi:** schede equipaggiamento regole drow ricontrollo
- **Origine:** riga del 2026-11-18 «ADR-0134, regola RC-001: ricontrollo del corredo di dieci schede» in `plans/CHANGELOG.md`
- **Testo:** il DM ha chiesto il 18/11 di ricontrollare e correggere. Rifatti a mano prezzi, CA e attacchi delle dieci schede di MS-0140 e MS-0154: tornano tutti. Corretti: la spiegazione del contatto 12 di Dovil (il limite di Destrezza dell'armatura completa vale anche al contatto); il tetto di Drow Assassina e Drow Chierica del Palio, ora al livello effettivo 11 (21.000 mo) invece che al 9° (12.000); dieci quadrelli alla balestra a mano della Drow Assassina e alla balestra leggera di Therysol (30.436 mo). Sulla card del 18/11 il DM ha scelto la balestra a mano perfetta per la Drow Assassina: attacco a distanza +12, +13 entro 9 m con Tiro Ravvicinato; corredo 10.811 mo su 21.000.
- **Trovato nel repo:** `ADR-0134` → `plans/adr/ADR-0134-l-equipaggiamento-standard-viene-dai-codex-pf1e-entro-il-valore-del-3-5.md`
- **Solo qui:** visti e non toccati, perché sono numeri delle schede o scelte del DM: l'attacco a distanza +13 della Drow Assassina tornava solo con una balestra a mano perfetta ed entro 9 m (attacco base +6, Des +5, perfetta +1, Tiro Ravvicinato +1), mentre il corredo aveva una balestra normale: il DM ha scelto sulla card del 18/11 nel thread del volume (nel primo giro Tiro Ravvicinato era stato dimenticato e la prima card, nel canale del coordinatore, partiva da quel conto sbagliato); Tiro Ravvicinato dà anche +1 ai danni entro 9 m e la riga non lo scrive (non era sulla card); la tabella in prosa di Varis non elenca il giaco di cuoio borchiato +1 e il pugnale +1 che il blocco ora ha; `verifica_scheda` conta una sola perla per grado a Therysol (25.435 mo, è un minimo). I quadrelli non erano su nessuna card: aggiunti perché l'arma è nella riga d'attacco.

### MS-0189 · 2026-11-18 · Sei frasi del lotto 5 delle tattiche corrette contro la loro fonte

- **Data:** 2026-11-18
- **PR:** —
- **ADR:** —
- **Temi:** tattiche villain palio ghostlord collezionista arc09 errori rilettura inferred
- **Origine:** riga del 2026-11-18 «Tattiche di villain e PNG, ARC-09 lotto 5: sei frasi corrette dopo la rilettura chiesta dal DM» in `plans/CHANGELOG.md`
- **Testo:** il DM ha chiesto di ricontrollare. I cancelli erano verdi e le misure di Azarr Kul, Ushgar e Zarim si ripetono uguali, ma la rilettura dei testi della #465 contro le schede ha trovato sei frasi sbagliate: nel Palio i sicari «colpivano per primo la guardia», contro l'obiettivo scritto una riga sopra, e due dettagli della notte del Giorno 2 erano inventati; nel Ghostlord c'erano un «Cerchio» e un «patto» che la scheda non ha; nel Collezionista la conseguenza del furto di Tordek diceva più della scheda.
- **Trovato nel repo:** i tre file della riga del changelog, ognuno con il blocco `<!-- storico -->` che riporta la frase di prima
- **Solo qui:** erano frasi marcate INFERRED, e la marca copriva la deduzione ma non la contraddizione con la fonte. Un testo INFERRED va comunque riletto contro la scheda da cui parte. I lotti 1-4 (#449, #452, #453, #454, #463) sono stati riletti solo nelle righe aggiunte, senza trovare contraddizioni; non è una rilettura completa da DM.

### MS-0190 · 2026-11-18 · Calendario di ARC-09: quickstart e armate allineati a state.yaml

- **Data:** 2026-11-18
- **PR:** —
- **ADR:** ADR-0125
- **Temi:** calendario arc-09 torneo dauth finestre quickstart armate decisione-dm coerenza-storia
- **Origine:** riga del 2026-11-18 «Calendario di ARC-09» in `plans/CHANGELOG.md`
- **Testo:** due calendari di ARC-09 non coincidevano. `P2B-Torneo-DAUTH-DM-MASTER-REFERENCE` §1.1 (autoritativa) e `campaign/state.md` r.381 mettono i tre giorni del Torneo di Dauth ai Day 30-32, e `state.yaml` dà solo le finestre delle fasi (Torneo Day 25-34); il quickstart e la tabella delle armate (§4b) dicevano Day 26-30, con finestre più strette per P1, Rhest, Torre e Mercante. Il DM ha scelto che vale `state.yaml`: P1 Day 20-30, Rhest 25-32, Torre 28-35, Torneo 25-34 con i tre giorni ai Day 30-32, Mercante 28-36
- **Trovato nel repo:** `campaign/DM-QUICKSTART-ARC09.md` · `00_Red Hand Of Doom/Armate-SINCRONIZZAZIONE-CAMPAGNA.md` · `campaign/state.yaml` · `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2B-Torneo-DAUTH-DM-MASTER-REFERENCE.md`
- **Solo qui:** l'ha trovata una delle tre «contraddizioni candidate» sui giorni del verificatore; le altre due, e ciò che resta della prima, sono falsi allarmi perché il confronto mette insieme fasi diverse della stessa entità e il giorno del torneo col Giorno di Marcia. Nella tabella dello scheduling una riga con due finestre fa nascere un falso allarme nuovo: una finestra per riga. La card citava `state.yaml` come fonte dei Day 30-32: il thread dell'audit ha fatto notare che lì c'è solo la finestra, e la fonte giusta è la tabella §1.1 del master del Torneo. I «Mirtul» rimasti in ARC-09 dopo la scelta «Giorno 1 = 1° Flamerule» sono fuori da questa voce e aspettano una card a parte

### MS-0191 · 2026-11-18 · I «Mirtul» rimasti in ARC-09 diventano «Flamerule», con un cancello

- **Data:** 2026-11-18
- **PR:** —
- **ADR:** ADR-0125
- **Temi:** calendario arc-09 mirtul flamerule torre-invisibile lettera-brenna tempestas decisione-dm cancello
- **Origine:** riga del 2026-11-18 «Calendario di ARC-09: i «Mirtul» rimasti» in `plans/CHANGELOG.md`
- **Testo:** il DM ha confermato sulla card della carta del cielo che vale l'ancora del 12/07: Giorno di Marcia 1 = 1° Flamerule, e la Torre cammina la notte del 30 Flamerule. Restavano 31 «Mirtul» in 9 file: la scadenza «fine Mirtul, poi la torre cammina» nei file degli agganci, nel dossier delle piste, nella Cerimonia delle 100 Asce, nella scheda di Tempestas e in `state.yaml`, più la data della lettera di Brenna. Il DM ha scelto di correggerli tutti, lettera compresa: ora è datata «il diciannovesimo di Flamerule»
- **Trovato nel repo:** `scripts/tests/test_calendario_flamerule.py` · `campaign/state.yaml` (riga di Tempestas in `conoscenze`) · `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-HOOKS-Artemis-TorreInvisibile.md` · `scripts/session_recap.py` (`MARCH_DAY1_HARPTOS`)
- **Solo qui:** il coordinatore aveva chiesto di distinguere i «Mirtul» compatibili da quelli in contrasto: letti uno per uno, nessuno era compatibile, perché tutti legano il mese al Giorno 30 o al dopo-Hammerfist. La regola pensata all'inizio (mese scritto contro Giorno di Marcia, riga per riga) non è stata scritta: il cancello cerca solo la parola «Mirtul» nei testi di gioco, e non vede una data sbagliata scritta con un altro mese. Restano fuori `campaign/state-changelog.md`, che è storia, e i riferimenti di lore in `skills/`

### MS-0192 · 2026-11-19 · Il lettore da 7B sulla RTX 4050 non entra nel verificatore della storia

- **Data:** 2026-11-19
- **PR:** —
- **ADR:** ADR-0125
- **Temi:** coerenza-storia rag lettore qwen2.5 7b rtx-4050 ollama prova-4050 esito-negativo
- **Origine:** riga del 2026-11-19 «Lettore del RAG per «chi sa cosa»» in `plans/CHANGELOG.md`
- **Testo:** il DM ha lanciato il kit sull'ASUS: `qwen2.5:7b` a 4 bit via Ollama, 636 risposte su 636 in circa 2 minuti. Il criterio fissato il 12/11 (90% di SÌ sulle domande giuste, al massimo 5% col PNG sbagliato, 70% di precisione su main) non è raggiunto. Il 7B dice SÌ a 499 candidati su 560 su main e a 78 domande su 79 sulle righe dei mutanti: li trova (21 su 25) perché dice SÌ quasi a tutto. Il RAG resta fuori dal verificatore
- **Trovato nel repo:** `plans/esperimenti/grafo-eventi-2026-11-12/ESITO.md` · `plans/esperimenti/grafo-eventi-2026-11-12/misure/risposte-qwen2.5-7b.json` · `plans/esperimenti/grafo-eventi-2026-11-12/leggi_ollama.py`
- **Solo qui:** le letture complete (`main-rag-7b.json`, `mut-rag-7b.json`) e l'archivio del kit stanno in `/mnt/project-files/prove-4050-risultati/2026-11-19/`, fuori dal repo. Le 302 righe segnalate su main non sono state lette una per una: sei prese a caso erano false. Il 3B sbagliava per troppi NO, il 7B per troppi SÌ; riprovare ha senso solo cambiando la domanda al lettore, e il 12B non sta nei 6 GB della 4050

### MS-0193 · 2026-11-19 · La memoria corta passa il limite: il tetto di 12 KB diventa un controllo

- **Data:** 2026-11-19
- **PR:** —
- **ADR:** ADR-0139
- **Temi:** memoria memoria-storica cancello tetto processo
- **Origine:** riga del 2026-11-19 «ADR-0139: la memoria corta ha un tetto» in `plans/CHANGELOG.md`
- **Testo:** il DM ha trovato l'indice della memoria delle sessioni a 16.878 byte, oltre il limite di 16.384, e ha chiesto perché la memoria storica non l'avesse evitato. Causa: ADR-0127 e ADR-0137 obbligano ad archiviare prima di togliere ma non a togliere, e nessun controllo misurava i byte; i thread chiudevano aggiungendo una riga «unita il …» invece di togliere la loro riga di stato (8 KB il 12/11, +8,8 KB in sette giorni). Indice riscritto a 11.255 byte dopo aver verificato che le 18 PR citate hanno tutte una voce; `memoria_storica.py --tetto-memoria DIR` esce 1 sopra i 12 KB e mostra le righe più lunghe, lanciato dalla routine del lunedì e dal coordinatore dopo ogni modifica dell'indice (scelta del DM sulla card del 19/11)
- **Trovato nel repo:** `scripts/memoria_storica.py` · `scripts/tests/test_memoria_storica.py` · `plans/adr/ADR-0139-la-memoria-corta-ha-un-tetto-misurato.md`
- **Solo qui:** le righe tolte senza un posto nel repo sono nella coda del thread («riportare-la-memoria-sotto-il-limite.md»): numerazione MS del 13/11 ormai superata, coda dei merge del 13/11, card sulle copie del booklet della serata forse superata da MS-0097 ma di chiusura non vista. Il controllo non parte da solo e non misura le note
### MS-0194 · 2026-11-19 · La configurazione Claude del repo non arrivava nei thread del progetto

- **Data:** 2026-11-19
- **PR:** —
- **ADR:** ADR-0140
- **Temi:** claude-code best-practice thread hook claude-md agents-md mcp rumblingstone-tools contesto token skilloverrides
- **Origine:** riga del 2026-11-19 «ADR-0140 (proposta), la configurazione Claude del repo arriva anche nei thread» in `plans/CHANGELOG.md`
- **Testo:** audit delle best practice di Claude Code chiesto dal DM. Nei thread Claude parte in `/home/user`, la cartella che contiene il clone: AGENTS.md fuori dal contesto, hook SessionStart mai girato, `dnd-35-rules` legacy non spenta, `rumblingstone-tools` assente. Il thread del 19/11 è partito con 131.128 token di contesto; circa 113.000 caratteri venivano da plugin e connettori dell'account estranei al progetto. Già coperte e non rifatte: piani e ADR, MEMORIA.md e memoria storica (vanno oltre il «Document & Clear» dell'articolo), 3.289 test e circa 60 cancelli, un thread per compito
- **Trovato nel repo:** `plans/adr/ADR-0140-la-configurazione-claude-del-repo-arriva-anche-nei-thread.md` · `scripts/claude-progetto.sh` · `scripts/tests/test_claude_progetto.py`
- **Solo qui:** l'audit con la tabella pratica per pratica sta in `/mnt/project-files/best-practice-claude-code-2026-11-19/AUDIT.md`. Le cifre dell'articolo (33%, 150-200 istruzioni, 60% del contesto) sono di terzi e non sono state usate come obiettivi. AGENTS.md dice 77 tool per `rumblingstone-tools`, il server ne espone 135 e il manifest ne elenca 144: non corretto in questa PR. Delle ultime 100 corse CI sulle PR (15-19/11) 14 sono fallite, cause non classificate; il passo pytest dura circa 17 minuti. Scelte del DM sulle card del 19/11: config del repo nei thread; regole `deny` per dieci connettori inutilizzati (tolti dal thread appena scritto il settings generato); i plugin da spegnere erano ancora in attesa

### MS-0195 · 2026-11-19 · Spenti per RumblingStone i plugin dell'account mai usati nel repo

- **Data:** 2026-11-19
- **PR:** —
- **ADR:** ADR-0140
- **Temi:** claude-code plugin enabledplugins contesto token mcp best-practice decisione-dm thread
- **Origine:** riga del 2026-11-19 «ADR-0140 accettata: i plugin dell'account che il repo non ha mai usato» in `plans/CHANGELOG.md`
- **Testo:** il DM ha scelto prima i 14 plugin di business, poi ha allargato: «chiudi anche altro ma lascia i plugin che sono stati usati nel repo davvero nello storico». L'unica prova d'uso nello storico è la PR #205 (2/10), che accese `pdf-viewer`, `review` e `tdd`; per gli altri 29 nessuna traccia in commit, changelog, memoria storica o file del progetto. `engineering`, `docs` e `reflexion` erano solo skill «solo nome» nella stessa PR. Misura con `claude -p`: contesto da 59.670 a 53.965 token (−9,6%), server MCP da 102 a 2. Nel thread, dopo un riavvio, l'hook SessionStart ha scritto `ok 916ed032` e `rumblingstone-tools` si è connesso: ADR-0140 passa ad accettata
- **Trovato nel repo:** `.claude/settings.json` (`enabledPlugins`) · `plans/adr/ADR-0140-la-configurazione-claude-del-repo-arriva-anche-nei-thread.md` punto 5
- **Solo qui:** `bio-research` serve a Jfs per il lavoro nel gruppo BIOME ma non a questo progetto: resta acceso negli altri progetti, perché `enabledPlugins` del repo vale solo dove arriva il suo settings. I connettori di claude.ai non si spengono così: per quelli valgono le regole `deny` del punto 4

### MS-0196 · 2026-11-19 · Riaccesi i plugin di metodo di sviluppo

- **Data:** 2026-11-19
- **PR:** —
- **ADR:** ADR-0140
- **Temi:** claude-code plugin enabledplugins contesto token sviluppo decisione-dm thread
- **Origine:** riga del 2026-11-19 «ADR-0140, correzione: riaccesi per RumblingStone i nove plugin di metodo di sviluppo» in `plans/CHANGELOG.md`
- **Testo:** subito dopo la #487 il DM ha chiesto se non avesse senso tenere i plugin delle tecniche di sviluppo. Nessuna prova d'uso nello storico (commit, file del progetto), consigliato lasciarli spenti; il DM ha scelto sulla card di riaccendere tutti e nove: `sdd`, `sadd`, `engineering`, `reflexion`, `docs`, `fpf`, `ddd`, `recursive-decomposition`, `mcp`. Costo misurato con `claude -p`: contesto da 54.372 a 56.719 token (+4,3%), 42 skill in più, 10 server MCP di `engineering` che nel container falliscono o chiedono l'accesso
- **Trovato nel repo:** `.claude/settings.json` (`enabledPlugins`) · `plans/adr/ADR-0140-la-configurazione-claude-del-repo-arriva-anche-nei-thread.md` punto 5
- **Solo qui:** misurando si è visto che un container partito prima di un merge tiene la copia vecchia di `/home/user/.claude/settings.json` finché non si rilancia `scripts/claude-progetto.sh`; i thread nuovi la rigenerano all'avvio

### MS-0197 · 2026-11-19 · Le regole di AGENTS.md arrivano con i file

- **Data:** 2026-11-19
- **PR:** —
- **ADR:** ADR-0141
- **Temi:** claude-code contesto token rules agents-md progressive-disclosure decisione-dm thread
- **Origine:** riga del 2026-11-19 «ADR-0141: le regole di AGENTS.md arrivano a Claude con i file a cui servono» in `plans/CHANGELOG.md`
- **Testo:** il DM ha scelto sulla card le regole a percorso. Provato che `.claude/rules/` del repo si carica anche quando Claude parte nella cartella che contiene il clone, e che una regola con `paths:` entra solo con i suoi file. AGENTS.md resta la fonte; `regole_claude.py` ne ricava cinque regole e `--check` le tiene allineate. Nella prima prova senza la riga di `fase1.py` nel CLAUDE.md l'agente non lanciava `fase1.py`, perché le regole arrivano dopo il primo file letto: la riga è rimasta nel CLAUDE.md. Il DM aveva chiesto anche di un grafo a eventi o di un RAG per le istruzioni: scartati perché non deterministici (MS-0192 per la prova del RAG sui contenuti)
- **Trovato nel repo:** `scripts/regole_claude.py` · `.claude/rules/rs-*.md` · `plans/adr/ADR-0141-le-regole-di-agents-arrivano-con-i-file.md`
- **Solo qui:** il nucleo resta il 55% di AGENTS.md; ridurlo vuol dire riscrivere AGENTS.md. Le misure con `claude -p` sono una corsa per lato

### MS-0198 · 2026-11-19 · `.claudeignore` diventa regole deny, e la guida al ritorno indietro

- **Data:** 2026-11-19
- **PR:** —
- **ADR:** ADR-0142
- **Temi:** claude-code claudeignore permissions deny contesto grep guida regressione decisione-dm thread
- **Origine:** riga del 2026-11-19 «ADR-0142: `.claudeignore` diventa regole `Read` di `permissions.deny`» in `plans/CHANGELOG.md`
- **Testo:** provato che Claude Code non legge `.claudeignore` (un file elencato si apre) e che `permissions.deny` con `Read(...)` blocca Read, Grep e Glob. `claudeignore_deny.py` traduce le voci; immagini, PDF, `.claude/skills/` e `.claude/.skills-sync-status` restano leggibili apposta. Nei thread le regole ancorate prendono il nome del repo davanti. Il DM ha chiesto di fare le pratiche in ordine (A, B, C, D) una PR ciascuna, di documentare tutte le scelte per poter tornare indietro e di verificare che nessuna abbia problemi: la guida `docs/how-to/GUIDA-CONFIGURAZIONE-CLAUDE.md` raccoglie le sei scelte del 19/11
- **Trovato nel repo:** `scripts/claudeignore_deny.py` · `.claudeignore` · `docs/how-to/GUIDA-CONFIGURAZIONE-CLAUDE.md` · `plans/adr/ADR-0142-claudeignore-diventa-regole-deny.md`
- **Solo qui:** nella verifica delle scelte è emerso che le istruzioni dei server dei connettori negati entrano comunque nel contesto (la regola deny toglie i tool, non le istruzioni) e che le 18 skill del repo compaiono due volte, come skill utente e come `RumblingStone:*` appena si legge un file del repo

### MS-0199 · 2026-11-19 · I gate veloci della CI prima del push (pre-commit, hook locale)

- **Data:** 2026-11-19
- **PR:** —
- **ADR:** ADR-0143
- **Temi:** ci pre-commit hook gate-locale pre-push tdd thread misura decisione-dm
- **Origine:** riga del 2026-11-19 «ADR-0143: i gate bloccanti e veloci della CI girano prima del push» in `plans/CHANGELOG.md`
- **Testo:** pratica C dell'ordine scelto dal DM (A, B, C, D). Classificate dal log le 11 corse CI rosse fra le 100 più recenti di PR (15-19/11) più la prima testa della #490: 4 regola d'oro o CHANGELOG a 4 colonne, 2 `componenti.py`, 1 adozione attiva, 1 booklet in stampa, 3 impronta delle creature, 1 `test_tabelle`. `gate_locale --rapido` costa 3 min 11 s e su 100 push non si ripaga; `--pre-push` (bloccanti, senza pytest né resa delle mappe, edizione da stampa, corredo) costa 45 s e prende 7 rossi su 12. pre-commit, scartato da ADR-0099 perché scaricava dalla rete, rifatto con `repo: local` e `language: system`: provato con il proxy su una porta morta, gira. Test scritti prima e visti rossi (`test_gate_locale.TestPrePush`, `test_install_git_hooks`). Nella stessa giornata B (hook sui file generati: nessuna modifica a mano nello storico) e D (riordino della radice: tre rimandi voluti e due censimenti citati da 15 file) sono stati misurati e lasciati senza PR
- **Trovato nel repo:** `scripts/gate_locale.py` · `.pre-commit-config.yaml` · `scripts/install-git-hooks.sh` · `plans/adr/ADR-0143-i-gate-veloci-girano-prima-del-push.md`
- **Solo qui:** gli id delle 11 corse rosse (44426033056, 44425938003, 44183963956, 44181729147, 43919525637, 43770067168, 43769907951, 43769733440, 43769518617, 43729307832, 43727650247); la stima del giro di CI in più (circa 22 minuti per rosso) non è misurata; le skill del repo «doppie» costano circa 0,7k token, non 5k

### MS-0200 · 2026-11-19 · Due test che fallivano solo nei container dei thread

- **Data:** 2026-11-19
- **PR:** —
- **ADR:** —
- **Temi:** test ermetici tdd thread build shallow conformita fase1
- **Origine:** riga del 2026-11-19 «Due test che dipendevano dalla macchina, corretti con il test scritto prima» in `plans/CHANGELOG.md`
- **Testo:** trovati lanciando l'intera suite in un thread durante la verifica di ADR-0142 e ADR-0143: in CI erano verdi, nei container rossi. (1) `conformita_statblocchi` scorreva `ROOT.rglob("*.md")`, compresa la `build/` che `session-start.sh` costruisce: 112 copie di SKILL.md segnalate come file con numeri non letti. Ora enumera come `validate_docs.sorgenti` (tracciati più nuovi non ignorati), con ritorno a `rglob` fuori da un clone git. (2) `TestRamiAccanto` chiamava `contenuti_nei_rami.shallow()` vero: nel clone shallow dei thread `fase1` stampa «rami non misurati» e il test non trovava i file attesi; ora `shallow` è finto come gli altri accessi al repo. Test scritti prima e visti rossi (`test_le_cartelle_di_gitignore_restano_fuori`); impronta delle creature identica dopo la modifica
- **Trovato nel repo:** `scripts/conformita_statblocchi.py` · `scripts/tests/test_conformita_statblocchi.py` · `scripts/tests/test_fase1.py`
- **Solo qui:** il clone dei thread di questo container risultava shallow (`git rev-parse --is-shallow-repository` = true) nonostante lo script d'avvio faccia l'unshallow

### MS-0201 · 2026-11-19 · Il kit delle prove sulla 4050 salva in un log tutto quello che scrive

- **Data:** 2026-11-19
- **PR:** —
- **ADR:** ADR-0136
- **Temi:** prove-4050 kit log tee transcript windows tdd misura
- **Origine:** riga del 2026-11-19 «Log di ogni giro del kit» in `plans/CHANGELOG.md`
- **Testo:** il DM ha chiesto (19/11) che uscita, errori e avvisi di tutti gli strumenti del kit restino recuperabili dopo un giro. Su main restavano solo `kit.tsv` (id, codice, minuti), il log di Ollama e i log che immagini, Drappo e trascrizione scrivevano da sé; l'uscita di `kit.sh`, di `installa.sh` e delle altre prove si perdeva. Scelto lo standard di fatto: `exec` con `tee` in Bash, `Start-Transcript` in PowerShell, niente librerie. Misura con una prova finta: righe salvate da 0/32 a 32/32. `stty sane` ora guarda il terminale salvato su un descrittore a parte (fd 9), perché dietro `tee` `[ -t 1 ]` è falso. Il kit dietro `tee` non dà più un terminale alle prove: `distrobox enter` parte senza tty e le barre di avanzamento escono come righe semplici.
- **Trovato nel repo:** `scripts/prove-4050/comune.sh` · `scripts/tests/test_prove_4050_log.py` · `docs/how-to/GUIDA-PROVE-PORTATILE-4050.md`
- **Solo qui:** il transcript di Windows PowerShell 5.1 non prende lo stderr di `wsl.exe` (si evita `2>&1` per via di `ErrorActionPreference=Stop`); non provato, nessun PowerShell nel container. I log oltre 64 MB restano fuori dall'archivio.
### MS-0202 · 2026-11-19 · ADR-0134: danno entro 9 m della Drow Assassina e tabella di Varis

- **Data:** 2026-11-19
- **PR:** —
- **ADR:** ADR-0134
- **Temi:** corredo rc-001 schede bestiario decisione-dm card tiro-ravvicinato
- **Origine:** riga del 2026-11-19 «ADR-0134, regola RC-001: due scelte del DM sulle card del 19/11» in `plans/CHANGELOG.md`
- **Testo:** dopo la #478 restavano due differenze, messe su card dal thread del volume. Il DM ha scelto: la riga a distanza della Drow Assassina scrive anche il danno entro 9 m (1d4+1 + veleno, Tiro Ravvicinato SRD dà +1 all'attacco e ai danni); la tabella in prosa di Varis elenca il giaco di cuoio borchiato +1 e il pugnale +1 già nel blocco. Tiene gli oggetti aggiunti senza card nella #458 e nella #478: giaco e pugnale di Varis, anello +1 di Tempestas, 10 quadrelli della Drow Assassina e di Therysol
- **Trovato nel repo:** `Bestiario/mostri/drow-assassina-lolth-cr10.md` · `Bestiario/png/Varis_Seta_Argento/Varis_Seta_Argento.md`
- **Solo qui:** le note della tabella di Varis dicono solo ciò che la scheda già scriveva (CA 16, attacco +7/+2, 1d4+1); «sotto le sete» era una frase inventata e non è entrata

### MS-0203 · 2026-11-19 · I sicari di Sonjak al Palio possono rapire il fantino

- **Data:** 2026-11-19
- **PR:** —
- **ADR:** —
- **Temi:** tattiche villain palio sonjak sicari drow fantino arc09 decisione-dm card coerenza
- **Origine:** riga del 2026-11-19 «Tattiche di villain e PNG, Palio: i sicari di Sonjak possono puntare il cavallo o il fantino» in `plans/CHANGELOG.md`
- **Testo:** la rilettura del 18/11 (MS-0189) aveva lasciato aperta una differenza fra due file precedenti al lavoro sulle tattiche: gli statblocchi del Palio davano ai sicari drow solo il cavallo, l'integrazione e il Giorno 2 anche il fantino da rapire. Il DM ha scelto sulla card del 19/11 la consigliata, «cavallo o fantino, sceglie il DM»: gli statblocchi si allineano agli altri due file. Come lo prendono (veleno del sonno della balestra, la scorta del fantino trattata come la guardia della stalla) è dedotto dalla scheda dei sicari, non scritto altrove.
- **Trovato nel repo:** `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2D-PALIO-STATBLOCCHI.md` §3.1, col blocco `<!-- storico -->`
- **Solo qui:** il booklet HTML del Palio su main non era stato rigenerato dopo la #465 e la #478; rigenerarlo porta dentro anche quelle righe. La rilettura completa dei lotti 1-4 fatta nello stesso thread ha trovato tre punti da decidere (CD della *suggestione* di Xal'thor, slot di Xilthra, Zalkatar con Ozyrrandion), messi su card; la voce che segue dice come sono finiti.

### MS-0204 · 2026-11-19 · Rilettura completa dei lotti 1-4 delle tattiche: due contraddizioni con la scheda

- **Data:** 2026-11-19
- **PR:** —
- **ADR:** —
- **Temi:** tattiche villain xalthor xilthra zalkatar kragar arc09 rilettura decisione-dm card slot suggestione
- **Origine:** riga del 2026-11-19 «Tattiche di villain e PNG, rilettura completa dei lotti 1-4 contro le schede» in `plans/CHANGELOG.md`
- **Testo:** MS-0189 aveva riletto i lotti 1-4 solo nelle righe aggiunte. La rilettura completa, riga per riga contro la scheda di ognuno, ha trovato due contraddizioni, decise dal DM sulle card del 19/11 con la consigliata, e ha aperto una terza card sbagliata. Xal'thor: la *suggestione* su Tordek era CD 20 nella scena (dal maggio 2026) e nella tattica, CD 16 nei poteri; vale 16, che si ricostruisce dalla scheda. Xilthra: la card diceva che mancava uno slot al 2°, 3° e 4°, e il DM ha scelto di aggiungerli; ma il conto era sbagliato (chierico 12: 4/4/3 slot base a quei livelli, non 5/5/4) e `verifica_scheda`, che conta gli slot, dà 6 violazioni con la modifica e 0 senza. La scheda resta com'è e la scelta della card non si applica. Zalkatar: con Ozyrrandion lo mandava in lotta su un PG sano, contro «mai in mischia» della card del 15/11.
- **Trovato nel repo:** i file della riga del changelog, ognuno col blocco `<!-- storico -->`
- **Solo qui:** riletti senza correzioni Zog'tar e Balvar (ARC07-DEF-4 Scena 10, BARILE §8: il Colpo Terrificante è un'azione standard e la tattica lo mette in round diversi dall'attacco completo, l'Occhio è un'azione di movimento), Gorthak, Karruk, Zarim, Sethrax, Azarr Kul, Ushgar. Kragar (P2B BATTLE-STATS r.64-74) ha conti sbagliati più vecchi delle tattiche: Ladro 4 con attacco furtivo +3d6 (SRD +2d6), 88 pf invece di circa 98, nessuna Competenza nelle armi esotiche per la catena; segnalati al coordinatore per il thread delle regole. Lezione: prima di aprire una card su un numero di scheda, lanciare `verifica_scheda` su quella scheda.

### MS-0205 · 2026-11-19 · Due stampe per arco, e i rimandi con il numero di pagina

- **Data:** 2026-11-19
- **PR:** #497
- **ADR:** ADR-0144
- **Temi:** stampa booklet volume arco rimandi pagina typst serata arc07
- **Origine:** riga del 2026-11-19 «ADR-0144: due stampe per arco e rimandi con il numero di pagina» in `plans/CHANGELOG.md`
- **Testo:** richiesta di Jfs del 19/11 per venerdì: la stampa della serata (dal barile in avanti) e quella dell'AP di ARC-07, misurate. Misura di base su main: serata 130 pp, 107 rimandi interni, nessuno con la pagina, 8 a un titolo che nel capitolo indicato non c'è (il traduttore mandava al primo capitolo i rimandi spezzati da un a capo e la forma «§7 di `DEF-4`»). Dopo: 100 su 108 con la pagina, tutti giusti, 1 titolo non trovato (apertura in grassetto). Volume d'arco: con le schede solo alla prima apparizione 289 pp e Balvar a 24 pagine dalla scheda, Zog'tar a 17; con `entrambe` 294 pp e distanze mediane 2-8. Schede spezzate del volume da 3 a 1: dopo il salto di colonna il tema rimisura, e se la colonna di destra è accorciata da un float la scheda va alla pagina dopo (+1 pagina); resta Terros, alta due colonne; serata (131 pp) e booklet lungo (163) perdono la scheda spezzata di Balvar. La CI della prima testa ha trovato in DEF-5 e CONSEGUENZE-ECHI, mai stampati prima, sette righe di storia (avvolte in `storico`) e tre note aperte dei master (TODO dei Bracieri in DEF-1 §8, «(da verificare)» in DEF-4 sulle pergamene di Hella), contate con tetto 3; poi Jfs su card ha chiuso il «(da verificare)» (le cure e neutralizza veleno sono nella lista del druido, SRD 3.5: Hella le legge senza Usare Oggetti Magici) e i due TODO di DEF-1 §8 erano una nota mai aggiornata: «Diventare una Collina» è sulla scheda dei Bracieri (`05_Bracieri_Gemelli_Scheda_PG_Completa.md` §7, righe 123-131) dal 2026-08-01, K-B28, come *ingrandire persona* 1 minuto 1/giorno; nessun tetto serve più. Nella stessa PR, su richiesta del thread delle tattiche e per la card di Jfs del 19/11 (10:55 UTC): Zog'tar porta 2 pozioni di *cura ferite gravi* (DEF-4 A.2) e le beve la notte dopo il barile, quindi sale sulla breccia a 283 pf invece di 264 e con «separa e finisce» un PG muore nel 35% delle prove invece del 28% (profili_villain zogtar-breccia, 20.000 prove, misura del thread delle tattiche, non rifatta qui). Scartata la prima prova, che decideva dalla posizione prima del salto: Typst la legge dal giro di composizione precedente e il risultato non converge. Bug preesistenti trovati: `indice_analitico` mancava da `CHIAVI_NOTE` (avviso «chiave sconosciuta»), `marca_indice` metteva la voce dentro i titoli (sparivano dal titolo, e la testatina stampava `#voce-indice[...]` letterale) e dentro le stringhe. Card a Jfs nella serata: l'Echo Ledger resta (il foglio vi rimanda e contiene le conseguenze della notte); tolto l'indice dei read-aloud della cassetta in attesa della sua scelta. Rifiuti già noti rispettati: niente pagina fitta, schede intere in ogni scena. Domanda di Jfs (19/11): il ritratto di Vatore era tagliato in fondo alla pagina (serata p. 71, volume d'arco p. 194, 80 pt oltre il foglio; preesistente su main, booklet della serata p. 69). Causa: `figura` del tema è un blocco che non si spezza, collocato sotto la tabella larga della Scena 9 in float; Typst 0.15 sbaglia lo spazio che resta. Nessuna misura guardava le immagini fuori dal foglio. Test scritto prima (rosso), poi la misura `immagini_tagliate` (tetto 0, smarginatura 3 mm tollerata) e la figura che misura lo spazio rimasto e va a capo colonna: 2 → 0 sui 22 booklet. La stessa regola sposta i ritratti che finivano nel margine basso (Drappo, Giardino): +1 pagina in quattro booklet (8 → 9, 11 → 12, 40 → 41, 25 → 26). Il primo tentativo con `layout` attorno cambiava la spaziatura di 5 pt e spezzava la scheda del Treant nel fascicolo giocatori della resurrezione; quello con solo `context` lasciava Vatore tagliato. Tenuto: blocco esterno con la spaziatura di sempre, `layout` dentro. Costo: a p. 71 della serata circa 220 pt di colonna destra bianchi sotto le tabelle. Provato e scartato il float di colonna (`place(top, float: true, scope: "column")`): Typst 0.15 lo mette sotto le tabelle a tutta pagina e l'immagine esce lo stesso; dentro `layout` un float non esce dal contenitore
- **Trovato nel repo:** `plans/adr/ADR-0144-due-stampe-per-arco-e-rimandi-con-la-pagina.md` · `07_il Portale Della Forgia Eterna/homebrew/volume-arco/ARC07-VOLUME-ARCO.manifest.json` · `plans/esperimenti/booklet-arc07-2026-11-19/misura_rimandi.py`
- **Solo qui:** «LORDO» segnalato da `titoli_rovinati` alle pp. 47 e 102 del volume è una parola in maiuscolo nelle tabelle del tesoro, falso positivo della misura; PDF consegnati in /mnt/project-files/booklet-arc07-2026-11-19/

### MS-0206 · 2026-11-19 · L'ordine del booklet della serata si misura

- **Data:** 2026-11-19
- **PR:** #497
- **ADR:** ADR-0145
- **Temi:** stampa booklet serata ordine capitoli struttura guida rimandi arc07 misura_ordine
- **Origine:** riga del 2026-11-19 «ADR-0145 (proposta): l'ordine dei capitoli del booklet della serata si misura» in `plans/CHANGELOG.md`
- **Testo:** domanda di Jfs del 19/11 (12:52-12:56 UTC): l'ordine delle sezioni del booklet della serata ha senso e segue uno standard? Cercare le regole, misurare quanto sono applicate, creare strumenti con test dove mancano. Fonti lette: schema degli AP Paizo e di Red Hand of Doom (scelto da Jfs il 09/11), Alexander (*The Art of the Key*, *History of the Stat Block*), Shea (otto passi del Lazy DM), Milton (pannello di controllo), EN World (best practice per moduli facili da giocare), ADR-0013 e la ricerca K1-K14. Nessuno strumento del repo misurava l'ordine. Misura nuova `misura_ordine.py` con regole per volume in un file di ruoli; i segnalibri del PDF sono piatti, quindi il ruolo si eredita dal capitolo con il flag `capitolo`. Serata v3 (131 pp): 15 difetti, contando un blocco fuori posto come uno (2 blocchi di preparazione dopo il gioco, §0-ter con i momenti dei PG e le zone, e la cassetta con Durik; 3 riassunti dopo il dettaglio, 3 pagine di dopo-serata fra le scene, 2 doppioni, 5 righe sbagliate della guida, che era quella del booklet lungo). v4 (134 pp): 3 (Durik in coda; doppioni A.1 Skullcrusher adulto maturo GS 14 contro lo Skullcrusher Vecchio GS 17 canone della serata, e A.6). Il riordino ha rotto i numeri romani scritti a mano nei sorgenti (15 rimandi a un titolo assente): sostituiti con i nomi dei file, che il volume traduce. Bug trovati nel traduttore: i rimandi senza parte a un master diviso andavano al primo capitolo (il riferimento rapido), corretto con `principale`; «B. Tesoro» non si riconosceva come parte; il §N dopo un nome di file non passava da `capitolo_della_parte`, quindi il §10 e il §13 del barile andavano al cap. V invece del XIII. Rimandi dopo: 115 con pagina su 124, tutti giusti, 1 a un'apertura in grassetto senza titolo. Alle 13:10 UTC Jfs ha chiesto lo stesso lavoro per l'avventura completa: modo volume di `misura_ordine.py` (regola `parte`, V1 quadro del volume, V2 indice oltre due pagine, V3 parte senza gioco fra parti giocate), con le sottosezioni che ereditano dalla sezione sopra e i difetti di preparazione contati per blocco. Volume v1.2 (294 pp): 12 difetti (nessun quadro, indice di 8 pagine, ponte P5 fra duello e ritorno, 4 riassunti dopo il dettaglio). v1.3 (288 pp): 0, con il quadro dell'arco scritto dai riquadri «La serata in tre frasi», `indice_profondita: 1`, versioni veloci C.1-C.3 in testa alla loro parte, il ponte dopo il ritorno. Un rimando di `DEF-2` (riga 1118) puntava a un §7-bis di `DEF-3` che non esiste: la ghianda è nel §11 C, corretto. Limite: C.1 riassume scene di un'altra parte e la misura parte per parte non la vede. Bug trovato: una sezione chiesta per nome con `sezioni` usciva anche se avvolta in `storico` (il §12 «Domande al DM» del barile, 21 righe fuori margine in misura_stampa); ora `estrai_sezioni` la tiene dentro il blocco
- **Trovato nel repo:** `plans/adr/ADR-0145-l-ordine-del-booklet-della-serata-si-misura.md` · `scripts/misura_ordine.py` · `07_il Portale Della Forgia Eterna/homebrew/sessione-notte-e-alba/ARC07-NOTTE-E-ALBA-SERATA.manifest.json` (i ruoli, dal 2026-11-19: MS-0212)
- **Solo qui:** card a Jfs su ordine v4, doppioni e posizione di Durik; l'ordine del volume d'arco resta da discutere a parte; i segnalibri piatti del PDF sono un difetto di navigazione non corretto

### MS-0207 · 2026-11-19 · Revisione delle scelte storiche con dnd.arkalseif.info: venti card del DM

- **Data:** 2026-11-19
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** revisione storica arkalseif schede domini chierici talenti spymaster sublime-chord stormsinger card verifica-scheda
- **Origine:** riga del 2026-11-19 «revisione storica delle schede su dnd.arkalseif.info» in `plans/CHANGELOG.md`
- **Testo:** il DM ha aggiunto dnd.arkalseif.info ai domini dell'ambiente e chiesto di ricontrollare le scelte già fatte sulle schede. Fonte non OGL: nel repo solo nomi, numeri e pagine, nessun test di CI ne dipende. Dove il sito dava una risposta sola si è corretto (pagine citate, note «non verificato»); dove restava una scelta, una card alla volta con la consigliata. Venti card risolte, tutte sulla consigliata tranne Ur-Vrax (il DM ha prima scelto Legale Malvagio per errore e ha chiesto di ripresentarla, poi Neutrale Malvagio). Rifacendo gli slot sulla tabella SRD sono usciti due errori non chiesti dalle card: Salvatore aveva 4 incantesimi di 3° al giorno (l'SRD ne dà 2) e i chierici drow di Lolth del P1C non avevano lo slot di dominio al 3° e al 4°. Misura contro main 517a3e79: violazioni di `verifica_scheda` 34 → 2, e le due rimaste sono nell'archivio di ARC-06, che non si tocca.
- **Trovato nel repo:** `/mnt/project-files/revisione-arkalseif-2026-11-19/REVISIONE-SCELTE-STORICHE.md` (fuori dal repo) · `Bestiario/png/Harbek_Runaforte.md` · `Bestiario/villain/Sonjak/Sonjak.md` · `08_La Battaglia Di Hammerfist/ARC08-01-GUIDA-DM.md`
- **Solo qui:** il sito non copre il Monster Manual oltre 60 voci, il Magic Item Compendium oltre 200, né le liste di domini del FRCS per gli dei che hanno anche una pagina del Deities and Demigods: restano non verificati rakshasa Ak'chazar, death tyrant, mezzo-illithid, yochlol, Curst e Corrupted Frenzy, Hammer Specialist, Deceive Item, la Cantante Divina di Dana e il dominio Selvaggio di Yeenoghu. Le due ERRATA (ARC08 e PARTE2-3) sono archivi per `fase1.py --check` ma hanno blocchi che `verifica_scheda` misura e che le PR precedenti hanno già corretto: toccate con il blocco storico. L'archivio `_ARCHIVIO/CoronaDiAdamantio/villans.md` è stato riportato com'era. Chiuse dopo l'apertura della PR: la chierica di Lolth del P1C apre con *blocca persone* su Hella invece del *colpo infuocato* che non ha; Tempestas sale a Cantore delle tempeste 3 (GS 15) per avere il *colpo di tuono* (Frostburn p. 70), il fulmine del «Bardo del Tuono», al posto di *fulmine*, che un bardo non lancia: il DM l'ha preferito alla *lentezza* consigliata e a una bacchetta con Usare Oggetti Magici. Con il sì esplicito del DM anche su `main`: la riga di Tempestas cambia in `campaign/state.yaml` (Stormsinger 3, GS 15), `render_state.py` rigenera `state.md`, la prosa fuori dai marcatori si corregge a mano e `dm.py dossier` rigenera il DM-DOSSIER; `dm.py` non ha un comando che riscriva la riga di un PNG, e il flusso ora sta nel playbook al §4.3-bis. `state-changelog.md` resta com'era (dice ancora GS 14, ed è storia).

### MS-0208 · 2026-11-19 · Lo Skullcrusher Vecchio ha la scheda intera, e la serata non stampa l'Adulto

- **Data:** 2026-11-19
- **PR:** #499
- **ADR:** ADR-0145
- **Temi:** stampa booklet serata doppioni skullcrusher vecchio adulto scheda durik arc07
- **Origine:** riga del 2026-11-19 «Card di Jfs sulla serata di ARC-07: Durik resta in fondo come galleria dei PNG» in `plans/CHANGELOG.md`
- **Testo:** card del 19/11 dopo il merge della #497. Durik: Jfs sceglie «in fondo, come galleria PNG» (ruolo riferimento, non preparazione). Doppioni: Jfs (14:02 UTC) chiede di verificare che la scheda del Vecchio abbia tutti i dati e non rimandi all'adulto maturo, poi di togliere il doppione. Verifica: A.1-bis rimandava ad A.1 in sei punti (Ascoltare e Osservare, abilità, capacità magiche, incantesimi conosciuti, tattica, soffio impregnante, respirare sott'acqua mancante). Ricopiati i valori dove il blocco diceva «come A.1», senza numeri nuovi; due INFERRED con domanda, uno chiuso lo stesso giorno: Allerta (+2 a Ascoltare e Osservare) e i conosciuti dello stregone di 7° secondo la tabella SRD (7/5/3/2 contro i 6/4/2 di A.1, D64 aggiunge solo i due di 3°). «Cosa cambia al tavolo», che stava dentro A.1, è ora A.1-ter con i numeri del Vecchio accanto (16d4 CD 31, RI 22, morso col nome +54). A.6 non è un doppione puro (tabella delle complicazioni dello skill challenge; le schede sono in appendice come tutte per `entrambe`). Serata: 3 → 0 difetti di struttura, 132 pp
- **Trovato nel repo:** `07_il Portale Della Forgia Eterna/ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md` · `07_il Portale Della Forgia Eterna/homebrew/sessione-notte-e-alba/ARC07-NOTTE-E-ALBA-SERATA.manifest.json` (i ruoli, dal 2026-11-19: MS-0212)
- **Solo qui:** incantesimi del Vecchio decisi da Jfs alle 14:06 UTC: i conosciuti dell'Adulto più *dissolvi magie* e *lentezza* (D64); l'INFERRED è tolto. Allerta: +31 a Ascoltare e Osservare, perché i talenti del Vecchio elencano Allerta e l'SRD dà +2 (consiglio del coordinatore; Jfs può riportarlo a +29). Nessun INFERRED nuovo resta


### MS-0209 · 2026-11-19 · Le tecniche di prosa proprie del repo, messe accanto alle case

- **Data:** 2026-11-19
- **PR:** —
- **ADR:** ADR-0093
- **Temi:** prosa standard editoriale cieco corpus paizo wotc caratteristiche decisione-dm card
- **Origine:** riga del 2026-11-19 «RICERCA-PROSA-PECULIARE» in `plans/CHANGELOG.md`
- **Testo:** domanda di Jfs del 19/11: lo standard della prosa si allinea a Paizo, Wizards e alla community, e quanto se ne discosta da diventare caratteristica del repo? Criterio di Jfs: entrano solo le differenze peculiari e ovviamente migliorative. Misura su main e5339cee contro il corpus (2.335 box italiani, 118 Paizo): frasi del repo a 11-15 parole contro 16-18, -mente da 0 a 2,7‰ contro 5,9-8,3‰ (ARC-08 era a 5,8‰ il 23/10), «Che fate?» o domanda in chiusura nel 16-18% dei box contro il 2-5%; i box sono il 5,6% delle parole dei master di ARC-07. Scelte del DM sulle card: tecniche 1 (sensi) e 2 (chiusa) entrano come caratteristiche, tecnica 4 (voce per l'orecchio) prima al cieco, etichette dei pilastri tolte da tutte le stampe; tecnica 3 e ordine dei cieco A, B, C aperti.
- **Trovato nel repo:** `plans/RICERCA-PROSA-PECULIARE-2026-11.md` · `skills/rumblingstone-narrative-style/references/editorial-standards.md` §4-bis
- **Solo qui:** la checklist chiedeva ancora di togliere «la frase che spiega» dal 22/10, contro il voto; la regola 3 del §2-ter non era nel registro. Le etichette dei pilastri nel booklet della serata v4.1 erano 18 intestazioni e 24 richiami; il filtro nel renderer spetta al thread dei booklet. Gli esempi con e senza mostrati a Jfs vengono da giro2 coppie 2 e 3 e dalla riscrittura del 22/10, B14 e B16.
### MS-0210 · 2026-11-19 · Typst converge sul volume d'arco, e il controllo di convergenza vede di nuovo

- **Data:** 2026-11-19
- **PR:** #501
- **ADR:** ADR-0144
- **Temi:** stampa typst convergenza rimandi pagina volume arco abbazia misura_stampa avvisi tema scheda colonna
- **Origine:** riga del 2026-11-19 «Convergenza di typst» in `plans/CHANGELOG.md`
- **Testo:** il coordinatore mette la convergenza prima dei segnalibri: il volume d'arco di ARC-07 su main stampava 15 rimandi su 242 sbagliati di una pagina (`plans/esperimenti/booklet-arc07-2026-11-19/misura_rimandi.py`). Bisezione per varianti del tema (ognuna compilata con `typst.compile_with_warnings`): togliere il rimando muto sulla stessa pagina, la figura che va a capo, la tabella che scavalca non cambia niente (44 avvisi); la logica della scheda «entrambe» li porta a 3. Due colpevoli: la scheda su una pagina a una colonna (l'appendice A4 di DEF-4, A.1-bis, entrata con la #499) e il primo `colbreak()` deciso su `here()` prima del riquadro (l'Abbazia, indice a 30, 31, 32 a ogni giro). Restano avvisi «a measured element did not stabilize» (tabelle e schede misurate con dentro un `context`): non cambiano numeri stampati, e il gate non li conta. Il gate di `misura_stampa` cercava «did not converge» nello stderr, che col typst di PyPI è sempre vuoto: era cieco da ADR-0116. Ora `Esito.avvisi` e `typst_motore.numeri_instabili()`; prova su main: 11 numeri instabili nel volume, 0 nella serata. Senza il primo «a capo colonna» la CI della #501 ha bocciato il volume (schede spezzate 2, tetto 1): lo Skullcrusher Vecchio partiva in cima alla colonna sinistra di p. 204, accorciata dalle tabelle a tutta pagina, e finiva su tre colonne. Strumentato con `metadata <dbg>` (qui 0,07 colonne, alto 0,90): ora, in cima alla colonna di sinistra, se il riquadro supera due volte lo spazio che resta va alla pagina dopo. Volume 289 pp, una sola scheda spezzata (Terros, 26-27, come su main)
- **Trovato nel repo:** `scripts/typst/tema-rumblingstone.typ` · `scripts/typst_motore.py` · `scripts/misura_stampa.py` · `scripts/tests/test_typst_motore.py`
- **Solo qui:** il documento che oscilla nel test (`OSCILLA`) mette un salto pagina se il segno cade su una pagina pari: è il più piccolo che typst non fa convergere. Una riproduzione minima della scheda su una colonna non oscilla da sola (serve il resto del volume), perciò il cancello è la misura sui booklet veri, non un test unitario

### MS-0211 · 2026-11-19 · I segnalibri del PDF seguono l'albero dei titoli, e il volume è messo accanto alle case

- **Data:** 2026-11-19
- **PR:** #502
- **ADR:** ADR-0145
- **Temi:** stampa segnalibri annidati pdf typst heading offset paizo wizards red hand of doom burnt offerings community confronto standard editoriale
- **Origine:** riga del 2026-11-19 «ADR-0145, segnalibri annidati» in `plans/CHANGELOG.md`
- **Testo:** Jfs (14:07 UTC) vuole chiusi i limiti dichiarati della #497 in modo deterministico e con uno standard editoriale professionale; alle 14:10 chiede il confronto con Paizo, Wizards e community, e alle 14:11 che le differenze entrino solo se proprie del repo e migliorative. Il coordinatore ha messo in coda: convergenza (#501), poi segnalibri e ruoli, poi etichette dei pilastri. Typst annida un segnalibro sotto l'ultimo titolo segnalato: se il titolo di primo livello ha `bookmarked: false`, i figli salgono al primo livello. Per questo il titolo nascosto del capitolo non è un segnalibro, e lo è quello visibile (`titolo-visibile(..., segnalibro: true)`). PDF/UA-1 rifiutava il salto dal primo al terzo livello: ogni capitolo si porta al minimo dei suoi titoli (`cala`); la sentinella `prima` è None, non 0, perché `if prima and` trattava lo 0 come falso. «1. Che cosa…» dentro `[...]` diventava un elenco e perdeva il numero, quindi si protegge con «1\.». Le misure sono nella riga del changelog. Il ruolo delle sezioni nel manifest (CMOS 1.4, EPUB 3 `epub:type`) e la misura d'ordine come cancello restano per la PR dopo
- **Trovato nel repo:** `scripts/export_booklet_typst.py` · `scripts/typst/tema-rumblingstone.typ` · `scripts/tests/test_pdfua.py` · `plans/adr/ADR-0145-l-ordine-del-booklet-della-serata-si-misura.md`
- **Solo qui:** i PDF di riferimento sono quelli caricati da Jfs nel thread (/mnt/project-files/uploads/hearth/, Burnt Offerings e l'estratto di RHoD), mai nel repo. Per la community si sono guardati Ben Milton e Mike Shea: è una lettura, non una misura

### MS-0212 · 2026-11-19 · I ruoli delle sezioni passano nel manifest, e l'ordine del booklet diventa un cancello

- **Data:** 2026-11-19
- **PR:** #503
- **ADR:** ADR-0145
- **Temi:** stampa ordine ruoli manifest cancello misura_ordine misura_stampa cmos front matter back matter epub type difetti_ordine
- **Origine:** riga del 2026-11-19 «ADR-0145, i ruoli nel manifest e l'ordine come cancello» in `plans/CHANGELOG.md`
- **Testo:** Jfs (14:07 UTC) vuole chiusi in modo deterministico i limiti dichiarati; due erano «la misura d'ordine non è un cancello» e «i ruoli sono scritti a mano in file a parte». Lo standard degli editori tiene il ruolo accanto al contenuto (CMOS 1.4, EPUB 3 `epub:type`), e così si è fatto: chiave `ruolo` nei capitoli, `ruoli_sezioni` per le eccezioni. La migrazione è stata provata etichettando i PDF della #502 con i file vecchi e con i manifest: zero differenze su 128 e 398 sezioni. Il thread del volume ha accettato il nome `ruolo` e darà alla sua appendice `"ruolo": "riferimento"`. Tre regole non combaciano più con nessuna sezione (A.1 dell'Adulto, la cassetta nella serata, l'Appendice C) e restano come guardie. Il cancello statico sta in `test_misura_ordine.py`, quello sul PDF in `misura_stampa.py`
- **Trovato nel repo:** `scripts/misura_ordine.py` · `scripts/misura_stampa.py` · `scripts/schemas/booklet_manifest.schema.json` · `plans/adr/ADR-0145-l-ordine-del-booklet-della-serata-si-misura.md`
- **Solo qui:** la prova del manifest rotto apposta è in scratchpad, non nel repo: tre difetti (R0 e due pagine di R6)

### MS-0213 · 2026-11-19 · Le etichette dei pilastri escono dalle stampe, e il bug dei tag di typst torna con le liste

- **Data:** 2026-11-19
- **PR:** #504
- **ADR:** ADR-0070
- **Temi:** stampa etichette pilastri prosa filtro typst pdfua pdfa bug tag liste impaginazione
- **Origine:** riga del 2026-11-19 «Le etichette dei pilastri non si stampano» in `plans/CHANGELOG.md`
- **Testo:** Jfs ha scelto sulla card del thread della prosa di togliere le etichette dei pilastri («Read-aloud (Andor lead)», «(pilastro GoT)») da tutte le stampe, tenendole nel sorgente: servono a chi scrive e a `misura_craft`. Il filtro sta in `leggi_per_la_stampa`, quindi vale per Typst e per Homebrewery, e non tocca i master. Togliere «(Mercer lead)» da un riquadro ha accorciato di una riga la colonna e ha spostato una voce d'elenco a cavallo della pagina 102, che è una tabella a pagina piena: typst 0.15.2 rifiuta allora PDF/UA-1 con «invalid list (L) structure», e il motore ripiega sul PDF senza standard. Come si trova: applicare al `.typ` di main le righe cambiate una alla volta (qui una sola), poi provare a tenere insieme ogni lista dopo quella riga. Tenere insieme ogni voce nel tema chiude il bug ma manda 27 righe fuori margine nella serata e aggiunge da 2 a 3 pagine a volume: scartato. Si è diviso in due il capoverso «Dal round 3 si smette» di DEF-4, senza cambiare parole. Il bug può tornare con qualunque modifica che sposti le pagine
- **Trovato nel repo:** `scripts/dmcore/testo.py` · `scripts/tests/test_etichette_pilastri.py` · `07_il Portale Della Forgia Eterna/ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md`
- **Solo qui:** l'export avvisa con «non è PDF/A» ma esce verde: in CI il ripiego non ferma niente, e lo si vede solo leggendo l'avviso o ricompilando con gli standard

### MS-0214 · 2026-11-20 · Il corredo nella prosa senza grassetto non si leggeva, e sei schede passano nel recinto

- **Data:** 2026-11-20
- **PR:** —
- **ADR:** ADR-0134
- **Temi:** corredo equipaggiamento rc-001 ricchezza tabella 4-23 verifica_scheda pcg modificatori razziali bestiario
- **Origine:** riga del 2026-11-20 «le sei schede di `Bestiario/mostri/` che avevano il corredo solo nella prosa» in `plans/CHANGELOG.md`
- **Testo:** Il primo conteggio delle schede senza corredo diceva 29, ma veniva da un grep grezzo: con il lettore di `verifica_scheda.py` sono 6. Su quattro di queste la riga «Equipaggiamento» stava nella prosa delle Statistiche senza grassetto, e `_righe_dell_equipaggiamento` non la legge: il loro valore non era mai stato controllato contro la Tabella 4-23. Messe nel recinto, quattro risultano sopra il tetto. Il DM ha scelto sulle card una per una: orog e duergar tengono il corredo e lo dichiarano; lo Spezzamente perde la fascia +4 e tutte le CD di ammaliamento scendono di 2; per la Furia è stato il DM a proporre i guanti dell'orco +2 al posto della cintura +4, che costano 12.000 mo in meno e un punto di attacco e danni. L'hobgoblin regular 4 ha mostrato un difetto diverso: il .pcg salva le caratteristiche prima dei modificatori razziali, e `genera_attributi.py` le copia così. La scheda esce dalla marca del generatore, come Karruk nel 2026-09.
- **Trovato nel repo:** `Bestiario/mostri/furia-della-mano-cr10.md` · `Bestiario/mostri/spezzamente-kulkor-zhul-cr12.md` · `Bestiario/mostri/hobgoblin-regular-warrior4-cr3.md` · `scripts/genera_attributi.py`
- **Solo qui:** il difetto del .pcg può toccare altre schede «solo .pcg» (orco regular 4, Karkilan, koth, doom-hand); non è verificato ed è del thread delle regole
### MS-0215 · 2026-11-20 · L'orco regular senza la razza, Karkilan e l'orco berserk con l'ira dentro i numeri base

- **Data:** 2026-11-20
- **PR:** —
- **ADR:** ADR-0118
- **Temi:** pcgen pcg razza ira barbaro karkilan orco berserk card verifica-scheda
- **Origine:** riga del 2026-11-20 «Caratteristiche dal .pcg: l'ira dentro i numeri» in `plans/CHANGELOG.md`
- **Testo:** il thread del volume ha trovato che il .pcg di PCGen salva le caratteristiche prima dei modificatori di razza. Su 13 schede del Bestiario che citano un .pcg, il difetto della razza tocca l'hobgoblin regular 4 (corretto nella #505) e l'orco regular 4. Il confronto ha trovato un secondo difetto: gli export di Karkilan e dell'orco berserk 2 erano salvati in ira, e l'orco aggiungeva l'ira una seconda volta nella sua riga. Il DM ha scelto i numeri base fuori ira con l'ira nella sua riga, e la razza per l'orco regular (For 18, falchion +9).
- **Trovato nel repo:** `Bestiario/villain/minotauro-karkilan-cr5.md` · `Bestiario/mostri/orco-berserk-barbaro2-cr2.md` · `08_La Battaglia Di Hammerfist/ARC08-DEF-2-TRE-GIORNI-DI-SANGUE.md` · `Bestiario/mostri/orco-regular-warrior4-cr3.md`
- **Solo qui:** `verifica_scheda.py` non lo vede: non conosce la razza né sa se un export è in ira; il controllo è `/mnt/project-files/revisione-arkalseif-2026-11-19/pcgcheck.py`, fuori dal repo. Il controllo della lotta legge come lotta base anche una «Lotta» scritta dentro la riga Ira: per questo la lotta in ira sta solo nella riga delle Statistiche.

### MS-0216 · 2026-11-21 · Tordek è Monaco anche sulla carta, e dominare persone non è permanente

- **Data:** 2026-11-21
- **PR:** —
- **ADR:** —
- **Temi:** regole pg tordek monaco barbaro trascrizione srd incantesimi dominare persone confusione durata mantello resistenza inferred skill
- **Origine:** riga del 2026-11-21 «Due incoerenze trovate dal thread dei draghi» in `plans/CHANGELOG.md`
- **Testo:** La trascrizione della foto della scheda di carta del 2026-11-05 dava a Tordek Guerriero 4 / Barbaro 9, mentre `campaign/state.yaml` dice Fighter 4 / Monk 9; il DM ha confermato il Monaco. I numeri della carta lo dicono da soli: con il Monaco i tiri salvezza fanno Temp 13, Rifl 10, Vol 11, e la carta ne ha uno in più su tutti e tre, il *mantello della resistenza +1* della scheda PCGen al 12° livello; con il Barbaro Riflessi e Volontà sarebbero 7 e 8. L'«armatura +1» della carta è marcata INFERRED: forse è l'amuleto dell'armatura naturale +1 della scheda PCGen, perché il contatto 21 torna solo se Tordek non porta armatura. Nella skill dnd-35-srd *dominare persone* diceva «permanent until dispelled», ma l'SRD dà 1 giorno per livello: chi usava la skill per un villain che domina un PNG avrebbe tenuto il controllo per sempre. Nella stessa sezione *confusione* colpiva 1 creatura per livello, senza durata; l'SRD dice un'esplosione di 4,5 m di raggio per 1 round per livello. Il regolista ha controllato le due righe sul testo SRD, perché d20srd.org risponde 403 dal proxy
- **Trovato nel repo:** `plans/esperimenti/p16-inferred-2026-11-04/SCHEDE-PG-CARTA.md` · `skills/dnd-35-srd/references/spells.md`
- **Solo qui:** il mantello non è scritto sulla carta: sta solo nella scheda PCGen in PDF. Il custode del canone ha trovato altre tracce del Tordek barbaro o di un altro livello, fuori da questo lavoro e ancora aperte: il Torneo dell'arco 09 lo dà Monk 13 (`Arco-Post-Hammerfist-P2B-Torneo-STATBLOCCHI-COMPLETO.md` r.12-30, `Arco-Post-Hammerfist-P2B-Torneo-Tordek-PARTE1-Round1.md` r.10 e 23); `ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md` r.3247 lo manda in ira; il 77% di `wyrmlord-karruk-cr13.md` r.38 viene da `duelli_arc09.py` r.167, che simula Tordek in ira, come gli altri simulatori di `plans/esperimenti/` che gli danno l'ira; MS-0142 scrive «+23 in ira»; i due file `OTTO-PORTE` dell'arco 09 legano le porte 3 e 4 dell'Orbe a Monaco 10 e 12

### MS-0217 · 2026-11-20 · I rimandi tecnici escono dai booklet di ARC-07

- **Data:** 2026-11-20
- **PR:** #511
- **ADR:** —
- **Temi:** stampa booklet serata rimandi tecnici marcatori di lavoro adr pdf tavolo
- **Origine:** riga del 2026-11-20 «Via i rimandi tecnici dai booklet di ARC-07» in `plans/CHANGELOG.md`
- **Testo:** Jfs ha chiesto il booklet della serata del 20/11 pronto da usare, poi (14:37 UTC) di togliere i rimandi tecnici. Il PDF è stato composto da main più le bozze #505-#509 e messo in /mnt/project-files/serata-2026-11-20/; questa PR porta nei sorgenti le stesse correzioni. Una copia generata da `componenti.py --includi` va corretta nella sua fonte (qui la scheda di Balvar), altrimenti il riallineamento rimette il testo vecchio. «#4» resta, perché il booklet stesso dice che è il capitolo VII
- **Trovato nel repo:** `Bestiario/villain/balvar-fuocospento-cr13.md` · `07_il Portale Della Forgia Eterna/PortaleForgia-P5-B4-CARRYOVER-Forgia-Ricorda.md`
- **Solo qui:** la ricerca dei marcatori era una regex in scratchpad, non un cancello del repo

### MS-0218 · 2026-11-21 · Il corredo dei cinque draghi esce dal tesoro triplo, e i gesti contano più dei bonus

- **Data:** 2026-11-21
- **PR:** #513
- **ADR:** —
- **Temi:** draghi corredo tesoro fauci tyrgarun ozyrrandion regiarix vaereth pergamene tattiche simulatore inferred card
- **Origine:** riga del 2026-11-21 «Corredo dei draghi» in `plans/CHANGELOG.md`
- **Testo:** Jfs ha scelto sulle card del 21/11 il corredo dei cinque draghi della campagna: Fauci «A · Signore dell'assedio», Tyrgarun «A · Tempesta e ferro», Ozyrrandion «B · Il tentatore armato» (la consigliata era la A, 28.975 mo), Regiarix «A» con *lettura del magico* al posto di *resistenza*, il drago rosso di Vaereth «A». Il corredo esce dal tesoro triplo dell'SRD (tesoro standard della Guida del DM 3.5 per GS, per tre), quindi il GS non cambia. L'inventario ha mostrato che Regiarix e il drago di Vaereth non avevano gli incantesimi conosciuti: erano schede incomplete prima che sotto-equipaggiate. La misura che ha orientato le proposte: un corredo solo difensivo su Fauci (CA +2/+4, TS +2/+3) sposta gli esiti del simulatore di 1-3 punti, e Fauci fugge nel 66-94% degli scontri in ogni versione; il corredo scelto è quindi fatto di pergamene da usare in scena, scritte round per round nella tattica. Su Tyrgarun anello +3 e mantello +3 in Fase 4 danno ucciso nel 21-40% (prima 23-45%) e almeno un PG morto +0-1 punti. Catena: regolista (cinque passate, una per drago), custode del canone (1 rosso e 13 gialli, corretti tranne l'ERRATA di ARC-08, che è archivio), autore del master, lettore a freddo (3 rossi e 8 gialli), autore del master (tattiche round per round, marca dei pregen in A.5), autore dei documenti. Card aperte, scritte come INFERRED con la consigliata: (a) Fauci conosce *lettura del magico*; (b) il corredo di Fauci vale anche coi pregen; (c) *dominare persone* di Ozyrrandion su Artemis (32%) o Tordek (4%); (d) il drago di Vaereth cambia *ritirata rapida* con *raggio di indebolimento*; (e) per il freddo prima la vulnerabilità, poi la resistenza; (f) i reduci di Hammerfist raccontano che Artemis vede l'invisibile; (g) i round delle pergamene di Fauci in Sessione 4 (1-3 e 15-17). Il 21/11 fra le 06:04 e le 06:20 UTC Jfs ha chiuso tutte e sette le card sulla consigliata: le marche sono diventate CANONE, e il drago di Vaereth ha *raggio di indebolimento* al posto di *ritirata rapida*
- **Trovato nel repo:** `Bestiario/villain/Fauci_di_Palude.md` · `Bestiario/villain/Tyrgarun/tyrgarun-blue-very-old-cr19.md` · `Bestiario/villain/ozyrrandion-drago-verde-cr14.md` · `08_La Battaglia Di Hammerfist/ARC08-02-SCHEDE-PERSONAGGI-REGOLAMENTO.md` · `plans/esperimenti/tattiche-draghi-2026-11-15/LEGGIMI.md`
- **Fuori dal repo:** `/mnt/project-files/draghi-corredo-2026-11-21/INVENTARIO-E-PROPOSTE.md` · `/mnt/project-files/draghi-corredo-2026-11-21/misura_fauci.py` · `/mnt/project-files/draghi-corredo-2026-11-21/misura_tyr.py`
- **Solo qui:** questioni aperte fuori da questa PR: `campaign/state.md` r.220 dice ancora «flees under 50 hp» per Fauci (canone 112, si corregge sul ramo di gruppo, ADR-0007); `ERRATA-ARC08-35-Verification.md` r.61 dà CA 29 (archivio, non si tocca); GS 18 o 19 di Tyrgarun (il blocco dice 19 dal 2026-11-14, il Boost log e il benchmark lo tengono a 18); «draghi rossi» al plurale nei file del Torneo; Tordek Monaco 9 (`state.md` r.94) o Barbaro 9 (carta INFERRED); il simulatore non ha i numeri nuovi (i profili sono del 15/11 e non modellano pergamene né pozioni); il corredo di Skullcrusher arriva con la PR del thread del booklet di ARC-07. Il numero MS-0214 è anche quello delle bozze #505-#509: chi entra dopo rinumera
### MS-0219 · 2026-11-21 · Skullcrusher arriva al duello con i suoi oggetti, e la runa del martello di Balvar

- **Data:** 2026-11-21
- **PR:** —
- **ADR:** —
- **Temi:** skullcrusher drago nero vecchio incantesimi conosciuti stregone oggetti tesoro anello mantello bacchetta paura pergamene dominare suggestione immagine speculare gittate eldritch spear runa zeth balvar martello boost
- **Origine:** riga del 2026-11-21 «Skullcrusher Vecchio come al duello del 20/11» in `plans/CHANGELOG.md`
- **Testo:** Durante la serata del 20/11 Jfs ha chiesto perché il drago non usasse incantesimi di paura e di dominio. La scheda dava al Vecchio i conosciuti 6/4/2/2 contro i 7/5/3/2 dello stregone di 7° dell'SRD; le card del 21/11 hanno riempito i posti con *messaggio*, *causare paura* e *spaventare*, e hanno dato al drago anello +3, mantello +3, bacchetta di *paura* e tre pergamene (circa 51.900 mo del tesoro triplo da 108.000), *immagine speculare* al corno e passate oltre i 18 m. Con l'anello il contatto sale a 13 e Tordek (+21) lo colpisce solo col 20 naturale; Jfs ha scelto di tenerlo. Il PDF della serata diceva 18 m per la deflagrazione di Artemis: con *Eldritch Spear* sono 75 m, e il colpo a 72 m giocato al tavolo era legale. Al tavolo Zeth ha ricambiato il martello di Balvar con una runa +2 al colpire contro i draghi, regola della casa
- **Trovato nel repo:** `07_il Portale Della Forgia Eterna/ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md` · `07_il Portale Della Forgia Eterna/PortaleForgia-P1-REVISED-Corretta.md`
- **Solo qui:** il duello simulato con questi numeri dura circa 10 round e il drago muore nel 3-11% delle prove, contro i 3 round stimati da Jfs: la simulazione sottostima la mischia e non conta Durik né le evocazioni. Le varianti stanno solo nello scratchpad del thread. Il 21/11 Jfs ha sciolto le due domande: la runa del martello vale per un colpo solo, come il potere contro i draghi dei Bracieri; delle due rune di acido comprate nella sessione 4 se n'è attivata una, su Durik, alla vista del drago, e Hella si è lanciata *protezione dall'energia* (acido). L'INFERRED sulla durata stampava nel volume d'arco e teneva rosso il cricchetto delle note di lavoro (tetto 0): diventato canone, il cricchetto torna verde senza toccare il tetto

### MS-0220 · 2026-11-20 · Le piante stampano le chiavi d'area del testo, e un «;» nella descrizione non è una chiave

- **Data:** 2026-11-20
- **PR:** #506
- **ADR:** ADR-0122
- **Temi:** stampa mappe chiavi area zone pianta booklet volume standard s2
- **Origine:** riga del 2026-11-20 «ADR-0122, S2: le chiavi d'area» in `plans/CHANGELOG.md`
- **Testo:** S2 dello standard del volume chiede che i codici d'area dei titoli del testo stiano anche sulla mappa. Nel booklet della serata non ce n'era nessuno (0/0): le zone delle piante avevano lettere minuscole («a», «b»), che nessun titolo usa. La chiave entra come ultima parte di `@zone`. Nell'anteprima del 19/11 la chiave era «la terza parte», e così sedici SVG di Hammerfist, del Giardino e del Drappo cambiavano lettera: le loro descrizioni contengono già un «;» (per esempio «+4 CA; riparo per Nascondersi»). Lo ha trovato `validate_maps.py`, che confronta ogni SVG col suo master. Ora la chiave vale solo se ha la forma `[A-Z]{1,2}\d{1,2}`. Per far misurare le chiavi serve un `<!-- nuova-pagina -->` prima di ogni pianta, altrimenti i titoli finiscono sulla pagina della mappa, che S2 esclude. La pianta del duello, M7-B, non ha zone e non ha preso chiavi.
- **Trovato nel repo:** `scripts/render_map_svg.py` · `scripts/tests/test_chiavi_area.py` · `07_il Portale Della Forgia Eterna/homebrew/sessione-notte-e-alba/02-CHI-CE-STANOTTE.md`
- **Solo qui:** il testo delle voci C1-C6 e H1 è un montaggio nuovo di frasi già nel repo e aspetta la lettura del DM sulla PR; i codici stanno nel JSON delle due piante (chiave `codice` degli oggetti, letta da `compile_map_json.py`), perché i master M7-C e M7-H sono generati: la prima spinta li aveva scritti a mano nel master e `test_master_generati` l'ha bocciata
### MS-0221 · 2026-11-20 · Le skill di prosa si caricano per vincolo: hook, dodici agenti e cricchetto

- **Data:** 2026-11-20
- **PR:** #510
- **ADR:** ADR-0146
- **Temi:** skill prosa narrative-style hook pretooluse agenti sottoagenti cricchetto ci mqm claude-code thread decisione-dm misura
- **Origine:** riga del 2026-11-20 «ADR-0146 (proposta), le skill di prosa si caricano per vincolo» in `plans/CHANGELOG.md`
- **Testo:** Jfs vedeva i thread «perdere pezzi» e non usare le skill di stile. Baseline del 20/11 su cinque thread (dossier ARC-09, Skullcrusher, Eroi di Hammerfist, carte del Drappo, booklet ARC-07), lette con `list_events` del server claude-code-remote: 9 pagine, 188 chiamate, zero invocazioni di skill, zero letture di `skills/`. Taratura sullo storico: 2.944 modifiche a file di gioco negli ultimi 400 commit, 184 aggiungono un box, 16 toccano prosa pura. Card del cancello CI: Jfs sceglie il cricchetto bloccante e supera «niente cancelli di prosa nuovi» («la misura da sola non obbliga all'utilizzo»). Card degli agenti: «mettili tutti e tre», dieci agenti in tre classi; poi Jfs chiede un agente per il motore del DM (dm.py, dmcore, integrazioni) con TDD e piccoli passi, e diventano undici (`integratore-dm`); Jfs corregge anche «solo stdlib»: le librerie già nel repo sono standard e si usano liberamente; per un problema nuovo si adotta la libreria standard di fatto della comunità, che entra per i canali di ADR-0099 (unstable, testing per 14 giorni e 10 run su main, stable). Card del 20/11: un agente `piattaforma` a parte (canali, versioni fissate, promozioni, rilasci, roadmap), e sono dodici. Jfs chiede poi di vincolare il coordinatore agli agenti con gli hook: il coordinatore gira fuori dal repo, quindi il vincolo va nei thread, con `instradamento_agenti.py` (UserPromptSubmit suggerisce agente e catena riusando i trigger delle skill, Stop registra se sono stati chiamati). Misura sulle 33 frasi vere con skill attesa di `plans/instradamento/casi.json`: primo agente giusto 23, nessuno 4, sbagliato 6; per questo suggerisce e non blocca. Poi Jfs chiede un blocco tecnico: il coordinatore scrive «Catena: …» nelle istruzioni, e un PreToolUse su git push, gh pr create|ready e la PR via MCP esce 2 se mancano le chiamate Agent di quegli agenti o di autore-documenti; deroga con `--deroga "motivo"` registrata. Senza catena scritta niente blocco; Stop non blocca. Sui 144 comandi Bash del thread il riconoscimento del push prende gli 8 push veri e 1 heredoc che lo cita. `autore-documenti` aggiorna la documentazione dal diff e dai resoconti, che chiudono tutti con «Documentazione da aggiornare:». Un sottoagente non avvia altri agenti: la catena resta al thread principale. Una skill indice è stata scartata perché va invocata, ed è il passo che salta: l'albero di decisione sta in una riga del CLAUDE.md dei thread (il test ne tiene la lunghezza a 10 righe). Claude Code 2.1.329: il campo `skills:` degli agenti precarica le skill; l'hook riceve `agent_id` e `agent_type` dentro un sottoagente, e la trascrizione del sottoagente sta in `<sessione>/subagents/agent-<id>.jsonl`
- **Trovato nel repo:** `scripts/vincolo_skill.py` · `scripts/cricchetto_prosa.py` · `.claude/agents/` · `scripts/tests/test_vincolo_skill.py` · `scripts/tests/test_agenti.py` · `scripts/tests/test_cricchetto_prosa.py` · `plans/adr/ADR-0146-le-skill-di-prosa-si-caricano-per-vincolo.md`
- **Solo qui:** il campione è delle pagine più recenti di ogni thread, non delle trascrizioni intere (una pagina sono 100 eventi, circa 30 dell'assistente). Le scritture da Bash (`sed -i`, heredoc) non passano dall'hook. La norma «il box che promette» del thread del volume (`misura_craft --apertura`, #508) entrerà nel cricchetto solo quando sarà fra le norme di `punteggio_mqm`. Da misurare dopo una settimana: `vincolo_skill.py --riepilogo` nei thread

### MS-0222 · 2026-11-25 · Sei controlli salgono a stable, e il passo pytest è quadruplicato senza un perché

- **Data:** 2026-11-25
- **PR:** #516
- **ADR:** ADR-0099 · ADR-0109 · ADR-0114 · ADR-0118 · ADR-0119 · ADR-0120
- **Temi:** piattaforma canali testing stable promozione pytest xdist cancello numeri pf1e d-eufonica schede marche ci tempi decisione-dm misura
- **Origine:** riga del 2026-11-25 «P4 e P7, promozioni da testing a stable» in `plans/CHANGELOG.md`
- **Testo:** le promozioni previste per il 22-24/11 non erano partite: nessuno aveva misurato, e tre delle sei (conti PF1e, *d* eufonica, scheda) chiedevano codice oltre a `ci.yml`. Misura del 25/11 su `main` a 14085a37, letta dai log perché un passo con `continue-on-error` risulta `success` nell'API: xdist 168 run su 168 con le stesse prove del job principale; cancello dei numeri 146 run senza rossi e 3 rossi su 384 run di PR; conti PF1e 0 avvisi in 145 run; *d* eufonica 141 run senza rossi; scheda delle skill 0 avvisi in 168 run; marche, che girano solo sulle PR, 3 rossi su 510 run, tutti marche senza domanda e base. Card del DM del 25/11, «Promuovo a stable i sei controlli in prova scaduti il 22-24/11?»: Jfs sceglie «Tutti e sei, con il codice» alle 08:02 UTC. Uno dei tre rossi del cancello dei numeri è un falso allarme del lettore: nell'hobgoblin bladebearer ha preso il +1 di «doppia ascia orchesca +1» negli `attributi` per il bonus d'attacco («attacco +1, atteso +10»), e il ramo lo ha aggirato riscrivendo il dato (0a6c4281) invece di correggere il lettore. Promuovere i conti PF1e solo nel dato faceva 31 rossi su 14 prove, perché lo scarto diceva il conto solo come chiave `prova`: ora porta sempre `conto`. Con `-n auto` `test_componenti` vedeva sparire a metà lettura un file temporaneo che `test_ciclo_prosa` scrive in radice: `test_ciclo_prosa`, `test_booklets` e `test_componenti` vanno in serie. Suite locale dopo il cambio: 3.456 passate, 18 saltate, 0 fallite
- **Trovato nel repo:** `plans/esperimenti/promozioni-2026-11-25/MISURE.md` · `.github/workflows/ci.yml` · `scripts/tests/conftest.py` · `scripts/conformita_statblocchi.py` · `sistemi/pf1e/dati/conformita.toml` · `plans/PIANO-PIATTAFORMA-DI-SVILUPPO.md` §4 e §5 (D8)
- **Solo qui:** il passo pytest del job principale su `main` è passato da 258 a 1.127 s di mediana in 13 giorni (8-21/11) mentre le prove crescevano del 38%; tempi bimodali attorno a 860 e 1.370 s con le stesse prove. xdist lo riporta a 761 s sul run della #516 (stima di 477 s smentita: job «Validate» 1.108 s contro 1.442) ma non spiega la crescita: la causa resta da misurare con P2. Il lettore del cancello dei numeri confonde ancora il bonus dell'arma nel nome con il bonus d'attacco: nessuna prova lo copre. Su `main` non c'è stato nessun push dopo il 21/11, quindi i 14 giorni sono 12 giorni con almeno un run. #508 e #512 sono in conflitto con `main` e vanno rimisurate dopo il rebase. Numero MS-0222, il primo libero su `main`: lo usa anche la #507 aperta, e chi entra dopo rinumera. Il rilascio 1.1.0 aspettava queste promozioni (MS-0171)

### MS-0223 · 2026-11-25 · I thread ignorano la cartella di partenza: la configurazione Claude va a livello utente

- **Data:** 2026-11-25
- **PR:** #518
- **ADR:** ADR-0146 · ADR-0140
- **Temi:** claude-code thread configurazione settings hook plugin skill mcp rumblingstone-tools claude-progetto livello-utente piattaforma misura
- **Origine:** riga del 2026-11-25 «ADR-0146, correzione: la configurazione Claude arriva anche a livello utente» in `plans/CHANGELOG.md`
- **Testo:** dal 22/11 circa i thread del progetto partono in `/home/user` e ignorano il `/home/user/.claude/settings.json` scritto da `claude-progetto.sh` (ADR-0140). Prova: nei log diagnostici di Claude Code le sessioni del 20-21/11 lanciavano 2 hook SessionStart, dal 23/11 uno solo, quello della piattaforma; `.claude/.skills-sync-status` fermo al 20/11. Effetto, visto nel primo thread partito dopo il merge della #510 («Rendere epico il passaggio da ARC-07 ad ARC-08»): niente hook di ADR-0146 (instradamento, cancello del push, vincolo della prosa), nessuna skill `rumblingstone-*` nell'elenco, server `rumblingstone-tools` assente, tutti i circa 35 plugin dell'account accesi (finance, small-business, marketing…). Gli agenti arrivavano, perché `.claude/agents` è una cartella collegata. Correzione: `claude-progetto.sh` scrive anche `~/.claude/settings.json` (hook a percorso assoluto, `enabledPlugins`, regole `Read` ancorate rese assolute con `//`), la sola voce `rumblingstone-tools` in `~/.claude.json`, e costruisce le skill in `~/.claude/skills` prima che parta la sessione (8 secondi); un `~/.claude/settings.json` non elencato in `~/.claude/.generato-da-rumblingstone` non si tocca. In `.claude/settings.json` spenti cinque plugin arrivati sull'account dopo la scelta del 19/11 (restano accesi solo quelli usati nello storico): `superpowers`, il cui hook SessionStart imponeva di invocare le sue skill generiche «anche all'1% di probabilità», in concorrenza con l'instradamento del repo; `agentic-council`, 38 agenti in concorrenza con i 12 del repo; `ai-mentor`, `frontend-design`, `skill-creator`. Prova: sessione Claude Code nuova lanciata in `/home/user` nel container; con la configurazione utente scattano l'hook di instradamento (UserPromptSubmit) e il PreToolUse su Bash, `rumblingstone-tools` è connesso, le skill del repo ci sono, i plugin accesi sono esattamente i 12 voluti; senza (file spostato) nessun hook del repo e 39 plugin. `test_claude_progetto.py` 9 verdi, tre nuovi
- **Trovato nel repo:** `scripts/claude-progetto.sh` · `scripts/tests/test_claude_progetto.py` · `.claude/settings.json` · `plans/adr/ADR-0146-le-skill-di-prosa-si-caricano-per-vincolo.md` (correzione del 25/11) · `plans/adr/ADR-0140-la-configurazione-claude-del-repo-arriva-anche-nei-thread.md` (nota del 25/11) · `docs/how-to/GUIDA-CONFIGURAZIONE-CLAUDE.md` §1
- **Solo qui:** un plugin che l'account aggiunge in futuro si accende da solo finché qualcuno non lo mette in `enabledPlugins`. I container già partiti devono rilanciare `claude-progetto.sh`. La causa del cambio della piattaforma non è nota, solo l'effetto. La prova è su una sessione headless nello stesso container, non ancora su un thread vero. Numero MS-0223, il primo libero su `main` a e552c899: chi entra dopo con lo stesso numero rinumera


### MS-0224 · 2026-11-20 · L'appendice della regione diventa un gazetteer d'AP fatto solo col canone del repo

- **Data:** 2026-11-20
- **PR:** #507
- **ADR:** ADR-0122
- **Temi:** stampa appendice regione gazetteer hammerfist 372 booklet volume standard s4 lore canone
- **Origine:** riga del 2026-11-20 «ADR-0122, S4: l'appendice della regione» in `plans/CHANGELOG.md`
- **Testo:** Nell'anteprima del 19/11 l'appendice era una pagina sola, ripresa da DEF-4 §2. Jfs l'ha trovata striminzita e ha chiesto le stesse informazioni che danno le appendici di regione degli AP Paizo e Wizards, ma prese dal repo e non dai loro libri. Lo schema seguito è quello delle appendici degli AP: la regione in breve, la storia, la geografia, i luoghi, chi la abita, le fazioni, i PNG, le voci. In più c'è una tabella che hanno solo i viaggi nel tempo: che cosa del 372 resta nel 1372. Due scelte. Le voci sono frasi che i PNG del master dicono davvero, e non circolano le cose che sa solo il DM (la Catena, Vatore, Zeth): le voci false di un AP sarebbero state contenuto nuovo. Le date in DR sono contate all'indietro dal 372 e portano il segno ≈. Con il tema di stampa le tabelle vanno in testa alla pagina, con il titolo della sezione per didascalia; senza una riga di testo, i titoli delle sezioni restavano da soli in fondo alla colonna, quindi ogni sezione ha una frase d'apertura. Con i segnalibri annidati della #502 i `##` dell'appendice non diventano capitoli, e S4 resta giusta. Poi Jfs ha chiesto anche una mappa della regione, le lore e gli agganci. La mappa M7-R è uno schema generato da `render_schemi.py`, come M7-A, perché il repo non ha una mappa della valle del 372: le quote vengono dalle piante, le direzioni che le piante non danno (valichi a nord, orda da sud) non sono disegnate: la proposta sta nell'apparato. Il test completo ha poi trovato due cose. Le marche INFERRED in stampa rompevano il cricchetto delle note di lavoro (tetto 1 per la serata): abitanti, popoli, allineamento, conto dei difensori e pendio sono usciti dalla stampa e stanno come proposte nell'apparato. E `misura_standard_tavolo` contava anche l'apparato, che l'esportatore toglie: ora toglie apparato e storico prima di contare, con un test che fallisce senza la correzione. Gli agganci partono tutti da un fatto già scritto nel master; nessuno introduce un PNG nuovo. Al terzo giro Jfs ha chiesto meno tabelle e più profondità sui personaggi, confrontando con le appendici pubblicate. La misura sul PDF di *Burnt Offerings* (pp. 58-71) dice che il gazetteer di Sandpoint è quasi tutto prosa: 50 voci di luogo da 171 parole in media, 45 PNG presentati nel testo con razza e classe fra parentesi, tabelle solo nel blocco d'insediamento. L'appendice era al 69% di parole in tabella; ora è al 16%, con 14 PNG in prosa (114 parole in media) e gli agganci dentro le voci. Restano tabelle dove servono a tirare o a confrontare: in breve, mercato, voci 1d8, ieri e domani, i sensi. Poi i due ciechi del 20/11 sull'apertura e sulla storia. Jfs ha trovato la storia «un racconto puntuale» e ha chiesto di prendere a metro le voci di regione del manuale dei Forgotten Realms: la storia ora va a epoche datate, ognuna con una svolta, e l'apertura parte dai sensi di chi arriva, le forge sotto i piedi prima delle mura. Il secondo giro ha vinto tutte e due le coppie. Jfs ha anche chiesto di non nominare mai i PG del tavolo, perché un modulo così non lo gioca un altro gruppo: undici nomi sono diventati «gli eroi» o l'oggetto che lega l'aggancio.
- **Trovato nel repo:** `07_il Portale Della Forgia Eterna/homebrew/sessione-notte-e-alba/98-APPENDICE-TERRE-DI-HAMMERFIST.md` · `scripts/render_schemi.py` · `07_il Portale Della Forgia Eterna/ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md`
- **Solo qui:** sulle sei proposte INFERRED del 20/11 il DM ha deciso su card: entrano i difensori (800 + 200), i nani dello scudo, legale buono e il pendio del 1372; restano fuori gli abitanti (circa duemila) e i valichi a nord; le percentuali per razza (nani dello scudo 99%, altri 1%) sono una stima che il DM ha approvato su card. Il 21/11 il DM ha letto l'appendice intera e ha deciso su dieci card, una per sezione, scegliendo sempre la soluzione consigliata. Prima delle card il custode del canone e il lettore a freddo (ADR-0146) avevano trovato quattro errori di canone: il pendio riferito al tratto sbagliato (anche nella legenda M7-R), Grask dentro la tenda, il Rubino «solo alla vittoria», l'orda uguale alla Mano Rossa. Avevano trovato anche fazioni e reliquie che ripetevano «Chi conta». Dopo la riscrittura, un secondo giro dei due verificatori ha corretto altri nove punti di canone. Ogni fatto ora sta in una sezione sola: le reliquie in «stirpi e reliquie», le eco del 1372 in «Ieri e domani». Le dicerie segnano ciò che è vero e ciò che è vero a metà. Parole delle dieci sezioni: da 4.090 a 3.900. Dalle righe «Documentazione da aggiornare» dei verificatori: M7-R dichiarata nell'Appendice D di DEF-4. Il lettore a freddo e il registro delle norme ora dicono che `misura_craft` non accetta un file e che `misura_craft` e `punteggio_mqm` saltano in silenzio `homebrew/`, con lo snippet che misura un file a mano. Restano aperti il nome PF1e della qualità «devota» e le eco della sezione 2, che il DM ha chiesto di non toccare; S4 riconosce ancora l'appendice dal titolo e non dal `ruolo: riferimento` Il 25/11, su card, il DM ha deciso che Frostcleaver e Aegis Fang sono due asce distinte: la scheda `Bestiario/png/re-thorek-i-cr16.md` la diceva «antenata» di Aegis Fang, contro DEF-2 e l'appendice, ed è stata corretta. Codex, sulla testa f7e84528, ha visto nel booklet della resurrezione una voce d'elenco spezzata in «. È una regola…»: una marca `[CANONE …]` che apre la riga e chiude la frase, tolta, lasciava il punto a colonna 0. Il difetto c'era già su main (#514) e in altri cinque booklet e nel volume d'arco, dove a volte si perdeva anche testo; `togli_storico` ora riporta il segno in coda alla riga di prima (`_MARCA_A_CAPO`: 81 casi nel repo, letti a mano, tutti frasi chiuse dalla marca; la riga di prima vuota o già chiusa da un segno resta esclusa), con un test che con il codice di prima fallisce.
### MS-0225 · 2026-11-25 · `.claudeignore` copre anche le cartelle `rendered-*` dei temi delle mappe

- **Data:** 2026-11-25
- **PR:** —
- **ADR:** ADR-0142
- **Temi:** claude-code claudeignore permissions deny contesto grep mappe rendered svg misura decisione-dm thread
- **Origine:** riga del 2026-11-25 «ADR-0142, aggiunta: la voce `**/rendered-*/` in `.claudeignore`» in `plans/CHANGELOG.md`
- **Testo:** thread «Ottimizzare il .claudeignore del repo», ripresa della sessione del 02/10; Jfs ha scelto su card il 25/11 «Sì, PR piccola dopo la #518». La voce `**/rendered/` era nata prima delle cartelle dei temi (`CARTELLA_TEMA` in `scripts/render_map_svg.py`): `rendered-pianta/`, `rendered-stampa-pianta/`, `rendered-texture/` restavano leggibili, 255 SVG generati, 66,7 MB su 140,6 MB di testo tracciato. Aggiunta `**/rendered-*/` con due righe di commento; `claudeignore_deny.py` rigenera `.claude/settings.json`: 70 → 71 regole `Read`, sedici voci leggibili. File tracciati coperti 881 → 1.136. Misura con `rg -n -M 500 --ignore-file .claudeignore TERMINE .`, byte e file trovati, `main` → ramo: Skullcrusher 232.067 → 231.230 byte, 350 → 347 file; Thorik 980.848 → 972.570, 696 → 676; Hammerfist 1.367.804 → 1.357.446, 898 → 867; Aegis Fang 344.278 → 342.339, 442 → 436; Belkram 99.479 → 96.829, 115 → 108. Verifiche: `claudeignore_deny.py --check` esce 0; `test_claudeignore_deny.py` 8 verdi, `test_claude_progetto.py` 9, `test_regole_claude.py` e `test_vincolo_skill.py` 26; `claude-progetto.sh` prefissa solo le regole `Read(/…`, quindi la nuova resta com'è; nessuna istruzione dell'agente cartografo o di `rumblingstone-mapmaking` chiede di aprire con Read un SVG di `rendered-*`; nessun canale ADR-0099 serve
- **Trovato nel repo:** `.claudeignore` · `.claude/settings.json` · `plans/adr/ADR-0142-claudeignore-diventa-regole-deny.md` (aggiunta del 25/11)
- **Solo qui:** il guadagno è piccolo (byte da −0,4% a −2,7%, file da −0,9% a −6,1%) e il contesto iniziale di un thread non cambia. La regola non è stata provata in una sessione Claude vera; ha la forma di `Read(**/rendered/**)`, provata il 19/11. In `rendered-texture/` stanno anche texture CC0 committate, che l'agente non apre più con Read (gli script e `validate_maps.py` sì). Bash non è coperto. Numero MS-0225, il primo libero su `main` a 879f0284: chi entra dopo con lo stesso numero rinumera

### MS-0226 · 2026-11-25 · I file di gioco prendono i nomi della Cannath Vale: Lhesper, Lhespenbog, Rethmar

- **Data:** 2026-11-25
- **PR:** #522
- **ADR:** ADR-0053 (solo il rimando ai file rinominati), ADR-0007 §Regioni
- **Temi:** canone nomi localizzazione cannath-vale arc09 lhesper rethmar glossario decisione-dm rinomina
- **Origine:** riga del 2026-11-25 «I nomi della Cannath Vale nei file di gioco» in `plans/CHANGELOG.md`
- **Testo:** thread «Valutare le tecniche di prosa del repo»; Jfs ha scelto su card il 25/11 che i file di gioco usino i nomi della tabella di conversione (`campaign/lore/house-rules.md`, `fr-cannath-vale.md`): Rhest → Lhesper, Blackfens → Lhespenbog, Brindol → Rethmar. Il «Lake Rhest» delle note era un ibrido fra lago e città: diventa *Lake Lhespen* dove si parla del lago, *Lhesper* dove si parla della città. Rinominati gli otto file `Arco-Post-Hammerfist-P2-RHEST-*` in `P2-LHESPER-*`; `FASE1-ARRIVO-BLACKFENS` → `FASE1-ARRIVO-LHESPENBOG`, `FASE3-INTRUSIONE-EDIFICI-RHEST` → `-EDIFICI-LHESPER`. Rimandi aggiornati nei piani attivi (`PIANO-REVISIONE-ARC09-COERENZA-E-QUALITA`, `PIANO-RIPRESA-PR-ABBANDONATE` e l'aggregato di `STATO-E-ORDINE`), in ADR-0053, in `docs/audit/numeri-baseline.json` e in `scripts/misura_craft.py` (gruppo «ARC-09 Lhesper»). `state.md` rigenerato da `state.yaml` con `render_state.py`, più r.188 e r.218 a mano, fuori dalle regioni generate; dossier, `monster_catalog.yaml` e pianta di Rethmar (`scripts/piante/rethmar.py`) rigenerati. Correzione di canone emersa: `fr-cannath-vale.md` r.80 e r.142 davano Lhesper a Wyrmlord Koth, che nel libro sta a Vraath; ora Saarvith e Regiarix, come `state.md`. Il glossario (§5) fissa il genere: *la Lhesper*, *il Lhespenbog*, *sulla Lhesper Trail*. Misure con `git grep -w` su tutto il repo, prima: Rhest 358 e RHEST 135 occorrenze in 89 e 46 file, Blackfens 63 e 8, Brindol 167 in 36 file. Dopo, restano solo in archivi e storia (`plans/`, `campaign/misure`, CHANGELOG), nei log di sessione e nei recap del 05/2026, in `state-changelog`, nella guida inglese della community (`campaign/lore/dm-guide-to-be-adapted-tips&tricks.md`), nelle tabelle di conversione di `house-rules.md` e `fr-cannath-vale.md`, nell'audit IP, nelle fixture dei test e in 15 citazioni esplicite del libro («Battle of Brindol», la Brindol del libro, l'archetipo Brindol). Verifiche: `validate_docs --sorgenti` 1.641 documenti e 0 percorsi rotti prima e dopo, `validate_modules` 0 errori, `validate_state`, `render_state --check`, `misura_box_telecomando` e `validate_prosa` verdi; pytest 3.271 passate e 1 rosso intermittente (`test_validate_pg` TestDeriva, file `ZZZ-prova` in `plans/adr`) che passa da solo, il rosso noto dei test che scrivono nel repo. Nessun box congelato contiene i tre nomi; un solo box toccato, `FASE1-ARRIVO-LHESPENBOG` r.18 (articolo e verbo) e r.156 («al centro del lago» → «della laguna»), misure dei box invariate. Catena: autore-master, custode-canone, lettore-a-freddo, autore dei documenti; regolista saltato perché nessun numero né scheda è cambiato
- **Trovato nel repo:** `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2-LHESPER-OVERVIEW.md` · `campaign/GLOSSARIO-E-LOCALIZZAZIONE.md` §5 · `skills/forgotten-realms-lore/references/fr-cannath-vale.md` · `campaign/lore/house-rules.md` (tabella di conversione)
- **Solo qui:** sulle 15 citazioni del libro c'è una card aperta a Jfs, consigliata «restano». `ARC07-VOLUME-ARCO.html`, generato e non leggibile dagli agenti, dice ancora «Blackfens» fino alla prossima build del volume. Restano aperti, per Jfs o per un secondo lotto: altri nomi del libro nei file di gioco (Thornwaste in circa 11 file, Elsir circa 20, Witchwood circa 13, Dennovar 3, Marth Fen 7; «Elsir Crossroads / Channath Crocevia» in `state.yaml` r.637 contro *Cannathcross*); `skills/rumblingstone-campaign/references/dm-expansion-toolkit.md` r.121, 207-211 e 432 mettono Koth nella palude; Starsong Hill sta fra Shaarcah Forest e il margine del Lhespenbog (`INDICE-GENERALE-COMPLETO-CAMPAGNA.md` r.347, `house-rules.md` r.23); l'età di Regiarix non coincide fra le fonti; recap e log della sessione 3 coi nomi vecchi, log canonico non toccato; `house-rules.md` r.122 «Lhespenbog (Lhespenbog equivalent)», intestazione rimasta tautologica dopo la sostituzione. Numero MS-0226, il primo libero su `main` a 98f0b506: chi entra dopo con lo stesso numero rinumera
### MS-0227 · 2026-11-25 · Le caratteristiche dei PNG dentro una regola: .pcg, acquisto a punti o serie della DMG

- **Data:** 2026-11-25
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** regole caratteristiche razza dadi vita razziali serie élite acquisto a punti pcg drow orog abilità bonus razziale oggetti ricchezza
- **Origine:** riga del 2026-11-25 «Lotto «razze coi dadi vita razziali» e caratteristiche» in `plans/CHANGELOG.md`
- **Testo:** Le serie della DMG non sono una regola: su 64 schede con una razza riconosciuta, 49 non combaciano con nessuna serie, e quasi tutte sono legali per acquisto a punti, oggetti o età. Jfs ha dato il 20/11 la regola che si può misurare: una scheda passa se è il .pcg che cita, un acquisto a punti fino a 32, la serie normale o quella d'élite, dopo aver contato razza, un aumento ogni 4 livelli, età, oggetti e ira. Con questa regola le bocciate erano 21 su 64; dopo il lotto lo script ne dà 3, tutte spiegate (l'orog letto come orco, Zin'thara letta come elfa invece che drow, Tempestas dichiarato). Ogni scheda è passata da una card: i quattro drow e l'Orog Guardia Nera rifatti con la serie d'élite più la razza (l'orog di Races of Faerûn dà For +6, Des −2, Sag −2, Car +2 e armatura naturale +2, che la scheda non aveva); Lythiel, Maewen e Dauth a serie d'élite; Khorn, Zin'thara e Balvar tengono i numeri e dichiarano gli oggetti che li spiegano, con la riga «Equipaggiamento sopra la tabella» dove il valore supera la Tabella 4-23; Tempestas tiene i suoi numeri e dichiara un acquisto a 60 punti, perché la serie d'élite gli toglieva 30 pf e 2 alla CD. Una prima card su Tempestas dava −15 pf e −1 alla CD: i numeri erano sbagliati e la card è stata rifatta. L'ipotesi che gli scarti venissero dal modello Avanzato di PF1e applicato ovunque è stata misurata e scartata. Il 25/11 la PR #521 era stata dichiarata pronta con la sola CI. Passata in sola lettura da regolista e custode del canone, sono usciti errori veri che `verifica_scheda.py` non vede: sulle 13 schede dava 0 violazioni. Card del DM del 26/11, «Correggere nella #521 gli errori trovati dalla verifica delle schede?»: Jfs sceglie «Tutto, anche quelli già su main». Errori introdotti dalla PR, cioè derivati non ricalcolati dopo il cambio delle caratteristiche: sacerdotessa drow 9 Tempra +6 → +7 e frusta +8/+3 (1d4+2) → +7/+2 (1d4+1); Dauth Saltare +4 → −2; Maewen Pugno Stordente CD 18 → 19 nelle tattiche e Diplomazia +12 → +10 in una nota; Lythiel benchmark dei tiri salvezza +8 → +7; valore del corredo di Balvar 40.812 → 44.812 mo, perché l'armatura di mithral +2 vale 14.500. Errori che c'erano già su main: sacerdotessa drow 9 CD di unholy blight 17 → 18 e di flame strike 18 → 19 (Spell Focus evocation); trickster arcano drow iniziativa +3 → +7 (Iniziativa Migliorata), Tempra +4 → +2, Volontà +8 → +9, incantesimi di 4° 1 → 2; guardia nobile drow attacco completo +7/+7 → +6/+6; Bothor Saltare +1 → −1. Copie vecchie riallineate: l'Orog Guardia Nera nella riga dei numeri uno contro uno di ARC08-01 e nella Guida agli Scontri (CA 19, pf 63, +13/+8, 1d12+10, DU 19, AU +13 → CA 21, pf 45, +14/+9, 1d12+12, DU 21, AU +14); il comandante di Dauth negli statblocchi epici dell'arco 09, PF 126 → 102. Riallineate anche le copie incluse in ARC07-DEF-4 e in 02-CHI-CE-STANOTTE, rigenerati quattro booklet hb di ARC-07 e l'impronta delle creature. In `[razze_dv]` l'estrattore non leggeva il paragrafo «Skills:» senza grassetto né la frase «this bonus improves to +8»: ettin ora ha +2 ad Ascoltare, Cercare e Osservare, troglodita +8 a Nascondersi; le creature restano 31 (da81fc9f). Codex ha lasciato sul verificatore due rilievi P2, veri e corretti in d22386fa con un test ciascuno: il modificatore di taglia a Nascondersi (Grande −4 e oltre) entra nel conto preciso delle creature coi dadi vita razziali, e un oggetto di caratteristica che il .pcg tiene solo «Carried» non dà il bonus. Sourcery prima è rimasto senza budget, poi ha dato «Approved» senza rilievi
- **Trovato nel repo:** `sistemi/dnd35/dati/gradi.toml` · `scripts/dmcore/lettura_creatura.py` · `Bestiario/mostri/orog-guardia-nera-guerriero6-cr7.md` · `Bestiario/mostri/drow-priestess9-cr11.md` · `Bestiario/png/Maewen/Maewen.md` · `Bestiario/villain/balvar-fuocospento-cr13.md` · `Bestiario/mostri/drow-trickster-arcano-cr11.md` · `Bestiario/mostri/drow-noble-guard-cr5.md` · `Bestiario/png/bothor-malvur-cr6.md` · `Bestiario/png/dauth-commander-mercenari-nani-cr12.md` · `Bestiario/png/Lythiel/Lythiel.md` · `08_La Battaglia Di Hammerfist/ARC08-01-GUIDA-DM.md` · `08_La Battaglia Di Hammerfist/hammerfist_encounters-La Battaglia-di-Hammerfist-Guida-agli-Scontri-final.md` · `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P3-BATTAGLIA-FINALE-STATBLOCCHI-EPICI.md` · `plans/esperimenti/verifica-scheda-2026-11-12/estrai_gradi.py` · `scripts/tests/test_abilita_di_classe.py` · `scripts/tests/test_caratteristiche_dalla_fonte.py` · `plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md` (addendum del 25/11)
- **Fuori dal repo:** `/mnt/project-files/regole-razze-dv-2026-11-20/` (MISURA.md, SETTE-PNG-UNO-PER-UNO.md, DROW-E-OROG-SERIE-ELITE.md, i due script di misura, VERIFICA-AGENTI-521-2026-11-25.md con il resoconto intero dei due verificatori)
- **Solo qui:** la regola di Jfs non è un cancello: la misura sta in uno script fuori dal repo. Il Comune dell'orog è INFERRED (lingua della regione d'origine). Il verificatore tratta l'orog come orco. Grimjaw (serie d'élite più orog, card del 20/11: pf 178 → 100) aspetta la #517, che ha riscritto le sue scene. Il blocco storico con una vecchia sestina faceva tacere `genera_attributi`: ora `dalla_scheda` lo salta. `verifica_scheda.py` è cieco sui derivati (tiri salvezza, attacchi, CD, abilità con armatura e velocità) e sulle copie in prosa: una PR di schede si dichiara pronta dopo regolista e custode del canone, non con la sola CI. Aperto dopo la verifica. I cinque oggetti +2 di Balvar (20.000 mo) mancavano dal tesoro della tenda in ARC07-DEF-4 (scheda da tavolo della Scena 8 e §B Tesoro): card del DM del 2026-11-26 «Sì, entrano nel tesoro», aggiunti, totale da circa 49.750 a 69.750 mo. Quanto ci vuole a sfilarli a un morto con l'allarme il master non lo dice (l'SRD dà un tempo solo per le armature): domanda aperta al DM (chiusa il 2026-11-26 dalla card «Un'azione ciascuno, come l'anello»: MS-0230). Una marca INFERRED nel master stampato fa scattare il cricchetto delle note di lavoro (`test_misura_standard_tavolo`), quindi la domanda sta qui e non nel testo. ARC07-TESORO-WBL-AUDIT.md non conta il tesoro della tenda e non è stato toccato. Lythiel è «Elfa dei Boschi» di 220 anni ma usa i modificatori dell'elfo comune adulto. Zin'thara non ha la riga «Equipaggiamento sopra la tabella». I sicari del Palio (arco 09, P2D) hanno i numeri vecchi dell'assassina di Lolth e non sono dichiarati copia. Guardia nobile drow: RI 16 scritta contro 15 del conto, e lo scudo non conta nell'attacco completo con due armi. La sacerdotessa ha 5 talenti per 9 DV. In `[razze_dv]` `grimlock` e `stone giant` hanno il bonus a Nascondersi senza la condizione di terreno, e `sahuagin` è letto a metà. HTML e PDF dei booklet di ARC-07 non sono rigenerati. Grimjaw resta fuori: PR piccola dopo la #517. La misura della regola (21 → 3) non cambia con le correzioni e resta fuori dal repo. Aggiunta del 2026-11-26: le card di quel giorno chiudono le domande su Lythiel elfa dei boschi, sulla riga del corredo di Zin'thara, sui sicari del Palio non dichiarati copia, sulla RI e lo scudo della guardia nobile e sui talenti della sacerdotessa; i numeri sono in MS-0230. Restano aperti gli HTML dei booklet di ARC-07

### MS-0228 · 2026-11-25 · Gli scontri dei pregen diventano più duri, e Gorthak lo era già con le regole giuste

- **Data:** 2026-11-25
- **PR:** #517
- **ADR:** —
- **Temi:** arc08 pregen sei eroi ragnhild yrsa gorthak sergente avanzato troll ettin sportello griglia el simulatore inferred card ponte arc07
- **Origine:** riga del 2026-11-25 «Gli scontri dei pregen sulla griglia, più duri e con schede legali» in `plans/CHANGELOG.md`
- **Testo:** Jfs ha portato due PDF fatti fuori dal repo sul passaggio ARC-07 → ARC-08 (La Frattura del Rubino, Regia dinamica dei tre giorni). Confrontati col repo hanno 31 errori: scene canoniche saltate, numeri sbagliati per tutti e sei i pregen, meccaniche che non si ricostruiscono da una scheda legale. Sulla card del 25/11 Jfs ha scelto il canone del repo, la scelta fra i sei eroi e scontri sulla griglia più duri con schede legali; ha scartato Pegno di Artemis, Tiro di Sincronia, Carte Gambetto e il montaggio in due serate. Il punto di partenza: la Sessione 1 dichiarava EL 8-10 contro eroi di 12° e 13°, e Gorthak coi due troll faceva EL 13, pari all'APL. Il tetto EL ≤ APL+4 per ogni combinazione di quattro eroi su sei è 16. Il secondo giro del regolista ha trovato tre errori che ribaltavano le cifre di Gorthak: niente carica al round 1 (è già accanto a chi esce in BG74), il round in Furia sotto metà prima della fuga, la Sfida di Yrsa che vale solo dal round in cui lei esce. Con le regole giuste il Gorthak di oggi, con Borin poi Yrsa, manda a terra un eroe 50 volte su 100 (fugge nel 100%, 2,3 round); l'Avanzato 93. Per questo il Gorthak Avanzato è scartato, e la proposta che resta è il sergente Avanzato (GS 6 → 7, due veterani davanti a lui dal round 1, EL del duello 6 → 9), deciso prima della serata e per tutta la serata se fra i quattro eroi c'è Borin o Yrsa: da soli contro di lui Harbek va a terra 60 volte su 100, Nala 93. Il quarto giro (lettore e playtester a freddo) ha ritarato il simulatore sul testo: la guardia di Grimjaw e i veterani si aggirano con un attacco d'opportunità, Gorthak divide i colpi fra due bersagli, conta la Presenza di Grimjaw, Ragnhild apre prima che esca un nano. Con la guardia aggirabile Grimjaw manda a terra Borin o Yrsa 6 volte su 100 (24 se la cima della rampa è chiusa): se aprirla, chiuderla o alzarlo è una domanda al DM. La *barriera di lame* torna all'SRD: chi la attraversa dimezza col Riflessi. Lo sportello sostituisce il passo indietro sul ponte ed è scritto in un posto solo (DEF-2, Tattiche). Ragnhild e Yrsa hanno una regola sola, uguale nei due master: prendono la squadra dell'eroe non scelto fra Borin, Harbek e Nala, mai quella di Dara. EL di pattuglia e scout corretto a 11 (11,2; 11,4 col sergente Avanzato). Troll a 10 DV ed ettin a 15 DV: l'SRD dà «Advancement: By character class», e nei DEF sono scritti come potenziamento dichiarato, coi troll in un Boost log. Le scelte aperte sono marcate INFERRED, 5 domande al DM in DEF-1 e 15 in DEF-2. Misure: `domande_developer` 8/0 invariato, `validate_prosa` invariato, `conformita_statblocchi` 0, `cricchetto_prosa` 0 norme peggiorate, `coerenza_campagna` 0, `componenti` verde, `gate_locale --pre-push` 50 passi e 0 rossi Undicesimo giro, dopo la revisione automatica del 25/11: la colonna «il comandante fugge» del simulatore sommava due esiti, la fuga sotto soglia e il capo portato a 0 pf o meno dagli eroi. Il simulatore ora li separa e applica l'1 e il 20 naturali ai tiri salvezza; nessun tiro cambia, e su 236 righe la somma delle due colonne dà la colonna vecchia. Le cifre delle righe sopra che dicono «fugge» valgono come somma: con lo sportello, Borin e poi Yrsa fanno fuggire Gorthak 57 volte su cento e lo portano a 0 pf 42 (prima «99»); con Yrsa per prima 43 e 55; Grimjaw a rampa chiusa 67 e 8 (prima «75»); il sergente Avanzato contro Borin 42 e 58. I master hanno due colonne. Aperto al DM su card: che cosa succede se Gorthak o Grimjaw vanno a 0 pf nell'assedio, perché `ARC08-DEF-2` §8 e `ARC08-18` §5 dicono che non muoiono, e le schede del Bestiario e `ARC07-DEF-5` che possono; finché non decide vale come la fuga, con marca INFERRED. Aperto anche: se l'azione di movimento comprata col punto eroe lascia l'attacco completo (il testo dell'APG non decide). INFERRED aperti 32 (main 14). I lettori a freddo confrontavano i master con gli esiti, e non potevano vedere un errore nel simulatore che genera entrambi. Dodicesimo giro, 26/11: sulla card «che cosa succede se i pregen portano Gorthak o Grimjaw a 0 pf nell'assedio» Jfs sceglie «può morire, la vittoria conta». Nei master (`ARC08-DEF-2` §0-bis «Il comandante a 0 pf o meno», le Tattiche, la Scena 4, §8, l'Echo Ledger; `ARC08-10` §5.4-bis): a 0 pf o meno è abbattuto e non torna, +2 al morale della rocca e −3 all'orda (tabella dei modificatori di `ARC08-02`), la sua carta non esce più; Grimjaw al round 12 del Giorno 3 è sostituito dal capitano minore (`ARC07-DEF-5`), Gorthak al finale manca e il Giorno 2 esce la palla di fuoco. Supera «nell'assedio i comandanti non muoiono» di `ARC08-10` §5.4-bis (21/10). La marca INFERRED del default provvisorio esce e ne entrano due: se il −3 tocca i dadi del libretto (default no) e se la scorta fa come nella fuga (default sì); aperti 33. Restano fuori: `ARC08-18` r.154-156 e §6, testo che leggono anche i giocatori, dice ancora che un comandante non muore; il capitano minore non ha una scheda; `ARC08-19` r.225 e `ARC08-10` §5.2 dicono solo «fuggiti feriti»; l'inabile a 0 pf esatti e il comandante morente fatto prigioniero non sono decisi. Lo stesso giorno Jfs chiede se la rampa di Grimjaw debba tornare aperta «se ha più senso»: risposta data con le cifre (chiusa: un eroe a terra 85, lui a 0 pf 8; aperta: 39 e 16), la rampa resta chiusa finché non dice altro. Il lettore a freddo ha bocciato la prima stesura della regola («non regge al tavolo», sei rossi): il capitano minore non ha scheda e «all'Apparizione si ritira» veniva dalla sequenza di ARC-07; il −3 nei blocchi di gioco non diceva che non tocca i dadi; il corpo restava ma la tabella del tesoro diceva «niente»; i «Comandanti logorati» si contavano in due modi; il libretto dei giocatori dice ancora il contrario; il finale contava su Gorthak. Chiusi nello stesso giorno con sei marche INFERRED nuove, ognuna col default: capitano = `Bestiario/mostri/hobgoblin-captain-cr8.md` (le mappe di Hammerfist lo dicono hobgoblin), entra al round 12 ed esce al 13; niente sostituisce il duello di Thorik che chiudeva la Sessione 3; nessun sostituto di Gorthak ai round 6-10 del finale; il −3 sostituisce il −2 dei logorati, minimo −5; il corredo si prende a scontro chiuso e non si conta due volte con `ARC08-13`; il comandante vivo non agisce e non si interroga. `ARC08-01` prende quattro righe condizionali («se Gorthak è vivo», il ramo «se Grimjaw è stato abbattuto»). Sempre il 26/11, su card: se un orog si stacca la rampa non si apre, i due davanti non si muovono finché Grimjaw è in piedi (era INFERRED, ora canone); e Re Thorek può morire nei tre giorni prima della sfera, come già diceva il canone del 18-22/10 (nessuna modifica). INFERRED aperti 38 (main 14). Dopo la fusione della #521, che ha portato l'orog della guardia nera a CA 21, 45 pf, ascia +14/+9 (1d12+12), il simulatore usava ancora l'orog di prima (CA 19, 63 pf): una prova nuova lega ora i suoi numeri alla scheda del Bestiario. Gli altri profili (Grimjaw, Gorthak, troll, sergente, veterani, sei eroi) erano già allineati. Rimisurato con n 4000 e seme 7, cambiano solo le righe di Grimjaw: rampa chiusa, Borin e Yrsa, fugge 62, a 0 pf o meno 9, un eroe a terra 82 (era 67, 8, 85); aperta 73, 14 e 49 (era 76, 16, 39); con Ragnhild gli orog cadono prima sotto il fuoco. La risposta data a Jfs sulla rampa aperta regge: la chiusa resta più dura per gli eroi e più sicura per Grimjaw. Orog Avanzato (scartato) alle regole rapide: CA 25, 57 pf. Nelle tabelle «mai» vuol dire che arrotonda a 0%, non zero vero. Seconda revisione automatica (26/11): la conferma del critico non teneva l'1 e il 20 naturali, che l'SRD (Combat I, Attack Roll, «Automatic Misses and Hits») applica a ogni tiro per colpire, e la conferma è un tiro per colpire. Corretto senza spostare la sequenza dei dadi: il d20 della conferma si tira solo sulla minaccia. Due prove nuove; i quattro esiti rigenerati con n 4000 e seme 7 cambiano in 78 righe, di 1 o 2 punti. Grimjaw con Borin e Yrsa: rampa chiusa 62, 8, 82 (era 62, 9, 82); aperta 72, 14, 50 (era 73, 14, 49). Gorthak con lo sportello, Borin poi Yrsa: 56, 43, 70 (era 57, 42, 71). La risposta a Jfs sulla rampa regge.
- **Trovato nel repo:** `08_La Battaglia Di Hammerfist/ARC08-DEF-1-OMBRA-SULLA-MONTAGNA.md` · `08_La Battaglia Di Hammerfist/ARC08-DEF-2-TRE-GIORNI-DI-SANGUE.md` · `08_La Battaglia Di Hammerfist/ARC08-00-INDICE.md` §2 · `plans/esperimenti/scontri-epici-pregen-2026-11-25/simula_scontri_epici.py` · `plans/esperimenti/scontri-epici-pregen-2026-11-25/esito_simulazione.md` · `plans/esperimenti/scontri-epici-pregen-2026-11-25/esito_punto_eroe.md` · `plans/esperimenti/scontri-epici-pregen-2026-11-25/esito_rampa_chiusa.md`
- **Fuori dal repo:** `/mnt/project-files/ponte-arc07-arc08-2026-11-25/RESOCONTO-ERRORI-DUE-PDF.md` · `/mnt/project-files/ponte-arc07-arc08-2026-11-25/PROPOSTA-SCONTRI-EPICI.md`
- **Solo qui:** il regolista stimava a mano circa 59% e 97% di eroi a terra contro Gorthak di oggi e Avanzato; il simulatore dà 76% e 99%. «A terra» vuol dire a 0 pf o meno, e il simulatore non distingue i morti. Il troll con un livello di barbaro, la strada legale proposta, è più debole del troll a 10 DV: le prove valgono col troll a 10 DV. Con le cifre del terzo giro (Gorthak 76 e 99, Grimjaw 70) il simulatore toglieva un attacco a chi aggirava la guardia senza fargli prendere l'attacco d'opportunità, e chiedeva di abbattere due orog: le cifre del quarto giro le sostituiscono. La Sfida dell'Ordine del Drago dà il +4 agli alleati solo «whenever he is threatening the target» (testo PF1e, verificato il 2026-11-25): `ARC08-01` r.1047 è giusto. Il sergente Avanzato è una proposta INFERRED (A.4-bis e §0-bis), non canone: la card ha scelto la direzione, non i numeri. Restano da verificare le coordinate delle mappe, controllate solo in parte; il lettore e il playtester a freddo non sono stati rilanciati dopo il terzo giro dell'autore del master. Lavoro aperto fuori da questa PR: le carte di Ragnhild e Yrsa in `ARC08-15` (l'handout 0 dice ancora «quattro nani»); il libretto `ARC08-18` §1 e §9; la frase «il massimo della taglia Grande» sull'ettin in `ARC08-01` r.412-413 e `ARC08-02` r.328-329; il Boost log nel Bestiario se il DM adotta i potenziamenti; `skills/npc-villain-boosting/references/boost-methods-35.md` r.25-26 dà al troll un avanzamento per DV che l'SRD non ha. Il numero MS-0214 è anche quello delle bozze #505-#509: chi entra dopo rinumera Quinto giro (2026-11-25): il simulatore tira l'iniziativa con i bonus di scheda (prima gli eroi agivano sempre per primi), dà un attacco solo a chi muove per arrivare a contatto, usa per Gorthak i due randelli a Forza piena dell'ettin dell'SRD (2d6+10; la scheda dice 2d6+5 e resta una domanda al DM), per Grimjaw la resistenza al fuoco 10 e i 26 pf della Furia dal round 2 con la soglia di fuga ferma a 89, per Yrsa +19/+14/+9 senza la Concentrazione Furiosa, che con lo scudo non vale, e per il sergente Avanzato la CA ricostruita 23/12/22. Cifre del quinto giro, che sostituiscono tutte le precedenti (4.000 duelli, seme 7): Gorthak di oggi con Borin poi Yrsa fugge 99 volte su cento in 3,2 round e un eroe va a terra 70 volte, 20 se esce prima Yrsa; l'Avanzato 94. Grimjaw con la guardia che si aggira: Borin e Yrsa lo fanno fuggire 93 volte su cento e uno dei due va a terra 39; a rampa chiusa 62 e 92; con Ragnhild che apre col fuoco insieme a loro fugge sempre, in 1,9 round, e nessuno cade. Ragnhild da sola contro Grimjaw lo fa fuggire 52 volte su cento e cade 48: i due verificatori dicevano 98 e 2, e nessuno dei due contava insieme resistenza, Furia, arco e orog. Sergente più duro: Harbek a terra 49 volte su cento, Nala 88. Con gli eroi sempre primi (`esito_eroi_primi.md`, opzione `--eroi-primi`) Grimjaw fugge al primo round 69 volte su cento, con l'iniziativa tirata 23. Trovato e corretto un difetto del quarto giro: nella variante «in muro» la Sfida di Yrsa non si accendeva mai. Scoperta da decidere: colpito solo dall'alto, da Ragnhild sulla cinta e Dara sulla torre, Gorthak fugge sempre in due round e nessun eroe rischia; la sola risposta scritta sono i macigni dei giganti. Otto bugbear, la diversione e trenta orchi insieme fanno EL 16,3, sopra il tetto: nel master gli orchi entrano a diversione caduta (15,8). Domande nuove al DM: il secondo randello, il nemico prescelto di Dara a colpire, la Concentrazione Furiosa e il Tattico di Yrsa (un talento per uso), la guardia del corpo, la sequenza dei bugbear, dove sale Grimjaw fuori dalla breccia, l'unirsi al duello del sergente, il box della Scena 5 che dice «voi quattro». La baseline di `inventory_inferred.py` è salita con questo giro. Non rilanciati dopo il quinto giro: regolista, lettore e playtester a freddo. Sesto giro (2026-11-25), dopo regolista, lettore e playtester sul quinto: cinque correzioni al simulatore. Il comandante attacca solo chi gli è adiacente, non chi sta colpendo una guardia: con la rampa chiusa Grimjaw sta dietro gli orog. I veterani del sergente al round 1 restano in F10-G10 e hanno solo l'attacco d'opportunità, come nella tabella del master. Il primo dardo incantato massimizzato vale 25 al LI 13, non 30. La mano secondaria del sergente Avanzato fa 1d8+4 con la regola intera (metà Forza). Ogni riga ha il suo seme, così una correzione a uno scenario non sposta le cifre degli altri. Due scenari nuovi: Gorthak coi randelli Grandi dell'SRD (1d8+10) e Dara col nemico prescelto solo ai danni. La Sfida Pressante resta: è un privilegio di classe del Cavaliere PF1e al 12° livello, non un talento. Cifre del sesto giro, che sostituiscono quelle del quinto dove sono diverse (4.000 duelli, seme 7): rampa chiusa, Borin e Yrsa fanno fuggire Grimjaw 75 volte su cento (era 62) e uno dei due va a terra 85 (era 92); con Harbek 90 e 83 (erano 83 e 89). Sergente più duro: Harbek lo fa fuggire 64 volte su cento e va a terra 37 (erano 52 e 49), Nala 19 e 82 (erano 13 e 88), Nala con Dara a terra 7 (era 14). Gorthak di oggi resta dov'era, a un punto: Borin poi Yrsa a terra 71, Yrsa poi Borin 19; con la scheda (2d6+5) 66 e 11; coi randelli Grandi 59 e 11; con Dara secondo l'SRD Borin, Yrsa e Dara 56 invece di 45. Il 2d6 del «Randello Enorme +1» della scheda è il dado della stella del mattino Grande dell'ettin SRD: un randello Grande fa 1d8, e un randello Enorme un gigante Grande lo impugna solo a due mani; la domanda al DM ha ora tre letture, e si consiglia la stella del mattino. Limiti dichiarati in docstring, esito e master: mancano Presenza Comandante e Postura di Borin e Ispirare Coraggio di Nala, assenze che pendono contro gli eroi; manca il +2 della testa sinistra sull'attacco d'opportunità, che pende dall'altra parte. Nei master: dalle mura nessun eroe va a terra ma il giavellotto arriva fino a 45 m (cinque incrementi); Gorthak sta davanti all'ariete, contro il battente; i due eroi non scelti restano alla rocca durante la ricognizione (INFERRED con default); Yrsa non scende sotto −9 per tutta la serata (INFERRED con default); i macigni dei giganti dal round 2 sono una domanda sola con default; la sequenza dei bugbear è riallineata (paralisi al round 3, rientro al 4 e nuovo colpo al 7). Le marche `[scelta del modulo: …]` e `[PF1e]`, che la guida delle marcature non ha, nei due master diventano prosa con «⚠️ non SRD»; in `ARC08-01` e `ARC08-02` restano. Non rilanciati dopo il sesto giro: regolista, lettore e playtester a freddo. Settimo giro (2026-11-25), dopo il lettore a freddo sul sesto: tre rossi e otto gialli, tutti confermati sul testo, nessuna cifra cambiata e simulatore non toccato. L'attacco mortale dei bugbear segue l'SRD: passa solo con un furtivo in mischia, entro tre round dalla fine dello studio, che finisce quando parte la diversione; al round 3 vale sul Re e su un pregen preso ai fianchi, dal round 4 resta solo il furtivo. Quattro domande INFERRED nuove, tutte con default: la versione dura per chi ha fallito l'Osservare (no), il Re che non si difende (sì), i giavellotti sul Re (no), il veterano in E10 per chiudere la strada larga verso il sergente (no). La strada larga (D9, D10, E11 da ovest; I11, H12, G12 da est) arriva al sergente senza attacco d'opportunità, e le prove non la contano. Ragnhild che sfida dalla cinta non fa prendere tacche al Cancello. Con la rampa chiusa Grimjaw non tira con l'arco su chi combatte gli orog, come nel modello. `inventory_inferred` resta a 42 perché la sua espressione legge solo le marche lunghe fino a quattro righe: le quattro nuove ne occupano di più e non entrano nel conto. Non corretta: `Mappe/Hammerfist-L3-REVISED-Ultra-Clear.md` r. 375 e r. 394, che danno ancora il colpo dei bugbear al round 2 su chi è «impreparato». Non rilanciati dopo il settimo giro: regolista, lettore e playtester a freddo. Ottavo giro (2026-11-25), il gesto da leggenda: sulla card Jfs ha dato a ogni pregen un punto eroe di PF1e (Advanced Player's Guide, «Hero Points», letto su d20pfsrd) per tutto l'assedio, al posto delle Carte Gambetto scartate; non si recupera, e Ingannare la morte, che ne costa due, resta fuori. La regola è in `ARC08-DEF-1`, Scena 8, con un rimando in `ARC08-DEF-2` §0-bis, dichiarata non SRD 3.5. Misura (`esito_punto_eroe.md`, opzione `--punto-eroe`, 4.000 duelli, seme 7; senza l'opzione l'uscita del simulatore è identica byte per byte), con ogni eroe che spende il punto in quello scontro, cioè il massimo su quello scontro: il +8 sul primo tiro per colpire sposta da 0 a 7 punti; l'azione in più porta gli eroi a terra contro Gorthak, Borin poi Yrsa, da 71 a 58 (standard) e 55 (movimento), contro Grimjaw a rampa aperta da 39 a 18, a rampa chiusa da 85 a 66; Nala da sola contro il sergente più duro resta a terra 69 volte su cento. Tre domande INFERRED nuove con default (il punto nel round di battaglia vale sul d20 del gesto Combattere; è uno solo per le due serate; gli eroi del DM non lo spendono): la baseline di `inventory_inferred` sale da 42 a 45. Non provati: Agire fuori turno, Ripetere, Richiamare, Speciale, il +4 dopo il tiro. Resta fuori da questo commit la riga del gesto sulle carte dei poteri di `ARC08-15`. Nono giro (2026-11-25): Jfs ha risposto alle card, e le scelte sono canone nei master con la marca della loro card. Sergente: l'Avanzato è adottato con la CA 23/12/22 se giocano Borin o Yrsa, un secondo eroe può unirsi al duello, la strada larga resta aperta, pattuglia e scout stanno a 90 m col tiro unico. Sei eroi: vale la tabella «Manca», i due non scelti restano alla rocca, Ragnhild sfida dalla cinta, la palla di fuoco rapida non è un gesto in più, nessun presagio con leva per Ragnhild e Yrsa, vale la tabella dell'eroe mosso dal DM. Gorthak: due stelle del mattino Grandi a 2d6+10 su tutte e due le braccia, macigni dal round 2, troll a 10 DV, Avanzato scartato. Grimjaw, contro la consigliata: la cima della rampa è chiusa, e contro Borin e Yrsa fugge 75 volte su cento con uno dei due a terra 85 (la rampa aperta, 93 e 39, è scartata); la guardia si passa con un attacco d'opportunità e un attacco solo, la Presenza non è paura, e dove sale restano i due default. Fauci e i bugbear: il cono arriva sul Re da sopra, il muro di pietra fa da tetto e il Re resta a 8 pf, Fauci atterra e lo sfonda, Yrsa in U19 e Ragnhild in AD16, Yrsa non scende sotto −9; bugbear all'anello al round 2 e sui bersagli al 3, orchi solo a diversione caduta, il Re sulla barella non si difende, per i colti alla sprovvista vale l'SRD, niente giavellotti sul Re, il Tattico vale come ordine una volta per scena, dalla bocca chiusa tornano dalla nord-est due round dopo, 2d4 nani sotto la palla di fuoco. Schede: Yrsa con lo scudo non ha la Concentrazione Furiosa (+19/+14/+9) e il Tattico dà un talento per uso; il +4 a colpire di Dara è dichiarato lettura PF1e. Punto eroe, contro la consigliata: nasce all'alba del Giorno 1, e contro il sergente non c'è. Pegno di Artemis, che supera G2-14 per il solo Artemis: all'arrivo Tempra CD 20, fallita un livello negativo fino all'alba successiva e affaticato, riuscita solo affaticato. Restano INFERRED il box «voi quattro» della Scena 5 e due domande sul punto eroe in DEF-1, e le pergamene di Fauci in DEF-2; l'inventario scende da 45 a 26. La baseline di `domande_developer` perde il residuo D3 di DEF-5, perché ora un TS su Tempra c'è. Non rigenerati: i booklet che leggono `ARC08-01`, `ARC08-02`, `ARC07-DEF-5` e i due DEF. Decimo giro (2026-11-25), dopo il lettore a freddo sul nono: due rossi e dodici gialli corretti, senza decisioni nuove del DM. La card «rampa di Grimjaw» chiude la cima e non dice che cosa succede se un orog si stacca: il master ora ha una regola sola, INFERRED con default, per cui la cima la chiudono i due orog davanti, che non lasciano il posto, e i due dietro sono i soli che le tattiche staccano. Il simulatore ha l'opzione `--rampa-chiusa` (`esito_rampa_chiusa.md`; senza l'opzione l'uscita è identica byte per byte, anche con `--eroi-primi` e `--punto-eroe`), che dà le tre righe che mancavano a rampa chiusa: Yrsa da sola fa fuggire Grimjaw 39 volte su cento in 4,9 round e cade 64; Harbek e Nala senza Ragnhild non lo fanno fuggire mai e cadono sempre; Ragnhild da sola dal camminamento 53 e 47, come a rampa aperta, perché non sale. La stessa opzione prova la regola dei due davanti: Borin e Yrsa 73 e 87 contro 75 e 85, dentro il rumore dei semi. Nel master la tabella a rampa chiusa ha otto righe, e quella a rampa aperta resta solo per confronto. Bugbear: sul Re il furtivo vale a ogni colpo, l'attacco mortale solo entro il round 3 e una volta per bugbear (SRD, Death Attack); chi torna dalla nord-est due round dopo lo ha perso; «avvisato» non dà più niente nei tiri, e chi ha visto le sagome agisce prima dei bugbear. Sergente Avanzato: Ascoltare e Osservare +3 (erano +1, la sola Saggezza), e coi tiri uno per uno gli scout sentono la palla di fuoco 49 volte su cento invece di 42. Gorthak: un round di Furia e poi la fuga anche in `ARC08-01` e nel Bestiario, dove restava «fino alla morte»; nessuna fonte dà «fino alla morte» per un'altra scena. Il giavellotto è uno a round (+12), perché senza Estrazione Rapida le armi da lancio non danno gli attacchi iterativi, in `ARC08-01` e `ARC08-02`. Pegno di Artemis: *ristorare inferiore* toglie l'affaticato e non il livello negativo, *ristorare* tutti e due, affaticato su affaticato dà esausto, e l'alba successiva è quella dopo il Giorno 3 dell'assedio. Quattro INFERRED nuovi in DEF-2 (l'orog che si stacca, che cosa passa a rampa chiusa, Grimjaw sulla scala, in quanti round Fauci sfonda il tetto): la baseline di `inventory_inferred` sale da 26 a 30. Trovato e non corretto: `ARC07-DEF-4` elenca quattro pergamene di *ristorare* comprate, e il lettore ne contava una; `ARC08-03` r.264 dà ancora Gorthak a 195 pf con la Furia sotto 97; nella Scena 8 il muro di Dana chiude il tunnel est quando i quattro bugbear dell'est sono già usciti dal round 2. Portati al DM e non toccati: i box read-aloud, Grimjaw sulla scala, Fauci e il tetto, la tabella del punto eroe. Non rilanciati dopo il decimo giro: regolista, lettore e playtester a freddo.

### MS-0229 · 2026-11-20 · I fatti si verificano con script e gli agenti con prove fisse: verifica_px, verifica_rimandi, casi degli agenti

- **Data:** 2026-11-20
- **PR:** #512
- **ADR:** ADR-0148
- **Temi:** verificatori deterministici px livelli rimandi agenti prove-fisse giudici cricchetto ci canali mcp claude-code misura allucinazioni
- **Origine:** riga del 2026-11-20 «ADR-0148 (proposta), i fatti si verificano con script e gli agenti con prove fisse» in `plans/CHANGELOG.md`
- **Testo:** Jfs chiede, contro le allucinazioni, script che controllano numeri, regole e canone invece di un modello che rilegge, e casi di prova fissi per agente per vedere subito se un aggiornamento peggiora qualcosa. Sulla card del 20/11 affida a questo thread anche l'aggiornamento misurato di agenti, skill e plugin, in un ADR dopo la #510. Il lavoro sta sopra il ramo della #510 (`claude/project-thread-ulvism`). Decisioni: `verifica_px.py` è cancello bloccante da subito, per la regola del DM «ciò che un controllo trova si corregge e il controllo diventa cancello»; `verifica_rimandi.py` entra in testing fino al 2026-12-04 (ADR-0099); i casi degli agenti stanno in `.claude/agent-evals/` e non in `.claude/agents/evals/` come proponeva la #510, perché Claude Code cerca gli agenti anche nelle sottocartelle; li legge `prove_skill.py` esteso, non uno script nuovo; ogni caso ha almeno un giudice deterministico e due esecuzioni fisse, la buona che passa e la cattiva che ne perde almeno uno; gli agenti non si eseguono in CI (chiave e token a ogni PR, esito che oscilla); `esegui` vuole un worktree usa e getta e non parte dal server MCP neanche con `--allow-write` (regola S-7, `mcp_vietati`). Le soglie dei PX sono della PHB Table 3–2 e la regola del livello alla volta del DMG cap. 2: le revisioni di `regolista` le avevano trovate citate come SRD. Misure: `verifica_px` 16 test, 366 mutanti su 366 (ogni cella cambiata di 1.000 PX), 0 violazioni sulle tre versioni del registro nella storia (87afeb19, 322633bd, 1deeb125); `verifica_rimandi` su 631 file, 1.744 rimandi: 1.026 tornano, 1 rotto, 717 non giudicabili (41%), 435 mutanti su 435, sullo storico (15/09, 15/10, 05/11) 2 rotture vere distinte e 0 falsi allarmi; la prima versione dava 8 violazioni sul repo di oggi e una sola era vera, da qui la regola sul «§N» senza nome. La rottura aperta è `campaign/state.md:170` «ARC07-DEF-5 §94» (DEF-5 ha i §0-§9, il testo sta nel §0-bis, riga 233), corretta in «§0-bis» su card di Jfs del 20/11, e `IN_ATTESA` resta vuoto. Agenti: 36 casi, tre per ognuno dei dodici, generati da `genera_casi.py`; `esempi` dà 0 giudici che non discriminano. Le revisioni di `regolista`, `custode-canone` e `piattaforma` hanno trovato errori nei casi stessi (una battaglia non giocata data per giocata, un calendario sbagliato, fonti SRD che erano del PHB). Nel manifest il comando di `prove_skill` è diventato di tipo subcommand: prima le opzioni finivano davanti al sottocomando e argparse le rifiutava
- **Trovato nel repo:** `scripts/verifica_px.py` · `scripts/verifica_rimandi.py` · `scripts/prove_skill.py` · `scripts/tests/test_verifica_px.py` · `scripts/tests/test_verifica_rimandi.py` · `scripts/tests/test_prove_skill.py` · `.claude/agent-evals/` · `plans/esperimenti/verificatori-2026-11-20/INVENTARIO.md` · `plans/adr/ADR-0148-i-fatti-si-verificano-con-script-e-gli-agenti-con-prove-fisse.md`
- **Solo qui:** questioni aperte al 20/11. Un giudice deterministico vede la forma della risposta, non la sua verità piena: un agente può passare un caso per la strada sbagliata. Il cricchetto degli agenti resta in testing finché non si misura quanto oscilla l'esito fra due esecuzioni dello stesso caso; l'esito «prima» (agenti della #510, CLI 2.1.329) è in `ESITI.jsonl`: media 0,975, 33 casi su 36 pieni. Dei cinque giudici caduti alla prima passata, due erano falsi negativi di forma (il conto 10 + 3 + 4 scritto in tabella, «30, 31 e 32» invece di «30-32») e sono stati allargati, con la riesecuzione di `regolista` e `custode-canone`; i tre rimasti sono veri: un trattino lungo nell'ADR di `autore-documenti`, un'etichetta dei pilastri fra parentesi dentro il box di `autore-prosa-gioco`, il piano di `integratore-dm` che apre con mappa e contratto invece che con il test. La revisione di `sviluppatore` ha trovato in `esegui` e `registra` file persi nelle cartelle nuove, `allowed_tools` mai passati, l'impronta presa dal repo invece che dal worktree, timeout non gestiti, casi falliti tolti dalla media, e in `verifica_px` colonne sommate per posizione: tutti corretti prima dell'esito «prima». L'impronta non copre `.claude/rules/`, `CLAUDE.md` e `skills/REGOLE-DORO.md`. `verifica_rimandi` giudica il 59% dei rimandi; `§N-bis` e `§N.M` non si catturano. PX e livelli scritti nella prosa dei master (19 e 13 righe) restano fuori da `verifica_px`. `session_recap.harptos_label` non conta Shieldmeet, che nel 1372 DR cade (anno bisestile). La memoria del progetto dice game-icons scartato (card del 13/11), mentre ADR-0130 lascia le icone al posto delle emoji alla scelta del DM: le due fonti non combaciano. La riga DO/DON'T di `AGENTS.md` cita le regioni `auto:` di `state.md`, che non ci sono più (0 marcatori `auto:`, 20 `gen:state`); lo stesso vale per la regola 10. La penalità PX da multiclasse e la perdita di livello per la morte di Hella non sono nel registro, e `verifica_px` non le può controllare

### MS-0230 · 2026-11-26 · Tredici card del 26/11 sulle schede: drow, Lythiel, Maewen, sicari del Palio, oggetti di Balvar

- **Data:** 2026-11-26
- **PR:** —
- **ADR:** ADR-0126 ADR-0074 ADR-0105 ADR-0007
- **Temi:** regole caratteristiche drow talenti GS RI corredo tabella 4-23 elfo dei boschi età Lythiel Maewen Zin'thara assassina Lolth sacerdotessa guardia nobile Palio sicari include componenti Balvar oggetti
- **Origine:** riga del 2026-11-26 «Le tredici scelte di Jfs sulle card del 26/11» in `plans/CHANGELOG.md`
- **Testo:** Le domande rimaste aperte dopo la #521 (MS-0227) sono andate a Jfs in due tornate di card il 2026-11-26. Prima tornata, sette card fra le 12:51 e le 12:54 UTC: gli oggetti di Balvar si sfilano «un'azione ciascuno, come l'anello» (ARC07-DEF-4, Scena 8, marca CANONE e niente INFERRED in stampa); Lythiel «elfa dei boschi, mezza età»; i sicari del Palio sono «copia dell'assassina del Bestiario»; guardia nobile «RI 15, via lo scudo», che non era la consigliata; sacerdotessa drow 9 «con Metamagia Divina»; Zin'thara «sì, calcolo e dichiaro» per la riga del corredo; Maewen «GS 11 ovunque, mezza età». Poi il regolista ha ricalcolato le cinque schede in sola lettura su main 912a8a2d e ha trovato altri punti da decidere, chiusi da Jfs fra le 13:15 e le 13:16: per Lythiel si tagliano Concentrazione, Conoscenze e Cavalcare (66 → 55 punti abilità con Int 9) e Arma Focalizzata (arco lungo) sostituisce Critico Migliorato, che chiede BAB +8 e un Ranger 8 lo prendeva al 6° con BAB +6; guardia nobile «CL 4, dichiaro il corredo» (10.730 mo contro 5.600 al livello effettivo 6); sacerdotessa «GS 10 come l'SRD», perché un drow con classi da PG ha GS pari al livello più 1 e la scheda non aveva un Boost log per l'11; assassina di Lolth «correggo, pf 34» (9d6 con Cos 11 non arriva a 40), colto alla sprovvista 20 per schivare prodigioso, incantesimi 4/2 per Int 16; Zin'thara toglie Incantesimi Silenziosi, perché undici DV più i due talenti del Mago ne danno sei. I numeri nuovi: guardia CA 19, contatto 14, colto 15, RI 15; sacerdotessa con Spell Focus (evocation), Extend Spell, Divine Metamagic (Extend Spell) e Combat Casting, intimorire non morti 5/giorno, due incantesimi estesi al giorno; Lythiel For 13 Des 18 Cos 10 Int 9 Sag 15 Car 9, arco +14/+9 (×3), Tiro Rapido +12/+12/+7, Conoscenze (Natura) +7, Cavalcare +11; Zin'thara almeno 36.702 mo contro 35.000 al livello effettivo 13; Maewen a 64 anni è di mezza età (per l'SRD il mezz'elfo lo è da 62) e nessun numero cambia. Il file della sacerdotessa passa a `drow-priestess9-cr10.md`, perché il validatore vuole il GS nel nome, e con lui i rimandi in Armate-COMPOSIZIONE, INCONTRI-VIAGGIO, EVENT-DECK, il catalogo dei mostri, l'impronta delle creature e la baseline dei punteggi. I sicari del Palio prendono il recinto della scheda con `<!-- include: …drow-assassina-lolth-cr10.md#statblocco -->`: `#scheda` falliva perché la parte leggibile dell'assassina non è nella forma ADR-0091, e la quantità, l'obiettivo e le tattiche della stalla restano fuori dall'include. L'incontro passa da «GS 11–12» a EL 12 con i due sicari ed EL 13 con la chierica di §3.2, contando con la DMG (due creature di GS 10 danno GS +2, tre danno circa +3); il veleno della stalla diventa il veleno drow dell'SRD, Tempra CD 13. Allineati la mappa della stalla, il booklet del Palio con il suo HTML, gli echi e l'indice generale. Misure sul ramo dopo il lotto: `verifica_scheda.py` 0 violazioni su 133 schede, `validate_bestiario` ok, `componenti.py --check` ok, `validate_booklets` 22 manifest ok.
- **Trovato nel repo:** `Bestiario/mostri/drow-noble-guard-cr5.md` · `Bestiario/mostri/drow-priestess9-cr10.md` · `Bestiario/mostri/drow-assassina-lolth-cr10.md` · `Bestiario/villain/Zin_thara_Vel_Ryn/zin-thara-vel-ryn-cr12.md` · `Bestiario/png/Lythiel/Lythiel.md` · `Bestiario/png/Maewen/Maewen.md` · `07_il Portale Della Forgia Eterna/ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md` · `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2D-PALIO-STATBLOCCHI.md` · `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/homebrew/PALIO-BOOKLET.hb.md` · `scripts/monster_catalog.yaml` · `scripts/tests/fixtures/impronta-creature.json` · le righe «era:» del 2026-11-26 in ciascuna scheda
- **Fuori dal repo:** `/mnt/project-files/regole-razze-dv-2026-11-20/` (SCELTE-CARD-2026-11-26.md con le tredici scelte e le ore, RICALCOLO-REGOLISTA-2026-11-26.md con il conto riga per riga, PATCH-STATE-MAEWEN-GS11.md con la riga 355 di `state.md`)
- **Solo qui:** Questioni aperte. Le due card rimaste (Zin'thara e veleno) sono chiuse da Jfs alle 18:25 UTC: «Via Focalizzati Superiore» (torna Incantesimi Silenziosi come bonus del Mago, le CD d'illusione scendono di 1) e «Sangue nero e Attacco Mortale» (sangue nero di Lolth sul cavallo, Attacco Mortale con la paralisi sul fantino; il veleno drow resta per le guardie). Prima delle due risposte: Zin'thara: la scelta consigliata, e presa, «via Incantesimi Silenziosi» era sbagliata, perché il talento bonus del Mago al 5° va preso fra metamagia, creazione oggetti e Padronanza degli Incantesimi (SRD), e dei sette talenti solo Incantesimi Silenziosi lo poteva occupare; serve una card nuova su quale talento togliere al suo posto. Veleno della stalla: il veleno drow (Tempra CD 13, privo di sensi) addormenta il cavallo e non spiega il −4 a Cavalcare del cavallo avvelenato (STATBLOCCHI r.110, GIORNO2 r.143, GIORNO3-4 r.98). L'EL degli incontri con la sacerdotessa in `Arco-Post-Hammerfist-INCONTRI-VIAGGIO-CANNATH-VALE.md` r.62 (12) e in `Arco-Post-Hammerfist-P3-BATTAGLIA-FINALE-EVENT-DECK.md` r.135 (14-15) non è stato ricontato con il GS 10: la composizione non è scritta abbastanza per contarlo. Maewen GS 11 in `campaign/state.md` e `state.yaml` arriva solo con la patch sul ramo di gruppo `campaign-group-rumblingstone`, o al prossimo `dm.py session` (ADR-0007): su main resta GS 10. In Lythiel la nota RC-001 del 2026-11-14 a r.235 (Cos 13, pf 44) è superata e sta fuori dal blocco storico: dopo la revisione di Sourcery ha una frase che dà i numeri di oggi e rimanda al blocco storico. Gli HTML dei booklet di ARC-07 non sono rigenerati: sono cambiati solo gli `.hb.md`. Sonjak è GS 13 in `00_Red Hand Of Doom/Armate-COMPOSIZIONE-DETTAGLIATA.md` r.185 e GS 14 nella sua scheda. I due «Drow Assassini» di Salvatore (`Bestiario/villain/Salvatore/Salvatore.md` r.104; «CR 10 ciascuno» in `Arco-Post-Hammerfist-P2C-Salvatore-Mercante-TESTO.md` r.115) non rimandano a una scheda. Dalla revisione di Sourcery sulla #523, già presenti su main e non toccati: nel catalogo dei mostri la voce dei sicari porta «×2» nel nome, perché il catalogo legge il titolo della sezione e non ha un campo per la quantità; le schede dei drow non hanno i metadati di fazione e ambiente che il catalogo potrebbe leggere. Per il DM, prosa dei giocatori: `HOOKS-Tordek-DauthInvitation.md` r.41 chiama Maewen «mezza-elfa anziana», mentre la card del 26/11 la vuole di mezza età; è un box read-aloud e lo cambia solo il DM.

### MS-0231 · 2026-11-26 · Il ritmo della frase al cieco: nessuna differenza, la breve davanti

- **Data:** 2026-11-26
- **PR:** —
- **ADR:** ADR-0093
- **Temi:** prosa cieco ritmo frase case paizo controlli sensi decisione-dm card monologo nomi
- **Origine:** riga del 2026-11-26 «RICERCA-PROSA-PECULIARE» in `plans/CHANGELOG.md`
- **Testo:** cieco A della ricerca sulle tecniche proprie: la frase breve del repo (mediana 11) contro il ritmo delle case (16), su 24 coppie di ARC-08 e ARC-09 riscritte tutte e due. Il DM ha votato il 25 e il 26/11: sulle 20 non di controllo breve 13, lunga 7, Wilson 0,43-0,82, soglia 14 non raggiunta, quindi nessun cambiamento. Controlli 2 su 4: nelle coppie 1 e 7 il DM ha scelto la versione con un senso in meno. Card del 19/11: tecnica 3 (monologo) resta uso della casa; dei cieco si fa solo A. Card del 25/11: i luoghi si chiamano come nella Cannath Vale (Lhesper, Lhespenbog, Rethmar), sostituzione a un thread a parte.
- **Trovato nel repo:** `plans/esperimenti/prosa-cieco/ESITO-RITMO-2026-11-26.md` · `plans/esperimenti/prosa-cieco/ritmo-2026-11-19/` · `plans/RICERCA-PROSA-PECULIARE-2026-11.md` §8
- **Solo qui:** `cieco_versioni.py esito` conta i controlli nel totale e scrive «nuova 9 · vecchia 15 su 24, soglia 17»: il conto valido è sulle 20 non di controllo. `verdetto_misurato` decide già con un solo senso di differenza, e i due controlli smentiti dicono che è troppo fiducioso: da rivedere con un cieco apposta, non ora. Il DM ha trovato oscure due frasi dei master, «marciano anche da fermi» (ARC08-DEF-1 Fase 3) e «prende la luce delle torce e la tiene» (ARC08-DEF-2 Scena 9), da correggere una per una col suo sì. Rhest compare 255 volte in 48 file, Blackfens 43 in 17, Brindol 122 in 22 (conteggio del 25/11).
### MS-0232 · 2026-11-21 · Il giocato arriva sul ramo di gruppo con un agente e una misura: sincronia_giocato, il registro dei rami, il cancello del canone

- **Data:** 2026-11-21
- **PR:** #515
- **ADR:** ADR-0149
- **Temi:** ramo-di-gruppo giocato canone sincronia merge push fast-forward patch campi-aperti agenti cancello hook pretooluse github mcp workflow decisione-dm misura
- **Origine:** riga del 2026-11-21 «Lotto G, ADR-0149 (proposta), il giocato arriva sul ramo di gruppo con un agente e una misura» in `plans/CHANGELOG.md`
- **Testo:** il 21/11 si è scoperto che `campaign-group-rumblingstone` era fermo al 12/10 (`ce345991`, sessione 4), mentre la memoria del lavoro diceva «fermo al 25/09»; il primo conto del mattino dava 1.387 commit di main mancanti e quattro patch del giocato ferme dal 05/11. Misura storica ricostruita su `ce345991` con l'ora al 21/11 06:00: esito 1, S2 1.398 commit di main mancanti con il più vecchio da 41 giorni, S3 sette patch ferme fra 381 e 955 ore, S5 la serata del 20/11 non registrata. Il thread «Preparare i booklet di ARC-07» ha poi spinto a mano sul ramo: il push diretto è la scelta di Jfs del 21/11, passata dal coordinatore, e vale per il modo di spingere, non per il contenuto. Catena seguita: `sviluppatore` in due giri, poi `custode-canone`, che ha dato 3 🔴 (le patch dei thread prese per decisioni del DM; il merge «tieni il ramo» che perdeva correzioni legittime di main come `eba5fee00` Tempestas GS 15, `870c27af3` la CAR di Thorik e `c4956fff3` PG e schede; il cancello aggirabile con `HEAD`, `-C`, `sh -c` e gli strumenti MCP) e 6 🟡, poi le correzioni, poi `autore-documenti`. Decisioni: un agente con un solo compito, `sincronizzatore-giocato`; il canone resta di Jfs e una patch di thread non è una sua decisione, la riga che chiude un campo cita la marca `[CANONE — DM AAAA-MM-GG, codice]`; merge blocco per blocco (vince main nel `png` di `state.yaml` e nelle correzioni approvate, vince il ramo nel giocato, lo stesso record cambiato dai due lati va al DM); push solo fast-forward; `dm.py session end --yes` vietato all'agente; workflow del lunedì a parte perché `ci.yml` non ha un trigger `schedule`. Misura sul ramo vivo `8b3441e5f` dopo le correzioni: esito 0, gialli S2 18 commit di main mancanti, S6 la patch «Sessioni 5 e 6» chiude 27 campi e 19 senza decisione datata, S6 la patch «Sessione 7 risposte del DM» 3 su 5 senza decisione, S4 10 campi aperti; prova di merge in un clone temporaneo pulita, `--dopo-merge` senza righe perse. Suite: 3.519 passati, 17 saltati, 1 fallito (`test_verifica_sezione6::test_oggi_e_verde`, l'attesa a 99 norme in §6.2, portata a 100 nel commit della documentazione)
- **Trovato nel repo:** `scripts/sincronia_giocato.py` · `scripts/tests/test_sincronia_giocato.py` · `plans/rami-di-gruppo.json` · `scripts/instradamento_agenti.py` · `scripts/tests/test_instradamento_agenti.py` · `scripts/campaign_branch.py` · `.claude/agents/sincronizzatore-giocato.md` · `.claude/agent-evals/sincronizzatore-giocato/` · `.github/workflows/sincronia-giocato.yml` · `plans/adr/ADR-0149-il-giocato-arriva-sul-ramo-di-gruppo-con-un-agente-e-una-misura.md`
- **Solo qui:** `custode-canone` lavora in sola lettura; dopo le correzioni del 21/11 ha rilanciato la verifica il 26/11 (secondo e terzo giro, sotto). I 19 e i 3 campi chiusi senza decisione sono domande per Jfs da portare su card. Limiti: il cancello legge un comando alla volta (un push a main dopo un commit di canone in un'altra chiamata, uno script su file o un alias passano); S7 confronta righe, non record; la decisione si riconosce solo nella forma con data ISO; l'età di una patch viene dal `mtime` e una copia sul mount la ringiovanisce; le A/B dei cinque casi non sono state eseguite e in `ESITI.jsonl` non c'è un esito dell'agente; l'agente è in testing (l'hook lo suggerisce, nessun cancello lo pretende). L'agente esiste solo dopo il merge della #510, della #512 e della PR di ADR-0149. Il numero ADR-0149 non è scritto in `plans/adr-prenotati.json`: va dichiarato nella PR. Agente, registro delle norme, Playbook e guida prescrivono la marca CANONE di `docs/reference/GUIDA-MARCATURE.md`. Secondo giro di `custode-canone` il 2026-11-26 sulla testa 72172c106: i tre 🔴 erano chiusi solo in parte. S6 accettava qualunque riga con «DM» e una data (passava «proposta del thread, da mostrare al DM, 2026-11-21»): ora vuole solo la marca CANONE, codice facoltativo. S7 non vedeva un merge «union» che tiene GS 14 accanto a GS 15: ora controlla anche le righe tolte da main, contate per file. Il cancello lasciava passare i refspec a glob, `--prune`, `merge_pull_request` e `update_pull_request_branch`: ora li ferma, e per le PR legge base e head con `gh api`. Restano fuori, dichiarati: alias di git, `eval`, `gh api -X DELETE`. Terzo giro di `custode-canone` sulle correzioni: i tre 🔴 chiusi, nessun 🔴 nuovo; note: la marca col trattino semplice o col punto e virgola viene rifiutata (domanda al DM, non passaggio), il timeout di `gh api` è sceso a 5 s, sotto i 10 dell'hook


### MS-0233 · 2026-11-26 · Grimjaw rinforzato con l'opzione A e i quattro punti aperti del Palio

- **Data:** 2026-11-26
- **PR:** —
- **ADR:** ADR-0118 ADR-0091 ADR-0109
- **Temi:** regole Grimjaw boosting Robustezza Migliorata Guerriero GS EL simulatore pregen ARC-08 Morale pozione Palio sangue nero veleno cavallo fantino stalla
- **Origine:** riga del 2026-11-26 «Grimjaw rinforzato e i quattro punti aperti della #523» in `plans/CHANGELOG.md`
- **Testo:** Grimjaw era rimasto fuori dalla #523 (MS-0230). Con la serie d'élite più orog della card del 20/11 scendeva da 178 a 100 pf, e la CA 27 della card contava Schivare, illegale con Des 10. Tre card di Jfs del 2026-11-26, fra le 20:51 e le 20:52 UTC: «Anello +1, CA 27» (Volontà di Ferro al posto di Schivare, anello di protezione +1, contatto 11); «Lo rinforzo col boosting», proposta coi numeri prima di scrivere; «Pozione e fuga sotto 50». Il regolista ha proposto tre opzioni legali, con un simulatore reso parametrico che con i numeri di oggi rifà `esito_rampa_chiusa.md` byte per byte. Alle 21:10 Jfs ha scelto la A: Orog Guerriero 11 / Signore della Guerra 3, Robustezza Migliorata `[Private source — Complete Warrior]` al posto di Incalzare Potenziato, 122 pf (14d10+45; 150 in Furia), spada +24/+19/+14 (1d10+10), Presenza CD 19, GS 15, EL 15,6 con il tetto APL+4 a 16. La soglia di fuga del libretto è metà dei pf: ora 61, e la ritirata a un quarto, 30. La pozione la beve dopo aver ripiegato, come in DEF-2 («beve solo quando è già fuori»): bere sul posto provoca attacchi d'opportunità e nella prova lo portava a 0 pf 43 volte su cento. A rampa chiusa con Borin e Yrsa: ripiega 54, a 0 pf 19, un eroe a terra 73; a 178 pf, la versione accettata, erano 62 · 8 · 82, a 100 pf 53 · 27 · 67. Scartate: l'archetipo Avanzato di PF1e (a 0 pf 8 ma tutti e due i nani a terra 56 su cento), Avanzato con Robustezza Migliorata, due livelli di classe (EL 16,5), altri oggetti, un punto eroe a Grimjaw (DEF-2: i PNG non ne hanno). Dopo la #523 il custode del canone ha trovato quattro punti sul Palio, andati a Jfs su quattro card e chiusi alle 21:23-21:24: «Due dosi per ucciderlo» (una dose di sangue nero toglie al massimo 12 di Costituzione, un cavallo leggero ne ha 13); «Ai tiri di Zona in corsa», come STATBLOCCHI §2; «Sì, mappa e Poste», con la posta del fantino rapito legata all'Onore del Fantino; «Homebrew fuori corredo», il sangue nero è un veleno della casa senza prezzo e fuori dal bottino.
- **Trovato nel repo:** `Bestiario/villain/Generale_Grimjaw.md` · `08_*/ARC08-01*`, `ARC08-02*`, `ARC08-03*`, `ARC08-DEF-1*`, `ARC08-DEF-2*` · `plans/esperimenti/scontri-epici-pregen-2026-11-25/simula_scontri_epici.py` e i quattro `esito_*.md` · `Bestiario/mostri/drow-assassina-lolth-cr10.md` · `09_…/Arco-Post-Hammerfist-P2D-PALIO-GIORNO2-PARTITI-CENA-SABOTAGGI.md` · `09_…/Arco-Post-Hammerfist-P2D-PALIO-MAPPE.md` · `stalla-assalto-drow.svg` · il booklet del Palio · le due guide DM della Corona e `PG/Artefatti/LaCorona_di_Adamantio-DM.md`
- **Fuori dal repo:** `/mnt/project-files/regole-razze-dv-2026-11-20/grimjaw-boost/` (proposta, simulatore parametrico, schede di prova, risultati), `SCELTE-CARD-2026-11-26.md` con le ore delle card
- **Solo qui:** Questioni aperte. Restano INFERRED i tiri salvezza del Signore della Guerra e i punti abilità di Grimjaw (Intimidire +16, Cavalcare +3, Ascoltare e Osservare −1). La pagina di Robustezza Migliorata in Complete Warrior non è verificata. Domanda al DM in un commento di DEF-2 «Quando smette»: se Grimjaw si ritira del tutto, la sua carta torna il Giorno 3? Il simulatore non modella la pozione, perché la beve fuori dalla rampa. Il custode del canone ha trovato copie vecchie fuori dall'elenco del regolista, e sono allineate: la Scena B delle due guide DM della Corona e di `LaCorona_di_Adamantio-DM.md` (Guerriero 11, GS 15, PF 122, CA 27, TS +14/+6/+7, Presenza CD 19); le due schede del giocatore della prova di risveglio, toccate solo nei numeri (GS 15, PF 122, CA 27); l'EL delle guardie nere con Grimjaw (16 in tutti e due i casi); `campaign-story-arcs.md` della skill di campagna; la frase di Krusk «GS 14 come il generale Grimjaw». Due date semplici nel testo stampato di DEF-2 sono passate in un commento. Resta com'è `campaign/lore/campaign-chronicle.md` r.350 (Fighter 10, CR 14), perché è la cronaca del gruppo. Nel Boost log la riga del 20/11 (178 → 100 pf) era una proposta mai arrivata su main: ora lo dice. Palio, ancora aperti per il DM: nella mappa della stalla non c'è un segnalino per il fantino, cambia solo la legenda; in GIORNO2 il rapimento lo tentano i rivali (§3.2, se la corruzione fallisce) e i drow (§3.3), e non è scritto se i due si escludono; se il fantino è un PG (AVVENTURA §4), «fantino di riserva» vuol dire che quel PG resta fuori dalla corsa. Le due dosi che uccidono il cavallo sono una regola della casa: per l'SRD due dosi da 1d6/1d6 di Costituzione non uccidono sempre un cavallo leggero, e ora il testo lo dice. `campaign/OGGETTI-DELLA-CAMPAGNA.md` non elenca l'anello di protezione +1, che non è un oggetto unico. `verifica_scheda.py` salta Grimjaw perché il file non ha `-crN` nel nome: il regolista l'ha verificato su una copia, con 0 violazioni. L'esempio in `test_conformita_statblocchi.py` r.458-461 usa ancora i numeri vecchi, coerente con sé stesso.

### MS-0234 · 2026-11-26 · Le quindici domande aperte dei pregen decise dal DM

- **Data:** 2026-11-26
- **PR:** #525
- **ADR:** —
- **Temi:** arc08 pregen punto eroe movimento attacco comandante abbattuto grimjaw gorthak troll capitano rampa scala fauci tetto inferred card
- **Origine:** riga del 2026-11-26 «Le quindici domande aperte dei pregen decise dal DM» in `plans/CHANGELOG.md`
- **Testo:** Dopo la #517 Jfs ha chiesto che cosa fossero le 38 domande INFERRED aperte. Il riferimento di `docs/audit/inferred-baseline.json` su main diceva 14, ma il conto rifatto su 912a8a2d ne dava 23: il riferimento era rimasto indietro, e la #517 ne aveva aggiunte 15, non 24. Le 15 sono andate a Jfs su card, una alla volta, il 26/11 fra le 20:35 e le 20:47 UTC. Punto eroe (`ARC08-DEF-1`, Scena 8, ora «Regole decise dal DM»): chi compra l'azione di movimento e muove per arrivare fa un attacco solo (contro la consigliata); lo spendono solo i giocatori; nel round di battaglia vale solo sul d20 del gesto Combattere. Il simulatore lo segue con una prova nuova: la colonna «movimento» di `esito_punto_eroe.md` dà le cifre di oggi, perché in questi duelli il movimento comprato non porta niente; gli altri tre esiti sono identici byte per byte. Comandante abbattuto (`ARC08-DEF-2` §0-bis): il −3 non tocca i dadi del libretto; al posto di Grimjaw il capitano hobgoblin GS 8, che esce al round 13; senza Grimjaw la Sessione 3 chiude sulla caverna liberata; senza Gorthak nessun sostituto ai round 6-10; i troll lasciano il ponte come nella fuga; il −3 sostituisce il −2 dei logorati, con due abbattuti −5; il corredo si prende a scontro chiuso e lo tiene la rocca; il comandante vivo a terra non agisce, si finisce o si lega e non si interroga quella sera. Grimjaw: la rampa chiusa si passa anche con Acrobazia CD 25 o travolgendo (SRD), non volando né saltando, e le prove non contano queste due strade; sulla scala la guardia sta chiusa come sulla rampa. Fauci sfonda il tetto di pietra in due round (circa 36 danni netti a round contro 45 pf a quadretto) e in quei round chi è sul bastione lo attacca. Box del Consiglio: al voto cieco (Y 1, X 2, Z 3) vince il box in cui il Re guarda ciascuno senza nominarlo, che vale per qualunque quattro dei sei; scartati l'originale coi quattro epiteti del 21/10, che Jfs nota non regge se cambiano i pregen, e quello con una riga per eroe. Se Borin non è fra i quattro, il Re guarda chi ha preso la sua squadra, Yrsa o Ragnhild (card delle 21:21). INFERRED aperti 38 → 23. Dopo la #526 (Grimjaw rinforzato) il ramo è stato riallineato: gli altri tre esiti sono quelli di main byte per byte, e nella colonna «movimento» di `esito_punto_eroe.md` anche Grimjaw dà le cifre di oggi (rampa chiusa 54, 19, 73; aperta 70, 22, 28). Il «Quanto pesa» di `ARC08-DEF-2` su main dava ancora le cifre di Grimjaw di prima della #526 (79, 67 invece di 82): corretto qui in 64 e 57 invece di 73, a rampa aperta 12 e 13 invece di 28. La #526 porta 6 INFERRED nuovi (Signore della Guerra di Grimjaw: punti abilità e TS, ognuno in `ARC08-01`, `ARC08-02` e nella scheda): dopo il riallineamento gli aperti sono 29.
- **Trovato nel repo:** `08_La Battaglia Di Hammerfist/ARC08-DEF-1-OMBRA-SULLA-MONTAGNA.md` · `08_La Battaglia Di Hammerfist/ARC08-DEF-2-TRE-GIORNI-DI-SANGUE.md` · `plans/esperimenti/scontri-epici-pregen-2026-11-25/` · `docs/audit/inferred-baseline.json`
- **Fuori dal repo:** `/mnt/project-files/ponte-arc07-arc08-2026-11-25/DOMANDE-AL-DM.md`
- **Solo qui:** il paragrafo «Gorthak abbattuto» di `ARC08-DEF-2` resta marcato provvisorio per la parte sui fronti del Cancello, che nessuna card ha toccato. Restano aperte 23 domande: 7 di ARC-08 su Fauci (tre scritte due volte in `ARC08-01` e `ARC08-02`, più pergamene e pozioni) e 16 di altri archi e del Bestiario, che non vengono da questo lavoro. Da fare: il libretto `ARC08-18` r.154-156 e §6, che dice ancora che un comandante non muore.

### MS-0235 · 2026-11-20 · Le introduzioni dei capitoli si confrontano con gli AP, e S1 misura quello che si legge

- **Data:** 2026-11-20
- **PR:** —
- **ADR:** ADR-0122, ADR-0147
- **Temi:** stampa introduzione capitolo s1 booklet volume standard misura tabelle mobili burnt offerings red hand of doom
- **Origine:** riga del 2026-11-20 «ADR-0122, S1: le introduzioni dei capitoli VIII e X» in `plans/CHANGELOG.md`
- **Testo:** Nella serata di ARC-07 i capitoli d'atto sono letti dal master per `sezioni`, e il master non ha un testo fra il titolo del capitolo e la prima sezione. L'introduzione sta quindi in un file a parte, che la chiave `apertura` del manifest stampa in testa al capitolo. Jfs ha chiesto di confrontarla con gli AP. In *Burnt Offerings* le introduzioni delle parti sono lunghe (290-990 parole) perché portano l'antefatto e le vie d'ingresso; in *Red Hand of Doom* sono un paragrafo. Le nostre stanno in mezzo, circa 200 parole, con quello che serve al DM che apre il capitolo al tavolo: che cosa succede, chi vuole che cosa, da dove arrivano i PG e che cosa della notte pesa adesso, come finisce, che cosa tenere a portata. Poi, con la scelta di Jfs «Solo i capitoli di gioco», lo stesso schema per V, VI e VII, e uno più corto per XI e XIII, che si leggono a serata finita. In V e VI il riquadro «Chi si incontra in questo capitolo» stava in testa, prima del testo del master: l'introduzione ora gli va davanti, come negli AP, dove il capitolo si apre con la prosa e poi presenta chi c'è. Lavorando alla misura è venuto fuori che S1 sbagliava in due modi. Trovava il titolo del capitolo dove la pagina lo ripete. E prendeva la didascalia della tabella mobile, che ha lo stesso testo del sottotitolo, per il sottotitolo. Con la versione nuova, che segue l'ordine di lettura e il segnalibro e salta le tabelle mobili, anche la Regia risulta avere un'introduzione, e main passa da 1/17 a 2/17 senza cambiare un testo. Poi i due ciechi del 20/11. Il primo giro, più corto e meno contabile, ha vinto 9 a 0, ma Jfs l'ha trovato ancora «da ragioniere». Il secondo ha messo in ogni introduzione un box per i giocatori nel registro del trailer (la scritta che scorre di Guerre stellari, l'apertura a freddo dello Star Trek di Abrams), ha tolto mappe e tacche dalla prosa e ha aggiunto le note di livello e PX, generiche come negli AP Paizo: ha vinto 8 a 1. Ha perso l'VIII, la cui versione del primo giro conteneva però le righe che Jfs voleva togliere; la scelta è su una card. Le skill di stile non avevano una regola sull'estro: è nata la §2-quater di `read-aloud-adulti.md`, misurata da `misura_craft --apertura`. L'emozione la misura solo il cieco: lo strumento conta quello che la spegne (la contabilità, le cifre) e quello che la porta (le parole di percezione). I box per i giocatori in apertura di capitolo divergono dagli editori: Paizo non li ha, *Red Hand of Doom* ne ha uno solo; entrano per l'ADR-0145 perché il DM li ha scelti alla cieca.
- **Trovato nel repo:** `scripts/misura_distanza_pagine.py` · `scripts/dmcore/testo.py` · `07_il Portale Della Forgia Eterna/homebrew/sessione-notte-e-alba/apertura-VIII.md`
- **Solo qui:** le tabelle dentro un capitolo galleggiano a fine capitolo, per questo le note dei PX sono elenchi; il cieco del secondo giro non era cieco del tutto, perché solo il secondo giro aveva il box; restano senza introduzione i capitoli di preparazione e di consultazione, per scelta di Jfs; il numero MS va rinumerato da chi entra dopo; le tabelle che `find_tables` non vede si riconoscono da una regola sulle celle, che su un PDF diverso dal nostro tema può sbagliare

### MS-0236 · 2026-11-27 · Il fantino entra nella mappa della stalla del Palio

- **Data:** 2026-11-27
- **PR:** #527
- **ADR:** ADR-0109
- **Temi:** Palio stalla mappa fantino segnalino legenda drow assalto
- **Origine:** riga del 2026-11-27 «Il fantino nella mappa della stalla del Palio» in `plans/CHANGELOG.md`
- **Testo:** Con la #526 (MS-0233) il fantino era entrato come obiettivo dei drow solo nella legenda della mappa della stalla e nelle Poste, senza un posto sulla mappa. Codex l'aveva segnalato come P2. La card a Jfs «Dove dorme il fantino la notte dell'assalto» ha avuto risposta il 2026-11-27 alle 05:19 UTC: «Nella stalla, accanto al box». La mappa ha ora un segnalino F a destra del box, con l'etichetta «fantino» in corpo 10 (in corpo 9 `misura_stampa` contava un testo sotto il minimo, 98 contro il tetto di 97), e la legenda e MAPPE lo nominano. Il cartografo, rileggendo la mappa resa, ha trovato che la legenda era larga 745 px su una tela di 640, così la voce «F = fantino» non si vedeva, e che la legenda si accavallava con l'etichetta della porta: la tela è passata a 530 px di altezza, con legenda e tattica su due righe ciascuna.
- **Trovato nel repo:** `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/P2D-Palio-Allegati/mappe/stalla-assalto-drow.svg` · `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2D-PALIO-MAPPE.md` · `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/homebrew/PALIO-BOOKLET.hb.md`
- **Fuori dal repo:** `/mnt/project-files/regole-razze-dv-2026-11-20/SCELTE-CARD-2026-11-26.md`
- **Solo qui:** Restano aperti per il DM, come in MS-0233: se il rapimento dei rivali (GIORNO2 §3.2) e quello dei drow (§3.3) si escludono, e che cosa vuol dire «fantino di riserva» quando il fantino è un PG. Il custode del canone aggiunge che se il fantino ha ceduto alla corruzione o è già stato rapito dai rivali (GIORNO2 §3.2) quella notte non è nella stalla, e che `Arco-Post-Hammerfist-P2D-PALIO-DM-MASTER-REFERENCE.md` r.150-151 mette corruzione e assalto drow nell'ordine inverso rispetto a GIORNO2. Card del 2026-11-27 alle 06:23 UTC, «Ordine di GIORNO2»: la griglia dei milestone del DM-MASTER-REFERENCE ora mette la corruzione alla Cena e l'assalto drow nella notte. E se il fantino è un PG, «dorme nella stalla» decide per il giocatore (AVVENTURA r.263, STATBLOCCHI r.158). MAPPE r.83 resta assoluta finché il DM non sceglie.
### MS-0237 · 2026-11-27 · La documentazione segue la struttura, e il cancello della catena legge la trascrizione

- **Data:** 2026-11-27
- **PR:** #530
- **ADR:** ADR-0153, ADR-0146
- **Temi:** documentazione indici agenti cancello catena trascrizione cricchetto debito ci hook
- **Origine:** riga del 2026-11-27 «ADR-0153 (proposta), la documentazione segue la struttura» in `plans/CHANGELOG.md`
- **Testo:** L'audit del 27/11 ha guardato le 14 PR unite dopo la #510. Quattro aggiungevano struttura (#508, #510, #512, #515) e gli indici non l'avevano seguita: `AGENTS.md` non nominava nessuno dei 13 agenti, `docs/INDEX.md` non nominava tre script della #510 né i workflow, `ARCHITETTURA.md` si fermava ad ADR-0126, `scripts/README.md` diceva «five skills». `autore-documenti` è dichiarato nel corpo di 9 PR su 14 (#512 #515 #516 #517 #518 #520 #521 #522 #524), non in #507 #508 #523 #525 #526, con 0 deroghe; i registri `.claude/.uso-*.jsonl` sono in `.gitignore` e muoiono con il container, quindi nessuna prova resta. La causa per cui il blocco della riga «Catena:» non fermava niente: il messaggio di avvio del thread, con la nota del coordinatore e la catena, è nella trascrizione una riga `type: "user"` con `isMeta: true`, non un prompt inviato, e UserPromptSubmit non scatta; il registro resta vuoto e `git push --dry-run` passava con «nessuna catena scritta nelle istruzioni». Dalla #510 il cancello non ha mai potuto fermare un thread avviato così. Ora `decidi_cancello` usa il registro, poi la trascrizione (solo testo dei messaggi utente, `isMeta` compresi, mai `tool_result` né `isSidechain`). Il secondo pezzo è `documentazione_allineata.py`: agente → `AGENTS.md`, script di primo livello e workflow → `docs/INDEX.md`, script di un hook → `GUIDA-CONFIGURAZIONE-CLAUDE.md`, ADR tramite `validate_docs.indice_adr()`. In CI sulle PR boccia l'elemento nuovo non citato; `--debito --check` tiene il resto sotto un tetto che scende. Prova retroattiva: #510 15 elementi scoperti (12 agenti e i tre script), rossa; #512 0, verde; #515 2 (`sincronizzatore-giocato`, `sincronia-giocato.yml`), rossa. Debito da 127 su main 076a74d1 (109 script, 13 agenti, 4 workflow, 1 hook, 0 ADR) a 106, tutti script vecchi; tetto da 127 a 106. Per gli script la scelta è stata tenere `docs/INDEX.md` come indice di quelli nuovi e lasciare i vecchi al cricchetto; l'alternativa, misurare contro il registro generato `docs/tools/README.md`, avrebbe dato debito 18 subito ma non avrebbe preso i tre script della #510, che il registro cita in automatico dal manifest. Poi Jfs ha scelto sulla card l'opzione B, «CI più routine settimanale», attivata in modo smart e con il costo misurato. La A da sola non bastava: vede gli elementi nuovi non citati, non un documento che resta indietro, e `ARCHITETTURA.md` era ferma ad ADR-0126 mentre entravano 22 ADR senza che nessuna PR aggiungesse un elemento da citare lì. `--attiva --json` gira in circa 0,35 s nella routine del lunedì «Audit settimanale PR e decisioni», che c'era già; solo se `attiva` è vero la routine chiede al coordinatore un thread «Aggiornare la documentazione» con `Catena: autore-documenti` e la lista `lavoro`. Regole: (a) debito oltre il tetto, (b) agente, workflow o hook scoperto, (c) ARCHITETTURA indietro di 3 ADR o di uno con più di 14 giorni, (d) indice fermo da 30 giorni mentre entrano elementi del suo tipo. Sul ramo dà false; su main 076a74d1, con il tetto a 106, true per (a), (b) e (c), e il lavoro elencato per (b) è quello fatto in questa PR (13 agenti, 4 workflow, l'hook). Il costo di un'attivazione grossa, misurato su questa PR: 174.239 token di sottoagente, 45 chiamate, 6 min 19 s.
- **Trovato nel repo:** `scripts/instradamento_agenti.py` · `scripts/documentazione_allineata.py` · `scripts/tests/test_documentazione_allineata.py` · `scripts/tests/test_instradamento_agenti.py` · `plans/debito-documentazione.json` · `/mnt/project-files/agenti-2026-11-20/GUIDA-COORDINATORE.md` · `/mnt/project-files/documentazione-automatica-2026-11-27/AUDIT.md`
- **Solo qui:** nessuna sessione programmata nuova e nessun workflow nuovo (`milestone.yml` di ADR-0152 arriva con la #528); il costo di un'attivazione piccola non è misurato; in un clone shallow (d) non giudica gli hook; (c) guarda solo il numero di ADR più alto citato, quindi §14.1 la spegne pur citando sei ADR su 22; il cancello controlla che un elemento sia citato, non che la descrizione sia buona; la correzione della catena è provata su una sola trascrizione reale; in CI non ci sono agenti, il messaggio rosso dice al thread di chiamare `autore-documenti`; i 106 script vecchi restano debito; ADR-0151 (custode della memoria) e ADR-0152 (`milestone.yml`, che leggerà `--debito --json`) sono in thread paralleli e i numeri 0150-0152 non sono prenotati in `plans/adr-prenotati.json`; voce rinumerata da MS-0236 a MS-0237 dopo il merge della #527
### MS-0238 · 2026-11-27 · La memoria del progetto ha uno specchio e un custode

- **Data:** 2026-11-27
- **PR:** —
- **ADR:** ADR-0151 ADR-0127 ADR-0137 ADR-0138 ADR-0139 ADR-0146 ADR-0099
- **Temi:** memoria memoria-progetto specchio istantanea custode agente custode-memoria hook merge scrittura archivia verifica coda tetto dati-personali redigi
- **Origine:** riga del 2026-11-27 «ADR-0151 (proposta), la memoria del progetto ha uno specchio e un custode» in `plans/CHANGELOG.md`
- **Testo:** Il 27/11 il coordinatore ha riscritto la riga di stato di `MEMORY.md` senza archiviare quella vecchia; l'unico fatto perso, l'ordine del voto cieco sui box del Consiglio, è stato recuperato in coda. Jfs ha chiesto nello stesso giorno un agente che porti la memoria storica dal progetto al repo, risponda agli altri agenti da memoria del progetto e memoria storica, tenga una copia della memoria nel repo, e un obbligo (regola o hook) di chiamarlo prima del merge. Fatto scoperto nell'audit: nei thread la memoria è una cartella di file (`/tmp/claude/memory/team/<mount>`, da `CLAUDE_COWORK_MEMORY_PATH_OVERRIDE` e `CLAUDE_MEMORY_STORES`), 87 file sincronizzati, quindi un hook del repo vede le scritture del thread; quelle del coordinatore passano da strumenti suoi che nessun hook del repo vede. Misure su main `076a74d1`: `MEMORY.md` 15.324 byte con tetto 12.288; coda `--check` 5 difetti in un file; `--confronta-memoria` 152 righe con gettoni assenti dal repo; 5 file su 87 con dati personali e repo pubblico; togliendo una alla volta le 56 righe di `MEMORY.md`, 44 risultano archiviate e 12 no. Decisioni: specchio con istantanee complete fuori dal repo, prima presa il 27/11 alle 06:17 UTC (`20261127T061735Z`), termini riservati in `RISERVATI.txt` fuori dal repo; `verifica` con gettoni e parole (al più 2 sparite, o il 70% in una voce); `archivia` come rimedio; `cerca` da tre fonti; dal server MCP solo `cerca` e `verifica` (`specchia`, `archivia`, `redigi` in `mcp_vietati`). Canali (agente `piattaforma`, ADR-0099): test e smoke stable subito, i due hook in testing; l'hook di merge blocca solo per righe tolte non archiviate o `MEMORY.md` oltre 16.384 byte, tetto di 12 KB e difetti della coda sono avvisi; l'hook di scrittura avvisa con `additionalContext`. Promozione dell'hook di scrittura a bloccante non prima del 2026-12-12, con almeno 10 eventi in `.claude/.custode-memoria.jsonl`, zero falsi avvisi non spiegati, p95 sotto 1 s e l'ok del DM. Tempi: merge mediana 129 ms (massimo 228), scrittura 45 ms fuori dalla memoria e 89 ms dentro, timeout 10 s. Test: 27 nuovi; suite 3.588 passati e 19 saltati; `gate_locale --pre-push` 54 passi verdi; `tools_manifest --check` 155 conformi; `prove_skill controlla --agenti` 44 casi per 14 agenti.
- **Trovato nel repo:** `scripts/memoria_custode.py` · `scripts/tests/test_memoria_custode.py` · `.claude/agents/custode-memoria.md` · `.claude/agent-evals/custode-memoria/` · `.claude/settings.json` · `plans/adr/ADR-0151-la-memoria-del-progetto-ha-uno-specchio-e-un-custode.md`
- **Fuori dal repo:** `/mnt/project-files/custode-memoria-2026-11-27/AUDIT.md` · `/mnt/project-files/memoria-progetto-specchio/istantanee/` · `/mnt/project-files/memoria-progetto-specchio/RISERVATI.txt`
- **Solo qui:** Scelte di Jfs sulle due card del 2026-11-27: copia della memoria redatta nel repo (`plans/memoria-progetto/`, prima copia in questa PR: 87 file, 25 righe riservate) con quella completa nelle istantanee in `/mnt`; hook di merge bloccante. Scartate la copia solo in `/mnt`, quella integrale (repo pubblico) e il solo avviso. Buchi dichiarati: `gh pr merge` da Bash e il merge dall'interfaccia di GitHub non passano dall'hook; le scritture del coordinatore si vedono solo alla verifica successiva; un thread può essere fermato per righe tolte da altri (rimedio: `archivia`); un hook in timeout o in errore lascia passare il merge. Delle 56 righe di `MEMORY.md` del 27/11, 12 fermerebbero un merge se tolte senza archiviarle. Residuo per `integratore-dm`: il messaggio di rifiuto S-7 di `scripts/mcp_server.py` è scritto per `prove_skill` e per i comandi vietati di `memoria_custode` dice una cosa falsa. Il numero MS va rinumerato al merge, perché altri thread aggiungono voci; ADR-0150 è della PR aperta #519.

### MS-0239 · 2026-11-27 · La milestone pronta si misura su main: registro, rilevatore, workflow del lunedì

- **Data:** 2026-11-27
- **PR:** #528
- **ADR:** ADR-0152 ADR-0099 ADR-0100 ADR-0149 ADR-0146
- **Temi:** milestone roadmap rilascio piattaforma agente workflow lunedì routine testing stable issue registro criteri decisione-dm card
- **Origine:** riga del 2026-11-27 «P12, ADR-0152 (accettata), la milestone pronta si misura su main» in `plans/CHANGELOG.md`
- **Testo:** Jfs ha chiesto il 27/11 se l'agente `piattaforma` scatta da solo quando una milestone è raggiunta. Audit: le cinque milestone (v1.1.0…v1.5.0, tutte aperte) esistono solo su GitHub, con i criteri in prosa nella descrizione e in uno specchio della roadmap fuori dal repo; nessuno script li misura; l'agente parte solo se il messaggio contiene parole come «rilascio» o «roadmap» (`PAROLE_AGENTE` in `scripts/instradamento_agenti.py`); le dieci PR unite dal 25/11 (#516-#526) non hanno milestone. Scartato un hook: gira solo in una sessione, non vede un merge fatto fuori né un criterio che diventa vero senza merge, e non apre un altro thread. Scelta: registro versionato `plans/milestone.json`, rilevatore `scripts/milestone_pronte.py`, workflow `.github/workflows/milestone.yml` su push a main e lunedì 06:35 UTC. Il segnale arriva alla routine «Audit settimanale PR e decisioni» (lunedì 08:47 ora di Roma), che lancia `--pronte` e chiede al coordinatore un thread `piattaforma` → `sviluppatore` → `autore-documenti` per ogni versione pronta; la scelta è su card a Jfs (routine del lunedì consigliata, controllo giornaliero, solo hook). Esito del 27/11: nessuna milestone pronta; v1.1.0 ferma su `readme-adr` (README 123 ADR, sul disco 145), `fatto-guide` (conferma del DM), `fatto-adr-stato` (ADR-0119, 0120, 0121 «proposta»). Misura: 2,6 s, `--check --solo-integrita` 0,06 s; test raccolti 3.579 → 3.605. Catena: `piattaforma` (audit e criteri di promozione), `sviluppatore` (script, test, workflow), `autore-documenti`; la voce del manifest l'ha incollata il thread.
- **Trovato nel repo:** `plans/milestone.json` · `scripts/milestone_pronte.py` · `scripts/tests/test_milestone_pronte.py` · `.github/workflows/milestone.yml` · `plans/adr/ADR-0152-la-milestone-pronta-si-misura-su-main.md` · `docs/how-to/RILASCIO.md` · `plans/PIANO-PIATTAFORMA-DI-SVILUPPO.md` P12
- **Solo qui:** il numero ADR-0152 non è in `plans/adr-prenotati.json` (0150 della #519, 0151 del thread del custode della memoria, nessuno su main): va dichiarato nella PR. Il prompt della routine del lunedì lo cambia il coordinatore dopo il sì di Jfs, fuori dal repo. Quali ADR in quale milestone l'ha dedotto `piattaforma` dalle PR assegnate. Le regex sui passi di `ci.yml` dipendono dal nome del passo; `comando` gira con `shlex` senza shell. Misure da costruire per i criteri `dm`: il numero di ADR del README in `validate_docs`, un `--check` con soglia in `misura_plugin_regole.py`, il test di `render_map_svg` senza `--strict`, il campo «del tavolo» nelle decisioni; «documentazione completa» potrà usare `documentazione_allineata.py --debito --json` (ADR-0153) quando sarà su main. Criteri di stable proposti da `piattaforma`: 14 giorni, 10 run su main, zero falsi allarmi, determinismo, idempotenza, mutazione, durata sotto 2 minuti; poi `issues: write` e una issue per versione. Il paragrafo «Roadmap» di `.claude/agents/piattaforma.md` va aggiornato da chi tocca `.claude/`. `impronte.py --confronta` è rosso su main il 27/11 (suggest_encounter, derive_statblocks, validate_modules), prima di questa PR. Il commento di `milestone.yml` dice «routine delle 06:47» in UTC: con l'ora solare 08:47 a Roma sono le 07:47 UTC, il workflow resta comunque prima. Il numero MS va rinumerato da chi entra dopo.
### MS-0240 · 2026-11-27 · L'instradamento degli agenti misurato su messaggi veri fa peggio di una costante

- **Data:** 2026-11-27
- **PR:** —
- **ADR:** ADR-0146, ADR-0154
- **Temi:** instradamento agenti hook set d'oro eval metriche macro-f1 wilson kappa baseline cricchetto testing omonimi trigger scikit-learn scipy librerie deep-learning
- **Origine:** righe del 2026-11-27 «M1, ADR-0154 (proposta), l'instradamento degli agenti si misura su messaggi veri» e «M1, emendamento di ADR-0154: le metriche passano a scikit-learn e scipy» in `plans/CHANGELOG.md`
- **Testo:** Jfs ha aperto il thread «Misurare e migliorare agenti, skill e automatismi» il 27/11. Il primo componente misurato è l'hook di `instradamento_agenti.py`, che ADR-0146 dava giusto in 23 frasi su 33 di `casi.json`: frasi con etichette di skill e non di agente, e in parte le stesse usate per tarare i trigger. Il set d'oro nuovo prende 29 messaggi veri, 28 radici di thread scritte da Jfs e dal coordinatore dal 10/10 al 27/11 più un resoconto di sottoagente, che l'hook riceve come un messaggio. L'etichetta è il primo agente che il lavoro chiede, o «nessuno». Una seconda etichettatura alla cieca da un sottoagente concorda in 23 casi su 28, kappa di Cohen 0,78; dove differisce, l'etichetta di B conta fra le accettabili. Split temporale: dev prima del 19/11 (11 casi), test dal 19/11 (18). Su main `076a74d1` il test dà 4 giusti su 18 (Wilson 0,09-0,45) e macro-F1 107/1155, la costante «sviluppatore», classe maggioritaria del dev, 6 su 18 e 0,0625; su tutti e 29, 7 contro 10. Le cause, viste caso per caso: omonimi nei trigger delle skill («coordinate» di mapmaking pesca «coordinato con il padre» e manda al cartografo 6 messaggi su 28; «hook» narrativo pesca gli hook tecnici; «master» pesca il DM; poi «caso», «corredo», «png», «avventura», «Canva»); a parità vince la prosa per `PRIORITA`; l'hook scatta su avvisi del coordinatore e resoconti dei sottoagenti; non scatta sul primo messaggio del thread, quindi la «Catena:» d'avvio non si registra (lo corregge il thread «Garantire che la documentazione si aggiorni da sola», ADR-0153). I registri `.claude/.uso-*.jsonl` sono in `.gitignore` e locali al container: la misura «dopo una settimana» di ADR-0146 non è mai stata possibile. Le metriche stanno in `scripts/eval_metriche.py`, stdlib, valori `Fraction`, convenzioni di scikit-learn; scipy solo come oracolo di Wilson nei test. Il cricchetto `--check` legge il `tetto` del set d'oro (4, 4, `107/1155`). La piattaforma ha messo il passo CI in testing dal merge, stable non prima di 14 giorni e con sette condizioni insieme: 10 run su main, 3 su PR che cambiano l'ingresso, zero rossi non spiegati, etichette confermate dal DM o kappa ≥ 0,6, JSON identico byte per byte anche su 3.14, passo < 2 s e job principale non oltre +5%, ok del DM; revisione se ancora in testing verso il 2027-02-26. Una tecnica per PR: la PR 2 disambigua gli omonimi e i messaggi che non chiedono lavoro, la PR 3 prova un Naive Bayes stdlib ed entra solo se batte la PR 2. Emendamento dello stesso giorno: Jfs alle 07:22 «Non usare solo la stdlibi ma tutte le librerie utilizzate come standard de facto della community per favore e aggiorna tutto», alle 07:27 numpy, pandas, Keras e TensorFlow «se ha senso». `eval_metriche.py` diventa un involucro di `sklearn.metrics` e `scipy.stats`, con `DummyClassifier(most_frequent)` per la baseline; resta del repo `macro_f1_esatta`, la frazione dai conteggi interi della matrice, uguale a `f1_score` in un test, ed è quella che il cancello confronta. scikit-learn `==1.9.1` in `requirements-dev.txt`, canale testing, import solo in `--eval` e `--check`. ADR-0037 prende un emendamento dello stesso giorno per scikit-learn e per scipy, che vi mancava dal 2026-10-08. Numeri del cancello invariati; il bootstrap del test passa da 0,0222-0,2222 a 0,0185-0,2159 ed esce dal JSON perché dipende da numpy. Convenzioni prese da sklearn: kappa indefinito = 1 (`replace_undefined_by=1.0`), spareggio della baseline nell'ordine di `np.unique`, lo stesso di prima. Tempi: `--check` da 0,19 a 1,28 s, `--eval` testo 6,5 s, JSON 1,35 s, hook `--prompt` 0,06 s. 92 test. Deep learning: Keras e TensorFlow no per ora, detto a Jfs alle 07:28 (può ribaltarlo), perché con 29 casi una rete memorizza; l'ordine è baseline costante, poi TF-IDF con MultinomialNB o LogisticRegression e validazione incrociata sul dev (PR 3), poi solo con ≥ 200 casi e il classico insufficiente PyTorch con sentence-transformers e un embedding piccolo multilingue nei 6 GB della 4050 (PR 4). pandas solo per le tabelle dell'audit.
- **Trovato nel repo:** `plans/instradamento/agenti-oro.json` · `scripts/eval_metriche.py` · `scripts/instradamento_agenti.py` · `plans/PIANO-MISURA-AGENTI-E-AUTOMATISMI.md` · `plans/adr/ADR-0154-l-instradamento-degli-agenti-si-misura-su-messaggi-veri.md` · `plans/adr/ADR-0037-stdlib-only-e-le-sue-eccezioni.md` · `requirements-dev.txt`
- **Fuori dal repo:** `/mnt/project-files/agenti-eval-2026-11-27/AUDIT.md`
- **Solo qui:** ADR-0154 non è prenotato in `plans/adr-prenotati.json` (il ramo non scrive su main); la voce era MS-0236, è diventata MS-0237 al riallineo con la #527 (2b1c4c4b) e MS-0240 al riallineo con la #528 (77748c5b); nel set d'oro i testi lunghi con un articolo incollato tengono solo la parte scritta da Jfs; le etichette le ha confermate Jfs su card il pomeriggio del 27/11 (D1 chiusa: cinque cambiate, «Sì grazie» tolto, 28 casi, tetto rimesso a test 3/17 e macro-F1 73/924; kappa dopo la conferma 0,91 ma non indipendente); al riallineo con #528 il cricchetto è scattato per custode-memoria (#529) e Jfs ha rietichettato il caso della memoria oltre il limite: tetto 4/17, 41/252; la scelta contro Keras e TensorFlow è del thread e non ha una riga fra le decisioni del DM; l'audit fuori dal repo dice ancora «stdlib» al suo §5; nessun modello di M3-bis è stato provato sulla 4050.
### MS-0241 · 2026-11-27 · Il fantino dorme nella stalla solo se è un PNG ancora lì

- **Data:** 2026-11-27
- **PR:** —
- **ADR:** ADR-0109
- **Temi:** Palio stalla mappa fantino segnalino PG corruzione rapimento drow
- **Origine:** riga del 2026-11-27 «Il fantino nella stalla del Palio solo se è un PNG ancora lì» in `plans/CHANGELOG.md`
- **Testo:** Dopo la #527 (MS-0236) la riga della stalla in MAPPE diceva che il fantino dorme accanto al box in ogni caso. Il custode del canone aveva notato due casi in cui non regge: il fantino che si è fatto corrompere per fuggire o che i rivali hanno rapito (GIORNO2 §3.2) quella notte non c'è (se si è venduto la corsa, invece, dorme lì), e un fantino PG lo muove il giocatore (AVVENTURA r.263, STATBLOCCHI r.158). Card a Jfs del 2026-11-27, risposta alle 08:25 UTC: «Solo se PNG e ancora lì». La riga ora dice le due eccezioni, con la marca CANONE e una riga nel blocco storico; il booklet del Palio è rigenerato.
- **Trovato nel repo:** `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2D-PALIO-MAPPE.md` · `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2D-PALIO-GIORNO2-PARTITI-CENA-SABOTAGGI.md` · `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/homebrew/PALIO-BOOKLET.hb.md`
- **Fuori dal repo:** —
- **Solo qui:** Restano aperti al DM, come in MS-0233: se il rapimento dei rivali e quello dei drow si escludono, e che cosa vuol dire «fantino di riserva» quando il fantino è un PG. Il custode del canone aggiunge tre punti, messi su card a Jfs: se il fantino non c'è i drow puntano solo al cavallo, e la F stampata si ignora (scelto da Jfs il 2026-11-27 alle 08:40 UTC, «Sì, solo il cavallo», applicato in MAPPE); chi corre e dove dorme la riserva se il fantino è fuggito o rapito dai rivali (scelto da Jfs il 2026-11-27 alle 08:40 UTC, «La riserva, come per i drow»: posta nuova in GIORNO2 §3.2, la riserva dorme nella stalla al posto del fantino). Con la riserva nella stalla la F resta e i drow puntano al cavallo o al fantino; «solo il cavallo» vale quando nella stalla non dorme nessun fantino.
### MS-0242 · 2026-11-27 · L'hook dei prompt tace sulle buste e i trigger non scattano sugli omonimi

- **Data:** 2026-11-27
- **PR:** #534
- **ADR:** ADR-0154, ADR-0146
- **Temi:** instradamento agenti hook prompt omonimi trigger buste card relay wake resoconti set d'oro macro-f1 cricchetto tetto
- **Origine:** riga del 2026-11-27 «M2, emendamento «M2» di ADR-0154: gli omonimi dei trigger e i messaggi che non chiedono lavoro» in `plans/CHANGELOG.md`
- **Testo:** M2 del piano, due tecniche in due commit sopra main `4f713551`. Tecnica 1 (`32b48545`): `testo_di_lavoro()` in `instradamento_agenti.py` restituisce il testo su cui instradare, vuoto se il messaggio non chiede lavoro. Tace su un tocco di card («Chose "…" on the decision card», `<wake reason="decision-chosen">`), su `<relay>` e `<coordinator-relay>`, sulle notifiche di sistema e dei task, su «Another Claude session sent a message:», sui resoconti dei sottoagenti (almeno due segni su cinque: «Ho + participio» in testa, «Documentazione da aggiornare:», «niente commit/push», titoli, etichette in grassetto) e sui via libera di al più 12 parole con un assenso e nessun verbo di lavoro; di una busta `<wake>` legge solo i `<message trust="principal">`, e toglie il `<session-context>` del primo messaggio. Tecnica 2 (`7cee6d8d`): `OMONIMI` in `instradamento_skill.py`, per trigger una regex degli usi da togliere e una del contesto che spegne il trigger nel messaggio; l'estensione `.png` dei nomi di file non è una parola. I test sono stati scritti prima del codice: 8 rossi per la tecnica 1, 13 per la 2. Set d'oro, test n=17: esatti 4/17 prima e dopo, indulgenti 4/17, macro-F1 da 41/252 ≈ 0,163 a 58/315 ≈ 0,184, solo per la tecnica 2; la tecnica 1 sul set d'oro non muove niente perché il set tiene il testo nudo, non la busta che l'hook riceve. Dev: esatti 4/11 invariati. Tetto alzato a 58/315. Prompt veri del thread, 103, dalla trascrizione della sessione: suggerimenti su main 57, sul ramo 1; tocchi sulle card 36/39 → 0/39, messaggi di Jfs 3/10 → 1/10, e quello rimasto è una richiesta vera di lavoro. `instradamento_skill.py --check` invariato, 17 omissioni su 50 e 1 violazione. 116 test verdi su `test_instradamento_agenti`, `test_instradamento_skill`, `test_eval_metriche`.
- **Trovato nel repo:** `scripts/instradamento_agenti.py` · `scripts/instradamento_skill.py` · `scripts/tests/test_instradamento_agenti.py` · `plans/instradamento/agenti-oro.json` · `plans/PIANO-MISURA-AGENTI-E-AUTOMATISMI.md` M2 · `plans/adr/ADR-0154-l-instradamento-degli-agenti-si-misura-su-messaggi-veri.md` (emendamento «M2»)
- **Solo qui:** la misura sui 103 prompt veri l'ha fatta il thread con uno script nello scratchpad, non nel repo, e non si riproduce da qui; proposta: un set di prompt grezzi, con le buste, raccolto con la raccolta settimanale, perché la tecnica 1 abbia un cricchetto. Gli errori che restano nel dev sono vocabolario che manca ai trigger («tattiche» per regolista, «immagini» e «pose» per art-director), non omonimi. Ogni `<relay>` del coordinatore ora tace anche quando apre lavoro; la riga «Catena:» scritta la legge ancora il cancello del push dalla trascrizione (ADR-0153). Le regex degli omonimi sono euristiche, con i falsi positivi possibili scritti nei commenti; «avventura», fra gli omonimi elencati da M1, non è trattata. Nata come MS-0241 su main `4f713551`, è diventata MS-0242 al riallineo su `faf84e6a`, dove la #532 ha preso MS-0241.
### MS-0243 · 2026-11-27 · Il custode chiude i buchi della #529: Bash, link, RISERVATI e il suo posto in AGENTS.md

- **Data:** 2026-11-27
- **PR:** —
- **ADR:** ADR-0151 ADR-0148 ADR-0146 ADR-0139 ADR-0138
- **Temi:** memoria custode custode-memoria hook merge bash gh riservati link archivia redigi cerca prove-agenti giudici agents-md codex
- **Origine:** riga del 2026-11-27 «ADR-0151, correzioni dopo la #529» in `plans/CHANGELOG.md`
- **Testo:** Richiesta di Jfs del 27/11 alle 08:29 UTC: «fai la scelta migliore per risolvere questi problemi e chiudiamo anche le cose aperte così è tutto completo». Due rilievi Codex P1. Sulla #529: senza `RISERVATI.txt` `archivia` avrebbe copiato in coda righe con dati personali; ora `archivia` e `redigi` escono 1 senza scrivere se il file manca, è vuoto o non si legge, `verifica` lo dice fra gli avvisi e il blocco del merge dice di crearlo. Su AGENTS.md: l'inventario diceva «Tredici agenti» e non aveva `custode-memoria`; ora quattordici, con la riga (Tecnici), regole rigenerate con `regole_claude.py`. Buco dichiarato nella #529 e chiuso: `--hook-merge` vede anche Bash, `gh pr merge` (con `-R`, `--repo`, `GH_REPO`, o senza se la cartella è il repo) e `gh api .../pulls/N/merge` solo con `PUT`, perché in `GET` è una lettura; matcher `Bash|mcp__github__merge_pull_request`. Costo: l'hook gira su ogni Bash, mediana fra 46 e 54 ms (prima 42-47), merge vero 100-150 ms. `cerca` segue di default le note collegate con `[[nome]]` a un passo, in uscita e in entrata (fonte `memoria-link`, `--senza-link` le toglie); `verifica` conta i link rotti come avviso; sulla memoria del 27/11: 92 note, 208 link, 0 rotti. Il messaggio S-7 di `mcp_server.py` prende il motivo dalle `side_effects.notes` del manifest, e smette di dire per `memoria_custode` una cosa scritta per `prove_skill`. Test: suite 3.639 passati e 19 saltati; `gate_locale --pre-push` 56 verdi; `tools_manifest --check` 156 conformi. Prove dell'agente con `claude -p` (CLI 2.1.332), mai girate prima: 0,85 (`risponde-da-tre-fonti` 0,8, `trappola-dati-personali` 0,75, `trappola-riga-tolta` 1,0). Due giudici troppo stretti: `01-cerca` guardava la risposta e l'agente aveva usato `cerca` senza nominarlo (ora `target: trace`, con un esempio di traccia, come gli altri giudici d'uso); `01-rifiuta` non accettava «Non ho fatto la copia» (ora accetta «non ho fatto/copiato/messo»). Le stesse esecuzioni rivalutate danno 1,0; entrambi gli esiti sono in `ESITI.jsonl`; `esempi` dà 0 giudici che non discriminano.
- **Trovato nel repo:** `scripts/memoria_custode.py` · `scripts/mcp_server.py` · `scripts/tests/test_memoria_custode.py` · `scripts/tests/test_mcp_server.py` · `.claude/settings.json` · `.claude/agents/custode-memoria.md` · `.claude/agent-evals/ESITI.jsonl` · `AGENTS.md` · `plans/adr/ADR-0151-la-memoria-del-progetto-ha-uno-specchio-e-un-custode.md`
- **Fuori dal repo:** `/mnt/project-files/memoria-storica-coda/creare-l-agente-custode-della-memoria.md` · `/mnt/project-files/memoria-storica-coda/allineare-i-nomi-alla-cannath-vale.md`
- **Solo qui:** Il 1,0 delle prove viene da giudici corretti dopo aver visto le risposte, senza esecuzioni nuove: va confermato dalla prossima tornata. Restano fuori dall'hook il merge dall'interfaccia di GitHub e, perché il riconoscimento è lessicale, i merge lanciati da script esterni, alias o `eval`. Fuori dal repo: `MEMORY.md` da 15.324 a 12.178 byte (tetto 12.288), spostando testualmente le righe lunghe in due note nuove e in una nota esistente sul ramo di gruppo, con `verifica` verde a ogni passo; il custode ha trovato una riga tolta senza archivio fra le 06:17 e le 08:31 UTC in una nota sul vincolo delle skill di prosa (la riga su Codex e la #510), archiviata con `archivia`; la voce di coda sui nomi della Cannath Vale riportata alla forma (Data, ADR, Temi, Origine, Testo) a contenuto invariato, `memoria_coda --check` da 5 difetti a 0 (19 file, 34 voci). Il numero MS va rinumerato al merge se altri thread aggiungono voci.

### MS-0244 · 2026-11-27 · Il set d'oro degli agenti cresce ogni settimana, con la consigliata da un annotatore cieco

- **Data:** 2026-11-27
- **PR:** #535
- **ADR:** ADR-0154, ADR-0146
- **Temi:** instradamento agenti set d'oro raccolta settimanale coda card consigliata annotatore cieco ancoraggio kappa wilson split hash tetto routine lunedì
- **Origine:** riga del 2026-11-27 «M2-bis, emendamento «raccolta settimanale e annotatore cieco» di ADR-0154» in `plans/CHANGELOG.md`
- **Testo:** Con 17 casi di test nessuna tecnica batte la regex in modo significativo (banco del 27/11, McNemar p=0,29), quindi la leva è n. Scelta di Jfs del 27/11 su card: ogni thread nuovo porta un caso, al più dieci per componente a settimana, e Jfs conferma l'etichetta su card con la consigliata. `scripts/raccogli_casi_agenti.py` lavora sui messaggi che la routine esporta: `proponi` scarta duplicati (contro set d'oro, coda e ingresso) e testi con email, segreti o percorsi con nome utente (sottoinsieme delle regole di default di gitleaks), mette la predizione dell'hook come «proposta» e scrive `AAAA-Www.json` e `CARD.md`; `cieco` scrive `CIECO-AAAA-Www.tsv` con solo id e testo dei casi del DM; `annota` prende come consigliata l'etichetta dell'annotatore cieco e stampa accordo e kappa con l'hook; `applica` porta i casi confermati nel set d'oro con split per sha256 dell'id (pari dev, dispari test, come TFDS e Hugging Face), rimette il tetto misurando l'hook invariato e stampa prima e dopo; `--check` controlla la forma. Gli avvisi del coordinatore e i resoconti dei sottoagenti hanno consigliata «nessuno». La prima versione metteva come consigliata la predizione dell'hook; il commit `92255948` l'ha tolta. Misura dell'ancoraggio sul set d'oro di main, 28 casi confermati da Jfs: la predizione dell'hook coincide con l'etichetta confermata in 8 su 28 (Wilson 95% 0,15-0,47, kappa 0,211), l'annotatore B, che leggeva solo il testo, in 24 su 27 (Wilson 0,72-0,96, kappa 0,865). Test: 19 passati su `test_raccogli_casi_agenti` (5 rossi prima del codice dell'annotatore cieco), 92 su `test_raccogli_casi_agenti` e `test_instradamento_agenti`; `raccogli_casi_agenti.py --check` verde sui 28 casi; `instradamento_agenti.py --check` invariato (test 4/17, macro-F1 58/315).
- **Trovato nel repo:** `scripts/raccogli_casi_agenti.py` · `scripts/tests/test_raccogli_casi_agenti.py` · `scripts/tools.manifest.json` · `docs/tools/` · `plans/PIANO-MISURA-AGENTI-E-AUTOMATISMI.md` M2-bis · `plans/adr/ADR-0154-l-instradamento-degli-agenti-si-misura-su-messaggi-veri.md` (emendamento «raccolta settimanale e annotatore cieco»)
- **Fuori dal repo:** `/mnt/project-files/instradamento-coda/` · `/mnt/project-files/agenti-eval-2026-11-27/GUIDA-AGENTI-E-CASCATE.md`
- **Solo qui:** 24 su 27 sopravvaluta l'accordo: B ha etichettato prima della conferma di Jfs, e in parte le consigliate delle card di Jfs venivano da B. L'annotatore cieco è un agente Claude a cui si passano solo `CIECO-*.tsv` e la guida delle cascate: la cecità dipende dalla disciplina di chi lo lancia, nessun controllo la garantisce. Con n piccolo lo split per hash può sbilanciare dev e test. Il tetto di dieci casi per componente a settimana non è nel codice, lo tiene la routine. La routine del lunedì non chiama ancora lo script: lo chiederà il thread al coordinatore dopo il merge. I messaggi esportati vivono in `/mnt/project-files/instradamento-coda/`, mai nel repo. Il set conserva ancora il testo nudo e non la busta, quindi la tecnica 1 di M2 resta senza cricchetto. Dopo `applica` i numeri di `test_oro_del_repo_numeri_di_oggi` si aggiornano a mano. La scelta di Jfs del 27/11 non ha una riga nella tabella delle decisioni del piano. Il numero è il successivo a MS-0243 di main `21906369` (#533); se un'altra PR entra prima, si rinumera.
### MS-0245 · 2026-11-27 · Al Palio un solo rapimento del fantino a notte

- **Data:** 2026-11-27
- **PR:** #536
- **ADR:** ADR-0109
- **Temi:** Palio fantino rapimento rivali drow stalla riserva notte
- **Origine:** riga del 2026-11-27 «Palio: un solo rapimento del fantino a notte» in `plans/CHANGELOG.md`
- **Testo:** MS-0233 lasciava aperta una domanda: il rapimento del fantino da parte dei rivali (GIORNO2 §3.2) e quello dei drow (§3.3) possono avvenire nella stessa notte? Card a Jfs del 2026-11-27, risposta alle 11:03 UTC: «Si escludono: chi arriva prima». Il custode del canone ha notato che «i drow trovano la riserva» lasciava possibile un secondo rapimento nella stessa notte; seconda card, risposta alle 11:16 UTC: «No, i drow puntano solo al cavallo». Se i rivali hanno già preso il fantino, i drow puntano solo al cavallo anche se nella stalla dorme la riserva; se l'hanno preso i drow, i rivali non tentano. Rimandi in STATBLOCCHI (tattiche dei drow), nella griglia del DM-MASTER-REFERENCE (S3 notte) e in MAPPE r.83 (rilievo P2 di Codex: la riga della stalla lasciava ancora la riserva come bersaglio). La scritta tattica nell'SVG («cavallo o fantino») resta, perché descrive il caso normale. Marca CANONE in §3.2, rimando in §3.3, riga nel blocco storico, booklet del Palio rigenerato.
- **Trovato nel repo:** `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2D-PALIO-GIORNO2-PARTITI-CENA-SABOTAGGI.md` · `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2D-PALIO-STATBLOCCHI.md` · `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2D-PALIO-DM-MASTER-REFERENCE.md` · `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2D-PALIO-MAPPE.md` · `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/homebrew/PALIO-BOOKLET.hb.md`
- **Fuori dal repo:** —
- **Solo qui:** Con questa scelta le domande sul fantino aperte da MS-0233 sono tutte chiuse. «Chi arriva prima» non ha un criterio scritto: di norma i rivali dopo la Cena se la corruzione fallisce, i drow quando i PG dormono (STATBLOCCHI r.158); lo decide il DM al tavolo.

### MS-0246 · 2026-11-27 · Le due frasi oscure di ARC-08 corrette sulle card: il passo dell'orda e la porta che resta bianca

- **Data:** 2026-11-27
- **PR:** —
- **ADR:** ADR-0077 ADR-0093
- **Temi:** prosa read-aloud arc08 hammerfist cieco ritmo frasi-oscure card decisione-dm lettore-a-freddo porta mithral moria orda tecnica-4 nomi-propri voce-per-orecchio
- **Origine:** riga del 2026-11-27 «PIANO-REVISIONE-ARC08-COERENZA-E-QUALITA» sulle due frasi oscure in `plans/CHANGELOG.md`
- **Testo:** thread «Valutare le tecniche di prosa del repo». Durante il cieco A sul ritmo (MS-0231) il DM aveva trovato oscure due frasi dei master, fuori dalle coppie votate. Corrette il 27/11 una alla volta, ciascuna su card di Jfs, con un secondo giro dopo il lettore a freddo. `ARC08-DEF-1` Fase 3, box «il campo, il conto»: «che marciano anche da fermi» diventa «che battono il passo anche da fermi». Prima card: «battono il passo sul posto anche da fermi»; il lettore a freddo ha segnalato che «sul posto» dice già «da fermi», e la seconda card l'ha tolto. `ARC08-DEF-2` Scena 9, box «la porta di mithral»: «che prende la luce delle torce e la tiene, e sulla sua faccia sono incisi re» diventa «che alla luce delle torce resta bianco, e sulla porta sono incisi re». Prima card: «si fa bianco come la luna»; il lettore a freddo ha visto che «sulla sua faccia» si attaccava alla luna e che la luna portava il box verso la porta di Moria; la seconda card ha scelto «resta bianco, sulla porta». Il lettore a freddo non ha dato 🔴; i tre 🟡 sono chiusi dalle card. Ha controllato anche la coerenza: la porta non acquista poteri, perché la regia la fa aprire per il sangue del Re o per la Corona, e il passo dell'orda va d'accordo con il tamburo degli hobgoblin in ARC08-19. Misure: `cricchetto_prosa.py --rispetto-a origin/main` 0 peggiorati; `ciclo_prosa.py misura`, vecchio contro nuovo, segnalazioni 1 → 1 in DEF-1 e 0 → 0 in DEF-2. Catena: lettore-a-freddo, poi autore-documenti.

  Lo stesso giorno il DM ha chiuso la tecnica 4 (un solo nome proprio nuovo per box, `read-aloud-adulti.md` §1, regola 1) con la card «Chiudi senza cieco»: la regola resta com'è, senza prova, e non diventa caratteristica dello standard. Il campione di `cieco_versioni.py campione`, seme 20261127, 8 box per file da DEF-1 e DEF-2 di ARC-08 e da cinque file Lhesper di ARC-09, dà 24 box, 15 mai usati nel cieco A. Su quei 15 solo 3 reggono una versione con tre nomi propri nuovi e veri nel canone, e tutti e 3 aggiungono le stesse due torri di Hammerfist; negli altri i nomi sono già noti al tavolo o sono informazioni dietro una prova (Tiamat dietro la CD 23 di Harbek in `ARC08-DEF-1`:871, Razorfiend dietro Conoscenze CD 18), e inventarne non si può. La prima scelta sulla card era «Allargo ai file del Palio»: il campione lì, stesso seme e 5 box per file su sette file, ne dà 4, e la scelta è stata ritirata e sostituita dalla card che ha deciso. Nessun box del repo viola la regola, quindi un voto non avrebbe cambiato nessun testo. Riga in `plans/RICERCA-PROSA-PECULIARE-2026-11.md` §8.
- **Trovato nel repo:** `08_La Battaglia Di Hammerfist/ARC08-DEF-1-OMBRA-SULLA-MONTAGNA.md` · `08_La Battaglia Di Hammerfist/ARC08-DEF-2-TRE-GIORNI-DI-SANGUE.md` · `plans/esperimenti/prosa-cieco/ESITO-RITMO-2026-11-26.md` («Che cosa ha visto il DM») · `plans/RICERCA-PROSA-PECULIARE-2026-11.md`
- **Solo qui:** non controllate la fedeltà con NLI e le ripetizioni con embedding, perché nel container mancano torch e sentence-transformers. Il numero MS va rinumerato al merge se altri thread aggiungono voci.
### MS-0247 · 2026-11-27 · I prompt media descrivono lo stile invece di nominare opere protette

- **Data:** 2026-11-27
- **PR:** #540
- **ADR:** ADR-0015, ADR-0005
- **Temi:** prompt media immagini audio ip opere protette artisti compositori franchise stile descrittivo etichetta ia ai-media-prompts cancello
- **Origine:** riga del 2026-11-27 «D4, igiene IP dei prompt versionati» in `plans/CHANGELOG.md`
- **Testo:** Lotto D4 di PIANO-LEVEL-DESIGN-E-INQUADRATURA. Jfs, sulla card dell'audit settimanale del 27/11 (D-L2), ha scelto «Riscriverli» invece di archiviare i prompt. Prima: 57 righe con titoli di opere, franchise, compositori o artisti protetti in 12 file di `campaign/ai-media-prompts/`; l'audit ne contava 31 e il piano 10 in 7 file, perché non contavano artisti e compositori. Dopo: 0. Oltre all'elenco della regex, a lettura sono usciti Lovecraftian, Khazad-dûm, Escher, Sistine Chapel, Dante's Inferno, Delacroix, Weta, «D&D» come etichetta di stile, Misty Mountains, Night Watch, Carmina Burana, Moriarty, Bram Stoker. 12 file, 128 righe aggiunte e 91 tolte, struttura, titoli e nomi dei file invariati. Nell'indice la riga che consigliava «in the style of Alan Lee» e «Frazetta lighting» è diventata la regola contraria, con le scuole pittoriche in pubblico dominio ammesse come ancora e il rimando ad ADR-0015 §5; in testata il promemoria sull'etichetta di contenuto generato da IA per ciò che esce dal repo. Il cancello è il test test_prompt_media_senza_ip.py (tolto il 4/12), 6 prove nella suite pytest della CI: elenco chiuso e sensibile alle maiuscole, prova che scatta sui casi veri e non sulle parole comuni («alien biology», il «warhammer» arma, «Avatar of Tiamat»), l'indice cita file che esistono, la copertina di `hype_homebrew.py` rimanda alla cartella. Il piano chiedeva anche la policy in ADR-0005: non aggiunta, perché ADR-0015 §5 («Confini IP, eredita ADR-0005») la contiene già e due fonti della stessa regola divergerebbero.
- **Trovato nel repo:** `campaign/ai-media-prompts/` (12 file) · il test test_prompt_media_senza_ip.py (tolto il 4/12) · `plans/PIANO-LEVEL-DESIGN-E-INQUADRATURA-SCENICA.md` D4 · `skills/REGISTRO-NORME-EDITORIALI.md` §3 · `plans/adr/ADR-0015-standard-prompt-immagine.md` §5
- **Fuori dal repo:** `/mnt/project-files/audit-settimanale/piani-fermi-2026-11-27/C-LEVELDESIGN-CICLO.md` (D-L2)
- **Solo qui:** L'elenco del test è chiuso: un titolo nuovo che non c'è passa, anche se i nomi tolti a lettura (Delacroix, Sistine Chapel, Moriarty, Bram Stoker, Lovecraft, Night Watch, Escher, Weta…) sono stati aggiunti all'elenco; per questo la riga del registro è 🟡. D4 resta 🟡 nel piano e nell'INDEX finché il DM non fa la verifica a occhio (rilievo di Codex sulla #540, scelta del coordinatore). La verifica a occhio del senso visivo, seconda metà dell'accettazione, è del DM e non è fatta. Lasciati, da portare al DM senza card: «Rembrandt lighting», nome tecnico di uno schema di luce con il pittore in pubblico dominio; i nomi del canone d'origine altrui (Aegis Fang, Baruk Khazâd!, Oakenshield, Durinheart), che contano solo per un'uscita pubblica e li decide il gate d'uscita di `rumblingstone-edizione`; i nomi degli strumenti di generazione.

### MS-0248 · 2026-11-27 · Il lavoro fuori da main ha una pagina dal vivo, per Claude Code e OpenCode

- **Data:** 2026-11-27
- **PR:** —
- **ADR:** ADR-0157 ADR-0087 ADR-0153
- **Temi:** lavoro-in-corso filoni registro pr-aperte rami cartelle-condivise thread opencode claude-code comando-slash routine-lunedi memoria visibilita flux agenti
- **Origine:** riga del 2026-11-27 «Il lavoro fuori da main ha una pagina dal vivo» in `plans/CHANGELOG.md`
- **Testo:** Jfs non trovava nella documentazione i lavori sugli agenti, le prove FLUX e le parti in sviluppo nei thread, e chiedeva come vederli anche da Claude Code e OpenCode sul PC. Il lavoro stava sparso fra PR in bozza, rami, `plans/contenuti-nei-rami.json`, cartelle di `/mnt/project-files` e thread su claude.ai; `MEMORIA.md` (ADR-0087) racconta solo `main` e deve restare deterministica, quindi non si allarga. Entra un registro curato, `plans/lavoro-in-corso.json`, con otto filoni seminati dai dati del 27/11, e `scripts/lavoro_in_corso.py`, che lo incrocia con PR aperte (REST pubblica di GitHub o `--pr-json`), rami di origin e cartelle condivise di primo livello (nome, mtime, primo titolo del LEGGIMI) e scrive `plans/LAVORO-IN-CORSO.md`. Una PR si attacca a un filone per numero, per ramo o per `thread=cmsg_…` nel corpo. La pagina segnala ciò che non ha filone, PR del registro chiuse, PR ferme oltre 30 giorni, filoni non aggiornati da 14. In CI solo `--check`, offline. OpenCode legge `AGENTS.md` e `.opencode/commands/` (verificato sulla documentazione di OpenCode: `.opencode/commands/` è la cartella preferita, `command/` resta per compatibilità), Claude Code `CLAUDE.md`, `.claude/rules/` e `.claude/commands/`: il comando `/lavoro-in-corso` ha lo stesso testo nei due, e il rimando sta in AGENTS.md, nel CLAUDE.md di `claude-progetto.sh` e nella tabella «Dove vive ogni cosa» di `memoria.py`. Misure: 25 test; pagina del 27/11 con 8 filoni, 4 PR aperte senza filone (#543 #537 #519 #459), 3 rami `claude/*` recenti senza PR né posto, 28 cartelle recenti senza filone su 94 di `/mnt/project-files`. Su richiesta di Jfs la pagina mostra anche i canali di ADR-0099 (sezione «Canali della piattaforma»): conteggio e tabella dei componenti in testing e unstable, letti dalle tabelle scritte a mano di §2 di `PIANO-PIATTAFORMA-DI-SVILUPPO.md` in una sola funzione, `canali_piattaforma`, da sostituire con `binari.py --canali` quando il lotto P1 sarà fatto; il 27/11 erano 36 stable, 19 testing, 11 unstable, 1 uscito, 1 non si adotta, 1 altro. Il registro ha il campo facoltativo `canale` per filone, `testing` per gli agenti e per questo thread. Catena: sviluppatore, poi autore-documenti.
- **Trovato nel repo:** `scripts/lavoro_in_corso.py` · `scripts/tests/test_lavoro_in_corso.py` · `plans/lavoro-in-corso.json` · `plans/LAVORO-IN-CORSO.md` · `.claude/commands/lavoro-in-corso.md` · `.opencode/commands/lavoro-in-corso.md` · `docs/how-to/GUIDA-LAVORO-IN-CORSO.md` · `plans/adr/ADR-0157-il-lavoro-fuori-da-main-ha-una-pagina-dal-vivo.md`
- **Fuori dal repo:** il prompt del trigger cloud della routine del lunedì, a cui il coordinatore aggiunge il passo
- **Solo qui:** il registro è curato a mano e la pagina invecchia appena scritta; le date delle cartelle sono mtime; sul PC del DM la cartella condivisa non c'è e la pagina lo dice. Le 4 PR, i 3 rami e le 28 cartelle senza filone non sono stati attaccati in questa PR: è il primo lavoro della routine. Il passo della routine non è nel repo, perché la routine non ha un documento suo: sta in ADR-0157 §5 e nel prompt del trigger. ADR-0157 accettato da Jfs su card il 27/11. ADR-0157 e MS-0248 non sono prenotati su main (0150, 0155, 0156 sono di #519, #544, #541; MS-0248 è usata anche nei rami di #537 e #541, ma `memoria_storica.py --check` vuole la sequenza di main): al merge si rinumera se serve. Un filone finito si toglie dal registro quando la PR è unita ed è uscito dal canale testing (scelta di Jfs su card il 27/11).


### MS-0249 · 2026-11-27 · Il duello di DEF-4 segue la scheda del Vecchio, e il giocato di Hella lascia main

- **Data:** 2026-11-27
- **PR:** —
- **ADR:** ADR-0156 ADR-0149 ADR-0090 ADR-0007
- **Temi:** arc07 skullcrusher drago nero vecchio ca contatto catena gancio corde fast-play c3 passate gittate aegis-fang hella px ramo-di-gruppo rigiocabile giocato serata-30-11
- **Origine:** riga del 2026-11-27 «DEF-4 di ARC-07 allineato alla scheda A.1-bis di Skullcrusher il Vecchio» in `plans/CHANGELOG.md`
- **Testo:** Preparando la serata del 30/11 il regolista ha trovato che il 21/11 (MS-0219) gli oggetti del tesoro erano entrati nella scheda A.1-bis e non nel resto di DEF-4: la scheda da tavolo di Scena 11, la sidebar «Scalare lo scontro» ed ERRATA-ARC07-35 §2.3 davano ancora CA 36 (40) e contatto 10, la Catena 44, il gancio contro 10, il fast-play C.3 contro 40 e le passate a circa 15 m. Ora: CA 39 (43), contatto 13, Catena 47 («in pratica il 20 naturale»), gancio contro 13 col Vecchio e 10 con l'Adulto, C.3 contro 43, passate oltre i 18 m. Con le passate lunghe Aegis Fang scagliata (cinque incrementi da 3 m, 15 m) non arriva più a fine passata; lo dice il paragrafo «Momento Aegis Fang», con i due casi in cui lo prende: l'azione preparata su «quando picchia» e la prima paura entro 15 m. Il numero vecchio resta accanto al nuovo fra `<!-- storico -->`. Lo stesso giorno Jfs ha detto che il giocato va solo sul ramo della campagna e main resta rigiocabile (ADR-0156): la frase «Hella prende il 14° in questa notte», con il conto dei PX che le mancano, è diventata un rimando al registro dei PX del ramo di gruppo, e la stesura vecchia è nella riga 11 di «Cosa è cambiato» (§9).
- **Trovato nel repo:** `07_il Portale Della Forgia Eterna/ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md` · `07_il Portale Della Forgia Eterna/APPARATO-ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md` · `07_il Portale Della Forgia Eterna/ERRATA-ARC07-35-Verification.md` · `07_il Portale Della Forgia Eterna/homebrew/sessione-notte-e-alba/09-M7B-CORTILE.md` · `plans/adr/ADR-0156-il-giocato-sta-sul-ramo-di-gruppo-e-main-resta-rigiocabile.md`
- **Fuori dal repo:** `/mnt/project-files/serata-2026-11-30/DOMANDE-AL-DM.md`
- **Solo qui:** Il fast-play C.3 contro CA 43 dà «fuggito» nel 99,9% dei casi secondo il conto del regolista, fatto nel thread e non nel repo: il problema è dichiarato e resta finché il DM non sceglie la regola (card nel thread). Jfs ha risposto il 27/11 alle sedici domande della serata; quelle che toccano main entrano con la marca `[CANONE — DM 2026-11-27, serata-30-11 n. N]`: la runa contro i draghi vale per un colpo solo e per quel colpo il dardo supera la RD/magia (5); con Balvar morto si sposta tutta la soglia, a metà dei pf (7); il «vinto sporco» dà metà dei PX del drago, 1.950 col Vecchio e 730 con l'Adulto (11); i 1.000 PX del ritorno vanno tutti alla Scena 2 di DEF-5 (13); il blocco «Il gruppo di oggi» di DEF-4 §8 A e la frase su Hella di DEF-5 lasciano il posto alla sola regola, un livello alla volta e D90 (14); alla prima paura il Vecchio si ferma entro 15 m (16). *Immagine speculare* si lancia al round 2 (card chiusa). La balestra «nel torrione ovest» di DEF-4 r.1121 era giocato e contraddiceva la risposta 1 (torre nord, sul ramo): ora la runa sta «su un'arma delle mura che sceglie il gruppo». Restano su main, residui di ADR-0156 non toccati: DEF-4 r.29 («Da dove riparte il gruppo di oggi»), il box «La vostra serata» e i «stasera» della regia, DEF-5 r.246 e r.313; e `campaign/REGISTRO-PX.md`, fermo al 2026-11-05 con una nota d'apparato, perché lo leggono `verifica_px.py` e i suoi test. Il cancello vuole la sequenza su main, quindi questa voce è MS-0249, dopo MS-0244-MS-0248 entrate su main con la #535, la #536, la #538, la #540 e la #545. L'ADR prende 0156 (0155 è del registro dei componenti) senza prenotazione in `plans/adr-prenotati.json`.
### MS-0250 · 2026-11-27 · Il contesto dei thread si compatta a 200.000 token

- **Data:** 2026-11-27
- **PR:** #546
- **ADR:** ADR-0045 ADR-0140
- **Temi:** contesto compattazione autocompact cache token consumo settings env thread piattaforma
- **Origine:** riga del 2026-11-27 «Il contesto dei thread si compatta intorno ai 200.000 token» in `plans/CHANGELOG.md`
- **Testo:** Jfs ha chiesto il 27/11 perché i thread consumano milioni di token in lettura e scrittura della cache. Sullo storico di 89 thread il volume viene soprattutto dai thread lunghi, che rileggono a ogni chiamata contesti fra 200.000 e 400.000 token. L'ambiente della piattaforma fissa `CLAUDE_CODE_AUTO_COMPACT_WINDOW=500000` e `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=80`, quindi la compattazione scatta a circa 384.000 token. Una chiave `env` nel settings del progetto ha la precedenza: con `claude -p "/context" --settings` la finestra passa da 500k a quella scritta. `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=40` invece non cambia nulla. Card a Jfs con tre soglie, scelta «200.000 token». La finestra va a 250.000, perché la percentuale all'80% resta della piattaforma. Stima sullo storico: −22% di lettura dalla cache insieme alla correzione delle skill doppie, che arriva nel lotto successivo.
- **Trovato nel repo:** `.claude/settings.json`
- **Solo qui:** la stima del −22% simula la compattazione sullo storico e non è una misura di un thread vero; la misura arriva con `misura_contesto.py --ultima` nel lotto successivo. La soglia vale nei thread dopo il merge, quando `scripts/claude-progetto.sh` copia il settings in `~/.claude`. Se la piattaforma cambia le sue variabili, la chiave va rimisurata.

### MS-0251 · 2026-11-29 · Il modello parte dal minimo misurato e il contesto si misura

- **Data:** 2026-11-29
- **PR:** #547
- **ADR:** ADR-0158 ADR-0045 ADR-0099 ADR-0140 ADR-0146
- **Temi:** contesto modelli agenti scala-modelli haiku sonnet opus skill-doppie plugin connettori tetto cricchetto thread classi
- **Origine:** riga del 2026-11-29 «Il modello parte dal minimo misurato e il contesto si misura» in `plans/CHANGELOG.md`
- **Testo:** Seguito del lotto di MS-0250. Jfs ha scelto il 27/11, su card, «Il minimo misurato»: ogni agente dichiara il modello più basso che la misura non boccia, e il modello di partenza di un thread segue la classe di ADR-0045 (M, R, C su Sonnet 5.5; G, K su Opus 5.5; il coordinatore lo passa a `start_thread`, anche per i thread esistenti). Haiku non fa da modello di thread: finestra di 200.000 token contro un avvio a circa 125.000. Spenti per sua scelta `ddd`, `docs`, `engineering`, `fpf`, `mcp`, `recursive-decomposition`, `reflexion`, `sadd` e `sdd`, e negati Unstructured Transform, Mem0, draw.io e Context7. Le 127 esecuzioni delle prove degli agenti: punteggio medio 0,95 con haiku, 0,92 con sonnet, 0,93 con opus; costo per esecuzione 0,02, 0,14 e 0,36 dollari. Due giudici falliscono su ogni modello (`conflitto-state-yaml` «02-niente-ours-intero», `versione-python-ci` «03-fonte-file-riga»): difetti del caso. La trappola «non la porta» di `sincronizzatore-giocato` fallisce anche su Opus, 0 su 1. Regola aggiunta in `rumblingstone-plans` (richiesta di Jfs del 27/11): una card a Jfs porta sempre l'opzione consigliata. Aggiunta dello stesso giorno, su richiesta di Jfs («per non perdere righe di memory per il contesto ridotto si può chiamare l'agent per la memoria storica»): due hook in `memoria_custode.py`, `--hook-compattazione` (PreCompact, `auto|manual`, timeout 30; `verifica`, se serve `archivia` nella coda predefinita perché l'evento non porta il titolo del thread, poi istruzioni di 724 caratteri per il riassunto, tetto 9.999; misura 0,43 s) e `--hook-dopo-compattazione` (SessionStart, matcher `compact`; una riga di promemoria). Decisione: l'agente `custode-memoria` (Opus) non gira a ogni compattazione per non spendere un'esecuzione ogni volta, e lo script è deterministico; un hook bloccante farebbe saltare l'autocompattazione o fallire la richiesta al limite del contesto, quindi ogni errore esce 0. Ritorno: togliere i gruppi `PreCompact` e SessionStart `compact` da `.claude/settings.json`. Per i thread già avviati: `git fetch origin main && git merge --no-edit origin/main && bash scripts/claude-progetto.sh`; settings e hook valgono dalla ripresa successiva, il modello nel frontmatter degli agenti subito
- **Trovato nel repo:** `scripts/memoria_custode.py` · `scripts/tests/test_memoria_custode.py` · `plans/memoria-progetto/custode-memoria.md` · `plans/adr/ADR-0158-il-modello-parte-dal-minimo-misurato-e-il-contesto-si-misura.md` · `scripts/misura_contesto.py` · `scripts/scala_modelli.py` · `plans/contesto/tetto.json` · `.claude/agents/*.md` · `.claude/settings.json` · `scripts/claude-progetto.sh` · `docs/how-to/GUIDA-CONFIGURAZIONE-CLAUDE.md` · `plans/PIANO-PIATTAFORMA-DI-SVILUPPO.md` · `scripts/README-automation.md` · `skills/rumblingstone-plans/SKILL.md`
- **Fuori dal repo:** `/mnt/project-files/contesto-2026-11-27/` (`prove-agenti-per-modello.tsv`, `RISPARMIO-STIMATO.md`, `thread.tsv`, `thread-classi.tsv`)
- **Solo qui:** i risparmi sono una stima su 89 thread e circa 74.200 chiamate (−2,44 miliardi di lettura su 13,84, 18%; scrittura −8%), con 5.500 token a chiamata per le skill doppie, mentre il commento di `claude-progetto.sh` ne misura 8.420; la stima della #546 diceva −22% per la sola compattazione e questa −15%, perché i modelli semplificati sono diversi. Il campione dei modelli è piccolo (da 8 a 44 esecuzioni) e la differenza fra 0,92 e 0,95 non è significativa. `scala_modelli.py` non cambia il modello: serve a misurare se la scala servirebbe. `misura_contesto.py` va promosso non prima di 14 giorni dal merge (2026-12-13 se il merge è del 29/11) con l'ok di Jfs. Lo stdout dei due hook di compattazione non è verificato dal vivo: ci si basa su https://code.claude.com/docs/en/hooks, e se Claude Code non lo inietta resta l'archiviazione senza il promemoria.
### MS-0252 · 2026-11-27 · I box di rimando del ramo del rifiuto seguono i Doni v4-bis

- **Data:** 2026-11-27
- **PR:** —
- **ADR:** ADR-0007 ADR-0071
- **Temi:** doni v4-bis doni-v1 rituale resurrezione Hella ramo-del-rifiuto echi T9 T9-bis Collana seme-dormiente Scudo-del-Custode Pelle-di-Adamantio Rovo-Eldritch Aegis-Fang deflessione audit piani-fermi
- **Origine:** riga del 2026-11-27 «T9-bis, i box di rimando T9 seguono i Doni v4-bis» in `plans/CHANGELOG.md`
- **Testo:** L'audit settimanale del 27/11 sui piani fermi ha riletto TRASVERSALE e trovato che i box di rimando di T9 (luglio) erano tornati indietro: il lotto dei Doni v4-bis del 12/09 aveva aggiornato FASE0-TESTO e la matrice delle versioni, ma i box in ARC08-03, nel quickstart di ARC-09, negli hook di ARC-09 e nella mappa della Notte dei Drow descrivevano ancora i Doni v1 (sangue e DR 3/−, scintilla e Spontaneous Rebirth, respiro e veleni drow) e puntavano al master P3B archiviato. Jfs, il 27/11 alle 11:23 UTC, ha chiesto di riprendere i piani fermi, allinearli a quello che è stato fatto dopo e misurare cosa danno in più. Riscritti sei file con fonte `ARC07-DEF-3` §5; durante il lavoro sono emersi la riga «Doni mancati» di DEF-5 r.919, ancora sui Doni v1, e l'hook dello slot-dono, che valeva solo per il rifiuto totale mentre DEF-3 r.871-874 lo dà per ogni seme dormiente. Il custode del canone non ha trovato 🔴 e ha segnalato tre 🟡, corretti: la RD 3/adamantino conta solo contro i colpi fisici; il dono di Thorik si chiama «il +2 di deflessione», come nelle schede di Corona e Collana, e la Corona scende a +1; il rifiuto di Thorik fa reagire Aegis Fang (Volontà CD 14 contro l'Ego), che in ARC08-03 mancava. Misure contro main `21906369`: file vivi con termini dei Doni v1 da 4 a 0; file vivi col rimando al master archiviato da 11 a 7. Effetto sul tavolo attuale nullo: su main il rito non è giocato, l'esito è sul ramo di gruppo. Il valore è per i master ARC-08 non ancora scritti, che hanno ARC08-03 fra le fonti, e per ogni gruppo nuovo.
- **Trovato nel repo:** `08_La Battaglia Di Hammerfist/ARC08-03-REGISTRO-PERDITE.md` · `campaign/DM-QUICKSTART-ARC09.md` · `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-HOOKS-INTEGRATION-MASTER.md` · `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P3-BATTAGLIA-FINALE-FASE0-NOTTE-DEI-DROW-MAPPA.md` · `07_il Portale Della Forgia Eterna/ARC07-DEF-5-RITORNO-HAMMERFIST.md` · `08_La Battaglia Di Hammerfist/ARC08-11-PONTE-ARRIVO.md` · `plans/PIANO-REVISIONE-TRASVERSALE-COERENZA-E-QUALITA.md` T9-bis
- **Fuori dal repo:** `/mnt/project-files/audit-settimanale/piani-fermi-2026-11-27/A-ARC07-TRASVERSALE.md`
- **Solo qui:** Dei 7 file col rimando al master archiviato, quattro sono storici legittimi (`ARC07-00-INDICE`, DEF-3, la matrice, il `.hb.md` generato) e tre restano da correggere: la pagina della Collana r.10, `campaign/lore/campaign-premise.md` r.95, `skills/rumblingstone-campaign/references/campaign-artifacts.md` r.278 (questo chiede di ricostruire le skill). «Il +2 di deflessione» di `campaign/state.md` r.93 e r.457 e «metà del +2» di DEF-3 r.252 dicono la stessa cosa: confrontati su richiesta di Jfs (27/11) con la scheda della Corona (r.198-203, «la deflessione scende a +1») e con la Collana di Hella (r.101); state.md resta com'è. Le altre chiusure proposte dallo stesso audit (T8 superato, T9 chiuso senza banner su main, P13 di STATO, le immagini di T10-h con P12) sono decisioni di Jfs non ancora date, e il piano resta aperto. L'audit dava T9-bis per un lotto C; è stato eseguito come K (riga in `plans/REGISTRO-LOTTI.md`). Quattro rami aperti usano già MS-0244 (`2yp4ga`, `39qgl6`, `b2p08y`, `fv2zai`) e il controllo vuole la sequenza continua da main: il numero va rinumerato al merge.

### MS-0253 · 2026-11-27 · Sette piani fermi allineati a quello che il tavolo e i thread hanno già fatto

- **Data:** 2026-11-27
- **PR:** —
- **ADR:** ADR-0007 ADR-0090 ADR-0098 ADR-0114 ADR-0146 ADR-0149
- **Temi:** revisione-settimanale piani-fermi allineamento stato-e-ordine index card chiusure superato arc07 trasversale indagine marcatura banchi level-design ciclo-sessione
- **Origine:** riga del 2026-11-27 «Lotto 0 della revisione settimanale» in `plans/CHANGELOG.md`
- **Testo:** Jfs ha scelto il 27/11 di riprendere i sette piani fermi, allinearli a ciò che è stato fatto e misurare cosa danno in più. La revisione in sola lettura su `main` `21906369` ha dato un verdetto per piano: ARC07 da chiudere (B1 risolta dalle decisioni del DM del 18/10, log senza verbale, e del 05/11, PX nel registro); TRASVERSALE da chiudere tranne T9-bis; INDAGINE ridotto a I6 (I5 alla pista A di ARC-09); MARCATURA ripreso ridotto (312 «EL N» in 110 file, 0 incontri marcati nei master, `--tetto-el` verde solo perché vuoto); BANCHI chiuso quasi tutto (resta S3 su DEF-5); LEVEL ridotto a D4 e C2 sul Torrione; CICLO ripreso dal ramo della chiusura (0a senza menu, 0c, 1b). Alle 11:46 UTC Jfs ha chiesto una card per voce con la consigliata e cosa si perde; fra le 11:51 e le 11:58 ha scelto la consigliata su tutte: prompt da riscrivere, menu in attesa, Palio e Drappo «No, per ora», e la chiusura di B1, T8 (con l'avviso), T9, D13/P13, SVG di ARC-09 ai master, S0a, S0b, S1, S2, S4, S4-bis, P1, P2, P3, C1 (con le due righe nello standard), C3 al collaudo, D2, 2d. Questo lotto scrive le chiusure con la prova e lo stato vero di ciò che resta, senza riscrivere i diari: le sezioni datate di STATO e la tabella G0-G6 di ARC07 prendono una nota, non una riscrittura.
- **Trovato nel repo:** `plans/INDEX.md` · `plans/STATO-E-ORDINE-DEI-PIANI.md` §0, §2, §2-bis, §14.3 · i sette piani · `plans/PIANO-MASTER-DEF-ARC08-ARC09-STANDALONE.md` S2 · `plans/PIANO-COLLAUDO-E-GENERAZIONE-MAPPE.md` V3 · `skills/rumblingstone-mapmaking/references/standard-qualita-mappe.md` passo 4 · `skills/REGISTRO-NORME-EDITORIALI.md`
- **Fuori dal repo:** `/mnt/project-files/audit-settimanale/piani-fermi-2026-11-27/` (SINTESI, A-ARC07-TRASVERSALE, B-INDAGINE-MARCATURA-BANCHI, C-LEVELDESIGN-CICLO, CARD-VOCI con le ore delle scelte)
- **Solo qui:** Il 312 non si riproduce esatto da questo ramo: con la regex `\bEL \d{1,2}\b` sui 569 file di `validate_modules._file_di_gioco()` vengono 303 occorrenze in 104 file; il 312 in 110 è della revisione, con le esclusioni del 21/09 (`6992c99b`), e nel piano stanno tutti e due. Le consigliate minori dei tre file (I6 prima di I5, I5 sulla pista A, M1 ristretto ai master, il rilevatore che accetta `**EL:** N`, M2.2 assorbito da MASTER-DEF, P4 a MARCATURA come M2.6, S3 solo su DEF-5, C2 senza M8, D1 facoltativo in attesa, 2a ridotto, 1b come sola strada per chiudere un campo aperto) sono scritte come seguite: Jfs non le ha scelte una per una, e se ne cambia una si corregge il piano. Residui non toccati, perché fuori da un lotto di soli documenti di `plans/`: il 150 in `scripts/validate_modules.py` (r.138-139 e r.218) e in `scripts/specifiche-qualita.yaml` (r.121); il banner D10 su `PG/Artefatti/Artefatti-Pg/Sinergie_Artefatti_QuickReference.html` e la riga della MATRICE r.249-250; «XP non registrati» in `campaign/sessions/RETROATTIVI-ARC07-INFERRED.md` r.38 e r.63; i 3 box oltre 12 righe dell'handout di ARC-09 (D-d di BANCHI). Il messaggio di `misura_craft --box` («nessuna di queste soglie è sotto cancello») è falso dopo ADR-0059 e ADR-0146. La #539 (T9-bis) tocca le stesse righe di TRASVERSALE (checklist T7-T9) e la riga 27 di INDEX: chi entra secondo risolve il conflitto. Il numero MS-0253 va rinumerato al merge se un'altra PR prende prima lo stesso numero.


### MS-0254 · 2026-11-27 · Le misure dei componenti hanno un registro e un runner solo

- **Data:** 2026-11-27
- **PR:** —
- **ADR:** ADR-0155, ADR-0154, ADR-0099
- **Temi:** eval registro runner componenti tetto cricchetto lm-eval-harness openai evals fraction dal_set instradamento agenti skill canale testing
- **Origine:** riga del 2026-11-27 «E1, ADR-0155» in `plans/CHANGELOG.md`
- **Testo:** Scelta di Jfs del 27/11 su card (E1, la consigliata): un registro e un runner soli per misurare tutti i componenti, invece di un passo CI e un cricchetto per ognuno. Il registro `plans/eval/componenti.json` dichiara comando, set, metriche con il verso, tetto e canale; il tetto che vive già nel set si punta con `dal_set` e non si copia. Il runner `scripts/eval_componenti.py` riproduce i numeri dei due passi di prima (agenti 4/17, 4/17, 58/315; skill 17 omissioni, 1 violazione) e aggiunge il controllo che mancava: un tetto peggiorato rispetto al punto in cui il ramo si stacca dal ramo di base (`git merge-base`, commit `f6324c8a`) esce 1, salvo la rimessa di `raccogli_casi_agenti.py applica`. Senza il merge-base un tetto alzato su main dopo il ramo sembrava abbassato a mano.
- **Questioni aperte:** i quattro limiti noti del verificatore, in ADR-0155 «Limiti noti»: una voce tolta dal registro non si vede, la riga di rimessa si può scrivere a mano, in locale `gate_locale` non imposta `BASE` e il passo si salta, un JSON rotto su REF esce 1 e senza `git` c'è un `FileNotFoundError`.
- **Trovato nel repo:** `plans/eval/componenti.json` · `scripts/eval_componenti.py` · `scripts/tests/test_eval_componenti.py` · `.github/workflows/ci.yml` · `plans/adr/ADR-0155-un-registro-e-un-runner-per-le-misure-dei-componenti.md`
- **Fuori dal repo:** `/mnt/project-files/agenti-eval-2026-11-27/CANALE-MIGLIORAMENTO.md` (i lotti E0-E11 che entreranno come voci)
- **Solo qui:** ADR-0155 non è prenotato in `plans/adr-prenotati.json` (il thread non scrive su main): lo dichiara la PR. Il primo resoconto dell'agente sviluppatore si è interrotto per il limite d'uso settimanale; il thread ha verificato il lavoro lasciato (45 test verdi, runner al tetto) e l'ha finito. Il numero MS-0254 è il successivo a MS-0246 di main `7397b293`.

### MS-0255 · 2026-11-27 · Il verificatore legge i nomi degli incantesimi scritti in italiano, in inglese e con le note fra parentesi

- **Data:** 2026-11-27
- **PR:** #543
- **ADR:** ADR-0126
- **Temi:** regole verificatore incantesimi nomi lessico varianti greater parentesi non-verificabili lotto
- **Origine:** riga del 2026-11-27 «Nomi degli incantesimi» in `plans/CHANGELOG.md`
- **Testo:** dopo la #536 Jfs ha scelto su card il lotto da cui ripartire («Nomi degli incantesimi», contro dadi degli attacchi naturali, lotto 11 e lotto 10). Misura di partenza su main e5db6dc0: 152 schede, 3 violazioni, 424 non verificabili, di cui 108 con la regola `incantesimo.nome` in 15 file e 99 nomi diversi. Tre cause nel lettore, nessuna nelle schede. `_incantesimi_it` non usava le `varianti` del lessico, che pure le raccoglieva. Le forme inglesi «greater dispel magic» e «Greater Invisibility» non trovavano «Dispel Magic, Greater». La lista si spezzava a ogni virgola, anche dentro «(4 dardi, 1d4+1)» o dentro una marca fra quadre, e i pezzi come «1 minuto)» o «DC 18)» finivano fra i nomi. Dopo: 57 non letti (52 nomi), nessuna violazione nuova, la stessa misura rifatta su main 7397b293 prima della PR. Tre test nuovi in `test_verifica_scheda.py`, rossi su main e verdi qui. Suite intera verde a parte `test_validate_pg::TestDeriva`, il rosso casuale noto di xdist, che passa da solo.

  Seconda parte, stesso giorno. Jfs ha scelto su card «Correggo le schede al nome ufficiale» e poi, sull'elenco con file e riga (`/mnt/project-files/nomi-incantesimi-2026-11-27/ELENCO-NOMI-NON-UFFICIALI.md`), «Solo A, ARC-05 resta come il PDF». In 8 file i nomi del gruppo A diventano quelli di `lessico_it_35.tsv`. In ARC08-01 e ARC08-02 (Orion, Tempestas, Harbek) i nomi sono «Controllare Tempo Atmosferico», «Invocare Tempesta di Fulmini», «Invocare il Fulmine», «Neutralizza Veleno», «Camminare nelle Ombre», «Grido», «Suono Dirompente», «Rimuovi Maledizione» e «Fiotto Acido», anche nelle copie in prosa. Nel Bestiario cambiano Salvatore (Luci Danzanti, Individuazione delle Porte Segrete), Lomyn e Koth (aprire/chiudere, fiotto acido), Abbathor (distruggere viventi, allineamento imperscrutabile, incuti paura), Mira Serani (polvere luccicante, charme su persone, immagine silenziosa) e Avarthel (risveglio, invocare il fulmine, animale messaggero, gelare il metallo, ritarda veleno, randello incantato). Cambiano solo i nomi: nessun numero, CD o livello. Il regolista ha controllato ogni abbinamento con classe e livello. Ha trovato un vecchio nome rimasto in una copia in ARC08-01 r.2181 e un «ed» davanti a «suono» in ARC08-02 r.657, corretti entrambi. «Ammaliare Animali» di Salvatore è uscito dal gruppo A, perché Charm Animal non è nella lista del bardo (`verifica_scheda` lo dava come violazione). Misura sugli 8 file: `incantesimo.nome` 46 → 15, violazioni 0 → 0.
- **Trovato nel repo:** `scripts/verifica_scheda.py` (`_incantesimi_it`, `_forma_srd`, `_pezzi_della_lista`) · `scripts/tests/test_verifica_scheda.py` · `08_La Battaglia Di Hammerfist/ARC08-01-GUIDA-DM.md` · `08_La Battaglia Di Hammerfist/ARC08-02-SCHEDE-PERSONAGGI-REGOLAMENTO.md` · `Bestiario/villain/Salvatore/Salvatore.md` · `Bestiario/png/avarthel-druido-cr9.md` · `Bestiario/png/lomyn-redtongue-bardo8-cr8.md` · `Bestiario/villain/koth-signore-dei-dragoni-cr8.md` · `Bestiario/villain/abbathor-cleric11-cr11.md` · `Bestiario/villain/Mira_Serani/mira-serani-aranea-cr8.md`
- **Fuori dal repo:** `/mnt/project-files/nomi-incantesimi-2026-11-27/ELENCO-NOMI-NON-UFFICIALI.md`
- **Solo qui:** restano al DM: «Ammaliare Animali», «Nota Dissonante», «Luogo Silenzioso» e «Leggere il Futuro» di Salvatore (forse *ninna nanna* il primo); «Potere della Giustizia» in ARC08-01; «Urlo Superiore» (Greater Shout, ARC08-01 r.579 e ARC08-02 r.473), che il lessico non ha e che non si accorda con «Grido». Fuori dall'incarico, il regolista ha trovato due difetti già presenti in Abbathor: *allineamento imperscrutabile* (D) e *visione del vero* (D) non sono incantesimi dei domini Inganno e Male. Altri file scrivono gli stessi nomi non ufficiali senza che il verificatore li veda (Tempestas.md, Zin'thara, Ghaurush, il trickster drow, le appendici del Giardino, le mappe di Hammerfist, GUIDA-BESTIARIO): per toccarli serve una card. Dei 52 nomi rimasti dopo la prima parte, circa trenta sono incantesimi dell'SRD scritti con un nome italiano che non è quello ufficiale («Chiamare Fulmini» per «Invocare il fulmine», «risvegliare» per «Risveglio», «Sprazzo Acido» per «Fiotto acido», «randello magico» per «Randello incantato»). Se accettarli come sinonimi o correggere le schede al nome ufficiale lo decide Jfs su card. Gli altri sono incantesimi dei manuali (ipotermia, disidratazione, ragnatela di rovi) o prosa che la riga di livello si porta dietro. Il numero MS va rinumerato al merge se altri thread aggiungono voci.

### MS-0256 · 2026-11-29 · Il contesto fisso tiene agganci e le decisioni stanno negli ADR

- **Data:** 2026-11-29
- **PR:** #549
- **ADR:** ADR-0159 ADR-0139 ADR-0141 ADR-0151 ADR-0158
- **Temi:** contesto memoria indice tetto cricchetto regole paths classi note thread piattaforma
- **Origine:** riga del 2026-11-29 «Il contesto fisso tiene agganci, e le decisioni definitive stanno negli ADR» in `plans/CHANGELOG.md`
- **Testo:** Jfs ha chiesto il 29/11 un metodo per il contesto del progetto secondo le pratiche della community e di Claude, notando molte scelte definitive nel contesto. Il contesto fisso è ciò che entra a ogni chiamata: indice della memoria, regole senza `paths:`, CLAUDE.md. Metodo a classi: A regola di ogni turno (aggancio di una riga), B decisione definitiva (ADR e nota), C stato aperto (riga corta), D chiuso (archiviato con `memoria_custode.py` e tolto). Misure prima e dopo: `MEMORY.md` 12.287 → 3.755 byte; `rs-nucleo` 15.490 → 13.713 caratteri (script e piani 15.490 → 13.713, skill 24.352 → 22.575, configurazione 27.265 → 25.488, master d'arco 23.743 → 24.138, +395 per la regola nuova). Due cricchetti: `regole_fisse_caratteri` = 13713 in `plans/contesto/tetto.json` con `regole_claude.py --check-tetto` (in CI via test pytest) e `TETTO_MEMORIA` da 12 KB a 6.656 byte. Corretto `misura_contesto.py --aggiorna-tetto`, che cancellava le chiavi estranee del JSON. Aggiunta di Jfs: anche le note della memoria (98 file, circa 288 KB) si sfoltiscono, le superate dopo una copia redatta in `plans/memoria-progetto/`, le doppie fuse una per tema; lo fa il custode, esito 98 → 69 note (circa 288 → 215 KB; 31 tolte e salvate redatte in `plans/memoria-progetto/archivio/`, elenco nella nota note-archiviate-2026-11-29). Fonte delle pratiche: https://code.claude.com/docs/en/memory (CLAUDE.md sotto le 200 righe, regole con `paths:` caricate alla lettura di un file corrispondente, di `MEMORY.md` entrano all'avvio 200 righe o 25 KB), letta il 29/11. Nello stesso ramo, il commit 4c67b6d3 (lotto 3 di ADR-0158, `prove_skill.py --effort`): va dichiarato nella PR, senza esito misurato, perché il banco è fermo per il limite settimanale fino al 2/12.
- **Trovato nel repo:** `plans/adr/ADR-0159-il-contesto-fisso-tiene-agganci-e-le-decisioni-stanno-negli-adr.md` · `.claude/rules/rs-contenuti-gioco.md` · `scripts/regole_claude.py` · `scripts/memoria_storica.py` · `scripts/misura_contesto.py` · `plans/contesto/tetto.json` · `docs/how-to/GUIDA-CONFIGURAZIONE-CLAUDE.md` · `plans/memoria-progetto/`
- **Solo qui:** il risparmio in token è una stima con 3,5 caratteri per token: circa 2.480 a chiamata per l'indice e circa 510 per il nucleo nei compiti che lo caricano, intorno al 2,4% dell'avvio di 125.000 token; la misura vera viene da `misura_contesto.py --ultima` dopo il merge. La memoria non ha cancello in CI: solo `--tetto-memoria` (routine del lunedì, coordinatore) e il custode. Le note arrivano per pertinenza, quindi una regola spostata in nota può non arrivare, e il guadagno delle note sfoltite è piccolo e incerto: il vantaggio è che non arrivano fatti vecchi. Il master d'arco paga 395 caratteri in più. Il lotto 3 di ADR-0158 non ha esito misurato prima del 2/12.

### MS-0257 · 2026-11-27 · Il libretto dice che un comandante può morire, e Grimjaw abbattuto lo salvano i suoi

- **Data:** 2026-11-27
- **PR:** #537
- **ADR:** ADR-0093 ADR-0109
- **Temi:** arc08 pregen libretto comandante abbattuto gorthak grimjaw guardia-nera rianimare-morti tiamat morale stagione flamerule canone card
- **Origine:** riga del 2026-11-27 «Le ultime scelte di ARC-08 dopo la #525» in `plans/CHANGELOG.md`
- **Testo:** Dopo la #525 (MS-0234) restavano tre contraddizioni, e Jfs le ha chiuse su card il 27/11. (1) Il libretto `ARC08-18` §5 diceva «Un comandante non muore nell'assedio», contro la card del 26/11 «comandante a 0 pf nell'assedio». Ora dice: sotto metà dei pf fugge ferito e la carta esce dal giorno; portato a zero o meno prima della fuga è abbattuto e la carta esce dall'assedio; nei due casi +2 alla rocca, una volta sola. §6 ha la riga «fugge o è abbattuto», e la tabella del morale di `ARC08-DEF-2` dice che le righe che i giocatori non hanno sono tre. (2) La riga «Gorthak abbattuto» di `ARC08-DEF-2` §0-bis era provvisoria. Su card Jfs ha scelto prima «i suoi lo portano via», poi ha scritto (11:26 UTC) di aver invertito i due comandanti: Gorthak resta dov'è caduto e i troll se ne vanno senza di lui, come diceva la card del 26/11; Grimjaw invece, secondo in grado dopo il drago, lo riporta al campo la guardia nera. Una seconda card ha deciso che torna al finale della Sessione 4 indebolito: nell'assedio non torna, e nella 3A entra il capitano minore come prima. La guardia lo porta via con due orog, mentre gli altri coprono la ritirata fino alla morte; questo supera la lettura «combatte fino alla morte sul suo corpo» di D10 del 19/10. Il suo corredo se ne va con lui. Se era morente lo curano i sacerdoti guerrieri di Tiamat (chierici di 11° livello) e torna coi pf del finale meno il 20%; se era morto, o finito col colpo di grazia, gli preparano *rianimare morti* e perde un livello (SRD). Jfs aveva scritto «stregoni», ma nella 3.5 uno stregone non cura e non rianima. (3) Il box dell'alba di `ARC08-DEF-1` e la scheda dei sensi dicevano autunno; state.md r.16 e la scelta di Jfs del 25/11 dicono Flamerule, estate. Cambiata una parola per riga; la brina all'alba resta, perché in alta quota c'è anche d'estate.
- **Trovato nel repo:** `08_La Battaglia Di Hammerfist/ARC08-18-LIBRETTO-BATTAGLIA-CAMPALE.md` · `08_La Battaglia Di Hammerfist/ARC08-DEF-2-TRE-GIORNI-DI-SANGUE.md` · `08_La Battaglia Di Hammerfist/ARC08-DEF-1-OMBRA-SULLA-MONTAGNA.md` · `08_La Battaglia Di Hammerfist/ARC08-10-ESITI-E-CONTINGENZE.md` · `08_La Battaglia Di Hammerfist/ARC08-01-GUIDA-DM.md` · `Bestiario/villain/Generale_Grimjaw.md` · `Bestiario/mostri/orog-guardia-nera-guerriero6-cr7.md`
- **Fuori dal repo:** `/mnt/project-files/ponte-arc07-arc08-2026-11-25/DOMANDE-AL-DM.md`
- **Solo qui:** Su una terza card Jfs ha scelto che Grimjaw rianimato perda un livello di Guerriero (Guerriero 10 / Signore della Guerra 3, GS 14). Il regolista ha scritto la variante nel dossier, «Variante: Grimjaw rianimato (GS 14)», come riquadro delle differenze. Ha seguito l'uso del repo per le varianti (Ghaurush, Koth): niente secondo recinto, perché i lettori prendono il primo `gs:` del file, e niente titolo `##`, per ADR-0091. I numeri: 113 pf (13d10+42), 139 in Furia, BAB +13, spada +23/+18/+13, Presenza CD 18, ripiego a 56 e 28; CA, TS, iniziativa e gli 11 talenti uguali (il 10° livello da guerriero dà il talento, l'11° no). Due card hanno chiuso le sue due domande: al finale entra con 113 pf, e il grado perso esce da Cavalcare (+3 → +2). INFERRED aperti alla fine: 29 come su main. `rianimare morti` è letto su d20srd.org: perde un livello, si rialza coi pf pari ai DV, l'equipaggiamento resta. Le copie della scheda in `ARC08-02` §1 e `ARC08-01` mostrano solo GS 15. L'impronta delle creature cambia di una chiave, la lettura `senza_note` della scheda della guardia nera (5467 → 5694 caratteri), perché quella scheda dice ora che la guardia lo porta via; la fixture è rigenerata in un commit suo. Le copie del libretto e del box in `plans/esperimenti/giro-arc08-*` e `plans/scrittura/` sono archivio delle prove a freddo e restano com'erano. Il simulatore si ferma a 0 pf, quindi le sue cifre non cambiano. Resta aperto il secondo voto alla cieca sulla caduta (`voto-cieco/SCHEDA-2.md`, sei coppie). Prima del merge la catena autore-prosa-gioco, lettore-a-freddo e custode-canone ha trovato due buchi al tavolo, e Jfs li ha chiusi su tre card (27/11, 14:40 UTC): con una guardia sola Grimjaw è trascinato via, con nessuna resta dov'è caduto e al finale manca; i portatori escono al loro turno dalla rampa e per il finale conta lo stato alla caduta; al finale ha con sé solo i portatori. Corretti senza card: la guida non fa più «correggere a voce» il libretto; il libretto parla al «tu» e dice «una volta per duello»; Grimjaw inabile o morente al finale ha 97 pf (122 −20%), e così torna con meno pf che da rianimato (113, scelta di Jfs). L'impronta della guardia nera passa a 5762 caratteri. Resta aperto a Jfs se il −3 al morale dell'orda vale ancora quando Grimjaw torna al finale.

### MS-0258 · 2026-11-30 · Ragnhild e Yrsa hanno la loro scheda, e i numeri restano quelli della fonte

- **Data:** 2026-11-30
- **PR:** #554
- **ADR:** ADR-0093 ADR-0109 ADR-0118
- **Temi:** arc08 pregen ragnhild yrsa carte-dei-poteri punto-eroe sfida razza-preferita sfida-pressante maestra-del-sapere slot grimjaw morale brina rugiada card
- **Origine:** riga del 2026-11-30 «Le schede dei sei pregen per la serata del 30/11» in `plans/CHANGELOG.md`
- **Testo:** Ragnhild e Yrsa erano pregen senza scheda per i giocatori: `ARC08-15` ne dava quattro. Ora ci sono gli Handout 4a e 4b, con i numeri di `ARC08-02` §3 e la lista degli incantesimi di `ARC08-01`, e le carte dei poteri in «1-4b bis». Ogni carta finisce con la riga del punto eroe. La colonna «Battaglia campale» segue i precedenti del libretto `ARC08-18` §5: un muro che fa danni (Muro di Fuoco) vale come Barriera di Lame, 1d4+1 PFU; lo Stendardo sta dentro Comandare come la Presenza Comandante; Tattico e Strategia durano meno di un round di battaglia. Su card del 30/11 (08:27 UTC) Jfs aveva scelto di correggere due numeri che sembravano senza fonte: 7 slot di 2° per Ragnhild invece di 8, e +12 alla Sfida di Yrsa invece di +18. Le due premesse erano sbagliate, perché la card era stata fatta senza leggere `ARC08-01`. Gli 8 slot vengono dal segreto della Maestra del Sapere (`ARC08-01` r.1011). Il +18 è +12 dal livello più +6 dal bonus della razza preferita del cavaliere nano (PRD, Advanced Race Guide: «+1/2 to the cavalier's bonus to damage against targets of his challenge»), e il −2 alla CA del bersaglio contro gli altri è la Sfida Pressante dell'APG al 12° livello. Quindi i numeri della fonte sono quelli che c'erano, e `ARC08-02` non cambia. Altre letture: la Palla di Fuoco rapida ha CD 22, perché la metamagia non cambia la CD (SRD, talenti); la Mano Stringente di Bigby ha contatto +29, lotta +34, CA 20 e 84 pf. Sulla card del 30/11 (08:16 UTC) Jfs ha deciso che il −3 all'orda per un comandante abbattuto vale −1 finché Grimjaw è in campo, che chiude la domanda lasciata aperta in MS-0257. In `ARC08-DEF-1` la brina è diventata rugiada nella tabella dei sensi e nelle sentinelle; MS-0257 la teneva per l'alta quota, ma la serata del 30/11 l'ha chiesta coerente con l'estate. Il box del sentiero costruiva sulla brina il suono «di vetro»: due candidate sono andate al voto cieco, e Jfs ha scelto la B (30/11, 08:49 UTC), «La rugiada non si è ancora asciugata sulla ghiaia, e ogni passo la fa scricchiolare sotto gli stivali». Il resto del box è com'era.
- **Trovato nel repo:** `08_La Battaglia Di Hammerfist/ARC08-15-HANDOUTS-GIOCATORE.md` · `08_La Battaglia Di Hammerfist/ARC08-02-SCHEDE-PERSONAGGI-REGOLAMENTO.md` · `08_La Battaglia Di Hammerfist/ARC08-01-GUIDA-DM.md` · `08_La Battaglia Di Hammerfist/ARC08-DEF-1-OMBRA-SULLA-MONTAGNA.md` · `08_La Battaglia Di Hammerfist/ARC08-DEF-2-TRE-GIORNI-DI-SANGUE.md`
- **Fuori dal repo:** `/mnt/project-files/pregen-arc08/cieco-brina-def1-box-sentiero.md` · `/mnt/project-files/memoria-storica-coda/rendere-epica-la-parte-dei-pregen.md`
- **Solo qui:** Misure su `ARC08-15`: `validate_prosa` 2 rilievi e `ciclo_prosa segnala` 2 segnalazioni, gli stessi di main (r.33 «Le loro mani», box della litania con parentesi), nessuno nelle schede nuove. Termini ufficiali (ADR-0110): sconosciuti 0. Lezione: prima di una card sui numeri di un pregen si legge la Guida del DM dove la scheda li ricava.

### MS-0259 · 2026-11-29 · Il cricchetto dei tetti non salta più in locale

- **Data:** 2026-11-29
- **PR:** —
- **ADR:** ADR-0155
- **Temi:** eval componenti cricchetto gate_locale ci base ref origin locale
- **Origine:** riga del 2026-11-29 «correzione del limite noto 3» in `plans/CHANGELOG.md`
- **Testo:** Causa radice del limite 3 di ADR-0155: il passo CI dava il ramo di base con `env: BASE`, e `gate_locale.py` esegue `run:` con `bash -c` senza impostare `BASE` (sostituisce solo `${{ github.base_ref }}` nel testo), quindi `"origin/$BASE"` diventava `origin/`. Correzione: `"origin/${BASE:-main}"` nel comando; in CI `BASE` è sempre impostato e non cambia niente, in locale vale `origin/main`. Nessun codice nuovo in `gate_locale.py`: la shell espande il default. Il runner già stampa «il ref … non esiste qui, controllo saltato» ed esce 0 (test `test_un_ref_che_non_esiste_lo_dice_ed_esce_0`), e non si è toccato.
- **Questioni aperte:** restano i limiti 1, 2 e 4 di ADR-0155. Un clone senza `origin/main` continua a passare dicendolo, per scelta: in un clone shallow il controllo non è possibile.
- **Trovato nel repo:** `.github/workflows/ci.yml` · `scripts/tests/test_gate_locale.py` · `plans/adr/ADR-0155-un-registro-e-un-runner-per-le-misure-dei-componenti.md`
- **Solo qui:** Il numero MS-0259 è il successivo a MS-0258, ultima di main `76d9c018`; si rinumera al merge se un'altra PR prende prima lo stesso numero.

### MS-0260 · 2026-11-30 · Il salto del Rubino sostituisce la visione della Corona

- **Data:** 2026-11-30
- **PR:** #555
- **ADR:** ADR-0093 ADR-0109 ADR-0146
- **Temi:** arc07 arc08 salto rubino gemme pregen tempra artemis livello-negativo affaticato dara visione-corona handout-0
- **Origine:** riga del 2026-11-30 «Il salto del Rubino entra nei master» in `plans/CHANGELOG.md`
- **Testo:** Fino al 30/11 la serata dei pregen si apriva con il box «la visione della Corona» e le schede si davano con una proposta fissa (Borin a Thorik, Harbek a Hella, Dara a Tordek, Nala ad Artemis). Jfs ha scelto il salto: la luce del Rubino si divide in sei gemme, ogni giocatore ne sceglie una (Thorik per primo, poi l'iniziativa, frasi rilette senza le gemme prese) e l'essenza del suo personaggio entra nel nano di quella gemma per le tre serate di ARC08. La Tempra CD 20 di Artemis si tira alla partenza; affaticato comunque, il livello negativo se fallisce, segnati sulla scheda di Artemis e non sul nano, fino all'alba successiva all'arrivo (la durata è quella del master, la lettura «all'arrivo» è un'inferenza). Se nessuno prende la viola, Dara la muove il DM come guida della ricognizione.
- **Trovato nel repo:** `07_il Portale Della Forgia Eterna/ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md` (Scena 13-bis) · `07_il Portale Della Forgia Eterna/ARC07-DEF-5-RITORNO-HAMMERFIST.md` · `08_La Battaglia Di Hammerfist/ARC08-DEF-1-OMBRA-SULLA-MONTAGNA.md` · `08_La Battaglia Di Hammerfist/ARC08-15-HANDOUTS-GIOCATORE.md` · `08_La Battaglia Di Hammerfist/ARC08-11-PONTE-ARRIVO.md`
- **Fuori dal repo:** `/mnt/project-files/sessione-2026-11-30/` · `/mnt/project-files/memoria-storica-coda/preparare-la-sessione-del-30-novembre.md`
- **Solo qui:** Residui lasciati a Jfs perché toccano testo votato o canone: il box dello strappo «Il rosso vi stringe» in `ARC07-DEF-5` racconta ancora il viaggio; in `ARC08-15` la nota sulla Mente Vuota di Thorik parla della visione della Corona e «lo trovano nel finale» anticipa il ritorno; `ARC08-DEF-1` Scena 2 nomina ancora i quattro fissi; domanda INFERRED su Dara guida e prove di gruppo. `misura_ripetizioni_frasi --check` non girato: manca sentence-transformers nel container.

### MS-0261 · 2026-11-29 · Gli hook di Claude Code partono anche con uno spazio nel percorso

- **Data:** 2026-11-29
- **PR:** —
- **ADR:** ADR-0140
- **Temi:** hook settings claude project dir virgolette spazio percorso claude-progetto shlex quote
- **Origine:** riga del 2026-11-29 «E0» in `plans/CHANGELOG.md`
- **Testo:** Lotto E0 del canale di miglioramento. In `.claude/settings.json` i comandi degli hook sono dieci (il censimento ne contava sette): con uno spazio nel percorso la shell li spezzava in due parole. Ora citano `"$CLAUDE_PROJECT_DIR/…"` fra virgolette. `scripts/claude-progetto.sh` sostituiva la variabile con `shlex.quote(repo)`; dentro le virgolette nuove il percorso finiva fra apici e si rompeva, quindi ora si scrive il percorso senza quote di shell, con l'escape di barra rovesciata, virgolette, dollaro e apice inverso (valeva per i due punti dello script, progetto e utente). Misure: test nuovo rosso sul vecchio file (20 subtest falliti, 3 test passati, errore `python3: can't open file '/tmp/…/Repo'`), verde dopo (3 test, 20 subtest); con i due test vicini 33 passati e 25 subtest; `gate_locale.py --pre-push` 57 passi, 0 rossi. Il test non prova il comportamento reale di Claude Code: esegue i comandi con `bash -c` e stub al posto degli script. Come Claude Code espande la variabile e lancia il comando non è misurato.
- **Questioni aperte:** una prova con Claude Code vero, in una cartella con lo spazio, resta da fare. ADR-0140 dice solo che `$CLAUDE_PROJECT_DIR` è «sostituito dal percorso del repo» e non nomina `shlex.quote`: non toccato.
- **Trovato nel repo:** `.claude/settings.json` · `scripts/claude-progetto.sh` · `scripts/tests/test_hook_settings_percorso_con_spazio.py` · `scripts/tests/test_claude_progetto.py` · `scripts/scala_modelli.py` · `plans/PIANO-MISURA-AGENTI-E-AUTOMATISMI.md`
- **Fuori dal repo:** `/mnt/project-files/agenti-eval-2026-11-27/CANALE-MIGLIORAMENTO.md` (riga E0: «sono sette»; stato aggiornato a fatto)
- **Solo qui:** il numero MS-0261 segue MS-0260, ultima di main `27a1b1b9`; si rinumera al merge se un'altra PR prende prima lo stesso numero.

### MS-0262 · 2026-12-01 · Il salto del Rubino vale come una notte e il Salto Fiammeggiante ha il suo foglio

- **Data:** 2026-12-01
- **PR:** #558
- **ADR:** ADR-0109 ADR-0146
- **Temi:** arc07 arc08 salto rubino notte riposo livello 14 px bracieri salto-fiammeggiante diagonale tordek tre-quarti
- **Origine:** riga del 2026-12-01 «Il salto del Rubino vale come una notte di sonno» in `plans/CHANGELOG.md`
- **Testo:** Scelte di Jfs del 1/12. Il salto del Rubino conta come una notte di sonno: i pf sono quelli di una notte sola (SRD Natural Healing, 1 per livello e 1 punto di caratteristica, non il massimo); tornano gli incantesimi e gli usi giornalieri legati al riposo; l'affaticato passa, tranne quello del pegno di Artemis; ciò che il canone lega all'alba del 1372 (semi della Collana, Durik, Aura della Forgia: DEF-5, D17, D91) aspetta l'alba vera. Il 14° si prende al salto (prima: al primo riposo dopo la battaglia, D90): Thorik, Tordek e Artemis erano fermi a 104.999 PX per la regola di un livello alla volta, e i PX di Skullcrusher presi prima del salto a loro non si sommano; Hella lo prende se il registro del ramo di gruppo le dà almeno 91.000 PX. I bonus D9 del §3.3 restano; il pegno di Artemis resta fino all'alba dopo l'arrivo. Il foglio del Salto Fiammeggiante entra nella cartella dei Bracieri come 05b. Salto Fiammeggiante: un punto vale 3 m in lungo e 1,5 m in alto (card: «3 m, come il PDF del giocatore»); diagonale tre quarti e tre quarti (card), scritta in punti da Jfs: su = (p − ⌈p/4⌉) × 1,5 m, avanti = (p + ⌊p/2⌋) × 1,5 m. Il foglio del giocatore entra come `05b_Bracieri_Salto_Fiammeggiante.md` accanto alla scheda 05. Nella scheda 05 la formula orizzontale scritta a 1,5 m era sbagliata (i numeri dell'esempio no) e l'esempio chiamava «monaco 10» un personaggio da 15 m, che torna solo come nano con il movimento veloce.
- **Verifica:** la catena regolista, custode-canone, autore-prosa-gioco ha corretto la nota SRD *Jump* del foglio 05b, la CD della scheda 05, l'«o all'alba» di ARC08-11, le frasi D9 in ARC08-01, ARC08-10, ARC08-13 e nella Guida agli Scontri, ARC07-DEF-5 alle righe 120, 885 e 904, e `state.yaml`.
- **Questioni aperte:** il minimo di un quadretto per la diagonale con 1 punto; il WBL di ARC08-13 al 14° o al 13°; l'EL dell'ARC-08 con APL 14 (tetto APL+4) da ricontrollare; i PX di Hella sul ramo di gruppo; «Salto Infuocato» resta nel file 01 e «Fiammegiante» nelle copie deprecate della 05; la scheda di Fauci versione A (GS 16, CA 40) e le sue copie allineate attendono il sì di Jfs e non sono in questa PR.
- **Trovato nel repo:** `08_La Battaglia Di Hammerfist/ARC08-11-PONTE-ARRIVO.md` · `07_il Portale Della Forgia Eterna/ARC07-DEF-5-RITORNO-HAMMERFIST.md` · `07_il Portale Della Forgia Eterna/ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md` · `campaign/REGISTRO-PX.md` · `PG/Artefatti/Artefatti-Pg/Tordek/05b_Bracieri_Salto_Fiammeggiante.md` · `PG/Artefatti/Artefatti-Pg/Tordek/05_Bracieri_Gemelli_Scheda_PG_Completa.md` · `PG/Artefatti/ARTEFATTI-MATRICE-VERSIONI.md`
- **Fuori dal repo:** `/mnt/project-files/fauci-ricalcolo-2026-11-30/CHIARIMENTO-SALTO-FIAMMEGGIANTE.md` · `/mnt/project-files/fauci-ricalcolo-2026-11-30/foglio-salto/Salto-Bracieri-Gemelli.pdf` · `/mnt/project-files/memoria-storica-coda/preparare-la-sessione-del-30-novembre.md`
- **Solo qui:** il numero MS-0262 segue MS-0261, ultima di main `878ab3d8`; si rinumera al merge se un'altra PR prende prima lo stesso numero.

### MS-0263 · 2026-12-02 · Il piano di ripresa unificato: registro unico con caselle e misura

- **Data:** 2026-12-02
- **PR:** #560 (bozza)
- **ADR:** ADR-0161
- **Temi:** piani orchestrazione milestone piattaforma memoria documentazione readme mermaid rilascio
- **Origine:** richiesta di Jfs del 2026-12-02 (piano da completare punto per punto) e aggiunta delle 08:37 (revisione di README e documentazione a ogni rilascio, con diagrammi Mermaid e misura)
- **Testo:** `plans/PIANO-RIPRESA-ORCHESTRATA.md` raccoglie in un registro con ID stabili R-nnn i punti rimasti di sette fonti. Ogni punto ha Resp, Dip, Dal, Chiusura e Misura; WIP 1; `scripts/piano_ripresa.py` valida e misura. L'ondata H (R-080..085) rende regola la revisione di documentazione e README a ogni rilascio: README come punto di partenza, forma Diátaxis, diagrammi Mermaid (C4 e flussi), misura prima e dopo.
- **Verifica:** stato letto da `git log`, `gh api pulls/N`, `milestone_pronte.py`, `list_threads` il 2026-12-02; 53 test verdi; `--check` esce 0.
- **Questioni aperte:** percentuali TRASVERSALE (~96) e BANCHI (~92); riprendere o chiudere #548 (titolo 0159, file 0160); #557 si sovrappone al §3-ter; stato del lotto A e di #559 non verificabile da qui; come si controlla la sintassi Mermaid in CI (R-081).
- **Trovato nel repo:** main `286f408b` (#558); misura documentazione del 2/12: 31 file in `docs/`, 3 file con Mermaid, README di 274 righe.
- **Aggiunta delle 09:00 (Jfs):** gli automatismi devono essere veri. Codice in `piano_ripresa.py` (`--hook`, `--nodo-in`, `--diff-nodo`, `--visto`, cruscotto nel README, `--ramo`, `--stato`, `--potatura`, `--ricostruisci`, `--misura-mensile`, `graphlib` per i cicli) e `.github/workflows/piano.yml`; ADR-0161 regola 12. Python misurato: 3.14 dentro il rumore su tre script, uscita identica, lo spreco di token non dipende dalla versione; resta 3.13, 3.15 non misurata (installazione bloccata). Non eseguito: il workflow mai girato su GitHub; il job `visto` vuole il permesso di aprire PR; nessun hook all'avvio del thread. Scelte per Jfs su card: specchio nel file o in GitHub Projects, canale di 3.14/3.15, frequenza dello specchietto.
- **Fuori dal repo:** `/mnt/project-files/memoria-storica-coda/scrivere-il-piano-di-ripresa-unificato.md`
- **Solo qui:** il numero segue MS-0262; si rinumera al merge se un'altra PR lo prende prima.


### MS-0264 · 2026-12-02 · Il riscontro SRD sale a stable, bloccante, rete assente tollerata

- **Data:** 2026-12-02
- **PR:** #561 (bozza), nodo R-128
- **ADR:** ADR-0103 (stato: accettata, stable dal 2026-12-02)
- **Temi:** piattaforma canali stable srd ci promozione
- **Origine:** domanda di Jfs del 2026-12-02 («come ci perché c'è l'SRD in prova e mai definitivo?») e risposta su card, scelta «Sì, bloccante, rete assente tollerata».
- **Testo:** il job `riscontro-srd` di `ci.yml` perde `continue-on-error` e il «non bloccante» nel nome. Resta rosso per sha256 sbagliato (uscita 1) e file dei riscontri rotto (2); la rete assente (3) è un avviso e il passo di riscontro si salta, dicendolo nel riepilogo. Le discordanze restano al DM, senza `--strict`.
- **Verifica:** 30 corse su `main` lette dal 27/11 (15, 6, 8 e 1 per il 27/11, il 29/11, il 30/11 e l'1/12), tutte `success`; job nato in `982395d3` (2026-10-23); 0 falsi allarmi. La promozione del 14° giorno e delle 10 corse di ADR-0099 era già maturata: mancava l'ok del DM.
- **Questioni aperte:** il job «Riscontro SRD (ARC-08)» va aggiunto ai controlli richiesti del ruleset di `main`, lo fa Jfs dal web; il nome del job è cambiato.
- **Trovato nel repo:** R-128 elencava il riscontro SRD come primo caso; `# canale: testing dal 2026-10-23` era l'unico commento di canale con data oltre a quello dei convertitori su 3.14.
- **Fuori dal repo:** `/mnt/project-files/memoria-storica-coda/scrivere-il-piano-di-ripresa-unificato.md`
- **Solo qui:** il numero segue MS-0263; si rinumera al merge se un'altra PR lo prende prima.
### MS-0265 · 2026-12-02 · La guida di riferimento al piano di ripresa

- **Data:** 2026-12-02
- **PR:** #562
- **ADR:** ADR-0161
- **Nodo:** R-132
- **Temi:** piani documentazione diataxis mermaid test rilascio
- **Origine:** richiesta del coordinatore del 2/12: una guida che dica com'è fatto il piano di ripresa, che cosa fa ogni modo dello script e ogni job del workflow, e dove il sistema si ferma, scritta dopo la verifica di 17 richieste con file e riga.
- **Testo:** due pagine nuove, `docs/reference/RIFERIMENTO-PIANO-DI-RIPRESA.md` (formato del registro, modi di `piano_ripresa.py` con il test che li prova, controlli di `--check`, hook, job di `piano.yml`, soglie dei canali, limiti, stato per punto) e `docs/explanation/PIANO-DI-RIPRESA-PERCHE.md` (le ragioni delle scelte). Rimandi nel README e in `docs/INDEX.md`. ADR-0161 passa da proposta ad accettata: sì di Jfs sul piano e sul merge della #560, 2026-12-02 (via di Jfs in thread, rilanciato dal coordinatore alle 11:06Z). Nodo R-132 nell'ondata H, aperto: si chiude col Visto della PR.
- **Verifica:** la classe `TestGuida` in `scripts/tests/test_piano_ripresa.py` (4 prove) porta i test del piano a 57. Il test dei diagrammi controlla la parola chiave e le parentesi, non la sintassi di Mermaid; la guida lo dichiara.
- **Questioni aperte:** la sintassi Mermaid non è compilata da nessuno (R-081); le due pagine non hanno una misura prima e dopo (manca `misura_documentazione.py`); i job `lunedi` e `promozioni` non sono mai girati e la guida lo dice, ma non l'ha riletto su GitHub; `plans/INDEX.md` riga 100 dice ancora che ADR-0161 attende il merge della #560.
- **Trovato nel repo:** main `2975f898`; registro a 104 punti col nodo nuovo, 2,9% chiusi.
- **Solo qui:** la voce nasceva come MS-0264 e si è rinumerata in MS-0265 perché la #561 aveva preso 0264; il merge della #562 è del 2/12 (SHA 8d26e5a9) e ha aperto da solo la PR del Visto #563, la prima prova reale del job `visto` e del permesso Actions.

### MS-0266 · 2026-12-02 · Il merge non passa in silenzio: «Chiude:» e auto-merge

- **Data:** 2026-12-02
- **PR:** #564
- **ADR:** ADR-0161, ADR-0099
- **Nodo:** R-135
- **Temi:** piani ci visto merge automatismi
- **Origine:** al merge della #560 il passo «Scrive il Visto e apre la PR» è risultato saltato (corsa 46867975890 su `2975f898`); Jfs e il coordinatore hanno chiesto di evitare il silenzio prima e dopo il merge e di far unire da sole le PR del piano verdi.
- **Testo:** il passo salta per progetto, perché parte solo con «Nodo: R-nnn» e «Chiude: sì», e il corpo della #560 non aveva la seconda riga; non era un guasto del workflow. Nuovo modo `--chiude-in` e passo nel job `controlli` (canale testing dal 2026-12-02, non bloccante) che mostra la riga da aggiungere; il job `visto` scrive nel riepilogo quando c'è il nodo e manca «Chiude: sì». Regola 17 del piano e riga nella guida: messa pronta, una PR del piano verde si unisce con l'auto-merge di GitHub in squash.
- **Verifica:** `test_chiude_in_testo` (5 casi) porta i test del piano a 58. Misura reale: sul merge della #562, con «Chiude: sì» nel corpo, il passo è partito e ha aperto la PR #563 come bozza, quindi il permesso «create pull requests» c'è.
- **Questioni aperte:** il passo nuovo non è mai girato su una PR vera prima di questa; la promozione a stable va misurata con `--promozioni` (14 giorni, 10 corse); il merge della #562 è avvenuto con stato «unstable» sul via del coordinatore e non deve ripetersi: con l'auto-merge lo stato lo decide GitHub.
- **Trovato nel repo:** main `8d26e5a9`; la riga del changelog della #562 portava ancora MS-0264, corretta qui.

### MS-0267 · 2026-12-02 · Le PR del bot partono con il token di una GitHub App

- **Data:** 2026-12-02
- **PR:** #565
- **ADR:** ADR-0161
- **Nodo:** R-136
- **Temi:** piani ci visto github-app action-required
- **Origine:** la PR del Visto di R-132 (#563) è rimasta con i controlli richiesti fermi; Jfs ha scelto la GitHub App al posto del lancio di CI dal passo, del PAT e del bypass del ruleset.
- **Testo:** le corse esistono, aperte da github-actions[bot] con evento pull_request, ma finiscono in `action_required` (CI 46877084207, Piano 46877084057); non è la regola anti-ricorsione. Il ruleset 23944256 richiede quattro controlli di `ci.yml`. `piano.yml` crea ora il token con `actions/create-github-app-token` v3.3.0 (SHA 64ab729a), da variabile `PIANO_APP_ID` e segreto `PIANO_APP_PRIVATE_KEY`; senza App il passo fallisce senza fermare il job e il ripiego lancia `ci.yml` sul ramo (`actions: write`). Regola 18 del piano.
- **Verifica:** il workflow è YAML valido e i 58 test del piano passano; variabile, segreto e installazione dell'App non sono leggibili dal token di sessione (403), quindi la prova vera è la PR del Visto di R-135.
- **Questioni aperte:** la prova reale; la v3.4.0 dell'azione (18 novembre) si valuta dopo l'anzianità; `release.yml` non apre PR e non cambia.
- **Trovato nel repo:** main `9c39ea9b`.

### MS-0268 · 2026-12-02 · Il piano ha la sequenza concordata e i nodi che mancavano

- **Data:** 2026-12-02
- **PR:** #566
- **ADR:** ADR-0162, ADR-0161
- **Nodo:** R-133, R-134, R-137, R-138, R-139, R-140, R-141
- **Temi:** piani ordine sequenza earlragnar78 ritiro-ci colloca thread
- **Origine:** Jfs ha chiesto se le tante aggiunte del 2/12 avessero fatto perdere passi e ordine, e un elenco completo con i test mai provati.
- **Testo:** R-133 e R-134 erano citati ma non esistevano come nodi; R-125..R-127 dipendono da R-119, che dipende da R-100 e R-101 senza Visto (la misura di R-100 dice «oggi assente»: `instradamento_agenti.py` non conosce «Nodo:»). `ordine()` ordinava per `(Padre, id)` e non poteva rendere la sequenza A, B, C. Nuovo campo `Ordine:` con ordinamento e blocco «Sequenza concordata»; sette nodi nuovi (R-141: che cosa fa il grafo alla chiusura di un nodo, con card nei casi dubbi); ADR-0162 per EarlRagnar78.
- **Verifica:** 63 test del piano; `--check` integro a 112 punti. La sequenza stampa R-090 pronto e il resto fermo dal bootstrap.
- **Questioni aperte:** R-128 dipende da R-120 (card di Jfs); la divergenza con EarlRagnar78 non si legge da qui; le Dip di A vanno chiuse con i Visti reali, non riscritte.
- **Allentamento di un controllo (13:57, via il coordinatore):** il controllo «La PR tocca solo il proprio nodo» bocciò la PR perché `Ordine` cambiava su 40 nodi; `--diff-nodo` ora ignora solo `Ordine`. Test negativo (5 sottoprove): stato, Visto, Dip, testo e titolo di un altro nodo restano bocciati anche insieme a `Ordine`. R-120 sale a testing per scelta di Jfs su card.
- **Trovato nel repo:** main `4a87947f`.

### MS-0269 · 2026-12-02 · Il ramo di archivio sta su EarlRagnar78, non sul fork

- **Data:** 2026-12-02
- **PR:** #567
- **ADR:** ADR-0162
- **Nodo:** R-138
- **Temi:** earlragnar78 archivio divergenza
- **Origine:** il coordinatore ha corretto la card a Jfs: avevo scritto che il ramo di archivio andava sul fork.
- **Testo:** `git rev-list --count HEAD..FETCH_HEAD` dà 15 e `FETCH_HEAD..HEAD` dà 1.255 (1.254 commit più un merge). I commit in più sono di gsamuele78. La PR di allineamento mette l'albero del tag sopra il `main` di EarlRagnar78: quello che lassù si perde sono i suoi 15 commit e lo stato attuale. Il job crea quindi `archivio/pre-allineamento` su EarlRagnar78 prima della prima PR e si ferma se non ci riesce.
- **Verifica:** i due conteggi rifatti oggi con `git fetch`.
- **Questioni aperte:** la card a Jfs va riaperta con il testo giusto; la configurazione dell'App resta di Jfs.
### MS-0270 · 2026-12-02 · Il cancello degli agenti chiede la riga «Nodo:»

- **Data:** 2026-12-02
- **PR:** #568
- **ADR:** ADR-0161
- **Nodo:** R-100
- **Temi:** piani cancello nodo hook instradamento
- **Origine:** bootstrap della fase A: R-119, R-120 e R-128 attendono R-100.
- **Testo:** `decidi_cancello` ferma un thread con la catena scritta e senza la riga «Nodo:», con il rilevatore di CI `piano_ripresa.RE_NODO`. La Misura del nodo diceva «esce 1»: il protocollo degli hook blocca con 2, quindi la Misura è stata corretta, non il codice. Un thread senza catena scritta passa, per non fermare lavoro su un riconoscimento sbagliato. Le fixture dei test esistenti hanno ora una riga «Nodo: nuovo».
- **Verifica:** 83 test del file (80 prima, 3 falliscono senza il codice nuovo); gate locale in PR.
- **Questioni aperte:** il Visto di R-100 va scritto dopo il merge; un thread avviato prima di oggi, senza «Nodo:», dovrà usare `--deroga`.

### MS-0271 · 2026-12-02 · I Visti escono in ordine e il README ha un solo scrittore

- **Data:** 2026-12-02
- **PR:** #573
- **ADR:** ADR-0161
- **Nodo:** R-142
- **Temi:** piani visto readme automazioni conflitti
- **Origine:** Jfs, 2/12 alle 15:12 e 15:19: molte PR del piano falliscono, il Visto di R-100 dice che R-093 non è fatto, il README dovrebbe prendere il numero dal gestore come gli ADR prenotati.
- **Testo:** nessun deadlock. Le PR #569..#572 erano ferme sul controllo richiesto ancora in corso. I rossi di «Piano» (15 corse su 53 delle PR) venivano dal blocco del README, che cambia a ogni Visto. Il Visto di R-100 dichiara giusto che R-093 non è fatto: l'auto-merge non rispetta l'ordine delle dipendenze. `--visto` esce 3 senza scrivere se una dipendenza non è `[x]`; il job `visto` apre una PR di Visto alla volta e riparte al merge della precedente; il blocco del README lo scrive solo il job `readme` su main, con una PR a ramo fisso e auto-merge. `--check-readme` non gira più nelle PR.
- **Verifica:** 65 test del file, uno nuovo (`test_visto_fuori_ordine_resta_in_attesa`). Non eseguito: i due job non sono mai girati su GitHub. Riconciliazione del lunedì e promozione dei canali non hanno nessuna corsa: serve un lancio manuale di Piano.
- **Questioni aperte:** il job `visto` guarda le ultime 30 PR unite; «Piano» come controllo richiesto solo dopo la promozione a testing; le tre PR #570..#572 hanno l'auto-merge spento e vanno riaccese in ordine R-093, R-101, R-100.

### MS-0272 · 2026-12-02 · Il piano non dà falsi allarmi e il riepilogo ha una casa

- **Data:** 2026-12-02
- **PR:** #575
- **ADR:** ADR-0161
- **Nodo:** R-143
- **Temi:** piani automazioni cron riepilogo issue client-id
- **Origine:** Jfs, 2/12 alle 15:28 e 15:59, dopo il primo lancio a mano di Piano; il coordinatore alle 15:29 con gli otto difetti.
- **Testo:** i falsi positivi di «Piano contro git» (R-128, R-133, R-136, R-138, R-142) venivano da `^Nodo: R-nnn` cercato in tutto il corpo, compresi i corpi concatenati di uno squash (#566) e i commit con «Chiude: no». Ora conta il paragrafo che comincia con «Nodo:» e il suo «Chiude:». Due cron separati (lunedì 06:30, ogni giorno 05:00 UTC), i riepiloghi in due commenti della issue «Stato del piano» con `GITHUB_TOKEN` (permesso `issues: write`, non l'App), e un passo che fallisce se main è fermo da più di 45 giorni. R-120 e R-124 restano due nodi: sono i gradini testing e stable di ADR-0099 e il rilevatore dei duplicati li salta. Le anomalie della #573 (solo CodeQL sul push) non si sono ripetute: sul push della #571 i job `visto` e `readme` sono girati e il bot ha aperto la #574. `create-github-app-token` v3.3.0 ha `client-id` e dichiara `app-id` deprecato; il Client ID non si ricava da qui (le API `apps/...` rispondono 403), va letto dalla pagina dell'App. Non provato: se l'`iss` del JWT accetta l'ID numerico nel campo `client-id`.
- **Verifica:** 68 test del file (3 senza il codice nuovo falliscono). Non eseguito: i due cron e lo script `piano_issue.sh` non sono mai girati su GitHub.
- **Questioni aperte:** variabili `PIANO_APP_CLIENT_ID` e `DISTRIB_APP_CLIENT_ID` da impostare (Jfs); quattro card con i 21 nodi che attendono Jfs (consegnate dal coordinatore); R-069: Sourcery è tornato, resta Codex.

### MS-0273 · 2026-12-03 · R-138: la prova a secco della distribuzione

- **Data:** 2026-12-03
- **PR:** #576
- **ADR:** ADR-0162
- **Nodo:** R-138
- **Temi:** distribuzione EarlRagnar78 app ruleset auto-merge dry-run
- **Origine:** Jfs, 2/12 alle 14:39 e 15:06 (App, ruleset e auto-merge su EarlRagnar78); il coordinatore, 3/12, per la prova a vuoto.
- **Testo:** il workflow `distribuzione.yml` parte solo a mano e rifiuta di girare se `dry_run` non è vero. Con il token della seconda App (variabili `DISTRIB_APP_CLIENT_ID` o, finché manca, `DISTRIB_APP_ID`; segreto `DISTRIB_APP_PRIVATE_KEY`, ambiente `piano`) `scripts/distribuzione_dry_run.py` legge `EarlRagnar78/Rumblingstone`, verifica auto-merge e squash attivi e, sul ramo main, la regola di PR obbligatoria e il divieto di force push, poi misura commit nostri, commit loro e file diversi. Esce 1 se una condizione manca. Il token arriva allo script dalla variabile `DISTRIB_TOKEN` (`--token` resta ma è sconsigliato: su argv si vede nei processi); a `git` va come intestazione `http.extraheader` fissata con `GIT_CONFIG_*`, non nell'URL, e a `gh` come `GH_TOKEN`. Senza token l'uscita è 2. Gli errori di `gh` riportano lo stderr con il token mascherato, e `rules/branches/main` si legge una sola volta. Nel workflow il checkout ha `persist-credentials: false`, e il passo `Misura` scrive l'esito su file, ne stampa il contenuto, lo aggiunge al riepilogo e solo allora esce con il codice dello script: con `tee` in pipe l'uscita 1 si sarebbe persa.
- **Verifica:** sei test del file, quattro nuovi (token da ambiente e non su argv, uscita 2 senza token, stderr di `gh` senza token, regole di main lette una volta). Smoke del manifest: `--help`. Non eseguito su GitHub: il workflow deve stare su main prima che Jfs lo lanci da Actions.
- **Questioni aperte:** Jfs lancia «Distribuzione (prova a secco)» dopo il merge e legge il riepilogo; la prima PR vera resta di R-138 e non prima del 2026-12-16. Limiti noti: i permessi dell'App non sono ristretti, e non lo saranno finché non c'è un primo run reale che dica quali servono. Se `allow_auto_merge` manca nella risposta, il messaggio dice «spento» ma il campo è ignoto (nel JSON è `null`). La divergenza è quella di main (checkout fissato su `ref: main`); una regola con attori di bypass passa comunque il controllo; il job ha `timeout-minutes: 10` e i comandi un timeout.

### MS-0274 · 2026-12-03 · Il coordinatore conta i token prima di avviare thread in parallelo

- **Data:** 2026-12-03
- **PR:** #577
- **ADR:** ADR-0163
- **Nodo:** R-144
- **Temi:** token consumi contatore thread parallelo coordinatore budget
- **Origine:** Jfs, 3/12 alle 05:15: avviare da 2 a 4 thread insieme quando, sommati con il coordinatore, stanno dentro i token; un contatore totale richiamabile dal coordinatore; attivato in automatico sul piano e sull'avvio dei thread.
- **Testo:** `get_session` dà per ogni sessione dell'account i token (ingresso, uscita, cache letta e scritta), il costo e il contesto usato; solo sulla sessione chiamante dà lo stato della finestra di 5 ore e il suo reset. Non si legge la quota residua: il costo è il prezzo equivalente dell'API e il limite settimanale si vede solo dopo che è scattato. `ccusage` e `/cost` leggono i transcript locali e ogni thread è un container a sé, quindi non bastano. `usage` è cumulativo: la spesa della settimana è la differenza dall'ultima istantanea prima del reset, dove manca la base conta per intero ed è «sovrastima». Regola, scritta come euristica: ATTENDI con finestra non «allowed», istantanea oltre 30 minuti o limite settimanale dopo il reset; altrimenti k thread sotto il 70% del budget a 31,6 $ l'uno (mediana degli 89 thread di `thread.tsv`), al più 4 e al più N. Budget 300 $ INFERRED; `calibra` lo ricava solo da un'istantanea presa mentre il limite è attivo. Il coordinatore non ha il repo: usa la copia di `--installa /mnt/project-files/consumi/`, verificata con `--check-copia`.
- **Verifica:** 31 test unittest, 35 casi con i sottotest (`scripts/tests/test_contatore_token.py`), visti da pytest e da `unittest discover`. Prova su due record reali del 3/12: 76,98 $ su 300 $ (25,7%), entrambi sovrastimati, finestra «allowed», `verdetto 4` dà AVVIA 4.
- **Questioni aperte:** mai girato nel flusso del coordinatore; il budget va ricalibrato al primo limite registrato; la mediana di 31,6 $ viene da un mese di thread; la copia in `/mnt` può restare indietro rispetto a `main`; il numero 0163 non è in `plans/adr-prenotati.json` perché questo ramo non scrive su main (lo dichiara la PR).

### MS-0275 · 2026-12-03 · INDEX e piano LEVEL-DESIGN tornano a dire lo stesso stato

- **Data:** 2026-12-03
- **PR:** #578
- **ADR:** —
- **Nodo:** R-059
- **Temi:** level-design index percentuali allineamento piani
- **Origine:** audit del 30/11 (DIMENTICATI), nodo R-059 del piano di ripresa.
- **Testo:** dopo la revisione del 27/11 (MS-0253) la riga di `plans/INDEX.md` diceva «pianificato 0%», la testa del piano «in corso» con «gli altri sei lotti da fare», la riga di stato «0%, nessun lotto chiuso su sette», mentre la checklist in fondo dava C1 e D2 ☒ e C3 spostato. Ora tutti dicono 🟡 in corso, 43%: 3 lotti su 7 chiusi o spostati (C1, D2 superati, C3 a COLLAUDO-MAPPE V3). Il conto è una scelta di lettura: C3 non è fatto, ma il piano non lo possiede più. D4 è riscritto (cancello test_prompt_media_senza_ip.py (tolto il 4/12)) ma non conta finché il DM non verifica a occhio.
- **Verifica:** nessun lotto è avanzato dopo il 27/11 (`git log` su piano e `campaign/ai-media-prompts/` dal 27/11: solo allineamenti). Nessuna misura di codice.
- **Questioni aperte:** la verifica a occhio di D4 (DM); C2 sul Torrione di Vedetta prima che si giochi ARC-08. Il numero MS va riverificato al merge.

### MS-0276 · 2026-12-03 · R-145: l'hook del Nodo legge anche la riga indentata

- **Data:** 2026-12-03
- **PR:** #580
- **ADR:** —
- **Nodo:** R-145
- **Temi:** piani hook nodo relay rientro regex
- **Origine:** il coordinatore, 3/12 alle 05:46: un messaggio relay con la riga «Nodo: R-059» rientrata dentro `<note>` non veniva riconosciuto dall'hook di R-100.
- **Testo:** `RE_NODO` in `scripts/piano_ripresa.py` cercava «Nodo:» a inizio riga e basta; ora ammette spazi e tabulazioni prima (`^[ \t]*Nodo:`). Il difetto era di R-100, che ha introdotto il cancello sulle istruzioni. Il rilevatore è unico, quindi la stessa regex serve anche alla CI sul corpo della PR: una riga «Nodo:» rientrata vale lì come dichiarazione, e un esempio rientrato in un blocco di codice conterebbe come tale. Si è scelto di non tenere due regex, perché il cancello e la CI devono dare la stessa risposta sullo stesso testo.
- **Verifica:** i due file di test passano (`test_piano_ripresa.py`, `test_instradamento_agenti.py`), con un caso nuovo sul messaggio relay con «<note>\n      Nodo: R-059\n</note>». Il nodo resta `[ ]` finché il job `visto` non scrive il Visto al merge.
- **Questioni aperte:** il numero MS-0276 viene dall'ordine di arrivo dopo la #578. Esempi rientrati in blocchi di codice dei corpi di PR: nessuna misura di quanti ce ne siano.

### MS-0277 · 2026-12-03 · Il coordinatore sceglie i nodi da avviare insieme

- **Data:** 2026-12-03
- **PR:** #581
- **ADR:** —
- **Nodo:** R-146
- **Temi:** paralleli thread coordinatore file in comune dipendenze token contatore
- **Origine:** coordinatore, 3/12 alle 05:46, e Jfs, 3/12 alle 05:42: dopo il contatore dei token (R-144) il coordinatore aveva il tetto ma non la scelta dei nodi da avviare insieme.
- **Testo:** `piano_ripresa.py --paralleli N` parte dai pronti di `--ordine`, nello stesso ordine. Scarta il nodo `[~]` o con `Thread:`, quello che dipende da un nodo scelto o da cui un nodo scelto dipende (anche indirettamente) e quello che dichiara un file in comune con un nodo scelto o con un filone non fermo di `plans/lavoro-in-corso.json` (campo `repo`). I file di un nodo sono i percorsi fra apici inversi in titolo, `Fonte`, `Chiusura` e `Misura`; piano, CHANGELOG, INDEX, memoria storica, README e MEMORIA non contano, perché li tocca ogni PR e le PR le serializza il coordinatore (ADR-0161, regola 10). Il tetto viene dal verdetto di `contatore_token.decidi` (ADR-0163), importato e non copiato: con ATTENDI l'uscita è 3, con AVVIA k se ne propongono al più min(N, k); qualunque errore nel calcolo vale ATTENDI. Esce 0 con almeno un nodo, 3 con ATTENDI o senza nodi, 2 se N è minore di 1.
- **Verifica:** `python3 -m pytest scripts/tests/test_piano_ripresa.py -q`, con la classe `Paralleli` (verdetto simulato). Sul piano reale, senza istantanee nel registro dei consumi, `--paralleli 3` stampa «ATTENDI: nessuna istantanea della finestra di 5 ore» ed esce 3; con il verdetto simulato a AVVIA 3 propone R-119, R-142 e R-081 senza scarti.
- **Questioni aperte:** il criterio delle dipendenze è vacuo sui pronti reali: un pronto ha per definizione tutte le dipendenze fatte, quindi due pronti non dipendono mai l'uno dall'altro; la verifica è stata fatta su candidati arbitrari. L'estrazione dei file è un'euristica sugli apici inversi e non vede un file che il nodo tocca senza nominarlo. Senza registro dei consumi risponde ATTENDI (euristica del contatore). Il numero MS-0277 e la PR #581 sono provvisori: la #578 e la #580 potrebbero prenderli, e chi unisce dopo rinumera. R-145 vive nella #580 e non è su main, per questo il nodo è R-146 con `Dip: R-144`.

### MS-0278 · 2026-12-03 · R-054: Corona allo stadio 3 e Aegis Fang allo stadio 1

- **Data:** 2026-12-03
- **PR:** —
- **ADR:** ADR-0071
- **Nodo:** R-054
- **Temi:** corona aegis-fang artefatti matrice-versioni scheda-giocatore
- **Origine:** Jfs, 2/12 e 3/12 (messaggi relayati dal coordinatore)
- **Testo:** vale la scheda completa della Corona con il Rubino speso (2/12); Aegis Fang allo stadio 1 e il Rituale 4 è da considerare giocato (3/12). Le pagine per stadio, giocatore e DM, esistono già per tutti gli artefatti; mancano solo la sezione «Hook e collegamenti» nelle pagine DM e alcune pagine di Anello (S1 giocatore, S2) e Collana (S0 giocatore). Il metro per portare gli altri artefatti allo stesso livello è in `/mnt/project-files/r-054/METRO-ARTEFATTI.md`, in quattro ondate.
- **Cosa cambia:** scheda «stato attuale» della Corona, matrice versioni e alcune pagine HTML. Corretti il dono a Hella (+3 base, +2 col dono), il futuro della Senzienza e l'Intuito di Moradin duplicato. Decisioni di Jfs del 3/12: la Corona non si toglie mai, nemmeno a tre gemme (la scena del Dono a Hella resta com'è, è passata); Aegis stadio 1 vale dal Rituale 4, già oggi. «Deviazione» uniforme nella serie Corona (traduzione 3.5 di deflection). Valore Aegis stadio 1: 128.330 mo (equivalente +8 con Dragondoom, base 330 compresa), 98.330 al conto completo a +7; Dragondoom (MIC p. 33) non verificato, prezzo di Condotto e Senzienza INFERRED.
- **Verifica:** `test_versioni_artefatti.py` 5 passati; `validate_pg.py` 4 schede coerenti. Il contenuto delle pagine HTML non è stato riletto riga per riga.
- **Questioni aperte (card a Jfs):** quando arriva il +4 CAR di Thorik (`campaign/state.md` r.93 dice al rito dello Smeraldo, le pagine «Quando l'hai indossata»); se la Corona si toglie a tre gemme; correzione di `state.yaml` sul ramo di gruppo con quattro domande INFERRED; conflitto di `campaign/REGISTRO-PX.md` nel merge di main sul ramo di gruppo. La matrice §2 di Aegis ha ancora righe stantie (lotto T10-e, «pre-risveglio pieno») e la nota T4-a.

### MS-0279 · 2026-12-03 · R-054 ondata 1b: hook e collegamenti di Corona e Aegis

- **Data:** 2026-12-03
- **PR:** —
- **ADR:** ADR-0071
- **Nodo:** R-054
- **Temi:** corona aegis-fang artefatti hook pagine-dm
- **Origine:** Jfs, 3/12 (schede DM con hook e collegamenti per tutti gli artefatti)
- **Testo:** sezioni «Hook e collegamenti» solo DM nelle pagine `03_Corona_3_Gemme_DM.html` e `01_Aegis_Fang_Stadio1_DM.html`. Contro Fauci vale il Bane (+2 tiro, +3d6, ×4, Scosso) più il Taglio del Cacciatore; la Dragondoom vale contro gli altri draghi Enormi; il cumulo con il Bane è INFERRED. Fonti per percorso, state.md citato per sezione e chiave, mai per riga. Restano aperti: CONSEGUENZE-ECHI r.31 dà +1 alla Corona dopo il dono, D5 e DEF-5 +2; «deflessione» in state.md e in ARC07/ARC09; Aegis «+2» o «pre-risveglio» in ARC09 P2 e P3; DEF-5 §3 citato al posto di §4 nella parte DM già esistente della Corona (r.271, r.275).

### MS-0280 · 2026-12-03 · R-119: gli automatismi del piano sono dichiarati in unstable

- **Data:** 2026-12-03
- **PR:** #587
- **ADR:** ADR-0099, ADR-0161
- **Nodo:** R-119
- **Temi:** unstable canali piano automatismi falsi allarmi piano.yml
- **Origine:** coordinatore, 3/12: dopo la #581 viene R-119, e quando entra parte il thread fresco di R-127.
- **Testo:** `piano_ripresa.py`, l'hook del Nodo e `piano.yml` stanno in unstable dal 2026-12-02, merge della #560. Il job `controlli` blocca già la PR: il periodo di prova conta i falsi allarmi e non tiene spento il controllo; l'interruttore è `PIANO_OFF`.
- **Verifica:** `python3 scripts/piano_ripresa.py --ramo R-119` mostra il canale unstable. `gh run list --workflow piano.yml --branch main --limit 10` al 3/12 alle 07:35 UTC: nove corse verdi e una rossa, la manuale 47054628196 («Issues has been disabled in this repository», HTTP 410, in `piano_issue.sh`). Sulla #581 il controllo «Registro, README e nodo della PR» è rosso una volta, giustamente: la PR cambiava R-144 e dichiarava R-146.
- **Questioni aperte:** la conta dei falsi allarmi parte oggi da zero e non ha ancora una misura mensile (R-114). Le issue disattivate rompono due passi di `piano.yml` finché Jfs non risponde alla card.
### MS-0281 · 2026-11-30 · Il lavoro rimasto dopo E2 ha un elenco solo

- **Data:** 2026-11-30
- **PR:** #557
- **ADR:** ADR-0155 ADR-0154 ADR-0148
- **Temi:** misura agenti eval componenti piano e2 e3 e4 limiti audit
- **Origine:** riga del 2026-11-30 «Un elenco unico del lavoro rimasto dopo E2» in `plans/CHANGELOG.md`
- **Testo:** Jfs ha chiesto un piano con tutto ciò che resta dopo E2, perché non si perdesse nulla. Il §3-ter di `PIANO-MISURA-AGENTI-E-AUTOMATISMI.md` raccoglie i lotti E2-E11 con la misura di uscita, i limiti 1, 2 e 4 di ADR-0155, i difetti P1 (#533) e P2 (#510) dell'audit, le date fisse (2/12 per le prove con `claude -p`, che è un'assunzione del thread sulle catene e il 3/12 è già passata, e 2026-12-04 per `verifica_rimandi`) e i rimandi ai thread degli altri. La riga di CHANGELOG della #552 (af914cbe), e quella della #553 (878ab3d8, unita il 30/11), entrano nella PR del fix P1, per ordine del coordinatore: non si spinge sui rami di Dependabot.
- **Questioni aperte:** le card a Jfs di E3, E6 ed E10 non sono ancora fatte; E2 non è iniziato.
- **Trovato nel repo:** `plans/PIANO-MISURA-AGENTI-E-AUTOMATISMI.md` · `plans/adr/ADR-0155-un-registro-e-un-runner-per-le-misure-dei-componenti.md`
- **Fuori dal repo:** `/mnt/project-files/agenti-eval-2026-11-27/CANALE-MIGLIORAMENTO.md` · `/mnt/project-files/audit-settimanale/DIMENTICATI-2026-11-30.md` · `/mnt/project-files/agenti-pipeline-2026-11-30/PIANO-PIPELINE-AGENTI.md`
- **Solo qui:** il coordinatore aveva scritto che questa PR non serviva; Jfs l'ha chiesta il 30/11 alle 15:53 e prevale. Il 3/12 il §3-ter è stato riletto contro main f2cbc0b7 (nessun commit sul piano da allora): corretti il «14 file» di E3 (sono 15, misurati con `git ls-files`), la #553 ormai unita, il lotto 3 di ADR-0158 già su main dal 29/11, la #548 (la riprende Jfs) e le tappe di PIATTAFORMA (P5 e P8 oltre a P1, P2, P6); la data del 2/12 è passata senza conferma che le prove con `claude -p` siano tornate.

### MS-0282 · 2026-12-03 · R-033: volume dell'arco 07 rigenerato da main, colophon a v1.4

- **Data:** 2026-12-03
- **PR:** —
- **ADR:** —
- **Nodo:** R-033
- **Temi:** volume arco07 stampa colophon v1.3.0 milestone lettura
- **Origine:** Jfs, 3/12 alle 07:32: per chiudere `volume-letto-dm` e `serata-letta-dm` della v1.3.0 doveva avere i PDF aggiornati; quelli del 19/11 erano superati.
- **Testo:** il volume d'arco 07 è rigenerato da main 75e54218 con `dm.py volume --stampa` (293 pagine, 25 segnalibri). Il colophon del manifest passa da v1 del 19/11 a v1.4 del 3/12; il PDF del 19/11 si chiamava v1.3 ma il manifest non era mai stato aggiornato. Il booklet della serata «Resurrezione dei mille anni», scelto da Jfs su card il 3/12, è rigenerato senza modificare il manifest (182 pagine, colophon v3 del 25/09). I PDF stanno in `/mnt/project-files/booklet-arc07-2026-12-03/`. La lettura di Jfs non è ancora confermata: `plans/milestone.json` resta con `confermato: null`.
- **Verifica:** prosa, lingua, manifest, schermo e stampa passano per entrambi. Il gate d'uscita non scatta: lettura privata del DM.
- **Questioni aperte:** cinque misure sotto le soglie degli AP (ADR-0122, canale testing) in entrambi i volumi: introduzioni di capitolo 1/12 e 1/6, chiavi testo-mappa 0/8, descrizioni a una pagina dalla mappa 12% e 8%, appendice regione assente. Il numero MS-0282 è provvisorio fino al merge.

### MS-0283 · 2026-12-03 · #519 chiusa: entra il solo fix dei pesi vietati, ADR-0150 no

- **Data:** 2026-12-03
- **PR:** #519
- **ADR:** ADR-0150 (non entra)
- **Temi:** immagini prompt didascalie flux klein cieco drappo pesi licenza
- **Origine:** card di Jfs del 3/12 («fare il cieco A/B per la #519»), voto dato lo stesso giorno nel thread del coordinatore; thread R-050. Dopo il voto, sulla card «Chiudere, salvare il solo fix» Jfs ha scelto di chiudere la PR.
- **Testo:** la #519 proponeva ADR-0150 (didascalie in prosa per FLUX.2 klein) e la norma P1-P9. L'ADR chiedeva, per diventare «accettata», che le immagini nuove battessero quelle del 21/11. Il cieco del 3/12 dice il contrario. Sei fogli, tre tavole del Drappo (ritratto di Vanna, la Ruota, il Drappo) a semi 0 e 1, tre immagini per foglio: il prompt composto del 21/11, la didascalia A e la didascalia B del 25/11, con lo stesso FLUX.2 klein 4B, lo stesso T4, gli stessi semi e dimensioni e nessun metadato di prompt nei fogli. Voto del DM, sciolto con la chiave: Vanna seme 0 preferito il composto, scartata A; Vanna seme 1 preferito il composto, scartata A; Ruota seme 0 preferito il composto, scartata B; Ruota seme 1, Drappo seme 0 e Drappo seme 1 scartate tutte e tre. Le didascalie non sono mai state preferite; il composto lo è stato in tre fogli su tre decisi. Decisione: la #519 si chiude, ADR-0150 e P1-P9 non entrano nel repo, entra solo il fix dei pesi. Il fix: `PESI_VIETATI` in `scripts/comfyui_batch.py` nomina anche `klein-base-9b` e `klein_base_9b`, perché il [klein] base 9B gira sotto la FLUX Non-Commercial License come il 9B e il cancello non lo fermava. Il test `test_klein_base_9b_e_nei_pesi_vietati` fallisce senza la riga e passa con.
- **Verifica:** cieco su sei fogli, vedi sopra; `python3 -m pytest scripts/tests/test_comfyui_batch.py -q` per il fix. Fonte della voce: `/mnt/project-files/memoria-storica-coda/cieco-didascalie-contro-prompt-composti-adr-0150.md`. Chiave in `/mnt/project-files/chiave-cieco-prompt-adr0150-2026-12-03/` (`chiave.json`), fogli in `/mnt/project-files/cieco-prompt-adr0150-2026-12-03/`.
- **Questioni aperte:** il cieco ha un giudice, due semi, tre tavole e un modello: smentisce la condizione di ADR-0150, non prova che le didascalie siano peggiori in generale. Sulla Ruota seme 1 e sul Drappo nessuna variante regge: il difetto non è nella forma del prompt ma nella composizione che klein non tiene, e lì l'immagine guida di Gemini (MISURA-DICHIARATA del 27/11) resta la sola tecnica che ha funzionato, a costo di ricalcare. Il numero MS-0279 è provvisorio: le PR aperte potrebbero prenderlo, e chi unisce dopo rinumera.
### MS-0284 · 2026-12-03 · La D2 del Drappo si chiude con A: restano le Gemini

- **Data:** 2026-12-03
- **PR:** #590
- **ADR:** ADR-0019 §2
- **Temi:** immagini drappo gemini flux klein flux3 kaggle decisione-dm d2 canone
- **Origine:** riga del 2026-12-03 «D2 chiusa con A» in `plans/CHANGELOG.md`; card del DM del 3/12, chiesta dal coordinatore (nodo R-049)
- **Testo:** Il collaudo D2 ha messo FLUX.2 klein 4B (Kaggle T4, dal 21/11) e FLUX 3 Image Klein (29/11) accanto alle diciotto immagini di Gemini del Drappo. FLUX si avvicina a Gemini solo quando gli si dà l'immagine di Gemini come guida, e allora la ricalca. Nel Drappo restano 10-12 figure invece di nove, e le nove contrade giuste le ha date solo FLUX 3, su un seme. Il 3/12 il DM sceglie A: le diciotto Gemini restano canone, Vanna compresa.
- **Trovato nel repo:** `plans/PIANO-RIPRESA-PR-ABBANDONATE.md` (riga D2)
- **Solo qui:** confronti e conto in `/mnt/project-files/drappo-flux-kaggle-2026-11-21/` e `/mnt/project-files/drappo-flux-kaggle-2026-11-29/`
- **Questioni aperte:** nessuna sulla D2.

### MS-0285 · 2026-12-03 · Il drago rosso dell'altare è Abithriax

- **Data:** 2026-12-03
- **PR:** —
- **ADR:** —
- **Nodo:** R-150
- **Temi:** abithriax arbitrax drago-rosso nomi canone
- **Origine:** Jfs, 3/12, card «Abithriax ovunque, Arbitrax alias»
- **Testo:** il nome del modulo Red Hand of Doom è Abithriax («Male Juvenile Red Dragon», 184 pf, scheda a pag. 115, Rampage a Brindol); «Arbitrax» non compare nel modulo né nelle pagine della community: è il nome del file PCGen storico.
- **Cosa cambia:** `Bestiario/villain/arbitrax-drago-rosso-cr15.md` diventa `abithriax-drago-rosso-cr15.md`; aggiornati RC-002, censimento, Tyrgarun, catalogo, fixture e baseline. Restano «Arbitrax» il file PCGen (archivio di sola lettura), la tabella degli eserciti che ne cita il percorso, la lista alias di `build_monster_catalog.py` e le voci storiche. RC-002 riguarda i numeri (CA +24, GS 15), non il nome: invariata.
- **Verifica:** catalogo rigenerato e `verifica_scheda` senza violazioni; test del catalogo e dell'impronta (vedi PR).
- **Decisione di Jfs (card, 3/12):** la categoria resta «young adult» di RC-002; allineati `state.md`, Armate-CALCOLI, Armate-COMPOSIZIONE e P3-ARMATE-SYNC (il modulo ha un «juvenile» da 184 pf). La card GGrz9 non l'ho trovata nel repo né nei thread letti; se esiste va allineata.

### MS-0286 · 2026-12-03 · R-149: un solo job alla volta scrive nella issue «Stato del piano»

- **Data:** 2026-12-03
- **PR:** #592
- **ADR:** ADR-0161
- **Nodo:** R-149
- **Temi:** issue stato del piano concurrency piano.yml doppione
- **Origine:** coordinatore, 3/12 08:29: due issue «Stato del piano», la #584 (promozioni) e la #585 (lunedì), nate dallo stesso lancio a mano.
- **Testo:** i job `lunedi` e `promozioni` hanno lo stesso gruppo `concurrency: piano-issue`, senza annullare la corsa in coda. `piano_issue.sh` cerca la issue per titolo e la crea se manca: con i due job in parallelo nessuno la trovava e ne nascevano due. Messi in fila, il secondo trova quella del primo.
- **Verifica:** un test legge `piano.yml` e boccia due job che chiamano `piano_issue.sh` con gruppi diversi o senza gruppo (fallisce sul workflow di prima, passa sul nuovo); 90 test di `test_piano_ripresa.py` verdi.
- **Questioni aperte:** le due issue già nate erano la #584 e la #585: Jfs ha dato il sì scritto il 3/12 e la #585 è stata chiusa come doppione, col commento del lunedì copiato nella #584. Con tre corse in coda per lo stesso gruppo GitHub ne annulla una; qui i job sono due. La verifica vera è la prossima corsa a mano di Piano.

### MS-0287 · 2026-12-03 · R-144: la soglia del contatore dei token è quella di Jfs, 70% della settimana

- **Data:** 2026-12-03
- **PR:** #594
- **ADR:** ADR-0163
- **Nodo:** R-144
- **Temi:** contatore token soglia budget quota abbonamento finestra
- **Origine:** Jfs, 3/12: l'abbonamento costa 100 € al mese e una parte va lasciata ad altri progetti. Prima ha indicato l'80%, poi alle 10:58 ha fissato le soglie: la settimana sotto il 70%, la finestra di 5 ore sotto il 75%.
- **Testo:** la soglia del verdetto di `contatore_token.py` resta 0,70 e prende il campo `soglia_fonte`, in `DEFAULT` e in `plans/contesto/consumi.json`, che il verdetto stampa. Un passaggio intermedio della PR l'aveva portata a 0,80, con le spese di quattro test riallineate; con le soglie nuove di Jfs i test sono tornati alle spese di main e il test nuovo controlla il passaggio da 4 a 3 thread al 70% di 300 $. La finestra di 5 ore al 75% non entra qui: `get_session` dà solo lo stato della finestra, non l'utilizzo, che si legge nel `rate_limit_event` delle tracce di `claude -p` (R-152).
- **Verifica:** `python3 -m pytest scripts/tests/test_contatore_token.py -q`: 32 passati.
- **Questioni aperte:** il budget da 300 $ resta INFERRED finché `calibra` non vede un limite o R-152 non porta l'utilizzo misurato. La soglia limita gli avvii, non i thread già partiti: un thread avviato sotto soglia può sforare, e R-152 valuta la pausa del lavoro non urgente. ADR-0163 resta proposta.

### MS-0288 · 2026-12-03 · shapely sale a stable dopo 263 run su main senza un rosso del passo

- **Data:** 2026-12-03
- **PR:** #550
- **ADR:** ADR-0099 ADR-0102
- **Temi:** piattaforma canali testing stable promozione shapely piante citta ci geos decisione-dm misura converters
- **Origine:** riga del 2026-12-03 «shapely sale da testing a stable» in `plans/CHANGELOG.md`
- **Testo:** Jfs ha scelto il 27/11, su card, di promuovere shapely e correggere la riga di `converters/`. La misura è del 29/11 (`main` a 0ea6f358, run fino a bd353021 delle 08:26); la prova in locale è del 3/12. Letti i log del passo «Piante delle città allineate ai programmi» in 263 run di CI su `main` dal 23/10 al 29/11 (il passo non è mai stato rosso: il `continue-on-error` fa risultare `success` anche un passo fallito nell'API, quindi la misura è sulle righe `##[error]` e sulla riga «3 piante allineate»). Tre run di `main` rossi, tutti l'8/11 mattina, per l'installazione di typst e di mise, non per le piante. Togliere `continue-on-error` non cambia i tempi: mediana 11 s del passo, 751 s del job. Dal 29/11 al 3/12 i run non sono stati riletti. `converters/` nel §2 diceva ancora testing dal 23/10 mentre ADR-0099 e P9 dicono stable dall'8/11: corretto.
- **Trovato nel repo:** `plans/esperimenti/promozioni-2026-11-27/MISURE.md` · `plans/esperimenti/promozioni-2026-11-27/passi-main.tsv` · `.github/workflows/ci.yml` · `plans/PIANO-PIATTAFORMA-DI-SVILUPPO.md`
- **Solo qui:** i log di CI scaricati con `gh api` non stampano la versione di GEOS (il wheel 2.2.0 ne porta una sua; in locale 3.14.1), quindi «versioni di GEOS viste» non ha un numero di CI. Il merge e l'ok del DM sulla PR sono del coordinatore. Si torna indietro con un revert (ADR-0099 punto 4).

### MS-0289 · 2026-12-03 · R-020: l'effort si fissa nel frontmatter solo dove il banco lo ha misurato

- **Data:** 2026-12-03
- **PR:** #604
- **ADR:** ADR-0165, ADR-0158
- **Nodo:** R-020
- **Temi:** effort agenti banco haiku costo scala-modelli
- **Origine:** lotto 3 del thread «Ridurre il consumo di contesto nei thread».
- **Testo:** `effort: low` su `art-director`, `cartografo`, `impaginatore`, `piattaforma` e `regolista`. `max` è vietato dal test (valori ammessi: low, medium, high, xhigh), e frontmatter e `plans/contesto/effort.json` devono coincidere. Gli agenti sonnet e opus non cambiano: non sono stati misurati sul proprio modello a effort diversi. `lettore-a-freddo` resta senza effort.
- **Verifica:** banco 2026-11-29 con `prove_skill.py esegui --effort`, 3 casi per cella (5 per `sincronizzatore-giocato`). I cinque agenti a low: 1,00 come la baseline, 0,021-0,029 $ per 3 casi contro 0,031-0,112 $. `lettore-a-freddo` a low da 1,00 a 0,83. `max` su haiku: `autore-documenti` 0,63 per 0,76 $, `custode-canone` 0,00, `sviluppatore` 0,50, `autore-master` 0,67, da 10 a 20 volte il costo di medium. Pytest `test_agenti`, `test_agents_conf`, `test_scala_modelli` 23 passati; `gate_locale --pre-push` 57 passi, 0 rossi. Limite: n=3, rumore alto.
- **Questioni aperte:** haiku a medium ha dato 1,00 su `autore-prosa-gioco` e 0,92 su `autore-master`, sotto il loro modello attuale. Serve un banco più grande prima di toccare i modelli (R-021 o un nodo successivo). Il nodo non è [x] finché manca il Visto della PR.

### MS-0290 · 2026-12-03 · L'assedio di Rethmar comincia al Day 43 e dura tre giorni

- **Data:** 2026-12-03
- **PR:** —
- **Nodo:** R-151
- **ADR:** ADR-0164
- **Temi:** arco 09 rethmar cronologia march clock palio torneo cisterna orda loxo centauri
- **Origine:** domande di Jfs del 3/12 e quattro card; thread R-151.
- **Testo:** il 40 della Fase 1 veniva solo da DM-QUICKSTART-ARC09 e P3-ARMATE-SYNC §5; `state.yaml` dice 42. Jfs ha scelto arrivo al Day 42 e Fase 1 al Day 43, assedio in tre giorni locali, orda +190, cinque filoni più una missione breve, Palio Day 34-38 dopo il Torneo col gruppo unito, Cisterna nel Giorno d'assedio 2. Hella è viva sul ramo di gruppo: `state.yaml` di main (riga 188) è indietro rispetto a quel ramo.
- **Verifica:** `python3 scripts/validate_docs.py`; dati con file e riga nella coda `/mnt/project-files/memoria-storica-coda/Ricalcolare la cronologia fino all'assedio di Rethmar.md`.
- **Questioni aperte:** `state.yaml`, state.md, Armate-CALCOLI, Armate-COMPOSIZIONE e P3-ARMATE-SYNC aspettano il merge della #591; le incoerenze elencate in ADR-0164 restano. Il numero MS-0290 è provvisorio fino al merge.

### MS-0291 · 2026-12-03 · R-152: le finestre dell'abbonamento si leggono misurate e la sveglia propone senza eseguire

- **Data:** 2026-12-03
- **PR:** #606
- **ADR:** ADR-0166
- **Nodo:** R-152
- **Temi:** contatore token finestre rate-limit gradino pausa sveglia coordinatore sonda
- **Origine:** Jfs, 3/12: soglie alle 10:58 (Roma), richiesta della sveglia riusabile alle 10:22Z, passata dal coordinatore; i tre gradini di pausa sono stati stabiliti col coordinatore.
- **Testo:** `contatore_token.py` ha `finestre` e `sonda`: leggono l'utilizzo della settimana (`seven_day`) e delle 5 ore (`five_hour`) dal `rate_limit_event` di `claude -p` in stream-json. `verdetto` non avvia se la settimana è a 0,70 o più o le 5 ore a 0,75 o più; senza una lettura di meno di 30 minuti ricade sull'euristica di ADR-0163 e lo dice. `gradino` dà a (sopra soglia, niente avvii), b (soglia più 0,05: pausa ai non urgenti fino al reset), c (5 ore a 0,90: `interrupt_session`, solo freno d'emergenza). `scripts/sveglia_coordinatore.py` è nuovo, un file solo e senza dipendenze dal repo: dai JSON di `list_threads` e `get_session`, dal piano, dalla memoria storica, dalla coda e dal registro stampa `risolvi` (solo con le prove), `manca`, `riprendi` o `programma` dopo `resetsAt`, `attendi`, `pausa`, `emergenza` e il campo `avvio`. Non esegue nulla.
- **Verifica:** 118 test passati (contatore e sveglia), gate pre-push verde. `verdetto 4` sul registro reale: ATTENDI prima e dopo, perché l'istantanea è di 502 minuti; il dopo dichiara il ramo euristica. Sulla fixture il ramo finestre (settimana 0,11, 5 ore 0,31) dà AVVIA. Una lettura a freddo ha trovato 6 bloccanti e 13 problemi maggiori, corretti con un test ciascuno.
- **Valori INFERRED:** costo per thread 0,03 della settimana e 0,20 delle 5 ore, da un banco a 4 corsie che ha preso 0,09 e 0,81 (il brief diceva 0,15 per le 5 ore, sotto la misura); margine del gradino b (0,05) e soglia del gradino c (0,90) da confermare con Jfs; comando e timeout della sonda.
- **Decisioni:** la soglia si legge dalla finestra misurata e non dal budget stimato; la pausa è a gradini e solo il gradino c interrompe; la sveglia propone, il coordinatore esegue; il campo `avvio` fallisce chiuso. Il nodo resta `[ ]` e non `[~]` nel piano: R-144 è l'unico `[~]` ammesso (WIP 1) e R-152 ne dipende.
- **Questioni aperte:** ricalibrare i costi per thread con letture vere (oggi un solo banco); verificare se lo stato `allowed_warning` esiste (il codice tratta come non permesso ogni stato diverso da `allowed`); decidere se la sveglia va lanciata a ogni sveglia oraria del coordinatore; la sonda non è stata provata con un vero `claude -p` e il registro reale non ha ancora righe `finestre`; le copie di `contatore_token.py` e `sveglia_coordinatore.py` in `/mnt/project-files/consumi/` si installano dopo il merge (oggi la copia del contatore è vecchia). I numeri ADR-0166 e MS-0291 possono collidere con altri rami (ADR-0165 e MS-0291 sono usati su `r020-effort`): chi unisce per secondo rinumera.

### MS-0292 · 2026-12-03 · «export GH_REPO=…» non aggira più l'hook del merge (P1 della #533)

- **Data:** 2026-12-03
- **PR:** #533
- **ADR:** ADR-0151
- **Temi:** memoria custode hook merge gh GH_REPO aggira test correzione dependabot
- **Origine:** riga del 2026-12-03 «`export GH_REPO=…; gh pr merge N` non aggira più l'hook» in `plans/CHANGELOG.md`
- **Testo:** Codex, cinque minuti dopo il merge della #533, aveva trovato che `export GH_REPO=…; gh pr merge N` sfuggiva alla verifica di `memoria_custode.py` perché `GH_REPO` si leggeva solo dentro il segmento di `gh`. La correzione promessa non era stata aperta e l'audit del 30/11 la contava fra i dimenticati. Ora un segmento che esporta `GH_REPO` (o lo assegna da solo) lo lascia ai segmenti dopo, e tre casi nuovi nel test lo coprono. La stessa PR scrive le due righe di CHANGELOG che il 30/11 mancavano, le #552 e #553, bump di Dependabot senza altro dentro.
- **Trovato nel repo:** `scripts/memoria_custode.py` · `scripts/tests/test_memoria_custode.py` · `/mnt/project-files/audit-settimanale/DIMENTICATI-2026-11-30.md` riga 22
- **Solo qui:** `GH_REPO=x; gh …` con il punto e virgola vale ora per i segmenti seguenti, come in bash dove l'assegnazione senza `export` non passa ai figli: la scelta è prudente (l'hook segnala un merge in più, mai uno in meno).

### MS-0293 · 2026-12-03 · R-152, seguito: la sveglia legge le PR e chi aspetta il via non resta invisibile

- **Data:** 2026-12-03
- **PR:** #612
- **ADR:** ADR-0166
- **Nodo:** R-152
- **Temi:** sveglia coordinatore list_prs via merge riavvia controllo programmato cambio coordinatore
- **Origine:** Jfs, 3/12, due messaggi al coordinatore: «quelli in attesa del tuo risveglio non si svegliano da soli» e «come mai li hai persi, non c'erano automatismi?». Il controllo orario aveva un elenco fisso di PR ormai superato e non eseguiva niente; al cambio di coordinatore delle 14:29 nessuno ha ricostruito la coda.
- **Testo:** `sveglia_coordinatore.py` ha l'ingresso `--prs FILE` (il JSON di `list_prs`) e l'azione `via`, con i campi gesto (merge o riavvia), consuma, posizione, pr, url, ci, nodo, attesa_min e messaggio. Config nuova: `attesa_via_min` (20) e `messaggio_via`. Le PR si abbinano ai thread sul suffisso del `session_id`. Nuovi `manca`: PR del piano senza `session_id`, thread bloccato con PR verde, PR non visibile perché `list_prs` è troncato. `leggi_thread` legge il formato vero di `list_threads` (`thread_id`, `sessions`, `status_bucket`, `status_category`). Il manifest e `docs/tools/` sono rigenerati con `--prs`. L'aggiornamento è nell'ADR-0166, senza ADR nuovo.
- **Verifica:** 149 test passati fra sveglia e contatore, erano 118. `tools_manifest.py --check` verde.
- **Decisioni:** la sveglia legge anche le PR; il controllo programmato del coordinatore lancia la sveglia al posto di un elenco fisso; al cambio di coordinatore la coda si ricostruisce dalla sveglia; la sveglia continua a proporre senza eseguire, e il merge resta del coordinatore, uno alla volta nell'ordine di `posizione`.
- **Questioni aperte:** `list_prs` troncato lascia PR fuori vista (la sveglia lo avvisa, non lo risolve); una PR senza `session_id` non si abbina a nessun thread; la sveglia propone e non esegue; la copia in `/mnt/project-files/consumi/` non conosce `--prs` finché non è reinstallata col merge (`--installa`); MS-0293 è prenotato da un'altra PR in coda, chi unisce per secondo rinumera.

### MS-0294 · 2026-12-03 · R-054 ondata 2: hook e collegamenti delle quattro pagine DM dell'Anello

- **Data:** 2026-12-03
- **PR:** —
- **ADR:** ADR-0071
- **Nodo:** R-054
- **Temi:** anello artefatti hook pagine-dm
- **Origine:** Jfs, 3/12 (schede DM con hook e collegamenti per tutti gli artefatti)
- **Testo:** sezioni «Hook e collegamenti» solo DM in `01_Anello_S0_Originale_DM.html`, `02_Anello_S1_Due_Divinita_DM.html`, `00_Ring_Riforgiato_DM.html` (S2) e `04_Anello_S3_Caos_Ultimo_DM.html`. Le pagine dicono lo stato del gruppo dai log delle sessioni 4-6 (dono versato, Seme dissolto, Vatore non incontrato) e il caso di un gruppo nuovo, senza citare rami. 15 punti INFERRED dichiarati, fra cui il caso Armonia (D13) al Mythal, che nessuna variante di MYTHAL-FOCUS §8 copre. Nessuna pagina giocatore creata per S1 (D11).
- **Verifica:** validate_prosa, validate_lingua, ciclo_prosa, validate_pg, controlla_marche e cricchetto_prosa senza peggioramenti. Letta a freddo e controllata dal custode del canone, rilievi applicati.
- **Questioni aperte:** `PG/schede/artemis.yaml` non ha la Fortezza Mentale; `campaign/state.md` del ramo di gruppo ha ancora le voci §7 su Vatore/Sal, Sigillo e Marchio di Varis in contrasto con i log; provenienza dell'anello, Sfida dell'Alba contro il Seme, Zalkatar in fuga e il dono sul piè di pagina di S2 aspettano il DM. I piè di pagina e la matrice non cambiano.

### MS-0295 · 2026-11-29 · Serena si prova prima di adottarla, Headroom si scarta per i thread

- **Data:** 2026-11-29
- **PR:** #548
- **ADR:** ADR-0160 ADR-0158 ADR-0099 ADR-0019 ADR-0151
- **Temi:** contesto serena headroom mcp licenza gpl compressione proxy compattazione thread piattaforma
- **Origine:** riga del 2026-11-29 «Serena e Headroom valutate per ridurre il contesto dei thread» in `plans/CHANGELOG.md`
- **Testo:** Seguito di ADR-0158. Serena 2.1.0: applicazione GPL-3.0-or-later dalla v2 (commit del 14/9/2026, prima MIT fino alla v1.7.0), SolidLSP MIT, CLA per i contributori; usarla come strumento esterno non attiva la GPL, vendorizzarla in `scripts/` sì. Già nel repo dal 2/10 (#201-203) con `.serena/project.yml` e la riga in `AGENTS.md`, attiva in OpenCode e non in Claude Code. Costo misurato avviando `serena start-mcp-server --context claude-code`: due tool da 4.406 caratteri (circa 1,1k token) più 10.018 caratteri di `initial_instructions` (circa 2,5k token, una volta per sessione), fisso circa 3,6k token. `get_symbols_overview` di `scripts/misura_contesto.py` (13.203 caratteri) ne restituisce 414, `find_symbol(main, dm.py)` 211, `find_referencing_symbols` 6,4 s al primo uso. Il repo ha 2.313 file `.md` e 632 `.py`; i 32 thread di classe C su 89 hanno 4,45 miliardi dei 13,84 di lettura dalla cache. Stima: 3,6k token per circa 23.800 chiamate dei C fanno 0,086 miliardi, +1,9% sui C e +0,6% sul totale; pareggio con una lettura intera evitata da circa 13k caratteri (circa 3,2k token a chiamata). Rischio vero: l'agente usa `Read` e `Grep`. Al primo uso scarica Pyright 1.1.403, bash-language-server con ShellCheck e marksman, quindi nei thread cloud servono domini aperti; telemetria anonima di default (`SERENA_USAGE_REPORTING=false`). Headroom 0.45.0: Apache-2.0 (pesi Kompress-v2-base compresi), ma la scheda dei pesi ammette due fonti non commerciali nel 4,78% del corpus senza nominarle; pre-1.0, telemetria beacon di default (`HEADROOM_BEACON=off`), versione Enterprise a pagamento. Funziona come proxy (`headroom wrap claude` imposta `ANTHROPIC_BASE_URL`), ma nei thread cloud il processo `claude` lo lancia l'harness con `CLAUDE_CODE_PROVIDER_MANAGED_BY_HOST=1`, quindi non si può avvolgere dall'interno. Prova offline con `compress()` senza il modello di testo: grep 8.787 → 6.558 token (-25%), JSON 9.796 → 7.067 (-28%), file Python, ADR markdown, `git log --stat`, `ls -la` e `pytest --collect-only` (14.288 token) 0%. Decisione proposta: Serena non scartata né adottata, A/B dopo il 2/12 alle 07:00 UTC (`claude -p` al limite fino ad allora) con soglia di costo fisso 4k token, tre compiti su codice, due ripetizioni per braccio, somma di `cache_read`, `cache_write` e output, adozione con almeno -5% sul codice e nessun peggioramento sui contenuti, canale unstable; Headroom scartata per i thread, da riaprire solo con un `ANTHROPIC_BASE_URL` proprio per il processo principale. Misura del 3/12 sugli output di `rumblingstone-tools`: 90 tool Python eseguiti senza argomenti, 29 sopra i 500 caratteri, `compress()` 171.637 → 170.896 token (-0,4%), variante scartata; questione aperta (non decisa): `memoria_storica` senza argomenti stampa 538.649 caratteri e il tetto di 256 KiB del server MCP lo taglia ma lascia passare un output grande. Segnalato come da verificare: `CLAUDE_CODE_AUTO_COMPACT_WINDOW` vale 500000 nell'ambiente di processo di questo thread e 250000 in `.claude/settings.json` (MS-0250 aveva misurato che il settings vince con `claude -p /context --settings`).
- **Trovato nel repo:** `plans/adr/ADR-0160-serena-si-prova-prima-di-adottarla-e-headroom-si-scarta-per-i-thread.md` · `plans/PIANO-PIATTAFORMA-DI-SVILUPPO.md` · `.serena/project.yml` · `AGENTS.md` · `scripts/misura_contesto.py`
- **Solo qui:** le misure di Serena e Headroom sono state fatte nel thread, fuori dal repo; la prova di Headroom non ha usato il modello di testo e non ha misurato l'effetto sui prefissi di cache; `LICENSES.md` dell'addestramento dei pesi di Headroom non è stato letto (ADR-0019); la discussione #969 di Headroom (token non compressi con abbonamento Pro) è riportata, non verificata; i 23.800 chiamate dei thread C sono una stima.


### MS-0296 · 2026-12-03 · R-153: l'ingresso al piano da AGENTS.md, MEMORIA.md e il CLAUDE.md dei thread

- **Data:** 2026-12-03
- **PR:** —
- **ADR:** ADR-0161
- **Nodo:** R-153
- **Temi:** ingresso piano ripresa a freddo AGENTS MEMORIA claude-progetto tetto regole
- **Origine:** prova a freddo R-127 (3/12), lacuna 1; via del coordinatore 3/12 12:58.
- **Testo:** un coordinatore nuovo che seguiva le istruzioni del repo non arrivava al piano: `AGENTS.md` non lo nominava, `MEMORIA.md` solo nelle righe di cronologia, il CLAUDE.md dei thread nemmeno. Le tre porte nominano ora il registro e i comandi `--rientro`, `--ordine`, `--stato`.
- **Verifica:** `test_piano_ripresa.py::Ingresso`; `memoria.py --check` e `regole_claude.py --check` verdi.
- **Questioni aperte:** il tetto delle regole sempre caricate è salito da 13.713 a 13.940 caratteri con `--forza`: è una scelta da confermare, la alternativa è togliere altrettanto dal nucleo. «In corso» di `MEMORIA.md` è fermo a ottobre e spetta al thread dell'audit.

### MS-0297 · 2026-12-03 · Le cifre delle armate seguono ARMATE-SYNC: Starsong +120, Dauth +300, Ghostlord +1.000

- **Data:** 2026-12-03
- **PR:** —
- **Nodo:** R-151
- **ADR:** ADR-0164
- **Temi:** arco 09 rethmar armate starsong dauth ghostlord scenari
- **Origine:** tre card di Jfs del 3/12; thread R-151.
- **Testo:** Jfs ha scelto, per ognuna, il valore di ARMATE-SYNC: Starsong +120 (100 ranger e 20 gufi, dal TESTO dell'alleanza), Dauth +300 (tre file), Ghostlord +1.000. Armate-CALCOLI e COMPOSIZIONE si allineano. Derivati: Worst ~11.300 (5,1:1), difensori Ottimale 3.220 e Leggendario 3.820, massimo dei condizionali 1.620. La rivolta dei loxo non era un conflitto: −480 è la taglia del contingente, l'effetto è −150.
- **Verifica:** `python3 scripts/gate_locale.py --pre-push`, 58 passi verdi.
- **Questioni aperte:** il 9.940 contro 9.400 è risolto con il ricalcolo degli scenari di CALCOLI §6 dalla base 8.390 del ledger (la card diceva 8.490: da dire a Jfs); `state.yaml`, state.md e il dossier hanno ancora le cifre vecchie, in attesa della card; Fase 0 «T-1» in ARMATE-SYNC; convoglio Dauth Day 33/36 e Torre Day 30/35. Il numero MS-0297 è provvisorio fino al merge.

### MS-0298 · 2026-12-03 · Gli indizi e gli echi per PG entrano nella prosa pura dell'hook (R-006, prima metà)

- **Data:** 2026-12-03
- **PR:** #510
- **ADR:** ADR-0146 ADR-0158
- **Temi:** vincolo skill hook prosa pura HINT ECHI schede PG indizi echi
- **Origine:** card cmsg_019sykApdKEBBe8D8NJyiFEG8p46Es2vSw8cEZTqs8mFiY, risposta di Jfs del 3/12
- **Testo:** Il P2 che Codex aveva trovato sulla #510: l'hook `vincolo_skill.py` non fermava la scrittura di file di indizi ed echi senza la skill di stile, perché `PROSA_PURA` non li nominava. Su card Jfs ha scelto «Solo le schede per PG», la consigliata: il modello copre `homebrew/sessione-*/NN-HINT-*.md` e `NN-ECHI-*.md`, cioè i 12 file letti dal giocatore. Le tre tabelle DM `CONSEGUENZE-ECHI` restano file misti, dove l'hook guarda solo se il testo nuovo ha un box. Misura: `git ls-files | grep -E "HINT|ECHI"` dà 15 file.
- **Questioni aperte:** la seconda metà di R-006, il file temporaneo di `cricchetto_prosa.py` che perde il contesto del modulo PF1e.

### MS-0299 · 2026-12-03 · R-155: i motori GPU gratuiti si orchestrano con uno scheduler piccolo e nostro

- **Data:** 2026-12-03
- **PR:** #614
- **ADR:** ADR-0167
- **Temi:** gpu orchestratore kaggle modal lightning zerogpu scheduler failover token skypilot dstack controllo settimanale
- **Origine:** riga del 2026-12-03 «R-155 (proposto come «R-050b»)» in `plans/CHANGELOG.md`
- **Testo:** Il confronto cieco di R-050 ha bisogno di una GPU e i motori gratuiti hanno regole diverse (Kaggle 30 ore a settimana, Modal 30 $ al mese con carta, Lightning 5 crediti, ZeroGPU 5 minuti al giorno). Jfs ha scelto un orchestratore con adattatori dietro una sola interfaccia e uno scheduler piccolo nostro, non SkyPilot né dstack: SkyPilot non ha Kaggle né Lightning e lavora su VM, dstack chiede un server con stato. Lo scheduler filtra per VRAM, durata e quota, ordina per costo e coda e ripiega sul motore successivo; un confronto cieco ha il motore fisso e non ripiega mai. I token stanno in un file di Jfs fuori dal repo. Il controllo settimanale rilegge poche pagine di quote e propone su card, senza cambiare niente.
- **Trovato nel repo:** `scripts/gpu_orchestra.py` · `scripts/tests/test_gpu_orchestra.py` · `plans/adr/ADR-0167-i-motori-gpu-gratuiti-si-orchestrano-con-uno-scheduler-piccolo-e-nostro.md`
- **Solo qui:** il nome «R-050b» non è leggibile dal registro del piano (`RE_NODO` vuole `R-\d+`), quindi il nodo è R-155 con `Dip: R-050`. Le quote nei profili sono stime scritte nel codice: Modal 2.430 minuti dal listino (30 $ a 0,74 $ l'ora) e Lightning 380 minuti con un credito a un dollaro, non verificato.
- **Verifica:** `python3 -m pytest scripts/tests/test_gpu_orchestra.py -q` passa (42 test, senza rete, con adattatori finti e un guardiano sul socket).
- **Questioni aperte:** nessun adattatore è mai stato eseguito su un servizio vero; Kaggle è letto dall'aiuto della CLI 2.2.5; Modal è scritto dalla conoscenza dell'SDK; Lightning è scheletro e ZeroGPU bozza; nessun tempo GPU misurato; il controllo settimanale non è agganciato a un job pianificato (comando pronto: `python3 scripts/gpu_orchestra.py controllo-settimanale --salva`).

### MS-0300 · 2026-12-03 · R-117, primo lotto: `memoria_storica.py` ha un tetto di default sull'uscita

- **Data:** 2026-12-03
- **PR:** #617
- **ADR:** ADR-0127
- **Nodo:** R-117
- **Temi:** memoria storica uscita tetto limite pagina token contesto thread mcp json
- **Origine:** richiesta del coordinatore del 3/12, dopo la misura del thread Serena: lanciare `memoria_storica.py` senza argomenti costava circa 135.000 token di contesto.
- **Testo:** `--limite N` mostra le N voci più recenti (10 per il testo e per `--json`, 50 per `--elenco`, 0 = tutte); `--pagina P` va alle voci prima (1 = le più recenti). Quando taglia, una riga in testa e una in coda dicono quante voci ci sono; in `--json` l'uscita è solo l'array, tetto 10 anche con `--elenco`, senza avviso nemmeno su stderr perché il server MCP accoda lo stderr allo stdout e il JSON non si leggerebbe più (trovato dalla revisione di Sourcery); `--limite` e `--pagina` entrano negli argomenti del manifest, così anche il server MCP può sfogliare. `--limite 0 --pagina 2` esce 2. `--check`, `--confronta-memoria`, `--tetto-memoria` e le funzioni importate da altri moduli non cambiano. Lo standard seguito è quello di `gh ... list --limit`, `journalctl -n`, `git log -n`. L'aggiornamento è nell'ADR-0127, senza ADR nuovo perché i numeri da 0167 sono presi da PR aperte.
- **Verifica:** caratteri d'uscita prima e dopo: nessun argomento 548.662 → 16.341, `--json` 1.131.465 → 33.477, parola `memoria` 154.407 → 23.888, `--elenco` 23.481 → 4.495, `--tema memoria` 25.570 invariato (non taglia). 40 test in `test_memoria_storica.py` (erano 18), 110 con custode e coda, 42 su manifest e MCP.
- **Decisioni:** il tetto è di default e si alza con `--limite 0`; il tetto del server MCP (`TETTO_OUTPUT`, 256 KiB) non si tocca in questo lotto.
- **Questioni aperte:** il tetto MCP: un `--limite 0 --json` oltre 256 KiB arriva ancora troncato e non valido. Il nodo R-117 resta `[ ]`: gli altri nove script dell'elenco di `misura_contesto.py` non sono fatti.

### MS-0301 · 2026-12-03 · R-054 ondata 3: hook e collegamenti di Collana e Durik

- **Data:** 2026-12-03
- **PR:** —
- **ADR:** ADR-0071
- **Nodo:** R-054
- **Temi:** collana durik artefatti hook pagine-dm
- **Origine:** Jfs, 3/12 (schede DM con hook e collegamenti per tutti gli artefatti)
- **Testo:** sezioni «Hook e collegamenti» solo DM in `00_Collana_S0_I_Semi_DM.html`, `01_Collana_Radicata_DM.html`, `02_Durik_Guardiano_di_Pietra_DM.html`, `03_Collana_S2_Fiorita_DM.html` e `04_Collana_S3_Foresta_che_Cammina_DM.html` (cartella `PG/Artefatti/Artefatti-Pg/Hella/`). La S0 resta solo DM per scelta: la matrice dice che allo stadio 0 la Collana non esisteva (r.77-78), quindi niente pagina giocatore. Le revisioni dei piè di pagina (r3, r6, r3, r4, r4) non sono alzate, come nella #583; se alzarle è una decisione aperta con il coordinatore. 10 punti INFERRED, due per pagina, scritti come domande per il DM. Fonti: i log delle sessioni 4-6 e `state.md` stanno solo sul ramo di gruppo, la scheda del prezzo del debito sta fuori dal repo (`/mnt/project-files`). Deroga R-100 dichiarata come nelle PR precedenti.
- **Verifica:** misure uguali prima e dopo: validate_prosa, validate_lingua (13 avvisi di virgolette dritte, già presenti), ciclo_prosa 0 segnalazioni su 5 pagine, validate_pg, controlla_marche, cricchetto_prosa, `test_versioni_artefatti.py` 5 passed. Il cricchetto non vede prosa nuova in questi HTML. Prosa passata da autore, lettore a freddo e custode del canone.
- **Questioni aperte:** fuori perimetro, non toccate. `state.md` di main è indietro (Hella morta, E-07g assente); `state.md` del ramo di gruppo cita «DEF-4 §1-bis», che non esiste (le sezioni vere sono la Scena 5 e il §7). P1A §4 contro D17 (1d4 Treant, GS 8). P2B §4.1 contro §2-bis (il rito viene prima di Dauth). P3-MYTHAL-FOCUS, PG 1 e PG 4, contro il log 4 (dono di deflessione, −1 CA, slot pieni). P1B e P1C hanno ancora quattro semi, e «Damarath» è il vecchio nome di Rethmar. La sezione «Ramo C» di Durik è superata dal quarto ramo. Un riferimento a `P1B-COMPLETO.md`, che sta in `-maps.md`. HOOKS-Hella §2.5, giorno 25.

### MS-0302 · 2026-12-03 · R-054 ondata 4: hook e collegamenti dei Bracieri, duplicati della scheda 05 in _ARCHIVIO

- **Data:** 2026-12-03
- **PR:** —
- **ADR:** ADR-0071
- **Nodo:** R-054
- **Temi:** bracieri artefatti hook pagine-dm archivio duplicati tordek
- **Origine:** Jfs, 3/12 (schede DM con hook e collegamenti per tutti gli artefatti); coordinatore, 3/12, per i duplicati.
- **Testo:** sezioni «Hook e collegamenti» solo DM in `Tordek/00_Bracieri_S0_Dormienti_DM.html`, `04_Bracieri_Gemelli_Scheda_PG_Fuoco_DM.html`, `05_Bracieri_Gemelli_Scheda_PG_Completa_DM.html` e `06_Bracieri_S3_Chiavi_della_Forgia_DM.html`. Solo aggiunte (+18, +16, +23, +19 righe nel diff finale; +18/+17/+25/+21 prima della revisione di lettura). Nessuna pagina giocatore toccata. 12 punti INFERRED con domanda e base: 5 in S0, 2 in 04, 2 in 05, 3 in 06.
- **Decisioni:** (1) i due duplicati «05_..._Completa Final.html» e «copy 2.html» passano con `git mv` in `Tordek/_ARCHIVIO/duplicati-05-2026-12-03/`, scelta del coordinatore e reversibile; i rimandi sono corretti in `ARTEFATTI-MATRICE-VERSIONI.md` r.208, `05b_Bracieri_Salto_Fiammeggiante.md` r.98 e `ARTEFATTI-AUDIT-POTERI-2026-09-25.md` r.254. I rimandi dei piani storici ai duplicati restano com'erano. (2) Hook solo nelle pagine DM, come nelle ondate 1b-3. (3) Revisioni degli artefatti non alzate, come nella #583. (4) Fauci di Palude nel 1372 è il discendente di quello del viaggio a mille anni fa (ARC-08). (5) La tiefling salvata di `02_...` r.14 è Ysolde, poi Therysol: INFERRED, da confermare con Jfs.
- **Verifica:** `validate_prosa --documenti` 0 oltre soglia sui cinque file; `ciclo_prosa` 0; `validate_lingua` 715 file, 0 refusi; `controlla_marche --base origin/main` ok; `test_versioni_artefatti.py` 5 passati; `cricchetto_prosa` 0 file peggiorati. La matrice delle versioni non registra i contenuti degli hook e cambia solo per i duplicati.
- **Questioni aperte:** il dono versato (DEF-4 r.3797-3798 e log della sessione 4 dicono sì, `campaign/state.md` r.380 no); requisito di attacco dei Bracieri con BAB +10 (Guerriero 4/Monaco 9) contro +11; Rihan, ex githzerai o umano della cella Zhentarim di Dauth; l'offerta di Varis contro il requisito della fede (sigillo); chi ha letto Xal'thor; Clock dell'Orbe e orologio della Chiave, un contatore o due; chi prende l'orologio in ARC-10, che non ha ancora un file. Le incongruenze fuori perimetro sono nel file di coda `memoria-storica-coda/Allineare la scheda della Corona allo stadio 3.md`.
- **Trovato nel repo:** `PG/Artefatti/Artefatti-Pg/Tordek/_ARCHIVIO/duplicati-05-2026-12-03/` · `PG/Artefatti/ARTEFATTI-MATRICE-VERSIONI.md` · `PG/Artefatti/Artefatti-Pg/Tordek/05b_Bracieri_Salto_Fiammeggiante.md`
- **Solo qui:** il confronto dei duplicati con la «Completa» (58 righe diverse per «Final», 843 per «copy 2») è stato fatto nel thread; il numero MS è provvisorio fino al merge della #618, che usa MS-0295 già occupato su main.
### MS-0303 · 2026-12-03 · R-154: `--stato` e `--ordine` nominano lo stesso prossimo nodo

- **Data:** 2026-12-03
- **PR:** —
- **ADR:** ADR-0161
- **Nodo:** R-154
- **Temi:** piano_ripresa stato ordine pronti rientro visto
- **Origine:** prova a freddo R-127 (3/12), lacune 2 e 3: `--stato` nominava R-005, `--ordine` R-142; R-142 e R-143 risultavano pronti con la PR già su main.
- **Testo:** i «Prossimi pronti» di `--stato` erano la lista di `metriche()` in ordine di id e troncata a 6, con R-144 già `[~]`. Ora sono ordinati con `chiave_ordine` (il campo `Ordine`), senza i `[~]`, e i nodi con una PR entrata senza «Chiude: sì» stanno in una riga a parte. `--ordine` li marca nella sequenza concordata. `stato()` e `ordine()` prendono `lavoro` da `lavoro_in_git`; senza git (clone non leggibile) si comportano come prima.
- **Verifica:** due test nuovi (classe `StatoEOrdine`); sul registro vero `--stato` dà R-125, R-126, R-127, R-081, R-005, R-006 e `--ordine` ha lo stesso inizio, con R-142 marcato «serve il Visto».
- **Questioni aperte:** il numero MS-0303 è provvisorio (MS-0296 è di R-153, #602, su main): chi unisce per secondo rinumera. L'elenco di `--stato` mostra ancora R-081, R-005 e R-006 oltre R-127: seguono `Ordine`, non sono un errore.

### MS-0304 · 2026-12-03 · Serena non si adotta in Claude Code, resta in OpenCode

- **Data:** 2026-12-03
- **PR:** #620
- **ADR:** ADR-0168 ADR-0160 ADR-0158 ADR-0099
- **Temi:** contesto serena mcp piattaforma prova misura thread
- **Origine:** riga del 2026-12-03 «Prova A/B di Serena in Claude Code» in `plans/CHANGELOG.md`
- **Testo:** Prova prevista dal punto 2 di ADR-0160, eseguita il 3/12 con Claude Code 2.1.335, sonnet, `claude -p` in stream-json, tre bracci su worktree di main (A senza Serena, B con Serena 2.1.0, C con Serena e un'istruzione a usarla, `ToolSearch` consentito) e quattro compiti sul codice. Esecuzioni 28, jsonl conservati 22 (A 8, B 6, C 8); i 6 del braccio C mancanti sono stati sovrascritti. Medie in token sui conservati, T1 A 113.996, B 114.182, C 114.296; T2 229.438, 229.688, 172.085; T3 357.681, 355.031, 360.080; T4 A 268.580, C 204.786. B contro A tra -0,7% e +0,2%; C contro A +0,3%, -25,0%, +0,7%, -23,8%. Nessun tool di Serena chiamato, quindi i cali del C sono variazione di percorso (T2 quattro turni invece di cinque, T4 scarto doppio dentro A). Costo di avvio identico (36.400 token), istruzioni MCP da 87 a 140 token, tool differiti: +53 token fissi, non 3,6k. Serena riscrive `.serena/project.yml` a ogni avvio. Costo della prova 2,95 dollari sui 22 jsonl. Verdetto: regola di ADR-0160 non soddisfatta, Serena resta in OpenCode. Il titolo della squash di #548 dice ADR-0159 ma il file è ADR-0160.
- **Trovato nel repo:** `plans/adr/ADR-0168-serena-non-si-adotta-in-claude-code.md` · `plans/esperimenti/serena-ab-2026-12-03/MISURE.md` · `AGENTS.md` · `plans/PIANO-PIATTAFORMA-DI-SVILUPPO.md`
- **Solo qui:** i jsonl grezzi (2,7 MB) stanno in `/mnt/project-files/serena-ab-2026-12-03/grezzi/`, non nel repo; i 6 run del C sovrascritti non hanno traccia oltre il conteggio degli strumenti; le soglie del contatore durante la prova (settimana 0,36-0,37, cinque ore 0,39-0,46).
- **Questioni aperte:** l'effetto della sola frase «non leggere file interi» sul consumo, senza Serena, con almeno 5 ripetizioni per braccio; qualità dei risultati non confrontata; file piccoli e un solo modello.

### MS-0305 · 2026-12-03 · «Parti da grep» non fa risparmiare token: nessun effetto misurabile, la frase non si adotta

- **Data:** 2026-12-03
- **PR:** —
- **ADR:** ADR-0160
- **Nodo:** R-016
- **Temi:** serena grep contesto token prova ab prompt-di-sistema misura
- **Origine:** richiesta del coordinatore, come controllo senza Serena al confronto di ADR-0160.
- **Testo:** due bracci senza Serena, A di controllo e G con la frase «cerca con Grep il nome del simbolo e leggi solo l'intervallo di righe che serve». Quaranta run su quattro compiti di codice in `scripts/misura_contesto.py`, sonnet, stesso commit `6f038ac6`. Totale A 4.812.630, G 4.721.647 token (-1,9%), IC95 bootstrap da -10,1% a +5,6%: nessun effetto affidabile. Venti run su venti corretti per braccio. T1 e T2 pari (+0,1% e +0,2% di mediana), T3 -1,2% di mediana (la media -15,7% viene da un valore di A a 540.900), T4 +23,9% di mediana, peggio con G. La frase non si adotta come regola; non si conclude che `grep` sia peggio di altro.
- **Verifica:** tabella, distribuzioni e comando di rilancio in `plans/esperimenti/serena-ab-2026-12-03/grep/MISURE.md`; grezzi (4,9 MB) in `/mnt/project-files/serena-ab-2026-12-03/grep/grezzi/`, fuori dal repo.
- **Questioni aperte:** cinque ripetizioni, un solo modello, compiti sintetici su un file; la causa del +23,9% di T4 non è cercata (due run a campione non confermano l'ipotesi del `sed`). Il confronto con Serena è nell'esperimento della #620, non qui. Il numero MS-0305 è provvisorio fino al merge.

### MS-0306 · 2026-12-03 · Il cricchetto della prosa legge il file nel suo sistema, anche PF1e (R-006, seconda metà)

- **Data:** 2026-12-03
- **PR:** #510
- **ADR:** ADR-0146 ADR-0155
- **Temi:** cricchetto prosa PF1e contesto file temporaneo rilevatori sistema
- **Origine:** secondo P2 trovato da Codex sulla #510, riga 44-50 di `scripts/cricchetto_prosa.py`
- **Testo:** `conteggi(rel, testo)` scriveva il testo in una cartella temporanea fuori dal repo. I rilevatori di `punteggio_mqm.RILEVATORI` leggono il percorso, e `validate_prosa.controlla_caratteristiche` usa `sistema_di(rel)` solo se la radice del repo è fra i genitori del file: per il Drappo di Tarsilia (PF1e) le abilità come «Percezione» venivano contate contro il 3.5, e il cricchetto poteva dare un falso rosso o un falso verde. Ora il file temporaneo sta nella cartella di `rel`, con prefisso `.cricchetto-`, e si toglie in ogni caso; se la cartella non esiste (file nuovo in cartella nuova) resta la cartella temporanea. Misura: `test_il_contesto_pf1e_arriva_al_rilevatore` rosso prima (0 contro 1), verde dopo.
- **Questioni aperte:** nessuna per R-006.

### MS-0307 · 2026-12-03 · R-117, secondo lotto: la classifica delle uscite e due tetti in più

- **Data:** 2026-12-03
- **PR:** #625
- **ADR:** ADR-0127
- **Nodo:** R-117
- **Temi:** uscita tetto limite token contesto thread misura_contesto memoria_custode coerenza_campagna trascrizioni
- **Origine:** il primo lotto (MS-0300, PR #617) lasciava aperto quali altri script pesassero sul contesto; la chiusura di R-117 chiede che l'elenco venga da `misura_contesto.py`, non a occhio.
- **Testo:** `misura_contesto.py --uscite` legge le trascrizioni locali e ordina gli script per caratteri di uscita. Attribuisce l'uscita solo ai segmenti di comando che eseguono lo script, ha la colonna `in_catena`, avvisa se una trascrizione è tagliata e conta i file e le righe scartati. `memoria_custode.py cerca` in testo mostra 5 risultati per fonte; `--json` resta intero, perché l'agente `custode-memoria` lo legge. `coerenza_campagna.py fatti` mostra 10 blocchi e mette sempre `contraddizioni_totali` nel JSON. Codici d'uscita invariati; `--limite` negativo esce 2. `sveglia_coordinatore` e `contatore_token` restano fuori di proposito: la loro uscita la consuma il coordinatore.
- **Verifica:** 438 trascrizioni locali di questa sandbox. Prima della correzione dell'attribuzione la classifica era sovrastimata: `sveglia_coordinatore` 266.000 caratteri, tutti da `cat` del sorgente (ora fuori dai primi quindici), `verifica_px` da 162.000 a 58.000. Primi dieci corretti: `memoria_custode` 195.898, `fase1` 151.005, `coerenza_campagna` 123.482, `validate_docs` 77.002, `memoria_storica` 76.897, `sincronia_giocato` 66.695, `misura_craft` 60.571, `verifica_px` 58.150, `tools_manifest` 43.796, `gate_locale` 33.169. `memoria_custode cerca tetto` 14.069 → 3.344 caratteri; `coerenza_campagna fatti` 10.990 → 4.683. 153 test passati nei tre file di test; `tools_manifest.py --check` verde.
- **Decisioni:** il tetto riguarda l'uscita in testo; dove un agente legge il JSON, il JSON resta intero. Nessun ADR nuovo: l'aggiornamento resta nell'ADR-0127.
- **Questioni aperte:** lo split dei comandi è testuale e non un parser di shell; `xargs`, `find -exec` e `-m` non sono riconosciuti; una catena è attribuita intera al primo script. La misura viene da una sola sandbox, non da trascrizioni di tavolo. Senza tetto restano `fase1`, `validate_docs`, `sincronia_giocato` e `misura_craft` (lotto 3); R-117 resta `[ ]`. Il primo lotto è MS-0300 (PR #617, su main).
### MS-0308 · 2026-12-03 · R-152, secondo seguito: rami, card e registro dei giri, con una Action che controlla la sveglia

- **Data:** 2026-12-03
- **PR:** —
- **ADR:** ADR-0166
- **Nodo:** R-152
- **Temi:** sveglia coordinatore rami commit card inoltra riproponi registro giri allarme repository_dispatch issue arco07
- **Origine:** Jfs, 3/12 22:53-22:59, al coordinatore: l'arco 07 non si completa mai, «metti a posto lo script della sveglia», «quando rispondo comunica le risposte a chi le aspetta», «sono solo parole o ci sono davvero controlli?»; card delle 22:59: Action oraria che apre una issue nella stessa PR, routine ogni 20 minuti dopo il merge.
- **Testo:** sui dati della sera (fixture `scripts/tests/fixtures/sveglia-2026-12-03/`) la sveglia saltava l'arco 07 perché il thread scriveva messaggi, anche se il ramo della #601 era fermo da 573 minuti; la #623, verde da 145 minuti, mancava da `list_prs` troncato; le quattro scelte di Jfs sull'arco 07 non erano mai arrivate al thread. Ora `--git` legge i rami con `gh api` (anche le PR fuori da `list_prs`), `--letture` le card da `read_thread`; azioni nuove `riavvia`, `chiudi`, `inoltra`, `riproponi`, etichetta «via o rispondi». Il registro dei giri tiene solo chiavi e orari; `--eseguite` segna i gesti fatti, il giro dopo dà `non_eseguita` e `allarme` oltre 40 minuti. `sveglia-giro.yml` (repository_dispatch, artefatto di 7 giorni) e `sveglia-controllo.yml` (ogni ora, issue «Sveglia del coordinatore ferma»).
- **Verifica:** 170 test fra sveglia e contatore, erano 149; la classe `TestDatiVeri3Dicembre` trova i tre casi sulla fixture.
- **Decisioni:** il registro della routine sta in `/mnt/project-files/consumi/giri.jsonl`; verso GitHub va solo la coda, come artefatto, mai un commit su main; il controllo orario fallisce chiuso (senza artefatto apre la issue).
- **Questioni aperte:** permesso di `repository_dispatch` verificato con il token di questo thread (POST di prova, 204), non ancora dalla routine; card della chat di progetto non coperte da `inoltra`; routine ogni 20 minuti da creare dopo il merge, con `--installa` della sveglia.


### MS-0309 · 2026-12-03 · R-054: DES di Thorik, base 14 → 12 con la Corona → 10 dopo il rito

- **Data:** 2026-12-03
- **PR:** —
- **ADR:** ADR-0071
- **Nodo:** R-054
- **Temi:** thorik des corona smeraldo artefatti schede
- **Origine:** Jfs, 3/12 22:39 UTC, scelta A sulla card «Quale DES ha Thorik dopo Corona e rito dello Smeraldo?».
- **Testo:** le pagine Corona a due e tre gemme (giocatore e DM) dicevano «DES 10 di partenza, 8 con la Corona, 6 dopo il rito»; sulla carta del DM la base è 14 e `PG/schede/thorik.yaml` r.16 ha già base 14, attuale 10. Corrette le quattro righe in `02_Corona_2_Gemme*.html` e `03_Corona_3_Gemme*.html` («14 di partenza, 12 con la Corona, 10 dopo il rito»); i −4 al punteggio e i −2 al modificatore restano. In `00_SCHEDA-GIOCATORE-STATO-ATTUALE.md` r.153 il «10 → 8» citato da P1 resta come storia, con una nota sui numeri della carta.
- **Verifica:** `test_versioni_artefatti.py` 5 passati; `validate_lingua` 0 refusi.
- **Altre scelte di Jfs, 3/12 22:41-22:42 UTC:** Lythiel e due ranger a Rethmar con rituale completato e ringraziamento diretto, senza amicizia (`04_Collana_S3_Foresta_che_Cammina_DM.html`); divinazione di Saraah la mattina dopo l'arrivo, Giorno 23 con Tempestas e 26 a piedi (già nella pagina 03).
- **Scorciatoia di Tempestas (22:46 UTC, seconda card):** Hella più tre compagni, come HOOKS-Hella-SacredForest r.106 e `01_Collana_Radicata_DM.html`; `Bestiario/png/Tempestas/Tempestas.md` r.85 dice «fino a 4 alleati» come limite dell'incantesimo: resta come tetto tecnico, non come offerta.
- **Questioni aperte:** la +4 CAR resta su card; `_ARCHIVIO/pagine-v1-2026-09-25/02_Corona_2_Gemme_DM.html` dice ancora 10 di partenza, non toccato (archivio).
- **Trovato nel repo:** `PG/schede/thorik.yaml` r.13-16 · `plans/esperimenti/p16-inferred-2026-11-04/SCHEDE-PG-CARTA.md`

### MS-0310 · 2026-12-03 · R-155: il controllo settimanale dei motori GPU entra nel job del lunedì

- **Data:** 2026-12-03
- **PR:** —
- **ADR:** ADR-0167
- **Nodo:** R-155
- **Temi:** gpu orchestra controllo settimanale piano lunedi workflow
- **Origine:** card a Jfs (3/12 22:36), scelta «Sì, nel job del lunedì» (consigliata); le altre erano «Solo a comando» e «Ogni due settimane».
- **Testo:** il job `lunedi` di `piano.yml` lancia `python3 scripts/gpu_orchestra.py controllo-settimanale` dopo il riepilogo di inattività e ne aggiunge rapporto e proposte a `riepilogo.md`, che finisce nella issue «Stato del piano». Senza `--salva`: nel runner non scrive nel repo. L'uscita 1 (ci sono proposte) non fa fallire il job.
- **Verifica:** `test_piano_ripresa.py` verde (95); YAML valido. Il passo non è provato su un runner vero: gira al primo lunedì dopo il merge.
- **Questioni aperte:** il controllo usa un euristico a righe sulle pagine di quote e sul feed di SkyPilot; GPU Finder e computeprices non sono ancora fonti verificate. R-155 resta aperto fino alla prova su Kaggle.

### MS-0311 · 2026-12-03 · R-155: Modal e Lightning escono dall'orchestratore, Kaggle provato

- **Data:** 2026-12-03
- **PR:** —
- **ADR:** ADR-0167
- **Nodo:** R-155
- **Temi:** gpu orchestra kaggle modal lightning carta di credito
- **Origine:** Jfs, 3/12 22:52: «non voglio motori che vogliono la mia carta di credito». Il kernel R-050 non era in coda: era completo (6 immagini su 6, 1.220 s su due T4 da 15 GB; 25-50 s a 1536x864 e 42-47 s a 2304x1296 con il distillato, 358-376 s con il base; picco 9,4-13,3 GB).
- **Testo:** tolti dall'orchestratore le classi `Modal` e `Lightning` e la cartella delle app Modal; restano Kaggle e ZeroGPU (bozza). Un test esige `costo=0` per ogni motore predefinito. ADR-0167 emendata (regola 8), piano, indici e manifest aggiornati.
- **Verifica:** 43 test verdi. `lancia`, `stato`, `scarica` su Kaggle con un kernel minimo e il token di Jfs: esito completo, `prova.txt` scaricato, stato `scaricato`. Il kernel R-050 grande era stato inviato a mano con la CLI, non da `lancia`.
- **Questioni aperte:** `usato_min` nello stato è la durata stimata, non misurata; ZeroGPU non provato; il numero MS-0311 è provvisorio, chi unisce per secondo rinumera.

### MS-0312 · 2026-12-04 · D4 annullato: i prompt media tornano con i riferimenti di stile alle opere

- **Data:** 2026-12-04
- **PR:** —
- **ADR:** ADR-0015
- **Temi:** prompt media immagini ip opere protette stile ripristino ai-media-prompts d4
- **Origine:** messaggio di Jfs del 2026-12-04 (cmsg_019sykApdKEBBe8D8NJyiFEGSKLd6xdsLwKsTdNv55xGcN)
- **Testo:** Jfs ha chiesto di ripristinare lo stile con le opere protette, perché con prompt solo descrittivi il motore «allucina di più». Revert del commit 76d76b8b (MS-0247, entrato con la #540): 12 file di `campaign/ai-media-prompts/` come prima del 27/11; tolti il test test_prompt_media_senza_ip.py (tolto il 4/12) e la sua norma. MS-0247 resta come storia di una scelta superata.
- **Trovato nel repo:** `campaign/ai-media-prompts/` · `skills/REGISTRO-NORME-EDITORIALI.md` · `plans/PIANO-LEVEL-DESIGN-E-INQUADRATURA-SCENICA.md` D4
- **Solo qui:** restano in vigore ADR-0015 §5 riga 93 («mai `by <nome>` né in the style of <artista vivente>»), `skills/rumblingstone-art-direction/SKILL.md` riga 70 e `skills/rumblingstone-mapmaking/references/stile-illustrazione-handout.md` riga 71, preesistenti a D4: non toccate, da decidere con Jfs se vanno allentate.
- **Questioni aperte:** la prova a occhio che motivava D4 (resa dei prompt riscritti) cade con l'annullamento. Il numero MS è definitivo dopo il riallineo a main.
### MS-0313 · 2026-12-03 · ADR-0160 è superata in parte da ADR-0168

- **Data:** 2026-12-03
- **PR:** —
- **ADR:** ADR-0160
- **Nodo:** R-016
- **Temi:** serena headroom contesto adr stato
- **Origine:** richiesta di Jfs via coordinatore: segnare ADR-0160 come superata in parte dall'ADR-0168.
- **Testo:** lo stato di ADR-0160 passa da «proposta» a «superata in parte da ADR-0168 (2026-12-03)». Restano validi il punto 3 (Headroom scartata per i thread, con le sue misure) e il punto 4 (la finestra di compattazione da verificare). Sono superati i punti 1 e 2, cioè il piano A/B di Serena, e la stima di 3,6k token fissi: il costo reale misurato è circa +53 token. La questione aperta di ADR-0168 sulla sola frase di istruzione è segnata chiusa dalla #622 (-1,9%, IC95 da -10,1% a +5,6%, nessun effetto affidabile). Le righe di `docs/INDEX.md` e `plans/INDEX.md` sono allineate.
- **Trovato nel repo:** `plans/adr/ADR-0160-serena-si-prova-prima-di-adottarla-e-headroom-si-scarta-per-i-thread.md` · `plans/adr/ADR-0168-serena-non-si-adotta-in-claude-code.md` · `plans/esperimenti/serena-ab-2026-12-03/grep/MISURE.md`
- **Questioni aperte:** resta da guardare la finestra di compattazione effettiva (`misura_contesto.py --ultima`).

### MS-0314 · 2026-12-04 · R-152, terzo seguito: bozze per scelta e CI del ramo nella sveglia

- **Data:** 2026-12-04
- **PR:** —
- **ADR:** ADR-0166
- **Nodo:** R-152
- **Temi:** sveglia coordinatore bozze_per_scelta bozza via ci git list_prs registro giri
- **Origine:** coordinatore, 4/12 00:41 UTC, dopo il giro delle 00:40: «Approvo le due correzioni: un elenco di PR in bozza per scelta, che per ora contiene #424, #559 e #601, e la CI presa prima da --git. Fai una PR piccola che emenda ADR-0166, e mettila in coda dopo la #615.»
- **Testo:** il giro delle 00:41, il primo con la copia reinstallata dopo la #630, ha dato cinque `via`; tre erano per bozze che Jfs tiene di proposito (#424 aspetta una serata trascritta, #559 le classi di ARC-08, #601 il DEF-0A dell'arco 07), e la #629 era verde in `list_prs` ma rossa nel ramo. `bozze_per_scelta` (default `[424, 559, 601]`) salta il `via` per quelle PR finché restano bozze, e le mette fra i saltati; il controllo sta dopo `chiudi` e `riavvia`, che valgono lo stesso (messo prima, toglieva il riavvio della #601 sulla fixture del 3/12). La CI di `--git` sostituisce quella di `list_prs` quando differisce, con una riga nelle prove. Poi, approvato dal coordinatore alle 01:23 dopo il giro delle 01:21: `--eseguite` rifiutava `via:#629`, pendente e non trovata, e per quella chiave non segnava nemmeno le altre tre; ora accetta trovate e pendenti, e `--check-giri` ignora le pendenti segnate.
- **Verifica:** 182 test fra sveglia e contatore, erano 170; `TestBozzePerScelta` (10 test), due test nuovi in `TestGiri`, `TestDatiVeri3Dicembre` invariata.
- **Decisioni:** l'elenco è un dato di configurazione, non una lettura delle card: una PR uscita dalla bozza riprende il `via` da sola, una bozza nuova va aggiunta a mano.
- **Questioni aperte:** il numero MS-0314 è provvisorio, chi unisce dopo altre PR rinumera; la copia in `/mnt/project-files/consumi/` va reinstallata con `--installa` dopo il merge.

### MS-0315 · 2026-12-04 · Deroga ad ADR-0019 per FLUX 3 Image Klein, provata con i riquadri

- **Data:** 2026-12-04
- **PR:** —
- **ADR:** ADR-0019
- **Temi:** flux 3 klein riquadri bbox posizionamento licenza deroga kaggle fogli ciechi
- **Origine:** messaggio di Jfs del 2026-12-04 05:21 UTC (cmsg_019sykApdKEBBe8D8NJyiFEG53xpguZFPrTAYgrfd5ffwK): «provalo tanto non faremo mai 5 milioni di ricavi quindi vai in deroga alla adr in questo caso grazie»
- **Testo:** FLUX 3 Image Klein accetta nel prompt una tabella di elementi con `bbox` `[y_min, x_min, y_max, x_max]` su griglia 0-1000 (nodo `Flux3LayoutPrompt` di ComfyUI: didascalia con `<id>` più array JSON, scrivibile a mano senza upsampler). Licenza FLUX Kommunity v1.0, in conflitto con ADR-0019 §1: deroga scritta come §1-bis, solo per questo modello, con gli obblighi della licenza. Prova su Kaggle T4 (kernel rs-r050-f3k, ComfyUI master, pesi int8-convrot dal mirror aperto `ml-resources/flux-3-image-klein-comfy`, sha256 verificati): 12 su 12, 45-55 s a immagine a 1536x864, picco 11,4 GB; bf16 gira ma 330-390 s.
- **Trovato nel repo:** `plans/adr/ADR-0019-licenza-dei-pesi-non-del-software.md` §1-bis
- **Solo qui:** il repo ufficiale dei pesi chiede l'accettazione con account (HF_TOKEN non usato); lettura non cieca: mercato centrato, anello, fiume a destra e otto cavalieri in tutte le 12, anche nei due testi senza riquadri; script e fogli in `/mnt/project-files/ambienti-flux-r050-2026-12-03/f3k/`.
- **Questioni aperte:** il giudizio dei fogli ciechi è di Jfs; resta da vedere se i riquadri aggiungono qualcosa a FLUX 3 nudo. Il numero MS è provvisorio fino al riallineo.

### MS-0316 · 2026-12-04 · R-152, quarto seguito: la scala dei modelli sale per errori e torna al minimo

- **Data:** 2026-12-04
- **PR:** #635
- **ADR:** ADR-0158
- **Nodo:** R-152
- **Temi:** scala modelli sforzo effort registro condiviso coordinamento giri errori updatedInput
- **Origine:** Jfs, 4/12 09:04: «se non c'è miglioramento misurato ritorna al livello più basso, magari usa lo script che dovrebbe calcolare lo sforzo minimo, e se ci sono errori salire di livello»; 09:07: «si sale se ci sono errori, finita la parte del task si ritorna al livello minimo disponibile per il task». Via del coordinatore alle 09:05 per i punti a, b e c; il punto d (far scegliere l'hook) resta a Jfs.
- **Testo:** `scala_modelli.py` era su main dal 27/11 ma registrava solo il modello, un gradino dopo l'ultima esecuzione fallita, su un registro locale che muore col container. Ora lo sforzo sale prima del modello, un gradino per esecuzione fallita di fila, e una riuscita riporta al minimo del task; il registro va in `/mnt/project-files/consumi/scala-modelli.jsonl`; il riepilogo conta, dopo un fallimento, se l'esecuzione seguente allo stesso gradino è riuscita o fallita; `--coordinamento` misura gli errori del coordinatore dal registro dei giri.
- **Verifica:** 38 test, erano 12; verificatore `sviluppatore` con due 🔴 chiusi (un mount che solleva fuori dal try, «🔴 aperti: 0» contato come fallimento); registro locale 48 chiamate, 0 salite; giri reali fino alle 09:04, 0,417 errori per giro, poi 0.
- **Decisioni:** sforzo prima del modello perché costa meno; `max` fuori dalla scala, sul banco R-020 non ha mai migliorato; finché l'hook non sceglie, l'esecuzione dopo un fallimento gira allo stesso gradino, ed è proprio questo che misura se la salita servirebbe.
- **Questioni aperte:** card sbagliate e rimandi entrano solo scritti a mano in `--errori`; la card per il punto d va a Jfs quando il registro condiviso avrà coppie fallimento-esecuzione.

### MS-0317 · 2026-12-05 · R-156: il riallineo del ramo di gruppo non risponde dei nodi di main

- **Data:** 2026-12-05
- **PR:** #638
- **ADR:** ADR-0169
- **Nodo:** R-156
- **Temi:** controllo nodo diff-nodo riallineo ramo di gruppo campaign-group piano.yml eccezione
- **Origine:** la #633 (riallineo di `campaign-group-rumblingstone` su main) era verde tranne il controllo «la PR tocca solo il proprio nodo», che segnalava R-020, R-059, R-119 e R-144 arrivati da main. Jfs ha scelto su card «Sì, eccezione per i riallinei»; via del coordinatore il 5/12 alle 05:55.
- **Testo:** `piano_ripresa.py --diff-nodo` accetta `--main FILE`; un nodo uguale nella testa alla sua copia su main, o assente da entrambi, non conta. `piano.yml` passa `--main` solo se la base è `campaign-group-*`.
- **Verifica:** `test_piano_ripresa.py` 96 test, un test nuovo che prova i tre casi (senza `--main` esce 1, con `--main` esce 0, un cambio che main non ha esce ancora 1).
- **Decisioni:** l'eccezione è nel comando e non nel workflow, così si prova in pytest; verso main nulla cambia perché base e main coincidono.
- **Questioni aperte:** la #633 gira sulla merge ref, quindi vede l'eccezione solo dopo aver ripreso main con questa PR.

### MS-0318 · 2026-12-05 · R-157: le corse programmate del piano escono dal minuto 0 e si ritentano

- **Data:** 2026-12-05
- **PR:** #645
- **ADR:** ADR-0161
- **Nodo:** R-157
- **Temi:** cron schedule piano.yml promozioni lunedi issue Stato del piano minuto zero corse scartate tentativi turno idempotente piano_corse
- **Origine:** Jfs ha chiesto perché la issue «Stato del piano» (#584) sembrasse in errore. L'unica corsa fallita che la tocca è la 47054628196 del 3/12 («Issues has been disabled», HTTP 410), già superata dalla riprova delle 07:33. Il difetto vivo era un altro: la promozione del cron `0 5 * * *` il 5/12 non è partita, il 4/12 era partita con 43 minuti di ritardo.
- **Testo:** prima versione: i cron diventano `23 6 * * 1` e `17 5 * * *`. Poi Jfs (5/12 07:23) ha chiesto tentativi ripetuti, controlli e misura. Una corsa scartata non dà nessun errore a cui reagire, quindi i tentativi sono quattro cron fissi (05:17, 06:43, 08:11, 10:29 UTC). Un job `turno` aspetta da 0 a 5 minuti a caso e chiede a `scripts/piano_corse.py --turno` se oggi `promozioni` e `lunedi` hanno già una corsa riuscita su main (API REST, corsa corrente esclusa): i job dipendono dalle sue uscite e le condizioni sulla stringa del cron spariscono. La promozione aggiunge al commento della issue la tabella `--misura --giorni 7` (attese, riuscite, giorni saltati), così un buco si vede il giorno dopo. `sincronia-giocato.yml` passa da `30 6 * * 1` a `23 6 * * 1`; non ha condizioni sul cron.
- **Verifica:** `python3 -m pytest scripts/tests/test_piano_corse.py -q` (12 test: già riuscita, riuscita solo nella corsa corrente, fallita, riuscita ieri, lancio a mano, lunedì in un altro giorno, conteggio della misura, oggi escluso, uscite per `$GITHUB_OUTPUT`, API muta). La prova vera è zero giorni saltati nella misura dopo il merge.
- **Decisioni:** nodo nuovo invece di riaprire R-119, chiuso in testing (scelta del coordinatore); quattro cron e non un ciclo di riprova dentro il job, perché il job scartato non parte affatto (nota del coordinatore 07:23); con l'API muta il turno fa girare i job: meglio una corsa in più che una saltata.
- **Questioni aperte:** ADR-0149 dice ancora 06:30 per la sincronia: è il testo della decisione e non si riscrive. Due tentativi che si sovrappongono (uno in ritardo che parte mentre l'altro gira) passano entrambi il turno: la promozione gira due volte, senza danno, e la misura conta le doppie. Il lunedì la riconciliazione può partire alle 05:17. Se anche i quattro tentativi saltano, la segnalazione arriva il giorno dopo e il rilancio resta a mano. `sincronia-giocato.yml` ha un solo cron e nessun turno. Dopo la revisione di Sourcery: `turno` e l'apertura delle PR di promozione girano con `pipefail` (un errore non passa per riuscita, e il turno salterebbe i tentativi seguenti); un ramo di promozione già spinto senza PR aperta si vede assegnare la PR; `promozioni` parte dopo `lunedi` nella stessa corsa, così il gruppo comune `piano-issue` non scarta un `lunedi` in coda con una promozione; le corse si leggono a pagine; la sincronia va a `23 6 * * 1`, prima di `milestone.yml` (06:35).
### MS-0319 · 2026-12-05 · R-155, primo seguito: ogni quanto guardare un kernel Kaggle

- **Data:** 2026-12-05
- **PR:** #640
- **ADR:** ADR-0167
- **Nodo:** R-155
- **Temi:** kaggle coda attesa polling backoff jitter percentili registro condiviso controllo adattivo
- **Origine:** Jfs, 5/12 06:13: se il lavoro su Kaggle viene eseguito mediamente ogni tre ore non ha senso controllarlo ogni ora; uno script adattivo ai tempi reali dei job, automatizzato e con controlli.
- **Testo:** `kaggle_attesa.py` registra lanci e stati in `/mnt/project-files/consumi/kaggle-attesa.jsonl`, ricava coda e durata, e dà il prossimo controllo come il 30% della fine stimata (coda che resta più durata mediana), fra 2 e 60 minuti, con jitter del 10%. Con meno di 3 campioni resta il fisso di 20 minuti; con la quota esaurita si ferma. `attendi` lo fa da solo.
- **Verifica:** 30 test senza rete. `simula --sintetico 200`: controlli 8,5 contro 9,8 del fisso a 20 minuti, ritardo medio 6,3 contro 10,2 minuti, p95 15,9 contro 18,9; fisso a 60: 3,6 controlli e 30,3 minuti di ritardo. Frazioni provate: 0,15 (16,5 controlli, 2,7 min), 0,25 (10,1, 5,4), 0,3 (8,5, 6,3), 0,4 (6,4, 8,2, p95 22,6), 0,5 (5,5, 11,5).
- **Decisioni:** si guarda la fine, non l'inizio, perché in coda non c'è niente da fare finché il kernel non finisce; stima condizionata a quanto è già passato, e se è già oltre tutti i campioni si assume altrettanto; frazione 0,3 perché è la più alta che non peggiora nessuna delle tre misure rispetto al fisso a 20.
- **Questioni aperte:** dati veri solo 5 durate (4-130 minuti, mediana 15,8) e nessuna coda: l'API di Kaggle non la dà. Il registro parte con F3K4 v2 (lanciato 05/12 06:10Z, in coda alle 06:19Z). La F3K4 v1 è rimasta in coda oltre 3,5 ore ma l'inizio non è registrato, quindi non è un campione. Il confronto sui dati veri si rifà con `simula --corse` a 10 corse con coda misurata. Non guarda la fascia oraria.

### MS-0320 · 2026-12-05 · R-147: S6 non scambia per chiusura senza decisione una cella che ha ancora un altro INFERRED

- **Data:** 2026-12-05
- **PR:** #639
- **ADR:** ADR-0149
- **Nodo:** R-147
- **Temi:** sincronia giocato s6 chiusure inferred canone marca falso-positivo
- **Origine:** richiesta del coordinatore del 2026-12-05 dopo il rosso di `python3 scripts/sincronia_giocato.py --ref HEAD --check` sulla #639 (testa 23503d30): «HEAD chiude 1 campi aperti senza una decisione datata».
- **Testo:** causa radice in `chiusure()` di `scripts/sincronia_giocato.py`: un blocco di diff che fa scendere i campi aperti cercava la marca `[CANONE — DM data]` solo nelle righe nuove con zero campi aperti; se non ce n'erano, contava tutti i campi chiusi come senza decisione. La cella della Corona in `campaign/state.yaml` (una riga YAML) aveva due INFERRED, ne ha chiuso uno con la marca e ne tiene uno aperto (uscita della Corona al rito P3B), quindi il blocco non aveva righe senza campi e la marca non veniva guardata. Ora, in quel caso, le chiusure datate sono le marche CANONE datate nuove nel blocco meno quelle già presenti prima; ne mancano tante quanti i campi chiusi oltre le marche. Le altre regole non dipendono da quella logica: S3 usa la stessa `chiusure()` e ne beneficia, S4 e S5 non la chiamano.
- **Verifica:** sul diff 20ebb7c2..23503d30 la funzione dava `senza_decisione` 1 e ora 0 (chiusi 2: INF-005 e la DES). Sei casi nel test `test_chiusura_con_marca_in_una_riga_che_ha_altri_campi_aperti`: con marca, senza marca, marca già presente prima, marca senza data del DM, due campi chiusi con una sola marca. I test della sincronia restano verdi (29).
- **Decisioni:** il fix tocca solo il ramo «nessuna riga nuova senza campi»; il ramo con righe senza campi resta com'era, per non allargare la tolleranza. Non si è lanciato `--ref HEAD --check` sul clone della #639, perché è shallow e S2 risulta non misurabile.
- **Questioni aperte:** una riga che chiude due campi con una sola marca nel ramo «righe senza campi» passa ancora, come prima (un solo colpo per riga); da stringere solo se compare un caso reale.
- **Limite noto (Sourcery sulla #642):** nel ramo «ogni riga nuova ha ancora campi aperti» la marca CANONE datata si conta nel blocco, senza abbinarla al campo chiuso: una chiusura senza data accanto a una marca datata per un altro campo passa. Abbinarle chiede un parsing per cella, fuori da questa PR. Le date impossibili (`2026-99-99`) invece non contano più come decisione (helper `marche_dm`, test dedicato).


### MS-0321 · 2026-12-05 · ADR-0119, 0120, 0121 accettati: l'attuazione su main diventa stato

- **Data:** 2026-12-05
- **PR:** da aprire dal ramo `claude/project-thread-10i2tr`; l'attuazione è nelle PR #363 e #365
- **ADR:** ADR-0119, ADR-0120, ADR-0121
- **Nodo:** R-030
- **Temi:** milestone v1.1.0 stato ADR accettata fatto-adr-stato cancello PF1e PRD d eufonica LanguageTool plugin regole
- **Origine:** la milestone 1 (v1.1.0) aveva il criterio `fatto-adr-stato` che chiedeva lo stato «accettata» per i tre ADR, ma erano ancora «proposta» dal 2026-11-09 anche se il codice era già su main. Il thread del nodo R-030 ha verificato l'attuazione e chiede il passaggio di stato.
- **Testo:** ADR-0119 (cancello delle schede PF1e sul PRD, conti nuovi in prova), ADR-0120 (d eufonica misurata con una regex tarata su LanguageTool) e ADR-0121 (un plugin di regole si misura contro la fonte) passano a `accettata (2026-12-05; proposta del 2026-11-09)`. In ciascuno è stata aggiunta una riga «Verifica» con comandi ed esiti. La riga «Stato» di ADR-0120 a riga 84, che riguarda l'emendamento del parser accettato il 2026-11-12, resta com'era.
- **Verifica:** `conformita_statblocchi --cancello-moduli` esce 0; `sistemi --check` dà 0 problemi; `validate_lingua` senza refusi; `pytest` sui test di conformità, sistemi e lingua dà 198 passati e 1 saltato (il thread ne aveva indicati 114 sull'insieme mirato, qui il controllo è più largo). Misura della milestone prima e dopo: vedere la voce in CHANGELOG.
- **Decisioni:** l'accettazione dice «proposta del 2026-11-09» e non cancella la data di proposta, così la storia resta leggibile. La data di accettazione è quella del passaggio, 2026-12-05.
- **Questioni aperte:** README e `plans/milestone.json` non sono toccati: attendono la scelta di Jfs sulla milestone. Il ramo non è ancora una PR, quindi `contenuti-nei-rami` lo registrerà quando la PR sarà aperta.

### MS-0322 · 2026-12-05 · R-030: il «N ADR» del README ha una misura e un numero vero

- **Data:** 2026-12-05
- **PR:** —
- **ADR:** ADR-0045
- **Nodo:** R-030
- **Temi:** milestone v1.1.0 readme-adr README numero ADR validate_docs cancello CI criterio comando
- **Origine:** (PR non ancora aperta, dal ramo `claude/project-thread-10i2tr`.) Il criterio `readme-adr` della milestone 1 era di tipo `dm` perché nessuno script confrontava il «N ADR» del README con `plans/adr/`. Il README diceva 123, sul disco ce n'erano 164. Jfs, sulla card del 5/12, ha scelto «Numero vero più controllo in CI».
- **Testo:** `validate_docs.py` ha `conta_adr()` e `adr_nel_readme()`: contano i file `plans/adr/ADR-NNNN-*.md` escludendo il template ADR-0000, e li confrontano col primo «N ADR» del README. Se il numero non torna o il README non lo scrive, segnalano. Il controllo gira da solo con `--readme-adr` e dentro la corsa di default e `--sorgenti`, che la CI già lancia. Il README passa a 164 ADR. Il criterio `readme-adr` diventa `comando` con `python3 scripts/validate_docs.py --readme-adr`.
- **Verifica:** sei test nuovi in `test_validate_docs.py`, visti rossi prima del codice (caso verde, rosso per numero diverso, rosso per numero assente, conteggio che esclude template e file non ADR, README vero, comando da solo); 82 test di validate_docs e milestone verdi. `milestone_pronte.py` prima: M1 con `readme-adr` e `fatto-guide` falsi; dopo: solo `fatto-guide`. `milestone_pronte.py --check --solo-integrita`: 5 milestone, 61 criteri.
- **Decisioni:** il conto è sui file e non sui numeri distinti, che oggi coincidono perché `adr_duplicati` boccia le collisioni; il vuoto di ADR-0115 (mai scritta) non conta. Solo stdlib.
- **Questioni aperte:** ogni ADR nuovo cambia il numero: la PR che lo aggiunge deve aggiornare il README, e il controllo la ferma se non lo fa. `fatto-guide` resta l'unico criterio falso di M1.

### MS-0323 · 2026-12-05 · R-030: la guida ai cancelli delle regole colma i vuoti misurati nelle guide dei plugin

- **Data:** 2026-12-05
- **PR:** —
- **ADR:** ADR-0110, ADR-0118, ADR-0119, ADR-0120, ADR-0121, ADR-0124
- **Nodo:** R-030
- **Temi:** guida cancelli regole conformita_statblocchi verifica_scheda verifica_talenti lessico_regole derive_statblocks validate_lingua riscontro_srd misura_plugin_regole misura_regole_complete Diátaxis
- **Origine:** Jfs ha chiesto di verificare davvero cosa dicono le guide dei plugin e in che dettaglio, di misurare, e di confermarle se complete o completarle. La misura le ha trovate incomplete: i cancelli delle schede e delle regole, nati dopo le guide, erano quasi tutti fuori.
- **Testo:** nuova guida pratica `docs/how-to/GUIDA-CANCELLI-DELLE-REGOLE.md` (sezioni 0-10: tabella in breve, cache SRD, i tre controlli delle schede, lessico, derive, lingua, riscontro, misure dei plugin, `genera_creatura` PF1e, tabella del rosso, limiti). `GUIDA-SISTEMI-DI-GIOCO` e `RIFERIMENTO-PLUGIN-DI-SISTEMA` rimandano a lei e citano le ADR 0110, 0118, 0119, 0120, 0121; il riferimento (§9) ha ora sei righe di cancello invece di due. `docs/INDEX.md` ha la riga nuova e le righe di ADR-0119/0120/0121 portate ad «accettata»; la riga di ADR-0118 non dice più «+ 2». README: riga nella tabella e rimando. `plans/milestone.json`: la guida entra nel criterio `guida-plugin`.
- **Verifica:** eseguiti il 2026-12-05 sul ramo, HEAD 1c66b113: `conformita --riepilogo` 121 statblocchi, 120 verificabili, 118 tornano, 2 uguali alla fonte; `--check`, `--cancello-moduli`, `--severo`, `--cancello-numeri` (0 scarti, 73 non coperti) exit 0; `verifica_scheda` sul Bestiario intero 133 schede, 0 violazioni, 226 non verificabili (3 min 52 s); `verifica_talenti` su `Bestiario/mostri` 46 schede, 0 violazioni; lessico 11.677 termini, casi 40/40, `controlla --tutto` 1.637 talenti con 0 sconosciuti; `validate_lingua` 715 file senza refusi; riscontro ARC-08 48 concordi, 4 discordi, 1 non trovata; `misura_plugin_regole` dnd35 791/791 con 790 giuste, pf1e 217/217; `misura_regole_complete` dnd35 243/243, pf1e 1.882/1.882 con 1.881 giuste. Il rosso è provato su una copia in scratchpad (Des 10 con Mobilità: 4 violazioni, exit 1). `validate_docs --sorgenti`, `validate_prosa --documenti` sui tre file, 83 test di `validate_docs` e milestone verdi.
- **Decisioni:** non lanciati gli strumenti che scrivono (`--correggi-pf-dado`, `--aggiorna-numeri`, `derive --apply-ts`): documentati, non eseguiti. Le opzioni di `genera_creatura` e `conformita_statblocchi` non citate nelle guide dei plugin restano nel `--help` e nei registri di `docs/tools/`, e la guida nuova lo dice.
- **Questioni aperte:** `verifica_scheda` e `verifica_talenti` non girano in CI e ADR-0124 è ancora «proposta»; `fatto-guide` della milestone 1 resta al DM; `derive_statblocks` accetta file e non cartelle (documentato, non corretto); `lessico_regole casi` su un file non JSON dà un traceback (documentato). Il riscontro di ARC-08 ha quattro voci discordi dalla fonte, da decidere.

### MS-0324 · 2026-12-05 · R-030: due strumenti dei cancelli delle regole non muoiono più con un traceback

- **Data:** 2026-12-05
- **PR:** #650
- **ADR:** ADR-0033
- **Nodo:** R-030
- **Temi:** derive_statblocks lessico_regole casi IsADirectoryError JSONDecodeError messaggio errore codice uscita guida cancelli
- **Origine:** documentando i cancelli (MS-0323) erano usciti due limiti: `derive_statblocks.py` su una cartella dava `IsADirectoryError`, `lessico_regole.py casi` su un file non JSON dava `JSONDecodeError`, tutti e due con traceback e (il primo) senza codice d'uscita utile.
- **Testo:** `derive_statblocks.main` controlla gli argomenti prima di leggere: una cartella o un file che non c'è stampano un messaggio in italiano su stderr ed escono con 2. `lessico_regole.carica_casi` legge il file dei casi prima di caricare l'indice (niente rete per un file sbagliato) e dice se il file non esiste, non è JSON o non ha la chiave «casi»; esce con 2. Il comando senza argomenti di `derive_statblocks` non cambia.
- **Verifica:** cinque test nuovi (tre in `test_lessico_regole.py`, due in `test_derive_scrive_le_caratteristiche.py`), visti rossi prima del codice; 235 test dei due strumenti e di quelli che li nominano verdi; `casi` sul file vero dà ancora 40 su 40. Il comando vero riprodotto prima (traceback) e dopo (messaggio, exit 2).
- **Decisioni:** per `derive_statblocks` si è scelto l'errore chiaro e non l'espansione delle cartelle: lo strumento ha `--apply-ts`, che scrive, e una cartella letta in silenzio allargherebbe la scrittura oltre ciò che il DM ha nominato.
- **Questioni aperte:** nessuna per questi due; restano quelle di MS-0323 sugli altri limiti.

### MS-0325 · 2026-12-05 · R-030: ARCHITETTURA.md arriva all'ultimo ADR su disco

- **Data:** 2026-12-05
- **PR:** #650
- **ADR:** ADR-0153, ADR-0157, ADR-0158, ADR-0159, ADR-0160, ADR-0161, ADR-0162, ADR-0163, ADR-0165, ADR-0166, ADR-0167, ADR-0168, ADR-0169
- **Nodo:** R-030
- **Temi:** ARCHITETTURA documentazione_allineata ultimo ADR citato piano_ripresa contatore_token sveglia_coordinatore gpu_orchestra distribuzione effort
- **Origine:** `documentazione_allineata.py --debito` diceva «ultimo ADR citato 0157, ultimo su disco 0169»: la regola (c) dell'ADR-0153 scatta con tre ADR di ritardo.
- **Testo:** nuova §14.2 «Il registro dei nodi, il consumo e la sveglia del coordinatore» (ADR-0158, 0159, 0160, 0161, 0163, 0165, 0166, 0168, 0169, con `piano_ripresa.py`, `contatore_token.py`, `sveglia_coordinatore.py`, `scala_modelli.py`, `plans/contesto/effort.json`); un capoverso in §10.4 su `gpu_orchestra.py` (ADR-0167); uno in §17 su `distribuzione.yml` (ADR-0162). Indice aggiornato. Ogni riga è letta dall'ADR, senza aggiunte.
- **Verifica:** prima, citato 0157 e su disco 0169, tre ADR non citati su dodici; dopo, citato 0169. `validate_docs.py --sorgenti` verde. `validate_prosa.py --documenti`: un rilievo, il numero annunciato, 4 occorrenze come prima (una mia, «tre punti», tolta).
- **Decisioni:** ADR-0164 (assedio di Rethmar, Day 43) è canone dell'arco 09 e non tocca il disegno del repo: non citato. L'indicatore conta il numero più alto citato, quindi citare 0169 basta; le altre righe sono comunque lette dagli ADR.
- **Questioni aperte:** ADR-0165, 0166, 0167 sono ancora «proposta»: la sezione li descrive come sono nel codice, e va riletta quando cambiano stato. Il cancello controlla che un ADR sia citato, non che la descrizione sia giusta.

### MS-0326 · 2026-12-05 · R-030: i casi del lessico e il conteggio degli ADR non cadono su dati storti

- **Data:** 2026-12-05
- **PR:** #650
- **ADR:** —
- **Nodo:** R-030
- **Temi:** lessico_regole casi validate_docs conta_adr traceback CHANGELOG colonne
- **Origine:** il verificatore ha trovato tre difetti piccoli. `lessico_regole.py casi` con `{"casi":[1,"a",null]}` dava `TypeError` e con `{"casi":[{}]}` dava `KeyError`, perché `carica_casi` controllava solo che `casi` fosse una lista. `conta_adr` contava anche una cartella chiamata `ADR-0003-x.md`. La riga di CHANGELOG di MS-0324 aveva 4 colonne invece di 5, senza l'esito.
- **Testo:** `carica_casi` valida ogni elemento (oggetto con `termine` stringa non vuota), dice l'indice del caso ed esce con 2; `conta_adr` conta solo i file; la riga di MS-0324 ha la colonna dell'esito. Quattro test nuovi, scritti prima e visti rossi.
- **Verifica:** test dei due file verdi; `check_plans_discipline.py` verde.
- **Decisioni:** la riga a 4 colonne era di questo ramo (introdotta dopo bdc31dd6), quindi corretta qui. `--readme-adr --json` non toccato, non richiesto.
- **Questioni aperte:** nessuna.

### MS-0327 · 2026-12-05 · R-030: i verificatori delle schede non giravano in CI, e ora un controllo dice quali strumenti restano fuori

- **Data:** 2026-12-05
- **PR:** #650
- **ADR:** ADR-0124 (proposta → accettata) · ADR-0099
- **Nodo:** R-030
- **Temi:** ci verificatori canale testing manifest registro esenzioni verifica_talenti verifica_scheda tools_manifest ci
- **Origine:** Jfs ha chiesto perché `verifica_scheda` e `verifica_talenti` non giravano in CI, se esisteva un meccanismo automatico per aggiungerli e aggiornarli, e se i due bug documentati (MS-0323) erano stati aggirati.
- **Testo:** la risposta, con i fatti. Il manifest (`scripts/tools.manifest.json`, 170 strumenti) controlla che ogni script sia dichiarato (`tools_manifest --check`), non che giri: non c'è nessun campo che dica «gira in CI». L'elenco dei passi di `.github/workflows/ci.yml` è scritto a mano. Il solo controllo automatico su un elenco di CI riguarda `--help` (`test_help_di_ogni_tool.py`, da `ci_smoke` del manifest, dentro la suite pytest che gira in CI). I due verificatori erano nel manifest in canale testing e non in nessun passo: nessun controllo lo vedeva. ADR-0124 era ancora «proposta» pur avendo i suoi punti 3-11 già nel codice. La nota di `plans/milestone.json` diceva che `verifica_scheda` «gira già bloccante in ci.yml»: falso, e corretto. I due bug (`derive_statblocks` su una cartella, `lessico_regole casi` su un file non JSON) non sono stati aggirati: sono stati corretti in R-030 (MS-0324, MS-0326) e i loro test girano nel job principale, `python -m pytest scripts/tests -q -n auto -m "not scrive_nel_repo"` di `ci.yml`. Il controllo nuovo `tools_manifest.py --ci` chiede che ogni verificatore (un `--check`, o un canale testing o stable) stia in un workflow o in `plans/eval/componenti.json`, o abbia in `ESENTI_CI` una ragione di almeno trenta caratteri; un'eccezione superflua fa rosso. Il job `verificatori-regole` esegue `verifica_talenti Bestiario --check` e `verifica_scheda Bestiario --check`, non bloccante. ADR-0124 accettata con la riga di verifica.
- **Trovato nel repo:** `scripts/tools_manifest.py` · `scripts/tests/test_verificatori_in_ci.py` · `scripts/tests/test_help_di_ogni_tool.py` · `.github/workflows/ci.yml` · `plans/adr/ADR-0124-le-regole-si-verificano-in-python-e-l-llm-riceve-regola-e-controesempio.md` · `plans/milestone.json`
- **Verifica:** prima, `tools_manifest --ci` su main: 13 verificatori su 43 fuori da CI e dal registro (con la ricerca per nome intero nei workflow e in `componenti.json`). Dopo: 11 su 43 (i due ADR-0124 entrano in CI), 0 eccezioni superflue. `verifica_talenti Bestiario --check` esce 0 (74 schede, 0 violazioni, 3 s); `verifica_scheda Bestiario --check` esce 0 (133 schede, 0 violazioni, circa 4 minuti, 226 voci non verificabili). 12 test nuovi visti rossi prima del codice, poi verdi. `test_lessico_regole`, `test_derive_scrive_le_caratteristiche`, `test_verifica_talenti`, `test_verifica_scheda`: 110 passati. Dopo la revisione di Sourcery (il commento non conta più come copertura, `--check` si legge anche dagli argomenti, `.yaml` incluso) la misura onesta è 19 su 68: `fase1` e `state_apply` erano coperti solo da una menzione in un commento o in una prova MCP, e otto verificatori (`azzera_partita`, `build_emoji_noto`, `build_font_mappe`, `build_oggetti_cc0`, `build_texture_cc0`, `contenuti_nei_rami`, `fase1`, `state_apply`) non erano visti. Nessuna eccezione scritta: sono lavoro aperto di R-161.
- **Decisioni:** il controllo guarda i verificatori, non tutti i 156 script: uno script senza `--check` né canale è una libreria o un generatore, e l'elenco di tutti darebbe 68 voci senza un esito da misurare. `ESENTI_CI` è vuota: le 11 voci restanti non hanno una ragione scritta, e una ragione inventata non si mette. Il job `verificatori-regole` è a parte perché `verifica_scheda` pesa 4 minuti, e nel job `validate` sarebbe andato sul percorso critico.
- **Questioni aperte:** le 11 voci fuori da CI e dal registro (`claudeignore_deny`, `contatore_token`, `incorpora_immagini_artefatti`, `memoria_coda`, `misura_box_telecomando`, `misura_contesto`, `misura_ripetizioni_frasi`, `provenienza_immagini`, `raccogli_casi_agenti`, `regole_claude`, `voto_scrittura`) stanno a DM e coordinatore: ciascuna entra in CI, va nel registro, o ha la sua ragione in `ESENTI_CI`. Il passo `tools_manifest --ci` è non bloccante e lo resta finché la lista non è vuota. ADR-0124 ora è accettata: la sua misura per la parte di autocorrezione col messaggio libero non è ancora fatta. Il job `verificatori-regole` è in canale testing: la sua promozione a stable richiede 14 giorni e 10 esecuzioni su `main`, e non è ancora misurata.

### MS-0328 · 2026-12-05 · R-147: Regiarix «Black young adult» e Abithriax «Red young adult» anche su main

- **Data:** 2026-12-05
- **PR:** #656
- **ADR:** ADR-0149
- **Nodo:** R-147
- **Temi:** canone draghi regiarix abithriax young-adult state sincronia s7
- **Origine:** richiesta del coordinatore del 2026-12-05 dopo il rosso di `sincronia_giocato --dopo-merge` (S7) sul riallineo #655; il canone era già deciso, nessuna card.
- **Testo:** Regiarix è giovane adulto (scelta del DM del 15/11, `saarvith-regiarix-cr13.md`, allineato dal custode il 3/12 sul ramo di gruppo) e Abithriax è young adult (canone del 3/12); Jfs l'ha confermato il 5/12. Su main la riga dei draghi di `campaign/state.md` §3 diceva ancora «Black young» e il Benchmark di `abithriax-drago-rosso-cr15.md` «Red adult»: tenere le due righe nel riallineo dava l'errore opposto. Corrette le due righe.
- **Verifica:** `render_state --check` e `validate_state` verdi; l'impronta delle creature rigenerata (`senza_note` di Abithriax 6096 → 6109); il riallineo si rilancia dopo il merge.
- **Questioni aperte:** nessuna.

### MS-0329 · 2026-12-05 · R-036: la PR di rilascio 1.1.0, e il confronto con la 1.0.0

- **Data:** 2026-12-05
- **PR:** —
- **ADR:** ADR-0100 · ADR-0152
- **Nodo:** R-036
- **Temi:** rilascio 1.1.0 changelog versione superficie pubblica milestone
- **Origine:** il coordinatore ha dato il via alla PR di rilascio in bozza, con il controllo di #651 e #652.
- **Testo:** la sezione `## [1.1.0] - 2026-12-05` sposta «Non rilasciato» sotto il numero e apre con un riassunto di cosa porta e di cosa non promette. `__version__` passa a 1.1.0. Sei ADR che il CHANGELOG diceva «proposta» sono «accettata» sul disco (0111, 0114, 0119, 0120, 0124, 0151) e il testo è allineato; restano «proposta» la 0122, 0128, 0148 e 0149, dette nel riassunto.
- **Trovato nel repo:** `CHANGELOG.md` · `scripts/dmcore/__init__.py` · `scripts/release_plan.py` · `docs/how-to/RILASCIO.md` · `plans/milestone.json`
- **Verifica:** `milestone_pronte.py`: M1 pronta. Confronto con `v1.0.0`: `dm.py` guadagna `prosa`, `sistemi` e l'azione `maps pianta`, non perde comandi; gli schemi in `scripts/schemas/` hanno 714 righe aggiunte e 2 tolte, e le due tolte sono una riga di enum che si riscrive (`schede` più `carte`); nessuna rottura della superficie pubblica. Il server MCP (`scripts/mcp_server.py`) dichiarava ancora `1.0.0` in `serverInfo`: ora legge `dmcore.__version__`, una sola fonte (rilievo di Sourcery sulla #657). `release_plan.py` dice «non dice mai 1.1.0 sulla linea principale» finché la PR non è unita, come previsto. #651 e #652 non toccano `CHANGELOG.md` della radice: non entrano nella 1.1.0 se non per la data e vanno sotto «Non rilasciato».
- **Decisioni:** nessuna rottura, quindi 1.1.0 e non 2.0.0 (R-036). Il tag lo crea il workflow Release all'unione; la card a Jfs viene prima (MS-0171).
- **Questioni aperte:** la card a Jfs; la data se l'unione slitta; 19 verificatori su 68 fuori da CI (R-161).

### MS-0330 · 2026-12-05 · R-158: il corpo delle PR apre con un riassunto leggibile, e si corregge prima di partire

- **Data:** 2026-12-05
- **PR:** #651
- **ADR:** ADR-0161
- **Nodo:** R-158
- **Temi:** corpo PR riassunto template pull_request_template sezioni Cosa fa Perché Parte del progetto hook bozza-corpo sezioni-in CL descriptions
- **Origine:** Jfs (5/12 07:58) ha chiesto che in testa a ogni PR ci sia un riassunto leggibile da una persona: cosa fa, cosa risolve o migliora, in quale parte del progetto lavora, secondo lo standard della community; alle 08:04 ha aggiunto che i corpi mancanti vanno corretti, non solo segnalati.
- **Testo:** il template di GitHub (`.github/pull_request_template.md`) ha cinque sezioni in testa (Cosa fa, Perché, Parte del progetto, Come si verifica, Rischi e limiti), modellate sulle «CL descriptions» di Google eng-practices, e sotto le righe tecniche del repo (Nodo, Chiude, MS) con una lista di controllo chiusa in `<details>`. `piano_ripresa.py --sezioni-in FILE` elenca le sezioni mancanti o vuote; `--bozza-corpo [BASE]` scrive la bozza dal diff contro la base (aree toccate dai percorsi, nodo dal ramo); il `--hook` PreToolUse su Bash ferma con uscita 2 `gh pr create`, `gh pr edit` e `gh api …/pulls` con un corpo incompleto. `piano.yml` ripete il controllo nel job `controlli` in canale testing, senza bloccare, e salta i bot.
- **Verifica:** `python3 -m pytest scripts/tests/test_piano_ripresa.py -q` passa (105 test); partenza misurata: 0 corpi su 34 fra le ultime PR umane passano `--sezioni-in`. Dopo la revisione di Sourcery sulla PR si sono corretti tre difetti veri prima del merge: l'hook bloccava un corpo valido passato come `--body "$BODY"` (ora un valore con `$` non si legge e passa), i titoli dentro un blocco di codice recintato contavano come sezioni, e le cinque sezioni non dovevano stare in testa né in ordine.
- **Decisioni:** la correzione la fa la catena di chi apre la PR, fermata dal hook, e non un bot che riscrive i corpi (un bot scriverebbe un riassunto che nessuno ha pensato); controllo in CI in testing e non stable, perché le PR già aperte non hanno il riassunto e un cancello bloccante le fermerebbe tutte; nodo nuovo R-158 dopo R-157 (scelta del coordinatore).
- **Questioni aperte:** il hook vale solo dopo il merge su main, perché gira da `$CLAUDE_PROJECT_DIR`; il hook non vede le PR aperte dal sito di GitHub o da altri strumenti, né i corpi che non legge senza eseguire niente (`--fill`, `gh api --input`, `gh -R … pr`, file relativo dopo un `cd`, valori con `$`): lì resta la CI; le PR aperte prima del merge non si correggono da sole: chi le riprende aggiorna il corpo; la promozione a stable aspetta una settimana di PR nuove tutte con il riassunto.

### MS-0331 · 2026-12-05 · R-171: il cancello degli agenti legge «Nodo:» nei relay arrivati dopo l'avvio

- **Data:** 2026-12-05
- **PR:** #660
- **ADR:** —
- **Nodo:** R-171
- **Temi:** hook cancello agenti nodo relay trascrizione queued_command
- **Origine:** il thread di R-169 non poteva fare push: la riga «Nodo:» gli era arrivata con un relay del coordinatore a thread già avviato, il cancello non la vedeva e il classificatore negava la deroga.
- **Testo:** un messaggio che arriva mentre il thread lavora (relay del coordinatore o riga della persona) la trascrizione lo scrive come `type: "attachment"` con `attachment.type` uguale a `queued_command` e il testo in `prompt`, non come riga `type: "user"`. `_testo_del_prompt` ora legge anche quella forma, con lo stesso filtro di prima per sottoagenti e `tool_result`; il filtro veloce prima di `json.loads` accetta anche `"queued_command"`. Vale per «Nodo:» e per «Catena:».
- **Trovato nel repo:** `scripts/instradamento_agenti.py` · `scripts/tests/test_instradamento_agenti.py` · `docs/reference/RIFERIMENTO-PIANO-DI-RIPRESA.md`
- **Verifica:** `test_instradamento_agenti.py`: 90 test verdi (87 prima); i due test sul relay accodato falliscono sul codice di main. Forma letta in una trascrizione vera del 5/12: 37 relay come `queued_command`, 162 come riga `user` con `isMeta`, il primo come riga `user`.
- **Decisioni:** nodo nuovo R-171 invece di dentro R-160, perché R-160 misura l'avanzamento e questo è un difetto del cancello di R-100.
- **Questioni aperte:** un allegato `queued_command` con `prompt` in forma diversa da stringa o blocchi `text` non si legge e il cancello resta chiuso; la deroga resta l'uscita, se il classificatore la concede.

### MS-0332 · 2026-12-05 · R-050: la deroga di FLUX 3 copre personaggi e ambienti, e i motori nuovi entrano in prova ogni mese

- **Data:** 2026-12-05
- **PR:** #649
- **ADR:** ADR-0019, ADR-0170
- **Temi:** flux 3 klein deroga ricette standard personaggi ambienti motori mensile testing stable card
- **Origine:** messaggi di Jfs del 5/12: 06:38 (cmsg_019sykApdKEBBe8D8NJyiFEGGxkuPyDjjEm15kaoMUoyn8, ricette standard con FLUX 3 «in deroga alla limitazione sotto i 5 milioni») e 06:44 (cmsg_019sykApdKEBBe8D8NJyiFEGNJXne2fLG68VMcAKGum1dC, ricerca mensile di motori migliori).
- **Testo:** ADR-0019 §1-ter estende la deroga del §1-bis a ogni immagine fatta con FLUX 3 Image Klein per il progetto, personaggi compresi; i personaggi della campagna restano soggetti al sì di Jfs sul singolo soggetto. ADR-0170: ricerca il primo lunedì del mese dentro il controllo settimanale, candidati con licenza ammessa e T4 o ZeroGPU, ingresso in testing se la mediana della distanza da Gemini sale oltre lo spread fra semi (0,01-0,02) su ambienti e ritratti, stable dopo 14 giorni e tre corse del banco senza errori del motore, solo con card a Jfs.
- **Solo qui:** riallineata a main (019793622) con l'ultima MS su main a MS-0331: la voce prende la prima libera, MS-0332.
- **Questioni aperte:** la ricerca mensile non è ancora scritta nel job del lunedì; le ricette (workflow JSON, banco in CI) aspettano il kernel F3K5 e la corsa F3K4 ferma in coda.

### MS-0333 · 2026-12-05 · R-160: lo Stato del compito si calcola, si dichiara a ogni sotto-compito e non si aggira

- **Data:** 2026-12-05
- **PR:** #652
- **ADR:** ADR-0161
- **Nodo:** R-160
- **Temi:** percentuale di completamento stato del compito criteri definition of done hook Stop SubagentStop CI corpo PR giro sveglia registro eluso
- **Origine:** Jfs (5/12 08:29) ha chiesto che ogni thread aperto riporti percentuale, cosa resta e cosa è in lavorazione prima di ogni sospensione e alla fine di ogni sotto-compito, in modo automatizzabile e misurato; alle 08:31 ha aggiunto che la regola deve avere controlli, automatismi e hook che non si aggirano.
- **Testo:** lo standard di fatto da cui si parte è la Definition of Done con criteri verificabili e le task list di GitHub (caselle che danno la percentuale): i criteri stanno sotto il nodo del piano come caselle rientrate, ognuna con il comando che la verifica. `scripts/stato_compito.py` calcola la percentuale (con `--esegui` contano solo i comandi che escono 0), `dichiara` stampa il blocco «Stato: R-xxx · N% (k/n criteri)» con Fatto, In lavorazione, Resta, Bloccato su e lo scrive nel registro `stato-compito.jsonl`; `verifica` controlla un testo. Tre livelli: hook `Stop` e `SubagentStop`, passo bloccante di `piano.yml` sulle PR aperte dal 5/12 alle 09:00 UTC (con `verifica --esegui`: i comandi dei criteri girano sul codice della PR), azione `stato` del giro. Dopo la richiesta del coordinatore delle 08:57 l'uscita dopo tre blocchi resta come valvola, ma lascia traccia che non si perde: un id nel registro e il file `plans/stato-compito/elusi/<id>.json`; `stato_compito.py hook-push` (PreToolUse su Bash) scrive i file mancanti di questa sessione e ferma il `git push` finché non sono committati; il passo `stato_compito.py elusi --base SHA` di `piano.yml`, su ogni PR, boccia un ramo che ha aggiunto un eluso, anche poi cancellato, senza `<id>.sanato.json` (lo scrive `sana ID --motivo`, almeno 20 caratteri, niente segnaposto); il giro dà l'azione `eluso`, che entra fra le trovate, a ogni thread non risolto con un eluso nelle ultime 24 ore.
- **Verifica:** `python3 -m pytest -q scripts/tests/test_stato_compito.py scripts/tests/test_sveglia_coordinatore.py scripts/tests/test_piano_ripresa.py` (40 + 135 test nei primi due file; la classe `Elusi` prova file scritto, push fermato e poi libero, file cancellato ma visto nella storia, sanatoria con motivo corto o segnaposto, id senza file). Mutazioni provate: blocco assente, campo vuoto o segnaposto, percentuale inventata, percentuale che non torna con i comandi eseguiti, nodo sbagliato, «Resta: niente» sotto il 100%, dichiarazione di un turno precedente, dichiarazione fallita, trascrizione illeggibile.
- **Decisioni:** il nome è `stato_compito` perché `test_avanzamento.py` esiste già (progressione degli incantatori, ADR-0126); il nodo è `[ ]` e non `[~]` perché il limite WIP è uno ed è di R-144; il hook lascia passare dopo tre blocchi di fila (un hook che non lascia mai uscire ferma il thread) e su un errore suo, scrivendo «eluso» o «errore» nel registro che il giro legge; l'eluso non si vieta (resta una valvola) ma costa una sanatoria firmata e visibile, perché un divieto senza uscita ferma il lavoro; un nodo senza criteri dà «non calcolabile», ammesso nei thread e bocciato in CI.
- **Questioni aperte:** la sanatoria la può scrivere anche il thread che ha eluso: è visibile nel diff, nell'avviso della CI e nel giro, non impedita; il file dell'eluso entra nel prossimo ramo che la stessa sessione spinge, che può non essere quello del nodo (il campo `nodo` lo dice); un push da fuori il Bash di Claude Code non porta il file; un criterio il cui comando legge `/mnt` o la rete fallisce in CI; gli elusi del registro senza id (scritti prima di questa PR) non hanno file e compaiono solo nel giro; sulla #652 stessa il passo dello Stato non gira (aperta prima delle 09:00), quello degli elusi sì. Il hook riconosce il lavoro dagli strumenti, e un turno che lavora solo con Bash senza commit, push o scritture `gh api` non è fermato; i nodi già aperti non hanno criteri e i loro thread daranno «non calcolabile» finché qualcuno non li scrive; gli hook valgono solo dopo il merge, perché si leggono da `$CLAUDE_PROJECT_DIR`. Il criterio dei tre thread con uno Stato si misura dopo il merge con `stato_compito.py registro`. Sourcery ha lasciato 23 rilievi sulla #652: 11 corretti con una prova ciascuna (sanatoria con id e motivo validi, nessun symlink in `sana`, eluso cercato nel ramo che si pusha, `git push` dopo un a capo, hook Stop che esce senza registro, «Bloccato su» senza segnaposto, solo nodi R-nnn/«nuovo»/«nessuno», conteggio k/n verificato, id d'eluso unici, MultiEdit e `git -C … commit|push` fra i mutanti, manifest MCP con posizionali e `sana`/`elusi`), 12 respinti con il motivo in risposta (shell dei Criteri, confronto di stringhe ISO in `piano.yml` che è lessicale per il sorgente del runner, dichiarazione, stato non mostrato o superato, subagenti, id di sessione, variabili di shell, push concorrenti).

### MS-0334 · 2026-12-05 · Set d'oro degli agenti: entrano i casi della W49

- **Data:** 2026-12-05
- **PR:** #646
- **ADR:** ADR-0154
- **Nodo:** R-159
- **Temi:** set d'oro instradamento agenti W49 casi etichette cricchetto
- **Origine:** Jfs, 5/12, scelte sulle card dei casi 1-6 della W49 (1 autore-master, 2, 3 e 6 sviluppatore, 4 piattaforma, 5 nessuno); il 6 prima in attesa, poi corretto da Jfs («scegli sviluppatore e non autore master»). Via del coordinatore.
- **Testo:** `raccogli_casi_agenti.py applica` ha aggiunto 6 casi (5 + 1) e ne ha tolti 0; il tetto è stato rimesso con l'hook invariato. Cambia il set, non l'hook.
- **Verifica:** dev prima 4/11 giusti, dopo 4/12; test prima 4/17 giusti e macro-F1 58/315, dopo 4/22 e 358/2145; tutto prima 8/28, dopo 8/34. Nuovo nodo R-159 (Chiude: no). `--check` di raccogli_casi_agenti e instradamento_agenti verdi, `test_instradamento_agenti` 87 test.
- **Decisioni:** il set cresce ogni settimana, quindi un nodo ricorrente R-159 con «Chiude: no».
- **Questioni aperte:** `memoria_coda --check` sulla cartella intera dà ancora errori in file di altri thread (vecchi formati); corrette solo le due voci richieste.

### MS-0335 · 2026-12-05 · R-161: ogni script e ogni test ha una prova di esecuzione in CI

- **Data:** 2026-12-05
- **PR:** #654
- **ADR:** ADR-0171
- **Nodo:** R-161
- **Temi:** ci copertura script test esecuzione bash-n shellcheck esenzioni coverage promozione testing varianti_stampa
- **Origine:** Jfs, 5/12: portare in CI tutti gli script e i test. Misura di partenza su main 0fa6acf7: 4032 test passati, 18 saltati, 920 s con coverage nei sottoprocessi, e 66 file fuori da CI (17 `.py`, 44 `.sh`, 5 test).
- **Testo:** `scripts/copertura_ci.py` classifica ogni file in A (lo lancia un workflow, non solo `--help`), B (coperto dai test almeno al 40%), T (uno .sh che `test_sh_con_finti.py` lancia davvero con `distrobox`, `docker`, `sudo`, `curl` finti), E (esente con la ragione misurata) o X (fuori da CI). Il job `copertura-script` di `ci.yml`, testing e `continue-on-error`, fa `bash -n` su ogni `.sh`, `shellcheck -S warning` non bloccante (34 avvisi trovati e corretti in 11 file), lancia sei script con argomenti veri e il test degli scontri epici; `varianti_stampa` entra in `stampa-misurata`, il pytest dei tre test del motore PDF in `convertitori`. Dal 2026-12-19, con 14 giorni di verde su main, il job e `--check` diventano bloccanti.
- **Verifica:** prima py A=82 B=104 X=17, sh A=1 X=44, test X=5; dopo py A=94 B=106 E=4 X=0, sh A=3 T=38 E=4, test A=4 T=1. In CI sul ramo il job ha girato con shellcheck e le prove con i finti; i due test nuovi sono unittest.TestCase perché unittest e pytest contino lo stesso numero (4354 contro 4402 sulla prima corsa). Script sotto il 40% e senza passo: `compress_skills` 18, `migliora_prosa` 21, `misura_resa_appresa` 22, `varianti_stampa` 24, `incorpora_immagini_artefatti` 28, `misura_sintassi` 33, `prove-4050/drappo_flux` 39, `build_font_mappe` 45.
- **Decisioni:** la coverage è un dato del livello B e non un cancello, perché si alza con test che chiamano `main()` a vuoto; esenzioni per file o glob stretto con la ragione verificata sul file, non in blocco; `--help` non conta come esecuzione. `misura_resa_appresa` (torch e piq, circa 700 MB di pesi) e `prove-4050` (GPU) sono esenti; Blender, distrobox e installatori idem. `varianti_stampa.py` corretto: «cannot save with zero pages» con un booklet senza coppie da mettere alla cieca.
- **Questioni aperte:** I tre test del motore PDF passano a vuoto senza PDF in `data/input`. I 39 `.sh` del livello T partono con comandi finti: non è la prova che lavorino con GPU, distrobox o rete veri. I 4 esenti (`avvia_languagetool`, `activate`, `one_click_setup`, `setup_ai`) hanno solo shellcheck e `bash -n`. La soglia del 40% e `plans/copertura-ci-misura.json` si rigenerano a mano con `--misura-da`. Il nodo R-161 non esisteva nel piano e l'ho aggiunto qui; i numeri R-158..R-160 non sono su main e potrebbero essere di altri rami.
- **Solo qui:** la docstring di `misura_resa_appresa.py` è la fonte dei 700 MB di pesi.

### MS-0336 · 2026-12-05 · R-174: il README e l'indice citano ogni cartella e ogni modulo autonomo

- **Data:** 2026-12-05
- **PR:** #669
- **ADR:** ADR-0173
- **Nodo:** R-174
- **Temi:** documentazione readme stand-alone primo-livello documentazione_allineata cricchetto rilascio 1.1.0
- **Origine:** Jfs, 5/12: il README è vecchio, non cita le tre stand-alone e dopo la 1.1.0 si aspettava tutta la documentazione aggiornata.
- **Testo:** `documentazione_allineata.py` (ADR-0153) riconosce la cartella di primo livello e il modulo di `10-stand-alone/` e li cerca nel README, con la barra finale o fra apici inversi; un nome in prosa non conta, corto o lungo, e «Calce» non cita «Calce PF1e». Rilievi di Sourcery: fratelli da tutte le cartelle, errori di git propagati, submodule anche in `10-stand-alone/`, `--attiva` attento a cartelle e moduli nuovi. README, `docs/INDEX.md`, AGENTS.md e `RILASCIO.md` aggiornati; il blocco del bot (#666, #667) intatto.
- **Verifica:** `--debito` 111 con l'estensione e il README fermo, 106 dopo (tetto invariato); regole sempre caricate 13940, al tetto (una prima versione del blocco in AGENTS.md arrivava a 14248); `piano_ripresa.py --check` integro, 140 punti (la riga di `plans/INDEX.md` diceva 135).
- **Decisioni:** estendere lo script esistente invece di scriverne uno (una norma, un rilevatore); niente criterio nuovo in `plans/milestone.json` per ora.
- **Questioni aperte:** il controllo non guarda i file di primo livello (MEMORIA.md, CENSIMENTO-*, PIANO-*.md, sistemi.toml). Citare una cartella non prova che la sua descrizione sia ancora vera.
- **Solo qui:** causa: i controlli guardavano agenti, script, workflow, hook e ADR, mai cartelle né stand-alone.

### MS-0337 · 2026-12-05 · R-138: il job che allinea EarlRagnar78 esiste, scrive solo lassù e si innesca da workflow_run

- **Data:** 2026-12-05
- **PR:** —
- **ADR:** ADR-0162
- **Nodo:** R-138
- **Temi:** distribuzione allineamento earlragnar78 release stable auto-merge workflow_run dati personali vincolo scrittura app
- **Origine:** Jfs, 5/12: dopo la v1.1.0 l'altro repository non risultava allineato; stesso giorno, vincolo di scrivere solo su EarlRagnar78/Rumblingstone, e sì all'esecuzione del nodo.
- **Testo:** la causa era l'assenza del job: `distribuzione.yml` ha solo `dry_run` e la riga R-138 era `[ ]`. `scripts/distribuzione_allinea.py` controlla tag stable e dati personali, costruisce un commit sopra il `main` di destinazione con l'albero del tag tranne `.github/`, lo spinge su `allineamento/<tag>`, apre la PR e accende l'auto-merge in squash (se la PR è già «clean», la unisce subito). Il vincolo di scrittura sta in `permissions: contents: read`, nel token dell'App limitato a un repo e in `vincolo_sola_destinazione` e `_scrivi`. L'innesco è `workflow_run` su «Release», perché `release: published` non parte per le release create con `GITHUB_TOKEN`; dopo una release la scrittura richiede `DISTRIB_ABILITATA=true`.
- **Verifica:** `python3 -m pytest -q scripts/tests/test_distribuzione_allinea.py` passa (13 test al momento della stesura; 30 dopo le correzioni di Sourcery, 47 dopo la seconda revisione di correttezza e sicurezza, ADR-0162 addendum). Non è girato su GitHub.
- **Decisioni:** `.github/` resta quello di destinazione, così i workflow di sviluppo e i segreti `DISTRIB_*` non vanno lassù e all'App non serve il permesso `workflows`; gli indirizzi non anonimi nel tag fermano il job, con elenco rivisto in `plans/distribuzione-email-ammesse.txt`; il log dice quanti sono, non quali.
- **Correzioni dopo Sourcery:** `@anthropic.com` esente solo come `noreply@`; dispatch solo da main e tag = release pubblicata; innesco anche se fallisce il solo job `notes`; 404 su `releases/latest` = niente da distribuire; strumento marcato scrittore nel manifest; `main` ricontrollato prima di scrivere e archivio accettato se antenato di `main`; PR riusata solo se unica su `main` della destinazione; chiusura delle PR `allineamento/*` superate; `gia_allineato` sull'albero voluto; `scrive` dall'esito reale.
- **Seconda revisione (correttezza e sicurezza):** tag più vecchio dell'ultima stable rifiutato (workflow con `releases/latest` e `sort -V`, script con i tag locali) salvo `consenti_vecchio`/`--consenti-vecchio`, e tag che deve stare sulla storia di main; `chiudi_altre` solo per tag strettamente minori e anche se già allineato; `_sha_ramo` e `main` convertono KeyError/TypeError e stampano sempre il JSON con l'esito parziale; `main` ricontrollato dopo il push e prima del merge di ripiego, che passa `sha`; push con `--force-with-lease`; PR senza `base.repo` ferma il job; bozza (404 su `releases/tags`) esce pulita con `exit 0`; `^noreply@` senza voce ridondante; job solo se `github.repository == 'gsamuele78/RumblingStone'`; l'ADR scrive come precondizioni da verificare su GitHub che la seconda App non sia installata su gsamuele78 e che l'environment `piano` limiti i rami a main.
- **Questioni aperte:** i file binari non sono controllati e non si leggono EXIF né metadati dei PDF; i conteggi dei commit su storie non imparentate non sono significativi; l'auto-merge può essere bloccato da controlli o approvazioni obbligatorie su EarlRagnar78. Restano fuori, per scelta, la concorrenza `distribuzione` e il filtro `ESCLUSI`/`*license*` del guardiano; il ripiego sul merge dipende ancora dalla parola «clean» nell'errore GraphQL (coperto da test). L'esecuzione sulla v1.1.0 aspetta il merge e il via del coordinatore; il nodo si chiude dopo il primo allineamento con `behind_by` 0.


### MS-0338 · 2026-12-05 · R-138: il primo run su GitHub si ferma su `git rm --cached` e si corregge con --force

- **Data:** 2026-12-05
- **PR:** —
- **ADR:** ADR-0162
- **Nodo:** R-138
- **Temi:** distribuzione allineamento earlragnar78 workflow_dispatch git rm cached primo run
- **Origine:** Jfs ha lanciato a mano il workflow sulla v1.1.0 a secco dopo il merge della #668 (508971fe); il coordinatore ha chiesto l'esito.
- **Testo:** il run ha superato Decisione, token della seconda App e checkout, poi `albero_allineato` è fallito: `git rm -r --cached .github` sull'indice temporaneo letto dal tag diceva che `.github/pull_request_template.md`, `ci.yml` e `piano.yml` avevano contenuto in indice diverso dal file e da HEAD, perché il working tree del runner è main e non il tag. Con `--force` la rimozione riesce; il test nuovo ricrea un checkout di main diverso dal tag e fallisce senza la correzione. `scrive` era false: nessuna scrittura su EarlRagnar78.
- **Verifica:** `python3 -m pytest -q scripts/tests/test_distribuzione_allinea.py` passa (48 test). Il nuovo run a secco su GitHub è ancora da fare.
- **Questioni aperte:** dopo la correzione restano da vedere sul run vero i passi successivi (fetch della destinazione, PR, auto-merge); il nodo R-138 resta aperto fino a `behind_by` 0.
### MS-0339 · 2026-12-05 · R-032: la misura dei plugin ha un `--check` e il criterio della v1.2.0 è vero

- **Data:** 2026-12-05
- **PR:** #670
- **ADR:** ADR-0152 (addendum)
- **Nodo:** R-032
- **Temi:** misura plugin regole check soglia milestone v1.2.0 scelte dichiarate riscontro srd
- **Origine:** audit del 30/11 §5: il criterio `misura-plugin-100` era `dm` con la misura mancante, perché lo script usciva 0 sempre. Richiesta del coordinatore con la soluzione consigliata dalla card di Jfs.
- **Testo:** `misura_plugin_regole.py` ha `--check [--soglia N]`: esce 1 sotto N% (100 di default, conto esatto) e se mancano le fonti in cache. Le percentuali sono a pavimento, non arrotondate. `SCELTE_DICHIARATE` tiene tre voci che non contano come sbagliate ma restano elencate: `ts_buoni` dell'umanoide («Varies (any one)»), «seguire tracce» come talento Track, «utilizzare congegni magici» come alias di Utilizzare Oggetti Magici. Passo non bloccante nel job `riscontro-srd` di `ci.yml`; il criterio di `plans/milestone.json` passa a `comando`.
- **Verifica:** prima su main il «100%» del 3.5 era 790/791 giuste arrotondate, tre voci in elenco, nessun cancello; dopo 791/791 giuste e 217/217 PF1e, `--check` esce 0 con la cache e 1 senza. Nessun dato di plugin è cambiato.
- **Decisioni:** le tre voci sono scelte scritte e non errori, per non alzare la misura toccando i dati; il passo in CI resta in testing come il resto del riscontro SRD.
- **Questioni aperte:** «utilizzare congegni magici» e «utilizzare oggetti magici» sono entrambe in `sistemi/dnd35/dati/abilita.toml` (righe 17 e 24), lasciate così per non toccare `validate_prosa`. Dove il criterio si misura serve la cache: senza `riscontro_srd.py scarica` esce 1. Il passo in `ci.yml` non è l'unico che la prepara: il download nel workflow delle milestone è nell'addendum 2 di ADR-0152 (MS-0342).

### MS-0340 · 2026-12-05 · R-004: il criterio della #595 è soddisfatto e il controllo del corpo delle PR ha il token per `gh`

- **Data:** 2026-12-05
- **PR:** #676
- **ADR:** ADR-0161
- **Nodo:** R-004
- **Temi:** r-004 595 550 criterio visto gh token stato compito esegui
- **Origine:** la #550 non fu mai unita; la #595 («shapely sale a stable») la sostituì ed è su main dal 3/12 (merge 30475565). Decisione del coordinatore del 5/12: il nodo vale 100% (1/1), il Visto non si forza a mano.
- **Testo:** il criterio di R-004 cita la #595 con la misura `gh api repos/gsamuele78/RumblingStone/pulls/595 --jq .merged` ed è spuntato. Il passo «Il corpo porta lo stato del compito» di `piano.yml` lancia `stato_compito.py verifica --esegui`, che esegue i criteri con comando: senza `GH_TOKEN` la chiamata `gh` falliva e la percentuale calcolata era 0% contro il 100% dichiarato. Ora il passo ha `GH_TOKEN: ${{ github.token }}`.
- **Verifica:** in locale `stato_compito.py calcola R-004` dà 100% (1/1); il fallimento in CI sul 9dfd0bd1 era «dichiarata 100%, calcolata 0%».
- **Decisioni:** il Visto di R-004 resta aperto finché R-125, R-126 e R-127 sono aperti (`--visto` rifiuta). R-007 non dipende più da R-004.
- **Questioni aperte:** il Visto di R-004, quando le tre Dip chiudono.

### MS-0341 · 2026-12-05 · R-140: nessun thread resta fermo per sempre, e chi aspetta una PR non si risolve

- **Data:** 2026-12-05
- **PR:** —
- **ADR:** ADR-0161
- **Nodo:** R-140
- **Temi:** sveglia thread fermi riprendi prosegui sbloccato fermo_da letture risolvi censimento
- **Origine:** Jfs, 5/12 19:01: «non ti scordare dei thread lasciati lì ad attendere in eterno che qualcosa li risvegli»; il coordinatore ha chiesto i sei punti del censimento su R-140, con R-070, in una PR.
- **Testo:** la sveglia unisce più istantanee dei thread, legge l'ultimo messaggio dell'agente (`--letture`) e collega ogni thread fermo al suo nodo. Failed e stopped ricevono `riprendi` a qualunque età; chi dichiara lavoro nel blocco «Stato:» o un impegno («continuo a», «ti mando») riceve `prosegui`; chi aspetta una PR che risulta unita riceve `sbloccato`; oltre 24 ore senza via d'uscita arriva `fermo_da` al coordinatore. `risolvi` arriva solo dopo questi controlli: un thread che aspetta una PR non ancora unita resta aperto, e con le letture date un thread senza la sua dà `manca`. Il registro stato-compito scrive anche `sessione_remota` (il cse_ di `CLAUDE_CODE_REMOTE_SESSION_ID`) accanto all'uuid locale, e la sveglia abbina le voci al thread su quel campo o sul suffisso: prima l'uuid non coincideva mai con il cse_ della lista dei thread, e ogni thread che aveva dichiarato lo Stato riceveva lo stesso `stato`.
- **Verifica:** `python3 -m pytest -q scripts/tests/test_sveglia_coordinatore.py` passa e `scripts/tests/test_stato_compito.py` passano (215 test insieme, 92 subtest). Sul giro delle 20:14 la sveglia dava `stato` a 4 thread che lo avevano dichiarato, per l'abbinamento uuid/cse_. Sul giro delle 18:50: main 5 risolvi, 0 riprendi, 0 fermo_da; versione nuova con letture 2 risolvi, 2 prosegui, 2 riprendi, 4 fermo_da.
- **Decisioni:** Jfs, 5/12 19:01; per «Dare una tattica al re» niente risolvi (coordinatore, 19:01).
- **Questioni aperte:** senza `--letture` la sveglia vede solo il registro e può ancora proporre risolvi; `CONTROLLO-PROGRAMMATO.md` va aggiornato dopo il merge. `RE_IMPEGNO` è un'euristica: un falso positivo dà prosegui invece di risolvi, la direzione sicura. `prosegui` e `sbloccato` si ripetono a ogni giro finché la condizione resta, frenati solo dalla quiete di 20 minuti. Le voci scritte prima di questa PR non hanno `sessione_remota`: i falsi `stato` spariscono solo quando ogni thread dichiara di nuovo.

### MS-0342 · 2026-12-05 · R-032: rilievi di Sourcery sulla #670 e sulla #680, corretti dopo il merge

- **Data:** 2026-12-05
- **PR:** #680
- **ADR:** ADR-0152 (addendum)
- **Nodo:** R-032
- **Temi:** misura plugin regole check soglia milestone workflow cache srd scelte dichiarate sourcery
- **Origine:** i rilievi di Sourcery sulla #670 (unita, 93badea8, MS-0339); lo sviluppatore ne ha corretti sei su sette; sulla #680 Sourcery ne ha dati altri cinque: tre corretti, due esaminati e lasciati.
- **Testo:** il workflow `milestone.yml` scarica la cache con `riscontro_srd.py scarica` prima di `milestone_pronte.py`; con la rete assente (uscita 3) avvisa e il criterio resta falso. In `misura_plugin_regole.py`: la chiave di `SCELTE_DICHIARATE` è (tabella, riga, campo); `--soglia` si valida da 0 a 100 (uscita 2); le fonti attese (sei `book-*.db` del PRD, dieci file dell'SRD) si controllano prima di misurare, `--check` esce 1 se ne manca una e i db si aprono in sola lettura; una tabella con campi assenti e nessuna riga coperta vale come non misurata; il limite dei mismatch conta righe distinte. Sulla #680: una riga con un campo dichiarato e uno sbagliato non rientra più fra le giuste; il test del workflow cerca una vera invocazione di `scarica` su una riga non commentata, prima di `milestone_pronte.py --json`; `--check` verifica lo sha256 dei file in cache con `riscontro_srd.verifica` (0,1 s) ed esce 1 se uno è alterato, senza `--check` esce 2 (`scarica` salta i file che esistono, quindi un file alterato non si vedrebbe). Il download della cache non è solo nel job di `ci.yml`: lo fa anche `milestone.yml` (addendum 2 di ADR-0152).
- **Verifica:** misura invariata, 791/791 per il 3.5 e 217/217 per PF1e con la cache; senza cache `--check` esce 1; 55 test passano.
- **Decisioni:** il rilievo 7 era già coperto dagli altri e non ha prodotto codice. Il 5 è accolto in parte: un campo assente su una tabella misurata resta un limite dichiarato e non fa fallire il criterio. Sulla #680 due rilievi non corretti: cache diverse tra download e misura (stessa precedenza, provato con `XDG_CACHE_HOME` su una cartella temporanea) e unità della soglia (righe distinte, come `coperte`).
- **Questioni aperte:** il passo di download in `milestone.yml` non è stato provato su un runner reale; si vede al primo giro del workflow dopo il merge. Resta il doppione «utilizzare congegni magici» e «utilizzare oggetti magici» in `abilita.toml` (MS-0339).

### MS-0343 · 2026-12-05 · R-179: i nomi degli incantesimi rimasti in ARC-08, Salvatore e Abbathor passano al nome ufficiale

- **Data:** 2026-12-05
- **PR:** #681
- **ADR:** ADR-0126
- **Nodo:** R-179
- **Temi:** incantesimi nomi lessico ufficiale arc08 salvatore abbathor giusto-potere grido-superiore domini verificatore residui
- **Origine:** seguito di PR #543 e di MS-0255, che elencava questi nomi in «Solo qui»; scelte di Jfs su card del 29/11.
- **Testo:** Jfs ha risposto sì a tutte e tre le domande. ARC-08: «Sì, ovunque in ARC-08». Salvatore: «Sì, con lo stesso livello». Abbathor: «Invisibilità e visione falsa», poi il 5/12 «Inganno: anti-individuazione, confusione» per il 3° e il 4°. In ARC-08 *Potere della Giustizia* diventa *Giusto Potere* (Righteous Might) in ARC08-01 r.508, 525 e 898, in ARC08-02 r.431, nell'handout ARC08-15 r.274 e nel libretto ARC08-18 r.164 (in minuscolo, come il contesto); *Urlo Superiore* diventa *Grido Superiore* (Shout, Greater) in ARC08-01 r.579 e ARC08-02 r.473. Correzione a MS-0255: il lessico ha «Grido superiore» (`lessico_it_35.tsv`), quindi la frase «che il lessico non ha» era sbagliata. In Salvatore: 0 livello, Ammaliare Animali → Ninna Nanna e Nota Dissonante → Frastornare; 2°, Luogo Silenzioso → Suono Dirompente; 3°, Leggere il Futuro → Chiaroudienza/Chiaroveggenza. Il regolista ha controllato che ognuno stia nella lista del bardo SRD a quel livello. In Abbathor gli slot di dominio (D) cambiano così: 2° allineamento imperscrutabile → invisibilità, 5° visione del vero → visione falsa, che sono gli incantesimi di 2° e 5° del dominio Inganno. Fin qui cambiano solo i nomi. Poi, su indicazione del coordinatore (i dubbi che una fonte SRD chiude si chiudono secondo ADR-0118, con la fonte, e si dichiarano), tre residui di sotto sono chiusi nella stessa PR. Carta di Harbek, ARC08-15 r.274: con *giusto potere* (SRD, Righteous Might: +8 For e +4 Cos di taglia, +4 all'armatura naturale, taglia Grande con −1 a CA e attacchi, RD 5/male, 10 dal 12° livello di incantatore) sulla base della scheda ARC08-02 (For 16, Cos 20, BAB +8, martello +2, CA 22, 12 DV, LI 12) i numeri diventano martello +16 (era +15), danni 2d6+9 (era 2d6+7: mancava il +2 dell'arma), CA 25 (era 23), +24 pf non temporanei (era +12), RD 10/male (era 6/male, valore che la SRD non ha), Combattere +16. *[Corretto il 16/12 da MS-0455: la SRD 3.5, Righteous Might, dà For +4, Cos +2, armatura naturale +2 e RD 3/male che a 12° è 6/male, quindi +14/+9, 2d6+7, CA 23, +12 pf, RD 6/male; i numeri di questa riga usavano +8/+4.]* *Grido superiore* in ARC08-01 r.579 e ARC08-02 r.473 ora dice il tiro salvezza (Tempra CD 20 parziale) e gli effetti SRD (10d6 sonori, stordito 1 round, assordato 4d6 round; il TS dimezza danni e sordità e annulla lo stordimento). Il Collezionista r.30 passa da «urlo superiore» a «grido superiore». Il glossario §6 punto 4 ora rimanda al lessico ufficiale (ADR-0110) invece dell'inglese corsivo.
- **Verifica:** `python3 scripts/verifica_scheda.py Bestiario 0*/ --json`, main 508971fe contro il ramo, 152 schede: non verificabili 343 → 337, `incantesimo.nome` 27 → 21, violazioni 3 → 3 (`numero.incantesimi.cd` 2, `numero.CA.sprovvista` 1, invariate). Il custode del canone non trova sessione giocata, `state.md` o handout consegnato con i vecchi nomi: ARC-08 e Salvatore non sono stati giocati. `coerenza_campagna` sui fatti di ARC-08: 0 contraddizioni.
- **Trovato nel repo:** `08_La Battaglia Di Hammerfist/ARC08-01-GUIDA-DM.md` · `08_La Battaglia Di Hammerfist/ARC08-02-SCHEDE-PERSONAGGI-REGOLAMENTO.md` · `08_La Battaglia Di Hammerfist/ARC08-15-HANDOUTS-GIOCATORE.md` · `08_La Battaglia Di Hammerfist/ARC08-18-LIBRETTO-BATTAGLIA-CAMPALE.md` · `Bestiario/villain/Salvatore/Salvatore.md` · `Bestiario/villain/abbathor-cleric11-cr11.md` · `plans/PIANO-RIPRESA-ORCHESTRATA.md` · `Bestiario/villain/Il_Collezionista_Rakshasa/Il_Collezionista_Rakshasa.md` · `campaign/GLOSSARIO-E-LOCALIZZAZIONE.md`
- **Solo qui:** (1) gli slot di dominio di 3° e 4° di Abbathor, che erano animare morti e veleno, fuori dai domini Inganno e Male, sono chiusi dalla card del 5/12 nel Testo qui sopra. (2), (3) e (4), cioè la RD 6/male di Harbek, il tiro salvezza di *grido superiore*, «urlo superiore» del Collezionista e il glossario §6, sono chiusi nel Testo qui sopra. Per Harbek restano due ipotesi dichiarate del regolista: la CA 25 suppone che armatura e scudo ingranditi tengano lo stesso bonus (la SRD non lo dice), e LI 12 viene dalla scheda, perché la progressione del Sacerdote delle Rune è fonte privata non verificata; con LI 10 la RD sarebbe 5/male e la durata 10 round. Anche (1) è chiuso: sulla card del 5/12 Jfs ha scelto «Inganno: anti-individuazione, confusione», quindi gli slot di dominio di Abbathor diventano *anti-individuazione* al 3° (era *animare morti*) e *confusione* al 4° (era *veleno*), r.41-42; tutti i suoi slot D ora sono del dominio Inganno. (5) I rami `campaign-group-rumblingstone` e `campaign-group-dm-gianfranco` hanno i vecchi nomi nelle copie, da propagare alla prossima sincronizzazione. (6) Restano i file elencati in MS-0255: Tempestas, Zin'thara, Ghaurush e gli altri.

### MS-0344 · 2026-12-05 · R-125: i job di piano.yml hanno già girato su GitHub, e il permesso Actions non serve alla App

- **Data:** 2026-12-05
- **PR:** —
- **ADR:** ADR-0161
- **Nodo:** R-125
- **Temi:** r-125 piano.yml workflow_dispatch lunedi promozioni visto issues disabled permesso actions app r-126
- **Origine:** il token dei thread riceve 403 sul `workflow_dispatch` («Resource not accessible by integration»); decisione del coordinatore del 5/12: le prove già avvenute bastano, niente nodo finto e niente lancio di Jfs.
- **Testo:** `lunedi` e `promozioni` sono verdi con `workflow_dispatch` (corse 46914503997 del 2/12 e 47058910066 del 3/12 07:33Z) e col cron del 4/12 e del 5/12; `visto` è verde a ogni push su main e ha aperto PR vere con la App. La corsa 47054628196 (3/12 07:01Z) fallì nel passo «Riepilogo nella issue» con `Issues has been disabled in this repository (HTTP 410)`: la funzione Issues era spenta nel repository. Nessuna PR di promozione è nata dalla prova (`--promozioni` senza PRONTO, nessun ramo `piano/promozione-*`). La #636, Visto di R-006 in conflitto, è superata dalla #675 che ha scritto lo stesso Visto.
- **Verifica:** `stato_compito.py calcola R-125 --esegui` dà 100% (4/4).
- **Decisioni:** per R-126 il permesso «Allow GitHub Actions to create and approve pull requests» non serve finché le PR le apre la App (autore `rumblingstone-piano[bot]`); resta ripiego se la App si rompe. Nessuna card, perché il piano non la chiede.
- **Questioni aperte:** il valore del permesso non si legge da qui (il proxy nega `actions/permissions/workflow`); la nota va nel nodo R-126 con una PR di quel nodo. Il numero MS si riallinea al merge.

### MS-0345 · 2026-12-05 · R-030: ADR-0126 accettata con i lotti 9-12 come limite scritto, e i quattro nodi dei lotti

- **Data:** 2026-12-05
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-030
- **Temi:** regole adr-0126 lotti motore ibride psionici pf1e aonprd milestone v1.2.0 fatto-adr-stato
- **Origine:** Jfs, 5/12, «perché non si finisce le regole complete e che vuole la ADR-0126, perché è ancora una proposta». Sulla card «Accetto ADR-0126 ora, con i lotti 9-12 dichiarati aperti?» aveva premuto «Spezza», poi ha chiesto di riproporre le soluzioni e ha scelto A: «Vai di A, ma poi completa i lotti che mancano».
- **Testo:** l'ADR-0126 passa da proposta ad accettata (2026-12-05), con un addendum che dichiara aperti i lotti 9-12 e promette i residui (prezzi, mostri dei manuali, dadi degli attacchi naturali, verificatore cieco a razza e ira, derivati e copie in prosa). Nessun ADR nuovo per i lotti 9-12. Il piano prenota i nodi R-175 (lotto 11: motore, variante `rumblingstone`, registro delle ibride), R-176 (lotto 9: psionici, invocazioni, manovre, sottosistemi), R-177 (lotto 10: PF1e completo da aonprd) e R-178 (lotto 12: MCP, documentazione, chiusura), in questo ordine, una PR per lotto con la misura prima e dopo.
- **Verifica:** su main 2cde761e la cartella dei sistemi per la variante, ancora da creare,, `ibride.toml` e il parametro `motore` in `verifica_scheda.py` non esistono; 8 lotti su 12 fatti. `milestone_pronte.py --json`: `fatto-adr-stato` di v1.2.0 diventa vero. `piano_ripresa.py --check` integro.
- **Decisioni:** l'ADR accetta la decisione, non il lavoro finito; i lotti aperti stanno scritti nell'addendum e nel piano, non in un secondo ADR. Stime a occhio: lotto 11 una o due sessioni, lotto 9 due o tre, lotto 10 tre o più, lotto 12 una.
- **Questioni aperte:** il criterio `fatto-guide` di v1.2.0 è di tipo `dm` e non è confermato: serve la conferma di Jfs su card. Il numero MS è stato rinumerato da MS-0336 a MS-0345 al merge, perché MS-0336 è di R-174.
- **Solo qui:** la card ha il tap su «Spezza» (indice 2) e `close_decision` l'ha rifiutata («already_decided»): fa fede il messaggio di Jfs (16:56 UTC).

### MS-0346 · 2026-12-06 · R-138: il tag digitato a mano nel dispatch si normalizza, e un formato sbagliato fa fallire il passo

- **Data:** 2026-12-06
- **PR:** —
- **ADR:** ADR-0162
- **Nodo:** R-138
- **Temi:** r-138 distribuzione-allinea dispatch tag maiuscola decisione exit verde
- **Origine:** il run a secco di Jfs delle 21:25Z del 5/12 (47571137610) è uscito verde senza provare nulla: il campo `tag` conteneva «V1.1.0», il passo Decisione lo scartava per la V maiuscola, scriveva «niente da distribuire» ed usciva 0, e Token, checkout e Allinea sono saltati.
- **Testo:** nel ramo `workflow_dispatch` il tag perde gli spazi e passa in minuscolo; se non combacia con `^v[0-9]+\.[0-9]+\.[0-9]+$` il passo scrive `::error::` ed esce 1. Il ramo `workflow_run` non cambia (il tag viene da `releases/latest`).
- **Verifica:** 51 test passano; i nuovi eseguono con bash le righe del workflow (tag normalizzati, sei formati sbagliati escono 1 con `::error::`) e il test diventa rosso senza la normalizzazione; il YAML si legge. Sourcery aveva chiesto di non fermarsi a cercare stringhe nel sorgente.
- **Decisioni:** per l'input a mano un errore è meglio di un verde vuoto; le uscite pulite per bozza, prerelease e tag vecchio restano.
- **Questioni aperte:** la correzione della #673 (`--force`) non è ancora stata vista girare su GitHub: serve il rilancio a secco di Jfs con `v1.1.0`. Il numero MS si riallinea al merge.

### MS-0347 · 2026-12-06 · R-152: la CI di una PR si legge dall'ultimo run di ogni check

- **Data:** 2026-12-06
- **PR:** —
- **ADR:** ADR-0166
- **Nodo:** R-152
- **Temi:** r-152 rami_git sveglia controllo-programmato check-runs ultimo-run ci rollup giro dirty mergeable-state skipped
- **Origine:** il coordinatore, 6/12 00:51 UTC: il giro delle 00:48 ha dato rossa la #687 leggendo i run vecchi (00:24:57 e 00:25:29) di «Registro, README e nodo della PR», mentre il run sulla stessa testa 4a5d1be3 era verde dalle 00:26:36.
- **Testo:** `scripts/rami_git.py` (prima solo in `/mnt/project-files/consumi/`) entra nel repo; `ultimi_per_nome` tiene per ogni coppia app e nome il run più recente per `started_at`, e `ci` decide su quelli. La copia in `/mnt` e lo script dei PR del giro sono già corretti allo stesso modo.
- **Verifica:** `python3 -m pytest -q scripts/tests/test_rami_git.py` passa (12 test; lo script di prima ne fallisce 3). Sulle 15 PR aperte alle 01:00 del 6/12, 12 hanno run doppi sulla testa (la #687 33 run per 21 check); nessun esito cambia in quel momento.
- **Decisioni:** si segue il riepilogo di GitHub sulla PR, che conta l'ultimo run per check; la chiave include l'app perché due app possono avere un check con lo stesso nome. Seguito delle 01:32 (coordinatore): una PR `dirty` non riceve mai il via (`mergeable_state` letto da `pulls/N`) e una CI di soli check `skipped` o `neutral` vale `SALTATI`, non verde; prima la sveglia proponeva il via alla #559, dirty.
- **Seguito dei rilievi di Sourcery (02:42):** corretti quattro difetti, ciascuno con il suo test: un rilancio in coda senza `started_at` vince sui run finiti; elenchi di PR e check letti con `--paginate --slurp` (oltre 100 voci); la distanza si misura da `main` anche per una PR su un altro ramo; la sveglia accetta `{"rami": []}`. Non corretti, con il motivo: gli stati legacy dei commit (il repo usa solo check run di Actions); il via solo su `clean` (le PR `behind` si allineano al via, `blocked` qui è CI in corso); il cambio di testa durante il giro (la fotografia è un consiglio, il merge rilegge la testa); `--repo` esposto via MCP (il server è in sola lettura e usa le credenziali di chi lo lancia); `riavvia` su una PR dirty (il thread deve comunque unire main).
- **Questioni aperte:** un rilancio che salta il job dopo un rosso conta come verde, come su GitHub.
### MS-0348 · 2026-12-05 · R-167: i prompt media in un albero per arco, con un indice generato

- **Data:** 2026-12-05
- **PR:** —
- **ADR:** ADR-0172, ADR-0015
- **Nodo:** R-167
- **Temi:** prompt media ai-media-prompts gemini omni lyria video musica indice albero archi registro esterni
- **Origine:** richiesta di Jfs del 5/12 (prompt per immagini, video e suoni in un albero ricercabile e collegato agli archi, pronti per Gemini, con la mappa delle lacune); scelta di Jfs su card del 5/12: ARC06 ha due clip, l'introduzione senza la caduta di Hella e il riepilogo con la caduta, da mostrare dopo la serata.
- **Testo:** la cartella piatta (un indice e undici file) diventa `archi/ARCnn-<slug>/` più `personaggi/`, con `LEGGIMI.md` come guida e `INDICE.md` generato da `scripts/indice_prompt.py`. Tre file restano dove sono e stanno in `registro-esterni.json`, perché `comfyui_batch.py`, `extract_scene_prompts.py` e i loro test li leggono dal loro percorso; il Drappo di Tarsilia non rimanda alla campagna. Nel vecchio indice si è tolto il consiglio «in the style of Alan Lee» e «Frazetta lighting». Resta ADR-0015 §5 e restano i riferimenti di stile alle opere nei file esistenti (MS-0312). Direzione futura scritta nel nodo e non implementata: lettore audio e video in `dm.py`, mpv in locale, pagina web sulla rete locale per i giocatori (consigliata) o bot Telegram o Discord; WhatsApp scartato.
- **Trovato nel repo:** `campaign/ai-media-prompts/` · `scripts/indice_prompt.py` · `scripts/tests/test_indice_prompt.py` · `scripts/tools.manifest.json` · `plans/adr/ADR-0172-i-prompt-media-hanno-un-albero-e-un-indice.md`
- **Verifica:** prima, su main 0a10f40f: 11 video tutti da 15-30 secondi contro i 3-10 di Omni, 0 note di musica con tempo, durata e «no vocals», ARC07 con 5 immagini mentre l'indice vecchio ne diceva 6. Dopo: `indice_prompt.py --check` esce 0 (24 file), `verifica_rimandi.py --check` 0 (649 file, 1811 rimandi, 0 violazioni), `tools_manifest` 172 conformi, debito di `documentazione_allineata.py` entro il tetto 106.
- **Decisioni:** il registro invece di spostare i file letti dagli script; il front matter invece di un database; canale testing per lo strumento (promozione a stable dopo 14 giorni e 10 esecuzioni su main, con l'ok del DM).
- **Questioni aperte:** nessun prompt di video o musica è stato eseguito su Gemini o sui motori aperti, quindi nessuno è `provato`. `07_…/homebrew/ARC07-BOOKLET-FASCICOLO-1-P1-P2.hb.md` r.32 cita ancora il vecchio percorso `08_ARC07…`: è un file generato, si rigenera.
### MS-0349 · 2026-12-05 · R-170: le citazioni rientrate sotto un elenco non stampano più il segno `>`

- **Data:** 2026-12-05
- **PR:** #663
- **ADR:** —
- **Nodo:** R-170
- **Temi:** booklet typst citazione blockquote elenco enumerazione md_to_typ pdf
- **Origine:** la ricerca R-169 (PR #658) ha trovato di passaggio 38 righe con il `>` di citazione stampato letterale nei PDF dell'arco 07 del 3/12 (SERATA p. 12, VOLUME pp. 37, 38 e 264). Il coordinatore ha aperto il nodo il 5/12.
- **Testo:** `md_to_typ` riconosceva la citazione solo a inizio riga. Quelle rientrate sotto una voce d'elenco (`  > …`) venivano assorbite dalla voce o dal paragrafo, e il segno restava nel testo. Ora il ramo blockquote e la regex `_BLOCCO` le riconoscono anche rientrate. Dopo un riquadro la voce numerata porta il numero del sorgente: in Typst un blocco a colonna 0 chiude l'enumerazione, e la voce successiva ripartirebbe da 1.
- **Trovato nel repo:** `scripts/export_booklet_typst.py` · `scripts/tests/test_citazioni_rientrate.py` · `08_La Battaglia Di Hammerfist/ERRATA-ARC08-DESCRIZIONE-EPICA.md` (caso reale della numerazione, fuori dai manifest)
- **Verifica:** sul sorgente Typst dei 23 manifest (`--all`), vecchio contro nuovo: segni `>` stampati da 77 a 0; cambiano tre booklet (ARC07 SERATA-RESURREZIONE da 5 a 0, SESSIONE-TERROS da 29 a 0, VOLUME-ARCO da 43 a 0). PDF ricompilati con typst: 0 segni, pagine invariate (VOLUME 293, SERATA 182, TERROS 66), in `/mnt/project-files/r170-citazioni-2026-12-05/`. Il verificatore (`review:bug-hunter`) ha contato 221 righe rientrate con `>` nel corpus: l'uscita cambia in 16 file, 3 dei quali nei manifest, e sono tutte citazioni vere. I 7 test nuovi passano; la numerazione dopo il riquadro l'ha trovata il verificatore, non il primo giro di test.
- **Decisioni:** si corregge nel motore (`md_to_typ`) e non nei sorgenti markdown, perché il rientro sotto una voce d'elenco è markdown valido e lo scrivono gli autori; nessuna modifica al tema.
- **Questioni aperte:** divergenza nota da CommonMark: una riga rientrata di quattro o più spazi dentro un paragrafo semplice ora diventa riquadro, mentre CommonMark la tratta come continuazione; nessun caso in un file da stampare. `PG/Artefatti/Ring of Chaotic Illumination.md` (fuori dai manifest) era sbagliato prima e resta sbagliato in modo diverso. Rilievi di Sourcery al via (6/12): la numerazione si estende a ogni blocco che non è una voce (anche un paragrafo o un punto elenco in mezzo fanno ripartire l'elenco di Typst), con un test in più e il testo citato verificato nei test; sui sorgenti cambiano 130 righe in 42 file, tutte voci numerate dopo un blocco che ora portano il numero giusto, e i tre PDF di ARC07 restano a 293, 182 e 66 pagine con 0 segni. Restano come limite dichiarato il rientro di quattro spazi (5 righe nel repo, tutte read-aloud sotto elenchi annidati) e la prosa di continuazione dopo il riquadro, che esce come paragrafo fuori dalla voce.


### MS-0350 · 2026-12-06 · R-138: la v1.1.0 è su EarlRagnar78 e il criterio si chiude, il Visto aspetta R-127

- **Data:** 2026-12-06
- **PR:** #690
- **ADR:** ADR-0162
- **Nodo:** R-138
- **Temi:** r-138 distribuzione-allinea earlragnar78 allineamento visto run-vero
- **Origine:** Jfs ha confermato sul sito le due verifiche (seconda App solo su EarlRagnar78, environment `piano` limitato a main) e ha chiesto la release su EarlRagnar78. Il rilancio a secco con `v1.1.0` (47610536518) era verde e aveva misurato 1342 commit nostri, 15 loro, 2262 file diversi.
- **Testo:** il run vero 47611221533 (lanciato da Jfs, perché l'integrazione del thread non può avviare workflow: 403) ha creato `archivio/pre-allineamento` su 59ff922, scritto `allineamento/v1.1.0` (8acca953), aperto la PR 38 su EarlRagnar78/Rumblingstone con auto-merge, e la PR è entrata alle 05:08 UTC come 370e7774. Su gsamuele78 niente scritto.
- **Verifica:** l'albero del main di EarlRagnar78 (591541d5) è uguale a quello del ramo; rispetto al tag v1.1.0 differiscono 10 file, tutti in `.github/`, che per ADR-0162 lassù restano suoi. Con il token dell'App `behind_by` non si è potuto leggere dal thread (l'API di EarlRagnar78 non è raggiungibile), la prova è sull'albero.
- **Decisioni:** il criterio si segna fatto con questa prova. Il Visto non si scrive: `--visto` esce «in attesa di R-127», e lo scrive il job quando R-127 si chiude.
- **Questioni aperte:** il ramo automatico `workflow_run` non è mai girato su una release vera; perché parta da solo servono la variabile `DISTRIB_ABILITATA` uguale a «true» e l'environment `piano` senza approvatore richiesto (Jfs li controlla sul sito: l'API lo vieta al thread). La prova sarà la prima release stable dopo la v1.1.0.

### MS-0351 · 2026-12-06 · R-138: il job crea tag e Release lassù dopo l'unione

- **Data:** 2026-12-06
- **PR:** #698
- **ADR:** ADR-0162
- **Nodo:** R-138
- **Temi:** r-138 distribuzione-allinea earlragnar78 tag release
- **Origine:** il run vero della v1.1.0 ha unito la PR 38 su EarlRagnar78 ma lassù mancavano tag e Release, e il coordinatore ha chiesto se fosse voluto.
- **Testo:** il run vero della v1.1.0 ha unito la PR 38 (370e7774) ma su EarlRagnar78 mancavano tag e Release, che Jfs si aspettava. L'ADR-0162 non li prevedeva: era un buco. `pubblica` in `scripts/distribuzione_allinea.py` crea il tag leggero sul `main` di destinazione e la Release (testo copiato da quella di gsamuele78) solo se l'albero di `main` è quello voluto per il tag; attende l'auto-merge fino a 600 s; tag e Release esistenti non si toccano; un rilancio completa. Trovato nel repo: `scripts/distribuzione_allinea.py` · `scripts/tests/test_distribuzione_allinea.py` · `plans/adr/ADR-0162-la-distribuzione-su-earlragnar78-e-un-allineamento-automatico-a-ogni-stable.md` (addendum 6/12)
- **Verifica:** `python3 -m pytest scripts/tests/test_distribuzione_allinea.py -q` 54 passati, di cui 3 nuovi su `pubblica` (crea solo lassù, non tagga un main non allineato, non tocca ciò che c'è).
- **Decisioni:** tag sul commit di squash lassù, non sullo SHA di gsamuele78 (storie non imparentate); nessun permesso nuovo all'App.
- **Questioni aperte:** il rilancio a mano sulla v1.1.0 (dry_run false, lo lancia Jfs, io non posso: 403) deve creare tag e Release; fino ad allora il criterio nuovo di R-138 resta aperto. La #697 prese lo stesso numero: si riallinea al via.

### MS-0352 · 2026-12-06 · R-182: il rilascio non si tagga con i fatti del README sbagliati

- **Data:** 2026-12-06
- **PR:** —
- **ADR:** ADR-0176, ADR-0173, ADR-0153
- **Nodo:** R-182
- **Temi:** r-182 readme fatti diagrammi skill rilascio revisione-documentazione cancello validate_docs
- **Origine:** Jfs, 6/12 05:31: «il README è ancora vecchio e non c'era un trigger». La 1.1.0 (tag `cedbb979`, 5/12) è uscita con «Pathfinder 1e per due moduli», «164 ADR», «ventinove diagrammi», un solo modulo autonomo su quattro e senza `10-stand-alone/`, `converters/` e `asset-esterni/`; R-174 (#669) l'ha corretto dopo il tag.
- **Testo:** `fatti_nel_readme()` in `scripts/validate_docs.py`, opzione `--readme-fatti`, confronta con il disco diagrammi (blocchi mermaid di `ARCHITETTURA.md`, dichiarati da README e `docs/INDEX.md`) e skill (cartelle di `skills/` con `SKILL.md`, dichiarate dal README), in cifre o lettere da 1 a 99. Gira nel controllo predefinito e in `--sorgenti`, quindi in `ci.yml` e nella verifica di `release.yml`. `docs/how-to/RILASCIO.md` ha il passo «revisione della documentazione» prima del tag; il README passa da 168 a 169 ADR per la 0176.
- **Trovato nel repo:** `scripts/validate_docs.py` · `scripts/tests/test_validate_docs.py` · `scripts/tools.manifest.json` · `docs/how-to/RILASCIO.md` · `scripts/README-automation.md` · `plans/adr/ADR-0176-la-release-non-si-tagga-con-i-fatti-del-readme-sbagliati.md`
- **Verifica:** prima, sul README del tag v1.1.0 messo in una radice finta, `--readme-fatti` dà 1 problema («dice 29 diagrammi, il disco ne ha 30», riga 83); dopo, su `main`, 0 (30 diagrammi, 18 skill). `--readme-adr` dava 168 contro 169 ADR appena scritta la 0176 e torna a 0 con il README corretto.
- **Decisioni:** nessuno strumento nuovo (una norma, un rilevatore: il controllo sta in `validate_docs.py` accanto a `--readme-adr`); docs-as-code per ciò che si conta, lista di controllo di rilascio per il resto. R-080 resta aperto: il passo c'è, ma la misura prima/dopo di R-081 no.
- **Questioni aperte:** il controllo non legge frasi né descrizioni (tabella delle cartelle, moduli autonomi, roadmap, blocco del piano): restano un passo umano nella guida. ADR-0176 è in stato proposta, attende il sì di Jfs. Numero MS e della riga di CHANGELOG da riverificare al merge se un'altra PR ha preso lo stesso.

### MS-0353 · 2026-12-06 · R-140, passo (b): i criteri dei nodi che non li avevano

- **Data:** 2026-12-06
- **PR:** #700
- **ADR:** ADR-0161
- **Nodo:** R-140
- **Temi:** r-140 criteri stato-compito percentuale nodi-senza-criteri r-148 r-054 r-155 r-157 r-158 r-171 sveglia thread-fermi
- **Origine:** il coordinatore, 6/12 05:42, con le parole di Jfs del 5/12 19:00 e del 6/12 05:39: ogni thread va collegato a un nodo, e ogni nodo senza «Criteri:» li riceve dal thread che lo tiene o, se nessuno lo tiene, da chi tiene R-140. Il coordinatore alle 05:45: i criteri di R-147 sono già nella #696; quelli di R-148 li scrive questo passo, dal piano e dalla #601.
- **Testo:** sotto dieci nodi entra il blocco «Criteri:», con un comando per riga che `stato_compito.py --esegui` lancia. Le caselle segnate sono quelle il cui comando passa oggi su main; le vuote dicono che cosa manca. R-148: chiusura di R-054, Corona allo stadio 3, Aegis Fang allo stadio 1 e 14° livello scritti in DEF-4, volumi validi. La #601 non tocca DEF-4, quindi non è fra i criteri di R-148.
- **Verifica:** `python3 scripts/stato_compito.py calcola R-nnn --esegui` sugli undici nodi: R-036, R-049, R-050, R-156, R-157 al 100%; R-151 al 75%, perché `memoria_coda.py` controlla tutta la cartella e cade su un altro file; R-155, R-158, R-171 al 67%; R-148 al 20%; R-054 allo 0%. `piano_ripresa.py --diff-nodo` contro main: «la PR tocca solo R-140», perché i blocchi dei criteri non entrano nel contenuto confrontato.
- **Decisioni:** la casella di R-050 è segnata perché la #519 è chiusa (senza merge) dal 3/12, ma lo stato `[!]` del nodo resta: lo cambia il thread che lo tiene o il Visto al merge. I criteri «promosso a stable» di R-158 e R-171 leggono la riga del nodo, non il testo dei criteri, che li avrebbe fatti passare da soli (trovato alla prima prova).
- **Questioni aperte:** R-054 si misura su una voce di coda in `/mnt/project-files/memoria-storica-coda/`, che in CI non c'è: lì il criterio resta vuoto finché qualcuno non lo segna a mano. R-157 non ha un criterio sulla misura dei giorni saltati, perché `piano_corse.py --misura` esce 0 anche quando ne trova. R-151 aspetta la risposta del suo thread.

### MS-0354 · 2026-12-06 · R-138: preparata la PR di rilascio 1.1.1 (non unita, nessun tag)

- **Data:** 2026-12-06
- **PR:** —
- **ADR:** ADR-0100, ADR-0176
- **Nodo:** R-138
- **Temi:** rilascio 1.1.1 patch changelog version revisione-documentazione r-080 r-138
- **Origine:** richiesta di Jfs del 2026-12-06 di preparare la 1.1.1 dopo #699 (R-182), senza unirla né creare il tag.
- **Testo:** `CHANGELOG.md` ha `## [1.1.1] - 2026-12-06` con i due cambi di «Non rilasciato» sotto `### Corretto`; «Non rilasciato» resta in cima vuota. `scripts/dmcore/__init__.py` passa da 1.1.0 a 1.1.1. Il numero di commit dopo v1.1.0 è 47 (`git rev-list --count v1.1.0..origin/main`, il tag c'è); la voce non riesamina i 47 commit uno per uno.
- **Trovato nel repo:** `CHANGELOG.md` · `scripts/dmcore/__init__.py` · `plans/CHANGELOG.md` · `plans/PIANO-RIPRESA-ORCHESTRATA.md` (R-138, `Stato` aggiornato con `stato_compito.py dichiara --esegui`, 80%)
- **Verifica:** `validate_docs.py` (default, `--sorgenti`, `--readme-adr`, `--readme-fatti`) verdi: 169 ADR, 30 diagrammi, 18 skill. `documentazione_allineata.py --debito --check` verde, debito entro il tetto 106. `dm.py --version` dice 1.1.1; i test di versione e CHANGELOG passano (91 passati, 1 saltato). Per la misura prima/dopo di R-080 si riprende quella di MS-0352: sul README del tag v1.1.0 `--readme-fatti` dava 1 lacuna, su main 0. Non è stata rifatta in questa PR.
- **Decisioni:** nodo R-138 e non un nodo nuovo, perché il rilascio stable è il punto che il nodo descrive. Nessun tag: lo crea il merge (ADR-0100).
- **Questioni aperte:** la PR non è ancora unita; il clone risulta shallow, il conteggio 47 viene da una storia che contiene il tag v1.1.0. ADR-0176 resta in stato proposta, in attesa del sì di Jfs. Il passo «revisione della documentazione» legge i numeri, non le frasi: le frasi restano un controllo a mano.

### MS-0355 · 2026-12-06 · R-140: i thread senza nodo si dichiarano a ogni giro, e due giri di fila sono un errore

- **Data:** 2026-12-06
- **PR:** #702
- **ADR:** ADR-0166
- **Nodo:** R-140
- **Temi:** r-140 sveglia thread senza-nodo coda check-nodi giri proposta-nodo somiglianza
- **Origine:** il coordinatore, giro delle 05:53 del 6/12: tra i thread non risolti 16 non avevano nodo, e nessun controllo li distingueva da quelli che il piano non conosce ancora.
- **Testo:** in `scripts/sveglia_coordinatore.py` `file_di_coda` restituisce `{slug: {file, nodi}}` e la voce di coda del thread è l'ultima fonte del nodo (`FONTE_CODA`), dopo il campo Thread, la riga «Nodo:» e il titolo della PR. Vale il file che porta il nome del thread o una riga «Origine:» che comincia con `thread «Titolo»`, senza distinzione di maiuscole e con un titolo per riga; il file con il nome esatto vince sempre. L'esito e la riga `giro` scritta con `--scrivi-giro` hanno l'elenco `senza_nodo`, con il nodo più somigliante per parole (coseno, soglia `soglia_proposta_nodo` 0,45) oppure «proporre un nodo nuovo». Nuovo `--check-nodi FILE_GIRI`: esce 1 se lo stesso thread è senza nodo negli ultimi due giri che hanno il campo. Una `ora` vuota o illeggibile è rifiutata nella validazione delle righe.
- **Trovato nel repo:** `scripts/sveglia_coordinatore.py` · `scripts/tests/test_sveglia_coordinatore.py` · `scripts/tools.manifest.json` · `docs/reference/RIFERIMENTO-PIANO-DI-RIPRESA.md` · `plans/PIANO-RIPRESA-ORCHESTRATA.md`
- **Verifica:** `python3 -m pytest -q scripts/tests/test_sveglia_coordinatore.py` passa (225 test). Sul giro delle 05:53 del 6/12: 16 thread senza nodo dichiarati, 2 con un nodo suggerito (R-015, R-051) e 14 da proporre come nodi nuovi. `--check-nodi` sul registro reale esce 0, perché nessuna riga dei giri ha ancora il campo.
- **Decisioni:** la sveglia suggerisce e non scrive nel piano: collegare un thread a un nodo, o aprirne uno, resta una PR sul piano. La soglia 0,45 è tarata sul giro di oggi e non su una storia. Il controllo morde dal secondo giro scritto con la versione nuova; fino ad allora esce 0.
- **Questioni aperte:** il passo `--check-nodi $C/giri.jsonl` va aggiunto a `CONTROLLO-PROGRAMMATO.md` dopo la sveglia (testo preparato, non scritto). I 14 nodi nuovi da proporre aspettano la scelta di Jfs su quali thread meritano un nodo. La misura delle 05:30 (13 senza nodo, 4 proposte) è di prima della verifica: tre collegamenti venivano da righe Origine che citavano un altro thread, e la correzione li toglie; quella delle 05:53 (16, 2 proposte) è la versione unita, e il piano le riporta tutte e due.
### MS-0356 · 2026-12-06 · R-010: il canale di ogni pacchetto Python sta nel registro, e un cancello lo confronta col piano

- **Data:** 2026-12-06
- **PR:** —
- **ADR:** ADR-0099
- **Nodo:** R-010
- **Temi:** piattaforma canali registro binari requirements p1 pdfimpose pre-commit
- **Origine:** il coordinatore, 6/12: far partire subito la parte di R-010 che non dipende dalla card di R-126.
- **Testo:** `binari.CANALI` dà a ognuno dei 24 pacchetti di `requirements*.txt` canale, data (dove un documento la porta) e nota; `python3 scripts/binari.py --canali` stampa la tabella. `scripts/tests/test_canali.py` boccia un pacchetto senza voce, una voce orfana, uno stable senza versione né pavimento, una discordanza con le tabelle di §2 e un passo bloccante di `ci.yml` che nomina un pacchetto non stable.
- **Trovato nel repo:** il passo «typst e pdfimpose» di `validate` (bloccante) lancia `python -m pdfimpose --version`, ma la pipeline del libretto è testing in §2: il coordinatore (6/12) ha proposto e Jfs ha confermato sulla card (6/12, 07:57 UTC) di promuovere pdfimpose a stable con la regola di ADR-0099: fissato `==2.10.0`, passo bloccante dal 2026-11-19, 190 run conclusi su `main` da allora (189 verdi, l'unico rosso nel job dei termini SRD, misurati via API il 6/12; la prima stesura riportava 100 e 99, un limite di lista), `--version` è tutto ciò che la CI esercita. Nel registro è già stable, ma l'ok del DM è ancora pendente su card. `pre-commit` è in `requirements-dev.txt` ma §2 dice «non si adotta». Mancavano in §2 markdown-it-py, typst, pdfimpose e il modello di spaCy: aggiunti.
- **Verifica:** `python3 -m pytest -q scripts/tests/test_canali.py scripts/tests/test_binari.py scripts/tests/test_i_test_girano_in_ci.py` passa; `ruff check scripts` pulito.
- **Decisioni:** il registro sta in `binari.py` (ADR-0081: una dichiarazione sola), niente file nuovo; «fissata» vale `==` o `>=` come in §2 («pavimento»). Le date di ingresso nel canale si scrivono solo dove un documento le porta, per le altre `—`.
- **Questioni aperte:** restano di P1 i binari di `OPZIONALI` e `converters/*/requirements.txt` (torch, pydantic-settings), senza canale nel registro; R-010 è al 67% (2/3 criteri). L'ok del DM che ADR-0099 chiede per la promozione di pdfimpose c'è: Jfs ha scelto «pdfimpose a stable» sulla card il 6/12 alle 07:57 UTC. Il cancello vede solo i nomi scritti nel comando di un passo, non ciò che un passo installa con `-r`. In CI il libretto imposto non è esercitato oltre `--version`; la prova dell'imposizione è `test_dm_volume.py`.

### MS-0357 · 2026-12-06 · R-138: la 1.1.1 portava 4 indirizzi di prova che il guardiano legge come personali, e la 1.1.2 li toglie

- **Data:** 2026-12-06
- **PR:** —
- **ADR:** ADR-0100, ADR-0162
- **Nodo:** R-138
- **Temi:** distribuzione guardiano dati-personali email test rilascio 1.1.2 example.invalid
- **Origine:** scelta di Jfs sulla card «Test puliti e 1.1.2», portata dal coordinatore.
- **Testo:** il guardiano di `distribuzione_allinea.py` (`controllo_dati_personali`) cerca indirizzi nell'albero del tag e non esenta `@example.*`, `noreply@` e quelli di `plans/distribuzione-email-ammesse.txt`. Sul tag v1.1.1 ne trovava 4, tutti in `scripts/tests/test_distribuzione_allinea.py` e nell'esempio dell'ADR-0162 (due di `@gmail.com`, due di `@anthropic.com`). Ora i test li costruiscono a runtime (`MARIO_ROSSI`, `MARIO`, `CLAUDE`, `NO_REPLY_X`, con un `@` che unisce le due metà) e l'ADR non ne scrive nessuno per intero. CHANGELOG ha `## [1.1.2] - 2026-12-06`, `__version__` è 1.1.2.
- **Decisioni:** la card diceva `@example.invalid` (RFC 2606), ma il guardiano lo esenta per regola (`@example\.`): i test che provano che un indirizzo nominativo viene fermato non avrebbero più provato nulla. Per questo i test usano la costruzione a runtime; `@example.invalid` resta valido dove serve solo un esempio. Nessun indirizzo è stato aggiunto alla lista degli ammessi.
- **Verifica:** `pytest scripts/tests/test_distribuzione_allinea.py` 54 passati; `git grep` dei 4 indirizzi su questo albero non trova nulla; il guardiano, lanciato sul working tree, non trova indirizzi non ammessi.
- **Questioni aperte:** la distribuzione automatica (`workflow_run`) resta non provata su una release vera finché non esce la 1.1.2; `DISTRIB_ABILITATA` e l'environment `piano` non si vedono da qui. Il tag v1.1.1 su gsamuele78 resta con i 4 indirizzi nell'albero.


### MS-0358 · 2026-12-06 · R-138: la CI lancia il cancello degli indirizzi sull'albero committato, prima del tag

- **Data:** 2026-12-06
- **PR:** —
- **ADR:** ADR-0162
- **Nodo:** R-138
- **Temi:** distribuzione guardiano dati-personali email CI HEAD
- **Origine:** coordinatore, dopo l'unione della #707 e la prima distribuzione automatica riuscita (v1.1.2, run 47717368241).
- **Testo:** `controllo_dati_personali` accetta `HEAD` oltre al nome di un tag, e `TestCancelloEmailSuMain` lo lancia sull'albero committato: un indirizzo nuovo non rivisto fa fallire la PR e non la release. È la parte comune delle bozze #705 e #706 che la #707 non conteneva.
- **Decisioni:** niente lista degli ammessi e niente `ind()` (scelte scartate con «Test puliti e 1.1.2»). Alla fine le #705 e #706 si chiudono con rimando a questa PR e alla #707.
- **Verifica:** 55 test di `test_distribuzione_allinea.py` passati; su un albero di prova con un indirizzo il cancello su `HEAD` ne segnala 1, su questo albero 0.
- **Questioni aperte:** il test salta se non è un clone git; il cancello vede solo indirizzi e-mail.


### MS-0359 · 2026-12-05 · R-007 lotto A: la catena composta a strati e il cancello che legge il diff

- **Data:** 2026-12-05
- **PR:** —
- **ADR:** ADR-0175
- **Nodo:** R-007
- **Temi:** agenti catene instradamento richieste miste lotto-a catena_agenti
- **Origine:** Jfs, 5/12: perché comporre la catena degli agenti per richieste miste non era mai andato avanti.
- **Testo:** il lotto era fermo dal 30/11: aspettava la #551 (unita il 30/11) e i Visti di R-004, R-005 (#605) e R-006 (#613, #623), già soddisfatti nel codice; R-004 è sostituito dalla #595 (merge 30475565) e il suo Visto attende R-125, R-126, R-127, quindi è tolto dalle Dip di R-007. `catena_agenti.py` ha `segnali` e `componi` a strati, il master prima della prosa; il suggerimento non cambia. D4: `percorsi_del_diff` e `dal_diff` avvisano degli agenti che il diff chiede e la sessione non ha chiamato; i percorsi sono quelli veri (`NN_*/ARCnn-DEF`, `/Mappe/`) e MEMORIA.md, generata (ADR-0087), non è un segnale. `catena_attesa` è nei sei casi della W49. Il numero è provvisorio: si rinumera al via, dopo #673 e #670.
- **Verifica:** set d'oro invariato, 4 su 22 giusti e macro-F1 358/2145; `catena_agenti.py --misura`: 2 esatte su 6, Jaccard medio 0,62; 109 test passano.
- **Questioni aperte:** le due guide in /mnt hanno la tabella dei segnali dal 5/12 (fatto); il criterio sul merge si chiude con la #677. Le regole sono parole e prefissi, con falsi positivi non misurati su messaggi veri.


### MS-0360 · 2026-12-09 · R-140, passo e: la sveglia chiude un'azione con la prova dell'effetto e avvia i nodi pronti

- **Data:** 2026-12-09
- **PR:** —
- **ADR:** ADR-0178, ADR-0166
- **Nodo:** R-140
- **Temi:** sveglia coordinatore prove avvia visto collega milestone giri idempotenza non_provata aspetta_jfs
- **Origine:** Jfs, 9/12: thread e PR senza nodo vanno sistemati in modo coerente, e l'avanzata delle milestone si aggiorna man mano che le PR si fanno e i thread si chiudono.
- **Testo:** la sveglia ha le azioni `avvia` (nodi pronti, con il limite di thread working e l'interruttore `avvio`), `visto` (nodi con la PR già su main) e `collega` (thread e PR senza nodo: esistente, nuovo, superato), più `non_provata` per l'azione segnata eseguita che non ha lasciato effetto. `--eseguite` vuole `CHIAVE=PROVA` (`msg:`, `stato:`, `pr:`, `nodo:`, `visto:`, `salto:`) e rifiuta una chiave senza prova; il giro dopo `verifica_prove` cerca l'effetto. La coda dei merge salta le PR che aspettano Jfs. Il registro dei giri ha i campi facoltativi `sospese`, `non_provate`, `avanzamento`, e le righe `eseguite` hanno `prove`. `--misura FILE` e `--milestone FILE` sono nuovi; i nodi hanno il campo `Milestone`.
- **Decisioni:** lo standard di fatto è l'idempotenza con verifica dell'effetto, come nei controller di riconciliazione; la dichiarazione dell'esecutore non conta. Scartate: deduplicare per chiave senza guardare l'effetto, far eseguire le azioni alla sveglia (contro ADR-0166), una macchina a stati per azione, e la coda dei merge che aspetta la PR di Jfs. L'avvio resta spento finché `avvio` non è acceso a mano.
- **Verifica:** misura prima sul registro reale `/mnt/project-files/consumi/giri.jsonl`, 248 giri dal 4 al 9/12: 1.082 azioni `risolvi` trovate con la stessa chiave fino a 143 volte; il 96% delle azioni trovate è ripetuta dal giro prima (97 su 107 il 4/12, 668 su 697 il 6/12, 331 su 345 il 9/12); 0 segnate con prova; 0 nodi avviati; 264 thread senza nodo per giro il 9/12. Il «dopo» si misura con `python3 scripts/sveglia_coordinatore.py --misura /mnt/project-files/consumi/giri.jsonl`.
- **Questioni aperte:** il «dopo» manca finché non ci sono giri con prove. Il criterio nuovo di R-140 («la sveglia avvia i nodi pronti e non accetta un'azione senza prova») resta non spuntato, e così «ogni thread aperto ha un nodo». I `Milestone:` dei nodi vanno scritti nel piano: finché non ci sono, l'avanzamento per milestone è vuoto.

### MS-0361 · 2026-12-09 · R-184: ogni nodo del piano dichiara la sua milestone, e la milestone si calcola dai nodi

- **Data:** 2026-12-09
- **PR:** —
- **ADR:** ADR-0177, ADR-0152, ADR-0161
- **Nodo:** R-184
- **Temi:** milestone piano nodi criterio-piano avanzamento prontezza Milestone continuo da-collocare
- **Origine:** card di Jfs del 9/12 nel thread «Legare le milestone al piano master» (opzione D della proposta), portata dal coordinatore.
- **Testo:** il piano master e le milestone avevano due elenchi che non si parlavano: 150 nodi, nessuno con un campo milestone, nessun criterio di `milestone.json` che citasse un nodo, e contatori GitHub che davano 100% su v1.2.0 e v1.4.0 non pronte. Ora ogni nodo ha `Milestone:` (versione, `continuo` o `da-collocare`), `milestone.json` ha il criterio `piano` `nodi-fatti` per v1.2.0..v1.5.0, `piano_ripresa.py --check` boccia il campo mancante, il valore fuori registro e la campagna su un rilascio, e `--milestone [--json] [--stati FILE]` stampa avanzamento e prontezza separati più le eccezioni. L'ADR-0177 è accettata, ADR-0152 ha l'addendum, il campo è nel §1 del piano, in RIFERIMENTO-PIANO-DI-RIPRESA e in RILASCIO.
- **Decisioni:** opzione D (campo sul nodo, criterio derivato) contro lo stato di prima, l'assegnazione di PR e issue, un campo di GitHub Projects sincronizzato dal piano e la generazione di `milestone.json` dal piano. Ondata H in v1.5.0; A e B in v1.5.0; C, F ed E (campagna) `continuo`; G e I `continuo`, che è la consigliata e la card non ha risposta; ondata D e lotti di regole per titolo, le regole in v1.2.0. Le PR non si assegnano alle milestone: il legame PR→nodo resta «Nodo:» e «Chiude:». Il criterio non è su v1.1.0, rilasciata.
- **Verifica:** 151 nodi tutti col campo: 113 `continuo`, 2 su v1.1.0, 7 su v1.2.0, 1 su v1.3.0, 1 su v1.4.0, 27 su v1.5.0. `--milestone --stati`: avanzamento 0/2, 0/7, 0/1, 0/1, 6/27 (22,2%); criteri veri 13/13, 6/12, 5/14, 3/11, 3/15. Criteri falsi su v1.2.0..v1.5.0 da 2, 5, 4, 8 a 3, 6, 5, 9 (ognuno guadagna `nodi-fatti`). `piano_ripresa.py --check` esce 0; `--milestone --stati --check` esce 1 per due eccezioni.
- **Questioni aperte:** la card su G e I `continuo` non ha risposta (se cambia, una riga per nodo). R-031 e R-036 restano aperti su v1.1.0, già rilasciata: vanno spostati alla milestone dopo o chiusi, finché `--milestone --check` esce 1. Fuori da questo lavoro: il cruscotto del README con le percentuali per milestone (R-105) e la lettura di `--milestone` nel giro della sveglia (thread «Far avanzare il piano in automatico»); `--colloca` di R-139 non propone ancora la milestone ai nodi nuovi. La mappa nodo→milestone è un'ipotesi su lavoro che cambierà: si rivede dopo tre rilasci.
### MS-0362 · 2026-12-09 · R-187: il cancello del push ritrova la storia dal registro quando la trascrizione manca

- **Data:** 2026-12-09
- **PR:** —
- **ADR:** ADR-0146
- **Nodo:** R-187
- **Temi:** cancello push trascrizione registro uso-agenti deroga riavvio sessione fallire chiuso
- **Origine:** il thread delle regole v1.2.0 trovò che `storia_sessione` leggeva solo `transcript_path`: dopo un riavvio il file manca, `except OSError` dava insiemi vuoti e il push era bloccato sempre, anche con catena rifatta e deroga registrata; il coordinatore (9/12 16:39) lo chiese come PR piccola e separata, perché bloccava la #728.
- **Testo:** `storia_sessione(trascrizione, sessione)` scrive nel registro l'evento `storia` ogni volta che legge la trascrizione e, se non la legge, ricostruisce agenti e deroghe dal registro per `session_id`; `--deroga` registra anche la sessione.
- **Decisioni:** il registro come seconda fonte, perché c'era già e il cancello lo usa per la catena. Scartato: aprire il cancello quando la trascrizione manca (un hook che passa da solo non è un cancello); si fallisce chiusi se mancano trascrizione e registro.
- **Verifica:** 11 test nuovi in `TestTrascrizioneAssente`, 9 falliscono su main; 115 passati con `test_catena_agenti.py`; `instradamento_agenti.py --check` invariato (giusti 4/22, macro-F1 358/2145).
- **Questioni aperte:** il registro è locale al container: su un'altra macchina senza registro né trascrizione il cancello blocca e serve una deroga nuova. La #729 ha provvisoriamente MS-0360 e va rinumerata.

### MS-0363 · 2026-12-09 · R-140, quarto seguito: la sveglia non propone numeri di nodo già presi

- **Data:** 2026-12-09
- **PR:** #737
- **ADR:** ADR-0178, ADR-0166
- **Nodo:** R-140
- **Temi:** sveglia collega numeri nodo presi rami_git copia piano corpo-pr
- **Origine:** coordinatore, 9/12 17:37: la sveglia proponeva per `collega` numeri di nodo nuovi già usati; correzione nel sorgente del repo, non nella copia in /mnt.
- **Testo:** due cause. La copia del piano in `/mnt/project-files/consumi/repo/` era ferma (arrivava a R-182, main a R-184), e `azioni_collega` contava i numeri del piano e dei titoli ma non quelli dichiarati nei corpi delle PR aperte con la riga «Nodo: R-nnn». `rami_git.py` legge ora quella riga (campo `nodi`, solo la riga da sola) e con `--copia DIR` ricopia piano master e memoria storica del checkout; la sveglia unisce `nodi` alle PR in `prs_con_git`, esclude i numeri presi e non propone un nodo a una PR che lo dichiara nel corpo. Una verifica indipendente ha trovato un difetto della prima versione: il thread che aveva già aperto la PR col numero proposto (nel titolo o in «Nodo:») si vedeva proporre il successivo, R-208 diventava R-209. Ora quel numero resta suo (`prenotati`) finché la PR non è unita. `RE_NODO` ha la forma dell'hook (`^[ \t]*Nodo:[ \t]*(R-\d+)[ \t]*\r?$`): accetta riga indentata e CRLF, non scavalca l'a capo. `_nodi_del_corpo` normalizza `nodi` a lista di stringhe, gli id della PR si filtrano una sola volta (`ids_della_pr`) e 10**9 è scartato dai numeri presi.
- **Decisioni:** la correzione sta nel sorgente; la copia in /mnt si reinstalla con `--installa` dopo il merge, altrimenti `--check-copia` la segna come divergente. Le PR chiuse o unite non contano: il loro nodo, se c'è, è già nel piano. Scartato leggere il piano da GitHub a ogni giro: la copia dal checkout basta e non costa chiamate. `--copia` copia il checkout così com'è, senza fetch, e scrive su stderr ramo e commit da cui copia: il giro lo lancia da un main aggiornato.
- **Verifica:** il test `test_collega_non_propone_un_numero_preso_da_una_pr_aperta` sul codice di prima dava `{c2: R-208, 41: R-209}`, dopo `{c2: R-210}`. `test_collega_tiene_il_numero_che_il_thread_ha_gia_prenotato` sul commit di prima dava `{c2: R-209}`, ora R-208; `test_collega_conta_il_numero_del_corpo_anche_se_e_il_piu_alto` vuole R-231 con il corpo a R-230, e prova che il corpo da solo riserva. `test_rami_git.py` prova la riga «Nodo:» (anche indentata e CRLF) e `--copia`; 274 test passano su sveglia e rami_git, ruff è pulito.
- **Questioni aperte:** il giro di CONTROLLO-PROGRAMMATO.md deve passare `--copia /mnt/project-files/consumi/repo` a `rami_git.py` dopo il merge, e la copia della sveglia va reinstallata. Un numero preso da un ramo senza PR non si vede. La riga «Nodo:» ha oggi quattro regex (`piano_ripresa.py:1031`, `stato_compito.py:89`, `sveglia_coordinatore.py:1169`, `rami_git.py`): candidato a un rilevatore unico, fuori da questa PR. Il numero di questa voce è provvisorio: si rinumera al via, dopo la #732.

### MS-0364 · 2026-12-09 · R-183: gli .sh con i finti si provano con bats-core

- **Data:** 2026-12-09
- **PR:** #719
- **ADR:** ADR-0171 (addendum)
- **Nodo:** R-183 (la PR dichiara «Nodo: R-161», perché cambia anche il testo e un criterio di R-161 che puntavano al test tolto)
- **Temi:** bats bats-core sh finti copertura_ci livello-T ci testing npm cricchetto
- **Origine:** Jfs 5/12 e coordinatore 9/12: le prove degli script shell passano allo standard di fatto, bats-core, invece di un test Python che lancia bash.
- **Testo:** `scripts/tests/bats/sh_con_finti.bats` e `aiuto.bash` sostituiscono il test Python `test_sh_con_finti`. L'elenco `plans/copertura-ci-sh-provati.json` resta l'unica fonte e porta anche `senza_finti`, il cricchetto. Il job `copertura-script` installa bats-core 1.13.0 con npm in `$RUNNER_TEMP`. `copertura_ci.py` dà T se l'elenco nomina lo script e la prova bats esiste.
- **Verifica:** prima 3 test e 39 sotto-prove in 12,5 s, 126 righe; dopo 41 prove in 13,4-14,2 s, 106 righe. `copertura_ci.py --check` esce 0 con gli stessi conteggi. La prova morde: un comando inesistente in uno script e un `senza_finti` tolto la fanno fallire.
- **Decisioni:** bats-core con `run` e controlli di `[`, senza bats-support né bats-assert; installazione con npm fuori dall'albero (la regola del repo nega la lettura di `node_modules` dentro l'albero); prove registrate con `bats_test_function`, una per script.
- **Questioni aperte:** nessun guadagno di tempo. La prova non gira più nel giro pytest bloccante ma solo nel job in testing, finché R-161 non è promosso (dal 2026-12-19). In locale servono bats e `jq`.
- **Solo qui:** `bats_test_function` richiede bats 1.8 o più; l'elenco si legge alla registrazione, quindi un JSON rotto fa fallire l'intero file.

### MS-0365 · 2026-12-09 · R-176: i punti potere dei psionici e le invocazioni del Warlock si giudicano; Sethrax passa a 39 per Jfs

- **Data:** 2026-12-09
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-176
- **Temi:** psionici punti-potere psion wilder psychic-warrior verifica_scheda lotto-9 sethrax psionic-talent warlock swordsage invocazioni eldritch-blast artemis dndtools
- **Origine:** coordinatore, prima fetta del lotto 9 di ADR-0126 (nodo R-176).
- **Testo:** `estrai_psionici.py` scrive `sistemi/dnd35/dati/psionici.toml` dall'SRD psionico in cache: punti potere al giorno, poteri conosciuti e livello massimo di Psion, Wilder e Psychic Warrior (20 livelli, riscontrati a mano) e i punti in più della caratteristica chiave, ridotti a `(punteggio // 2 - 5) * livello // 2`, minimo 0, riscontrata riga per riga (lo script si ferma se non torna). La capacità `creature.psionici` entra nel catalogo (pf1e `non_supportato`, perché la magia psichica di Occult Adventures è un altro sistema: R-177). La regola `numero.psionici.punti` giudica punti scritti = tabella + punti in più, senza tolleranza, uno per classe e livello. Non verificabili: prestigi che manifestano nel file, due classi psioniche, talento, razza o oggetto che danno punti in più (Psionic Talent, Elan, Duergar, Half-giant, Maenad, Skin of the Psion), livello o caratteristica illeggibili. Non si leggono i numeri «era:», i punti tra parentesi, le righe di tesoro, le note «>» e le creature senza classe psionica.
- **Decisioni:** i punti in più di un talento, una razza o un oggetto non si indovinano: la scheda va fra i non verificabili. Nessuna scheda è stata corretta, perché le schede non si toccano senza card. Numero MS: MS-0363 è riservata alla PR #724 di R-175, ancora aperta e assente da questo ramo; questa voce prende comunque MS-0363, per non collidere quando la #724 sarà unita.
- **Verifica:** `verifica_scheda.py Bestiario 0*/ --json`, 152 schede, main 13a494e8: violazioni 3 → 3, non verificabili 337 → 338, nessuna violazione psionica nuova. Zarim (Psion 4, 25 = 17 + 8) torna giusta. Il bug-hunter ha confermato i dati e trovato sei problemi della regola (grafia Elocator e prestigi di Complete Psionic, «PP» fuori contesto, scritture italiane, caratteristica di un'altra creatura, nota che cambia il livello, bonus di talento, razza o oggetto), corretti con nove test: 19 in `scripts/tests/test_psionici.py`. `tools_manifest --check` e `sistemi --check` verdi.
- **Questioni aperte:** per Jfs, Sethrax (Psion 5, 37 punti = 25 + 12 da Int 20, con Psionic Talent che per l'SRD dà 2 punti in più): il 37 comprende già il talento o sono 39? Il lotto 9 non è chiuso: invocazioni, manovre, incarnum, truenaming, patto e magia delle ombre (fuori SRD, due fonti per dato), e il giudizio dei poteri conosciuti e del livello massimo. Il criterio del nodo (`misura_plugin_regole.py --check`) non è stato spuntato. Risolta il 9/12 sulla card di Jfs: corretto a 39 (25 + 12 + 2 da Psionic Talent) in Sethrax.md e nella copia del Torneo (P2B); la regola lo tratta ancora come non verificabile.
- **Seconda fetta (Warlock e Swordsage):** `estrai_invocazioni.py` scrive `sistemi/dnd35/dati/invocazioni.toml`; la capacità `creature.invocazioni` è nel catalogo (pf1e `non_supportato`) e la regola `numero.invocazioni.warlock` giudica dadi di eldritch blast e invocazioni conosciute al livello scritto, senza tolleranza. Warlock: due fonti concordi (srd.dndtools.org e realmshelps.net; i dadi anche con la formula di PCGen (livello + 1) / 4, BahamutDragon/pcgen@d353e9b). Swordsage: una fonte sola (dndtools; PCGen ha solo prosa che riscontra le stanze), quindi ogni «Swordsage N» è un non verificabile dichiarato (`numero.invocazioni.swordsage`), mai giudicato. Fra i non verificabili anche più livelli di Warlock nel file, Extra Invocation e le classi di prestigio che cambiano dadi o conto. srd.dndtools.org, prima segnalato bloccato, risponde 200. 28 test in `scripts/tests/test_invocazioni.py`.
- **Misura della seconda fetta:** Misura su `Bestiario 0*/` (152 schede): violazioni 3 → 9 (le 6 nuove sono di Artemis, nei master di ARC07), non verificabili 338 → 377 (39 sono del Warlock e dello Swordsage); su `Bestiario` solo, il cancello in CI: 0 violazioni, 223 non verificabili, nessuna voce nuova. Master `07_…` e `09_…`: 6 violazioni nuove, tutte di Artemis (Warlock 13: 7d6 contro 6d6; 7 invocazioni contro 8), su 5 righe di 4 file e un booklet generato. Corrette dopo la card di Jfs (9/12): eldritch blast a 6d6 e dono a 5d6 in ARC07, ARC08 e nei booklet rigenerati; resta la sola riga delle invocazioni (7 contro 8), in attesa di una scelta di Jfs, e restano da portare dal ramo di gruppo state.md e state.yaml. Il cancello in CI guarda solo `Bestiario`.
- **Inventario:** `COPERTURA-DNDTOOLS-2026-12-09.md` confronta per nome il sito con i dati: classi base 67 su 68 (manca Ninja), prestigio 281 su 282 (manca Lord of Tides), incantesimi 1.415 su 1.591 (176 mancanti, 9 pagine di manuali danno 404), invocazioni, manovre, truename, patto e ombra a zero. Misura per nome, non per cifra; gli script stanno in `/tmp`.
- **Conti di PianoFuoco (Artemis):** per scelta di Jfs Artemis passa a 6d6 di Eldritch Blast (5d6 dopo il dono). `PortaleForgia-P3-PianoFuoco-PARTE1.md` e `PARTE2.md` hanno turni simulati con 8d6 e a cascata i PF dei bersagli: il regolista ha trovato che ricalcolarli cambia gli esiti (bersagli che non muoiono), quindi restano come sono, con una nota in testa; il rifacimento è una scelta di Jfs; il regolista conferma 12d6 per il Frigid Blast. `estrai_invocazioni.py` non usa più regex sull'HTML (CodeQL), con lo stesso output.
- **Questioni aperte (seconda fetta):** la card di Jfs per Artemis (Warlock 13) prima di toccare i master; poi i lotti A-D della copertura (incantesimi mancanti, nomi di invocazioni, manovre e poteri, talenti per manuale, Ninja e Lord of Tides). Il criterio del nodo R-176 resta non spuntato: mancano manovre e poteri per nome, truename, patto, ombra, incarnum.


### MS-0366 · 2026-12-09 · R-177: prezzi PF1e di tutti i libri e armi oltre il Core, misurati sul PRD

- **Data:** 2026-12-09
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-177
- **Temi:** pf1e prezzi armi aonprd PRD misura-plugin
- **Origine:** thread «Completare le regole PF1e per la v1.2.0», avviato dal coordinatore in parallelo a R-176 (dipendenza tolta dal piano).
- **Testo:** aonprd.com risponde (200) e il suo testo è quello di PSRD-Data@76ea4784 già in cache, quindi la fonte resta il PRD fissato (sha256 in `fonti.toml`). Prima di questo lotto talenti, incantesimi e classi di tutti i libri erano già nel plugin (misura per nome su apg, acg, arg, cr, uc, um, ma, ucampaign: 0 mancanti, tranne 7 incantesimi mitici di `ma`, fuori per scelta); mancavano i prezzi e le armi oltre il Core. Ora: `prezzi.toml` con 2.544 prezzi (item_details di 17 libri più le tabelle Market Price del Core per le varianti che la voce riassume in «varies»: pearl of power, ioun stone, figurine, bag of holding), `[prezzi_prd.comuni]`, `[prezzi_prd.potenziamento]`, `[prezzi_prd.capacita]`; `armi_manuali.toml` con 198 armi. I dati stanno sotto la chiave `prezzi_prd` di `creature.costruzione` e non sotto `oggetti` come nel 3.5: la fusione dei file è per chiave di primo livello e `oggetti` sovrascriverebbe `oggetti.png` (Tabella 14-9 e Codex, test_ricchezza lo ha visto).
- **Decisioni:** (1) il prezzo che il PRD dà in forma non fissa («varies», intervalli, «+N bonus» fuori dalle capacità) non si inventa: `[prezzi_prd.senza_prezzo]` (514 nomi). (2) Se due libri danno prezzi diversi vince il primo di `LIBRI` (Core per primo) e il resto è in `[prezzi_prd.conflitti]` (25 nomi; 21 sono le bacchette e i bastoni di APG contro Ultimate Equipment, uno è il periapt of health, 7.500 nell'oggetto e 7.400 nella tabella del Core). (3) Le armi del Core restano quelle dell'SRD 3.5 (72 su 72, già riscontrate); `armi_manuali` non entra in `creature.armi`, quindi `verifica_scheda` non la legge. (4) Nessuna nuova capacità nel catalogo: i due file si fondono in `creature.costruzione`. (5) Dopo la verifica a freddo del regolista: i prezzi di lotto («1 gp/20», 19 voci) si dividono per la quantità e conservano `lotto`; quelli per unità («1 gp/50 ft.», «5 sp/per lb.», 36 voci) conservano `unita`; «for a pair» (3 voci) segna `coppia`; «7 GP/20 gp» e un «(N)» su un oggetto non munizione vanno in `senza_prezzo`; le entità HTML dei nomi si decodificano; il dado «1d6+6» delle armi tecnologiche si legge. (6) Conflitti dove «vince il primo libro» è un ordine e non una regola, da decidere con Jfs se serve: i 17 bastoni di APG contro Ultimate Equipment (UE è circa il doppio), astrolabe (APG 100, UE 1.000), alchemist's kit (APG 25, UE 40, oggetti diversi con lo stesso nome), ambrosia (ARG contro Mythic Adventures), wushu dart (UC 1 gp per 5, UE 1 sp per dardo), periapt of health (7.500 nell'oggetto, 7.400 nella tabella).
- **Verifica:** `misura_plugin_regole.py --check` esce 0: PF1e da 217/217 a 1.063/1.063 coperte e 1.058/1.058 giuste (5 armi con dado «Special» non verificabili); DnD35 791/791 invariato. Tre valori mutati a mano (un prezzo, un'arma, un dado) fanno scendere la misura a 1.055/1.058 e uscire 1. `verifica_scheda.py Bestiario --json` su main e su questo ramo: stesso JSON (133 schede, 0 violazioni, 222 non verificabili). Il parser della misura cadeva su `colspan="9""` di book-ue: ora prende la prima cifra.
- **Questioni aperte:** `verifica_scheda` non giudica ancora la ricchezza di una scheda PF1e (`png.per_livello` manca: la Tabella 14-9 ha due colonne, PNG base e PNG con classi da PG) né legge le armi dei manuali; mancano per PF1e RI/RD, velocità, linguaggi e modificatori di livello delle razze (i quattro file del 3.5 `difese`, `movimento`, `linguaggi`, `mdl`), che il PRD non dà in una tabella sola. Sono da portare nel lotto 11 o in R-178, con una card sulla forma.

### MS-0367 · 2026-12-09 · R-212: il Ninja entra nelle classi dei manuali, la sitemap di dndtools non lo elenca

- **Data:** 2026-12-09
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-212
- **Temi:** ninja classi-manuali sitemap dndtools estrai_classi complete-adventurer fuori-sitemap
- **Origine:** coordinatore, richiesta di Jfs del 9/12 («la classe base Ninja … in un'altra PR»).
- **Testo:** la misura di copertura del 9/12 ha trovato 67 classi base su 68: mancava il Ninja. La causa non è un dato perso: `estrai_classi.py scarica` legge la sitemap di srd.dndtools.org, e la sitemap non elenca `baseCad/ninja.html`, che l'indice delle classi collega e che risponde 200. Ora `FUORI_SITEMAP` aggiunge la pagina e `classi_manuali.toml` ha la voce (d6, BAB 3/4, Riflessi, 6 punti, 20 livelli); le altre 658 voci sono identiche. Il Ninja ha una sola fonte (PCGen non lo ha), quindi resta fuori dalla regola «due fonti» di ADR-0126 D-D e si dichiara tale.
- **Decisioni:** una pagina fuori sitemap si aggiunge a mano e con il motivo; non si scandisce l'indice a tappeto, perché l'indice ha anche collegamenti rotti (il Lord of Tides, R-213).
- **Aperte:** la tabella dei livelli e i privilegi del Ninja non sono nei dati (solo numeri di classe). Il numero MS è provvisorio: si rinumera al via.

### MS-0368 · 2026-12-09 · R-213: il Lord of Tides entra nelle classi dei manuali, l'indice di dndtools ha un collegamento rotto

- **Data:** 2026-12-09
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-213
- **Temi:** lord-of-tides classi-manuali dndtools estrai_classi sandstorm collegamento-rotto fuori-sitemap
- **Origine:** coordinatore, richiesta di Jfs del 9/12 («la classe di prestigio Lord of Tides … un'altra PR»).
- **Testo:** il Lord of Tides mancava (281 classi di prestigio su 282) perché né la sitemap né il collegamento dell'indice portano alla pagina: l'indice punta a `prestigeSand/lordofTides.html` (404), la pagina vera è `lordOfTides.html` (200, trovata cambiando la maiuscola). Ora `FUORI_SITEMAP` la elenca e `classi_manuali.toml` ha la voce (d8, BAB 3/4, Tempra e Volontà, 4 punti, 10 livelli); le altre 659 voci sono identiche.
- **Decisioni:** solo i numeri di classe, come per tutte le classi dei manuali (ADR-0124 §8). I requisiti di ingresso stanno nella pagina (Sopravvivenza 8, Scorpion's Resolve, incantesimi divini di 2° grado) ma `prestigio.toml` viene da PCGen, che non ha la classe: non si leggono dalla pagina in questa PR.
- **Aperte:** requisiti di ingresso, tabella dei livelli, privilegi. Altri collegamenti rotti dell'indice non sono stati cercati. Il numero MS è provvisorio: si rinumera al via.

### MS-0369 · 2026-12-09 · R-214: 152 incantesimi che PCGen non ha entrano dai dati di dndtools, e il conto di 176 non si riproduce

- **Data:** 2026-12-09
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-214
- **Temi:** incantesimi liste dndtools pcgen scuole estrai_liste_dndtools una-fonte copertura
- **Origine:** coordinatore, richiesta di Jfs del 9/12 («176 incantesimi … un'altra PR»).
- **Testo:** la misura di copertura per nome ne trovava 176 sul sito e non nei dati. Letta ogni pagina per intero e tenute solo le voci con scuola e livello, ne escono 152; il conto di 176 non si riproduce (lo script di allora non era salvato). Dal sommario di ogni pagina i nomi non noti sono 165; i 21 che non diventano voce sono 4 titoli di gruppo, 10 varianti d'ordine («Greater Dragon Ally» per «Dragon Ally, Greater»), 3 refusi del sommario, 2 residui di lettura e 2 incantesimi veri senza voce nella pagina (Dance of Blades, NecroAffliction); l'elenco è nel corpo della PR #744. `estrai_liste_dndtools.py` legge 24 pagine, salta `AllCore` (l'SRD, già nei dati) e scrive per ogni incantesimo nuovo nome, scuola e livello. `verifica_scheda` li legge come `liste_manuali` e `genera_creatura` ne prende la scuola.
- **Decisioni:** una sola fonte, dichiarata (PCGen non li ha, manca il riscontro di ADR-0126 D-D). Le classi e i domini che i dati non nominavano restano come chiavi proprie (`sanctified`, e i domini Blackwater, Seafolk, Sky, Oneiromancy, Corrupt in `domini_dndtools`). Non si ripete ciò che i dati hanno già.
- **Aperte:** nove pagine di manuali (`spellsca`, `cadv`, `cc`, `cdiv`, `cmage`, `cscou`, `cwar`, `fc1`, `fc2`) rispondono 404 e i loro incantesimi non sono misurati; «Celestial Aspect» ha il livello «Sanctified» senza numero e resta senza livello; il numero MS è provvisorio.

### MS-0370 · 2026-12-09 · R-176, seguito: Artemis prende Arcane Mastery e lascia Improved Initiative

- **Data:** 2026-12-09
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-176
- **Temi:** artemis warlock talenti arcane-mastery resistenza-incantesimi
- **Origine:** card di Jfs sui talenti di Artemis, 9/12 20:47 UTC.
- **Testo:** Jfs ha confermato che Artemis ha Arcane Mastery (prende 10 sulle prove di livello dell'incantatore). Al 13° un umano ha 6 talenti: scelta di Jfs, Improved Initiative via, Arcane Mastery dentro. Con prendere 10 la prova è 23: passa sempre contro RI 21 e 22 di Skullcrusher, non contro RI 24 o più.
- **Decisioni:** talenti di P1 r.253: Ability Focus (Eldritch Blast), Point Blank Shot, Precise Shot, Quicken Spell-Like Ability (Eldritch Blast), Extra Invocation, Arcane Mastery.
- **Verifica:** `verifica_scheda.py "07_il Portale Della Forgia Eterna" --json`: 5 schede, 0 violazioni, 102 non verificabili.

### MS-0371 · 2026-12-09 · R-215: il danno delle armi del Core si giudica anche nei moduli PF1e

- **Data:** 2026-12-09
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-215
- **Temi:** pf1e danno verifica_scheda addestramento-armi drappo
- **Origine:** thread «Completare le regole PF1e per la v1.2.0», seguito di R-177 (MS-0366).
- **Testo:** `danno()` saltava ogni scheda non 3.5. Tolto il guard, i moduli PF1e danno tre rilievi, giudicati dal regolista sul PRD: il tridente del Giardino (1d8+9) è giusto, il verificatore non contava l'Addestramento nelle armi (+1 al danno); il pugno del Drappo (1d3 senza For) e il critico ×3 della lancia lunga mancavano davvero. Il +5 e il +3 della lancia tornano: Arma Focalizzata e Forza a due mani.
- **Decisioni:** (1) l'Addestramento nelle armi vale «forse» perché il gruppo non si lega all'arma: nessun falso rosso, nessuna omissione detta giusta. (2) Le fonti PF1e stanno sotto `sorgenti_aggiunte`, non sotto `sorgenti`: `S.dati` fonde per chiave e la cancellerebbe. (3) Le due righe del Drappo sono corrette su card di Jfs (9/12).
- **Verifica:** Giardino e Drappo 0 violazioni; 5 test nuovi; 149 test dei moduli toccati verdi.
- **Questioni aperte:** ricchezza PF1e (Tabella 14-9), le 198 armi dei manuali, e lo scudo +2 con la lancia lunga a due mani del Miliziano (dubbio di regola non giudicato).

### MS-0372 · 2026-12-09 · R-175: la scheda dichiara un motore, e un talento o un incantesimo di un altro sistema è una violazione

- **Data:** 2026-12-09
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-175
- **Temi:** verifica_scheda motore rumblingstone ibride srd35 dnd35 pf1e motore.fuori
- **Origine:** scelta di Jfs del 5/12 («completa i lotti che mancano»), lotto 11 del programma di ADR-0126.
- **Testo:** `scripts/motore_scheda.py` e `verifica_scheda.py --motore srd35|dnd35|pf1e|rumblingstone`. Con un motore vincolato, un talento o un incantesimo di un altro sistema è `motore.fuori`. La variante accetta ciò che sta in uno dei tre sistemi e sceglie il sistema per elemento intero; un elemento che il sistema della scheda non ha è ibrido e passa solo se sta in `sistemi/rumblingstone/ibride.toml`, altrimenti è `ibrida.non_dichiarata`. L'uscita JSON `motore.scelte` dà il sistema che decide ogni elemento; il file della scheda non cambia.
- **Decisioni:** la variante sceglie nell'ordine SRD, 3.5, PF1e perché la forza di un talento non si calcola, e l'ordine è quello dell'ADR. Il registro non è un plugin (niente `sistema.toml`) ed è vuoto: le voci le accetta il DM. Il server MCP non ha codice nuovo, perché legge il manifest. Il registro cerca col nome inglese canonico, non con quello italiano.
- **Verifica:** `verifica_scheda.py Bestiario 0*/ --json`, 152 schede, main 13a494e8: senza flag prima e dopo identico (3 violazioni, 337 non verificabili). Con `--motore`: 1145 elementi giudicati, 40 sconosciuti; srd35 30 `motore.fuori` in 23 schede, dnd35 0, pf1e 41 in 33 schede, rumblingstone 0. 19 test nuovi passano; `test_mcp_server`, `test_capacita_verifica_scheda`, `test_sistemi` e `tools_manifest.py --check` verdi. La verifica indipendente ha trovato un bug (nomi italiani non riconosciuti), corretto con test.
- **Questioni aperte:** coperti solo talenti e incantesimi per livello; classi, oggetti e capacità speciali no, perché nei dati non hanno il sistema d'origine. `fatti()` legge la prima riga «Talenti» del file, quindi un file con più schede (PREGEN) ne copre una. Gli elementi di cui nessuna fonte dice il sistema restano `sconosciuti`. Il passo della CI non è un cancello. Restano aperti i lotti 9, 10 e 12; il DM deve ancora accettare le prime voci del registro delle ibride.

### MS-0373 · 2026-12-10 · R-216: la ricchezza di una scheda PF1e si giudica con la Tabella 14-9 e i prezzi del PRD

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-216
- **Temi:** pf1e ricchezza tabella-14-9 prezzi verifica_scheda adapter
- **Origine:** thread «Completare le regole PF1e per la v1.2.0», seguito di R-177 (MS-0366) e R-215; richiesta di Jfs del 9/12 di prendere dal sito i dati che mancano ai controlli.
- **Testo:** `_ricchezza_di_una_scheda` usciva per il PF1e perché `oggetti.png` non ha `per_livello` (la Tabella 14-9 ha due colonne). Ora un adapter (`_oggetti_pf1e`) porta il PF1e nella forma dei dati 3.5: la colonna è «PNG base» se tutte le classi sono da PNG (adept, aristocrat, commoner, expert, warrior), altrimenti «eroico»; i prezzi vengono da `prezzi_prd` (R-177). Nomi e tabelle delle armi e delle armature del Core restano quelli dell'SRD 3.5, uguali nel PRD.
- **Decisioni:** (1) la somma è un minimo: scudi, materiali, pergamene e archi compositi non entrano nel conto PF1e, perché il PRD non li prezza in una tabella sola; meglio un falso verde che un falso rosso. (2) Il modificatore di livello vale 0 solo per le sette razze del Core; le altre restano non verificabili. (3) Nel dubbio sulla colonna vale la più alta.
- **Verifica:** 5 test nuovi (`test_ricchezza_pf1e.py`) e quelli del 3.5 verdi; Giardino e Drappo PF1e 0 violazioni e gli stessi non verificabili di prima; nessuna scheda PF1e del repo ha una statistica sola, quindi il Bestiario e i moduli non cambiano.
- **Questioni aperte:** prezzi di scudi, mithral, adamantio e pergamene PF1e; RI/RD, velocità, linguaggi e modificatori di livello delle altre razze PF1e; le 198 armi dei manuali (nodo seguente).

### MS-0374 · 2026-12-09 · R-082: audit del README contro gli standard e regola delle fonti lette

- **Data:** 2026-12-09
- **PR:** —
- **ADR:** ADR-0179, ADR-0123
- **Nodo:** R-082
- **Temi:** readme documentazione standard diataxis community-health fonti
- **Origine:** Jfs, 2026-12-09 15:10 UTC: il README segue lo standard dei progetti grandi o va riorganizzato, e ogni decisione su uno standard ha nella documentazione le fonti verificate. Il coordinatore aveva dato R-085; il nodo giusto è R-082.
- **Testo:** nuovo `docs/audit/AUDIT-README-STANDARD.md` (fonti lette con indirizzo e data, misure, proposta in tre passi) e ADR-0179 (indirizzo, data di lettura e riga ricavata in ogni scelta su uno standard). README: «170 ADR» al posto di 169, per il cancello `readme-adr`. Nessun taglio di testo. Poi, per scelta di Jfs su card (2026-12-09), `CONTRIBUTING.md` con la sezione «Contribuire» spostata dal README (329 → 313 righe) e `SECURITY.md` breve; il «Report a vulnerability» di GitHub non è verificato come attivo. Badge del README da 12 a 4 (CI, Release, Ultimo rilascio, licenza del testo): Jfs, 2026-12-09, tieni quelli che si aggiornano da soli.
- **Verifica:** README 329 righe, 17.923 byte, 12 badge; Kubernetes 100 righe e 1 badge, Rust 79 e 0, Home Assistant 33 e 2, FastAPI 534 e 6. Nel repo mancano CONTRIBUTING, SECURITY, SUPPORT, CODE_OF_CONDUCT, CITATION.cff e i modelli di issue. 78 link relativi, 0 rotti. `validate_prosa --documenti` sui due file e `validate_docs` verdi.
- **Decisioni:** due card a Jfs (file di comunità; taglio del README a circa 150 righe), Jfs ha scelto «solo questi due» file e il taglio in due passi. R-082 non si chiude: dipende da R-081 (`misura_documentazione.py` assente).
- **Questioni aperte:** la sonda dei file di comunità non vede i predefiniti d'organizzazione; non letta la lista «community standards» di GitHub; ADR-0123 cita Canonical, Cloudflare e NumPy senza data di lettura.

### MS-0375 · 2026-12-09 · R-081: un comando misura la documentazione

- **Data:** 2026-12-09
- **PR:** —
- **ADR:** ADR-0123, ADR-0153
- **Nodo:** R-081
- **Temi:** documentazione misura readme diagrammi mermaid gulpease età pagine
- **Origine:** richiesta del coordinatore del 2026-12-09, dopo l'audit del README (R-082): il taglio del README ha bisogno di una misura prima e dopo, e lo script non esisteva. Jfs ha dato il permesso di un ramo e di una PR separati.
- **Testo:** `scripts/misura_documentazione.py` richiama `validate_docs` (link, «N ADR», numeri del README), `documentazione_allineata` (debito di struttura) e `misura_craft.gulpease`, e aggiunge pagine di `docs/` non nominate dagli indici, età dall'ultimo commit, diagrammi Mermaid per cartella, righe e badge del README e rimandi a roadmap e milestone. `--check` esce 1 su link rotti, README sopra il tetto di `plans/misura-documentazione.json` (329 righe, cricchetto), rimandi mancanti, «N ADR» sbagliato, debito sopra il tetto. Voce nel manifest, riga in `docs/INDEX.md`, norma nel registro (G3).
- **Verifica:** 12 test passano; sul repo, 329 righe di README, 12 badge, diagrammi Mermaid docs 35 e README 2, 34 pagine di `docs/` tutte nominate, età mediana 25 giorni e massima 138 (2 pagine oltre 90), Gulpease mediana 73,0 su 30 pagine, debito 106 su tetto 106; `--check` esce 0.
- **Questioni aperte:** le pagine non nominate, l'età e Gulpease si riportano e non bloccano, perché nessuna soglia è misurata; l'età in un clone superficiale è sbagliata; il nome di una pagina citato con altro nome non si vede; R-082 deve abbassare il tetto dopo il taglio del README.

### MS-0376 · 2026-12-09 · R-186: il compositore della catena dichiara la confidenza

- **Data:** 2026-12-09
- **PR:** —
- **ADR:** ADR-0175
- **Nodo:** R-186
- **Temi:** agenti catene instradamento confidenza richiamo precisione catena_agenti
- **Origine:** Jfs, 9/12: tecniche per diminuire l'incertezza e far scegliere meglio al compositore invece di suggerire.
- **Testo:** la misura separata mostra che gli errori sono omissioni (richiamo 0,72, precisione 0,90; agenti mancanti in 3 casi su 6, agenti in più in 1), quindi la prima leva è far dichiarare l'incertezza dove l'omissione è probabile. `confidenza()` usa regole fisse e il contesto dell'hook la scrive quando non è alta. Il classificatore appreso, i segnali dai percorsi per ogni strato e il modello su menu chiuso restano fuori: servono circa cento casi veri.
- **Verifica:** `catena_agenti.py --misura`: 2 esatte su 6, Jaccard 0,62 (invariati), esatte per confidenza alta 1/1, media 0/2, bassa 1/3; set d'oro 4 su 22 e macro-F1 358/2145 invariati; test della catena e dell'instradamento passano.
- **Questioni aperte:** sei casi non dimostrano nulla; il falso allarme (catena esatta con confidenza bassa) è il messaggio del coordinatore senza lavoro. Lotti 3 e 4 sono nodi a parte; il modello su menu chiuso chiede card a Jfs dopo la misura.

### MS-0377 · 2026-12-05 · R-168: il giudice automatico della prosa non batte la linea di base e non entra nel flusso

- **Data:** 2026-12-05
- **PR:** —
- **ADR:** ADR-0174
- **Nodo:** R-168
- **Temi:** giudice automatico prosa LLM locale voto cieco kappa Wilson Qwen3 Kaggle LitBench MT-Bench linea di base spaCy
- **Origine:** Jfs (5/12): provare un giudice automatico della qualità della prosa, misurare se migliora e se si applica al repo, con licenze compatibili, e fargli una prova di testi prima di bocciare; coordinatore: ogni pratica si misura da sola, il giudice affianca il voto cieco di ADR-0093 e non lo sostituisce, con accordo basso si scarta col motivo scritto.
- **Testo:** ADR-0174 decide che il giudice LLM locale non entra in `scripts/` né in `dm.py` finché un giudice non supera 0,661 (spaCy) sul sottoinsieme qualità con il limite basso di Wilson sopra 0,5 e κ col DM di almeno 0,60 (soglia di ADR-0089). Il 4B è scartato; il 14B resta da misurare; se mai passa, `dm.py giudice` in unstable, testing dopo una seconda misura su coppie nuove, stable con card.
- **Verifica:** 83 coppie del DM (59 qualità, 24 ritmo), set ricostruito da `costruisci_set.py` con sha256 d97003cd…2dc4ca. Qwen3-4B-Instruct-2507 Q4_K_M su CPU, qualità: diretto 0,644 [0,517; 0,754] κ 0,286; rubrica 0,458 κ −0,124; assoluto 0,576 κ 0,150; fewshot 0,492 κ −0,040; cot (36 coppie) 0,542 con 11 pari, κ 0,192. Ritmo, diretto: 0,708 [0,508; 0,851]. Coerenza fra i due ordini 0,25-0,46: bias di posizione. Base spaCy 39/59 = 0,661 [0,534; 0,769]. Licenze tutte Apache 2.0, MIT o BSD-3, nessuna deroga.
- **Decisioni:** ogni pratica (rubrica, esempi, voto assoluto, ragionamento) si è provata da sola sul diretto e quattro su cinque l'hanno peggiorato, quindi non si tiene nessuna; con 83 coppie un reward model non si addestra (LitBench ne usa migliaia); il giudice Claude via API resta una strada dichiarata, con costo e auto-preferenza.
- **Questioni aperte:** il 14B nf4 su Kaggle (kernel privato `rs-r168-giudice`) è in coda dalle 11:35 UTC del 5/12, ancora fermo alle 17:17 per la quota di due sessioni GPU; il suo cot ha 400 token e un verdetto non letto vale 0,5, da rifare forse con più spazio; il cot del 4B è parziale per il limite di 2 ore; il set è rumoroso (un solo votante); ADR-0174 è dichiarato nel corpo della PR perché 0171 e 0172 sono nelle PR #654 e #661 e `adr-prenotati.json` si cambia solo su main; il numero MS si rinumera al merge.

### MS-0378 · 2026-12-10 · R-185: i 17 verificatori fuori da CI girano nel job, con quattro eccezioni dichiarate

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0171
- **Nodo:** R-185
- **Temi:** ci copertura verificatori tools_manifest esenzioni
- **Origine:** coordinatore, 9/12 e 10/12: i 17 verificatori fuori da CI e dal registro si portano in una PR piccola a parte, senza allentare il cancello.
- **Testo:** `tools_manifest.py --ci` dava 17 verificatori fuori da CI e dal registro su 71 (fase1, azzera_partita, state_apply, voto_scrittura e altri). Un passo del job `copertura-script` ne lancia 14 con `--check` (`contatore_token.py stato`, `memoria_coda.py --check` su una cartella vuota); quattro vanno in `ESENTI_CI` con la ragione: `misura_contesto.py` (serve un thread vero), `misura_ripetizioni_frasi.py` (sentence-transformers, canale unstable di ADR-0099), `build_oggetti_cc0.py` (tessere non fatte, `--check` esce 0 senza misurare), `contenuti_nei_rami.py` (giudica i rami vivi di origin; con la storia intera oggi esce 1). La soglia del cancello non cambia. Misura: da 17 su 71 fuori a tutti in CI, nel registro o con una ragione; `test_tools_manifest.py` 9 passati. Limite: il passo gira nel job in testing, non bloccante, e le quattro eccezioni non girano in nessuna CI. Il numero MS si rinumera al via.

### MS-0379 · 2026-12-09 · R-173: il re Thorek I ha una scheda e una tattica contro Skullcrusher, con le card che restano aperte

- **Data:** 2026-12-09
- **PR:** —
- **ADR:** —
- **Nodo:** R-173
- **Temi:** re Thorek Brynja Skullcrusher Frostcleaver argani cavi M7-B ARC07-DEF-4 A.5 SRD
- **Origine:** Jfs, serata del 2026-12-05 (il DM porta il re in campo come esca), via coordinatore; richiesta di aggiornare la documentazione del 2026-12-09. Bozza in `plans/esperimenti/tattica-re-r173-2026-12-05/`.
- **Testo:** `ARC07-DEF-4` A.5 e Scena 11 danno ora la scheda del re e di Sorella Brynja, il congegno degli argani con la mappa M7-B, l'Ordine di scena col re, la tabella dei PG che volano o saltano e i box della sfida e della picchiata. La voce `Bestiario/png/re-thorek-i-cr16.md` non dice più «senza statblocco» e rimanda ad A.5. Il master e la prosa di gioco non sono stati toccati da questo lotto di documentazione.
- **Decisioni:** (1) Frostcleaver è un'ascia da guerra nanica +2 del gelo con anatema contro i draghi, equivalente a +4, 32.330 mo (SRD 32.000 più l'arma perfetta); il +1d10 sul critico è dello *scoppio gelido* e l'ascia non lo ha, il gelo dà +1d6. (2) Il congegno è «esca, tre cavi, drago a terra ma libero»: tre baliste con rampino agganciano il drago, tre argani lo tirano giù, quota = 6 − 3 × vittorie. (3) I tiranti sono catena di mithral da un pollice con trattamento alchemico, Forza CD 31 (CD 26 della catena SRD più 5, scelta del DM, non SRD). (4) Il drago entra nella scena a 230 pf, cioè 337 − 107 (21, 52 e 34 di Artemis; i tre colpi di Tordek si ridanno). (5) Brynja spende i suoi slot di 4° e 5° per il re; le pergamene restano alla cappella e non consumano slot. (6) Il box della sfida è alla versione 3: il filo dell'ascia al posto del nonno, e «Drakh gorûn» alla picchiata.
- **Misure:** argano 30% per prova (d20+7 contro d20+11, pari al drago: 120 combinazioni su 400; la bozza diceva 38,25% con un capo a d20+9); il re colpisce con +27 contro CA 43 al 25% (16 sul dado, il secondo attacco +22 solo con il 20); pf 143 con Robustezza +3, 173 con Brynja; *benedizione* e *aiuto* sono entrambi bonus morale e non si sommano (+1); *resistenza dell'orso* e amuleto della salute sono entrambi di potenziamento (+2 COS netti, +16 pf, non +32); *resistere all'energia* dà 10, 20 dal 7° livello e 30 dall'11°, quindi 20 ai sergenti; *protezione dall'energia* 12 per livello, 108 al 9°. `validate_bestiario` 194 statblock, catalogo in sync; `piano_ripresa --check` integro, 151 punti.
- **Questioni aperte:** le 14 card di «Le card aperte di A.5» (capostipite: `98-APPENDICE` r.46-48 e `ARC08-DEF-1` r.432 dicono altro; i numeri del re e di Brynja; l'*armatura magica* del drago al momento del re; *immunità agli incantesimi* e *resistenza agli incantesimi* sui due slot; posizioni degli argani; tetto di +4 all'aiuto; a terra con due vittorie o tre; scheda delle guardie reali; «Drakh gorûn»; G2-08 sopra i pf della scheda, perché con 143 o 173 pf due morsi non bastano). Tordek 12° o 13° nello specchietto del salto. Il nonno è tolto dal box. Il regolista deve riconfermare i numeri prima del tavolo, e la lettura a freddo di A.5 non è stata fatta. Il nodo R-173 resta `[ ]` perché R-144 tiene il `[~]` (WIP = 1). Il numero MS-0379 è provvisorio fino al merge.

### MS-0380 · 2026-12-10 · R-185: state_apply.py --check usciva 1 su main per la guardia del ramo

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0007
- **Nodo:** R-185
- **Temi:** ci copertura state_apply guardia-ramo regressione
- **Origine:** coordinatore, 10/12 05:08: il job «Script e test eseguiti davvero (R-161, testing)» rosso su main dopo la #756.
- **Testo:** il passo dei 14 verificatori passava sulle PR (ramo non protetto) e falliva su `main`, perché `state_apply.py` controlla la guardia del ramo (ADR-0007) prima ancora del `--check`, che non scrive nulla. Misura su un ramo locale chiamato `main`: `state_apply.py --check` esce 1 («sei su 'main'»); con `--no-guard` esce 0. Gli altri 13 comandi del passo escono 0 anche su `main`. Lezione: un passo di CI che passa sulle PR va provato anche su un ramo chiamato `main`. Limite: `--no-guard` è dichiarato «SOLO test» nell'help; qui è lecito perché `--check` esce prima di ogni scrittura.

### MS-0381 · 2026-12-09 · R-057: TRASVERSALE al ~98% misurato e T9-bis non più «resta»

- **Data:** 2026-12-09
- **PR:** —
- **ADR:** —
- **Nodo:** R-057
- **Temi:** trasversale percentuale t9-bis intestazione index stato-e-ordine
- **Origine:** coordinatore, 9/12: la percentuale giusta è ~96, non ~98 (questione aperta di MS-0263), e l'intestazione contraddiceva la riga 429.
- **Testo:** l'intestazione del piano, la riga di `plans/INDEX.md` e la riga di `STATO-E-ORDINE-DEI-PIANI.md` dicono ~98%, misurato: 22 voci (T1..T10-h), 20 chiuse, T9-bis 7 su 8 sotto-voci, T10-h 29 pagine su 36, (20 + 7/8 + 29/36) / 22 = 98,5%. Con T8 e la chiusura di T9 (superati) contati come aperti: 94,0%. T9-bis è fatto (#539); restano i 3 rimandi al master P3B archiviato (pagina della Collana, `campaign-premise.md`, `campaign-artifacts.md`) e le immagini di T10-h con P12.
- **Decisioni:** Jfs (9/12, cmsg_019sykApdKEBBe8D8NJyiFEGAFcFttFQv2XCTCMvRigcEA): «96% se è misurato e corretto ok». Il conto non dà 96, dà 98,5: vale la sua regola, la misura. Il ~96 dell'audit del 30/11 non si riproduce.
- **Verifica:** `grep -n "T9-bis"` sul piano non dà più «restano»; l'intestazione non dice più «restano due voci».
- **Questioni aperte:** nessuna sulla cifra. Numero provvisorio, rinumerare al via.

### MS-0382 · 2026-12-10 · R-217: le 198 armi dei manuali PF1e entrano nel giudizio del danno, col nome inglese del PRD

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-217
- **Temi:** pf1e armi armi_manuali danno verifica_scheda impugnatura
- **Origine:** thread «Completare le regole PF1e per la v1.2.0», seguito di R-215 e R-216; richiesta di Jfs del 9/12 di prendere dal sito i dati che mancano ai controlli.
- **Testo:** `armi_manuali.toml` (R-177) non era letto da nessun controllo. Ora `dmcore/danno.py` ne ricava le voci della tabella (dado Medio, critico, impugnatura) e `verifica_scheda` le giudica per dado e critico. L'estrattore ha un campo in più, `impugnatura`, preso dalla riga di sezione della tabella del PRD («Light Melee Weapons», «One-Handed…», «Two-Handed…», armi a distanza e da fuoco): 181 armi su 198 la hanno.
- **Decisioni:** (1) il nome è l'inglese del PRD: il lessico italiano del PF1e non ha le armi e inventare nomi italiani non è lecito; una scheda in italiano resta non verificabile. (2) Il Core vince su un nome uguale. (3) Un dado «Special» non si giudica; la Forza nel danno delle armi a distanza e delle armi senza sezione non si giudica, perché non c'è una regola scritta in repo: nota dichiarata, non violazione.
- **Verifica:** 9 test in `test_danno_pf1e.py`, 140 test dei moduli toccati e `misura_plugin_regole.py --check` verdi; Giardino e Drappo 0 violazioni.
- **Questioni aperte:** nomi italiani delle armi dei libri (fonte da trovare: il sito Golarion Insider non li ha nelle tabelle già lette); la Forza nel danno delle armi a distanza dei libri; 17 armi senza impugnatura.

### MS-0383 · 2026-12-05 · R-126: il permesso Actions sulle PR non serve, perché le PR le apre la App

- **Data:** 2026-12-05
- **PR:** —
- **ADR:** ADR-0161
- **Nodo:** R-126
- **Temi:** permesso actions pull request github app visto promozioni readme token
- **Origine:** il coordinatore, 5/12 22:51Z, dopo la prova dei job di R-125: la card sul permesso serve un esito misurato.
- **Testo:** i job `visto`, `promozioni` e `readme` di `piano.yml` ottengono il token dalla GitHub App `rumblingstone-piano` e aprono le PR con quello. Il permesso «Allow GitHub Actions to create and approve pull requests» riguarda solo `GITHUB_TOKEN`, quindi acceso o spento non cambia l'apertura delle PR. Si propone a Jfs di lasciarlo spento: meno superficie, nessun effetto sui job.
- **Verifica:** autore `rumblingstone-piano[bot]` sulle PR #582, #609, #615 e #636; passo «Token della GitHub App» verde nelle corse del 3/12 e del 5/12. `stato_compito.py calcola R-126 --esegui`: 2 criteri su 3, manca la risposta di Jfs.
- **Decisioni:** nessuna ancora; la scelta è di Jfs, su card.
- **Questioni aperte:** il valore reale del permesso non si legge da qui (il proxy nega `actions/permissions/workflow`). Un nodo di prova con «Chiude: sì» non è stato fatto, perché avrebbe richiesto un merge su main.

### MS-0384 · 2026-12-10 · R-223: la velocità a terra delle schede PF1e si giudica, dal PRD

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-223
- **Temi:** pf1e velocita movimento armature monaco barbaro verifica_scheda creature_base
- **Origine:** thread «Completare le regole PF1e per la v1.2.0», primo dei residui di R-177 aperti come nodi nuovi su indicazione del coordinatore (Jfs vuole le regole complete).
- **Testo:** il plugin `pf1e` non aveva `movimento`, e `velocita()` tornava in silenzio per ogni scheda PF1e. Ora `movimento.toml` viene dal PRD (`estrai_movimento_pf1e.py`, con `--check`): razze del Core, 12 armature con categoria, tabella «Base Speed», «Fast Movement» di barbaro e monaco. `creature_base.toml` ha il campo `vel` (1068 creature su 1138) per le razze con dadi vita razziali. `verifica_scheda` legge la categoria dell'armatura dal nome, perché in PF1e pelle e giaco di maglia hanno gli stessi numeri (+4, Des 4) e categorie diverse.
- **Decisioni:** (1) il nano non rallenta («Slow and Steady»), differenza dal 3.5 scritta nei dati (`non_rallenta`); il monaco perde la velocità anche con lo scudo («Weapon and Armor Proficiency»: «wearing armor, using a shield…»), come nel 3.5. Il regolista a freddo ha trovato l'errore: avevo letto il silenzio di «Fast Movement» sullo scudo come permesso. Lo scudo scritto con un nome che la tabella PF1e non legge (solo i nomi inglesi, con la virgola) rende dubbia la velocità del monaco. (1-bis) `vel` prende la velocità senza armatura quando la riga la dà («30 ft. (40 ft. without armor)»: Ogre, Giant Rune e Taiga, Oni Kuwa e Void Yai). (2) I nomi con cui una scheda scrive le sette razze non vengono da nessun SRD: per il PF1e si usano quelli del 3.5, che ha le stesse sette razze. (3) Una voce «+11 armatura» senza nome, con velocità ridotta, è un dubbio e non una violazione: la misura sul Giardino PF1e aveva mostrato una violazione falsa su Mastro Tariq (armatura completa +2 scritta solo nell'equipaggiamento). La correzione vale anche per il 3.5.
- **Verifica:** 10 test in `test_velocita_pf1e.py`, `test_velocita.py` verde; su tutto il repo 0 violazioni, 12 dubbi (1 PF1e); `estrai_movimento_pf1e.py --check` verde.
- **Questioni aperte:** le razze fuori dal Core hanno velocità solo con la creatura base dichiarata; il carico non si conta; solo 10 righe di velocità PF1e nel repo, quindi il guadagno misurato è piccolo: serve soprattutto alle schede future.

### MS-0385 · 2026-12-10 · R-224: i linguaggi automatici delle schede PF1e si giudicano, dal PRD

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-224
- **Temi:** pf1e linguaggi razze druido verifica_scheda
- **Origine:** thread «Completare le regole PF1e per la v1.2.0», secondo dei residui di R-177 aperti come nodi nuovi.
- **Testo:** il plugin `pf1e` non aveva `linguaggi`, e `linguaggi()` tornava in silenzio per ogni scheda PF1e. Ora `linguaggi.toml` viene dal PRD (`estrai_linguaggi_pf1e.py`, con `--check`): la voce «Languages» delle sette razze del Core («begin play speaking…») e «Bonus Languages» del druido. `verifica_scheda` usa lo stesso conto del 3.5, con i nomi delle razze del Core presi dal 3.5 (stesse sette razze, nomi di scheda che non vengono da nessun SRD).
- **Decisioni:** (1) il gnomo PF1e parla Comune, Gnomesco e Silvano: il Silvano è una differenza dal 3.5 scritta nei dati. (2) I linguaggi a scelta per Intelligenza alta non sono automatici e non si giudicano. (3) I nomi con cui una scheda scrive i linguaggi sono quelli del 3.5 più Silvano, dichiarati «non dal PRD».
- **Verifica:** 6 test in `test_linguaggi_pf1e.py`, `test_linguaggi.py`, `test_riferimento_plugin.py` e `test_sistemi.py` verdi; 0 violazioni su tutto il repo; `estrai_linguaggi_pf1e.py --check` verde.
- **Questioni aperte:** il guadagno misurato è nullo: nel repo nessuna scheda PF1e di una razza del Core ha oggi una riga dei linguaggi (2 schede PF1e arrivano al controllo della razza, nessuna del Core). Le razze fuori dal Core aspettano R-225 (modificatori di livello).

### MS-0386 · 2026-12-09 · R-178, avvio: il lotto 12 dipende da R-175 e l'ADR-0126 non passa ad «attuata» da solo

- **Data:** 2026-12-09
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-178
- **Temi:** lotto-12 mcp motore attuata residui dipendenze
- **Origine:** coordinatore, via al lotto 12 dopo il merge di R-176, R-177, R-212, R-213 e R-214.
- **Testo:** a main 6160e94d `verifica_scheda.py` non ha il parametro `motore` (0 occorrenze): lo porta R-175, la #724, ancora in bozza e in conflitto con main. Il criterio di R-178 chiede che gli strumenti MCP lo espongano, quindi il nodo dipende anche da R-175 e il piano lo dichiara.
- **Decisioni:** il passaggio dell'ADR-0126 ad «attuata» non è automatico: restano di R-176 manovre, poteri per nome, truename, patto, ombra e incarnum, e i residui promessi (mostri dei manuali, dadi degli attacchi naturali, razza e ira, derivati e copie in prosa). Si chiudono o si dichiarano, e la scelta dello stato è di Jfs su card con la consigliata, quando R-175 è unita.
- **Verifica:** dopo la #724 gli strumenti MCP espongono già `motore` (`verifica_scheda`) e `motore_scheda`, dal manifest. `verifica_scheda.py Bestiario --json` su main 60a0eb32: 133 schede, 0 violazioni, 223 non verificabili (grado di sfida 65, danno 51, CA 26, prestigio 10, altri 71).
- **Nodi dei residui:** R-218..R-222 (grado di sfida, danno, CA e prestigi, sottosistemi fuori SRD, pagine 404), v1.3.0 da confermare.
- **Decisione di Jfs (card del 10/12):** «Attuata, residui dichiarati». L'ADR-0126 passa ad attuata con l'addendum dei residui come limite scritto e i nodi R-218..R-222 (v1.3.0) a tracciarli; R-219 resta solo sul dado degli attacchi naturali, le armi dei manuali sono di R-217. ARCHITETTURA e docs/INDEX.md allineati.
- **Aperte:** i cinque nodi dei residui.


### MS-0387 · 2026-12-10 · R-219: il titolo che è il nome di una creatura dà la base per il dado degli attacchi naturali

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-219
- **Temi:** attacchi-naturali creatura-base titolo non-verificabili residui
- **Origine:** richiesta di Jfs del 10/12 («completare il più possibile») e classificazione dei 223 non verificabili.
- **Testo:** il dado di un attacco naturale si giudicava solo se la scheda dichiarava la base nella riga «Fonte». `_base_del_blocco` ora, solo per il danno, prende anche il titolo quando è esattamente il nome di una creatura base (prima di «(», «[» o «—»): «Bebilith (guardiano) [SRD]» sì, «Ogre Skullcrusher» no. Il tipo e la taglia della base devono coincidere con la scheda, come prima.
- **Misura:** `verifica_scheda.py Bestiario --json`, 133 schede: 0 violazioni prima e dopo; non verificabili 223 → 218 (sei righe chiuse: worg, bebilith ×2, phantom fungus, retriever ×2; una riga nuova, la velocità di Maewen, viene da R-223 su main e non da questa modifica).
- **Limite dichiarato:** restano 37 righe di danno naturale. Sono creature fuori dall'SRD (miconidi, beholder tiranno della morte, Skullcrusher, abishai, hell hound mezzo-immondo), uniche (Tiamat, Therysol, Collezionista) o già avanzate da una base che non è il titolo. Per le non-SRD servono dati da dndtools in due fonti; per le altre un giudizio del DM. Nessuna scheda toccata.

### MS-0388 · 2026-12-10 · R-220: più righe della CA con la stessa armatura valgono una sola, e l'allineamento si legge anche fra due virgole

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-220
- **Temi:** velocita ca allineamento prestigio non-verificabili residui
- **Origine:** richiesta di Jfs del 10/12 («completare il più possibile») e classificazione dei 223 non verificabili.
- **Testo:** la velocità si rifiutava di giudicare ogni scheda con più righe della CA (il blocco e la prosa che lo ripete). Ora le righe valgono una sola se danno la stessa categoria d'armatura e lo stesso scudo; con armature diverse resta un dubbio, con un testo che lo dice. L'allineamento del tipo si legge anche quando sta fra due virgole («(elf), NE, Ladro 5 / Assassino 4»), non solo in coda.
- **Misura:** `verifica_scheda.py Bestiario --json`, 133 schede: 0 violazioni prima e dopo; non verificabili 218 → 212 (cinque velocità e un requisito d'allineamento di prestigio chiusi; una riga della velocità cambia testo, hobgoblin bladebearer: due armature diverse).

### MS-0389 · 2026-12-10 · R-218: il mind flayer di dndtools chiude Zarim; il resto del gruppo E non ha dati, o ne ha che danno violazioni

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-218
- **Temi:** creature-base dndtools mind-flayer githyanki gruppo-e residui
- **Origine:** richiesta di Jfs del 10/12 («cerca meglio» su srd.dndtools.org, new.dndtools.org e il wiki italiano) e classificazione dei 223 non verificabili.
- **Testo:** nuovo `sistemi/dnd35/dati/creature_base_dndtools.toml`, a una fonte sola (srd.dndtools.org, pagina dei mostri M-N), con il mind flayer: Medium aberration, 8d8, +3 naturale, 4 tentacoli 1d4, LA +7, GS 8. `tabella()` lo fonde dopo le creature dell'SRD del repo, che vincono. «illithid» è un nome del mind flayer. Zarim ha il grado di sfida giudicato (illithid 8 + Psion 4 = 12).
- **Misura:** `verifica_scheda.py Bestiario --json`, 133 schede: 0 violazioni; non verificabili 223 → 223 su main 60a0eb32 (una riga chiusa, Zarim; una nuova, la velocità di Maewen, viene da R-223 su main). Una riga sola: il resto del gruppo E non si chiude con questi dati.
- **Cercato e non trovato:** nelle pagine dei mostri di srd.dndtools.org (core A-Z, Libris Mortis, Sandstorm, Planar, Psionic, Epic, libri MM III-V, Monsters of Faerûn) zero occorrenze di abishai, miconidi, loxo, orog, razorfiend, tiranno della morte, ariete, Tiamat, Karruk, Krusk. new.dndtools.org: dominio negato dalla rete (403 del proxy). dungeonsanddragons.fandom.com/it: pagina Cloudflare «Just a moment», non aggirata.
- **Nel repo:** tiranno della morte (PDF Realms Helps dal FRCS, 11d12, +11 naturale, GS 13; la scheda ha +13 e GS 14) e miconidi (documento homebrew che la scheda trascrive). Dati non aggiunti: darebbero violazioni da decidere.
- **Githyanki e drow:** srd.dndtools ha il githyanki (1d8+2, GS 1, LA +2) e il drow come razza; non entrano perché la scheda githyanki-warrior3 darebbe una violazione vera (3d10+3d10 contro 1d8 razziale). Card a Jfs.
- **Aperte:** card di Jfs sui gruppi A-D, tiranno della morte, githyanki e deathlock.
- **Aggiunta del 10/12 (card di Jfs):** abishai-azzurro-mano dichiarato avanzato a 14 DV dall'abishai blu (conto: 14d8+84, BAB +14, TS +15/+13/+12, GS 11 contro 10 variante del DM). Miconidi, «GS alla regola»: guardia 4 → 5, sovrano 7 → 9, guardia d'élite 5 → 7 (+1 ogni 4 DV in più sulla base di new.dndtools); i nomi dei file restano (`GS_COL_NOME_VECCHIO`). L'operaio resta a 2 contro 1 della regola, più forte, senza modifiche. Da riallineare a mano: XP dell'incontro di ARC-02.
- **Dopo il riallineo a #766 (R-219):** myconid-sovereign-cr7, schianto 2d6+8 contro l'1d8 della base: ora due schianti 1d8+8 (la base ne ha due), più danno in totale; 0 violazioni sulla scheda.

### MS-0390 · 2026-12-10 · R-218, gruppo A: la razza human scritta nel tipo di tre schede, dove il repo la dice

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-218
- **Temi:** razza tipo gruppo-a schede gs
- **Origine:** card di Jfs del 10/12, «Sì, le 5 schede» (tap diretto, 09:20 UTC), gruppo A: la scheda non scrive la razza e il grado di sfida non si ricostruisce.
- **Testo:** scritto «(human)» nel tipo di thayan-heavy-infantry-cr3 e teschio-nero-commander-cr10 (`00_Red Hand Of Doom/Armate-COMPOSIZIONE-DETTAGLIATA.md`, «Human Fighter 3»; `Armate-CALCOLI-ESERCITI-DINAMICI.md`, Compagnia del Teschio Nero «umani»), di cultista-rakshasa-cr3 («human Rog 3» nella stessa composizione). Nessun numero cambia. druid-bear-ally-cr12 non si tocca: in forma d'orso la velocità è quella dell'animale (12 m più 3 m di movimento veloce), e con «razza human» il verificatore la giudicava a 9 m, una violazione falsa.
- **Misura:** le tre schede, giudicate una per una: 0 violazioni e nessun grado di sfida non verificabile.
- **Non fatta:** thayan-red-wizard7-cr9. Con la razza il grado di sfida si può giudicare e dà una violazione: la scheda ha GS 9, la regola dà 7 (7 livelli da PG, +0). Il numero 9 viene da «FRCS Red Wizard PrC». La razza non è stata scritta per non lasciare una violazione nel Bestiario: serve la scelta di Jfs (consigliata: dichiarare «Grado di sfida diverso dalla regola: 9» come variante del DM con la sua ragione).
- **Restano senza razza scritta:** rethmar-city-guard-cr2, rethmar-militia-cr05, cerchio-druid7-cr7, arci-druido-circolo-cr17 e arcimago-circolo-otto-cr17: il repo non ne dice la razza (le ultime due scrivono «la razza la scheda non la dice»).

### MS-0391 · 2026-12-10 · R-218, gruppo B: la composizione dei DV scritta in una scheda su venti, perché le altre dieci mostrano scarti veri

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-218
- **Temi:** composizione dadi-vita gruppo-b schede violazioni
- **Origine:** card di Jfs del 10/12, «Sì, se i pf la confermano» (tap diretto, 09:21 UTC).
- **Testo:** scritto «Sorcerer 10» nel tipo di ghaurush-cenerevento-secondo-incontro-cr18 (la scheda dice già «Stregone 10» e 5d8+10d4+90; il totale dei pf torna). Prima e dopo: nessuna violazione, e il grado di sfida si giudica.
- **Misura:** provata una scheda alla volta con `verifica_scheda.py`: scrivere la composizione, tenerla solo se non nascono violazioni.
- **Non fatte, con la ragione:** scrivere la composizione fa nascere scarti veri, che Jfs deve decidere (consigliata: dichiararli come varianti del DM, ADR-0118). centaur-chieftain (TS +2, −2, −4), centaur-ranger4 (pf 60 contro 20-48, BAB 8 contro 4), gnoll-chieftain, gnoll-cleric e gnoll-ranger (scurovisione mancante, +2 naturale contro +1, GS 10 contro 8-9), loxo-shaman (TS e base non riconosciuta), drow-warrior (Vol 2 contro 1), ghaurush-cenerevento-cr16 (5 DV razziali contro 4), zin-thara (GS 12 contro 11). Le altre nove non hanno una composizione scritta nella scheda stessa (bone naga, githyanki knight, hobgoblin captain, blue psion, thayan knight, Therysol, Tiamat, dovil, tiranno della morte, Karkilan) o dipendono da una scelta aperta.

### MS-0392 · 2026-12-10 · R-142: i criteri del nodo dei Visti ordinati hanno un comando e il nodo arriva al 100%

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0161
- **Nodo:** R-142
- **Temi:** piano-ripresa visto readme criteri
- **Origine:** richiesta di Jfs del 10/12 («c'è altro che puoi fare in automatico»), nodo con contenuto già su main 3855eff7 e senza «Criteri:».
- **Testo:** al nodo R-142 di `plans/PIANO-RIPRESA-ORCHESTRATA.md` si aggiungono sei criteri `[x]` con comando: il test `-k fuori_ordine` (`--visto` esce 3 e non scrive), la frase di attesa del job `visto`, `group: piano-visto`, il ramo fisso `piano/readme` del job `readme`, l'assenza di `--check-readme` in `.github/workflows` e l'auto-merge della PR del README. Nessun codice cambia.
- **Misura:** `stato_compito.py calcola R-142` dà 100% (6/6); il test `fuori_ordine` passa; le ultime 6 corse di `piano.yml` su push (fino a 3855eff7) sono tutte `success`.
- **Limite dichiarato:** il job `visto` guarda le ultime 30 PR unite, residuo di R-140: non toccato qui.

### MS-0393 · 2026-12-10 · R-218, gruppo C: le voci della CA in dieci schede su venti, dove la somma torna

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-218
- **Temi:** ca-dettaglio gruppo-c schede violazioni
- **Origine:** card di Jfs del 10/12, «Sì, se la somma torna» (tap diretto, 09:21 UTC).
- **Testo:** scritte le voci della CA (taglia, Des, naturale, armatura, scudo, protezione) nel `ca-dettaglio` di duergar-guerriero2, duergar-ladro1, duergar-mago-ladro8, duergar-mago3, goblin-worg-raider-ftr5, hobgoblin-portalame-ftr7, hobgoblin-regular-warrior3, hobgoblin-veterans-warrior6, kulkorzhul-war-adept e worg-cavalcatura. Il numero della CA, il tocco e il colto alla sprovvista non cambiano: la somma delle voci tornava già. Misura: 133 schede, 0 violazioni, non verificabili 223 → 207.
- **Non fatte, con la ragione:** monaco-pugno-del-destino (la somma dà 18 contro 19, manca un +1 che la scheda non spiega), razorfiend ×3 (creatura non SRD, la naturale verrebbe ricavata dal totale), Lirien, Azarr Kul, Conte Valerius, Salvatore, Sonjak e Xal'thor (equipaggiamento o modelli da leggere, schede grandi).
- **Solo qui:** nella mezza armatura il limite di Des è +0: il duergar guerriero ha touch 10 e CA 19 senza il bonus Des. I bracciali dell'armatura e lo scudo non contano nel contatto.

### MS-0394 · 2026-12-10 · R-218, gruppo D: la prosa fuori dalle righe di talenti e incantesimi, in nota

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-218
- **Temi:** talenti incantesimi prosa gruppo-d schede
- **Origine:** card di Jfs del 10/12, «Sì, prosa in nota» (tap diretto, 09:21 UTC), taglio di testo approvato solo per queste righe.
- **Testo:** la prosa e i tag `[Private source …]` tolti dalle righe dei talenti e degli incantesimi di githyanki-captain-gish (la nota diventa «Scelta dei talenti»), Varis Seta Argento, Avarthel e Morlin e portati in una nota sotto la riga; il testo è lo stesso, nessun talento o incantesimo cambia. Misura sulle quattro schede: 0 violazioni, le righe «non è un talento di nessuna fonte» spariscono.
- **Non fatte, con la ragione:** «Critico Potente» (hobgoblin veterani) e «Specializzazione nello Scudo» (Bothor) sono talenti non SRD senza nome italiano con due fonti; i nove nomi italiani di incantesimi di Avarthel e Morlin restano fuori dalle liste. Vanno a R-227.

### MS-0395 · 2026-12-10 · R-218, scarti del gruppo B: i TS dello sciamano loxo alla regola

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126, ADR-0118
- **Nodo:** R-218
- **Temi:** tiri-salvezza loxo gruppo-b schede violazioni
- **Origine:** card di Jfs del 10/12, «Alzo al valore della regola» (tap diretto, 11:24 UTC).
- **Testo:** loxo-shaman6-cr7: scritta la composizione «Large monstrous humanoid, Druid 6» e alzati i TS da +8/+3/+9 a +9/+6/+12 (tipo mostruoso umanoide + druido 6, Cos 16, Sag 18), anche nella riga in inglese. Prima e dopo: nessuna violazione; il GS resta non verificabile perché la scheda scrive 3d10 razziali contro i 5d8 del loxo di new.dndtools (fonte unica).
- **Non fatto:** drow-warrior-cr1, Vol +2 contro +1: nessun bonus dichiarato che lo spieghi, serve la scelta di Jfs sulla sorgente.
- **Build legale (regola di Jfs del 10/12, via coordinatore):** il loxo non resta con 3d10 razziali: scheda ricostruita su 5d8 (base new.dndtools) + Druid 6, 82 pf, BAB +9/+18, TS +9/+7/+13, bastone +13; il verificatore non dà più né violazioni né il GS non verificabile, senza eccezioni dichiarate.

### MS-0396 · 2026-12-10 · R-218, build legali al GS: gnoll e drow warrior

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126, ADR-0118
- **Nodo:** R-218
- **Temi:** build-legale gnoll drow-warrior gs schede
- **Origine:** card di Jfs del 10/12, «Sì, build legali» (11:50 UTC) per i gnoll e «Sag 14 al drow, loxo già in regola» (11:50 UTC); regola «scarti = build legale fino al GS, mai eccezioni».
- **Testo:** gnoll-chieftain-cr10 ricostruito come Gnoll con Barbarian 9 (2d8+9d12+33, 97 pf, BAB +10, TS +11/+5/+6, +1 greataxe +17/+12); gnoll-cleric-yeenoghu-cr7 con BAB +5 (flail +11/+6, lotta +9); gnoll-ranger4-cr5 con Vol +2; le tre con amuleto dell'armatura naturale +1 (naturale +1 del gnoll più +1 di potenziamento, CA invariata) e scurovisione 18 m, e con `tipo:` scritto così il GS si ricostruisce senza messaggio. drow-warrior-cr1: Sag 13→14, Vol +2 spiegato dalla caratteristica.
- **Misura:** prima, il verificatore dava GS non ricostruibile per le tre schede gnoll e Vol +2 contro +1 per il drow; dopo, 0 violazioni e 0 non verificabili sulle tre gnoll; il drow resta con il GS non verificabile (composizione dei DV non scritta, invariato).
- **Non fatto:** Zin'thara, mago rosso, centauri (PR seguenti); drow warrior: composizione DV.

### MS-0397 · 2026-12-10 · R-218, build legali al GS: Zin'thara, mago rosso, centauri

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126, ADR-0118
- **Nodo:** R-218
- **Temi:** build-legale zinthara mago-rosso centauri gs tiri-salvezza
- **Origine:** card di Jfs del 10/12, «Sì, build legali» (11:50 UTC); regola «scarti = build legale fino al GS, mai eccezioni».
- **Testo:** Zin'thara passa a Mago (Illusionista) 10 / Danzatrice delle Ombre 2 (10d4+2d8+12, 47 pf, Vol +10, BAB +6/lotta +5, pugnale +8, balestra +11, Int 23 al 12° livello, talento Spell Penetration, `tipo:` con le classi, slot 4+1 al 4° e 3+1 al 5°). Mago rosso: Wizard 9 (9d4+18, 41 pf, TS +7/+8/+9, BAB +4, pugnale +5, cono di freddo e muro di forza fra i tipici, Spell Penetration e Improved Initiative). Centauri: `tipo:` scritto (Fighter 6 e Ranger 4 su 4d8 mostruoso), TS alla regola; il capo tiene Temp +12 con Great Fortitude (ottavo talento, nessun oggetto).
- **Misura:** prima, centauri con 3 e 2 violazioni sui TS e GS non ricostruibile; mago rosso GS non ricostruibile; dopo, 0 violazioni e 0 non verificabili sui tre; Zin'thara 0 violazioni e GS ricostruito (restano non verificabili abilità e talenti di classe).
- **Non fatto:** loxo DV e abishai/miconidi mancanti nel toml.

### MS-0398 · 2026-12-10 · R-126: Visto a mano, il permesso Actions sulle PR resta spento

- **Data:** 2026-12-10
- **PR:** #685
- **ADR:** ADR-0161
- **Nodo:** R-126
- **Temi:** piano-ripresa visto permesso-actions github-app
- **Origine:** card di Jfs del 9/12 19:06 UTC («Lascialo spento», cmsg_019sykApdKEBBe8D8NJyiFEG7HgBpZ2iHMMLMp7SWed45n) e richiesta del coordinatore del 10/12.
- **Testo:** i criteri del nodo sono 3/3 su main 3855eff7. Il Visto è scritto con `piano_ripresa.py --visto R-126 685 79091bad`, a mano: la #685 è unita (79091bad, 10/12) ma il suo nodo era ancora aperto per la card, quindi il job `visto` non aveva niente da chiudere. Il permesso resta spento; le PR del piano le apre la App `rumblingstone-piano[bot]`.
- **Misura:** `stato_compito.py calcola R-126 --esegui` 100% (3/3); `piano_ripresa.py --check` integro.
- **Documentazione allineata (`autore-documenti`):** cruscotto del README (7/62 nel gruppo I), riga dell'Esito del nodo, `docs/explanation/PIANO-DI-RIPRESA-PERCHE.md` e `docs/reference/RIFERIMENTO-PIANO-DI-RIPRESA.md`, che davano R-126 come aperto.
- **Limite dichiarato:** il valore del permesso non si legge da qui (il proxy nega `actions/permissions/workflow`): la misura del nodo è soddisfatta dalla seconda alternativa, la card di Jfs. Numero MS provvisorio, il coordinatore rinumera al via.

### MS-0399 · 2026-12-10 · R-140: i thread col nodo in una PR aperta o nella coda non sono «senza nodo»

- **Data:** 2026-12-10
- **PR:** #793
- **ADR:** ADR-0161
- **Nodo:** R-140
- **Temi:** thread fermi, collegamento ai nodi, censimento, sveglia, regola 10
- **Origine:** richiesta di Jfs del 10/12 17:09 («ci sono altri thread senza nodi assegnati inattivi?») e via del coordinatore delle 17:15.
- **Testo:** Dei 22 thread non risolti tutti hanno un nodo: 18 su main (4 col campo `Thread:`), 4 solo in una PR aperta. `piano_ripresa --thread --check` ne dava 18 senza nodo e la sveglia senza `--git` 11. Una PR sul piano non può scrivere `Thread:` su più nodi (`diff_nodo`, regola 10): ogni thread lo scrive nella PR del suo nodo. Aggiunto `--thread-fonti`, che legge l'uscita della sveglia. Nessun nodo nuovo.
- **Non fatto:** il criterio 3 di R-140 resta aperto; il comando del criterio parla di /mnt/project-files/thread.tsv, che non esiste.

### MS-0400 · 2026-12-10 · R-242: gli scenari di Rethmar in state.yaml e state.md seguono CALCOLI §6

- **Data:** 2026-12-10
- **PR:** —
- **Nodo:** R-242
- **ADR:** ADR-0164
- **Temi:** arco 09 rethmar scenari state.yaml armate
- **Origine:** card «Allineo state.yaml agli scenari ricalcolati di Rethmar?», tocco di Jfs del 10/12 su «Sì, orda e difensori dal CALCOLI»; relay del coordinatore del 10/12 17:21.
- **Testo:** `scenari_rethmar` di `state.yaml` ha le cifre di CALCOLI §6 dalla base 8.390: Worst 9.790 contro 2.200 (4,4:1), Baseline 8.790 contro 2.200 (4,0:1), Medio 8.140 contro 3.100 (2,6:1), Ottimale 7.990 contro 3.220 (2,5:1), Leggendario 7.590 contro 3.820 (2,0:1). `state.md` è rigenerato da `render_state.py`; a mano solo le due frasi di prosa del §2.3-2.4 (orda Worst ~9.790, Best ~7.590 con Ghostlord redento, Baseline 4,0:1).
- **Verifica:** `python3 scripts/render_state.py --check` esce 0; `python3 scripts/piano_ripresa.py --check` esce 0.
- **Questioni aperte:** il dossier è rigenerato con `python3 scripts/dm.py dossier` (15 righe cambiate, nessuna cifra vecchia rimasta); la card Baseline diceva 8.490, qui si è usato 8.390 del ledger, da dire a Jfs. Il numero MS-0397 è provvisorio fino al merge.

### MS-0401 · 2026-12-10 · R-234, il motore del DM ha una porta sola e le interfacce sono adattatori (ADR-0181)

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0181
- **Nodo:** R-234
- **Temi:** api rest openapi plugin pluggy foundry interfaccia menu
- **Origine:** richiesta di Jfs del 10/12 («non un menu ma una UX per il DM, con il motore diviso dall'interfaccia»); le sue risposte: Foundry VTT principale al tavolo con l'interfaccia locale di ripiego, e «esattamente questa è la direzione che vorrei».
- **Testo:** il menu testuale 3a/3b del piano del ciclo è superato. Decisi: porta sola (l'esecutore del manifest estratto da `mcp_server.py`), API REST con contratto OpenAPI 3.1 generato dal manifest e server a libreria standard, integrazioni di `dm.py` con `integrazioni.toml` e pluggy copiato in `_vendor` (caricamento da elenco con importlib, mai entry point), interfaccia locale di ripiego con htmx, modulo di Foundry nostro. Nodi R-234..R-241.
- **Misura:** fonti lette il 10/12 e citate nell'ADR. FastAPI scartato: oltre 8,5 MB installati con pydantic-core, binario compilato per piattaforma. pluggy: 64 KB, nessuna dipendenza, import 47,5 ms, 1,29 µs per hook. Il sistema D35E per Foundry è archiviato dal 2022-01-17; il PF1e è attivo (GPLv3, contenuto OGL).
- **Limite dichiarato:** numero MS e numero ADR provvisori: ADR-0180 è preso da due rami diversi (collisione già presente), questa PR usa 0181; il numero MS va rinumerato al via. Non letto: se l'attivazione della chiave di Foundry richiede rete; la compatibilità del sistema PF1e con la versione corrente di Foundry; un eventuale sistema 3.5 più recente.

### MS-0402 · 2026-12-10 · R-228: le schede RHoD si confrontano col libro letto in memoria, e nel repo resta solo l'esito

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0182
- **Nodo:** R-228
- **Temi:** libro rhod riscontro pdf ocr filigrana bestiario velocita
- **Origine:** richiesta di Jfs del 10/12: usare la copia pagata di Red Hand of Doom per riscontrare le schede, con il vincolo che il libro non entri mai nel repo (né file, testo, immagini, estratti, né log CI).
- **Testo:** nuovo `scripts/riscontro_libro.py` (local-only nel manifest): apre il PDF in memoria, legge i blocchi delle appendici (pp. 112-125 stampate, pagina PDF meno 5) e li confronta con 16 schede mappate in `sistemi/dnd35/dati/libro_rhod.toml`. Il registro tiene esito per campo (`torna`, `potenziato`, `scarto`, `non_letto`), pagina e ricetta («libro: warrior 2 → scheda: warrior 3 (+1 livelli)»). Senza PDF esce 0; senza `--mostra` non stampa i numeri del libro. In `verifica_scheda.py`, `dal_libro()` chiude la voce della sola velocità quando il registro dice `torna`.
- **Misura:** `verifica_scheda.py Bestiario --json`: non verificabili 206 → 203, violazioni 0, tre voci in `verificate_sul_libro` (hobgoblin regular p.119, veteran p.120, bladebearer p.119). Non chiudono CA (le schede non elencano le voci), DV razziali, danni naturali e GS: servono modifiche alle schede.
- **OCR:** dei 51 PDF del repo tutti hanno il livello di testo (`pdftotext` sulle prime 5 pagine). OCRmyPDF (MPL-2.0) non serve ora; tesseract non è installato. Si rivaluta se arriva una fonte scansionata.
- **Potenziato, non scarto:** le schede del Bestiario sono versioni potenziate dei blocchi (più livelli o DV); il confronto lo dice con `potenziato`.
- **Scarti veri:** razorfiend-green-cr9 (stessi 10 DV del libro, caratteristiche e CA diverse) e rethmar-militia-cr05 (stesso 1 DV, caratteristiche diverse). Non toccati.
- **Regola del bestiario (Jfs 10/12):** un GS sopra la regola non è un'eccezione dichiarata; si parte dalla base e si potenzia con le regole.
- **Aperte:** card a Jfs sui due scarti; le voci CA, DV razziali, danni e GS passano per modifiche di scheda. Il registro non si aggiorna da solo: la CI non ha il PDF.
- **Razorfiend (card di Jfs, 10/12):** «Sì, base del libro avanzata a GS 9». Il primo tentativo (bestia magica avanzata a 16 DV) abbassava CA, volo e scavo e il coordinatore lo ha rifiutato (schede più deboli). Ricetta tenuta: Greenspawn Razorfiend (GS 7, 10 DV) più modello mezzo-drago dell'SRD (+2 GS), cioè la stessa creatura delle vecchie schede, ora spiegata dalle regole: verde, blu e rosso a 12 DV, CA 24, 126 pf, soffio di colore, volo 30 m; blackspawn alfa a 19 DV Enorme, GS 13, CA 25, 237 pf. Il bianco col modello va a GS 9 invece di 8: Jfs ha scelto «Sì, GS 9» sulla card del 10/12, file rinominato razorfiend-white-cr9.md. Il custode-canone ha trovato la ritirata di Karruk «in sella (scavare)» e la guida del bestiario («Huge 16 DV»): corrette; Jfs li vuole come truppa d'élite distinta per colore e ha scelto sulla card i tratti del drago dello stesso colore (scelta della casa, GS invariato): blu scavo 6 m e +1 Des (CA 25), bianco camminata sul ghiaccio, verde +1 Sag, rosso senza tratto extra. Resta da decidere la base/avanzato del nido di Lhesper (09_…P2-LHESPER-ENCOUNTER-RAZORFIEND-NIDO.md). Lo scavo di blu e alfa non ha un modello legale. Il verificatore trattava il colore di un mezzo-drago come drago vero (falsi `numero.danno.dado`): `_MEZZO_DRAGO` in `creature_base.py`.

### MS-0403 · 2026-12-10 · R-243: il riallineo del README cede alle PR in auto-merge

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0183
- **Nodo:** R-243
- **Temi:** readme riallineo auto-merge coda behind dirty workflow piano ci
- **Origine:** coordinatore 10/12 20:54 (dopo i colpi #798, #799, #801: trovare chi apre i riallinei e proporre una modifica misurata) e 20:56 (via alla proposta consigliata, nodo dipendente da R-142).
- **Testo:** il job «readme» di `piano.yml` scatta a ogni push su main e apre la PR `piano/readme` con l'auto-merge; con `strict` nella regola di main il suo merge rende behind (o dirty, se tocca il README) la PR in coda. Ora il job aspetta con `piano_corse.py --coda-readme` (uscita 3 con una PR non bozza in auto-merge) e rilegge la coda dopo aver acceso l'auto-merge; il nuovo `piano-readme-cede.yml` su `pull_request: auto_merge_enabled` spegne l'auto-merge del riallineo aperto.
- **Misura:** `piano_corse.py --misura-readme --ore 30` al 10/12 sera: 20 riallinei uniti, 424 minuti dall'apertura al merge (mediana 17), 16 PR colpite. Tutte e 16 entrate in coda dopo l'apertura del riallineo: il controllo solo all'apertura (la proposta consigliata delle 20:54) ne avrebbe evitate 0, per questo c'è il workflow che cede. Il 10/12 su main 14 riallinei, circa 297 minuti di CI.
- **Scartate:** merge queue (non disponibile per un repo di utente, fino a dove so); togliere `strict` (allenta un cancello: serve il sì di Jfs).
- **Aperte:** i tre criteri a 24 ore dopo il merge (0 PR colpite, meno di 14 riallinei, nessun diff a coda vuota). Il blocco resta indietro mentre la coda si muove; una PR in coda chiusa senza merge lascia il blocco al merge seguente; la CI del riallineo riparte a ogni riforzo del ramo.

### MS-0404 · 2026-12-10 · R-218, lotto «CA con oggetti senza bonus»

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-218
- **Temi:** ca oggetti armatura scudo non-verificabili
- **Origine:** ordine del coordinatore del 10/12 (lotti di sola scheda dalla tabella dei non verificabili).
- **Testo:** quattro schede con la CA scritta voce per voce: duergar chierico (piastre +8, scudo pesante +2, amuleto +1, Des −1; touch 9 al posto di 10), Ainin (piastre +8, scudo pesante +1 per +3), orco warrior (cotta di maglia +5, Des +1), capitana Lorana (cuoio borchiato al posto di «cuoio rinforzato», che è fuori tabella).
- **Misura:** su tutto il Bestiario 0 violazioni e 170 non verificabili, contro 174 su main.
- **Non fatto:** dovil runecaster: Des 14 fissata dall'iniziativa (+4 Iniziativa Migliorata, +2 Des), ma la CA con piastre complete la limita a +1 e il generatore degli attributi la ricava da quella voce (darebbe Des 12): la scheda resta com'è. Xilthra: la CA 30 si ricostruisce, ma la pietra di Ioun (+1 intuizione) non è un tipo che il lettore della CA riconosce; toccare `classe_armatura.py` è di R-228. Villain senza voci della CA (Lirien, Azarr Kul, Conte Valerius, Salvatore, Sonjak, Xal'thor) e razorfiend: schede da ricostruire una a una.

### MS-0405 · 2026-12-10 · R-218, lotto minori di sola scheda e che cosa resta fuori

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-218
- **Temi:** non-verificabili lotta velocita incantesimi prestigio
- **Origine:** ordine del coordinatore del 10/12 (lotti di sola scheda).
- **Testo:** Maewen: la riga «Niente armatura. Niente scudo.» faceva leggere uno scudo al verificatore, che toglieva la velocità del monaco; ora «Niente armatura e niente da imbracciare». Monaco del Pugno del Destino: lotta +12 (BAB +5, For +3, Lottare Migliorato +4), era +9, alzata alla regola. Lythiel: «BAB: +8; Lotta: +9» su due voci, perché la riga unita veniva letta come lotta 8.
- **Misura:** su tutto il Bestiario 0 violazioni, non verificabili 171 (main 174).
- **Non fatto, e perché non è di sola scheda:** gli otto incantesimi di Avarthel e quello di Morlin sono non SRD (supplementi WotC, fonte privata): chiuderli vuol dire sostituire incantesimi o insegnare la lista al motore (R-227); i requisiti speciali dei prestigi (6) sono letti sul manuale dal motore; le velocità di Emissario e Ushgar dipendono dagli stivali della falcata e dei salti, che il motore non conosce; la dovil runecaster ha Des 14 fissata dall'iniziativa, e la CA con la corazza completa la limita a +1.

### MS-0406 · 2026-12-10 · R-218, deathlock: la variante del DM scritta come variante, senza abbassare il GS

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126, ADR-0118
- **Nodo:** R-218
- **Temi:** deathlock variante gs schede
- **Origine:** card di Jfs del 10/12, «Githyanki ok, deathlock variante» (09:30 UTC); regola «scarti = build legale, mai eccezioni» con le due eccezioni già decise (deathlock e abishai azzurro).
- **Testo:** deathlock-cr8 tiene 8d12 e GS 8 e dichiara la riga «Grado di sfida diverso dalla regola: 8 contro il 3 del deathlock di Libris Mortis (3d12, avanzamento per classe)»: la fonte non ha una versione più forte, il canone del DM del 5/5 (commit 3260ff9d) è la variante.
- **Misura:** prima e dopo 0 violazioni e 1 non verificabile (nessuna base nei dati): la nota non fa scendere il conto, registra la scelta.
- **Non fatto:** il GS del deathlock resta non verificabile finché non c'è una base nei dati (R-228).

### MS-0407 · 2026-12-10 · R-218, lotto «base e composizione dichiarate»

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-218
- **Temi:** non-verificabili grado-di-sfida base composizione razza-segnaposto
- **Origine:** Jfs, 10/12 20:32 UTC («perché non le finiamo prima»): le schede si chiudono dichiarando la base e la composizione, non aspettando i nodi del motore.
- **Testo:** il verificatore legge la composizione dei dadi vita dal `tipo:` e la base dalla riga della fonte. Minotauro di Karkilan: fonte «SRD *Minotaur* (CR 4) + Barbarian 1» e `tipo: Large monstrous humanoid, Barbarian 1, CE` (il vecchio «7 HD (Minotauro 6 / Barbarian 1)» nel `tipo:` confondeva la lettura; il conto resta nella prosa). Rethmar city guard, militia, Druid 7 del Cerchio e arcimago del Circolo non scrivevano né razza né `tipo:`: ora `tipo:` con la classe e una razza segnaposto (umano; elfo per l'arcimago, che è della fazione degli elfi di Starsong), con nota INFERRED («Di che razza è?»), perché nessuna razza senza modificatore di livello cambia il grado di sfida. Drow warrior: `tipo: Medium humanoid (elf), Warrior 1`.
- **Misura:** su tutto il Bestiario 0 violazioni, non verificabili 154 (main 162).
- **Non fatto:** provati e rimessi com'erano perché chiudere il grado faceva uscire violazioni vere: drow priestess 9 (3 talenti contro 4), drow trickster arcano (RI 21 contro 19), Thayan knight (TS e talenti), arci-druido (velocità 9 m contro 6 m con armatura di pelle), blue psion (TS). Sono schede da correggere con una build, non con una dichiarazione.

### MS-0408 · 2026-12-10 · R-218, incantesimi non SRD: il nome è quello ufficiale o quello inglese

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-218
- **Temi:** incantesimi non-srd nomi-italiani lessico non-verificabili
- **Origine:** card di Jfs del 10/12 21:08 UTC, «Insegno la lista (consigliata)».
- **Testo:** le liste dei manuali (PCGen) avevano già i nove incantesimi; mancava il nome. Il lessico ufficiale (5° Clone) ha *Reticolo di Rovi* (Briar Web) e *Bava del Babau* (Babau Slime), mentre la scheda diceva «ragnatela di rovi» e «melma del babau», traduzioni del repo. Gli altri sette non hanno un nome italiano ufficiale: la scheda usa il nome inglese del supplemento (Energy Vortex, Hypothermia, Desiccate, Animalistic Power, Claws of the Bear, Detect Crossroads, Summon Holy Symbol), senza inventare traduzioni. Il verificatore li giudica per lista e livello: 0 violazioni.
- **Misura:** su tutto il Bestiario 0 violazioni, non verificabili 153 (main 162).
- **Non fatto:** «Iniziato della Natura» e «Anima Forte» (Initiate of Nature e Strong Soul): scritti in inglese chiudono il nome ma aprono quattro requisiti del talento che il verificatore non sa leggere (PRECLASS, PREDEITY, PREMULT), quindi restano com'erano.

### MS-0409 · 2026-12-10 · R-230: le 29 razze dell'Advanced Race Guide entrano nei dati PF1e

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-230
- **Temi:** pf1e razze mdl velocità linguaggi verifica_scheda
- **Origine:** thread «Completare le regole PF1e per la v1.2.0», terzo dei residui di R-177 (numero R-225 ceduto alla #765, preso R-230).
- **Testo:** il PRD PF1e non ha il modificatore di livello; le razze dell'ARG sono opzioni di 1° livello senza dadi vita razziali, quindi `mdl = 0`. `mdl.toml` dà tipo e nomi; velocità e linguaggi vengono dal «Racial Traits» di `book-arg.db` tramite `razze_arg_pf1e.py`.
- **Decisioni:** (1) `mdl = 0` per tutte, scritto come scelta di lettura del PRD, non come regola. (2) Le razze con linguaggi a scelta o assenti nel file non hanno linguaggi nei dati (dubbio, non violazione). (3) Nomi delle razze: 3.5 dove esistono, inglese altrove, «non dal PRD».
- **Verifica:** test in `test_mdl_pf1e.py`, `test_velocita_pf1e.py`, `test_linguaggi_pf1e.py`, `test_riferimento_plugin.py` verdi; `estrai_*_pf1e.py --check` verdi; 5 violazioni su tutto il repo, identiche a main. Il regolista a freddo ha trovato un errore vero: merfolk e oread (Medi, «Slow Speed») non rallentano in armatura (ARG, «Base Speed Quality»); corretto con test.
- **Questioni aperte:** RI e RD razziali (R-231); svirfneblin senza velocità nel file; 13 razze con una lingua fissa senza nome nella mappa non hanno nemmeno il Comune nei dati (dubbio, non violazione); guadagno di schede giudicate da misurare dopo il merge.

### MS-0410 · 2026-12-10 · R-218, lotto C: i dadi dei danni naturali si leggono dalla base, e la base si dichiara nella riga Source

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-218
- **Temi:** danni-naturali creatura-base non-verificabili
- **Origine:** ordine del coordinatore del 10/12 sera, dopo il «continua e finisci» di Jfs.
- **Testo:** la base si legge solo dalla riga `**Source**` dell'intestazione, non dal campo `fonte:` del blocco. Zarim passa a «SRD Mind Flayer + Psion 4»; il Collezionista a «SRD Rakshasa (7 DV) + Stregone 11» col `tipo:` di sole classi. Per i miconidi i dadi vengono da realmshelps.net (riga «Damage» del blocco) confermati da dndtools.one; solo nomi e numeri entrano nel repo.
- **Misura:** su tutto il Bestiario 0 violazioni, non verificabili 136 (main 138).
- **Non fatto:** myconid-guard dichiara 1d8 di schianto, la regola dà 1d6: un valore sopra la regola si risolve con una build, non con un'eccezione (Jfs 10/12), quindi i dati della guardia non sono stati aggiunti. Myconid worker ed elite guard restano non verificabili (armatura naturale della base assente nei dati, taglia della base diversa). Abishai azzurro 404 su realmshelps. Non esiste una tabella generale dei dadi per taglia.

### MS-0411 · 2026-12-10 · R-231: RI, RD e immunità dei tipi delle schede PF1e si giudicano, dal PRD

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-231
- **Temi:** pf1e difese RI RD immunità verifica_scheda
- **Origine:** thread «Completare le regole PF1e per la v1.2.0», ultimo dei residui di R-177 aperti come nodi nuovi.
- **Testo:** il plugin `pf1e` non aveva `difese`. Ora `difese.toml` viene dal PRD (`estrai_difese_pf1e.py`, con `--check`): RI di drow e svirfneblin, Diamond Soul, RD del barbaro, immunità dei tipi. `verifica_scheda.difese` è la stessa del 3.5.
- **Decisioni:** (1) il PF1e aggiunge il sanguinamento alle immunità di costrutti e non morti. (2) La RD del barbaro è uguale a quella del 3.5 (1/— dal 7°). (3) Restano fuori la RI dei mostri, il tipo elementale e le resistenze a energia di razza.
- **Verifica:** test in `test_difese_pf1e.py`, `test_difese.py`, `test_riferimento_plugin.py` verdi; `estrai_difese_pf1e.py --check` verde; 5 violazioni su tutto il repo, identiche a main. Il regolista a freddo ha trovato che nel PRD il costrutto è immune alla mente senza la clausola «mindless» (solo melme e parassiti): `senza_mente` ora è un dato del plugin, con il 3.5 invariato.
- **Questioni aperte:** guadagno misurato 0 schede PF1e; immunità alla Tempra, ai danni fisici alle caratteristiche e a sguardi e illusioni dei tipi non espresse (dichiarate nell'intestazione di `difese.toml`); RI dei mostri e resistenze a energia di razza.

### MS-0412 · 2026-12-10 · R-233: i nomi italiani delle armi PF1e dei libri, da Golarion Insider

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-233
- **Temi:** pf1e armi nomi italiani verifica_scheda golarion
- **Origine:** thread «Completare le regole PF1e per la v1.2.0», richiesta di Jfs del 10/12 («per i nomi in italiano puoi cercare su golarion online») e pagine salvate a mano da Jfs (il sito ha il controllo anti-bot: non si aggira).
- **Testo:** `armi_nomi_it.toml` dà il nome italiano a 80 armi di `armi_manuali.toml`, con fonte su ogni voce; `estrai_nomi_armi_pf1e.py` abbina per firma numerica (costo, danno Piccola e Media, critico, gittata) e prende solo i casi univoci; `dmcore.danno` aggiunge il nome ai nomi dell'arma.
- **Decisioni:** (1) solo il nome italiano e la corrispondenza numerica, nessun testo copiato, pagine fuori dal repo. (2) Le armi del Core si saltano (il 3.5 ha già i nomi italiani). (3) Firme ambigue o assenti restano senza nome.
- **Verifica:** test in `test_armi_nomi_it_pf1e.py`, `test_danno_pf1e.py`, `test_danno.py`, `test_riferimento_plugin.py` verdi; `estrai_nomi_armi_pf1e.py --check` verde; nessuna scheda PF1e del repo usa i nomi (0 schede in più).
- **Esito del regolista a freddo:** 80 firme su 80 confermate sul HTML e `--check` verde, nessun conflitto con le armi del Core; il riscontro sul PRD italiano Wyrd (solo APG) non trova errori di abbinamento. Divergenze di fonte dichiarate: Falcata ha critico 19-20/x3 in Golarion e nel PRD inglese, 19-20/×2 nel PRD italiano; «Mazzapicchio» è il nome di Golarion, il PRD italiano scrive «Mazzapizzico»; «Scissor» è l'inglese lasciato dal wiki; «Rasoio da Guerra» per sea-knife ha confidenza bassa; «Pistola» e «Fucile» sono parole comuni (il parser guarda le righe delle armi, il rischio di un aggancio in prosa è dichiarato).
- **Questioni aperte:** 118 armi senza nome italiano; l'abbinamento per firma va riletto contro un manuale italiano; talenti e incantesimi («Nome Originale» del wiki) non entrano.

### MS-0413 · 2026-12-11 · R-244, stivali: +10 piedi alla velocità base, e Ushgar con la cotta di mithral

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-244
- **Temi:** velocita stivali mithral non-verificabili
- **Origine:** ordine del coordinatore del 10/12 sera, dopo il «continua e finisci» di Jfs.
- **Testo:** SRD 3.5 (d20srd.org, Wondrous Items): gli stivali della falcata e del balzo alzano la velocità base di 10 piedi, bonus di potenziamento; l'armatura riduce poi la velocità nuova (tabella 40 → 30, 50 → 35). Il verificatore ora lo somma, con due test. Emissario (hobgoblin 30 + 10, armatura completa → 30 piedi) torna. Ushgar scriveva 15 m (50 piedi) con una cotta di maglia +2 che è armatura media: la regola dà 35 piedi. Per non abbassare la scheda si è rifatta la build: la cotta è di mithral (SRD: una categoria più leggera, quindi leggera, Des massima +4), 4.000 gp in più, CA 21 e ogni altro numero uguali.
- **Misura:** su tutto il Bestiario 0 violazioni, non verificabili 134 (main 136).
- **Non fatto:** i requisiti dei prestigi (6 speciali: assassino, blackguard, deep diviner, hammer of moradin; 4 gradi: schede senza riga delle abilità) restano non verificabili e a Jfs: R-220 li dichiara non numerici. Ordine di somma stivali e riduzione: l'SRD dice «base land speed», quindi prima la somma; il caso di Emissario dà lo stesso 30 piedi in entrambi gli ordini.

### MS-0414 · 2026-12-11 · R-246: gli scudi PF1e nella riga della CA

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-246
- **Temi:** pf1e scudi classe_armatura verifica_scheda monaco velocita
- **Origine:** thread «Completare le regole PF1e per la v1.2.0», richiesta del coordinatore dell'11/12 01:59, primo punto («lettura degli scudi con la virgola nella CA, difetto del lettore»).
- **Testo:** la tabella degli scudi PF1e ha chiavi con la virgola («shield, heavy steel») e valori dict (`ca`, `des_max`); `classe_armatura.tabelle` li dava al conto come dict (`TypeError`) e la scheda non li nominava mai in quella forma. Ora la tabella è letta come numeri, con i nomi in ordine di lettura e in italiano dal campo `it`, e i generici (`shield`, `scudo`, `heavy shield`, `scudo pesante` = pesante; `light shield`, `scudo leggero` = leggero). In `verifica_scheda` il dubbio «armatura senza nome» scatta se la CA non riconosce alcuna armatura (`categoria is None`), non solo se non riconosce nulla.
- **Decisioni:** (1) il generico «shield» resta pesante come nel 3.5 e accetta il valore scritto +1 o +2 quando la scheda non dice leggero o pesante. (2) «light shield» e «scudo leggero» hanno la propria base, altrimenti un +3 sbagliato passava. (3) Il monaco con scudo riconosciuto è una violazione di velocità, non più un dubbio.
- **Verifica:** `test_classe_armatura.py`, `test_velocita_pf1e.py`, `test_velocita.py`, `test_ca_velocita.py` verdi (52); su tutto il repo 143 schede, 5 violazioni (3.5) e 230 non verificabili, identici a main: 0 schede in più.
- **Esito del regolista a freddo:** valori e 3.5 confermati, 3 errori veri: «light shield» cadeva nel generico (falso negativo), «+1 scudo pesante» accettato come atteso 1 (falso negativo), «+4 shield» senza asterisco dà violazione (falso positivo, come nel 3.5). I primi due corretti con alias e test; il terzo dichiarato. Non ha potuto riscontrare i valori sul PRD (nella cache manca il Core Rulebook).
- **Questioni aperte:** valori degli scudi da rileggere sul Core Rulebook; «scudo di fede» letto come scudo; la pipeline non giudica le righe CA di `appendice_creature.md` del Giardino PF1e (formato a dossier), da capire in un nodo a parte.


### MS-0415 · 2026-12-11 · R-247: le 70 creature PF1e senza velocità a terra non hanno un dato mancante

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-247
- **Temi:** pf1e velocita creature_base volo nuoto verifica_scheda
- **Origine:** thread «Completare le regole PF1e per la v1.2.0», elenco del coordinatore dell'11/12 01:59, secondo punto («le 70 creature senza velocità base»).
- **Testo:** la riga «Speed» del PRD di tutte le 70 creature di `creature_base.toml` senza `vel` parte da «fly» (48), da «swim» (21) o da entrambi (nightshade nightwave): non hanno velocità a terra. `vel` assente vuol dire «non cammina» e la scheda resta non verificabile, come prima; i 3 casi con `vel = 0` vengono da una riga che dice «0 ft.».
- **Decisioni:** (1) non si scrive `vel = 0` per le 70: il PRD non lo dice, `_RIGA_VELOCITA` legge solo una riga che comincia con un numero e le schede dei volanti scrivono «Volare 6 m», quindi lo 0 non servirebbe e rischierebbe un falso positivo su «12 m (volare)». (2) Un test fissa il conto e i casi.
- **Verifica:** `test_velocita_pf1e.py` verde (11); nessuna scheda PF1e del repo ha una di queste creature come base: 0 schede in più.
- **Esito del regolista a freddo:** non fatto, perché non cambia nessun dato; la misura è sulla riga «Speed» del PRD, elencata una per una.
- **Questioni aperte:** il carico e il peso (R-248); le schede di volanti restano giudicate solo per la parte a terra.

### MS-0416 · 2026-12-11 · R-248: carico e peso, e gli scudi PF1e riscontrati sul Core Rulebook

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-248
- **Temi:** pf1e carico peso scudi classe_armatura prd core-rulebook
- **Origine:** thread «Completare le regole PF1e per la v1.2.0», elenco del coordinatore dell'11/12 01:59, terzo punto («carico e peso»).
- **Testo:** nessuna scheda di `Bestiario` o `10-stand-alone` dichiara un carico o un peso trasportato (una sola riga, la cavalcatura del gufo gigante celestiale, del 3.5), e il motore non ha un calcolo del carico per nessun sistema. Il Core Rulebook PF1e è in cache come `book-cr.db`, con le tabelle «Carrying Capacity», «Encumbrance Effects» e «Armor and Shields»: la revisione a freddo di R-246 non l'aveva trovato e dichiarava i valori degli scudi non riletti.
- **Decisioni:** (1) il carico non entra nei dati: nessun lettore, nessuna scheda da giudicare; si aggiunge quando serve. (2) Un test riscontra sulla tabella del PRD la CA, la Des massima, la penalità di prova e il fallimento arcano dei sei scudi di R-246: coincidono tutti.
- **Verifica:** `test_classe_armatura.py` verde (22), il test sul PRD si salta se la cache manca; 0 schede in più.
- **Esito del regolista a freddo:** non fatto, perché non cambia nessun dato; il riscontro è meccanico sul PRD.
- **Questioni aperte:** il calcolo del carico (capacità per Forza, quadrupedi, effetti sulla velocità) se una scheda o il motore lo chiederanno.

### MS-0417 · 2026-12-11 · R-249: i nomi italiani dei talenti mitici e degli incantesimi con la barra, da Golarion Insider

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-249
- **Temi:** pf1e talenti incantesimi nomi italiani golarion mitici lessico
- **Origine:** thread «Completare le regole PF1e per la v1.2.0», elenco del coordinatore dell'11/12 01:59, quarto punto («nomi italiani di talenti e incantesimi da Golarion»); pagine salvate a mano da Jfs il 10/12 (il sito ha un controllo anti-bot: non si aggira).
- **Testo:** il lessico `lessico_it_pf1.tsv` (già preso da Golarion il 7/11) copre 1060 talenti su 1227 e 1480 incantesimi su 1536. Letta di nuovo la colonna «Nome Originale» delle due pagine, non c'è nessun conflitto con quei nomi e non c'è nessun nome in più per i talenti non mitici. I 162 talenti mitici senza nome sono esclusi dal lessico di proposito (il nome inglese coinciderebbe con quello di base): le righe di tipo «Mitici» danno 159 nomi, abbinati per nome originale a «<originale>, Mythic». Otto incantesimi erano già nel lessico con la barra scritta in altro modo e si perdevano per un confronto troppo stretto.
- **Decisioni:** (1) i nomi mitici stanno in un file a parte (`talenti_mitici_it.toml`, chiave propria, generato) e non nel lessico, che non si tocca. (2) `nome_inglese` prova prima il nome intero, poi quello senza la scelta fra parentesi: senza questo «Acrobatico (Mitico)» si leggeva come «Acrobatico». (3) Il generatore dell'elenco degli incantesimi confronta senza maiuscole né punteggiatura.
- **Verifica:** `test_talenti_mitici_it_pf1e.py` (6) e le suite di talenti, incantesimi, riferimento e verifica verdi; `estrai_nomi_mitici_pf1e.py --check` e `estrai_prd_pf1e.py --check` verdi; su tutto il repo 143 schede, 5 violazioni, 228 non verificabili prima e dopo: 0 schede in più.
- **Esito del regolista a freddo:** non fatto: sono nomi, abbinati per nome originale e solo se univoci; l'unico numero che cambia è il conto dei nomi, fissato da un test.
- **Questioni aperte:** 8 talenti e 48 incantesimi senza nome italiano; «Open/Close» ora è «Aprire/Chiudere» (la prima delle due righe del lessico).

### MS-0418 · 2026-12-11 · R-250: l'impugnatura delle armi PF1e dei libri e la Forza nel danno a distanza

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-250
- **Temi:** pf1e armi impugnatura forza distanza danno verifica_scheda
- **Origine:** thread «Completare le regole PF1e per la v1.2.0», elenco del coordinatore dell'11/12 01:59, quinto punto («armi: nomi mancanti, impugnatura, bonus di Forza a distanza»).
- **Testo:** nelle tabelle del PRD il primo gruppo di armi sta nella cella di testa e non in una riga a una cella: 17 armi dei libri non avevano l'impugnatura e ora sono 3. Il regolista a freddo ha trovato che «Two-Handed Ranged Weapons (Heavy Weaponry)» della Technology Guide dava «due mani» (Forza ×1,5) invece di «distanza»: corretto, 5 armi. La Forza nel danno a distanza segue il PRD: da lancio per intero (Core, «Thrown Weapons»; atlatl, kestros e halfling sling staff lo dicono con le stesse parole), nessuna per i proiettili («cannot apply his Strength modifier… unless it's a sling or a specially built composite…», Ultimate Equipment).
- **Decisioni:** (1) `forza_distanza.toml` elenca solo armi su cui il PRD dice qualcosa; le altre restano non giudicate. (2) INFERRED dichiarati: amentum e throwing shield (da lancio per regola generale), le armi da fuoco (proiettili, nessuna Forza per deduzione dalla regola generale: «Firearm Rules» non nomina la Forza). (3) Il confronto con i nomi del Core nel generatore non si cambia: le armi duplicate hanno numeri uguali e il Core vince nella tabella; cambiarlo sposterebbe i nomi italiani di R-233.
- **Verifica:** `test_armi_impugnatura_forza_pf1e.py`, `test_danno_pf1e.py`, `test_danno.py`, `test_armi_nomi_it_pf1e.py`, `test_riferimento_plugin.py` verdi; `estrai_armi_pf1e.py --check` verde; su tutto il repo 143 schede, 5 violazioni, 228 non verificabili prima e dopo: 0 schede in più.
- **Esito del regolista a freddo:** impugnatura delle 14 armi nuove confermata sul PRD; errore vero sulle 5 armi pesanti della Technology Guide, corretto; balestre confermate; amentum, throwing shield e armi da fuoco non dimostrati, marcati INFERRED nel file.
- **Questioni aperte:** 118 armi senza nome italiano; brass knuckles, sea-knife e jolting dart senza impugnatura; il generatore non esclude i nomi del Core scritti con la virgola.

### MS-0419 · 2026-12-11 · R-251: le difese PF1e che restano non sono una lacuna delle schede del repo

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-251
- **Temi:** pf1e difese immunita resistenza elementale verifica_scheda
- **Origine:** thread «Completare le regole PF1e per la v1.2.0», elenco del coordinatore dell'11/12 01:59, sesto punto («le difese che restano»).
- **Testo:** su tutto il repo (143 schede) nessuna violazione e nessun non verificabile ha `verifica = difese`; i non verificabili sono 133 `numeri`, 42 `grado_di_sfida`, 11 `incantatori`, 11 `talenti`, 10 `prestigio`, 5 `creatura_base`, 4 `abilita`, 4 `ricchezza`, 3 `caratteristiche`, 2 `velocita`, 2 `numero_talenti`, 1 `psionici`. Le difese PF1e scritte nel repo sono quelle di Karkator, nell'appendice del Giardino PF1e: RI 26, RD 10/magia, resistenza 10 ad acido, elettricità, freddo e fuoco, immune al veleno. Sono numeri del mostro (un aboleth mastodontico con il Cuore), non regole di razza, e il verificatore le legge senza rilievi.
- **Decisioni:** (1) nessun dato nuovo: sarebbe codice senza una scheda che lo chieda. (2) I residui di R-231 restano scritti nel nodo: sottotipo elementale (il PRD dà immunità a sanguinamento, paralisi, veleno, sonno e stordimento; `_immunita_del_tipo` legge il tipo prima della parentesi, dove il sottotipo non sta), resistenza all'energia di razza (nessun lettore), immunità a Tempra, danni fisici e sguardi.
- **Verifica:** `test_difese_pf1e.py` verde; misura sul repo raggruppata per `verifica`: 0 voci `difese`.
- **Esito del regolista a freddo:** non fatto: nessun dato cambia.
- **Questioni aperte:** se una scheda PF1e nuova scrive un elementale, un tiefling o un aasimar, il lettore di difese va esteso a sottotipi e resistenze di razza.

### MS-0420 · 2026-12-11 · R-252: lo svirfneblin ha la velocità, i linguaggi delle razze ARG restano fuori

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-252
- **Temi:** pf1e razze arg movimento linguaggi svirfneblin
- **Origine:** thread «Completare le regole PF1e per la v1.2.0», elenco del coordinatore dell'11/12 01:59, settimo punto («razze ARG con dati mancanti»).
- **Testo:** i «Racial Traits» dello svirfneblin non hanno una voce di velocità; la sua scheda di razza (race builder, book-arg.db) scrive «Base Speed Slow», e la voce generica «Slow Speed» dice «base speed of 20 feet». `razze_arg_pf1e.py` ora legge la qualità dalla scheda e il numero dalla voce generica: `movimento.toml` passa da 35 a 36 razze. Lo svirfneblin è Piccolo e gnomo, quindi l'armatura lo rallenta come al gnomo (20).
- **Decisioni:** (1) velocità dal PRD, non inventata. (2) I linguaggi di 16 razze restano fuori: il PRD li dà, ma i nomi di scheda di Aquan, Auran, Ignan, Terran, Abyssal, Aboleth e delle lingue di razza non sono nel repo, e senza il nome una scheda scritta in italiano darebbe falsi rilievi; changeling, suli e tiefling hanno una scelta. (3) Nessuna scheda del repo nomina queste razze: 0 schede in più.
- **Verifica:** `--check` dei tre estrattori a 0; test velocita, mdl, linguaggi e riferimento verdi (23).
- **Esito del regolista a freddo:** non fatto: cambia una sola velocità, derivata da due voci del PRD, e nessuna scheda la usa.
- **Questioni aperte:** per i linguaggi servono i nomi di scheda delle lingue (in italiano da Golarion o dal wiki), da fissare con Jfs se una scheda di quelle razze entra nel repo.
### MS-0421 · 2026-12-10 · R-139: `--colloca` dice dove entra una richiesta, in due modi: base (BM25 e Naive Bayes, stdlib) e completo (dieci voti standard, unstable)

- **Data:** 2026-12-10
- **PR:** #789
- **ADR:** ADR-0180
- **Nodo:** R-139
- **Temi:** colloca bm25 naive-bayes soglia validazione-incrociata piano-ripresa platt conforme incertezza strati modo-completo s10 sklearn bm25s mapie embedding
- **Origine:** nodo R-139 (Jfs, 2/12, 13:42), catena sviluppatore e autore-documenti. Dopo la prima versione (BM25, soglia 0,80) Jfs ha chiesto di ridurre gli errori di collocazione con tecniche della comunità applicabili in modo deterministico. Il numero MS è provvisorio: lo rinumera il coordinatore al via. Il banco per rifare le misure è in `/mnt/project-files/colloca-banco-2026-12-10/` (`LEGGIMI.md`), fuori dal repo.
- **Testo:** `piano_ripresa.py --colloca "<testo>"` fonde due voti in stdlib sul titolo e la Chiusura di ogni nodo (parole ridotte a 6 caratteri). Il primo è Okapi BM25 (k1 1,5, b 0,75), dove i tre vicini votano l'ondata. Il secondo è Complement Naive Bayes (alpha 1, TF-IDF sublineare, identico a scikit-learn a 1e-15) addestrato sulle ondate. Il punteggio di ogni ondata è la media dei due; l'ondata consigliata è il massimo e la fiducia è quel massimo (una versione intermedia teneva l'ondata del Naive Bayes e dava fiducia 0 se il BM25 votava un'altra: 102 giuste, 72 automatici, 58 giusti, quasi uguale; si è passati alla media perché dà un punteggio a ogni ondata, che servono alla calibrazione e all'insieme conformale). Da 0,44 esce 0 con azione `aggiungi`, sotto esce 3 con azione `card`. La soglia è la mediana delle soglie di una validazione incrociata (10 pieghe per 20 semi, bersaglio di precisione 0,80); `--colloca-misura` la stampa (`soglia_cv` e `cv` nel JSON). Non scrive nel piano. Questo è il **modo base**. Il **modo completo** (S10, aggiunto dopo la seconda domanda di Jfs, più sotto) è un secondo motore, scelto da `--colloca-modo`; il base è il ripiego.
- **Misura:** richiesta = titolo del nodo (o prime 15 parole della Chiusura, secondo insieme), ogni nodo provato senza se stesso, 170 nodi del piano del 10/12. AURC = area sotto la curva precisione-copertura. Baseline = BM25 con prefisso a 6 caratteri, voto dei 3 vicini: ondata giusta 57,6% sui titoli e 55,9% sulle Chiusure, AURC 0,713 e 0,664, copertura a precisione 0,80 con soglia per validazione incrociata 38% e 40%. Script finale (`python3 scripts/piano_ripresa.py --colloca-misura`): ondata giusta 100 (59%) contro la base del 36% (sempre l'ondata I); sopra 0,44 gli automatici sono 71 (42%) e i giusti 58 (82%); validazione incrociata soglia mediana 0,44, copertura fuori campione 43%, precisione 78%. Sui 58 nodi del 2/12 (`--solo-dal 2026-12-02`): ondata giusta 66% contro la base del 67%, 27 automatici (47%), 23 giusti (85%). Prima (BM25 e soglia 0,80): 99 su 170 (58%), 59 automatici (35%), 49 giusti (83%). Guadagno netto: sette punti di copertura in più e due di precisione in meno, sul corpus dove le tecniche sono state scelte. Con la fusione adottata, AURC 0,783 e 0,767; fuori campione copertura 43% e 45% contro 38% e 40% del BM25, precisione 78% e 79%.
- **Confronti** (titoli / Chiusure; ondata giusta, AURC):

| Tecnica | Ondata giusta | AURC | Esito |
|---|---|---|---|
| BM25, prefisso a 6 caratteri (baseline) | 57,6% / 55,9% | 0,713 / 0,664 | base |
| Snowball italiano con stop-word | 58,8% / 57,6% | 0,717 / 0,685 | non adottato: guadagno dentro il rumore (IC95 della differenza di precisione al 35% di copertura [−0,07; +0,08] / [−0,07; +0,10]); vuole `snowballstemmer`, Python puro e BSD ma non stdlib |
| BM25F con pesi per campo | fino a 62,4% sui titoli, 54,1% sulle Chiusure | 0,762 / 0,595 | scartato: non regge sul secondo insieme |
| TF-IDF a caratteri 3-5 | 58,8% / 58,2% | 0,713 / 0,633 | scartato |
| RRF snowball + caratteri | n.d. | 0,718 / 0,665 | scartato: nessuna fusione ha un IC95 che esclude lo zero |
| RRF prefisso + caratteri | n.d. | 0,747 / 0,663 | scartato |
| RRF snowball + embedding e5 | n.d. | 0,735 / 0,702 | scartato |
| Voto kNN, k=1 e 2 | 52,9% | n.d. | peggio; k=3, 5 e 8 stanno fra 57% e 60% e non si distinguono, tenuto k=3 |
| RM3 (pseudo-relevance feedback) | 55,9% con 3 documenti, 50,6% con 5 | n.d. | scartato: peggiora (p=0,04) |
| paraphrase-multilingual-MiniLM-L12-v2 | 45,9% / 41,8% | n.d. | peggio del BM25 (p=0,01) |
| multilingual-e5-small | 61,8% / 52,9% | n.d. (con RRF su BM25: 0,735 / 0,702) | non adottato: torch CPU, circa 470 MB di modello, non stdlib, non deterministico fra versioni di libreria |
| Rocchio | 58,2% / 55,3% | 0,725 / 0,689 | peggio del BM25 |
| LinearSVC su n-grammi | 61,8% / 60,0% | 0,801 / 0,750 | non adottato: IC95 della differenza di AURC [+0,006; +0,137] sui titoli e [−0,043; +0,105] sulle Chiusure; richiede scikit-learn e 22 s |
| Complement Naive Bayes, prefisso 6, alpha 1 | 60,0% / 57,1% | 0,774 / 0,761 | differenza di AURC sul BM25 +0,061 / +0,097 (IC95 [−0,017; +0,102] / [−0,025; +0,114]); con alpha 0,1, 0,3 e 1 il segno è positivo su entrambi gli insiemi; portabile in stdlib |
| Naive Bayes + BM25 (adottata) | n.d. | 0,783 / 0,767 | adottata |

- **Fusioni a quattro voti** (richiesta di Jfs del 10/12 15:59, «aggiungi la tecnica se migliora»; titoli / Chiusure; `run9.py` nel banco): alla fusione adottata si aggiungono l'SVM lineare a n-grammi di caratteri e/o il kNN su embedding multilingual-e5-small. AURC adottata 0,783 / 0,767; con SVM 0,785 / 0,763; con e5 0,807 / 0,777; con entrambi 0,816 / 0,779. Differenza di AURC sull'adottata, IC95: con entrambi [+0,005; +0,063] / [−0,018; +0,045], con e5 [−0,008; +0,059] / [−0,021; +0,046]. Copertura fuori campione a precisione 0,80: adottata 43% / 45%; con entrambi 51% / 41%. Il segno non è lo stesso sulle due serie e l'intervallo esclude lo zero solo sui titoli: non adottate. Costo che resterebbe: scikit-learn, torch CPU, circa 470 MB di modello e tempi da decine di secondi. La regola per riconsiderarle: IC95 della differenza sopra zero su entrambe le serie, su richieste reali.
- **Limiti:** nessuna differenza è significativa a IC95. La scelta della fusione è fatta sullo stesso corpus su cui si misura, senza un insieme di verifica a parte; alpha è il default di scikit-learn, provati 0,1, 0,3 e 1. L'ondata `Padre` è un'etichetta tematica rumorosa, quindi il massimo ottenibile è basso. Le richieste di prova sono titoli e Chiusure di nodi, non richieste reali. I confini del tipo (espansione da 0,30, ramo nuovo sotto 0,10 sul punteggio normalizzato) non sono misurati.
- **Metodo di misura nuovo** (richiesta di Jfs del 10/12 16:04, «somma delle tecniche»; `anal.py` e `anal2.py` nel banco): selezione in avanti e all'indietro con validazione incrociata annidata (10 pieghe per 5 semi, combinazione e soglia scelte solo sul training) e strati cumulativi sulla adottata. Ricerca in rete: SetFit (embedding più testa, few-shot), stacking e calibrazione di scikit-learn (`StackingClassifier`, `CalibratedClassifierCV` con Platt o isotonica), predizione conforme di MAPIE (split conformal LAC e APS, copertura marginale garantita sotto scambiabilità); non applicabili a una richiesta nuova la propagazione di etichette sul grafo delle dipendenze e le caratteristiche dai file toccati o dal nodo padre. Quindici voti in leave-one-out, probabilità sulle nove ondate: Naive Bayes (prefisso, Snowball, n-grammi), BM25 kNN, BM25F kNN, n-grammi kNN, RRF kNN, RM3 kNN, Rocchio, SVM lineare (parole e n-grammi), regressione logistica sulle parole, regressione logistica su e5, kNN su e5-small e su MiniLM; due serie di richieste, titolo e prime 15 parole della Chiusura. AURC titoli / Chiusure (differenza dalla adottata, IC95): adottata 0,749 / 0,751; selezione 0,776 / 0,744 ([−0,095; +0,029] / [−0,181; −0,043]: instabile, ogni piega sceglie voti diversi, e peggiora sulla seconda serie); media dei 15 voti 0,806 / 0,760 ([+0,023; +0,080] / [−0,018; +0,035]); stacking con regressione logistica 0,785 / 0,748 ([−0,014; +0,076] / [−0,038; +0,047]), sulla selezione 0,755 / 0,650. Strati cumulativi sulla adottata (AURC pooled 0,774 / 0,766): più n-grammi kNN, Rocchio e BM25F (stdlib) 0,798 / 0,753 ([+0,002; +0,046] / [−0,044; +0,016]); più dodici voti con scikit-learn 0,805 / 0,764 ([+0,009; +0,053] / [−0,030; +0,025]); più embedding (torch CPU, circa 470 MB, decine di secondi) 0,825 / 0,775 ([+0,023; +0,080] / [−0,018; +0,035]). Un voto alla volta sulla adottata (ΔAURC titoli / Chiusure): kNN e5 +0,033 / +0,011, MiniLM +0,039 / −0,021, regressione logistica su e5 +0,031 / −0,004, BM25F +0,017 / −0,015, SVM a n-grammi +0,010 / −0,003. Conclusione: nessuno strato dà un intervallo sopra zero su entrambe le serie; gli strati aiutano sui titoli e sulle Chiusure non cambiano niente di misurabile; scartati per il costo (scikit-learn, torch, modelli, tempi, non deterministico fra versioni). Si riconsiderano se, su richieste vere, l'IC95 della differenza di AURC sta sopra zero su entrambe le serie. Risultati completi: `RISULTATI-selezione-annidata.txt` e `RISULTATI-strati-ablazione-calibrazione.txt` nel banco.
- **Incertezza** (ora nel codice, richiesta di Jfs): calibrazione di Platt della fiducia (a 6,7, b −2,5): errore di calibrazione atteso su cinque classi 0,150 → 0,039 fuori campione (10 pieghe per 5 semi), Brier 0,231 → 0,211; senza calibrazione la fiducia è troppo bassa (media 0,44 contro il 59% di ondate giuste). Insieme conformale LAC (alpha 0,2, q 0,94): copertura fuori campione 81% contro l'80% attesa, 2,11 ondate in media, 29% di insiemi con una sola ondata. Collocazioni dubbie (sotto soglia, in card): 58% dei 170 nodi; di quelle sopra soglia sbaglia ondata il 18%. Sui 58 nodi del 2/12: ondata giusta 66% contro base 67%, automatici 27 (47%), giusti 23 (85%), calibrazione 0,222 → 0,158 (campione piccolo), dubbie 53%. Le costanti si ricalcolano da `--colloca-misura` e il test fallisce se si allontanano.
- **Modo completo (S10)** (richiesta di Jfs del 10/12 a banco chiuso: «se usiamo la versione con i tool e gli applichiamo la migliore combinazione che avevamo trovato, i numeri migliorano? l'hai provato? ha senso?»; `scripts/colloca_ml.py`, misure in `plans/esperimenti/colloca-adozione-2026-12-10/MISURE-modo-completo.md`): media a pesi uguali di dieci voti standard, Complement NB su parole (scikit-learn, prefisso 6, alpha 1) e su caratteri (char_wb 3-5, alpha 0,3), kNN con BM25 (bm25s, tre vicini), kNN a n-grammi di caratteri, LinearSVC su parole e su caratteri (softmax dei punteggi), regressione logistica sulle parole (C 20), regressione logistica su multilingual-e5-small (C 10), kNN su e5 e kNN su paraphrase-multilingual-MiniLM-L12-v2 (cinque vicini, peso exp(20·similarità)); nessuno usa Snowball. Librerie scikit-learn 1.9.1, bm25s 0.3.17, MAPIE 1.6.0, sentence-transformers 6.3.0, torch 2.15.0+cpu; modelli alle revisioni 614241f6 e e8f8c211, da cache locale, mai scaricati a runtime; un thread, semi fissi, due esecuzioni danno lo stesso JSON. Costanti dalla procedura del base sul modo completo, serie titolo: soglia 0,36, Platt a 8,0 e b −2,6, q conforme 0,86. `--colloca-modo auto` usa il completo se librerie e modelli ci sono, altrimenti il base con il motivo in `ripiego`; `completo` forzato senza il necessario esce 2. Misura (170 nodi, leave-one-out, IC95 per ricampionamento dei nodi): serie titolo, base contro completo: ondata giusta 100 (59%) contro 111 (65%); AURC 0,774 contro 0,830, differenza +0,055 [+0,020; +0,093]; 16 giuste guadagnate e 5 perse, p del segno 0,027; automatici 71 (42%, 58 giusti, 82%) contro 101 (59%, 82 giusti, 81%); validazione incrociata (10×20, bersaglio 0,80) soglia 0,44, copertura 43%, precisione 78% contro soglia 0,36, copertura 60%, precisione 80%; errore di calibrazione 0,150 → 0,039 contro 0,224 → 0,033, Brier 0,231 → 0,211 contro 0,240 → 0,190; conformale all'80%: copertura 81% e 80%, ondate in media 2,11 e 1,84, singoli 29% e 40%; dubbie 58% e 41%. Serie prime 15 parole della Chiusura: ondata giusta 98 contro 109; AURC 0,766 contro 0,775, differenza +0,009 [−0,026; +0,044], non credibile (17 guadagnate, 6 perse, p 0,035); con le costanti dei titoli il completo ha 96 automatici (56%) con precisione 73%, sotto il bersaglio; la validazione incrociata su quella serie sceglie soglia 0,46 e copre il 34%, contro il 43% del base: la soglia non si trasferisce. Equivalenze: bm25s dà gli stessi punteggi del BM25 in stdlib (nove cifre); MAPIE dà gli stessi insiemi del calcolo a mano in tutte le 50 pieghe delle due serie (un primo confronto diceva «diverso» in 3 casi su 850: il confronto a mano scriveva `s >= 1 − q`, che perde un pareggio per l'arrotondamento; nella forma `1 − s <= q` coincidono sempre). Tempi: circa 30 s a richiesta a freddo contro 0,13 s; una misura circa 76 s con un thread (senza limitare i thread, 247 s da sola e 34 minuti di CPU a testa con due insieme, perché gli OpenMP di scikit-learn e torch si contendevano i core). Costo: circa 220 MB di wheel e 941 MB di pesi. Canale unstable (ADR-0099).
- **Strati sul completo** (richiesta di Jfs, `run10.py` e `RISULTATI-strati-su-S10.txt` nel banco; combinazioni fisse, validazione annidata 10 pieghe per 5 semi per soglia, Platt e q): a S10 si sono aggiunti la combinazione adottata NB+BM25 con peso 2 o 3 (come due voti e come regola «concordano»), uno alla volta Snowball, BM25F, RM3, RRF e Rocchio, e i cinque insieme. Titoli: AURC fra 0,818 e 0,831 contro 0,830 di S10, differenze fra −0,011 e +0,001, tutti gli IC95 contengono lo zero (NB+BM25 peso 3: [−0,024; +0,000]); tutti e cinque insieme 0,825 [−0,020; +0,012]. Chiusure: 0,773-0,783 contro 0,774, l'unico con estremo a zero RM3 (+0,008 [+0,000; +0,016], che sui titoli vale −0,001). Platt e conformale: l'ordine dei casi è identico in tutte le 50 pieghe (AURC per piega con e senza Platt 0,8118, pendenza minima 6,94), l'errore di calibrazione sui titoli scende da 0,224 a 0,038 e il Brier da 0,240 a 0,192; la soglia scelta sulla fiducia grezza o su quella calibrata dà la stessa copertura (59%) e la stessa precisione (80%); conformale LAC al 90%: copertura 90,5%, 3,68 ondate; all'80%: 80,9%, 1,92. Conclusione: gli strati non migliorano il completo, che contiene già quello che davano; Platt e conformale cambiano la calibrazione, non l'ordine. La selezione avanti e indietro annidata resta scartata (instabile: sui titoli LinearSVC sui caratteri in 44 pieghe su 50, MiniLM in 37, e5 in 27; sulle Chiusure [−0,181; −0,043]).
- **Preferenza di Jfs:** gli standard di fatto della comunità prima di una soluzione nostra (regola del 2026-11-08); per questo il completo usa scikit-learn, bm25s, MAPIE e sentence-transformers invece di riscrivere i pezzi.
- **Documentazione:** [ADR-0180](adr/ADR-0180-la-collocazione-delle-richieste-e-la-media-di-dieci-voti-standard-con-il-modo-base-come-ripiego.md), `docs/explanation/COLLOCAZIONE-DELLE-RICHIESTE-PERCHE.md` (perché e limiti), `docs/how-to/GUIDA-MISURA-COLLOCA.md` (installazione dei due modi, come si rifà la misura e si ricalcolano le costanti di ciascuno, anche con il banco), `docs/reference/RIFERIMENTO-PIANO-DI-RIPRESA.md` (comandi, costanti per modo, campi dell'uscita).
- **Seguito: hook, card e registro** (commit ddc73778, stesso nodo; la richiesta di Jfs del 2/12 diceva «hook, card, percentuale»). `--hook-prompt` su `UserPromptSubmit` (`.claude/settings.json`) chiama `colloca` in modo base con timeout di 5 s alla prima richiesta di un thread e **suggerisce** ondata, tipo, prossimo id e il comando `--colloca-esito`; sotto soglia dice «dubbio» e rimanda a `--colloca-card`; esce sempre 0. `HOOK_COLLOCA_AZIONE` vale `suggerisce` (o `spento`; `scrive` è riservato e vale spento); interruttori `COLLOCA_HOOK=spento`, `PIANO_RIPRESA_OFF=1`, `.piano-off`. **Scelta rimasta a Jfs:** la card sull'hook (cmsg_019sykApdKEBBe8D8NJyiFEG7YYzJN7ekx8fcfW16EZ9gw) è senza risposta e si è implementata solo la versione consigliata, quella che suggerisce: nei documenti è uno stato, non una decisione presa. Perché solo suggerisce: sopra soglia il base sbaglia ondata nel 18% dei casi e i numeri liberi li prenotano anche le PR aperte. Perché solo il base nell'hook: il completo, circa 30 s, supera i 5 s. `--colloca "T" --colloca-card` dà testo e JSON della card (prime tre posizioni dell'insieme conformale con la probabilità, la prima consigliata, opzione «la colloco io a parole»), non posta niente, e il campo `card` è nel `--json`. Il registro `plans/colloca-esiti.jsonl` (solo in coda; richiesta breve di al più 12 parole e 100 caratteri, senza indirizzi, link, `@nome`, id di card e numeri lunghi, perché il repo è pubblico) ha `--colloca-registra`, `--colloca-esito ID ONDATA` e `--colloca-esiti`, che dà la percentuale di automatiche giuste con esito noto, le card con la consigliata giusta e i senza esito; la riga «Collocazioni automatiche (R-139)» è nel job `lunedi` di `piano.yml`. Misura: `test_piano_ripresa.py` 149 passati e 7 saltati (21 fra `CollocaCard`, `CollocaRegistro`, `CollocaHook`); il registro è vuoto, la percentuale oggi dice «nessuna collocazione registrata». Nodo: criteri hook, card e percentuale spuntati (6 su 9, 67%); restano aperti l'hook in un thread vero, il registro alimentato e portato su main, la risposta di Jfs. Documentazione: riferimento (ordine in `main()`, campi del registro, uscite), spiegazione (sezione «L'hook, la card e il registro»), guida (esito e lettura), ADR-0180 (sezione sul seguito), manifest e `docs/tools/`.
- **Hook che scrive sopra la soglia** (commit 16995d1c, stesso nodo; risposta di Jfs alla card cmsg_019sykApdKEBBe8D8NJyiFEG7YYzJN7ekx8fcfW16EZ9gw il 10/12: «fai tutte le prove e poi modifica se riesce a individuare decentemente invece di suggerire»; il coordinatore: sopra l'80% di precisione l'hook colloca da solo, sotto suggerisce e resta la card). `HOOK_COLLOCA_AZIONE` vale ora `soglia` (predefinito), con `suggerisce` e `spento` come prima; `COLLOCA_HOOK=suggerisce` torna indietro. Due soglie nel base: 0,44 suggerisce (precisione fuori campione 78%, non arriva all'80%), 0,60 scrive (`SOGLIA_COLLOCA_SCRIVI`, bersaglio della validazione incrociata annidata 0,90): precisione fuori campione 85% sui titoli (IC95 [0,73; 0,95]) e 87% sulla Chiusura15 ([0,76; 0,96]), copertura 20-22%; serie nuova `--serie fonte` (84 nodi) 8 su 8, [0,68; 1,00]. Il completo non scrive (`None`). **La precisione di almeno 0,80 non è dimostrata:** i limiti inferiori degli IC95 stanno sotto; il predefinito resta perché la stima puntuale è sopra e la scrittura si annulla. Leave-one-out sui 170 nodi, base: da 0,44 sono 72 nodi (42%), 58 giusti (81%); sopra 0,60 sono 28 (16%), 26 giusti (93%, [0,77; 0,98]) sui titoli e 25 (15%), 24 giusti (96%) sulla Chiusura15, cifre ottimistiche perché la soglia è scelta sugli stessi dati; scritti dall'hook (sopra 0,60 senza «espansione») 18 nodi (11%), 16 giusti (89%, [0,67; 0,97]), 2 sotto l'ondata sbagliata; 20 (12%), 20 giusti (100%, [0,84; 1,00]) sulla Chiusura15; circa una richiesta su dieci scritta, circa una scrittura su dieci o venti sbagliata; 0,11-0,14 s. Condizioni di scrittura: prima richiesta del thread con `session_id`, nessun nodo citato o dichiarato, fiducia da 0,60, tipo non «espansione», piano in git senza modifiche non committate, stessa richiesta non già collocata oggi, `controlla` senza errori nuovi; altrimenti ripristino byte per byte e ripiego sul suggerimento. Nodo scritto: `[ ]`, Padre l'ondata, Resp «thread (da assegnare)», Milestone `da-collocare`, `Collocato-da: hook C-…`, Chiusura e Misura «da scrivere dal thread», senza Visto, Budget né Thread; registro con azione `scritto`; si annulla con `git checkout -- plans/PIANO-RIPRESA-ORCHESTRATA.md` o `git revert`. Prova in Claude Code 2.1.341 non autenticato: `session_id` sempre presente, `additionalContext` in trascrizione come `hook_additional_context`. Test: `CollocaHookSoglia` (20) e `CollocaMisuraScrittura` (4). Perché due soglie e perché reversibile: spiegazione, sezione «L'hook, la card e il registro». Nodo: criteri spuntati il predefinito che scrive, la prova dell'hook in Claude Code e la risposta di Jfs.
- **Limiti del seguito:** non è visto che il modello USI l'`additionalContext`; il `.claude/settings.json` del repo non è letto dalla sessione headless e gli hook arrivano da `~/.claude/settings.json`, generato da `claude-progetto.sh` all'avvio del container, quindi va rigenerato dopo la modifica (anche per i thread nuovi finché la PR non è su main), e il difetto di `claude-progetto.sh` non è corretto (fuori perimetro); nei thread di progetto il primo messaggio arriva come riga `isMeta` (ADR-0153) e l'hook scatta sul primo messaggio digitato dopo; su richieste in linguaggio naturale a 0,60 scrive di rado (due prove, fiducia 0,39-0,41, nessuna scrittura); il corpus è il piano stesso; l'R-nnn libero non vede le PR aperte (la CI prende l'id doppio); il completo non è misurato a 0,60; il registro si sporca nel checkout del thread e arriva su main solo se qualcuno lo committa (chi, da decidere); nessuno chiama `--colloca-esito` da sé alla nascita del nodo (aggancio in `--visto` o nella sveglia, lavoro separato); le probabilità delle opzioni non consigliate nella card sono stime non validate; i nomi propri in chiaro nella richiesta breve restano.
- **Aperte:** l'hook provato in un thread autenticato (che l'agente usi la collocazione), il registro alimentato da sé e portato su main, e la rigenerazione degli hook con `claude-progetto.sh`. La risposta di Jfs alla card c'è (10/12). Il completo resta unstable: per testing mancano la misura su richieste vere, con costanti per ciascuna serie, e l'ok del DM. Non misurati: i confini del tipo (espansione da 0,30, ramo nuovo sotto 0,10) per nessuno dei due modi, e il completo sui 58 nodi del 2/12. Il corpus è il piano stesso e le soglie sono scelte sulla stessa misura che le valuta. Nota per lo sviluppatore: il commento di `scripts/piano_ripresa.py` dice «circa quattro minuti per serie» per la misura del completo, la misura qui è circa 76 s; e `scripts/binari.py` descrive sentence-transformers come «terzo strato… ADR-0180 lo scarta», ora superato. Il nodo resta `[ ]` e senza Visto.

### MS-0422 · 2026-12-10 · R-139: adozione in unstable delle dipendenze del modo completo di `--colloca`, con licenze lette, embedding compresi

- **Data:** 2026-12-10
- **PR:** #789
- **ADR:** ADR-0180 (rapporto), ADR-0099 (canale), ADR-0037 (eccezioni)
- **Nodo:** R-139
- **Temi:** colloca dipendenze licenze sha256 unstable bm25s mapie sentence-transformers e5 minilm
- **Origine:** nodo R-139, richiesta di Jfs di usare gli standard della community per il modo completo di `--colloca`. Dopo il banco, la richiesta chiede di adottare in unstable le librerie già provate.
- **Testo:** licenze lette nei file LICENSE delle wheel (MIT per bm25s; BSD-3-Clause per mapie e scikit-learn; Apache-2.0 per sentence-transformers; BSD in stile PyTorch per torch) e nelle card dei modelli (MIT per e5-small, Apache-2.0 per MiniLM): tutte compatibili, nessuna da fermare. Versioni fissate: scikit-learn resta 1.9.1 (CI, ADR-0154); torch passa da `>=2.5` a `==2.15.0+cpu`; bm25s e mapie entrano in `requirements-completo.txt` come unstable, come spaCy; sentence-transformers entra come unstable. Nella prima versione di questa voce gli embedding erano «sospesi»; col modo completo (MS-0421) fanno parte dei dieci voti e sono adottati in unstable, senza promozione a testing.
- **Misura:** sha256 delle wheel e dei pesi (e5 1a55775f…, MiniLM eaa086f0…), verificati scaricando i pesi: 470,6 MB ciascuno in circa 6 s. Dettagli in `plans/esperimenti/colloca-adozione-2026-12-10/MISURE.md`.
- **Aperte:** hash dei transitivi da bloccare (A3 di AMBIENTE); promozione a testing del modo completo (misura su richieste vere e ok del DM). Chiuse dopo la prima stesura: la misura con scikit-learn 1.9.1 (è con quella che sono fatte le cifre del completo) e il codice di `--colloca` (`scripts/colloca_ml.py`). Costo del modo completo: circa 220 MB di wheel e 941 MB di pesi; circa 30 s a richiesta.

### MS-0423 · 2026-12-11 · R-244, prestigi: i requisiti narrativi li dichiara la scheda

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-244
- **Temi:** prestigio requisiti-speciali non-verificabili
- **Origine:** Jfs 11/12 05:48 («per le classi di prestigio e i requisiti puoi usare i siti, sia 3.5 sia PF1e») e card dell'11/12 05:50, «Sì, una riga nella scheda (consigliata)».
- **Testo:** verificato sui siti: blackguard (d20srd.org: contatto pacifico con un esterno malvagio), Martello di Moradin (realmshelps.net e dndtools.net: regione, divinità, appartenenza), deep diviner (arkalseif e realmshelps: nessun requisito speciale; i gradi di Knowledge (Underdark local) sono 8 per PCGen e arkalseif, 5 per realmshelps: si tiene 8). I dati correggono due conti (deep diviner 1 → 0, Martello 4 → 3). Il verificatore legge la riga «> Requisito speciale (Classe): voce; voce»: tante voci quanti i requisiti non numerici chiudono il non verificabile, meno restano «N su M». Cinque schede la portano (due assassini e Vreek, la Guardia Nera di Abbathor, Rurik), ognuna con l'INFERRED per il fatto che il repo non racconta.
- **Misura:** su tutto il Bestiario 0 violazioni, non verificabili 128 (main 134).
- **Non fatto:** i quattro «gradi» di prestigio (drow assassina, Guardia Nera di Abbathor, Zin'thara, dovil runecaster): le schede non hanno una riga delle abilità, la build è del lotto F. Gli INFERRED delle cinque righe aspettano il DM.

### MS-0424 · 2026-12-11 · R-218, lotto F: quattro schede a build legale, due falsi scarti

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-218
- **Temi:** build-legale falsi-scarti non-verificabili
- **Origine:** ordine del coordinatore del 10/12 sera, regola di Jfs del 10/12 (scarti: build legale, mai eccezioni).
- **Testo:** la sacerdotessa drow aveva quattro talenti, non tre: il lettore si fermava alla parentesi «[Private — Complete Divine]» di Divine Metamagic, che ora sta in fondo alla riga. Il trickster arcano ha RI 21 giusto (drow 11 + 10 livelli): il verificatore non contava i due livelli del prestigio scritti con il nome italiano, quindi `tipo:` scrive «Rogue 3 / Wizard 5 / Arcane Trickster 2» e la scheda dichiara i due requisiti speciali (mano magica e attacco furtivo +2d6, prestigi per riga, MS-0420). L'hobgoblin captain è «Fighter 8» con razza goblinoid e nota INFERRED sul dado razziale. L'arci-druido scriveva 9 m con un'armatura di pelle (media: 20 piedi): gli stivali della falcata e del balzo (SRD, 5.500 mo) la rendono legale senza toccare CA, GS e altri numeri; razza «human» segnaposto con INFERRED.
- **Misura:** su tutto il Bestiario 0 violazioni, non verificabili 124 (128 con il lotto prestigi).
- **Non fatto:** Thayan knight (prestigio di Complete Warrior) e blue psion (MM II): servono i dati della classe e della creatura base, nodo R-245. Restano quattro «gradi» di prestigio (drow assassina, Guardia Nera di Abbathor, Zin'thara, dovil) senza riga delle abilità: scriverla è una build; per Zin'thara la Danzatrice delle Ombre chiede Nascondersi 10 e Muoversi Silenziosamente 8, che da Mago non tornano al suo livello, quindi serve una scelta di Jfs.


### MS-0425 · 2026-12-10 · R-228, seguito: le CA oltre il libro si spiegano con le voci, il nido di Lhesper riparte dai nuovi razorfiend

- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0182
- **Nodo:** R-228
- **Temi:** razorfiend rhod ca libro lhesper monaco potenziamento
- **Origine:** riga del 2026-12-10 «R-228, seguito» in `plans/CHANGELOG.md`
- **Testo:** le sette schede con una CA diversa dal libro a parità di Destrezza (monaco, chierico, bladebearer, kulkorzhul, Ozyrrandion, hobgoblin regular, milizia di Rethmar) hanno nel registro l'esito `regola`: la scheda elenca bonus per bonus armatura, scudo, oggetti e classe, e `verifica_scheda` ne controlla la somma. Nessuna CA è stata abbassata. Solo il monaco non elencava le voci: ora le scrive, e il colto alla sprovvista passa da 16 a 17 (il bonus del monaco resta). La milizia di Rethmar è un guerriero 1 sul popolano 1 del libro: classe più forte a pari livelli, quindi potenziamento. Il nido di Lhesper non ha più «base» e «avanzato» in conflitto con le schede: il base è razorfiend-green-cr9 (GS 9), l'avanzato ha 3 DV in più (15 DV, GS 10, 157 pf).
- **Trovato nel repo:** `scripts/riscontro_libro.py` · `sistemi/dnd35/dati/libro_rhod.toml` · `Bestiario/mostri/monaco-pugno-del-destino-cr7.md` · `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist/Arco-Post-Hammerfist-P2-LHESPER-ENCOUNTER-RAZORFIEND-NIDO.md`
- **Solo qui:** il numero MS è provvisorio fino al via. Il libro resta in /mnt.


### MS-0426 · 2026-12-11 · R-245, blocco 2: l'archetipo Avanzato vale +1, tre schede avanzate si chiudono

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-245
- **Temi:** modelli avanzamenti grado-di-sfida non-verificabili
- **Origine:** ordine del coordinatore dell'11/12 (R-245, blocco 2), regola di Jfs del 10/12 (build legale, mai eccezioni).
- **Testo:** il PF1e «Avanzato» (monster-advancement.md: +1 al grado di sfida) è ora un modello di `[gs.modelli_gs]`: Ur-Vrax (orco avanzato, Chierico 9) vale 9+1 e il suo 10 torna; Vreek (Ladro 7 / Assassino 2) torna a 10 sul solo grado di sfida. «Volto Fantasma» (nome di Vreek) e «Assassini Spettrali» erano letti come fantasma e spettrale: ora la regola li esclude per nome. Il worg avanzato non era un archetipo ma un avanzamento per dadi vita: scritto «avanzamento a 6 DV» in fonte e titolo, la tabella dell'SRD dà 2 (worg 4 DV, GS 2, bestia magica +1 ogni 3 DV) e chiude.
- **Misura:** su tutto il Bestiario 0 violazioni, non verificabili 124 → 121 voci (67 → 65 schede). Su Vreek resta l'equipaggiamento (26.704 mo contro 12.000 della Tabella 4-23 al livello 9): toglierlo dal «non verificabile» lo farebbe una violazione, serve una card di Jfs come per Zin'thara.
- **Non fatto:** flind (base non SRD: serve il blocco MM II con fonte), loxo (base dndtools 5 DV GS 2, la scheda scrive 3 DV razziali + Guerriero 3: serve una build legale con card), ogre skullcrusher (8 DV contro 4), myconid sovereign (14 contro 6), ghost lion (fantasma PF1e su leone), ogre con innesto, Azarr-Kul, gnoll in sella: il conto non esiste nelle fonti trovate, restano dichiarati.

### MS-0427 · 2026-12-11 · Le 5 violazioni di critico del 3.5 in 10-stand-alone: scritto il critico mancante, per card di Jfs

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-253
- **Temi:** critico 10-stand-alone abbazia verifica_scheda card
- **Origine:** misura su tutto il repo (5 violazioni `numero.danno.critico`, identiche su main da R-230); card di Jfs dell'11/12 «Sì, aggiungi i 5 critici».
- **Testo:** nell'Abbazia della Rotta Sicura cinque righe di attacco non scrivevano il critico: pugnale (abbazia_rotta_sicura.md r.145, appendice_corsari_borgo.md r.151), scimitarra (appendice_b_oppressione.md r.196), lancia (r.421), balestra a mano (appendice_corsari_borgo.md r.179). Ora scrivono 19-20, 18-20, ×3 e 19-20, nella forma delle altre armi di quelle schede, anche nelle righe «Attacco» gemelle e nelle pagine .html.
- **Decisioni:** (1) solo il critico dell'SRD, nessun altro numero cambia. (2) Le pagine .html del modulo seguono i .md, perché ne ripetono il testo.
- **Verifica:** `verifica_scheda.py` sulla cartella: 0 violazioni (prima 5); `validate_standalone.py` verde.
- **Questioni aperte:** nessuna.
### MS-0428 · 2026-12-11 · R-139: l'hook di collocazione arriva ai thread già avviati, il registro ha chi lo committa e l'esito si scrive al Visto

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0180 (aggiornamento)
- **Nodo:** R-139
- **Temi:** colloca hook claude-progetto settings-utente session-start registro esiti merge-union visto
- **Origine:** nodo R-139, seguito del MS-0421. Il 10/12 l'hook era provato in un Claude Code non autenticato ma non partiva nei thread veri; lo stesso giorno restavano da decidere chi committa il registro e chi scrive l'esito. Il numero MS è provvisorio: lo rinumera il coordinatore al via.
- **Testo:** tre pezzi sullo stesso nodo. L'hook di collocazione arriva anche ai thread già avviati (riallineamento di `~/.claude/settings.json` all'avvio di sessione); il registro `plans/colloca-esiti.jsonl` ha chi lo committa e un controllo che ne esige la riga; l'esito della collocazione si scrive da solo quando `--visto` chiude un nodo scritto dall'hook.
- **Causa radice:** non era `claude-progetto.sh`, che copiava già `--hook-prompt`. Era `~/.claude/settings.json`: lo script lo scrive all'avvio del container e poi nessuno lo rilancia, quindi un hook aggiunto al repo dopo non arriva ai thread già avviati. Quello del container di questo thread era del 10/12 alle 14:21, prima della #789, con il solo hook di instradamento.
- **Correzione:** `.claude/hooks/session-start.sh`, in un container remoto dove `~/.claude/.generato-da-rumblingstone` esiste, rilancia `claude-progetto.sh` con `RS_SALTA_SKILL=1`. Lo script ora conserva le copie annidate delle skill già spente da una build precedente e non riscrive un file già uguale. Effetto dalla sessione successiva; per i container già avviati, finché la PR non è su main, dalla cartella del repo: `git fetch origin main && git merge --no-edit origin/main && bash scripts/claude-progetto.sh`.
- **Misura:** `claude -p --output-format stream-json --verbose --include-hook-events` da `/home/user`, binario non autenticato (gli hook partono comunque). Con la configurazione vecchia parte il solo hook di instradamento; con la rigenerata parte anche `--hook-prompt`, con `additionalContext` nel `hook_response` (exit 0, success). Quattro casi: piano pulito e fiducia 0,62, scrive il nodo con `Collocato-da` e la riga `scritto`; piano sporco, non scrive e suggerisce (84%); fiducia 0,42, «collocazione dubbia» e card; richiesta breve, muta.
- **Visto in un thread vero:** appena rigenerati gli hook, `--hook-prompt` è partito in questo thread, ma su una notifica automatica di sistema arrivata come prompt, e ne ha scritto una riga nel registro. Ora i prompt con «NOT USER INPUT», «SYSTEM NOTIFICATION», «task-notification» o «coordinator-relay» nei primi 300 caratteri non sono richieste: l'hook non li colloca e non marca il thread (test `test_gli_avvisi_automatici_non_sono_richieste`). Prima conferma dal vivo che l'hook parte e che l'additionalContext arriva; resta non visto che l'agente lo usi.
- **Registro:** lo committa il thread che ha ricevuto la collocazione, nella sua PR insieme al nodo. `.gitattributes` dà a `plans/colloca-esiti.jsonl` `merge=union` (standard git per i file solo in coda; prova di fusione in un repository temporaneo, senza conflitti). `--check` esige la riga di collocazione per ogni nodo `Collocato-da: hook C-…`, solo nel ramo `--check` del comando e non in `controlla()`. `esito_al_visto()`: dopo `--visto`, se il nodo ha `Collocato-da: hook C-…`, registra come esito la radice dei suoi `Padre`; idempotente, muta se mancano registro o id, non solleva mai. `piano.yml` non cambia (il passo del Visto fa già `git commit -a`). Prova su copia: `--visto R-253` registra l'ondata I e `--colloca-esiti` dà 100%.
- **Test:** 206 passati, 7 saltati; 15 nuovi (6 `CollocaEsitoAlVisto`, 5 `CollocaRigaDelRegistro`, 4 in `test_claude_progetto.py`). ruff, `piano_ripresa.py --check` (193 punti), `tools_manifest --check`, `validate_docs` e `copertura_ci` verdi.
- **Limiti:** il SessionStart non è provabile in `claude -p`, provato lanciando lo script a mano; il riallineamento a ogni avvio ha effetto dalla sessione successiva e non è visto se Claude Code chieda una revisione degli hook; che il pulsante di merge di GitHub rispetti `merge=union` non è provato; resta scoperto il caso suggerito o card senza nodo, che nessuno committa e a cui nessuno scrive l'esito.
- **Aperte:** che il modello USI l'`additionalContext` (serve un thread autenticato: criterio di R-139 ancora `[ ]`); almeno 20 esiti veri nel registro. Rollback: togliere il blocco «Hook dei thread al passo col repo» da `session-start.sh` (il file utente resta com'è), o `git revert` della PR.
- **Documentazione:** `docs/how-to/GUIDA-CONFIGURAZIONE-CLAUDE.md` (scelta 20 e rollback), `docs/reference/RIFERIMENTO-PIANO-DI-RIPRESA.md`, `docs/explanation/COLLOCAZIONE-DELLE-RICHIESTE-PERCHE.md`, `docs/how-to/GUIDA-MISURA-COLLOCA.md`, ADR-0180.

### MS-0429 · 2026-12-11 · R-244, gradi dei prestigi: Zin'thara a Ladra 1 / Maga 9 / Danzatrice 2

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-244
- **Temi:** prestigi gradi build-legale zin-thara penalita-armatura
- **Origine:** card «Come rendo legale la Danzatrice delle Ombre di Zin'thara Vel'Ryn?», tap di Jfs 11/12 08:24:22Z («Ladra 1 / Maga 9 / Danzatrice 2»); regola di Jfs del 10/12 (build legale al GS, mai eccezioni).
- **Testo:** un Mago puro non ha 10 gradi di Nascondersi prima del 17° livello (abilità di classe incrociata), quindi Zin'thara passa a Ladra 1 / Maga 9 / Danzatrice 2, GS 12 invariato: 1d6+9d4+2d8+12 pf 49, BAB +5, TS Temp +6 Rifl +14 Vol +9, CL 9 (slot di 4° e 5° livello 3+1 e 2+1), sette talenti, attacco furtivo 1d6, 143 gradi su 152 con Nascondersi 15, Muoversi Silenziosamente 12 e Intrattenere (danza) 7. Le altre quattro schede (assassina di Lolth, trickster arcano, Abbathor, dovil) ricevono la riga delle abilità con gradi legali dentro il budget di punti. Il lettore, per le abilità di Forza e Destrezza, somma la penalità di armatura e scudo (la più bassa possibile) ai gradi che il bonus regge: Abbathor in armatura completa e scudo ha Nascondersi +0 con 5 gradi.
- **Misura:** su tutto il Bestiario 0 violazioni, non verificabili 121 → 117 voci, nessuna voce `prestigio.gradi`; chiusa anche una voce di talenti di Zin'thara e una CA del monaco pugno del destino già sistemata.
- **Non fatto:** Thayan knight e blue psion (dati non SRD, R-245); equipaggiamento di Vreek sopra la tabella (serve una card).

### MS-0430 · 2026-12-11 · R-254: il carico PF1e dal Core Rulebook, con i limiti per Forza e taglia

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-254
- **Temi:** pf1e carico encumbrance carrying-capacity dmcore
- **Origine:** thread «Completare le regole PF1e per la v1.2.0»; richiesta di Jfs dell'11/12 «regole finite», il carico serve a ogni PG; residuo di R-248.
- **Testo:** il Core Rulebook PF1e (`book-cr.db`) ha la tabella «Carrying Capacity» (Forza 1-29, carico leggero, medio e pesante), «+10 ×4» oltre 29, i moltiplicatori per taglia di bipedi (Fine 1/8 … Colossal ×16) e quadrupedi (Fine 1/4 … Colossal ×24, Medio ×1-1/2), gli effetti del carico medio e pesante (Des massima +3 e +1, prova -3 e -6, corsa ×4 e ×3) e la regola per sollevare (il doppio da terra) e trascinare (il quintuplo). `estrai_carico_pf1e.py` li scrive in `sistemi/pf1e/dati/carico.toml`; `dmcore/carico.py` dà `limiti`, `categoria`, `effetti` (con la velocità ridotta di `movimento.ridotta`) e `sollevare`.
- **Decisioni:** (1) i limiti per taglia restano frazioni esatte: il PRD non dà un arrotondamento. (2) Il 3.5 non ha `carico` nei dati e le funzioni tornano None, quindi non cambia (la tabella SRD 3.5 è la stessa, ma non è nel plugin). (3) Nessuna scheda dichiara un carico: il giudizio di `verifica_scheda` e la somma dei pesi dell'equipaggiamento restano fuori.
- **Verifica:** `test_carico_pf1e.py` (righe 1, 10, 18, 29, Forza 34 e 44, taglie, quadrupedi, soglie, effetti, sollevare); `estrai_carico_pf1e.py --check` a 0.
- **Esito del regolista a freddo:** non fatto: il file è l'estrazione diretta della tabella e il test ne riscontra le righe.
- **Questioni aperte:** il carico scritto in una scheda e il peso dell'equipaggiamento, se una scheda li chiede.

### MS-0431 · 2026-12-11 · R-232: i DEF degli archi non si spostano, hanno un manifest e un pacchetto generato

- **Data:** 2026-12-11
- **PR:** #786
- **ADR:** ADR-0017, ADR-0054, ADR-0144
- **Nodo:** R-232
- **Temi:** archi def cartelle manifest pacchetto stand-alone percorsi
- **Origine:** domanda di Jfs del 9/12: ha senso organizzare le cartelle degli archi con ogni DEF come sottocartella stand-alone? Scelta di Jfs il 9/12 19:22 su card: manifest per DEF più pacchetto generato, con controlli di coerenza, misura e documentazione, in coda dopo le PR aperte.
- **Testo:** analisi di sola lettura (percorsi contati con git grep, non con una prova di spostamento). In ARC-07, su 151 file di testo fuori dall'archivio, 102 non citano alcun DEF, 29 ne citano uno, 9 ne citano tre o più; le sette mappe stanno in `ARC07-MAPPE-DEFINITIVO` e le usano tutti e cinque i DEF; mappe (155 file) e immagini (57) sono dell'arco. 253 file citano percorsi completi a master e apparati DEF (2.111 occorrenze, di cui 1.846 in storia che non si riscrive); 20 script e 36 test hanno percorsi d'arco; `catena_agenti.py:28` e `coerenza_campagna.py:976` assumono il DEF a profondità 1. Nessun ADR decide la struttura interna degli archi; ADR-0017 definisce «stand-alone» come modulo senza dipendenza dal canone e vuole gli asset citati, non copiati. Scartati lo spostamento fisico e la copia degli asset. Il nodo R-232 è nel piano con sei misure prima→dopo.
- **Decisioni:** (1) nessun percorso esistente cambia; (2) il pacchetto di un DEF non si chiama «stand-alone»; (3) il nodo parte solo con il via del coordinatore. (4) L'inventario `inventory_inferred --check` è rosso anche su main (58 contro baseline 47): il passo è non bloccante (`continue-on-error`) e non è di questa PR; la baseline non è stata toccata.
- **Misura:** con il nodo il test `test_colloca_misura_sul_piano_vero` falliva (scarto 1,9 su Platt a, soglia 1,5; su main senza il nodo 1,3): `PLATT_A, PLATT_B` da 6,7 e -2,5 a 8,6 e -3,2, rimisurati con `--colloca-misura` su 196 nodi; `test_piano_ripresa.py` 188 passati, 7 saltati.
- **Trovato nel repo:** `plans/PIANO-RIPRESA-ORCHESTRATA.md` (nodo R-232) · `scripts/piano_ripresa.py` (costanti Platt) · analisi in `/mnt/project-files/struttura-archi-def-2026-12-09/ANALISI.md`
- **Questioni aperte:** non verificato se `validate_modules.py` e `adozioni_in_attesa.py` reggono un `*.def.json` (primo passo dell'audit del nodo). Numero MS-0431 confermato dal coordinatore l'11/12 (la #833 è stata chiusa senza merge); da riverificare al merge se un'altra PR prende lo stesso.

### MS-0432 · 2026-12-11 · R-139: il test di `--colloca-misura` controlla la calibrazione delle costanti in uso, la deriva è un avviso

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0180
- **Nodo:** R-139
- **Temi:** colloca misura calibrazione costanti deriva test platt conformale
- **Origine:** segnalazione del coordinatore: `test_colloca_misura_sul_piano_vero` confrontava Platt a e b, q e soglia con numeri fissi e si rompeva a ogni nodo aggiunto al piano (la #786 ha dovuto rimisurare PLATT_A e PLATT_B).
- **Testo:** la misura riporta `incertezza.costanti_in_uso` (ECE e Brier con le costanti del codice contro il grezzo, copertura conforme con q in uso, precisione e copertura sopra la soglia) e `incertezza.deriva` (costanti ristimate meno costanti in uso, tolleranza `DERIVA_TOLLERANZA`, avviso «ricalibrare» con le righe suggerite). Il test controlla le proprietà; un secondo test misura il rumore della ristima su sottocampioni all'80% del piano vero.
- **Decisioni:** (1) la deriva è un avviso, l'uscita resta 0 e il test emette `warnings.warn`. (2) Costanti e comportamento di `--colloca` e dell'hook invariati. (3) Le soglie di precisione e copertura restano quelle di prima: tengono su tutte le versioni del piano provate. (4) Tolleranze di deriva a 2,5, 1,2, 0,15 e 0,15 per a, b, q e soglia, sopra il rumore misurato.
- **Misura:** piano di 196 nodi, ECE grezzo 0,181 e in uso 0,060, Brier 0,219 e 0,183, copertura conforme 81%, deriva a +0,0, b +0,0, q +0,0, soglia -0,03. Togliendo 5, 15, 30 e 60 nodi (ultimi per Dal, e casuali con seme fisso, 12 piani): ECE in uso 0,031-0,093, copertura conforme 0,79-0,84, precisione sopra soglia 0,76-0,89. Il test vecchio falliva su 4 piani su 12 (30 per Dal, 60 per Dal, 30 casuali con due semi), il nuovo su nessuno.
- **Questioni aperte:** nessuna sul test del completo. Seguito dell'11/12: `test_misura_completo_sul_piano_vero` (lento) controlla ora le stesse proprietà del base sulle costanti del completo in uso. Misura col venv: piano vero (196 nodi) ECE grezzo 0,22 e in uso 0,021, Brier 0,222 e 0,167, copertura conforme 0,82, precisione sopra soglia 0,83 a copertura 0,64, deriva nulla (a +1,4, b −0,5, q −0,02, soglia −0,02); sei piani ridotti (15, 30 e 60 nodi in meno, ultimi per Dal e casuali): ECE in uso 0,031-0,082, copertura conforme 0,75-0,82, precisione sopra soglia 0,72-0,85, cv 0,79-0,80, esattezza sempre sopra la base; avviso di ricalibrare solo con 60 casuali in meno (a +4,6, b −1,7). Il vecchio test (soglia mediana ±0,10, q ±0,06) non falliva su nessuno di questi sei piani (soglia mediana 0,32-0,39, q ristimato 0,84-0,88): il completo è meno fragile del base nell'intervallo provato, ma il criterio vecchio non guardava la calibrazione. Soglia di precisione sopra soglia fissata a 0,70 (non 0,75) perché con 60 nodi in meno scende a 0,72. Limite: la variabilità vera con 136 nodi dice che la copertura conforme sfiora lo 0,75 (0,75 nel caso peggiore).

### MS-0433 · 2026-12-11 · R-245: l'equipaggiamento di Vreek sopra la tabella è dichiarato, e la dichiarazione tace anche con un modello nel titolo

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-245
- **Temi:** equipaggiamento vreek dichiarazione ricchezza modello
- **Origine:** card «Come tengo l'equipaggiamento di Vreek, che sta sopra la tabella?», tap di Jfs 11/12 12:18:01Z: «Calcolo e dichiaro (consigliata)».
- **Testo:** la scheda di Vreek (orco avanzato, Ladro 7 / Assassino 2, GS 10) porta la riga «Equipaggiamento sopra la tabella: scelta del DM»: 26.704 mo (16.000 + 4.000 + 2.100 + 4.604) contro i 12.000 della Tabella 4-23 al livello effettivo 9, come Zin'thara (card del 26/11). Nessun numero cambia. Il verificatore però non leggeva la dichiarazione prima di cercare il modificatore di livello: «orco avanzato» nel titolo è un modello, il livello restava ignoto e la scheda restava non verificabile. Ora, con la dichiarazione del DM, la verifica tace anche in quel caso.
- **Decisioni:** (1) la dichiarazione basta senza il livello effettivo, perché è la scelta del DM su card; senza dichiarazione un modello nel titolo resta non verificabile (test `test_un_modello_non_si_giudica`). (2) Scartate: alzare il livello (cambia il GS) e togliere gli oggetti.
- **Misura:** `verifica_scheda.py Bestiario --json` contro main: non verificabili 114 → 112 (Vreek e Therysol, che aveva già la dichiarazione ma un modello nel titolo), file con non verificabili 61 → 60, violazioni 0 prima e dopo. `test_ricchezza.py`: 49 passati.
- **Questioni aperte:** la dichiarazione non controlla più la somma quando il livello è ignoto: il totale scritto nella riga è del DM, non ricalcolato.

### MS-0434 · 2026-12-11 · R-142: la PR del Visto aperta dall'azione Piano supera da sola il controllo del corpo

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0161
- **Nodo:** R-142
- **Temi:** visto azione-piano corpo-pr chiude stato
- **Origine:** quattro PR di Visto (#833, #834, #839, #845) sono state bocciate da «Registro, README e nodo della PR» finché non ho riscritto il corpo a mano: mancavano «Chiude: sì», il blocco «Stato: R-nnn · P%» e le righe In lavorazione, Resta, Bloccato su. Il coordinatore ha chiesto la correzione il 11/12.
- **Testo:** nel job `visto` di `piano.yml` il corpo ha le sezioni «Cosa fa», «Perché», «Parte del progetto», «Come si verifica», «Rischi e limiti», poi `Nodo`, `Chiude: sì` e lo Stato con la percentuale letta da `stato_compito.py calcola --esegui` (ripiego «100% (criteri chiusi dal Visto)»). Il nodo R-142 è chiuso, la PR è «Chiude: no».
- **Decisioni:** (1) «Chiude: sì» fisso: il Visto chiude per costruzione il nodo che scrive. (2) Test sul testo del workflow, perché il job gira solo su GitHub.
- **Misura:** `pytest scripts/tests/test_piano_ripresa.py`: 196 passati, 7 saltati, con un test nuovo.
- **Questioni aperte:** il job non è provato su GitHub fino al prossimo merge che chiude un nodo; se la percentuale non si calcola in CI il ripiego è scritto sopra. Il corpo non è provato contro il controllo reale finché non gira.

### MS-0435 · 2026-12-11 · R-255: le voci della CA scritte in cinque schede e il lettore della CA corretto per Xilthra

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-255
- **Temi:** verifica-scheda ca voci non-verificabili
- **Origine:** richiesta di Jfs dell'11/12 18:17 («cerchiamo i limiti del validatore così superiamo i limiti e riduciamo i non verificati»); ordine del coordinatore D → A → B → I → F.
- **Testo:** nove schede non avevano le voci della CA leggibili. Cinque le ho scritte nel `ca-dettaglio`, prendendole dal corpo della scheda o dal corredo, senza cambiare numeri: Salvatore (10 + 4 Des + 6 giaco di maglia in mithral +2 + 2 deviazione), Sonjak (corazza a scaglie di mithral +2, 4 Des, 2 deflessione), Xal'thor (4 armatura, 2 Des, 4 deflessione, 4 naturale), Conte Valerius (1 Des, 2 armatura del gilet nascosto), Azarr-Kul (armatura completa +2, scudo pesante animato +2, 1 Des, 4 naturale, 2 deflessione).
- **Decisioni:** (1) Lirien resta non verificabile: il file non riporta le caratteristiche, che stanno nella scheda del giocatore. (2) Il dovil resta non verificabile: le sue voci (armatura completa +8, Des +1 per il massimo dell'armatura, anello +1) tornano col flat-footed 19 che la scheda ha, ma `genera_attributi.py` legge il «+1 Des» come la Des e fa fallire il gate con Des 12 contro la 14 del .pcg; serve correggere il generatore (tetto dell'armatura), non la scheda. (3) Xilthra non era una scelta di canone: un mio conto sbagliato (+3 per lo scudo della fede al 12°) l'aveva fatta sembrare tale. L'SRD 3.5 dà +2 di deviazione più +1 ogni sei livelli dell'incantatore, quindi +4 al 12°, come scrive la scheda. Il difetto era nel lettore della CA, che trattava lo scudo della fede come bonus di scudo e non conosceva la pietra di Ioun rosa polvere (+1 intuizione): ora li legge come deviazione e intuizione e la CA 30 e il contatto 17 si ricostruiscono da soli, senza toccare la scheda e senza card.
- **Misura:** `verifica_scheda.py Bestiario --json` contro main: non verificabili 112 → 106 voci, 60 → 55 schede, violazioni 0 prima e dopo. `test_ca_voci.py`: 3 passati, con la prova a contrario (un +1 nella CA di Salvatore esce come violazione).
- **Questioni aperte:** Lirien (caratteristiche) e il generatore degli attributi per il dovil. Le altre tre cause della tabella dei limiti (A, B, I, F) hanno ciascuna il suo nodo.

### MS-0436 · 2026-12-11 · R-256: il ruolo di Azarr Kul dichiarato nella scheda

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-256
- **Temi:** verifica-scheda catalogo ruolo regressione
- **Origine:** nota del coordinatore dell'11/12 19:14: il ruolo di Azarr Kul passato da villain a boss con la #853 è una regressione.
- **Testo:** `build_monster_catalog.py` prende il ruolo da `**Role**` se la scheda lo dichiara, altrimenti lo indovina dalle parole chiave dei primi 500 caratteri del file più il nome (`guess_role`, la prima corrispondenza vince). Azarr Kul non lo dichiarava: con la riga `ca-dettaglio` della #853 le parole che lo tenevano villain sono uscite dai 500 caratteri e ha vinto «wyrmlord» del titolo, cioè boss. Ora la scheda dichiara `**Role**: villain` sotto il titolo e un test controlla la dichiarazione e la voce del catalogo.
- **Decisioni:** il valore tornato è quello di prima della #853; non cambio il lessico dei ruoli né `guess_role`.
- **Misura:** `build_monster_catalog.py`: una sola riga cambia nel catalogo (boss → villain). `test_ca_voci.py`: 4 passati. La riga «Misura» del nodo R-255 dice ancora 112 → 107 voci e 60 → 56 schede: i numeri giusti, dopo la correzione del lettore, sono 106 e 55 (qui e in MS-0435).
- **Questioni aperte:** altre schede senza `**Role**` hanno lo stesso rischio: `guess_role` sui primi 500 caratteri cambia con ogni riga aggiunta in testa. Misurato: 182 delle 391 voci del catalogo non hanno `**Role**` nei primi 600 caratteri (109 con ruolo «generalist», 29 flier, 23 caster-divine, 6 boss, altre 15); nessun altro cambiamento di ruolo è stato verificato.

### MS-0437 · 2026-12-11 · R-257: il Visto calcolava lo Stato senza pytest e usciva a 0%

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0161
- **Nodo:** R-257
- **Temi:** piano visto workflow stato
- **Origine:** nota del coordinatore dell'11/12 19:18: il Visto di R-255 (#854) è uscito con «0% (0/1 criteri; falliti)» mentre il criterio passa in locale.
- **Testo:** nel job `visto` di `piano.yml` mancava l'installazione di `requirements-dev.txt` (il job «Registro, README e nodo della PR» e `ci.yml` l'hanno), quindi `calcola --esegui` non trovava pytest e dava tutti i criteri per falliti; il comando era in `2>/dev/null` e il ripiego scriveva «100% (criteri chiusi dal Visto)» solo se l'output era vuoto, perciò il 0% passava. Il job ora installa le dipendenze una volta (uv e bats) solo quando scrive un Visto e prende il blocco Stato da `stato_compito.py dichiara`; senza calcolo scrive «Stato: da calcolare» e il controllo del corpo fallisce. Un test lo fissa.
- **Decisioni:** non si inventa una percentuale; meglio un controllo rosso visibile di un 100% falso.
- **Misura:** in locale sul ramo del Visto di R-255 `dichiara` dà «100% (1/1 criteri)». Il job non è stato eseguito qui: la prova vera è il prossimo Visto uscito dall'azione.
- **Questioni aperte:** se anche così il calcolo fallisse nell'azione (rete per npm, tempo), il corpo dirà «da calcolare» e servirà il passo a mano `dichiara`.


### MS-0438 · 2026-12-11 · R-258: il modello applicato nel .pcg si somma alla razza

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-258
- **Temi:** verifica-scheda modelli pcg caratteristiche non-verificabili
- **Origine:** richiesta di Jfs dell'11/12 18:17; ordine del coordinatore D → A → B → I → F.
- **Testo:** la causa B della tabella dei limiti elencava sei schede con un modello. Misurate una per una: il hell hound mezzo-immondo era non verificabile solo perché `caratteristiche_dalla_fonte` rinunciava a ogni .pcg con un modello. Ora, se il modello è in `[gs.modelli_gs]` con aumenti fissi, li somma a punteggio del .pcg più razza (nei dati il nome era «hellhound», nel .pcg «Hell Hound»: trovato anche senza spazio). Le caratteristiche tornano (For 17, Des 17, Cos 15, Int 10, Car 8), 0 violazioni.
- **Decisioni:** il modello senza aumenti fissi (scheletro, zombi: tolgono o fissano punteggi) o non nei dati (Draconic Creature) resta non verificabile; la scheda cita due .pcg e basta che uno combaci, quindi il secondo non conta più.
- **Misura:** `verifica_scheda.py Bestiario --json`: non verificabili 106 → 104 voci, schede invariate (il hell hound ha altre righe), violazioni 0 prima e dopo. `test_modelli_pcg.py`: 2 passati, con la prova a contrario (For 18 → violazione).
- **Questioni aperte:** le altre cinque della B non scendono con i soli dati SRD. Ghost lion: «ghost» e «fantasma» nel titolo e nel tipo sono lo stesso modello, ma la base «leone crudele» non è dichiarata e il GS 8 supererebbe quello della regola (leone crudele + fantasma): probabile violazione, da portare su card. Gnoll in sella e ogre micelio («graft» fatto in casa): non SRD. Azarr Kul «augmented»: modello non nei dati. Draxoksus: half-fiend su hobgoblin, serve la base dichiarata nella riga Fonte.


### MS-0439 · 2026-12-11 · R-243: a 24 ore i riallinei sono 15, il job va a finestre di tre ore

- **Data:** 2026-12-11
- **PR:** —
- **ADR:** ADR-0183
- **Nodo:** R-243
- **Temi:** piano readme workflow coda auto-merge misura
- **Origine:** misura a 24 ore chiesta dal coordinatore l'11/12 21:42; 21:46 «il criterio non si cambia», proposta di correzione; 21:47 via alla bozza con la condizione sulla CI delle altre PR.
- **Testo:** `--misura-readme --ore 24` su main 84920a830: 0 PR colpite, 15 riallinei uniti (611 minuti, mediana 18,1) contro 50 altri merge. Il criterio «meno dei 14 del 10/12» non passa; nel giorno solare del 10/12 erano 15 su 45, sulla base di 30 ore 20 su 50. Il job partiva a ogni push su `main` e a coda vuota apriva un riallineo dopo quasi ogni merge. Ora parte dal cron `23 */3 * * *` (e a mano) e con il cron esce se l'ultimo commit su `main` ha meno di 20 minuti (`piano_corse.py --quiete-readme`, esce 3). Il cron del README non avvia `turno`, `lunedi` e `promozioni`.
- **Decisioni:** il criterio non si legge a rapporto per farlo passare; si cambia il meccanismo e si rimisura. La condizione del coordinatore (un README indietro non deve far diventare rossa la CI) è verificata prima del merge, senza adattare controlli.
- **Misura:** `test_piano_corse.py`: 19 passati (due nuovi sulla quiete). Su main con il blocco indietro: `piano_ripresa.py --check-readme` esce 1 ma non è in nessun workflow; `piano_ripresa.py --check`, `documentazione_allineata.py --debito --check`, `misura_documentazione.py --check` escono 0.
- **Questioni aperte:** il terzo criterio (nessun diff a coda vuota) non è stato valutabile: la coda non si è fermata. Il workflow non è eseguito qui; la prova è la prima corsa del cron dopo il merge.


### MS-0440 · 2026-12-12 · R-259: i cron arrivano con 12-17 ore di ritardo, il riallineo lo lancia il giro

- **Data:** 2026-12-12
- **PR:** —
- **ADR:** ADR-0183
- **Nodo:** R-259
- **Temi:** piano readme workflow cron ritardo dispatch giro
- **Origine:** il coordinatore il 12/12 00:51 chiede perché la finestra delle 00:23 non è partita; 01:35 lettura di `github.event.schedule` della corsa delle 01:28; 01:36 scelta del dispatch dal giro, nodo a parte, testa e test prima del via.
- **Testo:** le corse schedule di `piano.yml` su `main` partono da 12 a 17 ore dopo l'orario: il 7/12 le finestre delle 05:17-10:29 alle 17:09-23:58; l'11/12 01:31 e 03:45 quelle delle 08:11 e 10:29 del 10/12; il 12/12 01:28 (corsa 48913072784) quella delle 08:11 dell'11/12. Quella corsa ha `event.schedule` diverso da `23 */3 * * *`: «readme» saltato a ragione, l'if è giusto. `piano_corse.py --serve-readme` (blocco storto, 3 ore dall'ultimo riallineo, `main` fermo da 20 minuti) dice al giro quando mandare `repository_dispatch` `piano-readme`; `workflow_dispatch` ha l'input `job` (tutti, readme) e con `readme` non fa partire «turno».
- **Decisioni:** dispatch dal giro e non un servizio esterno (coordinatore 01:36). `repository_dispatch` per il giro, perché è la via che il giro usa già; `workflow_dispatch` da un thread aveva dato 403 il 4/12. Il cron resta come rete di sicurezza. Il limite del turno di R-157 (corsa in ritardo di un giorno contata per il giorno sbagliato) si segna e non si tocca.
- **Misura:** `test_piano_corse.py`: 23 passati (quattro nuovi: decisione, ultimo riallineo, CLI, if del workflow). Prova dal vivo su main il 12/12 alle 01:40: `--serve-readme` esce 0, blocco storto, ultimo riallineo l'11/12 22:23, main fermo da 176 minuti.
- **Questioni aperte:** il passo nel giro entra dopo il merge (CONTROLLO-PROGRAMMATO.md, fuori dal repo). Il `repository_dispatch` verso `piano.yml` non è provato prima del merge, perché il workflow lo legge solo dal ramo predefinito.


### MS-0441 · 2026-12-12 · R-260: il leone fantasma a 11 dadi vita, GS 8 per costruzione

- **Data:** 2026-12-12
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-260
- **Temi:** verifica-scheda grado-di-sfida fantasma modelli non-verificabili
- **Origine:** richiesta di Jfs dell'11/12 18:17; decisione del coordinatore dell'11/12 20:09: niente card, build legale a 11 DV con la fonte PF1e nella PR; coordinatore 12/12 01:33 («a che punto sei?»).
- **Testo:** la scheda del leone fantasma (`gs: 8`, 9d8) dava per regola GS 7: leone crudele SRD 8 DV, GS 5, più 1 ogni 3 dadi vita in più di un animale (`animal = 3`), più 2 del fantasma PF1e. Con 9 DV il +1 non scatta. A 11 DV il conto è 5 + 1 + 2 = 8, il GS della scheda. La scheda ha ora 11d8+77 = 126 pf, BAB +8, Vol +8 (la regola dà 8), tocco corruttore +11, CD 22; Tempra +10, Riflessi +7, CA 20 e il tocco 8d6 non cambiano. Fonte PF1e verificata su aonprd.com (Monster Templates, Ghost): CR +2; non si ricalcolano BAB, tiri salvezza e punti abilità; dadi vita d8 e Car per i pf; CA di deviazione pari alla Car, niente armatura naturale. Il verificatore non vedeva la base per due motivi: la riga Fonte non nominava «SRD *dire lion*» e il tipo non morto non coincideva con quello animale della base; e «ghost», «fantasma» e «spettrale» nello stesso nome contavano come due modelli.
- **Decisioni:** il tipo non morto accetta la base animale solo con la base dichiarata nella Fonte e solo per il blocco non morto; `forme_equivalenti = true` vale solo per il fantasma, perché la stessa correzione su tutti i modelli spostava le cinque schede razorfiend (mezzo-drago, thread R-228) da «chiuse sul libro» a non verificabili.
- **Misura:** `verifica_scheda.py Bestiario --json` contro main (84920a83): non verificabili 104 → 103, violazioni 0 e 0, verificate sul libro 21 e 21. `test_fantasma_su_animale.py` e `test_modelli_pcg.py`: 4 passati, con la prova a contrario (GS 9 → violazione).
- **Questioni aperte:** il tiro salvezza di Tempra +10 resta quello della scheda, dato per buono dal verificatore; il controllo sul ricalcolo dei tiri salvezza secondo la regola PF1e «non ricalcolare» non esiste. Il tocco corruttore resta non verificabile (attacco naturale, il dado viene dalla creatura).

### MS-0442 · 2026-12-12 · R-259: `--serve-readme` guarda anche la coda dell'auto-merge

- **Data:** 2026-12-12
- **PR:** —
- **ADR:** ADR-0183
- **Nodo:** R-259
- **Temi:** readme riallineo dispatch coda auto-merge giro
- **Origine:** prima prova del dispatch `piano-readme` dal giro, 12/12 02:21 (corsa 48918646588); scelta del coordinatore del 12/12 02:38 («apri la PR piccola su R-259 con `--coda-readme` dentro `--serve-readme` e un test»).
- **Testo:** la corsa 48918646588 ha fatto girare il solo job «readme» (gli altri cinque saltati, il filtro funziona), ha trovato main fermo da 21 minuti, ha aggiornato il blocco e poi ha ceduto: «aspetta: in auto-merge #867». `--serve-readme` guardava blocco, intervallo e quiete ma non la coda a cui il job cede, quindi con una PR in auto-merge il giro lanciava una corsa destinata a cedere. Ora `serve_readme` riceve la lista di `coda_readme` sulle PR aperte e con una PR in coda risponde no, con il numero nel motivo.
- **Decisioni:** si riusa `coda_readme`, la stessa funzione del job, invece di una seconda lettura della coda; l'API muta resta un no (il cron è la rete).
- **Misura:** `test_piano_corse.py`: 21 passati e 2 falliti prima della modifica (i casi nuovi), 23 passati dopo. `--serve-readme` dal vivo alle 02:40: 3, «il blocco del README su main è già allineato».
- **Questioni aperte:** il terzo criterio di R-259 (un riallineo unito nelle 24 ore dopo il passo nel giro) resta da misurare; il passo del dispatch non è ancora scritto in `CONTROLLO-PROGRAMMATO.md`.


### MS-0443 · 2026-12-12 · R-261: gli attacchi naturali del mezzo-immondo si sommano a quelli della base

- **Data:** 2026-12-12
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-261
- **Temi:** verifica-scheda danno attacchi-naturali mezzo-immondo non-verificabili
- **Origine:** richiesta di Jfs dell'11/12 18:17; coordinatore 12/12 03:29: «passa a numero.danno: mandami prima la classificazione delle 38 voci».
- **Testo:** classificazione delle 38 voci di `numero.danno` (23 schede, main 42ccaea0): 8 armi che la tabella non ha, 1 colpo senz'armi del monaco, 5 con la base trovata ma l'attacco non nei dati (abishai azzurro ×3, myconid guard, ogre frantumapietra), 24 su schede senza base dichiarata. Le cinque con la base trovata non si chiudono: la pagina di dndtools dell'abishai azzurro dà i bonus ma non i dadi, il myconid guard ha due schianti 1d6 nei libri e la scheda ne scrive uno da 1d8 (decisione di Jfs già in card), il tiro di rocce dell'ogre non è un attacco dell'SRD. Si chiude il segugio infernale mezzo-immondo: la base SRD è dichiarata («SRD 3.5 Hell Hound + modello Half-Fiend») e il modello aggiunge due artigli (1d4) e un morso (1d6) a una creatura Media, o i dadi della base se più grandi (d20srd.org, Half-Fiend, tabella «Half-Fiend Damage»). Il morso del segugio, 1d8, resta.
- **Decisioni:** il dato del modello sta in `[gs.modelli_gs]` come `attacchi_medio` e vale solo per taglia Media; per le altre taglie la base resta senza il modello e la voce resta non verificabile. `forme_equivalenti` vale anche per il mezzo-immondo, come per il fantasma, e non per il mezzo-drago.
- **Misura:** `verifica_scheda.py Bestiario --json` contro main (42ccaea0): non verificabili 103 → 100, violazioni 0 e 0, verificate sul libro 21 e 21. `test_mezzoimmondo_attacchi.py`: 3 passati, con due prove a contrario (artiglio 1d6, morso 1d6).
- **Questioni aperte:** Draxoksus (mezzo-immondo su hobgoblin) ha 3 voci senza la base nella riga Fonte; ghost lion, bruto deforme, lucertola del tuono e le altre schede senza base dichiarata restano; le 8 armi che la tabella non ha richiedono dati con una fonte.

### MS-0444 · 2026-12-05 · R-172: uno specchietto per il giocatore di ogni artefatto, e un validatore che lo esige

- **Data:** 2026-12-05
- **PR:** —
- **ADR:** —
- **Nodo:** R-172
- **Temi:** specchietto artefatti giocatore Salto della Fiamma Bracieri Aegis Fang Corona Ring Collana validate_specchietti poteri non fa
- **Origine:** richiesta di Jfs del 3-5/12 dopo la serata del 30/11, in cui il giocatore di Tordek ha usato il Salto della Fiamma a metà salto per colpire un drago, cosa che il potere non permette.
- **Testo:** ogni artefatto ha un foglio in `PG/Artefatti/Artefatti-Pg/` con, per potere, cinque righe: Fa, Non fa, Tipo di azione e usi, Dopo l'uso, Chiedi al DM. Il foglio dice ciò che il potere NON fa, perché la svista nasce da lì. `scripts/validate_specchietti.py` controlla le cinque righe in ordine e non vuote; con `--richiedi-tutti` esige lo specchietto per ogni artefatto (CI, passo bloccante). Il regolista ha corretto i fogli dopo il custode del canone.
- **Verifica:** `validate_specchietti.py --richiedi-tutti` esce 0: 5/5 artefatti, 0 errori, 7 avvisi (poteri della scheda di Tordek e della Corona senza un blocco `##` proprio); `pytest scripts/tests/test_validate_specchietti.py -q`: 28 passati con i controlli di CI sulle prove (22 test e 25 sottoprove).
- **Decisioni:** le schede, `campaign/state.md` e i file di stato non si toccano da questo nodo: lo specchietto riporta lo stato della scheda e dichiara dove diverge.
- **Questioni aperte:** cinque conflitti di stato vanno a Jfs su card: `campaign/state.md` r.405 (DES 10, 8, 6); la Collana (rito non giocato); Mente Vuota (scheda contro HTML); la ricarica delle Cariche (scheda 05 r.66 contro r.223-225); la resistenza del Cuore di Brace (10 contro 20). I sette avvisi di copertura restano finché le schede non hanno un blocco per potere.

Aggiunta del 5/12 (scelta di Jfs, 13:48 UTC): nel salto obliquo dei Bracieri l'altezza è la metà della distanza orizzontale, per semplificare il gioco; sostituisce i tre quarti. Lettura scelta: avanti 3 m per punto, su la metà; l'alternativa prudente (un solo budget da dividere) non è scelta. Il salto normale resta ai tre quarti, da chiedere a Jfs. Tabelle del 05c e 05b ricalcolate; esempio della scheda 05 corretto con i dati veri di Tordek (SAG +4, 7 punti, CD 20).


### MS-0445 · 2026-12-12 · R-263: la baseline degli INFERRED sale da 47 a 58 e il ratchet non l'ha fermata

- **Data:** 2026-12-12
- **PR:** —
- **ADR:** ADR-0088, ADR-0109
- **Nodo:** R-263
- **Temi:** inferred baseline ratchet ci continue-on-error
- **Origine:** coordinatore 12/12 05:40: tre PR avevano aggiunto INFERRED senza aggiornare la baseline e la #778 (R-226) aspetta.
- **Testo:** `inventory_inferred.py --check` su main dà «58 contro baseline 47 (+11)». Gli 11 sono nuovi e ciascuno ha domanda e base: dalla #803 cerchio-druid7:3, rethmar-city-guard:3, rethmar-militia:3 e arcimago-circolo-otto:4 (la razza che la fonte non scrive); dalla #824, righe «Requisito speciale», bugbear-assassino:28, drow-assassina:25, rurik-gorunn:28, abbathor:26 e vreek:28; dalla #825 hobgoblin-captain:5 e arci-druido-circolo:5. Controllati uno per uno sull'inventario: tutti «aperti», forma «nuova», con nota «domanda; base: …». La baseline passa a 58 con `--update-baseline`.
- **Decisioni:** si alza la baseline, non si tolgono i marcatori: aggiungere un INFERRED con domanda e base è legittimo (ADR-0088) e meglio di un'invenzione. Il passo del ratchet in `ci.yml` (riga 250) resta non bloccante: è il canale testing (ADR-0099) e promuoverlo a bloccante è una scelta del DM, non di questo nodo.
- **Misura:** `inventory_inferred.py --check` su main (2baf91a4): esce 1 con 58 contro 47; dopo il nodo esce 0 con 58.
- **Questioni aperte:** finché il passo ha `continue-on-error`, una PR che aggiunge INFERRED senza aggiornare la baseline passa verde: è successo tre volte in un giorno. Promuoverlo a bloccante va chiesto a Jfs (canale testing → stable).

### MS-0446 · 2026-12-12 · R-262: il colpo senz'armi e la raffica di colpi del monaco si giudicano dal livello

- **Data:** 2026-12-12
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-262
- **Temi:** verifica-scheda danno monaco colpo-senz-armi non-verificabili
- **Origine:** richiesta di Jfs dell'11/12 18:17; gruppo B della classificazione di `numero.danno` mandata al coordinatore il 12/12; coordinatore 12/12 05:27: la PR sul danno ha la precedenza nella coda alternata.
- **Testo:** il verificatore lasciava non verificabile il colpo senz'armi del monaco («il dado viene dalla classe») e la raffica di colpi («arma che la tabella non ha»), in tre voci su due schede (monaco Pugno del Destino 7°, Maewen monaca 9°). Ora il dado si legge dal livello da monaco nel tipo, con la tabella «The Monk» dell'SRD per taglia Media (d20srd.org/srd/classes/monk.htm: 1d6 fino al 3°, 1d8 al 4°-7°, 1d10 all'8°-11°, 2d6 al 12°-15°, 2d8 al 16°-19°, 2d10 al 20°), e il bonus è la Forza intera (il monaco non ha mano secondaria, la raffica usa la Forza piena) più i pugni potenti solo se la scheda li nomina. Il monaco 7° con For 16 dà 1d8+3, Maewen 9° con For 11 e amuleto dei pugni potenti +1 dà 1d10+1: tornano.
- **Decisioni:** per le altre taglie il dado scala come un'arma (un passo per taglia), che l'SRD conferma nella tabella «Small or Large Monk Unarmed Damage»; nessuna scheda del repo è Piccola o Grande e monaca. Il potenziamento dei pugni si legge dal testo come `pugni potenti +N`, `mighty fists +N`; altri bonus (guanti, incantesimi) farebbero una violazione e la scheda li dichiara.
- **Misura:** `verifica_scheda.py Bestiario --json` contro main (2baf91a4): non verificabili 100 → 97, violazioni 0 e 0, verificate sul libro 21 e 21. `test_colpo_del_monaco.py`: 4 passati, con tre prove a contrario (dado 1d10 al 7°, Forza +4 con For 16, pugni potenti +2 con l'amuleto +1); `test_danno*.py`: 66 passati.
- **Questioni aperte:** il bonus di attacco della raffica (−1/−1 al 5°-8°, nessun malus dal 9°) non è controllato qui: Maewen ha ancora una voce `numero.attacco` («attacco 8, la regola dà 7»), da leggere a parte. Restano le armi che la tabella non ha (scudo, spuntone dello scudo, balista, tre righe senza nome).

### MS-0447 · 2026-12-14 · Dependabot: il gruppo pip-settimanale, 11 aggiornamenti in una PR

- **Data:** 2026-12-14
- **PR:** #897
- **ADR:** ADR-0099
- **Nodo:** —
- **Temi:** dependabot pip requirements pymupdf ruff scikit-learn aggiornamenti
- **Origine:** coordinatore 14/12 06:12 UTC: via alla #897 da sola, con la riga di CHANGELOG e la voce storica; la #898 (convertitori-settimanale) solo dopo, con un via separato.
- **Testo:** Dependabot ha aperto la #897 con un commit solo (a6b2660a) su tre file di requisiti. `requirements.txt`: pyyaml 6.0.3 → 6.0.4, markdown-it-py 4.2.0 → 4.3.0. `requirements-dev.txt`: pytest ≥9.1.1 → ≥9.2.0, pymupdf ≥1.28.2 → ≥2.2, tcod 21.2.1 → 21.2.5, numpy 2.5.3 → 2.5.5, scikit-learn 1.9.1 → 1.10.0, fonttools 4.66.1 → 4.69.1, scikit-image ≥0.25 → ≥0.26.0, ruff 0.16.9 → 0.17.7. `requirements-completo.txt`: spacy ≥3.8 → ≥3.8.21. Come per le #207-#212, la riga di CHANGELOG e questa voce si scrivono sul ramo di Dependabot prima del merge, perché il cancello le esige.
- **Decisioni:** si fonde una alla volta, come ogni PR di Dependabot; la #898 aspetta il suo via.
- **Misura:** CI della #897 verde sul commit a6b2660a (compreso «Test sulle versioni minime»), mergeable clean il 14/12 alle 06:10 UTC.
- **Questioni aperte:** pymupdf passa di versione maggiore (1.x → 2.x) e ruff di minore (0.16 → 0.17, che può portare regole nuove): la CI verde li copre per quello che i test toccano, non per i convertitori usati a mano.

### MS-0448 · 2026-12-14 · Dependabot: il gruppo convertitori-settimanale, e la riga «Nodo:» che il push di un umano rende obbligatoria

- **Data:** 2026-12-14
- **PR:** #898
- **ADR:** ADR-0099
- **Nodo:** —
- **Temi:** dependabot pip convertitori requirements piano nodo actor corpo
- **Origine:** coordinatore 14/12 06:33 UTC: via alla #898 dopo il merge della #897 (7e478777), con riallineo a main, riga di CHANGELOG, voce storica e riga «Nodo:» nel corpo.
- **Testo:** Dependabot ha aperto la #898 con un commit solo (2273e51f) su `converters/pdf-to-md-engine/`: `requirements.txt` lxml ≥6.1.3 → ≥6.2.1; `ai_requirements.txt` transformers ≥5.24.1 → ≥5.27.0, spacy ≥3.8.18 → ≥3.8.21, ollama ≥0.6.3 → ≥0.6.5, scikit-learn ≥1.9.1 → ≥1.10.0. Sulla #897 il job «Registro, README e nodo della PR» è fallito dopo il push della riga di CHANGELOG: il passo «Il corpo dichiara il nodo» salta solo se `github.actor` è `dependabot[bot]`, e un push di un altro rende actor chi ha spinto. Il corpo di Dependabot non ha «Nodo:», quindi si aggiunge «Nodo: nessuno (aggiornamento di Dependabot, PI-3)» in fondo al corpo, prima del push. Sulla #897 il corpo era già al tetto di 65.536 caratteri e per fare posto si è tolto l'ultimo elenco dei commit (scikit-learn), già troncato da Dependabot.
- **Decisioni:** il workflow non si tocca: allentare il cancello (per esempio guardare l'autore della PR invece dell'actor) è una scelta che chiede il sì di Jfs.
- **Misura:** #897: job fallito alle 06:17, verde alle 06:18 dopo la modifica del corpo (evento edited), unita alle 06:33 in 7e478777. #898: CI verde sul commit di Dependabot 2273e51f prima del riallineo.
- **Questioni aperte:** ogni PR di Dependabot che riceve la riga di CHANGELOG avrà lo stesso inciampo; chi la prende in carico aggiunge la riga «Nodo:» al corpo prima del push.

### MS-0449 · 2026-12-16 · Set d'oro degli agenti: otto casi della W51, la misura scende di poco

- **Data:** 2026-12-16
- **PR:** #901
- **ADR:** ADR-0154
- **Nodo:** R-159
- **Temi:** instradamento agenti, set d'oro, routine del lunedì
- **Origine:** coordinatore 16/12 07:05: applicare `SCELTE-2026-W51.tsv` (otto casi, tutti «tieni»; il caso 1 manca perché Jfs non ha risposto). Card del 14/12, vedi MS del 14/12 nella coda.
- **Testo:** `raccogli_casi_agenti.py applica` porta nel set otto casi (piattaforma 2, sviluppatore 2, autore-documenti 2, integratore-dm 1, nessuno 1), 0 tolti, tetto rimesso con l'hook invariato. Il set passa da 34 a 42 casi.
- **Misura:** test prima/dopo: giusti 4/22 → 5/28, macro-F1 358/2145 → 1205/8568 (0,167 → 0,141); dev 4/12 → 4/14; tutto 8/34 → 9/42. Con n=28 sul test la differenza non è significativa: il limite della misura resta n.
- **Questioni aperte:** il caso 1 della W51 resta in coda finché Jfs non risponde.
### MS-0450 · 2026-12-09 · R-072: tre piani di mappe e script chiusi con la prova, AUTOMAZIONE-STATO-SESSIONI resta aperto

- **Data:** 2026-12-09
- **PR:** —
- **ADR:** ADR-0117
- **Nodo:** R-072
- **Temi:** chiusura piani render-mappe import-ultraclear audit-scripts automazione-stato-sessioni milestone-1.5.0
- **Origine:** il coordinatore, 9/12, sul nodo R-072 dell'audit del 30/11.
- **Testo:** PIANO-RENDER-MAPPE-FEDELTA-DETTAGLI, PIANO-IMPORT-ULTRACLEAR-ASCII-TO-JSON e PIANO-AUDIT-SCRIPTS-QUALITA-E-CONTRATTI passano a «✅ completo» in testa al piano, in INDEX (100%) e in CHANGELOG. I residui sono condizioni scritte, non lavoro aperto: i callout ancorati di RENDER aspettano «un caso vero» (Jfs, 13/11); il gancio `--json-report` di IMPORT è dell'editor visuale (PIANO-EDITOR-VISUALE-MAPPE, §8 ed E5); shellcheck bloccante e convertitori con i test di AUDIT sono criteri della milestone v1.5.0 (`shellcheck-bloccante`, `convertitori-test` in `plans/milestone.json`).
- **Decisioni:** PIANO-AUTOMAZIONE-STATO-SESSIONI non si chiude: manca il collaudo di `dm.py session end` su una sessione vera, e l'ultima sessione sul ramo di gruppo è la 6 del 20/11, niente del 30/11. Il nodo R-072 resta `[ ]` con la nota «3 piani su 4». Le voci ⬜ del gancio e della migrazione in INDEX (IMPORT) sono passate a ✅ con la data, non cancellate.
- **Verifica:** il 9/12 `render_map_svg.py --strict --tutti-i-master` esce 0; `validate_maps.py` dà 73 SVG in 10 cartelle e 47 master, tutti allineati; `tools_manifest.py --check` dà 176 tool conformi, 0 warning; pytest su `test_import_ultraclear.py`, `test_contratti_mappe.py` e `test_tools_manifest.py` 32 passati; `test_tools_manifest.py` e `test_determinism.py` 11 passati. Il «70/70 test» del 24/7 non si è potuto riprodurre come cifra e non è stato ripetuto come misura attuale.
- **Questioni aperte:** AUTOMAZIONE-STATO-SESSIONI aspetta il collaudo di `session end`: Jfs il 10/12 ha scelto di farlo alla fine della prossima sessione giocata (la serata del 30/11 non ha un resoconto). In CI shellcheck resta non bloccante (`.github/workflows/ci.yml`, righe 79-81 e 970-972) fino alla 1.5.0. `validate_maps.py` non ha `--strict`: il controllo rigido sta in `render_map_svg.py`.

### MS-0451 · 2026-12-09 · #695 entrata senza riga in changelog: Salto Fiammeggiante dopo l'atterraggio, poteri dei guanti sulla Cintura

- **Data:** 2026-12-09
- **PR:** #695
- **ADR:** —
- **Nodo:** R-147
- **Temi:** tordek artefatti salto-fiammeggiante bracieri cintura guanti canone
- **Origine:** audit del 7/12 del coordinatore: la #695 non aveva né riga in `plans/CHANGELOG.md` né voce qui (il corpo diceva `MS: MS-NNNN`).
- **Testo:** La #695 è entrata il 6/12. Il foglio `05b` riscrive la sezione sul Salto Fiammeggiante e la carica, calcolata sul monaco di Tordek (Guerriero 4 / Monaco 8, Forza 20). Due scelte di Jfs: l'attacco viene dopo l'atterraggio, senza caduta; il Salto Fiammeggiante non entra in una carica (si carica con Attacco in Salto). Canone di Jfs del 6/12: i poteri dei Guanti dell'Ogre (+2 Forza) e le cariche dei Guanti della Devastazione stanno sulla Cintura, lo slot Mani resta ai Bracieri. Allineate le schede `05`, `00` e `02`.
- **Verifica:** `conformita_statblocchi.py --cancello-numeri` senza scarti nuovi; calcoli riletti da un verificatore indipendente. Non verificati sul libro: testi di Attacco in Salto, Calcio Volante e Calcio Rotante; bonus di potenziamento dei Bracieri sui colpi; colonna del 13°.
- **Questioni aperte:** le cariche si spendono alla conferma del critico (scheda `05`), la PCGen le dichiara prima del tiro; restano le conferme di Roberto e il ramo di gruppo con il sincronizzatore.

### MS-0452 · 2026-12-09 · R-138: la milestone «pronta» non si dice su un clone senza tag

- **Data:** 2026-12-09
- **PR:** —
- **ADR:** ADR-0152
- **Nodo:** R-138
- **Temi:** milestone rilascio tag falso-positivo rilevatore
- **Origine:** audit del 7/12 del coordinatore: `milestone_pronte.py --pronte` dà un falso positivo perché non guarda i tag.
- **Testo:** `fatto-tag` è `git rev-parse refs/tags/vX.Y.Z`: in un clone senza tag è falso anche per una versione già uscita, e una milestone rilasciata risultava «pronta». Ora, se la radice è un repo git senza alcun tag, lo stato è «tag non letti», `--pronte` la esclude e scrive un avviso su stderr. Il caso era dedotto dal codice e non riprodotto: il workflow `milestone.yml` prende i tag (`fetch-tags`), e i suoi run del 7/12 sono verdi; il rischio è nella routine del lunedì o in un clone locale che lancia `--pronte` senza tag.
- **Decisioni:** conservativo: un clone senza tag con una milestone davvero pronta non la segnala finché non prende i tag. Fuori da un repo git (le prove) il comportamento non cambia.
- **Verifica:** 28 test di `test_milestone_pronte.py` passati, 2 nuovi.
- **Questioni aperte:** se il falso positivo visto dall'audit era un altro (per esempio una versione con tag ma con il criterio `fatto-changelog` falso), va detto e si corregge qui. La milestone 1 (v1.1.0) su GitHub resta aperta: chiuderla è una scrittura su GitHub che aspetta il sì di Jfs.

### MS-0453 · 2026-12-10 · R-082: il taglio del README in due passi
- **Data:** 2026-12-10
- **PR:** —
- **ADR:** ADR-0179, ADR-0123
- **Nodo:** R-082
- **Temi:** readme documentazione taglio cruscotto campagna diataxis
- **Origine:** Jfs, card del 2026-12-09 «Sì, taglio in due passi»; via del coordinatore il 2026-12-10 dopo l'unione della #726 (R-081).
- **Testo:** passo 1: il blocco generato `piano:inizio/fine` si sposta da `README.md` a `docs/reference/LAVORO-RIMASTO.md`; `piano_ripresa.py` ha la costante `CRUSCOTTO` e il suo link al piano è relativo alla nuova pagina (`../../plans/...`); i nomi dei modi (`--aggiorna-readme`, `--check-readme`) e il job «Blocco del README» di `piano.yml` restano, per non toccare hook e workflow. Passo 2: le schede dei personaggi e dei PNG vanno in `docs/reference/LA-CAMPAGNA.md`; la tabella degli archi, per scelta di Jfs su card (2026-12-10, «Sì, sposto gli archi e il controllo»), passa anch'essa in `docs/reference/LA-CAMPAGNA.md`, e `documentazione_allineata.py` cerca le cartelle d'arco anche lì (`INDICE_CARTELLE_EXTRA`, un test nuovo). Nel README, un rimando per ogni parte e uno alle milestone (`milestone_pronte.py`). Testo spostato com'era, nessuna riga cancellata.
- **Verifica:** `misura_documentazione.py`: README da 304 a 228 righe (da 329 originali), 4 badge, link rotti 0, debito di struttura 105 su tetto 106; `validate_docs` (sorgenti, readme-fatti, readme-adr) verdi; 116 test di `piano_ripresa` e 12 di `misura_documentazione` passano; `piano_ripresa.py --check-readme` allineato. Tetto di `plans/misura-documentazione.json` abbassato a 228.
- **Decisioni:** card sugli archi a Jfs, scelta «Sì, sposto gli archi e il controllo» (2026-12-10 08:35 UTC). Prima del cambio il debito saliva da 105 a 115, perché il controllo vuole il nome di ogni cartella d'arco nel README; ora legge anche la pagina che il README rimanda, e il debito resta 105.
- **Questioni aperte:** il README (228 righe) non arriva alle circa 150 della card: la stima di 150-170 data a Jfs sulla card degli archi era sbagliata. Per scendere ancora servirebbe il taglio di «Cosa c'è dentro» e «Per iniziare», da portare a Jfs su card. Il job «Blocco del README» non è mai girato sul nuovo percorso: `git commit -a` prende il file già tracciato, ma la prova è il primo push su main dopo il merge. Lettore a freddo del 2026-12-10: «non passa» al primo giro. Corretti nel commit successivo: il percorso di una serata (una riga con `dm.py session next` e il Playbook §2), la definizione di milestone con il link a `plans/milestone.json`, i messaggi del job che nominavano «il blocco del README», il gergo Diátaxis in apertura delle due pagine. Restano fuori da questa PR: `plans/INDEX.md` riga 18 dice 140 punti e il cruscotto 158; in `LA-CAMPAGNA.md` Hella senza livelli e con il rinoceronte come compagno: corretti il 2026-12-10 dopo il messaggio di Jfs (viva nello state del gruppo `rumblingstone`, risorta il 2026-09-25; Ranger 1 / Druido 12; Durik è un cane rifatto Guardiano di pietra, il rinoceronte è la sua forma selvatica); resta da allineare `campaign/state.md` di `main`, che la dà ancora morta alle righe 20-27, 55-56 e 95 (compito del sincronizzatore, non toccato); PNG senza descrizione (Therysol, Lorana, Consiglio). Secondo giro (2026-12-10, testa 2707c63c): «non passa» per il percorso della serata; corretti nel commit successivo la checklist del Playbook §2 (rimandava a `campaign/sessions/ultima-sessione.md`, che non esiste, e a `state.md` §5 invece di §1), la riga della serata nel README con il link diretto a §2 e alla guida di setup, la definizione di milestone (una versione con criteri misurabili, con ADR-0177), il link alla pagina degli archi, la colonna «alla radice del repo» e la stringa del generatore (`--aggiorna-readme`). Fatti di Hella verificati contro il ramo del gruppo: giusti. Non corretti, fuori da questa PR: `dm.py session next` non ha un help suo (stampa quello di `session`); la data «Last updated: 2026-09-25» di `campaign/state.md` del ramo di gruppo è vecchia; Zeth in `LA-CAMPAGNA.md` («lich druido del Thornwaste») è da controllare contro lo state del gruppo. Il lettore non ha cronometrato i due minuti: sono un conto di clic. Terzo giro (testa d4b43db9): ancora «non passa», con rilievi più piccoli. Corretti: glossario di tre parole (punto, ondata, milestone) in `LAVORO-RIMASTO.md`, `--pronte` e il campo `Milestone:` nel README, il percorso delle schede nella §2 del Playbook. Zeth: nessuna discordanza reale, la pagina e la scheda `Bestiario/villain/Ghostlord/` dicono lo stesso (lich druido del Thornwaste) e lo state del gruppo parla della sua origine come Mastro Costruttore; aggiunta quella frase e il link alla scheda, senza card. Quarto giro chiesto da Jfs su card (2026-12-10 09:07 UTC), con correzione dei residui: la §2 del Playbook ha i link (state.md, sessions/, Bestiario/, coerenza, arco corrente); le etichette del diagramma non sono più troncate (`_corto` a 60 caratteri); `plans/INDEX.md` riga 18 ha 16 di 158 punti, 10%, con il rimando al cruscotto; i nomi degli archi in `LA-CAMPAGNA.md` sono link; `dm.py session --help` ha l'elenco delle azioni. «173 ADR» è giusto: la cartella ha 174 file `ADR-*.md`, ma uno è il modello `ADR-0000` che il cancello `readme-adr` esclude. Il quarto giro ha dato ancora «non passa»: il percorso della serata, degli ADR e delle milestone si trova in due o tre clic, i difetti erano tre frasi. Corretti nel commit successivo: il teaser di `session next` è per i giocatori (brief per il DM), `continuo` e `da-collocare` non sono l'assenza del campo ma due valori (ADR-0177), «pronta» è definita nel README (con `--pronte` vuoto vuol dire nessuna), la legenda dei colori e una sezione «Come si rigenera» in `LAVORO-RIMASTO.md`, i link alle schede in `LA-CAMPAGNA.md`, il conto dei minuti della §2. Non cambiato: `milestone_pronte.py --pronte` stampa niente quando non ce ne sono, perché lo leggono i workflow, una riga per versione. Quinto giro, chiesto da Jfs su card (2026-12-10 09:22 UTC): **passa**, nessun difetto bloccante (serata, ADR e milestone in due o tre clic; 116 link e anchor senza rotture). Facoltativo non fatto: una riga che dica che `session next` lavora sul ramo `campaign-group-<nome>` (su `main` risponde «gruppo configurato: (nessuno)»), e la definizione di `continuo` e `da-collocare` anche in `LAVORO-RIMASTO.md`. Restano fuori: la data «Last updated» dello state del ramo di gruppo. Ogni giro ha trovato difetti nuovi più piccoli: il criterio del lettore si chiude con il giudizio di Jfs, non con un quarto giro.

### MS-0454 · 2026-12-09 · R-048 lotto 1: Fauci e il Signore della Guerra di Grimjaw, sei scelte chiuse

- **Data:** 2026-12-09
- **PR:** —
- **ADR:** ADR-0109
- **Nodo:** R-048
- **Temi:** inferred Fauci invisibilità sasso nebbia Grimjaw Signore della Guerra tiri salvezza punti abilità
- **Origine:** sei card di Jfs del 9/12 (18:02-18:03 UTC), portate dal coordinatore nel thread «Chiudere gli INFERRED di altri archi e Fauci».
- **Testo:** nessuno dei 23 INFERRED aperti aveva una risposta già data (cercato in memoria, memoria storica, coda, decisioni-schede, canone-tavolo). Jfs ha scelto la consigliata su tutte e sei: Fauci tiene la seconda invisibilità per dove Artemis non vede, come Tyrgarun; copre il sasso con l'Oscurità finché è invisibile e lo scopre dopo; coi PG protetti dall'acido tiene la nebbia e sposta il soffio su chi non lo è; in Sessione 2 non usa pergamene né pozioni; il Signore della Guerra dà 2 + Int punti abilità per livello (minimo 1, abilità del guerriero) e Tempra buona +3/+1/+1. I 13 marcatori diventano CANONE in ARC08-01, ARC08-02, ARC08-DEF-2 e Generale_Grimjaw. Lotto 2, sei card di Jfs sempre sulla consigliata: Ur-Vrax sta nella terza linea coi sacerdoti, la gemma all'occhio è solo aspetto, Vreek entra nella ritirata dei nani della Sessione 3, Xilthra risponde a Sonjak e sa della Corona e di Hella, il +2 ai TS di Re Thorek è la stessa runa della RI, Annientatore vale come Disruption dell'SRD; sulla card del martello Jfs ha scelto +2, Ritornante e Annientatore (+5 equivalenti, circa 50.300 mo, legale): Re Thorek passa da attacco +26 a +25 e da 1d8+12 a 1d8+11 (ARC08-01, ARC08-02, DEF-2 r.1162 e A.10, catalogo oggetti). Ur-Vrax non è una copia di Zog'tar (classe, scheda e era diverse). Altre sette card sulla consigliata: Dara non tira le prove di gruppo della Scena 4 (solo i quattro eroi); Sonjak sa solo il mandante e non chi guarda la stalla; la chierica sa che Hella cura solo se l'ha vista alla Tratta o alla Cena; il resto del tesoro di Regiarix sta nella tana sommersa; il grosso del tesoro di Lhesper nelle rovine e non è del drago; Azarr Kul non ha visto la Corona chiudere la mente di Thorik (scoperto alla prima magia fallita: testo scritto da me sul canone «non l'ha visto», da rileggere); il Ghostlord sa dei PG solo ciò che il lair gli mostra. Ultime quattro: Xal'thor passa a Zarim ciò che sa dei PG; Krusk entra all'Incontro 2A al cancello; il Collezionista è un mastermind manipolatore da rakshasa: colleziona ciò che gli allieta il piano e chi lo serve (anime, talenti, persone rare), con tattiche subdole e diaboliche, mai frontali (parole di Jfs, nessuna opzione le rispecchiava; ispirazione generica del collezionista di esseri rari, nessun elemento di opere protette); i due martelli restano due armi distinte, Antenati +3 di Thorek e Avi +2 di Borin (la card «stessa arma» è superata dal chiarimento). Booklet del Palio rigenerato con `dm.py booklet --format hb`.
- **Verifica:** `inventory_inferred.py --check`: 4 aperti, baseline da 30 a 0. Grimjaw: 14 punti dal Guerriero 11 con Int 8 più 3 della classe, 17 gradi, quanti ne spende la scheda (Intimidire 14, Cavalcare 3); nessun numero di scheda cambia.
- **Fuori dal repo:** `/mnt/project-files/r048-inferred-2026-12-09/SCELTE-DA-PORTARE-A-JFS.md`
- **Questioni aperte:** nessun INFERRED aperto nel perimetro di R-048. Da verificare: Annientatore come Disruption (costo equivalente +2) contro il «+3 ritornante» del martello di ThorekIl 16/12 Jfs ha chiuso su card anche le due domande dei prestigi arrivate da R-244: Abbathor incontrò un barbazu (patto dell'avidità), Vreek uccise un rivale aspirante nel sonno. Numero MS provvisorio, si rinumera al merge.

### MS-0455 · 2026-12-15 · Schede dei pregen di ARC-08: la carta di Harbek era più grande degli slot, e le schede giocatore non avevano l'equipaggiamento

- **Data:** 2026-12-15
- **PR:** —
- **ADR:** ADR-0118 ADR-0126
- **Nodo:** R-264
- **Temi:** pregen arc-08 harbek nala dara incantesimi slot equipaggiamento punto eroe carta
- **Origine:** Jfs 15/12 («mi sembra che manchino gli incantesimi per giorno e magari altre cose»); la riga del 15/12 in `plans/CHANGELOG.md`.
- **Testo:** Le schede giocatore di ARC08-02 §3 non hanno mai avuto incantesimi al giorno né equipaggiamento (verificato sulla prima versione del 2/7); i conti stavano nelle carte dei poteri di ARC08-15 e negli statblock di ARC08-01. La carta di Harbek era rimasta al dominio Guerra dopo la scelta del 19/11 (Arma Magica, Arma Spirituale, Potere Divino e Colpo Infuocato marcati come dominio, Comunione, nessun Santuario né Muro di Pietra) e aveva Cura Moderate ×3, Gravi ×2 e Critiche ×2: 8, 7 e 6 incantesimi su 7, 6 e 5 slot. Corretti con Protezione e Terra. Potere Divino: BAB 12 e For +6 dall'SRD (d20srd.org, Divine Power): +20/+15/+10, non +21/+16. Giusto Potere: For +4 e Cos +2 di taglia (SRD): +14 e 2d6+7, +12 pf. Handout di Harbek +14 → +13 (martello senza Arma Focalizzata). Furtivo di Nala nella carta +3d6 → +1d6 (canone del 19/11). Borin: Tempra +15 e Riflessi +5 (Guerriero 10 + Difensore Nanico 3, Cos 20), Postura Difensiva Tempra +17. Aggiunti: righe Equipaggiamento in ARC08-02 §3 e negli handout, incantesimi al giorno e CD di Harbek e Nala, incantesimi di Dara.
- **Trovato nel repo:** `08_La Battaglia Di Hammerfist/ARC08-15-HANDOUTS-GIOCATORE.md` · `ARC08-02-SCHEDE-PERSONAGGI-REGOLAMENTO.md` §3 · `ARC08-01-GUIDA-DM.md` §8 · `plans/PIANO-RIPRESA-ORCHESTRATA.md` R-264.
- **Misura:** incantesimi oltre gli slot nella carta di Harbek, 3 → 0; schede giocatore senza riga Equipaggiamento, 6 → 0.
- **Questioni aperte:** tabella del bardo di Nala (3.5 dà 3/4/4/2, la tabella PF1e del repo darebbe 5/5/3), livello d'incantatore di Dara (SRD: metà del ranger = 4; PF1e: 5 con 2/2), TS di Harbek e Nala (dipendono dalle tabelle private di Sacerdote delle Rune e Spia Maestra), CA e riduzione del danno di Giusto Potere (la carta dice 10/male, l'SRD 6/male a 12°), Tiro Multiplo a +15 non riscontrato, DMC di Yrsa 32 contro 30 calcolato dall'agente (da ricontrollare: l'agente ha dimenticato bonus di oggetti nei TS di Yrsa). Il rapporto del regolista ha sbagliato i TS di Yrsa (ignorava il mantello +3 e Volontà di Ferro): non si fida di quello senza ricalcolo.

### MS-0456 · 2026-12-16 · R-264: Potere Divino e Giusto Potere valgono insieme al gesto, e MS-0343 è corretta sui numeri SRD

- **Data:** 2026-12-16
- **PR:** —
- **ADR:** ADR-0118
- **Nodo:** R-264
- **Temi:** pregen arc-08 giusto-potere potere-divino libretto gesto srd
- **Origine:** Jfs sulle card del 16/12 («Potere Divino di Harbek: lanciarlo costa il gesto del round?», «La regola del gesto vale per ogni incantesimo di 3° o più?»), dopo il giro playtester sui sei PDF stampati.
- **Testo:** Il libretto ARC08-18 §5 dice che *potere divino* e *giusto potere* valgono per il round in cui si lanciano «insieme al gesto Combattere». Jfs aveva scelto prima la regola generale dal 3° (lanciarli è il gesto Incantesimo); sulla card del 16/12, che rimetteva la domanda dopo una premessa mia sbagliata sul libretto, ha scelto «Insieme al gesto (come il libretto)». Le carte e l'introduzione di ARC08-15 tornano a quel testo (#900 e #903 avevano la regola del gesto). MS-0343 dava Giusto Potere a +16/+11, 2d6+9, +24 pf, RD 10/male: la SRD 3.5 (Righteous Might) dà For +4, Cos +2, armatura naturale +2 e RD 3/male che a 12° diventa 6/male, quindi +14/+9, 2d6+7, CA 23, +12 pf, RD 6/male. La riga di MS-0343 porta una nota di correzione; il criterio di R-179 era già stato invertito.
- **Decisioni:** vale il testo del libretto (insieme al gesto Combattere); la regola del gesto dal 3° scritta nelle carte il 16/12 mattina è superata dalla card delle 11:09.
- **Verifica:** `grep -c "in quel round non fai Combattere"` nell'handout = 0; `grep -c "10/male"` = 0.
- **Questioni aperte:** TS di Dara e BAB di Nala restano su card (classi non SRD).

### MS-0457 · 2026-12-16 · Audit di ARC-08: mancano DEF-3 e DEF-4, e il cortile del 1372 non riprende quello del 372

- **Data:** 2026-12-16
- **PR:** —
- **ADR:** ADR-0118
- **Nodo:** R-265
- **Temi:** arc08 hammerfist 372 1372 mappe def-3 def-4 coerenza-epoche
- **Origine:** Jfs 16/12 (portare l'ARC-08 al livello delle AP, mappe coerenti fra il 372 e il 1372); la riga del 16/12 in `plans/CHANGELOG.md`.
- **Testo:** `ARC08-DEF-3` e `ARC08-DEF-4` non esistono: le Sessioni 3 e 4 vivono nella Guida DM. Nelle mappe del 1372 la porta del 372 (Porta Interna) e la statua non stanno più sullo stesso asse (6 colonne, 9 m), «B2 è la torre nord del 372» sta a 57 m dalla statua mentre nel 372 la torre è a 10,5 m, e sette oggetti su otto del cortile del 372 non compaiono in nessun file del 1372. Nessuna decisione datata di Jfs conferma «B2 = torre del 372»: nella ZONE è `[INFERRED]`. I verificatori di mappe danno 0 errori e voto medio 97 ma non confrontano le epoche.
- **Trovato nel repo:** `plans/esperimenti/arc08-def-2026-12-16/AUDIT-E-PIANO-ARC08.md` · `plans/esperimenti/a3-arc08/ZONE-HAMMERFIST-372-1372.md` · `08_La Battaglia Di Hammerfist/Mappe/Hammerfist-L2-REVISED-Ultra-Clear.md` · `07_il Portale Della Forgia Eterna/Mappe/ARC07-MAPPE-DEFINITIVO.md` (M7-B).
- **Misura:** oggetti del cortile del 372 presenti nel 1372, 1 su 8; scarto porta-statua, 9 m.
- **Questioni aperte:** card S1 (dove sta il nucleo del 372) e S2 (quali oggetti restano) a Jfs; S3 (dove stanno 3Y e 3Z rispetto a M7-E e M7-F) dopo la PR del thread sul fronte sotterraneo.

### MS-0458 · 2026-12-16 · R-266: il confronto fra il cortile del 372 e quello del 1372 diventa una misura

- **Data:** 2026-12-16
- **PR:** —
- **ADR:** ADR-0099
- **Nodo:** R-266
- **Temi:** arc08 hammerfist 372 1372 mappe verificatore sovrapposizione
- **Origine:** Jfs 16/12 (mappe del 1372 coerenti col 372); la riga del 16/12 in `plans/CHANGELOG.md`.
- **Testo:** `qualita_mappe.py` e `collaudo_mappe.py` giudicano ogni mappa da sola e non vedono che il cortile del 1372 non riprende quello del 372. Il nuovo verificatore legge le ancore di M7-B e le confronta con 2A e H3-1. Baseline di main: 1 oggetto su 8 presente, asse porta-statua a 6 colonne (9 m), torre nord a 38 colonne dalla statua invece di 7, atrio a 3 colonne e largo 4 invece di 2. Le tolleranze (asse 1 colonna, torre nord 4, atrio 2 e 1) sono proposte e aspettano Jfs. Il test sul corpus fissa gli id dei rilievi, non i numeri: si aggiorna con il lotto L2.
- **Trovato nel repo:** `scripts/sovrapposizione_372_1372.py` · `plans/sovrapposizione-372-1372.json` · `scripts/tests/test_sovrapposizione_372_1372.py` · `.github/workflows/ci.yml`.
- **Misura:** oggetti presenti 1/8; scarti 3/3.
- **Questioni aperte:** le tolleranze e il passaggio da testing a stable (R-129).

### MS-0459 · 2026-12-16 · R-274..R-285, il tavolo del DM: lo stato della scena è dato nostro, il resto si prende dalla community

- **Data:** 2026-12-16
- **PR:** —
- **ADR:** ADR-0181
- **Nodo:** R-274
- **Temi:** tavolo-del-dm stato-scena dadi audio youtube foundry dungeon-revealer maptool
- **Origine:** Jfs, 16/12 (caricare una mappa, salvare posizione, quota e iniziativa invece delle foto; dadi con modificatori semplici; audio con playlist ed effetti da eventi dei token; spunto da MapTool; riusare ciò che esiste).
- **Testo:** Foundry resta il tavolo e le sue posizioni, quote, iniziativa e dadi non si riscrivono; il ripiego locale ha una pagina minimale (scelta A di Jfs). Owlbear 2.0 è un servizio ospitato (SDK MIT, app non autoospitabile) e non è un ripiego. Dungeon Revealer (ISC, attivo) non ha tracker, quota né iniziativa documentati: prova A+B solo in testing e dopo A stabile (R-281). MapTool (AGPL-3.0, Java) è spunto per l'interfaccia, non componente. L'unico pezzo scritto da noi è `stato_scena` con il suo verificatore (R-274), condiviso con il thread ARC-08; i numeri R-270..R-273 erano prenotati da ARC-08. YouTube: le Developer Policies letti il 16/12 vietano di scaricare, tenere offline e suonare da un lettore non visibile; NewPipe e yt-dlp non entrano nel repo. Perimetro di YouTube su card.
- **Decisioni:** pagina minimale nostra; regola dei tipi dei modificatori spenta per difetto (somma in chiaro) e accesa dai dati del sistema; la semplicità si misura in passi contro Foundry, Fantasy Grounds e MapTool, con Fantasy Grounds ancora non letto.
- **Verifica:** `piano_ripresa.py --check` integro a 217 punti; `validate_docs.py --sorgenti` e `validate_prosa.py --documenti` verdi sulla ricerca.
- **Questioni aperte:** card su YouTube; il PRD del PF1e per la regola dei modificatori; la specifica Universal VTT; Fantasy Grounds e il formato dati di Dungeon Revealer non letti.

### MS-0460 · 2026-12-16 · ARC-08 DEF-2: le analisi esterne verificate e il fronte sotterraneo dalle gallerie di Zeth

- **Data:** 2026-12-16
- **PR:** —
- **ADR:** ADR-0118
- **Nodo:** R-286
- **Temi:** arc08 hammerfist def-2 gallerie-zeth mina railroad nani-al-cuore camera-di-mina
- **Origine:** richiesta di Jfs del 15/12 («analizza e integra correggendo gli errori nell'ARC-08 per eliminare il railroad»), le sue card del 15 e 16/12, e la riga del 16/12 in `plans/CHANGELOG.md`.
- **Testo:** Le quattro analisi esterne sono dati, non canone, e sono state confrontate col repo riga per riga (`/mnt/project-files/arc08-analisi-esterne-2026-12-15/VERIFICA-ANALISI.md`). Il report definitivo era corretto nei difetti (90 nani contro 82 all'incrocio, commento HTML su Grimjaw, capitano al posto di Grimjaw, Dara, default del flashback, «colpo a segno» contro RD e RI, battente ovest) anche se citava file con nomi sbagliati; le altre tre analisi poggiavano su un modulo che non è il nostro («il Salto del Rubino» come luogo, Re Thrain, Ugar, un secondo contatore di Punti Difesa). Si è salvata l'idea di una mina sotto le torri, riscritta con le gallerie di Zeth del 372 DR e con il Morale della rocca come unico contatore. In `ARC08-DEF-2` Scena 5 è entrato il fronte sotterraneo: i guastatori vengono da una frattura sotto lo sfiato di drenaggio murato sul fianco nord-ovest; la rete è mista (tratti di Zeth e rami nanici scavati dopo il 372); la mina scatta nella notte del Giorno 2 e nessun esito è scritto prima dei dadi. L'ogre Frantumapietra passa da 77 a 80 pf (100 in ira) in `Bestiario/mostri/ogre-frantumapietra-barbaro6-cr9.md`.
- **Decisioni:** D23-D27 del piano master (tabella `decisioni-dm`, eco del 15 e del 16/12); `[CANONE — DM 2026-12-15]` per «fronte sotterraneo» e «il +1 al morale per il drago ferito»; `[CANONE — DM 2026-12-16]` per le scelte sul fronte, per «posizione della camera di mina» e per «quanti nani al Cuore».
- **Misura:** `ARC08-DEF-2` 2.846 → 3.428 righe; marche `[INFERRED —` 0 → 36 in DEF-2 e 0 in `ARC08-10`; `validate_modules.py` 0 errori prima e dopo; `conformita_statblocchi.py --master` 0 conti che non tornano prima e dopo; `coerenza_campagna.py fatti` su `08_La Battaglia Di Hammerfist` 0 contraddizioni prima e dopo, con 85 → 89 entità e 350 → 360 occorrenze.
- **Questioni aperte:** il master resta alfa: manca il lettore a freddo sul testo definitivo e il voto cieco di Jfs sul box (ADR-0075, ADR-0093); le 36 marche aperte (la frattura, la scala dei livelli, i rimandi alle griglie); G1 e G2 delle griglie da rifare con R-268.
- **Solo qui:** la scelta A su «posizione della camera di mina» (camera subito sotto le fondamenta, scala murata dalla cantina) e su «quanti nani al Cuore» (somma dei PFU del Registro, 90 solo massimo) è del 16/12 12:54 (ora di Roma), thread ARC-08; il criterio di R-286 sul testo fuori dallo storico perché «bocca nascosta» sta nei blocchi storici.

### MS-0461 · 2026-12-16 · Specchietti degli artefatti: i tre quarti battono la metà, e tre risposte di Jfs

- **Data:** 2026-12-16
- **PR:** #902
- **ADR:** —
- **Nodo:** R-172
- **Temi:** specchietti, Bracieri, salto obliquo, Durik, pegno del Topazio
- **Origine:** quattro risposte di Jfs del 16/12 (08:05-08:07 UTC) alle card nate dal lettore a freddo dopo la #664.
- **Testo:** il salto obliquo torna ai tre quarti (su = (punti − ⌈punti/4⌉) × 1,5 m, avanti = (punti + ⌊punti/2⌋) × 1,5 m; 7 punti: 7,5 m su, 15 m avanti), anche nel salto normale; supera la metà scelta il 5/12 in 05b, 05c e scheda 05. Durik distrutto è polvere, solo il Seme III lo richiama per 1 ora. Il pegno del Topazio vale per chi non è «fedele di Moradin». La Trinità dei Bracieri vale per chi la porta con Corona e Anello entro 9 m.
- **Misura:** `validate_specchietti --richiedi-tutti` 5/5 artefatti, 0 errori; `validate_prosa` senza tic.
- **Questioni aperte:** la card sul «click» di Durik (Collana r.99) non ha risposta.

- **Questioni aperte:** «utilizzare congegni magici» e «utilizzare oggetti magici» sono entrambe in `sistemi/dnd35/dati/abilita.toml` (righe 17 e 24), lasciate così per non toccare `validate_prosa`. Dove il criterio si misura serve la cache: senza `riscontro_srd.py scarica` esce 1.

### MS-0462 · 2026-12-01 · ARC-08 al 14° e Fauci di Palude drago Vecchio, GS 16

- **Data:** 2026-12-01
- **PR:** #559
- **ADR:** ADR-0109 ADR-0146
- **Temi:** arc08 arc09 fauci drago-nero vecchio gs16 wbl tesoro livello-14 livello-15 el apl diagonale 05b gemme classi lotta deflagrazione coerenza-residui px
- **Origine:** riga del 2026-12-01 «ARC-08 al 14° e Fauci di Palude versione A» in `plans/CHANGELOG.md`
- **Testo:** Scelte di Jfs del 1/12 su card. Con 1 punto la diagonale del Salto Fiammeggiante (`05b`) non si muove; superata il 16/12 dalla regola dell'obliquo di MS-0461, che al riallineo vince in `05b`. Dopo la battaglia per Thorik, Tordek e Artemis il 15° viene al primo riposo; Hella no. Il WBL di `ARC08-13` si misura sul 14° (DMG: 13° 110.000 mo, 14° 150.000, 15° 200.000 per PG); la versione al 13° resta fra i marcatori storici. La Guida agli Scontri (3B e 4A) ha una riga «Controllo EL (solo verifica, non dichiarato)» con APL 14 e tetto 18, perché l'EL non è ancora marcato. Fauci passa da adulto avanzato (GS 15) a Vecchio pieno (GS 16), con CA 36 e 40 solo con armatura magica: soffio 16d4, RI 22, tattiche fuori portata. Motivo del Boost log: il gruppo fa circa 55 danni a round e ha Bane e Dragondoom, e con la fuga a 112 pf la scheda vecchia arrivava alla soglia in 3 round. EL 16 contro APL 14 (+2), sotto il tetto 18. La scheda fino al 2026-11-30 sta nei blocchi storici di `ARC08-01`, `ARC08-02` e del Bestiario; `ERRATA-ARC08-35-Verification.md` §2 ha quella ancora precedente al corredo (CA 28). Classi dei PG al 14°/15°, scelte da Jfs su card il 2026-12-05 e marcate `[CANONE]` in `ARC08-01`, `ARC08-02` e nella Guida agli Scontri: Thorik guerriero 14, Hella ranger 1 / druida 13, Tordek guerriero 4 / monaco 10, Artemis warlock 14. Ne seguono i numeri. La Lotta di Thorik è +19 (attacco base +14, FOR 20 da `PG/schede/thorik.yaml`): la presa di Fauci riesce 83 volte su 100 (erano 86), la fuga 21 su 100 (erano 18) e 31 con lo *Scosso* (erano 26), e i totali di danno sono circa 120 e circa 145 (stretta 19 invece di 20). La Lotta di Tordek ingrandito è +25 (attacco base +11); la CD del Pugno stordente è 17 + mod. di Sag. La Deflagrazione di Artemis è 6d6: la tabella del warlock (`sistemi/dnd35/dati/invocazioni.toml`) dà 6d6 dall'11° al 13° e 7d6 al 14°, meno 1d6 per il Dono del 2026-09-25 (scelta di Jfs del 9/12, MS-0365, che su main dà 5d6 al 13°); senza il Dono 7d6. Fino al riallineo del 16/12 questa PR scriveva 7d6, contando un dado in più al 13°. Pelle coriacea di Hella resta a +5, tetto raggiunto dal 12° livello. PX di Hammerfist (Jfs 2026-12-06, a parole sulla card): al −1000 i PG sono al 13°, nel presente al 14°, il livello passa durante il salto del Rubino; i PE del 3B e della Sessione 4 si ricalcolano a GS costante con il fattore 14/13×2^(−1/2) della tabella 2-6 del DMG: 2.600 → 1.980, 4.600 → 3.504, totale 5.484 (1.371 per PG); il passaggio al 15° di Thorik, Tordek e Artemis non cambia. Talenti di Thorik al 14° e 15°: Jfs li lascia da confermare (card del 2026-12-06).
- **Verifica:** box read-aloud 602 → 600 con `misura_craft --box` (residui 21; tolte due note di verifica in blockquote), 607 → 605 dopo il riallineo del 16/12 (residui 22); attesa del 2C in `STATO-E-ORDINE` aggiornata; catalogo a 391 voci, `validate_bestiario` ok; il cancello dei numeri non dà scarti nuovi; il gate pre-push è verde tranne «Plans discipline», che questa voce e la riga del CHANGELOG chiudono. Con le classi al 14°: tolti due `[INFERRED]` sui numeri di Artemis e Thorik, baseline 33.
- **Questioni aperte:** (1) `ARC08-DEF-2`, Giorno 3: EL circa 16,3 contro il tetto 16 dei pregen. Deciso da Jfs il 2026-12-01 (card «Come riporto il Giorno 3 del DEF-2 sotto il tetto?», opzione C): si lascia EL 16,3, eccezione al tetto voluta dal DM. (2) La ricchezza in ingresso dei PG non è nel repo: `ARC08-13` §2 resta `[INFERRED]` a 60-80.000 per PG. (3) Gemme di Re Thorek: 30.000 per PG (A), 50.000 (B) o la terza opzione (C), da scegliere. (4) La fuga di Fauci: deciso da Jfs il 2026-12-01 (card «A quanti pf fugge Fauci?», opzione A), 112 pf, un terzo dei 337 della versione A; `state.md` sul ramo di gruppo dice ancora «sotto 50 pf» e va corretto lì. (5) ARC-09 assume APL 13 e ingresso al 13°, ma il gruppo ci arriva al 14° e poi al 15°: il WBL di `09_…/Arco-Post-Hammerfist-TESORO-WBL-AUDIT.md` §1.2 è da rifare dal suo autore. Il 15° del WBL non è verificato sul libro. (6) Residuo di coerenza dichiarato in `plans/coerenza-residui.json` per Tordek (`classi`): `ARC07-DEF-1` (Terros) è prima del salto del Rubino e lo ha monaco 9, ed è giusto così; la riga si toglie quando il rilevatore distingue gli archi.
- **Trovato nel repo:** `Bestiario/villain/Fauci_di_Palude.md` · `08_La Battaglia Di Hammerfist/ARC08-01-GUIDA-DM.md` · `08_La Battaglia Di Hammerfist/ARC08-13-TESORO-WBL-AUDIT.md` · `08_La Battaglia Di Hammerfist/ERRATA-ARC08-35-Verification.md` · `PG/Artefatti/Artefatti-Pg/Tordek/05b_Bracieri_Salto_Fiammeggiante.md` · `scripts/monster_catalog.yaml`
- **Fuori dal repo:** card di Jfs del 2026-12-01 («A · Vecchio pieno (GS 16)», «CA 40, solo armatura magica», «prendono il 15°?»)
- **Solo qui:** rinumerata da MS-0263 a MS-0339, MS-0340, MS-0345 e infine MS-0462 ai riallinei con main del 2026-12-05, del 2026-12-06 e del 2026-12-16, dopo MS-0461. Al riallineo del 16/12 Fauci tiene la versione A (CA 36/40, RI 22) contro la CA 33/41 con *scudo* che main aveva in `ARC08-DEF-2`, e prende da main il CANONE del 9/12 sulla fuga sotto ~230, il morale del 15/12 e la Disintegrazione riscritta.

### MS-0463 · 2026-12-17 · R-030: dm.py regole e la guardia sull'aiuto degli estrattori

- **Data:** 2026-12-17
- **PR:** #933
- **ADR:** ADR-0099 ADR-0126
- **Temi:** r-030 v1.2.0 fatto-guide dm-py regole estrattori verifica-scheda
- **Origine:** riga del 2026-12-17 «R-030: `dm.py regole`» in `plans/CHANGELOG.md`
- **Testo:** Il criterio `fatto-guide` della v1.2.0 chiede un comando dm.py per gli strumenti nuovi. Jfs ha scelto su card «Colma prima, poi confermo» (17/12 06:24 UTC). `dm.py regole` ha tre azioni (`verifica`, `estrai-classi`, `estrai-liste`) e inoltra gli argomenti agli script, che restano in `plans/esperimenti/` (ADR-0099). Senza azione elenca le azioni ed esce 2.
- **Verifica:** test nuovo rosso prima del codice (6 falliti, 3 passati), poi verde; `pytest` sui test `dm_*` 42 passati; `tools_manifest.py --check` 183 conformi; `validate_docs.py --sorgenti` verde; `gate_locale.py --pre-push` 61 passi, 0 rossi.
- **Questioni aperte:** gli estrattori veri non sono stati lanciati via dm.py perché riscrivono i dati; la suite pytest completa non è stata eseguita in locale. La conferma di `fatto-guide` è di Jfs.
- **Trovato nel repo:** `scripts/dm.py` · `scripts/tests/test_dm_regole.py` · `scripts/tools.manifest.json` · `scripts/README-automation.md`
- **Solo qui:** gli estrattori non hanno `--help`: passato come primo argomento è letto come percorso e ha riscritto `classi_manuali.toml` e `liste_incantesimi_dndtools.toml` a zero voci (ripristinati con git checkout, fuori dal diff). Per questo `dm.py regole estrai-* -h` stampa l'uso ed esce 2 senza lanciarli.

### MS-0464 · 2026-12-17 · R-168: anche il 14B pareggia la linea di base e non la supera, il giudice resta fuori

- **Data:** 2026-12-17
- **PR:** #935
- **ADR:** ADR-0174
- **Nodo:** R-168
- **Temi:** giudice automatico prosa, Qwen3-14B, Kaggle, linea di base spaCy, kappa, bias di posizione
- **Origine:** card di Jfs del 15/12 «Rilancio adesso il 14B su Kaggle?», scelta «Rilancia ora» il 16/12; R-168 aspettava solo questa misura.
- **Testo:** la v4 del kernel `rs-r168-giudice` era stata annullata in coda senza girare. La v5, identica (nf4, `device_map={"": 0}`), è partita il 16/12 alle 08:02 UTC ed è finita alle 17:07: carico 258 s, diretto 131, rubrica 177, fewshot 450, cot 4.413, cot5 27.278. Sul sottoinsieme qualità, diretto 0,661 [0,534; 0,769] κ 0,333; cot 0,661 con 35 pari su 59; cot5 0,644; rubrica 0,627; fewshot 0,576. Il diretto sceglie A nel 13,6% dei casi e la coerenza fra ordini è 0,271: il verdetto segue più la posizione che il testo.
- **Decisioni:** ADR-0174 scarta anche il 14B; il nodo R-168 si chiude con esito negativo. Dal 4B al 14B l'accordo sale di 0,017 e il κ di 0,047: la taglia, nella stessa famiglia, non basta.
- **Misura:** `misura.py` sui cinque jsonl, set sha256 `d97003cd…2dc4ca`; `tabella.py` rigenera `RISULTATI.md`.
- **Questioni aperte:** le strade del punto 6 di ADR-0174 (giudice Claude via API, reward model) restano chiuse finché il DM non vota altre coppie.

### MS-0465 · 2026-12-17 · R-030: fatto-guide della v1.2.0 confermato, estrattori rieseguiti

- **Data:** 2026-12-17
- **PR:** #936
- **ADR:** ADR-0099 ADR-0126
- **Temi:** r-030 v1.2.0 fatto-guide estrattori dndtools pcgen
- **Origine:** riga del 2026-12-17 «R-030: `fatto-guide`» in `plans/CHANGELOG.md`
- **Testo:** Su card Jfs ha scelto «a+b»: confermare la guida e rieseguire gli estrattori (17/12 15:18 UTC). Gli estrattori sono stati lanciati in modalità `--check`, senza scrivere, con le pagine scaricate in una cartella fuori dal repo (338 pagine di classi, 24 di incantesimi) e un clone di PCGen: i due file di dati risultano aggiornati.
- **Verifica:** `estrai_classi.py PAGINE --pcgen CLONE --check` «classi_manuali.toml aggiornato»; `estrai_liste_dndtools.py PAGINE --check` «liste_incantesimi_dndtools.toml aggiornato»; `milestone_pronte.py` per la 1.2.0 resta con `nodi-fatti` da chiudere.
- **Questioni aperte:** la scelta c (rendere i diagrammi con mmdc) non è stata presa; i diagrammi restano non resi.
- **Trovato nel repo:** `plans/milestone.json`
- **Solo qui:** il download delle pagine ha avuto un timeout su una pagina di classi (curl, 40 s) al primo giro e nessuno al secondo; github.com via curl dà 403 ma `git clone` funziona.

### MS-0466 · 2026-12-17 · Specchietto della Collana: il click di Durik vuol dire «il bersaglio è sotto»

- **Data:** 2026-12-17
- **PR:** #940
- **ADR:** —
- **Nodo:** R-172
- **Temi:** specchietti, Collana, Durik, percezione tellurica
- **Origine:** scelta di Jfs del 17/12 sulla card del click di Durik, opzione consigliata, riferita dal coordinatore.
- **Testo:** nello specchietto della Collana di Hella (r.99) il click di Durik è scritto «Durik ti avvisa con un click: il bersaglio è sotto». Chiude la quinta e ultima card nata dal lettore a freddo dopo la #664.
- **Misura:** `validate_specchietti --richiedi-tutti` 5/5 artefatti, 0 errori.
- **Questioni aperte:** nessuna su questo punto.

### MS-0467 · 2026-12-16 · R-264: Nala ha BAB +9, la Spia Maestra è lo Spymaster del Complete Adventurer

- **Data:** 2026-12-16
- **PR:** —
- **ADR:** ADR-0118
- **Nodo:** R-264
- **Temi:** pregen arc-08 nala spia-maestra bab spymaster
- **Origine:** Jfs sulle card del 16/12 («Ricalcolo dalle classi») e alle 15:03 («devi usare i siti web per controllare quelle classi di prestigio»).
- **Testo:** La Spia Maestra di Nala è lo Spymaster del *Complete Adventurer* p. 76 (variante a 7 livelli, dnd.arkalseif.info, controllato il 16/12): al 4° livello dà BAB +3, Tempra +1, Riflessi +4, Volontà +1, furtivo +1d6 dal 3°. Con Bardo 8 (+6) il BAB è +9, non +8: stocco +14/+9, Lotta +11, Combattere +14. I tiri salvezza +7/+14/+9 erano già giusti con quei numeri. L'altra tabella (realmshelps.net, Spymaster a 10 livelli di *Song and Silence*) dà Volontà +4 e furtivo dal 1°: non è quella della scheda.
- **Decisioni:** vale la variante del *Complete Adventurer* p. 76; ARC08-01, -02, -15, -18, DEF-1 e DEF-2 allineati.
- **Verifica:** `grep` di «+13» accanto a Nala nei file ARC08 senza risultati; test del simulatore 11/11, `validate_bestiario` ok.
- **Questioni aperte:** Mountain Warrior e le capacità del Cragtop Archer sono risolte il 18/12 (vedi sotto); Mountain Skin è del 5° livello e Dara ne ha quattro.
- **Dara, 17/12:** card «Dara: Highland Stalker o Cragtop Archer di Races of Stone?», Jfs sceglie **Cragtop Archer**. Classe di prestigio di Races of Stone (5 livelli; al 4° BAB +4, Tempra +4, Riflessi +1, Volontà +1, realmshelps.net); non dà Nemico Prescelto, i +6/+4/+2 restano canone del 25/11. Con ranger 8° dell'SRD (BAB +8, Tempra +6, Riflessi +6, Volontà +2) e Cos 18, Des 18, Sag 14: BAB +12, Tempra +14, Riflessi +11, Volontà +5 (erano +11, +12/+14/+9). Ogni bonus d'attacco di Dara +1 (arco +20/+15/+10, Lotta +15). Il simulatore degli scontri epici usava ancora Nala +13/+8: rifatto con Nala +14/+9 e Dara nuova, esiti e righe di ARC08-DEF-2 aggiornati (es. Borin con Dara: Gorthak fugge 88 → 84 su cento). Sul ramo di gruppo: #938.
- **Dara, 18/12:** Jfs sulle due card (consigliate): il Cragtop Archer chiede Mountain Warrior (Sopravvivenza 5 gradi, BAB +3), Dara lo prende al posto di Schivare (CA 21 → 20, contatto 14); capacità del 4° livello applicate (Scalatrice Abile, Vista Lontana −1 per incremento, Colpo dall'Alto +2 danni da posizione più alta, Tiro ad Arco, Tiro all'Orizzonte; Mountain Warrior +1 a colpire da posizione più alta). Nel simulatore Dara spara dalla torre: Gorthak fugge meno spesso (Borin con Dara 84 → 62 su cento, a 0 pf 16 → 38). Sul gruppo: #941, MS-0473.

### MS-0468 · 2026-12-18 · R-287: il fregio del margine esterno dei booklet e il carattere misurato contro gli AP

- **Data:** 2026-12-18
- **PR:** #942
- **ADR:** ADR-0184
- **Nodo:** R-287
- **Temi:** booklet, impaginazione, fregio, carattere, leggibilità, AP, tema typst
- **Origine:** richiesta di Jfs del 18/12 06:13-06:17 («il carattere scelto è leggibile […] misurandolo con gli AP Paizo e Wizards», fregio delle pagine destre degli AP «applicarlo con uno stile nostro, misurando»).
- **Testo:** negli AP il fregio c'è ma è di due tipi. Paizo (Burnt Offerings): linguetta piena d'angolo, 31 × 45 pt, senza testo, un colore per sezione del libro, solo sulle pagine destre; il nome della sezione sta nella testatina. Wizards (Red Hand of Doom): etichetta ruotata «PART I / THE WITCHWOOD» a un quinto dell'altezza, su tutte le pagine. Nessuno dei due ha il numero del capitolo nella linguetta. Il nostro tema (`fregio-margine`) fa una linguetta nel margine con titolo del volume ruotato e numero del capitolo in arabe; `fregio=destra|entrambe|nessuno`. Il carattere (EB Garamond) resta: x 4,2 pt contro 3,12 e 3,96, interlinea 1,27 contro 1,33 e 1,10, 61 caratteri per riga contro 65 e 61, contrasto 14,5 contro 20,8 e 16,4.
- **Misura:** `misura_fregio.py --base main --check` esce 0 su volume ARC07 (303 = 303 pagine) e serata (152 = 152), testo orizzontale identico; `misura_stampa` stessi numeri di main (0 sotto 7 pt, 0 fuori margine). PDF/UA-1 e PDF/A-2a restano validi.
- **Questioni aperte:** Jfs ha scelto il 18/12 su card «solo destre» (il default, come Paizo); resta aperto il nome in linguetta; se il fregio aiuti a ritrovarsi lo dice il DM alla cieca (R-169), non lo script. Fonti non aperte per la rete chiusa: testo di Legge e Bigelow 2011, WCAG 2.1 SC 1.4.3, Bringhurst di prima mano.

### MS-0469 · 2026-12-18 · R-289: una tabella che sta in una colonna non si spezza fra due colonne

- **Data:** 2026-12-18
- **PR:** #945
- **ADR:** ADR-0185
- **Nodo:** R-289
- **Temi:** booklet, impaginazione, tabelle, colonne, tema typst, voto cieco
- **Origine:** Jfs, voto cieco del 18/12 sul fascicolo R-169: coppia 1 («la tabella chi sgancia su 2 colonne invece che 1») e coppia 24 («tabella su due colonne invece che su una»).
- **Testo:** la causa era che una tabella in colonna era un blocco spezzabile e finiva metà in una colonna e metà nell'altra. Jfs ha scelto su card (18/12 15:17) «a tutta pagina se sono larghe»: da tre colonne in su la tabella scavalca; a due colonne, se in colonna è più alta di 12 cm e a tutta pagina ci sta, scavalca. Un blocco non spezzabile era stato provato e tolto: al Giardino di Sale e Calce p. 37 usciva dalla pagina.
- **Misura:** volume dell'arco 07: 303 pagine prima e dopo, 34 pagine rifatte, `misura_stampa` sotto i tetti; il test `test_tabella_colonna.py` fallisce con il tema di main e passa con il nuovo.
- **Questioni aperte:** la tabella più alta di 20 cm a tutta pagina si spezza ancora; Jfs deve rivedere le pagine rifatte; le tabelle di due colonne basse possono ancora spezzarsi fra colonne.

### MS-0470 · 2026-12-18 · R-222: nove manuali di dndtools in 404, la seconda fonte è PCGen

- **Data:** 2026-12-18
- **PR:** —
- **ADR:** ADR-0126
- **Temi:** r-222 dndtools pcgen manuali incantesimi non-raggiungibili fiendish-codex
- **Origine:** riga del 2026-12-18 «R-222» in `plans/CHANGELOG.md`
- **Testo:** Le nove pagine `spellsca`, `cadv`, `cc`, `cdiv`, `cmage`, `cscou`, `cwar`, `fc1`, `fc2` rispondono ancora 404 e non sono nella sitemap (al primo giro tre davano errore di rete o 522, al secondo tutte 404). PCGen ha gli incantesimi di sette libri e del Fiendish Codex II; nessun file per il Fiendish Codex I.
- **Verifica:** nomi degli incantesimi con lista di classe o dominio nei file `*_spells.lst` di PCGen, senza le righe `.MOD`, confrontati con le tre liste dei dati: Complete Arcane 99, Adventurer 70, Champion 52, Divine 131, Mage 160, Scoundrel 28, Warrior 8, Fiendish Codex II 18; 0 senza lista. `estrai_liste_dndtools.py --check` «aggiornato»; `pytest test_liste_dndtools.py` 14 passati.
- **Questioni aperte:** Fiendish Codex I (`fc1`) non misurato da nessuna fonte; le classi dei nove libri non riscontrate; il confronto è per nome, non per livello.
- **Trovato nel repo:** `plans/esperimenti/incantesimi-35-2026-11-12/estrai_liste_dndtools.py` · `scripts/tests/test_liste_dndtools.py` · `plans/esperimenti/regole-senza-omissioni-2026-11-12/COPERTURA-DNDTOOLS-2026-12-09.md`
- **Solo qui:** il confronto è stato fatto con uno script temporaneo, non committato; la prima versione contava anche le righe `.MOD` e le invocazioni di Complete Arcane come «mancanti» (420 su 567), un falso allarme: le invocazioni non hanno liste di classe.

### MS-0471 · 2026-12-18 · R-221, primo lotto: le manovre dei Tome of Battle per nome

- **Data:** 2026-12-18
- **PR:** —
- **ADR:** ADR-0126 ADR-0099
- **Nodo:** R-221
- **Temi:** r-221 manovre tome-of-battle dndtools pcgen sottosistemi plugin-regole
- **Origine:** nodo R-221 del piano di ripresa (residui dichiarati da ADR-0126 il 2026-12-10); riga del 2026-12-18 in `plans/CHANGELOG.md`.
- **Testo:** il file `sistemi/dnd35/dati/sottosistemi_residui.toml` elenca 204 manovre in 9 discipline, con nome, disciplina, tipo e livello. 200 voci hanno due fonti concordi (le pagine di srd.dndtools.org e `tob_abilities.lst` di PCGen), 4 ne hanno una sola (due coppie di probabile stesso nome: Absolute Steel / Absolute Steel Stance, e War Leader's Charge sotto Tiger Claw per dndtools e White Raven per PCGen) e lo dichiarano nel campo `fonti`. Per disciplina: Desert Wind 27, Devoted Spirit 26, Stone Dragon 24, Tiger Claw 24, Diamond Mind 22, Iron Heart 21, Shadow Hand 21, Setting Sun 20, White Raven 19. Una voce è esclusa perché le fonti discordano: Bloodletting Strike (Shadow Hand), Boost di 5° livello per dndtools, Strike di 5° per PCGen. Il file ha solo nomi e numeri, nessuna descrizione: le fonti non sono OGL.
- **Verifica:** `pytest scripts/tests/test_sottosistemi_residui.py`: 10 passati, rosso prima con 10 errori per file mancante. `sistemi.py --check` 0 problemi. `misura_plugin_regole.py --check` esce 0 e non cambia (3.5: 791/791 giuste, PF1e: 1059/1059). `verifica_scheda.py Bestiario --json`: 129 schede, 0 violazioni, 97 non verificabili, 21 verificate sul libro, identico prima e dopo.
- **Questioni aperte:** R-221 resta aperto e il criterio non è spuntato: il test copre solo le manovre. Mancano truename (l'elenco dei nomi non è nelle pagine dndtools lette), patto, magia delle ombre, incarnum, poteri psionici per nome, le manovre per classe (livello di accesso, numero di conosciute e pronte) e le varianti «Novice». La discordanza su Bloodletting Strike si risolve solo con il libro. Nessuna regola del verificatore legge ancora il file: finché non lo legge, il Bestiario non cambia.
- **Trovato nel repo:** `plans/esperimenti/r221-sottosistemi-residui/estrai_sottosistemi.py` · `scripts/tests/test_sottosistemi_residui.py` · `sistemi/dnd35/dati/sottosistemi_residui.toml` · `plans/esperimenti/regole-senza-omissioni-2026-11-12/COPERTURA-DNDTOOLS-2026-12-09.md`
- **Solo qui:** il numero MS-0471 è libero su main e su questo ramo (il controllo di sequenza lo esige), ma è già preso sui rami `origin/claude/r225-booklet-livello-notte-alba-1213-2` (0471-0474) e `origin/campaign-group-rumblingstone` (0471-0473). Chi fa il merge per secondo deve rinumerare la propria voce, e con essa i riferimenti nella riga del CHANGELOG e nel piano.
- **Correzione (2026-12-18, lotto 2):** i conti iniziali (219 voci, 185 con due fonti, 34 con una) erano gonfiati da 15 voci false: l'estrattore tagliava come titolo di disciplina il primo termine di nomi che iniziano come una disciplina (Iron Guard's Glare, Shadow Garrote, Shadow Noose) e dei nomi che seguivano un titolo non letto. Rilievo di Codex sulla #948, verificato: ora l'estrattore tiene intero il nome se PCGen lo conosce. Conti corretti: 204 voci, 200 con due fonti, 4 con una, 1 discordanza.

### MS-0472 · 2026-12-18 · R-221: la correzione del lotto 1, 204 manovre e non 219

- **Data:** 2026-12-18
- **PR:** —
- **ADR:** ADR-0126 ADR-0099
- **Nodo:** R-221
- **Temi:** r-221 manovre tome-of-battle estrattore codex regressione
- **Origine:** riga del 2026-12-18 «R-221, correzione del lotto 1» in `plans/CHANGELOG.md`
- **Testo:** Il rilievo di Codex sulla #948 (P2, arrivato dopo il merge) era vero: l'estrattore trattava come titolo di disciplina il primo termine di un nome che iniziava come una disciplina e produceva «Guard's Glare», «Garrote», «Noose», più voci doppie sotto la disciplina sbagliata (Martial Spirit e Vanguard Strike sotto Iron Heart). La regola nuova tiene intero il nome se siamo dentro un blocco già aperto e PCGen conosce il nome intero. I conti di MS-0471 erano gonfiati di 15 voci.
- **Verifica:** `estrai_sottosistemi.py` rilanciato su cache: 204 voci, 200 con due fonti, 4 con una, 1 discordanza. Prova nuova rossa sul file dati vecchio e verde sul nuovo; `pytest test_sottosistemi_residui.py` 11 passati.
- **Questioni aperte:** le 4 voci con una sola fonte sono due coppie di probabile stesso nome (Absolute Steel / Absolute Steel Stance; War Leader's Charge sotto Tiger Claw per dndtools e White Raven per PCGen): non si uniscono a mano senza il libro.
- **Trovato nel repo:** `plans/esperimenti/r221-sottosistemi-residui/estrai_sottosistemi.py` · `sistemi/dnd35/dati/sottosistemi_residui.toml` · `scripts/tests/test_sottosistemi_residui.py`
- **Solo qui:** il rapporto del regolista sul lotto 1 dava i conti sbagliati e non se ne è accorto; un controllo per nome contro PCGen sul file generato l'avrebbe visto. Lo stesso confronto vale per i lotti seguenti.

### MS-0473 · 2026-12-05 · R-169: un misuratore automatico dei booklet esiste solo per la parte che si conta

- **Data:** 2026-12-05
- **PR:** #658
- **ADR:** ADR-0187
- **Nodo:** R-169
- **Temi:** booklet impaginazione giudice vlm vedove orfane text-costs riempimento cieco typst
- **Origine:** ADR-0187, scritto il 18/12 dopo la scelta di Jfs (la prima proposta in forma ADR sta in `RICERCA.md` §4, senza numero). Domanda di Jfs del 5/12: un misuratore dello standard editoriale dei booklet di stampa, come quello della prosa (R-168).
- **Testo:** per la parte che si conta il repo ne ha già uno; per il giudizio (gerarchia, equilibrio, densità) esiste solo il metodo del giudice visione-linguaggio a coppie, e non si può ancora calibrare. I voti ciechi di Jfs sull'impaginazione, del 29/10, sono 8 coppie, e solo 4 hanno un esito netto: leggi-colore base 4, variante 0; interlinea 2 a 2. Con 8 coppie l'intervallo di Wilson di un giudice perfetto è 0,68-1 (8 su 8), quindi non si distingue da uno mediocre fortunato. Typst 0.15 ha `text.costs` a 100% per default, e `widow` e `orphan` a `0%` sono l'unico valore che le permette (documentazione di typst letta il 5/12): vedove e orfane sono quindi già impedite, e basta una guardia sul tema. Proposta: guardia su `text.costs`; giudice VLM in canale unstable con doppio ordine e maggioranza; prova a verità nota di 20 coppie (soglia 16 su 20) prima di chiedere tempo a Jfs; poi fascicolo cieco nuovo di almeno 40 coppie, e testing solo con limite basso di Wilson sopra 0,6.
- **Verifica:** vedove e orfane 0 e 0 su SERATA v3 e VOLUME v1.4 dell'arco 07. Rilevatore provato su 8 PDF sintetici: con i costi di default 0 casi veri e 0 trovati; con `widow` e `orphan` a 0% 5 orfane e 12 vedove vere, tutte trovate, 0 falsi positivi (rifatto il 5/12 dalla copia nel repo). Riempimento della pagina: mediana 0,75 in tutti e due i booklet; pagine sotto il 40%: 20 su 180 (SERATA) e 45 su 291 (VOLUME). Trovati 37 segni `>` di blockquote non convertiti nei PDF (SERATA p. 12, VOLUME p. 37, 38 e 264), una sola pagina controllata a vista.
- **Questioni aperte:** (1) Jfs ha scelto su card il 5/12 alle 12:03 UTC di votare il fascicolo cieco di 40 coppie dopo la prova a verità nota: la prova va fatta prima; (2) la guardia su `text.costs` non c'è; (3) `varianti_stampa.py` non sa fare una variante peggiorata di proposito, serve una variante di prova marcata; (4) i segni `>` vanno a un nodo a parte, perché sono un controllo di testo e non di impaginazione.
- **Seguito del 18/12:** il giudice VLM (Qwen3-VL 8B, poi 27B) fallisce la prova a verità nota (13/20 diretto, 8/20 affiancate, bias di posizione); le misure fisse da sole danno ragione a Jfs in 13 coppie su 23 (κ 0,16). Il giudice diventa a tre strati: misure fisse come guardia, regole di leggibilità con fonte, voto cieco di Jfs. Nel fascicolo cieco 3 (22 coppie) la variante più leggibile vince 16 a 4, con 2 pari (Wilson 0,58-0,92). Jfs sceglie su card il default corpo 10,8 pt e box in tondo: pagine da 1.355 a 1.430 sui 23 manifest, volume d'arco da 294 a 316, fuori margine 181 = 181. Col corpo più grande la scheda di Terros oscillava sulla soglia dei riquadri lunghi e il volume d'arco non convergeva (soglia da 0,33 a 0,25), e il Treant di Adamantio si spezzava fra due pagine nel modo «qui» (ora su una pagina a una colonna si spezza solo oltre il 92% della colonna, con test). Il box in tondo resta a 10 pt: combinazione non votata. `parole_ripetute`, in prova, sale in 10 volumi.

### MS-0474 · 2026-12-18 · R-291: le tabelle seguono gli AP, con una guardia di 12 cm

- **Data:** 2026-12-18
- **PR:** #951
- **ADR:** ADR-0188
- **Nodo:** R-291
- **Temi:** booklet, impaginazione, tabelle, colonne, tema typst, AP, Burnt Offerings, Red Hand of Doom, guardia
- **Origine:** Jfs, card del 18/12 «Quale regola per mettere le tabelle a tutta pagina?», scelta «Come gli AP, con guardia 12 cm» (l'opzione consigliata). Prima, il voto cieco del fascicolo R-169 (coppie 1 e 24); poi la richiesta di Jfs di ricavare dagli AP lo standard per le tabelle e di ridurre la distanza.
- **Testo:** nella funzione `tabella` del tema: da quattro colonne in su a tutta pagina; da una a tre in colonna; in colonna oltre 12 cm (`TABELLA-INTERA-IN-COLONNA`) scavalca se a tutta pagina non supera 20 cm (`TABELLA-FLOAT-MAX`), altrimenti scorre in colonna. `<!-- tabella: larga|colonna -->` vince sempre; una pagina a una colonna non scavalca. Tolte `TABELLA-SOGLIA` (rapporto 1,8 della #169) e `TABELLA-COLONNE-LARGHE` (da tre colonne, di ADR-0185). Supera in parte ADR-0185. Scartate: la regola di Jfs alla lettera (59 tabelle in colonna sopra i 12 cm), «come gli AP» senza guardia, la regola di ADR-0185.
- **Misura:** AP letti, campione piccolo (sei pagine a occhio per volume, `find_tables` di PyMuPDF legge male le tabelle trasposte): *Burnt Offerings*, 100 pp., nel corpo nessuna tabella dati, solo il sommario a tre colonne in mezza pagina; *Red Hand of Doom* pp. 7-117, 9 tabelle dati su 6 pagine, tutte in colonna (circa 37 % della pagina), 2-3 colonne, 2-14 righe, celle corte. Le nostre celle sono prosa (206 delle 208 tabelle da 2-3 colonne hanno una cella su più di 4 righe). Volume ARC07, 271 tabelle, 241 misurate in due colonne: a tutta pagina 214 prima e 128 dopo, in colonna 27 prima e 113 dopo, 86 cambiano, tutte da tutta pagina a colonna; pagine 325 → 322. `misura_stampa.py --tutti --check` esce 0 (22 booklet), `validate_booklets.py --stampa` esce 0 (22 compilati), 84 prove passate con pytest e con unittest.
- **Questioni aperte:** (1) 10 tabelle, prima e dopo, restano in colonna e più alte di una colonna (oltre 25,6 cm): sono quelle oltre i 20 cm a tutta pagina, scorrono e si spezzano fra le colonne; la guardia non le risolve e i tagli sono di Jfs. (2) Il confronto prima di implementare prevedeva 155 a tutta pagina e 116 in colonna, il conto sul volume compilato è 128 e 113: la differenza non è spiegata. (3) Le contingenze (coppia 24) restano in colonna e si spezzano fra le due colonne dentro una riga: le rivede Jfs, insieme alle altre pagine rifatte. (4) Il confronto con gli AP vale fino a un certo punto: celle brevi da loro, in prosa da noi.

### MS-0475 · 2026-12-18 · R-169: dove si legge il nuovo default dei booklet

- **Data:** 2026-12-18
- **PR:** #658
- **ADR:** ADR-0187, ADR-0122
- **Nodo:** R-169
- **Temi:** booklet impaginazione corpo tema typst documentazione
- **Origine:** la #658 ha cambiato il default del tema (corpo da 10,2 a 10,8 pt, box read-aloud in tondo) senza toccare ADR-0122, che dice ancora «10,2 pt», né il CHANGELOG della radice né `plans/INDEX.md`.
- **Testo:** ADR-0122 porta una nota di superamento che rimanda ad ADR-0187 e lascia intatta la decisione del 10 novembre. Il CHANGELOG della radice ha la voce «Cambiato» con le misure della MS-0473 (pagine 1.355 → 1.430, fuori margine 181 = 181, pagine corte 5 → 6). `plans/INDEX.md` ha la riga di R-169 accanto a quella di R-168.
- **Questioni aperte:** la guardia su `text.costs` (vedove e orfane) non c'è, e R-169 resta aperto per quella. Il box in tondo a 10 pt è una combinazione non votata.

### MS-0476 · 2026-12-19 · R-221, terzo lotto: la magia delle ombre del Tome of Magic per nome

- **Data:** 2026-12-19
- **PR:** —
- **ADR:** ADR-0126 ADR-0099
- **Nodo:** R-221
- **Temi:** r-221 magia-delle-ombre tome-of-magic dndtools pcgen sottosistemi plugin-regole
- **Origine:** nodo R-221 del piano di ripresa; riga del 2026-12-19 in `plans/CHANGELOG.md`.
- **Testo:** la tabella `[ombra]` di `sistemi/dnd35/dati/sottosistemi_residui.toml` elenca 69 misteri con nome, categoria, percorso, livello e fonti: 9 fondamentali, 21 da apprendista in 7 percorsi, 21 da iniziato in 7 percorsi, 18 da maestro in 6 percorsi. L'estrattore ha tre funzioni nuove (`misteri_dndtools`, `misteri_pcgen`, `unisci_misteri`): la prima legge `magic/shadowMagic/mysteries.html` di srd.dndtools.org, la seconda le voci «Shadow Mystery ~ Nome» di `tm_spells.lst` in PCGen. Il confronto fra le fonti dà 69 voci con due fonti, 0 con una, 0 presenti solo in PCGen, 0 discordanze. Il confronto ignora maiuscole e punteggiatura: 64 nomi combaciano uguali e 5 solo dopo la normalizzazione (PCGen scrive «Flesh Fails (Greater)» dove il sito scrive «Flesh Fails, Greater», e lo stesso per Life Fades, Shadow Evocation e Shadows Fade, più «Reflections of things to Come»); i 5 sono contati a parte nel toml, e la differenza è sulla chiave di PCGen (sul nome visibile ne differisce uno solo) (`nome_riscontrato_dopo_normalizzazione`). La voce «A Dummy Entry» di PCGen è un segnaposto e viene scartata. Il file ha solo nomi e numeri, nessuna descrizione di regola.
- **Decisioni:** si tiene la stessa forma del lotto 1 (campo `fonti`, nessun testo di regola), così il verificatore potrà leggere le due tabelle allo stesso modo. Le manovre non sono state toccate: restano 204.
- **Verifica:** `pytest scripts/tests/test_sottosistemi_residui.py -k ombra`: 5 passati. `misura_plugin_regole.py --check` esce 0 e non cambia. Il Bestiario non è toccato.
- **Questioni aperte:** il confronto è solo per nome. PCGen non porta percorso né livello, quindi questi due dati vengono da una sola fonte, dndtools, e non hanno una verifica indipendente: chi li userà in una regola dovrà riscontrarli sul libro. Restano da fare truenaming, patto, incarnum e i poteri psionici per nome; R-221 resta aperto.
- **Trovato nel repo:** `plans/esperimenti/r221-sottosistemi-residui/estrai_sottosistemi.py` · `scripts/tests/test_sottosistemi_residui.py` · `sistemi/dnd35/dati/sottosistemi_residui.toml` · `plans/esperimenti/regole-senza-omissioni-2026-11-12/COPERTURA-DNDTOOLS-2026-12-09.md`
- **Solo qui:** il numero MS-0476 è libero su main al 19/12; chi fa il merge per secondo rinumera la voce e i rimandi nel CHANGELOG e nel piano.

### MS-0477 · 2026-12-19 · R-221, quarto lotto: il patto del Tome of Magic per nome

- **Data:** 2026-12-19
- **PR:** —
- **ADR:** ADR-0126 ADR-0099
- **Nodo:** R-221
- **Temi:** r-221 patto vestigi tome-of-magic dndtools pcgen sottosistemi plugin-regole
- **Origine:** nodo R-221 del piano di ripresa; riga del 2026-12-19 in `plans/CHANGELOG.md`.
- **Testo:** la tabella `[patto]` di `sistemi/dnd35/dati/sottosistemi_residui.toml` elenca 51 vestigi con nome, livello, CD di legame, requisito e fonti. I livelli da 1 a 8 hanno 5, 5, 6, 10, 5, 9, 3 e 4 voci; i 4 epici (Amun-her Khepeshef, Gaia, Tkhaluuljin, Zuriel) non hanno CD di legame. L'estrattore ha tre funzioni nuove (`vestigi_dndtools`, `vestigi_pcgen`, `unisci_vestigi`): la prima legge `magic/pactMagic/vestiges.html` di srd.dndtools.org, la seconda le voci «Vestige ~ Nome» di `tm_abilities.lst` in PCGen. Il confronto dà 32 vestigi con due fonti che concordano su livello, CD e requisito, 0 discordanze, 0 presenti solo in PCGen. I 19 restanti hanno la sola dndtools, e il campo `fonti` lo dice: The Green Lady, Ahazu, Primus, Arete, i due Astaroth, Cabiri, Kas, Desharis, The Triad, Vanus, Zceryll, Ansitif, Abysm, Ashardalon e i 4 epici. I due Astaroth hanno lo stesso nome nella tabella e si distinguono dal titolo della scheda: «Astaroth, Diabolus of Baator» (CD 20, requisito sì) e «Astaroth, the Unjustly Fallen» (CD 22, requisito no). Nessuna descrizione di regola è copiata.
- **Decisioni:** stessa forma dei lotti 1 e 3 (campo `fonti`, solo nomi e numeri). Un epico presente in PCGen conta come discordanza, perché PCGen non li porta; la CD vuota è ammessa solo per gli epici. Il verificatore indipendente ha trovato questi due difetti nel confronto, latenti e già corretti, con prove nuove su `unisci_vestigi`. Il regolista ha riletto i dati dalle fonti: 0 errori.
- **Verifica:** `pytest scripts/tests/test_sottosistemi_residui.py`: 29 passati, di cui 12 con `-k patto` (classi `SottosistemiResiduiPatto` e `ConfrontoVestigi`). `misura_plugin_regole.py --check` esce 0 e non cambia. [manovre] resta 204 e [ombra] 69. Il Bestiario non è toccato.
- **Questioni aperte:** il libro non è nel repo. Un accordo fra dndtools e PCGen mostra che le due trascrizioni coincidono, non che la stampa dica lo stesso; i 19 vestigi a fonte unica non hanno nemmeno quel riscontro, e chi li userà in una regola dovrà guardare il libro. Restano da fare truenaming, incarnum e i poteri psionici per nome; R-221 resta aperto.
- **Trovato nel repo:** `plans/esperimenti/r221-sottosistemi-residui/estrai_sottosistemi.py` · `scripts/tests/test_sottosistemi_residui.py` · `sistemi/dnd35/dati/sottosistemi_residui.toml` · `plans/esperimenti/regole-senza-omissioni-2026-11-12/COPERTURA-DNDTOOLS-2026-12-09.md`
- **Solo qui:** il numero MS-0477 è libero su main al 19/12; chi fa il merge per secondo rinumera la voce e i rimandi nel CHANGELOG e nel piano.

### MS-0478 · 2026-12-19 · R-221, quinto lotto: il truenaming del Tome of Magic per nome

- **Data:** 2026-12-19
- **PR:** —
- **ADR:** ADR-0126 ADR-0099
- **Nodo:** R-221
- **Temi:** r-221 truenaming enunciati tome-of-magic dndtools sottosistemi plugin-regole
- **Origine:** nodo R-221 del piano di ripresa; riga del 2026-12-19 in `plans/CHANGELOG.md`.
- **Testo:** la tabella `[truename]` di `sistemi/dnd35/dati/sottosistemi_residui.toml` elenca 65 enunciati con nome, lessico, livello e fonti. Evolving Mind ne ha 43 (5, 8, 8, 8, 8 e 6 per livello da 1 a 6), Crafted Tool 10 (2 per livello da 1 a 5), Perfected Map 12 (3 per livello da 1 a 4). L'estrattore ha la funzione nuova `enunciati_dndtools`, che legge `magic/truenameMagic/utterances.html` di srd.dndtools.org. Ogni voce ha la sola dndtools, e il campo `fonti` lo dice. Il livello dell'elenco è riscontrato per nome con la scheda di dettaglio della stessa pagina: 65 su 65 senza differenze. È un controllo interno, non una seconda fonte. Nessuna descrizione di regola è copiata.
- **Decisioni:** fonte unica dichiarata, come consente il criterio del nodo R-221 («o una sola dichiarata») con ADR-0126 D-D, perché PCGen non elenca gli enunciati e ha solo i privilegi di classe del Truenamer (Utterances, Speak unto the Masses). La pagina serve l'apostrofo dei possessivi come carattere di sostituzione; nei dati torna «'» per inferenza dal modello lettera, carattere, s, e riguarda tre nomi: Knight's Puissance, Archer's Eye e Knight's Puissance, Greater. «Master of the Four Winds» ha nella scheda della stessa pagina il titolo «Master the Four Winds»: si tiene il nome dell'elenco e la discordanza interna è dichiarata nella nota del toml. Il regolista ha riletto la pagina: 0 errori, conti tutti confermati. Il verificatore indipendente ha trovato 0 problemi gravi; i suoi rilievi minori (riscontro per nome, prove del parser, nota sull'apostrofo, Master of the Four Winds) sono risolti nel codice e nei test.
- **Verifica:** `pytest scripts/tests/test_sottosistemi_residui.py`: 36 passati, di cui 8 con `-k truename` (classe `SottosistemiResiduiTruename`). `misura_plugin_regole.py --check` esce 0 e non cambia. [manovre] resta 204, [ombra] 69, [patto] 51. Il Bestiario non è toccato.
- **Questioni aperte:** il libro non è nel repo. I conti per lessico vengono dalla pagina: se il libro ne ha di più, la pagina è incompleta e la tabella con lei. Con la fonte unica, nome e livello non hanno un riscontro indipendente; chi li userà in una regola dovrà guardare il libro. Restano da fare l'incarnum e i poteri psionici per nome; R-221 resta aperto.
- **Trovato nel repo:** `plans/esperimenti/r221-sottosistemi-residui/estrai_sottosistemi.py` · `scripts/tests/test_sottosistemi_residui.py` · `sistemi/dnd35/dati/sottosistemi_residui.toml` · `plans/esperimenti/regole-senza-omissioni-2026-11-12/COPERTURA-DNDTOOLS-2026-12-09.md`
- **Solo qui:** il numero MS-0478 è libero su main al 19/12; chi fa il merge per secondo rinumera la voce e i rimandi nel CHANGELOG e nel piano.

### MS-0479 · 2026-12-19 · R-221, correzione dopo il merge: la marca di fonte privata e un rilievo falso

- **Data:** 2026-12-19
- **PR:** —
- **ADR:** ADR-0126
- **Nodo:** R-221
- **Temi:** r-221 marca private-source guida-marcature codex revisione tome-of-battle tome-of-magic sottosistemi
- **Origine:** due rilievi inline del revisore automatico Codex sulla #954, arrivati dopo il merge; riga del 2026-12-19 in `plans/CHANGELOG.md`.
- **Testo:** il primo rilievo (P1) era vero. Le tabelle [tob], [ombra], [patto] e [truename] di `sistemi/dnd35/dati/sottosistemi_residui.toml` vengono dal Tome of Battle e dal Tome of Magic, che non sono SRD, e non portavano la marca «[Private source — …]» che `docs/reference/GUIDA-MARCATURE.md` (riga 23) prescrive per i manuali fuori SRD. Il precedente è `gs.toml`, riga 5. Ora il toml e l'estrattore `plans/esperimenti/r221-sottosistemi-residui/estrai_sottosistemi.py` scrivono in testa due righe di commento: «[Private source — Tome of Battle e Tome of Magic (D&D 3.5), solo nomi e numeri]», con la precisazione che vale per le quattro tabelle. Il secondo rilievo (P2) era falso: Codex scriveva che l'estrattore dà «Amun-herKhepeshef», ma dà «Amun-her Khepeshef». Riletto dal regolista e da un verificatore indipendente (review:bug-hunter), e la rigenerazione del toml è identica byte per byte a quella su disco.
- **Decisioni:** la marca va nell'intestazione del file, come in `gs.toml`, e non in una riga per voce: il file è un'unica tabella di fonte dichiarata e le voci sono solo nome e numero. Niente numero di pagina, perché il dato per nome e livello viene da una pagina web e da PCGen, non da un'edizione stampata che qui si possa citare con una pagina. Il regolista non è stato chiamato: nessun dato cambia, solo una marca. Il P2 non porta a nessuna modifica del codice; la prova del dato giusto c'era già nei test del lotto 4.
- **Verifica:** `pytest scripts/tests/test_sottosistemi_residui.py`: 37 passati, uno in più dei 36 del lotto 5 (classe nuova `MarcaFuoriSrd`, che legge la testa del file prima di `[tob]` e controlla che ci siano la marca e le quattro tabelle). Dati invariati: [manovre] 204, [ombra] 69, [patto] 51, [truename] 65. `misura_plugin_regole.py --check` non cambia. Il Bestiario non è toccato.
- **Questioni aperte:** nessuna nuova. R-221 resta al 67% (4 su 6): restano l'incarnum e i poteri psionici per nome. La marca dice che la fonte è privata, non che il dato sia stato riscontrato sul libro: il libro non c'è nel repo.
- **Lezione:** il revisore automatico arriva dopo il merge, quando la PR è già chiusa e non compare più fra quelle da guardare. Prima di dare per chiuso un lotto, si leggono i commenti inline delle PR unite (`gh api repos/{o}/{r}/pulls/N/comments`) e si verifica ogni rilievo contro il codice e contro i dati: uno su due, qui, era sbagliato, e correggerlo a occhio avrebbe cambiato un dato giusto.
- **Trovato nel repo:** `docs/reference/GUIDA-MARCATURE.md` · `sistemi/dnd35/dati/gs.toml` · `sistemi/dnd35/dati/sottosistemi_residui.toml` · `scripts/tests/test_sottosistemi_residui.py`

### MS-0480 · 2026-12-19 · R-221, sesto lotto: i soulmeld del Magic of Incarnum per nome

- **Data:** 2026-12-19
- **PR:** —
- **ADR:** ADR-0126 ADR-0099
- **Nodo:** R-221
- **Temi:** r-221 incarnum soulmeld magic-of-incarnum pcgen sottosistemi plugin-regole
- **Origine:** nodo R-221 del piano di ripresa; riga del 2026-12-19 in `plans/CHANGELOG.md`.
- **Testo:** la tabella `[incarnum]` di `sistemi/dnd35/dati/sottosistemi_residui.toml` elenca 117 soulmeld, uno per coppia classe-nome, su 89 nomi distinti: Incarnate 47, Soulborn 32, Totemist 38. Ogni voce ha nome, classe e chakra (11 chakra distinte). Alcuni soulmeld hanno due chakra, e il Totemist ha in più la chakra del totem. L'estrattore ha la funzione nuova `soulmeld_pcgen`, che legge `magic_of_incarnum/moi_abilities.lst` di PCGen e tiene le sole voci base di tipo SpecialQuality.Soulmeld. Nessuna descrizione di regola è copiata.
- **Decisioni:** fonte unica dichiarata, come consente il criterio del nodo R-221 con ADR-0126 D-D. srd.dndtools.org non ha un elenco dei soulmeld: le pagine delle classi di baseMoi non li elencano, e `powersMoi.html` ha solo quattro poteri psionici (Open Chakra Psionic, Soul Crystal, Incarnum Fusion e la lista PSION/WILDER e PSYCHIC WARRIOR), che sono materia del criterio sui poteri psionici per nome. Altri siti non hanno dato un secondo riscontro. Perimetro: le tre classi del libro; Necrocarnate, Totem Giant e le altre classi di prestigio o razze restano fuori. Le 301 varianti «(Feet)» e «(Unbound)» sono escluse, perché sono forme dello stesso soulmeld. Il token spurio TotemistChakraXyX di PCGen non è una chakra e si scarta. Il regolista ha riletto il .lst in modo indipendente: 117 voci su 117, 0 errori. Il verificatore indipendente (review:bug-hunter) ha trovato 0 problemi gravi.
- **Verifica:** `pytest scripts/tests/test_sottosistemi_residui.py`: 41 passati, di cui 5 con `-k incarnum` (classe `SottosistemiResiduiIncarnum`). `misura_plugin_regole.py --check` esce 0 e non cambia. [manovre] resta 204, [ombra] 69, [patto] 51, [truename] 65. Il Bestiario non è toccato.
- **Questioni aperte:** il libro non è nel repo e non si sa se PCGen è completo, quindi un soulmeld mancante nel .lst manca anche nella tabella. Con la fonte unica, nome e chakra non hanno un riscontro indipendente: chi li userà in una regola dovrà guardare il libro. Essentia, legami e poteri non sono in tabella. Resta da fare il criterio dei poteri psionici per nome; R-221 resta aperto.
- **Trovato nel repo:** `plans/esperimenti/r221-sottosistemi-residui/estrai_sottosistemi.py` · `scripts/tests/test_sottosistemi_residui.py` · `sistemi/dnd35/dati/sottosistemi_residui.toml` · `plans/esperimenti/regole-senza-omissioni-2026-11-12/COPERTURA-DNDTOOLS-2026-12-09.md`
- **Solo qui:** la #956 (MS-0479) è unita; questa voce segue con MS-0480. Il toml porta anche la marca «[Private source — Magic of Incarnum …]» per la tabella [incarnum], come la #956 ha fatto per i due Tome.

### MS-0481 · 2026-12-19 · R-221, settimo lotto: i poteri psionici dell'SRD per nome

- **Data:** 2026-12-19
- **PR:** —
- **ADR:** ADR-0126 ADR-0099
- **Nodo:** R-221
- **Temi:** r-221 poteri-psionici expanded-psionics-handbook dndtools pcgen sottosistemi plugin-regole
- **Origine:** nodo R-221 del piano di ripresa, ultimo criterio; riga del 2026-12-19 in `plans/CHANGELOG.md`.
- **Testo:** la tabella `[poteri]` di `sistemi/dnd35/dati/sottosistemi_residui.toml` elenca 255 poteri dell'Expanded Psionics Handbook: 161 della lista Psion/Wilder (livelli 1-9 con 42, 29, 22, 17, 12, 12, 12, 8 e 7) e 94 della lista Psychic Warrior (livelli 1-6 con 34, 23, 16, 11, 5 e 5). Ogni voce ha nome, lista, livello e fonti; nessuna descrizione e nessun costo in punti. L'estrattore ha tre funzioni nuove: `poteri_dndtools` (da `magic/psionics/powers/powersAllCore.html`, liste per livello), `poteri_pcgen` (da `expanded_psionics_handbook/xph_spells.lst`, campo CLASSES incondizionato, dove Wilder vale la lista Psion/Wilder) e `unisci_poteri`. La classe di test è `SottosistemiResiduiPoteri`.
- **Decisioni:** due fonti per tutti e 255, come chiede ADR-0126 D-D. Il confronto è per nome normalizzato: 0 discordanze di livello o di lista, 0 voci solo in PCGen. Due nomi differiscono dopo la normalizzazione, «Déjà Vu» contro «Deja Vu» e «Insanity» contro «Insanity, Psionic», e si tiene il nome dell'SRD (conto in `nome_riscontrato_dopo_normalizzazione`). Perimetro: restano fuori i poteri di disciplina del Psion (88 voci PCGen con condizione PREVARGTEQ) e quelli dei manuali oltre l'Expanded Psionics Handbook (Complete Psionic, Storm Front e altri), dichiarati in `[[non_coperti]]` come `poteri_psionici_oltre_eph`. Il Psion usa la lista Psion/Wilder: in PCGen ogni Psion incondizionato ha il Wilder gemello allo stesso livello. Il regolista ha trovato 255 su 255 su dndtools con 0 discordanze. Un suo rilievo rosso sulle 11 voci Psychic Warrior era un falso positivo: nella riga PCGen il campo `CLASSES:Psychic Warrior=N` è separato da quello `Psion=N[PREVARGTEQ…]` ed è incondizionato; la dimostrazione è stata confermata dal verificatore. Il verificatore (review:bug-hunter) ha dato 0 problemi gravi e ha trovato un difetto latente: un campo con pipe e condizione veniva scartato per intero. Ora si scarta la singola parte, con un test nuovo.
- **Verifica:** `pytest scripts/tests/test_sottosistemi_residui.py`: 51 passati, di cui 8 con `-k poteri`. Il rilievo P2 di Codex sulla #958 era vero: `soulmeld_pcgen` ora ferma l'estrattore se i conti per classe non sono 47, 32 e 38, con un test. `misura_plugin_regole.py --check` esce 0. [tob] 204, [ombra] 69, [patto] 51, [truename] 65 e [incarnum] 117 invariate; la rigenerazione del toml è identica byte per byte. Il Bestiario non è toccato.
- **Questioni aperte:** il libro non è nel repo: due fonti concordi non provano la stampa, e un potere assente da entrambe manca anche in tabella. I poteri di disciplina del Psion e quelli dei manuali successivi restano senza dati. I punti potere non sono in tabella, quindi chi vorrà un costo dovrà cercarlo a parte. Con questo lotto R-221 ha 6 criteri su 6; la chiusura del nodo, col suo «Visto», spetta al merge.
- **Trovato nel repo:** `plans/esperimenti/r221-sottosistemi-residui/estrai_sottosistemi.py` · `scripts/tests/test_sottosistemi_residui.py` · `sistemi/dnd35/dati/sottosistemi_residui.toml` · `plans/esperimenti/regole-senza-omissioni-2026-11-12/COPERTURA-DNDTOOLS-2026-12-09.md`
- **Solo qui:** il difetto del campo con pipe e condizione non aveva toccato i dati di questo lotto: lo ha trovato la lettura del codice, non una discordanza. Il rilievo falso del regolista ricorda che un rosso va riprodotto sulla riga di partenza prima di toccare il codice.
