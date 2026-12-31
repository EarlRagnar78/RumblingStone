# PIANO — Uno standard solo per i dati delle creature e per la stampa dei booklet

> **Stato**: 🟡 quasi chiuso (riconciliato il 2026-12-21 e riletto il 2026-12-24, nodo R-056). Fatti: A1-A3, I3, I6 (chiuso dal giudice dell'impaginazione, [ADR-0187](adr/ADR-0187-il-giudice-dell-impaginazione-ha-tre-strati.md)), VOL-1 a VOL-3, la misura in CI di 22 booklet. ADR-0133 accettata il 2026-12-22 (Jfs). D2, I1, I5 e A4 non perseguiti e V3 fuori piano (scelta del coordinatore, 2026-12-22, reversibile). I2 torna parziale (vedi la casella). Residui dichiarati in «Cosa resta il 2026-12-21»; le scelte di stampa in vigore sono in [RIFERIMENTO-STANDARD-DI-STAMPA](../docs/reference/RIFERIMENTO-STANDARD-DI-STAMPA.md) · **Classe**: C per il codice, K per i master da convertire
> **Nasce da**: la richiesta del DM del 2026-10-29, dopo la PR #295: *«uniformare tutti i master nel miglior template possibile […] e poi il miglior layout possibile per la stampa usando questo master di dati […] in una pipeline che azzera i glitch […] e sia misurabile e registri il miglioramento […] creando delle pipeline std e dei test concreti e reali e professionali che verifichino la correttezza, il miglioramento e l'aderenza agli standard professionali dell'editoria»*. Poi, sulla scheda di decisione: la #295 non si unisce, si rifà dentro questo standard (scelta B, «Fermarla»), e il layout si confronta con quello degli AP 3.5 e PF1e più apprezzati dalla community.
> **Decisioni collegate**: [ADR-0105](adr/ADR-0105-ogni-creatura-esce-nello-stesso-riquadro.md) (il riquadro unico, proposta, nella #295); [ADR-0020](adr/ADR-0020-edizione-da-stampa-su-un-secondo-binario.md) (la catena Typst); [ADR-0070](adr/ADR-0070-l-apparato-di-lavoro-non-va-in-stampa-e-ogni-pagina-si-stampa-una-volta.md) (l'apparato non va in stampa).
> **Misura riproducibile**: `python3 scripts/misura_stampa.py --tutti`, registro in [`docs/audit/stampa-booklet.json`](../docs/audit/stampa-booklet.json).

## Dove siamo

La #295 fa metà del lavoro: le creature escono in una forma sola. Restano tre
problemi.

1. **I numeri sono scritti due volte.** Nel master c'è il blocco
   ` ```statblocco ` e sotto ci sono le righe leggibili (Difesa, Attacco…) che
   ripetono gli stessi numeri a mano. Possono divergere. Oggi lo impedisce
   solo un confronto dei numeri fatto durante la conversione.
2. **Il layout esiste in tre copie.** Typst, HTML e Homebrewery implementano
   ognuno ogni elemento (riquadro, read-aloud, tabella, nota DM, figura).
   Colori, caratteri e spaziature sono ripetuti in tre posti, e le schede dei
   PG (`scheda-pg.typ`) hanno margini propri, non speculari.
3. **La stampa si misurava solo in parte.** Fino a questo piano la CI
   controllava che il libro compilasse, che l'apparato non finisse in stampa e
   che le righe non si sovrapponessero. Non misurava corpo minimo, immagini,
   font, gabbia, riquadri spezzati.

## Prima misura (A2, 2026-10-29)

`misura_stampa.py` compila i 17 booklet e ne legge il PDF.

| Misura | Esito |
|---|---|
| Font non incorporati | 0 in tutti i booklet |
| Corpo mediano del testo | 10 pt (9 pt le schede PG del Drappo) |
| Testo oltre la gabbia dei margini | 0, tranne il titolo di copertina del Ritorno alla Forgia (1) e le schede PG del Drappo (299: margini di 1 cm, non quelli del tema) |
| Testo sotto 7 pt | 1.255 righe in 7 booklet, quasi tutte etichette di mappe SVG rimpicciolite fino a 2,5-3,9 pt; nel Drappo anche le griglie a spaziatura fissa a 6,1 pt |
| Immagini sotto 300 dpi | 222, soprattutto nell'appendice mappe di ARC-07 (strati a 72 dpi) |
| Riquadri di creatura spezzati fra due pagine | 14 su 76 riquadri stampati (Terros, la Sentinella, Fra' Timoteo…) |
| Pagine con un'immagine di almeno un quarto di pagina | 0-26%; le mappe vettoriali non contano |

Note oneste sulla misura:
- La gabbia ammette 4 pt di sporgenza: è la punteggiatura che Typst appende al
  margine di proposito.
- Gli strati sfocati che Typst rasterizza sopra un'immagine a piena
  risoluzione non contano come immagini sgranate. Quelli a 72 dpi di ARC-07
  contano, perché sotto non c'è un'immagine buona. Non ho ancora guardato a
  occhio se si vedono stampati.
- La misura compila senza i font di sistema: con quelli, il ripiego per i
  glifi che i nostri font non hanno cambiava da una macchina all'altra e la CI
  contava 1-3 righe in più del portatile. Il fatto che i booklet ricorrano a
  font di sistema (FreeSans, Unifont, Inter compaiono nel PDF) è esso stesso
  un difetto da togliere in I1.
- Vedove e orfane, e i glifi mancanti, non si misurano ancora.

## Seconda misura (2026-10-29, dopo l'appendice)

| Misura | Prima | Dopo |
|---|---|---|
| Riquadri spezzati fra due pagine | 14 | 0 |
| Testo oltre la gabbia, schede PG del Drappo | 299 | 0 (gabbia di 1 cm) |
| Testo sotto 7 pt, schede PG del Drappo | etichette a 6,x pt | 0 |
| Pagine dei volumi DM | Notte 101, Resurrezione 145, Terros 59, Palio 64 | 101, 146, 60, 65 |

Il conto delle pagine cambia di una al massimo: l'appendice occupa quanto
tolgono le righe compatte. `pagine_con_immagine_decimo` (soglia 1/10 di
pagina) è registrata senza tetto; l'obiettivo ≥ 0,3 resta di I6.

Varianti di I6 su ARC07-NOTTE-E-ALBA, tutte senza peggiorare le misure con
tetto: base 101 pagine e interlinea 1,28; interlinea stretta 92 pagine e
1,08; box da leggere colorato senza riquadro 100 pagine. Le 8 coppie
cieche sono nella cartella condivisa, `standard-stampa/cieco-2026-10-29/`.

Voto cieco del DM (2026-10-29, `VOTO.json` nella stessa cartella):

| Variante | Scelta la base | Scelta la variante | Esito |
|---|---|---|---|
| Box da leggere colorato, senza riquadro | 4 | 0 | scartata: il box resta nel riquadro |
| Interlinea stretta 1,08 | 2 | 2 | non decisa: resta 1,30 |

Quattro coppie per variante sono poche: 4 a 0 ha probabilità 1/16 di uscire
a caso. Basta per tenere il libro di sempre, non per dire che la variante è
peggiore in assoluto. L'interlinea si potrà rimettere al cieco su un altro
booklet con più coppie; il guadagno sarebbe 9 pagine su 101.

## Terza misura (2026-10-29, dopo l'unione della #295)

La rimisura su main del thread delle schede ha trovato due difetti nati
dalla colonna stretta dell'appendice, e correggendoli ne è emerso un terzo.

| Misura | Su main dopo la #295 | Dopo la correzione |
|---|---|---|
| Titoli dei riquadri spezzati con il trattino, appendici dei 7 volumi | 23 | 0 |
| Colonne dell'appendice piene meno del 60% (ultima pagina esclusa) | 5 | 4 |
| Rimandi di pagina sbagliati (nuova misura, tetto 0) | 1 (Terros, «continua a pagina 60») | 0 |
| Impaginazioni che non convergono (ora fanno fallire la misura) | 0 | 0 |

Le 4 colonne che restano sotto il 60% sono colonne di destra seguite da una
scheda che non ci sta: continuarla nella pagina dopo vorrebbe dire
spezzarla a pagina girata, che il criterio WotC esclude. Le toglierebbe solo
un ordine diverso dall'alfabetico.

## Cosa resta il 2026-12-21

Riconciliazione dopo cinque settimane di fermo apparente: il piano era fermo
nel testo, non nel lavoro. Dal 13/11 sono entrati [ADR-0145](adr/ADR-0145-l-ordine-del-booklet-della-serata-si-misura.md)
(ordine e ruoli come cancello, segnalibri annidati, convergenza di typst),
ADR-0184 (carattere e fregio), ADR-0188 (tabelle come gli AP) e
[ADR-0187](adr/ADR-0187-il-giudice-dell-impaginazione-ha-tre-strati.md)
(giudice dell'impaginazione, corpo 10,8 pt, box «leggi» in tondo), che decide
il voto cieco di I6.

Fra il 22 e il 23/12 sono entrati anche il piè di pagina
([ADR-0197](adr/ADR-0197-il-pie-di-pagina-ha-la-targa-il-filo-d-oro-e-una-tinta-per-capitolo.md), R-335),
l'indice a titoli brevi con i rimandi alla pagina
([ADR-0198](adr/ADR-0198-l-indice-porta-titoli-brevi-e-i-rimandi-stampano-la-pagina.md), R-336),
i titoli tenuti col loro testo e stampati senza i segni del markdown (R-350,
R-355) e i simboli dei booklet
([ADR-0199](adr/ADR-0199-nei-booklet-da-stampa-pochi-simboli-e-il-rombo-solo-dove-serve.md), R-348).
Che cosa difende ognuna, e che cosa nessuna macchina controlla, sta in
[RIFERIMENTO-STANDARD-DI-STAMPA](../docs/reference/RIFERIMENTO-STANDARD-DI-STAMPA.md).
Queste regole valgono solo per la catena Typst.

Misura del 2026-12-21, su main `b78e2818` (quella di oggi è sotto la tabella):

| Misura | Esito |
|---|---|
| `misura_stampa.py --tutti --check` | verde, 22 booklet sotto i tetti; pagine ARC-07: volume d'arco 322, serata Notte e Alba 165 |
| `misura_distanza_pagine.py --volume --tutti --check` (testing) | **rosso: 46 misure sotto le soglie, in 12 booklet su 22** |
| Delle 46, per misura | S1 introduzioni di capitolo 14 · S2 chiavi del testo sulla mappa 9 · S3 descrizioni vicine alla mappa 10 · S4 appendice sulla regione 12 · S5 ritratto del PNG 1 |
| Serata Notte e Alba, la stampa del tavolo | 2 sotto soglia: S1 10 capitoli su 17 con introduzione, S3 nome 5% |

Rimisura del 2026-12-24, sul ramo dopo l'unione di main `457c78bb` (il ramo
non tocca codice, quindi vale anche per main):

| Misura | Esito |
|---|---|
| `misura_stampa.py --tutti --check` | verde, 22 booklet sotto i tetti; ARC-07: volume d'arco 320 pagine, serata Notte e Alba 163 |
| `misura_distanza_pagine.py --volume --tutti --check` | **rosso: 47 misure sotto le soglie, in 12 booklet** |
| Delle 47, per misura | S1 14 · S2 9 · S3 11 · S4 12 · S5 1 |
| Serata Notte e Alba | 3 sotto soglia: S1 8 capitoli su 17 con introduzione, S3 per codice 14%, S3 per nome 14% |
| Righe sotto 7 pt ancora ammesse dai tetti | Abbazia 102 (le prime, a pagina 5, sono etichette di una pianta: «NAVATA», «ABSIDE», 2,5-3,2 pt) · Palio 97 · Drappo DM 0 (era 29, dal 24/12) |

Non si chiude con un ✅: 47 misure sotto soglia sono lavoro vero, e le
introduzioni e le appendici sono prosa di gioco (`autore-prosa-gioco` con la
skill di stile), non impaginazione. Il piano dichiara quindi cosa resta e dove
va, invece di tenere caselle vecchie.

| Voce | Stato | Dove va |
|---|---|---|
| ADR-0133, scheda a due colonne | **accettata il 2026-12-22**: Jfs sceglie «Tenere» dopo la stampa di prova | chiuso |
| D2, I1, I5 (layout unico per tre renderer) | **non perseguiti** (coordinatore, 2026-12-22) | vedi «Non perseguiti» |
| V3, stampa di prova su carta | **fuori piano** (coordinatore, 2026-12-22) | azione di Jfs |
| A4, censimento dei tre renderer | **non perseguito**: serviva solo a D2, I1, I5 | vedi «Non perseguiti» |
| I2, corpo minimo nelle mappe | ARC-07 a zero righe sotto 7 pt; restano Abbazia, Palio e Drappo DM | residuo: `misura_stampa.py MANIFEST --dettaglio` dice quali righe |
| I4, schema delle creature | lo schema c'è (`statblock.schema.json`, ADR-0021) e l'esportatore genera la parte leggibile (`accosta_parte_leggibile`); la migrazione di tutto il Bestiario non è misurata | da misurare, non dichiarata fatta |
| I7, schede PG nel tema comune | `scheda-pg.typ` importa il tema; margini e corpo propri | residuo minore, fuori dalla stampa a breve (Drappo non si stampa, Jfs 27/11) |
| VOL-4, booklet centrato sulla serata | consegnato (Notte e Alba 163 pp.), 3 misure sotto soglia | prosa di gioco: nodo con `autore-prosa-gioco` |
| VOL-5, promozione a stable | **non si può**: il passo del volume è rosso | dopo le 47 misure, 14 giorni e 10 corse |

### Non perseguiti (scelta del coordinatore, non di Jfs, 2026-12-22)

- **D2, I1, I5 e A4.** La stampa passa da un solo renderer, Typst
  ([ADR-0020](adr/ADR-0020-edizione-da-stampa-su-un-secondo-binario.md)); HTML
  e Homebrewery si generano dallo stesso markdown
  ([ADR-0003](adr/ADR-0003-markdown-master-layout-generati.md)). Le misure con tetto
  in CI coprono già il PDF, che è ciò che si stampa. Resta vero che HTML e
  Homebrewery hanno uno stile proprio, e dal 23/12 non applicano le regole di
  indice, piè, simboli e separatore: **si riapre** se uno dei due viene usato
  al tavolo e diverge dal PDF in modo che pesa, o se si aggiunge un secondo
  formato di stampa. Riaprire vuol dire rimettere le quattro caselle qui e
  aprire un nodo nel piano master.
- **V3.** La stampa di prova su carta è un'azione di Jfs fuori dal piano: il
  piano non la aspetta. Se la stampa mostra un difetto, si apre un nodo.

Jfs non ha scelto su questi punti: se cambia idea si riaprono.

## Decisioni proposte

- **D1. Dati una volta sola.** La creatura diventa un dato con uno schema, come
  già le schede dei PG in `PG/schede/*.yaml`. Lo schema copre 3.5 e PF1e
  (BMC/DMC, Percezione), capacità, incantesimi, tattiche, fonte e marcatori di
  canone. Le righe leggibili si generano dal dato.
- **D2. Un layout, tre uscite** _(non perseguita, 2026-12-22)_. Il markdown diventa una rappresentazione
  intermedia di elementi tipizzati. I tre renderer partono da quella. Colori,
  caratteri e misure stanno in un solo file di token letto da Typst e dal CSS.
- **D3. Varianti di layout misurate.** La pipeline scarta le varianti con
  errori misurabili. Fra quelle senza errori sceglie il DM alla cieca, come per
  la prosa.
- **D4. Un registro.** Ogni booklet ha i suoi tetti di stampa in git, che
  scendono soltanto. ✅ attuato con `docs/audit/stampa-booklet.json`.
- **D5. Dove sta la scheda intera** (decisa dal DM il 2026-10-29, scelta
  «Appendice»): le schede intere delle creature vanno in un'appendice in fondo
  al volume, come in *Red Hand of Doom*. Nell'incontro restano una riga con il
  rimando alla pagina e la **tattica di quell'incontro**: se un PNG cambia
  tattica nel tempo, o lo si incontra in stanze o luoghi diversi, ogni
  incontro porta la sua. Cambia ADR-0105, che oggi mette il riquadro intero a
  ogni comparsa. Dal confronto con Paizo, arrivato dopo la decisione: *Burnt
  Offerings* non usa l'appendice ma un ibrido. La scheda intera sta alla prima
  comparsa del PNG unico, poi c'è «vedi pagina N», e il Bestiario in fondo
  serve solo ai mostri nuovi. Anche lì la tattica sta nell'incontro.

## Fase 1 — Audit

- [x] **A1** I riferimenti: gli AP 3.5 e PF1e più premiati e più citati per
  l'impaginazione, e 15 criteri misurabili (C1-C15). Ricerca nella cartella
  condivisa `standard-stampa/RIFERIMENTI-AP.md`; Reddit e archive.org erano
  chiusi dal proxy.
- [x] **A2** La prima misura di stampa dei 17 booklet, in CI con i tetti.
- [x] **A3** Il confronto con le pagine degli AP di riferimento. Lato Paizo
  fatto il 2026-10-29 (thread «Confronto layout con gli AP»): cinque pagine
  ciascuno della Player's Guide di CotCT e di cinque moduli Free RPG Day,
  tutti PDF gratuiti, tenuti fuori dal repo. Contro ARC-07 Notte e Alba,
  Paizo ha il corpo a 8,5 pt contro 10, l'interlinea a 1,41 contro 1,30, circa
  30 righe per colonna contro 26,5, le schede allo stesso corpo del testo
  contro 9,5-10, e soprattutto 0,7 pagine con un'illustrazione grande contro
  0,09. Sotto 7 pt Paizo ha solo fregi, marchi e licenza, quindi la soglia
  regge. Sono moduli, non volumi di AP, e cinque pagine sono poche.
  Dettaglio in `standard-stampa/CONFRONTO-AP-2026-10-29.md` nella cartella
  condivisa. Lato WotC, solo schede (stesso giorno): le 100 schede della Web
  Enhancement di *Red Hand of Doom* (caricata dal DM il 2026-10-18) contro
  ARC-07 col riquadro nuovo. Corpo 9 pt uguale, densità per pagina uguale;
  interlinea 1,11 contro 1,24; **righe della scheda da 46 caratteri (Paizo
  31-45) contro 106 nostre**; schede spezzate 3 su 100, sempre con
  «(encounter continues on page N)», contro 14 su 76 senza rimando. Dettaglio
  in `standard-stampa/CONFRONTO-WOTC-2026-10-29.md`. Resta fuori la prosa
  WotC: web.archive.org, drivethrurpg e dmsguild sono chiusi anche dai thread
  nuovi. Poi, alle 15:05, 18 pagine interne della copia di *Red Hand of Doom*
  del DM: testo a 9,75 pt, interlinea 1,10, 61 caratteri per riga (noi 10 pt,
  1,30, 59), circa 4.650 caratteri per pagina (noi 3.570). Il box da leggere
  è corsivo colorato nel testo, senza riquadro (14,5% del testo). Immagini:
  con la soglia di ¼ di pagina WotC 0,06 contro noi 0,09, con la soglia di
  1/10 WotC 0,50 contro noi 0,18. Nel libro le schede intere stanno
  nell'appendice; nell'incontro c'è una riga sola col rimando.
  Infine, lo stesso giorno, un AP Paizo intero comprato dal DM, *Burnt
  Offerings* (100 pagine, 3.5), misurato tutto al posto dei campioni
  gratuiti. Testo a 9 pt, interlinea 1,33, 63 caratteri per riga, circa
  4.350 caratteri per pagina, niente sotto 7 pt: il campione dei moduli
  (8,5 pt e 1,41) non rappresentava l'AP. Il box da leggere è sans marrone
  nel testo, senza riquadro (12%). Le righe della scheda sono da 31-34
  caratteri, e la tattica sta sempre nell'incontro, anche sotto la riga col
  rimando. Ci sono 15 schede intere negli incontri dove il PNG unico si
  combatte e 6 nel Bestiario in fondo, solo per i mostri nuovi. Altre 28
  righe rimandano al Monster Manual, al Bestiario o a una scheda
  precedente. Si spezzano 9 schede su 15, 3 a pagina girata e senza
  «continua»; 8 su 15 hanno accanto il ritratto del PNG. Con lo stesso
  metodo raster su tutti e due, Paizo ha il 24% di pagine con
  un'illustrazione di almeno ¼ e il 40% con una di almeno 1/10, con il 17%
  di area illustrata. ARC-07 ha 10%, 17% e 5,7%. Dettaglio in
  `standard-stampa/CONFRONTO-PAIZO-AP-2026-10-29.md`.
- ⏹ **A4** _(non perseguito, vedi sopra)_ Il censimento degli elementi di layout nei tre renderer e delle
  forme dei dati (Bestiario, master, PG, Drappo PF1e).

## Fase 2 — Implementazione, a PR piccole

- ⏹ **I1** _(non perseguito, vedi sopra)_ File dei token di stile, letto da Typst e dal CSS. La misura deve
  restare uguale.
- [~] **I2** _(riaperto in parte il 2026-12-24: Abbazia, Palio e Drappo DM hanno ancora righe sotto 7 pt, vedi «Cosa resta»)_ Le etichette delle mappe non scendono sotto il corpo minimo: la
  scala della figura decide la dimensione delle etichette nel renderer.
  Fatto con la #298 e ADR-0106: ogni mappa del repo ha la pianta in stampa
  (`rendered-stampa-pianta/`, scritte a 7,4 pt, niente filtri) e i booklet
  usano solo quella. Nei tre volumi di ARC-07 le righe sotto 7 pt passano da
  217/256/217 a 0.
- [x] **I3** Il riquadro che si spezza ripete la testata con «(continua a
  pagina N)», come fa WotC, oppure passa intero alla colonna dopo quando è
  più corto di una colonna. Fatto nella #295 insieme a D5: le schede intere
  stanno nell'appendice delle creature, in ordine alfabetico, e una scheda
  più corta di una colonna non si spezza mai. Una più lunga ripete il nome
  con «(segue)» in testa e chiude con «continua nella colonna accanto» o
  «continua a pagina N»; se è più lunga di due colonne parte da una pagina
  pari, così non si spezza a pagina girata. Nell'incontro resta una riga con
  GS, CA, pf, il rimando alla pagina della scheda e la tattica di quel
  momento. I volumi dei giocatori tengono le schede dove compaiono
  (`"schede": "qui"` nel manifest).
- [ ] **I4** Schema della creatura e generatore delle righe leggibili.
  Migrazione a lotti: ARC-07 e il Bestiario, poi il resto.
- ⏹ **I5** _(non perseguito, vedi sopra)_ Rappresentazione intermedia e renderer unici, un elemento alla
  volta, con il confronto visivo delle pagine.
- [x] **I6** _(chiuso il 2026-12-18 da ADR-0187: voto cieco del fascicolo 3, default corpo 10,8 pt e box «leggi» in tondo, scelto da Jfs su card; la scheda in colonna e le tabelle da ADR-0133 e ADR-0188)_ Varianti di layout e scelta alla cieca del DM. Dal confronto
  di A3: il corpo resta a 10 pt; si provano le schede a 9 pt e l'interlinea
  a 1,35-1,4; `pagine_con_immagine` resta registrata senza tetto, con
  obiettivo ≥ 0,3. Dal lato WotC: una variante «scheda in colonna», un
  campo per riga e righe da 40-60 caratteri, contro il riquadro largo di
  oggi; le fasce colorate al cieco. Interlinea fra 1,10 (WotC) e 1,33
  (Paizo, AP intero): decide il cieco. Una variante del box da leggere senza
  riquadro, colorata, come fanno tutti e due gli AP. `pagine_con_immagine`
  misurata anche con la soglia di 1/10 di pagina, ed è lì l'obiettivo ≥ 0,3
  (Paizo 0,40, noi 0,17). Il divario viene soprattutto dal ritratto del PNG
  accanto alla sua scheda, che appartiene al lavoro delle immagini
  (ADR-0104). Criterio per le schede spezzate (modello WotC, deciso dal
  thread padre il 2026-10-29): nessuna scheda spezzata a pagina girata, e
  ogni scheda che si spezza porta il «continua».
- [~] **I7** Le schede PG del Drappo nello stesso tema. Prima parte nella
  #295: le etichette sotto 7 pt salgono a 7 pt e le schede si misurano con
  la loro gabbia di 1 cm (geometria `scheda`), quindi 0 righe fuori margine
  invece di 299. Resta da portarle nel tema comune.

## Lo standard del volume (blocco 1-bis della roadmap, 2026-11-10)

Domanda del DM del 2026-11-09: gli AP di carta hanno introduzione per capitolo,
mappe con le chiavi vicino alla descrizione, appendice su regione e PNG; quale
standard seguiamo e come lo misuriamo? Deciso dal DM: **schema Paizo come base,
schede in appendice come *Red Hand of Doom***. [ADR-0122](adr/ADR-0122-il-volume-segue-lo-schema-degli-adventure-path.md) (proposta).

- [x] **VOL-1** Misure S1-S5 sul PDF: `misura_distanza_pagine.py --volume`
  (estende lo script della distanza). Riferimenti misurati: *Burnt Offerings*
  intero e l'estratto di RHoD, chiavi delle mappe trascritte a vista in
  `esperimenti/standard-volume-2026-11-10/riferimenti/`. Soglie in
  `docs/audit/volume-booklet.json`; passo non bloccante in CI (testing).
- [x] **VOL-2** Misura dei 10 booklet del DM: 36 misure sotto soglia, nessuna
  chiave d'area sulle nostre mappe, nessuna appendice di regione
  ([RISULTATO](esperimenti/standard-volume-2026-11-10/RISULTATO.md)).
- [x] **VOL-3** Card al DM: dove va ogni contenuto dei booklet di oggi nella
  struttura nuova, prima di togliere qualcosa (richiesta del 2026-11-10).
  Le quattro card hanno la risposta del DM dal 2026-11-10 (prima opzione).
- [~] **VOL-4** _(consegnato come booklet di serata, ADR-0145 e le PR S1-S4 del 20/11; il 2026-12-24 Notte e Alba è a 3 misure sotto soglia)_ Una versione del booklet centrata sulla serata, che tiene il
  buono dell'attuale, misurata con S1-S5 e `misura_stampa` contro l'attuale.
- [ ] **VOL-5** _(bloccato: il passo del volume è rosso, 47 misure)_ Promozione a stable dopo le scelte del DM, 14 giorni e 10 corse.

## Fase 3 — Validazione

- [ ] **V1** Ogni PR mostra le misure prima e dopo; nessuna sale (la CI lo fa
  rispettare dal 2026-10-29).
- [ ] **V2** Confronto visivo pagina per pagina con la versione approvata.
- ⏹ **V3** _(fuori piano: azione di Jfs)_ Una stampa di prova di un fascicolo su carta, guardata dal DM.

## Cosa manca e cosa si assume

- Dove stampa il DM: si assume casa o copisteria, A4, senza abbondanza, RGB.
  Una tipografia chiederebbe abbondanza di 3 mm, CMYK e PDF/X.
- Formati: si assume A4; A5 c'è già nel tema per i libretti.
- Le pagine degli AP per A3: dal DM o dalle fonti legali che si raggiungono
  dall'ambiente.

## Righe sotto 7 pt (nodo R-056, 2026-12-24)

Il Drappo DM aveva 29 righe sotto 7 pt, tutte dalle griglie a spaziatura fissa
del tema; ora sono 0. Le regole stanno in `rumblingstone-editoria` §2:

- i blocchi FATTO, LETTURA, NOME e PORTE sono prosa con l'etichetta, in colonna
  con rientro sospeso;
- nessuna griglia scende sotto 7 pt (prima 5,5): oltre 61 celle (prima 78)
  scavalca le due colonne e porta con sé il titolo;
- dopo un riquadro largo il tema esegue `place.flush()`, così il testo che
  segue non lo supera.

`place.flush()` agisce solo dove c'è un riquadro largo, cioè Palio e Drappo DM:
il Palio resta a 68 pagine, il Drappo DM passa da 85 a 86 con la p. 23 quasi
vuota. Riquadri superati dal testo che li segue (main, senza la regola, con la
regola): Palio 1, 1, 0; Drappo DM 0, 1, 0.

Restano:

- due riquadri sopra il testo che li precede (Drappo DM p. 82, «Rigenerare»;
  Palio p. 12, «3. Struttura»);
- le scritte sotto 7 pt nelle mappe di Abbazia e Palio, che dipendono dallo
  standard delle mappe.

Jfs ha approvato le pagine il 2026-12-24. Il tetto delle righe piccole del
Drappo DM in `docs/audit/stampa-booklet.json` è 0.

