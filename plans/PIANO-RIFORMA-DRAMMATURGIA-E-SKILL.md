# Piano di riforma: drammaturgia e skill

**Stato**: 🟡 in corso (approvato dal DM il 2026-12-28)
**Base:** `main` a `45dde3c0`, riletto il 2026-12-28. Prossimo ADR libero: `ADR-0202`.
**Nel piano generale:** ondata J di [PIANO-RIPRESA-ORCHESTRATA](PIANO-RIPRESA-ORCHESTRATA.md), nodi R-386…R-395. Lo stato di ogni lotto si legge lì.
**Prova su ARC-07:** [esperimenti/riforma-drammaturgia-2026-12-28/ESITO.md](esperimenti/riforma-drammaturgia-2026-12-28/ESITO.md)

**Che cosa cambia.** Le skill smettono di imporre la voce di Salvatore a ogni scena. I nove pilastri restano tutti, e i cinque di tono ricevono le istruzioni di voce che oggi ha solo Salvatore. La voce segue il pilastro che guida la scena, e ogni arco dichiara la sua tinta. Uno strumento già esistente controlla che due archi di fila non abbiano la stessa tinta e conta tutte le etichette. La quarta revisione ha aggiunto come si evita che le voci nuove suonino tradotte o piatte (§6-bis), dove sta la parte investigativa alla Sherlock Holmes (§6-ter), e un formato per lo scontro che non si può vincere (§6-quater).

La quinta revisione aggiunge le due stampe, bozza e definitiva (§3-bis), e rimette dentro ciò che si era perso fra la prima stesura e la quarta. L'elenco voce per voce è nell'Appendice B.

La sesta è quella entrata nel repo: registra il sì del DM a D5 e D6, i nodi, i risultati della prova su ARC-07 (§7-bis) e i tre controlli nati dal giudizio del DM sui testi (§6-quinquies).

**Che cosa resta.** I box d'apertura restano a 8-12 righe: la misura non dimostra che allungarli li migliori (§4). Le etichette `(X lead)` nei master e i box che funzionano non si toccano.

---

## 1. Perimetro

### Che cosa questo piano non rifà

- Regole di italiano, calchi e tic: `validate_prosa.py`, `ciclo_prosa.py`, `misura_box_telecomando.py`, `misura_ripetizioni_frasi.py`, `misura_fedelta_nli.py` (ADR-0101).
- Formato del box d'apertura: ADR-0147 e `read-aloud-adulti.md` §2-quater.
- Le sei tinte e i cinque campi della tavolozza: `varieta-fra-archi.md`.
- L'apparato tolto dalla stampa: ADR-0070 e `scripts/dmcore/testo.py`.
- Gli esiti di ARC-08: `ARC08-10-ESITI-E-CONTINGENZE.md` e `ARC08-FRONTI.yaml` esistono già.
- `campaign/templates/session-template.md`, che è un registro del dopo-sessione, e i colori di stampa di ADR-0197.

### Che cosa va in un piano separato

Le incoerenze di canone trovate durante la verifica (§9). Hanno un altro collaudo, la conferma del DM, e mescolarle a questo lavoro bloccherebbe entrambi.

### I piani vicini (ADR-0044)

| Piano | Che cosa ha in comune | Come si regola |
|---|---|---|
| `PIANO-PROSA-CHE-NON-SEMBRI-GENERATA` | calchi, tic, due prose e due norme | è la base di §6-bis; qui non si aggiungono regole di lingua |
| `PIANO-INDAGINE-E-DEDUZIONE` | sei porte, lettura del combattimento | riceve le due proposte di §6-ter |
| `PIANO-BOX-DI-LUOGO-E-AREA-CHIAVE`, `PIANO-LEVEL-DESIGN-E-INQUADRATURA-SCENICA` | forma del box e ordine percettivo | non si toccano; valgono anche per le voci nuove |
| `PIANO-MASTER-DEF-ARC08-ARC09-STANDALONE` | i master nuovi | è lui ad aprire i master in cui lavora L5 |
| R-363, «italiano, non traduttese» | i lettori a freddo sulla prosa dei booklet | la passata a quattro lettori resta quella; L4 la usa e non ne inventa un'altra |
| R-385, conseguenze a lunga gittata (ancora sul suo ramo) | gli echi che tornano archi dopo | la matrice delle scelte (§7) rimanda a quel censimento quando sarà su `main` |
| `PIANO-REVISIONE-ARC07-COERENZA-E-QUALITA` | il master del pilota, revisione chiusa il 2026-11-27 | L4 si confronta con le sue decisioni prima di cambiare una battuta |

---

## 2. I due assi

Il problema nasce dal confondere come suona una scena con il colore di un arco.

### Asse 1: il pilastro, scelto per scena

Un pilastro guida, al massimo due sostengono (`style-pillars.md`, «Fusion discipline»).

I nove pilastri restano tutti. Oggi però solo il primo dice come suona una frase: gli altri otto profili di `style-pillars.md` hanno *Take*, *Avoid* e *In play*, che parlano di contenuto e di struttura. Cambiare la regola «la voce è sempre Salvatore» senza riempire quel vuoto lascerebbe la norma senza istruzioni.

| # | Pilastro | Che cosa decide | Oggi dice come suona la frase? | Dopo il piano |
|---|---|---|---|---|
| 1 | Salvatore | tono | sì, e vale per tutti | riga *Voice* sua; i sensi diventano il pavimento comune |
| 2 | Tolkien / LotR | tono | solo per le scene di Moradin | riga *Voice* |
| 3 | Casa di Davide | tono | no | riga *Voice* |
| 4 | Andor | tono | no | riga *Voice* |
| 5 | Game of Thrones | tono | no | riga *Voice* |
| 6 | Mercer | tavolo, sempre | no: dichiara di non farlo | riga *Voice* per dialoghi e box che chiudono sull'azione |
| 7 | Baldur's Gate 3 | echi, sempre | no | la voce la prende dal sostegno; lo dice una riga |
| 8 | Baldur's Gate 1-2 | struttura delle quest, sempre | no | come sopra |
| 9 | Il caso ricomposto (Eco) | struttura, quando c'è un caso | solo per il montaggio finale | riga *Voice* per montaggio e documenti |

I master sono già più avanti della norma. Nei DEF di ARC-07 e ARC-08 ci sono 196 etichette di guida e Salvatore ne ha 59: sette su dieci dichiarano un altro pilastro, mentre la regola chiede a tutte la sua voce.

*Star Wars* e *Rogue One* non sono pilastri, perché non dicono come suona una frase. Il primo resta dov'è, in §2-quater, come immagine del box che promette. Il secondo diventa un tipo di scena: §6-quater.

### Asse 2: la tinta, scelta per arco

Guerra / assedio, Indagine, Politica, Esplorazione / viaggio, Orrore, Cerimonia / rito.

La tinta suggerisce quali pilastri useranno più spesso le scene dell'arco. È un consiglio: per la singola scena decide sempre il mixer.

| Tinta | Pilastri che le vengono naturali | Il pilastro che la rompe |
|---|---|---|
| Guerra / assedio | Salvatore, LotR | Andor: chi conta i viveri e i morti |
| Indagine | caso ricomposto, Andor | Game of Thrones: a chi conviene |
| Politica | Game of Thrones, Andor | Casa di Davide: il prezzo sulla famiglia |
| Esplorazione / viaggio | LotR | Mercer: una voce incontrata per strada |
| Orrore | Salvatore, caso ricomposto | Casa di Davide: la fede messa alla prova |
| Cerimonia / rito | Casa di Davide, LotR | Game of Thrones: chi sorride e non dovrebbe |

La tinta non sostituisce il pilastro. Un arco di guerra contiene scene guidate da Casa di Davide o da Andor, e un'etichetta `(Salvatore lead)` resta corretta in un arco di qualunque tinta.

---

## 3. Correzioni alla bozza e allo scan

### Errori che avrebbero rotto qualcosa

| La bozza diceva | La verifica dice | Correzione |
|---|---|---|
| Cambiare l'etichetta `(Salvatore lead)` in `(Guerra / assedio)` | `misura_craft` smette di contarla e `togli_etichette_pilastri` non la toglie più: finirebbe stampata nel box. Provato su entrambe le funzioni | Le etichette restano come sono |
| Correggere «eight-pillar» e «R.A. Salvatore tone» in `campaign-coherence.md` r. 307 e 317 | Sono voci datate del changelog, che accetta solo aggiunte | Non si toccano; si aggiunge una voce nuova |
| La mappa rispetta la regola 2 (contrappunto uguale al dominante dell'arco vicino) | Vero solo per 01, 02, 03 e 04. Falso per 00, 05, 06, 07 e 08 | Mappa rifatta in §5 |
| L'esempio su Moradin lascia «intatto il canone» | Toglie la promessa di *Forza di Pietra*, l'Altare, il guardiano e i Cristalli Viventi | Esempio rifatto in §7 |
| La matrice d'esempio assegna +1 al morale, 2 tacche e una talpa nel consiglio | Nessuna fonte citata per questi effetti | La matrice contiene solo rimandi (§7) |

### Errori di misura o di indirizzo

| La bozza diceva | La verifica dice |
|---|---|
| Testo di Moradin: 104 parole | 76 |
| ADR-0147 ha scelto la lunghezza 8 a 1 | Il voto confrontava aperture con il box e senza box, non due lunghezze (MS-0235) |
| Sei file impongono la voce unica | Quattro: `rumblingstone-campaign/SKILL.md`, `campaign-coherence.md`, `narrative-style/SKILL.md` e `style-pillars.md`. In `editorial-standards.md` c'è solo una dicitura |
| `narrative-style/SKILL.md` non va toccato (lo diceva anche la v2 di questo piano) | Va corretto: la descrizione parla di «una voce» e la tabella dà la prosa al solo pilastro 1 |
| Tinte degli archi 00, 01, 03, 04 e 06 | La cronaca e il registro PX le smentiscono (§5) |
| `ricomposizione.md` r. 20 e `documento-ed-errore-fecondo.md` r. 223 da correggere | Assegnano i pilastri per tipo di scena, come il mixer. Restano |
| Hella morta in `state.md` e viva nel Giardino è una contraddizione | Sono due momenti diversi: la resurrezione è il prossimo beat da giocare, il Giardino è al Giorno 44 |
| `sistemi.toml` sta in `10-stand-alone/` | Il file è alla radice: `sistemi.toml` |

### Un difetto trovato lungo la strada

Le due funzioni che leggono le etichette dei pilastri non sono d'accordo:

| Etichetta | `misura_craft` la conta | La stampa la toglie |
|---|---|---|
| `(Salvatore lead)` | sì | sì |
| `(Game of Thrones lead)` | **no** | sì |
| `(Il caso ricomposto lead)`, `(Eco lead)` | **no** | **no** |
| `(lead: Andor …)`, la forma del *Drappo di Tarsilia* | **no** | **no** |

**La regola, confermata dal DM il 2026-12-28:** lo strumento conta tutte le etichette, la stampa finale le toglie tutte, il sorgente le conserva perché il DM possa controllare. L3 la realizza con una lista sola, letta da entrambe le funzioni: una forma nuova entra nel conteggio e nella pulizia insieme. Da qui nascono le due stampe di §3-bis. Oggi restano fuori dal conteggio, per esempio, le 4 etichette «Game of Thrones» scritte per esteso in ARC-07 e ARC-08 e tutte quelle del *Drappo*. Oggi la pulizia vale sia per il volume sia per il fascicolo della serata, e il controllo si può fare solo sul file `.md`.

**Quanto manca alla pulizia completa.** Ho passato alla funzione di stampa tutte le parentesi che contengono «lead», «support» o «pilastro» nei file di gioco. Negli archi 07, 08 e 09 le etichette dei pilastri vengono già tolte tutte. Restano le 11 del *Drappo*. Altre 13 parentesi restano a ragione, perché non sono etichette: «(support/buff)», «(Grande, sotto il pilastro)», «(Lead + 2 flankers)». L3 deve togliere le prime e lasciare le seconde.

Lo ripara il lotto L3. Le etichette del *Drappo* non si riscrivono: è lo strumento che deve riconoscerle.

---

## 3-bis. Due stampe: bozza e definitiva

Richiesta del DM del 2026-12-28. Oggi c'è un comportamento solo, quello che toglie le etichette.

| | Definitiva | Bozza |
|---|---|---|
| Come si chiede | non si chiede: è quella che esce senza opzioni | `--bozza` |
| Etichette dei pilastri | tolte tutte, in ogni forma | visibili, dove sono nel sorgente |
| Segno sulla pagina | nessuno | «BOZZA» su ogni pagina |
| Nome del file | quello di oggi | lo stesso, con `-BOZZA` in fondo |
| A chi va | tavolo, giocatori, corredo, rilascio | solo al DM |

```bash
python3 scripts/dm.py volume <manifest> --stampa            # definitiva
python3 scripts/dm.py volume <manifest> --stampa --bozza    # bozza
```

**Perché la definitiva è quella senza opzioni.** Se qualcuno dimentica l'opzione, l'errore produce un volume pulito. Al contrario, un'etichetta finirebbe in mano ai giocatori.

### Che cosa cambia nel codice

1. Il filtro si applica in due punti di `scripts/dmcore/testo.py`: `leggi_per_la_stampa` e `con_apertura`. Tutti e due ricevono un parametro `bozza`, falso se non detto. In bozza saltano `togli_etichette_pilastri` e nient'altro.
2. `export_booklet_typst.py`, `build_booklet_html.py` e `dm.py volume` ricevono l'opzione `--bozza` e la passano.
3. Il segno «BOZZA» sta nel tema Typst, letto con `sys.inputs` come le altre varianti di stampa, e nel foglio di stile dell'HTML.
4. `dm.py corredo` non ha l'opzione: ciò che va al tavolo è sempre definitivo. `--bozza` insieme a `--imposto` dà errore, perché una bozza non si piega in libretto.
5. In bozza il comando stampa a terminale quante etichette ci sono, pilastro per pilastro.

### Che cosa resta fuori anche dalla bozza

L'apparato, lo storico e le note `[INFERRED …]` hanno già le loro regole (ADR-0070, ADR-0069) e non cambiano. La bozza risponde a una domanda sola: quale etichetta è applicata a questo box.

### Come si prova

- Per ogni forma di etichetta, un test in bozza (resta) e uno in definitiva (sparisce). Le 13 parentesi che non sono etichette restano in entrambe.
- Sullo stesso volume, le etichette visibili in bozza sono quante ne conta `misura_craft` sul testo che va in stampa.
- Nel PDF definitivo la ricerca delle etichette trova zero. Il controllo entra in `validate_corredo.py --stampa`.
- Senza l'opzione, il PDF è uguale a quello di prima per tutti i volumi che non contengono il *Drappo*.

---

## 4. Le 8-12 righe: la misura

### La domanda

Allungare il box d'apertura lo migliora? Il materiale disponibile sono le 83 coppie di testi che il DM ha già votato alla cieca, più i box dei master. Ho guardato le coppie in cui un testo è più lungo dell'altro di almeno il 10%.

### I risultati

| Gruppo | Vince il più lungo | Intervallo al 95% |
|---|---|---|
| Tutte le coppie con lunghezza diversa | 12 su 17 (71%) | 47-87% |
| Testo più lungo fino a 60 parole | 3 su 4 | troppo pochi |
| Da 60 a 100 parole | 7 su 9 (78%) | 45-94% |
| Da 100 a 140 parole | 2 su 4 (50%) | 15-85% |
| Oltre 140 parole | nessuna coppia | nessun dato |

- L'intervallo generale comprende il 50%: la preferenza per il testo lungo **non è dimostrata**.
- Il vantaggio apparente sta sotto le 100 parole. Fra 100 e 140 è un pareggio, su quattro coppie.
- Quando il testo più lungo porta anche più dettagli sensoriali vince 8 volte su 10; quando non ne porta di più, 4 su 7. L'indizio è che conti il dettaglio e non la lunghezza, ma i casi sono pochi.
- Sedici-ventidue righe sono circa 185-255 parole, cioè 80-109 secondi a 140 parole al minuto (ritmo ipotizzato). Il testo più lungo mai votato ne ha 132: su quella misura il repo non sa niente.

### Dove siamo oggi

| | Righe | Parole |
|---|---|---|
| Le sette aperture di `sessione-notte-e-alba` | 8-9 | 88-111 |
| Limite già permesso | 12 | circa 139 |

Nessuna apertura usa più di 9 righe. Le righe da 10 a 12 sono permesse e non le ha mai provate nessuno.

### La decisione che ne segue

Il criterio era: allungare se la misura mostra un miglioramento, altrimenti restare alla forma consigliata. Il miglioramento non è dimostrato, quindi **si resta a 8-12 righe e il tetto non si alza, nemmeno per l'inizio d'arco**.

Per il primo box di un arco c'è spazio dentro la norma: può usare 10-12 righe (circa 115-140 parole), purché le righe in più portino un dettaglio dei sensi e non informazioni. Non serve un ADR.

### La prova che può cambiare la risposta (facoltativa)

1. Dieci coppie di aperture: una da 8-9 righe, una da 10-12, stessi fatti e stessa chiusa.
2. Ordine casuale e versioni non dichiarate, con `dm.py prosa cieco` (ADR-0093).
3. La versione lunga diventa il consiglio per l'inizio d'arco se vince almeno 9 volte su 10. Con una moneta succederebbe circa una volta su cento.
4. Solo dopo quel risultato avrebbe senso provare 16-22 righe e aprire `ADR-0202`.

### Se un giorno servisse `#leggi-epico`

Lo scan proponeva una classe di riquadro apposta per i box da 16-22 righe. Con il tetto a 12 non serve, e aggiungerla adesso metterebbe nel tema una funzione che nessuno chiama. L'avvertimento però è giusto: un testo che usa un comando assente dal tema non compila. Perciò, se la prova qui sopra e quella sulle 16-22 righe dessero ragione al box lungo, nello **stesso commit** entrano:

- la funzione in `scripts/typst/tema-rumblingstone.typ`, accanto a `leggi`, con il capolettera che il tema ha già;
- chi la scrive nel `.typ` (`export_booklet_typst.py`) e la forma equivalente in `build_booklet_html.py`;
- il tetto diverso in `misura_craft.py` e `validate_corredo.py`;
- la riga in `rumblingstone-editoria`, quella nel registro delle norme e `ADR-0202`;
- una prova di compilazione, il controllo di accessibilità del PDF (ADR-0129, ADR-0131) e il giudice dell'impaginazione (ADR-0187).

---

## 5. Mappa degli archi

Gli archi 00-06 sono **giocati**. La loro tinta si constata da ciò che ha fatto il tavolo, quindi non si aggiusta per far tornare una regola. Le fonti sono `campaign/lore/campaign-chronicle.md`, `campaign/REGISTRO-PX.md` (righe tra parentesi) e `plans/SOGGETTO-DISCESA-UNDERDARK-ARCHI-01-05.md`. I fatti vengono da lì; la tinta che ne ricavo è una deduzione, e quando la tabella entra in `state.md` va marcata INFERRED.

| Arco | Dominante | Contrappunto | Che cosa è successo | Certezza |
|---|---|---|---|---|
| 00 La Mano Rossa nella valle | **Guerra** | Orrore | ondate di hobgoblin, viverne e manticore (5-21); Traghetto di Drellin distrutto, Thorik muore e ritorna; i non morti di Castel Wrath | alta |
| Pre-arco 01 · Underdark e Tana | **Esplorazione** | Orrore | discesa, trappole, minotauri al porto e alla miniera, il Collezionista fugge (23-31) | alta |
| Pre-arco 02 · La torre fungina | **Orrore** | Esplorazione | cadaveri e spore, creature torturate, la torre da salire piano per piano, Zuggtmoy dietro una porta mai aperta (32-64) | alta |
| 01 La Miniera | **Esplorazione** | Orrore | portale a senso unico, golem di cristallo, cinque trappole, wight (65-73) | alta |
| 02 La Scala d'Ossa | **Orrore** | Esplorazione | il culto di Abbathor e lo scontro sul ponte; i miconoidi (75-77) | **bassa**: fonte scarna |
| 03 La Cittadella | **Esplorazione** | Indagine | sale devastate, affreschi con gli indizi sulla Corona, drow che cercano la stessa cosa, il retriever (74, 78-87) | media |
| 04 La Tomba di Belkram | **Orrore** | Cerimonia | cripta della cerebromorfosi (94), il verme in Artemis, il rifiuto dell'offerta di Lathander e Mask | alta |
| 05 La Stanza Runica | **Indagine** | Cerimonia | dodici rune da capire mentre la stanza cede; la prova spirituale di Thorik (97) | **media**: è un enigma, non un caso |
| 06 La Corona | **Cerimonia** | Orrore | la prova e l'incoronazione di Thorik (99), la morte di Hella; Belkram e le yochlol mezze illithid (98) | alta |
| 07 Forgia Eterna, in corso | **Esplorazione** | Orrore | esempio di `varieta-fra-archi.md` §5 | da §5 |
| 08 Hammerfist, preparato | **Guerra** | Indagine | famiglia di caso: l'impostore | **approvato dal DM il 2026-12-28** |
| 09 dopo Hammerfist, preparato | una tinta per ramo | la quota di §6.2 | la battaglia di Rethmar riporta la guerra al Giorno 43 (ADR-0164) | da §8 |

**Che cosa era sbagliato.** La bozza dava Esplorazione all'arco 00, che è l'assalto alla valle; Indagine alla Miniera, dove non c'è nessun caso; Politica alla Cittadella e alla Corona, dove il gruppo non tratta con nessuno; Esplorazione alla tomba in cui Artemis rischia di diventare un illithid. I due pre-archi mancavano del tutto.

**Che cosa si vede adesso.**

- **Regola 1** (mai due archi di fila con lo stesso dominante): rispettata lungo tutta la sequenza, pre-archi compresi.
- **Il difetto vero è un altro**: dal pre-arco 01 all'arco 04 si alternano solo Esplorazione e Orrore, per sei tratti di fila. La regola 1 non lo vede. Per il futuro la cura è già in calendario: Guerra con un'indagine dentro, poi un arco modulare.
- **Politica non è mai stata dominante** in dieci tratti. È il colore più fresco per un ramo di ARC-09.
- **Regola 2** (contrappunto uguale al dominante di un arco vicino): non la rispettano 00, 03, 04, 06, 07 e 08. Per gli archi giocati è un fatto da registrare. Per 08 il motivo è di mestiere: l'indagine è la cura che §2 indica contro la ripetizione tattica di un assedio.

La colonna «Riferimento di voce» della bozza sparisce. I pilastri si scelgono per scena, e una colonna per arco riporterebbe la voce unica con un altro nome.

### I moduli autoconclusivi

Stanno fuori dalla sequenza e dichiarano una loro tinta.

| Modulo | Sistema | Che cosa cambia |
|---|---|---|
| Il Giardino di Sale e Calce | 3.5 | niente in questo piano; livello dei PG in §9 |
| Il Giardino di Sale e Calce | PF1e | niente |
| L'Abbazia della Rotta Sicura | 3.5 | niente |
| Il Drappo di Tarsilia | PF1e | niente nel testo; L3 insegna allo strumento la sua forma di etichetta |

---

## 6. Modifiche file per file

### Da fare

| # | File | Intervento | Lotto |
|---|---|---|---|
| 1 | `skills/rumblingstone-campaign/SKILL.md` r. 94-96 | La voce passa a `rumblingstone-narrative-style`; restano i vincoli comuni | L1 |
| 2 | `skills/rumblingstone-campaign/references/campaign-coherence.md` r. 17-19 e 183-187 | «Tone Constraints (R.A. Salvatore profile)» diventa «Tone Floor». Il numero **§4 resta**: lo citano `narrative-style/SKILL.md`, `editorial-standards.md`, `style-pillars.md` e `living-world.md`. L'indice in testa si rigenera con `scripts/indice_references.py`. Una voce nuova nel changelog | L1 |
| 3 | `skills/rumblingstone-narrative-style/references/style-pillars.md` | Titolo di §1, introduzione, una riga *Voice* per pilastro, regola 2 della «Fusion discipline» (testi qui sotto). L'indice si rigenera | L1 |
| 3-bis | `skills/rumblingstone-narrative-style/SKILL.md` | Descrizione, ordine delle Fonti, tabella dei pilastri, rimando dalla tinta al mixer, esempio svolto, domanda 1 della checklist (testi qui sotto) | L1 |
| 3-ter | `skills/REGISTRO-NORME-EDITORIALI.md` | Riga nuova: «la voce segue il pilastro guida», non misurata da uno script; la verifica è la prova dell'etichetta coperta (regola G3) | L1 |
| 4 | `skills/rumblingstone-narrative-style/references/editorial-standards.md` r. 36 | «(regola Salvatore)» diventa «(pavimento sensoriale)» | L1 |
| 5 | `skills/rumblingstone-editoria/SKILL.md` r. 382-384 | Nota superata: `droplet` è già vendorizzato e usato in `tema-rumblingstone.typ` | L1 |
| 6 | `skills/rumblingstone-narrative-style/references/varieta-fra-archi.md` §2 e §5 | §2: la tabella tinta → pilastri di questo piano. §5: la tabella `§7.T` è la forma unica, e per gli archi giocati la tinta si constata | L2 |
| 7 | `campaign/state.md`, nuova sezione `### §7.T` | La tavolozza confermata dal DM | L2 |
| 8 | `scripts/misura_craft.py` | Opzione `--tavolozza`; etichette dei pilastri riconosciute tutte | L3 |
| 9 | `scripts/dmcore/testo.py` | La stessa lista di etichette, importata da un punto solo | L3 |
| 10 | `scripts/validate_norme_editoriali.py` r. 221-232 e `skills/REGISTRO-NORME-EDITORIALI.md` r. 101 | Oggi cerca `COLORE DOMINANTE`, mentre §5 prescrive la tabella `§7.T`. Si allinea alla tabella e la norma passa a misurata | L3 |
| 11 | `skills/rumblingstone-campaign/SKILL.md`, elenco delle fonti | Si aggiunge `campaign/state.yaml` per i fatti strutturati (ADR-0125): oggi la skill non lo nomina | L1 |
| 12 | `skills/rumblingstone-narrative-style/SKILL.md`, parte sugli echi | Una riga: su `main` un eco si scrive come condizione, «se il gruppo ha fatto X, allora Y; altrimenti Z» (ADR-0156). Oggi non c'è | L1 |
| 13 | `skills/rumblingstone-narrative-style/references/passate-redazionali.md` | Tre righe in testa: prima di revisionare si scrive in due giri, fatti e poi voce (§6-bis); poi chi rilegge elenca i fatti cambiati (§7-bis); un box che regge si lascia | L1 |
| 14 | `skills/rumblingstone-indagine/SKILL.md` r. 55 | Il rimando giusto per la lettura del combattimento (§6-ter) | L1 |
| 15 | `campaign/templates/state-blank.md` | Sezione `§7.T` vuota, perché un gruppo nuovo parta con la tavolozza da riempire | L2 |
| 16 | `export_booklet_typst.py`, `build_booklet_html.py`, `dm.py`, `testo.py`, tema Typst, `validate_corredo.py` | Le due stampe di §3-bis | L3-bis |
| 17 | `skills/rumblingstone-narrative-style/references/read-aloud-adulti.md` §1, con la riga nel registro delle norme | Regola «il box non anticipa»: un box o una battuta non dice ciò che una scena dopo rivela o che i PG possono guadagnarsi. Non ripete nemmeno ciò che il master consegna poche righe più avanti. Può dare il pericolo che si sente già e un vuoto dichiarato (§6-quinquies) | L1 |
| 18 | lo stesso file, §1 e §7, con la riga nel registro | Regola «da qui arriva?»: ogni cosa descritta si deve poter vedere, sentire o odorare dal punto in cui stanno i PG, con le distanze, le altezze, la luce e l'aria scritte nel master. Suoni e odori entrano se la scena li ha (§6-quinquies) | ✅ scritta il 2026-12-28, chiesta dal DM prima di L1 |
| 19 | `skills/rumblingstone-narrative-style/references/italiano-nativo.md` §2 e §8, con la riga nel registro | Regola «niente modi di dire inventati»: un'immagine che sembra un proverbio deve esistere in italiano o capirsi al primo ascolto. Esempi veri: «posate i piedi e non il carico», «vi si siederà sulle spalle» (§6-quinquies) | ✅ scritta il 2026-12-28, chiesta dal DM prima di L1 |
| 20 | `scripts/misura_craft.py`, opzione `--anticipazioni` | Il controllo provato in `misura_anticipazioni.py` entra nello strumento, come avviso | L3 |

### I testi

**1 · `rumblingstone-campaign/SKILL.md`**

Prima:

> 4. tono: R.A. Salvatore (crescita lenta, dettaglio sensoriale, posta interiore, costo morale; niente camp, anacronismi, gergo moderno), lo strato di prosa dei nove pilastri di `../rumblingstone-narrative-style/`.

Dopo:

> 4. tono: il pavimento comune di `campaign-coherence.md` §4 (crescita lenta, dettaglio sensoriale, posta interiore, costo morale; niente camp, anacronismi, gergo moderno). La voce della scena la dà il pilastro guida, scelto in `../rumblingstone-narrative-style/`.

**2 · `campaign-coherence.md` §4**

Prima:

> The Salvatore profile below is the **prose floor**; the full narrative voice is the nine-pillar mix […]

Dopo:

> The constraints below are the **tone floor** for every scene, whatever its lead pillar; the voice comes from the nine-pillar mix […]

L'elenco dei *do* e *do not* che segue resta com'è.

**3 · `style-pillars.md`, titolo e introduzione**

| Prima | Dopo |
|---|---|
| `## 1. R.A. Salvatore — the prose voice` | `## 1. R.A. Salvatore — the body in the scene` |
| «one consistent voice that has metabolized these sources, not a collage of impressions» | «one sensory floor and one lead voice per scene, never a collage of impressions» |

**3 · `style-pillars.md`, le righe *Voice***

Una per profilo, dopo *Take*. Il file è in inglese e le righe lo seguono; la prosa che ne esce resta italiana.

> 1 · **Voice**: close to one body. Active verbs, short sentences in the clash and longer ones in the breath after it. What the muscles know comes before what the mind says.
>
> 2 · **Voice**: wide and unhurried. The place is the subject of the sentence; the time scale is older than the speaker. Coordinated clauses, plain nouns, one inversion at most. The eye moves from far to near.
>
> 3 · **Voice**: grave and bare. Main clauses joined by «e», few adjectives. Hands, thresholds, oil, blood, bread: the sacred shows in an object or a gesture. What is not answered stays unanswered.
>
> 4 · **Voice**: dry and exact. Procedure in order: who does what, with which tool. No adjective judges. The feeling sits in the one gesture that breaks the routine.
>
> 5 · **Voice**: courteous surface. Attention to seats, hands, who speaks first and who stops eating. The threat is a polite sentence. The narrator does not say who is lying.
>
> 6 · **Voice**: spoken. The NPC's own cadence, register and one gesture. Boxes are present tense and end on something the players can act on.
>
> 7 and 8 · **Voice**: none of their own. They decide what returns and how the quest is built; when one leads, the sentence takes the voice of its first tone support, or the sensory floor if there is none.
>
> 9 · **Voice**: objects described with technical precision and no gloss. In the montage, short accelerating sentences. In a document, the voice is its author's, omissions included.

**3 · `style-pillars.md`, regola 2**

Prima:

> 2. The **prose voice is always Salvatore**: other pillars change structure, stakes, and content, never the sentence-level style.

Dopo:

> 2. The **sensory floor is always there**: one concrete physical detail per paragraph, whatever the pillar. Cadence, syntax and register follow the **lead pillar** of the scene. Read-aloud ceilings and `italiano-nativo.md` apply to every voice.

**3-bis · `narrative-style/SKILL.md`**

| Punto | Prima | Dopo |
|---|---|---|
| Descrizione | «Fonde nove pilastri in una voce:» | «Nove pilastri, uno guida la scena e le dà la voce:» (da 923 a circa 940 caratteri, limite 1024, ADR-0195) |
| Fonti, punto 2 | «This file — pick the pillar mix for the scene type» | «`references/varieta-fra-archi.md` §2 and the arc palette in `state.md` §7.T, if declared; then this file: pick the pillar mix for the scene type» |
| Tabella, pilastro 1 | «Prose voice: sensory detail, combat as choreography, internal monologue, moral cost» | «The body in the scene: combat as choreography, internal monologue, moral cost. Its sensory detail is the floor of every scene» |
| Dopo il mixer | niente | «The lead pillar also sets the **voice** (`style-pillars.md`, line *Voice*). The arc palette suggests which leads recur; it never overrides this table.» |
| Esempio svolto | «Salvatore prose + Critical Role direction (declared)» | «declared as Salvatore + Critical Role: study its structure; the voice of a new scene comes from its own lead» |
| Checklist, domanda 1 | «Which pillar leads this scene?» | la stessa, più: «Cover the label and read the box aloud: could you still name the lead? If not, the label is decoration.» |

Il mixer e i nove numeri non cambiano: nessuna etichetta nei master diventa sbagliata.

### Da non fare

- `rumblingstone-indagine/`: i due rimandi a Salvatore concordano con il mixer. Si corregge solo una riga d'indice (§6-ter). L'«Osservazione Tattica» della bozza è una regola diversa dalla «lettura del combattimento» e passa al piano dell'indagine (§6-ter, punto 5).
- `rumblingstone-module-standard/SKILL.md`: la matrice delle scelte si prova prima su un master nuovo (§7). Diventa norma solo se serve al tavolo (regola G3). Vale lo stesso per i modelli di area in `campaign/templates/`: il segnaposto arriva insieme alla norma, non prima.
- I «4 Strati» della prima stesura: sono i nove pilastri raggruppati in altro modo. Averli tutti e due darebbe due classificazioni della stessa scena. Le loro domande utili sono in §7.
- Un secondo script `misura_drammaturgia.py`: cercherebbe `#leggi` nei file `.md`, dove i box non hanno quella forma, e ne troverebbe zero. `misura_craft.py` ne vede 36 in `ARC07-DEF-1` e 26 in `ARC08-DEF-1`.
- Una regola nuova contro i dialoghi che spiegano la trama: c'è già in `read-aloud-adulti.md`, alla voce «Esposizione travestita da dialogo».
- `session_recap.py` e i documenti che descrivono i recap come «tono Salvatore»: il mixer assegna davvero quel pilastro ai recap. Nel codice non c'è un selettore di tono, quindi cambiare la descrizione non cambierebbe il risultato.

---

## 6-bis. Contro il traduttese e contro la prosa piatta

Le norme ci sono già: `italiano-nativo.md` (calchi, dislocazioni, periodo lungo contro frase corta, tic) e `read-aloud-adulti.md` §2 e §2-ter (lunghezze variate, che cosa non togliere). Quello che mancava a questo piano era il collegamento con le voci nuove. Senza, le righe *Voice* possono peggiorare le cose: sono in inglese e chiedono «short sentences» e «dry and exact». Prese alla lettera producono frasi brevi, tutte soggetto-verbo-oggetto, che suonano tradotte.

### Che cosa dice la misura di oggi

| Misura sui box | Risultato | Che cosa indica |
|---|---|---|
| Parole per frase, per pilastro guida (163 box con etichetta di guida e almeno tre frasi, nei DEF di ARC-07 e ARC-08) | Salvatore 14,9 · LotR 15,8 · Casa di Davide 15,3 · Andor 14,5 · Mercer 12,8 | il pilastro spiega il 5% delle differenze, e uno scarto così esce anche per caso una volta su cinque: su questo punto le voci sono **indistinguibili** |
| Box senza un «c'è» presentativo né una dislocazione (`misura_craft --costrutto-italiano`) | 366 su 629, il 58% | l'italiano è corretto, ma poco parlato |
| Tic e calchi noti (`validate_prosa.py` su `ARC07-DEF-1`, `ARC08-DEF-1` e `ARC08-DEF-2`) | nessuno oltre soglia | il problema rimasto è la cadenza uguale, che un controllo sui calchi non vede |

La lunghezza della frase è un solo aspetto della voce, quindi la prima riga è un indizio e non una prova. Lo script è `misura_voce_per_pilastro.py`, in `plans/esperimenti/riforma-drammaturgia-2026-12-28/`.

### L'ordine di lavoro

1. **Un pilastro solo dà la voce.** I sostegni cambiano posta e contenuto, mai la frase. È questo che impedisce il miscuglio di stili dentro un box.
2. **`italiano-nativo.md` si legge prima di scrivere** (ADR-0025). Si scrive pensando in italiano, e la riga *Voice* non si traduce.
3. **Si applica la *Resa***, la riga italiana qui sotto.
4. **Si controllano i tetti** del read-aloud, che vincono su tutto.
5. **Si leggono i box di fila**, a voce alta: due con lo stesso attacco o la stessa chiusa si rifanno.

### Due giri di scrittura, mai insieme

Statistiche, CD, mappa e prosa scritte nello stesso giro si rubano attenzione, e di solito ci rimette la prosa.

| Giro | Che cosa si carica | Che cosa si scrive | Quando si chiude |
|---|---|---|---|
| 1 · Fatti | canone, regole, `rumblingstone-module-standard` | struttura, blocchi statistiche, CD, uscite, conseguenze. Al posto di ogni box, un elenco: che cosa si vede, si sente, si può fare | sezioni complete, numeri verificati |
| 2 · Voce | `rumblingstone-narrative-style`, `italiano-nativo.md`, `read-aloud-adulti.md`, glossario | i box e le battute, uno per uno, dall'elenco | `ciclo_prosa.py misura` e lettura ad alta voce |

Nel secondo giro **non si cambia un numero né un fatto**: se serve, si torna al primo. L'elenco del primo giro non resta nel master: `misura_fedelta_nli.py` lo confronta con il box, poi si toglie. Le tre passate di `passate-redazionali.md` vengono dopo e servono a rivedere, non a scrivere. La catena resta quella di `dm.py prosa` (ADR-0101).

### Le righe *Resa*

Entrano in `style-pillars.md` subito sotto *Voice*, in italiano. Gli esempi mostrano la cadenza e non sono testo di gioco.

| # | Resa in italiano | Cadenza |
|---|---|---|
| 1 Salvatore | Il verbo può venire prima del soggetto quando arriva il colpo. Dopo, un periodo lungo con le sue subordinate | «Cede il ginocchio, poi lo scudo. E mentre cerchi l'aria ti accorgi che quello di prima, il piccolo, non lo vedi più.» |
| 2 LotR | «C'è», «si vede», relative che allargano lo sguardo. Il periodo si prende il suo tempo | «C'è una scala che scende dove la montagna era già vecchia, e i gradini li hanno consumati piedi più piccoli dei vostri.» |
| 3 Casa di Davide | Frasi unite da «e», passato prossimo, un oggetto in primo piano | «Il pane lo ha spezzato lei, e il pezzo più grande è rimasto sul piatto.» |
| 4 Andor | «Si» impersonale e dislocazione: conta il lavoro, chi lo fa viene dopo | «I nomi li scrive il più giovane. Si comincia dai feriti, perché quelli possono ancora correggere.» |
| 5 Game of Thrones | Cortesia piena, condizionale, la frase che si ferma prima di dire troppo | «Il vino ve lo farei assaggiare volentieri. Dopo di voi, s'intende.» |
| 6 Mercer | Parlato vero: riprese, diminutivi, frasi lasciate a metà | «Il ponte? Il ponte regge, regge… a passarci in due, magari no.» |
| 9 Caso ricomposto | Il nome esatto della cosa. Nel montaggio anche frasi senza verbo, sempre più corte | «La cera, sul bordo. Il guanto, uno solo. La porta che dall'interno non si chiude.» |

I pilastri 7 e 8 non hanno *Resa*, perché non hanno una voce propria.

### Che cosa non si fa per «asciugare»

Lo dicono i voti alla cieca del DM (`read-aloud-adulti.md` §2-ter): i dettagli dei sensi restano, la chiusa enfatica resta, il monologo resta un blocco. Spezzare le subordinate non migliora da solo: in 11 confronti su 12 ha vinto la versione che ne aveva di più.

Nessuna di queste misure diventa una soglia (ADR-0036). Dicono dove guardare, e alla fine decide il voto alla cieca del DM.

---

## 6-ter. La parte alla Sherlock Holmes

C'è, ed è entrata il 25 agosto con il nono pilastro. Non si trova cercando il nome perché la skill lo evita di proposito: le fonti insegnano il mestiere e non si citano nella finzione. Ho cercato in tutte e diciotto le skill.

| Che cosa | Dove |
|---|---|
| Il pilastro della deduzione | `style-pillars.md` §9, dove compare l'unico «Holmes» |
| Il montaggio che ricompone il caso | `rumblingstone-indagine/references/ricomposizione.md` §3 |
| I congegni, il trucco del prestigiatore, l'indizio in piena vista | `congegno-e-enigmi.md` §4, §5 e §8 |
| Gli indizi a più porte e le famiglie di caso | `nodi-e-sei-porte.md`, `famiglie-di-caso.md` |
| Dedurre senza avere i gradi: Acume, Perizia, Metodo | `registro-e-ricompense.md` §1-3, ADR-0022 |
| **Il colpo previsto prima di tirare** | `registro-e-ricompense.md` §5, «la lettura del combattimento»: 2 Acume, prima dell'iniziativa, il giocatore descrive e sceglie un vantaggio |

### Che cosa manca davvero

1. **L'indice manda al file sbagliato.** `rumblingstone-indagine/SKILL.md` r. 55 dice che il combattimento pre-letto è in `ricomposizione.md`, che non ne parla. Va indicato `registro-e-ricompense.md` §5. Si corregge in L1.
2. **Nessuno la usa.** La parola «Acume» non compare in nessun file degli archi, dei moduli autoconclusivi o di `campaign/`. La norma esiste solo nella skill. ARC-08 ha un contrappunto d'indagine, quindi è il primo posto dove provarla: un indizio sull'impostore dà Acume, e l'Acume si spende nello scontro con lui.
3. **I vantaggi sono quasi tutti numerici** (+2 a colpire, il round di sorpresa, la fascia di CA). Proposta per `PIANO-INDAGINE-E-DEDUZIONE`, che è ancora aperto: una quarta scelta, «so che cosa sta per fare». Il DM dichiara la prima azione dell'avversario, e il gruppo si prepara. È una regola nuova, approvata dal DM il 2026-12-28 (D6).
4. **Manca la forma al tavolo.** Tre battute: il giocatore dice che cosa ha notato, dice che cosa farà, poi si tira. La sequenza la racconta il giocatore, perché il box non decide mai per un PG. Se il dado smentisce il piano, il DM descrive il punto esatto in cui la lettura era sbagliata.
5. **L'osservazione gratuita si era persa.** Le prime stesure prevedevano, negli scontri importanti, tre dettagli fisici da notare: uno dato a tutti all'inizio del primo round, due con una prova. La quarta revisione l'aveva confusa con la lettura del combattimento, che è un'altra regola:

| | Osservazione | Lettura del combattimento |
|---|---|---|
| Quando | primo round | prima dell'iniziativa |
| Costo | niente per il primo dettaglio, una prova per gli altri due | 2 Acume |
| Chi | tutto il tavolo | un PG |
| Che cosa dà | un fatto della stanza o dell'avversario da sfruttare | un vantaggio per chi legge |

Il primo dettaglio concorda con la norma che c'è: in `nodi-e-sei-porte.md` il fatto «si dà a chi guarda» e non si tira. La prova grezza di Intelligenza o Saggezza, CD 15, per gli altri due è invece una regola nuova. Non cresce con il livello: con +2 riesce il 40% delle volte, con +5 il 55%. Se vada bene lo dice il tavolo. Va nel piano dell'indagine insieme alla quarta scelta (approvate tutte e due, D6).

---

## 6-quater. Lo scontro che non si vince

**Approvato dal DM il 2026-12-28 (D5).** Le skill hanno solo dei confini. `npc-villain-boosting` ammette un incontro oltre APL+4 se è annunciato e ha un'uscita; `rumblingstone-module-standard` vieta la sconfitta gratuita. Nessuna dice come si costruisce una scena in cui il nemico è schiacciante e arriva comunque.

L'idea da prendere da *Rogue One*: **il nemico è inevitabile, l'esito no.** Nessuno batte quello che avanza nel corridoio. Si decide se i piani escono dalla porta. Se invece fosse già scritto che i PG perdono, sarebbe una scena raccontata con i dadi in mano.

### Il formato, in otto punti

1. **L'obiettivo non è uccidere.** Consegnare, chiudere, tenere fino a, far uscire qualcuno. Si dice in una frase, prima dell'iniziativa.
2. **La potenza si vede prima.** Il nemico fa qualcosa, a qualcun altro, che al tavolo toglie ogni dubbio.
3. **Avanza a scadenze visibili.** Ogni round si sa dove sarà il prossimo. Lo si può rallentare, e rallentarlo costa.
4. **L'uscita c'è sempre**, e si restringe. Chi vuole andarsene può farlo fino all'ultimo.
5. **L'obiettivo va a pezzi.** Tre o quattro passi, e ognuno riuscito resta riuscito anche se il gruppo cade o scappa.
6. **Ogni PG ha qualcosa da fare** che non sia tirare per colpire.
7. **Il sacrificio lo sceglie il giocatore.** Il modulo non lo chiede e non lo premia più della fuga. La regola della casa *Hero's Last Stand* copre già l'ultimo gesto.
8. **Il mondo se ne ricorda.** Una riga nell'Echo Ledger: chi è vivo grazie a quel passo, e chi lo sa.

### I paletti

- **Una per arco al massimo**: la seconda toglie peso alla prima.
- **I numeri si dichiarano.** Oltre APL+4 servono l'annuncio, l'uscita e la riga `Boost log:`.
- **Guida Andor**, per il costo e il sacrificio senza testimoni; **sostiene Salvatore**, per il corpo nello scontro. Non è un decimo pilastro.
- **Nessun nome preso in prestito** nella finzione.

### Dove provarlo

ARC-08 ha già i pezzi: in `ARC08-DEF-2` il Giorno 3 porta il soffio del drago e la ritirata nella montagna, con un numero di round contato. Quel master non si riscrive. Lo si usa come riferimento, e il formato completo si prova in `ARC08-DEF-3`. L'alternativa è Rethmar, dove però la battaglia finale ha già molto da reggere.

La norma va in una riga del mixer di `narrative-style/SKILL.md`, in una sezione di `sviluppo-degli-incontri.md` e nel registro delle norme. I punti 1, 4 e 5 si possono cercare con uno strumento; gli altri li giudica il playtest.

---

## 6-quinquies. Tre controlli nati dal giudizio del DM

Il 2026-12-28 il DM ha bocciato la battuta di Moradin, che anticipava e suonava tradotta, e ha notato che dalle piattaforme l'oceano di roccia non si può vedere. Gli strumenti del repo non avevano segnalato niente. Ogni difetto diventa una regola, con la misura che ha retto alla prova.

| Controllo | Chi lo fa | Che cosa ha dato la prova | Che peso ha |
|---|---|---|---|
| **Il box non anticipa** | script: cerca nei box i luoghi e i personaggi che la riga «In scena» presenta solo in una scena dopo | testo vecchio 2 segnali, tutti e due giusti; testo nuovo 0; altri sette master 2 segnali, falsi tutti e due | avviso, mai errore |
| **Da qui arriva?** (vista, suono, odore) | lettore a freddo con la scheda del luogo: distanze, altezze, luce, aria | l'oceano è impossibile per 3 lettori su 3; nel testo nuovo nessun rilievo. Provata solo la vista | domanda fissa a chi rilegge |
| **Lo direbbe un italiano?** | lettore a freddo che copia le frasi innaturali, poi il DM | «posate i piedi e non il carico» trovata da 2 su 3; «vi si siederà sulle spalle» da nessuno | aiuta, ma decide l'orecchio del DM |

**I limiti.** Lo script vede solo i master che hanno la riga «In scena», e solo i nomi di più parole. Con tutti i nomi i segnali sui master di oggi salgono a 27, quasi sempre luoghi che i PG hanno già davanti («mura», «sala»). Non ha visto «Tempio di Mithral», perché nessuna riga «In scena» lo riporta. La prova è su un arco e mezzo, e lo script è stato scritto guardando gli stessi testi: L3 lo riprova su `ARC08-DEF-3`.

**Quando si fanno.** Fra il giro dei fatti e quello della voce (§6-bis) si guardano i primi due, perché dipendono dai fatti. Il terzo si fa alla fine, a voce alta.

1. **Prima:** che cosa sanno già i PG a questo punto, e che cosa consegna il master nelle righe subito dopo?
2. **Dove:** dalla posizione dei PG, che cosa si vede, che cosa si sente e che odore arriva? Una cosa nascosta, muta e senza odore non entra nel box.
3. **Dopo:** quale scena mostra già questa cosa? Se ha un box suo, resta lì.
4. **Voce:** ogni frase, letta forte, la direbbe un italiano?

Testi, domande e risposte sono in [ESITO.md](esperimenti/riforma-drammaturgia-2026-12-28/ESITO.md), «Quarto giro».

---

## 7. Esempi

### Esempio 0: tre voci che i master hanno già

Servono da riferimento per le righe *Voice*. Sono box esistenti e non si toccano.

> **LotR**, `ARC07-DEF-4`, la fortezza da lontano. *A ovest, fra i tronchi, si vedono le torri di una fortezza che conoscete, più basse di come le ricordate. Più in là, verso sud, i fuochi dell'orda cominciano ad accendersi uno alla volta, e non finiscono. Sopra le mura gira un'ombra con le ali. Fa un cerchio lento, poi un altro, e non scende.*

Il soggetto è il luogo, e il tempo è più lungo di chi guarda.

> **Casa di Davide**, `ARC08-DEF-1`, la Porta Interna. *[…] Sopra l'arco c'è una targa di bronzo nera di fumo, così nera che le lettere sono solo ombre. Qualcuno l'ha lucidata in un angolo, una volta, e ha smesso.*

Il sacro sta in un gesto interrotto, e nessuno lo spiega.

> **Andor**, `ARC08-DEF-2`, i giganti. *[…] Giù, al gomito della strada, il gigante si pulisce le mani sul petto e si china di nuovo. Che fate?*

La violenza è un lavoro, con i suoi tempi.

### Esempio 1: un box che resta com'è

`ARC08-DEF-1`, «le mura, di notte», etichetta compresa:

> **Read-aloud (Salvatore lead) — le mura, di notte.** *Prima arriva l'odore. Non di fumo: di sudore vecchio, di cuoio non conciato, di bestie tenute insieme dalla fame. Poi il suono, un basso che non si interrompe mai, come se la valle respirasse. Le vedette non vedono ancora niente. Ma il cane della guarnigione ha smesso di abbaiare, e non si muove dalla porta.*

Ha due sensi, nessun conteggio e una chiusa sospesa. La paura passa dal cane.

### Esempio 2: tre testi riscritti e provati

Moradin, il contratto di Artemis e il ritorno alla Sala, prima e dopo, sono in [ESITO.md](esperimenti/riforma-drammaturgia-2026-12-28/ESITO.md). Il candidato di Moradin delle revisioni precedenti (70 parole) è scartato: perdeva «ostacoleranno», «ho preparato» e «incontrerete».

Togliere del tutto i Cristalli, come faceva la bozza, è una scelta di gioco diversa: li trasforma in una scoperta. Il DM l'ha presa dopo il terzo giro: nel Moradin approvato i Cristalli non ci sono.

### Esempio 3: la matrice delle scelte, con soli rimandi

Sta fuori da `<!-- apparato -->`, altrimenti la stampa la cancella (ADR-0070). Non contiene numeri propri: dice dove sono scritti. Ogni riga risponde a una domanda:

- **Intervento riuscito**: che cosa guadagnano, e quale debito o nemico nuovo si portano dietro.
- **Esito predefinito**: che cosa si salva e che cosa brucia se va male o va a metà.
- **Non-scelta**: quale orologio avanza se nessuno interviene, e dove se ne vede la conseguenza, di solito uno o due archi dopo. In un modulo autoconclusivo si vede entro il modulo.


| Esito | Condizione | Dove sta la conseguenza |
|---|---|---|
| Intervento riuscito | I PG uccidono Fauci di Palude a Hammerfist | un drago in meno a Rethmar: `campaign/state.md` §2.3 |
| Esito predefinito | Fauci fugge gravemente ferito sotto i 112 pf | assente da Rethmar: `ARC08-10-ESITI-E-CONTINGENZE.md` §4 |
| Non-scelta | I PG non affrontano Fauci | da cercare in `ARC08-FRONTI.yaml`; se manca, lo decide il DM |

La terza riga è l'utilità dell'esercizio: obbliga a chiedersi che cosa succede quando il gruppo non fa niente.

### Esempio 4: la scheda di chi scrive

Una per master nuovo, dieci righe al massimo. È un appunto di lavoro, quindi sta nel file `APPARATO-…` o fra `<!-- apparato -->` e non si stampa. Con la matrice non si mescola: la scheda serve a chi scrive, la matrice a chi conduce.

| Voce | ARC-08, come esempio |
|---|---|
| Dominante e contrappunto | Guerra / assedio; Indagine |
| Che cosa cambia rispetto all'arco prima | da Esplorazione a Guerra: si smette di avanzare e si tiene una posizione |
| Congegno | famiglia di caso: l'impostore |
| Innesco in piena vista | il dettaglio dato gratis in una scena che parla d'altro: da scegliere nel master |
| Eco condizionale | se il gruppo ha fatto X in ARC-07, allora Y; altrimenti la situazione di base |
| Che cosa ricorda il luogo | un giuramento o una ferita, legati a un oggetto che si può toccare |
| Chi paga se i PG falliscono | un PNG con un nome e un desiderio suo |
| La scelta sporca | che cosa costa, e a chi, anche quando va bene |

Le ultime tre voci vengono dai «4 Strati» della prima stesura: sono buone domande anche senza la classificazione.

---

## 7-bis. La prova su ARC-07: che cosa ha cambiato nel piano

Cinque box di `ARC07-DEF-1` riscritti e fatti leggere alla cieca il 2026-12-28. Tabelle, testi e limiti in [ESITO.md](esperimenti/riforma-drammaturgia-2026-12-28/ESITO.md).

| Risultato | Conseguenza |
|---|---|
| Al primo giro il lettore sceglie il testo vecchio 4 volte su 5, perché la riscrittura ha spostato dei fatti | fra il giro della voce e la consegna, chi rilegge elenca i fatti cambiati; con un fatto cambiato il testo torna indietro (riga 13 di §6) |
| Rimessi i fatti, il nuovo vince 3 volte su 4 | i tre box vincenti vanno al voto del DM in L4; Moradin è poi bocciato e rifatto, quindi restano il contratto e il ritorno |
| Due box su cinque restano migliori com'erano | «tenere il vecchio» è sempre una risposta possibile |
| Il pilastro si riconosce in 2 box su 5, prima e dopo | la soglia di L4 (3 su 5) oggi **non è raggiunta**: L4 si gioca su box scritti da zero con le righe *Voice*, non ritoccati |
| Un lettore solo riconosce 1 controllo su 3 | la prova dell'etichetta si fa con almeno tre lettori e i box di controllo |
| Le misure automatiche non distinguono le versioni | restano una guardia contro i peggioramenti; il giudizio è di chi legge |
| Terzo giro: Moradin anticipa gli incontri perché lo fa il master, e il controllo sui fatti cambiati non lo vede | regola nuova alla riga 17 di §6; in L4 i lettori elencano anche i fatti futuri che danno per certi |
| Dopo il terzo giro il DM boccia la battuta di Moradin e trova un oceano che dal punto dei PG non si vede; nel quarto i lettori lo confermano con la domanda precisa | tre controlli in §6-quinquies; Moradin e l'orizzonte nuovi, approvati dal DM, sono nel master |
| Terzo giro: allungare a 8-9 righe vince in modo netto su un box solo, l'arrivo in un luogo nuovo | conferma D1: 8-12 righe per le aperture, gli altri box restano della loro misura |

## 8. Lotti e strumenti

### Perché un'opzione e non un plugin

ADR-0193 ammette in un plugin solo strumenti che usano la rete o un programma esterno. Il controllo della tavolozza legge una tabella con la libreria standard, quindi non passa il criterio. La via più corta è un'opzione di `misura_craft.py`, raggiungibile con `dm.py prosa misura --tavolozza`: nessuna azione nuova in `dm.py`. Eventuali rilevatori linguistici esterni vanno nel plugin `prosa_locale`, che c'è già.

### Che cosa fa `--tavolozza`

| Caso | Esito |
|---|---|
| Due archi di fila con lo stesso dominante | errore |
| Gli stessi due dominanti alternati per quattro archi o più | avviso (è il caso trovato in §5) |
| Tinta fuori dalle sei | errore |
| Contrappunto uguale al dominante dello stesso arco | errore |
| Regola 2 non rispettata | avviso, mai errore |
| Cella `?` | elencata come decisione aperta |
| Sezione `§7.T` assente | lo dice ed esce senza errore |

Con `--json` esce lo stesso contenuto per il registro delle misure. I numeri sono interi (ADR-0155). I box si leggono con `misura_craft.box_read_aloud()`, mai con una ricerca nuova.

### Che cosa ferma e che cosa avvisa

La distinzione dell'allegato è giusta: si ferma su ciò che è vero o falso, si avvisa su ciò che va giudicato.

| Ferma | Avvisa soltanto |
|---|---|
| Due archi di fila con lo stesso dominante | Due dominanti alternati per quattro archi o più |
| Tinta fuori dalle sei, o uguale al suo contrappunto | Regola 2 non rispettata |
| Etichetta di pilastro nel PDF definitivo | Box senza etichetta |
| Matrice delle scelte dentro `<!-- apparato -->`: la stampa la cancellerebbe | Echi pochi o assenti |
| Matrice presente ma senza la riga della non-scelta | Molti aggettivi astratti («antico», «oscuro», «terribile») |
| Box oltre 12 righe in un capitolo che va in stampa (c'è già in `validate_corredo.py`) | |

Sulla colonna di destra:

- **Echi e aggettivi non bloccano mai**, e questo piano non aggiunge cancelli sulla prosa (ADR-0146, ADR-0174). Oggi gli echi li conta `misura_craft` come congegno; gli aggettivi astratti sono descritti in `read-aloud-adulti.md` e nessuno li conta. Se si vorrà contarli, il numero servirà a scegliere quali box rileggere.
- **La mancanza della matrice non ferma**: per ora è una prova. Ferma solo la matrice scritta male.
- **La mancanza della tavolozza non ferma**, perché su `main` può non esserci.

### I lotti

I nomi dei modelli sono quelli della tabella di `rumblingstone-plans`.

**L1 · La voce segue il pilastro** (righe 1-5, 11-14 e 17-19 di §6, comprese 3-bis e 3-ter, e la riga *Resa* di §6-bis)
`[engine: Opus 5 · effort: alto · qualità: validate_skills.py e validate_norme_editoriali.py verdi; la ricerca di «always Salvatore», «tono: R.A.», «regola Salvatore», «prose voice» e «in una voce» in skills/ trova solo voci datate del changelog; nove profili su nove hanno la riga Voice, e i sette con una voce propria hanno anche la riga Resa; la descrizione resta sotto 1024 caratteri; ogni rimando a «coherence §4» porta ancora alla sezione giusta; il DM approva i testi di §6]`
Classe G: decide che cosa la norma impone.

**L2 · La tavolozza** (righe 6, 7 e 15)
`[engine: Opus 5, sessione principale · effort: xhigh · qualità: ogni riga di §5 cita la sua fonte; il DM approva il diff; regola 1 rispettata, pre-archi compresi]`
Classe K. Le scritture in `state.md` seguono ADR-0007: ramo di gruppo, diff confermato, mai su `main`.

**L3 · Il controllo** (righe 8-10 e 20)
`[engine: Sonnet 5 · effort: medio-alto · qualità: un test per ogni riga della tabella di --tavolozza; --anticipazioni dà 2 segnali sul testo vecchio di ARC07-DEF-1 e 0 su quello nuovo, e avvisa senza fermare; un test per ogni forma di etichetta di §3; i conteggi attuali di ARC-07 e ARC-08 non diminuiscono; ogni forma contata è anche tolta dalla stampa, e il sorgente resta identico; validate_norme_editoriali.py verde]`
Classe C. Si scrive su tavolozze di prova, quindi non aspetta L2. La norma diventa «misurata» nel registro solo quando la tabella esiste. I test nuovi entrano in `plans/copertura-ci-misura.json` con `copertura_ci.py --misura-da`, mai a mano (ADR-0171).

**L3-bis · Bozza e definitiva** (riga 16)
`[engine: Sonnet 5 · effort: medio-alto · qualità: le quattro prove di §3-bis verdi; un volume di ARC-07 compilato nei due modi e guardato dal DM; validate_booklets.py e validate_corredo.py --stampa verdi]`
Classe C. Viene dopo L3, perché usa la sua lista di etichette. Tocca `dm.py`, quindi lo fa `integratore-dm` e lo rivede `impaginatore`.

**L4 · Il pilota**
`[engine: Opus 5 · effort: alto · qualità: nessun fatto cambiato, per misura_fedelta_nli.py o per elenco di un lettore a freddo; ciclo_prosa.py misura non peggiora; nessun dettaglio dei sensi perso; le quattro domande di §6-quinquies hanno una risposta scritta per ogni box; due box di fila non hanno lo stesso attacco né la stessa chiusa; voto del DM sui due box rimasti e voto alla cieca su 3-5 coppie nuove; con l'etichetta coperta almeno tre lettori, e la maggioranza riconosce il pilastro guida in almeno 3 casi su 5, con i box di controllo contati a parte; il volume compila in bozza e in definitiva; validate_corredo.py --stampa verde]`
Classe G. La prima metà è quasi fatta: Moradin e l'orizzonte sono approvati, il contratto e il ritorno aspettano il voto (§7-bis). La seconda si fa dopo L1, su 3-5 box di `ARC07-DEF-1` guidati da un pilastro diverso da Salvatore e **scritti da zero** dall'elenco dei fatti: è il solo modo di vedere se L1 cambia la voce. Cita i sette passi del ciclo del master e dichiara quelli che salta (ADR-0075).
Non si tocca il giardino dei cristalli, che ha già vinto un voto cieco.
Si cronometra anche la revisione del DM, prima e dopo: è il solo modo di sapere se il lavoro automatico gli fa risparmiare tempo. Nessuna percentuale promessa in anticipo.

**L4-bis · Lo scontro che non si vince** (§6-quater)
`[engine: Opus 5 · effort: alto · qualità: gli otto punti del formato compilati su una scena vera; EL e Boost log dichiarati; dry-run di rumblingstone-playtest con almeno un esito in cui il gruppo ottiene l'obiettivo e uno in cui lo perde, tutti e due giocabili; validate_norme_editoriali.py verde]`
Classe G. Il formato è approvato (D5). La norma entra nella skill insieme alla prima scena che la usa (regola G3).

**L5 · I master nuovi**
`[engine: Opus 5 · effort: alto · qualità: ciclo completo di ADR-0075]`
**Non parte finché L4 non è verde e il DM non ha votato.** Se il voto boccia le voci nuove, L5 non si apre e L1 si annulla.
Nessuna riscrittura in blocco: gli archi 00-06 sono giocati, e il difetto di voce non giustifica di rifarli. La tavolozza e la matrice entrano nei master nuovi, a partire da `ARC08-DEF-3`, quando il loro piano li apre.

**Perché il pilota è ARC-07 e non ARC-08.** L'allegato consigliava di provare su un arco solo, ARC-08, prima di toccare `ARC07-DEF`. Il principio resta: una prova sola, piccola, e il resto aspetta. Il posto lo ha già scelto il DM (D2), e cambiano 3-5 battute, non il master. Per ARC-08 c'è una ragione in più per aspettare: livello del gruppo e scheda di Fauci hanno questioni aperte (§9).

### I nodi nel piano generale

| Lotto | Nodo | Dipende da | Milestone |
|---|---|---|---|
| Ingresso nel repo e prova su ARC-07 | R-386 | nessuno | continuo |
| L1 | R-387 | R-386 | continuo |
| L3 | R-388 | R-386 | v1.6.0 |
| L3-bis | R-389 | R-388 | v1.6.0 |
| L2 | R-390 | R-386 | continuo, ramo di gruppo |
| L4 | R-391 | R-387, R-389 | continuo |
| L4-bis | R-392 | R-387 | continuo |
| L5 | R-393 | R-391 | continuo |
| Le due regole di D6, nel piano dell'indagine | R-394 | R-386 | continuo |
| Il piano sulle incoerenze di canone (§9) | R-395 | R-386 | continuo |

L3 e L3-bis stanno su v1.6.0 «Interfaccia del DM» perché cambiano ciò che il DM vede e comanda: `--tavolozza` e `--bozza`. Gli altri sono `continuo`, perché la qualità della prosa non deve fermare un rilascio (ADR-0177). Alla chiusura, ogni lotto scrive la sua riga in `plans/REGISTRO-LOTTI.md`.

**Ordine:** L1 e L3 possono andare in parallelo. L3-bis viene dopo L3. L4-bis viene dopo L1 e non blocca gli altri. L2 parte quando il DM conferma il diff sul ramo di gruppo; le tinte 02, 03 e 05 sono le più incerte. L4 viene dopo L1 e L3-bis. L5 viene dopo L4.

### Le caselle

- [x] Piano nel repo e prova su ARC-07 (R-386)
- [ ] L1 · La voce segue il pilastro (R-387)
- [ ] L2 · La tavolozza (R-390)
- [ ] L3 · Il controllo (R-388)
- [ ] L3-bis · Bozza e definitiva (R-389)
- [ ] L4 · Il pilota (R-391)
- [ ] L4-bis · Lo scontro che non si vince (R-392)
- [ ] L5 · I master nuovi (R-393)
- [ ] Le due regole di D6 in `PIANO-INDAGINE-E-DEDUZIONE` (R-394)
- [ ] Il piano sul canone (R-395)

---

## 9. Che cosa passa al piano sul canone

| Punto | Che cosa si legge oggi | Stato |
|---|---|---|
| Fauci di Palude, scheda | Drago nero Vecchio, GS 16, versione A del DM del 2026-12-01 (`Bestiario/villain/Fauci_di_Palude.md`); `state.md` r. 189 dice ancora «Black adult» | da allineare |
| Fauci di Palude, fuga | sotto i 112 pf, canone del 2026-11-15; `state.md` r. 221-222 dice 50 | da allineare |
| Fauci di Palude, piano | `R-040` descrive il GS 16 come proposta non ancora su `main`, mentre la scheda su `main` lo riporta | da chiarire |
| Livello dei PG | Il Giardino, al Giorno 44, li vuole al 13°; `state.md` li porta al 14° all'arrivo a Hammerfist, Giorno 19 | decide il DM |
| Archi 07 e 08 | `campaign-story-arcs.md` li dà «Done»; `state.yaml` dice 07 in corso e 08 non giocato | da allineare |
| Livelli di partenza | lo stesso file parte da livelli più bassi; la cronaca dice 8°, DM del 2026-10-23 | da allineare |
| Il capo della Scala d'Ossa | «necromante nano» in `campaign-story-arcs.md`, chierico duergar di Abbathor nella cronaca; GS 11 nella cronaca, 12 nel registro PX (77) | decide il DM |
| Regiarix | GS 13 adulto contro GS 9 giovane adulto, canone del 2026-11-15 | da allineare |

`state.md` è generato in parte da `state.yaml`: prima di correggere si guarda quale dei due è la fonte della riga.

---

## 10. Decisioni del DM

<!-- decisioni-dm: RIFORMA-DRAMMATURGIA -->

| # | Lotto | Domanda |
|---|---|---|
| ~~D1~~ | L1 | ✅ **Decisa il 2026-12-28.** Lunghezza del box d'apertura: la misura non dimostra un miglioramento, si resta a 8-12 righe. Il primo box d'arco può usarne 10-12 |
| ~~D2~~ | L4 | ✅ **Decisa il 2026-12-28.** Il pilota si fa su 3-5 battute di `ARC07-DEF-1` |
| ~~D3~~ | L2 | ✅ **Decisa il 2026-12-28.** Le tinte degli archi 00-06 si ricavano dalla cronaca (§5). Restano incerte 02, 03 e 05 |
| ~~D4~~ | L2 | ✅ **Decisa il 2026-12-28.** ARC-08: guerra, contrappunto indagine, famiglia «l'impostore» |
| ~~D5~~ | L4-bis | ✅ **Decisa il 2026-12-28.** Lo scontro che non si vince è un tipo di scena, uno per arco al massimo, prima prova in `ARC08-DEF-3` |
| ~~D6~~ | R-394 | ✅ **Decisa il 2026-12-28.** Quarta scelta «so che cosa sta per fare» e osservazione gratuita del primo round, nel piano dell'indagine |
| ~~D7~~ | L3-bis | ✅ **Decisa il 2026-12-28.** Bozza con le etichette, definitiva senza (§3-bis) |

<!-- eco: RIFORMA-DRAMMATURGIA 2026-12-28 -->
- **Decise**: D1, D2, D3, D4, D5, D6 e D7, più l'approvazione del piano e il suo ingresso nel piano generale.
- **Decisi anche i testi**: Moradin e l'orizzonte nuovi, approvati il 2026-12-28 e messi in `ARC07-DEF-1`.
- **Aperte**: il voto del DM sul contratto di Artemis e sul ritorno alla Sala, che è parte di L4.
- **Cambiate**: nessuna.
- **Dedotto da me**: le tinte di §5; la collocazione in un'ondata nuova, le milestone dei lotti e il nodo sul canone; la seconda metà di L4 su box scritti da zero, nata dai risultati della prova.

---

## 11. Le conseguenze

**Quello che si paga.** Togliere la voce unica rende la prosa meno uniforme, ed è l'effetto cercato. Il rischio è una scena che imita il suo pilastro: lo limitano il pavimento sensoriale, i tetti dei box e il divieto di parodia già scritto nella skill. Se il voto di L4 dà torto alla modifica, si torna indietro annullando L1.

**Quello che resta scoperto.** Lo strumento vede se la tinta è dichiarata e se ruota. Se l'arco giocato aveva davvero quel colore lo dice solo il tavolo.

**Il rischio dello scontro impossibile.** Se l'annuncio non arriva, il tavolo combatte fino in fondo e muore. Per questo i punti 1, 2 e 4 sono obbligatori e il dry-run li prova per primi.

**Quello che non è stato verificato.** `validate_skills.py` e `validate_state.py` non partono su questa macchina perché manca PyYAML: vanno eseguiti prima di L1. Mancano anche `transformers` e `torch`, che servono a `misura_fedelta_nli.py`: L4 si fa dove ci sono, altrimenti la fedeltà la controlla una persona e il lotto lo dichiara. La voce per pilastro non ha ancora una prova a favore (§7-bis).

---

## Appendice A: rifare la misura di §4

Lo script è `misura_lunghezza_box.py`, in `plans/esperimenti/riforma-drammaturgia-2026-12-28/`. Si lancia dalla radice del repo e legge soltanto:

```bash
python3 -B plans/esperimenti/riforma-drammaturgia-2026-12-28/misura_lunghezza_box.py
```

Usa le coppie di `plans/esperimenti/giudice-prosa-2026-12-05/` e il rilevatore di box di `misura_craft.py`. Gli intervalli sono di Wilson al 95%. Le aperture si misurano anche con `python3 scripts/misura_craft.py --apertura`.

---

## Appendice B: che cosa si era perso, voce per voce

L'allegato commentava la prima stesura, quella con «File 1-8» e «Commit 1-2», precedente alla prima versione di questo piano. Le versioni intermedie sono rimaste fuori dal repo. L'ho riletta per intero e confrontata con la v4.

### Rientrato in questa revisione

| Voce | Dove |
|---|---|
| Scrivere in due giri, fatti e poi voce | §6-bis |
| Che cosa ferma e che cosa avvisa | §8 |
| Nessuna estensione prima che il pilota sia verde | §8, L5 |
| `campaign/state.yaml` fra le fonti (ADR-0125) | §6, riga 11 |
| Echi scritti come condizione su `main` (ADR-0156) | §6, riga 12 |
| Osservazione gratuita del primo round | §6-ter, punto 5 |
| Le domande dei tre esiti, e la scheda di chi scrive | §7 |
| Il cambio rispetto all'arco precedente | §7, esempio 4 |
| Uscita `--json`, copertura in CI, lettore dei box già esistente | §8 |
| I piani vicini, la milestone, il registro dei lotti | §1 e §8 |
| Il tempo di revisione del DM, misurato nel pilota | §8, L4 |
| La tavolozza vuota per un gruppo nuovo | §6, riga 15 |

### Rimandato, con la condizione

| Voce | Quando |
|---|---|
| Classe `#leggi-epico` nel tema | solo se una prova alla cieca dà ragione ai box da 16-22 righe (§4) |
| Matrice obbligatoria in ogni master e nei modelli | se serve al tavolo in un master nuovo |
| Conteggio degli aggettivi astratti | se il DM lo vuole come aiuto alla rilettura |

### Lasciato fuori

| Voce | Perché |
|---|---|
| I «4 Strati» come classificazione | doppione dei nove pilastri |
| `misura_drammaturgia.py` e `dm.py drammaturgia` | non troverebbe i box; ADR-0193 non lo ammette come plugin |
| Matrice dentro `<!-- apparato -->` | la stampa la cancella, e serve al DM al tavolo |
| Una tinta fatta di nomi («Andor cupo», «Star Wars + Mercer») | sono pilastri e fonti; la tinta è una delle sei |
| Scheda obbligatoria e riscrittura per tutti gli archi 00-09 | 00-06 sono giocati, e il pilota deve ancora dire se conviene |
| Divieto di «prendere posto» come calco | in italiano è corretto quando vuol dire sedersi |
