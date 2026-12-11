# Misure del modo completo di `--colloca` (R-139, 2026-12-10)

Il modo completo (S10, `scripts/colloca_ml.py`) è la media a pesi uguali di dieci voti: Complement NB su parole e su
caratteri, kNN con BM25 (bm25s), kNN a n-grammi, LinearSVC su parole e su caratteri, regressione logistica sulle parole,
regressione logistica e kNN su multilingual-e5-small, kNN su paraphrase-multilingual-MiniLM-L12-v2. Senza snowball.
Canale **unstable** (ADR-0099). Il modo base (BM25 e Complement NB in stdlib) resta il ripiego.

## Come si è misurato

- Piano del 10/12/2026, 170 nodi, ondata vera = radice dell'ondata del nodo. Leave-one-out: ogni nodo è collocato senza se stesso.
- Due serie di richieste: il titolo del nodo, e le prime 15 parole della Chiusura (`--serie titolo|chiusura15`).
- Librerie alle versioni fissate in `requirements-completo.txt`: scikit-learn 1.9.1, bm25s 0.3.17, MAPIE 1.6.0,
  sentence-transformers 6.3.0, torch 2.15.0+cpu; modelli alle revisioni `614241f6` (e5) e `e8f8c211` (MiniLM), dalla cache
  locale, senza download. Python 3.13, venv fuori dal repo.
- Comando: `python3 scripts/piano_ripresa.py --colloca-misura --colloca-modo completo --serie S --json`. Il confronto col base
  è nello stesso comando: stessi nodi, a paia; IC95 per ricampionamento bootstrap dei nodi (1000, `random.Random(5)`);
  test del segno a due code sui nodi in cui i due modi differiscono.
- Le tre costanti del modo completo sono ricalcolate con la stessa procedura del base (`soglia_cv`, `_adatta_platt`,
  quantile conforme) sulla serie dei titoli, e stanno in `COSTANTI_COLLOCA["completo"]`: soglia **0,36**, Platt a **8,0** e
  b **−2,6**, q conforme **0,86**. Il base ha 0,44, 6,7 e −2,5, 0,94 (invariate).

## Titoli (la serie su cui sono calibrate le costanti)

| | modo base | modo completo |
|---|---|---|
| ondata giusta | 100 su 170 (59%) | **111 su 170 (65%)** |
| AURC | 0,774 | **0,830** |
| differenza AURC (completo − base) | | **+0,055, IC95 [+0,020, +0,093]** |
| ondate giuste guadagnate / perse | | 16 / 5, test del segno p = 0,027 |
| automatici sopra soglia | 71 (42%), 58 giusti (82%) · soglia 0,44 | **101 (59%), 82 giusti (81%)** · soglia 0,36 |
| CV fuori campione (10×20, bersaglio 0,80) | soglia mediana 0,44, copertura 43%, precisione 78% | soglia mediana 0,36, **copertura 60%, precisione 80%** |
| errore di calibrazione, grezzo → Platt (fuori campione) | 0,150 → 0,039 | 0,224 → 0,033 |
| Brier, grezzo → Platt | 0,231 → 0,211 | 0,240 → 0,190 |
| conformale al 80%: copertura fuori campione | 81% | 80% (MAPIE 80%) |
| ondate in media nell'insieme · insiemi con una sola | 2,11 · 29% | 1,84 con le costanti (1,91 fuori campione) · 40% |
| dubbie (sotto soglia) | 58% | 41% |

Il modo completo batte il base sui titoli in modo credibile: l'IC95 della differenza di AURC sta sopra zero e le ondate
giuste guadagnate superano le perse. A parità di precisione sopra soglia (81% contro 82%) piazza da solo 30 collocazioni
in più su 170. La calibrazione grezza è peggiore (la media di dieci modelli diversi non è una probabilità), ma Platt la
porta allo stesso livello del base.

## Prime quindici parole della Chiusura

| | modo base | modo completo |
|---|---|---|
| ondata giusta | 98 su 170 (58%) | 109 su 170 (64%) |
| AURC | 0,766 | 0,775 |
| differenza AURC | | **+0,009, IC95 [−0,026, +0,044]**: non distinguibile da zero |
| ondate giuste guadagnate / perse | | 17 / 6, test del segno p = 0,035 |
| automatici con le costanti del modo | 72 (42%), 58 giusti (81%) · soglia 0,44 | 96 (56%), 70 giusti (**73%**) · soglia 0,36 |
| CV fuori campione | soglia mediana 0,44, copertura 43%, precisione 78% | soglia mediana **0,46**, copertura 34%, precisione 75% |
| errore di calibrazione, grezzo → Platt | 0,130 → 0,064 | 0,218 → 0,056 |
| conformale: copertura fuori campione · ondate in media | 81% · 2,13 | 80% (MAPIE 80%) · 2,48 |

Qui il modo completo **non** batte il base in modo credibile sull'AURC. Dà più ondate giuste (109 contro 98, p = 0,035
del segno), ma la fiducia ordina le collocazioni più o meno come prima. E le costanti calibrate sui titoli non reggono su
questa serie: con la soglia 0,36 la precisione sopra soglia è il 73%, sotto il bersaglio 0,80; la validazione incrociata sulla
serie sceglierebbe 0,46 e coprirebbe il 34%, meno del base (43%). Chi collocasse richieste lunghe come una Chiusura col modo
completo dovrebbe ricalibrare soglia e Platt. Il banco (MS-0421) aveva già visto lo stesso: sulle Chiusure l'IC95 dei
quindici voti contiene lo zero.

## Equivalenze verificate

- **bm25s = `_bm25` del base**: i punteggi del base sono quelli di bm25s (lucene, float64) per (k1+1); il test lo prova su
  piano sintetico a nove cifre.
- **MAPIE = LAC a mano**: `SplitConformalClassifier(conformity_score="lac", prefit=True)` dà gli stessi insiemi del quantile
  `_quantile_conforme`, nei test sintetici e in tutte le 50 pieghe delle due misure (`mapie_uguale_al_calcolo_a_mano: true`).
  Un primo confronto su Chiusura15 dava «diverso» in 3 casi su 850 collocazioni: non era MAPIE. Il confronto a mano scriveva
  `s >= 1 − q`, che perde un pareggio per l'arrotondamento di `1 − (1 − s)`; nella forma della non conformità, `1 − s <= q`,
  i due coincidono sempre. Un test lo fissa.
- **Determinismo**: due `--colloca` completi danno byte per byte lo stesso JSON; la misura del titolo con 4 thread di BLAS e
  quella con un thread solo danno gli stessi numeri (111 giuste, AURC 0,830, soglia mediana 0,36).

## Tempi (4 core, CPU, Python 3.13)

- Per richiesta: circa **30 s** a freddo (importare torch e scikit-learn, caricare i due modelli dalla cache, calcolare gli
  embedding dei 170 nodi, addestrare i classificatori). Il base: 0,13 s. Non c'è cache degli embedding su disco.
- Per misura (`--colloca-misura`, una serie, confronto col base compreso): circa **76 s** con un thread, due misure in
  parallelo. Una prima prova senza limitare i thread di BLAS impiegò 247 s da sola, e 34 minuti di CPU a testa con due
  misure insieme: gli OpenMP di scikit-learn e di torch si contendevano i core. `colloca_ml` fissa ora un thread ovunque.

## Limiti

- Il corpus è il piano stesso, non richieste reali con l'ondata decisa a mano: i nodi di una stessa ondata si somigliano, e
  il leave-one-out ne risente. Il guadagno su richieste vere è da misurare quando il registro degli esiti (R-139) le avrà.
- Le costanti sono calibrate sui titoli. Sono giuste per richieste brevi come un titolo; non per testi lunghi.
- Costo: circa 220 MB di wheel più 941 MB di pesi nella cache (MISURE.md). Il modo completo è facoltativo e fuori dalla CI e
  dal percorso del DM, che resta stdlib.
- Il canale resta **unstable**. Per testing mancano la misura ripetuta su richieste vere e l'ok del DM (ADR-0099).
