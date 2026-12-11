# Perché `--colloca` mette una richiesta nel piano così

> Forma: **spiegazione** ([Diátaxis](../../plans/adr/ADR-0123-la-documentazione-segue-diataxis.md)). Racconta di che cosa è fatto `piano_ripresa.py --colloca` nei suoi due modi, perché ogni pezzo c'è e quanto ci si può fidare. La decisione è in [ADR-0180](../../plans/adr/ADR-0180-la-collocazione-delle-richieste-e-la-media-di-dieci-voti-standard-con-il-modo-base-come-ripiego.md); i comandi, le costanti e le righe del modo stanno in [RIFERIMENTO-PIANO-DI-RIPRESA](../reference/RIFERIMENTO-PIANO-DI-RIPRESA.md); come si installa, si rifà la misura e si ricalcolano le costanti è in [GUIDA-MISURA-COLLOCA](../how-to/GUIDA-MISURA-COLLOCA.md). Nodo R-139, scritta il 2026-12-10.

Il nodo R-139 non è chiuso. Il giudizio su dove va una richiesta è nel codice e misurato; l'hook che lo usa all'avvio del thread, la card sotto soglia e il registro degli esiti ci sono dal seguito del 10/12 (sezione «L'hook, la card e il registro»), e Jfs ha scelto che l'hook scriva da solo sopra una soglia. L'hook è partito in un Claude Code vero ma non è visto che il modello usi ciò che l'hook gli passa, e il registro è vuoto.

## Il problema

Il piano di ripresa (`plans/PIANO-RIPRESA-ORCHESTRATA.md`) è un albero: nove ondate, dalla A alla I, e sotto ognuna i nodi `R-nnn`. Ogni richiesta nuova di Jfs deve diventare un nodo, e prima bisogna decidere sotto quale ondata. Fatto a mano, lo fa chi ha letto il piano per intero, cioè quasi nessuno: il piano ha 170 nodi e cresce ogni giorno.

`--colloca "<testo>"` propone la posizione e non scrive nel piano. Se la proposta è abbastanza sicura (sopra la soglia di scrittura) l'hook all'avvio del thread aggiunge il punto da solo; altrimenti suggerisce, o serve una card a Jfs con le prime tre posizioni. Una richiesta messa nell'ondata sbagliata non fa danni subito e se ne accorgono in pochi, quindi il comando deve dire anche quanto è sicuro, e la sicurezza dichiarata deve corrispondere ai fatti.

## I due modi

Il comando ha due motori, e l'uscita dice sempre quale ha usato (campo `modo`).

- **Modo base.** Due voti in sola libreria standard, senza installare niente: costa 0,13 s a richiesta. È quello che gira in CI e dove le librerie mancano.
- **Modo completo.** Dieci voti con le librerie che la comunità usa per questo lavoro (scikit-learn, bm25s, MAPIE, sentence-transformers). Costa circa 30 s a richiesta e circa 1,2 GB tra wheel e modelli. È in canale *unstable* ([ADR-0099](../../plans/adr/ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md)): finché non c'è una misura su richieste vere e l'ok di Jfs, non è il percorso del DM.

Con `--colloca-modo auto`, il default, il completo parte se librerie e modelli ci sono; altrimenti il comando ripiega sul base e scrive il motivo nel campo `ripiego`. Chi forza `completo` senza il necessario riceve l'uscita 2. Il perché dei due motori è nella storia: il base è la risposta data prima, il completo è la risposta alla domanda di Jfs «e se usiamo le librerie con la combinazione migliore?».

## Il modo base

Il comando legge titolo e `Chiusura` di ogni nodo, toglie le parole vuote («di», «che», «sotto») e riduce ogni parola ai primi sei caratteri, così «collocare», «collocazione» e «colloca» si incontrano. Poi due metodi indipendenti votano l'ondata.

**BM25.** È il punteggio che i motori di ricerca usano da trent'anni per dire quanto un testo somiglia a una domanda: conta quante parole rare hanno in comune, senza premiare i testi lunghi (costanti k1 1,5 e b 0,75, i valori consueti). I tre nodi più vicini alla richiesta votano ciascuno l'ondata a cui appartengono, pesati dal proprio punteggio. Sa dire «questa richiesta somiglia a quei tre nodi» e non sa niente delle ondate in generale: se i vicini sono pochi e sparsi, vota male.

**Complement Naive Bayes.** È un classificatore che impara dai 170 nodi quali parole segnano quale ondata, guardando per ogni ondata le parole che compaiono fuori da essa (Rennie e altri, 2003, pensato per classi sbilanciate come le nostre: l'ondata I ha da sola il 36% dei nodi). Usa le parole pesate TF-IDF con frequenza sublineare, e un'alpha di 1. Il codice riproduce `ComplementNB` di scikit-learn: sullo stesso corpus le probabilità coincidono fino alla quindicesima cifra. Sa generalizzare («parole di documentazione» porta alla H anche senza un vicino identico) e sbaglia dove le parole sono ambigue.

I due metodi sbagliano in posti diversi, ed è questo che rende utile la media: il punteggio di ogni ondata è metà della probabilità del Naive Bayes e metà della quota del BM25. L'ondata consigliata è quella col punteggio massimo, e **la fiducia è quel punteggio**. Una versione precedente teneva l'ondata del solo Naive Bayes e usava il BM25 come conferma; sull'esattezza la differenza era piccola (102 ondate giuste su 170 contro 100), ma senza un punteggio per ondata non si può calibrare né costruire l'insieme delle ondate possibili.

## Il modo completo

È la media a pesi uguali di dieci voti. Ognuno dà una probabilità per ognuna delle nove ondate, e li accomuna una cosa: guardano il testo da angoli diversi, e sbagliano su richieste diverse.

| Voto | Libreria | Che cosa guarda |
|---|---|---|
| Naive Bayes sulle parole | scikit-learn | quali parole segnano quale ondata (come il base) |
| Naive Bayes sui caratteri | scikit-learn | n-grammi di 3-5 caratteri: regge errori di battitura e forme diverse della stessa parola |
| kNN con BM25 | bm25s | i tre nodi con più parole rare in comune (come il base, con la libreria) |
| kNN a n-grammi | scikit-learn | i tre nodi con più sequenze di caratteri in comune |
| LinearSVC sulle parole | scikit-learn | il confine fra ondate nello spazio delle parole |
| LinearSVC sui caratteri | scikit-learn | lo stesso, sui n-grammi |
| Regressione logistica sulle parole | scikit-learn | una probabilità per ondata dai pesi delle parole |
| Regressione logistica su e5 | scikit-learn, multilingual-e5-small | lo stesso, sul significato della frase |
| kNN su e5 | multilingual-e5-small | i cinque nodi più vicini per significato |
| kNN su MiniLM | paraphrase-multilingual-MiniLM-L12-v2 | idem, con un altro modello |

Tre voti guardano il significato (i due embedding) e sette le parole e i caratteri. Gli embedding portano il guadagno più grande sui titoli: kNN su e5 +0,033 e MiniLM +0,039 di AURC aggiunti, da soli, al base. Sulle Chiusure lo stesso voto di MiniLM vale −0,021, e per questo non va tenuto da solo ma dentro la media.

I voti si fanno la media semplice, senza pesi appresi, e la ragione è nelle misure del banco. La selezione automatica dei voti, in avanti e all'indietro dentro la validazione annidata, è instabile: ogni piega sceglie voti diversi (sui titoli LinearSVC sui caratteri in 44 pieghe su 50, MiniLM in 37, e5 in 27) e sulle Chiusure peggiora in modo credibile (differenza di AURC [−0,181; −0,043]). Lo stacking, un secondo modello che pesa i voti, non batte la media semplice (AURC 0,785 sui titoli e 0,748 sulle Chiusure, con i quindici voti). La media non ha niente da imparare, e con 170 nodi non c'è molto da imparare.

La scelta dei dieci voti, fra i quindici provati dal banco, è la composizione chiamata S10. Fuori sono rimasti Naive Bayes con Snowball, BM25F, RM3, RRF e Rocchio. La prova è stata fatta a rovescio: aggiunti a S10 uno alla volta o tutti insieme, o con la combinazione base come voto in più (peso 2 o 3), non migliorano. Sui titoli l'AURC va da 0,818 a 0,831 contro 0,830 di S10, con tutti gli intervalli di confidenza che contengono lo zero; sulle Chiusure da 0,773 a 0,783 contro 0,774, e nessuno ha l'intervallo della differenza interamente sopra zero (RM3 è il più vicino, +0,008 [+0,000; +0,016], e sui titoli vale −0,001). S10 contiene già quello che gli strati davano.

Le librerie hanno un compito in più oltre al voto: MAPIE calcola l'insieme conformale delle misure. A mano si ottengono gli stessi insiemi (provato in tutte le 50 pieghe delle due serie, e un test lo fissa), quindi `--colloca` non ne ha bisogno per rispondere a una richiesta; lo usa la misura.

Due garanzie tengono il modo completo ripetibile. I semi e il numero di thread sono fissi (un thread ovunque: senza il limite le librerie numeriche e torch si contendevano i core, e una misura impiegò 247 s invece di 76), quindi due `--colloca` danno lo stesso JSON. E non scarica niente a runtime: i modelli si leggono dalla cache locale alla revisione fissata, e se ne manca uno il comando ripiega sul base.

## Che cosa dicono i numeri che stampa

**Fiducia** è un numero da 0 a 1 che ordina le proposte dalla meno alla più sicura. Non è una probabilità: nel base la fiducia media è 0,44 e l'ondata consigliata è giusta nel 59% dei casi, quindi il numero grezzo dichiara meno di quello che vale. Nel completo il difetto è più grande (la media di dieci modelli diversi non è una probabilità: errore di calibrazione grezzo 0,224 contro 0,150). Serve per confrontare una proposta con un'altra e per decidere dove mettere la soglia, e per niente altro.

**Soglia di suggerimento.** Sopra, la proposta è utile a chi la legge; sotto, la collocazione è **dubbia** e va in card. Per scrivere nel piano ce n'è una seconda, più alta (sezione sull'hook). Il valore non è scelto a occhio: in una validazione incrociata si divide il piano in dieci parti, si sceglie la soglia sui nove decimi come la più bassa che dà l'80% di ondate giuste, e la si prova sul decimo lasciato fuori; si ripete con venti rimescolamenti diversi e si prende la mediana. Ogni modo ha la sua soglia, perché la fiducia dei due motori ha scale diverse: 0,44 il base e 0,36 il completo. Sul piano intero, sopra la soglia il base ha 71 nodi su 170 (42%) con 58 giusti (82%), il completo 101 (59%) con 82 giusti (81%). Fuori campione il completo copre il 60% a precisione 80%, il base il 43% a 78%.

**Probabilità stimata.** È la fiducia riportata a una probabilità vera con la calibrazione di Platt: una regressione logistica con una sola variabile, che impara dai 170 casi quanto vale davvero ogni livello di fiducia. La formula è `1 / (1 + exp(−(a · fiducia + b)))`, con a 6,7 e b −2,5 nel base, a 8,0 e b −2,6 nel completo. L'errore di calibrazione atteso (la distanza media fra probabilità dichiarata e frequenza osservata, su cinque gruppi di uguale numerosità) scende, misurato fuori campione, da 0,150 a 0,039 nel base e da 0,224 a 0,033 nel completo. Platt non cambia l'ordine delle proposte: sul completo l'ordine è identico in tutte le 50 pieghe e l'AURC con e senza Platt coincide. Cambia che il numero si può citare. Il punteggio di Brier scende da 0,231 a 0,211 nel base, da 0,240 a 0,190 nel completo.

**Ondate possibili.** Una sola ondata consigliata nasconde che a volte due o tre sono plausibili. L'insieme conformale è l'elenco di tutte le ondate il cui punteggio è almeno 1 − q, con q 0,94 nel base e 0,86 nel completo. La regola viene dalla predizione conforme, in forma split con il punteggio LAC: si prende, fra i 170 casi, quanto è poco conforme il caso al livello 80%, e si include ogni ondata che passerebbe quel livello. La garanzia, dimostrata sotto scambiabilità, è che in media l'ondata vera sta nell'insieme almeno l'80% delle volte; fuori campione sta nell'81% nel base e nell'80% nel completo. L'insieme ha in media 2,11 ondate nel base (29% di insiemi singoli) e 1,84 nel completo (40%). Quando l'insieme ha una sola ondata il comando dice «poco dubbio»; con più ondate, «dubbia».

**Collocazione dubbia.** Sotto soglia: il 58% dei 170 nodi nel base, il 41% nel completo. Il comando non pretende di fare meglio: dove non sa, chiede.

## Che cosa si guadagna, e dove no

Sui titoli, la forma che le richieste reali hanno più spesso, il completo batte il base in modo credibile: ondata giusta 111 su 170 contro 100, AURC 0,830 contro 0,774, differenza +0,055 con IC95 [+0,020; +0,093] (l'IC95 è l'intervallo di confidenza al 95% ottenuto ricampionando i nodi, e uno che non comprende lo zero dice che la differenza non è rumore). Le ondate giuste guadagnate sono 16 e le perse 5 (test del segno p = 0,027). A parità di precisione sopra soglia, piazza da solo 30 collocazioni in più.

Sulle prime quindici parole della Chiusura non è vero: AURC 0,775 contro 0,766, differenza +0,009 con IC95 [−0,026; +0,044]. Le ondate giuste sono di più (109 contro 98) ma la fiducia ordina le collocazioni più o meno come prima. E le costanti calibrate sui titoli non reggono: con la soglia 0,36 la precisione sopra soglia è il 73%, sotto il bersaglio 0,80, e la validazione incrociata su quella serie sceglierebbe 0,46 coprendo il 34%, meno del base (43%). Chi collocasse testi lunghi come una Chiusura col modo completo dovrebbe ricalcolare soglia e Platt su quella serie; lo si fa con `--serie chiusura15`, come dice la guida di misura.

Il costo è la ragione per cui la scelta è di Jfs. A freddo, un `--colloca` completo impiega circa 30 s (importare torch e scikit-learn, caricare i due modelli, calcolare gli embedding dei 170 nodi, addestrare i classificatori; non c'è cache degli embedding su disco), contro 0,13 s del base. Le wheel pesano circa 220 MB e i pesi dei due modelli 941 MB; le versioni sono fissate in `requirements-completo.txt`, e la misura non è identica fra versioni delle librerie.

## Come ci si è arrivati

La richiesta di Jfs del 10/12 era di provare le tecniche della comunità, anche quelle scartate, come strati sommati, e di tenere la combinazione che migliora. Le tecniche cercate in rete e nelle buone pratiche sono sei famiglie: ranking BM25 e varianti (BM25F con pesi per campo, RM3 che amplia la domanda con i documenti trovati, fusione RRF di classifiche); classificatori su parole e su n-grammi di caratteri (Naive Bayes, SVM lineare, Rocchio, regressione logistica); embedding di frasi (e5-small e MiniLM, anche nella forma SetFit); stacking (`StackingClassifier` di scikit-learn); calibrazione (Platt, isotonica, `CalibratedClassifierCV`); predizione conforme (MAPIE, split conformal con LAC o APS). Due idee sono state scartate in partenza perché non si applicano a una richiesta nuova: la propagazione di etichette sul grafo delle dipendenze e le caratteristiche dai file toccati o dal nodo padre; la richiesta, quando arriva, non ha ancora dipendenze, file né padre.

Il banco ha provato quindici voti sui 170 nodi, ognuno in leave-one-out (la richiesta è il titolo del nodo, che si colloca senza se stesso), su due serie: il titolo e le prime quindici parole della Chiusura, per vedere se una tecnica funziona solo sui titoli. La misura di merito è l'AURC, l'area sotto la curva che mette in ascisse la quota di proposte accettate (dalle più sicure) e in ordinate quante sono giuste.

Gli strati cumulativi sulla combinazione base (AURC titoli e Chiusure della base 0,774 e 0,766) davano 0,798 e 0,753 con tre voti in più in stdlib, 0,805 e 0,764 con dodici voti con scikit-learn, 0,825 e 0,775 con anche gli embedding; nessuno aveva l'intervallo sopra zero su entrambe le serie, e fu scartato per il costo. La seconda domanda di Jfs ha rovesciato la prova: invece di aggiungere strati al base, si è tenuto il completo come motore a sé, con le sue costanti. Sui titoli batte il base in modo credibile, e questo è il risultato che l'ADR adotta, con i limiti detti sopra.

Il banco e i suoi risultati stanno in `/mnt/project-files/colloca-banco-2026-12-10/`, fuori dal repo; la misura del modo completo, riproducibile con un comando del repo, è in `plans/esperimenti/colloca-adozione-2026-12-10/MISURE-modo-completo.md`.

## L'hook, la card e il registro

Il giudizio da solo non serve se nessuno lo chiede. Tre pezzi lo portano dove nascono le richieste.

**Due soglie, perché 0,44 non basta per scrivere.** Jfs aveva chiesto che l'hook collocasse da sé sopra l'80% di precisione, e di suggerire sotto. La soglia 0,44, scelta per arrivare all'80%, fuori campione dà il 78%: non ci arriva. Per scrivere si è cercata una seconda soglia con lo stesso metodo (validazione incrociata annidata) e un bersaglio più alto, 0,90, e il valore è 0,60 nel modo base (`SOGLIA_COLLOCA_SCRIVI`). Fuori campione la precisione a 0,60 è l'85% sui titoli (IC95 [0,73; 0,95]) e l'87% sulle prime quindici parole della Chiusura (IC95 [0,76; 0,96]), con una copertura del 20-22%; sulla serie nuova `--serie fonte`, cioè la richiesta com'è scritta nel campo Fonte di 84 nodi, 8 su 8, IC95 [0,68; 1,00]. Da 0,44 a 0,60 l'hook suggerisce soltanto. Il modo completo non ha una soglia di scrittura misurata e fuori dall'hook non scrive.

**L'80% non è dimostrato.** I limiti inferiori degli IC95 stanno tutti sotto 0,80, e la scelta della soglia usa gli stessi dati che la valutano, quindi la stima puntuale è ottimistica. Si è tenuto il predefinito `soglia` perché la stima puntuale è sopra l'80% e perché una scrittura sbagliata si toglie senza fatica.

**L'hook scrive il nodo, e lo scrive con prudenza.** `--hook-prompt` è agganciato a `UserPromptSubmit`. Alla prima richiesta di un thread chiama `colloca` e, se la fiducia è da 0,60, aggiunge al piano un nodo `[ ]` sotto l'ondata consigliata, con `Collocato-da: hook C-…`, il responsabile «thread (da assegnare)» e Chiusura e Misura «da scrivere dal thread». Non lo committa. Il nodo si scrive solo se la richiesta non somiglia a un nodo che c'è: in quel caso il tipo è «espansione» e il thread deve prendere quel nodo, perché un doppione costa più di un'ondata sbagliata. Si scrive solo se il piano in git non ha modifiche non committate e se, dopo la scrittura, il controllo del piano non trova errori nuovi; altrimenti l'hook rimette il file com'era, byte per byte, e ripiega sul suggerimento. Senza `session_id` l'hook non fa niente.

**Perché è reversibile.** Il nodo non è committato: `git checkout -- plans/PIANO-RIPRESA-ORCHESTRATA.md` lo toglie, e `git revert` fa lo stesso se il thread l'ha già committato. `COLLOCA_HOOK=suggerisce` riporta l'hook al comportamento di prima. Sul leave-one-out dei 170 nodi l'hook scrive circa una richiesta su dieci (18 nodi, 11%) e sbaglia ondata in 2 casi su 18 sui titoli: circa una scrittura su dieci o venti. Il costo che resta è di chi trova un nodo che non ha scelto, e il numero di nodo libero lo prenotano anche le PR aperte, che l'hook non vede: la CI prende l'id doppio.

**Che cosa è stato provato.** In Claude Code 2.1.341 non autenticato, dove nessun modello risponde ma gli hook partono, lo stdin reale di `UserPromptSubmit` porta sempre `session_id` e l'`additionalContext` compare nella trascrizione come allegato `hook_additional_context`. Non è visto che il modello lo usi. Su richieste in linguaggio naturale a 0,60 l'hook scrive di rado: in due prove la fiducia è stata 0,39-0,41 e non ha scritto. La sessione headless non legge il `.claude/settings.json` del repo: gli hook arrivano da `~/.claude/settings.json`, che `claude-progetto.sh` genera all'avvio del container e che va rigenerato dopo la modifica. Nei thread di progetto il primo messaggio arriva come riga `isMeta` (ADR-0153), e l'hook scatta sul primo messaggio digitato dopo.

**Nell'hook c'è solo il modo base.** Il completo impiega circa 30 s a freddo e l'hook ha 5 s: oltre, esce in silenzio e il thread parte come se l'hook non ci fosse. Per questo l'hook usa i due voti in stdlib (0,13 s), con le costanti e la soglia del base. Chi vuole il completo lancia `--colloca` a mano. L'hook esce sempre 0, parla una volta sola per thread, tace sulle richieste brevi, sui comandi e sui testi che citano già un nodo, e lo spengono la costante `HOOK_COLLOCA_AZIONE`, `COLLOCA_HOOK=spento`, `PIANO_RIPRESA_OFF=1` o il file `.piano-off`.

**La card sotto soglia.** Quando la fiducia è sotto la soglia l'hook non propone una posizione: dice «dubbio» e rimanda a `--colloca-card`, che compone la card (le prime tre posizioni, la probabilità stimata di ciascuna, la consigliata, e l'opzione «la colloco io a parole»). Non la posta: lo fa il coordinatore. Le probabilità delle opzioni dopo la prima sono stime non validate: la calibrazione di Platt è misurata sull'ondata consigliata, non sulla seconda e la terza.

**Il registro è pubblico, e per questo è breve.** `plans/colloca-esiti.jsonl` sta nel repo e il repo è condiviso: ogni riga porta la richiesta ridotta a dodici parole al più, senza indirizzi, link, `@nome`, id di card e numeri lunghi. È una cautela, non una garanzia: un nome proprio scritto in chiaro nella richiesta passa. Si scrive solo in coda, perché due thread che registrano insieme non devono riscriversi, e l'esito è una riga a parte che si collega all'id.

Il registro aveva due limiti fuori dal codice, ora chiusi in parte. Chi lo committa: il thread che ha ricevuto la collocazione, nella sua PR e insieme al nodo, perché è l'unico che sa che quella riga è sua; `--check` boccia un nodo `Collocato-da: hook C-…` senza la riga, e `.gitattributes` fonde per unione le righe accodate da PR diverse (`merge=union` è lo standard git per i file solo in coda; con il pulsante di merge di GitHub non è provato). E l'esito: `--visto` registra da sé l'ondata davvero scelta, la radice dei `Padre` del nodo, quando chiude un nodo scritto dall'hook. Resta fuori il caso di una collocazione suggerita o in card che non diventa un nodo: nessuno ne scrive l'esito. La percentuale del lunedì dirà «nessun esito ancora» finché non si chiude il primo nodo scritto dall'hook.

## Che cosa non si sa

Una collocazione giusta qui è «la stessa ondata del nodo vero», e le ondate non sono classi pulite: `Padre` è un'etichetta tematica e un nodo di documentazione di un'ondata di piattaforma ha un'altra ondata, con ragione. Il massimo ottenibile è basso: l'ondata giusta è il 59% dei casi sul piano intero nel base e il 65% nel completo, contro il 36% di chi risponde sempre «I».

Sul sottoinsieme dei 58 nodi del 2/12 (`--solo-dal 2026-12-02`) il modo base non batte «sempre I»: ondata giusta 66% contro 67%, perché l'ondata I ne ha 39. Per il completo la misura su quel sottoinsieme non è stata fatta.

Il corpus è il piano stesso: i nodi di una stessa ondata si somigliano, e il leave-one-out ne risente. Le scelte (alpha, soglie, costanti di Platt e dei quantili, la composizione dei dieci voti) sono fatte sullo stesso piano su cui si misura, senza un secondo piano di verifica. I confini del tipo (espansione di un nodo da 0,30 sul punteggio normalizzato del primo vicino, ramo nuovo sotto 0,10) non sono misurati, né per il base né per il completo: il piano non dice se un nodo è nato come espansione.

La misura giusta, quando il comando incontrerà richieste vere, è il registro degli esiti: ogni collocazione con la sua ondata davvero scelta, da cui rifare le tabelle. Il registro c'è ed è vuoto: si riempie quando un thread riceve un nodo dall'hook e il nodo si chiude (sezione precedente). Da lì si decide anche se il modo completo passa a testing. L'hook è girato dentro un Claude Code vero ma senza un modello che risponda: `session_id` e `additionalContext` sono verificati, l'uso che ne fa l'agente no, e per saperlo serve un thread autenticato. Nei thread già avviati l'hook arrivava solo se `~/.claude/settings.json` veniva rigenerato a mano: ora lo riallinea l'avvio di sessione, dalla sessione successiva. Il modo completo a 0,60 non è stato misurato.
