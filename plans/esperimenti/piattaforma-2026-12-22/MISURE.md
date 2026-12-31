# Perché il passo pytest si era quadruplicato (P2, R-011, 2026-12-22)

Contesto: fra l'8 e il 21 novembre il passo pytest del job principale è passato
da 258 a 1.127 s di mediana, con prove cresciute del 38%
([promozioni del 25/11](../promozioni-2026-11-25/MISURE.md)). Allora la causa
non era misurata.

## Che cosa dice il comando

`python3 scripts/misura_piattaforma.py RUN_ID` sui primi 10 run di `main` dalle
11:36 dell'8/11 e sugli ultimi 10 fino al 21/11 ([tabella](run-2026-11.tsv)):

| Mediana | primi 10 | ultimi 10 |
|---|---|---|
| passo pytest | 257 s | 1.127,5 s |
| prove | 2.513 | 3.395 |
| secondi per prova | 0,102 | 0,329 |
| job «Validate» | 565 s | 1.442 s |

Le prove crescono di 1,35 volte e ogni prova costa 3,2 volte tanto. Il grosso
della crescita viene quindi dal tempo per prova.

## Dove va il tempo

Le righe di avanzamento di `pytest -q` nel log hanno un orario. Con l'elenco
di `pytest --collect-only` allo stesso commit, nel run 44926595146 del 21/11 tre
blocchi fanno 743 dei 1.380 s: 262 s fra `test_booklets` e
`test_chi_si_incontra`, 305 s fra `test_import_ultraclear` e
`test_instradamento_skill`, 176 s fra `test_ricchezza` e `test_rimandi_pagina`.
Nel run dell'8/11 il blocco più lungo dura 42 s.

In locale, sul commit del 21/11 (un processo, quindi tempi non confrontabili
con la CI):

| Test | Secondi | Note |
|---|---|---|
| `test_capacita_verifica_scheda`, una prova | 161 | non analizzato oltre |
| `test_impronta_creature`, preparazione e una prova | 102 + 98 | sul commit dell'8/11 erano 1,9 + 1,8 |
| `test_ricchezza`, una prova sul Bestiario | 62 | file nuovo del 13/11 |

## La causa di `test_impronta_creature`

`dmcore/sistemi.dati()` rilegge e rianalizza i TOML dei plugin a ogni chiamata.
`genera_creatura.tratti_del_tipo` la chiama per ogni creatura dal 10/11
(677724ec). Con un tracciato sulle chiamate a `tomllib.loads`: 6.770 letture in
60 s. Con una cache temporanea su `_leggi`, fuori dal repo, l'impronta si
calcola in 42 s su 37 file, identica alla fixture, contro i circa 135 s di una
prova sul `main` di oggi.

La cache non è in questa PR: `dmcore` è il motore e questo nodo è una misura.

## Le esecuzioni della suite

`python3 scripts/misura_piattaforma.py --check` il 22/12: tre esecuzioni di
`scripts/tests` (job principale in due metà complementari, Python 3.14 in prova,
versioni minime in `dipendenze.yml`) e nessun doppione. La quadruplicazione di
novembre riguarda la durata del passo, non il numero di esecuzioni.

## Stato di oggi

Run [51018577961](run-51018577961.json): 5.784 prove, passo pytest 632 s in
parallelo, job «Validate» 909 s.

## Limiti

- La causa è trovata per un solo blocco (`test_impronta_creature`); gli altri due
  blocchi restano senza causa.
- Le 6.770 letture, i 42 s con la cache, i 135 s e la tabella dei tempi locali
  vengono da script temporanei della sessione, non salvati nel repo.
- `--check` legge i comandi scritti nei workflow: non conta le righe di una
  `strategy.matrix`, né `release.yml` che richiama `ci.yml`, né un `pytest`
  senza percorso.
- Un run solo di novembre è stato scomposto per blocchi; i tempi del runner
  erano bimodali (circa 860 e 1.370 s con le stesse prove).
- I blocchi sono attribuiti per posizione nell'ordine di raccolta, con
  l'approssimazione di una riga di avanzamento.
- Il confronto non copre la routine settimanale che P2 prevede: il comando
  c'è, nessuno lo lancia ancora da solo.
- I log di GitHub scadono: un run vecchio dà `null` al posto delle prove.
