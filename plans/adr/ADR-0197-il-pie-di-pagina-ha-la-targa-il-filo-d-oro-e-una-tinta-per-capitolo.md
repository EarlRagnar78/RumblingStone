# ADR-0190 — Il piè di pagina ha la targa antica, la bandella col filo d'oro e una tinta per capitolo

**Stato**: accettata (2026-12-22), Jfs ha scelto a voce sulle stampe di prova e su card
**Data**: 2026-12-22
**Decisione-fonte**: Jfs, 2026-12-22, thread «Tabelle a una colonna nei booklet»: variante C (booklet a sinistra, capitolo a destra), «metti la nostra targa antica come primario e poi gli altri», bandella «1: filo d'oro (nostra)»
**Rapporti**: supera in parte ADR-0189 (linguetta a sinistra, quadratini, medaglione, badge del numero, cinque colori); tocca `tema-rumblingstone.typ`, `export_booklet_typst.py` (`--fregio`, `--sigillo`, `--bandella`), `misura_stampa.py`; nodo R-335.

## Contesto

Sulle stampe di ADR-0189 Jfs ha trovato il numero di pagina poco visibile, il titolo in basso poco leggibile, il numero del capitolo ripetuto fra linguetta e bandella e i quadratini doppi rispetto alle parti. Ha chiesto un contenitore antico per il numero, nella colonna della linguetta, e una tinta per capitolo che valga per tutte le bandelle.

## Decisione

1. **Numero di pagina** in una targa antica disegnata nel tema (cuspidi, filo d'oro, gemme, tacche runiche), nell'angolo basso esterno di ogni pagina, a 5 mm dal bordo. Il piè alternativo si sceglie con `--sigillo`; autori e licenze in `scripts/typst/stemmi/CREDITI.md`.
2. **Bandella** con le estremità a cuspide e il filo d'oro, stessa famiglia della targa. Sulle sinistre porta il nome del booklet, sulle destre il capitolo senza il numero romano né il «§»; 9,5 pt in grassetto. Alternative con `--bandella`: piatta, coda di rondine, cartiglio.
3. **Linguetta** solo sulle destre, sempre alla stessa altezza, col numero del capitolo nel medaglione in alto e il titolo del volume; i quadratini non ci sono.
4. **Tinte**: dodici toni scuri, uno per capitolo, per linguetta, bandella e targa. Contrasto dell'avorio sul fondo almeno 7:1 (minimo misurato 7,09). L'undicesimo è il grigio, perché il rosso del primo gli era vicino.
5. `fregio=piede` è il default; `lunga`, `destra`, `entrambe` e `nessuno` restano.
6. `misura_stampa.py --check` esige il piè (`pagine_senza_pie`, tetto 0, fuori l'A5 e i booklet di sole schede o carte): un booklet nuovo che esce senza fallisce in CI.
7. `misura_stampa.py` non conta come fuori margine il numero nella targa: solo cifre, nell'angolo basso esterno, fra 5 mm e la larghezza della targa.

**Eccezione (2026-12-23, [ADR-0199](ADR-0199-nei-booklet-da-stampa-pochi-simboli-e-il-rombo-solo-dove-serve.md), R-348).** La prima pagina (copertina o frontespizio) non ha né piè né numero. `pagine_senza_pie` guarda dalla pagina 2; `pie_in_prima_pagina` (tetto 0) esige che la prima resti pulita.

## Le conseguenze

Il nome del capitolo non compare più sulle pagine sinistre, dove c'è il nome del booklet. In bianco e nero le tinte non si distinguono: il capitolo si riconosce dal numero e dal titolo. Nei capitoli VIII e IX del volume dell'arco 07 le tinte sono le più vicine fra loro (ΔE00 7,8). La tinta grigia e quella rossa spostata cambiano l'ordine rispetto a quello visto nelle prime stampe.

Misure: `misura_stampa.py --tutti --check` senza booklet sopra i tetti (22). Le bandelle alternative sono state viste solo sul volume dell'arco 07. Restano senza il piè l'A5, le carte da tavolo e le schede dei PG del Drappo (modelli propri) e le versioni HTML e Homebrewery, che sono pagine web con un piede loro.

Il numero sta nella colonna della linguetta, a 7,6 mm dal lato, quindi sotto i 30 pt che `validate_corredo` esige dal bordo del foglio. Il cancello ora lo esenta, solo se è fatto di cifre, sta nella metà bassa, parte ad almeno 14 pt dal lato e resta ad almeno 30 pt dal fondo (test in `scripts/tests/test_corredo.py`).
