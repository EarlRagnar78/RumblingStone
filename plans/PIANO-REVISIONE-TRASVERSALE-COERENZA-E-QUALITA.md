# PIANO DI REVISIONE TRASVERSALE — Rituale P3B · Mappe · Artefatti

> **Stato (2026-12-09)**: 🟡 **~98%**. T1-T10 chiusi; T8 e T9 chiusi come
> superati con la card di Jfs del 27/11, l'SVG dei 16 narrativi di ARC-09
> passa ai master ARC09-DEF (§5). **T9-bis** è fatto (#539, riga 429): i Doni di
> Hella v1 sono usciti dai file vivi. Aperti: i tre rimandi al master P3B
> archiviato (pagina della Collana, `campaign-premise.md`, `campaign-artifacts.md`)
> e il residuo di **T10-h**, le immagini di Aegis Fang (stadi 0 e 1) e dei
> Bracieri dormienti, che aspettano la commissione del DM insieme a P12 di
> STATO-E-ORDINE §0. Il conto (R-057): 22 voci, 20 chiuse, T9-bis 7
> sotto-voci su 8, T10-h 29 pagine su 36, quindi (20 + 7/8 + 29/36) / 22 =
> 98,5%; con T8 e la chiusura di T9, superati, contati come aperti sarebbe
> 94,0%. Il ~96 dell'audit del 30/11 non esce da nessun conto. Verifica su `main` `21906369`. Le regole di §0 parlano del tavolo del 03/07
> («OGGI: ARC-07 P4 in corso»): da allora il P3B è stato giocato il 25/09, e
> il giocato sta sul ramo di gruppo `campaign-group-rumblingstone` (ADR-0007,
> ADR-0090).

> **Versione**: v1 (2026-07-03) — nasce dalle 3 domande del DM sui piani
> ARC-07/08/09 completati: (1) il costo della resurrezione di Hella deve
> essere una scelta giocabile, (2) tutte le mappe alla qualità delle mappe
> drow ARC-09 / degli AP 3.5-PF1e (con companion DM stile RHoD), (3)
> chiarezza degli artefatti vivi per DM e giocatori (modello: cartella
> Tordek). **Scopo**: documento autocontenuto da dare in pasto a engine AI
> a **lotti**; ogni task ha evidenza, azione, criterio di accettazione e
> **assegnazione engine** (§4). I task **T1-T4 sono GIÀ ESEGUITI** (sessione
> 1, 2026-07-03) e fanno da **esemplari di qualità** per i lotti restanti.
> **Gemelli metodologici**: `07_.../PIANO-REVISIONE-ARC07-...md`,
> `08_.../PIANO-REVISIONE-ARC08-...md`, `09_.../PIANO-REVISIONE-ARC09-...md`
> — le loro regole d'oro valgono anche qui.
> **Benchmark**: (interno) `SUPPLEMENTO-P1C-MAPPE-CAMPI-DROW-COMPLETO.md`
> per le mappe, cartella `PG/Artefatti/Artefatti-Pg/Tordek/` per gli
> artefatti; (esterno) *Red Hand of Doom* per i companion tattici, AP Paizo
> PF1e per handout e struttura.

---

## §0 — REGOLE D'ORO (identiche ai piani ARC — leggere prima di ogni lotto)

1. **`campaign/state.md` §0 vince** per la posizione del tavolo (OGGI:
   ARC-07 P4 in corso, solo Topazio acceso — D8/D16); §1/§6 sono "scritti
   in avanti" (stato preparato ARC-09): vedi
   `PG/Artefatti/ARTEFATTI-MATRICE-VERSIONI.md` [T4-a]. Canone modificato
   ⇒ riga di changelog in state.md §8, mai riscrivere la storia.
2. **D&D 3.5 SRD only**, italiano meccanico (CD, Osservare, Nascondersi).
   Niente 5e, niente FR post-1385 DR.
3. **Mai inventare** stat/poteri/fatti: flag `[INFERRED — needs DM
   confirmation]`. Le proposte di design nuove si marcano `[PROPOSTA —
   needs DM confirmation]` (es. sinergie future §3 del file SINERGIE).
4. **Un lotto = un commit** descrittivo. Dopo ogni lotto: grep del
   criterio di accettazione + aggiornare la checklist §5.
5. **Non cancellare file**: banner ⚠️ DEPRECATED/SUPERATA (D10). Eccezioni
   (temporanei Word `~$`, `~WRL*.tmp`) solo con conferma DM.
6. Mappe: scala **1,5 m/quadretto** dichiarata; la griglia markdown è il
   MASTER, gli SVG in `rendered/` sono artefatti generati (mai a mano).
7. **Esiti aperti (D13 ARC-09)**: trigger ai dadi e alle scelte dei PG,
   mai copioni — vale per il ramo del rifiuto e per gli stati EVOLUZIONE.

### Decisioni prese (T-D1…T-D5 — applicarle, non ridiscuterle)

| # | Decisione | Fonte |
|---|---|---|
| T-D1 | La resurrezione di Hella **non è mai in ostaggio**: i sacrifici comprano i DONI, non la vita. Il rifiuto è giocabile (alternative equivalenti + conseguenze + echi) | DM 2026-07-03 (domanda 1) → P3B §2-BIS |
| T-D2 | Qualità mappe = **griglia emoji master** (leggibile da umano) **+ SVG generato** (`scripts/render_map_svg.py`) **+ companion 3 blocchi** (Ambiente/Tattiche/Evoluzione). NO battlemap generate con AI raster (griglie inaffidabili); per estetica extra: Dungeon Alchemist/Dungeondraft come layer opzionale | DM 2026-07-03 (domanda 2) |
| T-D3 | Artefatti = **regola dei 3 documenti** (SCHEDA-DM con tabella di progressione · SCHEDA-GIOCATORE-STATO-ATTUALE · riga state.md §6), modello Tordek, censimento in ARTEFATTI-MATRICE-VERSIONI.md | DM 2026-07-03 (domanda 3) |
| T-D4 | Le **sinergie della Collana (Hella)** si sbloccano in gioco (quest ARC-09); restano [PROPOSTA] finché il DM non le convalida al tavolo | DM 2026-07-03 |
| T-D5 | **Assegnazione engine per lotto** (§4): esecutivo/ripetitivo → **Sonnet 5**; consolidamento/generativo/bilanciamento → **Opus 4.8**; **Fable** SOLO per i casi speciali marcati 🔶 (arbitrati di canone multi-file) | DM 2026-07-03 |
| T-D6 | **Corona / Stone's Awareness**: valgono **entrambe** le liste — Individuare Porte Segrete, **Scoprire Trappole** e **Comprendere Linguaggi** a volontà | DM 2026-07-04 |
| T-D7 | **Corona / Topazio**: tempo di attivazione = **1 ora** di concentrazione (vale l'HTML `02`; «10 minuti» del master superato) | DM 2026-07-04 |
| T-D8 | **Bracieri / Benedizione della Forgia Eterna**: permanente per la **campagna intera** (4 cariche/giorno, carica gratis su 18-20, Frantumare) | DM 2026-07-04 |
| T-D9 | **Campo Drow 2**: canonizzate le dimensioni **disegnate 65×53** (≈98×80 m); la dichiarazione «80×53 / 120 m» era imprecisa | DM 2026-07-04 |
| T-D10 | **state.md §6**: formato **doppia colonna** («Today at the table ARC-07 P4» / «Prepared ARC-09 entry») — T6c applicato | DM 2026-07-04 |
| T-D11 | **Temporanei Word** cartella Aegis (`~$gis Fang.docx`, `~WRL0191.tmp`): **rimossi** (`git rm`) | DM 2026-07-04 |
| T-D12 | **Libreria mostri/villain/PNG**: locazione standard = **`Bestiario/` a repo root** (catalogo statblock + dossier PNG + sorgenti PCGen storiche + token); vedi `PIANO-REVISIONE-LIBRERIA-MOSTRI-PNG-VILLAIN.md` | DM 2026-07-04 |

---

## §1 — LOTTO T-A: Fondazioni ed esemplari (✅ ESEGUITO, sessione 1)

### T1. P3B: il ramo del rifiuto — ✅ FATTO (2026-07-03)
- **Evidenza**: il rituale aveva costi fissi senza ramo "e se un PG
  rifiuta?" — agency limitata (domanda 1 del DM).
- **Fatto**: aggiunto **§2-BIS "Il ramo del rifiuto"** a
  `PortaleForgia-P3B-ResurrezioneHella-COMPLETO.md`: 3 strade per PG
  (dono/alternativa/rifiuto), tabelle di alternative equivalenti (Thorik:
  −2 COS / −3.000 XP / Aegis Fang senza Returning; Tordek e Artemis
  analoghe), conseguenze per Hella (dono mancante = assente), rifiuto
  totale → **3 slot-dono vuoti sulla Collana colmabili in gioco (quest
  ARC-09)**, reazioni di Moradin, varianti del risveglio, tabella echi
  formato ARC-09, nota di bilanciamento sull'asimmetria voluta dei costi.
  Banner "Agency (T1)" in testa al master.
- **Accettazione** ✅: nessun esito forzato; meccaniche solo SRD/canone;
  la scelta ONSCREEN di B2 resta il default.

### T2. Renderer SVG delle mappe — ✅ FATTO (2026-07-03)
- **Evidenza**: mappe in stili diversi tra archi; le emoji-grid revised
  sono lo standard più chiaro ma non stampabili "da AP".
- **Fatto**: `scripts/render_map_svg.py` (Python puro, zero dipendenze):
  parsa le griglie emoji nei fence markdown (righe numerate, intervalli
  `01-05`, righe saltate = ripetizione della precedente, marcate in
  grigio), palette uniforme (terreni pieni, token-cerchio per unità,
  icone per oggetti), coordinate A../01.., barra di scala 1,5 m, legenda
  italiana. Testato: **5 SVG generati e validati** (Campo Drow 1-2 ARC-09,
  Stanza della Corona + Sala Forgia ARC-07, Dirupo Mortale ARC-08) in
  `rendered/` accanto ai sorgenti; screenshot verificati a occhio.
  Documentato in `scripts/README-automation.md`.
- **Accettazione** ✅: `python3 scripts/render_map_svg.py <file> --list`
  trova le mappe; XML valido; leggibile da un umano senza il file sorgente.

### T3. Template companion mappa (Ambiente/Tattiche/Evoluzione) — ✅ FATTO
- **Evidenza**: solo le mappe drow e le FASI della Battaglia Finale hanno
  tattiche/evoluzione; RHoD lo fa per ogni mappa (domanda 2).
- **Fatto**: `campaign/templates/mappa-tattica-template.md` — regole di
  compilazione (scala, legenda universale, SRD, master markdown → SVG),
  3 blocchi obbligatori con struttura a tabella, **esempio compilato**
  consolidato dal Campo Drow 1 (stati A-D: routine → allarme → campo in
  fiamme → rotta; zero dati inventati, gli aggiunti flaggati [INFERRED]),
  checklist di adozione in 7 punti per i lotti T5.
- **Accettazione** ✅: template autosufficiente; l'esemplare non contraddice
  il file sorgente.

### T4. Artefatti: matrice + template + esemplari — ✅ FATTO
- **Evidenza**: cartella Corona con ~20 file senza gerarchia; scheda
  giocatore ferma alla "Fase 2"; sinergie senza data né Hella; state.md §6
  su due tempi non dichiarati (domanda 3).
- **Fatto**: (1) `PG/Artefatti/ARTEFATTI-MATRICE-VERSIONI.md` — censimento
  completo per artefatto con master eletti, ruoli, flag [T6] e nota
  [T4-a] sul doppio tempo di state.md; (2)
  `campaign/templates/artefatto-vivo-template.md` — regola dei 3
  documenti + struttura SCHEDA-DM con tabella di progressione; (3)
  esemplare Corona: `00_SCHEDA-GIOCATORE-STATO-ATTUALE.md` a **2
  snapshot etichettati** (oggi = solo Topazio; ingresso ARC-09 = 3 gemme,
  Rubino SPESO) + banner SUPERATA sulle 3 schede giocatore vecchie +
  banner di navigazione sul master DM; (4)
  `PG/Artefatti/SINERGIE-ARTEFATTI-MASTER.md` versionato — sinergie
  canone S1-S4, oggetti spesi, **sinergie future F1-F4 della Collana
  [PROPOSTA]** legate alle quest ARC-09 e agli slot-dono del ramo T1
  (riusano solo poteri già canonici), procedura di aggiornamento export.
- **Accettazione** ✅: un master per artefatto o flag esplicito; la scheda
  giocatore non spoilera; nessun potere nuovo spacciato per canone.

---

## §2 — LOTTO T-B: Mappe di tutta la campagna (T5)

### T5a. Rendering di massa + censimento — ✅ FATTO (sessione 2, 2026-07-03)
- **Azione**: eseguire il renderer su TUTTI i file-mappa degli archi
  00-09 (`*MAPPE*`, `*Ultra-Clear*`, `*Lotto*`, `TACTICAL-GRIDS*`,
  `*FASE*-MAPPA*`, atlanti); committare gli SVG in `rendered/`; produrre
  `MAPPE-CENSIMENTO.md` (repo root): per ogni mappa — file, parte/scena,
  scala dichiarata sì/no, griglia parsabile sì/no, companion presente
  (nessuno/parziale/completo), SVG ok/KO con motivo.
- **Fatto**: 34 file censiti (repo root: `MAPPE-CENSIMENTO.md`); **16 SVG**
  generati/rigenerati in 9 file sorgente (5 preesistenti dall'esemplare T2 +
  11 nuovi: Portale-Forgia L2, Hammerfist L2/L3, Hammerfist Lotto 1-3); 22
  mappe/file KO catalogati in 4 categorie di motivo (griglia ASCII non-emoji,
  diagrammi box-drawing pre-Ultra-Clear già deprecati, 16 file narrativi
  ARC-09 P2/P3 mai stati in formato griglia, atlanti/indici senza griglia
  per costruzione) — zero fix di contenuto in questo lotto.
- **Accettazione** ✅: censimento completo; ogni mappa parsabile ha il suo
  SVG; i KO hanno la riga di diagnosi (niente fix in questo lotto).

### T5b. Companion per mappe CON tattiche esistenti (engine: **Sonnet 5**) — ✅ FATTO (mappe da giocare; sessioni 4+9, 2026-07-03/04)
- **Azione**: per le mappe che già hanno sezioni tattiche/statblock
  sparse (censimento T5a), riorganizzare nei 3 blocchi del template —
  SOLO consolidamento, zero invenzioni; aggiunte inevitabili flaggate
  [INFERRED]. Ordine: prima le mappe delle parti DA GIOCARE (P3B, P5,
  ARC-08 assedio, ARC-09 quest imminenti), poi il resto.
- **Fatto (sessione 4)**: le 2 mappe **ARC-09 quest imminenti** (Campo
  Drow 1 e 2, `SUPPLEMENTO-P1C-MAPPE-CAMPI-DROW-COMPLETO.md`) e la mappa
  canonica dell'**ARC-08 assedio** (`Hammerfist-L2-REVISED-Ultra-Clear.md`)
  hanno ora i 3 blocchi AMBIENTE/TATTICHE/EVOLUZIONE inline, consolidati
  dalle sezioni sparse preesistenti (Tattiche Raid/Sabotaggio, Posizioni
  PG, Distanze, Punti Deboli) — zero dati inventati, [INFERRED] sulle
  soglie di morale/evoluzione non esplicite nei file originali.
- **Fatto (sessione 9)**: aggiunti i 3 blocchi AMBIENTE/TATTICHE/EVOLUZIONE
  a tutte le mappe REVISED delle parti da giocare mancanti — **ARC-07 Forgia**:
  PF-1 Stanza della Corona (boss Belkram), PF-2 Sala della Forgia (hub
  rituale P4→P3B→P5), PF-3 Corridoio del Fuoco, PF-4 Forgia Adamantina (boss
  Elder Fire Elemental); **ARC-08**: Hammerfist-L1 (ricognizione/Torrione),
  Hammerfist-L3 (evacuazione/Passaggi Antichi). Consolidati dalle sezioni
  sparse (POSIZIONI/TATTICA/DISTANZE/HAZARD/LIGHTING), zero invenzioni,
  [INFERRED] sulle soglie non esplicite. Griglie/SVG invariati (validate_maps
  verde).
- **Non serve companion** (già hanno tattiche organizzate per mappa):
  `Mappe/_ARCHIVIO/Portale-Forgia-L3-FINALE-REVISED.md` (Xorn Fauci di Diamante, skill
  challenge, Terros CR 16 — ha già SCHEMA TATTICO per mappa; il suo SVG
  manca solo per il formato a lettere, censito nota 2) e
  `Hammerfist-Lotto-3-FINALE.md` (SCHEMA TATTICO per ognuna delle 5 mappe,
  in gran parte doppioni delle REVISED già trattate).
- **Fuori priorità**: `Hammerfist-Lotto-1` (⚠️ DEPRECATED) e `Lotto-2`
  (variante della L2-REVISED già fatta) — non parti da giocare canoniche.
- **Accettazione** ✅ (per le mappe da giocare): checklist ①-⑦ del template
  soddisfatta su ogni mappa REVISED trattata; nessun dato nuovo non flaggato.

### T5c. Companion generativi + griglie mancanti (engine: **Opus 4.8**) — ✅ FATTO (sessioni 9-10, 2026-07-04)
- **Evidenza**: Campo Drow 2 ha griglia volutamente abbreviata
  (`[continues...]`); `SUPPLEMENTO-P1C-...-Description.md` è **0 byte**
  (task ARC-09 §161 aperto); molte mappe ARC-07/08 non hanno né tattiche
  né evoluzione.
- **Azione**: completare la griglia del Campo Drow 2 (80×53 dichiarato)
  coerente con le posizioni testuali; riempire o deprecare il file 0
  byte; scrivere i blocchi TATTICHE/EVOLUZIONE dove non esistono, con
  bilanciamento EL/GS coerente coi ricalibrati (metodo `Terros.md`) e
  morale/contromosse stile RHoD; statblock SOLO per riferimento a file
  esistenti o catalogo.
- **Stato (sessione 9)**: ⏳ **scoped/rinviato alle parti imminenti** (la
  regola T5c è "solo per le parti effettivamente imminenti al tavolo"; oggi
  il tavolo è ad **ARC-07 P4**, state.md §0). Punti chiusi/coperti:
  - **Parti imminenti (ARC-07/08)**: coperte da T5b (companion su tutte le
    REVISED da giocare); `Portale-Forgia-L3-FINALE` (Camera Sferica Boss /
    Terros CR 16, il climax P5) **ha già tattiche organizzate** — nessuna
    generazione necessaria, solo l'SVG manca per il formato a lettere
    (censito nota 2; riscrittura a griglia-emoji o estensione del parser
    resta opzionale).
  - **File 0-byte**: già risolto — `SUPPLEMENTO-P1C-...-Description.md` ha
    contenuto (censimento nota 7), riferimento nel piano superato.
  - **Griglia Campo Drow 2** ✅ **FATTA (sessione 10, 2026-07-04)**: era
    abbreviata (`[continues...]` + righe interne saltate); ora **completa** —
    53 righe, larghezza uniforme 65 colonne, strutture posizionate secondo le
    annotazioni (palizzata/cancelli/torretta/recinto ogre/tenda Wyrmlord/
    tesoro/prigioni), generata con script per uniformità, SVG rigenerato
    (validate_maps verde). ⚠️ Discrepanza dimensioni 65 col disegnate vs 80
    dichiarate flaggata `[needs DM confirmation]` nel sorgente (completata
    coerente con le posizioni, non allargata a foresta vuota).
  - **16 file narrativi ARC-09 P2/P3** ✅ **FATTI (sessione 10)**: aggiunto il
    companion 3-blocchi AMBIENTE/TATTICHE/EVOLUZIONE a **tutti e 16** —
    P1 Cerchio Hellas (Treant+Rituale+Campi Drow A/B/C); P2A Torre Invisibile
    L1-L5 (enigmi + boss Zalkatar a 3 fasi); P2B Torneo Dauth ×2 (duelli +
    invasione Githyanki); P2D Palio (corsa a Zone + assalto stalla, già con
    SVG a mano); P3 Battaglia Finale FASE0-4 (Notte Drow, Assedio, Ritualisti,
    Avatar, Circolo Mythal); P3 Ghostlord/Sabotaggio/Starsong. Consolidamento
    dalla prosa esistente (statblock rimandati ai file TESTO/STATBLOCCHI),
    esiti aperti (D13), [INFERRED] solo su soglie non esplicite.
  - **Resta opzionale (non serve per l'accettazione)**: dare a questi 16 una
    griglia-emoji per l'SVG è lavoro puramente estetico — da fare solo se il
    DM vuole la resa visuale per una scena specifica.
  - **➡️ Chiuso qui il 2026-11-27 (card di Jfs del 27/11, «ai master
    ARC-09»)**: gli SVG di P2A, P2B e P3 si fanno nei master ARC09-DEF, che
    scelgono la griglia migliore per sezione con il collaudatore delle mappe
    nel ciclo ([PIANO-MASTER-DEF](PIANO-MASTER-DEF-ARC08-ARC09-STANDALONE.md)
    S2). Farli qui vorrebbe dire lavorare su file che i master riscriveranno.
- **Accettazione** ✅: **zero mappe senza companion negli archi 07-09**;
  EL/CR dichiarati; esiti aperti (D13); [INFERRED] su ogni scelta di design.

## §3 — LOTTO T-C: Artefatti di tutti i PG (T6-T8) e propagazione rituale (T9)

### T6a. Igiene meccanica cartelle artefatti — ✅ FATTO (sessione 3, 2026-07-03)
- **Azione**: applicare i flag `[T6]` della matrice — banner 📸 sui 2 file
  Ring top-level; deprecare le copie html doppie della scheda Bracieri
  (`copy 2`, `Final`); `git mv` `Avvneture_per_nani.txt` (refuso);
  spostare/marcare il tooling locale di Tordek (`apply_styles.py` ecc.);
  chiedere al DM (flag, non agire) la rimozione dei temporanei Word.
- **Fatto**: banner 📸 aggiunti a `Ring of Chaotic Illumination.md` e
  `Ring_of_chaotic_illumination-master.md` (top-level, puntano al MASTER
  *Reforged*); banner 📸 in testa alle 2 copie HTML duplicate della scheda
  Bracieri (`... Final.html`, `... copy 2.html`); `Avvneture_per_nani.txt`
  (refuso, byte-identico al canonico) rinominato via `git mv` in
  `DEPRECATO-Avvneture_per_nani-refuso-duplicato.txt` con nota in testa;
  tooling locale di Tordek marcato in `README-tooling-locale.md` (path
  hardcoded alla macchina originale, non spostato in `scripts/` per non
  farlo passare per tool generico del repo); temporanei Word **non
  toccati** (restano flag `🗑️ in attesa di conferma DM`, coerente con la
  domanda aperta già in checklist §5). `ARTEFATTI-MATRICE-VERSIONI.md`
  aggiornata per ogni riga toccata. Zero contenuti narrativi/meccanici
  modificati.
- **Accettazione** ✅: ogni file della matrice ha lo stato che la matrice
  dichiara; matrice aggiornata; zero contenuti modificati.

### T6b. Consolidamenti Corona/Aegis/Cerebromorphosis — ✅ FATTO (sessioni 6-8, 2026-07-04)
- **Azione**: (1) fondere i near-dup Corona (`000_Corona_adamantio_ogetto`
  → assorbito nel master DM; eleggere una delle 2 `Schede_avvenimenti`);
  (2) estrarre il **master .md di Aegis Fang** dal docx/pdf (tabella di
  progressione inclusa: pre-risveglio → risveglio pieno post-Siege, fonte
  `05_Aegis_Fang_Final_Awakening.html`); (3) eleggere il master del
  sistema Cerebromorphosis di Artemis (IT vs EN, md vs pdf); (4) sync
  della sezione Corona di `campaign-artifacts.md` (oggi ferma al pre-P3).
- **Fatto (sessione 6)**:
  - **(2) Aegis Fang** ✅ — creato `00_Aegis_Fang-MASTER-DM.md` transcrivendo
    fedelmente il `.docx` (stadio base: +2 Returning Dwarven Waraxe
    *Dragondoom*, Ego 14, poteri inferiori) e `05_..._Final_Awakening.html`
    (Stadio 1, risveglio pieno post-Assedio: +4 Holy Returning, Ego 20,
    Ritornante inesorabile, Taglio del Cacciatore, Condotto Divino di
    Moradin). Tabella di progressione a 2 stadi; stato corrente = Stadio 0
    (state.md §6 conferma *pre-full-awakening*). Eco T9 «Filo dell'Ascia»
    riportato in § Costi. `[INFERRED]` su ogni mappatura SRD non esplicita.
    `.docx`/`.pdf` declassati a 📸 export storico. Matrice aggiornata.
  - **(3) Cerebromorphosis** ✅ — eletto `Italiano/cerebromorphosis_italian-final.md`
    come ⭐ MASTER (banner in testa); classificati gli altri: 📸 generazione
    inglese (`cerebromorphosis_system.md`, doppia byte-identica) · *annesso*
    il sottosistema party-intervention (`party_intervention_system.md`,
    `moradin_divine_guidance_italian.md`) · 📸 i PDF. Matrice §3 aggiornata.
- **Fatto (sessione 8) — Corona**:
  - **(1) near-dup**: `000_Corona_adamantio_ogetto.md` bannerato 📸 ASSORBITO
    nel master (il master prevale sui dati divergenti, es. prereq BAB);
    eletta `00_Schede_avvenimenti_...-ALT.md` (formulazione più chiara), la
    gemella 📸 SUPERATA. Matrice §1 aggiornata.
  - **Riconciliazione HTML gemme ↔ master/scheda**: aggiunto alla scheda
    giocatore il **+2 intuizione CA** di *Stone's Awareness* (era omesso;
    presente in master e HTML). **2 dubbi lasciati al DM** `[needs DM
    confirmation]` (banner nel master DM): Trappole↔Comprendere Linguaggi;
    Topazio 10 min↔1 ora. Resto coerente.
  - **(4) sync `campaign-artifacts.md`**: *Moradin's Insight* → "Active
    Powers" (Rituale 2 completato); +2 CA su *Stone's Awareness*; sblocchi
    corretti (Mantle = Rituale 3, aggiunta *Aura of the Eternal Forge* =
    Rituale 4) allineati al master. Matrice §7 marcata ✅.
- **Accettazione** ✅: regola dei 3 documenti rispettata per Corona, Aegis,
  Ring, Bracieri+Cintura, Collana; master eletto per Cerebromorphosis; `grep`
  oggetti spesi (Rubino, Cuore di Moradin) = **0 usi attivi**. Le poche
  divergenze HTML↔master irrisolvibili senza il DM sono flaggate, non
  indovinate.

### T6c. 🔶 state.md §6 a due tempi — ✅ FATTO (2026-07-04, conferma DM)
- **Evidenza**: nota [T4-a] della matrice — §0 al tavolo reale, §1/§6 allo
  stato preparato: ambiguo per chiunque prepari la sessione di stasera.
- **Fatto**: il DM ha scelto la **doppia colonna** (T-D10). §6 riscritto:
  una sola tabella con colonne etichettate **«Today at the table (ARC-07
  P4)»** e **«Prepared (ARC-09 entry)»** + banner d'uso in testa; la
  sezione "Spent" ora dichiara in quale tempo ogni consumo vale (il Cuore
  di Moradin è intatto al tavolo di oggi, speso solo nel tempo preparato).
  Nessuna contraddizione di canone emersa (niente arbitrato Fable);
  nessuna riga di storia riscritta. Changelog §8 aggiornato; nota [T4-a]
  della matrice marcata RISOLTA. Applicate nello stesso giro anche le
  decisioni T-D6/T-D7 (Corona) e T-D8 (Bracieri) sui rispettivi
  master/schede/reference.
- **Accettazione** ✅: un lettore capisce da §6 cosa vale STASERA senza
  leggere [T4-a]; nessuna riga di storia riscritta.

### T7. Schede giocatore STATO-ATTUALE per tutti — ✅ FATTO (sessione 7, 2026-07-04)
- **Azione**: dal template T4, generare le schede per **Aegis Fang** (dal
  master T6b), **Ring** (dal Revised: poteri costanti+attivati, crisis
  powers SOLO lato DM), **Bracieri+Cintura** (allineare la
  `05_..._Scheda_PG_Completa.md` al formato, aggiungendo il registro
  sblocchi), **Collana** (dalla scheda Hella, con i 3 slot-dono e lo stato
  post-rituale che il tavolo produrrà). Due snapshot dove serve (come la
  Corona).
- **Fatto**:
  - **Aegis Fang** ✅ — `00_Aegis_Fang-SCHEDA-GIOCATORE-STATO-ATTUALE.md`
    (Stadio 0 pre-risveglio; Pagina 2 "Risveglio pieno" gated, non stampare
    prima dell'Assedio; conditional T9 «Filo dell'Ascia»).
  - **Ring** ✅ — `ringOfChaoticIllumination/00_Ring-SCHEDA-GIOCATORE-STATO-ATTUALE.md`
    (poteri costanti + 6 attivati in IT meccanico; **poteri di crisi tenuti
    lato DM**, solo accennati).
  - **Bracieri+Cintura** ✅ — `Tordek/05_..._Scheda_PG_Completa.md` allineata
    (banner STATO-ATTUALE + registro sblocchi; Cintura già integrata nel
    cheat sheet come «Cariche Devastazione»).
  - **Collana** ✅ — estratto l'handout standalone
    `Hella/00_Collana-SCHEDA-GIOCATORE-STATO-ATTUALE.md` dal file combinato
    (Radicata attuale = Pagina 1; Fiorita/Foresta-che-Cammina = Pagina 2
    gated ARC-09); il file combinato `01_...` resta master DM con banner
    «non consegnare al giocatore». Slot-dono legati al ramo del rifiuto (T9).
  Matrice §2-§5 aggiornata (una scheda giocatore per artefatto). Corona già
  aveva la sua da T4.
- **Riconciliazione HTML↔md (2026-07-04, richiesta DM)**: le schede HTML
  contengono le modifiche ai poteri avvenute durante la Forgia Eterna → i
  loro valori sono i validi. Controllate contro le `.md`:
  - **Bracieri** ⚠️→✅: l'handout `.md` aveva **RD 3** (obsoleto) mentre
    master `01_`, stadio `03_` e HTML danno **RD 5/adamantio** → corretto.
    Aggiunti dall'HTML (assenti dalla bozza `.md`): **Frantumare (Shatter)**
    1/giorno su critico e la **Benedizione della Forgia Eterna** (contatto
    con l'Altare del Cuore di Moradin → 3→**4 cariche**/giorno + carica
    gratis su 18-20), già confermata in `00_Cintura_della_Devastazione.md`.
    Ricarica allineata ad "alba/8h" (HTML). `[dubbio → DM]` ✅ **RISOLTO
    (T-D8, 2026-07-04)**: la Benedizione vale per la **campagna intera**.
  - **Ring** ✅: HTML = export della `.md` Revised (numeri identici), nessuna
    variazione.
  - **Aegis** ✅: le modifiche dell'HTML (`05_..._Final_Awakening`) sono lo
    **Stadio 1** post-Assedio (P5), già gated in Pagina 2 e nel master;
    coerente con state.md §6 (*pre-full-awakening*). `[dubbio → DM]` ✅
    **CHIUSO da T6c/T-D10 (2026-07-04)**: la doppia colonna di §6 rende
    esplicito che l'Assedio (P5) NON è ancora giocato al tavolo → Aegis
    resta Stadio 0 oggi; lo Stadio 1 vive nella colonna «Prepared».
  - **Corona** ⏳: le schede HTML `02_/03_ Gemme` sono stati futuri; la loro
    riconciliazione col master DM rientra nel **T6b residuo** (near-dup
    Corona + sync `campaign-artifacts.md`) — vedi §T6b.
- **Accettazione** ✅: ogni PG ha UNA scheda stampabile senza spoiler (gli
  stadi futuri/crisi sono su pagine gated o lato DM); valori allineati alle
  schede HTML della Forgia dove differivano; dubbi marcati `[needs DM
  confirmation]`; matrice aggiornata.

### T8. Convalida sinergie Collana dopo la quest di Hella (engine: **Sonnet 5**, al momento giusto)
- **Azione**: quando il tavolo gioca Foresta Sacra/slot-dono: spostare le
  [PROPOSTA] F1-F4 convalidate in §1 del file SINERGIE, aggiornare
  state.md §6 + scheda giocatore Hella, rigenerare HTML/PDF con nuova
  data-versione, changelog §8.
- **Accettazione**: zero [PROPOSTA] attive in §1; export sincronizzati.
- **✅ SUPERATO (2026-11-27, card di Jfs del 27/11, «chiudere con
  l'avviso»)**. Il DM ha fatto canone F1-F4 il 2026-09-25 senza aspettare il
  tavolo (commit `b6eef4a8e`): `PG/Artefatti/SINERGIE-ARTEFATTI-MASTER.md` §1
  non ha `[PROPOSTA]` attive, e il primo criterio è soddisfatto. Le sinergie
  stanno nelle pagine a stadi di ADR-0071, che sono oggi l'export vivo. F1 e
  F4 restano 🔒 finché la condizione si gioca in ARC-09 (§3 r.58): è una
  condizione di gioco, non un compito di questo piano.
- ⚠️ **Avviso**: lo snapshot `PG/Artefatti/Artefatti-Pg/Sinergie_Artefatti_QuickReference.html`
  è fermo al contenuto di aprile (`7ca7e7f7a`) e non nomina né la Collana né
  Hella (0 occorrenze; così il PDF gemello). È superato dalle pagine a stadi, e
  rigenerarlo le duplicherebbe. Il banner D10 sull'HTML e la riga della
  MATRICE (`PG/Artefatti/ARTEFATTI-MATRICE-VERSIONI.md` r.249-250, che lo dà
  «da rigenerare») stanno fuori da `plans/` e non sono toccati qui: residuo per
  un lotto sugli artefatti.

### T9. Propagazione del ramo del rifiuto — ✅ FATTO (parte cross-link)
- **Azione**: cross-link della tabella echi T1 nei file bersaglio
  (`ARC08-03-REGISTRO-PERDITE.md`, hooks ARC-09, DM-QUICKSTART-ARC09):
  una riga "se al rituale è successo X, qui vale Y" per ciascun eco;
  dopo che P3B è GIOCATO: registrare l'esito reale in state.md
  (changelog) e chiudere i rami non presi con banner "non accaduto".
- **Fatto**: tutti e **5 gli echi** della tabella T1 hanno ora un box
  «↩ Eco/i del rituale P3B (T9)» nel file bersaglio, con default esplicito
  (rituale non giocato = doni pieni, nessun eco attivo) e link alla fonte
  (§2-BIS): (1) Thorik/sangue + (3) Artemis/scintilla →
  `08_.../ARC08-03-REGISTRO-PERDITE.md`; (2) Tordek/respiro →
  `09_.../...FASE0-NOTTE-DEI-DROW-TESTO.md`; (4) Rifiuto totale/slot-dono →
  `09_.../Arco-Post-Hammerfist-HOOKS-INTEGRATION-MASTER.md` §2 + cross-link
  §9; (5) Filo dell'Ascia/Aegis Fang → `PG/Artefatti/ARTEFATTI-MATRICE-VERSIONI.md`
  §2 (l'ancora della cartella Aegis Fang, in attesa del master `.md` T6b).
  Aggiunto anche un carry-over nell'intestazione di `DM-QUICKSTART-ARC09.md`.
  Path verificati (tutti risolvono); nessuna meccanica nuova (solo puntatori
  agli effetti già scritti nella tabella T1).
- **Resta da fare** (gated, post-gioco): quando P3B è GIOCATO al tavolo,
  registrare l'esito reale in `state.md` §8 (changelog) e chiudere i rami
  non presi con banner "non accaduto". Non eseguibile finché il rituale non
  è giocato (regola d'oro §0.1: mai riscrivere la storia in avanti).
- **✅ CHIUSO (2026-11-27, card di Jfs del 27/11)**, senza banner «non
  accaduto» su `main`. Il P3B è stato giocato il 25/09 senza rifiuti, e
  l'esito è registrato sul ramo di gruppo (sessione 4 e `state.yaml`, commit
  `d8ecd2b04` e `70709426d`). I banner andrebbero contro ADR-0007 e ADR-0090:
  `main` è il prodotto per ogni tavolo, e i rami non presi devono restare
  validi per un altro gruppo. La verifica ha trovato un difetto nuovo nei box
  di questo lotto, i Doni di Hella nella versione v1: è T9-bis.
- **Accettazione** ✅ (parte cross-link): ogni eco della tabella ha il suo
  aggancio nel file bersaglio; nessun eco orfano.

### T9-bis. I box di rimando T9 seguono i Doni v4-bis — ✅ FATTO (2026-11-27)

[engine: Opus, sessione principale, con la verifica del custode del canone · effort: alto · qualità: zero termini dei Doni v1 nei file vivi; nessun 🔴 del custode del canone]

- **Origine**: audit settimanale del 2026-11-27 sui piani fermi
  (`/mnt/project-files/audit-settimanale/piani-fermi-2026-11-27/A-ARC07-TRASVERSALE.md`,
  fuori dal repo), che ha trovato il difetto e lo ha chiamato T9-bis. Jfs,
  lo stesso giorno: riprendere i piani fermi, allinearli a quello che è stato
  fatto dopo e misurare cosa danno in più.
- **Il difetto**: il lotto dei Doni v4-bis del 2026-09-12 aveva aggiornato
  FASE0-TESTO e `ARTEFATTI-MATRICE-VERSIONI.md`, ma non i box di rimando di
  T9. Descrivevano ancora i Doni v1 (sangue e DR 3/−, scintilla e
  Spontaneous Rebirth, respiro e veleni drow) e puntavano al master P3B
  archiviato, `_ARCHIVIO/PortaleForgia-P3B-ResurrezioneHella-COMPLETO.md`.
- **Fatto**, con fonte `07_…/ARC07-DEF-3-RESURREZIONE-HELLA.md` §5:
  - [x] `08_…/ARC08-03-REGISTRO-PERDITE.md`: box degli echi riscritto sui
    tre doni v4-bis (Scudo del Custode, Pelle di Adamantio, Rovo Eldritch),
    con la reazione di Aegis Fang al rifiuto di Thorik;
  - [x] `campaign/DM-QUICKSTART-ARC09.md`: carry-over riallineato;
  - [x] `09_…/Arco-Post-Hammerfist-HOOKS-INTEGRATION-MASTER.md`: l'hook dello
    slot-dono vale per ogni seme dormiente e non solo per il rifiuto totale,
    come dice DEF-3 r.871-874; rimando di §9 a DEF-3 §5;
  - [x] `09_…/…FASE0-NOTTE-DEI-DROW-MAPPA.md` r.73: eco di Tordek e di Thorik;
  - [x] `07_…/ARC07-DEF-5-RITORNO-HAMMERFIST.md` r.919: la riga «Doni
    mancati» diceva ancora i Doni v1;
  - [x] `08_…/ARC08-11-PONTE-ARRIVO.md` r.23: rimando a DEF-3.
- **Verifica del custode del canone**: nessun 🔴; tre 🟡 corretti (la RD
  vale solo contro i colpi fisici; Thorik rifiuta il +2 di deflessione, che donato scende a +1;
  la reazione di Aegis Fang al rifiuto mancava in ARC08-03).
- **Misure, contro main `21906369`**: file vivi (fuori da `_ARCHIVIO/`,
  `plans/`, build e copie) con termini dei Doni v1 da 4 a 0; file vivi con il
  rimando al master P3B archiviato da 11 a 7. Dei 7, quattro sono rimandi
  storici legittimi (`ARC07-00-INDICE`, DEF-3, la matrice, il `.hb.md`
  generato) e tre sono residui fuori da questo lotto (vedi sotto).
  `validate_modules` 0 errori, `validate_prosa` e `validate_lingua` puliti,
  `verifica_rimandi` 0 violazioni.
- **Cosa dà**: per il tavolo attuale niente, perché su main il rito non è
  giocato e l'esito sta sul ramo di gruppo. Dà un canone giusto ai master
  ARC-08 non ancora scritti, che hanno ARC08-03 fra le fonti, e a ogni gruppo
  nuovo.
- **Resta aperto**:
  - [ ] i tre residui col rimando al master archiviato:
    `PG/Artefatti/Artefatti-Pg/Hella/01_Collana_dei_Semi_Eterni.md` r.10,
    `campaign/lore/campaign-premise.md` r.95,
    `skills/rumblingstone-campaign/references/campaign-artifacts.md` r.278;
  - [x] «il +2 di deflessione» di `campaign/state.md` r.93 e r.457 contro
    «metà del +2» di DEF-3 r.252: su richiesta di Jfs (27/11) confrontato con
    le schede degli artefatti. La Corona (`00_SCHEDA-GIOCATORE-STATO-ATTUALE`
    r.198-203) e la Collana (`01_Collana_dei_Semi_Eterni` r.101) chiamano il
    dono «il +2 di deflessione», e la Corona scende a +1: stesso effetto,
    nessuna correzione di state.md. I box di questo lotto usano il nome delle
    schede, con «scende a +1».

### T10. Audit dei poteri di tutti gli artefatti, stadi e versioni (2026-09-25)

Richiesta del DM: *«la scheda di Thorik non è aggiornata correttamente… controlla
bene i poteri di tutti gli artefatti e lo storico»*, poi gli stadi sul modello di
*Weapons of Legacy* con una controparte DM, e il versionamento. Audit:
`PG/Artefatti/ARTEFATTI-AUDIT-POTERI-2026-09-25.md`. Decisione strutturale:
[ADR-0071](adr/ADR-0071-gli-artefatti-crescono-per-stadi-e-ogni-pagina-ha-una-versione.md).

- [x] **T10-a** [engine: Opus, sessione principale · effort: xhigh · qualità: il DM riconosce la Corona che ricordava; nessun potere senza fonte] — audit potere per potere dei cinque artefatti su master, schede, PDF, moduli giocati e storia; la **Corona in quattro stadi**, otto pagine; i Doni v4-bis su Aegis, Anello, Bracieri; il registro delle versioni e `test_versioni_artefatti.py`
- [x] **T10-b** [engine: Opus · effort: alto · qualità: ogni stadio ha una fonte citata] — **l'Anello in quattro stadi**: S0, S1 (dal PDF di Lord of Sun and Shadow), S2 (il Riforgiato), S3 solo DM
- [x] **T10-c** (2026-09-25, sera) [engine: Opus · effort: alto · qualità: pagine S0/S1 dai file `04_` e dal PDF «Fuoco», S3 solo dopo la risposta del DM] — **i Bracieri a stadi**: S0 dormienti (G+DM), S1 Fuoco (la scheda 04 + DM), S2 (DM nuova), S3 *le Chiavi della Forgia* solo DM, bozza (D16)
- [x] **T10-d** (2026-09-25, sera) [engine: Opus · effort: alto · qualità: la materia di ARC-09 P1B/P1C riportata, non riscritta] — **la Collana a stadi**: S0 i semi (solo DM), Radicata, Fiorita e Foresta che Cammina solo DM, bozze (D17). P1B/P1C avevano quattro semi: riportati a tre
- [x] **T10-e** (2026-09-25, sera) [engine: Opus · effort: medio · qualità: i numeri di `05_Aegis_Fang_Final_Awakening.html`] — **Aegis Fang stadio 1**, giocatore e DM; resta la D15 (Dragondoom e poteri inferiori allo stadio 1)
- [x] **T10-f** (2026-09-25, sera) [engine: Opus · effort: medio · qualità: ogni voce col riferimento alla tabella dei prezzi SRD] — i **prezzi voce per voce**: audit §10. La *Mente Vuota* vale 120.000 mo e non 240.000 (dura 24 ore); la pagina del Manto taceva l'immunità mentale; le stime dei Bracieri erano sulla stesura superata
- [x] **T10-g** (2026-09-25, pomeriggio: 11 risposte applicate, D2 chiusa dalla fonte; resta D13) [engine: Opus · effort: xhigh · qualità: conferma esplicita del DM] — applicare le risposte alle domande qui sotto: togliere le marcature «da confermare», alzare la revisione delle pagine toccate, aggiornare `SINERGIE` (D1) e la skill
- [x] **T10-h** (2026-09-25, notte) [engine: Opus · effort: medio · qualità: ogni pagina viva ≤ 300 KB, niente immagini collegate] — **l'immagine dentro la scheda**, come nelle schede di prima: `incorpora_immagini_artefatti.py` dal dato `immagini-artefatti.json`, webp 480 px; `test_immagini_artefatti.py`; [ADR-0072](adr/ADR-0072-la-scheda-porta-la-sua-immagine-dentro.md). Mancano Aegis Fang e i Bracieri dormienti: da commissionare

<!-- decisioni-dm: TRASVERSALE-ARTEFATTI -->

| # | Domanda | Proposta |
|---|---|---|
| ~~D1~~ | La **Risonanza** fra Corona e Aegis Fang dei moduli giocati (+2 sacro ai TS, +1d6 sacro contro caotici o malvagi, *Richiamo Ancestrale*, *Eco degli Eroi*) è attiva dal P1? | **Deciso**: la stampa del 16/01, senza Eco degli Eroi |
| ~~D2~~ | Il blocco «Sinergia con Aegis Fang» del master vale dal Rituale 1? | Chiusa dalla fonte: il PDF del giocatore del 22/10/2025 lo mette al Rituale 4 |
| ~~D3~~ | I bonus di quando Thorik ha indossato la Corona (immunità alla paura, scurovisione 36 m, *Aura di Comando*, *Guida di Moradin*)? | **Deciso**: tutti e quattro |
| ~~D4~~ | I poteri del Topazio in P3 (*Percezione del Tempo*, *Visione Temporale*, *Rallentare il Tempo*) e il «+1 a tutti i poteri»? | **Deciso**: Percezione e Visione; tolti Rallentare e il +1 |
| ~~D5~~ | La deflessione dopo il Rituale 4 se Thorik ha donato: +2 o +3? | **Deciso**: +2 |
| ~~D6~~ | Al portale per −1.000: 1d10 anni a Thorik, e pegno o Tempra CD 25 ad Artemis? | **Deciso**: entrambi |
| ~~D7~~ | RD del Manto: 5/epico o 5/epico e male? | **Deciso**: 5/epico e male |
| ~~D8~~ | La Senzienza della Corona: Int 16, Sag 17, Car 18, Ego 20? | **Deciso**: sì, senza dominio |
| ~~D9~~ | Anello: i dettagli di crisi della prima versione, e la *Dualità Armoniosa*? | **Deciso**: vale il PDF riforgiato; Dualità tolta |
| ~~D10~~ | I livelli minimi del libro della Corona contano? | **Deciso**: indicativi |
| ~~D11~~ | Lo stadio 1 dell'Anello (Mask sveglio) è stato usato al tavolo? | **Deciso**: no, solo la crisi; pagina giocatore tolta |
| ~~D12~~ | Gli effetti della Opzione C sulla scheda di Artemis? | **Deciso**: la Fortezza Mentale |
| ~~D13~~ | I poteri del Caos Ultimo (Anello, stadio 3)? | **Deciso**: *Alba Voluta* e *Purificazione del Crepuscolo* (senza cura) 1/giorno; il potere del *Prezzo dell'Armonia* lo sceglie Artemis e lo eredita Zalkatar |
| ~~D15~~ | Aegis Fang allo stadio 1 tiene la *Dragondoom* e i poteri inferiori dello stadio 0? | **Deciso**: restano tutti (equivalente +8) |
| ~~D16~~ | Il terzo stadio dei Bracieri, *le Chiavi della Forgia* (Torneo di Dauth, Xal'thor)? | **Deciso**: approvato com'era proposto (La Chiave, Mente di Pietra, l'orologio) |
| ~~D17~~ | La Collana Fiorita e la Foresta che Cammina: i poteri? | **Deciso**: approvate come proposte; *Radici nel Mythal* in ogni cerchio consacrato |
| ~~D14~~ | Aegis Fang: i poteri usati al tavolo e mai scritti (Ritornante, *bane*, Tuono, Dragondoom)? | **Deciso**: vale la scheda del repo, Ritornante e Dragondoom (la punizione del MIC); niente *bane* né Tuono allo stadio 0 |

---

## §4 — ORDINE DI ESECUZIONE, ENGINE E BUDGET

> **Criterio T-D5**: Sonnet 5 esegue ciò che è **meccanico e verificabile
> col grep** (rendering, banner, consolidamenti 1:1, cross-link); Opus 4.8
> ciò che **crea o bilancia** (tattiche nuove, fusioni di generazioni,
> statistiche, negoziazione col canone); **Fable non serve di norma** —
> riservarlo ai 🔶 (arbitrati di canone multi-file, tipo T6c se esplode).
> Regole anti-spreco identiche ai piani ARC: passare all'engine SOLO questo
> file + i file del lotto + state.md §0/§6 (+ template pertinente);
> niente riletture di interi archi; un lotto = un commit.

| Sessione | Task | Tipo | Engine | Dipendenze |
|---|---|---|---|---|
| 1 | **T1+T2+T3+T4** | fondazioni + esemplari | ✅ eseguito (Fable, sessione 2026-07-03) | — |
| 2 | T5a (rendering di massa + censimento) | esecutivo | **Sonnet 5** | T2 |
| 3 | T6a (igiene artefatti) | esecutivo | **Sonnet 5** | T4 |
| 4 | T5b (companion da consolidare — parti DA GIOCARE prima) | consolidamento | **Sonnet 5** | T3, T5a |
| 5 | T6b (consolidamenti Corona/Aegis/Cerebro + sync reference) | consolidamento pesante | **Opus 4.8** | T6a |
| 6 | T5c (companion generativi + griglia Campo Drow 2 + 0-byte) | generativo/bilanciamento | **Opus 4.8** | T5a, T5b |
| 7 | T7 (schede giocatore tutti i PG) | derivativo | **Sonnet 5** | T6b |
| 8 | T6c (state.md §6 due tempi) | canone, delicato | **Opus 4.8** → 🔶 Fable se conflitti | T6b; conferma DM |
| 9 | T9 (propagazione echi rifiuto) | cross-link | **Sonnet 5** | T1; (post-P3B giocato per la chiusura) |
| 10 | T8 (convalida sinergie Hella) | canone leggero | **Sonnet 5** | quest ARC-09 giocata; T-D4 |

## §5 — Checklist avanzamento

- [x] T1 · [x] T2 · [x] T3 · [x] T4 — **LOTTO T-A COMPLETO (2026-07-03)**
- [x] T5a (sessione 2) · [x] T5b (sessioni 4+9: companion su tutte le mappe REVISED da giocare) · [x] T5c (sessioni 9-10: griglia Campo Drow 2 completata + companion su tutti i 16 file narrativi ARC-09) — **LOTTO MAPPE COMPLETO** (l'SVG dei 16 narrativi, opzionale, passa ai master ARC09-DEF: card di Jfs del 27/11)
- [x] T6a (sessione 3, 2026-07-03) · [x] T6b (sessioni 6-8, 2026-07-04: Aegis master + Cerebro eletto + Corona consolidata/riconciliata + campaign-artifacts sync) · [x] T6c (sessione 11, 2026-07-04: doppia colonna §6, conferma DM T-D10) — **LOTTO ARTEFATTI COMPLETO**
- [x] **T10-a · T10-b** (2026-09-25: audit dei poteri, Corona e Anello a stadi, versioni) · [x] T10-c · [x] T10-d · [x] T10-e · [x] T10-f · [x] T10-g (tutte le domande del DM chiuse, D13-D17 comprese) · [x] T10-h (l'immagine dentro la scheda)
- [x] T7 (sessione 7, 2026-07-04: schede Aegis/Ring/Bracieri/Collana) · [x] T8 (superato il 2026-11-27) · [x] T9 cross-link (sessione 5, 2026-07-04; chiusura superata il 2026-11-27) · [x] T9-bis (2026-11-27, #539: i box di rimando T9 sui Doni v4-bis; tre rimandi al master archiviato e la deflessione in state.md sono ancora aperti) — schede, sinergie, propagazione
- [x] T-D1…T-D12 — decisioni acquisite (2026-07-03/04); **ZERO domande DM
  aperte** (sessione 11, 2026-07-04: risolti Corona×2, Bracieri, Campo
  Drow 2, §6 doppia colonna, temporanei Word rimossi, locazione libreria).
  Restano SOLO i task gated sul gioco al tavolo: T8 (quest Hella giocata)
  e chiusura T9 (esito reale del P3B in state.md §8). *(2026-11-27: chiusi
  tutti e due come superati, card di Jfs del 27/11; T9-bis è poi stato fatto, #539.)*

### Infrastruttura CI (a supporto del lotto mappe)

- [x] **`scripts/validate_maps.py`** + step in `.github/workflows/ci.yml`
  (sessione 5, 2026-07-04): gate che fa rispettare in CI la regola d'oro
  §0.6 (griglia markdown = MASTER, SVG in `rendered/` = artefatti generati,
  mai a mano). Controlla, ad ogni push/PR: ogni `**/rendered/*.svg` è XML
  ben formato con radice `<svg>`; ogni SVG risale a un master `<stem>.md`
  (niente orfani); il re-render in memoria di ogni master riproduce
  byte-identici gli SVG committati (intercetta master modificati senza
  rigenerare o SVG editati a mano); rendering deterministico. Aggiunto anche
  `render_map_svg.py --help` allo smoke test dei tool DM. Così i lotti T5b/T5c
  che aggiungono mappe sono protetti da regressioni: chi tocca un master e
  dimentica `python3 scripts/render_map_svg.py <file>` rompe la CI.

---

## §6 — GIUDIZIO SINTETICO (per il DM)

**Domanda 1 (risolta al 100% in T1)**: il rituale ora è una scena a
decisioni — default invariato per chi accetta, alternative per chi
negozia, conseguenze giocabili (mai punitive-morali: la resurrezione non è
in ostaggio) per chi rifiuta, e il rifiuto totale genera quest invece di
punizioni. Gli echi sono nel formato che ARC-09 già usa.

**Domanda 2 (fondazioni fatte, volume nei lotti)**: la filiera è
markdown-master → SVG generato → companion 3 blocchi. I 5 SVG esemplari
mostrano il punto d'arrivo: stesso stile per TUTTA la campagna, leggibile
da un umano, rigenerabile in un comando. Il grosso del lavoro restante è
meccanico (T5a/T5b, Sonnet) tranne le mappe senza tattiche (T5c, Opus).

**Domanda 3 (struttura fatta, consolidamenti nei lotti)**: la regola dei 3
documenti + la matrice rendono la Corona navigabile OGGI (il giocatore ha
la sua pagina, il DM il suo master, tutto il resto è censito). Il debito
residuo è la fusione dei near-dup (T6b) e l'ambiguità dei "due tempi" di
state.md (T6c) — quest'ultimo è l'unico punto dove potrebbe servire Fable.
Le sinergie di Hella esistono come [PROPOSTA] pronte da convalidare quando
lei, viva, si guadagna il suo posto nel cerchio — come chiesto.
