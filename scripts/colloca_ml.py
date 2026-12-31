#!/usr/bin/env python3
"""colloca_ml.py — il «modo completo» di `piano_ripresa.py --colloca` (R-139, ADR-0180, canale unstable di ADR-0099).

Il modo base di `--colloca` è solo stdlib (BM25 + Complement Naive Bayes). Il modo completo, detto S10, fa la media a pesi
uguali di dieci voti, ciascuno una distribuzione sulle ondate, con le librerie che sono lo standard di fatto:

  1. Complement Naive Bayes sulle parole (scikit-learn, alpha 1, TF-IDF sublineare, parole ridotte ai primi 6 caratteri);
  2. Complement Naive Bayes sui caratteri (char_wb 3-5, alpha 0,3);
  3. kNN con BM25 (bm25s, metodo lucene, k1 1,5, b 0,75, tre vicini);
  4. kNN con la similarità coseno degli n-grammi di caratteri (tre vicini);
  5. LinearSVC sulle parole (punteggi in probabilità con la softmax);
  6. LinearSVC sui caratteri (idem);
  7. regressione logistica sulle parole (C 20);
  8. regressione logistica sugli embedding di multilingual-e5-small (C 10);
  9. kNN su e5 (cinque vicini, peso exp(20·similarità));
 10. kNN su paraphrase-multilingual-MiniLM-L12-v2 (idem).

Nessun voto usa lo stemmer Snowball. Le librerie si importano **solo dentro le funzioni** (`piano_ripresa.py` resta stdlib e
il suo `--hook` lo importa a ogni commit); i modelli si leggono dalla cache locale di Hugging Face, alla revisione fissata,
senza mai scaricare niente a runtime. Se manca una libreria o un modello, `disponibile()` lo dice e `--colloca` ripiega sul
modo base. Il conformale delle misure usa MAPIE (`SplitConformalClassifier`, LAC), che a mano dà gli stessi insiemi.

Deterministico: semi fissi (0), un solo thread per torch e per le librerie numeriche, algoritmi deterministici, batch fisso.
Il banco da cui vengono le scelte e le cifre: plans/esperimenti/colloca-adozione-2026-12-10/MISURE-modo-completo.md.
"""
from __future__ import annotations

import importlib.util
import math
import os
import warnings
from pathlib import Path
from typing import Callable

# Modelli: (nome nella cache, revisione fissata, prefisso della richiesta, prefisso del documento).
MODELLI = {
    "e5": ("intfloat/multilingual-e5-small", "614241f622f53c4eeff9890bdc4f31cfecc418b3", "query: ", "passage: "),
    "mini": ("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", "e8f8c211226b894fcb81acc59f3b34ba3efd5f42", "", ""),
}
LIBRERIE = {"numpy": "numpy", "scikit-learn": "sklearn", "bm25s": "bm25s", "mapie": "mapie",
            "sentence-transformers": "sentence_transformers", "torch": "torch"}
K1, B = 1.5, 0.75
BATCH = 16
SEME = 0


def cartella_cache() -> Path:
    """Dove Hugging Face tiene i modelli (HF_HUB_CACHE, HF_HOME/hub o ~/.cache/huggingface/hub)."""
    if os.environ.get("HF_HUB_CACHE"):
        return Path(os.environ["HF_HUB_CACHE"])
    if os.environ.get("HF_HOME"):
        return Path(os.environ["HF_HOME"]) / "hub"
    return Path.home() / ".cache" / "huggingface" / "hub"


def percorso_modello(nome: str, cache: Path | None = None) -> Path | None:
    """La cartella dello snapshot alla revisione fissata, se c'è con i pesi; altrimenti None. Non scarica."""
    repo, rev = MODELLI[nome][0], MODELLI[nome][1]
    snap = (cache or cartella_cache()) / ("models--" + repo.replace("/", "--")) / "snapshots" / rev
    if snap.is_dir() and (snap / "config.json").exists() and (any(snap.glob("*.safetensors")) or any(snap.glob("pytorch_model.bin"))):
        return snap
    return None


def mancanti(cache: Path | None = None) -> list[str]:
    """Cosa manca al modo completo (librerie e modelli); vuoto se c'è tutto. Non importa le librerie: ne cerca il modulo."""
    m = [nome for nome, mod in LIBRERIE.items() if importlib.util.find_spec(mod) is None]
    m += [f"modello {MODELLI[k][0]}@{MODELLI[k][1][:8]}" for k in MODELLI if percorso_modello(k, cache) is None]
    return m


def disponibile(cache: Path | None = None) -> tuple[bool, str]:
    m = mancanti(cache)
    return (not m, "" if not m else "mancano: " + ", ".join(m))


def _deterministico() -> None:
    """Un solo thread e algoritmi deterministici (torch, BLAS, OpenMP); offline per Hugging Face."""
    for k in ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE"):
        os.environ.setdefault(k, "1")
    for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):  # prima che numpy e torch partano
        os.environ.setdefault(k, "1")
    os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
    os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
    import torch
    torch.manual_seed(SEME)
    torch.set_num_threads(1)
    try:
        torch.set_num_interop_threads(1)
    except RuntimeError:  # già avviati: non si può più cambiare, e non cambia l'esito
        pass
    torch.use_deterministic_algorithms(True)


def _softmax(d):
    import numpy as np
    d = np.asarray(d, dtype=float)
    e = np.exp(d - d.max())
    return e / e.sum()


class Completo:
    """Il modello S10 su un corpus di (id, testo, ondata). `distribuzioni(richiesta, escludi)` dà i dieci voti con il
    corpus senza il documento `escludi` (la misura leave-one-out); gli embedding dei documenti si calcolano una volta."""

    NOMI = ("nb_parole", "nb_caratteri", "bm25_knn", "caratteri_knn", "svc_parole", "svc_caratteri", "lr_parole",
            "lr_e5", "e5_knn", "mini_knn")

    def __init__(self, ids: list[str], testi: list[str], etichette: list[str], parole: Callable[[str], list[str]],
                 cache: Path | None = None):
        import numpy as np
        _deterministico()
        self.ids, self.testi, self.et, self.parole = ids, testi, etichette, parole
        self.classi = sorted(set(etichette))
        self._cache = cache
        self._modelli: dict = {}
        self._q: dict = {}
        self._doc = {k: self._incorpora(k, [MODELLI[k][3] + t for t in testi]) for k in MODELLI}
        self._np = np

    # -- embedding ---------------------------------------------------------------------------------------------------
    def _modello(self, nome: str):
        if nome not in self._modelli:
            from sentence_transformers import SentenceTransformer
            snap = percorso_modello(nome, self._cache)
            if snap is None:
                raise FileNotFoundError(f"modello {nome} non in cache locale")
            m = SentenceTransformer(str(snap), device="cpu", local_files_only=True)
            m.eval()
            self._modelli[nome] = m
        return self._modelli[nome]

    def _incorpora(self, nome: str, testi: list[str]):
        return self._modello(nome).encode(testi, normalize_embeddings=True, batch_size=BATCH, show_progress_bar=False,
                                          convert_to_numpy=True)

    def precarica(self, richieste: list[str]) -> None:
        """Calcola in un colpo gli embedding delle richieste (la misura le conosce tutte prima)."""
        for k in MODELLI:
            nuove = sorted({r for r in richieste if (k, r) not in self._q})
            if nuove:
                for r, v in zip(nuove, self._incorpora(k, [MODELLI[k][2] + r for r in nuove])):
                    self._q[(k, r)] = v

    def _emb_richiesta(self, nome: str, richiesta: str):
        if (nome, richiesta) not in self._q:
            self.precarica([richiesta])
        return self._q[(nome, richiesta)]

    # -- i dieci voti ------------------------------------------------------------------------------------------------
    def distribuzioni(self, richiesta: str, escludi: int | None = None) -> dict:
        """{'voti': {nome: vettore sulle classi}, 'bm25': punteggi di ogni documento del corpus (con (k1+1), come il
        modo base), 'indici': indici dei documenti usati}."""
        import bm25s
        import numpy as np
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression
        from sklearn.naive_bayes import ComplementNB
        from sklearn.svm import LinearSVC
        from threadpoolctl import threadpool_limits  # arriva con scikit-learn

        K = len(self.classi)
        pos = {c: i for i, c in enumerate(self.classi)}
        idx = [i for i in range(len(self.testi)) if i != escludi]
        docs = [self.testi[i] for i in idx]
        lab = [self.et[i] for i in idx]
        ids = [self.ids[i] for i in idx]
        uniche = len(set(lab)) < 2

        def vettore(classi, p):
            v = np.zeros(K)
            for c, x in zip(classi, p):
                v[pos[c]] = x
            return v

        def prob(clf, Xq):
            if hasattr(clf, "predict_proba"):
                return vettore(clf.classes_, clf.predict_proba(Xq)[0])
            d = np.asarray(clf.decision_function(Xq))
            d = d[0] if d.ndim == 2 else np.array([-d[0], d[0]])  # due sole classi: un punteggio solo
            return vettore(clf.classes_, _softmax(d))

        def unica():
            v = np.zeros(K)
            v[pos[lab[0]]] = 1.0
            return v

        def knn(sc, k, peso=lambda s: s):
            ordine = sorted(range(len(sc)), key=lambda t: (-sc[t], ids[t]))[:k]
            v = np.zeros(K)
            for t in ordine:
                if sc[t] > 0:
                    v[pos[lab[t]]] += peso(sc[t])
            z = v.sum()
            return v / z if z else v

        with warnings.catch_warnings(), threadpool_limits(limits=1):  # BLAS e OpenMP di numpy, scipy, scikit-learn
            warnings.simplefilter("ignore")
            parole_w = TfidfVectorizer(analyzer=self.parole, sublinear_tf=True)
            Xw = parole_w.fit_transform(docs)
            Xqw = parole_w.transform([richiesta])
            car = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
            Xc = car.fit_transform(docs)
            Xqc = car.transform([richiesta])
            E = {k: self._doc[k][idx] for k in MODELLI}
            qe = {k: self._emb_richiesta(k, richiesta) for k in MODELLI}
            voti: dict[str, object] = {}
            if uniche:
                for nome in ("nb_parole", "nb_caratteri", "svc_parole", "svc_caratteri", "lr_parole", "lr_e5"):
                    voti[nome] = unica()
            else:
                voti["nb_parole"] = prob(ComplementNB(alpha=1.0).fit(Xw, lab), Xqw)
                voti["nb_caratteri"] = prob(ComplementNB(alpha=0.3).fit(Xc, lab), Xqc)
                voti["svc_parole"] = prob(LinearSVC(C=1.0, random_state=SEME).fit(Xw, lab), Xqw)
                voti["svc_caratteri"] = prob(LinearSVC(C=1.0, random_state=SEME).fit(Xc, lab), Xqc)
                voti["lr_parole"] = prob(LogisticRegression(C=20, max_iter=300, random_state=SEME).fit(Xw, lab), Xqw)
                voti["lr_e5"] = prob(LogisticRegression(C=10, max_iter=300, random_state=SEME).fit(E["e5"], lab),
                                     qe["e5"].reshape(1, -1))
            # BM25 con bm25s (lucene = la stessa formula del modo base, senza il fattore k1+1: lo si rimette)
            bm = np.zeros(len(docs))
            q = list(dict.fromkeys(self.parole(richiesta)))
            if q and docs:
                r = bm25s.BM25(k1=K1, b=B, method="lucene", dtype="float64")
                r.index([self.parole(d) for d in docs], show_progress=False)
                bm = np.asarray(r.get_scores(q), dtype=float) * (K1 + 1)
            voti["bm25_knn"] = knn(bm, 3)
            voti["caratteri_knn"] = knn(list((Xc @ Xqc.T).toarray().ravel()), 3)
            for nome, k in (("e5_knn", "e5"), ("mini_knn", "mini")):
                voti[nome] = knn([float(x) for x in E[k] @ qe[k]], 5, lambda s: math.exp(20 * s))
        return {"voti": voti, "bm25": [float(x) for x in bm], "indici": idx}

    def punteggi(self, richiesta: str, escludi: int | None = None) -> tuple[dict[str, float], dict]:
        """Media a pesi uguali dei dieci voti: {ondata: punteggio}, e il dettaglio di `distribuzioni`."""
        d = self.distribuzioni(richiesta, escludi)
        media = sum(d["voti"][n] for n in self.NOMI) / len(self.NOMI)
        return {c: float(media[i]) for i, c in enumerate(self.classi) if media[i] > 0}, d


# -- conformale con MAPIE --------------------------------------------------------------------------------------------
def insiemi_mapie(S_cal, y_cal, S_test, alpha: float):
    """Insiemi di previsione LAC (split conformal, stimatore `prefit`) con MAPIE. `S_*` sono matrici di punteggi (righe =
    richieste, colonne = ondate), `y_cal` gli indici delle ondate vere. Dà la matrice booleana degli insiemi."""
    import numpy as np
    from mapie.classification import SplitConformalClassifier
    from sklearn.base import BaseEstimator, ClassifierMixin

    class _Passante(ClassifierMixin, BaseEstimator):
        """Stimatore già addestrato: le sue «probabilità» sono i punteggi stessi, già calcolati dal leave-one-out."""

        def __init__(self, n=1):
            self.n = n

        def fit(self, X, y):
            self.classes_ = np.arange(self.n)
            return self

        def predict_proba(self, X):
            return np.asarray(X, dtype=float)

        def predict(self, X):
            return np.asarray(X).argmax(axis=1)

        def __sklearn_is_fitted__(self):
            return True

    S_cal, S_test = np.asarray(S_cal, dtype=float), np.asarray(S_test, dtype=float)
    stim = _Passante(S_cal.shape[1]).fit(S_cal, None)
    m = SplitConformalClassifier(estimator=stim, confidence_level=1 - alpha, conformity_score="lac", prefit=True)
    m.conformalize(S_cal, np.asarray(y_cal))
    _, ps = m.predict_set(S_test)
    return ps[:, :, 0].astype(bool)


def main(argv: "list[str] | None" = None) -> int:
    import argparse

    ap = argparse.ArgumentParser(
        description="Dice se il modo completo di `piano_ripresa.py --colloca` può girare qui "
                    "(librerie e modelli in cache). Esce 0 se disponibile, 2 se manca qualcosa.")
    ap.parse_args(argv)
    ok, motivo = disponibile()
    print("colloca_ml: modo completo " + ("disponibile" if ok else f"non disponibile ({motivo})"))
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
