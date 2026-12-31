# Come si usa e si misura `--colloca`, nei due modi

> Forma: **guida pratica** ([Diátaxis](../../plans/adr/ADR-0123-la-documentazione-segue-diataxis.md)). Per chi deve installare il modo completo di `piano_ripresa.py --colloca`, controllare quanto ci azzecca, ricalcolare le costanti di un modo o riprovare una tecnica scartata. Il perché delle scelte è in [COLLOCAZIONE-DELLE-RICHIESTE-PERCHE](../explanation/COLLOCAZIONE-DELLE-RICHIESTE-PERCHE.md), la decisione in [ADR-0180](../../plans/adr/ADR-0180-la-collocazione-delle-richieste-e-la-media-di-dieci-voti-standard-con-il-modo-base-come-ripiego.md), i comandi e le costanti in [RIFERIMENTO-PIANO-DI-RIPRESA](../reference/RIFERIMENTO-PIANO-DI-RIPRESA.md). Nodo R-139, scritta il 2026-12-10.

Si parte dalla radice del repo. Il modo base chiede solo Python 3. Il modo completo chiede librerie e due modelli, e si installa a parte (sezione seguente).

## Scegliere il modo

```bash
python3 scripts/piano_ripresa.py --colloca "testo della richiesta"                       # auto
python3 scripts/piano_ripresa.py --colloca "testo" --colloca-modo base                   # stdlib, 0,13 s
python3 scripts/piano_ripresa.py --colloca "testo" --colloca-modo completo               # S10, circa 30 s
```

Con `auto` il completo parte se librerie e modelli ci sono, altrimenti si ripiega sul base e l'uscita lo dice (`modo base, ripiego: mancano: ...`). Con `completo` e senza il necessario il comando esce 2 e scrive che cosa manca: non ripiega in silenzio. L'uscita (anche con `--json`) porta sempre `modo`, e `ripiego` quando c'è stato.

## Installare il modo completo

Serve un ambiente Python, meglio un venv fuori dal repo; le misure di questo documento sono fatte con Python 3.13.

1. Le librerie, con le versioni fissate: `pip install -r requirements-completo.txt`. Il file contiene anche `bpy` e spaCy, che qui non servono; chi vuole solo `--colloca` installa le righe che lo riguardano: scikit-learn (già in `requirements-dev.txt`), `bm25s==0.3.17`, `mapie==1.6.0`, `sentence-transformers==6.3.0` e `torch==2.15.0+cpu` dall'indice CPU di PyTorch (`--extra-index-url https://download.pytorch.org/whl/cpu`; senza, pip prende la build CUDA, dieci volte più grande). Peso: circa 220 MB di wheel.
2. I modelli, nella cache di Hugging Face, alla revisione fissata. Il comando non scarica mai niente: li cerca e, se mancano, ripiega. Si scaricano una volta, con la rete, e con `HF_HUB_DISABLE_XET=1`, l'impostazione con cui sono stati scaricati i pesi misurati (a runtime `colloca_ml` la imposta da sé, e lavora in modalità offline):

   ```bash
   HF_HUB_DISABLE_XET=1 python3 -c "
   from huggingface_hub import snapshot_download
   snapshot_download('intfloat/multilingual-e5-small', revision='614241f622f53c4eeff9890bdc4f31cfecc418b3')
   snapshot_download('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2', revision='e8f8c211226b894fcb81acc59f3b34ba3efd5f42')"
   ```

   Sono circa 470 MB l'uno, 941 MB in tutto; con la rete del progetto il download è durato circa 6 s per modello. La cache è `HF_HUB_CACHE`, o `HF_HOME/hub`, o `~/.cache/huggingface/hub`: la stessa in cui il comando li cerca.
3. La prova: `python3 scripts/piano_ripresa.py --colloca "una richiesta" --colloca-modo completo`. Se esce 2, il messaggio elenca che cosa manca («modello intfloat/multilingual-e5-small@614241f6»).

Le licenze (MIT, BSD-3-Clause, Apache-2.0) e gli sha256 di wheel e pesi sono in `plans/esperimenti/colloca-adozione-2026-12-10/MISURE.md`. Le dipendenze transitive non hanno ancora un lock con gli hash (lotto A3 di AMBIENTE).

## La misura del repo

```bash
python3 scripts/piano_ripresa.py --colloca-misura                                        # base, una riga
python3 scripts/piano_ripresa.py --colloca-misura --json                                 # tutti i numeri
python3 scripts/piano_ripresa.py --colloca-misura --solo-dal 2026-12-02                  # solo i nodi del 2/12
python3 scripts/piano_ripresa.py --colloca-misura --colloca-modo completo --serie titolo --json
python3 scripts/piano_ripresa.py --colloca-misura --colloca-modo completo --serie chiusura15 --json
python3 scripts/piano_ripresa.py --colloca-misura --serie fonte --json                    # la richiesta com'è scritta, 84 nodi
```

`--serie` sceglie la richiesta di prova: `titolo` (il titolo del nodo, il default), `chiusura15` (le prime quindici parole della sua `Chiusura`) o `fonte` (il campo `Fonte` intero, solo per i nodi che ne hanno almeno cinque parole: 84 il 10/12). La serie `fonte` è la più vicina a una richiesta vera, ma è corta di nodi e i suoi IC95 sono larghi. Si fa sempre su più serie, perché una tecnica che funziona su una sola non è un guadagno certo. Col completo la misura impiega circa 76 s per serie con un thread (il test dice «circa 4 minuti» come stima prudente); il base 3 s. Conviene lanciare le due serie in parallelo e non mandare più di due misure insieme: gli OpenMP delle librerie si contendono i core, ed è per questo che `colloca_ml` fissa un thread ovunque.

Il corpus è `plans/PIANO-RIPRESA-ORCHESTRATA.md`: 170 nodi al 10/12. Cambia ogni volta che il piano cambia, quindi i numeri di oggi non sono quelli di fra un mese. L'uscita è deterministica: due esecuzioni sullo stesso piano stampano la stessa cosa (lo prova il test; per il completo, byte per byte lo stesso JSON).

Che cosa fa, nell'ordine:

1. **La richiesta di prova.** Per ogni nodo, il suo titolo (o le prime quindici parole della Chiusura) fa da richiesta. Il campo `Fonte` non c'entra, tranne che nella serie `fonte`: porta l'ora in cui la richiesta è arrivata e darebbe alla misura un indizio che la richiesta vera non ha, per questo le serie `titolo` e `chiusura15` non lo usano.
2. **Leave-one-out.** Ogni nodo si colloca togliendolo dal corpus (`escludi`). Senza questo, il nodo troverebbe se stesso e il risultato sarebbe il 100%. Nel completo i classificatori si riaddestrano senza quel nodo a ogni prova.
3. **Confronto.** L'ondata consigliata si confronta con l'ondata del nodo (`radice_ondata`, che risale i padri fino a una lettera). Ne vengono le righe «fiducia, giusta o no» su cui lavora tutto il resto.
4. **La base.** La percentuale di chi risponde sempre con l'ondata più grande (la I, 36% sul piano intero). Una collocazione che non batte la base non serve.
5. **La soglia, per validazione incrociata.** Si rimescolano i 170 nodi con un seme, si fanno dieci pieghe; in ognuna la soglia è la più bassa che sulle nove pieghe di training (almeno dieci casi sopra soglia) dà una precisione di 0,80, e si prova sulla piega lasciata fuori. Si ripete per venti semi (`random.Random(seme)`) e si prende la **mediana** delle soglie scelte, insieme a copertura e precisione fuori campione. Il bersaglio 0,80 è una scelta del nodo: un punto aggiunto da solo su cinque finisce nell'ondata sbagliata.
5b. **La soglia di scrittura (solo base).** La chiave `scrittura` dell'uscita JSON dice che cosa succede sopra `SOGLIA_COLLOCA_SCRIVI` (0,60): per `sopra` (tutto ciò che la supera), `hook` (senza i nodi di tipo «espansione», cioè quelli che l'hook scrive davvero) e `suggerimento` (da 0,44) dà automatici, giusti, sbagliati, copertura e precisione con l'IC di Wilson al 95%. `cv` è la validazione incrociata annidata con bersaglio 0,90: soglia mediana, copertura e precisione fuori campione con IC95 bootstrap. Il 10/12 a 0,60: 85% [0,73; 0,95] sui titoli, 87% [0,76; 0,96] sulla Chiusura15, 8 su 8 [0,68; 1,00] sulla serie fonte. L'80% non è dimostrato: i limiti inferiori stanno sotto. Il test `CollocaMisuraScrittura` prova che la misura è deterministica, che non conta le espansioni fra le scritture e che la serie fonte legge il campo giusto. Aggiungere un nodo al piano sposta di un nodo i numeri, quindi quelli che qui valgono per il piano al commit 16995d1c.
6. **I coefficienti di Platt.** Regressione logistica a una variabile (Newton-Raphson, penalità minima) sulle 170 coppie (fiducia, giusta o no): dà `a` e `b`. L'errore di calibrazione atteso e il punteggio di Brier si misurano fuori campione, con dieci pieghe per cinque semi, imparando i coefficienti sul training di ogni piega.
7. **Il quantile conforme.** Per ogni nodo la non conformità è 1 meno il punteggio dell'ondata vera; il quantile è il `ceil((m + 1) · 0,8)`-esimo più piccolo su `m` nodi (con `m` = 170, il 137º). L'insieme delle ondate possibili è l'insieme di quelle con punteggio almeno 1 − q. La copertura si misura fuori campione come i coefficienti di Platt. Nel completo il calcolo passa anche da MAPIE (`SplitConformalClassifier`, LAC), e `mapie_uguale_al_calcolo_a_mano` dice che i due danno gli stessi insiemi.
8. **Il confronto col base (solo completo).** Stessi nodi, a paia: AURC di entrambi, la differenza con l'IC95 per ricampionamento dei nodi (1000, `random.Random(5)`), le ondate giuste guadagnate e perse, il test del segno a due code. Sta in `confronto_base` nell'uscita JSON.

## Come si leggono i numeri

Il 10/12, serie `titolo`, sul piano intero:

| | Modo base | Modo completo |
|---|---|---|
| Ondata giusta (la base è 36%) | 100 (59%) | 111 (65%) |
| AURC | 0,774 | 0,830 |
| Automatici sopra la soglia del modo, giusti | 71 (42%), 58 (82%) · 0,44 | 101 (59%), 82 (81%) · 0,36 |
| Validazione incrociata: soglia, copertura, precisione | 0,44, 43%, 78% | 0,36, 60%, 80% |
| Errore di calibrazione, grezzo e con Platt | 0,150 e 0,039 | 0,224 e 0,033 |
| Conformale all'80%: copertura, ondate in media, singoli | 81%, 2,11, 29% | 80%, 1,84, 40% |
| Dubbie | 58% | 41% |

Come si leggono:

- **Ondata giusta contro base.** La prima deve stare sopra la seconda. Sul sottoinsieme del 2/12 il base non ce la fa (66% contro 67%), perché in quei 58 nodi l'ondata I ne ha 39: l'etichetta è troppo sbilanciata per dire qualcosa.
- **AURC e differenza.** È l'area sotto la curva precisione contro copertura: più è alta, meglio le proposte sicure sono davvero giuste. Il guadagno del completo sul base è +0,055 sui titoli, IC95 [+0,020; +0,093]. Un intervallo che comprende lo zero dice che la differenza può essere rumore: sulle Chiusure l'IC95 è [−0,026; +0,044] e il guadagno non c'è.
- **Guadagnate e perse.** Le ondate giuste che il completo azzecca e il base no, e viceversa (16 e 5 sui titoli). Il test del segno dice se lo squilibrio può essere un caso (p = 0,027).
- **Automatici e giusti.** Sono i nodi sopra soglia e quanti hanno l'ondata giusta. Il secondo numero va letto contro il bersaglio: sul piano e fuori campione, dove le costanti non hanno visto il nodo, i due possono differire (82% e 78% nel base).
- **Soglia mediana.** Se si allontana di più di 0,10 dalla soglia del modo, il test fallisce.
- **Errore di calibrazione, prima e dopo.** Il dopo deve essere più basso.
- **Copertura conforme.** Attesa 80%, garantita solo in media e sotto l'ipotesi che le richieste somiglino ai nodi del corpus. Se scende molto sotto l'80%, le richieste vere stanno finendo fuori dalla distribuzione dei nodi.
- **Ondate in media e singoli.** Dicono quanto il comando sia deciso.
- **Dubbie.** Quante proposte finiscono in card.

Sulla serie `chiusura15` le soglie dei titoli non reggono nel completo: con 0,36 la precisione sopra soglia è il 73%, sotto il bersaglio; la validazione incrociata su quella serie sceglie 0,46 e copre il 34%. Chi vuole collocare testi lunghi col completo deve ricalcolare le costanti su quella serie. Oggi le costanti sono una sola terna per modo, calibrata sui titoli (`COSTANTI_COLLOCA`); una terna per tipo di richiesta chiederebbe una modifica al codice.

## Quando si ricalcolano le costanti

Le costanti sono di ciascun modo (`COSTANTI_COLLOCA`: soglia, `platt_a`, `platt_b`, `q`) e si ricalcolano **sul proprio motore**, mai copiando quelle dell'altro: la fiducia del completo ha un'altra scala (media di dieci voti) e tutte e tre dipendono da essa.

Il test del base, `test_colloca_misura_sul_piano_vero`, non confronta le costanti con numeri fissi: la costante giusta cambia col corpus, e aggiungere nodi al piano non deve romperlo. Controlla le proprietà delle costanti in uso, riportate dal campo `incertezza.costanti_in_uso`: errore di calibrazione (ECE) e Brier con le costanti in uso sotto quelli della fiducia grezza, ECE al più 0,12, copertura conforme con `q` in uso almeno 0,75, precisione sopra la soglia almeno 0,75 con copertura almeno 0,30, e la precisione fuori campione di cv e scrittura come prima. I margini vengono dalla misura dell'11/12 togliendo 5, 15, 30 e 60 nodi al piano (ultimi per `Dal` e casuali con seme fisso): ECE in uso 0,03-0,09 (oggi 0,06, grezzo 0,18), copertura conforme 0,79-0,84, precisione sopra soglia 0,76-0,89.

La deriva è un avviso. `incertezza.deriva` dà, per `platt_a`, `platt_b`, `q` e `soglia`, la costante in uso, la ristimata da questa misura e la differenza; se una supera `DERIVA_TOLLERANZA` (2,5; 1,2; 0,15; 0,15, sopra il rumore normale della ristima), o se le costanti in uso non calibrano meglio del grezzo o la copertura conforme scende sotto il 75%, `avviso` comincia con «ricalibrare» e dà le righe da cambiare. Il testo stampato lo riporta in una riga `AVVISO`, il test lo emette come `warnings.warn`, l'uscita resta 0. Il rumore normale della ristima lo misura `test_la_ristima_sul_piano_vero_ha_un_rumore_dichiarato`, su sottocampioni all'80% del piano. Anche il completo, `test_misura_completo_sul_piano_vero` (solo con `RS_COLLOCA_LENTO=1`, circa 2-4 minuti, col venv delle librerie), controlla le proprietà delle sue costanti in uso e non numeri fissi: ECE e Brier sotto il grezzo, ECE al più 0,12, copertura conforme con `q` in uso almeno 0,75, precisione sopra la soglia almeno 0,70 con copertura almeno 0,30, l'uguaglianza con MAPIE, esattezza sopra la base e precisione fuori campione di cv almeno 0,72; la deriva è un avviso. I margini vengono dalla misura dell'11/12 sul piano vero e su sei piani ridotti (15, 30 e 60 nodi in meno, ultimi per `Dal` e casuali): ECE in uso 0,021-0,082 (grezzo 0,21-0,24), copertura conforme 0,75-0,82, precisione sopra soglia 0,72-0,85, cv 0,79-0,80; con 60 nodi in meno la deriva di a e b supera la tolleranza in un caso su due e l'avviso lo dice. Succede che falliscano quando il piano cresce molto o cambia forma, e quando si cambia il modo di contare (le parole, l'alpha, i pesi, i voti).

Per ricalcolare, per un modo alla volta:

1. `python3 scripts/piano_ripresa.py --colloca-misura --colloca-modo MODO --serie titolo --json`, con `MODO` base o completo.
2. Se la misura ha scritto «ricalibrare», le righe suggerite sono nell'avviso. Altrimenti si copiano nel codice `cv.soglia_mediana` in `soglia`, `incertezza.platt.a` e `.b` in `platt_a` e `platt_b`, `incertezza.conformale.q` in `q`, nella voce di quel modo di `COSTANTI_COLLOCA` (per il base, anche le costanti `SOGLIA_COLLOCA`, `PLATT_A`, `PLATT_B`, `CONFORMALE_Q` da cui la voce deriva).
3. Si rilancia `python3 -m pytest -q scripts/tests/test_piano_ripresa.py -k colloca` (e col completo `RS_COLLOCA_LENTO=1`).
4. Se la misura è cambiata davvero, si scrive in `plans/MEMORIA-STORICA.md` con i numeri di prima e di dopo; non si ritocca una costante per far passare il test.

Cambiare la fiducia (i pesi, i voti) sposta tutte e tre le costanti: Platt e il quantile sono calcolati sulla fiducia e non sono indipendenti da essa.

## Registrare l'esito e leggere la percentuale

Il registro `plans/colloca-esiti.jsonl` dice quante collocazioni automatiche erano giuste su richieste vere. Si riempie in due tempi: la collocazione quando arriva la richiesta, l'esito quando il nodo si chiude. Per un nodo che l'hook ha scritto il secondo tempo è automatico (sotto); a mano resta per i nodi nati in altro modo e per le card.

1. **La collocazione.** La scrive l'hook alla prima richiesta di un thread (e solo se la richiesta è lunga cinque parole o più, e non cita già un nodo). A mano: `python3 scripts/piano_ripresa.py --colloca "testo" --colloca-registra`; l'uscita JSON porta l'id nel campo `id_registro`. L'id è `C-` più otto caratteri, e l'hook lo scrive nella riga che passa all'agente, dentro il comando da lanciare.
2. **L'esito.** Quando il nodo è nato, si dice sotto quale ondata:

   ```bash
   python3 scripts/piano_ripresa.py --colloca-esito C-1a2b3c4d F        # una lettera di ondata
   python3 scripts/piano_ripresa.py --colloca-esito C-1a2b3c4d R-139    # o il nodo: si risolve nella sua ondata
   ```

   Esce 2 se l'id non è nel registro o se l'ondata non esiste. Un esito sbagliato si corregge ripetendo il comando: vince l'ultimo.

   Un nodo con `Collocato-da: hook C-…` non ha bisogno del comando: `--visto`, quando lo chiude, registra come esito la radice dei suoi `Padre`, cioè l'ondata davvero scelta. Lo fa una volta sola (se l'ultimo esito è già quello, non scrive), in silenzio se il registro o l'id mancano, e non blocca mai il Visto. Il passo `visto` di `piano.yml` fa già `git commit -a`, quindi la riga arriva nella PR del Visto.
3. **La lettura.** `python3 scripts/piano_ripresa.py --colloca-esiti` (con `--json` i numeri separati) stampa le collocazioni automatiche giuste (la proposta uguale all'ondata scelta, contate solo con l'esito noto), le card (quante, e in quante la consigliata coincideva con la scelta) e i senza esito. Con il registro vuoto dice «nessuna collocazione registrata»; con collocazioni ma senza esiti dice «nessun esito ancora» e non una percentuale. La stessa riga esce nel riepilogo del lunedì (job `lunedi` di `piano.yml`, sezione «Collocazioni automatiche (R-139)»).

La percentuale vale quanto il numero di esiti: con pochi casi un solo errore la sposta di molti punti, e il livello di confronto è quello del test (72% fuori campione, 81-82% sopra soglia nella misura sul piano). Il file si scrive solo in coda; non si riordina e non si cancella una riga. Lo committa il thread che ha ricevuto la collocazione, nella sua PR e insieme al nodo: `piano_ripresa.py --check` boccia un nodo `Collocato-da: hook C-…` senza la riga di collocazione nel registro (il controllo è nel ramo `--check` del comando, non in `controlla()`). `.gitattributes` dichiara `plans/colloca-esiti.jsonl merge=union`, lo standard git per i file solo in coda, e due PR che accodano righe diverse si fondono senza conflitto; con il pulsante di merge di GitHub non è provato. Resta scoperto il caso di una collocazione suggerita o in card che non diventa un nodo: la riga sta nel checkout e non ha chi la committi.

## Provare un'altra tecnica con il banco

Il banco con le altre tecniche non è nel repo. Sta in `/mnt/project-files/colloca-banco-2026-12-10/`: `LEGGIMI.md` lo descrive, e i risultati sono `RISULTATI-selezione-annidata.txt`, `RISULTATI-strati-ablazione-calibrazione.txt` e `RISULTATI-strati-su-S10.txt`. Non si copia negli script del repo.

Per rifarlo:

1. In un ambiente a parte, fuori dal repo (un venv in `/tmp`), si installano `snowballstemmer`, `scikit-learn`, `numpy` e, per gli embedding, `torch` per CPU e `sentence-transformers`. Si lancia con `HF_HUB_DISABLE_XET=1`. I modelli sono quelli della sezione sull'installazione.
2. Gli script cercano i propri file in `/tmp/lab` e le librerie in `/tmp/lab/pk2`. Il modo più semplice di adattare i percorsi è un collegamento: `ln -s /mnt/project-files/colloca-banco-2026-12-10 /tmp/lab`, e le librerie installate con `pip install --target /tmp/lab/pk2` se non stanno già nell'ambiente. Altrimenti si cambiano i percorsi nelle prime righe di `voti.py` e dei file che la richiamano.
3. Si lancia dalla radice del repo, perché gli script leggono `plans/PIANO-RIPRESA-ORCHESTRATA.md` del giorno.
4. L'ordine: `voti.py` calcola i quindici voti (probabilità sulle nove ondate per ogni nodo, per le due serie) e li salva in `/tmp/lab/V.pkl`; `anal.py` fa la selezione in avanti e all'indietro dentro la validazione incrociata, il confronto con la media di tutti i voti e lo stacking; `anal2.py` fa gli strati cumulativi, l'ablazione e la calibrazione; `run10.py` aggiunge strati alla combinazione S10 (combinazione adottata a peso 2 o 3, un voto scartato per volta, tutti insieme) e prova Platt e conformale. Gli script `run1.py`...`run9.py` sono le prove di una tecnica alla volta; `banco.py` ha i pezzi in comune (tokenizzatori, BM25, BM25F, valutazione e soglia).
5. Il piano di oggi non è quello del 10/12: i numeri non torneranno al decimale. Si rifanno prima con il piano di oggi quelli del modo che si vuole battere, e si confronta una tecnica nuova con quelli, non con le tabelle di questo documento.

## Quando si riconsidera una scelta

Il modo completo passa a testing se, misurato su richieste vere (non sui titoli dei nodi), l'IC95 della differenza di AURC dal base sta sopra zero su **entrambe** le serie con le costanti calibrate per ciascuna, e Jfs dà l'ok (ADR-0099). Una tecnica scartata entra con la stessa regola, e se il guadagno vale il costo. Il passaggio utile è il registro degli esiti (sezione sopra): ogni collocazione proposta con la sua ondata davvero scelta, da cui si rifanno le tabelle con richieste vere. Il registro c'è ma è vuoto, e fino a che non ha esiti la differenza resta fra titoli, e i titoli sono la forma più favorevole.
