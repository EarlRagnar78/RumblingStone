# ADR-0152 — La milestone pronta si misura su main, e il segnale arriva alla routine del lunedì

**Stato**: accettata (2026-11-27, card di Jfs: «Workflow, issue e routine del lunedì»)
**Data**: 2026-11-27
**Decisione-fonte**: la domanda di Jfs del 2026-11-27 nel thread del progetto: l'agente `piattaforma` scatta da solo quando una milestone è raggiunta? Il modo in cui il segnale arriva a un thread è su una card a Jfs (routine del lunedì, controllo giornaliero, solo hook); Jfs ha scelto la consigliata, la routine del lunedì, sulla card del 2026-11-27.
**Rapporti**: applica [ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md) (lo strumento nuovo entra in testing e sale con i suoi criteri) e [ADR-0100](ADR-0100-il-rilascio-e-una-pr.md) (il rilascio resta una PR, e il tag lo crea solo `release.yml`); segue il modello del workflow del lunedì di [ADR-0149](ADR-0149-il-giocato-arriva-sul-ramo-di-gruppo-con-un-agente-e-una-misura.md); riguarda l'agente `piattaforma` di [ADR-0146](ADR-0146-le-skill-di-prosa-si-caricano-per-vincolo.md).

> Il numero 0152 non è in `plans/adr-prenotati.json`, che si scrive solo su
> main: 0150 è della #519 e 0151 del thread del custode della memoria, nessuno
> dei due ancora su main. La PR lo dichiara.

## Contesto

Le milestone della roadmap esistono solo su GitHub: cinque, da v1.1.0 a
v1.5.0, tutte aperte il 27/11. I loro criteri d'uscita stanno in prosa nella
descrizione di ognuna e in uno specchio della roadmap fuori dal repo.
L'audit del 27/11 ha trovato che:

- nessuno script valuta quei criteri: per sapere se una milestone è finita
  bisogna rileggerle tutte;
- l'agente `piattaforma` (`.claude/agents/piattaforma.md`) parte solo se il
  messaggio contiene parole come «rilascio» o «roadmap»
  (`PAROLE_AGENTE` in `scripts/instradamento_agenti.py`), cioè quando qualcuno
  ci pensa già;
- l'assegnazione a mano delle PR alle milestone si è fermata: le dieci PR
  unite dal 25/11 (#516-#526) non ne hanno nessuna.

La risposta alla domanda di Jfs era quindi no: niente fa partire l'agente
quando una milestone è pronta, perché niente sa che lo è.

## Alternative considerate

| Opzione | Scartata perché |
|---|---|
| Un hook di Claude Code che controlla le milestone a ogni prompt | gli hook girano solo dentro una sessione: non vedono un merge fatto fuori sessione né un criterio che diventa vero senza merge (una conferma del DM, un tag), e non possono aprire un altro thread |
| Un job in `ci.yml` | `ci.yml` non ha un trigger `schedule`, e aggiungerlo farebbe girare di lunedì tutti i suoi job (lo stesso motivo di ADR-0149) |
| Leggere i criteri dalla descrizione delle milestone su GitHub | è prosa: una macchina non sa dire se «la documentazione è completa»; e in CI il token non sempre legge le milestone |
| Riprendere l'assegnazione a mano delle PR alle milestone | è la regola che si è fermata da sola il 25/11; e una PR assegnata non dice se il criterio è vero |
| Aprire una issue già da oggi | il rilevatore è nuovo; un falso «pronta» manderebbe l'agente a preparare un rilascio che non c'è. ADR-0099 vuole prima il canale testing |

## Decisione

1. **Il registro.** `plans/milestone.json` tiene le cinque milestone (numero
   su GitHub, versione, titolo) con i criteri d'uscita in forma che una
   macchina legge. Tre tipi di criterio:
   - `comando`, vero se esce 0 (dalla radice del repo, con `shlex`, senza
     shell);
   - `file`, una o più regex che devono comparire in ogni file o mancare in
     tutti;
   - `dm`, vero solo se `confermato` porta data e luogo in cui Jfs l'ha
     detto; un `misura_mancante` accanto dice quale comando lo sostituirebbe.

   I criteri della «Definizione di fatto» (regola di Jfs del 2026-11-09) sono
   marcati `comune` e ripetuti per ogni versione. Le milestone restano su
   GitHub: chi cambia la descrizione di una cambia anche il registro.
2. **Il rilevatore.** `scripts/milestone_pronte.py` valuta il registro senza
   scrivere niente. Una milestone è **pronta** se tutti i criteri sono veri
   tranne `fatto-changelog`, `fatto-versione` e `fatto-tag`, che sono il
   rilascio stesso; **rilasciata** se sono veri anche quelli; altrimenti
   **non pronta**, con gli id dei criteri falsi. Esce 2 se il registro è
   rotto (JSON, file citati, regex, id doppi, comando che non esiste), 0
   altrimenti. `--pronte` stampa le versioni pronte, una per riga;
   `--check --solo-integrita` controlla il registro senza lanciare i comandi;
   `--github` confronta numeri e titoli con le milestone di GitHub.
3. **Il workflow.** `.github/workflows/milestone.yml` gira a ogni push su main
   e ogni lunedì alle 06:35 UTC, dopo `sincronia-giocato.yml`. Non gira sulle
   PR e non le blocca. In testing scrive il riepilogo e, per ogni versione
   pronta, la riga «Aprirebbe la issue: milestone vX.Y.Z pronta»; non apre
   issue.
4. **Il segnale arriva alla routine del lunedì** (la consigliata della card).
   L'attività pianificata «Audit settimanale PR e decisioni», lunedì alle
   08:47 ora di Roma, lancia `python3 scripts/milestone_pronte.py --pronte` e,
   per ogni versione pronta, chiede al coordinatore un thread con la catena
   `piattaforma`, poi `sviluppatore`, poi `autore-documenti`.
5. **La promozione a stable.** Il rilevatore sale dopo 14 giorni e 10 run su
   main senza falsi allarmi, con i criteri proposti da `piattaforma`:
   determinismo (due run sullo stesso commit danno lo stesso esito),
   idempotenza (il run non cambia niente nel repo), mutazione (un criterio
   falsificato di proposito si vede) e durata sotto i 2 minuti. Da stable il
   workflow apre anche una issue per versione, con un'etichetta e la versione
   nel titolo, senza doppioni, e prende il permesso `issues: write`.

## Le conseguenze

- Il 27/11 nessuna milestone è pronta. La più vicina è v1.1.0, ferma su tre
  criteri:
  - `readme-adr`: il README dice 123 ADR, sul disco ce ne sono 145 (template
    escluso);
  - `fatto-guide`: la conferma del DM che le guide coprono l'area;
  - `fatto-adr-stato`: ADR-0119, 0120 e 0121 sono ancora «proposta»; i
    controlli dei primi due sono stable dal 25/11 (D8 di
    `PIANO-PIATTAFORMA-DI-SVILUPPO`), la misura del terzo è ancora una prova
    in `plans/esperimenti/`.
- `milestone_pronte.py` impiega 2,6 s sull'albero del 27/11;
  `--check --solo-integrita` 0,06 s. I 26 test nuovi portano i test raccolti
  da 3.579 a 3.605.
- Il prompt della routine del lunedì non sta nel repo: lo cambia il
  coordinatore dopo il sì di Jfs alla card. Finché non lo cambia, il segnale
  si legge solo nel riepilogo del workflow.

**Quello che si paga.**

- **Quali ADR stanno in quale milestone l'ha dedotto `piattaforma`** dalle PR
  assegnate fino al 25/11, non da una lista di Jfs. Un ADR assente dal
  registro non entra in `fatto-adr-stato` e nessuno se ne accorge.
- **Le regex sui passi di `ci.yml` dipendono dal nome del passo.** Il
  criterio `fatto-canali` di v1.3.0 cerca «Standard del volume — non
  bloccante» e vuole che manchi: se il passo cambia nome e resta non
  bloccante, il criterio diventa vero a torto.
- **`comando` gira con `shlex` e senza shell**: niente pipe né `&&`. Un
  criterio che li chiede diventa uno script a parte.
- **I criteri `dm` con `misura_mancante` sono misure da costruire**, e finché
  mancano bloccano la milestone in attesa di una conferma scritta nel
  registro: il controllo del numero di ADR del README in `validate_docs`, il
  test di
  `render_map_svg` senza `--strict`, il campo «del tavolo» nelle decisioni.
  Il criterio «documentazione completa» potrà usare
  `python3 scripts/documentazione_allineata.py --debito --json` del thread
  «Garantire che la documentazione si aggiorni da sola» (ADR-0153) quando
  sarà su main.
- **Il registro e GitHub possono divergere.** `--github` confronta solo
  numeri e titoli; chi cambia i criteri nella descrizione di una milestone e
  non nel registro non lo vede nessuno.
- **Il segnale ha una settimana di ritardo** nel caso peggiore: un criterio
  che diventa vero il martedì arriva alla routine il lunedì dopo. Il push su
  main lo scrive subito nel riepilogo, ma nessuno legge il riepilogo di ogni
  run.
- **L'agente `piattaforma` non conosce ancora il rilevatore.** Il suo
  paragrafo «Roadmap» va aggiornato da chi lavora su `.claude/`.

**Da rivedere se**: Jfs sceglie sulla card il controllo giornaliero o il solo
hook; dopo 14 giorni il rilevatore ha dato un «pronta» falso; una milestone
nuova si apre su GitHub senza la sua voce nel registro; ADR-0153 porta su main
la misura della documentazione, che sostituisce `fatto-guide`.

### Addendum 2026-12-05: il `--check` di `misura_plugin_regole.py` esiste

R-032 ha costruito la misura che il criterio `misura-plugin-100` aspettava.
`misura_plugin_regole.py --check [--soglia N]` esce 1 sotto N% (100 di
default), con il conto esatto e non arrotondato, e anche quando le fonti SRD e
PRD non sono in cache. Il criterio passa da `dm` a `comando` e oggi è vero:
791 righe giuste su 791 per il 3.5, 217 su 217 per PF1e. Prima il «100%» era
790 su 791 arrotondato, con la riga dell'umanoide in elenco e nessun cancello.

Tre voci sono scelte scritte e non errori: il tiro salvezza buono
dell'umanoide, «seguire tracce» come talento Track, «utilizzare congegni
magici» come alias di Utilizzare Oggetti Magici. Stanno in `SCELTE_DICHIARATE`
con il motivo e la misura le elenca ancora. In `ci.yml` il passo è non
bloccante, nel job `riscontro-srd` (canale testing). Il criterio, per misurarsi,
vuole la cache: `python3 scripts/riscontro_srd.py scarica` prima del comando.
Resta aperto un doppione nei dati del 3.5: «utilizzare congegni magici» e
«utilizzare oggetti magici» sono entrambe in
`sistemi/dnd35/dati/abilita.toml`.

### Addendum 2026-12-05 (2): correzioni dopo il merge della #670

Sourcery ha segnalato sei rilievi veri sulla #670, corretti in un secondo
passo sempre di R-032. Il workflow delle milestone scarica la cache con
`riscontro_srd.py scarica` prima di `milestone_pronte.py`; se la rete manca
avvisa e il criterio resta falso, senza fingere una misura. In
`misura_plugin_regole.py`: la chiave di `SCELTE_DICHIARATE` è (tabella, riga,
campo); `--soglia` accetta solo da 0 a 100; le fonti attese (sei `book-*.db`
del PRD, dieci file dell'SRD) si controllano prima di misurare e `--check`
esce 1 se ne manca una, con i db aperti in sola lettura; una tabella con campi
assenti e nessuna riga coperta vale come non misurata; il limite dei mismatch
conta righe distinte. La misura non cambia: 791/791 per il 3.5 e 217/217 per
PF1e con la cache, e senza cache `--check` esce 1.

Altri tre rilievi di Sourcery, sulla #680. Una riga con un campo dichiarato e
un altro sbagliato non rientra più fra le `giuste`: ci rientra solo se tutti
i suoi campi sbagliati sono dichiarati. Il test del workflow cerca una vera
invocazione di `riscontro_srd.py scarica` su una riga non commentata, prima di
`milestone_pronte.py --json`; un commento che nomina lo script non basta. Con
`--check` la misura verifica lo sha256 dei file in cache con
`riscontro_srd.verifica` (0,1 s) ed esce 1 se uno è alterato; senza `--check`
esce 2, come per le fonti mancanti. Serve perché `scarica` salta i file che
esistono e un file alterato resterebbe lì senza che nessuno se ne accorga.
Due rilievi sono esaminati e non corretti: le cache di download e misura
sono la stessa (stessa precedenza, provato con `XDG_CACHE_HOME` su una cartella
temporanea) e la soglia conta righe distinte, come `coperte`. Misura invariata,
55 test passano.

Limiti: un campo assente su una tabella misurata resta un limite dichiarato e
non fa fallire il criterio, quindi il quinto rilievo è accolto solo in parte. Il
passo di download in `milestone.yml` non è stato provato su un runner reale: lo
si vede al primo giro del workflow dopo il merge. Il download non sta solo in
`ci.yml`: lo fanno anche le milestone.

## Addendum del 2026-12-09: la milestone usa anche il piano

[ADR-0177](ADR-0177-ogni-nodo-del-piano-dichiara-la-sua-milestone.md) aggiunge ai tre tipi di criterio un quarto, `piano`: vero se ogni nodo di `plans/PIANO-RIPRESA-ORCHESTRATA.md` con `Milestone:` uguale a quella del criterio è `[x]` con un `Visto` che ha una prova. Il registro ne ha uno per v1.2.0…v1.5.0 (`nodi-fatti`) e non cita nessun nodo: l'elenco sta solo nel piano. `milestone_pronte.py` importa `piano_ripresa.py` per leggerlo; il criterio non lancia comandi e non pesa sul limite di durata. Il criterio non conta fra quelli del rilascio (`fatto-changelog`, `fatto-versione`, `fatto-tag`), quindi una milestone con un nodo aperto non è pronta. Il resto di questa decisione non cambia.
