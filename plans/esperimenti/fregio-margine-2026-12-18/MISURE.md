# Il carattere dei booklet e il fregio del margine, misurati contro gli AP (18/12/2026)

Richiesta di Jfs, 18/12: (1) il carattere dei booklet è leggibile e migliora la leggibilità, misurato contro gli AP Paizo e Wizards? (2) negli AP c'è un fregio sulle pagine destre, dall'angolo in alto verso metà pagina sul bordo esterno, con la sezione dell'avventura e sotto il capitolo: c'è, com'è fatto, e se ne può fare uno nostro, misurato contro main e contro l'AP?

Strumenti: `scripts/misura_carattere.py` e `scripts/misura_fregio.py`. Gli originali degli AP restano in /mnt/project-files (Burnt Offerings: `uploads/hearth/165a89a4…`, Red Hand of Doom: `WotC-RedHandDoom.pdf`); qui entrano solo le misure (JSON accanto a questo file).

## 1. Il carattere

Pagine di testo corrente: Burnt Offerings pp. 21-26 e 33-38, Red Hand of Doom pp. 41-47 e 53-59, nostro volume ARC07 pp. 30-109 (build di main, c2d9f66f).

| misura | Paizo (Priori Serif) | Wizards (Celestia Antiqua) | nostro (EB Garamond) |
|---|---|---|---|
| corpo | 9,0 pt | 9,8 pt | 10,2 pt |
| altezza della x (pixel) | 3,12 pt = 1,10 mm | 3,96 pt = 1,40 mm | 4,20 pt = 1,48 mm |
| x / corpo | 0,347 | 0,404 | 0,41 |
| angolo della x a 40 cm | 0,158° | 0,200° | 0,212° |
| interlinea (passo / corpo) | 1,33 | 1,10 | 1,27 |
| caratteri per riga (colonna) | 65 | 61 | 61 |
| inchiostro per carattere (pixel / corpo²) | 0,041 | 0,054 | 0,057 |
| contrasto testo/fondo (WCAG) | 20,8 | 16,4 | 14,5 |
| caratteri per cm² di pagina | 6,9 | 9,6 | 5,1 |

Come si leggono, senza ottimismo:

- **Leggibilità**: l'altezza della x è la misura che conta più del corpo. La nostra è la più alta delle tre (+35 % su Paizo, +6 % su Wizards). Alla distanza di lettura di 40 cm il nostro 0,212° sta dentro la gamma di lettura fluente (da circa 0,2° a 2°, Legge e Bigelow 2011); Paizo, a 0,158°, sta sotto il suo limite basso, Wizards lo tocca. Non è una prova che il nostro sia «più bello»: dice che non è più difficile dei due AP.
- **Il carattere non è il punto debole**. Interlinea (1,27) e misura (61 caratteri) stanno fra i due AP o uguali a Wizards. Il peso (0,057) è pari a Wizards (+6 %) e superiore a Paizo (+39 %): Garamond non è «sottile» sulla pagina.
- **Dove siamo peggio**: il contrasto. 14,5 contro 16,4 e 20,8, perché la carta avorio è più scura del bianco; resta più del doppio del livello AAA (7) e più del triplo del minimo AA (4,5). Chi stampa su carta bianca (`--carta bianca`) lo alza.
- **Densità**: 5,1 caratteri per cm² contro 6,9 e 9,6. Il booklet è meno denso degli AP; qui niente da togliere e niente da aggiungere.
- Il corpo a 9,6 pt dell'A5 ha x di circa 3,9 pt: non misurato su PDF, calcolato dal rapporto.

Limite del metodo: la x è misurata sui pixel delle righe (600 dpi) e confrontata col file del font; Priori Serif 0,347 contro 0,353 dal file, Celestia 0,404 contro 0,421, Garamond 0,400 contro 0,400. Errore fino a 4 punti percentuali sulla x.

**Verdetto**: il carattere resta (EB Garamond, OFL). Non migliora né peggiora rispetto agli AP in modo da motivare un cambio; nessuna misura lo boccia. Cambiarlo sarebbe una scelta di gusto, e la regola di Jfs è che decide la misura.

## 2. Il fregio negli AP

Letto a mano e misurato sulle pagine; non è uguale nei due AP, e quello che Jfs descrive è un misto dei due.

**Paizo, Burnt Offerings** (603 × 783 pt): sulle sole **pagine destre**, nel margine esterno, una **linguetta piena d'angolo**, 31 × 45 pt (5,1 % × 5,7 % della pagina), a bordo pagina, **senza testo**. Il colore è quello della sezione del libro: marrone per l'avventura, azzurro per Sandpoint, rosso per Thassilon, nero per il diario. Sotto, una macchia sfumata di runa che scende verso metà pagina e la doppia riga verticale del margine. Il **nome della sezione** sta nella testatina in alto («BURNT OFFERINGS», «SANDPOINT», «THASSILON») e la parte («Part Three: Glass and Wrath») è un titolo nel testo. Il numero del capitolo non è nella linguetta.

**Wizards, Red Hand of Doom** (603 × 774 pt): su **tutte le pagine, destre e sinistre** (118 su 123 nel corpo del libro), nel margine esterno a circa un quinto dell'altezza (y 170-234), un'**etichetta ruotata di 90°** in una cornice di ferro: «PART I / THE / WITCHWOOD», poi «PART II / THE RUINS OF RHEST», fino a «PART V / THE FANE OF TIAMAT» e «APPENDIX I-II». Il numero di pagina sta in un medaglione in basso. Il fregio dice la parte e il titolo della parte, in un posto fisso.

Quello che Jfs ricorda («dall'angolo in alto fino a quasi metà pagina, con dentro la sezione e sotto il capitolo 1 2 3») è la linguetta d'angolo di Paizo con il contenuto dell'etichetta di Wizards. Né l'uno né l'altro ha il numero del capitolo nella linguetta: la funzione la fa il titolo di parte.

## 3. Il fregio nostro

Nel tema (`scripts/typst/tema-rumblingstone.typ`, `fregio-margine`): una linguetta piena nell'angolo in alto del margine esterno, 19 pt di larghezza e il 36 % dell'altezza (fino a poco oltre un terzo di pagina), a 5 mm dal bordo. Dentro, ruotato, il nome della sezione (il titolo del volume) in Cinzel 7 pt maiuscoletto; in fondo, in un medaglione, il **numero del capitolo in cifre arabe** (1, 2, 3…). Il colore cambia a ogni capitolo (cinque colori che ciclano). Di default solo sulle pagine destre; `--input fregio=entrambe` anche a sinistra, `fregio=nessuno` è il libro di prima. Sta nel margine esterno, quindi non toglie una riga.

| misura | Paizo | Wizards | nostro (serata, 152 pp.) | nostro (volume, 303 pp.) |
|---|---|---|---|---|
| pagine con fregio | 38 destre su 38 | 60 destre + 58 sinistre su 123 | 75 destre su 76 | 151 destre su 152 |
| larghezza / altezza in quota della pagina | 5,2 % × 5,7 % | — | 3,2 % × 36 % | 3,2 % × 36 % |
| distanza dal bordo | 0 (a vivo) | — | 5,0 mm | 5,0 mm |
| colori distinti | 4 | — | 5 | 5 |
| contrasto dell'etichetta | senza testo | — | 6,6 | 6,6 |
| posizione costante | sì | — | sì | sì |
| fregio sopra altro contenuto | — | — | 0 pagine | 0 pagine |
| **testo orizzontale uguale a main** | — | — | **sì, 0 pagine diverse** | **sì, 0 pagine diverse** |
| **pagine rispetto a main** | — | — | 152 = 152 | 303 = 303 |

Non ci sono aumenti di densità né testo toccato: il corpo di ogni pagina è identico a main (confronto riga per riga del testo orizzontale), il numero di pagine non cambia. PDF/UA-1 e PDF/A-2a restano validi (il fregio è un artefatto). `misura_stampa` dà gli stessi numeri di main (0 testi sotto 7 pt, 0 fuori margine, stesse schede spezzate), una volta che il testo della linguetta non conta come fuori margine né come parola ripetuta.

Dove siamo diversi dall'AP, dichiarato:

- Paizo parte dal vivo e arriva fino al taglio; noi stiamo a 5 mm dal bordo perché una stampante di casa non stampa oltre. Non si vede a taglio chiuso come una linguetta «da dizionario».
- Paizo mette il nome della sezione in testatina; noi anche, e in più nella linguetta, quindi c'è una ripetizione (nel margine, che non costa spazio).
- Paizo ha un colore per sezione del libro (4), noi uno per capitolo (5 che ciclano): il capitolo 6 riprende il colore del 1.
- Non misurato: se aiuti davvero a ritrovarsi. Lo dice il DM, alla cieca, con il fascicolo di R-169, non questo script.

## Fonti lette

- Legge, G. E., Bigelow, C. A. (2011), *Does print size matter for reading?*, Journal of Vision 11(5):8. Letto il 18/12/2026 il riassunto in un risultato di ricerca (<https://pmc.ncbi.nlm.nih.gov/articles/PMC3428264>), non il testo: «fluent range» di un fattore 10 sull'altezza della x, da circa 0,2° a 2°, che a 40 cm sono 1,4 mm e 14 mm. Il dominio non si apre da questa sessione (rete chiusa): la pagina intera non è stata letta.
- Bringhurst, *The Elements of Typographic Style*: 45-75 caratteri per riga, 66 ideale, a una colonna; per più colonne si parla di 40-50 di media. Letto solo di seconda mano (<https://en.wikipedia.org/wiki/Line_length>, <https://tachyons.io/docs/typography/measure/>), il libro no. Qui sia noi che gli AP, a due colonne, stiamo sopra: 61-65.
- WCAG 2.1, SC 1.4.3 (minimo 4,5:1 per il testo normale, livello AA; 7:1 al livello AAA, SC 1.4.6): il valore è quello noto, la pagina del W3C non si è aperta (rete chiusa).
- Gli AP stessi, letti da PDF: font e dimensioni da `pdffonts` e dal testo con PyMuPDF; il fregio sul PDF.
