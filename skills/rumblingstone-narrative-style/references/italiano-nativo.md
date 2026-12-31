# Italiano nativo — come non scrivere in traduttese, e come non farsi riconoscere

<!-- indice: generato da scripts/indice_references.py, non scriverlo a mano -->
**In questo file**

- 1. I dieci calchi che tradiscono subito
- 2. Gli strumenti che l'inglese non ha (usali: sono la firma)
- 3. I tempi verbali: la scelta che fa il tono
- 4. Il ritmo: l'italiano respira più lungo
- 5. Il registro nanico (e perché non è «fantasy generico»)
- 6. Handout per i giocatori: la trappola specifica
- 7. Esempio smontato — da traduttese a italiano
- 8. Checklist di revisione (30 secondi a handout)
- 9. I tic dell'IA — un problema diverso dal traduttese
- 10. Chi fa cosa
<!-- /indice -->

Riferimento nato da un **rilievo dei giocatori al tavolo** (2026-07-31): gli
handout *«sembrano traduzioni maldestre dall'inglese»*. Avevano ragione, e il
difetto è doppio:

| Problema | Dove sta | Sezioni |
|---|---|---|
| **Traduttese** — sintassi inglese, parole italiane | nella singola frase | **§1-8** |
| **Tic dell'IA** — sintassi giusta, sempre la stessa | nel documento intero | **§9** |

Il secondo è il più insidioso, perché **ogni frase presa da sola è buona**: è
la centesima costruita nello stesso modo che tradisce. Questo file è
l'antidoto a entrambi.

Le regole di **voce** stanno in `style-pillars.md`; quelle di **impaginazione**
in `editorial-standards.md`. Qui sta la **lingua**.

> **Regola zero.** Se una frase si può ritradurre in inglese parola per parola
> senza perdere niente, non è italiano: è inglese travestito. L'italiano vero
> **resiste** alla ritraduzione.

---

## 1. I dieci calchi che tradiscono subito

| ❌ Traduttese | ✅ Italiano | Perché |
|---|---|---|
| «alzò **la sua** mano», «il **tuo** respiro si fa corto» | «alzò la mano», «il respiro si fa corto» | l'italiano **non mette il possessivo** su parti del corpo e cose che si portano addosso: è già implicito. Gli altri possessivi («il suo re», «la loro città») sono liberi: dicono un legame, e i voti ciechi del DM li premiano (decisione del DM, 2026-10-23) |
| «**Lui** si voltò. **Lui** non disse niente.» | «Si voltò. Non disse niente.» | l'italiano è **pro-drop**: il soggetto esplicito è enfasi, non norma |
| «**stai** camminando nel buio» | «cammini nel buio» | il progressivo inglese non ha equivalente neutro: in italiano il presente basta |
| «**realizzi** che è troppo tardi» | «capisci», «ti rendi conto» | *realizzare* = portare a compimento, non *to realize* |
| «**eventualmente** cederà» | «prima o poi cederà», «alla fine» | *eventually* ≠ *eventualmente* (= se mai, casomai) |
| «una **fredda**, **silenziosa** pietra» | «una pietra fredda», «pietra e silenzio» | l'accumulo di aggettivi anteposti è inglese; l'italiano posticipa o **sostantiva** |
| «**Assumi** che sia sicuro» | «Dai per scontato», «Immagini» | *to assume* ≠ *assumere* |
| «senti il PESO, e la paura, e il freddo» | «senti il peso. E la paura. Poi il freddo.» | la lista con virgole all'inglese è piatta: l'italiano **spezza** o usa l'asindeto |
| «**mentre** la porta si apriva, tu entravi» | «Si aprì la porta, ed entrasti» | il *while*-gerundio inglese è una stampella: l'italiano coordina |
| «la **sensazione di cadere**», «un **senso di** vuoto» | «cadi», «sotto non c'è niente» | l'inglese nominalizza, l'italiano **verbalizza** |

### 1-bis. Dal repo, e il confine di ogni regola

Le sei regole di questa tabella che `validate_prosa.py` misura, ognuna con due
casi **veri**, presi dai file di gioco il 2026-10-02 con `ciclo_prosa.py
segnala`: uno sbagliato con la sua riscrittura, e uno che il rilevatore prende
ma è italiano giusto. Il secondo serve quanto il primo: una regola applicata
senza il suo confine rovina la frase che voleva salvare.

| Regola | ❌ trovato nel repo → ✅ riscritto | ✅ trovato nel repo, ed è giusto |
|---|---|---|
| *eventualmente* | «La magia ha una durata, **finirà eventualmente**» (`moradin_divine_guidance_italian.md`) → «La magia ha una durata: prima o poi finisce» | «Tunnel d'arrivo (inseguitori orchi, **eventualmente**)» (`Atlante-Hammerfist-Mappe-COMPLETE.md`): qui vuol dire *casomai*, ed è il suo senso italiano |
| *realizzare* | «guarda il corpo di Hella nella visione: **realizzi che** lei è QUI» (`PortaleForgia-P1-REVISED-Corretta.md`) → «Hella è qui, in piedi accanto a te, trasparente come fumo» | «Il fabbro **realizza** l'ascia in tre notti»: *portare a compimento*, nessun calco |
| progressivo | «**State attraversando** il ponte naturale quando Tordek si ferma» (`PortaleForgia-P3-PianoFuoco-PARTE1.md`) → «A metà del ponte naturale Tordek si ferma. "Movimento. Là."» | «I semi smettono di pulsare. **Stanno decidendo.**» (`ARC07-DEF-3`): il progressivo isola un attimo che dura, ed è voluto |
| possessivo sul corpo | «Il nano Belkram, **la sua** pelle pallida e tesa sulle ossa […] **La sua** mano destra poggia sul pomo» (`Descrizioni.md`, ARC-06) → «Belkram ha la pelle tesa sulle ossa. La destra posa sul pomo del maglio» | «combatte accanto a voi **con le sue mani**» (`ARC07-DEF-3`, Moradin): il possessivo dice *di chi*, perché le mani sono di un altro, ed è enfasi |
| nominalizzazione | «Dà ai PG **la sensazione** di non essere soli» (`…FASE3-AZARRKUL-AVATAR-TESTO.md`) → «I PG non si sentono più soli» | «Il freddo arriva prima del rumore»: il nome concreto non è una nominalizzazione |
| *assumere* | nessun caso nei file di gioco, 2026-10-02 | «Thorik **assume** il comando della breccia»: *prendere su di sé*, il senso italiano |

⚠️ Il terzo caso di ogni riga è nella tabella sopra, ed è inventato: questi due
sono veri, e le riscritture rispettano anche P1 (`read-aloud-adulti.md` §1.6).
Nessuno dei file ❌ è un master DEF: vengono da generazioni vecchie, ancora sul
disco. Per correggerli si passa da `ciclo_prosa.py revisione` (ADR-0077), non
da questa tabella.

---

## 2. Gli strumenti che l'inglese non ha (usali: sono la firma)

**Dislocazione a sinistra.** L'arma più italiana che esiste, e intraducibile.
Sposta davanti la cosa che conta e la riprende con un pronome.
> «La pietra la senti prima con i denti che con le orecchie.»
> «Quel rumore, non lo scordi più.»

**Diminutivi, accrescitivi, peggiorativi.** Un intero registro emotivo in due
sillabe. `-ino` (tenerezza, piccolezza), `-one` (mole), `-accio` (disprezzo),
`-uccio` (compatimento), `-otto` (tozzo).
> «un rumorino di ghiaccio» · «un vecchiaccio di pietra» · «un nanotto largo
> quanto una porta»

**Il c'è presentativo.** Apre le scene meglio di qualunque descrizione.
> «C'è un odore, qui, che non dovrebbe esserci.»

**Anastrofe per la solennità.** Verbo o aggettivo davanti: registro alto,
epico, mai pomposo se usato **una volta sola**.
> «Grande era il silenzio, e vecchio.»

**Enclisi pronominale.** Attacca il pronome al verbo: dà ritmo.
> «guardarlo», «dirglielo», «reggersi in piedi» — non «lo guardare»

**Il congiuntivo.** Un congiuntivo al posto giusto e la frase suona nativa
all'istante. Un indicativo dove ci vuole il congiuntivo e suona tradotta.
> «Non c'è nano che **regga** quel peso.» — non «che regge»

**Proverbi e modi di dire.** Meglio di una metafora inventata: la lingua ne ha
già di migliori, e sanno di bocca vera.
> «a ferro e fuoco» · «né carne né pesce» · «chi va piano va sano»
> ⚠️ Vietati quelli moderni o urbani: rompono l'ambientazione.

**Niente modi di dire inventati**: esistono in italiano, o si capiscono al
primo ascolto. ❌ «posate i piedi e non il carico»

---

## 3. I tempi verbali: la scelta che fa il tono

| Tempo | Quando | Effetto |
|---|---|---|
| **Presente** | read-aloud, azione, «adesso» | immediatezza. **È il tempo di default dei box** |
| **Imperfetto** | descrizione, atmosfera, abitudine | il grande tempo atmosferico italiano: sospende, dilata |
| **Passato remoto** | leggenda, cronaca, mille anni fa | **distanza epica**. Il tempo di Aegis Fang che racconta, degli affreschi, di Moradin |
| **Passato prossimo** | ciò che i PG hanno appena fatto | vicinanza, conseguenza ancora calda |

> ⚠️ **Non mescolarli dentro lo stesso box.** Il passaggio presente→passato
> remoto è un cambio di camera: usalo per **entrare in una leggenda** e poi
> torna indietro. Fatto per sbaglio, è il sintomo numero uno del testo generato.

---

## 4. Il ritmo: l'italiano respira più lungo

L'inglese narrativo moderno preferisce frasi brevi. Un italiano fatto solo di
frasi brevi SVO **suona tradotto**, anche se ogni parola è corretta.

**La ricetta**: periodi lunghi con subordinate che si aprono a ventaglio, e poi
**una frase corta che chiude e stampa**.

> *La lastra si scolla dalla soglia con un suono di ghiaccio che si stacca da
> un tetto, e la soglia comincia ad allontanarsi, piano, con la calma con cui
> una chiatta lascia il molo mentre tu sei ancora mezzo sul molo e mezzo sulla
> chiatta.* **Poi il bordo passa.**

Il colpo finale funziona **solo** perché prima c'è stato il respiro lungo. Tre
frasi corte di fila e l'effetto svanisce.

---

## 5. Il registro nanico (e perché non è «fantasy generico»)

I nani di questa campagna parlano come **artigiani di montagna italiani**:
concreti, sobri, understatement. Non come traduzioni di Tolkien inglese.

| ❌ Fantasy tradotto | ✅ Nanico di RumblingStone |
|---|---|
| «Il tuo coraggio è ammirevole, giovane guerriero» | «Hai retto. Bene.» |
| «Un'arma di magnifica fattura» | «Questa è roba fatta bene.» |
| «Sento un grande potere in te» | «Adesso pesi.» |
| «Non temere, amico mio» | «Sta' buono.» |

**Le tre regole del parlato nanico:**
1. **Meno parole del necessario.** Il complimento è una constatazione.
2. **Metafore di mestiere**: ferro, incudine, tempra, vena, carico, giunto.
   Mai metafore di corte o di mare.
3. **Mai l'aggettivo sull'emozione.** Non «ero preoccupato»: «non ho dormito».

---

## 6. Handout per i giocatori: la trappola specifica

Gli hint sono il posto dove il traduttese si sente di più, perché sono brevi e
si leggono da soli, senza la voce del DM a coprirli. Tre errori ricorrenti:

**a) La seconda persona meccanica.** «Tu senti», «tu vedi», «tu sai» ripetuti
sono inglese. L'italiano lascia cadere il pronome e varia l'attacco.
> ❌ *Tu senti il peso. Tu sai che qualcosa non va.*
> ✅ *Il peso, la Corona lo mette nello sterno e non nelle spalle. E qualcosa non torna.*

Anche il «senti» senza pronome decide al posto del giocatore cosa prova: lo
dice P1 (`read-aloud-adulti.md` §1, punto 6). La dislocazione resta, ma il
soggetto è l'oggetto, non il PG. Fino al 2026-10-02 l'esempio era *«Il peso lo
senti nello sterno»* (D14).

**b) La spiegazione appiccicata.** L'inglese chiude spiegando; l'italiano
letterario **si ferma prima**.
> ❌ *…e questo ti fa capire che il legame regge.*
> ✅ *…la pietra è calda. Solo quello.*

**c) Il titolo in Title Case.** `Il Peso Che Cammina Davanti` è un titolo
inglese. In italiano: **`Il peso che cammina davanti`** (maiuscola solo alla
prima parola e ai nomi propri).

---

## 7. Esempio smontato — da traduttese a italiano

**Prima** (com'era scritto, e come suonava ai giocatori):

> *Da quando l'affresco della Terra si è aperto, la Corona non è mai stata così
> presente. Il Topazio pulsa al ritmo di Aegis Fang, e Aegis Fang non canta
> più: vibra, sempre più forte a ogni passo verso il centro del Tempio, come un
> cane da caccia che ha fiutato qualcosa di enorme.*

Cosa non va: «non è mai stata così presente» è *has never been so present*;
«al ritmo di» è *in rhythm with*; il paragone col cane arriva **spiegato**
(«che ha fiutato qualcosa di enorme») invece che mostrato; e il periodo è un
unico blocco senza colpo finale.

**Dopo:**

> *Da quando si è aperto l'affresco della Terra, la Corona non ti lascia stare.
> Il Topazio batte, e Aegis Fang batte con lui. Non canta più, l'ascia:
> **vibra**, e vibra più forte a ogni gradino verso il centro. Un cane lo fa.
> Un'ascia, mai.*

Cosa è cambiato: «non ti lascia stare» (idioma, non calco; e a muoversi è la
Corona, non il PG) · «batte» due volte per fare il ritmo che il testo descrive ·
la dislocazione *«non canta più, l'ascia»* · il paragone **rovesciato in fondo**
e non spiegato, con la frase corta che stampa.

Fino al 2026-10-02 il «dopo» diceva *«a ogni passo che scendi»* e *«L'hai già
visto fare a un cane»*: due cose che decidono il giocatore, se scende e cosa
ricorda (P1, D14). Il trattino lungo dopo «lui» è caduto con loro.

---

## 8. Checklist di revisione (30 secondi a handout)

- [ ] Ho tolto i possessivi sulle **parti del corpo** e sulle cose addosso? (*la sua mano* → *la mano*; *il suo re* resta)
- [ ] Ho tolto i **soggetti pronominali** non enfatici? (*tu senti* → *senti*)
- [ ] C'è almeno **una dislocazione a sinistra** o un **c'è** presentativo?
- [ ] I tempi verbali sono **coerenti** dentro ogni box?
- [ ] C'è **un periodo lungo** seguito da **una frase corta** che chiude?
- [ ] Ho tolto le parole goffe **senza togliere la chiusa** enfatica?
      (`read-aloud-adulti.md` §2-ter, regola 3: il taglio ha perso 4 volte su 4)
- [ ] I modi di dire **esistono**, o si capiscono al primo ascolto (§2)?
- [ ] I titoli sono in **minuscolo italiano**, non in Title Case?
- [ ] Se ritraduco in inglese parola per parola, **perdo qualcosa**? (se no,
      riscrivi)
- [ ] Zero: *realizzare* · *eventualmente* · *assumere* · *supportare* ·
      *confidente* · *attualmente* · *opportunità* (→ *occasione*)
- [ ] Prima della stampa, **passata a due lettori** (piano di ripresa, R-363)?

---

## 9. I tic dell'IA — un problema diverso dal traduttese

Il traduttese (§1-8) è **sintassi sbagliata**. Questo è peggio: è **sintassi
giusta, ripetuta sempre uguale**. Il testo generato non si riconosce dagli
errori — si riconosce dalle **abitudini**. Ogni frase è buona; è la
centesima frase costruita nello stesso modo che tradisce.

> **Misura, non opinione.** Un controllo su `ARC07-DEF-1` ha trovato **9
> occorrenze** dello stesso costrutto antitetico nello stesso file. Nessuna
> singola occorrenza è brutta. Nove sì.

### 9.1 Il tic numero uno: l'antitesi «non X: è Y»

> *«Non c'è collera: c'è PESO.»* · *«Non è un attacco: è il piano che si
> riassesta.»* · *«Non ruba niente: cataloga.»* · *«Non un burrone — niente.»*

Funziona benissimo **una volta a sessione**. Alla terza il tavolo sente il
telaio. **Massimo uno per documento, e mettilo dove vuoi il colpo più forte.**

Come uscirne, quando il concetto serve ancora:
- **Togli la prima metà.** *«C'è peso.»* — la negazione era una stampella.
- **Fallo dire a un personaggio**, che ha diritto ai suoi tic: i Bracieri
  possono parlare così, il narratore no.
- **Mostra invece di contrapporre**: non «non è collera, è peso», ma *«ti si
  piegano le ginocchia e non sai perché»*.

### 9.2 Gli altri sette

| Tic | Come suona | Antidoto |
|---|---|---|
| **Tricolon ovunque** | «fango, fumo, corni di guerra» · tre aggettivi, tre clausole, sempre | rompi il ritmo: **due**, oppure **quattro**, oppure uno solo |
| **Chiusura a effetto obbligatoria** | ogni paragrafo finisce su una frase-sentenza | lascia che un paragrafo **finisca e basta**, su un dettaglio qualunque. Il tic è la sentenza in fondo a *ogni* paragrafo: la chiusa enfatica di un box read-aloud che c'è resta (`read-aloud-adulti.md` §2-ter, regola 3) |
| **Trattino lungo come respiro** | «la roccia — e sai già cosa — si muove» | punto e virgola, due punti, o niente |
| **Maiuscole di portento** | PESO, TUMP, VERA | **una per documento**. Se sono due, non funzionano più |
| **Tutto è significativo** | ogni dettaglio descritto è un indizio o un simbolo | metti **una cosa che non c'entra niente**: una macchia, un rumore che era il vento |
| **Emozione etichettata** | «senti una vertigine di paura» | comportamento, di qualcun altro: *«Durin conta i passi a mezza voce»*. Quello del PG lo decide il giocatore (`read-aloud-adulti.md` §1, punto 6) |
| **Sensi in ordine di lista** | vista, poi suono, poi odore, sempre in quell'ordine | parti dall'**odore** o dalla **temperatura**. O usane **uno solo** |

### 9.2-bis Quattro tic che una macchina non trova (e tu sì)

I sette della tabella qui sopra si contano: `validate_prosa.py` lo fa. Questi
quattro **sono stati cercati e la ricerca automatica non li distingue dal
linguaggio normale** — il che non li rende meno veri, li rende **tuoi**. Sono
l'unica parte di §9 che dipende da un occhio.

| Tic | Come suona | Perché la macchina non lo vede | Antidoto |
|---|---|---|---|
| **Rotazione dei sinonimi** | *la spada… la lama… l'arma… l'acciaio*, tutto nello stesso paragrafo | cercandolo si trovano le descrizioni delle mappe, dove `stanza` e `camera` sono due posti diversi | scegli **un** sostantivo e ripetilo. La ripetizione non è un difetto in italiano: l'alternanza forzata sì |
| **Autocitazione** | riprendi una tua immagine di due pagine prima come se fosse un richiamo | 2.149 candidati nel repo, e sono termini di dominio ripetuti (`illithid`, `oscurità`) | se l'immagine torna, deve tornare **cambiata**. Altrimenti è vocabolario stretto sotto pressione, non un motivo |
| **Anafora ravvicinata** | tre frasi di fila che aprono con la stessa parola | 291 finestre trovate, e i campioni erano un file di tattiche in inglese e un'etichetta `**Costo**` in un elenco | rileggi **le prime due parole** di ogni frase del paragrafo, in colonna |
| **Gerundio d'analisi** | *«sottolineando il suo legame con la forgia»* appiccicato in coda per dare significato | 135 gerundi nel repo e sono italiano normale (*«irradiando un'aura»*, *«innescando la Sfida»*); il tic vero compare **una volta** | taglia la coda. Se il legame conta, è una frase sua |

⚠️ Il gerundio d'analisi è **due problemi in uno**: è un tic dell'IA e insieme un
calco (§1), perché l'inglese ci mette l'`-ing` con naturalezza e l'italiano no.

### 9.2-ter L'elusione della copula, e l'inflazione di significato

Due tic che il §9 non aveva e che colpiscono proprio dove questo repo scrive di
più: **descrizioni di artefatti, luoghi, lignaggi**.

**Il testo generato evita «è».** Lo sostituisce con verbi da relazione:
*si configura come*, *funge da*, *si pone come*, *rappresenta*, *costituisce*.

> ❌ *L'Incudine del Mondo si configura come il simbolo del patto fra i nani e
> Moradin.*
> ✅ *L'Incudine del Mondo è il patto, battuto in ferro perché nessuno potesse
> dire di non averlo visto.*

Antidoto in una riga: **se la frase può tornare a «è» senza perdere niente,
torna a «è».**

**E dichiara l'importanza invece di mostrarla**: *testimonianza di*, *segna un
punto di svolta*, *simbolo eterno*, *a imperitura memoria*.

> ❌ *La caduta della Torre di Channath resta una testimonianza del prezzo della
> hybris nanica.*
> ✅ *Della Torre resta la base. Nessuno l'ha più toccata: né per ricostruire,
> né per finire di demolire.*

Nel fantasy questo è il rischio più alto di tutta la lista, perché **il genere
spinge in quella direzione da solo**: ogni rovina e ogni artefatto vorrebbero
sembrare che contino. La cosa che li fa contare non è dirlo — è dire cosa è
costato, cosa resta, chi la guarda ancora.

⚠️ **Densità misurata nel repo: 20 elusioni della copula e 3 inflazioni**, e
buona parte sono legittime (*«un tesoro che rappresenta il tuo passato»* è
italiano corretto). Perciò stanno qui e non in un controllo automatico: servono a
chi rilegge per sospettare una zona, non come parole vietate.

### 9.2-quater La watchlist del registro narrativo italiano

Le liste inglesi (*delve*, *tapestry*, *testament*) non servono a un corpus
italiano. Questa è tarata sul registro che serve qui, con lo stesso avvertimento
del resto di §9: **una occorrenza non prova niente, conta la densità.**

> *un vero e proprio* · *nel cuore di* · *non è un caso che* · *gioca un ruolo
> fondamentale* · *un tassello* (nel mosaico) · *connubio* · *risuona di* ·
> *si staglia contro* · *testimonianza vivente*

⚠️ Nel repo ne compaiono **22 in 292 file**, e le più frequenti sono spaziali e
corrette (*«nel cuore della battaglia»*, *«nel cuore della terra»*). Non è una
lista di divieti: è dove guardare quando un paragrafo suona di brochure.

### 9.3 Il paradosso della ricetta

⚠️ **Anche il §4 di questo file (periodo lungo + frase corta che stampa) è una
formula.** Ripetuta a ogni box diventa un tic come gli altri.

**La regola vera è la varianza**: su cinque read-aloud, almeno **due** devono
essere costruiti in un modo che non è quello consigliato — uno tutto breve e
secco, uno che finisce a metà pensiero. La prosa umana è **irregolare**, e
l'irregolarità non si simula seguendo meglio la regola: si ottiene
**rompendola di proposito**.

### 9.4 Le tre cose che il testo generato non fa mai (e che tu devi fare)

1. **Il dettaglio inutile.** Nella prosa vera c'è roba che non serve alla
   trama: qualcuno ha le mani sporche, una cinghia è allentata, fuori piove e
   non significa niente. È **l'unica cosa** che fa sembrare un posto reale.
2. **Il personaggio che parla male.** Nessuno, nel testo generato, si
   interrompe, si ripete, dice la cosa sbagliata e poi la corregge. Fallo:
   *«Era… no. Non era così. Era peggio.»*
3. **La reticenza.** Il testo generato spiega sempre l'ultima immagine. Togli
   l'ultima frase di ogni box e rileggi: **nove volte su dieci è migliorato.**

### 9.5 Test finale prima di consegnare

Rileggi solo **i primi tre e gli ultimi tre** parole di ogni paragrafo. Se gli
attacchi si somigliano, o le chiuse cadono tutte sullo stesso tono, il testo è
riconoscibile — **anche se ogni singola frase è bella**.

---

## 10. Chi fa cosa

| Livello | Chi |
|---|---|
| Termini banditi, sezioni obbligatorie | `validate_modules.py` (CI, gratis) |
| **Lingua: calchi, ritmo, registro** | **questo file** — l'agente lo applica prima di consegnare qualsiasi testo player-facing |
| Voce e pathos della scena | `style-pillars.md` |
| Resa sulla pagina | `editorial-standards.md` |

> **Quando applicarlo**: sempre, ma **obbligatoriamente** su tutto ciò che
> finisce in mano ai giocatori (hint, echi, teaser, iscrizioni, lettere) e sui
> **read-aloud**. Quelli il DM li legge ad alta voce: il traduttese si sente
> tre volte tanto.
