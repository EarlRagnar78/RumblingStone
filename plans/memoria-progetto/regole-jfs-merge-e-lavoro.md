---
name: regole-jfs-merge-e-lavoro
description: Regole permanenti di Jfs su merge, controlli prima di unire, card, modello dei thread, fork e routine del lunedì (testo intero, spostato dall'indice il 29/11)
metadata:
  type: feedback
---

Righe spostate testuali da MEMORY.md il 29/11/2026 (thread «Ridurre consumo token cache», richiesta di Jfs del 29/11: l'indice tiene solo l'aggancio, i dettagli stanno qui). L'indice è contesto fisso di ogni chiamata; questa nota arriva per pertinenza.

- Utente: Jfs (gsamuele78). Italiano, onesto e non ottimistico. Decisioni come ADR brevi. Default solo lettura su PR/issue esistenti senza conferma.
- Merge (12/11, 18/11): una PR entra su main senza un nuovo sì se è verde e mergeable clean, dichiara problemi e misure senza omissioni e mostra un miglioramento misurato contro main; se manca una condizione non entra e si dice quale. Il coordinatore ordina i merge uno alla volta; il thread manda testa e misura prima, SHA e file condivisi dopo. Il «via» del coordinatore non è il sì di Jfs; `mergeable_state` si legge solo dopo aver tolto la bozza; se il via ha più di qualche minuto, rileggere l'ultima voce MS su main e chiedere conferma. Restano di Jfs: canone, tagli di testo, merge su EarlRagnar78. → [[chiusura-pr-dai-thread-figli]]
- Prima di unire: grep dei segni di conflitto e `plans/esperimenti/sistemi-plugin-2026-11-07/impronte.py --confronta` (in CI dal 24/12, R-358; prima di rigenerare le impronte, prova incrociata codice/dati di MS-0185); chi tocca i lettori delle schede lancia anche `impronta_creature.py --confronta`. Una PR in conflitto non fa partire la CI. Ogni PR che tocca plans/CHANGELOG.md rigenera MEMORIA.md (`python3 scripts/memoria.py`).
- Card: sempre la consigliata (da problema, storico, best practice), scheda, file e riga, segnalata al coordinatore; chiusa solo con prova. → [[card-solo-se-risolte]] [[decisioni-superate-regressione]]
- Modello (27/11): il coordinatore passa `model` a start_thread per classe ADR-0045: M, R, C Sonnet 5.5; G, K Opus 5.5. Agenti dal minimo misurato.
- Fork: si lavora e si unisce su gsamuele78; su EarlRagnar78 solo a fork stabile e su indicazione di Jfs. → [[fork-e-upstream]]
- Routine settimanale lunedì 06:47 UTC (PR, piani, changelog, piega della coda, un thread «Chiusura piano …» alla volta). Roadmap unica: /mnt/project-files/roadmap-motore-2026-11-08/DECISIONI-E-ROADMAP.md, tenuta dal thread audit (anche LISTA-PR.md; non unisce).
