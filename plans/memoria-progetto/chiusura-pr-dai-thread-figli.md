---
name: chiusura-pr-dai-thread-figli
description: Come si chiude e si unisce una PR (regola permanente del 12/11, storia dal 23/10); fonde pr-chiusura-e-merge, merge-dal-thread-padre e thread-padre-pr (29/11)
metadata:
  type: feedback
---

Nota fusa il 29/11/2026 (thread «Ridurre consumo token cache»): qui confluiscono pr-chiusura-e-merge, merge-dal-thread-padre e thread-padre-pr. Gli originali stanno redatti in `plans/memoria-progetto/archivio/` e, le righe che la verifica non trova altrove, testuali nella coda del thread.

[riga riservata · sha256:fd6aa236]

**How to apply:**
- A CI verde: message_thread ai thread coinvolti con test e numeri, message_coordinator con PR, testa, misura e limiti. Il «via» del coordinatore non è il sì di Jfs.
- Una PR che scrive canone: il merge lo chiedo a Jfs su card (lezione di [[pregen-ciechi-arc08]]).
- Se il classificatore automatico blocca un merge passato da un figlio, si chiede a Jfs una riga di sì diretto, una volta per lotto, citando i numeri.
- Dependabot si fonde una alla volta con la sua riga in CHANGELOG.

**Il thread «Audit settimanale PR e decisioni»** (cmsg_019sykApdKEBBe8D8NJyiFEGUzDsB4hQ7TncCjVE1i2jDW) dal 12/11 non unisce più: tiene /mnt/project-files/pr-aperte/LISTA-PR.md, la roadmap e le milestone GitHub, e riceve lo SHA a ogni merge. Un sì di Jfs su una sua card va passato al coordinatore, non eseguito. Vedi [[weekly-audit-routine-scope]].

**Storia (superata, solo per capire i messaggi vecchi).** Dal 23/10 i figli non univano e passavano il merge al thread padre (permesso generale di Jfs del 23/10 14:40); il 9-10/11 merge in ordine concordato (#364 → #363 → #365) e l'eccezione del thread delle regole che univa da sé i suoi lotti; il 12/11 la regola sopra ha sostituito tutto.
