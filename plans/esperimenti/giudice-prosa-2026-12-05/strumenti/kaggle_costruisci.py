"""Produce lo script del kernel Kaggle (GPU) dal modello sorgente kaggle_giudice_src.py.

Incorpora nello script il set (ricostruito da costruisci_set.py) e giudice.py, compressi in zlib+base64,
e fissa modello e configurazioni al posto dei segnaposti @@SET@@ @@GIUDICE@@ @@MODELLO@@ @@CFG@@.

Uso:
  python3 kaggle_costruisci.py --modello Qwen/Qwen3-14B --cfg diretto,rubrica,fewshot,cot --out rs-r168-giudice.py
Poi, accanto allo script, kernel-metadata.json (con id e code_file coerenti) e:
  kaggle kernels push -p CARTELLA
"""
import argparse
import base64
import sys
import zlib
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import costruisci_set  # noqa: E402

CFG_VALIDE = {"diretto", "rubrica", "fewshot", "cot", "cot5"}
SEGNAPOSTI = ("@@SET@@", "@@GIUDICE@@", "@@MODELLO@@", "@@CFG@@")


def comprimi(testo):
    return base64.b64encode(zlib.compress(testo.encode(), 9)).decode()


def costruisci(modello, cfg):
    sorgente = (QUI / "kaggle_giudice_src.py").read_text()
    sost = {"@@SET@@": comprimi(costruisci_set.serializza(costruisci_set.costruisci())),
            "@@GIUDICE@@": comprimi((QUI / "giudice.py").read_text()),
            "@@MODELLO@@": modello, "@@CFG@@": ",".join(cfg)}
    for k, v in sost.items():
        if k not in sorgente:
            raise SystemExit(f"segnaposto {k} assente nel sorgente")
        sorgente = sorgente.replace(k, v)
    resti = [s for s in SEGNAPOSTI if s in sorgente]
    if resti:
        raise SystemExit(f"segnaposti rimasti: {resti}")
    return sorgente


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--modello", required=True, help="id Hugging Face, es. Qwen/Qwen3-14B")
    ap.add_argument("--cfg", required=True, help="configurazioni separate da virgola")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    cfg = [c for c in a.cfg.split(",") if c]
    ignote = [c for c in cfg if c not in CFG_VALIDE]
    if ignote:
        raise SystemExit(f"configurazioni ignote: {ignote}; valide: {sorted(CFG_VALIDE)}")
    Path(a.out).write_text(costruisci(a.modello, cfg))
    print("scritto", a.out)
