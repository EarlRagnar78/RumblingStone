#!/usr/bin/env python3
"""
collaudo_mappe.py — la mappa si collauda come grafo prima che come immagine (ADR-0082).

Legge le griglie-emoji dei master con il parser del renderer e la legenda
funzionale (``scripts/legend.json``, ADR-0048), costruisce il grafo delle celle
percorribili con le regole di movimento dell'SRD (diagonale 5-10-5, niente
diagonale oltre l'angolo di un muro) e risponde alle domande che nessun altro
script fa: ci si arriva? la porta sta nel muro? la scala ha la sua gemella? ci
passa una creatura Grande? la versione per i giocatori mostra un segreto?

Due classi di rilievo (ADR-0082 §3, D3 di PIANO-COLLAUDO-E-GENERAZIONE-MAPPE):

  E · errore   un fatto che non dipende dal gusto. Conta nella «distanza dalla
               giocabilita'» ed entrera' in CI a tetto (lotto V4).
  A · avviso   un'opinione informata: soglie euristiche finche' non calibrate.
               Non blocca mai.

Direttive nella griglia (righe che iniziano con ``@``; il renderer le ignora):

  @tipo tattica|strategica|schema      una vista strategica o uno schema non
                                       riceve i controlli tattici
  @deroga <codice> ; <motivo>          sospende un codice su questa mappa; un
                                       motivo sotto i 15 caratteri vale assente
  @collega <A1> ; <file.md>[#N] <A1>   una tessera fra livelli e la sua gemella
                                       (N = numero della mappa nel file, da 1)
  @collega <A1> ; fuori mappa ; <motivo>  il livello collegato non ha una
                                       griglia; motivo di almeno 15 caratteri
  @taglia <A1> ; Grande|Enorme         la creatura in quella cella non e' Media
  @vista giocatori                     la versione per i giocatori (D9)
  @north <dir>                         il nord, obbligatorio nelle tattiche

Uso:
    python3 scripts/collaudo_mappe.py                 # tutto il corpus
    python3 scripts/collaudo_mappe.py FILE.md [...]   # solo questi master
    python3 scripts/collaudo_mappe.py --json OUT.json # rapporto per macchine
    python3 scripts/collaudo_mappe.py --strict FILE   # esce 1 se c'e' un E

Exit: 0 rapporto prodotto (anche con rilievi) · 1 rilievi E con --strict ·
2 errore d'uso. Solo libreria standard; nessuna scrittura nel repo.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, deque
from pathlib import Path

RADICE = Path(__file__).resolve().parent
REPO = RADICE.parent
sys.path.insert(0, str(RADICE))
import render_map_svg as R  # noqa: E402
from dmcore import chiusure, legenda  # noqa: E402

LEG = json.loads(legenda.DERIVATO.read_text(encoding="utf-8"))["symbols"]
F = {s: v.get("function", {}) for s, v in LEG.items()}
MODO = {s: v["render"]["mode"] for s, v in LEG.items()}

# Il corpus della campagna: niente derivati generati, archivi, fixture ed esempi.
ESCLUSI = ("/.git/", "/build/", "/node_modules/", "/.claude/", "/pregen-pcgen/",
           ".hb.md", "_ARCHIVIO", "_SNAPSHOT", "/scripts/", "/docs/")

# Pesi della distanza dalla giocabilita' (FI-2Pop, ADR-0082 §7). Euristici e
# dichiarati: dicono quale errore pesa di piu', non quanto vale una mappa.
PESI = {
    "simbolo/ignoto": 1,
    "legenda/funzione-opposta": 5,
    "nord/mancante": 1,
    "posa/nel-muro": 3,
    "posa/fra-livelli": 5,
    "posa/solo-master": 10,
    "posa/verso-illeggibile": 1,
    "tipo/illeggibile": 1,
    "raggiungibile/unita": 5,
    "raggiungibile/obiettivo": 5,
    "freccia/bloccata": 3,
}
CLASSE = {codice: "E" for codice in PESI}
CLASSE.update({
    "zone/separate": "A",
    "ingombro/grande": "A",
    "disegno/mancante": "A",
    "pedine/scala": "E",
    "posa/coperta": "A",
    "posa/sul-pavimento": "A",
    "posa/recinto": "A",
    "posa/asse-ambiguo": "A",
    "posa/verso-contro-muri": "A",
    "m1/copertura": "A",
    "percorso/solo-a-nuoto": "A",
    "percorso/solo-nel-pericolo": "A",
    "percorso/solo-nel-folto": "A",
    "percorso/solo-sul-ciglio": "A",
    "m2/vuoto": "A",
    "m4/esposizione": "A",
    "tipo/mancante": "A",
})
TATTICI = {"nord/mancante", "posa/nel-muro", "posa/recinto", "posa/sul-pavimento",
           "posa/asse-ambiguo", "posa/verso-contro-muri",
           "raggiungibile/unita", "raggiungibile/obiettivo", "zone/separate",
           "ingombro/grande", "m1/copertura", "m2/vuoto", "m4/esposizione"}
OBIETTIVI = {"⭐", "🎯", "💎", "🏺", "🧰"}
# Terreno che si attraversa ma che una creatura o un'armata non prende per strada
# (lotto A di R-331): nuoto, pericolo grave, folto (move_cost >= 4 della legenda),
# ciglio di un dirupo. Dati letti dalla legenda funzionale, nessun simbolo qui.
COSTO_FOLTO = 4
GRAVITA_GRAVI = ("major", "lethal")
INGOMBRO = {"grande": 2, "enorme": 3}
FUORI = "FUORI"
MOTIVO_MINIMO = 15


def _dipendenze():
    """numpy, tcod e scipy.ndimage: obbligatorie per il collaudo (ADR-0084),
    che gira in CI e nelle mani di chi disegna, non al tavolo. Importate qui
    perche' chi importa il modulo per il resto (i test, l'MCP) non le paghi."""
    import numpy
    import tcod
    import tcod.map  # noqa: F401
    from scipy import ndimage
    return numpy, tcod, ndimage


def n(c):
    return c.replace("️", "") if c else c


def a1(x: int, y: int, righe: list[int]) -> str:
    return f"{R.col_label(x)}{righe[y]:02d}"


def _cella(token: str, righe: list[int]):
    """'D16' -> (x, y) nell'indice della griglia letta, o None."""
    m = re.fullmatch(r"([A-Za-z]{1,2})(\d{1,3})", token.strip())
    if not m:
        return None
    x = R.col_index(m.group(1))
    num = int(m.group(2))
    if num not in righe:
        return None
    return x, righe.index(num)


def direttive(annotazioni: list[str]) -> dict:
    d = {"tipo": None, "ambiente": None, "tipo_grezzo": None, "deroghe": {}, "collega": [],
         "taglia": [], "giocatori": False, "north": False}
    for riga in annotazioni:
        s = riga.strip()
        tipo, _, resto = s[1:].partition(" ")
        tipo = tipo.lower()
        parti = [p.strip() for p in resto.split(";")]
        if tipo == "tipo":
            # `@tipo tattica caverna`: il tipo decide i controlli, l'ambiente il corredo
            parole = resto.strip().lower().split()
            d["tipo_grezzo"] = resto.strip() or None
            d["tipo"] = parole[0] if parole else None
            d["ambiente"] = parole[1] if len(parole) > 1 else None
        elif tipo == "deroga" and parti and parti[0]:
            d["deroghe"][parti[0]] = parti[1] if len(parti) > 1 else ""
        elif tipo == "collega" and len(parti) >= 2:
            # (cella, gemella, motivo): il motivo serve solo a «fuori mappa»
            d["collega"].append((parti[0], parti[1], parti[2] if len(parti) > 2 else ""))
        elif tipo == "taglia" and len(parti) >= 2:
            d["taglia"].append((parti[0], parti[1].lower()))
        elif tipo == "vista" and resto.strip().lower().startswith("giocator"):
            d["giocatori"] = True
        elif tipo == "north":
            d["north"] = True
    return d


# Un marcatore che comincia col nome di una struttura o di un oggetto: sul solo
# terreno resta un numero in un bollino, e la cosa al tavolo non si vede.
OGGETTO_RE = re.compile(
    r"^(?:(?:il|la|lo|i|gli|le|un|una) |l['’])?"
    r"(balist\w*|catapult\w*|trabucco|ariete|porta|portone|cancello|postierla|scala|scale|rampa|torre|ponte|"
    r"pozzo|fontana|statua|altare|campan\w*|fucina|incudine|gru|argano|colonn\w*|pilastro|trono|bracier\w*|"
    r"forziere|leva|barricata|palizzata|fossato|gabbi\w*|recinto|carro|tenda)\b", re.IGNORECASE)


class Griglia:
    def __init__(self, g: dict):
        self.g = g
        self.righe = sorted(g["rows"])
        self.celle = [[n(c) for c in g["rows"][k]] for k in self.righe]
        self.H = len(self.celle)
        self.W = max(len(r) for r in self.celle)
        self.locali = {n(k): v for k, v in g["local_legend"].items()}
        self._vestite = None
        self.spostabili: set = set()      # «@spostabile»: oggetti che il gioco sposta

    def at(self, x: int, y: int):
        if not (0 <= y < self.H and 0 <= x < len(self.celle[y])):
            return FUORI
        return self.celle[y][x]

    def muro(self, x: int, y: int) -> bool:
        """Muro per le regole, o disegnato come muro da `@veste`: il dato 🔳 di un
        camminamento vestito 🏰 e' un muro col passaggio in cima, e regge una porta."""
        if murario(self.at(x, y)):
            return True
        if self._vestite is None:
            self._vestite = R._vestita(self.g)["rows"]
        riga = self._vestite[self.righe[y]] if 0 <= y < self.H else []
        return 0 <= x < len(riga) and murario(n(riga[x]))

    def tutte(self):
        for y in range(self.H):
            for x in range(len(self.celle[y])):
                yield x, y, self.celle[y][x]


def nuoto(c) -> bool:
    return c not in (None, FUORI) and bool(F.get(c, {}).get("swim"))


def pericolo_grave(c) -> bool:
    if c in (None, FUORI):
        return False
    return ((F.get(c, {}).get("hazard") or {}).get("severity")) in GRAVITA_GRAVI


def folto(c) -> bool:
    return c not in (None, FUORI) and F.get(c, {}).get("move_cost", 1) >= COSTO_FOLTO


def dirupo(c) -> bool:
    """Un vuoto in cui si cade: blocca il passo e la legenda lo dice una caduta."""
    if c in (None, FUORI):
        return False
    f = F.get(c, {})
    return bool(f.get("blocks_movement")) and ((f.get("hazard") or {}).get("kind")) == "fall"


def porta(c) -> bool:
    return c not in (None, FUORI) and bool(F.get(c, {}).get("door"))


def blocca(c) -> bool:
    """Blocca il movimento. Le porte si considerano aperte."""
    return c not in (None, FUORI) and bool(F.get(c, {}).get("blocks_movement")) and not porta(c)


def murario(c) -> bool:
    """Un muro vero: blocca movimento e vista, e non e' un varco."""
    if c == FUORI:
        return True
    f = F.get(c, {})
    return bool(f.get("blocks_movement")) and bool(f.get("blocks_sight")) and not f.get("door")


def angolo(c) -> bool:
    """Ferma la diagonale (SRD): un muro si', una fossa o una creatura no."""
    return murario(c) and c != FUORI


class Collaudo:
    def __init__(self, file: Path, indice: int, g: dict, corpus: dict):
        self.file = file
        self.indice = indice
        self.G = Griglia(g)
        self.d = direttive(g["annotations"])
        self.corpus = corpus
        self.rilievi: list[dict] = []
        self.assi: Counter = Counter()
        # un tipo che non si legge non spegne i controlli: resta tattica
        self.tattica = self.d["tipo"] not in ("strategica", "schema")

    # --- grafo ---------------------------------------------------------------
    def percorribili(self) -> set:
        return {(x, y) for x, y, c in self.G.tutte() if not blocca(c)}

    def vicini(self, x, y, perc):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx == dy == 0 or (x + dx, y + dy) not in perc:
                    continue
                if dx and dy and (angolo(self.G.at(x + dx, y)) or angolo(self.G.at(x, y + dy))):
                    continue
                yield x + dx, y + dy

    def componenti(self, perc) -> dict:
        comp, k = {}, 0
        for c in sorted(perc):
            if c in comp:
                continue
            comp[c] = k
            coda = deque([c])
            while coda:
                a = coda.popleft()
                for b in self.vicini(*a, perc):
                    if b not in comp:
                        comp[b] = k
                        coda.append(b)
            k += 1
        return comp

    def _meno_celle(self, perc, partenze, conta) -> dict:
        """0-1 BFS: per ogni cella raggiunta, il minimo di celle con ``conta(p)``
        vero in cui bisogna entrare partendo da ``partenze``."""
        dist = {p: 0 for p in partenze}
        coda = deque(partenze)
        while coda:
            a = coda.popleft()
            for b in self.vicini(*a, perc):
                peso = int(conta(b))
                if b not in dist or dist[a] + peso < dist[b]:
                    dist[b] = dist[a] + peso
                    if peso:
                        coda.append(b)
                    else:
                        coda.appendleft(b)
        return dist

    # --- rilievi ---------------------------------------------------------------
    def rileva(self, codice: str, cella, messaggio: str, **dati):
        """``dati``: campi in piu' del rilievo nel JSON, per i codici che li hanno."""
        if codice in TATTICI and not self.tattica:
            return
        motivo = self.d["deroghe"].get(codice)
        derogato = motivo is not None and len(motivo) >= MOTIVO_MINIMO
        self.rilievi.append({
            "codice": codice, "classe": CLASSE[codice],
            "cella": a1(*cella, self.G.righe) if cella else None,
            "messaggio": messaggio,
            "deroga": motivo if derogato else None,
            **dati,
        })

    def esegui(self) -> "Collaudo":
        G = self.G
        perc = self.percorribili()
        comp = self.componenti(perc)

        # simboli e legenda
        ignoti = Counter()
        for x, y, c in G.tutte():
            if c not in F and c not in G.locali and MODO.get(c) != "unit":
                ignoti[c] += 1
                if ignoti[c] == 1:
                    self.rileva("simbolo/ignoto", (x, y),
                                f"«{c}» non e' nella legenda universale ne' in quella locale")
        for k, v in G.locali.items():
            if k not in F:
                continue
            f, low = F[k], v.lower()
            if (f.get("blocks_movement") and not f.get("door")
                    and re.search(r"paviment|terra|passagg|corridoio|sentiero|strada|impronta", low)) or \
               (not f.get("blocks_movement") and re.search(r"\bmur|parete|pilastr|colonn", low)):
                self.rileva("legenda/funzione-opposta", None,
                            f"la legenda locale dice «{k} = {v[:50]}», la universale "
                            f"«{LEG[k].get('label', '')}»: si cambia il simbolo, non la legenda")

        G.spostabili = self._spostabili()
        if R.stile_nuovo(self.G.g):      # i segni nuovi si collaudano sulle mappe che li hanno
            self._senza_disegno()
            self._coperture()
            self._frecce()
            self._pedine()

        if not self.d["tipo"]:
            self.rileva("tipo/mancante", None,
                        "la mappa non dichiara @tipo: si collauda come tattica. "
                        f"@tipo <{'|'.join(legenda.TIPI_MAPPA)}> [{'|'.join(legenda.AMBIENTI_MAPPA)}]")
        elif (self.d["tipo"] not in legenda.TIPI_MAPPA
              or (self.d["ambiente"] and self.d["ambiente"] not in legenda.AMBIENTI_MAPPA)):
            self.rileva("tipo/illeggibile", None,
                        f"@tipo {self.d['tipo_grezzo']}: il tipo e' uno di {', '.join(legenda.TIPI_MAPPA)}, "
                        f"l'ambiente uno di {', '.join(legenda.AMBIENTI_MAPPA)}")

        if not self.d["north"]:
            self.rileva("nord/mancante", None,
                        "la mappa tattica non dichiara @north: il nord e' implicito in alto")

        # posa · una fila di porte (🚪🚪🚪) e' un varco solo: si collauda una volta
        file_viste: set = set()
        for x, y, c in G.tutte():
            f = F.get(c, {})
            posa = f.get("posa")
            if posa == "nel_muro" and (x, y) not in file_viste:
                fila = self._fila(x, y)
                file_viste |= fila
                self._nel_muro(x, y, c, fila)
            elif posa == "fra_livelli":
                self._fra_livelli(x, y, c)
            elif posa == "sul_pavimento" and f.get("blocks_movement"):
                vic = {comp[p] for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if p in comp}
                if len(vic) > 1:
                    self.rileva("posa/sul-pavimento", (x, y),
                                f"«{c}» separa due zone percorribili: chiude l'unico varco")
            if f.get("solo_master") and self.d["giocatori"]:
                self.rileva("posa/solo-master", (x, y),
                            f"«{c}» compare nella versione per i giocatori (D9): va disegnata come muro")
        self._recinti(perc, comp)
        self._assi(self.G.g.get("annotations", []))

        # raggiungibilita'
        taglie = Counter(comp[c] for c in perc)
        grandi = [k for k, t in taglie.items() if t >= 4]
        if len(grandi) > 1:
            self.rileva("zone/separate", None,
                        f"{len(grandi)} zone percorribili non collegate (>= 4 celle ciascuna)")
        pg = [(x, y) for x, y, c in G.tutte() if c == "🔵"]
        base = {comp[p] for p in pg if p in comp} or ({max(taglie, key=taglie.get)} if taglie else set())
        isolate: dict = {}
        for x, y, c in G.tutte():
            if (x, y) not in comp or comp[(x, y)] in base:
                continue
            if (MODO.get(c) == "unit" and c != "🔵") or c in OBIETTIVI:
                tipo = "obiettivo" if c in OBIETTIVI else "unita"
                isolate.setdefault((tipo, comp[(x, y)]), []).append((x, y, c))
        for (tipo, _zona), celle in sorted(isolate.items(), key=lambda kv: kv[1][0][1:2] + kv[1][0][0:1]):
            x, y, c = celle[0]
            simboli = "".join(sorted({cc for _, _, cc in celle}))
            if tipo == "unita":
                self.rileva("raggiungibile/unita", (x, y),
                            f"{len(celle)} unita' ({simboli}) in una zona che i PG non raggiungono")
            else:
                self.rileva("raggiungibile/obiettivo", (x, y),
                            f"{len(celle)} obiettivi ({simboli}) che non si raggiungono dalla zona dei PG")
        self._percorsi_difficili(perc, comp, base, pg)
        self._taglie(perc, base, comp)

        # metriche dell'audit (solo mappe >= 12x12)
        if G.W >= 12 and G.H >= 12 and perc:
            m1, m2 = self._copertura_e_vuoto(perc)
            if m1 < 0.60:
                self.rileva("m1/copertura", None,
                            f"M1 = {m1:.2f}: solo il {m1:.0%} del percorribile ha una copertura entro "
                            "2 quadretti (soglia euristica 0,60, non calibrata)")
            if m2 > 0.20:
                self.rileva("m2/vuoto", None,
                            f"M2 = {m2:.2f}: il piu' grande spazio aperto senza coperture e' il "
                            f"{m2:.0%} del percorribile (soglia euristica 0,20, non calibrata)")
            m4 = self._esposizione(perc)
            if m4 is not None and m4 > 0.45:
                self.rileva("m4/esposizione", None,
                            f"M4 = {m4:.2f}: da una cella qualunque si vede in media il {m4:.0%} "
                            "del percorribile (soglia euristica 0,45, non calibrata)")
        return self

    def _senza_disegno(self):
        """Marcatori che nominano una cosa su una casella di solo terreno (il
        pozzo dal mark ha il suo disegno, R._pozzi)."""
        G = self.G
        ann = R.parse_annotations(G.g.get("annotations", []))
        pozzi = {posto for posto, _ in R._pozzi(G.g["rows"], G.righe, ann)}
        marcatori = [(m["coord"], m["text"]) for m in ann["marks"]] + \
            [(z["a"], z["text"]) for z in ann["zones"] if z["a"] == z["b"]]
        for (c, rn), testo in marcatori:
            if rn not in G.righe or not OGGETTO_RE.match(testo.strip()):
                continue
            y = G.righe.index(rn)
            simbolo = G.at(c, y)
            if (c, y) not in pozzi and (simbolo == FUORI or MODO.get(simbolo) == "fill"):
                self.rileva("disegno/mancante", (c, y),
                            f"«{testo[:50]}» sta su «{simbolo}», solo terreno: il marcatore non ha un disegno")

    def _spostabili(self) -> set:
        """«@spostabile c1-c2 ; motivo»: le caselle di un oggetto che il gioco
        sposta (la statua davanti alla porta segreta). Senza un motivo non vale."""
        celle = set()
        for riga in self.G.g["annotations"]:
            testa, _, resto = riga.strip().partition(" ")
            area, _, motivo = resto.partition(";")
            if testa.lower() != "@spostabile" or len(motivo.strip()) < MOTIVO_MINIMO:
                continue
            capi = [_cella(t, self.G.righe) for t in area.strip().split("-")]
            if all(capi):
                (x0, y0), (x1, y1) = capi[0], capi[-1]
                celle |= {(x, y) for x in range(min(x0, x1), max(x0, x1) + 1)
                          for y in range(min(y0, y1), max(y0, y1) + 1)}
        return celle

    def _pedine(self):
        """Con «@pedine N» il reparto di un «@mark» che comincia col numero ha
        ceil(numero / N) pedine attaccate fra loro (🔴 🟡 🔵)."""
        G = self.G
        ann = R.parse_annotations(G.g["annotations"])
        if not ann["pedine"]:
            return
        for m in ann["marks"]:
            quanti = re.match(r"(\d+) ", m["text"])
            if not quanti or m["coord"][1] not in G.righe:
                continue
            inizio = (m["coord"][0], G.righe.index(m["coord"][1]))
            tipo = G.at(*inizio)
            if tipo not in ("🔴", "🟡", "🔵"):
                continue
            viste, coda = {inizio}, [inizio]
            while coda:
                x, y = coda.pop()
                for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if q not in viste and 0 <= q[1] < len(G.righe) and q[0] >= 0 and G.at(*q) == tipo:
                        viste.add(q)
                        coda.append(q)
            attese = -(-int(quanti[1]) // ann["pedine"])
            if len(viste) != attese:
                self.rileva("pedine/scala", inizio,
                            f"«{m['text'][:40]}»: {len(viste)} pedine, con 1 a {ann['pedine']} sono {attese}")

    def _frecce(self):
        """Ogni «@path» passa per caselle dove si cammina (porte aperte, anche
        segrete), senza tagliare l'angolo di un muro, e le ultime due caselle non
        hanno un segnalino nominato: la punta si vede."""
        G = self.G
        ann = R.parse_annotations(G.g["annotations"])
        nominati = {m["coord"] for m in ann["marks"] if m.get("sigla") or m.get("capo")}
        # tende e dirupi stanno solo nelle direttive: la griglia sotto può essere libera
        coperte = {(c, rn): nome for chiave, nome in (("tende", "una tenda"), ("dirupi", "il dirupo"))
                   for z in ann[chiave]
                   for c in range(min(z["a"][0], z["b"][0]), max(z["a"][0], z["b"][0]) + 1)
                   for rn in range(min(z["a"][1], z["b"][1]), max(z["a"][1], z["b"][1]) + 1)}
        for path in ann["paths"]:
            if any(r not in G.righe for _, r in path["coords"]):
                continue
            celle = [path["coords"][0]]
            for a, b in zip(path["coords"], path["coords"][1:]):
                celle += R._linea_di_celle(a, b)[1:]
            xy = [(c, G.righe.index(r)) for c, r in celle]
            # la freccia che parte da un oggetto pieno lo sta spostando: non blocca se stesso
            mosso = self._blocco(*xy[0]) if blocca(G.at(*xy[0])) else set()
            mosso |= G.spostabili

            def guasto():
                for i, (x, y) in enumerate(xy):
                    if celle[i] in coperte:
                        return (x, y), f"attraversa {coperte[celle[i]]}"
                    if (x, y) not in mosso and blocca(G.at(x, y)):
                        return (x, y), f"attraversa «{G.at(x, y)}»"
                    if i:
                        px, py = xy[i - 1]
                        if px != x and py != y and any(angolo(G.at(*q)) and q not in mosso
                                                       for q in ((px, y), (x, py))):
                            return (x, y), "taglia l'angolo di un muro"
                for i in range(max(1, len(xy) - 2), len(xy)):
                    if celle[i] in nominati:
                        return xy[i], "ha un segnalino sull'arrivo"
                return None

            trovato = guasto()
            if trovato:
                self.rileva("freccia/bloccata", trovato[0], f"la freccia «{path['label']}» {trovato[1]}")

    def _blocco(self, x: int, y: int) -> set:
        """Le caselle contigue con lo stesso simbolo."""
        simbolo, viste, coda = self.G.at(x, y), {(x, y)}, deque([(x, y)])
        while coda:
            a, b = coda.popleft()
            for q in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if q not in viste and self.G.at(*q) == simbolo:
                    viste.add(q)
                    coda.append(q)
        return viste

    def _coperture(self):
        """Segnalini e riquadri sopra balista o chiocciola, e riquadri accavallati."""
        for cosa, (c, rn), altra, (c2, rn2) in R.coperture(self.G.g):
            y = self.G.righe.index(rn)
            self.rileva("posa/coperta", (c, y),
                        f"{cosa} e {altra} si coprono: l'altro è in {a1(c2, self.G.righe.index(rn2), self.G.righe)}")

    def _assi(self, annotazioni):
        """L'asse di ogni chiusura (ADR-0083): lo stesso dato che il renderer
        e l'export UVTT usano per disegnarla."""
        G = self.G

        def at(x, y):
            c = G.at(x, y)
            return None if c == FUORI else c
        dichiarati = chiusure.versi_dichiarati(annotazioni)
        for riga in chiusure.verso_illeggibile(annotazioni):
            self.rileva("posa/verso-illeggibile", None,
                        f"«{riga}» non si legge: @verso <cella> ; NS|EO")
        visti = set()
        for x, y, c in G.tutte():
            if not chiusure.e_chiusura(c):
                continue
            chiave = (R.col_label(x).upper(), G.righe[y])
            visti.add(chiave)
            dai_muri = chiusure.asse(at, x, y)
            if chiave in dichiarati:
                self.assi["dichiarate"] += 1
                if dai_muri in (chiusure.EO, chiusure.NS) and dai_muri != dichiarati[chiave]:
                    self.rileva("posa/verso-contro-muri", (x, y),
                                f"«{c}»: @verso dice {dichiarati[chiave]}, i muri intorno dicono "
                                f"{dai_muri}. Vince la direttiva: e' davvero quello che vuoi?")
                continue
            if dai_muri == chiusure.AMBIGUO:
                self.assi["ambigue"] += 1
                self.rileva("posa/asse-ambiguo", (x, y),
                            f"«{c}» ha muri e passaggi su tutti e due gli assi: si disegna est-ovest. "
                            f"Se non va, @verso {a1(x, y, G.righe)} ; NS")
            elif dai_muri is None:
                self.assi["senza_muro"] += 1
            else:
                self.assi[dai_muri] += 1
        for col, riga in sorted(set(dichiarati) - visti):
            self.rileva("posa/verso-illeggibile", None,
                        f"@verso {col}{riga:02d}: in quella cella non c'e' una porta, una grata o sbarre")

    def _fila(self, x, y) -> set:
        fila, coda = {(x, y)}, deque([(x, y)])
        while coda:
            a, b = coda.popleft()
            for q in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if q not in fila and F.get(self.G.at(*q), {}).get("posa") == "nel_muro":
                    fila.add(q)
                    coda.append(q)
        return fila

    def _nel_muro(self, x, y, c, fila=frozenset()):
        G = self.G
        fila = fila or {(x, y)}
        quante = f" (fila di {len(fila)})" if len(fila) > 1 else ""

        def capo(dx, dy):
            xx, yy = x, y
            while F.get(G.at(xx, yy), {}).get("posa") == "nel_muro":
                xx, yy = xx + dx, yy + dy
            return G.muro(xx, yy)

        oriz = capo(-1, 0) and capo(1, 0)
        vert = capo(0, -1) and capo(0, 1)
        if not (oriz or vert):
            self.rileva("posa/nel-muro", (x, y), f"«{c}»{quante} non sta fra due muri (o un muro e il bordo)")
            return

        def lati(px, py):
            return [(px, py - 1), (px, py + 1)] if oriz else [(px - 1, py), (px + 1, py)]
        # una fila e' un varco solo: basta che una delle sue celle si attraversi
        if all(all(q not in G.spostabili and (murario(G.at(*q)) or G.at(*q) == FUORI)
                   for q in lati(px, py)) for px, py in fila):
            self.rileva("posa/nel-muro", (x, y), f"«{c}»{quante} e' murata: nessuno dei due lati e' percorribile")

    def _fra_livelli(self, x, y, c):
        qui = a1(x, y, self.G.righe)
        # per posizione, non per stringa: «B2» e «B02» sono la stessa cella
        voci = [(dest, motivo) for orig, dest, motivo in self.d["collega"]
                if _cella(orig, self.G.righe) == (x, y)]
        if not voci:
            self.rileva("posa/fra-livelli", (x, y),
                        f"«{c}» non dichiara la sua gemella: manca @collega {qui} ; <file.md>[#N] <cella>")
            return
        verso = F[c].get("verso")
        for dest, motivo in voci:
            if dest.lower() == "fuori mappa":
                # D12: il livello 0 di Hammerfist non ha una griglia. Si dichiara, con
                # un motivo, come una deroga: senza, e' una scala che non porta a niente
                if len(motivo) < MOTIVO_MINIMO:
                    self.rileva("posa/fra-livelli", (x, y),
                                f"@collega {qui} ; fuori mappa: serve il motivo "
                                f"(almeno {MOTIVO_MINIMO} caratteri)")
                continue
            trovata, esito = self._gemella(dest)
            if not trovata:
                self.rileva("posa/fra-livelli", (x, y), f"@collega {qui}: {esito}")
                continue
            vg = F.get(esito, {}).get("verso")
            if esito != "🪜" and vg == verso:
                self.rileva("posa/fra-livelli", (x, y),
                            f"«{c}» ({verso}) e la gemella «{esito}» vanno nello stesso verso")

    def _gemella(self, dest: str) -> tuple[bool, str]:
        """(True, simbolo della gemella) oppure (False, perche' non c'e')."""
        m = re.fullmatch(r"(.+?)(?:#(\d+))?\s+([A-Za-z]{1,2}\d{1,3})", dest.strip())
        if not m:
            return False, f"destinazione illeggibile «{dest}»"
        nome, num, cella = m.group(1).strip(), int(m.group(2) or 1), m.group(3)
        if nome in ("stessa", "questa"):
            griglia = self.G
        else:
            percorso = (REPO / nome) if not Path(nome).is_absolute() else Path(nome)
            if not percorso.exists():
                percorso = self.file.parent / nome
            if not percorso.exists():
                return False, f"il file «{nome}» non esiste"
            mappe = self.corpus.get(percorso.resolve())
            if mappe is None:
                mappe = R.extract_maps(percorso.read_text(encoding="utf-8"))
                self.corpus[percorso.resolve()] = mappe
            if not (1 <= num <= len(mappe)):
                return False, f"«{nome}» non ha la mappa #{num}"
            griglia = Griglia(mappe[num - 1])
        pos = _cella(cella, griglia.righe)
        if not pos:
            return False, f"la cella {cella} non esiste nella mappa di destinazione"
        bersaglio = griglia.at(*pos)
        if bersaglio != "🪜" and F.get(bersaglio, {}).get("posa") != "fra_livelli":
            return False, f"in {cella} c'e' «{bersaglio}», non una scala, una botola o un pozzo"
        return True, bersaglio

    def _recinti(self, perc, comp):
        G = self.G
        zone_con_sbarre = set()
        for x, y, c in G.tutte():
            if F.get(c, {}).get("posa") == "recinto":
                for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if p in comp:
                        zone_con_sbarre.add(comp[p])
        if len(zone_con_sbarre) < 2:
            return  # le sbarre non separano niente: nessun recinto da collaudare
        for k in sorted(zone_con_sbarre):
            celle = [p for p, v in comp.items() if v == k]
            varchi = any(porta(G.at(px + a, py + b)) for px, py in celle
                         for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if not varchi:
                x, y = celle[0]
                self.rileva("posa/recinto", (x, y),
                            "una zona chiusa da sbarre non ha porta ne' grata: cella murata?")

    def _percorsi_difficili(self, perc, comp, base, pg):
        """Cio' che si raggiunge solo nuotando, nel pericolo, nel folto o lungo un dirupo.

        Il collaudo dice se ci si arriva; qui si dice a che prezzo. Per ogni terreno
        si conta il minimo di celle in cui bisogna entrare per arrivare dai PG
        (salvo le celle di partenza dei PG e dei bersagli): chi ne ha almeno una
        resta fuori se quel terreno si toglie. Il rilievo porta lo spessore del
        bersaglio piu' facile da raggiungere. Stesse regole di movimento di
        ``componenti``: nessun grafo nuovo. Avvisi, mai errori: un fossato o una
        vasca possono essere voluti, e allora si deroga.
        """
        if not pg:
            return
        G = self.G
        bersagli = [(x, y, c) for x, y, c in G.tutte()
                    if (x, y) in comp and comp[(x, y)] in base
                    and ((MODO.get(c) == "unit" and c != "🔵") or c in OBIETTIVI)]
        if not bersagli:
            return
        ciglio = {(x, y) for (x, y) in perc
                  if any(dirupo(G.at(x + a, y + b)) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
        regole = (
            ("percorso/solo-a-nuoto", lambda p: nuoto(G.at(*p)), "si raggiungono solo a nuoto"),
            ("percorso/solo-nel-pericolo", lambda p: pericolo_grave(G.at(*p)),
             "si raggiungono solo attraverso un pericolo grave"),
            ("percorso/solo-nel-folto", lambda p: folto(G.at(*p)),
             f"si raggiungono solo nel folto (costo {COSTO_FOLTO} a cella)"),
            ("percorso/solo-sul-ciglio", lambda p: p in ciglio,
             "si raggiungono solo camminando sul ciglio di un dirupo"),
        )
        liberi = {(x, y) for x, y, _ in bersagli} | set(pg)
        partenze = [p for p in pg if p in perc]
        for codice, tolto, dicitura in regole:
            dist = self._meno_celle(perc, partenze, lambda p: p not in liberi and tolto(p))
            persi = [(x, y, c) for x, y, c in bersagli if dist[(x, y)]]
            if not persi:
                continue
            persi.sort(key=lambda t: (t[1], t[0]))
            x, y, _ = persi[0]
            simboli = "".join(sorted({c for _, _, c in persi}))
            celle = min(dist[(px, py)] for px, py, _ in persi)
            metri = celle * (self.G.g.get("scale_m") or legenda.METRI_PER_QUADRETTO)
            quadretti = "quadretto" if celle == 1 else "quadretti"
            self.rileva(codice, (x, y),
                        f"{len(persi)} bersagli ({simboli}) {dicitura}: almeno {celle} {quadretti}, "
                        f"{f'{metri:g}'.replace('.', ',')} m; se e' voluto, @deroga {codice} ; <motivo>",
                        spessore={"celle": celle, "metri": metri})

    def _taglie(self, perc, base, comp):
        G = self.G
        for coord, taglia in self.d["taglia"]:
            lato = INGOMBRO.get(taglia.split()[0] if taglia else "")
            pos = _cella(coord, G.righe)
            if not lato or not pos:
                continue
            ok = self._ingombro_raggiunge(pos, lato, perc, base, comp)
            if not ok:
                self.rileva("ingombro/grande", pos,
                            f"una creatura {taglia} in {coord} non raggiunge la zona dei PG "
                            f"con un ingombro di {lato}×{lato}")

    def _ingombro_raggiunge(self, pos, lato, perc, base, comp) -> bool:
        def libero(x, y):
            return all((x + i, y + j) in perc for i in range(lato) for j in range(lato))
        partenze = [(pos[0] - i, pos[1] - j) for i in range(lato) for j in range(lato)
                    if libero(pos[0] - i, pos[1] - j)]
        visti, coda = set(partenze), deque(partenze)
        while coda:
            x, y = coda.popleft()
            for i in range(lato):
                for j in range(lato):
                    if comp.get((x + i, y + j)) in base and self.G.at(x + i, y + j) == "🔵":
                        return True
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, y + dy)
                if q not in visti and libero(*q):
                    visti.add(q)
                    coda.append(q)
        return not any(self.G.at(x, y) == "🔵" for x, y, _ in self.G.tutte())

    def _esposizione(self, perc) -> float | None:
        """M4 esatta (ADR-0084): da ogni cella percorribile, la frazione del
        percorribile che si vede, con lo shadowcasting simmetrico di tcod.
        Nessun campionamento: tutte le celle, ogni volta."""
        np, tcod, _ = _dipendenze()
        G = self.G
        trasp = np.array([[not F.get(G.at(x, y), {}).get("blocks_sight") and G.at(x, y) != FUORI
                           for x in range(G.W)] for y in range(G.H)], dtype=bool)
        maschera = np.zeros((G.H, G.W), dtype=bool)
        for x, y in perc:
            maschera[y, x] = True
        origini = [(x, y) for x, y in perc if trasp[y, x]]
        if not origini:
            return None
        totale = int(maschera.sum())
        somma = 0
        for x, y in origini:
            vista = tcod.map.compute_fov(trasp, (y, x), radius=0, light_walls=True,
                                         algorithm=tcod.constants.FOV_SYMMETRIC_SHADOWCAST)
            somma += int((vista & maschera).sum())
        return somma / (len(origini) * totale)

    def _copertura_e_vuoto(self, perc) -> tuple[float, float]:
        """M1 e M2 con scipy.ndimage (ADR-0084): M1 la frazione del percorribile
        con una copertura entro 2 quadretti (Chebyshev), M2 il piu' grande
        spazio aperto senza coperture, a 4-connessione. Stesso risultato del
        calcolo a mano di prima, sei volte piu' veloce."""
        np, _, ndimage = _dipendenze()
        G = self.G
        P = np.zeros((G.H, G.W), dtype=bool)
        K = np.zeros((G.H, G.W), dtype=bool)
        for x, y, c in G.tutte():
            if F.get(c, {}).get("cover") in ("half", "three_quarters", "total"):
                K[y, x] = True
        for x, y in perc:
            P[y, x] = True
        vicino = ndimage.binary_dilation(K, structure=np.ones((5, 5), dtype=bool)) & P
        etichette, quante = ndimage.label(P & ~vicino)
        piu = int(np.bincount(etichette.ravel())[1:].max()) if quante else 0
        totale = int(P.sum())
        return int(vicino.sum()) / totale, piu / totale

    def distanza(self) -> int:
        return sum(PESI[r["codice"]] for r in self.rilievi
                   if r["classe"] == "E" and not r["deroga"])

    def come_dato(self) -> dict:
        return {"file": str(self.file.relative_to(REPO)) if self.file.is_relative_to(REPO) else str(self.file),
                "mappa": self.indice, "titolo": self.G.g["title"][:90],
                "tipo": self.d["tipo"] or "tattica (implicita)",
                "ambiente": self.d["ambiente"],
                "dimensioni": [self.G.W, self.G.H],
                "distanza_giocabilita": self.distanza(),
                "chiusure": {k: self.assi.get(k, 0)
                             for k in ("EO", "NS", "ambigue", "senza_muro", "dichiarate")},
                "rilievi": self.rilievi}


def bersagli(argomenti: list[str]) -> list[Path]:
    if argomenti:
        return [Path(a).resolve() for a in argomenti]
    # il filtro guarda il percorso dentro il repo: un checkout sotto /docs/ o
    # /build/ non deve svuotare il corpus
    return sorted(p for p in REPO.rglob("*.md")
                  if not any(s in "/" + p.relative_to(REPO).as_posix() for s in ESCLUSI))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1],
                                 formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog="Exit: 0 rapporto · 1 rilievi E con --strict · 2 errore d'uso")
    ap.add_argument("files", nargs="*", help="master markdown da collaudare (default: il corpus)")
    ap.add_argument("--json", metavar="OUT", help="scrive il rapporto in JSON (map_findings.schema.json)")
    ap.add_argument("--strict", action="store_true", help="esce 1 se resta un rilievo E non derogato")
    ap.add_argument("--solo-errori", action="store_true", help="nel testo mostra solo i rilievi E")
    args = ap.parse_args(argv)

    try:
        _dipendenze()
    except ImportError:
        print("✗ collaudo_mappe ha bisogno di tcod, scipy e numpy (ADR-0084): "
              "pip install -r requirements-dev.txt", file=sys.stderr)
        return 2
    file = bersagli(args.files)
    mancanti = [f for f in file if not f.exists()]
    if mancanti:
        print(f"✗ file non trovato: {mancanti[0]}", file=sys.stderr)
        return 2
    corpus: dict = {}
    esiti = []
    for f in file:
        try:
            testo = f.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        mappe = R.extract_maps(testo)
        corpus[f.resolve()] = mappe
        for i, g in enumerate(mappe, 1):
            esiti.append(Collaudo(f, i, g, corpus).esegui())

    errori = sum(1 for e in esiti for r in e.rilievi if r["classe"] == "E" and not r["deroga"])
    avvisi = sum(1 for e in esiti for r in e.rilievi if r["classe"] == "A" and not r["deroga"])
    for e in esiti:
        mostra = [r for r in e.rilievi if not args.solo_errori or r["classe"] == "E"]
        if not mostra:
            continue
        print(f"\n{e.come_dato()['file']} · mappa {e.indice} · {e.G.g['title'][:60]}"
              f" · distanza {e.distanza()}")
        for r in mostra:
            dove = f" {r['cella']}" if r["cella"] else ""
            dero = f"  (deroga: {r['deroga']})" if r["deroga"] else ""
            print(f"  {r['classe']} {r['codice']}{dove}: {r['messaggio']}{dero}")
    print(f"\ncollaudo_mappe: {len(esiti)} mappe · {errori} errori · {avvisi} avvisi"
          " · le soglie M1, M2 e M4 sono euristiche, non calibrate")
    if args.json:
        Path(args.json).write_text(json.dumps(
            {"schema": "map_findings/1", "mappe": [e.come_dato() for e in esiti]},
            ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 1 if args.strict and errori else 0


if __name__ == "__main__":
    sys.exit(main())
