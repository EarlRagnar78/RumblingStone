---
name: note-archiviate-2026-11-29
description: Elenco delle 31 note tolte dalla memoria il 29/11/2026 perché chiuse o superate, e dove ritrovarle nel repo (plans/memoria-progetto/archivio/)
metadata:
  type: reference
---

Il 29/11/2026 (thread «Ridurre consumo token cache», richiesta di Jfs) la memoria è passata da 98 a 69 file. Le note tolte sono chiuse o superate: PR unite, ricerche concluse, lotti archiviati, doppioni fusi. Nessuna è persa:
- copia redatta nel repo: `plans/memoria-progetto/archivio/<nome>.md` (sul ramo claude/project-thread-rb5scb finché la PR non entra su main);
- testo completo, con le righe riservate, nelle istantanee di /mnt/project-files/memoria-progetto-specchio/.

Come ritrovarle: `grep -ril "parola" plans/memoria-progetto/archivio/`, oppure `python3 scripts/memoria_storica.py parole` per la storia nel repo.

**Why:** queste note arrivavano per pertinenza con fatti vecchi (tetti, SHA, PR aperte ormai unite) e costavano token senza servire.
**How to apply:** se un thread cerca uno di questi nomi in un collegamento e non lo trova, legge il file in archivio; se il tema torna vivo, si riporta la nota in memoria aggiornata.

Note tolte:
ambiente-dettagli, arc08-giro-e-fauci, archi-senza-testo, audit-plugin-regole-2026-11-09, barile-sulla-tenda, carta-cielo-arc09, corredo-draghi-2026-11-21, dossier-piste-arc09, drappo-palio-genealogia, hugging-face-rete, merge-dal-thread-padre, misura-agenti-adr-0154, p16-marcature-inferred, pr-chiusura-e-merge, pr99-e-schede-pg, quota-hammerfist, regolamenti-plugin-cronologia, regole-complete-2026-11-10, regole-lotti-archivio-1, regole-lotti-archivio-2, rete-ambiente-2026-10-29, ricerca-archivi-wizards, ricerca-avventure-community, ricerca-web-senza-firecrawl, ripetizioni-booklet, scelte-inferred-versione-piu-forte, srd-in-rete, standalone-giardino-sale-calce, talenti-indici-2026-11-07, thread-padre-pr, volume-lotti-aperti-2026-11-19.
