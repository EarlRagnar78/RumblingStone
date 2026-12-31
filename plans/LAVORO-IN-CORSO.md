<!-- generata da scripts/lavoro_in_corso.py: non si scrive a mano.
     Fonte curata: plans/lavoro-in-corso.json. Rigenera: python3 scripts/lavoro_in_corso.py -->

# Lavoro in corso

Istantanea del 2026-12-22 16:26 UTC, generata da `scripts/lavoro_in_corso.py`: non si
scrive a mano. Si corregge il registro `plans/lavoro-in-corso.json`, poi si
rigenera con `python3 scripts/lavoro_in_corso.py` (`--fetch` per aggiornare
prima i rami, `--offline` senza rete). Dipende da rete, clone e macchina: è
una fotografia, non un cancello. Ciò che è già su `main` sta in `MEMORIA.md`.

## Filoni

| Filone | Stato | Canale | PR | Rami | Cartelle condivise | Thread | Aspetta | Prossimo |
|---|---|---|---|---|---|---|---|---|
| **Registro e runner unico delle misure dei componenti**<br>`misure-agenti` | `in-corso` | — | — | `claude/project-thread-2yp4ga` | `agenti-eval-2026-11-27`<br>`instradamento-coda` | Misurare e migliorare agenti, skill e automatismi | — | finire la bozza della PR #544 (ADR-0155) e portarla a pronta |
| **Allineare i sette piani fermi**<br>`piani-fermi` | `in-corso` | — | — | `claude/project-thread-198cay` | `audit-settimanale/piani-fermi-2026-11-27` | Allineare i sette piani fermi | — | chiusure con prova e numeri aggiornati nella PR #542, poi da bozza a pronta |
| **Preparare la sessione del 30 novembre (ARC-07 DEF-4 e DEF-5)**<br>`serata-30-novembre` | `aspetta-jfs` | — | — | `claude/project-thread-3o4an2` | `serata-2026-11-30`<br>`tavole-serata-2026-11-30` | Preparare la sessione del 30 novembre | la revisione e il merge della PR #541 (pronta, ADR-0156) prima della serata | dopo il merge, il corredo della serata con dm.py corredo --stampa |
| **Allineare i Doni di Hella nei rimandi**<br>`doni-di-hella` | `in-corso` | — | — | `claude/project-thread-fm157b` | — | Allineare i Doni di Hella nei rimandi | — | TRASVERSALE T9-bis nella bozza #539, poi pronta per la revisione |
| **Provare la trascrizione locale della serata**<br>`trascrizione-locale` | `fermo` | — | [#424](https://github.com/gsamuele78/RumblingStone/pull/424) bozza, 23 g fa | `claude/project-thread-kcq3f8` | — | Provare la trascrizione locale della serata | una decisione: il thread è risolto ma la bozza #424 è ancora aperta (ADR-0135 prenotato) | riprendere la prova su GPU locale o chiudere la PR e liberare ADR-0135 |
| **Immagini FLUX del Drappo (D2) sul portatile 4050**<br>`drappo-flux` | `aspetta-jfs` | — | — | — | `drappo-flux-2026-11-16`<br>`drappo-flux-kaggle-2026-11-21`<br>`drappo-flux-kaggle-2026-11-25`<br>`drappo-flux-kaggle-2026-11-27`<br>`prove-4050-risultati`<br>`kaggle-2026-11-18` | Scrivere lo script FLUX per il 4050 | guardare i confronti, o lanciare scripts/prove-4050/drappo-flux.sh sull'ASUS, e scegliere A o B; niente è mai girato su GPU locale | con la scelta, il lotto D2 delle immagini del Drappo |
| **Agenti e cascate: vincolo delle skill, custode della memoria, documentazione automatica**<br>`agenti-e-cascate` | `in-prova` | `testing` | — | — | `agenti-2026-11-20`<br>`custode-memoria-2026-11-27`<br>`documentazione-automatica-2026-11-27` | Vincolare gli agenti all'uso delle skill (con Creare l'agente custode della memoria e Garantire che la documentazione si aggiorni da sola) | — | le regole sono su main; si misura nel canale testing (ADR-0099) prima di dirle stabili |
| **Rendere visibile il lavoro in corso (questa pagina)**<br>`lavoro-in-corso` | `in-corso` | `testing` | — | `claude/project-thread-65g5a1` | — | Rendere visibile il lavoro in corso | — | PR del registro e dello script, poi la documentazione |
| **Mura di Hammerfist nel 372 a 10,5 m e quote a colpo d'occhio (R-338)**<br>`mura-hammerfist-372` | `in-corso` | — | [#963](https://github.com/gsamuele78/RumblingStone/pull/963) bozza, 2 g fa (dal thread)<br>[#893](https://github.com/gsamuele78/RumblingStone/pull/893) bozza, 8 g fa (dal thread) | `claude/r-mura-1372-1222` | `mura-quote-2026-12-22` | Chiarire il Salto della Fiamma di Tordek | le domande del DM di MS-0561 (gru, argani, drago a 19,5 m, GS di M7-B, passaggio segreto) | PR del ramo quando il coordinatore dà il via |

Stati: `in-corso` qualcuno ci lavora: thread aperto o PR che si muove · `aspetta-jfs` fermo su una decisione, una prova o una revisione del DM · `in-prova` su main o quasi, in canale testing: si misura prima di dirlo finito · `fermo` nessuno ci lavora: da riprendere, chiudere o portare.

## Senza filone

Ciò che si muove e il registro non nomina: o entra in un filone, o si chiude.

### PR aperte

| PR | Titolo | Ramo |
|---|---|---|
| [#1056](https://github.com/gsamuele78/RumblingStone/pull/1056) bozza, oggi | R-322 lotto 2: base dal titolo, loxo guerriero a GS 4, non verificabili da 80 a 74 | `claude/project-thread-i760ts` |
| [#1049](https://github.com/gsamuele78/RumblingStone/pull/1049) bozza, oggi | R-238 lotto 1: l'interfaccia locale generica | `claude/project-thread-903pqe` |
| [#1047](https://github.com/gsamuele78/RumblingStone/pull/1047) bozza, -1 g fa | R-011: la misura della piattaforma in un comando (P2) | `claude/project-thread-ecea8c` |
| [#1044](https://github.com/gsamuele78/RumblingStone/pull/1044) bozza, oggi | R-299: il nodo dipende anche da R-288 | `claude/piano-r299-dip-r288` |
| [#1040](https://github.com/gsamuele78/RumblingStone/pull/1040) bozza, oggi | R-332: nodo per le mappe staccabili senza etichette per le miniature | `claude/piano-mappe-staccabili` |
| [#1025](https://github.com/gsamuele78/RumblingStone/pull/1025) pronta, oggi | Bump the pip-settimanale group across 1 directory with 6 updates | `dependabot/pip/pip-settimanale-b02449b2f3` |
| [#1001](https://github.com/gsamuele78/RumblingStone/pull/1001) bozza, oggi | R-056: STANDARD-STAMPA riconciliato, residui dichiarati | `claude/project-thread-htcx3e` |
| [#994](https://github.com/gsamuele78/RumblingStone/pull/994) pronta, 1 g fa | Update transformers requirement from >=5.27.0 to >=5.27.1 in /converters/pdf-to-md-engine in the convertitori-settimanale group across 1 directory | `dependabot/pip/converters/pdf-to-md-engine/convertitori-settimanale-d9a4275f5f` |
| [#980](https://github.com/gsamuele78/RumblingStone/pull/980) bozza, 1 g fa | Piano: Visto di R-184 (PR #971) | `piano/visto-R-184-971` |
| [#975](https://github.com/gsamuele78/RumblingStone/pull/975) bozza, oggi | R-267: il cortile del 372 sulla mappa H3-1 (cortile sfondato) | `claude/project-thread-shauur-r267b` |
| [#972](https://github.com/gsamuele78/RumblingStone/pull/972) bozza, 1 g fa | R-267: il cortile del 372 sulla mappa 2A del 1372 | `claude/project-thread-shauur-r267` |
| [#970](https://github.com/gsamuele78/RumblingStone/pull/970) bozza, 2 g fa | R-269: ARC08-DEF-3 Dalle profondità, master della Sessione 3 | `claude/project-thread-shauur-r269` |
| [#967](https://github.com/gsamuele78/RumblingStone/pull/967) bozza, 2 g fa | R-290: il fregio è una linguetta lunga con le parti del capitolo e il nastro in basso | `claude/project-thread-05hpme` |
| [#966](https://github.com/gsamuele78/RumblingStone/pull/966) bozza, oggi | R-140: --thread legge il thread.tsv che il nodo prescrive | `claude/project-thread-rb5scb` |
| [#957](https://github.com/gsamuele78/RumblingStone/pull/957) pronta, 2 g fa | R-161: la prova bats non clona in rete, la finestra dei 14 giorni riparte dal 19/12 | `claude/project-thread-6j14jm` |
| [#952](https://github.com/gsamuele78/RumblingStone/pull/952) pronta, oggi | Piano: riallinea il blocco del README | `piano/readme` |
| [#734](https://github.com/gsamuele78/RumblingStone/pull/734) bozza, 8 g fa | docs(piano): Visto per R-174, criteri verificati | `claude/visto-r174-1796835654` |
| [#725](https://github.com/gsamuele78/RumblingStone/pull/725) bozza, 8 g fa | R-117, quarto lotto: tetto di piano_ripresa su --ordine e --rientro | `claude/r117-lotto4-1796829609` |
| [#722](https://github.com/gsamuele78/RumblingStone/pull/722) bozza, 8 g fa | R-117, terzo lotto: tetto di fase1 e JSON compatto di validate_docs --sorgenti | `claude/r117-lotto3-1796828528` |
| [#718](https://github.com/gsamuele78/RumblingStone/pull/718) bozza, 8 g fa | docs(piano): Visto con rimando e criteri per R-144, già su main | `claude/visto-r144-1796828316` |
| [#717](https://github.com/gsamuele78/RumblingStone/pull/717) bozza, 8 g fa | docs(piano): Visto con rimando e criteri per R-020, già su main | `claude/visto-r020-1796828313` |
| [#715](https://github.com/gsamuele78/RumblingStone/pull/715) bozza, 8 g fa | docs(piano): Visto con rimando e criteri per R-152, già su main | `claude/visto-contesto-1796828091` |
| [#712](https://github.com/gsamuele78/RumblingStone/pull/712) bozza, 13 g fa | Piano: promozione di R-128 da unstable a testing | `piano/promozione-R-128` |
| [#711](https://github.com/gsamuele78/RumblingStone/pull/711) bozza, 13 g fa | Piano: promozione di R-120 da unstable a testing | `piano/promozione-R-120` |
| [#709](https://github.com/gsamuele78/RumblingStone/pull/709) pronta, oggi | Bump actions/create-github-app-token from 3.3.0 to 3.5.0 in the azioni-settimanale group across 1 directory | `dependabot/github_actions/azioni-settimanale-3572b65123` |
| [#601](https://github.com/gsamuele78/RumblingStone/pull/601) bozza, 13 g fa | R-147: bozze alfa di Portale e Sala e del Piano del Fuoco | `claude/project-thread-vyf28r` |

### Rami `claude/*` con commit negli ultimi 14 giorni, senza PR aperta né posto

- `claude/lotto-a-catene`: ultimo commit 13 giorni fa
- `claude/project-thread-1ctley`: ultimo commit 12 giorni fa
- `claude/project-thread-6jfr9b`: ultimo commit 0 giorni fa
- `claude/project-thread-6xm5ei-misure-r138`: ultimo commit 13 giorni fa
- `claude/project-thread-9mb7pg`: ultimo commit 7 giorni fa
- `claude/project-thread-bqy768`: ultimo commit 0 giorni fa
- `claude/project-thread-crdmco`: ultimo commit 12 giorni fa
- `claude/project-thread-crdmco-r216`: ultimo commit 12 giorni fa
- `claude/project-thread-j4e89u`: ultimo commit 11 giorni fa
- `claude/project-thread-mf41hh`: ultimo commit 9 giorni fa
- `claude/project-thread-rr5y9v`: ultimo commit 12 giorni fa
- `claude/r-082-taglio-readme`: ultimo commit 12 giorni fa
- `claude/r178-lotto12`: ultimo commit 12 giorni fa
- `claude/r218-gruppo-a-razza`: ultimo commit 12 giorni fa
- `claude/r218-gruppo-b-dv`: ultimo commit 12 giorni fa
- `claude/r218-gruppo-c-ca`: ultimo commit 12 giorni fa
- `claude/r218-gruppo-d-prosa`: ultimo commit 12 giorni fa
- `claude/r218-gruppo-deathlock`: ultimo commit 12 giorni fa
- `claude/r218-razza-scritta`: ultimo commit 12 giorni fa
- `claude/r219-attacchi-naturali`: ultimo commit 12 giorni fa
- `claude/r220-ca-velocita`: ultimo commit 12 giorni fa
- `claude/r225-booklet-livello-notte-alba-1213-2`: ultimo commit 1 giorni fa
- `claude/r225-carte-1212`: ultimo commit 10 giorni fa
- `claude/r225-combattimento-230pf`: ultimo commit 10 giorni fa
- `claude/r225-correzioni-def4-1212`: ultimo commit 10 giorni fa
- `claude/r225-correzioni-pregen-1212`: ultimo commit 10 giorni fa
- `claude/r225-guardie-reali-1212`: ultimo commit 9 giorni fa
- `claude/r225-m7b-argani-gruppo-1212`: ultimo commit 9 giorni fa
- `claude/r225-partenza-tordek-1212`: ultimo commit 9 giorni fa
- `claude/r225-pf230-quota-1212`: ultimo commit 10 giorni fa
- `claude/r225-pregen-arc08-1212`: ultimo commit 9 giorni fa
- `claude/r225-regole-salto-e-calci`: ultimo commit 10 giorni fa
- `claude/r225-rilievi-1212`: ultimo commit 10 giorni fa
- `claude/r225-schede-arc08-1212`: ultimo commit 10 giorni fa
- `claude/r225-schede-artefatti-1212`: ultimo commit 9 giorni fa
- `claude/r225-schede-artefatti-1213`: ultimo commit 9 giorni fa
- `claude/r225-sequenza-rubino-1213`: ultimo commit 9 giorni fa
- `claude/r225-stop-dopo-salto-1212`: ultimo commit 9 giorni fa
- `claude/r225-stop-pegno-1212`: ultimo commit 10 giorni fa
- `claude/r225-voto-scheda2-1212`: ultimo commit 9 giorni fa
- `claude/r226-chiudere-inferred-hella-thorik`: ultimo commit 10 giorni fa
- `claude/r226-stato-gruppo`: ultimo commit 10 giorni fa
- `claude/r292-conto-per-nome-1797843991`: ultimo commit 1 giorni fa
- `claude/r303-pillow-cve`: ultimo commit 0 giorni fa
- `claude/specchietto-click-durik-179752330521598`: ultimo commit 5 giorni fa
- `claude/visti-r020-r179-r147-r174-1796835255`: ultimo commit 12 giorni fa
- `claude/visti-regole`: ultimo commit 11 giorni fa

### Cartelle condivise toccate negli ultimi 14 giorni

| Cartella | Toccata | Titolo del LEGGIMI |
|---|---|---|
| `alone-etichette-mappe` | 2026-12-22 | — |
| `ambienti-flux-r050-2026-12-03` | 2026-12-22 | — |
| `arc08-analisi-esterne-2026-12-15` | 2026-12-16 | — |
| `arc08-def-2026-12-16` | 2026-12-16 | — |
| `audit-readme-2026-12-09` | 2026-12-09 | — |
| `audit-regole-pg-dm-2026-12-22` | 2026-12-22 | — |
| `bozze-jfs-2026-12-13` | 2026-12-13 | — |
| `colloca-banco-2026-12-10` | 2026-12-10 | Banco di prova di `piano_ripresa.py --colloca` (R-139, 10/12/2026) |
| `confronto-2A-2026-12-22` | 2026-12-22 | — |
| `consumi` | 2026-12-22 | Contatore dei token e sveglia del coordinatore (nodi R-144 e R-152, ADR-0163 e ADR-0166) |
| `fonti-nomi-armi-golarion-2026-12-10` | 2026-12-10 | — |
| `fregio-piede-2026-12-22` | 2026-12-22 | Fregio e piè di pagina: le due prove |
| `fregio-prova` | 2026-12-19 | — |
| `fregio-r290` | 2026-12-19 | — |
| `giudice-impaginazione-2026-12-05` | 2026-12-18 | — |
| `giudice-prosa-2026-12-05` | 2026-12-16 | — |
| `hammerfist-immagini-2026-12-22` | 2026-12-22 | — |
| `indice-2026-12-22` | 2026-12-22 | — |
| `mappe-r267` | 2026-12-21 | — |
| `memoria-storica-2026-12-16` | 2026-12-16 | — |
| `milestone-piano-2026-12-09` | 2026-12-09 | — |
| `milestone-pr-2026-12-20` | 2026-12-20 | Milestone sulle PR, 20/12/2026 (R-184, ADR-0190) |
| `non-verificabili-2026-12-10` | 2026-12-10 | — |
| `pacchetto-stampa-2026-12-13` | 2026-12-14 | — |
| `pathfinding-mappe-2026-12-22` | 2026-12-22 | — |
| `pipeline-ibride-2026-12-18` | 2026-12-22 | — |
| `plugin-dm-2026-12-21` | 2026-12-21 | — |
| `pr-aperte` | 2026-12-21 | — |
| `pregen-rigenera-2026-12-16` | 2026-12-18 | — |
| `progettare-ux-dm` | 2026-12-22 | — |
| `prova-modelli-2026-12-22` | 2026-12-22 | — |
| `r048-inferred-2026-12-09` | 2026-12-09 | — |
| `r185` | 2026-12-09 | — |
| `regole-copertura-2026-12-09` | 2026-12-09 | — |
| `regole-copertura-2026-12-20` | 2026-12-21 | — |
| `regole-copertura-2026-12-21` | 2026-12-21 | — |
| `residui-bestiario-2026-12-10` | 2026-12-10 | — |
| `roadmap-motore-2026-11-08` | 2026-12-21 | — |
| `schede-non-verificabili-2026-12-22` | 2026-12-22 | — |
| `stampa-prova-adr0133` | 2026-12-21 | — |
| `stampe-decisione-2026-12-13` | 2026-12-13 | — |
| `standard-vs-custom-2026-12-21` | 2026-12-21 | — |
| `struttura-archi-def-2026-12-09` | 2026-12-09 | — |
| `tabelle-prova` | 2026-12-18 | — |
| `tabelle-r345` | 2026-12-22 | — |
| `tattica-re-r173-2026-12-05` | 2026-12-10 | — |
| `tavolo-del-dm-2026-12-16` | 2026-12-16 | — |
| `validatore` | 2026-12-12 | — |

## Da aggiornare o ferme

- `misure-agenti`: la PR #544 non è più aperta, il filone va aggiornato
- `piani-fermi`: la PR #542 non è più aperta, il filone va aggiornato
- `serata-30-novembre`: la PR #541 non è più aperta, il filone va aggiornato
- `doni-di-hella`: la PR #539 non è più aperta, il filone va aggiornato
- `misure-agenti`: aggiornato il 2026-11-27, 25 giorni fa
- `piani-fermi`: aggiornato il 2026-11-27, 25 giorni fa
- `serata-30-novembre`: aggiornato il 2026-11-27, 25 giorni fa
- `doni-di-hella`: aggiornato il 2026-11-27, 25 giorni fa
- `trascrizione-locale`: aggiornato il 2026-11-27, 25 giorni fa
- `drappo-flux`: aggiornato il 2026-11-27, 25 giorni fa
- `agenti-e-cascate`: aggiornato il 2026-11-27, 25 giorni fa
- `lavoro-in-corso`: aggiornato il 2026-11-27, 25 giorni fa

## Canali della piattaforma (ADR-0099)

Il canale di ogni componente viene da `plans/PIANO-PIATTAFORMA-DI-SVILUPPO.md` §2: per ora la fonte è
scritta a mano, finché il lotto P1 del piano non porta il canale in
`binari.py`. unstable, poi testing (versione fissata, CI non bloccante,
misura prima e dopo), poi stable dopo 14 giorni e 10 run su `main` con
l'ok del DM.

stable **43** · testing **19** · unstable **19** · uscito **1** · non-si-adotta **0** · altro **3**

| Componente | Canale | Dal | Che cosa dice il piano | Riga |
|---|---|---|---|---|
| pip-audit | `testing` | 2026-09-24 | testing (non bloccante dal 2026-09-24, non è mai salito) | [55](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L55) |
| shellcheck | `testing` | — | testing (`\|\| true`); stable con A6 di AMBIENTE | [56](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L56) |
| riscontro SRD (`riscontro_srd.py` con l'SRD 3.5 e il PRD PF1e in cache, OGL 1.0a) | `testing` | — | testing da questa PR (P11, ADR-0103) | [71](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L71) |
| verifica dei rimandi per sezione (`verifica_rimandi.py`, ADR-0148) | `testing` | 2026-11-20 | testing dal 2026-11-20 (`continue-on-error`); stable non prima del 2026-12-04 | [73](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L73) |
| cricchetto degli agenti (`prove_skill.py cricchetto --rigoroso`, ADR-0148) | `testing` | 2026-11-20 | testing dal 2026-11-20 (`continue-on-error`); stable solo dopo la misura dell'oscillazione e i 14 giorni | [74](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L74) |
| hook del custode della memoria (`--hook-merge`, `--hook-scrittura`, ADR-0151) | `testing` | 2026-11-27 | testing dal 2026-11-27: il merge si ferma solo per righe tolte non archiviate o `MEMORY.md` oltre 16.384 byte (card aperta al DM), la scrit… | [76](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L76) |
| milestone pronte (`milestone_pronte.py` sul registro `plans/milestone.json`, ADR-0152) | `testing` | — | testing dal merge (workflow `milestone.yml`, push su main e lunedì 06:35 UTC, solo riepilogo); stable dopo 14 giorni e 10 run su main senza… | [77](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L77) |
| instradamento degli agenti (`instradamento_agenti.py --check`, ADR-0154) | `testing` | — | testing dal merge (`continue-on-error`); stable non prima di 14 giorni, con le sette condizioni di ADR-0154 (10 run su main, 3 su PR che ca… | [78](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L78) |
| metriche dei classificatori (`eval_metriche.py`, ADR-0154) | `testing` | — | testing con il cancello che la usa, e sale con lui | [79](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L79) |
| lavoro in corso fuori da main (`lavoro_in_corso.py`, registro `plans/lavoro-in-corso.json… | `testing` | — | testing dal merge: in CI solo `--check` sul registro, offline; la pagina dipende da rete e macchina e non diventa un cancello | [80](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L80) |
| contesto di un thread (`misura_contesto.py`, tetto in `plans/contesto/tetto.json`, ADR-01… | `testing` | — | testing dal merge, solo da riga di comando: `--check` non è in CI perché `claude` chiede una chiave (CLI unstable). Stable non prima di 14… | [81](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L81) |
| scikit-learn | `testing` | 2026-11-27 | testing dal 2026-11-27 (Jfs: «le librerie standard de facto della community») | [100](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L100) |
| jsonschema | `testing` | 2026-12-21 | testing dal 2026-12-21 (scelta di Jfs sulla card: «jsonschema e importa tutte le dipendenze», ruote compilate incluse) | [101](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L101) |
| mcp | `testing` | 2026-12-21 | testing dal 2026-12-21 (Jfs, 14:03Z: banco di prova, poi stable al posto del server a mano) | [102](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L102) |
| opencv-python-headless | `testing` | 2026-12-21 | testing dal 2026-12-21, richiede l'ok del DM sulla PR #943 per entrare in `requirements-dev.txt`; stable non prima di 14 giorni e 10 run su… | [103](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L103) |
| bpy, torch, piq | `testing` | — | testing locale (non girano in CI: ADR-0084) | [104](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L104) |
| pdfcpu | `testing` | — | testing (non provato in CI) | [119](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L119) |
| Chromium | `testing` | — | testing finché non c'è Chrome for Testing fissato (D10 di AMBIENTE) | [120](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L120) |
| agenti: instradamento misurato (`--eval`, `--check`) | `testing` | — | testing | [147](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L147) |
| mypy | `unstable` | — | unstable, non si adotta | [61](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L61) |
| pyright | `unstable` | — | unstable | [62](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L62) |
| pre-commit (framework) | `unstable` | — | unstable, non si adotta; la riga in `requirements-dev.txt` è un residuo da togliere | [65](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L65) |
| scala dei modelli (`scala_modelli.py`, hook PreToolUse su Agent, ADR-0158) | `unstable` | — | unstable: nessuna promozione finché il registro non mostra quante volte la scala avrebbe fatto salire un agente e se l'esito oscilla fra du… | [82](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L82) |
| spaCy, Stanza | `unstable` | — | unstable | [105](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L105) |
| it_core_news_md | `unstable` | — | unstable | [106](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L106) |
| bm25s | `unstable` | — | unstable · promozione a testing con la misura di `--colloca-misura` rifatta col BM25 di bm25s, identica a quella in stdlib, e con un guadag… | [107](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L107) |
| mapie | `unstable` | — | unstable · promozione come bm25s, con la copertura conforme misurata da `misura` e non da una copia in stdlib | [108](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L108) |
| sentence-transformers | `unstable` | — | unstable · adottato nel modo completo (ADR-0180): +0,055 di AURC sui titoli, IC95 [+0,020; +0,093]; promozione con la misura su richieste v… | [109](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L109) |
| multilingual-e5-small (`intfloat/multilingual-e5-small`) | `unstable` | — | unstable · licenza MIT dalla card; stessa promozione di sentence-transformers | [110](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L110) |
| paraphrase-multilingual-MiniLM-L12-v2 | `unstable` | — | unstable · licenza Apache-2.0 dalla card; da solo fa il 45,9% sui titoli, peggio del BM25 (p=0,01), e conta dentro la media di dieci voti | [111](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L111) |
| pandoc, xelatex | `unstable` | — | unstable (catena non pronta) | [121](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L121) |
| LanguageTool, java, mvn | `unstable` | — | unstable (facoltativo) | [122](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L122) |
| Blender | `unstable` | — | unstable fuori CI; il piano di scena è stdlib e stable | [123](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L123) |
| ComfyUI, distrobox | `unstable` | — | unstable fuori CI | [124](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L124) |
| LLM locale per la prosa | `unstable` | — | unstable | [125](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L125) |
| CLI `claude` (Claude Code) | `unstable` | — | unstable fuori CI: chiede una chiave e costa token; `binari.py` la elenca fra gli opzionali | [126](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L126) |
| mappe: 3D e immagini | `unstable` | — | unstable | [142](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L142) |
| prosa: sintassi | `unstable` | — | unstable | [144](PIANO-PIATTAFORMA-DI-SVILUPPO.md#L144) |

Gli stable sono 43 e stanno nel piano, con le loro misure.

## Dove guardare

- `MEMORIA.md`: ciò che è già su `main`, decisioni aperte e lista viva dei piani.
- `plans/contenuti-nei-rami.json` e `python3 scripts/contenuti_nei_rami.py --fetch`:
  i file che stanno in un ramo e mai su `main`.
- I thread cloud: claude.ai/code. Le cartelle `mnt` della tabella stanno in
  `/mnt/project-files` sulla macchina dei thread, non sul PC del DM.
- Le sessioni locali di Claude Code: `claude --resume`. OpenCode tiene le sue
  sessioni per conto suo (`opencode`, elenco delle sessioni).
