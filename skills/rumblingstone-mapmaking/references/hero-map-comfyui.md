# Hero map — passata pittorica locale (OPZIONALE)

<!-- indice: generato da scripts/indice_references.py, non scriverlo a mano -->
**In questo file**

- Perché funziona (e perché è legalmente pulito)
- Setup (una tantum, sulla propria macchina)
- Flusso per una hero map
- Flusso collaudato su Kaggle: pianta, pittura, strati (R-288, ADR-0186)
- Cosa NON fare
- Finché ComfyUI non è collaudato: la hero map con Canva AI
<!-- /indice -->

> Questa è l'unica parte della pipeline che richiede installazione locale
> (PC con GPU NVIDIA, ~8 GB+ VRAM). Va usata SOLO per le 2-3 mappe chiave
> ("hero maps": battaglia finale, boss fight) e SOLO se il risultato è
> oggettivamente migliore del render pergamena — giudicare a occhio, non
> per principio. Il master resta la griglia emoji; l'SVG deterministico
> resta l'artefatto canonico in CI.

## Perché funziona (e perché è legalmente pulito)

Il render pergamena del repo fornisce la **struttura completa** (layout,
muri, griglia, zone colore). Con **img2img + ControlNet** il modello ridipinge
le superfici in stile "hand-painted battle map" MA è vincolato alla geometria
dell'input: le stanze restano dove sono, la mappa resta giocabile alle stesse
coordinate. L'immagine di partenza è nostra al 100% (niente asset terzi in
input), i pesi SDXL/Flux sono aperti → nessun problema di licenza per uso
non commerciale.

## Setup (una tantum, sulla propria macchina)

1. **ComfyUI** (gratuito, open source): https://github.com/comfyanonymous/ComfyUI
2. Un checkpoint aperto (SDXL o Flux-dev) + i nodi **ControlNet** con modello
   lineart/canny per SDXL.
3. **Server MCP** per pilotarlo da Claude (scegline uno):
   - https://github.com/artokun/comfyui-mcp (completo, plugin Claude Code)
   - https://github.com/miller-joe/comfyui-mcp (essenziale: img2img,
     ControlNet, upscale)
4. Registra il server in Claude Code: `claude mcp add comfyui -- npx …`
   (vedi il README del server scelto).

## Flusso per una hero map

1. Esporta l'input ad alta risoluzione dal render deterministico:
   `python3 scripts/export_map_png.py rendered/<mappa>.svg --scale 2`
2. In ComfyUI (via MCP o GUI): **img2img** con il PNG come input,
   **ControlNet lineart/canny** sulla stessa immagine (strength 0.7-0.9),
   denoise 0.45-0.6.
3. Prompt di partenza (calibrare a occhio):
   - *positive*: `hand-painted fantasy battle map, top-down orthographic,
     parchment tones, painterly texture, soft global lighting, subtle grid,
     professional TTRPG cartography, muted palette, crisp ink outlines`
   - *negative*: `photo, 3d render, isometric, perspective, text, watermark,
     blurry, characters, miniatures`
4. Upscale 2x (model-based) se serve per la stampa.
5. Salva in `rendered/hero/<slug>.png` — directory **fuori** da
   `validate_maps.py` (output non deterministico, non è il canone).
6. La griglia non si ricava dalla pittura: si ridisegna dal master sopra il PNG dipinto (flusso Kaggle qui sotto, ADR-0186).

## Flusso collaudato su Kaggle: pianta, pittura, strati (R-288, ADR-0186)

Provato il 18/12 sulla Stanza della Corona (ARC07, mappa 4). Un solo kernel Kaggle, niente ComfyUI locale. Parametri, semi e sha256 in
`plans/esperimenti/pipeline-ibride-layout-mappe-2026-12-18/PARAMETRI-P4.json`, script in quella cartella, misure in `RICERCA.md` §11-13.

Dal 21/12 lo standard si rifà con `python3 scripts/dm.py mappa-dipinta` (azioni `piano`, `prepara`, `pittura`, `cpu`, `misure`), che legge i parametri da `PARAMETRI-P4.json`, chiave `standard_mappe_dipinte.eseguibile`. Il passo per passo, con i comandi e i parametri, sta in [`GUIDA-MAPPA-DIPINTA`](../../../docs/how-to/GUIDA-MAPPA-DIPINTA.md). La pittura su Kaggle resta manuale: `pittura` stampa il comando e spinge solo con `--lancia`, a quattro ore dall'ultima richiesta di qualunque kernel del progetto.

1. **JSON**: la mappa del master a griglia (10×13 caselle da 1,5 m) è l'unica verità per muri, porte e UVTT.
2. **Pianta in bianco e nero**: `render_map_svg.py --map 4 --tema pianta` e `export_map_png.py --scale 2`; `prepara_p4.py` ritaglia la scacchiera, la porta a 768×992 e ne ricava il Canny (100/200), con la rosa dei venti del render azzerata.
3. **Pittura su Kaggle**: `kaggle/v2-768/rs-r288-p4.py` (o `v3-1024` per più dettaglio). SDXL base e ControlNet canny dai modelli Kaggle, sha256 confrontati con gli originali Hugging Face (il kernel si ferma se non coincidono), 30 passi, CFG 7, UniPC, scala ControlNet 0,8 o 1,0, semi 0-3. Tre cose che hanno fatto perdere tempo: i pesi stanno in `/kaggle/input/models/<autore>/<slug>/<framework>/<variazione>/<versione>`; da Kaggle Hugging Face non scarica; il caricamento dei 63 GB di SDXL costa circa 6 minuti. Una richiesta ogni 4 ore: un kernel per lotto di mappe.
4. **Strati dal master**: `strati_da_mappa.py DIPINTA.png MASTER.md USCITA.png [marcata|ciano|ap] [muri|muri:ALFA]` disegna griglia, contorno dei muri, coordinate, chiavi d'area, scala e bussola sopra la pittura. La griglia viene dal numero di caselle, mai dalla pittura. Stile predefinito `marcata` chiara (scelta di Jfs del 18/12, confermata il 19/12 contro il ciano: più facile al tavolo); `ciano` resta come opzione; `ap` (3 px scuro neutro, opacità 0,13, misurato su Red Hand of Doom) resta come opzione per somigliare agli AP.
5. **Misura**: `misura_mappa_ap.py` e `misura_griglia_ap.py` sulla pittura sola e sulla pittura con strati, contro cinque mappe degli AP; la pittura e gli strati si tengono separati perché gli strati gonfiano contrasto e densità dei bordi.
5 bis. **Standard (Jfs, 21/12), da `dm.py mappa-dipinta`**: pittura `v5-1024` (prompt entro i 77 token CLIP, ControlNet 0,6, seme 0) per i dettagli e `v3-1024` per colore e muri; poi, sulla CPU e dichiarati come post-elaborazione e non come pittura: `trasferisci_colore.py` (luminosità della v5, colore della v3 sfocato di 6 px), `composita_muri.py` (celle muro del JSON dalla v3), `post_contrasto_locale.py … forte` (CLAHE più nitidezza) e gli strati `marcata` con `--json`. Scarto dichiarato contro gli AP: RMS 0,250 (AP 0,17-0,22), bordi 0,257 (0,08-0,15), separazione 0,204 (0,21-0,25). Il comando fa i passi CPU con gli stessi byte degli script (`cpu`: `trasferisci_colore`, `composita_muri`, `post_contrasto_locale`, strati) e le misure (`misure`); i numeri sono in `PARAMETRI-P4.json`, chiave `standard_mappe_dipinte.eseguibile`. Le misure dichiarate valgono per l'immagine con gli strati ritagliata alla scacchiera, non per `3-contrasto.png`. Lo standard del 19/12 (v3 con filtro forte) resta in `PARAMETRI-P4.json` come precedente; varianti provate, con misure, in `RICERCA.md` §17-21.
6. **Voto**: alla cieca di Jfs, che decide quando una mappa dipinta entra. Una mappa dipinta non entra nel repo finché non passa il gate di `rumblingstone-edizione` (licenze SDXL RAIL++-M e ControlNet openrail++).

Limiti: una sola mappa provata; il gate dei bordi è fallito, quello sulla posizione degli oggetti (`gate_oggetti.py`, con controllo negativo) passa ma vede solo che nella casella c'è qualcosa; muri sottili, scale e più piani non sono provati. Le chiavi d'area si leggono dal contratto con `chiavi_da_json.py` e `strati_da_mappa.py … --json`. Gate d'uscita: `GATE-USCITA-LICENZE.md`; il prompt non nomina editori (la v2 e la v3 dicevano «Paizo adventure path style»).

## Cosa NON fare

- Niente txt2img puro: senza ControlNet il layout non corrisponde al master.
- Mai usare asset/immagini di terzi (Forgotten Adventures, 2MTT, mappe Paizo)
  come input o "style reference" diretto: l'output sarebbe un derivato.
- Non committare PNG hero al posto degli SVG: sono un livello di
  presentazione, non il master.

## Finché ComfyUI non è collaudato: la hero map con Canva AI

Decisione del DM del 2026-09-25, dopo le immagini di ARC-07 (#172). La passata
qui sopra non è ancora stata provata su una macchina vera; fino a quel giorno
una hero map si può chiedere a Canva AI, con confini più stretti, perché un
servizio non ha ControlNet e la geometria non è vincolata a niente.

**Cosa fa Canva AI, e cosa no.**

| | Chi la fa |
|---|---|
| la hero map dipinta, da mostrare ai giocatori | Canva AI |
| la verità tattica: dove sono muri, porte, stanze, accessi | il master a griglia, il suo JSON, l'SVG, `validate_maps`, l'UVTT. Nessun'altra fonte |
| la griglia | **nessun generatore AI**. Se al tavolo serve, si sovrappone quella dell'SVG (passo 6 del flusso qui sopra) |

**Il prompt si scrive dal JSON della mappa**, non dal ricordo della scena. Per
una mappa di Modalità 3 è il file dello schema `tactical_map`; per un master a
griglia è l'export UVTT (`export_uvtt.py`), che ha muri e porte. Dal JSON si
prendono, in quest'ordine:

1. il rapporto larghezza/altezza (`map_size`), che diventa il formato
   dell'immagine: una mappa 40 × 24 non si chiede quadrata;
2. il terreno di base e le regioni, in parole, per terzi dell'immagine con il
   nord in alto («il terzo di sinistra è palude»);
3. le strutture, le stanze e **ogni porta e ogni accesso**, con la loro
   posizione nello stesso modo;
4. la resa: `hand-painted fantasy battle map, top-down orthographic`, la
   tavolozza della bibbia visiva dell'arco, e in coda i negativi che il
   servizio non ha come campo: `no grid, no text, no letters, no characters,
   no miniatures, no perspective`.

Oggi nessuno script scrive questo prompt: si compone a mano seguendo i quattro
punti, e il JSON va citato accanto al prompt nel file dei prompt dell'arco.

**Il gate, prima di tenerla.** Si esporta l'SVG in PNG
(`export_map_png.py`), si mettono le due immagini una sull'altra allo stesso
rapporto, e si confrontano porte, stanze e accessi uno per uno. **Una hero map
che sposta una porta, una stanza o un accesso rispetto all'SVG si butta**, anche
se è bella: i giocatori la guardano e poi muovono le miniature sulla griglia, e
se le due dicono cose diverse il tavolo discute la mappa invece di giocare. Il
motivo va in `SCARTI.txt` dell'arco, come per ogni immagine
(`rumblingstone-art-direction` §6 e §7-bis).

Il file esportato è il sorgente (ADR-0019 §2-bis: il servizio non espone il
seme), va in `rendered/hero/` come quelli di ComfyUI, fuori da `validate_maps`,
e ha la sua riga in `PROVENIENZA.txt`.
