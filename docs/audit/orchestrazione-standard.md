# Orchestrazione: cosa copre già la piattaforma o uno strumento diffuso

Nodo R-308 del piano di ripresa (`plans/PIANO-RIPRESA-ORCHESTRATA.md`). Rapporto di sola lettura: nessuna sostituzione è proposta senza misura. Il file è sul ramo `r308b`, non committato.

## Riassunto per Jfs

- **Cosa vale misurare.** Due cose che GitHub fa davvero e che il repo oggi non usa: la gerarchia e le dipendenze fra issue (F1, F2, disponibili sul piano gratuito) e l'auto-merge (F4), per il passo del Visto. Si misura se una vista su GitHub riproduce `piano_ripresa.py --ordine` e `--stato` su un'istantanea del piano, e che il Visto scritto dall'auto-merge coincida con quello a mano.
- **Cosa non vale misurare.** La merge queue (F3): per un account personale non è disponibile, e la pagina ufficiale lo dice. Non vale misurare nemmeno le regole del repo (canone, agenti chiamati, sveglia, instradamento, collocazione): nessuno strumento diffuso le fa, e i loro numeri sono già misurati dal repo (`misura_colloca`, `valuta`, `misura_dettaglio`).
- **Vincolo che decide.** ADR-0161 vuole una fonte unica offline del piano. Projects (F5, F6) e le issue sarebbero una seconda fonte, che può solo rispecchiare il piano. I rulesets (F7) proteggono il ramo, ma le regole sui file dei push valgono solo per repo privati o interni con piano Team: non per questo repo pubblico.
- **Schedule.** Actions (F8) può far partire la sveglia ogni 5 minuti al massimo, ma la decisione resta del repo. È un trigger, non un sostituto.

## Fonti lette (26 dicembre 2026)

| Sigla | Fonte | URL | Cosa è stato letto |
|---|---|---|---|
| F1 | GitHub sub-issues | https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/adding-sub-issues | letta 2026-12-26: fino a 100 figli, 8 livelli, permesso triage; gh --add-sub-issue. Nessuna restrizione di piano nella pagina. |
| F2 | GitHub issue dependencies | https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/creating-issue-dependencies | letta 2026-12-26: disponibili su Free, Pro, Team, Enterprise Cloud; gh --add-blocked-by; campi blockedBy/blocking. |
| F3 | GitHub merge queue | https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue | letta 2026-12-26: solo repo pubblici di organizzazione o privati Enterprise Cloud. Non disponibile per account personale. |
| F4 | GitHub auto-merge | https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/automatically-merging-a-pull-request | letta 2026-12-26: repo pubblici con Free, anche personali; si disattiva se un utente senza scrittura spinge sul ramo. |
| F5 | GitHub Projects (panoramica) | https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects | letta 2026-12-26: tabella, board, roadmap a livello utente o organizzazione. |
| F6 | GitHub Projects, API | https://docs.github.com/en/issues/planning-and-tracking-with-projects/automating-your-project/using-the-api-to-manage-projects | letta 2026-12-26: GraphQL; token con scope read:project (lettura) o project (lettura e scrittura). Richiede rete. |
| F7 | GitHub rulesets | https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets | letta 2026-12-26: rulesets su repo pubblici con Free; push rulesets su percorsi, estensioni e dimensione solo per repo privati o interni e piano Team. Non controllano il contenuto di un commit né chi chiama un agente. |
| F8 | GitHub Actions, eventi | https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows | letta 2026-12-26: schedule con cron, minimo ogni 5 minuti, sul ramo predefinito, in UTC; repository_dispatch; merge_group per la coda. |
| F9 | GitHub modelli di PR | https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/about-issue-and-pull-request-templates | letta 2026-12-26 come estratto da ricerca (l'URL vecchio dava 404): un modello è testo che compare nel corpo; i modelli non verificano le sezioni. |
| F10 | Python graphlib | https://docs.python.org/3/library/graphlib.html | letta 2026-12-26: TopologicalSorter con prepare, get_ready, done, static_order; ordine dentro uno stesso livello = ordine di inserimento; CycleError sui cicli. |
| F11 | scikit-learn ComplementNB | https://scikit-learn.org/stable/modules/generated/sklearn.naive_bayes.ComplementNB.html | letta 2026-12-26: Rennie et al. 2003, per classi sbilanciate; alpha, norm, force_alpha. |
| F12 | scikit-learn CalibratedClassifierCV | https://scikit-learn.org/stable/modules/generated/sklearn.calibration.CalibratedClassifierCV.html | letta 2026-12-26: calibrazione sigmoid o isotonic con validazione incrociata; ensemble. |
| F13 | scikit-learn, metriche di valutazione | https://scikit-learn.org/stable/modules/model_evaluation.html | letta 2026-12-26: sezione metriche e punteggi, come riferimento per le metriche del set d'oro. |
| F14 | MAPIE | https://mapie.readthedocs.io/en/latest/ | letta 2026-12-26: predizione conforme per regressione e classificazione, BSD-3-Clause, compatibile scikit-learn. |
| F15 | Claude Code, hook | https://code.claude.com/docs/en/hooks | letta 2026-12-26: UserPromptSubmit, PreToolUse, PostToolUse, Stop; sono eventi del client, non di GitHub. |

Le sigle F1-F15 sono nell'elenco delle fonti qui sopra. «nessuna trovata» vuol dire che nessuno strumento diffuso è stato cercato per quel blocco: la cella riporta le due pagine più vicine lette. Non ho eseguito query separate per questi blocchi: la ricerca è dichiarata come non fatta, non come fallita.

## Tabella per blocco

Ogni blocco ha una fonte o una riga «nessuna trovata» con le pagine vicine. Le funzioni sono in appendice, una per riga.

| Blocco (funzioni) | Cosa fa | Copertura | Quale | Fonte | Si perderebbe |
|---|---|---|---|---|---|
| Lettura del piano e modello: `leggi`, `dipendenze`, `controlla_milestone`, `controlla`, `ondate_del_testo`, `radice_ondata`, `stato_ondate`, `thread_non_agganciati`, `leggi_thread`, `fonti_thread` | Legge i nodi R-nnn dal markdown, le Dip, le ondate, i thread senza nodo | in parte | sub-issues per le ondate; issue dependencies per le Dip | F1 F2 | il piano è testo versionato offline; su GitHub diventa una seconda fonte |
| Deviazioni e promozioni: `rientri`, `taglia_rientri`, `promozioni`, `schede_promozione`, `metti_promozione` | Dice quali deviazioni riportare nel piano, chi può salire di canale (ADR-0099) | no | — | nessuna trovata; pagine vicine: F7 | la regola dei canali è una decisione del repo |
| Ordine e paralleli: `chiave_ordine`, `con_pr_entrata`, `taglia`, `sequenza`, `ordine`, `_contatore`, `verdetto_token`, `pronti_per_paralleli`, `scegli_paralleli`, `paralleli` | Sequenza concordata con Jfs, nodi pronti, paralleli senza conflitti di file, tetto di token | in parte | issue dependencies danno «bloccato da»; l'ordine concordato e il tetto di token no | F2 F10 | la sequenza e il tetto di `contatore_token` restano locali |
| File e conflitti: `file_del_nodo`, `_si_toccano`, `_antenati`, `file_dei_rami` | Percorsi dichiarati dal nodo, collisioni fra nodi paralleli | no | — | nessuna trovata; pagine vicine: F7 F8 | nessuno strumento GitHub confronta i file dichiarati nel testo |
| Metriche e milestone: `mermaid`, `metriche`, `d_ok`, `pr_citate`, `_corto`, `deriva`, `tabella`, `versioni_milestone`, `riepilogo_milestone`, `tabella_milestone`, `avvisi`, `titoli_ondate`, `ramo`, `potatura` | Avanzamento, deriva, tabelle, grafo Mermaid, candidati alla potatura | in parte | milestone GitHub (conta solo i ticket chiusi); Projects per la vista | F5 F6 | i criteri di prontezza del registro `milestone.json` (ADR-0177) non sono in GitHub |
| Git e trailer: `lavoro_in_git`, `trailer_nodi`, `ricostruisci`, `stato` | Legge i trailer `Nodo:` e `Chiude:` dal log di git; specchietto di stato | no | — | nessuna trovata; pagine vicine: F8 F7 | il trailer è la prova del lavoro entrato, letta da git, non dalla UI |
| Hook: `spento`, `esegui_hook`, `nodo_dichiarato`, `chiude_mancante`, `esegui_hook_prompt`, `_marcatori_default` | Ferma un push senza `Nodo:`; alla prima richiesta colloca il thread | no | — | F15 | il controllo avviene prima del push, lato client |
| Cruscotto e README: `cruscotto`, `sostituisci_blocco` | Scrive il blocco del cruscotto nel README | no | — | nessuna trovata; pagine vicine: F5 F6 | è un file generato dal piano |
| Corpo di PR: `comando_corpo_pr`, `corpo_del_comando`, `bozza_corpo`, `_senza_codice`, `sezioni_mancanti`, `_senza_ordine`, `_contenuto`, `_chiave_sezione`, `diff_nodo` | Controlla che il corpo della PR dichiari nodo, chiusura e sezioni; bozza dal ramo | in parte | template di PR (sì per il modello, no per il controllo) | F9 | il controllo del nodo e della sezione vale come gate, un template non lo fa |
| Visto: `metti_visto` | Scrive `[x]` e `Visto` sul nodo al merge | in parte | auto-merge o un'action sul merge | F4 F8 | la scrittura del piano resta in un solo punto (chi scrive il piano) |
| Collocazione ML: `_parole_colloca`, `_bm25`, `_tfidf`, `_complement_nb`, `_platt`, `_colloca_ml`, `scegli_modo_colloca`, `_modello_completo`, `colloca` | Dove entra una richiesta nuova: ondata, nodi vicini, fiducia | no (sostituto candidato: scikit-learn ComplementNB già in dev; MAPIE già in completo) | scikit-learn, MAPIE | F11 F14 | il modo base senza librerie, che serve offline; la misura del modo completo |
| Misure della collocazione: `soglia_cv`, `wilson`, `cv_annidata`, `_adatta_platt`, `_ece`, `_quantile_conforme`, `incertezza_colloca`, `costanti_in_uso`, `deriva_costanti`, `_aurc`, `_richiesta_serie`, `_prove_colloca`, `misura_scrittura`, `misura_colloca`, `confronto_modi`, `testo_colloca`, `testo_misura_colloca`, `misura_mensile`, `richiesta_breve`, `_leggi_registro_colloca`, `id_colloca`, `registra_colloca`, `registra_esito_colloca`, `colloca_senza_riga`, `esito_al_visto`, `esiti_colloca`, `testo_esiti_colloca`, `card_colloca` | Leave-one-out, calibrazione di Platt, insiemi conformali, registro append-only delle collocazioni, esiti | no per la misura specifica; sì per le primitive (scikit-learn e MAPIE hanno calibrazione e conformal) | scikit-learn `CalibratedClassifierCV`, MAPIE (candidati, non letti in dettaglio qui) | F12 F13 F14 | le costanti del repo e il registro: un confronto richiede di rifare la misura sullo stesso leave-one-out |
| Scrittura del nodo dall'hook: `_Scaduto`, `_con_timeout`, `titolo_nodo`, `_costruisci_nodo`, `_inserisci_nodo`, `_ControlloFallito`, `_piano_pulito_in_git`, `scrivi_nodo_piano`, `main` | Aggiunge il nodo collocato al piano, con timeout | no | — | F15 | l'hook scrive solo sul piano pulito; è una regola del repo |
| Input e tempo: `ErroreInput`, `_ora`, `_iso`, `_epoca`, `reset_da_testo`, `slug`, `estrai_json`, `_leggi`, `_dict_thread`, `leggi_thread`, `leggi_prs`, `leggi_git`, `_corpo_messaggio`, `leggi_letture`, `suffisso_sessione`, `della_sessione`, `leggi_sessioni`, `leggi_piano`, `leggi_ms`, `_voce_di_coda`, `file_di_coda`, `voce_coda`, `carica_config` | Legge istantanee di thread, PR, sessioni, piano, memoria, coda; normalizza slug e date | no | — | nessuna trovata; pagine vicine: F6 F8 | l'input è l'esito di `list_threads`, `list_prs`, `read_thread`: formati del connettore, non GitHub |
| Gradino e limiti: `gradino_dal_registro`, `avvio_dal_gradino`, `reset_del_limite`, `limite_d_uso`, `_minuti`, `thread_attivo`, `_manca_pr`, `prs_con_git`, `_nodi_del_corpo` | Decide se avviare un thread nuovo, quando si azzera il limite d'uso | no | — | nessuna trovata; pagine vicine: F8 F15 | il limite è del servizio di Claude, non di GitHub |
| Azioni a ciclo: `_azione`, `azione_risolvi`, `visto_valido`, `abbina_sessione`, `azioni_via`, `_scheda_card`, `azioni_carte`, `unisci_thread`, `_ora_o_none`, `_testi_agente`, `card_aperte`, `lavoro_dichiarato`, `pr_unite`, `pr_attese`, `sblocco`, `nodi_del_thread`, `_parole`, `proponi_nodo`, `chiave_senza_nodo`, `senza_nodo`, `_eta_ore`, `azioni_fermi`, `calcola` | Propone azioni (riproponi, collega, avvia, visto) per thread, PR e card senza nodo | in parte | sub-issues o labels per il collegamento a un nodo | F1 F5 | le regole di abbinamento e la prova di lavoro dichiarato (testo dei messaggi) |
| Stato del compito: `leggi_stato_compito`, `azioni_stato` | Legge il registro stato-compito, chiede lo stato per i thread in lavoro | no | — | nessuna trovata; pagine vicine: F5 F6 | lo stato è dei thread, non delle issue |
| Registro dei giri: `chiave`, `leggi_giri`, `_ora_piena`, `valida_riga_giro`, `_solo_numeri`, `stato_giri`, `senza_nodo_del_giro`, `azioni_giri`, `scrivi_riga`, `cmd_eseguite`, `cmd_check_giri`, `cmd_check_nodi`, `cmd_accetta_giri`, `stampa`, `_chiavi`, `esegui`, `_tipo_di`, `parse_eseguite`, `_dopo`, `_thread_della_pr`, `verifica_prove`, `_numero`, `_catena` | Registro JSONL append-only dei giri; verifica che un'azione eseguita abbia l'effetto dichiarato | no | — | nessuna trovata; pagine vicine: F8 | la prova di esecuzione (`verifica_prove`) è il cuore del controllo |
| Azioni sul piano: `nodi_con_pr_unita`, `azioni_avvia`, `azioni_visto`, `azioni_collega`, `azioni_pr_jfs`, `aspetta_jfs`, `avanzamento_milestone`, `_leggi_milestone`, `cmd_misura`, `_corpo`, `cmd_installa`, `_e_copia`, `cmd_check_copia`, `main` | Avvio dei nodi pronti, Visto per PR già unite, card per Jfs, misura del registro, installazione della copia | in parte | GitHub Actions (cron, `repository_dispatch`) per la sveglia; auto-merge per il Visto | F4 F6 F8 | le regole di avvio e il Visto sono del repo; Actions dà solo il trigger |
| Skill e voti: `_skill`, `testo_di_lavoro`, `voti`, `scegli`, `contesto`, `avviso_sincronia`, `_con_sincronia`, `_registra`, `_ultimo_suggerito`, `nomi_agenti`, `catena_scritta`, `_ultima_catena` | Suggerisce al più due agenti per messaggio, con voti per skill e parola | no | (il set d'oro e `valuta` sono la misura) | F13 | la scelta è una regola misurata sul set d'oro |
| Trascrizione e storia: `_testo_del_prompt`, `_riga_a_claude`, `catena_dalla_trascrizione`, `nodo_dalla_trascrizione`, `_storia_dal_trascritto`, `_eventi_della_sessione`, `_storia_dal_registro`, `_nodo_dal_registro`, `_trascrizione_persa`, `storia_sessione` | Legge la trascrizione JSONL per agenti chiamati e deroghe | no | — | nessuna trovata; pagine vicine: F15 | formato della trascrizione di Claude Code |
| Cancelli: `_ramo_di`, `_ramo_corrente`, `_segmenti`, `_motivo_ramo`, `cancello_canone`, `cancello_github`, `_rami_della_pr`, `cancello_pr`, `percorsi_del_diff`, `dal_diff`, `decidi_cancello`, `hook_cancello`, `agenti_chiamati` | Ferma un push o una PR che riscrive un ramo di gruppo o porta canone su main; controlla che gli agenti richiesti dal diff siano stati chiamati | in parte | branch protection e rulesets per il ramo; nessuno per il canone e per gli agenti | F3 F4 F7 | la regola sul canone e sugli agenti è del repo |
| Hook: `hook_prompt`, `hook_stop`, `riepilogo` | Hook UserPromptSubmit e Stop | no | — | F15 | — |
| Valutazione: `predici`, `_leggi_oro`, `valuta`, `_frazione_tetto`, `controlla`, `_stampa_eval`, `main` | Metriche sul set d'oro; cricchetto che blocca un calo oltre il tetto | sì per le metriche (scikit-learn metrics, già in dev) | scikit-learn | F13 | il cricchetto del repo |
| Disponibilità: `cartella_cache`, `percorso_modello`, `mancanti`, `disponibile`, `_deterministico` | Trova i modelli in cache locale; nessun download | no | — | nessuna trovata; pagine vicine: F14 | il lavoro offline |
| Modello e probabilità: `_softmax`, `Completo`, `insiemi_mapie` | Modello S10 su corpus, dieci voti, insiemi LAC con MAPIE in modalità prefit | sì per gli insiemi (MAPIE, BSD-3, già in completo) | MAPIE 1.6.0 | F11 F12 F14 | il modello S10 e il corpus del piano |
| Entrata: `main` | Entrata a riga di comando | — | — | — (funzione di ingresso) | — |
| Composizione: `_percorso_combacia`, `segnali`, `componi`, `confidenza` | Compone la catena a strati (produttori, verificatori) dal prompt e dal diff | no | — | nessuna trovata; pagine vicine: F15 | le regole della catena (ADR-0175) |
| Misura: `misura_dettaglio`, `misura` | Richiamo e precisione sui casi con `catena_attesa` | no | — | F13 | il banco di casi del repo |
| Entrata: `main` | Entrata a riga di comando | — | — | — (funzione di ingresso) | — |

## Appendice: una riga per funzione

Generata da `/tmp/gen_orch.py` a partire dai file in `scripts/`. Colonne: script, funzione, blocco (prime parole), copertura del blocco, fonte del blocco.

| Script | Funzione | Blocco | Copertura | Fonte |
|---|---|---|---|---|
| piano_ripresa.py | `leggi` | Lettura del piano e modello | in parte | F1 F2 |
| piano_ripresa.py | `dipendenze` | Lettura del piano e modello | in parte | F1 F2 |
| piano_ripresa.py | `controlla_milestone` | Lettura del piano e modello | in parte | F1 F2 |
| piano_ripresa.py | `controlla` | Lettura del piano e modello | in parte | F1 F2 |
| piano_ripresa.py | `ondate_del_testo` | Lettura del piano e modello | in parte | F1 F2 |
| piano_ripresa.py | `radice_ondata` | Lettura del piano e modello | in parte | F1 F2 |
| piano_ripresa.py | `stato_ondate` | Lettura del piano e modello | in parte | F1 F2 |
| piano_ripresa.py | `thread_non_agganciati` | Lettura del piano e modello | in parte | F1 F2 |
| piano_ripresa.py | `leggi_thread` | Lettura del piano e modello | in parte | F1 F2 |
| piano_ripresa.py | `fonti_thread` | Lettura del piano e modello | in parte | F1 F2 |
| piano_ripresa.py | `rientri` | Deviazioni e promozioni | no | nessuna trovata; pagine vicine: F7 |
| piano_ripresa.py | `taglia_rientri` | Deviazioni e promozioni | no | nessuna trovata; pagine vicine: F7 |
| piano_ripresa.py | `promozioni` | Deviazioni e promozioni | no | nessuna trovata; pagine vicine: F7 |
| piano_ripresa.py | `schede_promozione` | Deviazioni e promozioni | no | nessuna trovata; pagine vicine: F7 |
| piano_ripresa.py | `metti_promozione` | Deviazioni e promozioni | no | nessuna trovata; pagine vicine: F7 |
| piano_ripresa.py | `chiave_ordine` | Ordine e paralleli | in parte | F2 F10 |
| piano_ripresa.py | `con_pr_entrata` | Ordine e paralleli | in parte | F2 F10 |
| piano_ripresa.py | `taglia` | Ordine e paralleli | in parte | F2 F10 |
| piano_ripresa.py | `sequenza` | Ordine e paralleli | in parte | F2 F10 |
| piano_ripresa.py | `ordine` | Ordine e paralleli | in parte | F2 F10 |
| piano_ripresa.py | `_contatore` | Ordine e paralleli | in parte | F2 F10 |
| piano_ripresa.py | `verdetto_token` | Ordine e paralleli | in parte | F2 F10 |
| piano_ripresa.py | `pronti_per_paralleli` | Ordine e paralleli | in parte | F2 F10 |
| piano_ripresa.py | `scegli_paralleli` | Ordine e paralleli | in parte | F2 F10 |
| piano_ripresa.py | `paralleli` | Ordine e paralleli | in parte | F2 F10 |
| piano_ripresa.py | `file_del_nodo` | File e conflitti | no | nessuna trovata; pagine vicine: F7 F8 |
| piano_ripresa.py | `_si_toccano` | File e conflitti | no | nessuna trovata; pagine vicine: F7 F8 |
| piano_ripresa.py | `_antenati` | File e conflitti | no | nessuna trovata; pagine vicine: F7 F8 |
| piano_ripresa.py | `file_dei_rami` | File e conflitti | no | nessuna trovata; pagine vicine: F7 F8 |
| piano_ripresa.py | `mermaid` | Metriche e milestone | in parte | F5 F6 |
| piano_ripresa.py | `metriche` | Metriche e milestone | in parte | F5 F6 |
| piano_ripresa.py | `d_ok` | Metriche e milestone | in parte | F5 F6 |
| piano_ripresa.py | `pr_citate` | Metriche e milestone | in parte | F5 F6 |
| piano_ripresa.py | `_corto` | Metriche e milestone | in parte | F5 F6 |
| piano_ripresa.py | `deriva` | Metriche e milestone | in parte | F5 F6 |
| piano_ripresa.py | `tabella` | Metriche e milestone | in parte | F5 F6 |
| piano_ripresa.py | `versioni_milestone` | Metriche e milestone | in parte | F5 F6 |
| piano_ripresa.py | `riepilogo_milestone` | Metriche e milestone | in parte | F5 F6 |
| piano_ripresa.py | `tabella_milestone` | Metriche e milestone | in parte | F5 F6 |
| piano_ripresa.py | `avvisi` | Metriche e milestone | in parte | F5 F6 |
| piano_ripresa.py | `titoli_ondate` | Metriche e milestone | in parte | F5 F6 |
| piano_ripresa.py | `ramo` | Metriche e milestone | in parte | F5 F6 |
| piano_ripresa.py | `potatura` | Metriche e milestone | in parte | F5 F6 |
| piano_ripresa.py | `lavoro_in_git` | Git e trailer | no | nessuna trovata; pagine vicine: F8 F7 |
| piano_ripresa.py | `trailer_nodi` | Git e trailer | no | nessuna trovata; pagine vicine: F8 F7 |
| piano_ripresa.py | `ricostruisci` | Git e trailer | no | nessuna trovata; pagine vicine: F8 F7 |
| piano_ripresa.py | `stato` | Git e trailer | no | nessuna trovata; pagine vicine: F8 F7 |
| piano_ripresa.py | `spento` | Hook | no | F15 |
| piano_ripresa.py | `esegui_hook` | Hook | no | F15 |
| piano_ripresa.py | `nodo_dichiarato` | Hook | no | F15 |
| piano_ripresa.py | `chiude_mancante` | Hook | no | F15 |
| piano_ripresa.py | `esegui_hook_prompt` | Hook | no | F15 |
| piano_ripresa.py | `_marcatori_default` | Hook | no | F15 |
| piano_ripresa.py | `cruscotto` | Cruscotto e README | no | nessuna trovata; pagine vicine: F5 F6 |
| piano_ripresa.py | `sostituisci_blocco` | Cruscotto e README | no | nessuna trovata; pagine vicine: F5 F6 |
| piano_ripresa.py | `comando_corpo_pr` | Corpo di PR | in parte | F9 |
| piano_ripresa.py | `corpo_del_comando` | Corpo di PR | in parte | F9 |
| piano_ripresa.py | `bozza_corpo` | Corpo di PR | in parte | F9 |
| piano_ripresa.py | `_senza_codice` | Corpo di PR | in parte | F9 |
| piano_ripresa.py | `sezioni_mancanti` | Corpo di PR | in parte | F9 |
| piano_ripresa.py | `_senza_ordine` | Corpo di PR | in parte | F9 |
| piano_ripresa.py | `_contenuto` | Corpo di PR | in parte | F9 |
| piano_ripresa.py | `_chiave_sezione` | Corpo di PR | in parte | F9 |
| piano_ripresa.py | `diff_nodo` | Corpo di PR | in parte | F9 |
| piano_ripresa.py | `metti_visto` | Visto | in parte | F4 F8 |
| piano_ripresa.py | `_parole_colloca` | Collocazione ML | no | F11 F14 |
| piano_ripresa.py | `_bm25` | Collocazione ML | no | F11 F14 |
| piano_ripresa.py | `_tfidf` | Collocazione ML | no | F11 F14 |
| piano_ripresa.py | `_complement_nb` | Collocazione ML | no | F11 F14 |
| piano_ripresa.py | `_platt` | Collocazione ML | no | F11 F14 |
| piano_ripresa.py | `_colloca_ml` | Collocazione ML | no | F11 F14 |
| piano_ripresa.py | `scegli_modo_colloca` | Collocazione ML | no | F11 F14 |
| piano_ripresa.py | `_modello_completo` | Collocazione ML | no | F11 F14 |
| piano_ripresa.py | `colloca` | Collocazione ML | no | F11 F14 |
| piano_ripresa.py | `soglia_cv` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `wilson` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `cv_annidata` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `_adatta_platt` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `_ece` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `_quantile_conforme` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `incertezza_colloca` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `costanti_in_uso` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `deriva_costanti` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `_aurc` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `_richiesta_serie` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `_prove_colloca` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `misura_scrittura` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `misura_colloca` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `confronto_modi` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `testo_colloca` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `testo_misura_colloca` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `misura_mensile` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `richiesta_breve` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `_leggi_registro_colloca` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `id_colloca` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `registra_colloca` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `registra_esito_colloca` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `colloca_senza_riga` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `esito_al_visto` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `esiti_colloca` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `testo_esiti_colloca` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `card_colloca` | Misure della collocazione | no | F12 F13 F14 |
| piano_ripresa.py | `_Scaduto` | Scrittura del nodo dall'hook | no | F15 |
| piano_ripresa.py | `_con_timeout` | Scrittura del nodo dall'hook | no | F15 |
| piano_ripresa.py | `titolo_nodo` | Scrittura del nodo dall'hook | no | F15 |
| piano_ripresa.py | `_costruisci_nodo` | Scrittura del nodo dall'hook | no | F15 |
| piano_ripresa.py | `_inserisci_nodo` | Scrittura del nodo dall'hook | no | F15 |
| piano_ripresa.py | `_ControlloFallito` | Scrittura del nodo dall'hook | no | F15 |
| piano_ripresa.py | `_piano_pulito_in_git` | Scrittura del nodo dall'hook | no | F15 |
| piano_ripresa.py | `scrivi_nodo_piano` | Scrittura del nodo dall'hook | no | F15 |
| piano_ripresa.py | `main` | Scrittura del nodo dall'hook | no | F15 |
| sveglia_coordinatore.py | `ErroreInput` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `_ora` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `_iso` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `_epoca` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `reset_da_testo` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `slug` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `estrai_json` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `_leggi` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `_dict_thread` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `leggi_thread` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `leggi_prs` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `leggi_git` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `_corpo_messaggio` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `leggi_letture` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `suffisso_sessione` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `della_sessione` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `leggi_sessioni` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `leggi_piano` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `leggi_ms` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `_voce_di_coda` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `file_di_coda` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `voce_coda` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `carica_config` | Input e tempo | no | nessuna trovata; pagine vicine: F6 F8 |
| sveglia_coordinatore.py | `gradino_dal_registro` | Gradino e limiti | no | nessuna trovata; pagine vicine: F8 F15 |
| sveglia_coordinatore.py | `avvio_dal_gradino` | Gradino e limiti | no | nessuna trovata; pagine vicine: F8 F15 |
| sveglia_coordinatore.py | `reset_del_limite` | Gradino e limiti | no | nessuna trovata; pagine vicine: F8 F15 |
| sveglia_coordinatore.py | `limite_d_uso` | Gradino e limiti | no | nessuna trovata; pagine vicine: F8 F15 |
| sveglia_coordinatore.py | `_minuti` | Gradino e limiti | no | nessuna trovata; pagine vicine: F8 F15 |
| sveglia_coordinatore.py | `thread_attivo` | Gradino e limiti | no | nessuna trovata; pagine vicine: F8 F15 |
| sveglia_coordinatore.py | `_manca_pr` | Gradino e limiti | no | nessuna trovata; pagine vicine: F8 F15 |
| sveglia_coordinatore.py | `prs_con_git` | Gradino e limiti | no | nessuna trovata; pagine vicine: F8 F15 |
| sveglia_coordinatore.py | `_nodi_del_corpo` | Gradino e limiti | no | nessuna trovata; pagine vicine: F8 F15 |
| sveglia_coordinatore.py | `_azione` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `azione_risolvi` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `visto_valido` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `abbina_sessione` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `azioni_via` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `_scheda_card` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `azioni_carte` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `unisci_thread` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `_ora_o_none` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `_testi_agente` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `card_aperte` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `lavoro_dichiarato` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `pr_unite` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `pr_attese` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `sblocco` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `nodi_del_thread` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `_parole` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `proponi_nodo` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `chiave_senza_nodo` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `senza_nodo` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `_eta_ore` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `azioni_fermi` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `calcola` | Azioni a ciclo | in parte | F1 F5 |
| sveglia_coordinatore.py | `leggi_stato_compito` | Stato del compito | no | nessuna trovata; pagine vicine: F5 F6 |
| sveglia_coordinatore.py | `azioni_stato` | Stato del compito | no | nessuna trovata; pagine vicine: F5 F6 |
| sveglia_coordinatore.py | `chiave` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `leggi_giri` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `_ora_piena` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `valida_riga_giro` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `_solo_numeri` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `stato_giri` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `senza_nodo_del_giro` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `azioni_giri` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `scrivi_riga` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `cmd_eseguite` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `cmd_check_giri` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `cmd_check_nodi` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `cmd_accetta_giri` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `stampa` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `_chiavi` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `esegui` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `_tipo_di` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `parse_eseguite` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `_dopo` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `_thread_della_pr` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `verifica_prove` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `_numero` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `_catena` | Registro dei giri | no | nessuna trovata; pagine vicine: F8 |
| sveglia_coordinatore.py | `nodi_con_pr_unita` | Azioni sul piano | in parte | F4 F6 F8 |
| sveglia_coordinatore.py | `azioni_avvia` | Azioni sul piano | in parte | F4 F6 F8 |
| sveglia_coordinatore.py | `azioni_visto` | Azioni sul piano | in parte | F4 F6 F8 |
| sveglia_coordinatore.py | `azioni_collega` | Azioni sul piano | in parte | F4 F6 F8 |
| sveglia_coordinatore.py | `azioni_pr_jfs` | Azioni sul piano | in parte | F4 F6 F8 |
| sveglia_coordinatore.py | `aspetta_jfs` | Azioni sul piano | in parte | F4 F6 F8 |
| sveglia_coordinatore.py | `avanzamento_milestone` | Azioni sul piano | in parte | F4 F6 F8 |
| sveglia_coordinatore.py | `_leggi_milestone` | Azioni sul piano | in parte | F4 F6 F8 |
| sveglia_coordinatore.py | `cmd_misura` | Azioni sul piano | in parte | F4 F6 F8 |
| sveglia_coordinatore.py | `_corpo` | Azioni sul piano | in parte | F4 F6 F8 |
| sveglia_coordinatore.py | `cmd_installa` | Azioni sul piano | in parte | F4 F6 F8 |
| sveglia_coordinatore.py | `_e_copia` | Azioni sul piano | in parte | F4 F6 F8 |
| sveglia_coordinatore.py | `cmd_check_copia` | Azioni sul piano | in parte | F4 F6 F8 |
| sveglia_coordinatore.py | `main` | Azioni sul piano | in parte | F4 F6 F8 |
| instradamento_agenti.py | `_skill` | Skill e voti | no | F13 |
| instradamento_agenti.py | `testo_di_lavoro` | Skill e voti | no | F13 |
| instradamento_agenti.py | `voti` | Skill e voti | no | F13 |
| instradamento_agenti.py | `scegli` | Skill e voti | no | F13 |
| instradamento_agenti.py | `contesto` | Skill e voti | no | F13 |
| instradamento_agenti.py | `avviso_sincronia` | Skill e voti | no | F13 |
| instradamento_agenti.py | `_con_sincronia` | Skill e voti | no | F13 |
| instradamento_agenti.py | `_registra` | Skill e voti | no | F13 |
| instradamento_agenti.py | `_ultimo_suggerito` | Skill e voti | no | F13 |
| instradamento_agenti.py | `nomi_agenti` | Skill e voti | no | F13 |
| instradamento_agenti.py | `catena_scritta` | Skill e voti | no | F13 |
| instradamento_agenti.py | `_ultima_catena` | Skill e voti | no | F13 |
| instradamento_agenti.py | `_testo_del_prompt` | Trascrizione e storia | no | nessuna trovata; pagine vicine: F15 |
| instradamento_agenti.py | `_riga_a_claude` | Trascrizione e storia | no | nessuna trovata; pagine vicine: F15 |
| instradamento_agenti.py | `catena_dalla_trascrizione` | Trascrizione e storia | no | nessuna trovata; pagine vicine: F15 |
| instradamento_agenti.py | `nodo_dalla_trascrizione` | Trascrizione e storia | no | nessuna trovata; pagine vicine: F15 |
| instradamento_agenti.py | `_storia_dal_trascritto` | Trascrizione e storia | no | nessuna trovata; pagine vicine: F15 |
| instradamento_agenti.py | `_eventi_della_sessione` | Trascrizione e storia | no | nessuna trovata; pagine vicine: F15 |
| instradamento_agenti.py | `_storia_dal_registro` | Trascrizione e storia | no | nessuna trovata; pagine vicine: F15 |
| instradamento_agenti.py | `_nodo_dal_registro` | Trascrizione e storia | no | nessuna trovata; pagine vicine: F15 |
| instradamento_agenti.py | `_trascrizione_persa` | Trascrizione e storia | no | nessuna trovata; pagine vicine: F15 |
| instradamento_agenti.py | `storia_sessione` | Trascrizione e storia | no | nessuna trovata; pagine vicine: F15 |
| instradamento_agenti.py | `_ramo_di` | Cancelli | in parte | F3 F4 F7 |
| instradamento_agenti.py | `_ramo_corrente` | Cancelli | in parte | F3 F4 F7 |
| instradamento_agenti.py | `_segmenti` | Cancelli | in parte | F3 F4 F7 |
| instradamento_agenti.py | `_motivo_ramo` | Cancelli | in parte | F3 F4 F7 |
| instradamento_agenti.py | `cancello_canone` | Cancelli | in parte | F3 F4 F7 |
| instradamento_agenti.py | `cancello_github` | Cancelli | in parte | F3 F4 F7 |
| instradamento_agenti.py | `_rami_della_pr` | Cancelli | in parte | F3 F4 F7 |
| instradamento_agenti.py | `cancello_pr` | Cancelli | in parte | F3 F4 F7 |
| instradamento_agenti.py | `percorsi_del_diff` | Cancelli | in parte | F3 F4 F7 |
| instradamento_agenti.py | `dal_diff` | Cancelli | in parte | F3 F4 F7 |
| instradamento_agenti.py | `decidi_cancello` | Cancelli | in parte | F3 F4 F7 |
| instradamento_agenti.py | `hook_cancello` | Cancelli | in parte | F3 F4 F7 |
| instradamento_agenti.py | `agenti_chiamati` | Cancelli | in parte | F3 F4 F7 |
| instradamento_agenti.py | `hook_prompt` | Hook | no | F15 |
| instradamento_agenti.py | `hook_stop` | Hook | no | F15 |
| instradamento_agenti.py | `riepilogo` | Hook | no | F15 |
| instradamento_agenti.py | `predici` | Valutazione | sì | F13 |
| instradamento_agenti.py | `_leggi_oro` | Valutazione | sì | F13 |
| instradamento_agenti.py | `valuta` | Valutazione | sì | F13 |
| instradamento_agenti.py | `_frazione_tetto` | Valutazione | sì | F13 |
| instradamento_agenti.py | `controlla` | Valutazione | sì | F13 |
| instradamento_agenti.py | `_stampa_eval` | Valutazione | sì | F13 |
| instradamento_agenti.py | `main` | Valutazione | sì | F13 |
| colloca_ml.py | `cartella_cache` | Disponibilità | no | nessuna trovata; pagine vicine: F14 |
| colloca_ml.py | `percorso_modello` | Disponibilità | no | nessuna trovata; pagine vicine: F14 |
| colloca_ml.py | `mancanti` | Disponibilità | no | nessuna trovata; pagine vicine: F14 |
| colloca_ml.py | `disponibile` | Disponibilità | no | nessuna trovata; pagine vicine: F14 |
| colloca_ml.py | `_deterministico` | Disponibilità | no | nessuna trovata; pagine vicine: F14 |
| colloca_ml.py | `_softmax` | Modello e probabilità | sì | F11 F12 F14 |
| colloca_ml.py | `Completo` | Modello e probabilità | sì | F11 F12 F14 |
| colloca_ml.py | `insiemi_mapie` | Modello e probabilità | sì | F11 F12 F14 |
| colloca_ml.py | `main` | Entrata | — | — (funzione di ingresso) |
| catena_agenti.py | `_percorso_combacia` | Composizione | no | nessuna trovata; pagine vicine: F15 |
| catena_agenti.py | `segnali` | Composizione | no | nessuna trovata; pagine vicine: F15 |
| catena_agenti.py | `componi` | Composizione | no | nessuna trovata; pagine vicine: F15 |
| catena_agenti.py | `confidenza` | Composizione | no | nessuna trovata; pagine vicine: F15 |
| catena_agenti.py | `misura_dettaglio` | Misura | no | F13 |
| catena_agenti.py | `misura` | Misura | no | F13 |
| catena_agenti.py | `main` | Entrata | — | — (funzione di ingresso) |

## Verifica

Righe in appendice: 266. Definizioni di primo livello nei cinque script: 266. Righe senza fonte: 0.

## Limiti e misure

- Nessuna misura è stata eseguita. Per ogni candidato il rapporto dice quale misura servirebbe.
- Misura 1: vista su GitHub (F1, F2, F5, F6) contro `piano_ripresa.py --ordine` su un'istantanea del piano; criterio zero differenze non spiegate.
- Misura 2: Visto scritto dall'auto-merge (F4) contro quello scritto a mano sulle PR unite del mese; criterio coincidenza al 100%.
- Misura 3: collocazione e instradamento, nessuna sostituzione: le misure del repo restano (`misura_colloca`, `confronto_modi`, `valuta`).
- Documentazione da aggiornare: nessuna (il rapporto non tocca piano, CHANGELOG o MEMORIA-STORICA).
