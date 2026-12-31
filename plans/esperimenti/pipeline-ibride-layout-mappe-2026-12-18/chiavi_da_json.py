"""Chiavi d'area lette dal contratto JSON (R-288, ADR-0186): niente più elenco scritto a mano nello script degli strati.
Una chiave per gruppo di simboli uguali (muri 🏰 esclusi), numerate nell'ordine di lettura (riga 01 in alto, poi colonna); il marcatore sta sulla
prima casella del gruppo, il testo dice che cos'è (simboli_locali del contratto, altrimenti la legenda universale `it`) e dove sta.
Uso (come modulo): chiavi(contratto) -> [(numero, col_iniziale, col_finale, riga, testo)]; da riga di comando stampa l'elenco."""
import sys, json
sys.path.insert(0, "scripts")
import render_map_svg as R
LET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
def _celle(e):
    if "rect" in e:
        x, y, w, h = e["rect"]; return [(x + i, y + j) for i in range(w) for j in range(h)]
    return [tuple(e["at"])]
def _pos(c): return "%s%02d" % (LET[c[0]], c[1] + 1)
def chiavi(d):
    loc = d.get("simboli_locali", {}); gruppi = {}
    for e in list(d.get("structures", [])) + list(d.get("units", [])):
        t = e.get("type") or e.get("token")
        if t == "🏰": continue
        gruppi.setdefault(t, []).extend(_celle(e))
    out = []
    for t, cel in sorted(gruppi.items(), key=lambda kv: min((c[1], c[0]) for c in kv[1])):
        cel = sorted(set(cel), key=lambda c: (c[1], c[0]))
        nome = loc.get(t) or (R.SYMBOLS.get(t) or {}).get("it") or t
        dove = ", ".join(_pos(c) for c in cel[:4]) + (" e altre %d" % (len(cel) - 4) if len(cel) > 4 else "")
        c0, r0 = cel[0]
        out.append((0, LET[c0], LET[c0], r0 + 1, "%s %s" % (nome.split(" (")[0].split(" = ")[0], dove)))
    return [(i + 1, a, b, r, t) for i, (_, a, b, r, t) in enumerate(out)]
if __name__ == "__main__":
    for k in chiavi(json.load(open(sys.argv[1], encoding="utf-8"))): print(k)
