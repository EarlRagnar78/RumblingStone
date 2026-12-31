# ADR-0207 — Ogni immagine e ogni mappa parte da una base approvata

**Stato**: proposta (2026-12-31)
**Data**: 2026-12-31
**Decisione-fonte**: richiesta di Jfs del 31/12 12:10 UTC (cmsg_019sykApdKEBBe8D8NJyiFEGF3zw77MZPzmNVa6aBF2xJ9: il metodo diventa lo standard anche per le mappe, «la base da cui si parte prima di ogni modifica») e 12:11 UTC (cmsg_019sykApdKEBBe8D8NJyiFEG4oza6GVGkLLXNup7wiHAyb: la migliore approvata per ogni categoria, per uno stile uniforme).
**Rapporti**: estende [ADR-0015](ADR-0015-standard-prompt-immagine.md) e [ADR-0186](ADR-0186-la-mappa-si-dipinge-dalla-pianta-e-la-griglia-si-disegna-dal-json.md); le licenze restano quelle di [ADR-0019](ADR-0019-licenza-dei-pesi-non-del-software.md); segue la regola di [ADR-0086](ADR-0086-una-sostituzione-nella-resa-entra-solo-se-misurata-e-preferita.md), per cui una sostituzione entra solo se preferita; nodi R-440 e R-299.

## Contesto

Le correzioni provate e le immagini approvate stavano in tre posti: la guida
(§8, solo la pipeline ibrida del Drappo), le righe di `PROVENIENZA.txt` e la
cartella condivisa. Una scena nuova poteva partire da zero e ripetere un errore
già bocciato. Al 31/12 alcune approvazioni non hanno l'id del messaggio e
quattro categorie non hanno nessuna immagine approvata.

## Decisione

1. Un solo registro, [`docs/reference/basi-approvate.toml`](../../docs/reference/basi-approvate.toml), per immagini e mappe. Ogni categoria ha al massimo una base di riferimento; dove non c'è, la voce dice `manca`.
2. Procedura e prove stanno in [GUIDA-IMMAGINI §9](../../docs/how-to/GUIDA-IMMAGINI.md): scegli la base, applica le correzioni note, cambia solo ciò che è chiesto, confronta accanto, mostra a Jfs. Una base entra o cambia solo col suo sì.
3. Le immagini di terzi non sono basi per ciò che va nel repo pubblico. I file fuori dal repo restano fuori: il registro ne tiene il percorso e, se c'è, lo sha256.
4. Prima di mostrare un'immagine con figure si passa un cancello bloccante su dita, pollice e presa, arti e armi interi, parti fuse, simmetria di volti e occhi, scritte finte ([GUIDA-IMMAGINI §9.4](../../docs/how-to/GUIDA-IMMAGINI.md)). Lo esegue un lettore a freddo su ritagli ingranditi. Richiesta di Jfs del 31/12 13:09 UTC (cmsg_019sykApdKEBBe8D8NJyiFEGSqqC5x6tq7YdQQfvc1EaPz), la stessa che conferma il foglio delle basi.
5. Il controllo automatico è lavoro di R-440 e non esiste ancora. `scripts/basi_approvate.py --check` deve fallire quando: una riga nuova di `PROVENIENZA.txt` o una mappa nuova non ha `base: <id>` né `senza base: <motivo>`; l'id non è nel registro; una categoria ha due riferimenti; lo sha256 di un file del repo non torna. Le righe esistenti al 31/12 stanno in un elenco di esenzione che può solo accorciarsi. Nasce in canale testing, come `indice_prompt.py` (ADR-0172).

## Le conseguenze

Quello che si guadagna: chi genera trova in un file da dove partire e che cosa
non toccare; lo stile di una categoria resta lo stesso fra un lavoro e l'altro;
le categorie scoperte si vedono.

Quello che si paga: un registro da aggiornare a ogni sì di Jfs, che finché manca
il controllo può restare indietro; una riga in più in `PROVENIENZA.txt`; il
cancello sulle mani chiede un lettore e un giro di ritagli per ogni immagine, e
il controllo automatico di R-440 non lo sostituisce perché non conta le dita; una
base approvata può frenare uno stile migliore, che entra solo se Jfs lo
preferisce nel confronto.

## Alternative scartate

- **Un registro per le immagini e uno per le mappe.** Due elenchi con lo stesso schema finiscono per divergere.
- **Solo una tabella nella guida.** Un controllo non la legge e il plugin di R-299 non ne ricava i parametri.
- **Promuovere la candidata migliore dove manca un sì.** La scelta della base è di Jfs.
