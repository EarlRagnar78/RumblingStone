#!/usr/bin/env python3
"""
sovrapposizione_372_1372.py — le mappe di Hammerfist del 372 e del 1372 si sovrappongono? (R-266)

`qualita_mappe.py` e `collaudo_mappe.py` misurano ogni mappa da sola. Qui si
misura la coerenza fra il cortile del 372 (ARC-07, MAPPA M7-B) e il cortile
del 1372 (ARC-08: MAPPA 2A e MAPPA H3-1), che il DM vuole lo stesso posto
visto a mille anni di distanza. Tre domande, tutte deterministiche:

  1. Gli oggetti del cortile del 372 (fucina, incudine, pozzo, campane, gru,
     postierla, torre est, statua) ci sono ancora nel 1372?
  2. L'asse porta-statua cade entro la tolleranza?
  3. La torre nord e l'atrio stanno, rispetto alla statua, dove stavano?

Le ancore e le tolleranze stanno nel file dati ``plans/sovrapposizione-372-1372.json``
(``schema_version``): il 372 si legge dalle celle e dai simboli della griglia
(un'ancora il cui simbolo non c'e' piu' e' un rilievo, non una misura falsa), il
1372 dalle direttive ``@zone`` e ``@mark`` del master e dai contratti JSON, con
il parser di ``render_map_svg.py``. Una colonna e' 1,5 m; le distanze si
contano dal bordo ovest delle due ancore (le larghezze sono una metrica a parte).

Un oggetto assente, o uno scarto, si puo' **dichiarare** nel file dati con il
motivo e il riferimento alla decisione di Jfs: lo script lo conta come
dichiarato e non come mancante. Una dichiarazione senza decisione non vale.

Limite: la presenza e' una parola trovata, non una frase capita. Una zona, un
richiamo o un'etichetta che nega («le campane non ci sono piu'») conta come
presenza: capire la negazione non e' deterministico. Le «notes» dei contratti
non contano, perche' non hanno un posto nel cortile.

Uso:
    python3 scripts/sovrapposizione_372_1372.py                # riepilogo e rilievi
    python3 scripts/sovrapposizione_372_1372.py --json OUT.json
    python3 scripts/sovrapposizione_372_1372.py --strict       # esce 1 se resta un rilievo

Exit: 0 rapporto prodotto (anche con rilievi) · 1 rilievi non dichiarati con
--strict · 2 errore d'uso o dati illeggibili. Sola libreria standard, sola lettura.
Canale testing (ADR-0099): passo non bloccante in CI.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parent
REPO = RADICE.parent
sys.path.insert(0, str(RADICE))
import render_map_svg as R  # noqa: E402

SCHEMA = "1.0"
DATI = REPO / "plans" / "sovrapposizione-372-1372.json"
MOTIVO_MINIMO = 15  # come le deroghe di collaudo_mappe
METRICHE = ("dx", "larghezza")
CHIAVI = ("schema_version", "scala_m", "mappa372", "mappe1372", "ancore372",
          "ancore1372", "oggetti", "scarti")


class ErroreDati(Exception):
    """Il file dati, o un master che cita, non si legge: exit 2."""


# --- i dati --------------------------------------------------------------------

def carica_dati(percorso: Path) -> dict:
    try:
        dati = json.loads(Path(percorso).read_text(encoding="utf-8"))
    except OSError as e:
        raise ErroreDati(f"file dati illeggibile: {percorso} ({e.strerror})") from e
    except json.JSONDecodeError as e:
        raise ErroreDati(f"file dati non e' JSON: {percorso} ({e})") from e
    except UnicodeDecodeError as e:
        raise ErroreDati(f"file dati non e' UTF-8: {percorso} ({e.reason})") from e
    valida_dati(dati)
    return dati


def _esige(condizione, messaggio: str) -> None:
    if not condizione:
        raise ErroreDati(messaggio)


def _numero(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _testi(x) -> bool:
    return isinstance(x, list) and all(isinstance(t, str) for t in x)


def _oggetto_con(x, dove: str, *chiavi: str) -> None:
    """x e' un oggetto JSON e le chiavi date portano del testo."""
    _esige(isinstance(x, dict), f"{dove}: deve essere un oggetto JSON")
    for k in chiavi:
        _esige(isinstance(x.get(k), str), f"{dove}: «{k}» manca o non e' testo")


def _regex(rx: str, dove: str) -> None:
    try:
        re.compile(rx)
    except re.error as e:
        raise ErroreDati(f"{dove}: espressione regolare rotta «{rx}» ({e})") from e


def valida_dati(d: dict) -> None:
    if not isinstance(d, dict):
        raise ErroreDati("il file dati deve essere un oggetto JSON")
    if d.get("schema_version") != SCHEMA:
        raise ErroreDati(f"schema_version {d.get('schema_version')!r} sconosciuta (attesa {SCHEMA!r})")
    for k in CHIAVI:
        if k not in d:
            raise ErroreDati(f"manca la chiave «{k}» nel file dati")
    _esige(_numero(d["scala_m"]) and d["scala_m"] > 0, "scala_m deve essere un numero maggiore di zero")
    _oggetto_con(d["mappa372"], "mappa372", "file", "titolo")
    for k in ("ancore372", "ancore1372"):
        _esige(isinstance(d[k], dict), f"«{k}» deve essere un oggetto JSON")
    # Un elenco vuoto non misura niente: senza questo il rapporto sarebbe verde.
    for k in ("mappe1372", "oggetti", "scarti"):
        _esige(isinstance(d[k], list) and d[k], f"«{k}» deve essere un elenco non vuoto")
    for m in d["mappe1372"]:
        _oggetto_con(m, "mappe1372", "id", "file", "titolo")
        _esige(isinstance(m.get("contratto") or "", str), f"mappa «{m['id']}»: contratto non e' testo")
        righe = m["cortile"].get("righe") if isinstance(m.get("cortile"), dict) else None
        _esige(isinstance(righe, list) and len(righe) == 2 and all(type(r) is int for r in righe),
               f"mappa «{m['id']}»: cortile.righe deve essere [prima, ultima]")
    for nome, a in d["ancore372"].items():
        _oggetto_con(a, f"ancora372 «{nome}»")
        _esige(_testi(a.get("celle")) and a["celle"], f"ancora372 «{nome}»: celle mancanti o non testuali")
        _esige(_testi(a.get("simboli", [])), f"ancora372 «{nome}»: simboli deve essere un elenco di testi")
    for nome, a in d["ancore1372"].items():
        _oggetto_con(a, f"ancora1372 «{nome}»", "zona")
        _regex(a["zona"], f"ancora1372 «{nome}»")
    for ruolo, lista in (("oggetti", d["oggetti"]), ("scarti", d["scarti"])):
        visti: set = set()
        for voce in lista:
            _oggetto_con(voce, ruolo, "id", "nome")
            if voce.get("id") in visti:
                raise ErroreDati(f"{ruolo}: id doppio «{voce.get('id')}»")
            visti.add(voce.get("id"))
    for o in d["oggetti"]:
        _oggetto_con(o, f"oggetto «{o['id']}»", "ancora372")
        if o.get("ancora372") not in d["ancore372"]:
            raise ErroreDati(f"oggetto «{o.get('id')}»: ancora372 «{o.get('ancora372')}» non dichiarata")
        cerca = o.get("cerca1372")
        if not isinstance(cerca, dict) or not (cerca.get("testo") or cerca.get("simboli")):
            raise ErroreDati(f"oggetto «{o.get('id')}»: cerca1372 vuota (serve «testo» o «simboli»)")
        for k in ("testo", "simboli"):
            _esige(_testi(cerca.get(k, [])), f"oggetto «{o['id']}»: cerca1372.{k} deve essere un elenco di testi")
        for rx in cerca.get("testo", []):
            _regex(rx, f"oggetto «{o['id']}»")
        _esige(_testi(o.get("mappe") or []), f"oggetto «{o['id']}»: mappe deve essere un elenco di testi")
    for s in d["scarti"]:
        for k, fonte in (("da372", "ancore372"), ("su372", "ancore372"),
                         ("da1372", "ancore1372"), ("su1372", "ancore1372")):
            _oggetto_con(s, f"scarto «{s['id']}»", k)
            if s.get(k) not in d[fonte]:
                raise ErroreDati(f"scarto «{s.get('id')}»: {k} «{s.get(k)}» non e' in {fonte}")
        metriche = s.get("metriche")
        _esige(isinstance(metriche, list) and metriche, f"scarto «{s['id']}»: nessuna metrica")
        for m in metriche:
            _oggetto_con(m, f"scarto «{s['id']}», metriche")
            if m.get("tipo") not in METRICHE:
                raise ErroreDati(f"scarto «{s.get('id')}»: metrica «{m.get('tipo')}» sconosciuta")
            tol = m.get("tolleranza_colonne")
            if not _numero(tol) or tol < 0:
                raise ErroreDati(f"scarto «{s.get('id')}»: tolleranza_colonne non valida")


def dichiarazione_valida(dic) -> bool:
    if not isinstance(dic, dict):
        return False
    motivo, decisione = dic.get("motivo"), dic.get("decisione")
    # Solo testo: `str(None)` e `str(False)` non sono vuoti.
    return (isinstance(motivo, str) and len(motivo.strip()) >= MOTIVO_MINIMO
            and isinstance(decisione, str) and bool(decisione.strip()))


# --- le mappe ------------------------------------------------------------------

def _norma(c: str) -> str:
    return c.replace("️", "")


def _intervallo(testo: str) -> tuple[int, int, int, int]:
    """'B02-C02' o 'I02' -> (col0, riga0, col1, riga1), righe come stampate."""
    estremi = [R.coord_to_cell(t) for t in testo.split("-")]
    if not 1 <= len(estremi) <= 2 or None in estremi:
        raise ErroreDati(f"cella o intervallo illeggibile: «{testo}»")
    a, b = estremi[0], estremi[-1]
    return min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])


def _carica_mappa(radice: Path, file: str, titolo: str) -> dict:
    p = radice / file
    try:
        testo = p.read_text(encoding="utf-8")
    except OSError as e:
        raise ErroreDati(f"master illeggibile: {file} ({e.strerror})") from e
    except UnicodeDecodeError as e:
        raise ErroreDati(f"master non e' UTF-8: {file} ({e.reason})") from e
    trovate = [m for m in R.extract_maps(testo) if titolo in (m.get("title") or "")]
    if not trovate:
        raise ErroreDati(f"nessuna mappa «{titolo}» in {file}")
    if len(trovate) > 1:
        raise ErroreDati(f"il titolo «{titolo}» e' ambiguo in {file} ({len(trovate)} mappe)")
    return trovate[0]


def _simbolo_in(g: dict, c0: int, r0: int, c1: int, r1: int, simboli: set) -> bool:
    for r in range(r0, r1 + 1):
        riga = g["rows"].get(r)
        if not riga:
            continue
        for c in range(c0, min(c1, len(riga) - 1) + 1):
            if _norma(riga[c]) in simboli:
                return True
    return False


# --- il 372 --------------------------------------------------------------------

def ancora_372(g: dict, nome: str, ancora: dict) -> dict:
    """Le celle dell'ancora e se almeno un simbolo atteso c'e' in ognuna."""
    intervalli = [_intervallo(c) for c in ancora["celle"]]
    simboli = {_norma(s) for s in ancora.get("simboli", [])}
    ok = all(_simbolo_in(g, *iv, simboli) for iv in intervalli) if simboli else True
    c0, r0, c1, r1 = intervalli[0]
    return {"ok": ok, "celle": ancora["celle"], "ovest": c0, "riga": r0,
            "larghezza": c1 - c0 + 1}


# --- il 1372 -------------------------------------------------------------------

def _bbox_contratto(voce: dict, scala: float):
    """(col0, riga0, col1, riga1) in righe stampate, o None se la voce non ha posto."""
    def da_rect(x, y, w, h):
        _esige(all(_numero(v) for v in (x, y, w, h)),
               f"contratto: coordinate non numeriche in «{voce.get('label') or voce.get('name')}»")
        return (int(math.floor(round(x / scala, 6))), int(math.floor(round(y / scala, 6))) + 1,
                max(int(math.ceil(round((x + w) / scala, 6))) - 1, int(math.floor(round(x / scala, 6)))),
                max(int(math.ceil(round((y + h) / scala, 6))), int(math.floor(round(y / scala, 6))) + 1))
    if isinstance(voce.get("rect"), list) and len(voce["rect"]) == 4:
        return da_rect(*voce["rect"])
    area = voce.get("area")
    if isinstance(area, dict) and isinstance(area.get("rect"), list) and len(area["rect"]) == 4:
        return da_rect(*area["rect"])
    if isinstance(voce.get("at"), list) and len(voce["at"]) == 2:
        return da_rect(voce["at"][0], voce["at"][1], 0, 0)
    punti = voce.get("path")
    if isinstance(punti, list) and punti and all(isinstance(p, list) and len(p) == 2 for p in punti):
        _esige(all(_numero(v) for p in punti for v in p),
               f"contratto: coordinate non numeriche in «{voce.get('label') or voce.get('name')}»")
        xs, ys = [p[0] for p in punti], [p[1] for p in punti]
        return da_rect(min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))
    return None


def elementi_1372(g: dict, contratto: dict | None, scala: float) -> list[dict]:
    """Tutto cio' che il 1372 dice con parole e posto: zone, richiami, voci del contratto."""
    ann = R.parse_annotations(g["annotations"])
    els = []
    for z in ann["zones"]:
        c0, c1 = sorted((z["a"][0], z["b"][0]))
        r0, r1 = sorted((z["a"][1], z["b"][1]))
        els.append({"testo": z["text"], "bbox": (c0, r0, c1, r1),
                    "origine": f"zona {R.col_label(c0)}{r0:02d}-{R.col_label(c1)}{r1:02d}"})
    for m in ann["marks"]:
        c, r = m["coord"]
        els.append({"testo": m["text"], "bbox": (c, r, c, r), "origine": f"richiamo {R.col_label(c)}{r:02d}"})
    if contratto:
        s = contratto.get("scale_m_per_square") or scala
        _esige(_numero(s) and s > 0, "contratto: scale_m_per_square deve essere un numero maggiore di zero")
        for chiave, lista in contratto.items():
            if not isinstance(lista, list):
                continue
            for voce in lista:
                if isinstance(voce, dict):
                    testo = voce.get("label") or voce.get("name")
                    if isinstance(testo, str):
                        els.append({"testo": testo, "bbox": _bbox_contratto(voce, s),
                                    "origine": f"contratto {chiave}"})
    return els


def _nel_cortile(bbox, righe: list[int]) -> bool:
    return bbox is None or not (bbox[3] < righe[0] or bbox[1] > righe[1])


def cerca_oggetto(g: dict, els: list[dict], cortile: list[int], cerca: dict) -> dict:
    """L'oggetto e' nel cortile del 1372? Prima le parole, poi i simboli."""
    for rx in cerca.get("testo", []):
        pat = re.compile(rx, re.IGNORECASE)
        for e in els:
            if _nel_cortile(e["bbox"], cortile) and pat.search(e["testo"]):
                return {"presente": True, "da": e["origine"]}
    simboli = {_norma(s) for s in cerca.get("simboli", [])}
    if simboli:
        larga = max((len(r) for r in g["rows"].values()), default=0)
        if _simbolo_in(g, 0, cortile[0], max(larga - 1, 0), cortile[1], simboli):
            return {"presente": True, "da": "simbolo in griglia"}
    return {"presente": False, "da": None}


def zona_1372(els: list[dict], ancora: dict):
    """Le zone che portano l'ancora: (lista di bbox)."""
    pat = re.compile(ancora["zona"], re.IGNORECASE)
    return [e["bbox"] for e in els if e["origine"].startswith("zona") and pat.search(e["testo"])]


# --- la misura -----------------------------------------------------------------

def _misure(a: tuple, b: tuple, scala: float) -> dict:
    """a rispetto a b, dal bordo ovest. a e b sono (col0, riga0, col1, riga1)."""
    dx = a[0] - b[0]
    return {"dx": dx, "distanza_m": round(abs(dx) * scala, 2), "larghezza": a[2] - a[0] + 1,
            "dx_centro": ((a[0] + a[2]) - (b[0] + b[2])) / 2}


def misura(dati: dict, radice: Path = REPO) -> dict:
    valida_dati(dati)
    radice = Path(radice)
    scala = float(dati["scala_m"])
    rilievi: list[dict] = []
    visti: set = set()

    def rileva(codice, id_, messaggio, mappa=None, dichiarato=False):
        chiave = (codice, id_, mappa)
        if chiave in visti:
            return
        visti.add(chiave)
        rilievi.append({"codice": codice, "id": id_, "mappa": mappa, "messaggio": messaggio,
                        "dichiarato": dichiarato})

    g372 = _carica_mappa(radice, dati["mappa372"]["file"], dati["mappa372"]["titolo"])
    mappe = []
    for cfg in dati["mappe1372"]:
        g = _carica_mappa(radice, cfg["file"], cfg["titolo"])
        contratto = None
        if cfg.get("contratto"):
            try:
                contratto = json.loads((radice / cfg["contratto"]).read_text(encoding="utf-8"))
            except OSError as e:
                raise ErroreDati(f"contratto illeggibile: {cfg['contratto']} ({e.strerror})") from e
            except json.JSONDecodeError as e:
                raise ErroreDati(f"contratto non e' JSON: {cfg['contratto']} ({e})") from e
            except UnicodeDecodeError as e:
                raise ErroreDati(f"contratto non e' UTF-8: {cfg['contratto']} ({e.reason})") from e
            _esige(isinstance(contratto, dict), f"contratto non e' un oggetto JSON: {cfg['contratto']}")
        mappe.append({"cfg": cfg, "g": g, "els": elementi_1372(g, contratto, scala)})

    ancore372: dict = {}

    def a372(nome: str) -> dict:
        if nome not in ancore372:
            ancore372[nome] = ancora_372(g372, nome, dati["ancore372"][nome])
            if not ancore372[nome]["ok"]:
                rileva("ancora/372", nome, f"l'ancora «{nome}» ({', '.join(dati['ancore372'][nome]['celle'])}) "
                       f"non porta piu' il suo simbolo nel 372: i dati o la mappa sono cambiati")
        return ancore372[nome]

    # 1. gli oggetti
    oggetti = []
    for o in dati["oggetti"]:
        a = a372(o["ancora372"])
        dich = o.get("assente_per_scelta")
        richieste = o.get("mappe") or [m["cfg"]["id"] for m in mappe]
        per_mappa = {}
        for m in mappe:
            if m["cfg"]["id"] in richieste:
                per_mappa[m["cfg"]["id"]] = cerca_oggetto(
                    m["g"], m["els"], m["cfg"]["cortile"]["righe"], o["cerca1372"])
        tutte = bool(per_mappa) and all(v["presente"] for v in per_mappa.values())
        valida = dichiarazione_valida(dich)
        if dich is not None and not valida:
            rileva("dichiarazione/non-valida", o["id"],
                   f"«{o['nome']}»: l'assenza dichiarata vuole un motivo di almeno {MOTIVO_MINIMO} "
                   "caratteri e il riferimento alla decisione")
        if tutte:
            stato = "presente"
            if valida:
                rileva("dichiarazione/incoerente", o["id"],
                       f"«{o['nome']}» e' dichiarato assente ma e' nel cortile del 1372: la dichiarazione va tolta")
        elif valida:
            stato = "dichiarato"
        else:
            stato = "mancante"
        if not tutte:
            dove = ", ".join(i for i, v in per_mappa.items() if not v["presente"])
            rileva("oggetto/mancante", o["id"],
                   f"«{o['nome']}» ({a['celle'][0] if a['celle'] else ''} nel 372) non c'e' nel cortile del 1372 ({dove})",
                   dichiarato=valida)
        oggetti.append({"id": o["id"], "nome": o["nome"], "celle372": a["celle"], "ancora372_ok": a["ok"],
                        "stato": stato, "mappe": per_mappa,
                        "dichiarato": dich if valida else None})

    # 2-3. gli scarti
    scarti = []
    for s in dati["scarti"]:
        da, su = a372(s["da372"]), a372(s["su372"])
        m372 = _misure((da["ovest"], da["riga"], da["ovest"] + da["larghezza"] - 1, da["riga"]),
                       (su["ovest"], su["riga"], su["ovest"] + su["larghezza"] - 1, su["riga"]), scala)
        m372["larghezza"] = da["larghezza"]
        per_mappa = {}
        for m in mappe:
            mid = m["cfg"]["id"]
            trovate = {}
            for ruolo, nome in (("da", s["da1372"]), ("su", s["su1372"])):
                zone = zona_1372(m["els"], dati["ancore1372"][nome])
                if not zone:
                    rileva("ancora/1372", nome, f"{mid}: nessuna zona risponde all'ancora «{nome}» "
                           f"({dati['ancore1372'][nome]['zona']})", mappa=mid)
                    break
                if len(zone) > 1:
                    rileva("ancora/1372-ambigua", nome, f"{mid}: {len(zone)} zone rispondono all'ancora «{nome}»",
                           mappa=mid)
                trovate[ruolo] = zone[0]
            if len(trovate) < 2:
                continue
            mis = _misure(trovate["da"], trovate["su"], scala)
            fallite = []
            for met in s["metriche"]:
                if met["tipo"] == "dx":
                    delta = abs(mis["dx"] - m372["dx"])
                    mis["scarto_colonne"] = delta
                    mis["scarto_m"] = round(delta * scala, 2)
                else:
                    delta = abs(mis["larghezza"] - m372["larghezza"])
                    mis["scarto_larghezza"] = delta
                if delta > met["tolleranza_colonne"]:
                    fallite.append(met["tipo"])
            mis["fallite"] = fallite
            per_mappa[mid] = mis
        dich = s.get("dichiarato")
        valida = dichiarazione_valida(dich)
        if dich is not None and not valida:
            rileva("dichiarazione/non-valida", s["id"],
                   f"«{s['nome']}»: lo scarto dichiarato vuole un motivo di almeno {MOTIVO_MINIMO} "
                   "caratteri e il riferimento alla decisione")
        if not per_mappa:
            stato = "non-misurato"
        elif any(v["fallite"] for v in per_mappa.values()):
            stato = "dichiarato" if valida else "scarto"
            frasi = [_frase_scarto(s, m372, mid, v, scala) for mid, v in per_mappa.items() if v["fallite"]]
            rileva(f"{s['id']}/scarto", s["id"], " | ".join(frasi), dichiarato=valida)
        else:
            stato = "ok"
            if valida:
                rileva("dichiarazione/incoerente", s["id"],
                       f"«{s['nome']}» e' dichiarato in scarto ma rientra nella tolleranza: la dichiarazione va tolta")
        scarti.append({"id": s["id"], "nome": s["nome"], "stato": stato, "misura372": m372,
                       "tolleranze": {m["tipo"]: m["tolleranza_colonne"] for m in s["metriche"]},
                       "mappe": per_mappa, "dichiarato": dich if valida else None})

    return {"schema_version": SCHEMA, "baseline": dati.get("baseline"), "scala_m": scala,
            "oggetti": oggetti, "scarti": scarti, "rilievi": rilievi,
            "riepilogo": _riepilogo(oggetti, scarti, rilievi)}


def _frase_scarto(s: dict, m372: dict, mid: str, v: dict, scala: float) -> str:
    parti = []
    if "dx" in v["fallite"]:
        parti.append(f"{s['da372']} sta a {m372['dx']:+d} colonne da {s['su372']} nel 372 ({abs(m372['dx']) * scala:g} m) "
                     f"e a {v['dx']:+d} nel 1372 ({v['distanza_m']:g} m): scarto {v['scarto_colonne']} colonne ({v['scarto_m']:g} m)")
    if "larghezza" in v["fallite"]:
        parti.append(f"larghezza {m372['larghezza']} contro {v['larghezza']} quadretti")
    return f"«{s['nome']}» in {mid}: " + "; ".join(parti)


def _riepilogo(oggetti: list, scarti: list, rilievi: list) -> dict:
    conta = lambda lista, stato: sum(1 for x in lista if x["stato"] == stato)  # noqa: E731
    return {
        "oggetti": {"totale": len(oggetti), "presenti": conta(oggetti, "presente"),
                    "mancanti": conta(oggetti, "mancante"), "dichiarati": conta(oggetti, "dichiarato")},
        "scarti": {"totale": len(scarti), "scarti": conta(scarti, "scarto"), "dichiarati": conta(scarti, "dichiarato"),
                   "ok": conta(scarti, "ok"), "non_misurati": conta(scarti, "non-misurato")},
        "ancore_rotte": sum(1 for r in rilievi if r["codice"].startswith("ancora/")),
        "rilievi": len(rilievi),
        "da_dichiarare": sum(1 for r in rilievi if not r["dichiarato"]),
    }


def riga_riepilogo(rap: dict) -> str:
    r = rap["riepilogo"]
    o, s = r["oggetti"], r["scarti"]
    nomi = ", ".join(x["id"] for x in rap["scarti"] if x["stato"] == "scarto") or "-"
    return (f"sovrapposizione 372-1372: oggetti {o['presenti']}/{o['totale']} presenti "
            f"({o['mancanti']} mancanti, {o['dichiarati']} dichiarati) · "
            f"scarti {s['scarti']} su {s['totale']} ({nomi}; {s['dichiarati']} dichiarati) · "
            f"{r['ancore_rotte']} ancore rotte · {r['da_dichiarare']} rilievi da dichiarare")


# --- riga di comando -------------------------------------------------------------

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1],
                                 formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog="Exit: 0 rapporto · 1 rilievi non dichiarati con --strict · 2 errore d'uso")
    ap.add_argument("--dati", metavar="FILE", default=str(DATI), help="il file dati con ancore e tolleranze")
    ap.add_argument("--radice", metavar="DIR", default=str(REPO), help="la radice da cui si leggono i master")
    ap.add_argument("--json", metavar="OUT", help="scrive il rapporto in JSON")
    ap.add_argument("--strict", action="store_true", help="esce 1 se resta un rilievo non dichiarato")
    args = ap.parse_args(argv)

    try:
        rap = misura(carica_dati(Path(args.dati)), Path(args.radice))
    except ErroreDati as e:
        print(f"✗ {e}", file=sys.stderr)
        return 2

    print(riga_riepilogo(rap))
    for r in rap["rilievi"]:
        print(f"  {'(dichiarato) ' if r['dichiarato'] else ''}{r['codice']} · {r['messaggio']}")
    if args.json:
        try:
            Path(args.json).write_text(json.dumps(rap, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        except OSError as e:
            print(f"✗ rapporto JSON non scritto: {args.json} ({e.strerror})", file=sys.stderr)
            return 2
    if args.strict and rap["riepilogo"]["da_dichiarare"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
