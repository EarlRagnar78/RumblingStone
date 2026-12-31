# ADR-0189 — Il fregio è una linguetta lunga con le parti del capitolo, e in basso un nastro

**Stato**: accettata (2026-12-19), Jfs ha scelto la linguetta lunga a destra e a sinistra su card e a voce
**Data**: 2026-12-19
**Decisione-fonte**: Jfs, messaggi del 2026-12-19 nel thread «Misurare il carattere e aggiungere il fregio dei booklet» («per il fregio dei booklet per la parte destra e quella sinistra meglio quello con la linguetta lunga»)
**Rapporti**: supera in parte ADR-0184 (margine alto, testatina, forma della linguetta); sostituisce la prima versione di R-290 (tre righe ruotate); tocca `tema-rumblingstone.typ` e `export_booklet_typst.py` (opzione `--fregio`); `misura_fregio.py` e `misura_stampa.py` non cambiano, leggono la linguetta con `_linguette` e valgono anche per la lunga; nodo R-290.

## Contesto

ADR-0184 ha dato ai booklet una linguetta corta sul margine esterno delle pagine destre. Il nodo R-290 l'ha poi portata a tre righe ruotate (titolo del volume, capitolo, sottocapitolo) togliendo la testatina. Jfs ha guardato il risultato accanto a due libri che aveva davanti, *La maledizione del Trono Cremisi* e un manuale di Stirpi (Pathfinder 2e, edizione italiana), e ha chiesto di prenderne l'idea: una linguetta lunga che elenca le parti del capitolo con quella corrente evidenziata, il numero del capitolo in un medaglione, e in basso un nastro con il titolo e il numero di pagina in un badge, speculare fra le pagine.

Quello che i due libri fanno, letto dalle foto di Jfs (che restano fuori dal repo): la linguetta porta il numero del capitolo in alto e l'elenco delle parti in basso, con la parte corrente in negativo; il piede della pagina ha un nastro col titolo e un badge col numero di pagina sul lato esterno. Si prende la struttura, nessuna grafica.

Gli standard di fatto già misurati restano quelli di ADR-0184: Paizo (*Burnt Offerings*) ha una linguetta d'angolo senza testo, 31 × 45 pt, solo sulle destre, in quattro o cinque colori per sezione; Wizards (*Red Hand of Doom*) ha un'etichetta ruotata su entrambe le pagine. Nessuno dei due mette l'elenco delle parti.

## Decisione

1. **La linguetta è lunga**: circa il 62 % dell'altezza della pagina, 22,5 pt di larghezza, a 5 mm dal bordo esterno e dall'alto, specchiata fra pagine destre e sinistre. In alto il numero del capitolo in un medaglione; sotto il titolo del volume ruotato (7 pt, accorciato con «…» parola per parola se non entra); in fondo un quadratino numerato per ogni sottocapitolo di livello 2, quello corrente in negativo, a finestra mobile oltre dodici. Il colore cambia a ogni capitolo (cinque colori).
2. **Un nastro nel piede**: il sottocapitolo corrente (o il capitolo, se non ce n'è uno) e il numero di pagina in un badge sul lato esterno, specchiato. Sostituisce il numero di pagina che stava al centro.
3. **La testatina non c'è più** su nessuna pagina col fregio, e il margine alto scende a 1,9 cm in A4 (2,1 cm senza fregio). L'A5 non cambia e non ha il fregio: il suo margine esterno è 1,1 cm.
4. **L'input** `fregio=destra|entrambe|lunga|nessuno`, e `lunga` è il default. Le tre varianti precedenti restano per chi vuole confrontare; `export_booklet_typst.py` le accetta con `--fregio`.
5. **Niente costo di densità**: `misura_fregio.py --base MAIN.pdf --check` deve dare testo uguale a main, nessuna riga persa, nessuna pagina con qualcosa sotto la linguetta.
6. Gli originali (Paizo, Wizards, le foto di Jfs) restano fuori dal repo; qui entrano solo le misure, in `plans/esperimenti/fregio-margine-2026-12-18/MISURE.md`.

## Alternative considerate

| Opzione | A favore | Contro |
|---|---|---|
| **Linguetta lunga a destra e a sinistra, con nastro** (scelta) | dice capitolo, parte e pagina senza testatina; è quella che Jfs ha scelto | un elemento in più nel piede; i numeri dei quadratini non sono i § del testo |
| Tre righe ruotate nella linguetta (R-290, prima versione) | tutto il testo nella linguetta | titolo e sottocapitolo lunghi si accorciano molto; nessun elemento da scorrere a colpo d'occhio |
| Titolo e separatore con capitolo e sottocapitolo in testatina (modo «testata») | familiare, nessuna linguetta nuova | provato e non scelto da Jfs; la testatina costa il margine alto |
| Quadrato d'angolo di Paizo, senza testo | il più discreto | non dice niente di più della versione colorata di ADR-0184 |
| Solo pagine destre | come Paizo | Jfs ha chiesto le due facce, e un booklet spillato si apre anche a sinistra |

## Conseguenze

- Ogni booklet in A4 ha la linguetta lunga da subito; `fregio=nessuno` ridà il libro di prima, tranne che il margine alto resta 2,1 cm.
- **Quello che si paga**: nel volume ARC07 il fregio toglie due pagine rispetto a main con `fregio=nessuno` (320 pagine contro 322, misurate il 20/12 sul tema finale), perché la testatina non c'è più, ma il margine alto di 1,9 cm è un limite: sotto, il rimando «p. N» non converge (ADR-0184, R-290).
- I numeri nei quadratini contano le parti del capitolo in ordine e non coincidono con i § del testo: un lettore che cerca «§7» trova un quadratino 7 solo per caso.
- Nel nastro un sottotitolo lungo si accorcia con «…» a 7 pt, mai sotto.
- La finestra mobile oltre dodici parti nasconde le altre; non è stato contato quanti capitoli dei booklet superino dodici sottocapitoli.
- Non misurato: l'A5 (non ha il fregio); se il fregio aiuti a ritrovarsi, che lo dice il DM alla cieca con il giudice di R-169.
- Fonti non aperte da questa sessione: le foto di Jfs sono state viste dal thread che le ha ricevute, non da chi scrive; qui si citano per come Jfs le ha descritte e per le misure di MISURE.md.
