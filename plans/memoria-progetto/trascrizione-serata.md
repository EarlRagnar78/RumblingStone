---
name: trascrizione-serata
description: Prova della trascrizione locale della serata con whisper.cpp (ADR-0135, PR #424 in bozza e in pausa): comando unico `serata`, cosa aspetta Jfs, cosa non è verificato
metadata:
  type: project
  modified: 2026-11-29T08:39:02.259Z
---

PR #424 in bozza e **in pausa** (ramo claude/project-thread-kcq3f8), riallineata a main il 29/11/2026 (voce MS-0252 provvisoria dopo tre riallinei: il numero definitivo si assegna al merge; prenotazione ADR-0135 tolta nella PR). Prima del merge la PR deve passare dalla catena sviluppatore → autore-documenti in un thread che abbia quegli agenti. Non si unisce finché Jfs non carica l'esito della prova sulla serata del 30/11.

Comando unico (29/11, chiesto da Jfs il 27/11): `python3 scripts/transcribe_session.py serata --consenso` registra con `pw-record` in `~/RumblingStone-serate/DATA/`, al Ctrl-C trascrive e scrive la bozza col segno. `--prova 60` per la prova di un minuto, `--solo-registra` per pausa e ripresa. Se manca whisper registra lo stesso. Checklist da tavolo: `docs/how-to/CHECKLIST-TRASCRIZIONE-SERATA.md`, copia in /mnt/project-files/trascrizione-serata/.

Banco non personale (CPU del container, FLEURS italiano): q8_0 con `-mc 0` senza VAD 2,3% di parole sbagliate; col VAD 8,6%; q5_0 5,8%; contesto acceso 16,6%. Nomi della campagna 6/20 con voce sintetica. Prompt coi nomi e VAD spenti di serie.

**Why:** Jfs ha scelto «Prova su una serata» (card del 13/11): prova misurata, non adozione.
**How to apply:** aspettare da Jfs M1 (parole/nomi buoni su 3 spezzoni da 5 min), M2 (quota momenti spuntati), M3 (minuti per il log con e senza) e `misura.json`. Soglia proposta: un terzo di tempo in meno e M2 ≥ 0,5; decide Jfs. Audio, trascrizioni e nomi dei giocatori mai nel repo. Mai verificati sul PC di Jfs: `pw-record` vero, GPU (Vulkan in distrobox --nvidia), velocità sulla 4050. Lo script è solo sul ramo: Jfs lo prende con `git worktree add`. Nel container manca sklearn: due test della suite intera falliscono per questo, non per la PR. Vedi [[rete-e-fonti-web]].
