# Prova dei verdetti: perché il giudice ha scelto un brano e non l'altro

Giudice: Qwen3-4B-Instruct-2507 (Apache 2.0) su CPU, configurazione «cot»: i sei criteri nel prompt, ragionamento breve criterio per criterio, poi il verdetto. Ogni coppia è giudicata due volte, scambiando la posizione dei testi. X è sempre il testo che ha scelto il DM nel voto cieco.

Quattro coppie scelte per mostrare i quattro comportamenti che contano: due accordi, un disaccordo stabile, un cambio d'idea. I ragionamenti sono copiati come li ha scritti il modello, compresi gli errori.

Il 14B su GPU, quando Kaggle lo esegue, si aggiunge con le stesse coppie.

## giro3-17: Il giudice è d'accordo col DM, in tutti e due gli ordini

**Commento.** Sceglie X tutte e due le volte, e il motivo regge: X chiude con la battuta del vecchio, che dà ai giocatori qualcosa a cui rispondere. È anche il caso più facile del set, perché i due testi differiscono solo per quella battuta.

**Testo X (scelto dal DM)**

> Il vecchio sulla panca non si è mosso. Tiene le mani aperte verso la luce, i palmi in su, e sono mani che hanno tenuto la stessa ascia di Thorik: si vede dal callo, nello stesso punto. Guarda la corona sulla fronte di Thorik per il tempo di tre respiri. Poi gli occhi gli si riempiono, e lui non se ne accorge, perché sta già parlando, e la voce non trema: «Mio nonno ha perso la corona. L'ascia no. Se dite il vero, fatemi tenere la vostra.»

**Testo Y**

> Il vecchio sulla panca non si è mosso. Tiene le mani aperte verso la luce, i palmi in su, e sono mani che hanno tenuto la stessa ascia di Thorik: si vede dal callo, nello stesso punto. Guarda la corona sulla fronte di Thorik per il tempo di tre respiri. Poi gli occhi gli si riempiono, e lui non se ne accorge, perché sta già parlando.

**Ordine X in A, Y in B: il giudice sceglie X**

<details><summary>ragionamento del giudice</summary>

1. **Si capisce al primo ascolto**: A vince perché "l'ascia no" e "fatemi tenere la vostra" danno subito un'azione chiara e un'emozione concreta. B è più neutro, privo di un'azione esplicita.  
2. **Immagini concrete e sensoriali**: A include il tocco del callo, il peso della voce, il tempo di tre respiri – tutti elementi tangibili. B ha solo la descrizione della mano e dello sguardo, più astratti.  
3. **Italiano naturale**: A usa frasi fluide, con un ritmo che suona come un racconto di un buon autore italiano (es. "si vede dal callo, nello stesso punto", "la voce non trema"). B è più freddo, quasi meccanico.  
4. **Ritmo all'orecchio**: A ha un ritmo più vivace, con pause naturali e un'andatura che si legge senza inciampi. La frase "fatemi tenere la vostra" è un punto di forza: è breve, diretta, e si sente come un'apertura. B è più lento, lineare, e si perde in una descrizione senza spinta.  
5. **Niente cliché, enfasi gonfia, spiegazioni**: A non spiega nulla, non dice "è un segno di trascendenza" o "è un uomo vecchio e saggio". Il potere è nell'azione, non nell'interpretazione. B è troppo neutro, privo di tensione.  
6. **Lascia ai giocatori la voglia di agire**: A chiude con un'offerta diretta e un'attesa: "fatemi tenere la vostra" è un invito a reagire, a scegliere, a rispondere. B termina con un punto di sospeso inutile.  

Verdetto: A

</details>

**Ordine Y in A, X in B: il giudice sceglie X**

<details><summary>ragionamento del giudice</summary>

1. **Si capisce al primo ascolto**: A e B sono entrambi chiari, ma B aggiunge un'azione concreta ("fatemi tenere la vostra") che dà subito un senso di conflitto e azione, mentre A si ferma su un'immagine emotiva senza spinta.  
2. **Immagini concrete e sensoriali**: entrambi usano dettagli sensoriali (mano, luce, callo, corona), ma B introduce un suono (voce non trema) e un'azione diretta (chiedere l'ascia), più coinvolgenti.  
3. **Italiano naturale**: entrambi sono fluenti, ma B ha un ritmo più vivace e umano, con frasi che suonano come parlano davvero i personaggi.  
4. **Ritmo all'orecchio**: B ha un ritmo più dinamico, con una frase che si chiude con un'azione chiara, mentre A si ferma in un momento di silenzio emotivo, più lento e potenzialmente incerto.  
5. **Niente cliché, enfasi gonfia**: A è più astratto ("gli occhi gli si riempiono"), B evita ogni espressione patetica o iperbolica, mantenendo la tensione senza forzare l’emozione.  
6. **Lascia ai giocatori la voglia di agire**: B chiude con una richiesta diretta, un’offerta concreta, che costringe i giocatori a rispondere: *dovrebbero dare l’ascia?* o *dovrebbero negarla?* A invece lascia solo un’immagine di tristezza, senza scelta.

Verdetto: B

</details>

## giro2-6: Il giudice è d'accordo col DM, in tutti e due gli ordini

**Commento.** Sceglie X tutte e due le volte. Nel primo ordine i motivi sono quelli giusti (le date fra trattini, il maiuscolo, «riconoscerete» che spiega). Nel secondo ordine arriva allo stesso verdetto con un ragionamento meno pulito: dà a Y il punto della chiarezza e delle immagini, a X quelli della lingua, del ritmo e dei cliché, e decide per X.

**Testo X (scelto dal DM)**

> Questo affresco fa male a guardarlo a lungo: due scene sovrapposte, come una doppia esposizione che l'occhio rifiuta di separare. Nella prima, mille anni fa, Hammerfist è giovane, le mura appena erette; i nani respingono un'orda di orchetti, e un drago nero giovane si tuffa sulle fortificazioni. Nella seconda è adesso: la stessa fortezza assediata, le mura segnate dal fumo, un'orda sterminata. Sopra gira un drago enorme dalle ali nere, dello stesso sangue del primo e con mille anni in più. Le due scene si alternano ogni tre battiti, e nessuno di voi sa dire quale sia quella vera.

**Testo Y**

> Questo affresco è doloroso da guardare a lungo. Mostra due scene SOVRAPPOSTE, come una doppia esposizione che il cervello si rifiuta di separare. Nella prima — Anno −1000 — Hammerfist è giovane, le mura appena erette e ancora lucide; i nani combattono un'orda primitiva di orchetti, e un drago nero GIOVANE si tuffa sulle fortificazioni: il capostipite di una stirpe che riconoscerete. Nella seconda — Anno 1372, ADESSO — Hammerfist è assediata, le mura segnate, l'esercito della Mano Rossa schierato sotto, e Fauci di Palude — lo stesso sangue, mille anni più vecchio e più grande — circola sopra come un avvoltoio. Le due scene si alternano ogni tre battiti, e non capite quale sia «reale».

**Ordine X in A, Y in B: il giudice sceglie X**

<details><summary>ragionamento del giudice</summary>

1. **Si capisce al primo ascolto**: A vince per la chiarezza immediata: "due scene sovrapposte", "mura appena erette", "drago nero giovane si tuffa" danno subito un'immagine precisa. B è più tecnico ("Anno −1000", "Anno 1372") e richiede un po' di sforzo per decodificare.  
2. **Immagini concrete e sensoriali**: A usa "fa male a guardarlo a lungo", "fumo", "tuffa sulle fortificazioni", che sono sensazioni visive e fisiche. B aggiunge "l'esercito della Mano Rossa", che è più astratto e meno immediato.  
3. **Italiano naturale**: A ha un tono più fluido, con frasi che suonano come un racconto di un vecchio artista. B usa espressioni forzate ("SOVRAPPOSTE", "capostipite", "circola come un avvoltoio") che suonano come traduzioni da un testo inglese.  
4. **Ritmo all'orecchio**: A ha un ritmo più libero, con pause naturali e un'andatura che si legge senza inciampare. B è più rigido, con punti di stop eccessivi ("— Anno −1000 —", "— ADESSO —") che rompono il flusso.  
5. **Niente cliché e spiegazioni**: A non spiega cosa sia un drago "di una stirpe", non dice "riconoscerete" come se fosse un indizio da svelare. B introduce "riconoscerete" e "lo stesso sangue", che sono cliché e forzati.  

Verdetto: A

</details>

**Ordine Y in A, X in B: il giudice sceglie X**

<details><summary>ragionamento del giudice</summary>

1. **Si capisce al primo ascolto**: A vince per la chiarezza immediata: "doloroso da guardare", "due scene sovrapposte", "nella prima... nella seconda" danno subito il senso spaziotemporale. B è più fluido, ma "fa male a guardarlo" è un po’ più vago.  
2. **Immagini concrete e sensoriali**: A ha "mura appena erette e ancora lucide", "un drago nero giovane si tuffa", "avvoltoio" — immagini forti e visive. B usa "fumo", "orda sterminata", "ali nere" — anche buone, ma meno precise e meno sensoriali.  
3. **Italiano naturale**: A ha "riconoscerete" che suona un po’ forzato e "capostipite di una stirpe che riconoscerete" è un calco astratto. B ha "lo stesso sangue", "mille anni in più" — più naturale, più autentico, come un buon autore italiano.  
4. **Ritmo all'orecchio**: B ha un ritmo più fluido, più naturale in dialetto di scrittura narrativa. A ha frasi più lunghe e frammentate ("il cervello si rifiuta di separare") che inciampano in alta voce.  
5. **Niente cliché, niente enfasi gonfiata**: A usa "doloroso", "rifiuta", "capostipite" — troppe parole forzate. B evita i cliché, usa "fa male", "gira un drago enorme", "nessuno sa dire quale sia quella vera" — più semplice, più umano.  
6. **Lascia ai giocatori la voglia di agire**: B chiude con "nessuno di voi sa dire quale sia quella vera" — apre una domanda diretta, un'azione possibile: *cosa fate?*. A chiude con un enigma più astratto, meno azionabile.

Verdetto: B

</details>

## giro2-5: Il giudice è in disaccordo col DM, in tutti e due gli ordini

**Commento.** Sceglie Y tutte e due le volte. Gli piace la chiusa su Thorik e «amore paterno»; non vede che Y spiega ciò che la scena mostra, e chiama «cliché» il nome di Moradin e di Frostforge. Qui il giudice ha un gusto suo, coerente, diverso da quello del DM.

**Testo X (scelto dal DM)**

> Il primo affresco mostra un'era in cui il mondo era ancora caos. Al centro, alto dieci metri, MORADIN: muscoli di granito, barba intrecciata d'oro, mithral e adamantio, e negli occhi le fiamme della creazione. Davanti a lui un'incudine titanica, grande quanto una montagna. Nella sinistra, Frostforge — il martello leggendario, testa di adamantio stellare, manico di ferro grezzo. Nella destra, la CORONA DI ADAMANTIO in fase di nascita, che brilla come una stella appena accesa.

**Testo Y**

> Il primo affresco mostra un'era in cui il mondo era caos. Al centro il dio dei nani, muscoli di granito, barba intrecciata d'oro e di mithral, la creazione accesa negli occhi. Davanti, un'incudine grande quanto una montagna rimbomba a ogni colpo; nella sinistra il martello, nella destra una corona appena nata che brilla come una stella. Intorno ribolle il caos: fiamme, fulmini, pietra liquida, ombre antiche. Lui resta calmo, guarda la corona con amore paterno e lavora per figli che ancora non esistono. Quella sulla fronte di Thorik è la stessa, e diecimila anni non l'hanno cambiata.

**Ordine X in A, Y in B: il giudice sceglie Y**

<details><summary>ragionamento del giudice</summary>

1. **Si capisce al primo ascolto**: B vince perché "il dio dei nani", "lui resta calmo", "quella sulla fronte di Thorik" danno subito identità e contesto. A è più descrittivo ma meno immediato: "MORADIN" è un nome che richiede un momento di riconoscimento.  
2. **Immagini concrete e sensoriali**: B è più vivido: "rimbomba a ogni colpo", "pietra liquida", "ombre antiche" danno un senso di movimento e tensione. A è statico: "brilla come una stella appena accesa" è astratto.  
3. **Italiano naturale**: B ha un ritmo fluido, con frasi che suonano come un racconto di un autore italiano (es. "lui resta calmo, guarda la corona con amore paterno"). A usa termini forti e tecnici ("mithral e adamantio", "fiamme della creazione") che suonano strani e forzati.  
4. **Ritmo all'orecchio**: B ha un ritmo più naturale, con frasi brevi e ripetute che si susseguono senza forzature. A è più "elenco", con pause forzate tra i dettagli.  
5. **Niente cliché e enfasi gonfia**: B evita ogni eccesso: "amore paterno", "diecimila anni non l'hanno cambiata" sono veri, non spiegati, e aggiungono profondità senza forzare. A usa "fiamme della creazione", "in fase di nascita" che suonano come spiegazioni, non immagini.  
6. **Lascia ai giocatori la voglia di agire**: B chiama all'azione con "lui resta calmo, guarda la corona con amore paterno" — suggerisce un'azione che potrebbe essere replicata, un'emozione da sfruttare. A è più statico, come un'immagine di culto, senza un'azione chiara da prendere.  

Verdetto: B

</details>

**Ordine Y in A, X in B: il giudice sceglie Y**

<details><summary>ragionamento del giudice</summary>

1. **Si capisce al primo ascolto**: A vince per chiarezza immediata: "il dio dei nani", "un'incudine grande quanto una montagna", "la corona appena nata" danno subito un'immagine precisa. B è più tecnico ("MORADIN", "Frostforge", "corona di adamantio") e richiede un po' di sforzo per decodificare il nome e il significato.  

2. **Immagini concrete e sensoriali**: A è più sensoriale: "muscoli di granito", "barba intrecciata d'oro e di mithral", "fiamme, fulmini, pietra liquida, ombre antiche" — tutto visibile, palpabile. B è più descrittivo ma meno immersivo: "testa di adamantio stellare" suona astratto, "ferro grezzo" è vago.  

3. **Italiano naturale**: A ha un tono più autentico, fluido, come un racconto di un vecchio artista. B usa termini tecnici e ripetitivi ("adamantio", "ferro grezzo") che suonano come un glossario, non come un racconto.  

4. **Ritmo all'orecchio**: A ha un ritmo più libero, naturale, con frasi brevi e fluide. B è più rigido, con frasi lunghe e strutturate come un elenco, che si inciampa in "MORADIN", "Frostforge", "corona di adamantio".  

5. **Niente cliché e enfasi gonfia**: A evita ogni eccesso: nessuna parola come "leggendario", "immenso", "divino" in modo forzato. B ripete "leggendario", "adamantio", "stella appena accesa" — troppe parole che già sono cliché nel fantasy.  

6. **Voglia di agire**: A lascia spazio all'immaginazione: "figli che ancora non esistono", "lui resta calmo, guarda con amore paterno" — crea un'atmosfera di potere e futuro, che

</details>

## giro2-8: Il giudice cambia idea quando si scambiano i testi

**Commento.** Sceglie sempre il testo in posizione A. Nel primo ordine «È bellissimo» è «un cliché emotivo»; nel secondo la stessa frase è «un'espressione autentica, non tradotta». È il bias di posizione descritto da MT-Bench, e sul 4B colpisce più di due coppie su tre (coerenza fra ordini 0,31).

**Testo X (scelto dal DM)**

> Tu non dormi più, e questo non è un sogno. Ma per la prima volta da quando sei qui qualcuno dorme vicino a te: nel silenzio, tre respiri lenti che conosci come conosci il tuo nome. Accanto a te c'è una quarta cosa che non respira, una forma di polvere e mithral scuro che aspetta, con la pazienza dei cani, di essere chiamata.

**Testo Y**

> Non stai sognando: tu non dormi più. Ma per la prima volta da quando sei qui, qualcuno dorme vicino a te — abbastanza vicino da sentirli, tre respiri lenti che conosci come conosci il tuo nome. E c'è una quarta cosa, accanto a te, che non respira e sta ferma: una forma di polvere e mithral scuro che aspetta, con la pazienza dei cani, di essere chiamata. Tu non l'hai ancora chiamata. Non sai come. Poi, lontanissima, una voce di uomo — un nano, la voce di un nano che hai tenuto per mano — dice il tuo nome nel sonno. E per la prima volta da quando sei morta, hai freddo. È bellissimo. Il freddo è dei vivi.

**Ordine X in A, Y in B: il giudice sceglie X**

<details><summary>ragionamento del giudice</summary>

1. **Si capisce al primo ascolto**: A vince per chiarezza immediata: "qualcuno dorme vicino a te" e "una forma di polvere e mithral scuro" danno subito il contesto senza confusione. B introduce un elemento nuovo (la voce del nano) che richiede un momento di attesa, ma è meno immediato.  
2. **Immagini concrete e sensoriali**: A è più diretto: "tre respiri lenti", "polvere e mithral scuro", "pazienza dei cani" — tutti sensi visivi e tattili. B aggiunge la voce e il freddo, ma il freddo è descritto come "bellissimo", un'emozione astratta che non è sensoriale.  
3. **Italiano naturale**: A ha un ritmo fluido, con frasi semplici e autentiche. B ha un tono più narrativo, con "lontanissima", "hai tenuto per mano", che suonano forzati o tradotti. "È bellissimo" è un cliché emotivo.  
4. **Ritmo all'orecchio**: A è più fluido, con una cadenza naturale e senza pause forzate. B ha una struttura più complessa, con frasi lunghe e interrotte da "non sai come", che inciampano in alta voce.  
5. **Niente cliché e enfasi gonfiate**: A evita ogni esagerazione. B usa "è bellissimo" e "hai tenuto per mano", che sono cliché narrativi e non servono alla scena.  

Verdetto: A

</details>

**Ordine Y in A, X in B: il giudice sceglie Y**

<details><summary>ragionamento del giudice</summary>

1. **Si capisce al primo ascolto**: A vince perché "c'è una quarta cosa che non respira" e "una voce di uomo... dice il tuo nome nel sonno" danno immediatamente un'immagine viva e personale. B è più neutro, con una struttura più fredda e distante.  
2. **Immagini concrete e sensoriali**: A è più ricco: il "freddo è dei vivi", il "nome che conosci come il tuo nome", il "pazienza dei cani" — tutti elementi tangibili e emotivi. B è più descrittivo ma meno coinvolgente, manca il tocco del freddo, della voce, del senso di vita.  
3. **Italiano naturale**: A ha un ritmo più umano, con frasi che suonano come parlano i personaggi: "è bellissimo. Il freddo è dei vivi" è un'espressione autentica, non tradotta da un calco inglese. B è più "giornale", più neutro, con un italiano che sembra scritto da un narratore distante.  
4. **Ritmo all'orecchio**: A ha un ritmo più fluido, con pause naturali e un'alternanza tra immagini e sensazioni ("tu non dormi più... qualcuno dorme vicino a te... una forma... aspetta... poi, lontanissima, una voce..."). B è più lineare, più "elenco", e si perde un po’ in mezzo.  
5. **Niente cliché, enfasi gonfia, spiegazioni**: A non spiega nulla, non dice "è bello perché è strano", ma mostra il freddo come un'esperienza viva, e il nome come un'emozione. B è più "sottile", ma manca il tocco emotivo che spinge il giocatore a reagire.  

Verdetto: A

</details>
