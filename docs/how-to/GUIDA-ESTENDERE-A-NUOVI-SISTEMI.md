# Guida: estendere il motore a un nuovo sistema (D&D 5.x, Pathfinder 2e)

> Forma: **guida pratica** (Diátaxis). Parte dal punto in cui
> [la guida ai sistemi](GUIDA-SISTEMI-DI-GIOCO.md) si ferma. Il formato del
> plugin è nel [riferimento dei plugin](../reference/RIFERIMENTO-PLUGIN-DI-SISTEMA.md),
> i dati già presenti per 3.5 e PF1e nel [riferimento dei dati delle regole](../reference/RIFERIMENTO-DATI-DELLE-REGOLE.md).
> Le scelte di metodo: ADR-0111, ADR-0112, ADR-0121, ADR-0126.

## 1 · Il limite di partenza

Il catalogo ha 40 capacità e il motore è agnostico solo dentro la **famiglia d20**: BAB, gradi di abilità, tiri salvezza a tre voci, CA e GS sono ipotesi che 3.5 e PF1e condividono. Un sistema non d20 oggi vive solo come prova nei test (`scripts/tests/test_prova_non_d20.py`). D&D 5.x e Pathfinder 2e escono da quella famiglia in punti precisi, elencati sotto: prima di scrivere dati si decide quali capacità restano valide e quali richiedono codice nuovo.

## 2 · Licenze: cosa si può leggere

Verificate il 21/12/2026 con ricerca web; da riverificare alla fonte prima di usarle (ADR-0121).

| Sistema | Testo | Licenza | Attenzione |
|---|---|---|---|
| D&D 5e (2014) | SRD 5.1 | CC-BY-4.0 | attribuzione obbligatoria |
| D&D 5e (2024) | SRD 5.2.1 | CC-BY-4.0 | esclude il contenuto non incluso nell'SRD |
| Pathfinder 2e prima del Remaster | Pathfinder Reference | meccaniche sotto OGL 1.0a | i nomi di prodotto non sono aperti |
| Pathfinder 2e Remaster | regole Paizo | licenza ORC | la fonte da leggere (Archives of Nethys) non è stata verificata: andare alla licenza ufficiale |

Per l'uscita dal repo vale il gate di `rumblingstone-edizione`.

## 3 · Dove i due sistemi differiscono dal d20 di oggi

**D&D 5.x**
- Niente BAB né gradi: bonus di competenza per livello, competenza in abilità e tiri salvezza.
- Vantaggio e svantaggio al posto dei modificatori che si sommano.
- Incantesimi con slot e concentrazione; niente tabelle di incantatore per livello di classe come in 3.5.
- GS (CR) esiste, ma l'incontro si misura con il budget di PE per livello.

**Pathfinder 2e**
- Rango di competenza (addestrato, esperto, maestro, leggendario) più il livello: sostituisce gradi e BAB.
- Quattro gradi di successo (critico, successo, fallimento, fallimento critico).
- Tre azioni e una reazione per round.
- Incontri a budget di minacce, non a GS.

## 4 · Mappa delle capacità

Per ogni capacità del catalogo si sceglie un modo: `dati`, `codice`, `eredita` o `non_supportato`.

| Gruppo | In 5.x e PF2e |
|---|---|
| Dati puri (`regole.condizioni`, `trappole`, `veleni_malattie`, `ambienti`, `tabelle_gioco`, `abilita_usi`, `domini`) | dati nuovi con lo stesso schema; nessun codice |
| `regole.archetipi`, `tratti`, `mitico`, `epico` | `non_supportato` con motivo, finché il sistema non ha il concetto (PF2e ha archetipi e talenti di classe: dati nuovi) |
| Creature e statblock (`statblocco.*`, `gs`, `incontri`) | `codice`: il calcolo dei punti ferita, della CA e del budget cambia |
| Progressione (`classi`, `bab`, `tiri_salvezza`, `gradi`) | `codice`: competenza e rango non sono una tabella BAB |
| Incantesimi | dati nuovi; `codice` per slot e concentrazione |
| Verifica delle schede, cancelli | `codice` per le formule; i dati passano dai cancelli di ADR-0121 |

Nel dubbio una capacità resta `non_supportato`: un lettore che risponde «questo sistema non lo ha» costa meno di un numero sbagliato.

## 5 · Procedura

1. **Misura prima.** Conta sulla fonte che cosa esiste (manuali, voci, tabelle) e tieni il conto: sarà il riscontro per conto.
2. **Cartella del sistema.** `sistemi/<id>/sistema.toml` con la famiglia e le 40 capacità, ciascuna con il suo modo. Riparti da `sistemi/pf1e/sistema.toml`.
3. **Un estrattore per capacità** in `plans/esperimenti/r292-<tema>/` (o il nodo nuovo): legge la fonte da una cache indicata da una variabile d'ambiente, scrive solo nomi e numeri con la marca della fonte, ha `--scrivi` e `--check`.
4. **Un test per estrattore** con il riscontro per conto; senza cache il test si salta, con cache fallisce se il conto cambia.
5. **Capacità nuove** (non nel catalogo): sei punti da toccare insieme: `sistemi/catalogo.toml`, il `sistema.toml` di ogni sistema, quello di prova in `scripts/tests/dati/prova-d20/sistema.toml`, la riga a cinque colonne nel §5 del riferimento dei plugin, e, se PF1e la dichiara `non_supportato`, il set `dichiarate` di `scripts/tests/test_sistemi_pf1e.py`.
6. **Attivare** il sistema e far girare `python3 scripts/dm.py sistemi --check`.
7. **Misura di usabilità.** `python3 plans/esperimenti/r292-audit-usabilita/audit_usabilita.py` dice quali capacità hanno dati e nessun lettore. Il rapporto su disco copre `dnd35` e `pf1e`; per il sistema nuovo lancia lo stesso script con `--sistemi=dnd35,pf1e,<id>` e legge la tabella a video: una colonna per sistema, senza toccare il rapporto.
8. **Documenti.** Un ADR breve (contesto, decisione, conseguenze), la card del sistema, la riga in `plans/CHANGELOG.md` e la voce di memoria storica.

## 6 · Prova svolta: sistemi minimi per 5e e PF2e

Il 21/12/2026 la guida è stata seguita da capo per costruire `sistemi/dnd5e` e `sistemi/pf2e` con una sola capacità con dati, `regole.condizioni` (solo i nomi: 15 per la 5e dall'SRD 5.1, 42 per PF2e dall'indice di Archives of Nethys, categoria `condition`: la prima prova ne contava 57 leggendo i link della pagina, 15 dei quali erano rimandi nel testo come «clumsy 1», e l'indice dà 98 voci perché tiene 42 di Core Rulebook, 42 di Player Core e 14 d'avventura). Il file di PF2e ha due liste (42 attuali, 1 legacy) e un conto, `avventura_per_fonte` (14 per Kingmaker): i nomi d'avventura sono Product Identity e non entrano nel repo, che è pubblico. `dm.py regola condizioni --sistema pf2e` lo dice nell'intestazione: «44 voci in condizioni 42, legacy 1, avventura_per_fonte 1». Le altre 39 dichiarate `non_supportato`. L'estrattore sta in `plans/esperimenti/r298-prova-guida/`. `dm.py sistemi --check` ha chiuso con zero problemi; i sistemi restano spenti.

Dove la guida non bastava, e ora lo dice:

- L'intestazione del `sistema.toml` ha nove campi obbligatori (`id`, `nome`, `tipo`, `famiglia`, `licenza`, `fonti`, `riconosci`, `skill`, più `[capacita]`): si copiano da `sistemi/pf1e/sistema.toml`.
- Un `non_supportato` vuole un motivo scritto, e il cancello controlla che ogni file di dati dichiarato esista: il suo errore dice quale manca.
- Per accendere il sistema si va alla guida dei sistemi, §4: la prova non lo ha acceso.
- Resta non provato che `famiglia = "d20"` sia giusta per 5e e PF2e: nessun cancello lo misura, e le loro regole (vantaggio, gradi di successo) non stanno nelle formule d20.

Il lotto 2 di R-320 aggiunge a `dnd5e` la seconda capacità con dati, `regole.veleni_malattie`: i 14 veleni dell'SRD 5.2.1 (l'API dell'SRD 5.1 non ne ha), solo nomi e numeri. Ogni veleno ha via, prezzo, CD e tiro salvezza; dove il testo li dà, anche i danni come dadi, se la riuscita li dimezza (`meta_danni_se_riesce`), i danni dei tiri falliti successivi (`danni_successivi`, per Burnt Othur Fumes e per Pale Tincture, che li ripete ogni 24 ore: `ogni_ore`; le clausole non numeriche, come l'incoscienza di Spider's Sting, restano fuori dai dati) e la durata dello stato avvelenato (`durata`, `unita_durata`). L'estrattore, in `plans/esperimenti/r320-5x-veleni/`, si ferma con un errore chiaro se l'API cambia forma, e con `RS_5X_CACHE` dichiarata non va mai in rete. L'SRD 5.2.1 è sotto CC-BY-4.0 e chiede una frase di attribuzione: sta in `LICENSES.md`, e chi fa uscire questi dati dal repo la porta con sé. Le abilità di 5.x restano fuori finché non ci sono i nomi italiani del lessico (ADR-0110), perché `lessico.abilita` è quel lessico e non un elenco inglese.

Il lotto 3 di R-320 porta a `pf2e` i pericoli, le malattie e le maledizioni (`regole.trappole` e `regole.veleni_malattie`), letti dall'indice di Archives of Nethys con `plans/esperimenti/r320-pf2e-pericoli/estrai_pericoli_pf2e.py`. I manuali di regole vanno in `regola` e `legacy` (a parità di nome vale l'uscita più recente), le avventure solo come conto per fonte perché i loro nomi sono Product Identity; i veleni di PF2e sono oggetti e restano fuori. Come per le condizioni, l'estrattore rifiuta un indice senza Core Rulebook, GM Core o Gamemastery Guide.

Il lotto 4 di R-320 porta a `dnd5e` e a `pf2e` le abilità come `regole.abilita_usi` (nome e caratteristica chiave), con `plans/esperimenti/r320-abilita-5x-pf2e/estrai_abilita_5x_pf2e.py`: 18 abilità dall'API 2024 per 5e (nessuna usa Costituzione), 17 di Player Core, 17 legacy di Core Rulebook e il conto delle 16 d'avventura per PF2e, senza nomi. Non sono `lessico.abilita`: in 3.5 e in PF1e quella capacità è il lessico italiano dei termini ufficiali (ADR-0110), letto da `validate_prosa` e `domande_developer`, e un elenco inglese lo falserebbe. Né 5e né PF2e danno nei dati «solo addestrate» o «penalità di armatura» per abilità, quindi mancano. Le trappole di 5e non hanno fonte: l'API 2024 non ha un endpoint delle trappole.

I limiti noti dei dati di 5.x e PF2e (R-321): la licenza di Archives of Nethys sta in `LICENSES.md` e il gate d'uscita di `rumblingstone-edizione` va passato prima che qualcosa esca dal repo; le trappole di 5e non hanno dati perché l'API 2024 non ha un endpoint delle trappole; la penalità di armatura delle abilità di PF2e non è nell'indice e non è nei dati.

## 7 · Errori già visti

- Un numero «dell'SRD» scritto a memoria: con i mirror una prova ha trovato nove discrepanze vere.
- Liste per nome su siti statici che ignorano `?page=N`: restituiscono sempre la prima pagina; si misura a livello di manuale.
- Righe di sezione dentro le tabelle HTML lette come dati: servono una colonna «Gruppo» e il rilevamento del titolo.
- Un test che confronta il file dell'audit riga per riga blocca le PR altrui: si confrontano soglie.
