# Mappe campali, stile v11

Lo stile della mappa «Il ponte del Salice» v11, scelto dal DM il 25/12/2026 per tutte
le battaglie campali. `stile.py` tiene i pezzi comuni, `genera-mappe.py` le cinque mappe
(ponte, scala, guado, mulino e granaio, duello), `genera-rocca.py` la mappa dell'assedio.

```
python3 genera-mappe.py          # tutte, oppure: ponte A B M D
python3 genera-rocca.py
```

Le uscite (`.png`, `-grigio.png`, `.pdf`) vanno in `../uscita/stile-v11/`, fuori da git;
`RS_MAPPE_USCITA` cambia cartella. Servono `pymupdf` e `Pillow`.

I generatori in `../` sono la versione precedente dello stile e restano dove sono: i libretti
li montano ancora. Passare i libretti a queste mappe è un lavoro a parte.
