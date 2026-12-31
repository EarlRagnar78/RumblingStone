"""Genera risultati/RISULTATI.md: una riga per configurazione e sottoinsieme, con misura.py.

Legge risultati/<cfg>.jsonl (Qwen3-4B Q4_K_M su CPU) e, se esiste, ogni sottocartella di risultati/
(es. risultati/qwen3-14b/<cfg>.jsonl, da Kaggle). Il set si ricostruisce da costruisci_set.py in una cartella
temporanea: nel repo non c'è set.json.

Uso: python3 tabella.py   (serve scikit-learn)
"""
import json
import sys
import tempfile
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import costruisci_set  # noqa: E402
import misura  # noqa: E402

RIS = QUI.parent / "risultati"
ORDINE_CFG = ["diretto", "rubrica", "cot", "cot5", "assoluto", "fewshot"]
BASE = "plans/esperimenti/qualita-misurabile-2026-10-22/pipeline/MODELLO.txt"
MODELLO_4B = "Qwen3-4B-Instruct-2507 Q4_K_M, CPU (llama-cpp-python)"


def gruppi():
    """[(etichetta, cartella)]: il 4B in risultati/, ogni sottocartella come modello a sé."""
    out = [(MODELLO_4B, RIS)]
    for d in sorted(p for p in RIS.iterdir() if p.is_dir()):
        out.append((f"{d.name} (Kaggle, transformers + bitsandbytes nf4)", d))
    return out


def righe(set_path, cartella):
    res = []
    trovati = {p.stem: p for p in cartella.glob("*.jsonl")}
    for cfg in sorted(trovati, key=lambda c: ORDINE_CFG.index(c) if c in ORDINE_CFG else 99):
        for solo, nome in (("qualita", "qualità"), ("ritmo", "ritmo")):
            m = misura.misura(str(trovati[cfg]), setp=str(set_path), solo=solo)
            if m["n"]:
                res.append((cfg, nome, m))
    return res


def f(x, d=3):
    return "-" if x is None else f"{x:.{d}f}".replace(".", ",")


def tabella(set_path):
    t = ["# Risultati del giudice di prosa (R-168)", "",
         "Generato da `strumenti/tabella.py`: non si modifica a mano.", "",
         "Come si legge:", "",
         "- Accordo: quota di coppie in cui il giudice sceglie il testo scelto dal DM, con la media dei due ordini di "
         "presentazione. Con un pareggio esatto (`pari`) la coppia vale mezzo punto nell'«accordo atteso» e una moneta "
         "(seme fisso) nell'«accordo».",
         "- Wilson: intervallo al 95% sull'accordo.",
         "- `accordo_un_ordine` non è riportato: nel sottoinsieme qualità x è il testo scelto dal DM ed è sempre in "
         "posizione A nell'ordine xy, quindi quel numero misura soltanto la preferenza per A.",
         "- Coerenza: quota di coppie in cui i due ordini danno lo stesso vincitore. Sceglie A: quota di verdetti per "
         "la posizione A (0,5 = nessun bias di posizione). L'assoluto giudica ogni testo da solo: la coerenza 1,000 è "
         "per costruzione, non un merito.",
         "- Pari: coppie in cui la media dei due ordini è esattamente 0,5 (verdetti secchi discordi, tipico del cot).",
         "- Il cot è parziale: solo il sottoinsieme qualità, e solo le coppie con entrambi gli ordini.",
         f"- Linea di base da battere (qualità): modello a tratti spaCy, 39/59 = 0,661 [0,534; 0,769]; fonte `{BASE}`.",
         ""]
    intest = ("| Configurazione | Sottoinsieme | n | Accordo | Wilson 95% | Pari | Accordo atteso | Kappa | "
              "Coerenza ordini | Sceglie A |\n|---|---|---|---|---|---|---|---|---|---|")
    for etichetta, cart in gruppi():
        r = righe(set_path, cart)
        if not r:
            continue
        t += [f"## {etichetta}", "", intest]
        for cfg, nome, m in r:
            lo, hi = m["wilson95"]
            t.append(f"| {cfg} | {nome} | {m['n']} | {f(m['accordo'])} | [{f(lo)}; {f(hi)}] | {m['pari']} | "
                     f"{f(m['accordo_atteso'])} | {f(m['kappa'])} | {f(m['coerenza_ordini'])} | {f(m['sceglie_A'])} |")
        t.append("")
    return "\n".join(t)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        sp = Path(d) / "set.json"
        sp.write_text(costruisci_set.serializza(costruisci_set.costruisci()))
        testo = tabella(sp)
    (RIS / "RISULTATI.md").write_text(testo)
    print(testo)
