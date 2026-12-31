# ADR-0201 · I simboli delle mappe dicono chi, quanto è grande e da che parte si sale

**Stato**: proposta (2026-12-23)
**Data**: 2026-12-23
**Decisione-fonte**: commenti di Jfs sulle immagini delle mappe del 22 e 23/12.
**Rapporti**: applica [ADR-0048](ADR-0048-legenda-funzionale-fonte-unica.md) e [ADR-0083](ADR-0083-l-asse-delle-chiusure-si-ricava-dai-vicini.md). Non tocca i simboli nel testo dei booklet, che sono di ADR-0199. Nodo: R-346.

## Contesto

Sulle mappe di Hammerfist difensori e orda erano cerchi colorati uguali fra loro, le creature grandi non si distinguevano dalle Medie, le scale non dicevano da che parte salgono e le scritte coprivano i segnalini. Il DM doveva tornare al testo per sapere che cosa aveva davanti. Cambiare il renderer per tutti cambiava tutte le SVG del repo, e Jfs non ha visto il prima e il dopo delle mappe diverse dalla H3-1.

## Decisione

1. **Lo stile si accende mappa per mappa** con la riga `@stile simboli` nel blocco della griglia. Senza, la mappa passa da `render_map_classico.py` e `render_map_classico_pianta.py`, copie congelate del renderer di prima: l'SVG resta byte per byte quello di prima (`validate_maps.py`). Le copie non si modificano e si cancellano quando tutte le mappe sono passate. Fa eccezione la legenda da stampa a più fogli del punto 11: `render_map_classico_pianta.py` la porta perché vale per tutte le mappe, e i fogli che stavano in una pagina restano identici.
2. **La casella è di 1,5 m.** Una creatura Media occupa 1 casella, una Grande 4 (2×2), una Enorme 9 (3×3), anche sulle mappe a 3 m per quadretto, che disegnano una griglia fine e lo scrivono nella riga di scala. La taglia viene dalla scheda.
3. **I numeri di una schiera vengono dal testo** (`@forze`), non dall'area colorata.
4. **I nostri hanno il segnalino dorato con due lettere**, l'orda un rombo rosso col segno del tipo, i capi nominati un rombo nero col nome, le Cantatrici la nota.
5. **Le scale si disegnano in convenzione architettonica** (gradini e freccia; chiocciola per le scale chiuse); dove il dato non dice il verso lo scrive `@sale`.
6. **Torrette, porte, camminamenti, quote a fasce, balista, catapulta e soffio a linea o a cono hanno il loro disegno.** Balista 1,5 m, catapulta leggera 3 m, pesante 4,5 m (testo PF1e che riprende il 3.5, https://aonprd.com/Rules.aspx?ID=310; la pagina dell'SRD 3.5 non era raggiungibile).
7. **Le scritte si posano da sole** nelle posizioni candidate di Christensen, Marks e Shieber (1995), senza casuale (`scripts/posa_etichette.py`).
8. **Quello che la resa deve sapere sta nel dato della mappa**; la griglia resta la fonte per le regole.

9. **Il nord si vede a occhio nudo** (richiesta di Jfs del 23/12: «la rosa dei venti con il nord, un simbolo per il nord e uno per il sud ben visibile»). `scripts/rosa_venti.py` disegna nel margine, mai sulle caselle, una rosa con N, E, S, O (ovest = O, punta nord rossa) e le scritte «NORD» e «SUD» sui bordi che il dato `@north` indica. Le lettere sono l'1,8% del foglio (15 px al minimo): a 190 mm utili di un A4 restano sopra i 3 mm. Il foglio si allarga, la griglia non si muove. Il nord in alto resta la convenzione quando la mappa lo consente; i manuali di cartografia consigliano un segno semplice e non sovrapposto al disegno (https://mgimond.github.io/Spatial/good-map-making-tips.html). Una norma specifica per le mappe da gioco non è stata trovata.
10. **Una mappa lunga si divide in tavole.** `@tavola nome ; righe ; testo` e `render_map_svg.py --tavole` danno una SVG per tavola, con coordinate comuni, rosa, NORD e SUD e la scala «7,5 m (5 caselle da 1,5 m)», più la legenda in un foglio a parte. Jfs ha approvato il 23/12 le due tavole della mappa 1 e il nome «campo avanzato» per le tende. Il taglio delle tavole in fogli A4 resta nello script di prova.
11. **In stampa nessuna scritta scende sotto i 7 pt, anche con decine di voci.** La legenda pianta che non entra in una pagina passa a due colonne e a più fogli (`_legenda.svg`, `_legenda2.svg`, …, `scripts/legenda_pagine.py`); se entra, il foglio resta byte per byte quello di prima. La mappa con le fasce al margine ricalcola il corpo sul foglio allargato. La correzione sta nel renderer e vale per tutte le mappe; la soglia resta 7 pt. `validate_maps.py` e `validate_booklets.py` chiedono tutti i fogli.
12. **Una porta sotto un camminamento sta fra due muri.** Dove `@veste` disegna 🏰 ciò che per le regole è 🔳, `collaudo_mappe.py` conta quella casella come muro nel controllo `posa/nel-muro`. Senza la veste il rilievo resta.
13. **Una freccia di percorso arriva dove dice.** Con `@stile simboli`, `collaudo_mappe.py` boccia (`freccia/bloccata`) un `@path` che attraversa una casella non percorribile, taglia l'angolo di un muro o ha un segnalino nominato sulle ultime due caselle. L'oggetto pieno da cui la freccia parte si sta spostando e non conta.
14. **Un oggetto che il gioco sposta si dichiara.** `@spostabile c1-c2 ; motivo` (la statua davanti alla porta segreta): per il collaudo quelle caselle non murano la porta e non fermano la freccia. Il disegno non cambia. Senza un motivo la direttiva non vale.

## Alternative considerate

| Opzione | Esito |
|---|---|
| Stile nuovo per tutte le mappe | scartata: cambia le 328 SVG del repo prima che il DM le abbia viste |
| Condizioni sullo stile dentro un solo renderer | scartata: le differenze sono sparse in circa cinquemila righe e la prova «senza direttiva non cambia niente» non si potrebbe fare per costruzione |
| Libreria di posa delle etichette | nessuna messa al banco: resta da fare prima di accettare l'ADR (ADR-0192) |

## Le conseguenze

- Il repo porta due renderer finché restano mappe allo stile di prima: circa 2800 righe duplicate e congelate. Una correzione a un difetto del disegno di prima va fatta nella copia.
- La legenda resta una sola: un simbolo nuovo vuole il suo disegno anche nella copia e va in coda a `legend.yaml`, altrimenti sposta le celle del banco di `misura_resa.py`.
- Le SVG del repo non cambiano in questa PR. Accendere una mappa è una riga nel master e la rigenerazione della sua SVG, con il prima e il dopo davanti al DM.
- I segni nuovi compaiono per intero solo dove il master porta le direttive.
- `scripts/scheda-resa.json` misura le mappe allo stile di prima. Per le mappe accese i glifi ridisegnati vanno rimisurati, con l'ok del DM.

## La rosa sulle mappe di prima: proposta, non applicata

`rosa_venti.allarga` lavora sull'SVG finito e si può chiamare anche dalle copie congelate. Cambierebbero 255 SVG: 73 a pergamena, 73 a texture, 36 a pianta e 73 da stampa (le legende da stampa no). Serve l'ok di Jfs, con il prima e il dopo, in una PR sua.

## Quello che resta aperto

- Il DM approva mappa per mappa; la libreria di posa al banco; la sigla dei segnalini è piccola a stampa; sul cono in grigio si vede il contorno e poco il riempimento.
