# Riferimento dei plugin di sistema

> Forma: **riferimento** (Diátaxis). Descrive com'è fatto un plugin e cosa
> controlla il cancello, verificato sul codice di main al 2026-11-10. I
> compiti (mettere un modulo in PF1e, aggiungere un sistema) sono nella
> [guida ai sistemi di gioco](../how-to/GUIDA-SISTEMI-DI-GIOCO.md); come si
> lanciano e si leggono i cancelli delle regole (§9 qui), nella
> [guida ai cancelli](../how-to/GUIDA-CANCELLI-DELLE-REGOLE.md); il perché in
> [ADR-0111](../../plans/adr/ADR-0111-il-sistema-di-gioco-e-un-plugin-di-dati.md)
> e [ADR-0112](../../plans/adr/ADR-0112-il-motore-e-agnostico-e-le-regole-d20-sono-dati-e-formule.md);
> i cancelli di §9 vengono da
> [ADR-0110](../../plans/adr/ADR-0110-i-termini-ufficiali-hanno-una-tabella-e-un-cancello.md),
> [0118](../../plans/adr/ADR-0118-un-numero-entra-solo-se-la-regola-lo-calcola.md),
> [0119](../../plans/adr/ADR-0119-le-regole-pf1e-del-cancello-vengono-dal-prd.md),
> [0120](../../plans/adr/ADR-0120-la-d-eufonica-si-misura-con-una-regex-tarata-su-languagetool.md) e
> [0121](../../plans/adr/ADR-0121-un-plugin-di-regole-si-misura-contro-la-fonte.md).
> Fonte di verità del comportamento: `scripts/dmcore/sistemi.py` e
> `scripts/dmcore/formule.py`. Se questo documento e il codice divergono, ha
> ragione il codice e va corretto il documento.

## 1 · File e cartelle

```text
sistemi.toml                      configurazione del progetto
sistemi/catalogo.toml             le capacità che un plugin può dichiarare
sistemi/<id>/sistema.toml         il descrittore del plugin
sistemi/<id>/dati/*.toml          i dati delle capacità in modo «dati»
sistemi/<id>/codice/*.py          funzioni registrate in [moduli]
scripts/dmcore/sistemi.py         il caricatore unico (solo stdlib, tomllib)
scripts/dmcore/formule.py         il valutatore delle formule
scripts/dmcore/_vendor/           simpleeval 1.0.8, con LIBRERIE.toml
scripts/sistemi.py                rapporto e cancello (dm.py sistemi)
```

Plugin presenti: `d20` (famiglia), `dnd35` e `pf1e` (sistemi). Un dato può
stare anche fuori da `sistemi/` (per esempio `scripts/lessico_it_pf1.tsv`):
conta il percorso dichiarato.

## 2 · `sistemi.toml`

| Chiave | Tipo | Significato |
|---|---|---|
| `[progetto] predefinito` | id | il sistema di un file fuori da `[moduli]`; deve stare fra gli `attivi` |
| `[progetto] attivi` | lista di id | i sistemi accesi; non vuota; ognuno con un plugin di `tipo = "sistema"` |
| `[progetto] rinforzo` | lista di id | dove si cerca la versione più potente di una regola, in ordine |
| `[moduli]` | percorso → id | il sistema di una cartella; vince il percorso più lungo; la cartella deve esistere e il sistema essere attivo |
| `[opzioni.<id>]` | chiave → valore | scelte di campagna che la fonte lascia al GM (PF1e: `traccia_pe`, `velocita_tesoro`), lette con `opzione(id, chiave)` |
| `[ambientazioni] predefinito` | nome | il mondo di un file fuori da `[ambientazioni.moduli]`; deve stare nell'elenco |
| `[ambientazioni.elenco]` | nome → `{ nome, skill }` | i mondi; ogni skill deve esistere in `skills/` |
| `[ambientazioni.moduli]` | percorso → nome | il mondo di una cartella |

## 3 · `sistema.toml`

| Campo | Obbligatorio | Significato |
|---|---|---|
| `id` | sì | uguale al nome della cartella |
| `nome` | sì | nome leggibile |
| `tipo` | sì | `"sistema"` (attivabile) o `"famiglia"` (solo da cui ereditare) |
| `licenza` | sì | licenza delle regole, per esempio `"OGL 1.0a"` |
| `fonti` | sì | lista di testi di riferimento; i dettagli in `dati/fonti.toml` |
| `skill` | sì | skill del sistema; devono esistere in `skills/`; si impacchettano se il sistema è attivo o di rinforzo, con quelle della famiglia |
| `capacita` | sì | tabella capacità → modo (§4) |
| `famiglia` | no | id di un plugin di `tipo = "famiglia"`; dove si cercano i `[moduli]` mancanti |
| `riconosci` | no | regex con cui la riga «**Sistema:**» di un modulo nomina il sistema |
| `[moduli]` | no | nome → `"modulo:funzione"` (§7) |

## 4 · I quattro modi di una capacità

```toml
[capacita]
"pe.soglie"        = { dati = ["sistemi/pf1e/dati/pe.toml"], nota = "tre tracce" }
"formule.regole"   = { eredita = "d20", motivo = "stesse formule in 3.5 e PF1e" }
"tesoro.per_livello" = { non_supportato = "il sistema non ha tesoro per livello" }
"lessico.entita"   = { codice = ["scripts/x.py:CLASSI"], lotto = "L3" }
```

| Modo | Campi | Regola del cancello |
|---|---|---|
| `dati` | `dati` (lista di percorsi), `nota` facoltativa | ogni file esiste; `dati(id, nome)` fonde i `.toml` nell'ordine, gli altri formati li legge lo strumento |
| `eredita` | `eredita` (id), `motivo` | il plugin esiste, il motivo c'è, la catena non è circolare |
| `codice` | `codice` (`file:NOME`), `lotto` | il file esiste, `NOME` vi è definito, il lotto che lo migra è scritto; oggi nessun plugin lo usa |
| `non_supportato` | `non_supportato` (motivo) | il motivo c'è; lo strumento rifiuta il modulo |

Una voce ha **un solo** modo. Una capacità che uno strumento chiede e che un
sistema attivo non dichiara è un errore: non c'è eredità implicita.
`capacita(id, nome)` segue l'eredità e restituisce una `Copertura` con `modo`
(`dati`, `codice`, `non_supportato`, `mancante`), `da` (il plugin che la
dichiara davvero), `catena` e `voci`.

## 5 · Il catalogo delle capacità

Una riga per ogni capacità di `sistemi/catalogo.toml`. «Chi la chiede» è il
campo `sistema.capacita` di `scripts/tools.manifest.json` (le parentesi sono
note); le colonne dnd35 e pf1e danno i `dati` di `sistema.toml` o il plugin da
cui la capacità è ereditata. `scripts/tests/test_riferimento_plugin.py` lo
controlla: una PR che cambia una capacità, chi la chiede o i suoi file
aggiorna anche questa tabella.

| Capacità | Cosa contiene | Chi la chiede | dnd35 | pf1e |
|---|---|---|---|---|
| `termini.vietati` | le meccaniche di altri sistemi che in un modulo non hanno posto (oggi le 5e) | validate_modules, validate_standalone | da d20: `termini-vietati.toml` | da d20: `termini-vietati.toml` |
| `lessico.abilita` | i nomi delle abilità del sistema, e quelli di altri sistemi da segnalare | domande_developer, validate_prosa | `abilita.toml` | `abilita.toml`, `lessico_it_pf1.tsv` |
| `lessico.entita` | classi e razze con cui si riconoscono i personaggi nel testo | coerenza_campagna | `entita.toml` | `lessico_it_pf1.tsv` |
| `lessico.italiano` | i nomi ufficiali italiani delle regole e il loro corrispondente SRD/PRD (ADR-0110) | lessico_regole | `lessico_it_35.tsv` | `lessico_it_pf1.tsv` |
| `fonti.regole` | il testo di riferimento in cache su cui si riscontrano le regole (ADR-0103) | errata_srd, lessico_regole, riscontro_srd, verifica_scheda | `fonti.toml` | `fonti.toml` |
| `pe.soglie` | i punti esperienza per passare di livello | update_xp | `pe.toml` | `pe.toml` |
| `tesoro.per_livello` | il tesoro per livello d'incontro o per GS | suggest_loot | `loot_tables.yaml`, `magic_items_srd.yaml` | `tesoro.toml` |
| `incontri.livello` | come si somma la sfida di più creature in un incontro | suggest_encounter | `incontri.toml` | `incontri.toml` |
| `creature.costruzione` | le tabelle per costruire una creatura: tipi, classi, DV, TS, BAB, taglie, armature, array; anche `[tratti_tipo]` (chi non ha Costituzione o Intelligenza) `[pf_bonus_costrutti]` (pf bonus dei costrutti per taglia) e `[gs]` (grado di sfida di chi è fatto di livelli di classe: scarto per classi da PG e da PNG, eccezioni di razza, parole che dichiarano un modello; `[gs.avanzamento]`: dadi vita aggiunti per +1, per tipo, SRD 3.5; `[gs.modelli_gs]`: il conto dei modelli dell'SRD 3.5, aumento per soglie di dadi vita, aumento fisso o grado per dadi vita, e con la chiave `naturale` l'armatura naturale che ogni modello dà, con `caratteristiche` i punteggi che toglie, fissa o alza) e `[movimento]` (velocità a terra delle sette razze dell'SRD e di nove razze senza dadi vita razziali, categoria delle armature, velocità ridotta, movimento veloce di barbaro e monaco; ADR-0126, lotto 7; nel PF1e `movimento.toml` viene dal PRD con `estrai_movimento_pf1e.py`, con `non_rallenta` per il nano e `scudo_toglie = true` per il monaco, R-223) e `[difese]` (resistenza agli incantesimi delle razze con «N + livelli di classe» e del monaco, riduzione del danno del barbaro per livello, immunità che l'SRD dà ai tipi di creatura; ADR-0126, lotto 7; nel PF1e `difese.toml` viene dal PRD con `estrai_difese_pf1e.py`: RI di drow e svirfneblin dall'Advanced Race Guide, Diamond Soul del monaco, RD del barbaro dal 7°, immunità dei tipi dal Bestiary, R-231) e `[linguaggi]` (linguaggi automatici delle sette razze dell'SRD, di nove razze senza dadi vita razziali fra cui hobgoblin, orco, drow e duergar, e Druidico del druido; ADR-0126, lotto 7; nel PF1e `linguaggi.toml` viene dal PRD con `estrai_linguaggi_pf1e.py`: le sette razze del Core, col Silvano dei gnomi, e il Druidico, R-224) e `[oggetti]` (prezzi degli oggetti magici dell'SRD, prezzo base del bonus di potenziamento di armi e armature, capacità speciali di armi, armature e scudi, prezzi delle pergamene, costo in più di adamantio e mithral, prezzo di armi, armature e scudi comuni e della fattura perfetta, valore dell'equipaggiamento di un PNG per livello dalla Tabella 4-23 del DMG 3.5, nomi con cui una scheda scrive un oggetto; ADR-0126, lotto 8; in PF1e `[oggetti.png]`, la Tabella 14-9 del Core Rulebook col totale e le cinque categorie, e `[[codex]]`, i 454 PNG dell'NPC Codex e del Monster Codex con classe, livello e oggetti, ADR-0134) e `[mdl]` (modificatore di livello delle dieci razze che l'SRD presenta senza dadi vita razziali; ADR-0126, lotto 5) e, in PF1e, `[modelli]` (i sette modelli semplici del Bestiary: Avanzato, Gigante, Giovane, Celestiale, Immondo, Entropico, Risoluto, con la fonte per riga, le difese per dadi vita e i passi dei dadi di danno; lotto J del generatore, calcolo in `dmcore/modelli.py`) | conformita_statblocchi, derive_statblocks, genera_attributi, genera_creatura, impronta_creature, suggest_encounter, verifica_scheda | `creature.toml`, `classi_manuali.toml`, `classi_nomi.toml` (248 classi che mancavano per nome, con fonte, pagina e stato riga per riga; 8 confermate da due fonti, 240 da confermare; R-403), `talenti_in_piu.toml`, `gs.toml`, `movimento.toml`, `difese.toml`, `linguaggi.toml`, `oggetti.toml`, `mdl.toml` | `creature.toml`, `classi.toml`, `liste_incantesimi.toml`, `talenti_in_piu.toml`, `gs.toml`, `oggetti.toml`, `prezzi.toml`, `movimento.toml`, `linguaggi.toml`, `mdl.toml`, `difese.toml`, `armi_manuali.toml`, `codex.toml`, `modelli.toml`, `carico.toml` |
| `creature.statistiche_per_gs` | i bersagli numerici per GS (pf, CA, attacco, CD) | derive_statblocks, genera_creatura, validate_bestiario | da pf1e: `pf1e-statistiche-per-gs.yaml` | `pf1e-statistiche-per-gs.yaml` |
| `creature.talenti` | i talenti con i prerequisiti, i talenti bonus delle classi e le capacità che i talenti chiedono; in PF1e anche `[requisiti."<classe di prestigio>"]` (BAB, talenti, gradi, incantesimi, capacità; `altro` = ciò che decide il DM) per 18 classi di prestigio; regola in `dmcore/talenti.py` | genera_creatura, motore_scheda, verifica_scheda, verifica_talenti | `talenti.toml`, `talenti_manuali.toml` (manuali 3.5 fuori SRD, da PCGen), `talenti_nomi.toml` (i nomi che mancavano: solo nome, manuale, pagina e requisiti fatti di numeri e nomi, con fonte e stato riga per riga; i requisiti a parole sono contati, non copiati; R-404–R-406), `talenti_equivalenti.toml` | `talenti.toml`, `talenti_mitici_it.toml` (R-249: 159 nomi italiani dei talenti mitici, da Golarion Insider con `estrai_nomi_mitici_pf1e.py`) |
| `creature.gradi` | i gradi delle abilità: caratteristica chiave, punti per livello di classe e per dado vita di tipo, massimo dei gradi (ADR-0124); nel 3.5 anche le abilità di classe e di dominio, le sinergie e i bonus di razza e di taglia alle abilità delle sette razze dell'SRD e di nove razze senza dadi vita razziali, la penalità di armatura alla prova e il modificatore della velocità a Saltare (ADR-0126, lotto 6); in `effetti_talenti.toml` i talenti che alzano il bonus di un'abilità (ADR-0126, lotto 4) | verifica_scheda | `gradi.toml`, `classi_manuali.toml`, `classi_nomi.toml`, `effetti_talenti.toml` | `gradi.toml`, `classi.toml`, `effetti_talenti.toml` |
| `creature.liste_incantesimi` | le liste di classe e di dominio degli incantesimi per livello: chi può lanciare che cosa (ADR-0124 §10); anche `[scuole]`, la scuola di ogni incantesimo (600 dall'SRD nel 3.5, 1536 dal PRD nel PF1e), da cui il generatore prende la scuola di Incantesimi focalizzati | genera_creatura, motore_scheda, verifica_scheda | `liste_incantesimi.toml` (SRD), `liste_incantesimi_manuali.toml` (manuali 3.5, solo nomi e livelli), `liste_incantesimi_dndtools.toml` (152 incantesimi che PCGen non ha, da dndtools, una sola fonte; R-214), `liste_incantesimi_nomi.toml` (318 incantesimi che mancavano per nome: solo nome, manuale, scuola e livello, con fonte, pagina e stato riga per riga; 143 confermati da due fonti, 175 solo da dnd.arkalseif.info, fonte secondaria da confermare; R-402) | `liste_incantesimi.toml` |
| `bonus.cumulo` | il cumulo dei bonus per tipo e le sorgenti (oggetti, talenti, razze) che una scheda può dichiarare su TS e attacco (ADR-0126) | verifica_scheda (tramite `dmcore.bonus`) | da d20: `bonus.toml` | da d20: `bonus.toml` |
| `creature.armi` | le armi: dado per taglia Media, critico, impugnatura, il dado al cambiare della taglia (ADR-0126, lotto 2) | verifica_scheda | `armi.toml` (SRD) | `armi.toml` dnd35 (72 armi del manuale base uguali all'SRD) più `armi_sorgenti.toml` (`sorgenti_aggiunte`: Addestramento nelle armi, R-215) e `armi_manuali.toml` (198 armi dei libri oltre il Core, nomi inglesi del PRD, R-217) più `armi_nomi_it.toml` (nomi italiani di 80 di quelle armi da Golarion Insider, per firma numerica, `estrai_nomi_armi_pf1e.py`, R-233) più `forza_distanza.toml` (R-250, a mano con la fonte: armi da lancio, balestre e armi da fuoco dei libri, per la Forza nel danno a distanza) |
| `creature.incantatori` | gli incantesimi al giorno e conosciuti per livello di classe, la caratteristica che li governa (ADR-0126, lotto 3) | verifica_scheda | `incantatori.toml` (SRD) | `incantatori.toml` (PRD) |
| `creature.prestigio` | i requisiti delle classi di prestigio: BAB, gradi, talenti, razza, allineamento, livello d'incantesimo, divinità, lingua e regione; solo nomi e numeri (ADR-0126, lotto 3-bis; R-401) | verifica_scheda | `prestigio.toml` (SRD e manuali, da PCGen) | `prestigio.toml` (PRD, 10 classi del Core) |
| `creature.base` | le creature base: taglia, tipo, dadi vita razziali, armatura naturale, caratteristiche, velocità a terra (`vel`: 3.5 e PF1e; in PF1e vale quella senza armatura quando la riga la dà, R-223), attacchi naturali col dado, modificatore di livello, `avanza = "classe"` per chi avanza per classe (SRD 3.5, 52 creature; ADR-0134); per i draghi veri il dado per taglia e, per colore ed età, taglia, dadi vita, armatura naturale, caratteristiche e grado di sfida (ADR-0126, lotto 5) | riscontro_libro, verifica_scheda | `creature_base.toml` (SRD, 409 creature, draghi per taglia e 120 draghi per colore ed età) e `creature_base_dndtools.toml` (dndtools e realmshelps, 9 creature che l'SRD del repo non ha, da verificare con una seconda fonte; R-218, R-322) e `creature_base_epiche.toml` (SRD 3.5 epico, 58 creature; le 7 intestazioni di modello o di regole escluse col motivo e i numeri incerti stanno nel file; dei draghi force e prismatici solo i due esempi; R-400) | `creature_base.toml` (PRD, Bestiary 1-4, 1138 creature, 1068 con `vel`) |
| `creature.png_livelli` | i PNG tipo con livelli di classe e le creature con razza superiore: taglia, profilo, classi con livello, punti ferita, CA, attacco base, tiri salvezza, caratteristiche, grado di sfida (R-292, lotto 17) | regola_consulta | non supportato | `png_livelli.toml` (PRD, 655 voci, 575 con classi) |
| `creature.incantesimi` | le liste di incantesimi per classe; nel PF1e anche `[scuole]`, la scuola dal PRD degli incantesimi dell'APG | genera_creatura | `incantesimi.toml` | `incantesimi.toml` del 3.5 e del PF1e |
| `creature.regole_di_tipo` | le regole di tipo che cambiano i conti (es. il non morto PF1e usa il Carisma) | conformita_statblocchi, verifica_scheda | `creature.toml` | `creature.toml` |
| `creature.conformita` | i conti che il controllo delle schede sa fare nel sistema, e come si arrotondano i pf | conformita_statblocchi, verifica_scheda | `conformita.toml` | `conformita.toml`, `conformita_prd.toml` |
| `creature.invocazioni` | i dadi di eldritch blast, la riduzione del danno e le invocazioni conosciute del Warlock, le manovre e le stanze dello Swordsage (ADR-0126, lotto 9; non SRD OGL, due fonti per dato) | verifica_scheda | `invocazioni.toml` (da dndtools e realmshelps, scritto da `estrai_invocazioni.py`) | non supportato |
| `creature.psionici` | i punti potere al giorno, i poteri conosciuti e il livello massimo delle classi psioniche, più i punti potere in più per la caratteristica chiave (ADR-0126, lotto 9) | verifica_scheda | `psionici.toml` (SRD psionico, scritto da `estrai_psionici.py`) | non supportato |
| `regole.condizioni` | le condizioni (accecato, spaventato, in lotta…) come numeri che cambiano un tiro: attacco, CA, TS, prove, caratteristiche, velocità, azioni; solo nome e numeri, senza descrizioni (R-292, lotto 1). Per PF2e il file ha due liste, 42 attuali e 1 legacy, più un conto delle condizioni d'avventura (`avventura_per_fonte`, 14) senza i nomi, che sono Product Identity; l'intestazione del lettore le separa (R-320) | regola_consulta | `condizioni.toml` | `condizioni.toml` |
| `regole.modelli` | i modelli (templates) di creatura come numeri: GS, armatura naturale, caratteristiche, difese; solo nome e numeri (R-292, lotto 2) | — (la legge `dmcore.modelli_35`, nessuno strumento la dichiara nel manifest) | `modelli.toml` | `modelli.toml` |
| `regole.trappole` | le trappole come nomi e numeri: CR, tipo, innesco, ripristino, attacco, CD del tiro salvezza, CD di Cercare e Disattivare, prezzo (R-292, lotto 3); `pf2e` ha i pericoli di regola (111, più 53 legacy) e il conto dei 627 d'avventura per fonte, senza nomi (R-320, lotto 3) | regola_consulta | `trappole.toml` | `trappole.toml` |
| `regole.veleni_malattie` | veleni, malattie e maledizioni come nomi e numeri: via di contagio, CD e tiro salvezza, insorgenza, frequenza, danni come dadi, cura, prezzo (R-292, lotto 4); `dnd5e` ha i 14 veleni dell'SRD 5.2.1 con CD, tiro salvezza, danni e durata (R-320, lotto 2); `pf2e` ha malattie (22 di regola, 14 legacy, 9 d'avventura per fonte) e maledizioni (54, 29, 17), i veleni di PF2e essendo oggetti e non voci di questa capacità (R-320, lotto 3) | regola_consulta | `veleni_malattie.toml` | `veleni_malattie.toml` |
| `regole.ambienti` | ambienti e pericoli come nomi e numeri: muri, porte, terreni, vento, tempo, freddo, caldo, cadute, annegamento, frane, incendi, muffe; solo nome e numeri (R-292, lotto 6) | regola_consulta, verifica_scheda | `ambienti.toml` | `ambienti.toml` |
| `regole.archetipi` | gli archetipi di classe come nomi e numeri: classe, libro, capacità con livello e nomi di ciò che sostituiscono o modificano (R-292, lotto 7) | regola_consulta | non supportato | `archetipi.toml` |
| `regole.tratti` | i tratti (traits) del personaggio come nomi e numeri: categoria, libro e bonus dichiarato (R-292, lotto 7) | regola_consulta | non supportato | `tratti.toml` |
| `regole.domini` | domini e sottodomini del chierico e del druido come nomi e numeri: dominio associato, poteri con livello, incantesimi per livello (R-292, lotti 7 e 16) | regola_consulta | `domini.toml` | `domini.toml` |
| `regole.epico` | il livello epico del 3.5 come nomi e numeri: incantesimi epici con CD di Spellcraft, costo di sviluppo, semi e fattori; semi; classi epiche con dado vita, talenti bonus e tabelle dal 21 al 30 (R-292, lotto 8); gli oggetti magici epici (LI, prezzi, costi di creazione, bonus) con le tabelle dei prezzi base, e le 21 progressioni di prestigio epiche; `discorde` segna dove la fonte si contraddice (R-398) | regola_consulta | `epico.toml` | non supportato |
| `regole.mitico` | il mitico di PF1e come nomi e numeri: versioni mitiche degli incantesimi con moltiplicatori di tier e usi di potere mitico (R-292, lotto 8); capacità dei cammini, universali e di base con cammino e tier; oggetti mitici con categoria, livello d'incantatore, prezzo e costo (R-407) | regola_consulta | non supportato | `incantesimi_mitici.toml`, `mitico_cammini.toml` |
| `regole.varianti_classe` | le varianti di classe di Unearthed Arcana come opzioni spente, nomi e numeri: classe, pagina, privilegi sostituiti e concessi col livello (R-408) | regola_consulta | `varianti_ua.toml` | non supportato |
| `regole.tabelle_gioco` | le tabelle di combattimento, magia ed esplorazione come nomi e numeri: azioni, modificatori di taglia, di attacco e di CA, velocità tattica, carico, movimento, luce, durezza degli oggetti, prove di concentrazione (R-292, lotto 9); nel 3.5 anche le regole in prosa: 13 attacchi speciali, portate, etichette di durata e di bersaglio (lotto 20); nel PF1e 12 attacchi speciali del PRD, le portate, durate, bersagli e tempi di lancio (R-325) | regola_consulta | `regole_gioco.toml`, `regole_prosa.toml` | `regole_gioco.toml`, `regole_prosa.toml` |
| `regole.abilita_usi` | le abilità come nomi e numeri: caratteristica chiave, solo addestrate, penalità di armatura, e le tabelle di CD e modificatori per ogni uso (R-292, lotto 10); `dnd5e` ha le 18 abilità dell'SRD 5.2.1 e `pf2e` le 17 di Player Core, 17 legacy e il conto delle 16 d'avventura, con la sola caratteristica chiave (R-320, lotto 4) | regola_consulta | `abilita_usi.toml` | `abilita_usi.toml` |
| `statblocco.campi` | i campi meccanici del blocco statistiche | build_monster_catalog, conformita_statblocchi, extract_statblocks, genera_creatura, validate_bestiario, verifica_scheda | da d20: `statblocco.toml` | da d20: `statblocco.toml` |
| `statblocco.taglie` | spazio e portata per taglia (tabella SRD, ADR-0128) | — (la legge `dmcore.statblock`, nessuno strumento la dichiara nel manifest) | da d20: `taglie.toml` | da d20: `taglie.toml` |
| `formule.regole` | le formule del sistema scritte come nel manuale, valutate da `dmcore.formule` | genera_creatura, verifica_scheda (le usa anche il nucleo) | da d20: `formule.toml` | da d20: `formule.toml` |
| `stampa.etichette` | le sigle meccaniche stampate nel riquadro della creatura | build_booklet_html, export_booklet_typst | da d20: `stampa.toml` | da d20: `stampa.toml` |

Per rifare la tabella: `python3 scripts/dm.py sistemi --json`.

`sistemi/dnd35/dati/libro_rhod.toml` non è una capacità del catalogo: è un
registro che solo `verifica_scheda` legge, di passaggio. Dice, per 20 schede
RHoD, il blocco del libro da cui derivano, la pagina stampata, la ricetta e
l'esito del confronto per campo (`torna`, `potenziato`, `scarto`). Il libro non
è nel repo e nel file non c'è nessun suo numero. Lo scrive
`scripts/riscontro_libro.py --scrivi` da chi ha il PDF; chiude solo le voci
sulla velocità (ADR-0182).

Il formato interno di ogni file di dati è quello dei file esistenti, con la
fonte in testa (`fonte = "…"`). **Non c'è ancora uno schema per capacità**:
ADR-0112 §3 lo prevede (JSON Schema accanto ai dati, fastjsonschema nella
skill), ma su main il cancello controlla la struttura del plugin, non i
campi dentro i file di dati. Un campo scritto male si scopre dallo strumento
che lo legge o dai suoi test.

## 6 · Le formule

Capacità `formule.regole`, oggi in `sistemi/d20/dati/formule.toml`:

```toml
[formule.ts_buono]
espressione = "2 + dv // 2"
ingressi = ["dv"]
fonte = "SRD 3.5, «Creature Improvement by Type»"
```

| Regola | Valore |
|---|---|
| Nodi ammessi | espressione, costante, nome, operazione binaria e unaria, confronto, `if … else`, chiamata |
| Operatori | `+ - * // %`, segno, `> >= < <= == !=` |
| Funzioni | solo `max` e `min`, senza argomenti con nome |
| Costanti | solo intere |
| Nomi | solo quelli in `ingressi` |
| Risultato | intero, altrimenti errore |
| Uso | `formula("ts_buono", "pf1e")(dv=6)` → 5 (pf1e eredita da d20) |

Attributi, indici, potenze, stringhe e assegnazioni sono rifiutati. Il
cancello (`formule.problemi()`, dentro `sistemi.py --check`) controlla ogni
formula di ogni plugin senza valutarla; `test_formule.py` confronta le sei
formule con le funzioni Python che hanno sostituito, su tutto il dominio, e
ricontrolla lo sha256 di simpleeval.

## 7 · I moduli di codice

```toml
[moduli]
somma_px = "incontri:somma_px"     # sistemi/pf1e/codice/incontri.py, funzione somma_px
```

| Regola | Valore |
|---|---|
| Riferimento | `"modulo:funzione"`, nomi `[a-z_][a-z0-9_]*`, la funzione non comincia con `__` |
| Dove | solo `sistemi/<id>/codice/<modulo>.py`; `..`, percorsi assoluti, moduli della libreria standard e symlink verso fuori sono rifiutati prima di eseguire |
| Nome del modulo caricato | `rs_plugin.<id>.<modulo>`: due plugin con lo stesso file non si scambiano il codice |
| Ricerca | `modulo(id, nome)` cerca in `[moduli]` del plugin, poi della sua famiglia |
| Cosa deve essere | una funzione definita in quel file (non importata) |
| Sicurezza | il file viene **eseguito**: è codice Python rivisto in PR come il nucleo, non una sandbox |

Contratto delle funzioni di oggi, per `incontri.livello`: il campo `metodo`
del file di dati nomina la funzione; `suggest_encounter` la chiama con il
dizionario dei dati della capacità e riceve un combinatore
`lista di GS → EL`. Esempi: `potenze` in `sistemi/d20/codice/incontri.py`,
`somma_px` in `sistemi/pf1e/codice/incontri.py`, `piu_forte` nel plugin
finto `scripts/tests/dati/prova-d20-due/`.

## 8 · L'interfaccia di `dmcore.sistemi`

| Funzione | Restituisce |
|---|---|
| `sistema_di(percorso)` | l'id del sistema del file (§2, `[moduli]`) |
| `ambientazione_di(percorso)` | il mondo del file |
| `attivi()`, `predefinito()`, `progetto()` | la configurazione |
| `plugin(id)` | il descrittore letto, o errore se l'id non esiste |
| `capacita(id, nome)` | la `Copertura` dopo l'eredità |
| `dati(id, nome)` | i dati TOML fusi; errore se il modo non è `dati` |
| `regole(id)`, `regole_di(percorso)` | il contesto esplicito, con `.dati(nome)` e `.capacita(nome)` |
| `regole_diverse(id, strumento, scritto_per="dnd35")` | le capacità di uno strumento che `id` legge da dati diversi; vuoto = lo strumento può lavorare |
| `modulo(id, nome)`, `moduli(id)` | una funzione registrata; i nomi visibili |
| `opzione(id, chiave, default)` | una scelta di `[opzioni.<id>]` |
| `sistema_dichiarato(testo)` | il sistema che la riga «**Sistema:**» di un testo nomina |
| `skill_da_installare()`, `skill_escluse()` | le skill da impacchettare e da saltare |
| `problemi(root, strumenti)` | i difetti della configurazione; vuoto = verde |

Errori: `ErroreSistemi` (configurazione o plugin illeggibile) e
`dmcore.formule.ErroreFormula`. Tutto è in cache per radice del repo: stesso
albero, stesso risultato, nessuna rete, nessuna scrittura.

## 9 · Cancelli e prove

| Controllo | Comando | In CI |
|---|---|---|
| Struttura, eredità, file, formule, moduli, riga «Sistema» | `python3 scripts/dm.py sistemi --check` | bloccante |
| Le formule danno i numeri di prima | `scripts/tests/test_formule.py` | suite |
| Un plugin d20 finto entra senza toccare il nucleo | `scripts/tests/test_prova_del_nove_2.py`, `test_sistemi_prova_del_nove.py` | suite |
| Un plugin non d20 finto: chi lo lavora e chi lo rifiuta | `scripts/tests/test_prova_non_d20.py` | suite |
| `verifica_scheda` dichiara nel manifest ogni capacità che legge | `scripts/tests/test_capacita_verifica_scheda.py` | suite |
| Il §5 di questo file dice quello che dicono catalogo, manifest e plugin | `scripts/tests/test_riferimento_plugin.py` | suite |
| Le schede PF1e tornano con le regole PF1e | `python3 scripts/conformita_statblocchi.py --cancello-moduli` (`--severo` blocca anche i conti `in_prova`) | bloccante sui conti fatti (ADR-0119) |
| Nessun numero di combattimento che la regola non ricostruisce | `python3 scripts/conformita_statblocchi.py --cancello-numeri` | bloccante, a cricchetto su `docs/audit/numeri-baseline.json` (ADR-0118) |
| I nomi dei talenti sono quelli ufficiali | `python3 scripts/lessico_regole.py controlla --tutto --volumi --check --massimo-sconosciuti 0` | bloccante (ADR-0110) |
| *ad* ed *ed* solo davanti alla stessa vocale | `python3 scripts/validate_lingua.py` | bloccante (ADR-0120) |
| Le tabelle dei plugin contro SRD e PRD | `plans/esperimenti/plugin-regole-2026-11-09/misura_plugin_regole.py --check` | bloccante dal 2026-12-23 (stable), saltato se manca la rete: esce 1 sotto il 100% e senza fonti in cache (ADR-0121, ADR-0152) |
| Le parti che la misura precedente non guarda: tesoro, PE, talenti dei PNG, nomi italiani | `plans/esperimenti/regole-complete-2026-11-10/misura_regole_complete.py` | no, in prova (ADR-0121) |

## 10 · Limiti noti

- Nessuno schema per i file di dati (§5).
- L'ambito è la famiglia d20; un sistema non d20 è solo una prova nei test.
- Il codice dei plugin è eseguito, non isolato (§7).
- La capacità `codice` esiste nel catalogo ma nessun plugin la usa più dopo
  L8; resta per un sistema nuovo da migrare a lotti.
