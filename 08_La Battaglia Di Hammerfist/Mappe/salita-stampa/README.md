# La salita: i fogli da stampare

Quattro fogli per i giocatori e quattro per il DM, approvati dal DM il
2026-12-26. Regole, quote e celle vengono dai contratti in
`../sentiero-specchio/`. Si rigenerano dalla radice del repo:

```bash
python3 scripts/genera_fogli_salita.py
```

Serve node con il pacchetto playwright e il suo Chromium, installati a mano.
Lo script è provvisorio: il renderer del repo disegna la stessa salita a
scaletta, e lo sostituirà quando saprà fare il sentiero curvo (proposta
ADR-0202, non ancora nel repo). Non legge i contratti: chi ne cambia uno
riporta il cambio anche nello script e rigenera le immagini.

I caratteri sono quelli del sistema, quindi su un'altra macchina i pixel
possono differire.

Icone: vedi [`ATTRIBUZIONE.md`](ATTRIBUZIONE.md). Il credito è anche in fondo a
ogni foglio.
