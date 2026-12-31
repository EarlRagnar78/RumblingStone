# ADR-0191 · La PR di rilascio si apre da sola, in bozza, quando la milestone è pronta

**Stato**: accettata. Scelta di Jfs il 20/12/2026 sulla card «Sì, PR in bozza» (nodo R-296).
**Rapporti**: completa [ADR-0100](ADR-0100-il-rilascio-e-una-pr.md) (il rilascio è una PR) e [ADR-0152](ADR-0152-la-milestone-pronta-si-misura-su-main.md) (la milestone pronta si misura su main); `milestone.yml` resta in canale testing ([ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md)).

## Contesto

Quando `milestone_pronte.py --pronte` stampa una versione, `milestone.yml` scriveva soltanto «Aprirebbe la issue». Il resto lo faceva una persona: la routine del lunedì chiedeva un thread, il thread spostava «Non rilasciato» sotto `## [X.Y.Z]`, alzava `__version__` e apriva la PR. Il passo meccanico è sempre lo stesso, e a Jfs deve restare il merge.

## Alternative considerate

| Opzione | A favore | Contro |
|---|---|---|
| **Un job di `milestone.yml` apre la PR in bozza** (scelta) | il segnale della milestone c'è già; riusa `release_plan.py` e il modello di `piano.yml` (token della GitHub App, ramo fisso, controllo delle PR esistenti) | codice nostro, una sessantina di righe di shell più le funzioni di `release_plan.py` |
| release-please (googleapis) | è lo standard di fatto: mantiene una Release PR su ramo fisso, aggiornata a ogni merge, e al merge tagga | ricava versione e CHANGELOG dai Conventional Commits ([README](https://github.com/googleapis/release-please/blob/main/README.md)); qui il CHANGELOG è scritto a mano in italiano, i titoli delle PR sono «R-221: …» e il momento del rilascio lo dà una milestone misurata, non la storia dei commit. ADR-0100 lo aveva già scartato per questo |
| changesets | stesso schema, con un file per modifica | pensato per pacchetti npm; chiederebbe un file per ogni PR, contro la regola attuale di una riga in «Non rilasciato» |
| Una issue per versione (piano di ADR-0152 §5) | non scrive nel repo | resta il lavoro a mano; Jfs ha scelto la PR |

Dello standard si tiene l'idea che conta: **una sola PR di rilascio, su ramo fisso, che si unisce a mano**. Il resto non si adatta, e si dice.

## Decisione

1. Il job `rilascio` di `milestone.yml` parte se `--pronte` stampa almeno una versione. Prende la più bassa e apre una PR alla volta.
2. `release_plan.py --decidi X.Y.Z` dice `apri` o `salta` (tag già presente, sezione già nel CHANGELOG, versione non sopra l'ultima, «Non rilasciato» vuoto). `--prepara X.Y.Z` sposta «Non rilasciato» sotto `## [X.Y.Z] - data`, lascia in cima una sezione vuota e alza `__version__`.
3. Mai due PR per la stessa versione: nessuna se ce n'è una aperta con ramo `rilascio/…`; ramo fisso `rilascio/vX.Y.Z`; nessuna se quel ramo ha già una PR in qualunque stato, compresa una chiusa senza unire (chi l'ha chiusa non la vuole riaperta da un bot); se il ramo c'è e la PR no (corsa interrotta fra push e apertura) si apre la PR su quel ramo. Il gruppo di concorrenza non annulla le corse a metà.
4. La PR è in bozza e ha il corpo nelle cinque sezioni del modello. Si apre con il token della GitHub App di `piano.yml`, così partono i controlli richiesti; senza App si lancia `ci.yml` sul ramo.
5. Si spegne con la variabile di repository `RILASCIO_PR_OFF=1`. I permessi di scrittura stanno solo nel job `rilascio`; quello che misura resta in sola lettura.

## Le conseguenze

- A Jfs restano la rilettura delle righe, la revisione della documentazione (R-080, passo umano dichiarato in RILASCIO.md) e il merge. Tag, pacchetti e note continuano a farli `release.yml`.
- La PR non si aggiorna dopo l'apertura, a differenza di release-please: se entra altro lavoro nella sezione «Non rilasciato» di main, va riportato a mano sul ramo, o si chiude la PR e si cancella il ramo perché il bot la riprepari.
- La data è quella di apertura, in UTC.
- Non provato su GitHub: la prova a secco gira in `scripts/tests/test_rilascio.py` con un `gh` finto e un remoto locale. Restano da vedere sul primo rilascio vero il token dell'App e la partenza dei controlli.
- ADR-0152 §3 e §5 dicevano «Aprirebbe la issue»: per la parte del rilascio sono superati da questo.
