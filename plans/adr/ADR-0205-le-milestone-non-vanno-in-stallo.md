# ADR-0205 · Le milestone non vanno in stallo

**Stato**: proposta (2026-12-30)
**Data**: 2026-12-30
**Decisione-fonte**: regola di Jfs del 30/12, riportata dal coordinatore (cmsg_019sykApdKEBBe8D8NJyiFEG7aCphd4adzgZ3yupf44CQ1).
**Rapporti**: estende [ADR-0177](ADR-0177-ogni-nodo-del-piano-dichiara-la-sua-milestone.md) (il campo `Milestone:`) e [ADR-0161](ADR-0161-il-lavoro-rimasto-ha-un-registro-con-caselle-e-una-misura.md) (il registro).

## Contesto

R-322 stava sulla v1.2.0 e dipendeva da R-319, aperto sulla v1.6.0: la v1.2.0 non si poteva chiudere prima della v1.6.0. Nessun controllo lo diceva.

## Decisione

1. **Un nodo non sta in una release precedente a quella di una dipendenza ancora aperta.** `piano_ripresa.py --check` esce 1. Le versioni si confrontano come numeri.
2. **Se una parte è finita e l'altra aspetta, il nodo si divide.** I criteri si spostano interi nel nodo che aspetta, mai indeboliti. È una norma di chi scrive il piano: nessun controllo la misura.
3. **Un nodo `[!]` (prova dal vivo o scelta di Jfs) non tiene ferma la release**, salvo che il nodo dichiari `Blocca-release: sì`. Alla chiusura passa alla successiva ed è scritto come limite noto. `--check` avvisa.
4. **Un nodo spostato due volte torna a Jfs**, che lo fa rifare o lo toglie. Ogni spostamento si aggiunge al campo `Spostato: v1.2.0→v1.6.0` (`→v1.7.0` al successivo). `--check` avvisa dalla seconda freccia.
5. **I cicli di dipendenze sono un errore**, come prima.

Una dipendenza senza release (`continuo`, `da-collocare`) non si confronta: `--check` avvisa e la nomina.

`Spostato:` è collocazione, come `Milestone:`: `--diff-nodo` lo ignora quando la storia si allunga, e segnala chi la cancella o la riscrive.

## Alternative considerate

- **Bocciare anche la dipendenza `continuo`.** Scartata: molti nodi continui sono controlli già in piedi, e l'errore fermerebbe il registro su casi che non bloccano niente.
- **Spostare in automatico il nodo alla release della dipendenza.** Scartata: la scelta fra spostare e dividere è di chi conosce il lavoro.

## Conseguenze

- Il controllo guarda la dipendenza diretta. Una catena che passa per un nodo `continuo` produce solo l'avviso.
- Le regole 3 e 4 sono avvisi: il rilascio li legge, niente lo ferma.
- La regola 2 resta affidata alla revisione.
