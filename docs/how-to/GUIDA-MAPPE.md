# Guida completa — dalle mappe al tavolo (e al VTT)

> Forma: **guida pratica** ([Diátaxis](../../plans/adr/ADR-0123-la-documentazione-segue-diataxis.md)).

> **Cosa copre**: tutto il flusso delle mappe, passo per passo. Quale delle
> tre modalità scegliere, come si scrive una mappa da zero, come si importa
> un dungeon già fatto, come si ottengono SVG stampabili, PNG ad alta
> risoluzione e file **importabili in Foundry/Roll20 con muri e luci già
> pronti**, e cosa fare quando la CI diventa rossa.
>
> **Regola d'oro del repo**: la **griglia markdown è il master**, gli SVG in
> `rendered/` sono **artefatti generati** — non si modificano mai a mano
> (lo verifica `validate_maps.py` in CI). Le decisioni dietro la pipeline
> stanno in [ADR-0006](../../plans/adr/ADR-0006-annotazioni-mappa-overlay-professionale.md).

---

## 0. TL;DR — i comandi che userai davvero

```bash
# rendere (o ri-rendere) le mappe di un master markdown → SVG in rendered/
python3 scripts/dm.py maps render "<percorso>/<MASTER>.md"

# controllare che tutti gli SVG del repo siano in sync coi master
python3 scripts/dm.py maps validate

# le stesse mappe nello stile delle piante delle città → rendered-pianta/ (RIFERIMENTO-MAPPE §5.4)
python3 scripts/dm.py maps pianta "<percorso>/<MASTER>.md"

# PNG ad alta risoluzione (stampa / import manuale in un VTT)
python3 scripts/export_map_png.py "<percorso>/rendered/<mappa>.svg" --scale 3

# file per Foundry/Roll20 con muri, porte e luci già dentro
python3 scripts/export_uvtt.py "<percorso>/<MASTER>.md" --ppg 140
```

---

## 1. Quale modalità ti serve?

| Ti serve… | Modalità | Sorgente | Strumento |
|---|---|---|---|
| Una **griglia giocabile** (dungeon, interni, agguato) | **1 — Tattica standard** | griglia emoji scritta a mano, o dungeon importato | `render_map_svg.py`, `import_watabou.py` |
| Un'**immagine d'atmosfera** (handout, splash, copertina) | **2 — Cinematografica** | prompt testuale | ComfyUI locale / generatore esterno |
| Una griglia con **strutture ed eserciti a coordinate precise** (assedi, accampamenti) | **3 — JSON rigido** | contratto JSON validato | `compile_map_json.py` → `render_map_svg.py` |

**Regola pratica**: se la mappa ha meno di ~30 elementi e la disegni tu,
**modalità 1**. Se le posizioni le decide un LLM o ci sono eserciti/strutture
numerose, **modalità 3** (l'LLM non deve MAI disegnare ASCII a mano: dopo
poche righe sbaglia di un quadretto e la griglia si disallinea). Se non
serve giocarci sopra ma guardarla, **modalità 2**.

---

## 2. Modalità 1 — la mappa tattica standard

### 2.1 Dove va il file

La mappa vive **dentro il master markdown dell'arco** (o in un file mappe
dedicato), in un blocco di codice. Gli SVG generati finiscono in una
cartella `rendered/` **accanto** al master:

```
09_Continuazione .../
├── Arco-Post-Hammerfist-P2D-PALIO-MAPPE.md      ← MASTER (lo modifichi tu)
└── rendered/
    └── Arco-…-MAPPE_map01_<slug>.svg            ← GENERATO (mai a mano)
```

### 2.2 Come si scrive una mappa

Parti dal template: **`campaign/templates/mappa-tattica-template.md`** (in
fondo ha un esempio già compilato, «Campo Drow 1»). Ogni mappa ha **quattro
blocchi**, e servono tutti:

| Blocco | Cosa ci va |
|---|---|
| **Griglia** | il blocco di codice con le righe numerate e le celle emoji |
| **🌍 AMBIENTE** | cosa impone il terreno — **regole**, non prosa (copertura, terreno difficile, CD) |
| **⚔️ TATTICHE** | come si comportano i nemici, round per round, con le coordinate |
| **🔄 EVOLUZIONE** | come cambia la mappa — **stati**, non un copione (crolli, rinforzi, allagamenti) |

Formato della griglia: ogni riga comincia con il **numero di riga a due
cifre**, poi le celle emoji (con o senza spazi). Le colonne si contano con
le lettere. Scala fissa: **1,5 m per quadretto**.

```
COL →  A  B  C  D  E  F
01    🏰 🏰 🏰 🏰 🏰 🏰
02    🏰 ⬜ ⬜ 🚪 ⬜ 🏰
03    🏰 ⬜ 🟪 ⬜ ⬜ 🏰
```

### 2.3 La legenda universale (usa SOLO questi simboli)

Il renderer e l'export UVTT riconoscono i simboli **della legenda del repo**:
un simbolo fuori legenda viene disegnato male o ignorato.

| Terreno | | Unità | | Oggetti/pericoli | |
|---|---|---|---|---|---|
| 🏰 | muro / roccia solida | 🔵 | PG / alleati | 🪨 | rocce (copertura +4 CA) |
| ⬜ | pavimento lavorato | 🔴 | nemico standard | 🔥 | fuoco (1d6/round) |
| ⬛ | edificio (muratura piena) | ⚫ | boss / comandante | 💥 | esplosione |
| ⛺ | tenda (blocca la vista, si abbatte) | 🔳 | dais / pedana (**non** è muro) | 🧱 | muretto (+4 CA) |
| 🟪 | pilastro / mithral | 🟡 | incantatore nemico | 💀 | fossa / trappola |
| 🟩 | pianura | 🟢 | evocazione / bestia | 🕳 | voragine |
| 🟫 | terra battuta | 🟣 | creatura speciale | 🚪 | porta |
| 🌲 | foresta densa | | | 🏮 🕯 | luci (diventano luci nel VTT) |
| 🟦 🌊 | acqua profonda / corrente | | | ⛰ | montagne / creste |

Lista completa: `skills/rumblingstone-mapmaking/references/legenda-universale.md`.

### 2.4 Renderizzare

```bash
python3 scripts/dm.py maps render "07_il Portale Della Forgia Eterna/Mappe/ARC07-MAPPE-DEFINITIVO.md"

# opzioni utili dello script diretto:
python3 scripts/render_map_svg.py <master.md> --list        # elenca le mappe trovate
python3 scripts/render_map_svg.py <master.md> --map 2       # rende solo la 2ª
python3 scripts/render_map_svg.py <master.md> -o <cartella> # output altrove
```

Il renderer produce lo stile «pergamena»: terreni organici, ombre e
occlusione, libreria di props vettoriali originali, token stile VTT, griglia
1,5 m con coordinate, barra di scala, **bussola** e legenda.

### 2.5 Modificare una mappa esistente

1. modifica **la griglia nel master markdown** (mai l'SVG);
2. rilancia `dm.py maps render <master.md>`;
3. `git add` **sia** il master **sia** l'SVG rigenerato;
4. `python3 scripts/dm.py maps validate` prima del commit.

### 2.6 Importare un dungeon già fatto (Watabou)

```bash
# 1) genera su https://watabou.github.io/dungeon.html   2) esporta in JSON
python3 scripts/import_watabou.py dungeon.json -o "<arco>/NUOVA-MAPPA.md"
# 3) compila i blocchi Ambiente / Tattiche / Evoluzione (template)
python3 scripts/dm.py maps render "<arco>/NUOVA-MAPPA.md"
```

Conversione automatica: stanze/corridoi → ⬜, muri esterni → 🏰, porte → 🚪,
colonne → 🟪, acqua → 🟦, note numerate → ⭐ (elencate sotto la griglia).

### 2.7 Accendere i segni che dicono chi è chi

Una mappa tattica nasce senza i segni di [ADR-0201](../../plans/adr/ADR-0201-i-simboli-delle-mappe-dicono-chi-quanto-grande-e-da-che-parte.md).
Si accendono mappa per mappa; prima di farlo su un master, il DM vede il prima
e il dopo.

1. Aggiungi nel blocco della griglia la riga `@stile simboli`.
2. Scrivi `@north` se il nord non è in alto: con `@north E` il nord è a destra.
   Il renderer disegna nel margine la rosa dei venti e le scritte «NORD» e
   «SUD», senza coprire le caselle.
3. Aggiungi le direttive che servono (taglie, scale, porte, volo): l'elenco è in
   [RIFERIMENTO-MAPPE §5.8](../reference/RIFERIMENTO-MAPPE.md#58-le-direttive-dello-stile-simboli).
4. Rigenera e controlla: `render_map_svg.py <master.md>`, poi `validate_maps.py`
   e `collaudo_mappe.py <master.md>`.

Se la mappa è lunga, dividila in tavole. Scrivi una riga `@tavola` per tavola,
con il nome, le righe della griglia e un titolo breve:

```text
@stile simboli
@north E
@tavola Nord ; 1-102 ; campo avanzato
```

```bash
python3 scripts/render_map_svg.py "<arco>/<MASTER>.md" --tavole
```

Escono in `<cartella del master>/tavole/` (o dove dice `-o`) una SVG per tavola
e `…_legenda.svg`. Ogni tavola ha coordinate, scala, rosa dei venti, NORD e SUD.
`validate_maps.py` non controlla questi file: rigenerali a mano quando cambia la
griglia. Il taglio delle tavole in fogli A4 non è fra le opzioni del renderer.

In stampa (tema pianta) una legenda che non entra in una pagina va su più fogli,
`…_legenda.svg`, `…_legenda2.svg` e così via, e nessuna scritta scende sotto i
7 pt. Committali tutti: `validate_maps.py` e `validate_booklets.py` li chiedono.

### 2.8 Scrivere le quote sulla mappa

`@quota` e `@dislivello` bastano per una mappa a un livello solo: il disegno li
mostra in un angolo. Se la mappa ha più altezze, metti una riga `@cartellino`
per ciascuna, sulla casella a cui si riferisce (nel JSON, il campo
`cartellini`):

```text
@cartellino P13 ; altare di Moradin | +3 m
```

Vale anche senza `@stile simboli`. Le regole stanno nello
[standard di qualità delle mappe](../../skills/rumblingstone-mapmaking/references/standard-qualita-mappe.md).

---

## 3. Modalità 3 — strutture ed eserciti (contratto JSON)

Serve quando le posizioni sono tante o le decide un LLM. **L'LLM emette solo
JSON**; a dipingere la griglia ci pensa lo script, in modo deterministico.

> **Regola dal 2026-11-09 ([ADR-0117](../../plans/adr/ADR-0117-ogni-mappa-ha-il-suo-contratto-json.md)):
> ogni griglia di campagna ha il suo contratto JSON**, anche quando è nata a
> mano. Ricompilato, il JSON deve ridare la griglia del master identica cella
> per cella; lo controlla `scripts/tests/test_contratti_mappe.py`, che lancia
> anche `render_map_svg.py --strict` (le dimensioni dell'intestazione devono
> essere quelle disegnate). Se ritocchi una griglia, ritocca il JSON e
> rigenera; se aggiungi una mappa, parti dal JSON. Restano fuori solo le
> cartelle `_ARCHIVIO/`.
>
> Un simbolo che non è nella legenda universale va in `simboli_locali`
> (`{"🪨": "macerie del crollo"}`): il compilatore lo scrive nella riga
> `LEGENDA` della griglia.

```bash
# 1) scrivi/genera lo spec JSON secondo scripts/schemas/tactical_map.schema.json
# 2) valida senza scrivere nulla
python3 scripts/compile_map_json.py spec.json --validate-only
# 3) compila nel master markdown a griglia emoji
python3 scripts/compile_map_json.py spec.json -o "<arco>/NUOVA-MAPPA.md"
# 4) rendi
python3 scripts/dm.py maps render "<arco>/NUOVA-MAPPA.md"
```

Se il JSON è invalido lo script **lo rifiuta con errori precisi**: si corregge
e si riemette (l'LLM non tocca mai le coordinate sul disegno).

**Esempi funzionanti da copiare** — `scripts/examples/`:
`campo-drow-1.json` (+ il `.md` risultante), `hammerfist-L2-assedio.json`,
`esempio-accampamento-mano-rossa.json`, `esempio-misure-in-metri.json`.

**Authoring in metri**: puoi dichiarare le dimensioni in metri invece che in
quadretti — evita il drift dimensionale (una tenda «6×4 m» resta 6×4 m).

**Overlay professionale** (direttive dentro il blocco griglia, ADR-0006):

| Direttiva | Effetto sul render |
|---|---|
| `@north` | bussola (disegnata sempre) |
| `@path` | rotta di movimento tratteggiata |
| `@mark` | roster numerato sui token |
| `@zone` | zone etichettate + legenda «INDICAZIONI»; una quarta parte facoltativa, `@zone A1-B2 ; Telo est ; C1`, è la chiave d'area che il testo usa nei titoli e che la stampa scrive al posto della lettera (ADR-0122, S2) |

### 3.1 Migrare una vecchia mappa «ultra-clear»

I master ultra-clear mescolano la figura disegnata a mano e le tabelle di
coordinate: quando divergono, **la figura mente**. Lo strumento rende la
divergenza esplicita:

```bash
python3 scripts/import_ultraclear.py "<master-ultra-clear>.md" \
    -o bozza-spec.json --conflicts report-conflitti.md
```

Produce una bozza di spec JSON **e** l'elenco dei conflitti con severità e
suggerimento: risolvi solo i punti segnalati, poi procedi come al §3.

Per una griglia che deve restare identica (una mappa già giocata o stampata)
usa `--map N` per sceglierla nel file, poi controlla l'identità:

```bash
python3 scripts/import_ultraclear.py "<master>.md" --map 2 -o "<arco>/Mappe/contratti-json/NOME.json"
python3 -m pytest -q scripts/tests/test_contratti_mappe.py
```

L'importer scompone le formazioni non rettangolari (una scacchiera di nani,
un fronte a cuneo) in rettangoli pieni, e porta in `simboli_locali` i simboli
spiegati nella legenda del master. Un simbolo che il master non spiega è un
ERROR (R3): va spiegato nel master prima di migrare.

---

## 4. Modalità 2 — immagini cinematografiche (handout, splash)

Non è una griglia: è un'illustrazione d'atmosfera.

> 📘 **Guida dedicata**: [`GUIDA-IMMAGINI.md`](GUIDA-IMMAGINI.md) — quale
> generatore usare, come si scrive un prompt, coerenza d'arco, troubleshooting.
>
> 🎨 **I prompt di un intero arco in un comando** (ADR-0015):
> `python3 scripts/dm.py prompts "<cartella dell'arco>"` estrae tutte le scene
> con read-aloud e prepara una **scheda-prompt per scena** in
> `<arco>/Immagini/PROMPT-IMMAGINI-*.md` (i prompt li scrivi tu o l'agente).
> Esemplare compilato: `07_il Portale Della Forgia Eterna/Immagini/PROMPT-IMMAGINI-07ILP.md`.

Due vie per generarle:

- **Generatore esterno** (Nano Banana, ChatGPT…): componi il prompt col
  vocabolario di `skills/rumblingstone-mapmaking/references/stile-illustrazione-handout.md`;
- **ComfyUI in locale** (GPU): `scripts/comfyui-local/` + la reference
  `hero-map-comfyui.md`. Può anche prendere il **PNG di una mappa renderizzata**
  come base strutturale e restituirne una versione «dipinta».

> ⚖️ **Confine IP (ADR-0005)**: si descrivono le **convenzioni** di stile
> (posa, luce, palette, tecnica), **mai** nomi di artisti viventi, «in the
> style of X», né immagini altrui usate come style reference.

### 4.1 Far combaciare l'illustrazione con la pianta — Blender come geometria

C'è un divario che nessun prompt colma. In un modulo pubblicato **la tavola
della locanda e la pianta della locanda sono la stessa stanza**; qui erano due
cose scollegate, perché la pianta nasce da un contratto JSON e l'illustrazione da
una descrizione, e nessuno garantiva che la curva nord fosse a nord.

```bash
python3 scripts/render_map_blender.py mappa.json --piano-solo   # la geometria, senza Blender
python3 scripts/render_map_blender.py mappa.json                # veduta ortografica
python3 scripts/render_map_blender.py mappa.json --profondita   # ← il pezzo che conta
```

`render_map_blender.py` risolve la geometria con **lo stesso `paint()`** che
alimenta l'SVG — quindi il 3D non può divergere dalla pianta —, fonde le celle
uguali in solidi, e la fa rendere a Blender (GPL) in ortografica.

Il secondo uso vale più del primo: **`--profondita`** produce il passo di
profondità, che si dà a **ControlNet depth** in ComfyUI. L'illustrazione generata
eredita la pianta reale invece di inventarsela.

Tre cose da sapere prima di usarlo:

- **Blender qui non disegna**: per un ritratto un generatore fa meglio e costa
  meno. Serve alla geometria, che è l'unica cosa che un generatore non sa fare;
- **il livello tattico resta fuori**: unità e insidie non sono geometria, sono
  note del DM — la stessa ragione per cui esiste la mappa in versione giocatore.
  Le insidie si tengono con `--con-insidie`;
- **le texture sono opzionali e CC0**: convenzione e fonte in
  [`scripts/blender/texture/README.md`](../../scripts/blender/texture/README.md).
  Senza, il render esce coi colori piatti dell'SVG.

Se `blender` non è installato, il tool dice come si installa, **lascia scritto il
piano di scena** ed esce pulito: quando lo installi, il render riparte da lì.

---

## 5. Consegna: SVG, PNG, UVTT

→ Ora in [RIFERIMENTO-MAPPE §5](../reference/RIFERIMENTO-MAPPE.md#5-consegna-svg-png-uvtt), che è un riferimento.

---

## 6. La regola d'oro (e perché la CI ti ferma)

`validate_maps.py` (in CI a ogni PR) verifica tre cose:

1. **ben formati**: ogni SVG in `rendered/` è XML valido;
2. **provenienza**: ogni SVG ha il suo master `.md` accanto (niente orfani);
3. **in sync**: ri-renderizzando il master si riottengono **gli stessi byte**.

Se hai modificato la griglia e non hai rigenerato, o hai toccato l'SVG a
mano, la CI diventa rossa. Rimedio: `dm.py maps render <master>` + commit.

---

## 7. Se qualcosa non funziona

| Sintomo | Causa e rimedio |
|---|---|
| `validate_maps` dice **out of sync** | master modificato senza rigenerare → `dm.py maps render <master>` e committa l'SVG |
| `validate_maps` dice **orphan** | c'è un SVG senza master (master rinominato/cancellato) → rinomina o elimina l'SVG |
| `validate_maps` dice **missing** | il master produce una mappa senza SVG committato → rigenera e committa |
| La griglia «slitta» di un quadretto | righe con numero di celle diverso → conta le celle; se la mappa è complessa passa alla **modalità 3** (JSON) |
| Un simbolo non viene disegnato | è fuori legenda → usa quelli del §2.3 |
| Nel VTT mancano i muri | quelle celle non sono simboli-muro riconosciuti (🏰 ⬛ ⛺ ⛰ 🟪 🗼 🏛 🗿) → correggi la griglia e riesporta |
| `export_map_png` non parte | serve **uno** fra Inkscape (`dnf`/`apt install inkscape`) e Chromium headless → vedi [GUIDA-BOOKLET-E-PDF §2](GUIDA-BOOKLET-E-PDF.md#2-prerequisiti), o passa `--inkscape`/`--browser` |
| Il PNG ha etichette storte o tratteggi sbagliati | è il browser che impagina l'SVG come pagina web → `--renderer inkscape` (rasterizzatore SVG vero) |
| Mappa enorme illeggibile in stampa | `--scale 2/3/4` sul PNG, oppure spezza la mappa in due scene |

---

## 8. Checklist prima di committare una mappa

- [ ] La griglia usa **solo** simboli della legenda universale
- [ ] Ci sono tutti e quattro i blocchi (Griglia, Ambiente, Tattiche, Evoluzione)
- [ ] `python3 scripts/dm.py maps render <master>` eseguito **dopo** l'ultima modifica
- [ ] `python3 scripts/dm.py maps validate` verde
- [ ] Se ha `@stile simboli`: il DM ha visto il prima e il dopo, e nord, taglie
      e scale sono dichiarati
- [ ] Se la legenda da stampa sta su più fogli: committati tutti
- [ ] Committati **master + SVG**; PNG/UVTT **non** committati
- [ ] Se è una mappa nuova d'arco: citata dal master del modulo

---

## 9. Dove sta il resto

| Cosa | Dove |
|---|---|
| Legenda universale completa | `skills/rumblingstone-mapmaking/references/legenda-universale.md` |
| Le 3 modalità in dettaglio + system prompt per LLM | `…/references/tre-modalita-mappe.md` |
| Contratto JSON (schema) | `scripts/schemas/tactical_map.schema.json` |
| Hero map con ComfyUI | `…/references/hero-map-comfyui.md` + `scripts/comfyui-local/README.md` |
| Import ultra-clear in dettaglio | `…/references/import-ultraclear.md` |
| Parametri esatti di ogni script | [`scripts/README-automation.md`](../../scripts/README-automation.md) · [`docs/tools/README.md`](../tools/README.md) |
