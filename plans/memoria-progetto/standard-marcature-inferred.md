---
name: standard-marcature-inferred
description: Marcature INFERRED e CANONE (ADR-0109) e regola della versione più forte; fonde p16-marcature-inferred e scelte-inferred-versione-piu-forte (29/11)
metadata:
  type: project
---

Nota fusa il 29/11/2026 (thread «Ridurre consumo token cache»): qui confluiscono p16-marcature-inferred e scelte-inferred-versione-piu-forte. Originali redatti in `plans/memoria-progetto/archivio/`.

**Standard (ADR-0109, PR #314, novembre 2026).** Forma `[INFERRED — domanda; base: …]`, canone unico `[CANONE — DM data, codice]`, guida unica docs/reference/GUIDA-MARCATURE.md, blocco «Vincoli sui fatti» in 10 skill, `scripts/controlla_marche.py --base`, contatore `scripts/inventory_inferred.py --check` (baseline docs/audit/inferred-baseline.json; righe di regola, skill, template = «meta»). Il numero da usare è quello dello strumento, mai un grep sul marcatore nudo. Misura che lo ha motivato: sulla storia git il 18% delle ipotesi è stato cambiato dal DM, il 9% con un numero diverso.

**Regola della versione più forte (Jfs, 18/10 e 9/11).** Fra più versioni la proposta consigliata è la più potente e terrificante, ma calcolata e legale: fonti nell'ordine D&D 3.5 completo (anche manuali non SRD), PF1e, SRD; quello che esce dall'SRD si segna nel file. Un numero più alto da una fonte esterna entra solo se si ricostruisce da una scheda legale, altrimenti si scarta col conto scritto. Se la versione forte rompe un prerequisito, si aggiunge il prerequisito invece di togliere il talento. Vedi [[feedback-numeri-piu-forti-calcolati]].

**How to apply:**
- I dubbi vanno in card con la consigliata, parole semplici e senza sigle; si chiude solo ciò che è fatto, risolto o superato, con la prova, mai in blocco ([[decisioni-superate-regressione]], [[card-solo-se-risolte]]).
- Il ratchet conta anche le citazioni nella prosa: quando se ne parla scrivere «marcatori INFERRED» senza parentesi.
- In un master stampato niente marca INFERRED né data in chiaro: la scelta si scrive come canone, la domanda aperta va nella voce MS ([[regole-lotto-caratteristiche-2026-11-25]]).
- I volumi .hb.md si rigenerano dai manifest, mai a mano. Dopo un edit al Bestiario: `impronta_creature.py --scrivi`.
- Caratteristiche dei PG solo dalle schede del DM (foto della carta in /mnt/project-files/schede-pg-2026-11-05/).

**Storia.** P16 (lotti per arco ARC-08, ARC-07, ARC-09, campagna, PG, Bestiario, PR #310-#314, 4-7/11) ha portato le marcature aperte da 240 a 0 su main; dopo, nuove marcature aperte sono nate col lavoro sui pregen (vedi [[pregen-ciechi-arc08]]).
