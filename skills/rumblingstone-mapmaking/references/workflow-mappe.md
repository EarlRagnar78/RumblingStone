# Workflow mappe — dalla griglia al risultato professionale

<!-- indice: generato da scripts/indice_references.py, non scriverlo a mano -->
**In questo file**

- 1. Modificare una mappa esistente
- 2. Creare una mappa nuova
- 3. Qualità del render (cosa fa il renderer, cosa curare nel master)
- 3-bis. Lo stile dei simboli (opt-in, ADR-0201)
- 4. Export PNG ad alta risoluzione (stampa / VTT / hero map)
- 5. Scale superiori
- 6. Hero map (opzionale, macchina locale con GPU)
<!-- /indice -->

> Razionale e alternative valutate: `plans/RICERCA-GENERATORI-MAPPE-QUALITA-RHOD.md`.
> Sintesi operativa: `scripts/README-automation.md` § "Mappe di qualità professionale".

## 1. Modificare una mappa esistente

1. Apri il master (`*MAPPE*.md`, `*Ultra-Clear*.md`): la griglia è nel fenced
   code block, righe numerate `01`, `02`, … + emoji della legenda universale.
2. Modifica le celle (una emoji = un quadretto da 1,5 m).
3. Rigenera: `python3 scripts/render_map_svg.py <file.md>` → aggiorna
   `rendered/<stem>_mapNN_<slug>.svg`.
4. `python3 scripts/validate_maps.py` deve restare verde (SVG committati
   byte-identici al render del master).

## 2. Creare una mappa nuova

- **A mano**: copia `campaign/templates/mappa-tattica-template.md`, disegna la
  griglia, compila i 3 blocchi companion (Ambiente / Tattiche / Evoluzione).
- **Da layout professionale (dungeon)**: genera su
  https://watabou.github.io/dungeon.html → Export JSON →
  `python3 scripts/import_watabou.py dungeon.json -o <arco>/NOME.md` →
  adatta simboli/unità → companion → render.
  Mapping: roccia 🏰, pavimento ⬜, porte 🚪, colonne 🟪, acqua 🟦, note ⭐.

## 3. Qualità del render (cosa fa il renderer, cosa curare nel master)

Il renderer produce da solo: regioni terreno organiche (niente scalini),
occlusione ambientale sui muri, ombre portate, prop illustrati, griglia
leggibile (scura sui terreni chiari + chiara sui terreni scuri), legenda per
categorie, barra di scala. Per un output da manuale cura nel master:

- **Terreni pieni** per le aree (⬜🟩🏰…), non file di icone: le regioni
  contigue diventano forme organiche con bordi inchiostrati.
- **Varietà**: usa il corredo oggetti (🛏📦🛢⚰🪜🦴🍄🕯🌾⛺🔮🪑🧱…) per
  arredare stanze e accampamenti — mappe "vuote" non sembrano professionali.
- **Unità** solo dove servono al primo round: la mappa è uno stato iniziale,
  l'evoluzione sta nel blocco companion.

## 3-bis. Lo stile dei simboli (opt-in, ADR-0201)

La riga `@stile simboli` nel blocco della griglia accende i segni nuovi su quella
mappa. Senza, la mappa resta com'era. Prima di aggiungerla a un master, il DM
vede il prima e il dopo.

- **Casella 1,5 m.** Media 1 casella, Grande 4 (2×2), Enorme 9 (3×3), anche a
  3 m per quadretto. La taglia si legge dalla scheda e si scrive con
  `@taglia <casella> ; Grande|Enorme|Mastodontica|Colossale` (angolo nord-ovest).
- **Chi si vede come.** Pregenerati, Re Thorek e Madre Dagmar: cerchio dorato con
  due lettere, dal nome nel `@mark`. Cantatrici: nota. Orda: rombo rosso col
  segno del tipo (fiamma per gli arcani, simbolo sacro per i sacerdoti), dal
  richiamo o da `@ruolo`. Capi nominati: rombo nero col nome. In volo: `@volo`.
- **Quanti.** `@forze <area> ; N ruolo ; … ; nome`: «×N» conta creature. Se i numeri non sono decisi, `@forze <area> ; senza conto` lascia il solo nome.
- **Di che cosa è fatta una postazione.** `@composizione <area> ; <casella> ;
  titolo ; 20 veterani ; 10 balestriere ; …`: un cartiglio col filo fino ai
  segnalini; lì le targhette «×N» tacciono. `10 - di scorta` è una voce senza
  segno. `veterani` è il nano veterano, `veterano` l'hobgoblin. Il cartiglio
  sta nella casella data se è libera, se no nel posto libero più vicino: non
  copre pedine, disegni, muri, tettoie, pedane, scale né scritte. Vale anche in
  stampa (corpo della legenda); dove non entra intero vicino all'area resta di
  soli segni e numeri, e allora la legenda di stampa ripete una riga per segno
  («Cartiglio TITOLO: 6 capi») col segno accanto. La forma breve `@composizione <area> ; nome` fa solo
  tacere le «×N».
- **Soffio in pianta.** `@soffio` (la prima voce è la bocca) e `@tratto` si
  disegnano anche nel tema pianta, stampa compresa.
- **Tende, dirupi, carri.** `@tenda <area>` disegna il telo visto dall'alto e
  lascia in vista chi sta dentro; `@dirupo <area> ; N|S|E|O|NS|EO ; 40 m` dà il vuoto,
  il ciglio sul lato detto e la caduta; un 🛢 che una zona o un richiamo chiama
  «carro» si disegna da carro, un 🎯 «catapulta» da catapulta. Il collaudo
  boccia un `@path` che attraversa una tenda o un dirupo.
- **Reparti e ponti.** `@pedine 5` scrive in legenda che nei reparti una pedina
  vale cinque creature (Grandi e capi: una ciascuno), e `collaudo_mappe` boccia
  il reparto che non torna (`pedine/scala`). Una zona «ponte di pietra» con celle
  🌉 si disegna a lastre, senza tavole né catene.
- **Danni.** `@crepe <area>` segna il muro lesionato; un 🪵 che una zona chiama
  «ariete» si disegna da ariete.
- **Forme.** `@sale <c1[-c2]> ; N|S|E|O [; da ; a]`, `@porta <casella> ; lato`,
  `@torretta`, `@ponticello`, `@vuoto`, `@fascia <righe> ; quota ; nome`,
  `@livello`, `@soffio`, `@acido`, `@tratto`, `@veste <area> ; dati ; disegno`.
- **Congegni e scena sul terreno.** `@punta`, `@impronta`, `@partenza`,
  `@fossa`, `@tronco`, `@legati`, `@scritta`, `@fuori-scala`, `@fazioni`,
  `@nomi-interi` e `@nome <glifo> ; -`: la forma di ciascuna è nella tabella di
  `docs/reference/RIFERIMENTO-MAPPE.md` §5.8. Il tema pianta non disegna i pezzi
  sul terreno.
- **Due copie.** Se la scena ha un segreto, la mappa del DM porta «copia-del-dm»
  o «copia-DM» nel nome e quella dei giocatori sta in un file suo:
  `validate_booklets.py` boccia la copia del DM in un manifest dei giocatori.
- **Quote** senza «s.l.m.» nel disegno: al margine la quota del terreno, dentro
  le altezze dal terreno.
- **Controllo.** Con la direttiva `collaudo_mappe.py` avvisa anche
  `disegno/mancante` e `posa/coperta`.

- **Nord.** Rosa dei venti e «NORD»/«SUD» stanno nel margine, da soli, secondo
  `@north` (`E`: il nord è a destra). Niente da scrivere nel master.
- **Tavole.** `@tavola Nord ; 1-102 ; testo`, poi
  `python3 scripts/render_map_svg.py <file.md> --tavole -o <cartella>`: una SVG
  per tavola e la legenda a parte. Ogni tavola porta coordinate e scala
  «caselle da 1,5 m».

## 4. Export PNG ad alta risoluzione (stampa / VTT / hero map)

```bash
python3 scripts/export_map_png.py rendered/<mappa>.svg           # 2x (default)
python3 scripts/export_map_png.py rendered/<mappa>.svg --scale 3 # stampa A3
```

Richiede un Chromium/Chrome installato (auto-rilevato). Il PNG è un artefatto
locale: NON si committa (solo gli SVG deterministici stanno nel repo).

## 5. Scale superiori

- **Regionale** (Dalelands/Cannath Vale): Azgaar Fantasy Map Generator
  (https://azgaar.github.io/Fantasy-Map-Generator/, MIT) — committare il
  `.map` come master + export SVG/PNG in `rendered/`.
- **Città** (Rethmar, Palio): Medieval Fantasy City Generator
  (https://watabou.github.io/city-generator/) — committare l'export SVG e
  annotare il seed dell'URL per rigenerare.

## 6. Hero map (opzionale, macchina locale con GPU)

Per le 2-3 mappe chiave si può aggiungere la passata pittorica ComfyUI +
ControlNet: vedi `hero-map-comfyui.md`. Regola: l'output AI va in
`rendered/hero/` (fuori dalla validazione CI) e il master resta la griglia.
