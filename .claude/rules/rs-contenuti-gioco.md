---
paths:
  - "0[0-9]_*/**"
  - "10-stand-alone/**"
  - "campaign/**"
  - "Bestiario/**"
  - "PG/**"
---
<!-- Generato da scripts/regole_claude.py da AGENTS.md (ADR-0141): si corregge AGENTS.md, poi si rigenera. I percorsi sono dalla radice del repo. -->
### La self-check della prosa (G4)

   | Domanda della self-check | Come si risponde |
   |---|---|
   | 1 · Quale pilastro guida la scena? *(se «tutti» → riscrivi)* | `misura_craft` → `PILASTRO dichiarato (lead/support)` |
   | 2 · Almeno un PG agisce, sceglie o riceve un'eco? | `--spotlight` (indicatore) |
   | 3 · Ho scritto o fatto riemergere un'eco? | congegno `eco / conseguenze a distanza` |
   | 4 · Sopravvive senza i numeri di serie — niente nomi presi in prestito? | **giudizio**, nessuna misura |
   | 5 · Ogni PNG nominato ha un *Want* che non riguarda i PG? | congegno `grigio politico` |
   | 6 · La rete d'indizi è ridondante, e la risposta sbagliata porta comunque da qualche parte? | congegni `nodo d'indizio` + `modi di fallimento` |
   | 7 · **Qualche box è oltre il tetto?** *(→ taglia; vince il tetto)* | `misura_craft --box`, colonna `>12 righe` |
   | 8 · Ho corretto ciò che la misura segnala, e rimisurato? Su un file che c'era già, il DM approva le modifiche una per una? | `ciclo_prosa.py segnala` (o `lotto`) → `misura` a ogni giro → `revisione` → `applica [--auto]` ([ADR-0077](plans/adr/ADR-0077-revisione-a-due-giri.md)) |

## For AI Agents: Key DO / DON'T

| DO | DON'T |
|---|---|
| Read session logs before generating continuations | Invent events that contradict session logs |
| Check `Bestiario/png/` and `Bestiario/villain/` before describing NPCs | Invent NPC stats not in files |
| Use 3.5 SRD for all mechanics | Use 5e rules (different system) |
| Load the focused skill for the question (`dnd-35-srd`, `forgotten-realms-lore`, …) | Quote non-SRD books verbatim |
| Close/prep sessions via `dm.py session` (ADR-0007) | Hand-edit `state.md` `auto:` regions or write canon on `main` |
| Flag 4e/5e Forgotten Realms lore as post-1372 DR | Present Spellplague as canon for this campaign |
| Preserve 3.5-era Faerûn canon (1372 DR) | Mix in FR lore from after 1385 DR |

---

