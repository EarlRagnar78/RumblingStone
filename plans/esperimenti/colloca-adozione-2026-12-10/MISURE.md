# Adozione delle dipendenze del modo completo di `--colloca` (R-139, 2026-12-10)

Canale: **unstable** (ADR-0099). Nessuna di queste librerie entra in CI né nel
percorso del DM; restano in `requirements-completo.txt`, come spaCy (ADR-0101).

## Licenze, lette nel file LICENSE della wheel o nella card

| Componente | Versione | Licenza letta | Dove | Compatibile con il repo |
|---|---|---|---|---|
| bm25s | 0.3.17 | MIT | `bm25s-0.3.17.dist-info/licenses/LICENSE`, 21 righe | sì |
| mapie | 1.6.0 | BSD-3-Clause | `mapie-1.6.0.dist-info/licenses/LICENSE`, 27 righe; `THIRD_PARTY_NOTICES.md` (confseq e conditional-conformal, entrambe MIT) | sì |
| scikit-learn | 1.9.1 | BSD-3-Clause | `scikit_learn-1.9.1.dist-info/licenses/COPYING`; vendorizzati MIT (`sklearn/externals/*/LICENSE`) | sì |
| sentence-transformers | 6.3.0 | Apache-2.0 | `sentence_transformers-6.3.0.dist-info/licenses/LICENSE`, 201 righe; `NOTICE.txt` | sì |
| torch | 2.15.0+cpu | licenza BSD in stile PyTorch, con componenti Apache-2.0, MIT, BSD | `torch-2.15.0+cpu.dist-info/licenses/LICENSE`, 84 righe; un file per componente in `third_party/` | sì |
| multilingual-e5-small | revisione `614241f6` | MIT | card HF, riga 97 (`license: mit`) | sì |
| paraphrase-multilingual-MiniLM-L12-v2 | revisione `e8f8c211` | Apache-2.0 | card HF, riga 53 (`license: apache-2.0`) | sì |

Nessuna licenza è incompatibile con quella del repo (MIT, BSD e Apache-2.0 sono
liberi per uso interno; i pesi non entrano nel repo, vanno in cache). Il gate
di `rumblingstone-edizione` non si ferma su nessuna voce.

## Versioni e scelta di scikit-learn

Scelto **1.9.1**, già fissato in `requirements-dev.txt` per ADR-0154 e in CI.
Il banco ha usato 1.10.0; cambiare versione in CI richiede una ragione propria
(e il banco stesso annota che i risultati non sono identici fra versioni). La
misura di `--colloca-misura` è stata rifatta con 1.9.1: le cifre di `MISURE-modo-completo.md` sono sue.

Torch è fissato a **2.15.0+cpu**, dall'indice CPU già in `requirements-completo.txt`.
Era un pavimento `>=2.5`.

## Hash sha256 (wheel e pesi)

| File | Dimensione | sha256 |
|---|---|---|
| bm25s-0.3.17-py3-none-any.whl | 76.467 B | `ba1885e98bf6570f0f5b424661d0572171cfa8b36221d246996672e201d369af` |
| mapie-1.6.0-py3-none-any.whl | 573.257 B | `6bb6b217f33f1301913d230efab68b8b6ec3c0dcdf1e7ad28ccce73435f71dfb` |
| scikit_learn-1.9.1 (cp313, x86_64 manylinux) | 9,1 MB | `55e79d6e9b0923f1a978179822bd43d7f5543f45e970a00fe861f43486380aba` |
| sentence_transformers-6.3.0-py3-none-any.whl | 780.346 B | `fb89d876edb6cb3a82b7a90f74bd7eb1118412ffabe56b249bd1884d35e705db` |
| torch-2.15.0+cpu (cp313, manylinux_2_28 x86_64) | 209,5 MB | `0f6f69701b2d38ddc412364dfb92e2e13e74960d33fa3573b4930ced626e81c7` |
| e5-small `model.safetensors` | 470.641.600 B | `1a55775f53449dac10a2bcbc312469fac40b96d53198c407081a831f81c98477` (verificato scaricando: 6,6 s) |
| MiniLM `model.safetensors` | 470.641.600 B | `eaa086f0ffee582aeb45b36e34cdd1fe2d6de2bef61f8a559a1bbc9bd955917b` (verificato scaricando: 6,1 s) |

Gli hash delle wheel sono quelli di PyPI e dell'indice PyTorch. Le dipendenze
transitive (transformers, huggingface-hub, numpy, scipy, joblib…) **non** sono
bloccate con hash: serve un lock (lotto A3 di AMBIENTE), non ancora fatto.

## Costo

- Wheel del modo completo: circa 219 MB in tutto (torch 209,5 MB, sklearn 9,1 MB,
  mapie 0,6 MB, sentence-transformers 0,8 MB, bm25s 0,1 MB). Installato non misurato.
- Pesi dei due modelli: 941 MB insieme, più la cache di transformers.
- Tempo di download dei pesi: 6 s per ciascuno con la rete del proxy.

## Stato dell'adozione

Aggiornato dopo che il modo completo di `--colloca` è nel codice (`scripts/colloca_ml.py`, misure in
`MISURE-modo-completo.md`). ADR-0180 non scarta più gli embedding: li adotta dentro la media di dieci voti (S10).

- **bm25s, mapie**: adottati in unstable, per il modo completo. Il BM25 di bm25s dà gli stessi punteggi di quello in
  stdlib (provato a nove cifre) e MAPIE gli stessi insiemi del calcolo a mano (50 pieghe per serie). Per la promozione
  vale la regola del modo completo, sotto.
- **sentence-transformers, e5-small, MiniLM**: adottati in unstable, nel modo completo (tre dei dieci voti). Sui titoli
  l'intera combinazione batte il base: differenza di AURC +0,055, IC95 [+0,020; +0,093]. Sulle Chiusure no: +0,009,
  [−0,026; +0,044]. MiniLM da solo fa il 45,9% sui titoli, peggio del BM25 (p = 0,01): conta dentro la media, non da solo.
- **Promozione a testing** per tutto il modo completo: la differenza di AURC dal base con IC95 sopra zero su entrambe le
  serie, su richieste vere e con costanti calibrate per ciascuna, e l'ok del DM (ADR-0099). Oggi manca la misura su richieste
  vere, perché manca il registro degli esiti di R-139.
- **Non fatto qui**: hash dei transitivi (A3 di AMBIENTE) e misura su richieste vere. La misura con scikit-learn 1.9.1,
  rimasta aperta nella versione precedente di questo file, è fatta: le cifre di `MISURE-modo-completo.md` sono con 1.9.1.

Comando per rifare la misura: `python3 scripts/piano_ripresa.py --colloca-misura --colloca-modo completo` (il base, senza il modo: `--colloca-misura`).
