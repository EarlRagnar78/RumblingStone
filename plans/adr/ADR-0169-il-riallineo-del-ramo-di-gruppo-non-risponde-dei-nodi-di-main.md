# ADR-0169 — Il riallineo del ramo di gruppo non risponde dei nodi di main

**Stato**: accettata (2026-12-05)
**Data**: 2026-12-05
**Decisione-fonte**: Jfs su card, «Sì, eccezione per i riallinei» (5/12), con il via del coordinatore alle 05:55.
**Rapporti**: precisa la regola 10 di [ADR-0161](ADR-0161-il-lavoro-rimasto-ha-un-registro-con-caselle-e-una-misura.md) (il coordinatore serializza piano e merge, e ogni PR tocca solo il proprio nodo) per le PR verso un ramo `campaign-group-*`; nodo R-156.

## Contesto

Il job «Registro, README e nodo della PR» di `piano.yml` confronta il piano della base con quello della testa e boccia la PR se cambia un nodo diverso da quello dichiarato in «Nodo:». Verso main funziona. Verso il ramo di gruppo no: un riallineo porta dentro tutto quello che main ha fatto nel frattempo, e il piano di main ha nodi cambiati da altre PR, già controllate quando sono entrate su main. La #633 (riallineo di `campaign-group-rumblingstone`, 159 file) era verde su tutto tranne questo controllo, che segnalava R-020, R-059, R-119 e R-144.

## Decisione

1. `piano_ripresa.py --diff-nodo BASE TESTA NODO` accetta `--main FILE`, il piano di main. Un nodo uguale nella testa alla sua copia su main (stato, titolo e campi, senza `Ordine`) è arrivato da main e non conta; nemmeno un nodo che manca sia dalla testa sia da main.
2. `piano.yml` passa `--main` solo quando la base della PR è un ramo `campaign-group-*`, con il piano del main che la PR ha portato dentro (`git merge-base HEAD origin/main`), non quello della punta di oggi: se main va avanti durante la revisione, un nodo importato non diventa una modifica della PR. Verso main la base è main, e il comportamento resta quello di prima.
3. Un nodo che la PR cambia in modo diverso da main resta segnalato: il riallineo non diventa una porta per modifiche di piano non dichiarate.

## Alternative considerate

- **Dichiarare nella PR di riallineo tutti i nodi toccati da main.** «Nodo:» ne accetta uno solo, e la lista cambierebbe a ogni merge su main durante la revisione.
- **Saltare il controllo per le PR verso il ramo di gruppo.** Più semplice, ma lascerebbe passare anche le modifiche al piano fatte a mano nel ramo di gruppo.
- **Un «Nodo: nessuno (riallineo)»**: il controllo lo salta già, ma toglie la tracciabilità al riallineo, che invece porta un nodo (R-054 nella #633).

## Le conseguenze

Quello che si guadagna: i riallinei passano il controllo senza deroghe a mano, e il controllo resta pieno verso main.

Quello che si paga: un secondo `git show` nel job, e una dipendenza da `origin/main` nel checkout (il job fa già `fetch-depth: 0`). Se una PR verso il ramo di gruppo cambia un nodo esattamente come l'ha cambiato main, il controllo non la distingue da un riallineo: è il caso voluto. Una PR `pull_request` gira sulla merge ref, quindi la #633 vede l'eccezione solo dopo aver ripreso main con questo workflow.
