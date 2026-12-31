# ADR-0198 · L'indice porta titoli brevi su due livelli e i rimandi stampano la pagina senza «§»

**Stato**: proposta (2026-12-22); le scelte di impaginazione sono di Jfs, il resto aspetta la sua lettura
**Data**: 2026-12-22
**Decisione-fonte**: Jfs, 22/12, nel thread «Chiudere il piano standard stampa». Indice in una pagina a due livelli con titoli brevi per tutti i booklet: proposta approvata chiedendo di vederla (`cmsg_019sykApdKEBBe8D8NJyiFEGKPorvi1roQxoGoYWZxExnE`). EL fuori dall'indice e accanto al titolo nella pagina, per ogni voce che portava un EL o un GS: commento sull'immagine dell'indice (`cmsg_019sykApdKEBBe8D8NJyiFEGNgvvz7d8fLkW11bGeB2PXH`). «CR 15» via dal titolo di Terros (`cmsg_019sykApdKEBBe8D8NJyiFEGHSGHfjYQBqJutJ6bMynZZJ`).
**Rapporti**: estende [ADR-0144](ADR-0144-due-stampe-per-arco-e-rimandi-con-la-pagina.md) (i rimandi portano la pagina) e tocca la regola V2 di [ADR-0145](ADR-0145-l-ordine-del-booklet-della-serata-si-misura.md) (indice in una o due pagine). Nodo: R-336.

## Contesto

I booklet stampavano il «§N» nei titoli e nei rimandi, e l'indice ripeteva i
titoli lunghi dei master: nel booklet di Terros tre pagine, nel Drappo del DM
sei. Il «§» serve a script e memoria dentro i sorgenti; sulla carta non aiuta
il DM a trovare la pagina.

Negli Adventure Path l'indice è corto e la struttura completa sta nei
segnalibri. Il PDF di *Red Hand of Doom* che il repo ha a disposizione ne ha
46 su tre livelli, 5 con il livello dell'incontro accanto («EL»); per *Burnt
Offerings* il thread ha contato 8 voci stampate e 197 segnalibri su tre
livelli.

## Decisione

- **L'indice** porta capitoli e sezioni con un titolo breve, le creature
  dell'appendice, le mappe e le lettere ai giocatori. Non porta EL né GS.
- **Nei capitoli numerati vince il manifest.** Dove l'indice tiene il numero
  romano, il `breve` del file vale solo se comincia con le stesse due parole
  del titolo nel manifest; se porta un altro nome, l'indice stampa il titolo
  del manifest.
- **Il livello dell'incontro** si legge accanto al titolo nella pagina, fuori
  dai segnalibri; il GS resta nelle schede.
- **In stampa niente «§»**: il titolo esce senza numero di sezione e il
  rimando diventa un numero di pagina calcolato da Typst. Il titolo lo
  accompagna («titolo», pagina N) solo se il rimando porta a un altro capitolo
  che non l'ha ancora nominato; fra parentesi diventa «vedi pagina N», altrove e
  in tabella «p. N» (la forma breve di ADR-0144). La prima stesura metteva il
  titolo più spesso: contro main il volume d'arco prendeva pagine in più per i
  soli rimandi, con una pagina quasi vuota.
- **I sorgenti tengono il «§».** Li guidano quattro commenti sotto il titolo:
  `breve`, `livello`, `rimandi`, `detto`
  ([Riferimento dei booklet §3-bis](../../docs/reference/RIFERIMENTO-BOOKLET.md#3-bis-lindice-e-i-rimandi)).
- **Un rimando ambiguo ferma l'esportazione** e dice quale direttiva
  aggiungere. Un documento fuori dal volume esce come «sez. N», senza
  pagina.
- Il lavoro sta in `scripts/dmcore/indice_stampa.py` e
  `scripts/typst/indice-stampa.typ`; il tema non cambia.
- `indice_profondita: 1` continua a valere: il volume d'arco di ARC-07 resta
  ai soli capitoli, in una pagina.

La Sentinella Silenziosa aveva `gs: —`. Prende `gs: 11` dal «CR ~11» che il
master già scrive: è una scelta di chi ha implementato, detta al DM.

Nella pagina d'apertura il sottotitolo del capitolo (ciò che segue « — ») va sulla seconda riga, più piccolo e senza trattino (Jfs, 2026-12-22). Indice, piè e testatina usano il titolo com'era.

## Alternative

- **Titoli brevi ricavati solo in automatico.** Il taglio automatico resta per
  i titoli senza direttiva, ma un titolo monco non si ritrova in pagina: per
  questo si taglia solo oltre i 70 caratteri e il sorgente può dichiarare il
  suo.
- **EL nell'indice, come nei segnalibri di *Red Hand of Doom*.** Era nella
  prova mostrata a Jfs, che l'ha tolto.
- **Numeri di pagina scritti a mano nei sorgenti.** Già scartati in ADR-0144.

## Le conseguenze

Misure del 22/12, PDF composti da main (e44404ab) e dal ramo con lo stesso
main dentro:

| Booklet | Pagine | Pagine d'indice | «§» nel testo del PDF |
|---|---|---|---|
| Sessione di Terros | 68 → 66 | 3 → 1 | 421 → 1 |
| Volume d'arco ARC-07 | 320 → 320 | 1 → 1 | 1087 → 2 |
| Drappo, booklet del DM | 91 → 87 | 6 → 3 | 465 → 0 |

Il volume d'arco ha le stesse pagine in ogni capitolo e le stesse pagine con
poche parole di main. Terros perde le due pagine d'indice. Il Drappo perde le
tre d'indice e una nel capitolo VIII, dove main mandava 54 parole su un'ottava
pagina. I tre «§» rimasti stanno dentro i blocchi delle mappe. I 22 manifest
del repo compilano senza rimandi ambigui.

Quello che si paga:

- un titolo che cambia in un master porta con sé la sua direttiva `breve`,
  altrimenti l'indice dice il vecchio;
- il Drappo del DM non sta in una pagina (tre), oltre il «una o due» di V2;
- il controllo dei rimandi prova che il numero porta a un titolo, non che sia
  il titolo giusto. Contati 167 link a pagina in Terros e 188 nel Drappo senza
  sbagli, e 369 nel volume, di cui 9 dell'indice analitico che lo script non
  legge;
- un documento fuori dal volume resta un numero senza pagina: nel booklet del
  Drappo per il DM sono 131 rimandi su 237;
- la catena HTML e Homebrewery stampa ancora i «§»;
- il formato A5 non è provato, e le pagine interne non sono state rilette
  tutte a occhio;
- nel Drappo il titolo del §6 resta separato dal suo testo da un'immagine, un
  difetto che c'era già.
