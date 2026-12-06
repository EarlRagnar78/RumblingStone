---
name: booklet-letto-da-dm
description: Jfs 2026-11-02: un booklet non è pronto finché non è letto come DM al tavolo; i validatori non bastano (mappe, descrizioni villain, ordine capitoli)
metadata:
  type: feedback
---

Serata 2026-11-02, booklet Notte e Alba v2 (PR #305): Jfs ha trovato al tavolo che Zog'tar non aveva la descrizione dove serviva (era solo in Scena 7, p. 54; le schede in appendice sono solo numeri), che le mappe M7-C/M7-H erano nell'appendice D di DEF-4 (pp. 91-94) e non nel capitolo del barile, e che il capitolo da cui partiva la serata era il VII, in fondo. Ha chiesto «hai giocato almeno?»: no, avevo solo fatto girare i validatori.

**Why:** Jfs deve sempre ricontrollare, e ha l'impressione che manchi sempre un pezzo o che qualcosa sia fuori posto. I validatori misurano la forma, non se il DM trova le cose quando servono.

**How to apply:** prima di consegnare un booklet, fai una lettura da DM scena per scena nell'ordine della serata, con il PDF: per ogni scontro devono esserci, a portata, la mappa, la descrizione e il ritratto dei cattivi e la loro tattica. Il capitolo da cui parte la serata va subito dopo la regia. Elenca nel messaggio di consegna che cosa hai letto davvero. Vedi [[riquadro-creature-booklet]].

**Lunghezza e densità (da ripetizioni-booklet, fusa il 29/11; originale redatto in `plans/memoria-progetto/archivio/`).** Il 13/11 Jfs ha bocciato in un giorno schede accorpate, schede strette e pagina fitta, e ha voluto la versione del 12/11 (PR #406). Non proporre più di accorciare i booklet stringendo pagina, corpo, interlinea o schede: la densità degli AP non è un obiettivo, la leggibilità sì. Schede e righe per il tavolo restano intere in ogni scena, niente rimandi al posto delle schede. La misura `parole_ripetute` sta in prova in `misura_stampa.py`; prima di spingere, `misura_stampa --tutti --check`, e ogni cambio di densità si confronta sulle schede coi PDF precedenti. I tagli di testo sono di Jfs.
