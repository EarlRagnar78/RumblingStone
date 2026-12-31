# DM Campaign Playbook — RumblingStone Operational Guide

**Scopo**: questo file è il **manuale operativo del DM**. Risponde a tre domande pratiche:

1. Cosa leggo **prima** di ogni sessione?
2. Cosa aggiorno **durante** la sessione?
3. Cosa committo **dopo** la sessione?

Inoltre spiega come **resettare la campagna per un nuovo gruppo** senza perdere il materiale di preparazione (archi 00-09, PNG, skills, mappe).

> Se vuoi solo continuare la campagna attuale → leggi §2, §3, §4, §5.
> Se vuoi far partire un nuovo gruppo senza perdere niente → salta a §7.

---

## §1 — Mental Model: i 3 livelli di stato

Il repo ha tre **livelli** di contenuto. Trattarli allo stesso modo è la fonte n°1 di caos.

| Livello | Cosa c'è | Quando si modifica | Chi lo modifica |
|---|---|---|---|
| **Canonico** (immutabile) | `skills/*`, AP originale RHoD, SRD D&D 3.5, FR 1372 DR lore, `00_Red Hand Of Doom/` (canone di riferimento) | Mai (o raro, con changelog) | Solo DM, in PLAN MODE, mai a tavolo |
| **Scenario** (semi-fisso) | Cartelle arco `01_LaMiniera/ … 09_Continuazione/`, `campaign/lore/`, `Bestiario/{villain,png}/**/*.md` (stat blocks, backstory), encounter files | Tra sessioni, in PLAN MODE | DM in preparazione |
| **Vivo** (per sessione) | `campaign/state.md`, `campaign/sessions/*.md`, status attuale PNG | **Ogni sessione** | DM a fine sessione |

**Regola d'oro**: non modificare MAI contenuto canonico o di scenario durante la sessione live. Tienilo per il post-session in calma.

---

## §1-bis — Il buco tattico di questo party (rilievo dal tavolo, 2026-07-31)

> Due giocatori hanno detto la stessa cosa da due lati diversi. **Artemis**: *«non
> individuo mai niente»*. **Thorik**: *«non si incontrano mai incantatori»*.
> Non è capriccio: è vero, ed è un problema di design che si può misurare.

### Perché succede

Guarda cosa ha combattuto il party nell'ARC-07: elementali, un golem di
mithral, uno xorn, cristalli viventi, Terros. **Costrutti ed elementali, per un
arco intero.** Sono nemici che:

- non usano **illusioni** → *See the Unseen* di Artemis non serve mai;
- non lanciano **buff da identificare** → la Sapienza Forgiata dell'Anello non
  serve mai;
- non si **nascondono**, non mentono, non fingono di essere altro → non c'è
  niente da scoprire, solo cose da colpire;
- combattono in **linea retta** → nessun sotterfugio, nessuna trappola sociale.

Il party non ha ladro: **Artemis È il reparto informazioni.** Se non c'è niente
da individuare, un terzo del suo personaggio resta a casa. E se tutti i nemici
picchiano e basta, ogni scontro ha la stessa forma.

### ⚠️ Attenzione: i demoni peggiorerebbero le cose

L'istinto è «mettiamoci dei demoni». **Contro questo party specifico è la
scelta sbagliata**, per un motivo preciso: i demoni hanno **Resistenza agli
Incantesimi**, e l'**Eldritch Blast è un'abilità magica** — quindi ci sbatte
contro. Un arco di demoni **spegnerebbe Artemis invece di accenderlo**, che è
l'opposto della richiesta.

Se vuoi comunque degli extraplanari, prendi quelli che **premiano l'indagine**
invece dei bruti: **erinni, succubi, yugoloth mercanti** — travestimento,
charme, teletrasporto, patti. Pochi, non orde: così la RI conta meno e la
menzogna conta di più.

### Cosa funziona davvero: incantatori mortali

Niente RI, superficie d'indagine completa. **E ce li hai già scritti in casa** —
il problema non è inventarli, è **usarli**:

| Chi | Dove | Perché è la risposta |
|---|---|---|
| **Zalkatar** (Illithid Warlock Drow, GS 13) | `09_.../…Zalkatar.md` — Torre Invisibile, già in `state.md` come thread di Artemis | *Black tentacles*, *slow*, *dimension door*, Mind Blast, golem, enigmi arcani, portali dimensionali. **È il pacchetto completo, ed è già il nemico designato di Artemis.** L'Anello dà +4 ai TS contro le sue psionica |
| **Thayan Red Wizard 7** (GS 9) e **Drow Wizard 7** (GS 8) | `Bestiario/mostri/` | *Evard's black tentacles*, *fireball*, *dimension door*, *invisibility*. Pronti da mettere in campo, anche a coppie |
| **Chierici Mano Rossa** (hobgoblin doom hand) e **Morlin Coalhewer** (GS 12) | `Bestiario/pregen-pcgen/png_La_mano_rossa_del_destino/` | La Mano Rossa **è piena di incantatori**: se Hammerfist è solo fanteria, stai buttando via metà del materiale |
| **Sethrax il Velato**, **Xal'thor** | `Bestiario/villain/` | Villain con agenda, non mostri: si travestono, mentono, preparano |

### Le tre mosse che accendono l'indagine (senza cambiare niente)

1. **Fai mentire il campo di battaglia.** Non «tira Osservare»: metti in scena
   qualcosa che **è diverso da come appare** e che, se non lo scoprono, gli
   costa. Numeri veri nascosti da un'illusione, un comandante travestito da
   gregario, una porta che non c'è. Artemis passa da «tiro un dado» a **«ci
   saremmo entrati dentro»**.
2. **Dai da dissolvere, non solo da colpire.** Un nemico buffato è un nemico
   che si può **smontare**. È l'unico modo perché identificare un'aura sia una
   giocata e non colore.
3. **Sotterfugio senza ladro.** Il party ne è capace e non lo sa: *Ombra di
   Maschera* (invisibilità superiore su sé + 1 alleato), *Flee the Scene*, la
   furtività del monaco, la Corona che comprende le lingue. Costruisci
   infiltrazioni dove **il fallimento è l'esposizione, non la morte** — così
   possono provarci senza rischiare un TPK. Esemplare già scritto:
   `ARC07-DEF-4` Scene 6-8, dal mare di tende a Zog'tar.

### Dove metterlo, in ordine di calendario

- **#4, viaggio a −1.000**: c'è già l'infiltrazione, e c'è **Vatore**. Usalo
  come duellante di astuzia, non di spada.
- **ARC-08 Hammerfist**: metti in campo i chierici della Mano Rossa. Un assedio
  con incantatori dietro le linee è un'altra battaglia.
- **ARC-09, Torre Invisibile**: **Zalkatar è la risposta grossa** e va
  anticipato con degli indizi già adesso, non presentato da zero.

> **Registralo:** se applichi questa sezione, arma un eco in `state.md` §7.E —
> così il tavolo vede che la lamentela è stata ascoltata *dentro la fiction*,
> non con un annuncio.

---

## §2 — Pre-session checklist (15 min prima del tavolo)

Apri i file in questo ordine (15 minuti; la riga 6b è facoltativa e ne aggiunge 3):

| # | File | Cosa cerchi | Tempo |
|---|---|---|---|
| 1 | [`campaign/state.md`](state.md) §0 | Cruscotto: arco attivo, fase, March Clock, PG Lv | 1 min |
| 2 | [`campaign/state.md`](state.md) §2-§3 | Clock attuali + villain clock | 2 min |
| 3 | [`campaign/state.md`](state.md) §1 | Posizione party + risorse + hook personali | 2 min |
| 4 | [`campaign/state.md`](state.md) §7 | Open narrative threads attivi | 1 min |
| 5 | l'ultimo file di [`campaign/sessions/`](sessions/) del ramo di gruppo (`dm.py session next` lo legge e prepara il brief per il DM e il teaser per i giocatori, senza spoiler) | Sezione **Next session hooks** | 2 min |
| 6 | File dell'arco corrente (es. in [`09_Continuazione…`](../09_Continuazione%20Arco%20Narrativo%20dopo%20Battaglia%20di%20Hammerfist/)) | Fase attiva, encounter previsti | 3 min |
| 6b | (opz.) `python3 scripts/dm.py prep --el <N> --env <X>` | Encounter+mappa+loot proposti in un colpo solo (orchestra suggest_encounter/map/loot; `dm.py doctor` se qualcosa non torna) | 3 min |
| 7 | la scheda del PNG in [`Bestiario/villain/`](../Bestiario/villain/) o [`Bestiario/png/`](../Bestiario/png/) (cartella o file col nome della creatura) | Motivazione + segreti + stato | 2 min |
| 8 | [`skills/rumblingstone-campaign/references/campaign-coherence.md`](../skills/rumblingstone-campaign/references/campaign-coherence.md) | Solo se vuoi rivedere regole coerenza | 2 min |

**Optional ma utile**: apri [`campaign/lore/house-rules.md`](lore/house-rules.md) se prevedi ruling ambigui.

### §2.1 — Regola d'oro anti-rigenerazione (Bestiario)

Prima di **creare** stat per un mostro/PNG/villain di un incontro o di una
quest, **cerca se esistono già** — quasi sempre è così:

1. `python3 scripts/suggest_encounter.py --list-npcs` (elenca i PNG canonici di
   `Bestiario/{villain,png}/` + le voci del catalogo con nome);
2. o cerca nel catalogo: `grep -i "<nome>" scripts/monster_catalog.yaml` →
   la riga `source_file:` ti porta alla scheda;
3. per famiglia/CR sfoglia `Bestiario/mostri/` (unità generiche, `nome-crN.md`),
   `Bestiario/villain/` (antagonisti unici), `Bestiario/png/` (alleati unici);
4. se esiste solo come sorgente storica in `Bestiario/pregen-pcgen/`, **trascrivila**
   nel formato standard (non reinventarla): vedi `Bestiario/README.md`.

**Genera ex-novo solo se non esiste da nessuna parte**, col
`campaign/templates/png-dossier-template.md`, flag `[INFERRED — needs DM
confirmation]` e — se è un potenziamento — via `skills/npc-villain-boosting/`
con `Boost log:`. Riusare una scheda esistente è sempre preferibile a clonarne
i numeri in un file d'incontro.

---

## §3 — During-session: live tracker leggero

> Una regola da ritrovare al volo (una condizione, la CD di una trappola, i poteri di un dominio):
> `python3 scripts/dm.py regola condizioni frightened` non scrive niente; `dm.py regola` senza
> argomenti elenca cosa si può consultare, e `--sistema pf1e` cambia sistema.

**Non modificare file grossi al tavolo.** Usa un file scratch temporaneo:

📄 `campaign/sessions/_draft-in-corso.md`

Template minimale (6 campi):

```markdown
# Session N — DRAFT in-progress (YYYY-MM-DD)

## Live log
- [HH:MM in-world] evento chiave 1
- [HH:MM] evento chiave 2
- ...

## Clock ticks
- March Clock: Day X → Day Y (+Z)
- Ritual Clock Azarr Kul: n/n → n+1/18 (se triggerato)
- Villain clocks toccati: [Sonjak 4→5, Sal 0→1, ...]

## PG snapshot (fine sessione)
- Thorik: HP 78/120, spell slot 3/5, ...
- Tordek: HP full, bracieri ready, ...
- Hella: HP full, Treant form 1/day used, ...
- Artemis: HP 55/98, spell slot 4/6 + 2/4, ...

## Decisioni chiave
- PG sceglie di X invece di Y (perché...)

## Loot raccolto
- item 1 → PG
- ...

## Nuovi hook emersi
- ...

## XP sessione (calcolo finale)
- encounter 1: CR X → YYY xp / 4 = ZZZ a testa
- ...
```

**Tip**: tienilo aperto in uno split screen accanto al tuo schermo DM. Scrivi a sassolini durante i momenti di pausa (iniziativa, spostamenti, roleplay lungo).

---

## §4 — Post-session: commit workflow (10 min)

Quando il gruppo va a casa, esegui questi 5 passi nell'ordine.
**Scorciatoia v2 (ADR-0007)**: sul branch del gruppo,
`python3 scripts/dm.py session end` apre il wizard, che scrive il log con
in testa i **delta** della serata (March Clock, clock e stato dei villain,
coi nomi già agganciati a `state.yaml`: se un nome non aggancia, te lo dice
subito). Poi fa il ledger XP e **applica** (dopo tua conferma, diff alla
mano) quei delta in `campaign/state.yaml`, rigenera le tabelle di
`state.md` e appende allo storico in `state-changelog.md`, e committa. Con
`--session <file>` salta il wizard; un log scritto a mano senza delta passa
dalla vecchia regex, che conosce solo alcuni nomi. Il resto del 4.2 (prosa,
PNG, alleanze) resta manuale e ti viene stampato come proposta. Prima volta: `dm.py session branch --group
<nome>` + `state_apply.py --migrate --commit` (vedi
[`DM-QUICKSTART-NUOVI-DM.md`](DM-QUICKSTART-NUOVI-DM.md)).
**Scorciatoia v1 (sempre valida)**: `python3 scripts/dm.py post` aggiorna
il ledger XP, **propone** il diff di state.md (il 4.2 resta manuale) e
stampa la checklist rimanente.

### 4.1 Rinomina il draft

```bash
cd "$(git rev-parse --show-toplevel)"
mv campaign/sessions/_draft-in-corso.md "campaign/sessions/$(date +%Y-%m-%d)_session-N.md"
```

Apri il file appena rinominato e **completalo** nel formato canonico (vedi §4.bis worked example).

### 4.2 Aggiorna `campaign/state.md`

Applica cambi **chirurgici** a queste sezioni:

- **§0 Status At-a-Glance** — aggiorna arco attivo / fase / March Clock / PG Lv
- **§2.1 March Clock** — avanza "Current March Day" di N giorni
- **§3 Villain Clocks** — avanza clock dei villain toccati
- **§5 Party Position** — nuova location + risorse attuali
- **§6 World Events Log** — aggiungi nuovo blocco datato
- **§8 Changelog** — entry in fondo con data e one-liner

Vedi §4.ter per diff worked example.

### 4.3 Aggiorna PNG status cambiati

Solo se un PNG è morto / cambiato allineamento / cambiato posizione:

```bash
# esempio: Regiarix ucciso
sed -i 's/Status: alive/Status: dead (killed session 14)/' Bestiario/villain/Regiarix/Regiarix.md
```

#### 4.3-bis Una scheda cambia fuori dalla serata

Quando cambia la scheda di un PNG già scritto nello stato (classe, livello,
GS), `dm.py` non ha un comando che riscriva la sua riga: la riga sta in
`campaign/state.yaml` e le tabelle di `state.md` si rigenerano da lì
(ADR-0007, ADR-0050). Esempio reale, Tempestas da GS 14 a GS 15 (#498):

```bash
# 1. la riga del PNG si corregge nel master, non in state.md
grep -n "Maestro Tempestas" campaign/state.yaml
#    poi si modifica quella riga (Stormsinger 3, GS 15)
# 2. si rigenerano le regioni gen:state di state.md e si verifica
python3 scripts/render_state.py
python3 scripts/render_state.py --check
python3 scripts/validate_state.py
# 3. la prosa fuori dai marcatori gen:state si corregge a mano
grep -n "Tempestas" campaign/state.md
# 4. si rigenera il dossier del DM
python3 scripts/dm.py dossier
```

`state-changelog.md` non si tocca: le righe vecchie sono storia. Il lavoro si
fa sul ramo del gruppo; su `main` solo con il sì esplicito del DM, come per
#498.

### 4.4 Aggiorna encounter files (opzionale)

Se un encounter è stato "consumato" e potrebbe riemergere (es. imboscata replicabile), aggiungi nota in `campaign/encounters/...`.

### 4.5 Commit & push

```bash
python3 scripts/campaign_branch.py guard     # rifiuta main e i rami morti
git add -A
git commit -m "Session N: <titolo one-line>"
python3 scripts/sincronia_giocato.py --ref HEAD --check
git push origin campaign-group-<gruppo>      # mai main, mai --force (vedi §7.5)
```

Il canone vivo si scrive solo sul ramo del gruppo (ADR-0007): un push di
canone su `main` lo ferma il cancello dei thread. Il controllo prima del push
dice se il commit chiude campi aperti senza la tua decisione datata.

**Fatto.** Lo stato è consolidato. Alla prossima sessione §2 ti riporta esattamente qui.

### 4.6 — Recap per i player (1-2 giorni prima della prossima sessione)

Genera un preludio/recap in italiano, **spoiler-safe**, con tono R.A. Salvatore,
da mandare ai giocatori via chat prima della prossima sessione per tenere
viva l'epica della campagna.

```bash
# Solo markdown (campaign/recaps/recap-YYYY-MM-DD.md)
python3 scripts/dm.py recap

# In più la versione HYPE in stile Manuale del Giocatore — pronta da
# incollare su homebrewery.naturalcrit.com (recaps/homebrew/*.hb.md)
python3 scripts/dm.py recap --hype

# Con PDF A4 (richiede pandoc + xelatex installati)
python3 scripts/dm.py recap --pdf

# Ultime 2 sessioni se il gruppo ha saltato una settimana
python3 scripts/dm.py recap --last-n 2
```

*(equivalenti diretti: `python3 scripts/session_recap.py …` — dm.py
orchestra e basta. Per gli handout in-game: `dm.py handout --tipo
lettera|profezia|avviso-torneo|scheda-artefatto --da <file canone>`.)*

**Cosa fa**:

- Legge gli ultimi N file `campaign/sessions/*.md` + `campaign/state.md`.
- Estrae **solo** `Summary`, `Key decisions`, `XP awarded`, `Loot distributed`,
  `World events triggered`, `Next session hooks`.
- **Taglia automaticamente** tutto ciò che segue `## DM notes (private — optional)`.
- Dal dashboard `§0` di `state.md` include solo righe ✅ (completato) e
  🟡 (in corso); le righe ⬜ (archi futuri non rivelati) sono filtrate.
- Produce 6 sezioni in prosa evocativa italiana: *Il Respiro del Mondo*,
  *Dove siete in questo istante*, *Negli episodi precedenti*, *Il mondo
  attorno a voi*, *Sussurri nel vento*, *La prossima alba*.
- Output deterministico (nessun LLM): template curati. Usa `--seed N` per
  rigenerare output identico, oppure nessun seed per variare la prosa.

**Regola d'oro prima di inviare**: dai uno sguardo al `.md` prodotto.
Se vedi qualcosa che i player non dovrebbero sapere ancora, è perché
l'hai scritto **sopra** la linea `## DM notes` nel session log — spostalo
sotto e rigenera.

---

## §4.bis — Worked Example: file di sessione

Ecco un esempio completo. Immagina che nella sessione 14 il party completi la Quest Hella (Arc-09 P1A), uccida un razorfiend di ricognizione, e avanzi March Clock di 2 giorni.

📄 `campaign/sessions/2026-05-12_session-14.md`

```markdown
# Session 14 — Il Cerchio Sacro di Hella (2026-05-12)

**Players present**: Artemis (Tordek PG1), Luca (Hella PG3), Marco (Thorik PG2), Giulia (Maewen PG4)
**Location**: Shaarcah Forest, radura del Cerchio Treant
**In-world dates**: dal Day 27 al Day 29 del March Clock
**Session XP budget**: CR 13 target (party avg level 13)

## Summary

I PG raggiungono il Cerchio Sacro dopo l'imboscata dei worg rider. Hella completa il rituale di
comunione con Silvanus (CD 22 Knowledge Nature — riuscito al 3° tentativo, 2 ore in-game),
ottenendo l'alleanza dei **druidi-orsi mutaforma** (vedi
`Arco-Post-Hammerfist-P1B-Cerchio-Treant-COMPLETO.md` §3).

Scontro imprevisto: un razorfiend di ricognizione intercetta il party mentre lasciano il Cerchio.
Tordek lo finisce con un critico di +3 greataxe di Moradin. Nessun PG giù.

## Key decisions

- Hella ACCETTA il patto con Silvanus → ora è Druid 12 / Hierophant 1 (trigger livello 13 ritardato)
- Party decide di NON tornare a Rethmar subito → prosegue verso Lhesper (P2) invece
- Maewen rivela backstory sul padre elfico → potenziale hook Tiri-Kitor per P3

## XP awarded

- Razorfiend ricognitore CR 10 → 3.000 xp / 4 = 750 xp a testa
- Cerchio Treant (ritualistic challenge CR 12) → 4.500 xp / 4 = 1.125 xp a testa
- **Total**: 1.875 xp a testa (nessun level up questa sessione)

## Loot distributed

- Anello di Resistenza Elementale +2 (fuoco) → Hella
- 2× pozione Cure Serious Wounds → Tordek, Thorik
- 340 gp in moneta druidica convertibile a Rethmar

## World events triggered

- **March Clock**: Day 27 → Day 29 (+2)
- **Ritual Clock Azarr Kul**: nessun avanzamento (PG non hanno interagito)
- **Hella alleanza druidi-orsi**: CONFERMATA → +150 druidi-orsi alla difesa Fase 1-2 di Rethmar
- **Regiarix**: ancora vivo (P2 non completato)
- **Ghostlord**: status immutato (ancora nemico)

## Next session hooks

- Approccio a Lhesper dalla Shaarcah Forest occidentale (1 giorno di marcia)
- Saarvith + Regiarix boss fight incombente
- Corriere in arrivo da Rethmar con messaggio del Consiglio (timing Day 31)
```

---

## §4.ter — Worked Example: diff `campaign/state.md`

Sempre sessione 14. Il DM apre `state.md` e applica questi cambi (mostrato come `diff`):

```diff
 ## §0 Campaign Status At-a-Glance

 | Arc | Fase | Stato | March Clock | PG Lv |
 |---|---|---|---|---|
-| 09 P1A Hella | 🟡 in corso | Day 27 | 13 |
+| 09 P1A Hella | ✅ completato | Day 29 | 13 |
-| 09 P2 Lhesper | ⬜ non iniziato | — | — |
+| 09 P2 Lhesper | 🟡 approccio | Day 29 | 13 |

 ## §2.1 March Clock

-**Current March Day:** 27
+**Current March Day:** 29
-**Last session end:** 2026-04-28 (Session 13)
+**Last session end:** 2026-05-12 (Session 14)

 ## §3 Villain Clocks

-| Saarvith + Regiarix | 3/8 | Day 27 |
+| Saarvith + Regiarix | 4/8 | Day 29 (Regiarix ancora vivo, sposta in campo) |

 ## §5 Party Position

-**Location**: Shaarcah Forest (margini ovest, verso Cerchio)
+**Location**: Shaarcah Forest occidentale, in marcia verso Lhesper
-**Last rest**: Day 26 extended rest
+**Last rest**: Day 28 extended rest (post-ritual)
 **Resources**: spell slot 70%, HP avg 85%

 ## §6 World Events Log

+### Day 29 — Cerchio Sacro completato (Session 14)
+- Hella patto Silvanus → Hierophant 1
+- Alleanza druidi-orsi mutaforma confermata (+150 unità Fase 1-2 Rethmar)
+- Razorfiend ricognitore eliminato in Shaarcah Forest
+
 ### Day 19 — Battaglia di Hammerfist (locked sync)

 ## §8 Changelog

+2026-05-12  Session 14: Cerchio Sacro Hella completato. Day 27→29. Alleanza
+            druidi-orsi confermata (+150 Rethmar difese). Regiarix ancora vivo.
+            Next: approccio a Lhesper per P2.
```

E poi:

```bash
git add -A
git commit -m "Session 14: Cerchio Sacro Hella completato, Day 27->29, druidi-orsi alleati"
git push
```

Questo è il **pattern ripetibile** per ogni sessione. Una volta fatto 2-3 volte diventa muscolo memoria (~10 minuti totali).

---

## §5 — Campaign Status At-a-Glance (dashboard)

Apri `campaign/state.md` §0 per vedere il cruscotto in tempo reale. Template:

| Arc | Fase | Stato | March Clock | PG Lv | Note |
|---|---|---|---|---|---|
| 00 Setup RHoD | ✅ | completato | Day 0 | 5 | — |
| 01 Miniera | ✅ | completato | — | 6 | — |
| 02 Scaladossa | ✅ | completato | — | 7 | — |
| ... | ... | ... | ... | ... | ... |
| 08 Hammerfist | ✅ | completato | Day 19 | 12 | Sync point ✓ |
| 09 P1A Hella | 🟡 | in corso | Day 27 | 13 | Deadline Day 30 |
| 09 P2 Lhesper | ⬜ | non iniziato | — | — | Regiarix vivo |
| 09 P3 Rethmar | ⬜ | non iniziato | Arrivo Day 42, Fase 1 Day 43 | — | Battaglia finale |

**Legenda**: ✅ completato · 🟡 in corso · ⬜ non iniziato · ❌ fallito · ⏸ sospeso

---

## §6 — Dual Clock — Quick Reference

Riassunto operativo di `campaign-coherence.md` §5.2/§5.2.bis:

### March Clock (deterministico)

- **Tick +1** per ogni giorno in-world che passa (anche se i PG non fanno nulla / sessione off-screen)
- Gira **Day 1 → Day 42** (arrivo a Rethmar; l'assedio comincia al Day 43, ADR-0164) (`campaign/state.yaml`, `march_clock`)
- Eventi **locked** (non toccare mai):
  - Day 8-9: il ponte di Skull Gorge è attraversato intatto (i PG non lo sabotano) ✓
  - **Day 19**: Terrelton cade = fine Battaglia di Hammerfist (sync)
  - Day 40: Notte dei Drow (Fase 0); **Day 42**: l'orda arriva a Rethmar e si accampa (Fase 1 al Day 43)

### Ritual Clock Azarr Kul (indipendente)

- Gira `/18`
- **Tick +1 SOLO** se: (a) PG causano ritardo rituale, (b) Azarr Kul esegue uno step rituale, (c) evento Rethmar-specifico
- NON avanza coi giorni di marcia dell'Orda

### Villain Clocks individuali (`/N`)

- Ogni villain in `state.md §3` ha il proprio clock
- Avanzano per azione del villain, non per tempo che passa
- Quando si riempie → trigger della conseguenza elencata

---

## §7 — Reset per nuovo gruppo (mantenendo tutto il resto)

Il materiale di preparazione (archi, PNG, skills, stat block, mappe) è **riutilizzabile all'infinito**. Solo lo stato vivo va resettato. Strategia: **un branch git per gruppo**.

### 7.1 Il gruppo di prima resta dov'è

Se il gruppo attuale gioca già sul suo ramo `campaign-group-<nome>` (ADR-0007),
non c'è niente da salvare: quel ramo **è** la sua storia. Se invece ha giocato
su `main`, prima si fissa il suo ramo:

```bash
git checkout main
git checkout -b campaign-group-<nome-gruppo-di-prima>
git push -u origin campaign-group-<nome-gruppo-di-prima>
git checkout main
```

### 7.2 Il gruppo nuovo, con un comando

```bash
python3 scripts/dm.py gruppo nuovo
```

Si lancia dal ramo il cui stato fa da base, di solito `main`: lo stato del
gruppo nuovo si **deriva** da quello, perché il prodotto (archi, villain e le
loro agende, artefatti, anagrafica dei PNG, numeri di Rethmar) resta e la
partita no (ADR-0050 §7). Nessun file YAML si apre a mano (decisione D19).

Il modulo chiede:

- il nome del gruppo, che diventa il ramo `campaign-group-<nome>`;
- l'arco di partenza e il livello; gli archi precedenti restano «non giocati da
  questo gruppo»;
- i PG, da 1 a 6: nome, razza, classe, livello, punti ferita;
- le righe dello stato che portano tracce del primo tavolo e chiedono un
  giudizio, **una alla volta**, con tre scelte: *tieni*, *svuota*, *rivedi*. Oggi
  sono dieci (cinque agende o trigger di villain, quattro condizioni dei
  difensori di Rethmar, un waypoint). *Rivedi* lascia il testo e apre una
  domanda nella lista `inferred`, che state.md mostra; è anche la scelta di
  chi preme invio.

Da solo, senza chiedere: toglie le conoscenze dei PNG sul party, lascia gli
artefatti **senza portatore** (restano nel prodotto), svuota gli echi, rimette
a zero i clock numerici e lascia i trigger, riporta il March Clock al giorno 1.
Poi azzera la partita (sessioni, recap, storico, cronaca), valida lo stato
**prima** di scrivere, crea il ramo e committa. Se qualcosa non va non resta
niente: né il ramo, né mezzo reset.

Varianti utili:

| Comando | A cosa serve |
|---|---|
| `dm.py gruppo nuovo --dry-run` | fa le domande e dice cosa farebbe, senza scrivere |
| `dm.py gruppo nuovo --answers risposte.json` | le risposte da un file, per rifarlo uguale |
| `dm.py gruppo nuovo --domande` | il modulo come JSON, per un'interfaccia che lo disegni |

### 7.3 Dopo

```bash
git push -u origin campaign-group-<nome>
```

Si gioca la prima sessione, e alla fine `python3 scripts/dm.py session end`
(§4). Le domande aperte dalle righe *rivedi* si chiudono quando il DM decide.

### 7.4 Lo script di prima

`scripts/new-campaign-group.sh` resta: crea il ramo e azzera la partita dal
template vuoto, senza modulo e senza stato derivato. Serve a chi vuole partire
da zero e non dal prodotto.

### 7.5 Il ramo del gruppo resta allineato a main

Il giocato vive sul ramo del gruppo, il prodotto arriva su `main`: prima di
ogni preparazione `main` entra nel ramo con un merge (ADR-0090). Il
21/11/2026 il ramo del primo tavolo era fermo al 12/10 e nessuno se n'era
accorto; da allora c'è una misura che lo dice
([ADR-0149](../plans/adr/ADR-0149-il-giocato-arriva-sul-ramo-di-gruppo-con-un-agente-e-una-misura.md)).
I rami vivi e quelli morti sono in `plans/rami-di-gruppo.json`.

```bash
# prima della preparazione: main indietro, patch ferme, campi aperti, serate
python3 scripts/sincronia_giocato.py --aggiorna --check --scansiona /mnt/project-files

# il merge, sul ramo del gruppo (mai rebase)
git merge origin/main
python3 scripts/sincronia_giocato.py --dopo-merge   # nessuna riga di main persa
python3 scripts/validate_state.py
python3 scripts/render_state.py --check

# prima del push: i campi chiusi hanno la tua decisione datata?
python3 scripts/sincronia_giocato.py --ref HEAD --check
git push origin campaign-group-<gruppo>             # solo fast-forward
```

I conflitti si risolvono blocco per blocco: nei PNG di `state.yaml` e nelle
correzioni di canone approvate su `main` vince `main`, nel giocato vince il
ramo, e lo stesso record cambiato dalle due parti lo decidi tu. Un 🔴 ferma il
push. I 🟡 delle regole S4 e S6 sono domande per te: un campo aperto (PX,
bottino, esito, presenti) si chiude solo con la tua decisione, scritta nella
riga con la marca `[CANONE — DM 2026-11-21, <codice>]` di
`docs/reference/GUIDA-MARCATURE.md`. Nei thread questo lavoro lo fa l'agente
`sincronizzatore-giocato`; ogni lunedì alle 06:23 UTC il workflow
`sincronia-giocato.yml` rifà la misura che basta a git.

---

## §8 — Red Flags — cosa NON fare

| ❌ | ✅ |
|---|---|
| Modificare file di arco (`09_.../*.md`) durante la sessione | Solo appunti nel draft; modifiche scenario in PLAN MODE tra sessioni |
| Committare senza aggiornare `state.md` | `state.md` **deve** riflettere l'ultimo stato prima del commit |
| Modificare `00_Red Hand Of Doom/` originale (AP canon) | Se serve una variante, documentala in `skills/rumblingstone-campaign/references/campaign-coherence.md` (sede canonica degli adattamenti RHoD) |
| Tenere lo stato di campagna "nella testa" | Tutto deve stare in `state.md` — alla 20ª sessione non ricordi dettagli del Day 14 |
| Dimenticare il changelog in §8 | Un one-liner sempre, anche per cambi piccoli |
| Far "rivelare" a un PNG qualcosa che non ha mai imparato in-fiction | Controlla `state.md §4 Open NPC Knowledge State` prima |
| Usare artefatti one-shot già spesi (es. Ruby Gem, Cuore di Moradin) | Controlla `state.md §6 Artifact State` — one-shot marked 🔥 |
| Modificare regole RAW senza mettere in `house-rules.md` | House rules sempre documentate |
| Lasciare più di 1 sessione senza commit | Rischio di dimenticare cosa è successo — sempre commit entro 24h dalla sessione |

---

## §9 — Riferimenti veloci

- **Coerenza canoniche**: `skills/rumblingstone-campaign/references/campaign-coherence.md`
- **Regole d'adattamento RHoD**: `skills/rumblingstone-campaign/references/campaign-coherence.md` (canonico) + `campaign/lore/house-rules.md`
- **DM strategy meta**: `skills/rumblingstone-campaign/references/campaign-dm-strategy.md`
- **Toolkit espansione**: `skills/rumblingstone-campaign/references/dm-expansion-toolkit.md`
- **Fazioni FR**: `skills/forgotten-realms-lore/references/fr-factions.md`
- **Cannath Vale mappa**: `skills/forgotten-realms-lore/references/fr-cannath-vale.md`
- **AP originale**: `00_Red Hand Of Doom/` (read-only canon)
- **DM Quickstart Arc-09**: `campaign/DM-QUICKSTART-ARC09.md` (indice di tutti gli script + scheduling Arc-09)

### Script di automazione (cartella `scripts/`)

| Script | Quando usarlo | Dove in questo playbook |
|---|---|---|
| `scripts/build_monster_catalog.py` | Dopo aver aggiunto statblock nuovi | — (indicizzato in DM-QUICKSTART §4) |
| `scripts/suggest_encounter.py --el N --alliance X --env Y [--inject-npc N] [--narrative] [--wild]` | Pre-session §2 (preparare encounter fazioni/alleanze o wild) | §2 |
| `scripts/suggest_loot.py --from-encounter FILE.md --pcs N [--include-fr-themed]` | Pre-session §2 (loot standalone SRD-only; rispetta `loot: none` per wild) | §2 |
| `scripts/suggest_map.py --template NAME` | Pre-session §2 (mappa tattica) | §2 |
| `scripts/update_xp.py --el N --pcs N --apl N` | Post-session §4 (assegnare XP) | §4 |
| `scripts/state_sync.py` | Post-session §4 (aggiornare dashboard §0) | §4.2 |
| `scripts/session_recap.py --last-n N [--pdf]` | **1-2 giorni prima** della prossima sessione (recap player spoiler-safe, tono R.A. Salvatore) | **§4.6** |
| `dm.py gruppo nuovo` | Gruppo nuovo da un modulo: ramo, reset, stato derivato dal prodotto | §7.2 |
| `scripts/new-campaign-group.sh` | Reset per nuovo gruppo dal template vuoto, senza modulo | §7.4 |

---

## §10 — Changelog (questo playbook)

- **2026-05-05** — Creato file v1: workflow pre/during/post-session, worked examples per file sessione e diff state.md, reset procedure per nuovo gruppo (branch-per-gruppo), dual clock quick reference, red flags.
- **2026-05-05** — Aggiunto §4.6 "Recap per i player" con integrazione di `scripts/session_recap.py` (generatore markdown/PDF A4 italiano spoiler-safe, tono R.A. Salvatore). Aggiunta tabella script in §9.
- **2026-11-21** — §4.5 spinge sul ramo del gruppo e non più su `main`, con `campaign_branch.py guard` e il controllo prima del push; §7.5 nuovo: il ramo del gruppo resta allineato a `main` con `sincronia_giocato.py` (ADR-0149).
