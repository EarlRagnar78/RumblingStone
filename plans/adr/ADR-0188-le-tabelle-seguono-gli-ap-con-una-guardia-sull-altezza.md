# ADR-0188 — Le tabelle seguono gli AP, con una guardia sull'altezza

**Stato**: accettata (2026-12-18)
**Data**: 2026-12-18
**Decisione-fonte**: Jfs, card del 2026-12-18 «Quale regola per mettere le tabelle a tutta pagina?», opzione consigliata «Come gli AP, con guardia 12 cm». Prima, il voto cieco del fascicolo R-169 (coppie 1 e 24); poi la richiesta di Jfs di ricavare dagli AP lo standard per le tabelle e di ridurre la distanza.
**Rapporti**: supera in parte [ADR-0185](ADR-0185-le-tabelle-larghe-stanno-a-tutta-pagina.md) (da tre colonne a tutta pagina) e la soglia 1,8 della #169; tocca `scripts/typst/tema-rumblingstone.typ` (`tabella`); nodo R-291 dell'ondata B; fonti lette secondo [ADR-0179](ADR-0179-le-decisioni-su-uno-standard-citano-la-fonte-letta.md).

## Contesto

ADR-0185 fece scavalcare le due colonne a ogni tabella da tre colonne in su, perché in 8 cm tre colonne di prosa vanno a capo in ogni cella. Il risultato sul volume dell'arco 07 fu che quasi tutte le tabelle stavano a tutta pagina: 214 su 241 misurate. Jfs ha chiesto di guardare come fanno gli AP e di avvicinarsi a loro.

Gli AP letti, e il limite della lettura:

- Paizo, *Burnt Offerings* (100 pagine): nel corpo non c'è nessuna tabella di dati. C'è il sommario, a tre colonne, in mezza pagina.
- Wizards, *Red Hand of Doom*, pp. 7-117: nove tabelle di dati su sei pagine, tutte in colonna (circa il 37 % della pagina), di due o tre colonne, da due a quattordici righe, a celle corte. Nessuna a tutta pagina, nessuna con quattro colonne o più.

Il campione è piccolo: sei pagine a occhio per ciascun volume. `find_tables` di PyMuPDF legge male le tabelle trasposte e il riconoscimento è incompleto, quindi i conti sono un ordine di grandezza e non un censimento. C'è anche una differenza di materia: le nostre celle sono prosa (206 delle 208 tabelle da due o tre colonne hanno almeno una cella che va a capo su più di quattro righe), quelle degli AP sono brevi. Il confronto vale fino a un certo punto.

## Decisione

Scelta di Jfs su card, 2026-12-18. Nella funzione `tabella` del tema:

1. Da quattro colonne in su la tabella sta a tutta pagina, come prima.
2. Da una a tre colonne la tabella sta in colonna.
3. Guardia: se in colonna è più alta di 12 cm (`TABELLA-INTERA-IN-COLONNA`) scavalca, purché a tutta pagina non superi i 20 cm (`TABELLA-FLOAT-MAX`). Oltre i 20 cm scorre in colonna, perché un float non si spezza.
4. `<!-- tabella: larga -->` e `<!-- tabella: colonna -->` vincono sempre. Una pagina a una colonna non scavalca niente.

Sono tolte `TABELLA-SOGLIA` (rapporto 1,8 della #169) e `TABELLA-COLONNE-LARGHE` (da tre colonne, di ADR-0185). Restano di ADR-0185 la guardia dei 12 cm, il limite dei 20 cm e il rifiuto del blocco non spezzabile.

## Alternative scartate

- **La regola di Jfs alla lettera**, tutte le tabelle in colonna sopra i 12 cm comprese: 59 tabelle in colonna alte oltre 12 cm, cioè tabelle che cominciano a metà colonna e finiscono in quella accanto. È il difetto delle coppie 1 e 24 da cui si era partiti.
- **«Come gli AP» senza guardia**: ogni tabella da una a tre colonne in colonna. Gli AP lo possono fare perché le loro celle sono corte; le nostre, in prosa, producono tabelle alte il doppio o più.
- **La regola di ADR-0185**: da tre colonne a tutta pagina. Funziona contro lo spezzamento ma si allontana dagli AP: 214 tabelle su 241 a tutta pagina, dove negli AP letti non ce n'è nessuna.

## Le conseguenze

Misurate sul volume dell'arco 07: 271 tabelle, 241 misurate in due colonne, le altre 30 forzate dall'autore o su pagine a una colonna.

- A tutta pagina: 214 prima, 128 dopo. In colonna: 27 prima, 113 dopo. Cambiano 86 tabelle, tutte da tutta pagina a colonna, nessuna nel verso opposto.
- Il confronto fatto prima di implementare prevedeva 155 a tutta pagina e 116 in colonna. Il conto sul volume compilato è 128 e 113, e la differenza non è spiegata.
- Le pagine del volume passano da 325 a 322.
- `python3 scripts/misura_stampa.py --tutti --check` esce 0 (22 booklet sotto i tetti), `python3 scripts/validate_booklets.py --stampa` esce 0 (22 compilati). Prove: 84 passate con pytest e con unittest.
- A schermo: la tabella «Chi sgancia» ora è in cima a tutta pagina. Le contingenze (coppia 24) restano in colonna e si spezzano fra le due colonne dentro una riga: va rivisto da Jfs.

Quello che si paga:

- **Dieci tabelle**, prima e dopo, sono in colonna e più alte di una colonna (oltre 25,6 cm). Sono quelle che a tutta pagina superano i 20 cm: scorrono e si spezzano fra le colonne. La guardia dei 12 cm non le risolve. Per toglierle serve un taglio del testo, e i tagli sono di Jfs.
- Una tabella in colonna con celle in prosa va a capo più spesso di una a tutta pagina; Jfs ha scelto la vicinanza agli AP a questo prezzo.
- Resta a Jfs rivedere le pagine rifatte.
