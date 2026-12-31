# Guida ai cancelli delle regole: lanciarli, leggerli, ripararli

> Forma: **guida pratica** (Diátaxis, [ADR-0123](../../plans/adr/ADR-0123-la-documentazione-segue-diataxis.md)).
> Per chi deve sapere se un numero, un nome o una tabella del repo è giusto, e
> che cosa fare quando un controllo dice di no. Quali sistemi esistono e come
> si assegna un modulo a uno di essi sta nella
> [guida ai sistemi di gioco](GUIDA-SISTEMI-DI-GIOCO.md); com'è fatto un
> plugin, nel [riferimento](../reference/RIFERIMENTO-PLUGIN-DI-SISTEMA.md);
> il perché del motore, in [ARCHITETTURA §19](../explanation/ARCHITETTURA.md#19-il-motore-delle-regole-e-i-sistemi-di-gioco).
>
> Gli esiti scritti qui sono stati ottenuti lanciando i comandi sul ramo
> `claude/project-thread-10i2tr` il 2026-12-05, a cache dell'SRD piena. Tutti i
> comandi di questa guida sono in sola lettura, tranne dove la riga lo dice.
> I tempi sono quelli di una macchina di sviluppo, non una promessa.

## 0 · In breve

| Voglio sapere se… | Comando | ADR | In CI |
|---|---|---|---|
| i dadi vita di `pf-dado` tornano | `python3 scripts/conformita_statblocchi.py --check` | 0065 | bloccante |
| le schede dei moduli PF1e tornano col PRD | `python3 scripts/conformita_statblocchi.py --cancello-moduli` | 0119 | bloccante |
| nessun numero di combattimento è inventato | `python3 scripts/conformita_statblocchi.py --cancello-numeri` | 0118 | bloccante |
| una scheda rispetta tutte le regole in una chiamata | `python3 scripts/verifica_scheda.py FILE` | 0124 | job `verificatori-regole`: rosso su una violazione, fuori dai controlli richiesti (stable) |
| i talenti di una scheda hanno i prerequisiti | `python3 scripts/verifica_talenti.py FILE` | 0124 | job `verificatori-regole`: rosso su una violazione, fuori dai controlli richiesti (stable) |
| i nomi dei talenti sono quelli ufficiali | `python3 scripts/lessico_regole.py controlla --tutto --check` | 0110 | bloccante |
| un master dice quello che dice l'SRD | `python3 scripts/riscontro_srd.py riscontra FILE.yaml` | 0103 | rapporto |
| la lingua non ha refusi, *ad* e *ed* compresi | `python3 scripts/validate_lingua.py` | 0079, 0120 | bloccante |
| le tabelle di un plugin sono complete e giuste | `python3 plans/esperimenti/plugin-regole-2026-11-09/misura_plugin_regole.py --check` | 0121, 0152 | bloccante, nel job `riscontro-srd` (stable); saltato se manca la rete |
| una creatura nuova nasce in regola | `python3 scripts/genera_creatura.py --gs 5 --sistema pf1e` | 0112, 0121 | no |

Quasi tutti si lanciano dalla radice del repo. Quelli che confrontano con
l'SRD 3.5 e col PRD di Pathfinder hanno bisogno della cache del §1.

## 1 · La cache delle fonti

Le due fonti sono Open Game Content sotto OGL 1.0a: l'SRD 3.5 in Markdown e il
PRD PF1e in SQLite, a commit fissato. Stanno in `~/.cache/rumblingstone/srd`,
fuori dal repo (`--cache DIR` o `$RUMBLINGSTONE_SRD_CACHE` per cambiarla).

```bash
python3 scripts/riscontro_srd.py scarica           # scrive la cache: serve la rete
python3 scripts/riscontro_srd.py scarica --verifica   # rifà gli sha256, non scarica
python3 scripts/riscontro_srd.py licenza           # licenza e percorso del testo OGL
```

Con la cache vuota `scarica` ha scritto:

```
SRD 3.5: 86 file in /root/.cache/rumblingstone/srd/srd-v3.5-md-c7f30a0ce11a (olimot/srd-v3.5-md@c7f30a0c)
PRD PF1e: 18 file in /root/.cache/rumblingstone/srd/PSRD-Data-76ea47846041 (devonjones/PSRD-Data@76ea4784)
```

e `--verifica` dà `86 file su 86` e `18 file su 18`. Gli strumenti che leggono
la cache accettano `--offline`: se manca qualcosa escono con 3 invece di
scaricare. Senza cache e con `--offline` ho visto
`✗ fonti non disponibili: SRD 3.5: 86 file su 86 non sono in …`, uscita 3.

I codici di uscita di `riscontro_srd.py`: 0 va bene, 1 una discordanza con
`--strict` o uno sha256 sbagliato, 2 un uso sbagliato, 3 le fonti non ci sono.
Con la rete assente la CI mette un avviso e salta il riscontro; uno sha256 che
non combacia, invece, la ferma.

## 2 · Le schede: i conti

### 2.1 `conformita_statblocchi.py`

Rifà i conti di una scheda dalle sue caratteristiche: pf, TS, BAB, lotta (BMC e
DMC in PF1e), attacco, iniziativa. Il sistema lo prende dal file
([guida ai sistemi](GUIDA-SISTEMI-DI-GIOCO.md) §1). Le regole stanno nel
plugin, non nello script.

Senza opzioni stampa il rapporto sul Bestiario:

```bash
python3 scripts/conformita_statblocchi.py --riepilogo
```

```
CONFORMITA' 3.5 — 121 statblocchi, 120 verificabili
  tornano 118 · spiegati da un template PF1e 0 · uguali alla fonte 2 · decisioni aperte al DM 0 · da correggere 0 · scarti su caratteristiche generate 0
```

Ci mette circa un secondo e mezzo. `--json` dà lo stesso conto scheda per
scheda, per un agente; con una pipe che chiude presto (`| head`) Python
protesta con un `BrokenPipeError`, che non è un difetto della scheda.

I quattro cancelli e i due rapporti, uno per uno:

| Opzione | Che cosa controlla | Esito che ho ottenuto |
|---|---|---|
| `--check` | ogni `pf-dado` registra i dadi vita e le correzioni sono riproducibili | `✓ … ogni pf-dado registra i dadi vita…`, uscita 0 |
| `--cancello-moduli` | le schede dei moduli di un altro sistema (Drappo e Giardino PF1e) tornano con le regole PF1e | `✓ … 2 moduli di un altro sistema, ogni conto torna`, uscita 0 |
| `--cancello-moduli --severo` | come sopra, e bloccano anche i conti `in_prova` | stesso esito, uscita 0 |
| `--cancello-numeri` | nessun numero di combattimento nuovo che la regola non ricostruisce, a cricchetto | `✓ cancello dei numeri: nessuno scarto nuovo (0 in baseline, 73 file non ancora coperti)`, uscita 0 |
| `--master [FILE …]` | rapporto sugli statblocchi scritti nei master; non è un cancello, esce sempre 0 | `STATBLOCCHI NEI MASTER — 36 file, 0 conti che non tornano` |
| `--proponi-pf-dado` | stampa le correzioni di `pf-dado` senza scriverle | `PROPOSTA: 0 pf-dado` |

Due opzioni scrivono nel repo e qui non le ho lanciate: `--correggi-pf-dado`
(riscrive i `pf-dado` che non registrano i dadi vita; è idempotente, e prima si
guarda con `--proponi-pf-dado`) e `--aggiorna-numeri` (toglie dalla baseline
gli scarti risolti).

**Il cancello dei numeri** ([ADR-0118](../../plans/adr/ADR-0118-un-numero-entra-solo-se-la-regola-lo-calcola.md)).
Un numero di combattimento (pf, CA, TS, BAB, lotta, attacco, iniziativa, CD, AU
delle unità) entra nel repo solo se la regola del sistema lo ricostruisce dalla
scheda. `docs/audit/numeri-baseline.json` tiene gli scarti noti, oggi nessuno,
e i 73 file in cui il cancello non sa ancora leggere i numeri. Quei 73 sono il
limite vero della copertura: sono file con numeri di combattimento in una forma
che nessun conto riconosce, e il cancello li ricorda senza guardarli.

Se è rosso, il messaggio dice file, titolo, campo e numero scritto contro
numero atteso (`✗ FILE [titolo] campo +N, atteso +M (come)`; il formato è nel
codice, non l'ho provocato). Le strade sono tre:

1. il numero è sbagliato: correggilo col conto;
2. il numero è giusto per un mezzo che la scheda non dichiara (un oggetto,
   un'arma perfetta, un talento): scrivilo accanto, con la marca di
   [ADR-0109](../../plans/adr/ADR-0109-una-marcatura-sola-e-il-dm-decide-il-canone.md);
3. la regola è giusta e lo script non la conosce: si aggiunge la regola con la
   sua prova. Non si allarga la tolleranza.

Se invece dice che scarti o file della baseline sono risolti, lancia
`--aggiorna-numeri` e committa il file: il cricchetto scende, non sale. Con
scarti nuovi in sospeso `--aggiorna-numeri` rifiuta.

**Il cancello dei moduli** ([ADR-0119](../../plans/adr/ADR-0119-le-regole-pf1e-del-cancello-vengono-dal-prd.md)).
Le regole PF1e vengono dal PRD: BMC, DMC, BAB e TS delle 55 classi, sensi per
tipo, *corrompere l'acqua*. I 14 conti introdotti con quell'ADR partirono
`in_prova`, cioè avviso e non blocco; il 2026-11-25 sono passati tutti a
`fatti`. `--severo` serve ancora per provare un conto nuovo prima che
diventi bloccante. Quando un conto manca di regola, il cancello lo salta e lo
dice nell'ultima riga: `(saltati perché manca la regola: …)`.

### 2.2 `verifica_scheda.py`

Tutte le verifiche di regola su una scheda in una chiamata
([ADR-0124](../../plans/adr/ADR-0124-le-regole-si-verificano-in-python-e-l-llm-riceve-regola-e-controesempio.md)):
talenti, numeri, conteggio dei talenti. Prende schede o cartelle.

```bash
python3 scripts/verifica_scheda.py Bestiario/mostri/abishai-azzurro-mano-cr11.md
```

```
✓ verifica_scheda: 1 schede, 0 violazioni in 0 schede, 4 voci non verificabili
```

Una scheda sola impiega circa 2,6 secondi; le 19 di `Bestiario/png` circa 58
secondi (0 violazioni, 48 voci non verificabili); tutto `Bestiario/` 3 minuti e
52 secondi: 133 schede, 0 violazioni, 226 voci non verificabili. Una cartella
grande si lancia in background.

| Opzione | Effetto |
|---|---|
| `--check` | esce 1 se c'è almeno una violazione |
| `--json` | per l'agente: `schede`, `violazioni`, `non_verificabili` con file, riga, regola e fonte |
| `--fatti` | non giudica; stampa in JSON, per scheda, talenti, incantesimi, capacità speciali e le righe di «Tattiche» e «Descrizione» |
| `--tolleranza` | rimette la tolleranza di prima su tiri salvezza (+4) e attacco (da −1 a +2). Il difetto è tolleranza zero (scelta del DM, 2026-11-12) |
| `--motore srd35\|dnd35\|pf1e\|rumblingstone` | vincola la scheda a un sistema: un talento o un incantesimo di un altro sistema è `motore.fuori`. Con `rumblingstone` vale ciò che sta in uno dei tre, e un elemento che il sistema della scheda non ha passa solo se è in `sistemi/rumblingstone/ibride.toml` (`ibrida.non_dichiarata` altrimenti). Copre talenti e incantesimi scritti per livello; `motore.scelte` nel JSON dice quale sistema decide ogni elemento |

`--fatti` è il ponte verso chi giudica a mano o con un modello: la macchina
estrae i fatti, il giudizio resta fuori. Sulla scheda dell'abishai dà un
elemento con le chiavi `file`, `sistema`, `talenti` (5), `incantesimi` (0),
`capacita_speciali` (5), `tattiche` (1), `descrizione` (0) e `blocchi` (1).

Le voci **non verificabili** non sono errori: sono i casi in cui la regola non
può decidere, per esempio «Mischia coda: attacco naturale, il dado viene dalla
creatura». Il conto va letto, non azzerato.

I punti potere di Psion, Wilder e Psychic Warrior si giudicano con la regola `numero.psionici.punti`: punti scritti uguali alla tabella dell'SRD più i punti in più della caratteristica chiave, senza tolleranza. Un talento, una razza o un oggetto che danno punti in più (Psionic Talent, Elan, Duergar, Half-giant, Maenad, Skin of the Psion), un prestigio che manifesta o una seconda classe psionica mandano la voce fra i non verificabili. Nel PF1e la regola non c'è.

Un caso con una classe dei manuali: il mezzo-immondo `Dragon Shaman 6` di
`Bestiario/villain/draxoksus-shamano-draconico-cr8.md`. Il Dragon Shaman non è
nell'SRD; sta in `sistemi/dnd35/dati/classi_manuali.toml` con dado vita, BAB e
tiri salvezza da due fonti (`dndtools+pcgen`), e il cancello lo conta come una
classe nota. Lanciato il 2026-12-17 (2,2 secondi):

```bash
python3 scripts/verifica_scheda.py Bestiario/villain/draxoksus-shamano-draconico-cr8.md --json
```

La scheda esce con 0 violazioni e quattro voci non verificabili, nessuna sulla
classe: i tre attacchi naturali (riga 21: «morso»; riga 22: «Mischia 2 artigli»
e «morso», con regola `numero.danno`, «il dado viene dalla creatura») e il
modello (riga 5, regola `numero.caratteristiche.modello`: «half-fiend», che la
fonte non lega a una creatura base dell'SRD, quindi gli aumenti di
caratteristica non si riscontrano). Senza `--json` la riga finale è sempre la
stessa: `✓ verifica_scheda: 1 schede, 0 violazioni in 0 schede, 4 voci non verificabili`.
Il conto non si azzera: ogni voce dice la riga, la regola e perché la regola
non decide.

Per vedere un rosso ho copiato la scheda dell'abishai in una cartella di
lavoro e ho tolto Destrezza (18 → 10) e aggiunto *Mobilità*:

```
…:23: [talenti] Mobilità — manca Des 13 (ha 10)  [regola car.Des, fonte srd]
…:23: [talenti] Mobilità — manca Dodge  [regola talento, fonte srd]
…:10: [numeri] CA.des 4, la regola dà 0 (modificatore di Destrezza +0)  [regola numero.CA.des, fonte srd]
…:23: [numero_talenti] la scheda conta 6 talenti, la regola ne dà 5 (5 per 14 dadi vita, 0 bonus di classe); un talento fuori dal conto va dichiarato accanto al nome: (B), (razziale), (dominio), (difetto)  [regola numero.talenti, fonte srd]
✗ verifica_scheda: 1 schede, 4 violazioni in 1 schede, 6 voci non verificabili
```

con uscita 1. Ogni riga dice la riga della scheda, la verifica, la regola
violata e la fonte: è quello che un agente deve ricevere per correggere.

### 2.3 `verifica_talenti.py`

I prerequisiti dei talenti, sulle schede che esistono. Senza percorsi guarda
`Bestiario/`.

```bash
python3 scripts/verifica_talenti.py Bestiario/mostri --check
```

```
✓ verifica_talenti: 46 schede con talenti, 0 violazioni in 0 schede, 7 prerequisiti non verificabili, 5 nomi non riconosciuti
```

Sulla copia rotta del §2.2 stampa le prime due righe e chiude con
`✗ verifica_talenti: 1 schede con talenti, 2 violazioni in 1 schede…`. Senza
`--check` l'uscita resta 0 anche col rosso: con `--check` è 1. `--json` dà
`schede_con_talenti`, `violazioni`, `non_verificabili` e `ignoti`.

I **nomi non riconosciuti** (5 sul Bestiario/mostri) sono talenti che il
lessico non sa risolvere: o il nome è scritto fuori tabella, o è un talento
che non sta nell'SRD. Prima di toccare la scheda passa dal §3.

Il rosso si ripara in uno di questi modi: il talento non spetta alla creatura
e si toglie; manca una caratteristica o un talento a monte e si corregge la
scheda; il talento le spetta per un'altra via (bonus di classe, tratto di
razza) e si scrive accanto al nome come dice il messaggio di
`numero_talenti`.

## 3 · I nomi: `lessico_regole.py`

([ADR-0110](../../plans/adr/ADR-0110-i-termini-ufficiali-hanno-una-tabella-e-un-cancello.md))
La tabella italiano → SRD 3.5 → PRD PF1e sta in `scripts/lessico_regole.py`.
Il cancello dice se un nome di talento (e, con `--campi`, di incantesimo,
abilità e oggetto magico) è nella tabella, nelle fonti o porta una marca.

| Sottocomando | A cosa serve | Esito ottenuto |
|---|---|---|
| `indice` | costruisce l'elenco dei termini dalle fonti in cache | `lessico: 11677 termini in …/lessico-indice.json` |
| `cerca NOME` | un termine italiano o inglese, con la riga della fonte | `tabella: Arma Focalizzata → 3.5 Weapon Focus → PF1e Weapon Focus` |
| `verifica-tabella` | ogni voce della tabella è nelle fonti | `lessico: tabella ok, 82 voci tutte nelle fonti` |
| `casi FILE --check` | i casi veri di un file JSON, con le risposte giuste | `lessico: 40 casi giusti su 40` (file: `plans/esperimenti/regole-ufficiali-2026-11-07/casi.json`) |
| `controlla` | i nomi delle schede | vedi sotto |

`indice` scrive nella cache, non nel repo. `casi` vuole un JSON con la chiave
`casi`. Dato un file di altro tipo, un JSON senza quella chiave o un file che non
c'è, non stampa un traceback: dice che cosa non va ed esce con codice 2, prima
di caricare l'indice. Provato il 2026-12-05 su un file di testo:

```
lessico: x.txt non è un JSON leggibile (Expecting value: line 1 column 1 (char 0)); `casi` vuole un file JSON con la chiave «casi»
```

```bash
python3 scripts/lessico_regole.py controlla --tutto --check --massimo-sconosciuti 0
```

```
lessico: 1637 talenti letti · tabella 957 · fonte 663 · marcato 17 · variante 0 · nome 3.5 0 · sconosciuto 0
```

Aggiungendo `--volumi` si leggono anche i volumi `.hb.md` generati e il conto
sale a 1841 talenti, `sconosciuto 0`: è la forma che usa la CI. `--campi` dà il
conto per incantesimi, abilità e oggetti, che oggi **non blocca**:
incantesimo 17 sconosciuti su 203 letti, abilità 28 su 406, oggetto magico 29
su 139. È il lotto 2 di ADR-0110 e resta aperto.

Se è rosso, le categorie dicono che fare: *variante* e *nome 3.5 in un modulo
PF1e* bloccano e vanno corrette nella scheda; *sconosciuto* ha un tetto
(`--massimo-sconosciuti`, oggi 0) che può solo scendere. Un nome che è
davvero nostro, non delle fonti, si dichiara con la marca di ADR-0109; non si
aggiunge alla tabella per far tacere il cancello.

## 4 · Cosa si può derivare: `derive_statblocks.py`

`extract_statblocks.py` trascrive i numeri dalla prosa; `derive_statblocks.py`
li *deriva* dalle tabelle e **propone**, non scrive. Dalla radice, senza
argomenti, guarda tutto il Bestiario:

```bash
python3 scripts/derive_statblocks.py
```

```
  7 proposte col conto per esteso (senza --apply-ts questo strumento non scrive)
      di cui 4 scrivibili con --apply-ts: manca solo «ts», il resto è letto dalla prosa
  …
  88 schede su cui NON si deriva (il numero sarebbe inventato):
       50× DV o livelli di classe
       33× ca
        4× tipo di creatura
        1× la scheda descrive la build in due modi
```

Prende file, non cartelle. Se gli si dà una cartella, o un file che non c'è,
lo dice e esce con codice 2 senza leggere niente (provato il 2026-12-05:
`derive_statblocks: …/scripts è una cartella; dare uno o più file di scheda
(senza argomenti legge tutte le schede del Bestiario)`). L'unica scrittura è `--apply-ts`, che scrive i TS
**insieme** alle caratteristiche da cui vengono, e solo dove tutto il resto
si legge dalla prosa. Non l'ho lanciata. Le 88 schede «non si deriva» non sono
un rosso: è l'elenco di dove un numero sarebbe inventato, ed è il motivo per
cui lo strumento non ha un `--apply` generale (ADR-0033).

## 5 · La lingua e la *d* eufonica: `validate_lingua.py`

([ADR-0079](../../plans/adr/ADR-0079-un-secondo-rilevatore-per-la-prosa.md),
[ADR-0120](../../plans/adr/ADR-0120-la-d-eufonica-si-misura-con-una-regex-tarata-su-languagetool.md))

```bash
python3 scripts/validate_lingua.py
```

```
  ⚠ avvisi (--avvisi per l'elenco): 2447 virgolette dritte → «» … · 7 apostrofo al posto dell'accento … · 7 «E'» → È …
✓ validate_lingua: 715 file — nessun refuso (2461 avvisi)
```

Gli avvisi non bloccano; con `--strict` diventano errori, con `--avvisi` si
elencano. Si può passare un file solo.

La norma della *d* eufonica: *ad* ed *ed* solo davanti alla stessa vocale
(*ad Aegis*, *ed elfi*), con *ad esempio* e *ad es.* come uniche eccezioni, e
mai *od*. Dal 2026-11-25 una forma fuori norma è un errore del validatore, non
c'è più un'opzione separata. Prova in una cartella di lavoro:

```
Il fabbro è legato a Aegis Fang.
→ …:1: d eufonica fuori norma (ad/ed solo davanti alla stessa vocale) — «a …» → ad
✗ validate_lingua: 1 refusi in 1 file        (uscita 1)

Il fabbro è legato ad Aegis Fang, ad esempio.
→ ✓ validate_lingua: 1 file — nessun refuso  (uscita 0)
```

La riga rossa dice già la correzione. Il riferimento della taratura è
LanguageTool (regola ST_03_001), che non gira in CI perché vuole Java e un
server da circa 200 MB; la misura contro di esso è in
`plans/esperimenti/d-eufonica-2026-11-09/RISULTATO.md`.

## 6 · Il riscontro dei master: `riscontro_srd.py`

([ADR-0103](../../plans/adr/ADR-0103-le-regole-si-riscontrano-sull-srd-in-cache.md))
Quattro sottocomandi, oltre a `scarica` del §1:

```bash
python3 scripts/riscontro_srd.py regola "power attack"
python3 scripts/riscontro_srd.py riscontra plans/esperimenti/ricerca-rete-2026-10-23/riscontri-arc08.yaml
python3 scripts/riscontro_srd.py riscontra FILE.yaml --strict --md OUT.md --json OUT.json
```

`regola NOME` cerca per nome inglese in tutte e due le fonti e cita file e riga:
per *power attack* ha trovato `basic-rules-and-legal/feats.md:751` nell'SRD e
la voce del Core Rulebook nel PRD, dove la penalità è −1 e il danno +2 contro
il −1 e +1 del 3.5. È il modo più rapido per capire se una discordanza è un
errore del master o una differenza fra i due sistemi.

`riscontra FILE` esegue un file di riscontri (YAML o JSON, formato nella
docstring dello script). Sul file di ARC-08 ha dato **48 concordi, 4
discordi, 1 non trovata**, uscita 0; con `--strict` l'uscita è 1, perché le
discordanze ci sono. Le quattro: la CA di Fauci adulto maturo in DEF-1 e in
DEF-2 (33 scritta contro 29 dell'SRD, con la marca `[CANONE — DM 2026-11-21]`
nel master), i pf del troll dell'ariete (105 contro 63) e lo *sbranare* (2d6+10
contro 2d6+9). Non le ho giudicate una per una: sono il rapporto, la decisione
è del DM. La riga «non trovata» è un'affermazione che la regex non ritrova nel
master (i bonus degli artigli del troll). In CI il passo gira senza `--strict` e scrive
la tabella nel riepilogo.

Se un riscontro discorda: o il master sbaglia e si corregge con la citazione
della fonte, o la differenza è voluta e va dichiarata nel master con la marca
([GUIDA-MARCATURE](../reference/GUIDA-MARCATURE.md)). Non si cambia l'espressione
regolare per far tornare l'esito.

## 7 · Le tabelle dei plugin: le due misure di `plans/esperimenti/`

([ADR-0121](../../plans/adr/ADR-0121-un-plugin-di-regole-si-misura-contro-la-fonte.md))
`sistemi.py --check` dice che una capacità è *dichiarata*. Queste misure dicono
se la tabella dietro è completa e se i numeri sono quelli della fonte.
Estraggono le tabelle vere dall'SRD e dal PRD in cache e le confrontano riga per
riga col plugin. Stanno in `plans/esperimenti/` in attesa della promozione di
ADR-0099; in CI gira solo `--check` della prima, bloccante dal 2026-12-23, e lo lancia
anche il workflow delle milestone, che scarica prima la cache. Vanno lanciate con `--md` e `--json` verso una
cartella che non sia quella del repo, se non vuoi generare file.

```bash
python3 plans/esperimenti/plugin-regole-2026-11-09/misura_plugin_regole.py --md /tmp/mpr.md
python3 plans/esperimenti/plugin-regole-2026-11-09/misura_plugin_regole.py --check
python3 plans/esperimenti/regole-complete-2026-11-10/misura_regole_complete.py --md /tmp/mrc.md
```

| Misura | Tempo | dnd35 | pf1e |
|---|---|---|---|
| `misura_plugin_regole`: classi, armature, abilità, incantesimi al giorno, tipi, soglie PE, e in pf1e i prezzi degli oggetti e le armi dei libri oltre il Core | 27 s | 791/791 coperte, 791 giuste | 1063/1063 coperte, 1059 giuste, 4 non verificabili |
| `misura_regole_complete`: tesoro, PE, talenti dei PNG, nomi italiani di talenti, condizioni, incantesimi | 35 s | 243/243 coperte, 243 giuste | 1882/1882 coperte, 1881 giuste, 1 non verificabile |

Le colonne sono Fonte, Coperte, Giuste, Sbagliate, Non verificabili e Campi
assenti. Sulla riga rossa si legge il nome della tabella e la voce che non
torna. `--check` esce 1 sotto il 100% (`--soglia N`, da 0 a 100, cambia il
limite; un valore fuori intervallo esce 2) e se manca una fonte: la misura
controlla prima i sei `book-*.db` del PRD e i dieci file dell'SRD, e apre i
db in sola lettura. Controlla anche lo sha256 dei file in cache con
`riscontro_srd.verifica` (0,1 s): se uno è alterato `--check` esce 1, senza
`--check` esce 2, e il messaggio dice di rimuoverlo e rilanciare `scarica`. Una tabella con
campi assenti e nessuna riga coperta vale come non misurata; un campo assente su una tabella misurata resta un limite
dichiarato. Il tetto dei mismatch conta righe distinte. Tre voci non contano
come sbagliate e restano elencate, con il motivo, in `SCELTE_DICHIARATE`, la
cui chiave è (tabella, riga, campo): un altro campo sbagliato sulla stessa riga
non è coperto, e quella riga non rientra fra le giuste. Sono il tiro salvezza
buono dell'umanoide (nell'SRD è «uno a scelta», il plugin ne scrive uno), «seguire tracce» (il
talento Track) e «utilizzare congegni magici» (alias di Utilizzare Oggetti
Magici). Prima di `--check` la riga dell'umanoide era l'unica sbagliata e il
conto arrotondava a 100%. L'unica non verificabile della seconda è il
nome italiano dell'incantesimo APG *tamburi tonanti*, assente dal PRD in cache.

Se una riga diventa sbagliata dopo una modifica al plugin, non si ritocca la
misura: si corregge il dato, oppure, se è una scelta del DM (come i −3 di livello
d'incantatore in `formule.toml`), si scrive nei dati con la fonte. Una
correzione entra solo con la misura prima e dopo e col banco d'invarianza
(`impronta_creature.py --confronta`).

## 8 · Costruire in regola: `genera_creatura.py`

L'elenco completo delle 17 opzioni è in [GUIDA-BESTIARIO](GUIDA-BESTIARIO.md)
(§ «costruire una creatura che non c'è») e in [docs/tools/](../tools/README.md).
Qui contano quelle che scelgono il sistema e il costruttore PF1e:

| Opzione | Che cosa fa |
|---|---|
| `--sistema pf1e` | ricalcola dado, BAB, TS, BMC/DMC e gradi dal PRD (`dmcore/creature_pf1e.py`); senza, usa il sistema della cartella di `--in`, e se manca dnd35 |
| `--classe "mago:5,mistificatore arcano:3"` | con PF1e, tutte le classi del PRD e la multiclasse |
| `--incantesimi pf1e` | la lista degli incantesimi PF1e che in 3.5 non esistono (uno per livello, elencato nei rincari) |
| `--template advanced` | un modello semplice PF1e (anche *celestial*, *entropic*, *fiendish*, *giant*, *resolute*, *young*) senza cambiare il GS scritto |
| `--piu-cattivi` | sale ai bersagli PF1e, più duri a pari GS; ogni rincaro è in `fonte:` |
| `--seed N`, `--json` | riproduce la stessa creatura; esce in JSON |

Tre prove, tutte senza `--in`, quindi senza scrivere file:

```bash
python3 scripts/genera_creatura.py --gs 5 --sistema pf1e --seed 1
```

dà un bruto umanoide con `pf-dado: 6d8+42`, CA 15, attacco +10 e, nel «Conto»,
`BMC = 4 BAB +6 For +0 taglia = +10; DMC = 10 + 4 +6 +0 Des +0 = 20`.

```bash
python3 scripts/genera_creatura.py --gs 8 --sistema pf1e --seed 1 --classe "mago:5,mistificatore arcano:3" --tipo humanoid
```

dà `gs: 7`: il conto dice «GS 7 = livelli di classe − 1 (PRD, Encounters);
chiesto GS 8, non tocco i livelli: decide il DM». Avverte che il mago in
armatura completa ha il 50% di fallimento degli incantesimi arcani, e che per
il mistificatore arcano restano requisiti «da verificare dal DM» (Disable Device
4, Escape Artist 4, Knowledge (arcana) 4).

```bash
python3 scripts/genera_creatura.py --gs 5 --sistema pf1e --seed 1 --template advanced
```

porta CA 19, attacco +12 e scrive nelle voci
`⚠ template Advanced (PF1e) applicato SENZA alzare il GS: vale in realtà GS 6`.
Il GS scritto non cambia, quello vero sì, e lo dice il blocco.

Una creatura generata passa i cancelli del §2: ADR-0121 misura che le 55 classi
del PRD generate al 5° livello e i 20 tipi portati in PF1e passano il cancello
PF1e (le righe «uso:» di `misura_plugin_regole`, 55/55 e 20/20). Un blocco
generato non entra in `Bestiario/` da solo: `--in` scrive in una cartella di
lavoro, e la scheda la porta il DM.

## 9 · Se il cancello è rosso

| Cancello | Primo gesto | Se serve di più |
|---|---|---|
| `conformita_statblocchi --check` | `--proponi-pf-dado` e poi `--correggi-pf-dado` | il dado vita non si ricostruisce: scheda a mano |
| `--cancello-moduli` | leggi riga, campo e nota; correggi il conto in scheda | un conto «in prova» è un avviso: `--severo` lo rende blocco |
| `--cancello-numeri` | correggi col conto, o scrivi il mezzo legale accanto con la marca | regola mancante: nel plugin, con la prova |
| `verifica_scheda`, `verifica_talenti` | la riga del messaggio dice la regola e la fonte | nome non riconosciuto: §3 |
| `lessico_regole controlla` | `lessico_regole cerca NOME` per il nome ufficiale | un nome del repo si marca, non si aggiunge alla tabella |
| `validate_lingua` | la riga dice la correzione | `--avvisi` per i casi che non bloccano |
| `riscontro_srd` | `regola NOME` per vedere il testo della fonte | differenza voluta: marca nel master |
| `sistemi.py --check` | [guida ai sistemi §6](GUIDA-SISTEMI-DI-GIOCO.md#6--se-il-cancello-è-rosso) | |

Un rosso che non capisci non si silenzia con la baseline o con la tolleranza:
lo si porta al DM con il conto e la fonte accanto
([ADR-0118](../../plans/adr/ADR-0118-un-numero-entra-solo-se-la-regola-lo-calcola.md),
decisione 1).

## 10 · Quello che questa guida e i cancelli non coprono

- Gli attacchi secondari con Multiattacco, le iterazioni, i danni e le CA delle
  unità non hanno un conto (ADR-0118, «quello che non è misurato»).
- I 73 file del cancello dei numeri sono ricordati, non letti.
- `verifica_scheda` e `verifica_talenti` girano in CI nel job
  `verificatori-regole`, canale stable dal 2026-12-23: il job diventa rosso su
  una violazione. Non ferma il merge, perché il ruleset di `main` non lo
  richiede finché Jfs non lo aggiunge dal web.
- Gli incantesimi, le abilità e gli oggetti magici delle schede sono contati ma
  non bloccati (§3, 17 + 28 + 29 sconosciuti).
- Delle due misure del §7, `misura_plugin_regole --check` ferma la CI dal
  2026-12-23 (senza rete il passo si salta). `misura_regole_complete` è ancora
  in prova: se le parti che guarda cambiano, nessuna CI avvisa.
- Il rapporto di `--master` e il riscontro di ARC-08 non sono cancelli.
- Il lessico copre il 3.5 e il PF1e, non altri sistemi; un sistema nuovo
  porta il suo lessico e la sua misura contro la fonte (ADR-0121).
- Gli esempi qui sono quelli di una macchina in un giorno: i numeri di scarti,
  file e talenti cambiano a ogni PR, e il comando è la fonte.
