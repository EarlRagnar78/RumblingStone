# Guida: rifare la mappa dipinta con `dm.py mappa-dipinta`

> Forma: **guida pratica** ([Diátaxis](../../plans/adr/ADR-0123-la-documentazione-segue-diataxis.md)).

Dalla pianta in bianco e nero di una mappa a griglia alla mappa dipinta con griglia, contorno dei muri, coordinate, chiavi d'area, scala e bussola: i passi, i parametri e i comandi per rifarla. Lo standard è quello che Jfs ha scelto a vista il 21/12 alle 06:26 UTC («mi piace il pannello a destra»). La decisione sta in [ADR-0186](../../plans/adr/ADR-0186-la-mappa-si-dipinge-dalla-pianta-e-la-griglia-si-disegna-dal-json.md), le prove e le misure in `plans/esperimenti/pipeline-ibride-layout-mappe-2026-12-18/RICERCA.md` §11-21.

Tutti i numeri stanno in `PARAMETRI-P4.json` (stessa cartella), chiave `standard_mappe_dipinte`, sotto-chiave `eseguibile`. Lo script non ne ha di suoi: se ne cambi uno cambia la pipeline, e il motivo va scritto accanto.

Prima di dipingere una mappa nuova si sceglie la sua base approvata: registro, procedura e prove stanno in [GUIDA-IMMAGINI §9](GUIDA-IMMAGINI.md#9-la-base-approvata-da-dove-parte-ogni-immagine-e-ogni-mappa).

## Prima di cominciare

- Librerie dei passi sulla CPU: `pip install -r requirements-dev.txt` (OpenCV `opencv-python-headless` 5.1.0.95, numpy, Pillow, scikit-image). OpenCV è in canale testing ([ADR-0099](../../plans/adr/ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md)). Senza, `piano` e `pittura` girano; `prepara`, `cpu` e `misure` escono con codice 3 e dicono cosa installare.
- Il CLI `kaggle`, con le credenziali dell'account che possiede i kernel.
- Un contratto JSON della mappa. Quello provato è `07_il Portale Della Forgia Eterna/Mappe/contratti-json/ARC07-STANZA-DELLA-CORONA.json` (mappa 4 di `ARC07-MAPPE-DEFINITIVO.md`, 10 colonne per 13 righe da 1,5 m).
- Una cartella di lavoro **fuori dal repo**. Le immagini dipinte non entrano nel repo (vedi «Cosa il comando non fa»); le pagine degli AP stanno solo in `/mnt/project-files/`.

```bash
python3 scripts/dm.py mappa-dipinta piano      # i passi, i parametri e i limiti, dai parametri veri
python3 scripts/dm.py mappa-dipinta            # l'elenco delle azioni
```

## 1. Prepara: pianta e Canny

La pianta è il render deterministico del contratto, in bianco e nero. Poi `prepara` la ritaglia e ne ricava i bordi per il ControlNet.

```bash
python3 scripts/render_map_svg.py "07_il Portale Della Forgia Eterna/Mappe/ARC07-MAPPE-DEFINITIVO.md" --map 4 --tema pianta -o /tmp/pianta
python3 scripts/export_map_png.py /tmp/pianta/ARC07-MAPPE-DEFINITIVO_map04_*.svg --scale 2 -o /tmp/pianta/pianta.png
python3 scripts/dm.py mappa-dipinta prepara --pianta /tmp/pianta/pianta.png --uscita /tmp/mappa-dipinta
```

| Parametro | Valore |
|---|---|
| Ritaglio della scacchiera sul PNG a scala 2 | 476, 160, 1044, 895 px |
| Dimensione dopo il ritaglio (Lanczos) | 1024 × 1328 px |
| Canny | soglie 100 e 200, su luminanza sfocata con gaussiana 3×3 |
| Rosa dei venti | azzerata (riquadro 28, 142, 636, 760 misurato a 768 px di larghezza, scalato a 1024) |

Il ritaglio vale per la Stanza della Corona. Per un'altra mappa le coordinate del ritaglio vanno trovate di nuovo e messe nei parametri.

Il Canny sta già scritto dentro i due kernel (costante `CANNY`, un PNG in base64). `prepara` rifà il Canny dalla pianta e dice se coincide con quello dei kernel: se è diverso, la pittura partirebbe da un'altra pianta e il comando esce con 1.

## 2. Pittura su Kaggle

Questo passo non gira da solo. Il comando stampa quello che serve e spinge solo se glielo chiedi.

```bash
python3 scripts/dm.py mappa-dipinta pittura                  # i comandi dei due kernel e la regola delle 4 ore
python3 scripts/dm.py mappa-dipinta pittura --kernel v5      # idem per uno solo
python3 scripts/dm.py mappa-dipinta pittura --kernel v5 --lancia
```

**La regola delle 4 ore.** Jfs ha fissato una richiesta Kaggle ogni 4 ore per tutto il progetto, non per kernel. Il comando legge l'ultimo `lancio` di qualunque kernel da `/mnt/project-files/consumi/kaggle-attesa.jsonl` (il registro di `scripts/kaggle_attesa.py`) e con `--lancia` rifiuta di spingere prima. Senza `--lancia` non spinge mai. Se il push riesce registra il lancio; se fallisce non registra niente. Non aspetta il kernel e non scarica l'uscita.

I due kernel vanno spinti a quattro ore uno dall'altro. Hanno lo stesso identificativo (`gianfrancosamuele/rs-r288-p4`) e scrivono lo stesso nome di file, quindi dopo ogni scarico l'uscita va messa in una cartella sua (`v5/`, `v3/`), altrimenti la seconda sovrascrive la prima.

```bash
python3 scripts/kaggle_attesa.py attendi gianfrancosamuele/rs-r288-p4
kaggle kernels output gianfrancosamuele/rs-r288-p4 -p /tmp/mappa-dipinta/v5
# l'immagine è p4/corona-b-s0.6-seme0.png dentro la cartella scaricata
```

| Parametro | Valore |
|---|---|
| Kernel dei dettagli (v5) | `kaggle/v5-1024`, prompt entro i 77 token CLIP |
| Kernel di colore e muri (v4) | `kaggle/v4-1024`: stesso prompt di 109 token (77 letti) della v3, senza il nome dell'editore, ControlNet originale; immagini identiche alla v3 votata (`kaggle/v3-1024` resta come prova) |
| Modello | SDXL base 1.0 più ControlNet canny SDXL, `StableDiffusionXLControlNetPipeline` |
| Scala ControlNet, seme | 0,6 e 0 |
| Passi, CFG, scheduler | 40, 7,5, `UniPCMultistepScheduler` |
| Risoluzione | 1024 × 1328, `enable_vae_tiling()` |
| Librerie del kernel | diffusers 0.35.2, transformers 4.57.6, GPU T4 |
| Prompt negativo | `photo, 3d render, perspective, isometric, text, letters, watermark, labels, characters, people, miniatures, blurry, low quality, flat, low contrast, washed out, simple, empty` |

Il prompt della v5, per intero: `top-down hand-painted fantasy battle map, vaulted stone throne hall from above, worn mossy flagstones, deep wall shadows, strong tonal contrast, warm torchlight, carved statues, golden crown on a dais, dark rock walls in the upper corners, wooden doors at the entrance, painterly texture, crisp ink outlines, professional TTRPG cartography`. Il prompt della v3 sta in `kaggle/v3-1024/rs-r288-p4.py`.

Pesi, verificati dal kernel con sha256 prima di partire (si ferma se non coincidono):

| File | sha256 |
|---|---|
| `unet/diffusion_pytorch_model.fp16.safetensors` (SDXL base) | `83e012a805b84c7ca28e5646747c90a243c65c8ba4f070e2d7ddc9d74661e139` |
| `text_encoder_2/model.fp16.safetensors` (SDXL base) | `ec310df2af79c318e24d20511b601a591ca8cd4f1fce1d8dff822a356bcdb1f4` |
| `diffusion_pytorch_model.fp16.safetensors` (ControlNet) | `b2e7d3921058a442cc80430d1ec8847f42599c705e2451c95e77cf4dcf8d6c25` |
| `diffusion_pytorch_model.safetensors` (ControlNet) | `ea99040544a999f814fd854575a3aee069a005d026864c8d321b82576706a221` |

La v5 prende il ControlNet originale di `diffusers/controlnet-canny-sdxl-1.0` dal dataset privato `rs-r288-controlnet-canny-sdxl`. La v3 lo prende dal mirror di terzi `divyanshusingh2007/controlnet-canny-sdxl-1-0` (stessi sha256). SDXL base viene da Kaggle Models (`stabilityai/stable-diffusion-xl/pytorch/base-1-0/1`).

Ogni kernel genera nove immagini (scale 0,6, 0,8 e 1,0, semi 0, 1 e 2), circa 75 secondi l'una dopo circa 6 minuti di caricamento dei pesi. Lo standard usa solo scala 0,6 e seme 0.

Dove si è perso tempo: i pesi stanno in `/kaggle/input/models/<autore>/<slug>/<framework>/<variazione>/<versione>`, e da Kaggle Hugging Face non si scarica.

## 3. Colore, muri, contrasto e strati sulla CPU

Un comando solo, quattro uscite. Non sono pittura del modello: sono post-elaborazioni dichiarate come tali.

```bash
python3 scripts/dm.py mappa-dipinta cpu \
  --dettaglio /tmp/mappa-dipinta/v5/p4/corona-b-s0.6-seme0.png \
  --colore    /tmp/mappa-dipinta/v3/p4/corona-b-s0.6-seme0.png \
  --contratto "07_il Portale Della Forgia Eterna/Mappe/contratti-json/ARC07-STANZA-DELLA-CORONA.json" \
  --uscita /tmp/mappa-dipinta/cpu
```

| Uscita | Passo | Parametri |
|---|---|---|
| `1-colore.png` | luminosità L della v5, canali a e b della v3 | spazio Lab, modo `locale`, a e b sfocati con sigma 6 px |
| `2-muri.png` | le celle muro del contratto prese dalla v3 | terreno `🏰`, confine sulle linee delle caselle, nessuna sfumatura |
| `3-contrasto.png` | CLAHE su L di Lab, poi nitidezza | CLAHE clip 2,5 griglia 8×8; `addWeighted(im, 1,6, GaussianBlur(sigma 2), -0,6)` |
| `4-strati.png` | griglia, contorno dei muri, coordinate, chiavi, scala, bussola | stile `marcata`, vedi sotto |

Il trasferimento di colore ha una ragione: la v5 ha più dettagli ma un pavimento verdastro che a Jfs non piace; la v3 ha il colore giusto. Le celle muro si prendono dalla v3 perché negli angoli in alto le due pitture disegnano cose diverse e la v5 vi esce pallida e rosata. Tutti e due i passi valgono solo dove le due pitture hanno la stessa pianta, cioè lo stesso Canny.

Strati, stile `marcata` (doppio tratto, scuro sotto e chiaro sopra, perché si veda su zone chiare e scure). I valori sono `[R, G, B, alfa, larghezza_px_a_768]` e le larghezze si scalano con larghezza/768:

| Elemento | Valore |
|---|---|
| Tratto scuro | 15, 8, 4, alfa 235, larghezza 5 |
| Tratto chiaro | 255, 244, 205, alfa 215, larghezza 2 |
| Contorno dei muri | 10, 5, 2, alfa 255, larghezza 9 |
| Margine attorno alla scacchiera | 54 px |
| Carattere | DejaVu Sans |
| Coordinate | colonne A-J, righe 01-13 |
| Chiavi d'area | dal contratto: un gruppo per simbolo, in ordine di lettura (9 sulla Stanza della Corona) |
| Scala | 4,5 m |

Gli altri stili (`--stile ciano`, `--stile ap`) e il filtro morbido restano nei parametri come opzioni provate. La griglia si disegna dal numero di caselle del contratto, mai dalla pittura.

## 4. Misure

```bash
python3 scripts/dm.py mappa-dipinta misure --pittura /tmp/mappa-dipinta/cpu/3-contrasto.png --controllo
python3 scripts/dm.py mappa-dipinta misure --pittura ... --pagine-ap /mnt/project-files/pipeline-ibride-2026-12-18/p4/ap
```

Il comando dà tre misure:

- **Sei metriche contro gli AP**: saturazione, valore, contrasto RMS, colori al 90 %, densità dei bordi, separazione di Otsu. Intervalli sui cinque ritagli (Red Hand of Doom pp. 75, 106, 111; Burnt Offerings pp. 44, 52): saturazione 0,096-0,483, valore 0,493-0,768, RMS 0,166-0,217, colori 56-92, bordi 0,076-0,146, Otsu 0,207-0,252. Con `--pagine-ap` si rimisurano i ritagli, che stanno solo in `/mnt`; se la cartella manca il passo lo dice e usa i numeri dei parametri.
- **Gate sulla posizione degli oggetti**: le 34 caselle oggetto del contratto devono avere salienza più alta delle 82 libere (AUC almeno 0,8, richiamo almeno 0,6). Con `--controllo` gli stessi oggetti spostati di 3 colonne e 4 righe devono essere bocciati.
- **Muri e pavimento**: differenza di luminosità, bordi e grana fra le 14 celle muro e le 116 di pavimento.

**Quale immagine misurare.** Le misure dichiarate dello standard (saturazione 0,353, valore 0,532, RMS 0,250, colori 90, bordi 0,257, Otsu 0,204) sono quelle dell'immagine **con gli strati**, ritagliata alla sola scacchiera togliendo il margine di 54 px. Sono le uniche che il confronto con gli AP ammette, perché lo scarto dichiarato (RMS e bordi oltre l'intervallo) viene proprio dalla griglia e dalla nitidezza. Per rifarle:

```bash
python3 - <<'E'
import cv2
im = cv2.imread("/tmp/mappa-dipinta/cpu/4-strati.png")
m = 54
cv2.imwrite("/tmp/mappa-dipinta/cpu/5-misura.png", im[m:m+1328, m:m+1024])
E
python3 scripts/dm.py mappa-dipinta misure --pittura /tmp/mappa-dipinta/cpu/5-misura.png
```

Rifatto il 21/12 con OpenCV 5.1.0.95 sulle pitture del 19/12: i sei numeri escono uguali a quelli dichiarati. Su `3-contrasto.png`, senza gli strati, escono invece 0,354, 0,542, 0,230, 94, 0,2354 e 0,212. I quattro passi portati nel comando danno gli stessi byte degli script dell'esperimento (differenza massima 0 sulle quattro immagini), quindi la differenza non viene dalla versione di OpenCV.

Il gate sugli oggetti si misura sull'immagine **senza strati**: la griglia aggiunge bordi in ogni casella e confonde la salienza. Sullo standard dà AUC 0,849 e richiamo 0,62 su `3-contrasto.png` (passa; il controllo con gli oggetti spostati dà AUC 0,502 e viene bocciato), AUC 0,865 e richiamo 0,71 sul ritaglio con gli strati. Sulle pitture pure era 0,92-0,998 (v2 e v3) e 0,95-0,99 (v5): il colore, i muri e il filtro lasciano meno margine sulle soglie, e il §21 della ricerca non riporta il gate della composita.

## Per un'altra mappa

Servono: un contratto JSON, la sua pianta ritagliata con le coordinate giuste, e lo stesso passaggio Kaggle con i due kernel (il Canny incorporato va rifatto in entrambi, perché `prepara` lo confronta ma non lo riscrive). Il prompt descrive la Stanza della Corona e va riscritto, tenendolo entro i 77 token. Colore e muri si ricavano dalla v3 solo se le due pitture partono dalla stessa pianta. Una mappa sola e un seme solo sono provati: muri sottili, più piani e scale diverse no. Un lotto di mappe sta in un kernel solo, perché la regola è una richiesta ogni 4 ore.

## Cosa il comando non fa

- **Non dipinge.** La pittura è su Kaggle e la lancia chi ha le credenziali. `pittura --lancia` spinge solo a regola rispettata, non aspetta e non scarica.
- **Non sceglie.** Il voto cieco è di Jfs, e una mappa dipinta non entra finché non lo dà.
- **Non passa il gate d'uscita sulle licenze** ([`GATE-USCITA-LICENZE.md`](../../plans/esperimenti/pipeline-ibride-layout-mappe-2026-12-18/GATE-USCITA-LICENZE.md), skill `rumblingstone-edizione`). SDXL è CreativeML Open RAIL++-M e il ControlNet è openrail++, con restrizioni d'uso da riportare. Le immagini dipinte non escono dal repo né dalla macchina; entrano solo parametri, script e misure.
- **Non vede se l'oggetto è quello giusto.** Il gate misura che nella casella c'è qualcosa. Il confronto a vista con la pianta resta, e una dipinta che sposta una porta o un oggetto si butta.
- **Non rifà colore e muri per un'altra mappa senza le due pitture sulla stessa pianta.**
- **Non porta nel repo immagini dipinte né pagine degli AP.**

## Fatti da sapere

- Il prompt della v3 era di 109 token e il tokenizer ne legge 77: da «dark solid rock walls» in poi non è mai arrivato al modello, nome dell'editore compreso. La v4 (prompt senza il nome e ControlNet originale) è identica alla v3 pixel per pixel, nove immagini su nove; la v5 accorcia il prompt, quindi cambia l'aspetto. Lo standard usa la v3 e la v5, non la v4.
- Misure dichiarate contro gli AP: RMS 0,250 (intervallo 0,17-0,22), bordi 0,257 (0,08-0,15), separazione 0,204 (0,21-0,25); entrano nell'intervallo saturazione, valore e colori. Distanza (somma inventata, vale solo per confrontare le varianti) 1,11 contro 1,37 della v3. È la preferenza di Jfs, non il minimo delle misure: la v5 pura sta a 1,06.

Vedi anche: [`GUIDA-MAPPE`](GUIDA-MAPPE.md) per i master e i contratti, [`GUIDA-IMMAGINI`](GUIDA-IMMAGINI.md) per le altre immagini, [`hero-map-comfyui.md`](../../skills/rumblingstone-mapmaking/references/hero-map-comfyui.md) per il flusso nella skill.
