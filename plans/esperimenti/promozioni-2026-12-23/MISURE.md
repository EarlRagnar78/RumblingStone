# Componenti in testing: chi è pronto per stable (2026-12-23)

Finestra: corse `push` di `ci.yml` su `main` dal 2026-12-09 al 2026-12-23
(14 giorni, 322 corse, 3.564 job). Nessuna promozione fatta.

Esito, lo stesso giorno: con l'ok di Jfs su card sono saliti a stable i
controlli 1-8 delle schede qui sotto; il 9 resta in testing (ADR-0099, secondo
addendum del 2026-12-23).

Come si rifà:

```bash
bash plans/esperimenti/promozioni-2026-12-23/scarica_log.sh /tmp/promo
python3 -I plans/esperimenti/promozioni-2026-12-23/conta_rossi.py /tmp/promo
```

Lo script di scarico parte dal 2026-12-09 fisso. «Rosso» è un passo uscito con
codice diverso da zero, anche quando `continue-on-error` lo mostra verde. Per
ogni passo rosso è stata letta una corsa, non tutte.

## Limiti della misura

- Zero rossi in un passo che non può uscire rosso non prova niente
  (`shellcheck scripts/*.sh || true`).
- I rossi prima del 9/12 non sono stati letti.
- Il +5% di tempo e il «nessun test in meno» di ADR-0099 §3 non sono misurati.
- I passi di `piano.yml` e `milestone.yml` non sono in questa finestra: quelli
  del corpo delle PR girano solo sulle PR.

## Pronti per la scheda (14 giorni, almeno 10 corse, zero rossi)

| Componente | In testing dal | Corse | Che cosa manca |
|---|---|---|---|
| Rimandi per sezione (ADR-0148) | 2026-11-20 | 321 | ok di Jfs, tempo |
| Component evals (ADR-0155) | 2026-11-27 | 321 | ok di Jfs, tempo |
| Indice dei prompt media (ADR-0172) | 2026-12-06 | 321 | ok di Jfs, tempo |
| Verificatori delle regole sulle schede (ADR-0124) | 2026-12-05 | 322 | ok di Jfs, tempo |
| Pedine delle mappe contro le schede | 2026-11-11 | 322 | ok di Jfs, tempo |
| Varianti di stampa compilate e misurate | 2026-12-05 | 322 | ok di Jfs, tempo |
| `shellcheck` su tutti gli `.sh` | 2026-12-05 | 322 | ok di Jfs, tempo |
| Convertitori su Python 3.14 | 2026-12-02 | 322 | ok di Jfs; legato a Python 3.14 |
| Misura dei plugin 3.5 e PF1e (`--check`) | 2026-12-05 | 321 | ok di Jfs, tempo |

La data è quella in cui il nome del passo compare in `ci.yml` (`git log -S`).

## Non pronti

| Componente | In testing dal | Rossi nella finestra | Perché non sale |
|---|---|---|---|
| Standard del volume (ADR-0122) | 2026-11-10 | 322 su 322 | 47 misure sotto soglia: difetti veri, non corretti |
| Sovrapposizione 372-1372 (R-266) | 2026-12-16 | 159 su 159 | scarti veri fra le mappe; 7 giorni |
| Ratchet `[INFERRED]` (ADR-0088) | 2026-10-24 | 77 su 321, fino al 16/12 | debito salito senza aggiornare la baseline: vanno classificati |
| `tools_manifest --ci` | 2026-12-05 | 29 su 321, 9-10/12 | verificatori fuori registro: rilievi veri, da classificare |
| `pip-audit` | 2026-09-24 | 11 su 321 | vulnerabilità vera di Pillow; bloccante vorrebbe dire che ogni CVE nuova ferma i merge |
| Script eseguiti davvero (R-161) | 2026-12-05 | 5 su 322 | 4 il 10/12 sono un falso allarme (`azzera_partita.py --check` rifiuta di girare su `main`), 1 il 19/12 in `bats` |
| Agenti toccati senza esito (ADR-0148) | 2026-11-20 | 0 corse su `main` | gira solo sulle PR: vanno contate le corse di PR, come per le marche di ADR-0109, e qui non sono state contate |
| Python 3.14 | 2026-11-09 | 0 su 322 | non è una promozione normale: ADR-0099 §6 lega il salto a Debian 14 (nodo R-121) |
| Fregio del margine (R-287) | 2026-12-18 | 0 | 5 giorni su 14 |
| `opencv-python-headless`, `jsonschema` | 2026-12-21 | — | 2 giorni su 14: non prima del 2027-01-04 |
| `mcp` e bundle SDK (R-305) | 2026-12-21 | 0 su 69 | non prima del 2027-01-05 |
| `misura_piattaforma`, stato di scena | 2026-12-22 | 0 | 1 giorno; stato di scena è unstable |
| `scikit-learn` | 2026-11-27 | non misurato | usato da `--eval` e dall'instradamento: serve una misura sua |
| `bpy`, `torch`, `piq` | senza data | fuori dalla CI | senza corse non possono salire |
| Tipografia, collaudo e qualità delle mappe, controllo del Bestiario | 7/10 - 10/10 | 0 | nati come rapporti, senza ingresso in testing dichiarato |
| Automatismi del piano (R-120) | unstable | — | PR di promozione #711 aperta in bozza dall'8/12, mai decisa; lo stesso la #712 (R-128) |

## Come sono stati provati gli «zero rossi»

Il conteggio legge le righe `##[error]` nei log, non l'esito del job: con
`continue-on-error` un passo fallito risulta `success`. Tutti i 3.564 log dei
job non saltati sono pieni. Due eccezioni trovate:

- Convertitori su 3.14: una corsa su 322 è fallita allo scarico del repo
  (timeout SSL di GitHub). Lì non ha verificato niente; il job risulta verde.
- Misura dei plugin: un passo saltato su 322.

Nessuno dei nove lancia una suite di test, e nei loro blocchi non ci sono righe
di prove saltate. Restano le voci che i controlli dichiarano di non poter
verificare (ultima corsa letta): Rimandi 759 su 1.839; Verificatori 67 voci e 6
prerequisiti.

## Tempo (criterio del +5%)

Mediane su 322 corse, dai tempi dei passi dell'API. Il job principale,
`Validate skills & scripts`, dura 982 s. I nove passi girano già: toglierne
`continue-on-error` non aggiunge secondi.

| Componente | Mediana del passo | Job | Quota del job |
|---|---|---|---|
| Rimandi per sezione | 7 s | principale | 0,7% |
| Component evals | 2 s | principale | 0,2% |
| Indice dei prompt | meno di 1 s | principale | 0% |
| Pedine delle mappe | 12 s (massimo 114) | stampa, 318 s | 4% |
| Varianti di stampa | 1 s | stampa | 0,4% |
| `shellcheck` | 2 s | script eseguiti | 3% |
| Misura dei plugin | 28 s | Riscontro SRD | 43% di quel job |
| Verificatori delle regole (job) | 201 s | suo, in parallelo | — |
| Convertitori su 3.14 (job) | 54 s | suo, in parallelo | — |

## Che cosa vuol dire «bloccante» qui

Il ruleset di `main` richiede quattro controlli: `Validate skills & scripts`,
`Build skill packages`, `Convertitori (import su 3.13)`, `Riscontro SRD
(ARC-08)`. Un passo fuori da quei quattro job, reso bloccante, diventa rosso ma
non ferma il merge finché Jfs non aggiunge il suo job al ruleset.

## Le schede

Domanda di ogni scheda: «Porto a stable il controllo <nome>?». Scelte: «Sì» (PR
che toglie `continue-on-error`) oppure «No, resta in testing» col motivo.

| # | Componente | Che cos'è | Misura | Con il sì | Consigliata |
|---|---|---|---|---|---|
| 1 | Rimandi per sezione | controlla che «vedi § tale» porti a una sezione che esiste | 321 corse, 0 rosse, 7 s; 759 rimandi non verificabili | un rimando rotto ferma il merge | **Sì** |
| 2 | Component evals | misura che agenti e skill non peggiorino rispetto ai tetti registrati | 321 corse, 0 rosse, 2 s | un peggioramento ferma il merge | **Sì** |
| 3 | Indice dei prompt media | controlla che i prompt delle immagini abbiano intestazione e indice aggiornato | 321 corse, 0 rosse, meno di 1 s | un indice vecchio ferma il merge | **Sì** |
| 4 | Misura dei plugin 3.5 e PF1e | controlla che i dati di regola dei plugin reggano la misura | 321 corse, 0 rosse, 28 s | ferma il merge (il job è richiesto) | **Sì** |
| 5 | Verificatori delle regole | controlla talenti e numeri delle schede contro le regole | 322 corse, 0 rosse, 201 s | job rosso; ferma il merge solo se aggiunto al ruleset | **Sì**, e aggiungerlo al ruleset |
| 6 | Pedine delle mappe | controlla che le pedine puntino a una scheda e abbiano la taglia giusta | 322 corse, 0 rosse, 12 s | job di stampa rosso; non ferma il merge | **Sì** |
| 7 | `shellcheck` | cerca errori negli script di shell | 322 corse, 0 rosse, 2 s | il passo va spostato fuori dal job R-161, che non è pronto | **Sì**, spostandolo nel job principale |
| 8 | Varianti di stampa | prova che lo strumento che confronta le impaginazioni parta e finisca | 322 corse, 0 rosse, 1 s; non giudica la qualità | job di stampa rosso se lo strumento si rompe | **Sì**, sapendo che prova poco |
| 9 | Convertitori su 3.14 | prova che i convertitori si importino con il Python nuovo | 321 corse verificate su 322 | job rosso su una versione che non usiamo ancora | **No**: resta in testing fino al salto a 3.14 (Debian 14) |

## Standard del volume: il controllo funziona, i volumi no

È rosso 322 volte su 322: 46-47 misure sotto soglia (ultima corsa: 15 capitoli
senza introduzione, 12 appendici mancanti, 11 mappe lontane dal testo, 9 senza
chiavi d'area, 1 ritratto). Le soglie e lo standard li ha scelti Jfs (ADR-0122,
card del 10/11 e del 14/12) e l'applicazione ai booklet è il nodo R-293 (PR
#963, in bozza). Rilievo: non correggerlo e non toglierlo; agganciarlo a R-293
e, fino ad allora, farlo fallire solo se il numero sale sopra il valore di oggi.
I singoli rilievi non sono stati riscontrati uno per uno sui PDF.

## PR #711 e #712

Scrivono solo `Promozione: 2026-12-08` sui nodi R-120 e R-128 (da unstable a
testing). Oggi confliggono con `main`: vanno rifatte o chiuse. Lo script le
dice ancora «PRONTO», perché guarda solo età e blocchi.

- **R-120** (automatismi del piano): **No per ora**. La sua misura chiede
  `--check` sotto 100 ms e oggi ne impiega 250, avvio di Python compreso; il
  guadagno in token non è misurato.
- **R-128** (canali dei passi CI): **No**. Il suo criterio principale è aperto
  (le date di canale sui passi) e dipende da R-120.

## Vedere tutti i controlli in prova

Il modo più semplice è il criterio ancora aperto di R-128: un commento
`# canale: testing dal AAAA-MM-GG` sopra ogni passo con `continue-on-error`, e
`--promozioni` che li legge da `ci.yml` come legge i nodi. I pacchetti Python
hanno già canale e data in `binari.CANALI`. Nessun nodo nuovo: una PR.
