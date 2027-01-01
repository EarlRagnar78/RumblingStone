# Riferimento: i dati delle regole `regole.*`

> Forma: **riferimento** (Diátaxis). Elenca le capacità `regole.*` e `creature.png_livelli` che
> R-292 ha portato nei plugin `dnd35` e `pf1e`: file, contenuto, conteggi,
> estrattore e fonte. Come si aggiunge un sistema nuovo sta nella
> [guida per estendere a nuovi sistemi](../how-to/GUIDA-ESTENDERE-A-NUOVI-SISTEMI.md);
> il formato del `sistema.toml` nel [riferimento dei plugin](RIFERIMENTO-PLUGIN-DI-SISTEMA.md).
> Lo stato di lettura (quali capacità hanno un lettore) lo dice
> `plans/esperimenti/r292-audit-usabilita/AUDIT-USABILITA.md`.

## Regole comuni

- I file contengono **nomi e numeri**, mai il testo del manuale (ADR-0126). Ogni voce porta la marca della fonte.
- Si leggono con `dmcore.sistemi.dati(sistema, "regole.x")`. Una capacità che il sistema non ha è dichiarata `non_supportato` con il motivo.
- Ogni file, tranne condizioni e modelli, è generato da un estrattore in `plans/esperimenti/r292-*/`, `r407-*/` o `r408-*/`, con `--scrivi` per rigenerare e `--check` per confrontare. Un file generato non si modifica a mano.
- Ogni estrattore ha un riscontro per conto: le voci attese sono contate sulla fonte e il test fallisce se il numero cambia. I dati delle fonti si leggono da una cache locale indicata da variabile d'ambiente (`RS_SRD_CACHE`, `RS_PRD_CACHE`, `RS_ARK_CACHE`); senza cache i test che la richiedono si saltano.

## Le quattordici capacità

| Capacità | D&D 3.5 | Pathfinder 1e | Estrattore |
|---|---|---|---|
| `regole.condizioni` | `condizioni.toml` | `condizioni.toml` | nessuno: file scritto dalla fonte, prova in `test_condizioni.py` (lotto 1); PF2e ha due liste (`condizioni` 42, `legacy` 1) e la tabella `avventura_per_fonte`, che tiene il solo conto delle condizioni d'avventura (14) senza i nomi |
| `regole.modelli` | `modelli.toml` | `modelli.toml` (3 voci) | nessuno: file scritto dalla fonte (lotto 2) |
| `regole.trappole` | `trappole.toml` (105) | `trappole.toml` (57) | `r292-trappole` |
| `regole.veleni_malattie` | 38 (28 veleni, 10 malattie) | 217 | `r292-veleni-malattie` |
| `regole.ambienti` | `ambienti.toml` (78) | `ambienti.toml` (119: 17 tabelle e 102 pericoli; Core Rulebook 16 e 53, GameMastery Guide 1 e 49) | `r292-ambienti` |
| `regole.archetipi` | non supportato | `archetipi.toml` (2.123) | `r292-archetipi-tratti-domini` |
| `regole.tratti` | non supportato | `tratti.toml` (298) | stesso |
| `regole.domini` | `domini.toml` (22) | `domini.toml` (269) | `r292-domini-35` e `r292-archetipi-tratti-domini` |
| `regole.epico` | `epico.toml` (85: 46 incantesimi, 24 semi, 15 classi) | non supportato | `r292-mitico-epico` |
| `regole.mitico` | non supportato | `incantesimi_mitici.toml` (276) e `mitico_cammini.toml` (339 capacità, 104 oggetti) | stesso e `r407-mitico-cammini` |
| `regole.varianti_classe` | `varianti_ua.toml` (58 varianti di Unearthed Arcana, spente) | non supportato | `r408-varianti-ua` |
| `regole.tabelle_gioco` | `regole_gioco.toml` (25 tabelle) | 24 tabelle | `r292-regole-gioco` |
| `regole.abilita_usi` | 36 abilità, 40 tabelle | 26 abilità, 33 tabelle | `r292-abilita-usi` |
| `creature.png_livelli` | non supportato | `png_livelli.toml` (655, 596 con classi) | `r292-png-livelli` |

I conteggi sono quelli dei file al merge del lotto 12 e li rimisura `audit_usabilita.py`.

`dnd5e` ha `regole.veleni_malattie` con i 14 veleni dell'SRD 5.2.1: nome, via, prezzo, CD, tiro salvezza e, dove il testo li dà, danni come dadi, se la riuscita li dimezza e durata. Nessuna malattia. Estrattore `r320-5x-veleni` (R-320, lotto 2).

`pf2e` ha `regole.trappole` e `regole.veleni_malattie` dall'indice di Archives of Nethys (R-320, lotto 3): pericoli, malattie e maledizioni dei manuali di regole in una lista `regola` e, per lo stesso nome in un manuale più recente, in una lista `legacy` (vale la data di uscita: deduzione dichiarata, perché l'indice lega i doppioni con `remaster_id` e `legacy_id` solo in parte). Quelli d'avventura sono Product Identity di Paizo e restano come conto per fonte (`*_avventura_per_fonte`), senza nomi. L'estrattore `r320-pf2e-pericoli` si ferma se all'indice manca una fonte attesa. Nessuna descrizione di regola.

## Fonti e licenza

- 3.5: SRD d20 (OGL 1.0a), letto dalla copia in Markdown `olimot/srd-v3.5-md` fissata a un commit; per il 3.5 oltre l'SRD, nomi e numeri dai dati PCGen e dalle fonti dichiarate in ogni file (per `varianti_ua.toml`: PCGen, clone in sola lettura); nessun testo dei manuali.
- PF1e: Pathfinder Reference Document (OGL 1.0a), letto dal database `devonjones/PSRD-Data` fissato a un commit.
- 5e: SRD 5.2.1 (CC-BY-4.0), letto dall'API dnd5eapi.co; la frase di attribuzione sta in `LICENSES.md`.
- Prima di dichiarare un numero «dell'SRD» lo si misura sulla fonte (ADR-0121).

## Limiti noti

- Il 3.5 non ha dati per tratti e mitico. Le varianti di classe coperte sono le sole di Unearthed Arcana che PCGen trascrive (`varianti_ua.toml`), senza le formule dei bonus; quelle degli altri manuali mancano.
- Mitico PF1e: i bonus scritti dentro la prosa di capacità e oggetti non sono dati. I domini del 3.5 sono i 22 dell'SRD, senza i 13 di «Divine Domains and Spells».
- Combattimento e magia in prosa (manovre, regole non tabellari) non sono dati: restano criterio aperto.
- Le abilità e le CD dei libri oltre il Core PF1e non sono coperte.
- Epico: mancano classi di prestigio, mostri e oggetti epici del 3.5 e il livello epico PF1e.
- PNG con livelli di classe: i 655 del PRD sono dati (lotto 17); il 3.5 non ha una tabella equivalente nell'SRD.
- Lettori: le tredici capacità (le 12 `regole.*` con dati, più `creature.png_livelli`) si leggono con `python3 scripts/dm.py regola <capacità> [chiave]` (R-297). «Lettore» vuol dire che il comando esiste, non che qualcuno lo usi: la prova al tavolo resta a Jfs.
