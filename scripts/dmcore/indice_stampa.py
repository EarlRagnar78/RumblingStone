"""L'indice dei booklet e i rimandi senza «§» in stampa (R-336).

I sorgenti tengono il «§»: lo leggono script e memoria. Lo toglie questo
modulo, che lavora sul sorgente Typst già composto da
`export_booklet_typst.sorgente` e fa tre cose:

* i titoli escono senza «§N —», con un'ancora invisibile accanto;
* ogni rimando «§N» diventa un numero di pagina, che calcola Typst
  (`scripts/typst/indice-stampa.typ`);
* l'indice si compone dalle voci scelte qui: capitoli, sezioni, creature,
  mappe e lettere ai giocatori.

I commenti nei sorgenti, subito sotto un titolo, lo guidano:

* ``<!-- breve: Titolo breve -->``  il titolo che vanno a leggere indice e rimandi
  (``-`` tiene il titolo fuori dall'indice);
* ``<!-- livello: EL 13 -->``     il livello dell'incontro, stampato accanto al
  titolo nella pagina: non nell'indice né nei segnalibri;
* ``<!-- rimandi: master 1 -->``    i «§» di questa sezione sono del master 1
  (non «DEF-1», che l'esportatore traduce in «cap. II»). Al posto di «master n»
  va anche un nome di `detto`: ``<!-- rimandi: supplemento -->``;
* ``<!-- detto: supplemento -->``   sotto il primo titolo: «supplemento, §10»
  punta a questo capitolo.

Un rimando si risolve nel capitolo che lo contiene (anche se numera le sezioni
senza «§»), poi nel suo master, poi nell'unico master che ha quella sezione. Se
i master sono due o più l'esportazione si ferma. Se il rimando punta a un
documento fuori dal volume (ADR, scheda, master non stampato) esce
«sez. N», senza pagina: un numero non si inventa.

Il titolo accompagna il numero di pagina solo se il rimando porta a un altro
capitolo che non l'ha ancora nominato, e mai in tabella: altrove è «p. N».
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from dmcore.schede import SchedaError
from dmcore.testo import (capitoli_del_volume, leggi_per_la_stampa,
                          titolo_del_master)

TYP = Path(__file__).resolve().parent.parent / "typst" / "indice-stampa.typ"


class RimandoAmbiguo(SchedaError):
    """Un «§» che sta in più documenti: l'esportatore si ferma e lo dice.

    Figlia di `SchedaError` perché l'esportatore la intercetta già.
    """


# ── direttive e titoli ──────────────────────────────────────────────────────

@dataclass
class Direttiva:
    breve: str = ""
    incontro: str = ""        # «EL 13»: in pagina, non in indice né nei segnalibri
    rimandi: "int | str" = 0  # di chi sono i «§» della sezione: master n o `detto`
    detto: str = ""           # come il testo chiama il capitolo: «supplemento»
    livello: int = 0


@dataclass
class Capitolo:
    titolo: str
    breve: str = ""
    master: int = 0           # n di ARC*-DEF-n, 0 se non è un master
    nome_master: str = ""     # il titolo del master, per i rimandi «Titolo» §N
    lettera: bool = False     # pagina ✉ da consegnare
    detto: str = ""           # «supplemento», «regia»: «supplemento, §10»
    file: str = ""            # il nome del sorgente: «INTEGRAZIONE §2» lo cita
    direttive: dict = field(default_factory=dict)


_COMANDI = re.compile(r"#(?:rif-pagina\([^)]*\);|strong\[|emph\[|voce-indice\[|link\([^)]*\)\[|raw\(\"|h?box\[)")


def norma(titolo: str) -> str:
    """Il titolo ridotto a lettere e cifre: uguale nel markdown e nel Typst.

    >>> norma("## **§5** — Gli `Xorn` (grigio)") == norma("§5 — Gli #raw(\\"Xorn\\") \\\\(grigio\\\\)")
    True
    """
    return "".join(c for c in _COMANDI.sub("", titolo).lower() if c.isalnum())


_TITOLO_MD = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
_DIRETTIVA = re.compile(r"^\s*<!--\s*(breve|livello|rimandi|detto):\s*(.*?)\s*-->\s*$")


def leggi_direttive(md: str) -> "dict[str, Direttiva]":
    """Le direttive scritte sotto i titoli (fra righe vuote e altri commenti)."""
    fuori: dict[str, Direttiva] = {}
    titolo, livello = None, 0
    for riga in md.split("\n"):
        if m := _TITOLO_MD.match(riga):
            titolo, livello = m.group(2), len(m.group(1))
        elif m := _DIRETTIVA.match(riga):
            if titolo is None:
                continue
            d = fuori.setdefault(norma(titolo), Direttiva(livello=livello))
            if m.group(1) == "breve":
                d.breve = m.group(2)
            elif m.group(1) == "livello":
                d.incontro = m.group(2)
            elif m.group(1) == "detto":
                d.detto = m.group(2)
            else:                       # «master 3», oppure un nome di `detto`
                n = re.fullmatch(r"master (\d+)", m.group(2))
                d.rimandi = int(n.group(1)) if n else m.group(2).lower()
        elif riga.strip() and not riga.strip().startswith("<!--"):
            titolo = None
    return fuori


def _piano(titolo: str) -> str:
    """Un titolo Typst come testo semplice, per l'indice e per i rimandi."""
    t = _COMANDI.sub("", titolo)
    t = re.sub(r"\\(.)", r"\1", t)
    t = re.sub(r"(?<!\w)\"\)|[\[\]]", "", t)
    return re.sub(r"[*_`;]+(?=\s|$)|[*_`]", "", t).strip()


_SEZIONE = re.compile(
    r"^\s*(?P<segno>§\s?)?(?P<key>MAPPE\b|\d+[a-z]?(?:-\d+[a-z]?)?(?:-(?:bis|ter))?(?:\.\d+)?)"
    r"(?(segno)|[.)](?=\s|$))")


def chiave_sezione(titolo: str) -> "tuple[str | None, bool]":
    """La chiave di un titolo («§8 — …», «7a. …») e se è scritta col «§».

    >>> chiave_sezione("§11-bis — PX"), chiave_sezione("MAPPE"), chiave_sezione("2026")
    (('11-bis', True), ('MAPPE', True), (None, False))
    """
    if titolo.startswith("MAPPE"):
        return "MAPPE", True
    m = _SEZIONE.match(titolo)
    if not m:
        return None, False
    return m.group("key"), bool(m.group("segno"))


# una nota fra parentesi che dice il livello di un incontro o di una creatura
_GRADO = r"\b(?:EL|GS|CR)\s?(?:\\?~)?\d"
_NOTA_LIVELLO = re.compile(
    r"\\?\((?:[^()]|\([^()]*\))*?" + _GRADO + r"(?:[^()]|\([^()]*\))*?\\?\)"   # «(EL 13)»
    r"|\s*[—–,·]\s*" + _GRADO + r"(?:[\w/+]|-\d)*")                              # «… — GS 1/3»


def fuori_dai_segnalibri(testo: str) -> str:
    """Typst: il testo di un `context` si vede in pagina e non entra nel segnalibro.

    >>> fuori_dai_segnalibri("Xorn (EL 13)")
    'Xorn #context [(EL 13)];'
    """
    return _NOTA_LIVELLO.sub(lambda m: f"#context [{m.group(0)}];", testo)


_ROMANI = re.compile(r"^(?=[IVX])(?:XL|X{0,3})(?:IX|IV|V?I{0,3})$")


_CORTE = frozenset("a ai al che col da dal dei del di e gli i il in l la le lo ma ne né non o per su sul tra un uno una".split())


# restano maiuscole anche se da qualche parte il testo le scrive diverse
_SIGLE = frozenset("CA CD CR DM DR EL GS MO PE PF PG PNG PX SRD TS XP".split())


def _sgrida(testo: str, corpus: str) -> str:
    """Le parole gridate tornano come il testo le scrive altrove."""
    forme: dict[str, dict[str, int]] = {}
    for w in re.findall(r"[^\W\d_]+", corpus):
        if not (w.isupper() and len(w) > 1):
            d = forme.setdefault(w.lower(), {})
            d[w] = d.get(w, 0) + 1

    def parola(m: "re.Match") -> str:
        w = m.group(0)
        attorno = m.string[max(0, m.start() - 1):m.start()] + m.string[m.end():m.end() + 1]
        if not w.isupper() or (_ROMANI.match(w) and len(w) > 1) or w in _SIGLE \
                or any(c.isdigit() or c == "-" for c in attorno) and len(w) <= 2:
            return w                                        # «M7-A», «GS»
        if len(w) == 1 and any(c.islower() for c in testo):
            return w                                        # «Pista A»
        note = forme.get(w.lower())
        if note:
            return max(note, key=note.get)
        sigla = len(w) <= 3 and w.lower() not in _CORTE      # DM, PG, GS
        return w if sigla else w.lower()

    lettere = [c for c in testo if c.isalpha()]
    if not lettere:
        return testo
    nuovo = re.sub(r"[^\W\d_]+", parola, testo)
    return re.sub(r"^(\W*)(\w)", lambda m: m.group(1) + m.group(2).upper(), nuovo)


def titolo_breve_auto(titolo: str, corpus: str) -> str:
    """Il titolo breve quando il sorgente non ne dichiara uno.

    Via icone, «§N —», numero di sezione, note fra parentesi, «INCONTRO 1:»,
    maiuscolo gridato; oltre 70 caratteri ci si ferma al primo « — », se quel
    che resta ha almeno quattro parole.
    """
    t = _piano(titolo)
    t = re.sub(r"^[^\w«§(]+", "", t)
    t = re.sub(r"^§\s?[\w.-]+\s*(?:[·—–-]\s*)?", "", t)
    t = re.sub(r"^\d+[a-z]?(?:-\d+[a-z]?)?[.)]\s+", "", t)
    t = re.sub(r"^[^\w«]+", "", t)
    t = re.sub(r"\s*\((?:[^()]|\([^()]*\))*\)", "", t)
    t = re.sub(r"(?i)^incontro \d+\s*:\s*", "", t)
    # si taglia solo un titolo davvero lungo, e solo se quel che resta dice
    # ancora di che parla: un titolo monco non si ritrova in pagina
    if len(t) > 70:
        testa = re.split(r"\s+[—–]\s+|:\s+", t)[0]
        if len(testa.split()) >= 4:
            t = testa
    return _sgrida(t, corpus).strip(" .·—–-")


def _senza_el(titolo: str) -> str:
    return _NOTA_LIVELLO.sub("", titolo).strip()


# ── la conversione ──────────────────────────────────────────────────────────

@dataclass
class Ancora:
    ident: str
    cap: str
    chiave: str
    segno: bool
    titolo: str


@dataclass
class Esito:
    typ: str
    chiavi: dict = field(default_factory=dict)        # «capitolo:chiave» → id
    forme: dict = field(default_factory=dict)         # forma → quanti
    senza_pagina: list = field(default_factory=list)  # (capitolo, riga)
    ripieghi: dict = field(default_factory=dict)      # chiave chiesta → usata
    ambigui: list = field(default_factory=list)       # (capitolo, chiave, candidati)
    titolati: set = field(default_factory=set)        # (capitolo, id) col titolo già dato


_CHIAVE = (r"(?:MAPPE\b|\d+(?:[a-z](?![a-z]))?(?:-\d+[a-z]?(?![a-z]))?(?:-(?:bis|ter))?(?:\.\d+)?"
           r"(?:-(?:bis|ter))?)")
_REF = r"§\s?" + _CHIAVE
_GRUPPO = re.compile(_REF + r"(?:(?:\s*[,/→–-]\s*|\s+e\s+)" + _REF + r")*")

_PREPOSIZIONI = {
    "del": "di", "dello": "di", "della": "di", "dei": "di", "degli": "di", "delle": "di", "dell’": "di",
    "al": "in", "allo": "in", "alla": "in", "all’": "in", "ai": "in",
    "nel": "in", "nello": "in", "nella": "in", "nell’": "in", "nei": "in",
    "dal": "da", "dallo": "da", "dalla": "da", "dall’": "da",
    "sul": "su", "sulla": "su", "col": "con", "il": "", "lo": "", "la": "", "l’": "",
}
# davanti a «sez. N», dove non c'è un titolo fra virgolette
_FEMMINILI = {
    "del": "della", "al": "alla", "nel": "nella", "dal": "dalla", "sul": "sulla",
    "il": "la", "lo": "la", "col": "con la",
}
_PREP = re.compile(r"(?<![\w’])(" + "|".join(sorted(map(re.escape, _PREPOSIZIONI), key=len, reverse=True))
                   + r")(\s+|(?<=’))$", re.I)
_APERTURE = r"(?:(?:#strong\[|#emph\[)\s*)*"
_NOME_GIA = re.compile(
    r"(?:\bmaster|\bstatblocc?o?\b|Quick-Reference|\bContingenze|\bScena \d+|Echo Ledger|»(?![)])|\bcap\. [IVXL]+|\bcapitolo [IVXL]+"
    r"|\bDEF-\d+)[\s,`\]\*#\"\);]*$", re.I)
_ESTERNO = re.compile(
    r"(?:ADR-\d+|\bv\d+\b|\bSRD\b|\bERRATA\b|\.md\b|\b[Ss]cheda (?:dei|del|della|di) [^§.;()|]{0,25}|#raw\(\"[^\"]*\"\)|\bPDF\b)[\s,`\"\);\\]*$")
_CODA = re.compile(r"^(\s+(?:[Ff]ase \d+|Opzione [A-Z]))(?![\w-])")


def _in_parentesi(prima: str) -> bool:
    """Il rimando apre la parentesi, o le sta dentro dopo «;» o «→»."""
    p = re.sub(r"(?:#strong\[|#emph\[)+$", "", prima).rstrip()
    if p.endswith(("(", "\\(")):
        return True
    return p.endswith((";", "→")) and p.count("(") > p.count(")")


def _in_stringa(prima: str) -> bool:
    return (prima.count('"') - prima.count('\\"')) % 2 == 1


class _Volume:
    def __init__(self, ancore: "list[Ancora]", capitoli: "dict[str, Capitolo]", esito: Esito,
                 titoli: "dict[str, list[str]] | None" = None):
        self.capitoli, self.esito = capitoli, esito
        self.titoli = titoli or {}
        self.per_cap: dict[str, dict[str, list[Ancora]]] = {}
        for a in ancore:
            self.per_cap.setdefault(a.cap, {}).setdefault(a.chiave, []).append(a)

    def cerca(self, chiave: str, qui: str, solo: "str | None", proprio: bool) -> "Ancora | None":
        """Il capitolo stesso, poi il master; una sottosezione che non ha titolo
        ripiega sulla sezione madre (e si dice)."""
        varianti = [chiave]
        k = chiave
        for taglio in (r"-\d+[a-z]?$", r"\.\d+$", r"(?<=\d)[a-z]$"):
            nuovo = re.sub(taglio, "", k)
            if nuovo != k:
                varianti.append(nuovo)
                k = nuovo
        for v in varianti:
            for gruppo, solo_segno in self._ordine(qui, solo, proprio):
                trovate = []
                for cap in gruppo:
                    for a in self.per_cap.get(cap, {}).get(v, []):
                        if not solo_segno or a.segno:
                            trovate.append(a)
                            break
                if not trovate:
                    continue
                # due master diversi (o due capitoli qualunque): non si tira a sorte
                if len({self._di_chi(a.cap) for a in trovate}) > 1:
                    self.esito.ambigui.append((qui, chiave, [a.cap for a in trovate]))
                    return None
                if v != chiave:
                    self.esito.ripieghi[chiave] = v
                return trovate[0]
        return None

    def ha(self, cap: "str | None", chiave: str) -> bool:
        return chiave in self.per_cap.get(cap or "", {})

    def suo(self, qui: str, chiavi: "list[str]") -> bool:
        """Il capitolo è di un master, e quel master ha le sezioni chieste."""
        cap = self.capitoli.get(qui)
        if not (cap and cap.master):
            return any(a.segno for c in chiavi for a in self.per_cap.get(qui, {}).get(c, []))
        return any(self.ha(t, c) for t in self.capitoli
                   if self._di_chi(t) == self._di_chi(qui) for c in chiavi)

    def nomina(self, cap: "str | None", dopo: str) -> bool:
        """«§8, «Chi suona il corno»»: il titolo accanto è di quel capitolo."""
        m = re.match(r",?\s*«([^»]+)»", dopo)
        return bool(m) and any(t.startswith(norma(m.group(1))) for t in self.titoli.get(cap or "", []))

    def _di_chi(self, cap: str) -> str:
        """Più capitoli dello stesso master sono un documento solo."""
        n = self.capitoli[cap].master if cap in self.capitoli else 0
        return f"master {n}" if n else cap

    def _ordine(self, qui: str, solo: "str | None", proprio: bool):
        """I gruppi di capitoli in cui cercare, dal più vicino."""
        if solo is not None:
            stesso = [c for c in self.capitoli if c != solo and self._di_chi(c) == self._di_chi(solo)]
            return [([solo], False), (stesso, False)]
        masters = [c for c, cap in self.capitoli.items() if cap.master]
        miei = [c for c in masters if self._di_chi(c) == self._di_chi(qui)]
        # un capitolo che non è un master e numera le sezioni «2.» invece che
        # «§2» (un supplemento) parla prima di tutto delle sue
        numerato = qui not in masters and not any(
            a.segno for ancore in self.per_cap.get(qui, {}).values() for a in ancore)
        gruppi = [([qui], not (proprio or numerato)), ([c for c in miei if c != qui], False)]
        if qui in masters:          # il «§» nudo di un master è suo: mai di un altro
            return gruppi + [([qui], False)]
        return gruppi + [([c for c in masters if c != qui], False), ([qui], False),
                         ([c for c in self.per_cap if c != qui], False)]

    def capitolo_citato(self, prima: str) -> "tuple[bool, str | None]":
        """(c'è un capitolo scritto davanti, quale titolo o None se fuori volume)."""
        coda = r"[\s,`\]\)\"\*;\\]*$"
        if m := re.search(r"\b([A-Z]{4,}(?:\d(?:-\d)?)?|Master)" + coda, prima):
            # «INTEGRAZIONE §2»: il nome del file cita il documento
            sigla = m.group(1).upper()
            dove = [t for t, c in self.capitoli.items() if f"-{sigla}-" in f"-{c.file.upper()}-"]
            if len(dove) == 1:
                return True, dove[0]
        nomi = {c.detto.lower(): t for t, c in self.capitoli.items() if c.detto}
        for nome in {"supplemento", *nomi}:
            if re.search(r"(?i)\b" + re.escape(nome) + coda, prima):
                return True, nomi.get(nome)
        if m := re.search(r"(?:\bcap\.|\bcapitolo)\s+([IVXL]+)\b(?:#rif-pagina\([^)]*\);?)?\s*(?:\\?\()?" + coda, prima):
            return True, next((t for t in self.capitoli if re.match(m.group(1) + r"\s*·", t)), None)
        # fra «Titolo» e «§» niente parentesi: «(«I due rami»), §6» cita altro
        if m := re.search(r"«([^«»]+)»" + r"[\s`\]\"\*\\]*,?\s*$", prima):
            nome = norma(m.group(1))
            for t, c in self.capitoli.items():
                senza_numero = norma(re.sub(r"^[IVXL]+ · ", "", t))
                if nome in (norma(c.nome_master), norma(c.breve), norma(t)) \
                        or (len(nome) > 8 and senza_numero.startswith(nome)):
                    return True, t
            # «Titolo» che non è un capitolo: un master lasciato fuori dal volume
            return (True, None) if m.group(1)[:1].isupper() else (False, None)
        if m := re.search(r"\b(?:ARC\d+-)?DEF-(\d+)" + coda, prima):
            return True, next((t for t, c in self.capitoli.items() if c.master == int(m.group(1))), None)
        if re.search(r"\bmaster(?:\s+\\?#\d)?" + coda, prima):
            masters = [t for t, c in self.capitoli.items() if c.master]
            if len({self._di_chi(t) for t in masters}) > 1:
                return False, None                  # «master» da solo non dice quale
            return True, next(iter(masters), None)
        return False, None


def _conta(esito: Esito, forma: str, quanti: int) -> None:
    if not quanti:
        return
    esito.forme[forma] = esito.forme.get(forma, 0) + quanti


def _lista(ids) -> str:
    return "((" + "".join(f'"{i}", ' for i in ids) + "))"


_ELENCO = re.compile(r"(?:\s|,|\+|→|\be\b|\\?\((?:[^()]|\([^()]*\))*?\\?\)|#strong\[|#emph\[|\])*")
# qui «p. 34» aprirebbe la frase in minuscolo
_INIZIO_FRASE = re.compile(r"(?:^\s*\[?|[.!?]\s+)(?:#strong\[|#emph\[|\s)*$")
# «§10 del supplemento»: il documento è scritto dopo il rimando
_DOPO = re.compile(r"^\s+del(?:lo|la)?\s+(?:\#(?:strong|emph)\[)?(supplemento)\b")


def _converti_riga(riga: str, qui: str, vol: _Volume, forzato: "tuple[bool, str | None]",
                   in_tabella: bool = False) -> str:
    esito = vol.esito
    pos = 0
    ultimo, fine = (False, None), -1        # il documento citato dal rimando prima
    while m := _GRUPPO.search(riga, pos):
        prima, dopo = riga[:m.start()], riga[m.end():]
        chiavi = [c.strip() for c in re.findall(r"§\s?(" + _CHIAVE + ")", m.group(0))]
        aperture = re.search(r"(?:#strong\[|#emph\[)*$", prima).group(0)
        testa = prima[:len(prima) - len(aperture)]
        citato, cap = vol.capitolo_citato(prima)
        if d := _DOPO.match(dopo):
            citato, cap = vol.capitolo_citato(d.group(1))
        # «DEF-2 §7-bis, §4 (A5, A7), §7»: l'elenco resta nello stesso documento
        # e nella stessa riga un «§» che quel documento ha è ancora suo:
        # «(GIORNO3-4 §4.1), un evento di giro (d10, §8)». Non se quel numero
        # è anche di chi scrive, salvo che il titolo accanto dica di chi è
        if not citato and ultimo[0] and (
                _ELENCO.fullmatch(riga[fine:m.start()])
                or vol.nomina(ultimo[1], dopo)
                or (all(vol.ha(ultimo[1], c) for c in chiavi) and not vol.suo(qui, chiavi))):
            citato, cap = ultimo
        if not citato and re.match(r",?\s*riga \d", dopo):
            citato, cap = True, qui                  # una riga di una tabella di qui
        if not citato and forzato[0]:
            citato, cap = forzato
        if citato:
            ultimo = (citato, cap)
        esterno = bool(_ESTERNO.search(testa)) or (citato and cap is None)
        proprio = bool(re.match(r"\s*qui (?:sotto|sopra)\b", dopo))
        ancore = [] if esterno else [vol.cerca(c, qui, cap if citato else None, proprio) for c in chiavi]
        prep = _PREP.search(testa)

        if esterno or not all(ancore):
            parola = "sez.~" if len(chiavi) == 1 else "sezz.~"
            nuovo = parola + " e ".join(chiavi)
            if prep:
                p = prep.group(1)
                forma = _FEMMINILI.get(p.lower(), p)
                testa = testa[:prep.start()] + (forma[:1].upper() + forma[1:] if p[:1].isupper() else forma) + " "
            esito.senza_pagina.append((qui, riga.strip()))
            _conta(esito, "senza pagina", len(chiavi))
            riga = testa + aperture + nuovo + dopo
            pos = fine = len(testa + aperture + nuovo)
            continue

        # un titolo che ha già le sue virgolette non ne prende altre
        titoli = [_senza_el(a.titolo).strip("«»").replace("«", "“").replace("»", "”") for a in ancore]
        ids = [a.ident for a in ancore]
        coda = ""
        if c := _CODA.match(dopo):
            coda, dopo = c.group(1).strip(), dopo[c.end():]
        elif c := re.match(r"\s+([A-D])(?=[.,;)\]]|$)", dopo):
            coda, dopo = f"punto {c.group(1)}", dopo[c.end():]
        # «p. 234 B»: nella forma breve la lettera sta accanto al numero
        breve = f"~{coda[6:]}" if coda.startswith("punto ") else f", {coda}" if coda else ""

        if _in_stringa(prima):
            nuovo = " e ".join(f"«{t}»" for t in titoli)
            _conta(esito, "solo titolo (in una stringa)", len(ids))
        elif re.fullmatch(r"\s*\[" + _APERTURE, prima) and re.match(r"\]*,\s*$", dopo):
            nuovo = f"#rs-num{_lista(ids)};"
            _conta(esito, "cella (numero)", len(ids))
        elif in_tabella and not re.match(r"\]*\s+«", dopo):
            # in una colonna stretta il titolo aggiunto e «pagina» per esteso
            # allungano la tabella di righe intere: resta «p. N» (ADR-0144)
            if prep:
                p = _PREPOSIZIONI[prep.group(1).lower()]
                p = "a" if p in ("in", "su") else p
                if prep.group(1)[:1].isupper():
                    p = p[:1].upper() + p[1:]
                testa = testa[:prep.start()] + (p + " " if p else "")
            nuovo = f"#rs-p{_lista(ids)};" + breve
            coda = ""
            _conta(esito, "in tabella, p. N", len(ids))
        elif _in_parentesi(prima):
            nuovo = "vedi " + f"#rs-pag{_lista(ids)};" + (f", {coda}" if coda else "")
            coda = ""
            _conta(esito, "vedi pagina", len(ids))
        elif q := re.match(r"(\]*\s+)(«[^»]*»)", dopo):
            # il titolo è già scritto lì accanto
            if prep and _PREPOSIZIONI[prep.group(1).lower()] == "":
                testa = testa[:prep.start()]
            nuovo = ""
            dopo = q.group(2) + f", #rs-pag{_lista(ids)};" + dopo[q.end():]
            _conta(esito, "titolo già scritto", len(ids))
        else:
            # il titolo si aggiunge quando porta altrove e il capitolo non l'ha
            # ancora dato; se no il testo si allunga senza dire di più (nel
            # volume d'arco, pagine in più). In testa alla frase resta: «p. 34»
            # la aprirebbe in minuscolo
            solo_pagina = [not _INIZIO_FRASE.search(testa[:prep.start()] if prep else testa)
                           and (a.cap == qui or (qui, a.ident) in esito.titolati) for a in ancore]
            if prep:
                p = _PREPOSIZIONI[prep.group(1).lower()]
                if all(solo_pagina) and p in ("in", "su"):
                    p = "a"
                if prep.group(1)[:1].isupper():
                    p = p[:1].upper() + p[1:]
                testa = testa[:prep.start()] + (p + " " if p else "")
            if not prep and _NOME_GIA.search(testa):
                testa = testa.rstrip()
                virgola = "" if testa.endswith(",") else ","
                nuovo = f"{virgola} #rs-pag{_lista(ids)};"
                _conta(esito, "nome già scritto, pagina", len(ids))
                if aperture:
                    nuovo = nuovo.lstrip(", ")
                    testa += ", "
            else:
                pezzi = [f"#rs-p{_lista([i])};" + breve if solo else
                         f"«{t}»" + (f", {coda}" if coda else "") + f", #rs-pag{_lista([i])};"
                         for t, i, solo in zip(titoli, ids, solo_pagina)]
                nuovo = " e ".join(pezzi)
                coda = ""
                _conta(esito, "titolo, pagina", solo_pagina.count(False))
                _conta(esito, "stesso capitolo o già detto, p. N", solo_pagina.count(True))
                esito.titolati.update((qui, i) for i in ids)
        if coda:
            nuovo += " " + coda
        riga = testa + aperture + nuovo + dopo
        pos = fine = len(testa + aperture + nuovo)
    return riga


_CELLA_CITA = re.compile(r"^  \[\W*(?:cap\. [IVXL]+(?:#rif-pagina\([^)]*\);)?|«[^»]+»|(?:ARC\d+-)?DEF-\d+)\W*$")
_TITOLO_TABELLA = re.compile(r'(sezione: ")§\s?[\w.-]+(?<![.-])\s*(?:[·—–-]\s*)?')
_APRE = re.compile(r'^#capitolo-aperto\(("(?:[^"\\]|\\.)*")')
_TITOLO = re.compile(r"^(=+)\s+(.*)$")
_TABELLA = re.compile(r"^#tabella\((\d+),")
_FUORI_INDICE = re.compile(r"(?i)^(?:indice (?:del|dei) |chi si incontra|mappe\b)")
_MAPPA = re.compile(r"^\W*MAPPA\s+([A-Z]+[-0-9][\w-]*)\s*[—–·:-]?\s*(.*)$")
_RIF_PAGINA_SEZ = re.compile(r'#rif-pagina\("[IVXL]*", "§[^"]*"\);')


def _voce(gruppo: str, titolo: str) -> str:
    return f"#metadata((g: {json.dumps(gruppo)}, t: {json.dumps(titolo, ensure_ascii=False)})) <rs-voce>"


def applica_a(typ: str, capitoli: "dict[str, Capitolo]", profondita: int = 2,
              corpus: str = "", romani: bool = False) -> Esito:
    """Il sorgente Typst senza «§», con ancore e voci d'indice.

    `romani`: il volume cita «cap. V», quindi l'indice tiene i numeri."""
    esito = Esito(typ="")
    corpus = corpus or typ
    typ = _RIF_PAGINA_SEZ.sub("", typ)
    righe = typ.split("\n")

    # primo giro: capitoli, titoli, ancore
    ancore: list[Ancora] = []
    info: dict[int, tuple] = {}
    minimo: dict[str, int] = {}
    titoli_di: dict[str, list[str]] = {}
    qui = ""
    for i, riga in enumerate(righe):
        if m := _APRE.match(riga):
            qui = json.loads(m.group(1))
            continue
        m = _TITOLO.match(riga)
        if not m:
            continue
        cap = capitoli.get(qui) or Capitolo(qui)
        lvl, corpo = len(m.group(1)), m.group(2)
        piano = _piano(corpo)
        titoli_di.setdefault(qui, []).append(norma(piano))
        d = cap.direttive.get(norma(corpo))
        chiave, segno = chiave_sezione(re.sub(r"^[^\w§]+", "", piano))
        breve = _senza_el(d.breve if d and d.breve else titolo_breve_auto(corpo, corpus))
        # il rimando deve far ritrovare il titolo stampato: il breve solo se
        # compare tale e quale nel titolo, se no il titolo della pagina
        citato = breve if norma(breve) in norma(piano) else _senza_el(titolo_breve_auto(corpo, corpus))
        mappa = _MAPPA.match(piano)
        if mappa and not (d and d.breve):
            breve = f"{mappa.group(1)} · {_sgrida(titolo_breve_auto(mappa.group(2), corpus), corpus)}"
        ident = ""
        if chiave:
            ident = f"rs-a-{len(ancore) + 1}"
            ancore.append(Ancora(ident, qui, chiave, segno, citato))
            esito.chiavi.setdefault(f"{qui}:{chiave}", ident)
        escluso = bool(_FUORI_INDICE.match(re.sub(r"^\W+", "", piano)))
        if not mappa and not escluso:
            minimo[qui] = min(lvl, minimo.get(qui, 9))
        info[i] = (qui, lvl, ident, breve, bool(mappa), escluso, d)

    for a in ancore:
        capitoli.setdefault(a.cap, Capitolo(a.cap))
    vol = _Volume(ancore, capitoli, esito, titoli_di)
    fuori: list[str] = []
    qui = ""
    forzato: tuple[bool, "str | None"] = (False, None)
    livello_forzato = 0
    colonne, cella, riga_citata = 0, 0, (False, None)
    cella_prima = ""
    for i, riga in enumerate(righe):
        if m := _APRE.match(riga):
            qui = json.loads(m.group(1))
            forzato = (False, None)
            cap = capitoli.get(qui) or Capitolo(qui)
            breve = cap.breve or re.sub(r"^[^\w«]+", "", qui)
            if romani and cap.breve and (n := re.match(r"[IVXL]+ · ", qui)):
                # accanto al numero sta il nome del capitolo: un breve che ne
                # porta un altro (il manifest ha ribattezzato il file) non vale
                # (le prime due parole, come le confronta R8 di `misura_ordine`)
                sue = re.findall(r"\w+", cap.breve.lower())[:2]
                stesso = re.findall(r"\w+", qui[n.end():].lower())[:len(sue)] == sue
                breve = n.group(0) + cap.breve if stesso else qui
            fuori.append(_voce("lettera" if cap.lettera and profondita >= 2 else "capitolo", breve))
            fuori.append(riga)
            continue
        if i in info:
            qui_, lvl, ident, breve, mappa, escluso, d = info[i]
            cap = capitoli.get(qui_) or Capitolo(qui_)
            if forzato[0] and lvl <= livello_forzato:
                forzato = (False, None)
            if d and d.rimandi:
                chi = d.rimandi
                forzato = (True, next((t for t, c in capitoli.items()
                                       if chi == (c.master if isinstance(chi, int) else c.detto.lower())), None))
                livello_forzato = lvl
            corpo = _TITOLO.match(riga).group(2)
            # «breve: -» tiene il titolo fuori dall'indice (un sottotitolo)
            escluso = escluso or breve == "-"
            # prima del primo capitolo c'è solo l'introduzione del manifest
            if not qui_:
                if lvl == 1:
                    fuori.append(_voce("capitolo", breve))
            elif profondita >= 2 and not cap.lettera and not escluso and breve:
                if mappa:
                    fuori.append(_voce("mappa", breve))
                elif lvl == minimo.get(qui_):
                    fuori.append(_voce("voce", breve))
            if ident:
                fuori.append(f"#metadata(none) <{ident}>")
            corpo = re.sub(r"\s*\\?\([^()]*§[^()]*?\\?\)", "", corpo)
            corpo = re.sub(r"^((?:#strong\[|#emph\[|\W)*?)§\s?[\w.-]+(?<![.-])\s*(?:[·—–:-]\s*)?",
                           r"\1", corpo)
            corpo = _GRUPPO.sub(lambda g: g.group(0).replace("§", "sezione "), corpo)
            # un titolo fatto del solo numero non può restare vuoto
            if not corpo.strip():
                numero = chiave_sezione(_piano(_TITOLO.match(riga).group(2)) + ".")[0]
                corpo = f"sezione {numero or ''}"
            corpo = fuori_dai_segnalibri(corpo)
            if d and d.incontro:
                corpo += f" #context [({d.incontro})];"
            fuori.append("=" * lvl + " " + corpo)
            continue
        if t := _TABELLA.match(riga):
            colonne, cella, riga_citata = int(t.group(1)), 0, (False, None)
        elif colonne and riga == ")":
            colonne = 0
        elif colonne and riga.startswith("  ["):
            if cella % colonne == 0:
                riga_citata = (False, None)
            elif _CELLA_CITA.match(cella_prima) and (c := vol.capitolo_citato(cella_prima))[0]:
                riga_citata = c
            cella_prima = riga.rstrip(",")
            cella += 1
            if riga in ("  [*§*],", "  [§],"):
                riga = "  [*Pag.*],"
        if "§" in riga:
            riga = _TITOLO_TABELLA.sub(r"\1", riga)
            riga, n = re.subn(r"§\s?(?=[«A-Za-zÀ-ÿ])(?!MAPPE\b)", "sezione ", riga)
            if n:
                _conta(esito, "senza pagina (nome)", n)
            vincolo = forzato
            if colonne and riga_citata[0]:
                vincolo = riga_citata
            riga = _converti_riga(riga, qui, vol, vincolo, in_tabella=bool(colonne))
        fuori.append(riga)
    esito.typ = "\n".join(fuori)
    return esito


# ── l'aggancio all'esportatore ──────────────────────────────────────────────

def _capitoli(man: dict, base: Path, elenco) -> "tuple[dict[str, Capitolo], str]":
    nel_volume = capitoli_del_volume(base, man)
    fuori: dict[str, Capitolo] = {}
    corpus = []
    for cap, titolo, f in elenco:
        md = leggi_per_la_stampa(f, nel_volume, cap.get("sezioni"))
        corpus.append(md)
        direttive = leggi_direttive(md)
        h1 = re.search(r"^#\s+(.*?)\s*$", md, re.M)
        d = direttive.get(norma(h1.group(1))) if h1 else None
        n = re.search(r"-DEF-(\d+)", f.name)
        nome = re.search(r"^# (?:ARC-\d+ · )?DEFINITIVO #\d+ — (.+)$", md, re.M)
        fuori[titolo] = Capitolo(
            titolo, breve=d.breve if d else "", master=int(n.group(1)) if n else 0,
            nome_master=titolo_del_master(nome.group(1)) if nome else "",
            lettera=titolo.startswith("✉"), detto=d.detto if d else "", file=f.stem,
            direttive=direttive)
    return fuori, "\n".join(corpus)


def applica(typ: str, man: dict, base: Path, elenco, radice: Path) -> Esito:
    """L'unico aggancio di `export_booklet_typst.sorgente`."""
    capitoli, corpus = _capitoli(man, base, elenco)
    # l'introduzione del manifest non è un capitolo, ma ha il suo titolo breve
    intro = man.get("intro_md")
    if intro and (base / intro).is_file():
        md = leggi_per_la_stampa(base / intro, capitoli_del_volume(base, man))
        capitoli[""] = Capitolo("", direttive=leggi_direttive(md))
        corpus += "\n" + md
    profondita = 1 if man.get("indice_profondita") == 1 else 2
    esito = applica_a(typ, capitoli, profondita, corpus,
                    romani=bool(man.get("pagine_nei_rimandi")))
    if esito.ambigui:
        righe = sorted({f"«{q}»: §{k} sta in " + " e in ".join(f"«{c}»" for c in dove)
                        for q, k, dove in esito.ambigui})
        raise RimandoAmbiguo("rimandi ambigui, aggiungi <!-- rimandi: master N --> sotto il titolo "
                             "della sezione:\n  " + "\n  ".join(righe))

    percorso = "/" + TYP.relative_to(radice).as_posix()
    testa = (f'#import "{percorso}": rs-pag, rs-p, rs-num, rs-indice\n'
             f"#show outline: _ => rs-indice(creature: {'true' if profondita >= 2 else 'false'})")
    esito.typ = esito.typ.replace("#show: libro.with(", testa + "\n#show: libro.with(", 1)
    return esito


def riassunto(esito: Esito) -> str:
    forme = " · ".join(f"{k}: {v}" for k, v in sorted(esito.forme.items()))
    ripieghi = ", ".join(f"§{k}→§{v}" for k, v in sorted(esito.ripieghi.items()))
    return f"rimandi convertiti — {forme or 'nessuno'}" + (f" · ripieghi: {ripieghi}" if ripieghi else "")
