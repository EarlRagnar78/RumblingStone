# ADR-0162 — La distribuzione su EarlRagnar78 è un allineamento automatico a ogni release stable

**Stato**: accettata (2026-12-02): modello deciso da Jfs, 2026-12-02 (13:26 e 13:30); la configurazione dell'App sull'altro repository resta a Jfs
**Data**: 2026-12-02
**Decisione-fonte**: richiesta di Jfs del 2/12 nel thread «Scrivere il piano di ripresa unificato»
**Rapporti**: nodo R-138 di `plans/PIANO-RIPRESA-ORCHESTRATA.md`; release di [ADR-0100](ADR-0100-il-rilascio-e-una-pr.md); canali di [ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md); GitHub App di R-136

## Contesto

`gsamuele78/RumblingStone` è nato come fork di `EarlRagnar78/Rumblingstone`, un secondo account di Jfs, ed è oggi molto più avanti. Jfs vuole che l'altro repository tenga solo l'ultima release stable e che si aggiorni da solo, mentre tutto lo sviluppo e tutte le release restano su gsamuele78. Lo standard di fatto per questo è un repository di distribuzione che riceve PR automatiche con merge automatico, non un fork che si tira dietro la storia. Dalla sessione di sviluppo non si può leggere l'altro repository, quindi la divergenza reale non è ancora misurata.

## Decisione

1. **Un solo senso, dallo sviluppo alla distribuzione.** A ogni release stable un job di gsamuele78 apre una PR su EarlRagnar78/Rumblingstone e la fa unire in automatico (auto-merge in squash). Nessuna scrittura in senso inverso.
2. **Il contenuto è l'albero del tag.** La PR porta un commit costruito sopra il `main` di EarlRagnar78 con lo stesso albero del tag di release: è un fast-forward, quindi non ci sono conflitti da risolvere. Se qualcosa non torna vince gsamuele78, senza eccezioni.
3. **Prima si misura, poi si scrive.** Prima PR: il job calcola la divergenza (commit avanti e indietro, storia in comune) e la PR elenca i file che sovrascrive. Il job rifiuta di partire se l'albero contiene dati personali.
   **L'archivio sta su EarlRagnar78.** Misurata il 2/12 con `git fetch`: gsamuele78 ha 1.254 commit che EarlRagnar78 non ha, EarlRagnar78 ne ha 15 che gsamuele78 non ha. I 1.254 restano dove sono. Quello che la prima PR toglie dall'albero di EarlRagnar78 sono i suoi 15 commit e il suo stato attuale. Prima della prima PR il job crea da solo, su EarlRagnar78, il ramo `archivio/pre-allineamento` dal suo `main`, se non esiste già, e si ferma se non riesce a crearlo.
4. **Permessi minimi.** Una GitHub App, installata solo su EarlRagnar78/Rumblingstone, con Contents e Pull requests in scrittura; un ruleset con i controlli minimi; auto-merge acceso nelle impostazioni. Chiave e identificativo stanno nell'ambiente `piano`, limitato a `main`, come per R-136.
5. **Canale unstable all'inizio.** Il job nasce in unstable e sale con le regole di ADR-0099; i passi di configurazione sono una card di Jfs con l'opzione consigliata.

## Le conseguenze

- Il repository di distribuzione resta leggibile da chi vuole solo l'ultima stable, e non accumula storia di sviluppo.
- Si perde dall'albero di EarlRagnar78 il suo stato attuale, salvato nel ramo `archivio/pre-allineamento`; si perde la storia comune con il fork originale: è la scelta, ma chi guardasse il confronto fra i due repository vedrebbe una storia diversa.
- Finché Jfs non installa l'App e non attiva l'auto-merge sull'altro repository, il nodo non si può provare; la misura della divergenza richiede il token dell'App o l'accesso del thread a quel repository.
- Un errore nel job può sovrascrivere il contenuto di distribuzione: per questo la PR dichiara in anticipo cosa cambia e l'interruttore `PIANO_OFF` la ferma.
