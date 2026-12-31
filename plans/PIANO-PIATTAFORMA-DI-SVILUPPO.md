# PIANO — La piattaforma di sviluppo: una versione stabile, componenti misurati

> **Stato**: 🟡 in corso (2026-10-23). Fatti P0, P3, P4, P7, P9, P10, P11 e P12 (P10, P11 e P12 con il loro componente ancora in testing); P5 a metà (uv installa, manca il lock di A3); P8 avviata (job 3.14 non bloccante dal 2026-11-09). Restano P1, P2, P5, P6 e P8. D1-D8 decise. Il 2026-11-08 ruff, uv e `converters/` salgono a stable ([misura](esperimenti/promozioni-2026-11-08/MISURE.md)); il 2026-11-25 salgono pytest-xdist e cinque cancelli del repo (ADR-0109, 0114, 0118, 0119, 0120), scelta del DM D8 ([misura](esperimenti/promozioni-2026-11-25/MISURE.md)); il 2026-11-29 `misura_contesto.py` entra in testing e `scala_modelli.py` in unstable (ADR-0158, §2); lo stesso giorno il contesto fisso passa a classi A-D con due cricchetti, regole sempre caricate e memoria (ADR-0159); il 2026-12-03 (#550) shapely sale a stable, scelta di Jfs sulla card del 2026-11-27, misura del 2026-11-29 ([misura](esperimenti/promozioni-2026-11-27/MISURE.md)); il 2026-12-23 salgono a stable otto controlli di CI, ok di Jfs su card uno per uno ([misura](esperimenti/promozioni-2026-12-23/MISURE.md), §2); restano in testing i convertitori su Python 3.14 · **Classe**: G per la regola, C per i lotti
> **Nasce da**: tre messaggi del DM del 2026-10-23 (citati in
> [ADR-0099](adr/ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md)): una
> versione sola di Python, stabile e supportata, scelta come Debian sceglie il
> kernel; librerie e strumenti standard de facto solo se migliorano il
> progetto, con la misura; la stessa regola per tutti gli strumenti, la CI, i
> test, le skill e le pipeline (mappe, prosa, struttura), con un meccanismo di
> selezione e migrazione come quello di Debian.
> **Decisione**: [ADR-0099](adr/ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md), accettata (D1).
> **Misure**: [plans/esperimenti/piattaforma-2026-10-23/MISURE.md](esperimenti/piattaforma-2026-10-23/MISURE.md).
>
> **In breve**: la piattaforma c'è quasi tutta (CI come standard, `binari.py`,
> Python 3.13, Dependabot, pytest). Manca la regola per far entrare, salire,
> aggiornare e uscire un componente. ADR-0099 la dà con tre canali (unstable,
> testing, stable) e criteri numerici. Questo piano la applica a ogni
> componente del repo, comincia da ruff in testing e porta al DM quattro
> scelte misurate, la più grossa delle quali toglie 222 secondi su 914 alla CI.

---

## §1 · Cosa c'è già, e cosa questo piano non rifà

| Già nel repo | Cosa copre | Qui |
|---|---|---|
| [ADR-0081](adr/ADR-0081-il-contratto-d-ambiente.md) e [PIANO-AMBIENTE-RIPRODUCIBILE](PIANO-AMBIENTE-RIPRODUCIBILE.md) | la macchina combacia con la CI: registro con versione e checksum (A1), Python 3.13 e tre piattaforme (A2), lock con hash (A3), hook (A4), `dm.py ambiente` (A5) | **non si rifà**. ADR-0099 aggiunge i canali sopra il contratto. Il test «una Python sola» è il resto di A2, il lock è A3: questo piano li usa e non li duplica |
| [ADR-0037](adr/ADR-0037-stdlib-only-e-le-sue-eccezioni.md) | ciò che il DM esegue resta stdlib più tre eccezioni | vincolo: uno strumento di sviluppo può entrare, una dipendenza del DM no senza un emendamento |
| [PIANO-PRATICHE-DI-INGEGNERIA](PIANO-PRATICHE-DI-INGEGNERIA.md) | Dependabot a gruppi, `pip-audit`, `converters/` fuori (D9) | si tiene, tranne `converters/`, che entra con D6 di questo piano (P9) |
| ADR-0084, 0085, 0086 | le misure con cui tcod, scipy, fonttools, torch e piq sono entrati | sono le promozioni fatte prima della regola: restano valide |
| PR #264 e #270 | spaCy e Stanza per la prosa, in esperimenti | in unstable: non si toccano le loro dipendenze; il thread della #264 è avvisato |

## §2 · Il censimento: ogni componente e il suo canale

Il canale proposto è quello che i fatti di oggi dicono. «stable» vuol dire
bloccante in CI con la versione fissata; dove la versione non è fissata, la
colonna lo dice e il lotto che la fissa è A1 o A3 di AMBIENTE.

### Interprete, CI, contenitori

| Componente | Versione oggi | Fissata? | Chi lo usa | Canale proposto |
|---|---|---|---|---|
| Python | 3.13 (CI, Docker, `binari.py`) | sì in CI; `PYTHON_MINIMO` è un minimo | tutto | **stable** (3.13 fino a Debian 14) |
| runner `ubuntu-24.04` | 24.04 | sì | CI | **stable**; 26.04 con una PR (D8 di AMBIENTE) |
| `actions/checkout`, `setup-python`, `upload-artifact` | v7 | per versione maggiore, non per SHA | CI | **stable** |
| immagine `debian:13-slim` | per digest | sì | `booklet-container` | **stable** |
| Dependabot | 3 ecosistemi, a gruppi | — | aggiornamenti | **stable** |

### Strumenti di sviluppo e test

| Componente | Versione | Fissata? | Misura | Canale proposto |
|---|---|---|---|---|
| pytest | ≥ 9.1.1 | pavimento | corridore dei test | **stable** |
| unittest (secondo corridore) | stdlib | — | 222 s su 914 per rieseguire gli stessi test | stable, **da togliere** come esecuzione completa (D2) |
| pip-audit | ≥ 2.10.1 | pavimento | CVE nelle dipendenze | **testing** (non bloccante dal 2026-09-24, non è mai salito) |
| shellcheck | del runner | no | 4 avvisi in 2 file (audit AMBIENTE) | **stable** dal 2026-12-23 su tutti gli `.sh` tracciati tranne `scripts/Old/`, nel job `validate` (ok di Jfs su card) |
| `compileall` | stdlib | — | solo errori di sintassi | **uscito** dalla CI il 2026-11-08: ruff E9 lo copre (P3) |
| ruff | 0.16.9 | sì (`requirements-dev.txt`) | 0,08 s; 3 bug veri in `converters/`, 0 in `scripts/`; 81 run su `main`, 0 falsi allarmi | **stable** dal 2026-11-08 (P3) |
| pytest-xdist | 3.8.0 | sì | suite 219 s → 67 s su 4 core; su `main` 168 run su 168 con le stesse prove del passo in serie dal 2026-11-08; mediana degli ultimi 10 run 1.127 s in serie, 477 s nei due giri | **stable** dal 2026-11-25 nel passo pytest del job principale (P4, D8) |
| mutmut | 3.10.0 | sì (`requirements-dev.txt`) | R-304: 358 mutanti su formule e parser, sopravvissuti da 131 a 21 con 22 prove nuove; un giro circa 2 min su 4 core ([rapporto](esperimenti/standard-vs-custom-2026-12-21/mutmut.md)). BSD-3-Clause | **unstable**: si lancia a mano, nessun passo di CI |
| uv | 0.11.32 | sì (in `ci.yml`) | installazione 33 s → 4 s a freddo; in CI 24 s → 6 s, stessi pacchetti di pip 81 run su 81 | **stable** per installare in CI dal 2026-11-08 (P5); il lock di A3 resta da fare |
| mypy | 2.3.1 | — | 328 rilievi, 0 bug nel campione di 41 | **unstable**, non si adotta |
| pyright | — | — | non misurato | unstable |
| Serena (navigazione simbolica del codice, ADR-0160) | 2.1.0 | no | costo fisso circa 3,6k token (4.406 caratteri di tool più 10.018 di istruzioni); `get_symbols_overview` di un file da 13.203 caratteri ne restituisce 414; +1,9% di lettura dei thread di classe C se sempre caricata (stima); GPL-3.0-or-later dalla v2 | **scartata per Claude Code, resta in OpenCode** (ADR-0168, prova del 2026-12-03): nessun tool chiamato in 22 run conservati su 28, B contro A tra -0,7% e +0,2%, costo fisso reale circa +53 token invece di 3,6k |
| Headroom (compressione dei risultati dei tool, ADR-0160) | 0.45.0 | no | grep -25%, JSON -28%, codice, prosa, `git log`, `ls` e `pytest --collect-only` 0%; proxy locale, non applicabile al processo che l'harness lancia nei thread | **scartata** per i thread; si riapre solo con un `ANTHROPIC_BASE_URL` proprio per il processo principale |
| pre-commit (framework) | — | — | non misurato; A4 ha già deciso hook senza dipendenze | **unstable**, non si adotta; la riga in `requirements-dev.txt` è un residuo da togliere |
| cancello dei numeri (`conformita_statblocchi.py --cancello-numeri`, ADR-0118) | del repo | — | 146 run su `main` senza rossi; 3 rossi su 384 run di PR, 2 veri e 1 del lettore, spiegato | **stable** dal 2026-11-25 (D8) |
| 14 conti PF1e `in_prova` (`--cancello-moduli`, ADR-0119) | del repo | — | 0 avvisi in 145 run su `main` e in 420 run di PR | **stable** dal 2026-11-25 (D8): passano in `fatti`, e lo scarto porta sempre il suo conto |
| *d* eufonica (`validate_lingua.py`, ADR-0120) | del repo | — | 141 run su `main` e 369 di PR senza rossi | **stable** dal 2026-11-25 (D8): errore nel passo della lingua; l'opzione `--d-eufonica` e il passo separato escono |
| scheda delle skill (`validate_skills.py`, `check_schede`, ADR-0114) | del repo | — | 0 avvisi in 168 run su `main` | **stable** dal 2026-11-25 (D8): i rilievi sono errori |
| marche sulle righe cambiate (`controlla_marche.py`, ADR-0109) | del repo | — | gira solo sulle PR: 3 rossi su 510 run, tutti difetti veri | **stable** dal 2026-11-25 (D8), con run di PR al posto dei 10 run su `main` |
| riscontro SRD (`riscontro_srd.py` con l'SRD 3.5 e il PRD PF1e in cache, OGL 1.0a) | commit fissati, sha256 per file | sì | 53 regole di ARC-08 in 0,25 s, 3 discordanze vere (RISCONTRO-ARC08) | **testing** da questa PR (P11, ADR-0103) |
| verifica del registro dei PX (`verifica_px.py`, ADR-0148) | stdlib | — | 16 test, 366 mutanti su 366, 0 falsi allarmi su 3 versioni storiche del registro | **stable** dal 2026-11-20, bloccante da subito per scelta del DM (ciò che un controllo trova diventa cancello) |
| verifica dei rimandi per sezione (`verifica_rimandi.py`, ADR-0148) | stdlib | — | 1.744 rimandi, 1.026 giudicati giusti, 717 non giudicabili; sullo storico 2 rotture vere e 0 falsi allarmi; 435 mutanti su 435 | **stable** dal 2026-12-23 (ok di Jfs su card; in testing dal 2026-11-20) |
| pedine delle mappe contro le schede (`misura_mappe_schede.py --check`) | stdlib | — | 322 corse su `main` dal 9 al 23/12, 0 rosse, 12 s | **stable** dal 2026-12-23; il job di stampa non è fra i richiesti dal ruleset |
| varianti di stampa (`varianti_stampa.py`, ADR-0171) | typst, pymupdf | sì | 322 corse, 0 rosse, 1 s; prova che lo strumento parta e finisca, non la qualità | **stable** dal 2026-12-23; il job di stampa non è fra i richiesti dal ruleset |
| verificatori delle regole sulle schede (ADR-0124) | stdlib | — | 322 corse, 0 rosse, job di 201 s | **stable** dal 2026-12-23; il job non è fra i richiesti dal ruleset |
| indice dei prompt media (`indice_prompt.py`, ADR-0172) | pyyaml | sì | 321 corse, 0 rosse, meno di 1 s | **stable** dal 2026-12-23 |
| misure dei componenti (`eval_componenti.py`, ADR-0155) | del repo | — | 321 corse, 0 rosse, 2 s | **stable** dal 2026-12-23 |
| misura dei plugin 3.5 e PF1e (`misura_plugin_regole.py --check`) | stdlib | — | 321 corse, 0 rosse, 28 s | **stable** dal 2026-12-23, job `riscontro-srd` (richiesto); saltato se manca la rete |
| cricchetto degli agenti (`prove_skill.py cricchetto --rigoroso`, ADR-0148) | stdlib | — | solo sulle PR che toccano un agente, le skill che precarica o i suoi casi; quanto oscilla l'esito fra due esecuzioni non è misurato | **testing** dal 2026-11-20 (`continue-on-error`); stable solo dopo la misura dell'oscillazione e i 14 giorni |
| custode della memoria (`memoria_custode.py`, ADR-0151): test e smoke in CI | stdlib | — | 27 test; `--help` nello smoke di `ci.yml` | **stable** dal 2026-11-27 |
| hook del custode della memoria (`--hook-merge`, `--hook-scrittura`, ADR-0151) | stdlib | — | merge: mediana 129 ms, massimo 228; scrittura: 45 ms fuori dalla memoria, 89 ms dentro; timeout 10 s; esiti in `.claude/.custode-memoria.jsonl` | **testing** dal 2026-11-27: il merge si ferma solo per righe tolte non archiviate o `MEMORY.md` oltre 16.384 byte (card aperta al DM), la scrittura avvisa. L'hook di scrittura diventa bloccante non prima del 2026-12-12, con almeno 10 eventi nel registro, zero falsi avvisi non spiegati, p95 sotto 1 s e l'ok del DM |
| hook della coda (`memoria_coda.py --hook-scrittura`, ADR-0138 punto 7) | stdlib | — | 25 giri per caso il 2026-12-24: mediana 67 ms e massimo 88 fuori dalla coda; mediana 153 ms e massimo 301 dentro; timeout 10 s | **testing** dal merge di R-151, non bloccante: parte dopo la scrittura, quindi avvisa e non ferma nulla. A stable dopo almeno 14 giorni, 10 voci di coda scritte con l'hook attivo e zero avvisi falsi |
| milestone pronte (`milestone_pronte.py` sul registro `plans/milestone.json`, ADR-0152) | stdlib e git | — | 2,6 s sull'albero del 2026-11-27 (`--check --solo-integrita` 0,06 s), 26 test; nessuna milestone pronta, v1.1.0 ferma su tre criteri | **testing** dal merge (workflow `milestone.yml`, push su main e lunedì 06:35 UTC, solo riepilogo); stable dopo 14 giorni e 10 run su main senza falsi allarmi, con determinismo, idempotenza, mutazione e durata sotto i 2 minuti provati, e l'ok del DM: allora apre una issue per versione (`issues: write`) |
| instradamento degli agenti (`instradamento_agenti.py --check`, ADR-0154) | del repo, metriche con scikit-learn e scipy (solo in `--eval` e `--check`: l'hook resta senza dipendenze) | — | primo agente sul set d'oro di 29 messaggi veri: sul test 4 su 18 (Wilson 0,09-0,45), macro-F1 107/1155, sotto la costante «sviluppatore» (6 su 18); kappa fra due etichettature cieche 0,78 | **testing** dal merge (`continue-on-error`); stable non prima di 14 giorni, con le sette condizioni di ADR-0154 (10 run su main, 3 su PR che cambiano l'ingresso, rossi classificati, etichette confermate, JSON identico anche su 3.14, passo < 2 s, ok del DM); revisione se ancora in testing verso il 2027-02-26. Dal 2026-12-23 il runner `eval_componenti.py` è stable e blocca anche su questa voce, contro ADR-0099: scelta aperta di Jfs |
| metriche dei classificatori (`eval_metriche.py`, ADR-0154) | del repo, involucro di `sklearn.metrics` e `scipy.stats` | scikit-learn sì (`==1.9.1`) | le convenzioni sono quelle di sklearn per costruzione; rifatto il confronto col valore stdlib di M1 sul set d'oro dopo la riscrittura: stessi numeri (4 su 18, baseline 6 su 18, macro-F1 107/1155); il bootstrap cambia (0,0185-0,2159 contro 0,0222-0,2222) ed è uscito dal JSON | **testing** con il cancello che la usa, e sale con lui; vale per questa riga la nota del 2026-12-23 sul runner |
| lavoro in corso fuori da main (`lavoro_in_corso.py`, registro `plans/lavoro-in-corso.json`, ADR-0157) | stdlib, REST pubblica di GitHub | — | 25 test; sul 27/11 8 filoni, 4 PR aperte, 3 rami e 28 cartelle condivise recenti senza filone (su 94); la pagina conta anche i canali di questa §2 (36 stable, 19 testing, 11 unstable) | **testing** dal merge: in CI solo `--check` sul registro, offline; la pagina dipende da rete e macchina e non diventa un cancello |
| contesto di un thread (`misura_contesto.py`, tetto in `plans/contesto/tetto.json`, ADR-0158) | stdlib; legge `claude -p /context` o una trascrizione | — | tetto all'avvio 39.400 token (27/11); segnala le 18 skill doppie; plugin e connettori spenti da 39,4k a 38,4k; 14 test | **testing** dal merge, solo da riga di comando: `--check` non è in CI perché `claude` chiede una chiave (CLI unstable). Stable non prima di 14 giorni dal merge (2026-12-13 se il merge è del 29/11), con 10 misure senza falsi allarmi, il formato di `/context` rimasto lo stesso e l'ok di Jfs |
| scala dei modelli (`scala_modelli.py`, hook PreToolUse su Agent, ADR-0158) | stdlib | — | solo registro in `.claude/.scala-modelli.jsonl`, non cambia mai il modello, esce sempre 0; 12 test; 127 esecuzioni delle prove degli agenti per scegliere il `model:` di partenza | **unstable**: nessuna promozione finché il registro non mostra quante volte la scala avrebbe fatto salire un agente e se l'esito oscilla fra due giri dello stesso caso |

### Librerie Python

| Libreria | Versione | Chi la usa | Canale |
|---|---|---|---|
| pyyaml | ≥ 6.0.3 | stato di campagna, skill (obbligatoria per il DM) | **stable** |
| Pillow | ≥ 13.0.0 | immagini dei booklet | **stable** |
| tiktoken | ≥ 0.14.0 | conteggio dei token delle skill | **stable** |
| markdown-it-py | ≥ 4.2.0 | lettura del markdown nei validatori (ADR-0037) | **stable** |
| typst | `==` 0.15.2 | edizione da stampa, da PyPI (ADR-0116) | **stable** |
| pdfimpose | `==` 2.10.0 | libretto imposto, da PyPI (ADR-0116) | **stable** nel registro dal 2026-12-06, **ok del DM il 2026-12-06** (card «Promuovere pdfimpose a stable»): fissato, passo bloccante di `validate` (`--version`) dal 2026-11-19 (17 giorni); al 6/12, 190 run conclusi su `main` da allora, 189 verdi e l'unico rosso nel job dei termini SRD. Proposta del coordinatore con la regola di ADR-0099, confermata da Jfs sulla card |
| pymupdf (AGPL, solo verifica) | ≥ 1.28.2 | misura dei PDF stampati | **stable** |
| tcod, numpy | ≥ 21.2.1, ≥ 2.5.3 | collaudo delle mappe | **stable** |
| scipy | ≥ 1.18.1 | collaudo delle mappe | **stable** |
| scikit-image | ≥ 0.25 | resa delle mappe | **stable** |
| fonttools | ≥ 4.66.1 | font delle mappe | **stable** |
| shapely | = 2.2.0 | piante delle città, `scripts/piante/` (ADR-0102) | **stable** dal 2026-12-03 (#550; scelta di Jfs sulla card del 27/11): misura del 29/11, 263 run su `main` dal 23/10 con il passo attivo, 263 allineati, 0 rossi del passo, passo 11 s su 751 s di job ([misura](esperimenti/promozioni-2026-11-27/MISURE.md)); in testing dal 2026-10-23 |
| scikit-learn | = 1.9.1 | metriche dei classificatori (`eval_metriche.py`) e baseline statistica di M3 (ADR-0154); porta joblib, threadpoolctl (BSD-3-Clause) e narwhals (MIT). BSD-3-Clause. Import a freddo 1,2 s, solo fuori dall'hook | **testing** dal 2026-11-27 (Jfs: «le librerie standard de facto della community») |
| jsonschema | ≥ 4.26.0 | validazione del manifest dei tool contro lo schema (`tools_manifest.py`, R-302, ADR-0192) e del frontmatter delle skill contro lo schema pubblicato (`validate_skills.py`, R-307, ADR-0195: solo avviso fino alla promozione, non prima del 2027-01-04); porta attrs, jsonschema-specifications, referencing e rpds-py (compilata). MIT. Il banco con 22 difetti iniettati passa da 19 a 22 presi; 5 ruote e 574 KB per piattaforma | **testing** dal 2026-12-21 (scelta di Jfs sulla card: «jsonschema e importa tutte le dipendenze», ruote compilate incluse) |
| mcp | = 2.4.0 | SDK ufficiale del server MCP, accanto al server a mano (R-305, ADR-0192): `requirements-mcp-sdk.txt`, solo nel job `mcp-sdk` della CI. MIT. Parità 8 su 8, avvio 0,6 s contro 0,04 s, 28 ruote e 10,1 MB, 4 compilate | **testing** dal 2026-12-21 (Jfs, 14:03Z: banco di prova, poi stable al posto del server a mano) |
| opencv-python-headless | = 5.1.0.95 | passi sulla CPU delle mappe dipinte (`mappa_dipinta_passi.py`, R-288, ADR-0186): colore, CLAHE, Canny, unione dei muri. Apache-2.0. Misura del 21/12 (OpenCV 5.1.0.95): i quattro passi portati danno gli stessi byte degli script di `plans/esperimenti/pipeline-ibride-layout-mappe-2026-12-18/` sulle pitture v5 e v3 del 19/12 (differenza massima 0 su colore, muri, contrasto e strati); 38 test su pitture sintetiche. Guadagno: la mappa dipinta si rifà con un comando e i parametri di `PARAMETRI-P4.json`, non con sette script a mano. Senza la libreria `prepara`, `cpu` e `misure` escono con 3 e il resto del repo non cambia | **testing** dal 2026-12-21, **richiede l'ok del DM sulla PR #943** per entrare in `requirements-dev.txt`; stable non prima di 14 giorni e 10 run su `main`, con l'ok del DM (la CI prova i passi su pitture sintetiche; sulle pitture vere non può, perché non stanno nel repo) |
| bpy, torch, piq | `requirements-completo.txt` | 3D e seconda misura della resa, fuori CI | **testing** locale (non girano in CI: ADR-0084) |
| spaCy, Stanza | — | `misura_sintassi` (PR #264, #270) | **unstable** |
| it_core_news_md | `==` 3.8.0 (URL) | modello italiano di spaCy | **unstable** |
| bm25s | `==` 0.3.17 | modo completo di `--colloca` (R-139, ADR-0180); licenza MIT, LICENSE letta nella wheel | **unstable** · promozione a testing con la misura di `--colloca-misura` rifatta col BM25 di bm25s, identica a quella in stdlib, e con un guadagno nominato; ok del DM |
| mapie | `==` 1.6.0 | insieme conformale delle ondate possibili (R-139, ADR-0180); licenza BSD-3-Clause, LICENSE letta nella wheel | **unstable** · promozione come bm25s, con la copertura conforme misurata da `misura` e non da una copia in stdlib |
| sentence-transformers | `==` 6.3.0 (porta transformers 5.x e torch) | i voti sugli embedding del modo completo di `--colloca` (R-139, S10); licenza Apache-2.0, LICENSE letta nella wheel | **unstable** · adottato nel modo completo (ADR-0180): +0,055 di AURC sui titoli, IC95 [+0,020; +0,093]; promozione con la misura su richieste vere e l'ok del DM |
| multilingual-e5-small (`intfloat/multilingual-e5-small`) | revisione HF `614241f6`, pesi `safetensors` sha256 `1a55775f…` (470,6 MB) | embedding di tre voti del modo completo (regressione logistica e kNN), con i prefissi `query: ` e `passage: ` | **unstable** · licenza MIT dalla card; stessa promozione di sentence-transformers |
| paraphrase-multilingual-MiniLM-L12-v2 | revisione HF `e8f8c211`, pesi `safetensors` sha256 `eaa086f0…` (470,6 MB) | embedding di `misura_ripetizioni_frasi` e di un voto (kNN) del modo completo | **unstable** · licenza Apache-2.0 dalla card; da solo fa il 45,9% sui titoli, peggio del BM25 (p=0,01), e conta dentro la media di dieci voti |
| `import fitz` di pymupdf | — | deprecato: pymupdf avvisa che sparirà | da migrare a `import pymupdf` prima che salga la versione maggiore |

### Binari e servizi locali

| Componente | Versione | Fissata? | Pipeline | Canale |
|---|---|---|---|---|
| typst | 0.15.1 | in `ci.yml`, non nel registro | edizione da stampa | **stable**; nel registro con A1 |
| pdfcpu | 0.11.0 in locale | no, e non in CI | ripiego del libretto imposto, sostituito da pdfimpose (ADR-0116) | **testing** (non provato in CI) |
| Chromium | del sistema | no | PDF dei booklet, PNG delle mappe | **testing** finché non c'è Chrome for Testing fissato (D10 di AMBIENTE) |
| pandoc, xelatex | — | no | recap in PDF | **unstable** (catena non pronta) |
| LanguageTool, java, mvn | — | no | secondo lettore della prosa | **unstable** (facoltativo) |
| Blender | di sistema | no | render 3D, tessere degli oggetti | **unstable** fuori CI; il piano di scena è stdlib e stable |
| ComfyUI, distrobox | — | no | immagini | **unstable** fuori CI |
| LLM locale per la prosa | gemma4 bocciato | — | ADR-0089, PR #234 | **unstable** |
| CLI `claude` (Claude Code) | quella della macchina, scritta in ogni riga di `ESITI.jsonl` | no | `prove_skill.py esegui`, le prove degli agenti (ADR-0148) | **unstable** fuori CI: chiede una chiave e costa token; `binari.py` la elenca fra gli opzionali |

### Le pipeline

Ogni pipeline usa i componenti sopra. Una pipeline è stable quando lo sono
tutti i componenti che la fanno passare in CI.

| Pipeline | Componenti di terzi | Stato |
|---|---|---|
| sessione (`dm.py`, stato, recap) | Python, pyyaml | stable |
| booklet HTML e PDF | Python, Pillow, Chromium | stable in HTML, testing in PDF |
| edizione da stampa e corredo | typst, pymupdf | stable |
| libretto imposto | typst, pdfimpose | stable (pdfimpose dal 2026-12-06, ok del DM sulla card) |
| mappe: SVG, contratto JSON, UVTT | Python | stable |
| mappe: collaudo, qualità, resa | tcod, numpy, scipy, scikit-image | stable |
| mappe: piante delle città | shapely, numpy, scipy | stable |
| mappe: 3D e immagini | Blender, ComfyUI, torch, piq | unstable |
| prosa: lingua, MQM, foglio di stile | Python | stable |
| prosa: sintassi | spaCy, Stanza | unstable |
| bestiario e statblocchi | Python, pyyaml | stable |
| skill: build, validazione, scanner | Python, pyyaml, tiktoken, bash | stable |
| agenti: instradamento misurato (`--eval`, `--check`) | Python, scikit-learn, scipy | testing |
| piani e documenti | Python, git | stable |
| server del DM su stdio (`mcp_server.py`, a mano) | Python | stable |
| `converters/` | PyMuPDF, docling, torch, EasyOCR, magika | **stable** dal 2026-11-08 (D6, P9): Python 3.13, ruff, Dependabot, import di ogni modulo in CI; in testing dal 2026-10-23 |

## §3 · Lotti

Ogni lotto ha un ramo e una PR sua.

### P0 · Audit, misure, regola ✅
`[engine: Opus 5.5 · effort: alto · qualità: ogni numero ha il comando o la fonte; nessun canale assegnato senza un fatto]`
Questo documento, [MISURE](esperimenti/piattaforma-2026-10-23/MISURE.md),
ADR-0099. ruff in testing con otto gruppi di regole che cercano bug
(`ruff.toml`), passo non bloccante in CI. I 18 rilievi di `scripts/` letti uno
per uno: 13 annotazioni senza import corrette in `dmcore/testo.py`; in
`import_ultraclear.py` una variabile morta tolta e un `re.split` con
`maxsplit` posizionale, deprecato in 3.13, corretto (120 avvisi in meno nei
test); gli altri tre lasciati, con la ragione, in due righe di `ruff.toml`.

### P1 · Il canale sta nel registro 🟡 pacchetti Python fatti il 2026-12-06
`[engine: Sonnet 5.5 · effort: medio · qualità: un test boccia se un pacchetto dei requirements o un passo CI non ha una voce nel registro col canale]`
- `binari.py` prende il campo `canale` (`unstable`, `testing`, `stable`) e la
  data di ingresso nel canale, per binari, librerie e strumenti di sviluppo.
  Non un file nuovo: ADR-0081 vuole una dichiarazione sola.
- `python3 scripts/binari.py --canali` stampa la tabella di §2, che da quel
  momento si genera e non si scrive a mano.
- Un test: ogni riga di `requirements*.txt` ha una voce, ogni voce stable ha la
  versione fissata, nessun passo CI bloccante usa un componente testing.

**Fatto il 2026-12-06 (R-010), per i pacchetti dei `requirements*.txt`.**
`binari.CANALI` dà a ognuno canale, data di ingresso quando un documento la
porta, e una nota; `python3 scripts/binari.py --canali` stampa la tabella dal
registro. `scripts/tests/test_canali.py` boccia: un pacchetto senza voce o una
voce senza pacchetto; un stable senza versione né pavimento; una discordanza
fra il registro e le tabelle di §2 (la prima prova ha fatto aggiungere a §2
markdown-it-py, typst, pdfimpose e il modello di spaCy, che mancavano); un
passo bloccante di `ci.yml` che nomina un pacchetto non stable. Il primo
risultato è stato un'eccezione vera: il passo «typst e pdfimpose» di `validate` lancia
`python -m pdfimpose --version`, e pdfimpose era testing. Il coordinatore
ha proposto di promuoverlo a stable con la regola di ADR-0099 (versione
fissata, passo bloccante da 17 giorni, 190 run conclusi su `main`, 189 verdi) e Jfs ha
risposto «pdfimpose a stable» sulla card il 2026-12-06: è l'ok del DM che l'ADR chiede. Con questa voce la lista delle eccezioni è vuota, ma il cancello vede solo i nomi scritti nel comando di un passo, non ciò che un passo installa con `-r` (`requirements-dev.txt` porta pre-commit, pip-audit e scikit-learn, e `convertitori` installa torch da `converters/`): coprire anche le installazioni è un criterio di R-010 ancora aperto.
`pre-commit` risulta in `requirements-dev.txt` ma §2 dice «non si adotta»:
residuo da togliere, non toccato qui.

**Resta di P1**: i binari (typst CLI, Chromium, pandoc, LanguageTool, Blender)
non hanno ancora il campo canale in `OPZIONALI`, e `converters/*/requirements.txt`
(torch, pydantic-settings) non è nel registro. La riga di §2 che li descrive
resta scritta a mano.

### P2 · La misura della piattaforma diventa un comando 🟡
`[engine: Sonnet 5.5 · effort: medio · qualità: il comando rifà la tabella di MISURE §4 da un run qualsiasi; due esecuzioni sullo stesso run danno lo stesso JSON]`
- `scripts/misura_piattaforma.py RUN_ID` legge i tempi dei passi con
  `gh run view --json jobs` e scrive un JSON con: secondi per passo, totale
  del job, numero di prove, rilievi di ruff, componenti fuori versione.
- La routine settimanale lo esegue sull'ultimo run di `main` e lo confronta
  col precedente: è il «nessuna misura peggiora» del criterio di promozione.

- **Fatto il 2026-12-22** (R-011): il comando c'è, in canale testing, con
  `--check` non bloccante in CI. Spiega in parte la crescita di novembre
  ([misura](esperimenti/piattaforma-2026-12-22/MISURE.md)). **Resta** il
  secondo punto: la routine settimanale non lo lancia ancora.

### P3 · ruff da testing a stable ✅ 2026-11-08
`[engine: Haiku 5.5 · effort: basso · qualità: i criteri di ADR-0099 §3 verificati e scritti qui]`
- Dopo 14 giorni e 10 run su `main` con zero falsi allarmi non spiegati, si
  toglie `continue-on-error` e si toglie il passo `compileall`, che ruff
  copre (E9).
- Una regola nuova entra solo se, sul repo di quel giorno, i suoi rilievi
  sono difetti veri almeno una volta su due.
- **Fatto il 2026-11-08** (ok del DM: *«Ok anche per la migrazione a stabile
  deglinstrumenti eptoseguire ?»*). Contesto: 81 run di `main` dal 23/10, letti
  dal log perché il passo con `continue-on-error` risulta sempre `success`: 76
  puliti, 5 rossi il 7/11 per due variabili morte vere, corrette con la #319;
  nessun falso allarme. Decisione: ruff blocca, `compileall` esce.
  Conseguenze: un F841 o un NameError nuovo fa rossa la PR; `scripts/Old`
  (solo shell) non è più compilato. Misura in
  [promozioni-2026-11-08](esperimenti/promozioni-2026-11-08/MISURE.md).

### P4 · I test girano una volta, e in parallelo ✅ 2026-11-25
`[engine: Sonnet 5.5 · effort: medio · qualità: stesso numero di prove eseguite prima e dopo; il test di parità resta e morde]`
- Se D2: il passo `python -m unittest discover` esce; `test_i_test_girano_in_ci.py`
  continua a contare le prove dei due corridori senza eseguirle, che è ciò
  che il difetto del 2026-09-21 chiedeva. Guadagno atteso: 222 s su 914.
- Se D3: pytest-xdist in testing, prima in un job parallelo non bloccante che
  misura tempo e test instabili per 14 giorni.
- **2026-11-08, resta in testing.** 81 run verdi, nessun fallimento in
  parallelo, ma per 70 run il job xdist non aveva typst ed eseguiva 9 prove
  in meno del job principale: la stessa suite c'è solo dalla #342. La misura
  di chi scrive nel repo, rifatta, ha trovato due moduli nuovi
  (`test_migliora_prosa.py`, `test_misura_stampa.py`), ora in serie. Si
  ripropone non prima del 2026-11-22, con 10 run e conteggi uguali.
- **Stable il 2026-11-25** (D8, card del DM: *«Tutti e sei, con il codice»*).
  Contesto: dalla #342 (2026-11-08) 168 run su `main` su 168 hanno le stesse
  prove passate e saltate nel job principale e nel job xdist, senza un test
  instabile; sulle PR i 3 rossi del solo job principale sono dell'8/11,
  prima della #342. Decisione: il passo pytest del job principale fa i due
  giri (`-n auto` senza `scrive_nel_repo`, poi quei moduli in serie) e il job
  «pytest-xdist in prova» esce. La misura di chi scrive nel repo, rifatta,
  mette in serie `test_ciclo_prosa`, `test_booklets` e `test_componenti`: con
  `-n auto`, `componenti --check` vedeva sparire a metà lettura un file
  temporaneo in radice. Suite locale dopo il cambio: 3.456 passate, 18
  saltate, 0 fallite. Conseguenze: sul run della #516 (testa c1ef61d9) il passo pytest
  dura 761 s contro la mediana di 1.127 s su `main` (−32%), il job «Validate»
  1.108 s contro 1.442 s (−23%), con 3.458 prove passate; la stima di 477 s
  dal job xdist non regge, perché quel job girava senza le altre prove accanto; un modulo che
  scrive nel repo e non è nell'elenco può fare rossa la CI a caso, e ci entra
  con la misura dell'audit hook. [Misura](esperimenti/promozioni-2026-11-25/MISURE.md).

### P5 · uv per installare, fare il lock e dare la Python ⬜
`[engine: Sonnet 5.5 · effort: medio · qualità: stesso insieme di pacchetti installati, verificato con pip freeze; il lock con hash si installa con pip --require-hashes]`
- Se D4: `uv pip install --system` al posto di `pip install` in CI (testing,
  confronto dei pacchetti installati per 14 giorni); `uv pip compile
  --generate-hashes` come generatore del lock di A3 al posto di pip-tools;
  `uv python install 3.13` come alternativa al PPA deadsnakes su Ubuntu e al
  distrobox su Bazzite, da misurare in A5b.
- Da misurare prima: se Dependabot aggiorna un lock scritto da `uv pip
  compile` (A3 già lo chiedeva per pip-compile).
- **2026-11-08, la parte che installa è stable**: `uv pip install --system`
  nel job principale (81 run, stessi pacchetti di pip 81 volte su 81, 24 s →
  6 s). Restano il lock con hash di A3, `uv python install` e gli altri job
  che installano ancora con pip.

### P6 · Una Python sola, controllata ⬜
Lo fa **A2 di AMBIENTE** (il test che confronta `ci.yml` col registro), con
una correzione da ADR-0099 §7: la versione è esatta, non un minimo, e il test
guarda anche `dipendenze.yml`, il Dockerfile e `dependabot.yml`.

### P7 · Le skill e le guide sanno la regola ✅ 2026-11-25
`[engine: Haiku 5.5 · effort: basso · qualità: validate_skills e validate_docs verdi]`
- Una riga in `rumblingstone-automation` e in `rumblingstone-debugging`: prima
  di proporre una libreria o uno strumento, il canale e la misura (ADR-0099).
- `rumblingstone-edizione` resta il gate della licenza all'ingresso in testing.
- **Fatto il 2026-11-25**: la riga è nella Procedura di
  `rumblingstone-automation` e nella fase della fix di
  `rumblingstone-debugging`.

### P9 · I convertitori entrano nella piattaforma ✅ stable dal 2026-11-08
`[engine: Opus 5.5 · effort: medio · qualità: ruff a zero su converters/; ogni modulo si importa su 3.13 nel job della CI]`
D6, DM 2026-10-23: *«D6 b»*. Corretti i tre bug (`Tuple` non importato:
`fallback_manager` non si importava; `success_count` mai inizializzato;
`language_tool_python` mai importato nel metodo che lo usa) e gli altri sette
rilievi (quattro variabili morte, tre import ripetuti). Python 3.13 in
`pyproject.toml`, `setup.py`, `intelligent_install.py`, `activate.sh` e nel
README, al posto di 3.9 e 3.12; `magika>=1.0.3` senza il marcatore che lo
escludeva da 3.13 (la 1.0.3 ha la ruota per 3.13, e l'API usata
`identify_stream(...).prediction.output.mime_type` risponde
`application/pdf` su un PDF vero). Dependabot ha una voce `pip` per le due
cartelle, con gruppi suoi. Job CI `convertitori`, non bloccante fino al 2026-11-08, poi stable (81 run verdi su 81, 52 s in parallelo a «validate»): perde `continue-on-error`. Per bloccare il merge va aggiunto ai check richiesti del ruleset, che è un passo del DM.
Resta: i test del motore leggono PDF fuori dal repo.

### P10 · Il rilascio è una PR ✅ in testing
`[engine: Opus 5.5 · effort: medio · qualità: la PR di rilascio unita crea tag, rilascio, archivio riproducibile e attestazione senza passi a mano]`
DM 2026-10-23: *«iniziare il tag e release come fatto nel progetto
iemod-fetch»*. [ADR-0100](adr/ADR-0100-il-rilascio-e-una-pr.md): CHANGELOG.md
di progetto alla radice (Keep a Changelog, italiano), `__version__` in
`scripts/dmcore/__init__.py` letto da `dm.py --version`, workflow
`release.yml` con `scripts/release_plan.py` e `scripts/release_notes.py`
ripresi da iemod-fetch (MIT, stesso autore), guida in
[docs/how-to/RILASCIO.md](../docs/how-to/RILASCIO.md). Il primo rilascio è 1.0.0 (D7). Il
workflow sale a stable dopo tre rilasci senza interventi a mano.

### P11 · Il riscontro delle regole sull'SRD ✅ in testing
`[engine: Opus 5.5 · effort: alto · qualità: nessun test usa la rete; uno sha256 sbagliato o la rete assente si dicono con un codice d'uscita loro]`
DM 2026-10-23: *«aggiungi se ci sono tools skills pipeline plugin e tools che
non sono presenti nel repo aggiungili ed integrali […] in un flusso
coerente»*. L'unico candidato che la [ricerca in rete](esperimenti/ricerca-rete-2026-10-23/RICERCA.md)
raccomanda. [ADR-0103](adr/ADR-0103-le-regole-si-riscontrano-sull-srd-in-cache.md):
`scripts/riscontro_srd.py` scarica l'SRD 3.5 in Markdown e il PRD PF1e in
SQLite a commit fissato, con lo sha256 di ogni file, in
`~/.cache/rumblingstone/srd/`, e riscontra un file di regole (concorda,
discorda, non trovata, con la citazione). Job CI `riscontro-srd` non
bloccante; il flusso di tutti gli strumenti di qualità in
[ARCHITETTURA](../docs/explanation/ARCHITETTURA.md) §18. Primo uso su DEF-1 e DEF-2:
[RISCONTRO-ARC08](esperimenti/ricerca-rete-2026-10-23/RISCONTRO-ARC08.md), 53
regole, 3 discordanze lasciate al DM. Sale a stable non prima del 2026-11-06.

### P12 · La milestone pronta si misura ✅ in testing
`[engine: Opus 5.5 · effort: medio · qualità: il rilevatore dà lo stesso esito su due run dello stesso commit, non cambia niente nel repo, vede un criterio falsificato di proposito, e gira sotto i 2 minuti]`
Jfs, 2026-11-27: l'agente `piattaforma` scatta da solo quando una milestone
è raggiunta? No: i criteri stavano in prosa su GitHub e nessuno li misurava.
[ADR-0152](adr/ADR-0152-la-milestone-pronta-si-misura-su-main.md) (accettata, card di Jfs del 2026-11-27):
il registro [`plans/milestone.json`](milestone.json), il rilevatore
`scripts/milestone_pronte.py`, il workflow `.github/workflows/milestone.yml`
su main e di lunedì; il segnale arriva alla routine del lunedì, che chiede un
thread al coordinatore per ogni versione pronta (scelta su card a Jfs). Come
si usa: [RILASCIO](../docs/how-to/RILASCIO.md) § «Sapere se una milestone è
pronta». Sale a stable non prima di 14 giorni dal merge, con i criteri della
riga in §2; da allora il workflow apre una issue per versione.

### P8 · La prova generale della prossima migrazione 🟡 job acceso il 2026-11-09
`[engine: Sonnet 5.5 · effort: medio · qualità: un job non bloccante su Python 3.14 verde per un mese prima del salto]`
- Parte quando Debian 14 entra nel congelamento (atteso nel 2027): un job CI
  non bloccante su 3.14 con gli stessi test. Dopo il salto, 3.13 resta
  oldstable per tre mesi.
- Prima, se una libreria stable annuncia l'abbandono di 3.13: decisione del
  DM fra fermarla e anticipare (ADR-0099 §6).
- **Anticipata il 2026-11-09** su scelta del DM (card del 9/11, «Accendilo
  ora»): contesto, il job costa poco e dice prima quali librerie o test
  cadranno al salto. Decisione: job CI «Python 3.14 in prova — non
  bloccante» con la stessa suite pytest del job principale; ogni altro
  `python-version` resta 3.13 e il salto resta legato a Debian 14. Blender e
  `bpy` fuori (3.13 esatto, solo in `requirements-completo.txt`).
  Conseguenze: il criterio resta **un mese di verde su `main` prima del
  salto**, contato da qui; un rosso del job non blocca nessuna PR ma va letto
  nell'audit del lunedì. Prima misura in
  [python-314-2026-11-09](esperimenti/python-314-2026-11-09/MISURE.md).

## §4 · Validazione

| Cosa | Atteso | Come si prova |
|---|---|---|
| ruff in testing | verde su `main`; un NameError nuovo appare nel passo | mutazione fatta in P0 (MISURE §3) |
| nessun peggioramento | tempo del job principale entro +5% di 914 s | P2, sul run della PR e su quelli dopo |
| promozioni | ogni componente stable ha data, misura e ok del DM | P1, test del registro |
| una Python sola | un `python-version` diverso in un workflow boccia la CI | P6 / A2 |
| la CI di `main` | resta verde | sempre |

**Il passo pytest peggiora, e la causa non è misurata (2026-11-25).** Su
`main` il passo pytest del job principale è passato da 258 s a 1.127 s di
mediana in 13 giorni (dall'8 al 21 novembre), mentre le prove crescevano del
38%, da 2.494 a 3.447. Il job «Validate» è a 1.442 s, contro i 914 s della
seconda riga. I tempi recenti sono bimodali, attorno a 860 s e a 1.370 s con
le stesse prove: una parte è rumore del runner, ma la crescita resta. xdist
riporta il passo a 761 s sul run della #516 senza spiegarla: è il motivo per fare P2
([misura](esperimenti/promozioni-2026-11-25/MISURE.md)).

## §5 · Decisioni

<!-- decisioni-dm: PIATTAFORMA -->

| # | Lotto | Domanda |
|---|---|---|
| ~~D1~~ | tutti | ✅ **Decisa il 2026-10-23, risposta del DM: sì, la consigliata** (*«D1-d5 ok»*). **Accetti la regola dei tre canali di ADR-0099?** unstable (a mano), testing (in CI non bloccante, versione fissata), stable (bloccante); si sale dopo 14 giorni e 10 run senza falsi allarmi né peggioramenti, con il tuo ok; Python e runner migrano quando migra Debian, con la vecchia versione tenuta tre mesi |
| ~~D2~~ | P4 | ✅ **Decisa il 2026-10-23, risposta del DM: sì, la consigliata** (*«D1-d5 ok»*). **Togliamo la seconda esecuzione completa dei test con `unittest`?** Costa 222 s su 914 della CI e riesegue le stesse prove; la parità dei due corridori la controlla già `test_i_test_girano_in_ci.py` senza eseguire niente. Proposta: sì |
| ~~D3~~ | P4 | ✅ **Decisa il 2026-10-23, risposta del DM: sì, la consigliata** (*«D1-d5 ok»*). **pytest-xdist in testing?** Licenza MIT, solo sviluppo. La suite in locale passa da 219 s a 67 s su 4 core (−69%), stesse prove (MISURE §4). Proposta: sì, prima in un job non bloccante per 14 giorni per vedere se qualche test è instabile in parallelo |
| ~~D4~~ | P5 | ✅ **Decisa il 2026-10-23, risposta del DM: sì, la consigliata** (*«D1-d5 ok»*). **uv in testing per installare in CI e fare il lock di A3?** MIT o Apache-2.0. Installazione 33 s → 4 s a freddo; in CI il guadagno è circa 20 s su 914, il valore vero è il lock con hash senza pip-tools e la stessa 3.13 su Ubuntu e Bazzite senza PPA. Proposta: sì, in testing |
| ~~D5~~ | P3 | ✅ **Decisa il 2026-10-23, risposta del DM: sì, la consigliata** (*«D1-d5 ok»*). **ruff resta in testing con gli otto gruppi di regole che cercano bug, e sale dopo 14 giorni?** Le regole di stile restano fuori (1.672 rilievi, quasi tutti scelte volute del repo). Proposta: sì |
| ~~D6~~ | P9 | ✅ **Decisa il 2026-10-23, risposta del DM: B** (*«D6 b»*, dopo la spiegazione: correggere e portare `converters/` nella piattaforma). **I tre bug che ruff ha trovato in `converters/` si correggono?** Un modulo che non si importa, un NameError a fine installazione, una correzione grammaticale che non parte e non lo dice. `converters/` è fuori dalla piattaforma (PRATICHE D9). Proposta: tre righe in una PR a parte, senza portare `converters/` in CI |
| ~~D7~~ | P10 | ✅ **Decisa il 2026-10-23, risposta del DM: sì, la consigliata** (*«1.0.0, solo le skill»*). **Il primo rilascio è 1.0.0, con dentro solo i pacchetti delle skill?** Lo 0.1.0 scritto nel codice non è mai uscito; 1.0.0 dice «la piattaforma di ADR-0099 è la base». Il repo è pubblico, quindi il rilascio lo è: esce solo ciò che il repo mostra già (pacchetti delle skill, sorgenti del tag), i PDF dei booklet no finché non passano dal gate di `rumblingstone-edizione`. Proposta: sì, 1.0.0, solo le skill |
| ~~D8~~ | P4, ADR-0109, 0114, 0118, 0119, 0120 | ✅ **Decisa il 2026-11-25, risposta del DM: «Tutti e sei, con il codice»** (la consigliata). **Promuovo a stable i sei controlli in prova scaduti il 22-24/11?** pytest-xdist, cancello dei numeri, 14 conti PF1e, *d* eufonica, scheda delle skill (ADR-0114) e marche sulle righe cambiate (ADR-0109): da 141 a 168 run su `main` ciascuno (le marche, run di PR), nessun falso allarme non spiegato. Le alternative erano «Solo i quattro di ci.yml» (conti PF1e e scheda in testing fino a una PR di codice) e «Nessuno per ora» (il rilascio 1.1.0 resta fermo) |

<!-- eco: PIATTAFORMA 2026-10-23 -->
- **Decise**: D1 la regola dei tre canali · D2 un corridore solo per i test · D3 pytest-xdist in testing · D4 uv in testing · D5 ruff in testing, stable dopo 14 giorni · D6 B, `converters/` dentro la piattaforma · D7 primo rilascio 1.0.0 con solo le skill
- **Aperte**: nessuna
- **Cambiate**: D6 dalla proposta A (correggere e lasciare fuori) a B (correggere e portare dentro)
- **Dedotto da me**: che D3 e D4 in testing si provino nello stesso job non bloccante (uv installa, xdist esegue), per pagare un job solo invece di due; che «se sono migliorative poi diventano standard» del DM sia la regola di promozione di ADR-0099 §3, e non un sì anticipato alla promozione; che lo stesso concetto del kernel Linux in Debian» voglia dire i canali unstable, testing e stable con promozione a tempo e senza regressioni, e la migrazione a ogni rilascio di Debian (lettura confermata dalla nota del coordinatore); che le soglie (14 giorni, 10 run, +5%, tre mesi di oldstable) siano mie e da tarare; che «le skill» nella piattaforma vogliano dire che le skill conoscono la regola, non che le skill diventino componenti con un canale

<!-- eco: PIATTAFORMA 2026-11-25 -->
- **Decise**: D8, i sei controlli salgono a stable nella stessa PR, con il codice che serve: due giri di pytest nel job principale e job `testing` fuori; cancello dei numeri e marche bloccanti; 14 conti PF1e in `fatti`, con lo scarto che porta sempre il conto; *d* eufonica sempre errore, opzione `--d-eufonica` e passo separato fuori; rilievi della scheda come errori
- **Aperte**: perché il passo pytest su `main` è passato da 258 a 1.127 s (P2); il rilascio 1.1.0, che aspettava queste promozioni (MS-0171)
- **Cambiate**: nessuna
- **Dedotto da me**: che «con il codice» copra anche la correzione di `conformita_statblocchi.py` e i tre moduli messi in serie in `conftest.py`, che la card non nominava; che per le marche i run di PR valgano come i 10 run su `main`, come diceva la misura sulla card

## §6 · Ordine

P0 → D1 → P9 → P10 → P11 → P1 → P2 → P3 e P4 (indipendenti) → P5 dopo A3 di AMBIENTE → P6 con
A2 → P7 → P8 quando Debian 14 si congela.

## Checklist di avanzamento

- [x] P0 · audit, misure, ADR-0099, ruff in testing
- [ ] P1 · il canale nel registro, la tabella generata
- [ ] P2 · `misura_piattaforma.py` (comando fatto il 2026-12-22, manca la routine settimanale)
- [x] P3 · ruff stable (D5 ✅; in testing dal 2026-10-23, stable dal 2026-11-08)
- [x] P4 · test una volta sola (D2 ✅, 2026-10-23: il passo unittest è uscito dalla CI); xdist (D3) stable dal 2026-11-25 nel passo pytest del job principale, job `testing` tolto (D8)
- [~] P5 · uv (D4): installazione stable nel job principale dal 2026-11-08; il lock aspetta A3
- [ ] P6 · una Python sola, controllata (con A2 di AMBIENTE)
- [x] P7 · skill e guide (una riga in `rumblingstone-automation` e `rumblingstone-debugging`, 2026-11-25)
- [~] P8 · prova generale della migrazione a 3.14 (job non bloccante acceso il 2026-11-09)
- [x] P9 · `converters/` nella piattaforma, in testing (D6)
- [x] P10 · il rilascio è una PR (ADR-0100), workflow in testing; primo rilascio 1.0.0 (D7 ✅)
- [x] P11 · il riscontro SRD (ADR-0103) in testing, job `riscontro-srd`; stable non prima del 2026-11-06
- [x] P12 · le milestone pronte (ADR-0152) in testing: registro, `milestone_pronte.py`, workflow `milestone.yml`; stable non prima di 14 giorni dal merge
