# ADR-0180 — La collocazione delle richieste è la media di dieci voti standard, con il modo base come ripiego

**Stato**: proposta (2026-12-10), canale **unstable** ([ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md))
**Data**: 2026-12-10
**Decisione-fonte**: Jfs, 10/12, nel thread del nodo R-139. Prima richiesta: ridurre gli errori di collocazione con le tecniche della comunità applicabili in modo deterministico (16:00), cercare altre tecniche, misurare anche le scartate come strati e scegliere la combinazione migliore (16:06). Seconda richiesta, a banco chiuso: se si usa la versione con le librerie e le si applica la combinazione migliore trovata, i numeri migliorano? Era stato provato? Ha senso? A questa seconda domanda risponde il modo completo. Vale anche la preferenza di Jfs, scritta nella regola dello standard di fatto del 2026-11-08, per le soluzioni che la comunità già usa.
**Rapporti**: nodo R-139 di [ADR-0161](ADR-0161-il-lavoro-rimasto-ha-un-registro-con-caselle-e-una-misura.md); [ADR-0179](ADR-0179-le-decisioni-su-uno-standard-citano-la-fonte-letta.md) per le fonti; [ADR-0056](ADR-0056-una-norma-senza-misura-non-esiste.md) per la misura; [ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md) per il canale. Spiegazione in `docs/explanation/COLLOCAZIONE-DELLE-RICHIESTE-PERCHE.md`, misura in `docs/how-to/GUIDA-MISURA-COLLOCA.md`, cifre del modo completo in `plans/esperimenti/colloca-adozione-2026-12-10/MISURE-modo-completo.md`.

## Contesto

Ogni richiesta nuova deve entrare nel piano sotto un'ondata. Il piano ha 170 nodi al 10/12 e l'ondata I da sola ne ha il 36%: chi risponde sempre «I» ha ragione una volta su tre. La prima versione di `--colloca` usava il solo BM25 e una soglia di 0,80 scelta a occhio: 99 ondate giuste su 170 (58%), 59 collocazioni automatiche, 49 giuste (83%).

Mancavano un metodo che sbagli meno e un modo di dire quanto è sicuro. L'errore costa una card in più a Jfs se il comando è troppo prudente, un nodo nell'ondata sbagliata se è troppo audace. Quanto alla sicurezza, «fiducia 0,44» non vuol dire che una proposta su due è giusta.

La prima risposta (la media di due voti in sola libreria standard, Naive Bayes e BM25) è rimasta nel codice e oggi è il **modo base**. Il banco (`/mnt/project-files/colloca-banco-2026-12-10/`, `LEGGIMI.md`) aveva già misurato quindici voti e due metodi di combinazione, e aveva scartato la media di tutti per il costo. Jfs ha chiesto di rimettere in discussione quel costo: con le librerie standard di fatto, la combinazione migliore sale davvero? Il modo completo è la risposta, scritta in `scripts/colloca_ml.py`.

Le tecniche cercate nel thread del nodo il 10/12 sono SetFit (embedding di frasi con una testa addestrata su pochi esempi), stacking e calibrazione di scikit-learn, predizione conforme di MAPIE. Gli indirizzi delle pagine non sono stati riletti scrivendo questo ADR: la regola di ADR-0179 (indirizzo e data di lettura) vale qui solo per il banco, non per le fonti in rete. Le licenze delle librerie e dei modelli sono state lette nei file della wheel e nelle card: `MISURE.md` della stessa cartella.

## Decisione

1. **`--colloca` ha il modo base e il modo completo**, scelti da `--colloca-modo` (`auto`, `base`, `completo`). Con `auto`, il default, vale il completo se librerie e modelli ci sono, altrimenti il base, e l'uscita dichiara il motivo del ripiego. Un completo forzato senza il necessario esce 2. L'uscita porta sempre il campo `modo`.
2. **Il modo completo è la media a pesi uguali di dieci voti**, ciascuno una distribuzione sulle nove ondate, tutti in librerie che la comunità usa:
   - Complement Naive Bayes sulle parole (scikit-learn, alpha 1, TF-IDF sublineare, parole ridotte a 6 caratteri);
   - Complement Naive Bayes sui caratteri (n-grammi 3-5, alpha 0,3);
   - kNN con BM25 (bm25s, tre vicini);
   - kNN a n-grammi di caratteri (tre vicini);
   - LinearSVC sulle parole;
   - LinearSVC sui caratteri;
   - regressione logistica sulle parole;
   - regressione logistica sugli embedding di multilingual-e5-small;
   - kNN su multilingual-e5-small;
   - kNN su paraphrase-multilingual-MiniLM-L12-v2.
   Nessun voto usa Snowball. I modelli si leggono dalla cache locale alla revisione fissata e non si scarica niente a runtime; semi e thread sono fissi, quindi due esecuzioni danno lo stesso JSON.
3. **Il modo base** resta com'era: BM25 (k1 1,5, b 0,75, tre vicini) e Complement Naive Bayes in stdlib, uguali al primo per costruzione. È il ripiego e il modo della CI.
4. **Per entrambi i modi** l'ondata è il massimo della media e la fiducia è quel massimo. La probabilità stimata è la fiducia calibrata con Platt; le ondate possibili sono l'insieme conformale con punteggio LAC e alpha 0,2; la soglia, sopra la quale l'azione è `aggiungi` e sotto la quale la collocazione è dubbia (`card`), è la mediana di una validazione incrociata di 10 pieghe per 20 semi con bersaglio di precisione 0,80. Nel completo il conformale delle misure passa da MAPIE, che a mano dà gli stessi insiemi (provato in tutte le 50 pieghe delle due serie).
5. **Le costanti sono per modo** (`COSTANTI_COLLOCA`) e ognuna si ricalcola con la stessa procedura sul proprio motore, mai copiata dall'altro:

   | | soglia | Platt a | Platt b | q conforme |
   |---|---|---|---|---|
   | base | 0,44 | 6,7 | −2,5 | 0,94 |
   | completo | 0,36 | 8,0 | −2,6 | 0,86 |

   Il test fallisce se la misura si allontana dalle costanti del modo (soglia di 0,10, `a` di 1,5, `b` di 0,6, `q` di 0,06).
6. **Il canale è unstable.** Per testing mancano la misura su richieste vere e l'ok del DM (ADR-0099). Il modo completo non entra in CI né nel percorso del DM: sta in `requirements-completo.txt`, come spaCy (ADR-0101).

### La misura del modo completo

Sul piano di 170 nodi, la richiesta è il titolo del nodo, ogni nodo si prova senza se stesso (`python3 scripts/piano_ripresa.py --colloca-misura --colloca-modo completo --serie titolo`). Le costanti del completo sono calibrate su questa serie.

| Titoli | Modo base | Modo completo |
|---|---|---|
| Ondata giusta | 100 (59%) | 111 (65%) |
| AURC | 0,774 | 0,830 |
| Differenza di AURC, IC95 | | +0,055 [+0,020; +0,093] |
| Giuste guadagnate e perse | | 16 e 5, test del segno p = 0,027 |
| Copertura fuori campione, a precisione 0,80 | 43% (78%) | 60% (80%) |
| Errore di calibrazione, grezzo e con Platt | 0,150 e 0,039 | 0,224 e 0,033 |
| Ondate nell'insieme conformale, insiemi con una sola | 2,11 e 29% | 1,84 e 40% |
| Collocazioni dubbie | 58% | 41% |

L'intervallo della differenza sta sopra zero: sui titoli il completo batte il base in modo credibile. Sulle prime quindici parole della Chiusura la storia è diversa.

| Chiusure | Modo base | Modo completo |
|---|---|---|
| Ondata giusta | 98 (58%) | 109 (64%) |
| AURC | 0,766 | 0,775 |
| Differenza di AURC, IC95 | | +0,009 [−0,026; +0,044] |
| Soglia scelta dalla validazione incrociata, copertura | 0,44, 43% | 0,46, 34% |

L'intervallo contiene lo zero. Le ondate giuste sono di più (17 guadagnate contro 6 perse), ma la fiducia ordina le proposte come prima. E la soglia calibrata sui titoli non si trasferisce: con 0,36 sulle Chiusure la precisione sopra soglia scende al 73%, sotto il bersaglio. Chi collocasse testi lunghi con il completo dovrebbe ricalcolare soglia e Platt su quella serie.

### Strati in più sulla combinazione a strumenti: non migliorano

Prima di fissare il completo si è chiesto se si potesse far meglio aggiungendo a S10 gli strati già provati (`RISULTATI-strati-su-S10.txt` nel banco; combinazioni fisse, e la validazione annidata vale per soglia, Platt e q): la combinazione adottata di NB e BM25 con peso 2 o 3, uno alla volta i cinque voti scartati (Snowball, BM25F, RM3, RRF, Rocchio), e tutti e cinque insieme. Sui titoli nessuna variante supera S10: AURC fra 0,818 e 0,831 contro 0,830, con differenze tra −0,011 e +0,001 e intervalli che contengono lo zero (NB e BM25 a peso 3: [−0,024; +0,000]). Sulle Chiusure le differenze stanno fra −0,001 e +0,008; l'unica con l'estremo inferiore a zero è RM3 (+0,008 [+0,000; +0,016]), che sui titoli vale −0,001. Il guadagno aggiunto a S10 è quindi nullo: S10 contiene già quello che gli strati davano.

Platt e conformale non cambiano l'ordine delle proposte (in tutte le 50 pieghe l'ordine è identico e l'AURC con e senza Platt coincide: 0,8118). Cambiano quanto la fiducia somiglia a una probabilità: l'errore di calibrazione sui titoli scende da 0,224 a 0,038, e il Brier da 0,240 a 0,192.

### La selezione automatica dei voti resta scartata

La selezione in avanti e all'indietro dentro la validazione annidata (10 pieghe per 5 semi) è instabile: ogni piega sceglie voti diversi (sui titoli LinearSVC sui caratteri in 44 pieghe su 50, MiniLM in 37, e5 in 27), e sulle Chiusure peggiora, con differenza di AURC [−0,181; −0,043] dalla combinazione base. Il completo è una combinazione fissa a pesi uguali, scelta una volta sola. Lo stacking con regressione logistica, dal canto suo, non batte la media semplice (AURC 0,785 titoli e 0,748 Chiusure sui quindici voti, [−0,014; +0,076] e [−0,038; +0,047]).

### Il seguito: l'hook scrive sopra 0,60, suggerisce sopra 0,44, la card propone, il registro conta

Il 10/12 si è aggiunto quello che portava il giudizio alle richieste vere (commit ddc73778): hook, card, registro. In un primo momento l'hook solo suggeriva; la card di Jfs (cmsg_019sykApdKEBBe8D8NJyiFEG7YYzJN7ekx8fcfW16EZ9gw) ha avuto risposta lo stesso giorno: «fai tutte le prove e poi modifica se riesce a individuare decentemente invece di suggerire». Il coordinatore l'ha tradotta in una regola: sopra l'80% di precisione l'hook colloca da solo, sotto resta il suggerimento con la card.

- **L'hook** `--hook-prompt` (`UserPromptSubmit`, `.claude/settings.json`). Alla prima richiesta di un thread chiama `colloca` nel modo base (il completo, circa 30 s, supera il timeout di 5 s), una volta per thread, esce sempre 0. La costante `HOOK_COLLOCA_AZIONE` ha tre valori: `soglia` (predefinito), `suggerisce` (come prima) e `spento`; `COLLOCA_HOOK` vince sulla costante. Con `soglia` scrive il nodo nel piano se la fiducia è da 0,60 in su; altrimenti suggerisce (da 0,44) o dice «dubbio» e rimanda a `--colloca-card`.

#### Perché due soglie

Il bersaglio di precisione è 0,80. La soglia 0,44, scelta dalla validazione incrociata sul bersaglio 0,80, fuori campione dà il 78%: non lo raggiunge, quindi non basta per scrivere nel piano. Per la scrittura la validazione incrociata annidata cerca il bersaglio 0,90 e sceglie 0,60 (`SOGLIA_COLLOCA_SCRIVI`, solo nel modo base; nel completo vale `None` e l'hook non scrive, perché il completo non ha una soglia di scrittura misurata). Fra 0,44 e 0,60 la proposta resta utile a chi la legge, ma non abbastanza per scriverla da soli.

| Modo base, fuori campione | Precisione | IC95 | Copertura |
|---|---|---|---|
| Soglia di scrittura 0,60, serie titolo | 85% | [0,73; 0,95] | 20% |
| Soglia di scrittura 0,60, serie Chiusura15 | 87% | [0,76; 0,96] | 22% |
| Soglia di scrittura 0,60, serie fonte (84 nodi) | 8 su 8 | [0,68; 1,00] | |
| Soglia di suggerimento 0,44 | 78% | | |

**La precisione di almeno 0,80 non è dimostrata.** Il limite inferiore dell'IC95 sta sotto 0,80 in tutte e tre le serie; la stima puntuale è sopra. Si è tenuto il predefinito `soglia` perché la stima puntuale lo permette e la scrittura si annulla senza costi (sezione sulle conseguenze). Sul leave-one-out dei 170 nodi, i nodi che l'hook scriverebbe (sopra 0,60 e non «espansione») sono 18 (11%): 16 giusti (89%, IC95 [0,67; 0,97]) sui titoli, 2 scritti sotto l'ondata sbagliata; sulla Chiusura15 20 (12%), 20 giusti (100%, [0,84; 1,00]). Le cifre sopra 0,60 senza il filtro (28 nodi, 26 giusti, 93%) sono ottimistiche, perché la soglia è scelta sugli stessi dati.

#### Quando scrive

Tutte insieme: la richiesta è la prima del thread (marcatore per `session_id`; senza `session_id` l'hook non fa niente); non cita un nodo né dichiara «Nodo:»; la fiducia è da 0,60; la richiesta non somiglia a un nodo che c'è (tipo «espansione»: lì il thread deve prendere quel nodo, un doppione sarebbe un errore peggiore dell'ondata sbagliata); il piano è in git e senza modifiche non committate; la stessa richiesta non è già stata collocata oggi; dopo la scrittura `controlla` non trova errori nuovi. Se una condizione cade ripristina il piano byte per byte e ripiega sul suggerimento. Il nodo scritto è `[ ]`, con Padre l'ondata, Resp «thread (da assegnare)», Milestone `da-collocare`, `Collocato-da: hook C-…`, Chiusura e Misura «da scrivere dal thread», senza Visto, Budget né Thread; il registro lo segna con l'azione `scritto`.

#### Perché è reversibile

Il nodo non è committato: `git checkout -- plans/PIANO-RIPRESA-ORCHESTRATA.md` lo toglie, o `git revert` se il thread l'ha già committato. Per tornare al solo suggerimento: `COLLOCA_HOOK=suggerisce` o la costante. Il pre-push chiede comunque «Nodo: R-nnn» nei commit, quindi un nodo sbagliato lo vede chi lo committa.

#### Che cosa è stato provato

Claude Code 2.1.341, non autenticato (nessun modello risponde, ma gli hook partono): lo stdin di `UserPromptSubmit` porta sempre `session_id` e `additionalContext` compare nella trascrizione come allegato `hook_additional_context`. Tempo reale dell'hook 0,11-0,14 s. Su richieste in linguaggio naturale a 0,60 scrive di rado (due prove: fiducia 0,39-0,41, nessuna scrittura): l'hook scrive circa una richiesta su dieci, e circa una scrittura su dieci o venti sbaglia ondata.

Non è visto che il modello USI l'`additionalContext`. Il `.claude/settings.json` del repo non è letto dalla sessione headless: gli hook arrivano da `~/.claude/settings.json`, che `claude-progetto.sh` genera all'avvio del container, e va rigenerato dopo la modifica. Vale anche per i thread nuovi, finché la PR non è su main. Il difetto di `claude-progetto.sh` non è stato corretto qui. Nei thread di progetto il primo messaggio arriva come riga `isMeta` (ADR-0153) e l'hook scatta sul primo messaggio digitato dopo.

- **La card** `--colloca "T" --colloca-card`: le prime tre posizioni dell'insieme conformale con la probabilità stimata, la consigliata (la prima) e l'opzione «la colloco io a parole». Non posta niente. Le probabilità dopo la prima sono stime non validate.
- **Il registro** `plans/colloca-esiti.jsonl`, solo in coda, con la richiesta in forma breve e senza dati personali (repo pubblico), `--colloca-esito ID ONDATA` per l'esito e `--colloca-esiti` per la percentuale di automatiche giuste, che il job `lunedi` di `piano.yml` stampa. Chi lo committa (R-139, 11/12): il thread che ha ricevuto la collocazione, nella sua PR e insieme al nodo; `--check` boccia un nodo `Collocato-da: hook C-…` senza la sua riga, e `.gitattributes` dà al file `merge=union`. L'esito lo scrive `--visto` quando chiude un nodo scritto dall'hook (la radice dei suoi `Padre`; idempotente, mai bloccante). Resta scoperto il caso suggerito o in card senza nodo.

## Alternative considerate

| Opzione | A favore | Contro, e che cosa costa |
|---|---|---|
| **Media di dieci voti standard, con il base come ripiego** (scelta) | la sola che batte il base in modo credibile sui titoli: AURC +0,055 [+0,020; +0,093], 60% di copertura contro 43%; usa gli standard di fatto; il ripiego dà sempre una risposta | circa 30 s a richiesta, circa 220 MB di wheel e 940 MB di modelli; non trasferibile alle Chiusure; costanti da tenere per ciascun modo; unstable |
| Solo il modo base (la versione precedente di questo ADR) | nessuna dipendenza, 0,13 s, ogni pezzo si rifà con un comando | AURC 0,774 sui titoli; il 58% delle collocazioni in card |
| Media di tutti i quindici voti | AURC 0,806 sui titoli | sulle Chiusure 0,760 [−0,018; +0,035]; contiene voti che S10 non usa e non migliorano (vedi sopra) |
| Selezione automatica dei voti | combina da sola | instabile, peggiora sulle Chiusure, costa un ciclo di selezione a ogni ricalcolo |
| Stacking con regressione logistica | un secondo livello pesa i voti | non batte la media semplice, addestra molti pesi su 170 nodi |
| S10 con NB e BM25 a peso 2 o 3, o con un voto scartato in più | | nessun guadagno misurabile (sopra) |
| Isotonica al posto di Platt | più libera nella forma | con 170 casi tende a sovradattare (rischio noto, non misurato qui); Platt porta già l'errore a 0,033 |
| Conformale con punteggio APS | insiemi adattivi | più complesso; il LAC copre già l'80% atteso; non provata |
| Propagazione di etichette sul grafo delle dipendenze, caratteristiche dai file toccati o dal nodo padre | informazione in più | una richiesta nuova non ha ancora dipendenze, file né padre: non applicabili |

Le ultime tre righe dicono che cosa non è stato misurato, non che cosa è stato scartato dalla misura.

## Come si riconsidera la decisione

Il modo completo passa a testing se, su **richieste vere** e non sui titoli dei nodi, la differenza di AURC dal base ha l'IC95 sopra zero su **entrambe** le serie (titolo e prime quindici parole della Chiusura), con costanti calibrate per ciascuna, e se Jfs dà l'ok. Il banco dice come rifare la misura: `docs/how-to/GUIDA-MISURA-COLLOCA.md`. Il registro degli esiti c'è (sezione sul seguito) ma è vuoto e non ha chi lo alimenti da sé: da lì si ricavano le richieste vere e quante collocazioni automatiche erano giuste, e la misura parte quando ha esiti.

## Le conseguenze

Quello che si paga:

- **Costo.** Circa 30 s a ogni `--colloca` a freddo (si importano torch e scikit-learn, si caricano i due modelli, si calcolano gli embedding dei 170 nodi, si addestrano i classificatori; non c'è una cache su disco), contro 0,13 s del base. Circa 220 MB di wheel e 941 MB di pesi nella cache. Il modo completo resta fuori da CI e dal percorso del DM, che è stdlib.
- **La soglia non è trasferibile fra richieste brevi e lunghe.** 0,36 sui titoli, 0,46 sulle Chiusure. Sulle Chiusure il completo non batte il base in modo credibile (+0,009 [−0,026; +0,044]); con la soglia dei titoli la precisione sopra soglia è il 73%, sotto il bersaglio, e con la soglia giusta per quella serie la copertura è il 34%, contro il 43% del base. Chi lo usa su testi lunghi deve ricalcolare le costanti.
- **Le costanti sono otto** (soglia, Platt a e b, q, per ciascun modo) e dipendono dal piano. Quando il piano cresce molto la misura scrive «ricalibrare» (un avviso, uscita 0) e dà le righe da cambiare: la deriva delle costanti è un avviso, il test misura la calibrazione (ECE, Brier, copertura conforme, precisione) delle costanti in uso. La procedura resta scritta, non automatica.
- **Le scelte sono fatte sul corpus su cui si misura.** Il corpus è il piano stesso, non richieste vere con l'ondata decisa a mano: i nodi di una stessa ondata si somigliano e il leave-one-out ne risente. La soglia e la combinazione sono scelte sulla stessa misura che le valuta. L'ondata `Padre` è un'etichetta tematica rumorosa, e il massimo ottenibile è basso.
- **I confini del tipo non sono misurati**: espansione da 0,30 sul punteggio normalizzato del primo vicino, ramo nuovo sotto 0,10. Non è misurato nemmeno quanto il modo completo li sposti.
- **Il canale è unstable** e le librerie non hanno un lock degli hash dei pacchetti transitivi (A3 di AMBIENTE). La misura non è identica fra versioni delle librerie: le versioni sono fissate in `requirements-completo.txt`.
- **Il nodo R-139 resta aperto.** L'hook scrive nel piano su una stima di precisione che il suo stesso IC95 non conferma (limite inferiore 0,67-0,76 contro il bersaglio 0,80). Chi la paga sono il thread, che trova un nodo che non ha scelto, e il coordinatore, che lo rilegge. Non è visto che il modello usi l'`additionalContext`; `~/.claude/settings.json` si riallinea ora a ogni avvio di sessione (`session-start.sh` rilancia `claude-progetto.sh`), con effetto dalla sessione successiva; l'R-nnn libero non vede le PR aperte (la CI prende l'id doppio); il modo completo non è misurato a 0,60 e non scrive. Nell'hook c'è solo il modo base. Il registro lo committa il thread che riceve il nodo; che il pulsante di merge di GitHub rispetti `merge=union` non è provato. `--visto` registra l'esito dei nodi scritti dall'hook, quindi la percentuale del lunedì dice «nessun esito ancora» solo fino al primo nodo chiuso; i casi suggerito e card senza nodo restano senza esito. I nomi propri scritti in chiaro nella richiesta breve restano nel registro pubblico. La risposta di Jfs alla card c'è; la misura vera arriva con gli esiti.
Quello che si guadagna: sulla stessa precisione sopra soglia (81% contro 82%), il completo piazza da solo 101 collocazioni su 170 contro 71, con sei punti di ondata giusta in più. La probabilità dichiarata resta calibrata fuori campione (errore 0,033) e le ondate possibili hanno copertura dichiarata (80%). Il ripiego sul base fa sì che il comando risponda sempre, anche senza librerie. Tutto si rifà con `python3 scripts/piano_ripresa.py --colloca-misura --colloca-modo completo`. Il rollback è `COLLOCA_HOOK=suggerisce` per l'hook o un revert della PR: il modo base non dipende dal completo.

**Da rivedere se**: la differenza di AURC sulle richieste vere ha l'IC95 che contiene lo zero su una delle due serie; la copertura conforme fuori campione scende sotto il 75%; la precisione degli automatici nel registro degli esiti scende sotto il 72%, il livello che il test accetta fuori campione.
