# Promozione di shapely da testing a stable del 2026-11-27 (ADR-0099)

> Lotto di [PIANO-PIATTAFORMA-DI-SVILUPPO](../../PIANO-PIATTAFORMA-DI-SVILUPPO.md)
> §2, riga di shapely. La regola di ADR-0099 punto 3: 14 giorni e 10 run su
> `main` senza falsi allarmi non spiegati, nessuna misura della piattaforma
> peggiorata, ok del DM. La scelta di Jfs è sulla card del 2026-11-27; le
> misure sono scritte prima del merge, che è del coordinatore.
>
> Scelta di Jfs sulla card del 2026-11-27. Misurato su `main` a 0ea6f358
> (2026-11-29), con i run fino al 2026-11-29 08:26 (bd353021): i run dal 29/11
> al 3/12 non sono contati. Solo la prova in locale (12,5 s, uscita 0) è del
> 2026-12-03.

## Esito

| Condizione | Soglia | Misura | Regge |
|---|---|---|---|
| (a) tempo in testing | 14 giorni | dal 2026-10-23 14:53 (primo run con il passo, 81193336) al 2026-11-29: 37 giorni di calendario, 28 con almeno un run | sì |
| (a) run su `main` | 10 | **263** con il passo attivo; 4 run del 23/10 mattina sono di prima che il passo esistesse e non contano | sì |
| (b) falsi allarmi non spiegati | 0 | 0 rossi del passo in 263 run: tutti stampano «3 piante allineate ai loro programmi» | sì |
| (c) tempo del job principale | non oltre +5% | invariato per costruzione, vedi sotto | sì |
| (c) nessun test in meno | 0 | nessun test toccato | sì |
| (c) nessun passo verde che diventa rosso | 0 | 263 su 263 verdi, e in locale il 3/12 `--tutte --check` esce 0 | sì |
| (d) ok del DM | sì | scelta di Jfs sulla card del 27/11; l'ok sulla PR lo chiede il coordinatore | **da ottenere** |

## Il passo in testing, run per run

[passi-main.tsv](passi-main.tsv): un run per riga (data, id, commit, esito del
run, esito del passo letto dal log, esito dell'API, secondi del job «Validate
skills & scripts», secondi del passo). Il passo ha `continue-on-error`, quindi
l'API lo dà `success` anche quando fallisce: l'esito vero è nel log.

- 263 log del job letti, tra la riga `##[group]Run python scripts/genera_pianta_citta.py --tutte --check` e il gruppo successivo: nessuna riga `##[error]` e in tutti la riga `✓ genera_pianta_citta: 3 piante allineate ai loro programmi`.
- Versione: `shapely==2.2.0` in tutti i 263 log (uv la installa dal wheel `cp313 manylinux_2_28`). Il wheel porta il suo GEOS e i log non lo stampano: la CI non ha visto altre versioni, e in locale lo stesso wheel dà GEOS 3.14.1.
- Python del runner: 3.13.16, 3.13.17 e 3.13.18 (aggiornamenti del runner), stesso esito.
- Durata del passo: mediana 11 s (da 6 a 16), l'1,5% del job.

## I rossi di `main` in quei giorni

Tre run su `main` hanno concluso `failure` dal 23/10, tutti il 2026-11-08 fra le
8:59 e le 10:09 (d0cc674b, c40bb036, c83b95a6): falliscono i passi
`Install typst` e `Strumenti binari da mise.lock` e i job in prova di mise,
mentre il passo delle piante è verde e allineato in tutti e tre. Sono la
mattina in cui si è assestata l'installazione dei binari (promozioni del
2026-11-08), nessun legame con shapely. Degli altri 260, 259 sono verdi e uno (ee912085, 27/11) non ha una
conclusione registrata; il passo delle piante è verde in tutti. Il run
0ea6f358 non era ancora concluso alla misura.

## Il job prima e dopo

Togliere `continue-on-error` non cambia che cosa gira: il passo c'era e girava
con gli stessi comando e versione. Cambia solo che un esito rosso ferma il job.
Per questo il confronto è sul passo, non su una prova a parte:

| | Prima (testing) | Dopo (stable) |
|---|---|---|
| Passo, mediana su 263 run | 11 s | 11 s (stesso comando; in locale 12,5 s il 3/12) |
| Job «Validate skills & scripts», mediana su 263 run | 751 s | 751 s, +0% |
| Passi del job | gli stessi | gli stessi |

La media del job «Validate» negli ultimi 10 run è 802 s, con il passo a 9,5 s. Il
+5% di soglia vale 37 s: il passo ne occupa 11.

## Limiti

- I 263 run sono tutti sulla stessa versione fissata. Una versione nuova di
  shapely passa da testing come un componente nuovo (ADR-0099), e Dependabot
  la propone in una PR che il passo, ora bloccante, boccia se le piante
  cambiano di un byte.
- Il passo prova che shapely e le piante concordano oggi, non che il disegno
  sia giusto: lo dicono le mappe, che il DM guarda.
- La CI non stampa GEOS. Se una build diversa del wheel cambiasse un
  arrotondamento il passo diventerebbe rosso, ed è appunto quello che deve fare.
- Le 3 piante sono in `scripts/piante/`; i passi di PR non sono contati qui,
  la regola chiede i run su `main`.

## Come si torna indietro

Un revert della PR rimette `continue-on-error: true` e il nome «(testing, non
bloccante)»; ADR-0099 punto 4: un componente stable che boccia a torto torna
testing con una PR il giorno stesso, senza discussione.

## Come si rifà

```bash
gh api --paginate "repos/gsamuele78/RumblingStone/actions/workflows/ci.yml/runs?branch=main&event=push&created=>=2026-10-23&per_page=100"
gh api repos/gsamuele78/RumblingStone/actions/runs/{id}/jobs      # job «Validate skills & scripts», tempi dei passi
gh api repos/gsamuele78/RumblingStone/actions/jobs/{job}/logs     # taglia fra «##[group]Run python scripts/genera_pianta_citta.py» e il gruppo dopo
python3 scripts/genera_pianta_citta.py --tutte --check            # in locale, esce 0
```
