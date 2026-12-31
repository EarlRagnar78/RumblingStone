# Il lavoro rimasto: il cruscotto del piano di ripresa

> Pagina di riferimento: lo stato del piano di ripresa, punto per punto, calcolato dal registro. Forma e motivi: [ADR-0123](../../plans/adr/ADR-0123-la-documentazione-segue-diataxis.md).

Come funziona il registro, i canali e gli automatismi, con i limiti: [riferimento](RIFERIMENTO-PIANO-DI-RIPRESA.md) e [spiegazione](../explanation/PIANO-DI-RIPRESA-PERCHE.md).

Tre parole del blocco: un **punto** è un nodo `R-nnn` del [piano di ripresa](../../plans/PIANO-RIPRESA-ORCHESTRATA.md); un'**ondata** è un gruppo di punti, indicato da una lettera (A-I); una **milestone** è una versione con criteri misurabili, in [plans/milestone.json](../../plans/milestone.json).

Nel diagramma, il verde è un'ondata chiusa, l'ambra un'ondata iniziata e il grigio un'ondata ancora aperta; la colonna «Stato» della tabella dice lo stesso a parole.

<!-- piano:inizio -->
Registro del lavoro rimasto: 359 punti, 24.5% chiusi ([piano](../../plans/PIANO-RIPRESA-ORCHESTRATA.md), generato da `scripts/piano_ripresa.py --aggiorna-readme`).

**Prossima versione: v1.3.0** `█████████░░░░░░░░░░░` 46% · 6 nodi fatti su 13 · aperti: R-228, R-033, R-245, R-397, R-434, R-435, R-421. Nodi fatti non vuol dire release pronta: i [criteri](../../plans/milestone.json) sono di più, e li misura `python3 scripts/milestone_pronte.py`.

```mermaid
graph LR
  A["A · Debito di infrastruttura<br/>5/10"]:::incorso
  B["B · Piattaforma<br/>4/47"]:::incorso
  C["C · Contesto<br/>2/8"]:::incorso
  D["D · Milestone e rilascio<br/>55/110"]:::incorso
  E["E · ARC-08 e gioco<br/>2/52"]:::incorso
  F["F · Casi in sospeso e disciplina<br/>4/34"]:::incorso
  G["G · Questo piano e la sua misura<br/>2/10"]:::incorso
  H["H · Documentazione e README a ogni rilascio di piattaforma<br/>2/11"]:::incorso
  I["I · Gli automatismi del grafo e i messaggi di rientro<br/>11/67"]:::incorso
  J["J · Drammaturgia e voce<br/>1/10"]:::incorso
  classDef fatto fill:#2e7d32,color:#fff
  classDef incorso fill:#f9a825
  classDef aperto fill:#eceff1,color:#000
```

| Ondata | Fatti | Stato |
|---|---|---|
| A · Debito di infrastruttura | 5/10 | iniziata |
| B · Piattaforma | 4/47 | iniziata |
| C · Contesto | 2/8 | iniziata |
| D · Milestone e rilascio | 55/110 | iniziata |
| E · ARC-08 e gioco | 2/52 | iniziata |
| F · Casi in sospeso e disciplina | 4/34 | iniziata |
| G · Questo piano e la sua misura | 2/10 | iniziata |
| H · Documentazione e README a ogni rilascio di piattaforma | 2/11 | iniziata |
| I · Gli automatismi del grafo e i messaggi di rientro | 11/67 | iniziata |
| J · Drammaturgia e voce | 1/10 | iniziata |
<!-- piano:fine -->

## Come si rigenera

Il blocco fra i due marcatori non si modifica a mano: lo scrive `scripts/piano_ripresa.py --aggiorna-readme` e lo riallinea solo il job «Blocco del README» di `piano.yml` su `main` (il nome viene dal tempo in cui il blocco stava nel README). `--check-readme` dice se è allineato.
