# Prova su ARC-07: che cosa migliora riscrivendo la voce

**Data:** 2026-12-28 · **Nodo:** R-386 · **Piano:** [PIANO-RIFORMA-DRAMMATURGIA-E-SKILL](../../PIANO-RIFORMA-DRAMMATURGIA-E-SKILL.md)
**Testo di partenza:** cinque box di `ARC07-DEF-1`, tutti con un pilastro guida diverso da Salvatore. I primi tre giri non hanno toccato il master; dopo il quarto ci sono entrati Moradin e l'orizzonte, approvati dal DM.

## In breve

- Nei primi due giri tre box su cinque migliorano per il lettore: Moradin, il contratto di Artemis, il ritorno alla Sala.
- Negli stessi giri la Sala al risveglio e l'orizzonte restano com'erano: il lettore cieco ha preferito il testo di partenza.
- Al primo giro la riscrittura aveva spostato dei fatti, e il lettore sceglieva il testo vecchio 4 volte su 5. Rimessi i fatti, sceglie il nuovo 3 volte su 4.
- Al terzo giro si vede che Moradin anticipa gli incontri, e che il difetto è nel master: sotto, «Terzo giro».
- Il DM ha bocciato il Moradin del terzo giro e ha approvato i due testi in fondo a questa pagina. Contratto e ritorno aspettano ancora il voto.
- La voce del pilastro non si riconosce di più: 2 box su 5 prima, 2 su 5 dopo. La riforma su questo punto non ha ancora una prova a favore.

## Come si è provato

Lettori a freddo, senza accesso al repo e senza sapere quale versione fosse la vecchia. L'ordine delle versioni cambiava da coppia a coppia.

| Giro | Che cosa | Lettori |
|---|---|---|
| 1 | riconoscere il pilastro con l'etichetta coperta, più tre box di controllo guidati da Salvatore | uno sul «prima», uno sul «dopo» |
| 1 | scegliere fra vecchio e nuovo, ed elencare i fatti cambiati (cinque coppie) | uno |
| 2 | la stessa scelta sui quattro box corretti | uno, nuovo |

## I risultati

| Box | Giro 1: al tavolo | Giro 1: più parlato | Giro 1: fatti spostati | Giro 2: al tavolo | Giro 2: fatti spostati | Esito |
|---|---|---|---|---|---|---|
| Moradin | vecchio | nuovo | il Fuoco al passato, l'altare non custodisce più, minaccia attenuata | **nuovo** | nessuno | al voto del DM |
| La Sala al risveglio | vecchio | vecchio | nessuno di sostanza | non riprovato | non riprovato | resta il vecchio |
| L'orizzonte | vecchio | nuovo | la foresta finisce «dietro» | vecchio | nessuno | resta il vecchio |
| Il contratto di Artemis | vecchio, di poco | nuovo | compare la mano di chi scrive | **nuovo** | nessuno | al voto del DM |
| Il ritorno alla Sala | nuovo | nuovo | cade «immutabile», entra «adesso» | **nuovo** | nessuno | al voto del DM |

Etichetta coperta:

| | Prima | Dopo |
|---|---|---|
| Pilastro indovinato alla prima scelta | 2 su 5 | 2 su 5 |
| Indovinato fra le prime due scelte | 3 su 5 | 4 su 5 |
| Controlli guidati da Salvatore indovinati | 1 su 3 | 1 su 3 |

Moradin e la Sala al risveglio sono letti come Casa di Davide sia prima sia dopo: forse lì è l'etichetta a non dire il vero, e la voce va bene.

Misure del repo, sui quattro box del secondo giro:

| Box | Parole | Frase più lunga | Dettagli dei sensi | Gulpease | Senza un costrutto italiano |
|---|---|---|---|---|---|
| Moradin | 75 → 83 | 16 → 17 | 7 → 7 | 96 → 79 | 1 → 0 |
| L'orizzonte | 69 → 76 | 17 → 19 | 6 → 6 | 68 → 68 | 1 → 0 |
| Il contratto | 59 → 65 | 23 → 25 | 6 → 6 | 64 → 70 | 0 → 0 |
| Il ritorno | 56 → 59 | 27 → 15 | 4 → 4 | 77 → 72 | 0 → 0 |

`validate_prosa.py` e `ciclo_prosa.py misura` danno zero segnalazioni prima e dopo. Le misure automatiche quindi non vedono la differenza: la vede chi legge. I testi nuovi sono un po' più lunghi.

## Prima e dopo: i tre vincenti del secondo giro

Al voto restano il contratto e il ritorno. Il Moradin di questa sezione è superato da quello approvato, in fondo alla pagina.

### Moradin parla ai suoi

**Prima**

> *«Figli. Il Piano della Terra non vi odierà col calore, come il Fuoco. Vi opprimerà col peso: è portare una montagna sulle spalle. Ma ho preparato: la vostra Pelle di Pietra diventerà Forza di Pietra. Reggerete. Cercate il Tempio di Mithral, al centro. Là l'Altare della Forza custodisce lo Smeraldo, e un guardiano più duro di quello del Fuoco. E incontrerete i Cristalli Viventi: non sono malvagi. Vi giudicheranno. Se degni, aiuteranno. Se no… ostacoleranno.»*

**Dopo**

> *«Figli. Il Piano della Terra non vi odierà col calore, come il Fuoco. Vi opprimerà col peso, come una montagna da portare sulle spalle. Ma ci ho pensato io: la vostra Pelle di Pietra diventerà Forza di Pietra, e reggerete. Cercate il Tempio di Mithral, al centro. Là l'Altare della Forza custodisce lo Smeraldo, e c'è un guardiano più duro di quello del Fuoco. Incontrerete i Cristalli Viventi. Malvagi non sono, ma vi giudicheranno. Se siete degni, vi aiuteranno. Se no, vi ostacoleranno.»*

Spariscono «è portare», «ho preparato» senza oggetto e «Se degni, aiuteranno», che suonano tradotti.

### Il contratto di Artemis

**Prima**

> *La pergamena si accartoccia in cenere tiepida. Sotto il guanto la gemma pesa e scalda come prima, ma dentro la pietra c'è una scrittura fitta e ordinata, da libro mastro. In fondo alla pagina, una bilancia con un filo d'argento avvolto al giogo. Per tutta l'ora hai aspettato una voce, e dall'altra parte del filo non c'è ancora nessuno.*

**Dopo**

> *La pergamena si accartoccia in cenere tiepida. Sotto il guanto la gemma pesa e scalda come prima, ma dentro la pietra c'è una scrittura fitta e ordinata, come in un libro mastro. In fondo alla pagina c'è una bilancia, con un filo d'argento avvolto al giogo. Per tutta l'ora hai aspettato una voce. Il filo ha un altro capo, e lì non c'è ancora nessuno.*

L'attesa ha una pausa sua, e la chiusa arriva da sola.

### Il ritorno alla Sala

**Prima**

> *Dall'altra parte del portale la luce dorata della Sala è quella di sempre, immutabile. Il resto no. L'affresco di Est si è chiuso come una porta; quello del Tempo brucia nitido; nella nebbia della parete di Nord-Ovest, la quarta figura ha un contorno. Sulla fronte di Thorik la Corona pesa di una gemma in più.*

**Dopo**

> *Dall'altra parte del portale la luce dorata della Sala è quella di sempre, immutabile. Il resto è cambiato. L'affresco di Est si è chiuso come una porta, e quello del Tempo brucia nitido. A Nord-Ovest, nella nebbia della parete, la quarta figura ha un contorno. E sulla fronte di Thorik la Corona pesa di una gemma in più.*

Un fatto per frase, al posto di tre fatti legati da punti e virgola.

## Che cosa si impara per il piano

1. **Prima i fatti, poi la voce**, con un controllo in mezzo: chi rilegge elenca i fatti cambiati, e se ce n'è uno il testo torna indietro.
2. **Un box che funziona non si riscrive.** Il confronto si fa sempre con la possibilità di tenere il vecchio.
3. **Le righe *Voice* non hanno ancora dimostrato di farsi sentire.** L1 si scrive e si prova su scene nuove, dove la voce nasce insieme alla scena; ritoccare frasi già scritte cambia l'italiano e non la voce.
4. **La prova dell'etichetta va resa più affidabile.** Un lettore solo riconosce un controllo su tre: servono più lettori e i controlli nel conto.

## Terzo giro: le anticipazioni e la lunghezza

Il DM ha letto Moradin e ha notato che dice già ai giocatori che cosa incontreranno. I primi due giri non potevano vederlo: chiedevano se la riscrittura conservava i fatti, e quei fatti stanno già nel testo di partenza.

**Da dove viene.** Dal master. Il §4 di `ARC07-DEF-1` vieta di dire che i cristalli sono vivi («se lo dici adesso, §6 diventa una conferma»), e al §5 «i Cristalli Viventi aiutano chi li aiuta» è il premio di chi paga il tributo agli Xorn. Moradin, al §2, dice tutte e due le cose. La regola «promette, non svela» c'è, ma copre l'apertura del capitolo (`read-aloud-adulti.md` §2-quater) e gli echi (`consequence-echoes.md` §3-ter), non gli altri box né le battute. Le copie locali delle skill non c'entrano: mancavano del tutto, per via di PyYAML, e i testi erano stati scritti leggendo gli originali in `skills/`.

**La prova.** Moradin in quattro versioni, per separare lunghezza e anticipazioni; gli altri quattro box com'erano e in versione lunga (8-9 righe). Tre lettori hanno scelto come DM, due hanno elencato come giocatori i fatti futuri che davano per certi.

| Moradin | Righe | Fatti futuri dati per certi (due giocatori) | Posto in classifica (tre DM) |
|---|---|---|---|
| oggi | 7 | 8 e 9 | 3, 4, 3 |
| corto, senza anticipazioni | 6 | 5 e 5 | 4, 2, 1 |
| lungo, con le anticipazioni | 9 | 9 e 10 | 1, 3, 4 |
| **lungo, senza anticipazioni** | 9 | 7 e 6 | **2, 1, 2** |

Allungare da solo non toglie le anticipazioni. Tutti e due i giocatori hanno più voglia di andare a vedere con il lungo senza anticipazioni.

| Box | I tre DM scelgono | I due giocatori sono più curiosi con |
|---|---|---|
| La Sala al risveglio | oggi, 3 su 3 | uno e uno |
| **L'orizzonte** | **lungo, 3 su 3** | lungo, 2 su 2 |
| Il contratto di Artemis | oggi, 3 su 3 | lungo, 2 su 2 |
| Il ritorno alla Sala | oggi, 2 su 3 | uno e uno |

L'orizzonte guadagna dalla lunghezza perché le righe in più portano odore, suono e ombra di un posto nuovo, e perché il cubo resta senza nome. Negli altri tre le righe in più sono nomi e massime («Chi tiene i conti così non ha mai avuto fretta»).

**Limiti.** Un DM su tre preferisce Moradin con le anticipazioni, perché altrimenti i Cristalli arrivano senza preavviso. La frase «il ferro avvisato si irrigidisce, e poi si spacca» è criticata da due su tre: nel testo proposto al DM è sostituita, e quella sostituzione non è stata letta alla cieca. Chi ha scritto i testi sapeva che cosa cercava la prova.

I testi sono in `giro3-testi.json`, l'ordine delle schede in `giro3-chiave.json`.

## Limiti dei primi due giri

- Pochi box e un lettore per prova: sono indizi, non una dimostrazione. Lo stesso giro di parole («la luce ce l'hanno dentro») è piaciuto al primo lettore e ha disturbato il secondo.
- I lettori sono modelli. Il giudizio che conta è il voto alla cieca del DM (ADR-0093), che manca. Chi ha letto questa pagina conosce già le versioni: per i due box rimasti il voto sarà palese, e quello cieco si fa su box nuovi.
- Il secondo giro è stato scritto dopo aver letto le critiche del primo.
- La fedeltà è stata controllata dal lettore, non da `misura_fedelta_nli.py`: su questa macchina mancano `transformers` e `torch`.

## Rifare le misure

`coppie-giro1.json` e `dopo-giro1.md` sono il primo giro; `coppie.json`, `prima.md` e `dopo.md` il secondo.

```bash
python3 -B plans/esperimenti/riforma-drammaturgia-2026-12-28/misura_coppie.py
python3 -B plans/esperimenti/riforma-drammaturgia-2026-12-28/misura_lunghezza_box.py
python3 -B plans/esperimenti/riforma-drammaturgia-2026-12-28/misura_voce_per_pilastro.py
python3 -B plans/esperimenti/riforma-drammaturgia-2026-12-28/misura_giro3.py
python3 -B plans/esperimenti/riforma-drammaturgia-2026-12-28/misura_anticipazioni.py "07_il Portale Della Forgia Eterna/ARC07-DEF-1-PIANO-TERRA-TERROS.md"
```

## Giudizio del DM sul terzo giro (2026-12-28)

**Moradin: bocciato.** Il DM ha letto due difetti che i lettori automatici non
avevano segnalato come tali:

- il tempio al centro e lo Smeraldo sono ancora anticipazioni. Il master li
  consegna già al momento giusto: l'iscrizione dell'affresco A5, poche righe
  dopo, dice «Cercate lo Smeraldo della Forza», e la strada la dà Aegis Fang;
- la battuta suona tradotta dall'inglese («posate i piedi e non il carico»,
  «vi si siederà sulle spalle»).

**Orizzonte: piace, con un errore fisico.** L'oceano sta dietro la foresta ed è
muto, quindi dalle piattaforme non si vede e non si sente. I dati del master
confermano: colonne alte 30-60 m, vista spezzata ogni 6-9 m, oceano a 1,5 km.
Per lo stesso motivo non si vede il cubo. L'errore era già nel testo del master.

Testi proposti dopo il giudizio, **approvati dal DM il 2026-12-28** e messi in `ARC07-DEF-1`:

> **Moradin.** *«Figli. Il Fuoco l'avete passato. Adesso tocca alla Terra, e la
> Terra non ha fretta. La pelle ve l'ho già indurita. Oggi vi rinforzo la
> schiena, e ne avrete bisogno. Di più non vi dico. Andate piano, e tornate
> tutti.»*

> **L'orizzonte.** *Aegis Fang tira il braccio da una parte sola. Da quella
> parte, a portata di mano, ci sono piattaforme di cristallo unite da ponti di
> pietra che galleggiano sul buio. L'aria è densa, sa di pietra bagnata, e il
> rumore più forte è quello del respiro. Più in là c'è una foresta di cristalli
> alti come torri, accesi di una luce bianca e azzurra, e fra l'uno e l'altro
> l'ombra è nera e profonda. Oltre non si vede niente. Ogni tanto, da laggiù,
> arriva un rintocco sordo, come di una campana sepolta.*

## Quarto giro: i difetti visti dal DM si possono misurare?

**Anticipazioni, con uno script.** `misura_anticipazioni.py` cerca nei box i
luoghi e i personaggi che la riga «In scena» presenta solo più avanti.

| Testo | Nomi di più parole | Tutti i nomi (`--tutte`) |
|---|---|---|
| `ARC07-DEF-1` prima | 2, giusti tutti e due | 5 |
| `ARC07-DEF-1` dopo | 0 | 2, falsi |
| altri sette master di ARC-07 e ARC-08 | 2, falsi | 25, letti uno per uno: nessuna anticipazione certa |

I due segnali giusti sono i Cristalli Viventi in bocca a Moradin e l'oceano di
roccia nell'orizzonte. «Tempio di Mithral» sfugge, perché nessuna riga «In
scena» lo nomina.

**Vista e traduttese, con tre lettori ciechi** e le domande di
[giro4-domande.md](giro4-domande.md).

| Domanda | Testo bocciato | Testo nuovo |
|---|---|---|
| Che cosa da lì non si vede? | l'oceano, 3 su 3; il cubo è impossibile o si vede solo in parte, 3 su 3 | niente, 3 su 3 |
| Che cosa un italiano non direbbe? | «posate i piedi e non il carico», 2 su 3; «vi si siederà sulle spalle», nessuno | «il Fuoco l'avete passato», dubbio lieve per 2 su 3 |

Il dubbio su «passato» non ha cambiato il testo, perché il DM lo ha approvato
così. L'alternativa è «superato».

**Limiti.** Tre lettori automatici e un testo per domanda. Lo script è stato
scritto conoscendo già i due difetti, quindi va riprovato su un master nuovo.
