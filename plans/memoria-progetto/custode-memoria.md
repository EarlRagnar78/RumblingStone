---
name: custode-memoria
description: ADR-0151 (#529, d8005593): specchio a istantanee della memoria, memoria_custode.py verifica/archivia/cerca/redigi, hook di merge bloccante, agente custode-memoria
metadata:
  type: project
  modified: 2026-11-27T08:03:57.543Z
---

#529 unita il 27/11/2026 (merge d8005593), ADR-0151 accettata, voce MS-0238. Scelte di Jfs sulle card del 27/11: copia della memoria redatta nel repo (`plans/memoria-progetto/`, 25 righe riservate) e completa in `/mnt/project-files/memoria-progetto-specchio/` (istantanee, prima del 27/11 06:17 UTC; termini riservati in RISERVATI.txt, mai nel repo); merge bloccante se una riga tolta non è archiviata.

- Nei thread la memoria è la cartella `/tmp/claude/memory/team/silo` (da CLAUDE_COWORK_MEMORY_PATH_OVERRIDE e CLAUDE_MEMORY_STORES): i thread la leggono e scrivono come file. Le scritture del coordinatore le vede solo la verifica successiva.
- Prima di toccare MEMORY.md e prima di un merge: `python3 scripts/memoria_custode.py verifica`; se fallisce `archivia` (coda `memoria-del-progetto-righe-tolte.md`). `cerca parole` risponde da memoria + file storico + coda. `redigi --uscita plans/memoria-progetto` in PR di sola storia.
- Hook: `--hook-merge` blocca (solo righe non archiviate o MEMORY.md > 16 KB; il tetto è solo avviso: 6.656 byte sul ramo claude/project-thread-rb5scb, non ancora su main, dove è 12 KB); `--hook-scrittura` solo avviso (testing, promozione non prima del 12/12 con ≥10 eventi in `.claude/.custode-memoria.jsonl`, `--riepilogo`).
- #533 (27/11, main 21906369, MS-0243) ha chiuso i residui: `archivia`/`redigi` falliscono chiusi senza RISERVATI.txt; l'hook vede anche `gh pr merge` e `gh api .../merge` in PUT da Bash; `cerca` segue i collegamenti fra note (fonte memoria-link) e `verifica` conta i rotti; S-7 corretto; prove dell'agente 0,85 → 1,0 rivalutando le stesse esecuzioni (confermare alla prossima tornata).
- Buchi che restano: merge dall'interfaccia GitHub, script/alias/eval che chiamano gh; hook in timeout lascia passare; confronto per parole.

**Why:** il 27/11 il coordinatore ha tolto righe senza archiviare e nessuno strumento poteva vederlo.
**How to apply:** usa `custode-memoria` per domande sulla memoria; dopo un merge bloccato lancia `archivia`, non aggirare l'hook. Vedi [[memoria-storica-repo]].

Testa dell'indice MEMORY.md fino al 29/11, spostata testuale (thread «Ridurre consumo token cache»):

Qui solo regole, stato aperto, ambiente e puntatori. **Tetto 12 KB** [superato: 6.656 byte sul ramo claude/project-thread-rb5scb, non ancora su main] (limite 16 KB, ADR-0139): `python3 scripts/memoria_storica.py --tetto-memoria <cartella>` dopo ogni modifica. Chi chiude un lavoro toglie la sua riga di stato (dopo averla archiviata), non ne aggiunge una «unita il …». Cronologia in plans/CHANGELOG.md, negli ADR e in `plans/MEMORIA-STORICA.md`.
**Memoria storica (ADR-0127, 0137, 0138, 0151).** Prima di togliere una riga da qui o da una nota: `python3 scripts/memoria_custode.py verifica` (se fallisce, `archivia`); il merge dei thread si ferma su righe tolte senza archivio. Storia: `memoria_storica.py --pr N | --adr N | --tema T | parole`; risposte da tre fonti: `memoria_custode.py cerca` o l'agente custode-memoria. Lavoro senza PR: voce in /mnt/project-files/memoria-storica-coda/<thread>.md. Prima di chiedere a Jfs: memoria → memoria storica → repo → /mnt → thread passati. Dati personali mai nel repo. → [[memoria-storica-repo]] [[custode-memoria]]
