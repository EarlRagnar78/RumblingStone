# Pipeline ibride per l'impaginazione e le mappe: cosa esiste, cosa abbiamo, cosa vale una prova

**Data**: 2026-12-18 · **Richiesta**: Jfs, 18/12 («la community usa pipeline ibride per il layout delle pagine e per le mappe tattiche che non applichiamo e che potrebbero ridurre la distanza dagli AP Paizo e Wizards: ha senso provarle?»)
**Stato**: ricerca e valutazione. Nessun codice, nessun booklet toccato. Il carattere e il fregio sono del thread «Misurare il carattere e aggiungere il fregio dei booklet».

## Informazioni che mancano e ipotesi

- Non ho letto `RIFERIMENTI-AP.md` (i criteri C1-C15 stanno fuori dal repo). Le dimensioni di una pagina AP che dico «non misurate» sono quelle che non compaiono in `misura_stampa.py` e `misura_distanza_pagine.py`.
- Il sito di Typst Universe e la pagina di O'Donovan non erano raggiungibili dal container. Le licenze dei pacchetti Typst della community non le ho lette alla fonte, e il metodo di O'Donovan lo conosco solo dal riassunto di una ricerca web. Sono segnati sotto.
- Ipotesi: «distanza dagli AP» vuol dire le misure già in uso (S1-S5 di ADR-0122, `misura_stampa`), più il voto cieco di Jfs. Non c'è altro metro accettato.

## 1. Cosa abbiamo già provato e misurato

| Tema | Esito | Dove |
|---|---|---|
| Giudice VLM d'impaginazione (R-169) | Bocciato. 8B: 13/20 diretto, 8/20 affiancate, 11/20 a punti; 27B: 9-11/20. Bias di posizione. Soglia 16/20 | `giudice-impaginazione` in memoria, ablazione 14/12 |
| Misure fisse a pixel | Margini e interlinea separano 5/5. Fiumi non scattano, riquadri e titoli parziali. Rilevatori scritti conoscendo i peggioramenti | ablazione 14/12 |
| Varianti di impaginazione misurate | `varianti_stampa.py`: tre varianti (base, interlinea stretta, leggi a colori), solo parametri globali del tema; nessuna cambia struttura o figure | `scripts/varianti_stampa.py` righe 34-43 |
| Standard del volume | S1-S5 misurati su *Burnt Offerings* e *Red Hand of Doom*; 36 misure sotto soglia sui dieci booklet di partenza | ADR-0122, `docs/audit/volume-booklet.json` |
| Linee e vedove | typst 0.15.2 ottimizza di default (`linebreaks: "optimized"` dà lo stesso PDF del default); vedove e orfane 0/0 sull'arco 07 | prova di questo thread su testo di `campaign/lore`, non su un capitolo col tema |
| Stesso schema per le immagini (R-050) | Best-of-N scelto con metrica, colore, regioni, guida i2i: nessuno stadio batte la base oltre lo spread (0,01-0,02) su entrambe le tavole | `flux-r050-pipeline-ibrida` in memoria |
| Mappe: generatore + riparatore + misura | Funziona sui luoghi nuovi, peggiora la coerenza sulle mappe di canone. WFC e OR-Tools scartati | `plans/esperimenti/mappe-strumenti-2026-10-22` |
| Mappe: giocabilità e coerenza | `qualita_mappe`, `collaudo_mappe`, `confronta_mappe`, `misura_resa`, `sovrapposizione_372_1372` | `scripts/` |
| Mappe in stampa | Pianta in stampa: scritte sotto 7 pt da 5820 a 0 | `plans/esperimenti/stampa-mappe-2026-10-30` |
| Hero map con ControlNet | **Mai provata né misurata.** Descritta in `hero-map-comfyui.md` e predisposta da `render_map_blender.py --profondita`, senza esperimenti né un controllo di fedeltà | verifica del cartografo, 18/12 |

La lezione che pesa su tutto: ogni volta che abbiamo messo un giudice automatico sull'aspetto, ha fallito la prova a verità nota; ogni volta che abbiamo misurato una grandezza fisica (margini, interlinea, corpo, schede spezzate, distanza in pagine) la misura ha retto.

## 2. Cosa fa la community

Fonti lette, con quello che dicono e quello che non dicono.

| Pratica | Fonte | Cosa regge |
|---|---|---|
| Impaginazione come ottimizzazione con vincoli (energia estetica, programmazione lineare o convessa) | [brevetto US 7788579](https://patents.justia.com/patent/7788579), [US 8458587](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8458587), [tesi HU Berlin 2010](https://edoc.hu-berlin.de/bitstreams/745c8c2f-cd63-439c-a085-d8e1368cc873/download), [O'Donovan et al., Learning Layouts for Single-Page Graphic Designs](https://www.dgp.toronto.edu/~donovan/layout/) | Funziona per pagine singole a elementi liberi (locandine, slide). Il metodo di O'Donovan, dal riassunto: 40 minuti per un layout, alla pari con designer novizi. Un booklet è testo che scorre, dove contano la rottura di pagina e la posizione delle figure, e lì il paradigma è quello di TeX: penalità e ricerca. Licenze di codice non verificate |
| Linee ottimizzate e controllo di vedove, orfane, sillabazione | Typst, licenza [Apache 2.0](https://github.com/typst/typst/blob/main/LICENSE); parametri `par.linebreaks`, `text.costs`, `text.overhang` esistono in 0.15.2 (compilati in questo thread) | Lo usiamo già per default. Non c'è ottimizzazione a livello di pagina in Typst: non l'ho trovata e non l'ho potuta verificare sulla documentazione, che non era raggiungibile |
| Modelli Typst per giochi di ruolo: [dragonling](https://typst.app/universe/package/dragonling), [pf2e-style](https://typst.app/universe/package/pf2e-style), [owlbear](https://typst.app/universe/package/owlbear), [mythographer-5e](https://sa1g.github.io/p/mythographer-5e/), [Lancer Field Guide](https://tetragramm.itch.io/lancer-typst) | Elenco dalla ricerca web; pagine non aperte | Imitano i manuali ufficiali (colonne, riquadri, blocchi statistiche). Licenze e font da leggere prima di prenderne una riga. Servono come confronto di soluzioni, non come dipendenza |
| Mappe: struttura procedurale, poi pittura | [One Page Dungeon di Watabou](https://watabou.itch.io/one-page-dungeon), [WFC di Gumin](https://github.com/mxgmn/WaveFunctionCollapse) (nel README: i tileset «facili» non producono disposizioni globali interessanti; i vincoli globali sono un limite aperto) | Già valutati. Non servono a mappe di canone scritte a mano |
| Mappe: schizzo o struttura come guida di un modello di diffusione | [ControlNet addestrato su battlemap con Stable Diffusion 1.5](https://huggingface.co/spaces/Learner/jax-diffuser-event-battlemaps/blob/633212d7d03e9bc8f45d982456f2c55fa62cf164/app.py) (licenza non dichiarata nella pagina), moduli Foundry come [AI Battle Map Maker](https://foundryvtt.com/packages/ai-battle-map-maker) e [SceneForge AI](https://foundryvtt.com/packages/sceneforge-ai) (servizi esterni, licenza non leggibile) | È la forma che la community usa davvero. Non ho trovato un flusso documentato che unisca una pianta procedurale con vincolo geometrico misurato: la misura di fedeltà è la parte che nessuno pubblica |

## 3. La tabella onesta

| # | Pratica | La abbiamo? | Cosa manca | Vale una prova? |
|---|---|---|---|---|
| L1 | Varianti di impaginazione per capitolo, scelta con una funzione di costo sulle misure fisse | A metà: `varianti_stampa.py` cambia solo parametri globali | Varianti di struttura (posto di figure e riquadri, colonne, interruzioni) e costo composto da misure già esistenti con vincoli duri | **Sì, piccola.** Un capitolo, solo CPU |
| L2 | Distanza visiva dalla pagina AP con embedding (DINOv2, CLIP) | No | Prova a verità nota: riconosce la pagina peggiorata? | **Sì, quasi gratis.** Le 20 coppie di R-169 esistono già |
| L3 | Confronto con i modelli Typst della community | No | Lettura di cosa fanno per blocchi statistiche, barre laterali, capolettera; licenze | **Sì, solo lettura**, senza adottare niente |
| L4 | Giudice VLM della pagina | Provato | — | **No.** Bocciato due volte, non si ripete |
| L5 | Ottimizzazione continua del layout (O'Donovan e simili) | No | — | **No.** Pagine a elementi liberi, 40 minuti a layout, il nostro difetto è la struttura |
| L6 | Micro-tipografia (`overhang`, `costs`, `linebreaks`) | Sì, i default | Nessuna differenza trovata su un testo di prova (costs a 100-150% e vedove a 1000%: nessun effetto; `simple` aggiunge 8 righe su 294) | **No.** Niente da guadagnare, e la misura lo dice |
| M1 | Pianta deterministica come guida, pittura con modello e vincolo (ControlNet), scarto per fedeltà geometrica, voto cieco | Pezzi: `render_map_blender --profondita`, hero map descritta | Mai provata. Manca l'estrattore di muri da immagine dipinta e la misura di fedeltà (nel repo non esiste: andrebbe scritto da zero, campionando la griglia dell'SVG) | **Sì, su una sola mappa.** È la pratica con più margine rispetto agli AP, perché oggi le mappe sono planimetrie e non illustrazioni |
| M2 | Rifinitura deterministica (ombre, occlusione, texture CC0) | Sì in parte: Blender, texture e oggetti CC0, `misura_resa` | Una misura della resa dell'insieme, non del simbolo | **Dopo M1**, non prima |
| M3 | WFC, generatori con riparatore | Valutati e scartati | — | **No.** Le mappe sono di canone con testo approvato |
| M4 | Distanza visiva da mappe AP | No | Come L2 ma per le mappe | **Solo se M1 produce una mappa dipinta**; senza immagini da confrontare non si misura niente |

Non diversi dalle scelte già prese: nessuna di queste sostituisce il voto cieco di Jfs, che resta il giudizio finale (ADR-0093).

## 4. Le prove proposte, con la distanza dagli AP che ciascuna dovrebbe ridurre

**Partenza misurata il 18/12** su main `c2d9f66f`, con `python3 scripts/misura_distanza_pagine.py --volume --manifest …ARC07-NOTTE-E-ALBA-BOOKLET.manifest.json` (179 pagine). Soglie di `docs/audit/volume-booklet.json`, prese dal minimo fra *Burnt Offerings* (BO) e l'estratto di *Red Hand of Doom* (RHoD).

| Misura | Noi oggi | Soglia AP | BO | RHoD |
|---|---|---|---|---|
| S1 capitoli con introduzione | 2 su 8 | 8 su 8 | 4 su 4 | sì |
| S2 codici del testo sulla mappa | 7 su 7 | 0,96 | 0,967 | 9 su 9 |
| S3 mappa entro una pagina dal testo | **0%** | 0,54 | 0,545 | 1,0 |
| S3 per nome (scheda o mappa) | 10% | non fissata | | |
| S4 appendice regione e PNG | 0 su 4 | sì | sì | n.m. |
| S5 PNG con ritratto accanto alla scheda | 6 su 6 | 0,53 | 8 su 15 | n.m. |

Dall'ultima lettura di `docs/audit/stampa-booklet.json`: pagine con immagine 0,043 (una su dieci: 0,117), quota di parole ripetute 0,126 contro 0,004-0,011 degli AP (in parte voluta: schede e mappe in appendice). I rilevatori d'aspetto di R-169: 14 su 20 da soli, 18 su 20 con l'8B a spareggio (Wilson 0,70), su soglia 16.

I guadagni sono **stime mie**, non misure: le segno così e le sostituisce la prova.

### P1 · Embedding visivi (L2)
- **Distanza da ridurre**: l'aspetto della pagina (margini, interlinea, titoli, riquadri, fiumi). Oggi non c'è nessuna distanza dagli AP su queste dimensioni, solo sei rilevatori a 14 su 20.
- **Partenza**: 14/20 (rilevatori soli), 18/20 con l'8B.
- **Guadagno atteso (stima)**: la prova non avvicina le pagine agli AP; produce il primo metro continuo, utilizzabile per le altre. Probabilità che regga: 30-40%, perché le AP hanno cornici e carta texturata che già hanno rotto i rilevatori a pixel.
- **Come si misura**: le 20 coppie a verità nota di R-169 con la chiave; passa a 16 su 20, inversioni di posizione sotto il 10%, e un secondo giro con ordine invertito. Costo: CPU, minuti.
- **Se fallisce**: si scrive il risultato e si chiude, come il giudice VLM.

### P2 · Varianti di struttura su un capitolo (L1)
- **Distanza da ridurre**: S3, la mappa a più di una pagina dal testo che la usa: 0% contro soglia 54% (BO 54,5%, RHoD 100%). Non muove S1 (2/8) né S4 (0/4): sono contenuto e vanno a R-225.
- **Partenza**: S3 0%, S3 per nome 10%, 179 pagine.
- **Guadagno atteso (stima)**: su un capitolo con 8-12 mappe e schede, da 0% a 30-50% entro una pagina; la soglia 54% non è garantita, perché il nostro corpo tiene ogni mappa una volta e le copie vanno in appendice (scelta di Jfs del 10/11). Rischio noto: la prova 1 del 10/11 spezzava tre schede; qui è vincolo duro, zero.
- **Come si misura**: stesso comando di sopra e `misura_stampa` prima e dopo sullo stesso capitolo; vincoli duri 0 schede spezzate, 0 fuori margine, 0 rimandi sbagliati; poi il tuo voto cieco su coppie con lo stesso testo. Si tiene solo se S3 sale oltre lo spread fra varianti e il cieco non peggiora.
- **Ordine**: dopo il fascicolo cieco di R-169, d'accordo con R-225 per non toccare la stessa struttura.

### P3 · Confronto coi modelli Typst della community (L3)
- **Distanza da ridurre**: le dimensioni che gli AP hanno e noi non misuriamo (blocco statistiche, barre laterali, capolettera, tabelle in colonna). Per ora non esiste un numero: S5 è 6/6 e le schede spezzate 0.
- **Guadagno atteso (stima)**: zero sui numeri di oggi. Il valore è trovare dimensioni mancanti: stima 60% di trovarne almeno una da trasformare in misura con soglia presa da RHoD.
- **Come si misura**: tabella soluzione per soluzione (pacchetto, licenza letta alla fonte, cosa fa meglio di noi), poi ogni differenza che si può contare diventa una misura nuova in prova. Niente si adotta senza il motivo nell'ADR.
- **Costo**: una lettura; i pacchetti si aprono da una rete che raggiunge typst.app.

### P4 · Hero map con ControlNet e gate di fedeltà (M1)
- **Distanza da ridurre**: da planimetria a illustrazione, come le mappe di Schley in RHoD. Oggi non c'è nessuna misura visiva di distanza dagli AP, e la hero map non è mai stata provata. La pergamena parte da: scritte sotto 7 pt 0, filtri raster 0, voto medio di qualità 88 (22/10).
- **Guadagno atteso (stima)**: il guadagno non è misurabile prima della prova; i criteri sono questi. Fedeltà dei muri (IoU delle celle di muro, da scrivere): da calibrare su tre mappe, obiettivo di partenza 0,95. Nessun oggetto in posizione assurda (regola del 16/12). Voto cieco: la dipinta preferita alla pergamena in almeno 12 confronti su 20 (Wilson sopra 0,6, come per R-169). Probabilità di passare tutto alla prima: 25-35%, per il rischio di muri spostati.
- **Come si misura**: una mappa chiave, N semi, scarto per IoU, poi il tuo cieco contro pergamena e riferimento Canva o Gemini. Su Kaggle o ZeroGPU, niente carta di credito.
- **Modello**: SDXL o SD1.5 con ControlNet; FLUX 3 Klein non ha un ControlNet ufficiale (14/12) e la guida i2i nelle immagini di R-050 è risultata neutra o peggiore.

## 5. Bozza di ADR

**Contesto.** Le pipeline ibride dei giochi di ruolo vengono da due famiglie: ottimizzazione con vincoli per il layout e generazione più selezione per le immagini. Da noi i giudici automatici sull'aspetto hanno fallito (R-169, R-050); le misure fisiche hanno retto.
**Decisione proposta.** Provare solo ciò che ha una misura deterministica o una prova a verità nota; ogni stadio resta solo se batte la base oltre lo spread; il voto cieco di Jfs decide la bellezza.
**Conseguenze.** Si paga il tempo di quattro prove piccole e un estrattore di fedeltà per le mappe. Si evita di rifare il giudice VLM e di adottare stadi che l'esperienza di R-050 dice neutri. Resta aperto se P2 migliori davvero la distanza dagli AP: la sola distanza misurata finora è S1-S5.

## 6. Documentazione da aggiornare

- `skills/rumblingstone-mapmaking/references/hero-map-comfyui.md`: dice «non ancora provata» ma non nomina l'esito; allineare allo stato di questo documento e a Debian.
- `scripts/comfyui-local/README.md`: riferimenti a Bazzite, superati dal piano (Debian).

## 7. Esito di P1: gli embedding visivi non riconoscono la pagina peggiorata

Provata il 18/12 dopo la scelta di Jfs (card del 18/12 09:07). Soglia fissata prima: 16 su 20, la stessa di R-169. Metodo: ogni pagina delle 20 coppie a verità nota è confrontata con le 111 pagine d'avventura di *Red Hand of Doom* (pp. 7-117, renderizzate in `/tmp`, mai nel repo); la distanza è 1 meno il coseno medio dei k vicini più prossimi; la pagina con distanza maggiore è dichiarata la peggiorata. Ogni pagina ha il suo punteggio, quindi non c'è bias di posizione.

| Modello e risoluzione | CLS k=1/5/20 | media delle patch k=1/5/20 |
|---|---|---|
| DINOv2-small, 224 × 308 | 10 / 11 / 11 | 8 / 7 / 7 |
| DINOv2-base, 224 × 308 | 8 / 8 / 8 | 8 / 8 / 7 |
| DINOv2-small, 448 × 616 | 9 / 8 / 9 | 8 / 10 / 7 |

Diciotto configurazioni, tutte fra 7 e 11 su 20: il caso dà 10. Il migliore, 11 su 20, resta cinque sotto la soglia. Per prova la finestra è ugualmente piatta (margini 3 su 5 nel migliore). **P1 è scartata**, e non si ripete con altri embedding globali.

Perché, come ipotesi non misurata: un vettore per pagina a 224-448 px codifica contenuto e arte, non lo scarto di un margine o di un'interlinea; le pagine degli AP hanno un altro formato (483 × 620 contro 910 × 1287) e carta texturata. Il risultato rafforza il verdetto già dato: sull'aspetto reggono solo le misure fisiche. Il metro per le sei dimensioni d'aspetto resta quello di R-169 (rilevatori e voto cieco).

Script e uscite in `/mnt/project-files/pipeline-ibride-2026-12-18/p1/` (`emb_run.py`, `emb_run_hr.py`). Ambiente: venv in `/tmp` con torch CPU e transformers; pesi `facebook/dinov2-*`, licenza Apache 2.0 da verificare alla fonte, non letta qui.

## 8. Stato delle altre prove

- **P2** (varianti di struttura su un capitolo): scelta da Jfs, parte dopo il fascicolo cieco di R-169 e d'accordo con R-225.
- **P3** (modelli Typst): fatta, esito sotto.
- **P4** (hero map con SDXL e ControlNet): scelta da Jfs; su Kaggle gira la v10 di R-050 e la regola è una versione attiva e una richiesta ogni 4 ore. Si parte quando la v10 è finita, o su ZeroGPU.

## 9. Esito di P3: i modelli Typst della community non mostrano una dimensione AP che ci manca

Fatta il 18/12 leggendo i manifest dal repo pubblico `typst/packages` (typst.app non era raggiungibile, ma `raw.githubusercontent.com` sì; su suggerimento del coordinatore) e i README dei progetti. Licenze lette alla fonte:

| Pacchetto | Versione | Licenza (da `typst.toml`) | Cosa offre secondo il README |
|---|---|---|---|
| [dragonling](https://github.com/coljac/typst-dnd5e) | 0.3.1 | MIT | `statbox`, `npcbox`, riquadro `breakoutbox`, figure a testa o piè di pagina, sfondo pergamena, copertina. Nessuna regola dichiarata per tenere unita una scheda; la tabella non si spezza salvo `breakable` |
| [pf2e-style](https://gitlab.com/Jed_Hed/pf2e-typst) | 0.2.0 | MIT-0 | Kit per layout in stile Pathfinder 2; il README non era leggibile dalla pagina del progetto |
| [owlbear](https://gitlab.com/doggobit/typst-owlbear) | 0.0.1 | **AGPL-3.0** | Homebrew D&D 2024; la licenza copyleft ne esclude il codice dal repo, restano le idee |

Non ho letto i sorgenti di mythographer-5e e di Lancer Field Guide, e per pf2e-style solo l'intestazione del progetto. Quello che ho letto è un livello più semplice del nostro tema: riquadri, schede e figure di pagina sì; capolettera, linguetta di margine, schede intere (0 spezzate), rimandi controllati, mappe in pianta da stampa e misure no, nessuno li dichiara. Quindi nessuna dimensione AP misurabile che noi non abbiamo, e il guadagno stimato (60% di trovarne una) non si è realizzato. Niente da adottare; MIT e MIT-0 restano una fonte lecita se un giorno serve un confronto riga per riga di un blocco statistiche.

Limite: README e intestazioni, non codice compilato. Un confronto vero richiederebbe di compilare un blocco con ciascun pacchetto e misurarlo con `misura_stampa`, e per ora non c'è un divario che lo giustifichi.

## 10. P4, primo invio: fermo prima di generare (10:14-10:17 UTC del 18/12)

Il kernel `rs-r288-p4` (SDXL 1.0 più ControlNet canny, Stanza della Corona) è partito alle 10:14 UTC e si è fermato da solo dopo tre minuti: sotto `/kaggle/input` i modelli stanno in `models/<autore>/<slug>/<framework>/<variazione>/<versione>`, e la mia ricerca dei pesi del ControlNet cercava `/kaggle/input/*canny*`. Nessuna immagine generata, nessun controllo di sha256 eseguito. I pesi di SDXL sono stati trovati. Il difetto è mio, della ricerca dei file, e non del modello.

Correzione applicata allo script (ricerca ricorsiva sotto `/kaggle/input/**`, albero completo nel log se manca qualcosa). Il secondo invio resta fermo fino a circa le 14:15 UTC: la regola di Jfs è una richiesta ogni 4 ore, e questa è contata anche se non ha generato niente. Script, ingresso Canny e gate di fedeltà in `/mnt/project-files/pipeline-ibride-2026-12-18/p4/`.

## 11. Esito di P4: ControlNet tiene la disposizione della pianta, il gate misura male

Secondo invio di `rs-r288-p4` (14:21 UTC, completato prima delle 16:52 UTC; il ritardo è il caricamento dei 63 GB di SDXL, 288 s solo per lo sha256 dell'unet). Pesi verificati contro gli originali HF: unet, text_encoder_2 e ControlNet canny coincidono. SDXL base più ControlNet canny, 768×992, 30 passi, CFG 7, scala 0,8 e 1,0, semi 0-3: otto immagini della Stanza della Corona, 31-41 s ciascuna su T4.

Il gate era fissato prima di guardare (`misura_p4.py`): IoU delle 14 celle di muro attese (Otsu sulla luminanza per cella) e richiamo dei bordi del Canny d'ingresso entro 3 px.

| Misura | Risultato su 8 immagini |
|---|---|
| IoU dei muri | 0,17-0,29 in sette, 0,67 in una (scala 0,8, seme 2) |
| Richiamo dei bordi | 0,02-0,14 |
| Densità bordi in uscita contro ingresso | 0,001-0,008 contro 0,084 |

Il gate è **fallito** com'era scritto. Guardando le immagini, però, la pianta è tenuta: le due stanze di pietra in alto, le tre targhe, i dodici pilastri, i bracieri a rombo, le due corone, il sarcofago e la luna in basso stanno dove devono stare nell'immagine che ho aperto (scala 1,0 seme 0, a fianco dell'ingresso); le altre sette non le ho ancora guardate una per una. Il richiamo basso viene dal Canny d'ingresso, che marca ogni fuga dei mattoni, mentre SDXL dipinge i mattoni con tratto molto più morbido; l'IoU per cella dipende dal pavimento, che nelle immagini ha zone arancio scure. Il gate ha misurato la texture, non la posizione degli oggetti. Non lo correggo dopo il fatto per farlo passare, perché sarebbe tarare il metro sul risultato.

Cosa resta vero e cosa no:
- **Provato:** SDXL più ControlNet canny gira su Kaggle in meno di 4 minuti per otto immagini e mantiene la disposizione degli oggetti della pianta deterministica.
- **Non provato:** che il risultato avvicini la mappa agli AP. Manca il voto cieco di Jfs, pergamena contro dipinta, ed è l'unico metro che conta per l'aspetto (ADR-0093).
- **Limite per il gioco:** nessun controllo dei muri a pixel, e nessun estrattore dei muri dall'immagine per l'UVTT: una hero map così resta sfondo, la griglia JSON resta la verità.
- Licenze: SDXL RAIL++-M, ControlNet openrail++ (mirror di terzi con sha uguale all'originale).

Un gate migliore, se si prosegue, misura la posizione degli oggetti (centroidi di pilastri e bracieri contro la pianta), non i bordi. Immagini e misure in `/mnt/project-files/pipeline-ibride-2026-12-18/p4/uscite/`, mai nel repo.

## 12. Voto di Jfs su P4 e proposta di adozione (18/12, 17:14 UTC)

Jfs ha guardato la dipinta contro la pianta in bianco e nero e preferisce nettamente la dipinta. Chiede un livello sopra con la griglia a caselle da 1,5 m, visibile e distinguibile dallo sfondo, e di adottarla. Il criterio P4 del nodo era «supera il gate dei muri e il voto cieco»: il gate è fallito (§11), il voto è favorevole. Ho riscritto il criterio in «provata, con l'esito scritto» e lo dichiaro qui, perché il gate non è stato superato.

**Contesto.** Una sola mappa (Stanza della Corona), otto immagini, un voto non cieco sulla coppia vista. La distanza dagli AP non è misurata.

**Decisione proposta.** La hero map dipinta entra come strato di sfondo opzionale, mai come fonte di verità:
1. La griglia a caselle da 1,5 m si disegna dal JSON della mappa in SVG sopra l'immagine, con tratto scuro e chiaro (visibile su sfondo chiaro e scuro) e coordinate del tema. Non si ricava dalla pittura.
2. Il PNG dipinto resta sotto: muri, porte e UVTT restano quelli del JSON.
3. Si lancia per mappa solo se la pianta ha muri e oggetti chiari; la prima fascia è il gruppo di mappe dell'arco 07 che si stampano.
4. Ogni immagine passa un gate nuovo sulla posizione degli oggetti (centroidi di pilastri, bracieri, porte contro la pianta) invece del gate dei bordi, scritto prima di guardare i risultati, e poi il tuo voto per mappa.

**Rischi dichiarati.**
- *Fedeltà dei muri:* provata su una mappa. Il canny ha tenuto la disposizione, ma sulle mappe con muri sottili, scale o più piani non so. Il gate dei bordi non misura questo.
- *Licenza:* SDXL base è CreativeML OpenRAIL++-M, il ControlNet canny è openrail++: l'uso commerciale è permesso con restrizioni d'uso e obbligo di riportarle. Le immagini generate non sono sotto copyright certo. Il ControlNet su Kaggle è un mirror di terzi con sha uguale all'originale. Prima di far uscire qualcosa dal repo passa il gate della skill `rumblingstone-edizione`, che dice anche se la registrazione in ADR-0019 serve.
- *Carico su Kaggle:* il caricamento dei pesi costa circa 6 minuti (288 s solo lo sha dell'unet) e ogni immagine 35 s. Una richiesta ogni 4 ore: conviene un solo kernel che genera tutte le mappe del lotto (stimo 20 mappe per 4 semi in poco meno di un'ora), non un invio per mappa.
- *Non c'è stima del guadagno sugli AP:* è una preferenza di Jfs, non una misura. Va misurata con il voto cieco.

**Conseguenze.** Si paga un kernel per lotto, il gate sulla posizione degli oggetti e lo strato di griglia nel renderer. Si ottiene un fondo dipinto per le mappe che Jfs sceglie, con la griglia di gioco sempre esatta.

**Prima di scrivere codice:** un ADR con il numero prenotato, una card a Jfs sul primo lotto di mappe e, per il renderer, la catena `cartografo` poi `sviluppatore`.

## 13. Distanza della dipinta con griglia dalle mappe degli AP (18/12, dopo il voto di Jfs)

Jfs chiede di valutare la mappa dipinta contro quelle di Paizo e Wizards con criteri oggettivi dove si può. Lo script è `misura_mappa_ap.py`, uguale per tutte le immagini: 768 px di larghezza, finestra interna all'84 %, solo pixel. Campione: cinque mappe d'interno, tre di Red Hand of Doom (pp. 75, 106 e 111 del PDF intero: Ghostlord's Lair, Fane of Tiamat alto e basso) e due di Burnt Offerings (pp. 44 e 52, Thistletop livelli 1 e 2), a 200 dpi, ritagliate a vista (i PDF restano in `/mnt`, nel repo solo i numeri). Nostra: Stanza della Corona, scala 1,0 seme 0, senza e con la griglia da 1,5 m di `griglia_su_dipinta.py`.

| Misura | RHoD (3) | BO (2) | Nostra dipinta | Nostra con griglia |
|---|---|---|---|---|
| Saturazione media | 0,10-0,14 | 0,28-0,48 | 0,36 | 0,36 |
| Valore medio | 0,65-0,77 | 0,49-0,53 | 0,52 | 0,51 |
| Contrasto RMS della luminanza | 0,20-0,22 | 0,17-0,19 | 0,10 | 0,13 |
| Colori che coprono il 90 % | 56-92 | 66-87 | 35 | 38 |
| Densità dei bordi (Canny) | 0,09-0,15 | 0,08 | 0,021 | 0,057 (la griglia conta) |
| Separazione muro/pavimento (Otsu, celle da 24 px) | 0,21-0,25 | 0,21-0,25 | 0,13 | 0,13 |
| Forza della griglia (autocorrelazione del profilo di gradiente) | 0,49-0,60 | 0,47-0,57 | 0,43-0,69 | 0,82-0,83 |
| Contrasto WCAG linee-centro delle caselle | 1,02-1,10 | 1,01-1,04 | 1,04 | 1,17 |

**Dove siamo vicini.** Saturazione e luminosità stanno nell'intervallo di Burnt Offerings. La griglia disegnata dal JSON è più riconoscibile di quelle degli AP (0,82 contro 0,47-0,60): il rilevatore, senza sapere il periodo, la trova a 77 e 76 px, cioè a 10 caselle, che è la verità. Le griglie degli AP sono sottili e quasi dello stesso tono del pavimento (contrasto WCAG 1,01-1,10), la nostra arriva a 1,17: più visibile, ma ancora poco per «ben distinguibile» come chiede Jfs, e la misura la sottostima perché il doppio tratto scuro e chiaro si media.

**Dove siamo lontani.** Contrasto di tono (0,10-0,13 contro 0,17-0,22), numero di colori (35-38 contro 56-92), densità di dettaglio (0,021 contro 0,08-0,15, da 4 a 7 volte meno) e separazione fra muro e pavimento (0,13 contro 0,21-0,25). Una lettura onesta è che la dipinta è più piatta e più semplice degli AP, anche se a Jfs piace di più della pianta in bianco e nero. Questo non dice che sia peggiore: dice che la distanza dagli AP su queste misure non è chiusa.

**Cosa non si può misurare o non è confrontabile.**
- *Dimensione della casella in stampa:* le caselle degli AP sono di 5,2-5,5 mm sulla pagina, calcolate dal periodo a 200 dpi; la nostra dipende da come si impagina (10 caselle in 170 mm sono 17 mm). Non è una distanza: è una scelta di impaginazione, e le mappe degli AP coprono aree di circa 27 caselle di larghezza contro le nostre 10.
- *Scala, bussola e chiavi d'area:* gli AP hanno «One square = 5 feet» (RHoD) e «One Square = 5 ft» (BO, in piccolo), la bussola e i numeri delle stanze. La dipinta non ha niente di tutto questo, a vista. Le chiavi d'area si possono sovrapporre dal JSON come la griglia (stesso principio di ADR-0186); la misura di S2 resta quella del volume.
- *Chiarezza di muri e porte:* la separazione di Otsu è un indicatore grezzo, non misura lo spessore del tratto né le porte. Il gate sulla posizione degli oggetti (ADR-0186) non è ancora scritto.
- *Risoluzione:* la nostra è 768×992 px, gli AP a 200 dpi sono 1300-1700 px di lato nel ritaglio; ingrandita in stampa è più morbida. Non misurata.
- *Campione:* cinque mappe di AP ritagliate a vista, tutte d'interno, e una sola nostra; la finestra interna include etichette e ombre; la griglia dell'RHoD-106 è stata letta a un periodo che potrebbe essere un multiplo (43 px contro 24 delle altre). I numeri sono ordini di grandezza, non spread.
- *Bellezza:* nessuna misura. Dopo R-169 un giudice automatico dell'aspetto non regge: decide il voto cieco di Jfs, che qui ha già detto di preferire la dipinta alla pianta.

**Prossimo passo, se Jfs lo vuole:** una variante con più dettaglio e più contrasto di tono (guida più forte, più passi, o un passaggio di nitidezza e di contrasto locale), da confrontare con questa sulle stesse cinque misure e poi alla cieca. Costa un secondo invio Kaggle, dopo le 18:21 UTC.

### 13 bis. Con gli strati dal JSON (18/12, 17:30 UTC, richiesta di Jfs)

Jfs chiede la griglia più marcata e gli altri dettagli mancanti come strati successivi. `strati_da_mappa.py` li disegna dal master a griglia della mappa (10×13 caselle, nord in basso): griglia a doppio tratto più spessa, contorno dei muri dalle celle di roccia, coordinate A-J e 01-13 nei margini, cinque chiavi d'area numerate (ingresso, trono, postazione di Belkram, Dipinti Invisibili, macerie) con legenda, scala con barra da 4,5 m e bussola. Il contorno cade sui blocchi di roccia dipinti nei due angoli, un controllo di fedeltà a vista in più. Le chiavi sono scritte a mano nello script dalla legenda del master (non c'è ancora un campo nel JSON), limite dichiarato.

Misura del solo riquadro della mappa con gli strati, contro le cinque degli AP:

| Misura | AP | Dipinta | Con strati |
|---|---|---|---|
| Contrasto WCAG linee-centro | 1,01-1,10 | 1,04 | **1,89** |
| Contrasto RMS | 0,17-0,22 | 0,10 | 0,175 |
| Densità dei bordi | 0,08-0,15 | 0,021 | 0,089 |
| Colori al 90 % | 56-92 | 35 | 37 |
| Separazione muro/pavimento | 0,21-0,25 | 0,13 | 0,14 |

Lettura onesta: la griglia ora è molto più distinguibile di quelle degli AP. Contrasto RMS e densità dei bordi entrano nell'intervallo degli AP solo perché le linee della griglia e dei muri sono ad alto contrasto: sono numeri gonfiati dagli strati, non dettaglio recuperato. Numero dei colori e separazione muro/pavimento non si muovono: sono proprietà della pittura. Il dettaglio della pittura si prova col secondo giro Kaggle (§14).

### 13 ter. Colore, spessore e opacità della griglia degli AP, e la nostra con quello stile (18/12, 17:46 UTC)

Jfs chiede se gli AP usano un colore di griglia migliore e di provarlo. `misura_griglia_ap.py` piega il profilo mediano dei pixel sul periodo della griglia e legge la sezione media della linea: contrasto, larghezza, colore e opacità stimata (inchiostro nero: alfa = 1 − L/F).

| Mappa | Linea | Larghezza | Colore linea contro pavimento | Opacità stimata |
|---|---|---|---|---|
| RHoD p. 111 | scura | 0,22 mm (4,2 % della casella) | grigio 171/166/158 contro 188/187/182 | 0,11 |
| RHoD p. 75 | scura | 0,18 mm (4,2 %) | 205/191/162 contro 215/204/177 | 0,06 |
| BO p. 44, BO p. 52, RHoD p. 106 | lettura non affidabile | | | |

Solo due mappe su cinque danno una lettura pulita, entrambe di Wizards. Nelle altre tre la sezione è troppo debole o il periodo trovato non regge (BO 44 non mostra una linea distinguibile dal rumore). Quindi il colore della griglia degli AP non è un colore diverso: è il pavimento scurito di circa il 6-11 %, neutro, sottile (circa 4 % della casella) e quasi invisibile di proposito. È l'opposto di «ben visibile e distinguibile».

Prova: `strati_da_mappa.py … ap` disegna la griglia a quel modo (3 px, scuro neutro, opacità 0,13). Con le stesse misure, tenendo separate la pittura e gli strati:

| Misura | AP | Pittura sola | + griglia stile AP | + strati con griglia marcata |
|---|---|---|---|---|
| Contrasto WCAG linee-centro | 1,01-1,10 | 1,04 | 1,10 | 1,89 |
| Forza della griglia | 0,47-0,60 | 0,43-0,69 | 0,36-0,61 | 0,59-0,69 |
| Opacità della linea (sezione) | 0,06-0,11 | n/d | 0,10 | 0,85 |
| Contrasto RMS | 0,17-0,22 | 0,096 | 0,112 | 0,175 |
| Densità dei bordi | 0,08-0,15 | 0,021 | 0,028 | 0,089 |
| Colori al 90 % | 56-92 | 35 | 35 | 37 |
| Separazione muro/pavimento | 0,21-0,25 | 0,134 | 0,142 | 0,140 |

Lettura: la griglia in stile AP riproduce i valori degli AP sulla griglia (contrasto 1,10, opacità 0,10) e non muove nient'altro. La griglia marcata sposta contrasto RMS e densità dei bordi verso l'intervallo degli AP, ma lo fa con linee scure al 85 % di opacità: sono numeri gonfiati dagli strati, non dettaglio della pittura. Colori e separazione muro/pavimento sono identici con e senza strati: sono la pittura. Limite: lo stimatore della larghezza (FWHM) sopravvaluta le linee deboli (6 px per un tratto disegnato da 3), quindi le larghezze sono ordini di grandezza.

## 14. Secondo giro di P4 (v3, dettaglio): non avvicina gli AP sulle misure (18/12, 18:22-18:53 UTC)

Kernel `rs-r288-p4` versione 3, lanciato alle 18:22 UTC (4 ore dopo le 14:21), completato prima delle 18:53; nove immagini 1024×1328, 40 passi, CFG 7,5, UniPC, vae tiling, scala ControlNet 0,6, 0,8 e 1,0, semi 0-2, circa 77 s ciascuna su T4. Pesi verificati (sha256 uguali agli originali). Cambiano insieme risoluzione, passi, CFG e prompt (più dettaglio e contrasto), quindi se qualcosa migliorasse non si saprebbe quale dei quattro ha contato.

Criterio di scelta dichiarato prima di misurare: seme 0 di ogni scala per gli strati, nessuna scelta a posteriori sulle metriche. Le nove immagini sono in `/mnt/project-files/pipeline-ibride-2026-12-18/p4/uscite-v3/`.

| Misura (pittura sola) | AP | v2 (768, scala 1,0, seme 0) | v3, nove immagini (min-max) | v3 s0,6 seme 0 |
|---|---|---|---|---|
| Saturazione | 0,10-0,48 | 0,355 | 0,29-0,41 | 0,405 |
| Valore (luminosità) | 0,49-0,77 | 0,519 | 0,34-0,46 | 0,389 |
| Contrasto RMS | 0,17-0,22 | 0,096 | 0,065-0,092 | 0,083 |
| Colori al 90 % | 56-92 | 35 | 18-46 | 35 |
| Densità dei bordi | 0,08-0,15 | 0,021 | 0,008-0,050 | 0,048 |
| Separazione muro/pavimento | 0,21-0,25 | 0,134 | 0,052-0,114 | 0,083 |

**La v3 non è più vicina agli AP della v2.** È più scura (luminosità 0,34-0,46 contro 0,52), con meno contrasto di tono e meno separazione fra muro e pavimento; la densità dei bordi sale solo con la scala 0,6 (0,04-0,05), le altre stanno sotto la v2. A vista (`confronto-v2-v3.png`): la struttura della pianta regge in tutte, le icone sono più ricche e dorate, la pietra ha più trama, ma compaiono chiazze blu e verdi che non somigliano a niente degli AP e gli angoli di roccia diventano riquadri decorati. Se piace o no lo decide il voto cieco di Jfs.

**Post-elaborazione CPU, dichiarata tale** (CLAHE sulla luminanza in Lab con clip 2,5 e griglia 8×8, poi nitidezza con maschera sfocata 1,6/−0,6; nessun Kaggle): sulla v2 porta contrasto RMS a 0,214, colori a 77, densità dei bordi a 0,146 e separazione a 0,193, cioè dentro o vicino all'intervallo degli AP. Sulla v3 s0,6 porta i bordi a 0,25, sopra qualunque AP letto, segno che amplifica il rumore. Attenzione: le misure scelte premiano contrasto e bordi, e CLAHE e nitidezza sono il modo più semplice di alzarli senza che l'immagine migliori. È un possibile aggiustamento dei numeri e non prova una mappa più bella.

**Con gli strati marcati** (v3, seme 0): contrasto della griglia 1,67-1,89, contrasto RMS 0,128-0,130, bordi 0,081-0,105, colori 43-54: gli strati gonfiano come nella v2 (§13 bis).

**Conclusione onesta.** Sul dettaglio della pittura il secondo giro Kaggle costa 30 minuti di GPU e non sposta le misure verso gli AP. La leva che le sposta è locale e gratuita (CLAHE più nitidezza) ma da giudicare a occhio. Voto cieco a quattro (`confronto-cieco-ABCD.png`: v2 e v3 s0,6, ciascuna con e senza post-elaborazione, ordine mescolato, chiave a parte).

## 15. Voto cieco di Jfs e strati sulla scelta (18/12, 23:50 UTC)

Voto cieco a quattro (§14): Jfs preferisce la **B**, che dalla chiave risulta la v3 con ControlNet 0,6, seme 0, **con CLAHE e nitidezza**. Non è la pittura più vicina agli AP sulla maggior parte delle misure (la v3 pura è più scura e piatta della v2), ed è la versione su cui il filtro ha amplificato di più il rumore (densità dei bordi 0,25 contro 0,08-0,15 degli AP). È un voto per l'aspetto; dove gli AP e Jfs divergono lo scrivo.

Sopra la B ho applicato gli stessi strati della Stanza della Corona (griglia marcata predefinita, contorno dei muri, coordinate, cinque chiavi con legenda, scala, bussola): `strati_da_mappa.py` ora scala la larghezza dei tratti con quella dell'immagine (1024 px contro 768).

Misure separate, riquadro della mappa, contro gli AP:

| Misura | AP | Pittura v3 s0,6 | + CLAHE e nitidezza (la B) | B + strati |
|---|---|---|---|---|
| Saturazione | 0,10-0,48 | 0,405 | 0,355 | 0,357 |
| Valore | 0,49-0,77 | 0,389 | 0,524 | 0,515 |
| Contrasto RMS | 0,17-0,22 | 0,083 | 0,212 | 0,232 |
| Colori al 90 % | 56-92 | 35 | 96 | 93 |
| Densità dei bordi | 0,08-0,15 | 0,048 | 0,251 | 0,269 |
| Separazione muro/pavimento | 0,21-0,25 | 0,083 | 0,150 | 0,152 |
| Contrasto WCAG della griglia | 1,01-1,10 | 1,09 | 1,05 | 1,30 |

Lettura: gli strati cambiano poco la B perché la pittura è già ad alto contrasto e ad alta densità di bordi; il guadagno sta tutto nella post-elaborazione, dichiarata (parametri in `PARAMETRI-P4.json`). Sulla griglia, a differenza della Stanza della Corona sulla v2 (1,89), qui il contrasto è 1,30: la trama dipinta ha giunti scuri che somigliano alle linee della griglia e la distinguibilità cala, anche se a vista (`zoomB.png`) la griglia si legge per il nucleo chiaro. Se serve di più, si può ispessire il nucleo chiaro o dare alla griglia un colore diverso dai giunti: non l'ho fatto senza chiedere.

Cosa resta aperto: una sola mappa e un solo voto; il filtro amplifica il rumore; le chiavi d'area sono scritte a mano nello script; la licenza dei pesi e il gate di uscita non sono passati.

## 16. Griglia di colore diverso dai giunti, prova sulla B (19/12, 00:00 UTC)

Jfs sceglie su card la griglia di un colore che non sta nella pittura. `strati_da_mappa.py … ciano` disegna il nucleo ciano (70, 225, 235) largo 3 px con un contorno scuro di 6 px (scalati con la larghezza), sopra la B; il pavimento dipinto è giallo-oliva e blu-grigio, i giunti sono scuri.

**Correzione di una misura precedente.** Il «contrasto WCAG linee-centro» usato nei §13-15 è uno stimatore sulla fase della griglia, che campiona anche il contorno scuro e il nucleo insieme: sottostima il contrasto di una griglia a doppio tratto (diede 1,30 sulla B e 1,89 sulla Stanza della Corona v2, e 1,10 per il ciano che a vista si legge molto bene). Il confronto con gli AP (1,01-1,10) è lecito solo per le loro griglie, dove le posizioni non sono note. Per le nostre le linee stanno in posizioni note del JSON, quindi la misura diretta è questa (mediane dei pixel del nucleo, dei centri delle caselle, e del 10 % più scuro del pavimento, cioè i giunti dipinti):

| Griglia sulla B | Nucleo (RGB) | Contrasto di luminanza nucleo/pavimento | ΔE2000 nucleo/pavimento | Contrasto nucleo/giunti | ΔE2000 nucleo/giunti |
|---|---|---|---|---|---|
| Senza griglia (pittura B) | 144/132/107 | 1,09 | 3,3 | 5,41 | 41,5 |
| Marcata (nucleo chiaro) | 237/226/189 | 3,09 | 28,0 | 15,39 | 85,0 |
| Ciano | 75/217/225 | 2,35 | 36,8 | 11,69 | 73,7 |

Lettura: la marcata aveva già un contrasto di luminanza di 3,09 con il pavimento, quindi la lettura «la griglia si distingue meno sulla B» dei §14-15 era in parte un artefatto dello stimatore. La differenza reale è di colore: il ciano è più lontano dal pavimento (ΔE 36,8 contro 28,0) e da qualunque tinta della pittura, ma ha meno contrasto di luminanza (2,35 contro 3,09). Il ciano non somiglia ai giunti né a nulla di dipinto; il prezzo è che si stacca dall'aspetto degli AP, che hanno griglie quasi dello stesso tono del pavimento. Misure della pittura e degli strati restano quelle del §15 (contrasto RMS 0,221, colori 103, bordi 0,267, separazione 0,146 con la griglia ciano: lo strato non le sposta).

Le tre opzioni di griglia (marcata, ciano, AP) restano nello script. Quale sia lo stile predefinito della B lo decide Jfs a vista.

## 17. Standard scelto, filtro morbido, muri in texture (19/12)

Jfs il 19/12 (06:58 UTC): la versione di sinistra, cioè la B con filtro forte, strati e griglia bianca marcata, diventa lo standard delle mappe dipinte, «un pochino più brillanti» degli AP. I parametri stanno in `PARAMETRI-P4.json` alla chiave `standard_mappe_dipinte`; il flusso in `skills/rumblingstone-mapmaking/references/hero-map-comfyui.md`.

Prove fatte il 19/12 sulla stessa pittura (B, scala 0,6, seme 0), misurate contro le cinque pagine AP (stesso metodo dei §13-16). Come «distanza» uso una somma che ho inventato: per ognuna delle sei metriche (saturazione, valore, RMS, colori, bordi, Otsu) lo scarto dall'intervallo AP diviso il centro dell'intervallo. Vale solo per confrontare queste varianti fra loro.

| Variante | Saturazione | Valore | RMS | Colori | Bordi | Otsu | Distanza | Dentro su 6 |
|---|---|---|---|---|---|---|---|---|
| Intervallo AP | 0,10-0,48 | 0,49-0,77 | 0,17-0,22 | 56-92 | 0,08-0,15 | 0,21-0,25 | | |
| Pittura v2, senza strati | 0,355 | 0,519 | 0,096 | 35 | 0,021 | 0,134 | 1,51 | 2 |
| **Standard: forte + strati** | 0,357 | 0,515 | 0,232 | 93 | 0,269 | 0,152 | 1,36 | 2 |
| Forte + strati + muri in mattone | 0,360 | 0,507 | 0,231 | 88 | 0,257 | 0,169 | 1,17 | 3 |
| Morbido + strati | 0,352 | 0,493 | 0,183 | 68 | 0,181 | 0,136 | 0,59 | 4 |
| Forte, grana attenuata, strati e muri al 45 % | 0,346 | 0,511 | 0,212 | 78 | 0,183 | 0,159 | 0,51 | 4 |

Lettura. La distanza dagli AP scende solo davvero se si toglie la grana, e il prezzo si vede: la versione attenuata è più morbida e meno nitida. A vista Jfs preferisce la forte, e questo resta il metro d'aspetto (ADR-0093). Il residuo dello standard è dichiarato: bordi 0,269 contro un massimo AP di 0,15, RMS 0,232 contro 0,22, separazione 0,152 contro 0,21. Nessuna delle varianti raggiunge la separazione degli AP.

**Muri e pavimento.** La separazione di Otsu non sa dove sono i muri. Con la maschera esatta del JSON (14 celle muro, righe 01-02, contro 116 di pavimento) la differenza fra muro e pavimento nella pittura sola è di luminosità 0,083, bordi 0,005, grana 0,023: quasi solo tono. Le due texture che si vedono nella pittura (lastre grigio-blu a destra e a sinistra, giallastre al centro) sono tutte pavimento. Con lo strato `muri` (tessera CC0 `castle_brick_07`, `scripts/texture-cc0`) salgono a 0,192, 0,032 e 0,120 a piena opacità, e a 0,132, 0,028 e 0,067 con il 45 % sul dipinto. La tessera rossa a piena opacità copre i muri dipinti, che a vista sono migliori: lo strato resta un'opzione, non lo standard. Non ho misurato la stessa differenza sulle pagine AP.

`misura_muri_pavimento.py` calcola queste differenze. Scarti: una sola mappa, un solo voto cieco a quattro più i confronti a due di Jfs, filtri scelti guardando le stesse metriche con cui si valutano (rischio di taratura dichiarato).

## 18. Gate sugli oggetti, chiavi d'area dal JSON, gate di uscita (19/12)

**Posizione degli oggetti.** `gate_oggetti.py` dà a ogni casella un punteggio di salienza (bordi, deviazione locale, distanza di colore dal pavimento) e chiede che le 34 caselle oggetto del contratto JSON della Stanza della Corona abbiano un punteggio più alto delle 82 libere (AUC almeno 0,80, richiamo sulle prime 34 almeno 0,60: soglie scritte prima di misurare). Passano tutte le 17 immagini provate (v2 e v3, tutte le scale e i semi): AUC 0,92-0,998, richiamo 0,76-0,94. Il controllo negativo, con gli stessi oggetti spostati di 3 colonne e 4 righe, dà AUC 0,44-0,49 e viene bocciato 5 volte su 5. Limite: il gate vede che nella casella c'è qualcosa, non che sia l'oggetto giusto; e il Canny di partenza porta già i contorni dei glifi, quindi il risultato è anche merito del ControlNet. Gli oggetti sbagliati restano un confronto a vista.

**Chiavi d'area.** `chiavi_da_json.py` produce le chiavi dal contratto: un gruppo per simbolo, numerate in ordine di lettura, con testo da `simboli_locali` o dalla legenda universale. Sulla Stanza della Corona escono 9 chiavi, al posto delle 5 scritte a mano. `strati_da_mappa.py … --json CONTRATTO.json` le usa e allarga la fascia in basso.

**Gate d'uscita.** `GATE-USCITA-LICENZE.md`: le immagini non escono, con due caselle aperte. La più concreta: il prompt della pittura diceva «Paizo adventure path style», un nome di editore come riferimento di stile; va tolto prima di ogni uscita. Misura di quanto il prompt incida sull'aspetto: non fatta, e non rilancio Kaggle senza via.

## 19. Seconda esecuzione con le due correzioni del gate d'uscita (19/12)

La v4 (`kaggle/v4-1024`) è la v3 con il prompt senza «Paizo adventure path style» e con il ControlNet originale di `diffusers` (dataset Kaggle privato `rs-r288-controlnet-canny-sdxl`, fp16 sha256 b2e7d392…, uguale all'`lfs.oid` letto da Hugging Face il 19/12, licenza openrail++ sulla scheda del modello). Lanciata il 19/12 alle 16:28 UTC, completa prima delle 18:01, sha dei tre file controllati dal kernel (tutti veri).

**Esito: le nove immagini sono identiche pixel per pixel alle nove della v3** (differenza massima 0 su tutti i semi e le scale controllati). Due spiegazioni, tutte e due misurate: il prompt è di 109 token CLIP e il tokenizer ne legge 77, quindi tutto da «dark solid rock walls» in poi, nome dell'editore compreso, non è mai arrivato al modello; e i pesi del mirror hanno lo stesso sha256 dell'originale. Le misure contro gli AP dello standard restano quelle del §17 (saturazione 0,357, valore 0,515, RMS 0,233, colori 93, bordi 0,269, Otsu 0,152; distanza 1,37) e il gate sugli oggetti dà gli stessi numeri.

Conseguenze. Le due caselle aperte di `GATE-USCITA-LICENZE.md` sono chiuse (nome fuori dal prompt, originale al posto del mirror) e l'aspetto approvato da Jfs non cambia: le immagini già votate valgono. Resta un difetto vero del prompt: mezza descrizione (porte di legno, struttura dell'angolo, texture pittorica, stile) non viene mai letta. Accorciarlo o passare la seconda parte all'encoder di SDXL cambierebbe le immagini e va confrontato con un voto cieco di Jfs; non l'ho fatto e non lancio Kaggle prima del prossimo slot.

## 20. Prompt da 77 token: v5 contro v3 (19/12)

Per la scoperta del §19 (il prompt della v3 era troncato a 77 token) la v5 (`kaggle/v5-1024`) usa un prompt che ci sta e tiene le parti prima perse: porte di legno, struttura degli angoli, texture pittorica, contorni a inchiostro, stile da cartografia. Lanciata il 19/12 alle 20:32 UTC (più di 4 ore dopo il Drappo delle 16:29), completa prima delle 21:18, sha dei tre file veri. Pesi, semi, scale e passi identici alla v4: cambia solo il testo del prompt.

Misure sul seme 0, scala 0,6, con lo stesso filtro forte e gli stessi strati (intervallo AP: saturazione 0,10-0,48, valore 0,49-0,77, RMS 0,17-0,22, colori 56-92, bordi 0,08-0,15, Otsu 0,21-0,25):

| | Saturazione | Valore | RMS | Colori | Bordi | Otsu | Distanza | Dentro su 6 |
|---|---|---|---|---|---|---|---|---|
| v3, standard | 0,357 | 0,515 | 0,233 | 93 | 0,269 | 0,152 | 1,37 | 2 |
| v5 | 0,402 | 0,515 | 0,248 | 91 | 0,253 | 0,205 | 1,06 | 3 |

La v5 è un po' più satura e un po' più vicina agli AP sulla separazione (Otsu 0,205 contro 0,152), ma l'RMS esce dall'intervallo (0,248 contro un massimo di 0,22); la pittura da sola ha valore 0,404, dentro l'intervallo della v3 (0,34-0,46). Il gate sugli oggetti passa 5 su 5 (AUC 0,95-0,99). Valgono le avvertenze di §17: la distanza è una somma inventata, il filtro è tarato sulle stesse metriche, una sola mappa, un solo seme. **Lo standard resta la v3 finché Jfs non sceglie** con il voto cieco a due (`uscite-v5/confronto-cieco-A-B.png`, chiave in `CHIAVE-NON-MOSTRARE.json`).

## 21. Voto su v3 e v5, colori della v3 sulla v5, nuovo standard (21/12)

Jfs sul voto cieco del 19/12: la v5 ha più dettagli, ma il verde del pavimento non gli piace, e chiede la v5 con i colori della v3 (6:13 UTC). `trasferisci_colore.py` tiene la luminosità della v5 e i canali a e b di Lab della v3, sfocati di 6 px: stesse misure della v5 pura (saturazione 0,351, valore 0,536, RMS 0,250, colori 90, bordi 0,254, separazione 0,206, distanza 1,08), pavimento giallo-grigio. Gli angoli in alto, dove le due pitture disegnano cose diverse, escono pallidi e rosati; chiede (6:23) di prenderli dalla v3 per confrontare alla pari. `composita_muri.py` copia le celle muro del JSON dalla v3. Risultato (saturazione 0,353, valore 0,532, RMS 0,250, colori 90, bordi 0,257, separazione 0,204; distanza 1,11 contro 1,37 della v3, 3 metriche su 6 dentro l'intervallo AP).

Alle 6:26 Jfs sceglie a vista il pannello della composita: **nuovo standard delle mappe dipinte**, al posto della v3 con filtro forte del §17. I passi stanno in `PARAMETRI-P4.json` (`standard_mappe_dipinte`). A vista la composita ha più dettaglio sulle lastre ma il pavimento è più grigio e con una banda scura al centro, colonne D-F righe 04-09, che nella v3 non c'è: il voto è suo e lo registro com'è.

Avvertenze. Le misure sono quelle di una sola mappa e di un solo seme; la distanza è la somma inventata del §17, e la composita sta a 1,11 contro 1,06 della v5 pura: la scelta di Jfs non è il minimo sulle misure, è la sua preferenza. Il colore e i muri vengono dalla v3 solo perché le due pitture hanno la stessa pianta (stesso Canny): per un'altra mappa vanno rifatti i passaggi.

**Rifare lo standard con un comando (21/12).** `python3 scripts/dm.py mappa-dipinta` esegue ora i passi di questo paragrafo e dei §17-20: `prepara`, `pittura` (stampa il comando Kaggle, spinge solo con `--lancia` e a quattro ore dall'ultima richiesta del progetto), `cpu` (colore, muri, contrasto, strati), `misure`. I numeri sono in `PARAMETRI-P4.json`, chiave `standard_mappe_dipinte.eseguibile`; il passo per passo in `docs/how-to/GUIDA-MAPPA-DIPINTA.md`. Misurato il 21/12 sulle pitture del 19/12 con OpenCV 5.1.0.95: colore, muri, contrasto e strati dànno gli stessi byte degli script (differenza massima 0). Limiti: la pittura su Kaggle resta manuale, il voto è di Jfs, il gate d'uscita sulle licenze non è nel comando, e la composita vale per la sola Stanza della Corona.

Una correzione ai numeri di questo paragrafo. Quelli dichiarati sopra (RMS 0,250, bordi 0,257, separazione 0,204) sono dell'immagine con gli strati ritagliata alla scacchiera (margine di 54 px): rifatti, escono uguali alla terza cifra. `misure` su `3-contrasto.png`, cioè senza strati, dà saturazione 0,354, valore 0,542, RMS 0,230, colori 94, bordi 0,2354, separazione 0,212. Gli script originali, con la stessa versione di OpenCV, danno gli stessi 0,212 sulla stessa immagine: la differenza viene dall'immagine misurata. Il gate sugli oggetti della composita, che questo paragrafo non riportava, dà AUC 0,849 e richiamo 0,62 su `3-contrasto.png` e 0,865 e 0,71 sul ritaglio con gli strati: passa, con meno margine delle pitture pure (0,92-0,998).

