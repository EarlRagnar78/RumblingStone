# ADR-0185 — Le tabelle larghe stanno a tutta pagina

**Stato**: accettata (2026-12-18), superata in parte da [ADR-0188](ADR-0188-le-tabelle-seguono-gli-ap-con-una-guardia-sull-altezza.md)
**Superata in parte da ADR-0188**: da tre colonne a tutta pagina e soglia 1,8 tolte; restano la guardia dei 12 cm e il limite dei 20 cm.
**Data**: 2026-12-18
**Decisione-fonte**: Jfs, voto cieco del 2026-12-18 sul fascicolo del giudice dell'impaginazione (R-169), coppie 1 e 24, e card «a tutta pagina se sono larghe» dello stesso giorno: la tabella «Chi sgancia» e la tabella «Mossa / Risposta del modulo» stavano su due colonne invece che su una
**Rapporti**: tocca `scripts/typst/tema-rumblingstone.typ` (`tabella`); nodo R-289 sotto l'ondata B; segue la regola della soglia 1,8 della #169.

## Contesto

La funzione `tabella` del tema decide se una tabella scavalca le due colonne (un float a tutta pagina) o resta in colonna. Una tabella in colonna era un blocco spezzabile: se cominciava a metà colonna, finiva nella colonna accanto, e metà tabella stava da una parte e metà dall'altra. Nel fascicolo cieco la pagina 183 del volume dell'arco 07 (coppia 1) mostrava la tabella «Chi sgancia» così, e la pagina 261 (coppia 24) la tabella delle contingenze. Jfs ha votato la pagina per il resto e ha segnalato solo quella tabella.

## Decisione

Scelta di Jfs su card, 2026-12-18: le tabelle larghe stanno a tutta pagina.

1. Una tabella di tre colonne (`TABELLA-COLONNE-LARGHE`) scavalca le due colonne come un float a tutta pagina, come fanno già dalle quattro in su, purché a tutta pagina non sia più alta di 20 cm. In 8 cm tre colonne di testo vanno a capo in ogni cella. Una tabella a tre colonne più alta di 20 cm a tutta pagina non ci sta come float: provata, usciva dal bordo in 5 booklet dell'arco 07 (`fuori_margine`), quindi resta in colonna e scorre.
2. Una tabella di due colonne resta in colonna se è bassa; se in colonna è più alta di 12 cm (`TABELLA-INTERA-IN-COLONNA`) e a tutta pagina ci sta come float (non oltre 20 cm), scavalca, perché in una colonna non ci sta senza spezzarsi.
3. Le tabelle più alte di 20 cm a tutta pagina restano in colonna e scorrono come prima: non hanno altro modo.

Alternative scartate: un blocco che non si spezza (`breakable: false`) per le tabelle in colonna, provato e tolto, perché dietro una catena di titoli sticky esce dalla pagina (Giardino di Sale e Calce, p. 37, due righe fuori margine, rosso in CI); abbassare solo la soglia 1,8.

## Conseguenze

- La tabella «Chi sgancia» (coppia 1) sta a tutta pagina, come nella metà S del fascicolo.
- Le tabelle di due colonne basse a metà colonna possono ancora spezzarsi fra due colonne: sono basse e raramente succede; se Jfs le segnala, si guardano una per una.
- Limite dichiarato: la tabella molto lunga (oltre 20 cm a tutta pagina) si spezza ancora fra colonne e pagine; per toglierla serve un taglio, e i tagli sono di Jfs.
- Provato dal test `scripts/tests/test_tabella_colonna.py`: una tabella a tre colonne a metà colonna comincia sempre alla stessa x (fallisce col tema di main).
