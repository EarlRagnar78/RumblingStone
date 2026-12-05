---
name: misura-agenti-adr-0154
description: ADR-0154 (#531) set d'oro dell'instradamento agenti confermato da Jfs; scelte del 27/11 sul canale unico ADR-0155 (registro+runner), HINT/ECHI, registri hook, pass^2, raccolta settimanale
metadata:
  type: project
  modified: 2026-11-27T09:06:48.334Z
---

Thread «Misurare e migliorare agenti, skill e automatismi» (27/11/2026). PR #531, ramo claude/project-thread-2yp4ga, voce MS-0240 (rinumerata due volte). ADR-0154 e ADR-0155 non prenotati su main: dichiararli nella PR.

- Set d'oro `plans/instradamento/agenti-oro.json`: 28 casi confermati da Jfs su card (D1 chiusa), dev 11 / test 17. Etichetta = primo agente della cascata (CATENE), «nessuno» per via libera, avvisi, resoconti. Scelte in /mnt/project-files/agenti-eval-2026-11-27/SCELTE-JFS.tsv, regole in GUIDA-AGENTI-E-CASCATE.md e COERENZA-ETICHETTE.md.
- Tetto su main 77748c5b: test 4/17, macro-F1 41/252 (baseline costante 2/17). Il cricchetto è scattato al riallineo per custode-memoria (#529): etichetta del caso «memoria oltre il limite» cambiata da Jfs. Un agente o trigger nuovo può far scattare il cancello: è voluto.
- Scelte di Jfs del 27/11 su card: (E1) registro `plans/eval/componenti.json` e runner unico `scripts/eval_componenti.py` per tutti i componenti, ADR-0155; (E3) HINT-* ed ECHI-* diventano prosa pura in vincolo_skill, ma solo dopo la misura sul set; (E6) registri degli hook in /mnt/project-files/registri-hook/ (contengono prompt: mai nel repo); (E10) prove degli agenti pass^2, due esecuzioni per caso una volta a settimana; raccolta settimanale dei casi nuovi, al più dieci per componente, conferma su card con la consigliata.
- Su main il 27/11: #534 (merge 444188a6, MS-0242: filtro dei messaggi senza lavoro + OMONIMI; prompt veri 57/103 → 1/113; tetto test 4/17, macro-F1 58/315) e #535 (merge b840ba17, MS-0244: `scripts/raccogli_casi_agenti.py` proponi/cieco/annota/applica/--check; consigliata da annotatore cieco, mai dall'hook: hook=Jfs 8/28 kappa 0,21, cieco 24/27 kappa 0,87). Si lancia dalla shell, non da MCP (coda fuori dal repo). Passi della routine in /mnt/project-files/instradamento-coda/LEGGIMI.md; chiesto al coordinatore di aggiungerli al lunedì. Censimento lotti restanti: /mnt/project-files/agenti-eval-2026-11-27/CANALE-MIGLIORAMENTO.md (E1 registro+runner ADR-0155, E0 virgolette settings.json in 7 comandi, E2 test di protocollo MCP e isError di state_apply, E3, E6, E10, cricchetto PF1e).
- Keras/TensorFlow no; NLP: TF-IDF char n-gram (sklearn) per i refusi, model2vec/sentence-transformers da banco.

**Why:** Jfs vuole F1/precision/accuracy con librerie standard su ogni componente che decide, e un canale di miglioramento unico.
**How to apply:** ogni tecnica nuova è una PR con misura contro il tetto; vedi [[vincolo-skill-prosa]] [[feedback-standard-di-fatto]].
