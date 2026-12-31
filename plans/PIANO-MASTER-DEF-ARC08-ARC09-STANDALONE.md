# PIANO — I master DEF di ARC-08, ARC-09 e degli stand-alone

> **Cos'è**: il piano per consolidare gli archi che non hanno ancora un master
> definitivo nel formato `ARC*-DEF-*`: la Battaglia di Hammerfist (ARC-08), il
> seguito dopo la Battaglia (ARC-09), e i due stand-alone (il Drappo di
> Tarsilia, l'Abbazia della Rotta Sicura). L'ordine l'ha dato il DM il
> 2026-09-25: *«poi i DEF di ARC-08, poi ARC-09 e tutti gli stand-alone»*.
>
> **Stato**: 🟡 D1-D3 decise, A1 approvato e A2 misurato il 2026-09-27; F4 di PIANO-LETTORE chiuso il 2026-10-15; A3 letto il 2026-10-15; D4 decisa il 2026-10-21 (il flashback dei pregen resta prima), D5 decisa il 2026-10-21 (tutte le consigliate), D6 aperta al DM · **Decisore**: DM ·
> **Standard**: [`rumblingstone-module-standard`](../skills/rumblingstone-module-standard/SKILL.md)
> **Gate**: ogni master fa i **sette passi del ciclo completo** di
> `rumblingstone-module-standard` (scene `### SCENA`, contratto «In scena»,
> componenti, developer, box al metro, lettore e playtester a freddo, quiz),
> [ADR-0075](adr/ADR-0075-il-ciclo-del-master-vale-per-ogni-piano.md)

---

## 0 · Cosa ho guardato prima di aprirlo (ADR-0044)

| Piano | Cosa copre | Perché non basta |
|---|---|---|
| [`PIANO-REVISIONE-ARC08`](PIANO-REVISIONE-ARC08-COERENZA-E-QUALITA.md) e [`-ARC09`](PIANO-REVISIONE-ARC09-COERENZA-E-QUALITA.md) | coerenza e qualità dei file, luglio 2026 | ✅ chiusi. Hanno sistemato i file che ci sono, non li hanno fusi in un master |
| [`PIANO-PORTARE-IL-MESTIERE-DEI-BANCHI`](PIANO-PORTARE-IL-MESTIERE-DEI-BANCHI.md) | i congegni di mestiere nelle parti scritte prima, onde S4-S6 su ARC-08 e ARC-09 | porta i congegni dentro i file come sono. **Dipende da una sua decisione aperta (D2)**, la stessa che decide l'ampiezza di questo piano |
| [`PIANO-LETTORE-E-PLAYTESTER`](PIANO-LETTORE-E-PLAYTESTER.md) | F5 (il contratto sugli stand-alone), F6 (i master nuovi nascono sotto il cancello) | dà i cancelli, non il consolidamento |
| [`PIANO-MARCATURA-DEGLI-INCONTRI`](PIANO-MARCATURA-DEGLI-INCONTRI.md) | la forma `**EL**: [N]` negli incontri | prerequisito del tetto EL, non del master |

Nessuno di questi fonde un arco in master. Questo piano sì.

## 1 · Cosa NON rifà

- **I congegni di MESTIERE-BANCHI su ARC-08 e ARC-09 si fanno qui, dentro i
  master** (D2 decisa: rifinire). Confluiscono **S5** (la Torre parla) e **S6**
  (i read-aloud della Battaglia Finale). ⚠️ **S4 no**: nonostante la dicitura
  «S4-S6» usata finora, S4 sono i read-aloud di ARC07-DEF-4 e DEF-5, e ARC-07
  qui non si tocca. Resta a MESTIERE-BANCHI. La sidebar «Scalare lo scontro»
  (S1) è obbligatoria dello standard, quindi i master nascono con lei: S1 si
  chiude per ARC-08/09 quando i master esistono.
- **Non tocca i quattro master di ARC-07** (`DEF-1`…`DEF-5`): sono F4 di
  PIANO-LETTORE.
- **Non marca gli incontri** con `**EL**:`: è MARCATURA-DEGLI-INCONTRI. Un
  master nuovo però nasce già marcato.
- **L'Abbazia non si riscrive** (MESTIERE-BANCHI D1, 2026-09-18: *«la versione
  nell'Abbazia rimane così com'è»*). Il suo lotto qui è di sola forma, se il DM
  lo conferma (D3 sotto).

## 2 · Da che numero si parte

Misurato il 2026-09-27 con `find … -name "*.md"`, esclusi i file `DEPRECATO`:

| Arco | File | Righe | Forma di oggi |
|---|---:|---:|---|
| ARC-08 Battaglia di Hammerfist | 19 | 8.641 | `ARC08-00…16`: indice, guida DM, schede, registro perdite, marcia, esiti, ponte, cronologia, tesoro, atlante, handout, cue |
| ARC-09 dopo la Battaglia | 111 | 22.579 | `Arco-Post-Hammerfist-P1…P3-*`: una serie di beat, ognuno in TESTO, STATBLOCCHI e MAPPE, più supplementi ed errata |
| Drappo di Tarsilia (PF1e) | 22 | 5.432 | già strutturato (ADR-0017): guida, tre giorni, cassetta del DM |
| Abbazia della Rotta Sicura | 4 md | 1.419 | un modulo e due appendici, con le versioni HTML |

Una sola coppia di file vivi ha paragrafi copiati alla lettera:
`ARC08-01-GUIDA-DM` ⟷ `hammerfist_encounters-…-final`, 37 paragrafi (misura di
ADR-0074). Il master la fonde.

## 1-bis · Cosa deve essere chiuso prima, fuori da questo piano (ADR-0075)

Il DM, il 2026-09-27, prima di A3: *«l'arco 07 è davvero completo anche con le
nuove regole?»*. Misurato: no. Le regole nuove sul master sono state applicate
a DEF-4 soltanto (tabella in F4 di PIANO-LETTORE). Da qui due prerequisiti, che
restano nei loro piani e qui si citano:

| Prima di | Serve | Dove sta | Perché |
|---|---|---|---|
| **A3** | ARC-07 al ciclo completo, DEF-5 per primo | PIANO-LETTORE **F4** | ARC-08 comincia dove finisce DEF-5, e il canone che A3 confronta sta nei master di ARC-07 |
| **S1** | il cancello che segnala un master senza scene | PIANO-LETTORE **F6-a** ✅ (2026-09-27) | senza, un master di ARC-08 scritto con titoli diversi da `### SCENA` passerebbe i cancelli senza essere guardato |

⚠️ **Il riposo, nei sorgenti.** Dal 2026-09-27 `validate_modules` boccia
«riposo breve/lungo» nei master DEF. Nei sorgenti di ARC-09 compare ancora
(l'event deck della battaglia finale, il Cerchio dei Treant, il Rituale, il
Torneo, i ganci): il lotto che li porta in un master scrive al suo posto quante
ore e cosa danno, con la tabella di `dnd-35-srd` (combat.md, *Rest and
recovery*). Il cancello lo ricorda da solo, al primo DEF.

**Gli altri piani, controllati lo stesso giorno.** Il ciclo è entrato dove un
lotto aperto scrive o rifinisce contenuto di gioco: PIANO-LETTORE (F4 allargato,
F6-a nuovo), MESTIERE-BANCHI (S4 su DEF-5 passa a F4; S1-S3 aspettano la
conversione di F4), INDAGINE (I5), MARCATURA (M2, solo passo 3), DRAPPO (Lotto
3). Esclusi perché i loro lotti aperti non toccano la prosa dei moduli:
REVISIONE-ARC07 (B1, i log), TRASVERSALE (artefatti e `state.md`), CICLO-DI-SESSIONE,
LEVEL-DESIGN, EDITOR-VISUALE, PIPELINE-IBRIDE e MESTIERE-CARTOGRAFO (mappe),
MISURA-EDITORIALE (misura), RIPRESA-PR, RICONCILIAZIONE-PR e PRATICHE-DI-INGEGNERIA
(infrastruttura), VENDIBILITA (non autorizzato).

## FASE 1 — Audit / accertamento

**A1 · Quanti master, e dove si taglia** `[engine: Opus, sessione principale · effort: alto · qualità: il DM riconosce la divisione]` — **G**
Per ARC-08 e ARC-09 decidere quanti master DEF e con che confini, sul modello
di ARC-07 (un master per serata o per beat). Si legge l'indice di ogni arco e
`campaign/state.md`, non la prosa. Esce una tabella «master → file fonte →
serate», da far approvare al DM prima di scrivere.

**A2 · Le misure di partenza** `[engine: subagente Explore, Sonnet · effort: basso · qualità: i numeri si riproducono]` — **R**
Su ogni file fonte: `misura_craft --copertura`, `domande_developer --file`,
`copertura_scene --file --contratto`. Serve a sapere cosa manca *prima* di
fondere, così la fusione non lo copre.

**A3 · Il canone di ARC-08 contro lo stato del tavolo** `[engine: Opus · effort: xhigh · qualità: conferma del DM]` — **K**
ARC-08 comincia dove finisce DEF-5, e dipende dal carry-over B4 (Skullcrusher →
Fauci), dal Registro delle Perdite e dagli esiti di DEF-4. Si elencano i punti
in cui il testo di ARC-08 presuppone un esito che al tavolo non è ancora
successo.

## A1 · La divisione in master — ✅ approvata dal DM il 2026-09-27

**Le risposte del DM** alle sette domande della pagina di revisione:

| # | Domanda | Risposta |
|---|---|---|
| Q1 | ARC-08 in quattro master, uno per sessione | ✅ ok |
| Q2 | la Cerimonia delle 100 Asce entra in DEF-4 senza riscriverla | *«controlla prima e se serve la riscrivi»*: in S1 si misura contro lo standard, e si riscrive solo dove non lo regge |
| Q3 | ARC-09 in dodici master, uno per beat | ✅ sì |
| Q4 | il Torneo in due: Giorni 1-2, poi Giorno 3 e invasione | ✅ ok |
| Q5 | la Battaglia Finale in due: P2C con le Fasi 0-1, poi le Fasi 2-4 | ✅ ok |
| Q6 | il Palio consolida la prosa, il sistema di gara resta com'è | ✅ ok |
| Q7 | quante serate per la quest di Hella | *«spezzato in due se troppo lungo»*: restano i due master DEF-01 e DEF-02; le serate si misurano al tavolo |


Costruita dagli indici e dalle intestazioni dei file, senza leggere la prosa:
`ARC08-00-INDICE` §2-§3, `ARC08-12-CRONOLOGIA`, i titoli di `ARC08-01-GUIDA-DM`
e di `hammerfist_encounters-…-final`, e per ARC-09 `INDICE-GENERALE-COMPLETO-CAMPAGNA`
con le sue durate. Le righe sono contate con `wc -l` sui file fonte.

### ARC-08 · quattro master, uno per sessione

⚠️ **Il taglio proposto nelle domande era sbagliato, e le fonti lo correggono.**
Avevo detto «DEF-3 il Giorno 3 dei pregen, DEF-4 il finale dei PG col ponte».
Ma la cronologia (§2) mette il passaggio di testimone **dentro** la Sessione 3:
l'incontro 3A lo giocano i pregen, il 3B i Rumbling Stones. Tagliare lì vorrebbe
dire chiudere un master a metà serata. I master restano quattro, come deciso, e
si tagliano sulle sessioni che la guida e gli scontri già usano.

| Master | Serata | Chi gioca | Fonti |
|---|---|---|---|
| `ARC08-DEF-1-OMBRA-SULLA-MONTAGNA` | Sessione 1 · Day ~12-16 | pregen | Guida DM §1-§3 e «PNG giocabili» (righe 103-634) più la Sessione 1 (943-1178), scontri 1A-1B, `ARC08-04-MARCIA`, `Mappe/…L1` |
| `ARC08-DEF-2-TRE-GIORNI-DI-SANGUE` | Sessione 2 · Day 16-18 | pregen | Guida DM, Sessione 2 e Giorni 1-3 (1179-1901), scontri 2A-2B, `Mappe/…L2`, `mass_combat_guide_Dm` |
| `ARC08-DEF-3-DALLE-PROFONDITA` | Sessione 3 · Day 18-19 | pregen → PG | Guida DM «Il Ritorno degli Eroi» (1902-2447), scontri 3A-3B, `ARC08-11-PONTE-ARRIVO`, `Mappe/…L3` (Mappa 5) |
| `ARC08-DEF-4-TEMPESTA-E-VITTORIA` | Sessione 4 · Day 19-21 | PG | Guida DM «Sessione 4» (2448-3007), scontro 4A ed epilogo, `ARC08-10-ESITI`, `Cerimonia-delle-100-Asce`, `Mappe/…L3` |

**Materiale comune dell'arco**, che resta nei suoi file e i master richiamano:
`ARC08-02` schede e regolamento di massa, `ARC08-03` registro delle perdite,
`ARC08-12` cronologia, `ARC08-13` tesoro, `ARC08-14` atlante, `ARC08-15`
handout, `ARC08-16` cue, e gli eserciti della Guida DM (righe 635-942). Gli
`APPARATO-ARC08-DEF-*` li genera `componenti.py` (ADR-0074), non si scrivono.

**Fuori dai master**: `ARC08-90…93` (deprecati), `combat_prompts_guide` e lo stub
`PIANO-REVISIONE-ARC08` sono in `08_…/_ARCHIVIO/` dal 2026-10-16 (vedi «Le
versioni di ARC-08» sotto A3). I due `ERRATA-ARC08-*` restano vivi finché i
master non assorbono l'ultimo punto aperto.

⚠️ **La Cerimonia delle 100 Asce** era canone fissato da non riscrivere (D3 di
REVISIONE-ARC08). Il DM il 2026-09-27 (Q2): *«controlla prima e se serve la
riscrivi»*. In S1 la si misura (`misura_craft --box`, contratto «In scena»);
dove regge entra com'è, dove non regge si riscrive. Gli **eventi** della
Cerimonia (Day 21, il riconoscimento dei Custodi Eterni, l'hook di ARC-09)
restano canone: si riscrive la forma, non cosa succede.

### ARC-09 · dodici master, uno per beat

Le durate sono quelle dichiarate da `INDICE-GENERALE`; dove l'indice non ne
dichiara una, lo scrivo.

| Master | Beat | Serate (INDICE) | File · righe | Fonti principali |
|---|---|---|---:|---|
| `ARC09-DEF-01-CERCHIO-DEL-TREANT` | P1A-P1B · Hella | non dichiarate | 4 · 919 | P1A, P1B (testo, mappe, Foresta in fiamme), `HOOKS-Hella` |
| `ARC09-DEF-02-IL-RITUALE` | P1C · Hella | non dichiarate | 7 · 2.381 | P1C (testo, fight), `SUPPLEMENTO-P1C-*`, `P1-MAPPE` |
| `ARC09-DEF-03-TORRE-INVISIBILE` | P2A · Artemis | 2-3 | 12 · 1.182 | le quattro parti con mappe e statblocchi, `HOOKS-Artemis` |
| `ARC09-DEF-04-TORNEO-GIORNI-1-2` | P2B · Tordek | 2-3 in tutto | ~11 · ~2.400 | PARTE1, PARTE2, Otto Porte e Orbe, cheat sheet, `HOOKS-Tordek` |
| `ARC09-DEF-05-TORNEO-FINALE-E-INVASIONE` | P2B · Tordek | *(stesse)* | ~10 · ~2.400 | PARTE3, DAY3-CITY-SIEGE, le tre subquest, conseguenze ed echi |
| `ARC09-DEF-06-PALIO-DI-CHANNATHGATE` | P2D | 3-4 | 15 · 3.066 | P2D, allegati, booklet in `homebrew/` |
| `ARC09-DEF-07-LHESPER` | Lhesper | 2-3 | 8 · 1.144 | P2-LHESPER fasi 1-4, nido, esiti |
| `ARC09-DEF-08-STARSONG-HILL` | P3 · alleanza | 1-2 | 3 · 352 | Starsong testo, mappe, statblocchi |
| `ARC09-DEF-09-GHOSTLORD` | P3 · alleanza | 2 | 3 · 412 | Ghostlord testo, mappe, statblocchi, `HOOKS-Ghostlord` |
| `ARC09-DEF-10-SABOTAGGIO-E-MISSIONI` | P3 · secondarie | 1 per missione | 6 · 597 | Sabotaggio (con Upscale CR12), Missioni brevi |
| `ARC09-DEF-11-BATTAGLIA-FINALE-I` | P2C + P3 · Fasi 0-1 | 1 (P2C) + 4-6 in tutto | ~7 · ~1.550 | **P2C Salvatore** come apertura (la strada per Rethmar), Rethmar struttura, Armate sync, Fase 0 e 1, `HOOKS-Thorik` |
| `ARC09-DEF-12-BATTAGLIA-FINALE-II` | P3 · Fasi 2-4 | *(stesse)* | ~10 · ~1.800 | Fasi 2-4, Mythal e scena eroica, event deck, statblocchi epici, esiti |

La colonna «File · righe» conta i file del beat, senza gli `HOOKS-*` (fra 194 e 294 righe l'uno) e senza la bozza deprecata del Torneo. Le righe con `~` sono stime: la divisione file per file dei due beat spezzati
(Torneo, Battaglia Finale) la fa A2, perché dipende da cosa c'è dentro i file
comuni come `STATBLOCCHI-COMPLETO` o `DM-MASTER-REFERENCE`.

**Materiale comune dell'arco**: `HOOKS-INTEGRATION-MASTER` (la cronologia fine
§1.1), `INCONTRI-VIAGGIO-CANNATH-VALE`, `TESORO-WBL-AUDIT`, `HANDOUTS`,
`INDICE-GENERALE`, `ESPANSIONE NARRATIVA`.

**Fuori dai master**: `inizio.md`, `Quest 1 – Druida Hellas…` e
`P2B-Torneo-Tordek-PARTE1-to-Be_integrated` (deprecati dal loro stesso
banner), i due `ERRATA-*` (da verificare applicati).

### Cosa ho trovato guardando, e va deciso prima di S2

1. 🐛 `P2B-Torneo-MAPPE-COMPLETO.md` (88 righe) e `…-COMPLETO-2.md` (240)
   hanno lo stesso titolo e **differiscono in 304 righe di diff**. Una delle
   due è una versione vecchia, o sono complementari: lo dice A2 leggendole.
2. **Il Palio ha già un booklet** (`homebrew/PALIO-BOOKLET.*`) e condivide il
   sistema di gara col Drappo. Il master DEF-07 non può cambiare le regole
   della corsa senza toccare lo stand-alone: si consolida la prosa, il
   sistema resta com'è.
3. **P2C entra in `ARC09-DEF-11`, non in Rhest** (DM, 2026-09-27: *«se è
   integrato col resto ci entra, altrimenti rimane un master a parte»*).
   Integrato lo è, ma con Rethmar: Sal attiva il Circolo delle Statue nella
   Fase 4, il suo olio è la carta 4 dell'event deck, il suo clock sta in
   `state.md` §3, e la scena ha una tabella «Conseguenze per Rethmar». Con
   Rhest non ha legami: l'unico «Salvatore» nei file di Rhest è lo stile di
   R.A. Salvatore. Apre il master come la strada per Rethmar (Day 28-32),
   prima della fase politica al Consiglio (Day 30-35).
4. **I master sono dodici** perché Torneo e Battaglia Finale si tagliano in due
   e P2C entra nella Battaglia Finale. Un master sopra le 2.500
   righe fonte, rifinito nello stile, supera quello che DEF-1 di ARC-07 regge
   al tavolo (2.277 righe).

## A2 · Le misure di partenza — ✅ 2026-09-27

Misurato sulle fonti di ogni master della tabella A1, con i rilevatori del
repo importati da uno script di sola lettura (`misura_craft.misura`,
`box_read_aloud`, `difetti_dei_box`, `domande_developer.analizza`). Nessuna
regex nuova. Per ARC-08 le fonti sono le fasce di righe della Guida DM e
degli scontri scritte in A1.

🐛 **Una fascia di A1 era sbagliata, e la misura l'ha trovata.** La Sessione 1
della Guida DM sta alle righe 943-1178, e DEF-1 non la prendeva. Corretto nella
tabella di A1: DEF-1 prende 103-634 e 943-1178, DEF-2 parte da 1179.

| Master | File | Righe | Congegni | Box | Read-aloud | Battute | Vie non comb. | Contingenze |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ARC08-DEF-1 | 5 | 1.748 | 9/23 | 19 | 20 | 17 | 7 | 1 |
| ARC08-DEF-2 | 4 | 2.471 | 7/23 | 19 | 19 | 19 | 3 | 3 |
| ARC08-DEF-3 | 3 | 1.024 | 7/23 | 12 | 13 | 11 | 0 | 0 |
| ARC08-DEF-4 | 5 | 2.122 | 10/23 | 32 | 35 | 44 | 0 | 5 |
| ↳ Cerimonia da sola | 1 | 208 | 6/23 | 1 | — | — | — | — |
| ARC09-DEF-01 | 5 | 1.154 | 8/23 | 4 | 8 | 32 | 0 | 4 |
| ARC09-DEF-02 | 5 | 1.886 | 7/23 | **0** | **0** | 14 | 0 | 3 |
| ARC09-DEF-03 | 13 | 1.501 | 14/23 | 8 | 18 | 11 | 4 | 6 |
| ARC09-DEF-04 | 13 | 2.619 | 10/23 | 1 | 5 | 8 | 1 | 4 |
| ARC09-DEF-05 | 9 | 2.420 | 13/23 | 7 | 9 | 25 | 1 | 5 |
| ARC09-DEF-06 | 15 | 3.095 | 11/23 | 40 | 41 | 26 | 1 | 27 |
| ARC09-DEF-07 | 8 | 1.159 | 10/23 | 8 | 8 | **0** | 5 | 11 |
| ARC09-DEF-08 | 3 | 357 | 8/23 | 2 | 2 | 2 | 4 | 4 |
| ARC09-DEF-09 | 4 | 650 | 9/23 | 2 | 6 | 6 | 1 | 17 |
| ARC09-DEF-10 | 6 | 608 | 3/23 | **0** | **0** | **0** | 0 | 2 |
| ARC09-DEF-11 | 8 | 1.488 | 9/23 | 2 | 5 | 13 | 6 | 12 |
| ARC09-DEF-12 | 10 | 2.160 | 7/23 | **0** | **0** | 15 | 0 | 7 |

Nessun box supera le 12 righe, in nessun master.

⚠️ **Gli hook gonfiano i numeri di ARC-09.** Senza gli `HOOKS-*`, la **Torre**
(DEF-03) ha zero box, zero read-aloud e zero battute, come diceva
MESTIERE-BANCHI; tutto quello che la tabella le dà viene dall'hook di Artemis.
Lo stesso per il **Torneo, Giorni 1-2** (DEF-04: zero, zero, zero) e il
**Cerchio del Treant** (DEF-01: zero box, zero read-aloud). Il Ghostlord e la
Battaglia Finale I scendono a un box ciascuno. Fra le fonti di ARC-09 i box
veri stanno nel Palio, a Rhest e negli hook.

**Otto congegni sono a zero in tutti e sedici i master**: scalare lo scontro,
PILASTRO dichiarato, chiusura su decision point, regia di round, `[HDYWTDT]`,
assorbi e rilancia, ADR interni, quarta colonna sensoriale. Sono le cose che
lo standard DEF chiede e che nessuna fonte porta: si scrivono da zero in S1-S2.

**Cosa dicono gli altri due strumenti, e cosa non possono dire.**
`copertura_scene` e la parte per scene di `domande_developer` riconoscono una
scena solo dal titolo `### SCENA`, che nessuna fonte usa: su di loro danno zero
rilievi perché non vedono scene, non perché le scene sono a posto. Il
controllo che vale sull'intero testo trova due cose:

- **nomi di abilità della 5ª edizione** in 7 master su 16, 13 rilievi:
  «Intuizione» 8, «Furtività» 3, «Percezione» 2. Il Palio, che è uno dei due banchi
  dello stile, ne ha quattro. In 3.5 sono Percepire Intenzioni, Muoversi
  Silenziosamente o Nascondersi, Osservare o Ascoltare;
- **tiri salvezza mai chiesti** su Tempra, Riflessi o Volontà in 7 master. Su
  un master parziale non è per forza un difetto; lo diventa se manca ancora a
  master scritto.

**La Cerimonia delle 100 Asce** (per la Q2 del DM): 208 righe, un solo box
read-aloud, con più di un nome proprio nuovo, e 6 congegni su 23. Sotto lo
standard di read-aloud: in S1 se ne riscrive la forma.

**Le due mappe del Torneo si completano.** `-2` è la versione estesa
(terreno, coperture, trofeo, città, fuga dei civili); la regola del fuori ring
coincide in tutti i file. L'unica differenza è la fascia di partenza dei
duellanti: colonne 16-20 nella prima, 18-22 nella seconda. Solo la seconda è
centrata sulla griglia 40×40, e in DEF-04 si tiene quella. Nessuna delle due è
una griglia (`MAPPE-CENSIMENTO`, nota 8).

## A3 · Il canone di ARC-08 contro il tavolo — 🟡 letto il 2026-10-15, D4 decisa il 2026-10-21, aspetta D5

Una lettura in sola lettura, fatta da un agente, dei file vivi di ARC-08 contro il ramo di gruppo
(`state.md`, log delle sessioni 3 e 4), i master di ARC-07 e le reference
di coerenza. Il risultato, punto per punto con file e riga, è in
[`esperimenti/a3-arc08/A3-canone-arc08.md`](esperimenti/a3-arc08/A3-canone-arc08.md).

ARC-08 è scritto come se DEF-5 non esistesse. **43 punti**: 24 contraddizioni
con il canone giocato o deciso, 10 esiti dati per giocati che non lo sono, 9
dubbi per il DM. I più pesanti:

- manca la Fase 0 che DEF-5 fissa (il Cuore, poi Fauci ai bastioni, poi il
  consiglio di guerra); al suo posto c'è mezza giornata di battaglia con i
  pregen (D4);
- gli effetti dell'arrivo non sono quelli di DEF-5: CD e danni
  dell'Apparizione, Dana che cura il re, le Cantitrici di 12° invece che di 5°;
- «mai il 14°» (`ARC08-10:51`) contro D90 (`DEF-5:546`), e quindi l'audit
  del tesoro di `ARC08-13` va ricalcolato;
- 50.000 mo e un feudo promessi ancora in `ARC08-01:2974` e `:3264`, contro
  D41 e D42.

Ho ricontrollato a mano questi tre riferimenti. La lettura non ha coperto i due file
`ERRATA-ARC08-*`, che potrebbero già correggere alcuni punti, né le schede del
Bestiario. Il master S1a li legge prima di scrivere.

Ha trovato anche un errore nel ramo di gruppo: `state.md` dà ancora per «non
contratti» i due debiti del rito. Lo correggo con una patch solo dopo che il DM
avrà confermato che il rito è stato giocato.

### Le versioni di ARC-08 — censite e archiviate il 2026-10-16

Il DM, il 2026-10-16: *«controlla che nell'arco 08 ci sono varie versioni […]
quali sono le più aggiornate, coerenti e complete e quelle che aggiungono
contenuto […] le altre vanno archiviate»*, e poco dopo: *«anche l'ultima
versione può richiamare solo parte di altri file, per esempio di mappe o
sezioni»*. Il confronto è quindi per sezione e per mappa, non per file:
[`esperimenti/a3-arc08/censimento-versioni-arc08.md`](esperimenti/a3-arc08/censimento-versioni-arc08.md).
Un file va in archivio solo se nessuna sua parte è la migliore.

- **In `08_…/_ARCHIVIO/`**: `ARC08-90`, `91`, `93`, lo stub del piano di
  revisione, `combat_prompts_guide`, e `ARC08-92` dopo aver copiato i dodici
  prompt d'immagine e le due descrizioni che aveva solo lui in
  `campaign/ai-media-prompts/archi/ARC08-battaglia-hammerfist/ARC08-prompt-media.md` §5.
- **Si fondono nei master S1**: `ARC08-01` (struttura, dalle Élite in poi) e
  `hammerfist_encounters`, che **non** è un sottoinsieme della Guida: ha
  l'incontro 1B «Preparazione», il 2A in tre fasi con i troll, i GS e i PE
  degli incontri, i discorsi dell'epilogo e i bonus di fine sessione. Si
  archivia dopo la fusione.
- **Mappe**: la griglia migliore è sempre in L1-L3, descrizione e immagine
  nell'atlante COMPLETE. Fuori cartella, `ARC07-DEF-5` (CM-1) e le M7-D/E/F
  del 1372 sono più nuove per l'Apparizione e la ritirata.
- Le divergenze degli statblocchi sono in
  [`esperimenti/a3-arc08/statblocchi-arc08-per-schede.md`](esperimenti/a3-arc08/statblocchi-arc08-per-schede.md),
  per il lavoro sulle schede (PR #241).

## A4 · Lo standard del giro, dai giri su ARC-07 — 🟡 2026-10-18, norme e script fatti, D7 e D8 decise

Il DM, il 2026-10-18: *«controlla cosa hanno aggiunto ai vari giri nei thread
che non è ancora diventato standard e che vale la pena aggiungere, non solo le
mappe»*. L'audit, in sola lettura sui due giri di ARC-07, sulla cartella
condivisa e sulle PR #246 e #251, è
[`esperimenti/a3-arc08/AUDIT-GIRI-STANDARD-2026-10-18.md`](esperimenti/a3-arc08/AUDIT-GIRI-STANDARD-2026-10-18.md):
58 pratiche, nove lacune.

Fatto in questo lotto, con [ADR-0095](adr/ADR-0095-il-giro-ha-correzione-verifica-e-seconda-passata.md) (proposta):

- [x] «Il giro» di `rumblingstone-module-standard` passa da cinque a otto passi:
  correzione con quattro esiti, verifica di un agente nuovo, seconda passata;
  il canone dal ramo di gruppo; le mappe corrette in ogni copia; le decisioni
  del giro nella tabella del piano (B1, B4, B5, B6 dell'audit)
- [x] `rumblingstone-playtest` §7-bis, la forma di `FIX.md` e `VERIFICA.md`
- [x] `sviluppo-degli-incontri.md` §17 (quattro domande) e il codice dei rilievi (B3)
- [x] `campaign-coherence.md`, il ramo di gruppo; `collaudo-mappe.md`, il primo
  rapporto vero e le due copie; `RULES-VERIFICATION.md`, i mirror e il criterio (B2, testo)
- [x] cinque righe 🔴 nel registro delle norme e in `superficie_norme.py`

Resta, dopo il sì del DM a D7:

- [x] `conformita_statblocchi.py --master` legge gli statblocchi scritti nei master: pf contro i dadi, CA contro le voci, iniziativa, lotta. È un rapporto e non un cancello. Su ARC-08 oggi dà zero; sulla Guida DM di prima della #241 ne trova nove, Fauci a 312 compreso. Le schede compatte di ARC-07 non le legge (B2)
- [x] `registro_letture.py --intero` registra le letture sul master intero, e `--ruolo developer` il developer, che non entra fra gli obbligatori del cancello (B7)

<!-- eco: MASTER-DEF 2026-10-18 -->
- **Decise**: D7, prima le sette pratiche e poi il giro su ARC-08; D8, la copia locale dell'SRD e i lettori uno alla volta.
- **Aperte**: D4, D5, D6 (flashback, risposte di A3, censimento delle versioni).
- **Cambiate**: «Il giro» di `module-standard` diceva «in parallelo», ora dice uno alla volta.
- **Dedotto da me**: `conformita_statblocchi.py` sui master esce come rapporto e non blocca la CI, perché segnalerebbe i master di ARC-07, che sono di un altro thread.

Le lacune B8 e B9 sono delle PR #251 e #246 e sono state girate ai loro thread.

### Il giro su ARC-08, dal 3B alla Cerimonia — ✅ 2026-10-19, D9-D20 decise e applicate

Il primo giro con lo standard di A4: developer, playtester, DM a freddo e
collaudatore delle mappe, uno alla volta, poi correzione, verifica e seconda
passata. Rapporti e conti in
[`esperimenti/giro-arc08-2026-10-19/`](esperimenti/giro-arc08-2026-10-19/README.md):
13 🔴 e 61 🟠 nelle letture, 74 dopo aver unito i doppi; 37 corretti, 35 al DM,
1 respinto, 1 residuo; la verifica ha trovato 15 parziali, 0 aperti, 2 🟠 nuovi,
chiusi nella seconda passata insieme all'Atlante. Restano le dodici decisioni
D9-D20 e due residui. Le parti dei pregen (Sessioni 1-3A) restano, perché il DM ha deciso D4 così il 2026-10-21, e avranno un giro loro.

Il DM ha scelto le dodici consigliate lo stesso giorno, e sono applicate ai
file d'arco e al Bestiario (tre schede nuove: bugbear assassino GS 9, gufo
gigante celestiale GS 6, guardia nera orog GS 7). Cosa è cambiato file per
file è in
[`APPLICAZIONE-D9-D20.md`](esperimenti/giro-arc08-2026-10-19/APPLICAZIONE-D9-D20.md).

<!-- eco: MASTER-DEF 2026-10-19 -->
- **Decise**, tutte come consigliate: D9, Fauci nella versione con la picchiata e il duello; D10, le schede mancanti dall'SRD; D11, Grimjaw al round 12 col corno all'11; D12, il tiro di Guarigione per Re Thorek; D13, mezza giornata senza riposo fino ai bastioni, con l'elenco delle unità nemiche; D14, Orion e la deroga per gli arcieri; D15, il cavaliere e «Se lo divinano»; D16, Lythiel in Sessione 4; D17, 210 caduti; D18, la serata; D19, i PE dell'Appendice C con le righe di scala; D20, due figure nell'Atto 2.
- **Aperte**: D4, D5, D6; la strada dalla caverna ai bastioni; i 70 élite e i 5 war adept della Sessione 4; la scheda di Lythiel nel Bestiario, che dice ancora un'altra cosa.
- **Cambiate**: i pf di Fauci senza il P5. La carta diceva 232, ma era un numero sbagliato mio: 232 era nella vecchia mappa un drago già ferito di 80 pf, e `ARC08-10` §4.1 dice che senza il P5 lo statblocco resta invariato. Ora sono 337, il valore più forte e quello della regola.
- **Dedotto da me**: Fauci scende per scelta, sotto i 100 pf o per finire Thorik (Odio della stirpe), perché la presa di Orion da sola non lo tiene; Dana a 20 pf con un solo *muro di pietra*, perché il canone del 2026-10-18 batte la versione F; un round senza prova di Guarigione conta come fallito.

**La presa di Thorik, 2026-10-19.** Dal thread di ARC-07 arriva una scelta del
DM: la presa in bocca (*Ghermire*) non è più di Skullcrusher, ed è la firma di
Fauci contro Thorik, da quando riconosce Aegis Fang. È applicata nella
picchiata dei round 18-20, con i numeri ricalcolati sulla scheda e riscontrati
sull'SRD
([`PRESA-DI-THORIK.md`](esperimenti/giro-arc08-2026-10-19/PRESA-DI-THORIK.md)).
Restano `[INFERRED]` quattro punti: quante prese per incontro, lo *Scosso* del
Bane e l'Odio della stirpe sulle prove di lotta, il nome che Fauci pronuncia.
Il 2026-10-20 il DM ha chiesto le contromosse dei PG secondo l'SRD e una
variante per aggrapparsi al drago: sono nella scheda di Fauci (`ARC08-02` §1)
e nella sua copia in `ARC08-01`, con il conto del carico (Fauci regge fino a
circa 1.665 kg senza rallentare). La variante, Scalare CD 25, è canone del DM;
che cosa succede sul collo resta `[INFERRED]`.
Lo stesso giorno il DM ha chiuso i quattro punti: una presa per incontro; lo
*Scosso* del Bane toglie 2 alle prove di lotta di Fauci; l'Odio della stirpe
vale anche sulla lotta (+27 con la sola bocca); Fauci non sa i nomi, riconosce
l'ascia della cicatrice ancestrale e chiama Thorik «Portatore».
Il DM ha poi confermato le due regole scritte da me: sul collo il drago non
morde Thorik e lui ripete Scalare CD 25 a ogni turno di Fauci; colpito
all'ala, se fallisce il TS sui Riflessi, Fauci scende di 22,5 m.

<!-- eco: MASTER-DEF 2026-10-21 -->
- **Decise**: D4, il flashback con i pregen resta prima del 3B, com'è oggi; la consigliata era saltarlo. D5, carta per carta: le undici risposte di A3 tutte come le consigliate. D21, le zone di Hammerfist dal 372 al 1372. D22, le trappole valgono i giorni 1 e 2. D6, le domande del censimento tutte come le consigliate tranne il cancello, a 200 pf (la casella è stata barrata solo il 2026-11-08, quando `combat_prompts_guide` risultava già in `_ARCHIVIO/`).
- **Aperte**: il giro sulle Sessioni 1-3A, che con D4 restano nel master; la strada dalla caverna ai bastioni; i 70 élite e i 5 war adept della Sessione 4; la scheda di Lythiel nel Bestiario.
- **Cambiate**: S1a non parte più dal consiglio di guerra di DEF-5 ma dal flashback dei pregen, e i bonus D9 si leggono da come va il flashback, non dai valori di default.
- **Dedotto da me**: la carta su Dana era scritta male (sembrava il soffio): il DM ha precisato che il soffio lo prende il re, e ha tenuto D92 com'è (Dana fa da scudo al re contro le frecce in caverna). La carta sulle ferite segnate le attribuiva alla Fase 0: sono i colpi su Skullcrusher nel duello di ARC-07; la risposta non cambia.

Lo stesso giorno il DM ha chiesto come far accettare i pregen ai giocatori, e
ha proposto lui la cornice: i tre giorni dell'assedio sono una visione della
Corona dentro lo strappo del Rubino, fra la Scena 1 e la Scena 2 di DEF-5.
È l'handout 0 di `ARC08-15`, con le regole al tavolo in chiaro e una nota per
il DM. Resta `[INFERRED]` che la *Mente Vuota* di Thorik non blocchi la
visione. Il giro sulle Sessioni 1-3A comincia dalle schede dei pregen negli
handout 1-4, che hanno ancora i numeri di prima della correzione del
Bestiario del 2026-10-16 (Borin CA 24 invece di 25, Dara 98 pf invece di
102, Thorin 108 invece di 114, Nala 84 invece di 90).

Sempre il 2026-10-21 il DM ha chiesto di far giocare l'assedio come battaglia
campale, con un libretto di poche pagine per giocatori e DM e tre modi di
giocare (solo i pregen, le truppe, i pregen alla testa delle truppe). È
`ARC08-18-LIBRETTO-BATTAGLIA-CAMPALE.md` ([ADR-0096](adr/ADR-0096-la-battaglia-campale-si-gioca-con-un-libretto.md),
proposta), tarato con le simulazioni di
`plans/esperimenti/battaglia-campale-2026-10-21/`. Le sessioni diventano 0
(regole e battaglia di prova), poi 1, 2 e 3a. Poi il DM ha tenuto
l'avvistamento e spostato la prova nella Sessione 1: una scaramuccia
dell'avanguardia in cui i pregen scavano trappole. Le sessioni restano tre, e
il libretto ha ora il terreno, le macchine e le capacità dei reparti; quelle
dell'orda stanno in `ARC08-19`, solo per il DM. I bonus si leggono da
`ARC08-10` §5.4-bis, `[INFERRED]`.
Ogni pregen ha la sua carta dei poteri con i numeri già fatti (handout 1-4
bis), e le schede degli handout 1-4 hanno ora i numeri del Bestiario. Chi non
vuole un pregen gioca il capitano o l'orda (libretto §9). Manca la prova al
tavolo.

Il giro sulla Sessione 1 coi pregen (quattro letture a freddo, poi il
[triage](esperimenti/giro-arc08-sessione1-2026-10-21/TRIAGE.md) in 60 voci)
ha avuto la prima correzione il 2026-10-21, sui file che non sono la
Sessione 1: libretto (`ARC08-18`), segreti dell'orda (`ARC08-19`), handout
(`ARC08-15`) e script della battaglia campale. Le trappole valgono il Giorno 1
o il Giorno 2, i giganti tirano un macigno per settore, la ritirata
dell'avanguardia è di gruppo; con le prove rifatte la riga «Feroce» del
libretto passa a 8-9 su 10 di breccia contenuta. L'avanguardia ha un mazzo
per round, il sergente uno statblocco, la ricognizione pattuglia e scout dalle
schede di *Red Hand of Doom* (non SRD). I pregen hanno abilità, lingue e
caratteristiche, col conto in
[`ABILITA-PREGEN.md`](esperimenti/giro-arc08-sessione1-2026-10-21/ABILITA-PREGEN.md).
Restano la Sessione 1 riscritta a scene (`ARC08-01`), `ARC08-10`, `ARC08-02`,
la mappa del pendio e le due voci per il DM (quando si spiega il libretto, e
se il §12 resta nel libretto dei giocatori).
Il 2026-10-21 la Sessione 1 riscritta a scene è diventata il master S1a (sotto),
con `ARC08-10` §5.1 e §5.4-bis, le schede di `ARC08-02` §3 e la mappa del
pendio. Le due voci sono decise: il libretto si spiega a pezzi (T28), e il §12
del libretto passa nei segreti dell'orda come §4 (T31: lo sposta il
coordinatore dopo S1a; il master punta già lì).

## FASE 2 — Sviluppo / attuazione

Un lotto per master, nell'ordine dato dal DM. Ogni lotto è **K** per la parte
di canone e **C** per la struttura, e si chiude in un commit suo con piano,
INDEX e CHANGELOG.

**S1 · ARC-08, i master della Battaglia** `[engine: Opus · effort: xhigh · qualità: ciclo del master, passi 1-7, su ognuno dei quattro]`
Un sotto-lotto per master (S1a-S1d), nell'ordine delle sessioni. Fonti nella
tabella A1. Statblocchi inclusi dal Bestiario con `#statblocco` (ADR-0074). In
S1d la Cerimonia delle 100 Asce si misura prima (Q2 del DM) e si riscrive solo
nella forma.

- [x] **S1a** · `ARC08-DEF-1-OMBRA-SULLA-MONTAGNA.md` — **scritto, giro da fare**
  (2026-10-21). Dieci scene in ordine di tempo (apertura, notte prima,
  rapporto, 1A ricognizione, 1B-1 Consiglio, 1B-2 Preparazione, 1C drago, 1D
  avanguardia, 1E presagi, notte dei fuochi), la tabella delle leve, gli
  statblocchi compatti scritti a mano dal Bestiario e da `ARC08-19` §2 (non
  con `#statblocco`: le schede di *Red Hand of Doom* nel Bestiario non hanno
  il recinto), la MAPPA 1D in `Mappe/Hammerfist-L1-REVISED-Ultra-Clear.md`.
  Correzioni applicate dal triage: T1-T3, T5-T8, T10-T13, T16-T22, la parte
  di `ARC08-01` di T4, T9, T14, T15, T44, T52, T56, e T57-T59. Restano i passi
  6-7 del ciclo (lettore e playtester a freddo).
- [x] **S1b** · `ARC08-DEF-2-TRE-GIORNI-DI-SANGUE.md` — **scritto, giro da fare**
  (2026-10-22). Nove scene in ordine di tempo, dal Day 16 al Day 18: l'alba
  del Giorno 1 con le leve della Sessione 1 e l'ultimo pezzo del libretto,
  l'assalto alle mura col libretto (2A) con Gorthak sul ponte e il sorvolo del
  drago, la notte, il Giorno 2 della breccia con Grimjaw (2C) e le Cantitrici
  (2D), la notte, il Giorno 3 col corno e il soffio sul Re (2E e 2B sulla
  2B-CORRETTA), la ritirata (H3-1), l'incrocio silenzioso (2F, 3Z), la porta di
  mithral; la tabella dei bonus verso `ARC08-10` §5.2-5.3, le tattiche dei
  comandanti round per round, gli statblocchi compatti; le mappe solo per
  rimando. La Sessione 2 di `ARC08-01` rimanda al master. Dodici scelte
  `[INFERRED]` sono domande per il DM nel blocco d'apparato in testa al
  master (il Giorno 3 qui o nella Sessione 3, le baliste contro Fauci, il Re a
  8 pf, Gorthak a metà, i troll, lo sportello, Grimjaw senza sfidante, la
  riserva a +3, le frecce di Dara, i nani al Cuore, il sorvolo, il Re ferito
  nel libretto). Restano i passi 6-7 del ciclo.
  **Giro fatto il 2026-10-22** ([triage](esperimenti/giro-arc08-sessione2-2026-10-22/TRIAGE.md),
  [verifica](esperimenti/giro-arc08-sessione2-2026-10-22/VERIFICA.md)):
  quattro letture a freddo, 177 rilievi (1 🔴, 63 🟠, 113 🟡) in 41 voci e 5
  respinte; corrette tutte tranne T18 e T26, limiti dichiarati. La domanda 1
  (il Giorno 3 qui, A di default) e la 3 (il Re a 8 pf fissi per l'acido)
  sono `[CANONE — DM 2026-10-22]`, e il Re ha una procedura, «Il conto del
  Re»; la ritirata ha un tiro, i bugbear l'Osservare contrapposto, Fauci gli
  attacchi a terra. Sei domande nuove al DM (13-18). La verifica: nessun 🔴,
  19 voci chiuse e 6 parziali, 13 rilievi nuovi corretti nella seconda
  passata salvo il peso del master (22.400 parole).

**S2 · ARC-09, i master del seguito** `[engine: Opus · effort: xhigh · qualità: ciclo del master, passi 1-7, su ognuno dei dodici]`
Fonti nella tabella A1. Un sotto-lotto per master (S2a-S2l). Qui confluiscono S5
(la Torre) e S6 (la Battaglia Finale) di MESTIERE-BANCHI. I nomi di abilità
della 5ª edizione trovati in A2 si correggono nel master che li contiene.
Dal 2026-11-27 (card di Jfs del 27/11) qui si fanno anche gli SVG che i 16
file narrativi di ARC-09 non hanno mai avuto (P2A, P2B, P3): la voce opzionale
di T5c di [PIANO-REVISIONE-TRASVERSALE](PIANO-REVISIONE-TRASVERSALE-COERENZA-E-QUALITA.md)
è chiusa là e passa a ogni master, dalla griglia che sceglie.

**S3 · Il Drappo** `[engine: Opus · effort: alto · qualità: validate_standalone + ciclo del master, passi 1-2 e 4-7]` — PF1e
È già vicino allo standard. Il lotto porta il contratto «In scena» (F5 di
PIANO-LETTORE) e i quattro rilievi aperti di `domande_developer` (Riflessi e
Volontà sull'intero modulo). **Non** diventa un `ARC*-DEF-*`: resta uno
stand-alone ADR-0017. Da PIANO-LETTORE arrivano anche le **sette sezioni senza box**, fra cui la
rivelazione del Drappo di Lino Rasca (Giorno 3 §8), e il foglio del cast come
fonte delle schede (F5 di quel piano, spostata qui dal DM il 2026-10-12).

**S4 · L'Abbazia** `[engine: Opus · effort: medio · qualità: validate_standalone + ciclo del master, passi 1, 2 e 4 come note]` — confermato dal DM (D3, 2026-09-27). Salta i passi 3 e 5-7: la prosa non cambia, e quei passi misurano la prosa
Solo forma: il contratto «In scena», e i rilievi di `domande_developer`
(l'invisibilità al corpo di guardia, Riflessi e Volontà), come note del DM e non
come prosa riscritta. Da F5 di PIANO-LETTORE (spostata qui il 2026-10-12) arriva una domanda per
il DM: l'Atto II e le stanze in stile *keyed* vogliono un box a stanza? Con
D3 («solo forma») la risposta di partenza è no.

## FASE 3 — Testing / validazione

Per ogni master, prima di chiudere il lotto:

1. i sette passi del **ciclo completo** di `rumblingstone-module-standard`
   (ADR-0075). I passi 1-5 hanno un comando; i passi 6-7 (lettore e
   playtester a freddo su un modulo che la rubrica non ha visto, quiz con la
   chiave approvata dal DM) sono letture di un agente e non si saltano;
2. `validate_modules` verde, come per ogni `ARC*-DEF-*`;
3. per ARC-08, il confronto con lo stato del tavolo (A3) prima della serata.

## Decisioni aperte al DM

<!-- decisioni-dm: MASTER-DEF -->

| # | Fase | Domanda |
|---|---|---|
| ~~D1~~ | A1 | ✅ **Decisa il 2026-09-27.** ARC-08: **quattro master**; ARC-09: **uno per beat**, circa dodici. Le fonti hanno spostato il taglio di ARC-08 rispetto alla proposta (il passaggio pregen → PG cade a metà della Sessione 3, non fra due master): la tabella in «A1» taglia per sessione, e attende l'OK |
| ~~D2~~ | S1-S2 | ✅ **Decisa il 2026-09-27: rifinire.** I master nascono completi di read-aloud, battute, contingenze e vie non combattive. Chiude anche la D2 di MESTIERE-BANCHI: confluiscono qui S5 e S6. S4 resta là perché riguarda ARC-07 (vedi §1) |
| ~~D3~~ | S4 | ✅ **Decisa il 2026-09-27: sì, solo forma.** Il contratto «In scena» e i rilievi di `domande_developer` come note del DM; nessuna riga di prosa cambiata, coerente con la D1 di MESTIERE-BANCHI |
| ~~D4~~ | A3 | ✅ **Decisa il 2026-10-21: prima, com'è oggi.** Il flashback con i pregen di ARC-08: **salta** (S1a parte dal consiglio di guerra di DEF-5, e i bonus D9 prendono i valori di default), **dopo** (giocato come ricordo) o **prima** (com'è oggi)? La consigliata era salta; il DM tiene le Sessioni 1-3A con i pregen prima del 3B, e S1a parte da lì |
| ~~D5~~ | A3 | ✅ **Decisa il 2026-10-21, una per una, tutte come le consigliate**: il bane di A7 non si somma al +2 del carry-over; il tetto di 3 ferite segnate resta; il log della sessione 4 si corregge secondo DEF-4; Dana viva (e D92 resta: in caverna fa da scudo al re contro le frecce, mentre il soffio lo ha preso il re); gli echi di DEF-4 entrano; Tempestas presente con la tempesta; Borin e Dara sulle asce sono i pregen, con i cognomi giusti e solo se muoiono; 118 diventa 109; runa +2 a Diplomazia; Aegis Fang allo Stadio 1 all'arrivo; vale D90 (14° al primo riposo dopo Hammerfist). Si applicano nei master di ARC-08 (S1a e seguenti) |
| ~~D6~~ | A3 | ✅ **Decisa il 2026-10-21, tutte come le consigliate tranne il cancello**, che il DM ha voluto a **200 pf** invece di 120 (`[CANONE — DM 2026-10-21]` in `ARC08-DEF-2`, `ARC08-19` e nella mappa Hammerfist L2); `combat_prompts_guide` è già in `_ARCHIVIO/`. La casella è stata barrata il 2026-11-08, quando il censimento è stato riletto. 🔁 **Rivista lo stesso giorno, Decisa il 2026-11-08: per ogni voce la versione più forte, e sulle voci dei nani vale l'orda.** Le voci dell'orda avevano già la più forte (pf massimi di Fauci, i troll in 2A, 8 giganti); il cancello resta a 200 pf; la carica dei nani si ricalcola per tipo di bonus (non +23) quando si scrive il finale; il morale della riserva scende da +3 a **+2** in `ARC08-DEF-2` (la riga di `ARC08-01`, contro il +3 di `ARC08-02` canonizzato il 2026-11-05). Era: Le domande del censimento delle versioni (D1-D4, D6-D15 nel file, le consigliate fra parentesi): soffio di 2B su Riflessi; PF di Fauci dal massimo della sua scheda meno il carry-over; bonus della carica ricalcolato; cancello a 120 PF; `hammerfist_encounters` archiviato dopo la fusione; i troll in 2A; 210 asce sul campo e 100 in sala; 1B con Consiglio e poi Preparazione; 8 giganti; morale +3; la revisione r1 di `hammerfist_encounters` scartata; Cuore a 1,5 m; onori di `ARC08-17`; ERRATA archiviati quando i master li assorbono. Consigliata: sì a tutte |
| ~~D7~~ | A4 | ✅ **Decisa il 2026-10-18: prima le sette.** Le norme del giro restano scritte nelle skill (ADR-0095) e si fanno anche i due script: `conformita_statblocchi.py` sugli statblocchi dei master, come rapporto e non come cancello, e `registro_letture.py` per le letture intere e il developer. Poi il giro su ARC-08 |
| ~~D8~~ | A4 | ✅ **Decisa il 2026-10-18: SRD locale, uno alla volta.** I numeri si verificano sulla copia markdown dell'SRD 3.5 (OGL, fuori dal repo), coi mirror come ripiego; i lettori del giro leggono uno alla volta, e «Il giro» di `module-standard` lo dice |
| ~~D9~~ | giro | ✅ **Decisa il 2026-10-19: F, l'unica in cui i PG affrontano il boss.** Fauci di Palude: la versione F (si schianta ai round 18-20 e duella coi PG, Thorik in punta), quella di A e B (fugge al round 5 e lo combattono i PNG) o un ibrido (fugge sotto i 50 pf, salvo che i PG lo inseguano in volo)? I pf di partenza sono 337 meno il carry-over (337 se il P5 non è stato giocato: la carta diceva 232 per errore, vedi l'eco del 2026-10-19). Applicata in `esperimenti/giro-arc08-2026-10-19/APPLICAZIONE-D9-D20.md` |
| ~~D10~~ | giro | ✅ **Decisa il 2026-10-19: aggiungerle dall'SRD.** Le schede che mancano (bugbear, guardie orog di Grimjaw, gufi giganti): aggiungerle a `Bestiario/mostri/` dall'SRD, o sostituirle con schede che esistono? Applicata in `esperimenti/giro-arc08-2026-10-19/APPLICAZIONE-D9-D20.md` |
| ~~D11~~ | giro | ✅ **Decisa il 2026-10-19: round 12 col corno all'11.** Quando arriva Grimjaw nel 3B: al round 12 con un corno al round 11, ai round 9-10 insieme ai PG, o ai round 14-15? Applicata in `esperimenti/giro-arc08-2026-10-19/APPLICAZIONE-D9-D20.md` |
| ~~D12~~ | giro | ✅ **Decisa il 2026-10-19: il tiro.** Re Thorek morente: Guarigione CD 25 a ogni round finché nessuno lo cura per magia, e tre fallimenti lo uccidono, oppure la morte per scelta del DM? E Dana, 20 pf e un muro o metà delle risorse? Applicata in `esperimenti/giro-arc08-2026-10-19/APPLICAZIONE-D9-D20.md` |
| ~~D13~~ | giro | ✅ **Decisa il 2026-10-19: il default.** Dalla caverna ai bastioni: mezza giornata senza riposo lungo (il default scritto), oppure un riposo di 8 ore e gli scontri della Sessione 4 alzati? Si aggiunge l'elenco delle unità nemiche ancora in campo, che il Registro vuoto non dà. Applicata in `esperimenti/giro-arc08-2026-10-19/APPLICAZIONE-D9-D20.md` |
| ~~D14~~ | giro | ✅ **Decisa il 2026-10-19: Orion e la deroga.** La tempesta della 4A: Orion lancia *controllare il tempo* prima della battaglia, con una deroga dichiarata per gli arcieri alleati; solo vento violento; o la tempesta piena dell'SRD, senza attacchi a distanza? Applicata in `esperimenti/giro-arc08-2026-10-19/APPLICAZIONE-D9-D20.md` |
| ~~D15~~ | giro | ✅ **Decisa il 2026-10-19: scriverli.** Il cavaliere di Fauci: tre cose che sa e un blocco «Se lo divinano», scritti dopo D9, oppure muore o tace? Applicata in `esperimenti/giro-arc08-2026-10-19/APPLICAZIONE-D9-D20.md` |
| ~~D16~~ | giro | ✅ **Decisa il 2026-10-19: lo stato del gruppo.** Lythiel cavalca coi gufi e riconosce Hella in Sessione 4, come dice lo stato del gruppo, oppure il riconoscimento slitta alla Cerimonia? Applicata in `esperimenti/giro-arc08-2026-10-19/APPLICAZIONE-D9-D20.md` |
| ~~D17~~ | giro | ✅ **Decisa il 2026-10-19: 210.** I 210 caduti: 118 + 92, coi 9 di Drellin's Ferry nominati nel Giuramento ma non contati, e i superstiti dal Registro PFU; oppure il numero sale a 219? Applicata in `esperimenti/giro-arc08-2026-10-19/APPLICAZIONE-D9-D20.md` |
| ~~D18~~ | giro | ✅ **Decisa il 2026-10-19: il default.** La serata: il 3B e la Sessione 4 insieme e la Cerimonia la serata dopo (il default scritto), oppure solo il 3B? Applicata in `esperimenti/giro-arc08-2026-10-19/APPLICAZIONE-D9-D20.md` |
| ~~D19~~ | giro | ✅ **Decisa il 2026-10-19: l'Appendice C.** EL e PE del 3B e della 4A: l'Appendice C (2.600 e 4.600 PE al gruppo) togliendo l'EL 17 dichiarato, o l'EL 17 con lo scontro reso davvero tale? Poi le righe di scala. Applicata in `esperimenti/giro-arc08-2026-10-19/APPLICAZIONE-D9-D20.md` |
| ~~D20~~ | giro | ✅ **Decisa il 2026-10-19: due.** Il box dell'Atto 2 della Cerimonia: due figure venute da fuori e non insieme, come dicono le note per il DM dello stesso file, oppure le tre figure coordinate del box originale? Applicata in `esperimenti/giro-arc08-2026-10-19/APPLICAZIONE-D9-D20.md` |
| ~~D21~~ | zone | ✅ **Decisa il 2026-10-21, carta per carta, tutte come le consigliate.** Le zone di Hammerfist dal 372 al 1372 ([`ZONE-HAMMERFIST-372-1372.md`](esperimenti/a3-arc08/ZONE-HAMMERFIST-372-1372.md)): la «Porta Ovest» di DEF-5 è la Torre Ovest con il bastione G1, e le sei torri che Fauci abbatte sono le sei postazioni (2 torri e 4 bastioni); il tunnel della statua scende al Cuore (D48), si corregge L3; la porta dal cortile alla montagna c'è, è l'atrio della cittadella e cade il Giorno 3; la bocca del tunnel sta dietro la statua; il cortile è quello di L2 (la porta della targa del 372 è la Porta Interna); la statua del Re Antenato è il nonno di Re Thorek I; una delle dieci statue del Cuore è Re Thorek I; tutte le proposte `[INFERRED]` del rapporto adottate. Più le scale delle mappe dal thread delle mappe di ARC-07, da rifare |
| ~~D22~~ | giro S1 | ✅ **Decisa il 2026-10-21: giorni 1 e 2.** Una trappola dell'avanguardia annulla una tacca del Giorno 1 o del Giorno 2 (DEVELOPER R7: breccia chiusa 67/75/84/89% con 0/2/4/6 trappole) |

| ~~D23~~ | giro S1 | ✅ **Decisa il 2026-12-15, card «fronte sotterraneo».** Le gallerie di Zeth del 372 DR, dal Cuore della Montagna alle torri, senza un luogo nuovo; il conto è il Morale della rocca; la mina si incontra la notte e pesa al Giorno 3. Applicata in `ARC08-DEF-2`, Scena 5 e §0-bis (nodo R-286). Le posizioni sono state precisate il giorno dopo (D25, D26) |
| ~~D24~~ | giro S1 | ✅ **Decisa il 2026-12-15, card «il +1 al morale per il drago ferito».** Il +1 vale solo con almeno 1 danno effettivo al drago, superando la RD 10/magia o, se l'incantesimo la consente, la RI 21. Applicata in `ARC08-DEF-2`, Scena 2 e tabella del morale |
| ~~D25~~ | giro S1 | ✅ **Decisa il 2026-12-16, scelte di Jfs sul fronte sotterraneo.** I guastatori entrano da una frattura sotto lo sfiato di drenaggio murato sul fianco nord-ovest, e il Cuore non è un ingresso; la rete è mista (tratti di Zeth del 372 e rami nanici nuovi dopo il 372); il Morale della rocca è l'unico contatore; la mina scatta nella notte del Giorno 2. Applicata in `ARC08-DEF-2`, Scena 5 |
| ~~D26~~ | giro S1 | ✅ **Decisa il 2026-12-16, card «posizione della camera di mina», scelta A (la consigliata).** La camera sta subito sotto le fondamenta della torre, con una scala murata che scende diritta dalla cantina; i tratti di Zeth stanno più in basso. Chiude l'`[INFERRED]` di `ARC08-DEF-2`, Scena 5. Le mappe delle gallerie (HF-6) non sono in questa PR: le rifà R-268 |
| ~~D27~~ | giro S1 | ✅ **Decisa il 2026-12-16, card «quanti nani al Cuore», scelta A (la consigliata).** I nani al Cuore sono la somma dei PFU del Registro (D17), con 90 solo come massimo. Chiude l'`[INFERRED]` in `ARC08-DEF-2` (Scena 7 e domanda 10) e in `ARC08-10` §1, §5.3, §6 e §7 |

<!-- eco: MASTER-DEF 2026-12-15 -->
- **Decise**: D23, il fronte sotterraneo dalle gallerie di Zeth, con il Morale della rocca come conto. D24, il +1 al morale per il drago ferito solo con danno effettivo.
- **Aperte**: il punto della frattura sul fianco nord-ovest; le mappe delle gallerie (R-268).
- **Cambiate**: niente rispetto alle card; il giorno dopo la mina si fissa nella notte del Giorno 2 (D25).
- **Dedotto da me**: nulla; i due testi delle card sono applicati come scritti.

<!-- eco: MASTER-DEF 2026-12-16 -->
- **Decise**: D25, frattura sotto lo sfiato murato, rete mista, Morale della rocca come unico contatore, mina nella notte del Giorno 2. D26, camera di mina subito sotto le fondamenta con la scala dalla cantina. D27, nani al Cuore dal Registro, 90 come massimo.
- **Aperte**: il tratto del fianco nord-ovest dove sta la frattura; coordinate e quote delle griglie da rifare con R-268; il lettore a freddo sul testo definitivo e il voto cieco di Jfs sul box (il master resta alfa).
- **Cambiate**: la camera di mina non sta più nel livello G3 sotto il G2 delle griglie vecchie, ma subito sotto le fondamenta, sopra il G1; i nani al Cuore non sono più «90 meno i caduti».
- **Dedotto da me**: che «tratti di Zeth più in basso» valga anche per il G1 e il G2 (marca `[INFERRED]` ancora aperta nella Scena 5).

## Come si riparte in una chat nuova

1. `python3 scripts/fase1.py "08_La Battaglia Di Hammerfist/ARC08-00-INDICE.md"`
2. leggere questo piano e `plans/STATO-E-ORDINE-DEI-PIANI.md` §4 (le decisioni
   aperte al DM);
3. D1-D3 sono decise, la tabella A1 è approvata e A2 è misurato
   (2026-09-27). F4 di PIANO-LETTORE è chiuso (2026-10-15) e A3 è letto e D4 è decisa (il flashback resta prima): si riparte da D5, poi il giro sulle Sessioni 1-3A e S1a. **F6-a** (il cancello che vede un master
   senza scene), che serviva prima di S1, è ✅ dal 2026-09-27. Vedi §1-bis.
