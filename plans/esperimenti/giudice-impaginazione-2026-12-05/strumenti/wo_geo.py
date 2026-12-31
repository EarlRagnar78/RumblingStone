#!/usr/bin/env python3
"""R-169: vedove/orfane v2, solo geometria (PyMuPDF), per coppie di colonne consecutive.
Riusa analyse() di vedove_orfane.py. Uso: wo_geo.py file.pdf out.json"""
import sys, json, re, warnings
warnings.filterwarnings("ignore")
import pymupdf
from vedove_orfane import analyse, SHORT, INDENT, GAP

MARK = re.compile(r"^\s*(?:[•▪◦‣▸►–—\-]\s|\d{1,2}[.)]\s|[A-Za-z][.)]\s)")
TERM = ".?!:;»”)"
def is_end(e, col): return e["x1"] < col["R"] - SHORT
def marker(e): return bool(MARK.match(e["text"])) or e["text"].lstrip().startswith("•")
def flow_next(i, cols):
    a = cols[i]
    for j in range(i+1, min(i+3, len(cols))):
        b = cols[j]
        if (a["page"] == b["page"] and a["col"] == "L" and b["col"] == "R") or \
           (b["page"] == a["page"]+1 and a["col"] == "R" and b["col"] == "L"):
            return j
    return None

def run(path, tabrects=None):
    d, cols, skipped, st = analyse(path, tabrects)
    res = dict(orfane=[], vedove=[], ambigue=[])
    n_pairs = n_cont = 0
    for i, A in enumerate(cols):
        j = flow_next(i, cols)
        if j is None: continue
        B = cols[j]
        if not A["items"] or not B["items"]: continue
        # tabelle a tutta larghezza in testa alla pagina: non stanno fra la colonna A e la B
        def top_tab(c): return bool(c["items"]) and c["items"][0].get("tab", False)
        sib = cols[j-1] if cols[j]["col"] == "R" else cols[j+1] if j+1 < len(cols) and cols[j+1]["page"] == cols[j]["page"] else None
        bitems = list(B["items"])
        if top_tab(B) and sib is not None and top_tab(sib):
            while bitems and bitems[0].get("tab", False): bitems.pop(0)
        if not bitems: continue
        la, fb = A["items"][-1], bitems[0]
        if la["kind"] != "body" or fb["kind"] != "body": continue
        n_pairs += 1
        prev = A["items"][-2] if len(A["items"]) > 1 else None
        start_a = marker(la) or (la["x0"] - A["L"] > INDENT) or prev is None or prev["kind"] != "body" or is_end(prev, A) \
                  or (la["y0"] - prev["y0"]) > GAP*13
        end_a = is_end(la, A)
        ta = la["text"].rstrip().rstrip("\xad")
        b_ind = fb["x0"] - B["L"] > INDENT
        b_up = fb["text"].lstrip()[:1].isupper() or marker(fb) or fb["text"].lstrip()[:1] in "«“\"'(¿¡"
        hyph = la["text"].rstrip().endswith(("\xad", "-"))
        cont_certain = (not end_a) and (not b_ind) and not marker(fb) and (hyph or not b_up or ta[-1:] not in TERM)
        ambig = (not end_a) and (not b_ind) and not marker(fb) and not cont_certain
        info = lambda e, c: dict(pagina=c["page"], col=c["col"], y=round(e["y0"]), txt=e["text"][:70])
        if ambig:
            res["ambigue"].append(dict(A=info(la, A), B=info(fb, B), A_start=start_a, B_end=is_end(fb, B)))
        if not cont_certain: continue
        n_cont += 1
        nb2 = bitems[1] if len(bitems) > 1 else None
        endb = is_end(fb, B) or (nb2 is not None and nb2["kind"] == "body" and ((nb2["x0"] - B["L"] > INDENT) or marker(nb2)) and (nb2["y0"] - fb["y0"]) < GAP*13)
        if start_a:
            res["orfane"].append(dict(**info(la, A), prossima=info(fb, B), anche_vedova=endb))
        if endb:
            res["vedove"].append(dict(**info(fb, B), precedente=info(la, A), larg=round((fb["x1"]-fb["x0"])/(B["R"]-B["L"]), 2),
                                      anche_orfana=start_a))
    return dict(file=path.split("/")[-1], pagine=len(d), pagine_saltate=skipped,
                coppie_corpo_corpo=n_pairs, continuazioni_certe=n_cont, **res)

if __name__ == "__main__":
    r = run(sys.argv[1], json.load(open(sys.argv[3])) if len(sys.argv) > 3 else None); json.dump(r, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
    print({k: (v if not isinstance(v, list) else len(v)) for k, v in r.items()})
