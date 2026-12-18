#!/usr/bin/env python3
"""export_booklet_typst.py — l'edizione da stampa: UN volume, segnalibri veri (ADR-0020).

`export_booklet_pdf.py` stampa con Chromium e produce **un PDF per scheda**: va
benissimo per mandare una pagina a un giocatore, ma il browser impagina pagine
web, non libri — niente controllo su vedove e orfane, niente crenatura fine,
niente indice cliccabile degno, e i font restano quelli di sistema.

Questo esportatore affianca quella catena **senza sostituirla**: legge lo stesso
manifest, converte i master markdown in sorgente Typst e produce **un volume
unico** con tipografia embedded (EB Garamond, Cinzel e Inconsolata — OFL, in
`scripts/fonts/`),
due colonne, fregi di capitolo e segnalibri PDF generati dagli heading.

    schermo  →  build_booklet_html.py  →  .html + .hb.md      (invariato)
    stampa   →  export_booklet_typst.py →  un PDF con indice   (questo)

**Le schede pregenerate non sono un capitolo.** Un capitolo di manuale si legge;
una scheda si tiene in mano per tre sessioni. Un capitolo del manifest marcato
`"layout": "schede"` viene quindi impaginato con `typst/scheda-pg.typ`: **una
pagina A4 per personaggio**, fascia alta col ritratto, pannello sinistro con chi
sei, pannello destro con lo statblocco, e in fondo «come si gioca in un minuto».
I dati arrivano dagli stessi master markdown del tavolo (ADR-0003) — nessuna
copia dei numeri da qualche parte, quindi nessuna copia che possa restare
vecchia.

Uso:
    python3 scripts/export_booklet_typst.py MANIFEST.json            # solo pagine ✉ player
    python3 scripts/export_booklet_typst.py MANIFEST.json --all      # tutto, DM incluso
    python3 scripts/export_booklet_typst.py MANIFEST.json --keep-typ # conserva il sorgente .typ
    python3 scripts/export_booklet_typst.py MANIFEST.json --list     # elenca i capitoli
    python3 scripts/export_booklet_typst.py MANIFEST.json --carta bianca  # senza fondo

Dipendenze: stdlib + il binario `typst` (https://github.com/typst/typst,
Apache 2.0). Se manca, lo script **dice come installarlo ed esce pulito**, senza
lasciare file a metà: la catena HTML continua a funzionare da sola.

Rigenera l'esemplare con:
    python3 scripts/export_booklet_typst.py \\
        10-stand-alone/Il-Drappo-di-Tarsilia/homebrew/DRAPPO-BOOKLET-DM.manifest.json --all

Exit code: 0 = ok · 1 = binario assente o compilazione fallita · 2 = uso errato.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dmcore import chi_si_incontra  # noqa: E402
from dmcore.testo import (  # noqa: E402
    capitoli_del_volume, con_apertura, con_chiusura, fondi_contratto_e_scheda, leggi_per_la_stampa, piega_ascii, sigle_d_appendice, slug, togli_storico, traduci_rimandi,
)
from dmcore.schede import Scheda, SchedaError, leggi_schede  # noqa: E402
from dmcore import carte_tavolo  # noqa: E402
from dmcore.statblock import (  # noqa: E402
    StatblockError, accosta_parte_leggibile, etichetta_gs, caratteristiche, ingombro, leggi as leggi_statblocco,
    sezioni_leggibili, senza_caratteristiche,
)

import binari  # noqa: E402  (accanto a questo file)
import typst_motore  # noqa: E402  (ADR-0116: PyPI, ripiego la CLI)
from dmcore import sistemi as _SIS  # noqa: E402

#: Le sigle del riquadro dal plugin del sistema del booklet (ADR-0111, L7);
#: `main()` le rilegge per il manifest, qui vale il predefinito.
ET: dict[str, str] = _SIS.etichette()


def _etichette_per(manifest_path: Path) -> None:
    global ET
    ET = _SIS.etichette(_SIS.sistema_di(manifest_path.resolve()))

ROOT = Path(__file__).resolve().parent.parent
TEMA = ROOT / "scripts" / "typst" / "tema-rumblingstone.typ"
SCHEDA_PG = ROOT / "scripts" / "typst" / "scheda-pg.typ"
CARTE_TAVOLO = ROOT / "scripts" / "typst" / "carte-tavolo.typ"
# Pacchetti Typst vendorizzati (ADR-0026): la build non scarica niente. Senza
# questo percorso `@preview/...` andrebbe a packages.typst.org, e una build che
# dipende dalla rete non e' riproducibile — ne' compilabile offline.
PACCHETTI = ROOT / "scripts" / "typst" / "packages"
FONTS = ROOT / "scripts" / "fonts"
#: PDF/A-2a (ISO 19005-2, livello «a»: archiviazione e struttura), insieme a
#: PDF/UA-1. È il PDF/A più alto che si combina con PDF/UA-1: A-4 chiede PDF 2.0,
#: UA-1 PDF 1.7 (ADR-0131).
PDFA = "a-2a"



def typ_path(p: Path) -> str:
    """Con `--root`, in Typst i percorsi assoluti sono RELATIVI ALLA RADICE.

    Passare il percorso del filesystem fa cercare `/home/...` dentro la radice e
    fallisce: è l'errore che si prende chiunque monti Typst la prima volta.
    """
    return "/" + p.resolve().relative_to(ROOT).as_posix()


# ── immagini ─────────────────────────────────────────────────────────────────
# Un'immagine larga dentro una colonna da 8 cm non è un'immagine: è un
# francobollo. La regola è la stessa delle tabelle larghe — se è orizzontale
# scavalca le due colonne — e per applicarla serve sapere quanto è larga
# davvero. Si legge dall'intestazione del file, senza dipendenze.

def dimensioni(f: Path) -> tuple[int, int] | None:
    """(larghezza, altezza) in pixel per PNG/JPEG, in unità utente per SVG."""
    try:
        testa = f.read_bytes()[:4096]
    except OSError:
        return None
    if testa[:8] == b"\x89PNG\r\n\x1a\n" and testa[12:16] == b"IHDR":
        return int.from_bytes(testa[16:20], "big"), int.from_bytes(testa[20:24], "big")
    if testa[:2] == b"\xff\xd8":
        dati = f.read_bytes()
        i = 2
        while i < len(dati) - 9:
            if dati[i] != 0xFF:
                i += 1
                continue
            marcatore = dati[i + 1]
            if 0xC0 <= marcatore <= 0xCF and marcatore not in (0xC4, 0xC8, 0xCC):
                return (int.from_bytes(dati[i + 7:i + 9], "big"),
                        int.from_bytes(dati[i + 5:i + 7], "big"))
            i += 2 + int.from_bytes(dati[i + 2:i + 4], "big")
        return None
    if b"<svg" in testa:
        vb = re.search(rb'viewBox\s*=\s*"([-\d.\s]+)"', testa)
        if vb:
            n = vb.group(1).split()
            if len(n) == 4:
                return int(float(n[2])), int(float(n[3]))
        w = re.search(rb'width\s*=\s*"(\d+)', testa)
        h = re.search(rb'height\s*=\s*"(\d+)', testa)
        if w and h:
            return int(w.group(1)), int(h.group(1))
    return None


def figura(alt: str, src: str, base: Path, pagina: bool = False) -> str:
    """`![alt](src)` → `#figura(...)`, con l'avviso se il file non c'è.

    Prima di questa funzione la sintassi cadeva nella regola dei link e
    l'immagine finiva stampata come **il testo dell'alt preceduto da `!`**:
    nel booklet del Palio erano tredici righe («!Stemma Oca», «!Piazza del
    Palio»…). Un buco silenzioso in un volume da stampa è peggio di un errore.
    """
    if re.match(r"^[a-z]+://", src):
        print(f"  ⚠ immagine remota ignorata (serve un file nel repo): {src}", file=sys.stderr)
        return ""
    f = (base / src).resolve()
    if not f.is_file():
        print(f"  ⚠ immagine mancante: {src}", file=sys.stderr)
        return ("#block(width: 100%, inset: 8pt, stroke: (dash: \"dashed\", paint: rgb(\"#b9a789\")))"
                f"[#align(center)[#text(size: 8pt, fill: rgb(\"#7d2b1f\"))[immagine mancante: {inline(src)}]]]")
    try:
        dentro = typ_path(f)
    except ValueError:
        # Con `--root`, Typst vede SOLO ciò che sta sotto la radice: un master
        # che punta fuori dal repo non è un caso da gestire, è un master da
        # correggere.
        print(f"  ⚠ immagine fuori dalla radice del repo, non stampabile: {src}", file=sys.stderr)
        return ""
    d = dimensioni(f)
    larga = bool(d) and d[0] >= d[1] * 1.25
    voci = [json.dumps(dentro, ensure_ascii=False)]
    if alt.strip():
        voci.append(f"didascalia: [{inline(alt)}]")
        voci.append(f"alt: {json.dumps(alt, ensure_ascii=False)}")
    if pagina:
        # Dentro una pagina a una colonna l'immagine è la pagina: una mappa
        # verticale a tutta larghezza è più alta del foglio, e Typst la faceva
        # uscire dal bordo alto col suo titolo (M7-C, 2026-09-25).
        voci.append("pagina: true")
    elif larga:
        voci.append("larga: true")
    return "#figura(" + ", ".join(voci) + ")"


# ── markdown → Typst ─────────────────────────────────────────────────────────
# Copre il sottoinsieme che i master del repo usano davvero. Ogni caso in più va
# aggiunto QUI e non nel .typ generato, che è un artefatto.

# `~` in Typst è uno spazio unificatore e `[` `]` delimitano il contenuto: se non
# si scappano, `+ ~200 mo` si stampa «+  200 mo» — il numero resta, la tilde
# sparisce, e nessuno se ne accorge finché non lo legge un giocatore.
_SPECIALI = ("\\", "#", "$", "@", "<", ">", "*", "_", "`", "[", "]", "~")


def _esc(s: str) -> str:
    for ch in _SPECIALI:
        s = s.replace(ch, f"\x00{ord(ch)}\x00")
    return s


def _unesc(s: str) -> str:
    return re.sub(r"\x00(\d+)\x00", lambda m: "\\" + chr(int(m.group(1))), s)


# L'enfasi non si fa con una regex: si fa con una pila.
#
# Due difetti veri, tutti e due trovati compilando i booklet della campagna:
#
#   * `**Seggio**/Deputazione` — grassetto attaccato a una barra — usciva come
#     `*Seggio*/Deputazione` e Typst rispondeva «unclosed delimiter»: la
#     chiusura abbreviata dipende dal carattere che segue. Perciò l'enfasi
#     esce come `#strong[...]` / `#emph[...]`, che non ha delimitatori da
#     indovinare;
#   * `*testo **(nota.)***` — corsivo che contiene un grassetto e chiude tutto
#     insieme — la regex lo spezzava lasciando un asterisco orfano DENTRO il
#     grassetto, e l'errore usciva trecento righe più in basso.
#
# La pila regge la nidificazione perché è la stessa cosa che fa un parser
# markdown: un marcatore chiude se quel tipo è già aperto, altrimenti apre.
# Un asterisco che non può fare né l'uno né l'altro (spazio da entrambi i
# lati, «3 * 4») resta un asterisco.

_APRE = {"strong": "#strong[", "emph": "#emph["}


def _marcatore(n: int, pila: list[str]) -> str:
    voluti = {1: ["emph"], 2: ["strong"], 3: ["strong", "emph"]}[n]
    if all(v in pila for v in voluti):
        limite = min(pila.index(v) for v in voluti)
        quante = len(pila) - limite
        del pila[limite:]
        return "]" * quante
    fuori = []
    for v in voluti:
        if v not in pila:
            pila.append(v)
            fuori.append(_APRE[v])
    return "".join(fuori)


def _inline(s: str) -> str:
    fuori: list[str] = []
    pila: list[str] = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == "`":
            j = s.find("`", i + 1)
            if j != -1:
                testo = s[i + 1:j].replace("\\", "\\\\").replace('"', '\\"')
                fuori.append(f'#raw("{testo}")')
                i = j + 1
                # `#raw(...);`: il punto e virgola chiude l'espressione e non
                # si stampa (giro del 2026-11-12, Scena 10: «CA 28 costa −2»)
                if i < len(s) and s[i] == ";":
                    fuori.append("\\;")
                    i += 1
                continue
        if c == "*":
            n = 0
            while i + n < len(s) and s[i + n] == "*":
                n += 1
            n = min(n, 3)
            voluti = {1: ["emph"], 2: ["strong"], 3: ["strong", "emph"]}[n]
            prec = s[i - 1] if i else " "
            succ = s[i + n] if i + n < len(s) else " "
            if prec not in " \t" and any(v in pila for v in voluti):
                fuori.append(_marcatore(n, pila))
            elif succ not in " \t":
                fuori.append(_marcatore(n, pila))
            else:
                fuori.append(_esc("*" * n))
            i += n
            # `#strong[...];`: lo stesso punto e virgola mangiato
            if fuori[-1].endswith("]") and i < len(s) and s[i] == ";":
                fuori.append("\\;")
                i += 1
            continue
        fuori.append(_esc(c))
        i += 1
    fuori.append("]" * len(pila))
    return "".join(fuori)


# I rimandi a un capitolo del volume con il numero di pagina (ADR-0144): il
# manifest lo chiede con `"pagine_nei_rimandi": true`. Il numero lo calcola
# Typst (`rif-pagina` nel tema), qui si marca solo dove va.
_ROM = r"(?P<rom>[IVXLC]+)\b"
_CHIAVE = (r"(?P<key>§\d+(?:\.\d+)?(?:-(?:bis|ter))?|Scen[ae]\s+\d+(?:\s*(?:e|-|–)\s*\d+)?"
           r"|[Aa]ppendice\s+[A-Z](?:\.\d+)?|«[^»\n]{3,60}»)")
_RIF_CAPITOLO = re.compile(
    r"(?<![\w])(?:capp?\.|capitol[oi])\s+" + _ROM + r"(?:,?\s+" + _CHIAVE + r"(?![\w-]))?")
_RIF_CAPITOLO_DOPO = re.compile(
    r"(?<![\w§])" + _CHIAVE.replace("key", "key2") + r"\s+(?:del|di)\s+(?:capp?\.|capitolo)\s+" + _ROM)


_RIF_SCHEDA_IN_CAPITOLO = re.compile(
    r"Scheda d'entrata — (?P<nome>[^,\]\n]+?), in breve\][^\n]{0,60}?nel capitolo " + _ROM + r"(?!#rif)")
_RIF_MAPPA_IN_CAPITOLO = re.compile(r"[Mm]appa [A-Z0-9-]+ è nel capitolo " + _ROM + r"(?!#rif)")
_RIF_ROMANO_NUDO = re.compile(
    r"(?:(?<=\()|(?<=; ))" + _ROM + r"(?:,\s+" + _CHIAVE + r")?(?=[;),])")
_SIGLA_A = re.compile(r"(?<![\w.§-])(?P<sigla>A\.\d+(?:-bis)?)(?![\w-]|\.\d|#rif)")


def _parola_del_nome(nome: str) -> str:
    """La parola che cerca la scheda: «Re Thorek I» → «Re Thorek», «Balvar Fuocospento» → «Balvar».

    >>> _parola_del_nome("Re Thorek I"), _parola_del_nome("Zog'tar Deatheye")
    ('Re Thorek', "Zog'tar")
    """
    parole = nome.split()
    k = 1
    while k < len(parole) and len(" ".join(parole[:k])) < 4:
        k += 1
    return " ".join(parole[:k])


def _chiave_del_titolo(k: str) -> str:
    """«Scene 7 e 8» → «SCENA 7», «Appendice C.2» → «C.2», ««La scheda»» → «La scheda».

    >>> [_chiave_del_titolo(k) for k in ("Scene 7 e 8", "Appendice C.2", "«La scheda da tavolo»", "§2-bis")]
    ['SCENA 7', 'C.2', 'La scheda da tavolo', '§2-bis']
    """
    k = re.sub(r"\s+", " ", k.strip())
    if m := re.match(r"[Ss]cen[ae] (\d+)", k):
        return f"SCENA {m.group(1)}"
    if m := re.match(r"[Aa]ppendice ([A-Z](?:\.\d+)?)", k):
        return m.group(1)
    return k.strip("«»")


def numera_rimandi(typ: str, romani: bool = False) -> str:
    """Dietro ogni «cap. V Scena 6» il segno che Typst riempie con «, p. 50».

    Fuori dai blocchi di codice e dalle stringhe (una virgoletta aperta sulla
    riga vuol dire che il rimando sta in un argomento, non nel testo).

    >>> numera_rimandi('vedi cap. V Scena 6, poi il §13 del capitolo III.')
    'vedi cap. V Scena 6#rif-pagina("V", "SCENA 6");, poi il §13 del capitolo III#rif-pagina("III", "§13");.'
    >>> numera_rimandi('#f(nota: "cap. V")')
    '#f(nota: "cap. V")'
    >>> numera_rimandi('statistiche in A.6, e')
    'statistiche in A.6#rif-pagina("", "A.6");, e'
    >>> numera_rimandi('(V, Scene 7 e 8): solo se (I, Atto I; III).', romani=True)
    '(V, Scene 7 e 8#rif-pagina("V", "SCENA 7");): solo se (I#rif-pagina("I", "");, Atto I; III#rif-pagina("III", "");).'
    """
    def dentro_stringa(riga_prima: str) -> bool:
        return (riga_prima.count('"') - riga_prima.count('\\"')) % 2 == 1

    def segna(m: "re.Match", rom: str, key: str) -> str:
        riga = m.string[m.string.rfind("\n", 0, m.start()) + 1:m.start()]
        if dentro_stringa(riga) or re.search(r"[#@]\w*$", riga):
            return m.group(0)
        chiave = _chiave_del_titolo(key) if key else ""
        return f"{m.group(0)}#rif-pagina({json.dumps(rom)}, {json.dumps(chiave, ensure_ascii=False)});"

    pezzi = re.split(r"(```.*?```)", typ, flags=re.S)
    for i in range(0, len(pezzi), 2):
        # le righe che scrive chi_si_incontra: la scheda di una persona e la
        # mappa stanno in un punto preciso del capitolo, non alla sua apertura
        t = _RIF_SCHEDA_IN_CAPITOLO.sub(
            lambda m: segna(m, m.group("rom"), "?" + _parola_del_nome(m.group("nome"))), pezzi[i])
        t = _RIF_MAPPA_IN_CAPITOLO.sub(lambda m: segna(m, m.group("rom"), "?mappe"), t)
        t = _RIF_CAPITOLO_DOPO.sub(lambda m: segna(m, m.group("rom"), m.group("key2")), t)
        # quel che è già segnato non si risegna: il primo giro lascia «#rif-pagina»
        t = re.sub(r"(" + _RIF_CAPITOLO.pattern + r")(?!#rif-pagina)",
                   lambda m: segna(m, m.group("rom"), m.group("key") or ""), t)
        if romani:
            t = _RIF_ROMANO_NUDO.sub(lambda m: segna(m, m.group("rom"), m.group("key") or ""), t)
        # «appendice delle mappe, in fondo» (sigle_d_appendice): la pagina dell'appendice
        t = re.sub(r"appendice delle (mappe|creature),? in fondo(?!#rif)",
                   lambda m: segna(m, "", f"Appendice: le {m.group(1)}"), t)
        # «statistiche in A.6»: la sigla d'appendice senza capitolo (non nei titoli)
        t = "\n".join(r if r.lstrip().startswith("=") else
                      _SIGLA_A.sub(lambda m: segna(m, "", m.group("sigla")), r)
                      for r in t.split("\n"))
        pezzi[i] = t
    return "".join(pezzi)


# basename del master → etichetta Typst del suo capitolo. Lo riempie
# `sorgente()` prima di convertire: serve a trasformare un rimando fra due
# capitoli DELLO STESSO volume in un salto cliccabile. In un PDF di sessanta
# pagine un rimando che non si clicca è un rimando che nessuno segue.
RIMANDI: dict[str, str] = {}


def _link(testo: str, bersaglio: str) -> str:
    """Un `[testo](bersaglio)`: link interno se il bersaglio è nel volume."""
    file = bersaglio.split("#")[0].split("/")[-1]
    et = RIMANDI.get(file)
    if et:
        return f"#link(<{et}>)[{_unesc(_inline(testo))}]"
    return _inline(testo)


_ENTITA = {"&nbsp;": "\u00a0", "&amp;": "&", "&lt;": "<", "&gt;": ">",
           "&quot;": '"', "&#39;": "'", "&mdash;": "\u2014", "&ndash;": "\u2013"}


def inline(s: str) -> str:
    """Grassetto, corsivo, codice e link, nell'ordine che evita le collisioni."""
    # I master usano qualche entità HTML (il &nbsp; per non spezzare «+7 (1d8)»):
    # in HTML si risolvono da sole, in Typst finirebbero STAMPATE LETTERALI.
    for ent, ch in _ENTITA.items():
        s = s.replace(ent, ch)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: _link(m.group(1), m.group(2)), s)
    out = _unesc(_inline(s))
    # In Typst certi segni hanno un senso solo A INIZIO riga: «= » apre un
    # titolo, «- » e «+ » una lista, «/ » un termine da definire. Dentro una
    # cella il contenuto comincia una riga nuova, e «| **La leva** | = suo
    # nipote |» (ARC07-DEF-4 §4-ter) diventava un TITOLO: un segnalibro spurio
    # nel PDF, a pagina 58. Una barra rovescia davanti lo fa tornare testo.
    if _STRUTTURA_A_INIZIO.match(out):
        out = "\\" + out
    return _RIGA_DA_COMPILARE.sub(_spezzabile, out)


# Una riga da compilare («Cosa taglierei: ______») è una parola sola per chi
# impagina: non va a capo, esce dalla colonna e si stampa sopra quella accanto
# (le schede di feedback del Drappo, 2026-09-25). Tiene la lunghezza che le ha
# dato l'autore, ma ogni otto trattini ha un punto dove può andare a capo. Si
# fa qui e non nel tema, perché una regola del tema toccherebbe anche le mappe
# ASCII, dove un punto di rottura in più è proprio il difetto da evitare.
_RIGA_DA_COMPILARE = re.compile(r"(?:\\_){9,}")


def _spezzabile(m: "re.Match[str]") -> str:
    n = len(m.group(0)) // 2
    return "\u200b".join("\\_" * min(8, n - k) for k in range(0, n, 8))


def _testo_semplice(s: str) -> str:
    """Un titolo markdown come testo piano: niente asterischi, backtick né link."""
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)
    return re.sub(r"[*_`]", "", s).strip()


_STRUTTURA_A_INIZIO = re.compile(r"(=+|[-+/])(\s|$)")


def _celle(riga: str) -> list[str]:
    return [c.strip() for c in riga.strip().strip("|").split("|")]


_BLOCCO = re.compile(r"^(#{1,4}\s|\s*>|---+\s*$|\s*[-*]\s+|\s*\d+\.\s+|\s*\||```|!\[|§§HB-|<!--)")


_IMG = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")

# Due direttive d'impaginazione, scritte come commenti perché la catena HTML le
# ignori: `<!-- pagina: una-colonna -->` … `<!-- /pagina -->` mette quello che
# sta in mezzo su pagine A4 a una colonna (appendici, statistiche, mappe), e
# `<!-- nuova-pagina -->` va a capo pagina. Ogni altro commento si butta.
_COMMENTO = re.compile(r"<!--.*?-->", re.S)
_DIRETTIVA = re.compile(r"<!--\s*(pagina:\s*una-colonna|/pagina|nuova-pagina|tabella:\s*(?:larga|colonna))\s*-->")

# Una griglia a spaziatura fissa (mappa ASCII, schema, statblocco preformattato)
# che va a capo non è più una mappa: è una fila di simboli. Nel volume della
# serata (2026-09-25) le due mappe della Sala di `DEF-2`, larghe 72 celle, sono
# uscite a brandelli in una colonna che ne tiene 48. Una colonna del corpo a
# 9 pt Inconsolata è larga 217,7 pt, e una cella 4,5 pt: da qui il 48. Un emoji
# nel carattere di ripiego occupa due celle e mezza, misurato sullo stesso PDF.
CELLE_COLONNA = 48
# Una pagina A4 a una colonna è larga 17,5 cm, cioè 496 pt: 110 celle a 9 pt.
# Oltre, la griglia scende di corpo; e sotto i 5,5 pt una mappa non si legge.
CELLE_PAGINA = 110


def larghezza_visiva(riga: str) -> float:
    """Le celle che una riga occupa in monospazio; un emoji ne vale 2,5."""
    n = 0.0
    for ch in riga:
        if unicodedata.combining(ch) or ch in "\ufe0f\ufe0e\u200d":
            continue
        n += 2.5 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
    return n


def _orizzontale(f: Path) -> bool:
    """La stessa soglia di `figura()`: larga almeno 1,25 volte l'altezza."""
    d = dimensioni(f.resolve()) if f.is_file() else None
    return bool(d) and d[0] >= d[1] * 1.25


# Ciò che, risalendo dalla mappa al suo titolo, non è più testo della sezione.
_NON_TESTO = ("#page", "#griglia", "#figura", "#tabella", "#statblocco", "#pagebreak", "  [")


# Uno schema o un comando più largo della colonna non è una mappa: scende di
# corpo fino a 5,5 pt dentro la colonna, e sotto quel corpo (78 celle) scavalca
# le due colonne come una tabella larga. Una pagina A4 per una riga di `bash`
# lascerebbe mezza colonna vuota.
CELLE_COLONNA_MINIMO = 78
RIGHE_FLOTTANTE = 40
# Una tabella da quattro colonne in su scavalca le due colonne come float, e un
# float non si spezza. Misurato sui volumi del repo il 2026-09-25: le tabelle da
# 18 e 20 righe del Drappo stanno in una pagina, quella da 48 dell'Abbazia no e
# si stampava sopra se stessa. Oltre questa soglia va su una pagina A4 a una
# colonna, dove scorre e si spezza come il testo.
RIGHE_TABELLA_FLOTTANTE = 30


def e_griglia_mappa(blocco: list[str], titolo: str = "") -> bool:
    """Un blocco preformattato è una mappa se lo dice il titolo o se ne ha la forma.

    La forma: la bussola del contratto (`@north`), l'intestazione delle colonne
    (`COL →`), una legenda, o almeno tre righe con cinque simboli di griglia.
    """
    if re.search(r"\bmapp[ae]\b|\bpianta\b|\bgriglia\b|\bbattle ?map\b", titolo, re.I):
        return True
    testo = "\n".join(blocco)
    if "@north" in testo or "LEGENDA" in testo or re.search(r"^\s*COL\s*→", testo, re.M):
        return True
    fitte = sum(1 for r in blocco if sum(unicodedata.east_asian_width(c) in ("W", "F") for c in r) >= 5)
    return fitte >= 3


def e_mappa(alt: str, src: str) -> bool:
    """Un'immagine è una mappa se sta in `Mappe/`, se è un render di mappa o se lo dice l'alt."""
    return bool(re.search(r"(^|/)Mappe/|_map\d|\bmapp[ae]\b|\bpianta\b", f"{src} {alt}", re.I))


# I prop sono sorgenti HOMEBREWERY (.hb.md): usano una sintassi a blocchi che il
# loro editor interpreta e che qui finirebbe STAMPATA LETTERALE — «{{descriptive»,
# «{{note», «{{margin-top:60px}}» in mezzo al testo del contratto. Si traduce nei
# due blocchi del tema che hanno un senso, e si butta quando è solo impaginazione
# di quell'editor.
_HB_APRE = re.compile(r"^\{\{(descriptive|note|footnote|pageNumber|margin-top|wide|column)\b([^}]*)\}?\s*$")
_HB_INLINE = re.compile(r"\{\{[^{}\n]*\}\}")


def _spoglia_homebrewery(righe: list[str]) -> list[str]:
    """Toglie l'impaginazione dell'editor e converte i due blocchi che hanno senso."""
    fuori, pila = [], []
    for ln in righe:
        s = ln.strip()
        # ⚠️ Le righe AUTO-CHIUSE — «{{margin-top:60px}}», «{{pageNumber,auto}}» —
        # non aprono niente: sono impaginazione dell'editor e si buttano. Metterle
        # sulla pila lascia un blocco aperto e Typst muore con «unclosed delimiter».
        if s.startswith("{{") and s.endswith("}}"):
            continue
        m = _HB_APRE.match(s)
        if m:
            tipo = m.group(1)
            if tipo in ("descriptive", "note"):
                fuori.append("§§HB-APRE§§" + tipo)
                pila.append(tipo)
            else:
                pila.append("scarta")        # margin-top, pageNumber, footnote…
            continue
        if s == "}}":
            if pila:
                t = pila.pop()
                if t in ("descriptive", "note"):
                    fuori.append("§§HB-CHIUDE§§")
            continue
        fuori.append(_HB_INLINE.sub("", ln))
    return fuori


def md_to_typ(md: str, base: Path | None = None, capolettera: bool = False) -> str:
    """Il sottoinsieme di markdown che i master usano davvero → sorgente Typst.

    `base` accende le immagini (senza, restano testo: è il caso delle schede,
    dove il ritratto arriva per un'altra strada). `capolettera` mette il
    versale d'apertura sul primo paragrafo vero del capitolo.
    """
    md = accosta_parte_leggibile(md)      # la scheda è un riquadro solo (ADR-0105)
    # Un'immagine in mezzo a una riga di testo diventa una riga sua: il resto
    # del convertitore lavora per blocchi, e una figura non è un blocco inline.
    if base is not None:
        md = "\n".join(
            _IMG.sub(lambda m: "\n" + m.group(0) + "\n", ln) if _IMG.search(ln) else ln
            for ln in md.split("\n")
        )
    # La storia delle scelte (blocchi `<!-- storico -->` e attribuzioni come
    # «[CANONE — DM 2026-07-31]») resta nel sorgente e non va in stampa. Prima
    # dei commenti: i marcatori sono commenti, e il testo fra i due non lo è.
    md = togli_storico(md)
    # I commenti HTML non sono testo: la catena HTML li toglie, questa li
    # stampava letterali («<!-- … -->» in mezzo alla pagina). Restano solo le
    # direttive d'impaginazione, che diventano pagine a una colonna.
    md = _COMMENTO.sub(lambda m: m.group(0) if _DIRETTIVA.fullmatch(m.group(0)) else "", md)
    righe = _spoglia_homebrewery(md.split("\n"))
    primo_paragrafo = None
    ultimo_titolo = ""
    out: list[str] = []
    aperte = 0
    # Livello del titolo che ha aperto una pagina A4 AUTOMATICA (una mappa che
    # non entrava in colonna): la pagina si chiude al prossimo titolo di pari
    # livello o superiore, cioè quando finisce la sezione della mappa.
    auto: int | None = None
    forza_tabella: str | None = None
    i = 0

    def _su_a4(cosa: str = "una griglia o una mappa più larga della colonna") -> None:
        """Apre una pagina A4 a una colonna e ci porta dentro il titolo della mappa.

        Si risale fino al titolo più alto fra gli ultimi otto pezzi, purché in
        mezzo ci sia solo testo: un titolo lasciato in fondo alla colonna, con
        la sua mappa sulla pagina dopo, è il difetto che si nota per primo.
        """
        nonlocal aperte, auto
        k, livello = len(out), 4
        j = len(out) - 1
        while j >= 0 and len(out) - j <= 8:
            s = out[j]
            if s.startswith("="):
                k, livello = j, len(s) - len(s.lstrip("="))
            elif s in ("]", ")", "#leggi[", "#nota[") or s.startswith(_NON_TESTO):
                break
            j -= 1
        # Il fregio prima del titolo resta nella colonna: chiude la sezione di prima.
        out.insert(k, "#page(columns: 1)[")
        aperte += 1
        auto = livello
        print(f"  · {cosa} va su una pagina A4: "
              f"«{ultimo_titolo or 'senza titolo'}»", file=sys.stderr)

    while i < len(righe):
        ln = righe[i]

        d = _DIRETTIVA.fullmatch(ln.strip())
        if d:
            if d.group(1).startswith("tabella"):
                # vale per la prima tabella che segue: `larga` la fa scavalcare
                # le due colonne, `colonna` la tiene dentro anche se la misura
                # direbbe il contrario
                forza_tabella = "true" if d.group(1).endswith("larga") else "false"
            elif d.group(1) == "nuova-pagina":
                out.append("#pagebreak(weak: true)")
            elif d.group(1) == "/pagina":
                if aperte:
                    out.append("]")
                    aperte -= 1
                auto = None
            elif not aperte:
                out.append("#page(columns: 1)[")
                aperte += 1
            else:
                auto = None                  # la pagina automatica diventa esplicita
            i += 1
            continue

        if ln.strip().startswith("```"):               # blocco di codice
            recinto = ln.strip()
            i += 1
            blocco = []
            while i < len(righe) and not righe[i].strip().startswith("```"):
                blocco.append(righe[i])
                i += 1
            i += 1
            if recinto == "```statblocco":
                # Il blocco statistiche non è codice: è un riquadro (ADR-0021).
                # Stamparlo come `raw` vorrebbe dire mettere in un manuale la
                # forma-dato invece del mostro.
                # Le righe di ADR-0091 che lo seguono entrano nello stesso
                # riquadro, come fasce (ADR-0105): la scheda è una.
                sezioni, i = sezioni_leggibili(righe, i)
                out.append(statblocco_typ("\n".join(blocco), ultimo_titolo, sezioni))
                continue
            celle = max((larghezza_visiva(r) for r in blocco), default=0)
            larga = False
            if not aperte and celle > CELLE_COLONNA:
                if e_griglia_mappa(blocco, ultimo_titolo) or (
                        celle > CELLE_COLONNA_MINIMO and len(blocco) > RIGHE_FLOTTANTE):
                    _su_a4()
                elif celle > CELLE_COLONNA_MINIMO:
                    larga = True
            if celle > CELLE_PAGINA:
                print(f"  ⚠ una griglia larga {celle:g} celle scende sotto i 9 pt anche su A4 "
                      f"(«{ultimo_titolo or 'senza titolo'}»): accorcia le annotazioni a "
                      f"{CELLE_PAGINA} celle", file=sys.stderr)
            testo = "\n".join(blocco).replace("`", "\u0060")
            out.append("#griglia(" + json.dumps(testo, ensure_ascii=False)
                       + (", larga: true" if larga else "") + ")")
            continue

        if ln.strip().startswith("|") and i + 1 < len(righe) and re.match(
            r"^\s*\|[\s:|-]+\|\s*$", righe[i + 1]
        ):
            testa = _celle(ln)
            i += 2
            corpo = []
            while i < len(righe) and righe[i].strip().startswith("|"):
                corpo.append(_celle(righe[i]))
                i += 1
            n = len(testa)
            if n >= 4 and len(corpo) > RIGHE_TABELLA_FLOTTANTE and not aperte:
                _su_a4(f"una tabella da {len(corpo)} righe, troppo alta per scavalcare le colonne,")
            forza = f" larga: {forza_tabella}," if forza_tabella else ""
            if ultimo_titolo:
                forza += " sezione: " + json.dumps(_testo_semplice(ultimo_titolo), ensure_ascii=False) + ","
            forza_tabella = None
            out.append(f"#tabella({n}, pagina: true," if aperte else f"#tabella({n},{forza}")
            out += [f"  [*{inline(h)}*]," if h.strip() else "  []," for h in testa]
            for r in corpo:
                out += [f"  [{inline(c)}]," for c in (r + [""] * n)[:n]]
            out.append(")")
            continue

        # Read-aloud o nota di regia. Anche rientrata: sotto una voce d'elenco
        # la citazione sta a due o tre spazi, e riconoscerla solo a inizio riga
        # stampava i `>` in mezzo alla frase (R-170, 38 nei PDF dell'arco 07).
        if ln.lstrip().startswith(">"):
            blocco, aloud = [], False
            while i < len(righe) and righe[i].lstrip().startswith(">"):
                t = righe[i].lstrip().lstrip(">").strip()
                if t.startswith("*") and not t.startswith("**"):
                    aloud = True
                blocco.append(t)
                i += 1
            testo = " ".join(x for x in blocco if x)
            out.append(("#leggi[" if aloud else "#nota[") + inline(testo) + "]")
            continue

        # I due blocchi Homebrewery sopravvissuti allo spogliatore diventano i
        # box del tema: `{{descriptive}}` è un read-aloud, `{{note}}` una nota.
        if ln.startswith("§§HB-APRE§§"):
            out.append("#leggi[" if ln.endswith("descriptive") else "#nota[")
            i += 1
            continue
        if ln.startswith("§§HB-CHIUDE§§"):
            out.append("]")
            i += 1
            continue

        m_img = _IMG.fullmatch(ln.strip())
        if m_img is not None and base is not None:
            if not aperte and e_mappa(m_img.group(1), m_img.group(2)) \
                    and not _orizzontale(base / m_img.group(2)):
                # Una mappa orizzontale scavalca già le due colonne; una
                # verticale, in una colonna da 8 cm, non si legge.
                _su_a4()
            fig = figura(m_img.group(1), m_img.group(2), base, pagina=aperte > 0)
            if fig:
                out.append(fig)
            i += 1
            continue

        if re.match(r"^#{1,4}\s", ln):
            lvl = len(ln) - len(ln.lstrip("#"))
            if auto is not None and lvl <= auto:
                out.append("]")
                aperte -= 1
                auto = None
            ultimo_titolo = re.sub(r"\s*\[[^\]]*\]\s*$", "", ln[lvl:].strip())
            out.append("=" * lvl + " " + inline(ln[lvl:].strip()))
        elif re.match(r"^---+\s*$", ln):
            out.append("#fregio()")
        elif re.match(r"^\s*[-*]\s+", ln) or re.match(r"^\s*\d+\.\s+", ln):
            # Anche la voce di elenco assorbe le righe di continuazione: nei
            # master vanno spesso a capo, e trattarle come paragrafi a sé
            # staccava la coda della frase dal suo punto elenco.
            segno = "-" if re.match(r"^\s*[-*]\s+", ln) else "+"
            voce = [re.sub(r"^\s*(?:[-*]|\d+\.)\s+", "", ln)]
            while i + 1 < len(righe) and righe[i + 1].strip() and not _BLOCCO.match(righe[i + 1]):
                i += 1
                voce.append(righe[i].strip())
            if segno == "+":
                # Ogni blocco che non è una voce (un riquadro, un paragrafo)
                # chiude l'elenco numerato di Typst, e la voce dopo ripartirebbe
                # da 1: allora porta il numero del sorgente (R-170, ERRATA-ARC08).
                prima = next((r for r in reversed(out) if r.strip()), "")
                numero = re.match(r"^\s*(\d+)\.", ln).group(1)
                if int(numero) > 1 and not re.match(r"^(?:\+|\d+\.) ", prima):
                    segno = numero + "."
            out.append(f"{segno} " + inline(" ".join(voce)))
        elif ln.strip() == "":
            out.append("")
        else:
            # Il paragrafo si accorpa PRIMA dell'inline: nei master il grassetto
            # va spesso a capo, e riga per riga risulterebbe sbilanciato — il
            # difetto si vede come `**testo**` stampato letterale.
            para = [ln]
            while i + 1 < len(righe) and righe[i + 1].strip() and not _BLOCCO.match(righe[i + 1]):
                i += 1
                para.append(righe[i])
            if primo_paragrafo is None:
                primo_paragrafo = len(out)
            out.append(inline(" ".join(x.strip() for x in para)))
        i += 1

    # Il versale d'apertura va sul primo paragrafo VERO del capitolo, e solo se
    # è abbastanza lungo da reggerlo: su due righe di cappello starebbe storto.
    if capolettera and primo_paragrafo is not None:
        testo = out[primo_paragrafo]
        if len(testo) >= 120 and testo[:1].isalpha():
            out[primo_paragrafo] = (
                "#capolettera(" + json.dumps(testo[0], ensure_ascii=False)
                + ", [" + testo[1:] + "])"
            )
    # Una pagina a una colonna lasciata aperta chiude col capitolo: Typst
    # altrimenti muore con «unclosed delimiter» in fondo al volume.
    out.extend("]" * aperte)
    return "\n".join(out)


def statblocco_typ(corpo: str, titolo_corrente: str = "", sezioni=()) -> str:
    """Un blocco ```statblocco → una chiamata a `#statblocco()` del tema.

    Se il blocco non si legge, il volume NON si costruisce a metà: si dice
    quale scheda è rotta. Un riquadro con dentro dei buchi al tavolo è peggio
    di un errore in compilazione.
    """
    try:
        sb = leggi_statblocco("```statblocco\n" + corpo + "\n```")
    except StatblockError as e:
        raise SchedaError(f"blocco statistiche non valido: {e}") from e
    if sb is None:
        return ""
    nome = sb.nome or titolo_corrente
    voci = [f"nome: {json.dumps(nome, ensure_ascii=False)}"]
    for chiave, valore in (
        ("tipo", sb.tipo), ("gs", etichetta_gs(sb.gs, ET["gs"])), ("iniziativa", sb.iniziativa),
        ("sensi", sb.sensi), ("pf", (sb.pf + (f" ({sb.pf_dado})" if sb.pf_dado else "")).strip()),
        ("velocita", sb.velocita), ("tattica", sb.tattica), ("fonte", sb.fonte),
        ("ingombro", ingombro(sb)),
    ):
        if valore:
            voci.append(f"{chiave}: [{inline(valore)}]")
    ca = sb.ca + (f", {sb.ca_dettaglio}" if sb.ca_dettaglio else "")
    if ca.strip():
        voci.append(f"ca: [{inline(ca)}]")
    if sb.ts:
        voci.append(f"ts: [{inline(sb.ts)}]")
    if sb.attributi:
        # Le schede scrivono «For 12 Des 14 Cos 16 …» senza virgole (94 su 99
        # il 2026-09-26): dividere sulle virgole dava una coppia sola,
        # («For», «12 Des 14 Cos 16 …»). Si prende sigla + valore, in
        # qualunque ordine, con «—» per la caratteristica che non c'è.
        coppie = [list(m) for m in re.findall(r"\b(For|Des|Cos|Int|Sag|Car)\b\.?\s*([+-]?\d+|—|-)",
                                              sb.attributi)] \
            or [c.strip().split(None, 1) for c in sb.attributi.split(",") if c.strip()]
        voci.append("attributi: (" + "".join(
            f"({json.dumps(k, ensure_ascii=False)}, {json.dumps(v, ensure_ascii=False)}), "
            for k, v in (c for c in coppie if len(c) == 2)) + ")")
    if sb.attacchi:
        voci.append("attacchi: (" + "".join(
            "(" + json.dumps(a.split(None, 1)[0], ensure_ascii=False) + ", ["
            + inline(a.split(None, 1)[1] if len(a.split(None, 1)) > 1 else "") + "]), "
            for a in sb.attacchi) + ")")
    if sb.voci:
        voci.append("voci: (" + "".join(
            "(" + json.dumps(v.split(":", 1)[0].strip(), ensure_ascii=False) + ", ["
            + inline(v.split(":", 1)[1].strip() if ":" in v else "") + "]), "
            for v in sb.voci) + ")")
    if sezioni:
        voci.append("sezioni: (" + "".join(
            f"{json.dumps(s.etichetta, ensure_ascii=False)}: "
            f"[{_sezione_typ(s, len(caratteristiche(sb.attributi)) == 6)}], "
            for s in sezioni) + ")")
    voci.append("etichette: (" + ", ".join(
        f"{k}: {json.dumps(ET[k], ensure_ascii=False)}"
        for k in ("ca", "pf", "ts", "vel", "iniziativa", "sensi")) + ")")
    return "#statblocco(\n  " + ",\n  ".join(voci) + ",\n)"


def _sezione_typ(s, con_griglia: bool) -> str:
    """Il contenuto di una fascia: la riga, poi le voci come elenco."""
    testo = s.testo
    if s.etichetta == "Statistiche" and con_griglia:
        testo = senza_caratteristiche(testo)
    pezzi = [inline(testo)] if testo else []
    if s.etichetta == "Iniziativa" and pezzi:
        pezzi[0] = f"*{ET['iniziativa']}* " + pezzi[0]    # la riga sotto il nome, senza fascia
    pezzi += ["- " + inline(v) for v in s.voci]
    return "\n".join(pezzi)


# ── le schede pregenerate ────────────────────────────────────────────────────
# Qui il convertitore generico non basta. Per mettere la CA in un riquadro, i sei
# attributi in una griglia e i legami in una colonna a parte bisogna sapere
# **quale numero è quale**: lo sa `dmcore.schede`, che legge i master. Questo
# pezzo traduce il risultato in una chiamata a `#scheda()` e nient'altro — la
# forma sta tutta in `typst/scheda-pg.typ`.

def _riga(md: str) -> str:
    """Un campo di prosa (anche andato a capo nel master) → contenuto Typst."""
    return "[" + inline(" ".join(md.split())) + "]"


def _blocco(md: str) -> str:
    """Un campo con struttura (gli slot degli incantesimi) → contenuto Typst."""
    return "[" + md_to_typ(md).strip() + "]"


def _str(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def _tuple_str(righe) -> str:
    """Array Typst di tuple di stringhe, con la virgola finale che serve a 1 solo elemento."""
    return "(" + "".join("(" + ", ".join(_str(x) for x in r) + "), " for r in righe) + ")"


def _tuple_corpo(righe, come=_riga) -> str:
    """Array Typst di tuple `(etichetta, contenuto)`."""
    return "(" + "".join(f"({_str(e)}, {come(c)}), " for e, c in righe) + ")"


def _scheda_typ(s: Scheda, indice: int, totale: int, piede: str) -> str:
    # L'equipaggiamento sta col background — è la roba che il personaggio ha
    # addosso, non un numero da consultare in combattimento. Tutto il resto
    # (talenti, abilità, incantesimi, capacità di classe) va nello statblocco.
    equip = s.voce("equipaggiamento")
    destra = [(v.etichetta, v.corpo) for v in s.voci if v is not equip]

    campi: list[str] = [
        f"nome: {_str(s.nome)}",
        f"ruolo: {_str(s.ruolo)}",
        f"numero: {_str(s.numero or str(indice))}",
        f"totale: {_str(str(totale))}",
        f"classe: {_str(s.classe)}",
        f"rapide: {_tuple_str(s.rapide)}",
        f"ca: {_str(s.ca)}",
        f"pf: {_str(s.pf)}",
        f"pf-dado: {_str(s.pf_dado)}",
        f"ts: {_tuple_str(s.ts)}",
        f"attributi: {_tuple_str(s.attributi)}",
        f"manovre: {_tuple_str(s.manovre)}",
        "attacchi: (" + "".join(
            f"({_riga(riga)}, {'true' if rientro else 'false'}), " for riga, rientro in s.attacchi
        ) + ")",
        f"destra: {_tuple_corpo(destra, _blocco)}",
        f"retro: {_tuple_corpo([(v.etichetta, v.corpo) for v in s.voci_retro])}",
        f"legami: {_tuple_corpo(s.legami)}",
        f"piede: {_str(piede)}",
    ]
    for chiave, valore, come in (
        ("occhiello", s.occhiello, _riga),
        ("ca-dettaglio", s.ca_dettaglio, _riga),
        ("ts-nota", s.ts_nota, _riga),
        ("ad-alta-voce", s.ad_alta_voce, _riga),
        ("equipaggiamento", equip.corpo if equip else "", _blocco),
        ("problema", s.problema, _riga),
        ("minuto", s.minuto, _riga),
    ):
        if valore.strip():
            campi.append(f"{chiave}: {come(valore)}")
    if s.ritratto is not None:
        campi.append(f"ritratto: {_str(typ_path(s.ritratto))}")

    return "#scheda(\n  " + ",\n  ".join(campi) + ",\n)"


def schede_di(cap: dict, base: Path, f: Path) -> list[tuple[str, str]]:
    """Le schede di un capitolo `"layout": "schede"`, una per elemento.

    Tenerle separate serve a `--per-scheda`: un PDF per giocatore si ottiene
    compilando **un sorgente che contiene solo quella scheda**, non ritagliando
    la pagina N dal volume. Il ritaglio per numero regge finché ogni scheda sta
    in una pagina sola — cioè finché qualcuno non allunga un equipaggiamento.
    """
    retro = cap.get("retro")
    ritratti = cap.get("ritratti") or []
    if isinstance(ritratti, str):
        ritratti = [ritratti]
    elenco = leggi_schede(
        f,
        (base / retro).resolve() if retro else None,
        [(base / d).resolve() for d in ritratti],
    )
    mancanti = [s.nome for s in elenco if s.ritratto is None]
    if mancanti:
        print(f"  ⚠ schede senza ritratto: {', '.join(mancanti)}", file=sys.stderr)
    piede = cap.get("footer", "")
    return [
        (f"{s.numero or i}-{slug(s.nome, ripiego='capitolo')}", _scheda_typ(s, i, len(elenco), piede))
        for i, s in enumerate(elenco, 1)
    ]


def schede(cap: dict, base: Path, f: Path) -> str:
    """Il sorgente Typst di tutte le schede del capitolo, in fila."""
    return "\n\n".join(corpo for _, corpo in schede_di(cap, base, f))


# ── le carte da tavolo ───────────────────────────────────────────────────────
# Un capitolo `"layout": "carte"` non si legge: si ritaglia. Il master del
# capitolo (`file`) sono le regole della corsa; `contrade` è il master delle
# contrade. I dati li legge `dmcore.carte_tavolo`; la forma sta tutta in
# `typst/carte-tavolo.typ`. Le carte di un foglio sono nove: un mazzetto che
# non riempie il foglio si completa con patti in bianco, che a un tavolo di
# Partiti non bastano mai.

def _carta(mazzo: str, /, **campi: str) -> str:
    return f"carta-{mazzo}(" + ", ".join(f"{k.replace('_', '-')}: {v}" for k, v in campi.items()) + ")"


def carte(cap: dict, base: Path, f: Path) -> str:
    """Il sorgente Typst dei fogli di carte di un capitolo `"layout": "carte"`."""
    if not cap.get("contrade"):
        raise carte_tavolo.CarteError(f"{cap.get('title', f.name)}: manca la chiave «contrade» "
                                      "(il master delle contrade)")
    contrade = carte_tavolo.contrade((base / cap["contrade"]).resolve())
    n_funi = carte_tavolo.cavalli_alle_funi(f)
    giri = carte_tavolo.giri(f)
    tratti = carte_tavolo.tratti(f)
    posti = carte_tavolo.posti(f)
    nomi_tratti = "(" + "".join(_str(t.nome) + ", " for t in tratti) + ")"

    patto = _carta("patto",
                   vale=_riga(carte_tavolo.frase(f, "§4", "In Corsa vale")),
                   rompere=_riga(carte_tavolo.frase(f, "§4", "**Rompere un patto**") + " "
                                 + carte_tavolo.frase(f, "§4", "Costa **Morale")))
    finte = "(" + "".join(_riga(x.rstrip(";.") + ".") + ", " for x in carte_tavolo.finte(f)) + ")"
    esito = _riga(carte_tavolo.frase(f, "6.1", "**Esito del tiro**"))
    quando = _riga(carte_tavolo.frase(f, "6.2", "Ogni PG non-fantino"))
    romani = ("I", "II", "III", "IV", "V")
    if giri > len(romani):
        raise carte_tavolo.CarteError(f"{f.name} §6: {giri} giri, le carte ne disegnano al massimo {len(romani)}")

    mazzetti: list[tuple[str, list[str]]] = [
        ("Le contrade · segnaposto", [
            _carta("contrada", numero=_str(c.numero), nome=_str(c.nome), dei=_str(c.dei),
                   livrea=_str(c.livrea), motto=_str(c.motto), giri=str(giri), tratti=nomi_tratti,
                   **({"stemma_file": _str(typ_path(c.stemma))} if c.stemma else {}))
            for c in contrade]),
        ("Lo Stacco · l'ordine alle funi", [
            *(_carta("funi", posto=_str(str(i)), di=_str(str(n_funi)), finte=finte)
              for i in range(1, n_funi + 1)),
            _carta("rincorsa", numero=_str(str(n_funi + 1)),
                   regola=_riga(carte_tavolo.frase(f, "§5", "L'ottavo resta fuori"))),
        ]),
        ("La Ruota · i tratti in ordine di corsa", [
            _carta("tratto", giro=_str(romani[g]), nome=_str(t.nome), cd=_str(t.cd), nota=_riga(t.nota),
                   numero=_str(str(g * len(tratti) + i + 1)), totale=_str(str(giri * len(tratti))),
                   esito=esito)
            for g in range(giri) for i, t in enumerate(tratti)]),
        ("I posti dei PG e i patti", [
            _carta("posto", nome=_str(p.nome), chi=_str(p.chi), azioni=_riga(p.azioni), quando=quando)
            for p in posti]),
    ]
    fogli = []
    for titolo, mazzo in mazzetti:
        for i in range(0, len(mazzo), 9):
            pezzo = mazzo[i:i + 9]
            pezzo += [patto] * (9 - len(pezzo))
            fogli.append(f"#foglio-carte({_str(titolo)}, (\n  " + ",\n  ".join(pezzo) + ",\n))")
    return "\n\n".join(fogli)


# ── assemblaggio ─────────────────────────────────────────────────────────────

def capitoli(man: dict, base: Path, tutti: bool) -> list[tuple[dict, str, Path]]:
    fuori = []
    for c in man.get("chapters", []):
        if not tutti and c.get("tag") != "player":
            continue
        f = (base / c["file"]).resolve()
        if f.exists():
            fuori.append((c, c.get("title") or f.stem, f))
        else:
            print(f"  ⚠ capitolo mancante, saltato: {c['file']}", file=sys.stderr)
    return fuori


def fregio_per(titolo: str, file: Path, base: Path, ripiego: str | None = None) -> str | None:
    """Il fregio del capitolo, se la sua cartella ne ha uno con un nome affine.

    `ripiego` è il fregio dichiarato dal manifest (chiave `fregio`) e vale per
    TUTTI i capitoli del volume: serve ai booklet della campagna, dove il
    medaglione è dell'arco e non del capitolo. Il fregio trovato per nome vince,
    perché è più specifico.
    """
    for d in (base.parent / "ALLEGATI" / "tavole" / "fregi", ROOT / "docs" / "assets" / "fregi"):
        if not d.is_dir():
            continue
        chiave = slug(file.stem, ripiego="capitolo")
        for svg in sorted(d.glob("fregio-*.svg")):
            nome = svg.stem[len("fregio-"):]
            if nome and (nome in chiave or chiave.startswith(nome)):
                return typ_path(svg)
    if ripiego:
        f = (base / ripiego).resolve()
        if f.is_file():
            return typ_path(f)
        print(f"  ⚠ fregio di ripiego mancante: {ripiego}", file=sys.stderr)
    return None


# Le chiavi che questa catena consuma davvero. Tutto ciò che sta in un
# manifest e non è qui viene DICHIARATO a video invece che ignorato in
# silenzio: era la promessa di ADR-0020 («la divergenza diventa un controllo
# automatico, non una promessa») rimasta tale.
CHIAVI_NOTE = {
    "title", "subtitle", "brand", "banner", "meta", "footer", "header",
    "player_footer", "front_matter", "cover_image", "cover_tag", "intro_md",
    "out", "chapters", "carta", "capolettera", "fregio", "colophon", "formato",
    "schede", "chi_si_incontra", "pagine_nei_rimandi", "indice_analitico",
    "guida_righe_finali", "indice_profondita",
    # Non le compone nessuna delle due catene: le legge misura_ordine.py
    # (ADR-0145), e il manifest è il loro posto perché stanno accanto ai
    # capitoli che giudicano.
    "ruoli_sezioni",
}
CHIAVI_SOLO_HTML = {"player_footer", "header", "cover_tag", "out"}


# L'ordine in cui le voci compaiono sulla pagina. E' fisso di proposito: un
# colophon che cambia ordine da un volume all'altro non si legge a colpo d'occhio.
VOCI_COLOPHON = (
    ("edizione", "Edizione"),
    ("versione", "Versione"),
    ("data", "Data"),
    ("autori", "A cura di"),
    ("basato_su", "Basato su"),
)


def crediti_typ(man: dict) -> str | None:
    """Il `#colophon(...)` da passare a `libro`, o None se il manifest non ne ha uno.

    Nessun valore inventato: se il manifest non dichiara la data, la pagina non
    la stampa. Dedurla dall'orologio renderebbe il PDF diverso a ogni
    compilazione — e il gate di stampa in CI verifica proprio il contrario.
    """
    col = man.get("colophon")
    if not isinstance(col, dict) or not col:
        return None
    voci = [(etichetta, str(col[chiave]))
            for chiave, etichetta in VOCI_COLOPHON
            if col.get(chiave)]
    if not voci and not col.get("licenza") and not col.get("nota"):
        return None
    righe = ", ".join(
        f'({json.dumps(e, ensure_ascii=False)}, {json.dumps(v, ensure_ascii=False)})'
        for e, v in voci
    )
    return (f'colophon(voci: ({righe}{"," if len(voci) == 1 else ""}), '
            f'licenza: {json.dumps(col.get("licenza", ""), ensure_ascii=False)}, '
            f'nota: {json.dumps(col.get("nota", ""), ensure_ascii=False)})')


def avvisa_chiavi(man: dict) -> None:
    ignote = sorted(set(man) - CHIAVI_NOTE)
    if ignote:
        print(f"  ⚠ chiavi di manifest sconosciute a entrambe le catene: {', '.join(ignote)}",
              file=sys.stderr)
    solo_html = sorted(set(man) & CHIAVI_SOLO_HTML)
    if solo_html:
        print(f"  · chiavi che valgono solo per la catena HTML, qui inattive: "
              f"{', '.join(solo_html)}", file=sys.stderr)


def intestazione(man: dict, apparato: bool | None = None, base: Path | None = None,
                 carta: str = "avorio", formato: str = "a4") -> list[str]:
    """Import e `#show: libro.with(...)`: la testa di ogni sorgente generato."""
    if apparato is None:
        apparato = bool(man.get("front_matter", True))
    extra: list[str] = []
    if apparato and base is not None:
        # `cover_image` e `intro_md` sono relative al MANIFEST, come nella
        # catena HTML: due catene che risolvono lo stesso percorso in due modi
        # diversi sono un bug che si scopre in stampa.
        cop = man.get("cover_image")
        if cop:
            f = (base / cop).resolve()
            if f.is_file():
                extra.append(f'  copertina: {json.dumps(typ_path(f), ensure_ascii=False)},')
            else:
                print(f"  ⚠ cover_image mancante: {cop}", file=sys.stderr)
        intro = man.get("intro_md")
        if intro:
            f = (base / intro).resolve()
            if f.is_file():
                extra.append("  intro: [\n"
                             + md_to_typ(leggi_per_la_stampa(f, capitoli_del_volume(base, man)),
                                         f.parent)
                             + "\n  ],")
            else:
                print(f"  ⚠ intro_md mancante: {intro}", file=sys.stderr)
    if apparato:
        crediti = crediti_typ(man)
        if crediti:
            extra.append(f"  crediti: {crediti},")
    if carta != "avorio":
        extra.append(f'  carta: {json.dumps(carta, ensure_ascii=False)},')
    if formato != "a4":
        extra.append(f'  formato: {json.dumps(formato, ensure_ascii=False)},')
    if man.get("indice_profondita"):
        extra.append(f'  indice-profondita: {int(man["indice_profondita"])},')
    return [
        f'#import "{typ_path(TEMA)}": *',
        f'#import "{typ_path(SCHEDA_PG)}": scheda',
        f'#import "{typ_path(CARTE_TAVOLO)}": foglio-carte, carta-contrada, carta-funi, carta-rincorsa, carta-tratto, carta-posto, carta-patto',
        "#show: libro.with(",
        f'  titolo: {json.dumps(man.get("title", ""), ensure_ascii=False)},',
        f'  sottotitolo: {json.dumps(man.get("subtitle", ""), ensure_ascii=False)},',
        f'  brand: {json.dumps(man.get("brand", ""), ensure_ascii=False)},',
        f'  banner: {json.dumps(man.get("banner", ""), ensure_ascii=False)},',
        f'  meta: {json.dumps(man.get("meta", ""), ensure_ascii=False)},',
        f'  capitolo: {json.dumps(man.get("footer", ""), ensure_ascii=False)},',
        f'  apparato: {"true" if apparato else "false"},',
        *extra,
        ")",
        "",
    ]


#: Voci del glossario gia' caricate (il file si legge una volta sola).
_VOCI_INDICE: list[str] | None = None


def voci_indice() -> list[str]:
    """I nomi canonici del glossario, dal piu' lungo al piu' corto.

    Dal piu' lungo perche' «Corona di Adamantio» va marcata prima di «Corona»:
    al contrario resterebbe «#voce-indice[Corona] di Adamantio», che nell'indice
    diventa una voce sbagliata.
    """
    global _VOCI_INDICE
    if _VOCI_INDICE is None:
        try:
            sys.path.insert(0, str(ROOT / "scripts"))
            from validate_prosa import coppie_glossario
            _VOCI_INDICE = sorted(
                (it for it, _ in coppie_glossario()
                 if len(it) > 6 and it not in ("Categoria",)),
                key=len, reverse=True)
        except Exception:
            _VOCI_INDICE = []
    return _VOCI_INDICE


def marca_indice(typ: str) -> str:
    """Marca la PRIMA occorrenza di ogni voce del glossario, per capitolo.

    ⚠️ Solo su righe di prosa: una riga che comincia per `#` e' un comando Typst
    e infilarci dentro una funzione romperebbe l'impaginazione; una che comincia
    per `=` e' un titolo, e la voce ci sparirebbe. Solo la prima
    occorrenza: un indice che rimanda a dodici pagine per lo stesso termine non
    aiuta nessuno a trovarlo.
    """
    voci = voci_indice()
    if not voci:
        return typ
    gia: set[str] = set()
    fuori = []
    for riga in typ.split("\n"):
        s = riga.lstrip()
        # «=» apre un titolo: dentro un titolo la voce spariva dalla pagina e
        # dai segnalibri («A.5 · Re Thorek I e (Scena 4)», volume d'arco, 2026-11-19)
        if s.startswith(("#", "//", "=")) or "voce-indice" in riga:
            fuori.append(riga)
            continue
        for v in voci:
            if v in gia:
                continue
            m = re.search(r"(?<![\w#\[])" + re.escape(v) + r"(?![\w\]])", riga)
            # dentro una stringa («capitolo: "Il Portale della Forgia Eterna"»)
            # la marca si stampava com'è, in testatina su ogni pagina (2026-11-19)
            if m and (riga[:m.start()].count('"') - riga[:m.start()].count('\\"')) % 2 == 0:
                riga = (riga[:m.start()] + "#voce-indice[" + v + "]" + riga[m.end():])
                gia.add(v)
        fuori.append(riga)
    return "\n".join(fuori)


def sorgente(man: dict, base: Path, tutti: bool, carta: str = "avorio",
             formato: str = "a4") -> str:
    elenco = capitoli(man, base, tutti)

    # Prima le etichette di TUTTI i capitoli, poi la conversione: un rimando in
    # avanti («vedi il capitolo 12») deve trovare il suo bersaglio anche se il
    # capitolo 12 non è ancora stato convertito.
    RIMANDI.clear()
    for cap, titolo, f in elenco:
        # un master può dare più capitoli (chiave `sezioni`): l'etichetta è del primo
        RIMANDI.setdefault(f.name, "cap-" + slug(f.stem, ripiego="capitolo"))
    etichettati: set[str] = set()

    avvisa_chiavi(man)
    # I rimandi a un master («master #3», «DEF-3 §7») diventano il suo capitolo
    # in questo volume, o se ne vanno (ADR-0070, classe D).
    nel_volume = capitoli_del_volume(base, man)
    parti = intestazione(man, base=base, carta=carta, formato=formato)
    # Dove sta il riquadro intero delle creature (ADR-0105 punto 7): in
    # appendice, con la riga e la tattica nell'incontro; «qui» per i volumi che
    # le schede le vogliono dove sono scritte.
    modo = man.get("schede", "appendice")
    appendice = modo in ("appendice", "entrambe", "prima-volta")
    if appendice:
        parti.append(f'#modo-schede.update("{modo}")')
    # `"chi_si_incontra": true` (ADR-0107): chi si incontra sta nel capitolo,
    # con scheda, ritratto, riquadro e mappa, portati dal master che li ha.
    # Si accompagna a «entrambe», così l'appendice resta.
    indice = chi_si_incontra.indice_del_repo() if man.get("chi_si_incontra") else None
    pg = {piega_ascii(p.stem).lower() for p in (ROOT / "PG" / "schede").glob("*.yaml")} if indice else set()
    predefinito = bool(man.get("capolettera", True))
    # «prima-volta» (ADR-0122): chi è presentato e le mappe stampate, capitolo
    # per capitolo, perché il corpo li stampi una volta sola
    volume = {"capitolo": "", "persone": {}, "mappe": {}, "native": {}} \
        if modo == "prima-volta" and indice is not None else None
    if volume is not None:
        for cap, titolo, f in elenco:
            m_ = re.match(r"^\s*([IVXLC]+)\s*·", titolo)
            for c in chi_si_incontra.mappe_stampate(leggi_per_la_stampa(f, nel_volume, cap.get("sezioni"))):
                volume["native"].setdefault(c, f"capitolo {m_.group(1)}" if m_ else f"capitolo «{titolo}»")
    for cap, titolo, f in elenco:
        if cap.get("layout") == "schede":
            parti.append(schede(cap, base, f))
            parti.append("")
            continue
        if cap.get("layout") == "carte":
            parti.append(carte(cap, base, f))
            parti.append("")
            continue
        fr = fregio_per(titolo, f, base, man.get("fregio"))
        parti.append(f"#capitolo-aperto({json.dumps(titolo, ensure_ascii=False)}, "
                     f"{'none' if not fr else json.dumps(fr, ensure_ascii=False)})")
        if f.name not in etichettati:
            etichettati.add(f.name)
            parti.append(f"#metadata(\"capitolo\") <{RIMANDI[f.name]}>")
        md = leggi_per_la_stampa(f, nel_volume, cap.get("sezioni"))
        # la regia e la cassetta nominano tutti, ma lì non si incontra nessuno
        if indice is not None and not chi_si_incontra.CONSULTAZIONE.search(titolo):
            if volume is not None:
                m_ = re.match(r"^\s*([IVXLC]+)\s*·", titolo)
                volume["capitolo"] = f"capitolo {m_.group(1)}" if m_ else f"capitolo «{titolo}»"
            md, fatto = chi_si_incontra.arricchisci(md, f, indice, pg, volume=volume)
            # quel che arriva da un altro master parla ancora di «DEF-4»
            md = traduci_rimandi(md, f, nel_volume)
            for riga in fatto:
                print(f"  · {titolo[:40]}: {riga}", file=sys.stderr)
        # `"apertura"` (ADR-0122, S1): l'introduzione del capitolo, scritta a
        # parte perché il master letto per `sezioni` non ne ha una. Dopo il
        # riquadro «Chi si incontra», così gli sta davanti
        if cap.get("apertura"):
            md = con_apertura(md, (base / cap["apertura"]).read_text(encoding="utf-8"))
        # `"chiusura"`: i PX del capitolo e chi sale, in fondo (§2-quater, punto 5)
        if cap.get("chiusura"):
            md = con_chiusura(md, (base / cap["chiusura"]).read_text(encoding="utf-8"))
        if cap.get("sezioni"):
            md = fondi_contratto_e_scheda(md)
        if volume is not None:
            md = sigle_d_appendice(md)
        corpo = md_to_typ(md, f.parent,
                          capolettera=bool(cap.get("capolettera", predefinito)))
        corpo = re.sub(r"\A\s*=\s[^\n]*\n", "", corpo)   # il titolo lo dà il manifest
        if man.get("pagine_nei_rimandi"):
            corpo = numera_rimandi(corpo, romani=bool(cap.get("rimandi_romani")))
        parti.append(corpo)
        parti.append("")
    if appendice:
        parti.append("#appendice-creature()")
    if volume is not None and volume["mappe"] and indice is not None:
        parti.append(appendice_mappe(volume["mappe"], indice, base))
    testo = "\n".join(parti)
    # L'indice analitico e' opt-in dal manifest: non tutti i volumi lo vogliono
    # (un teaser di due pagine con un indice analitico e' una presa in giro).
    if man.get("indice_analitico"):
        marcato = marca_indice(testo)
        n = marcato.count("#voce-indice[")
        if n:
            testo = marcato + ("\n#indice-analitico(colonne: 1)\n"
                               if formato == "a5" else "\n#indice-analitico()\n")
        else:
            # Nessuna voce del glossario in questo volume: e' il caso dei moduli
            # autoconclusivi, che hanno un'ambientazione loro. Una pagina
            # «INDICE ANALITICO» vuota in coda e' peggio di nessun indice.
            print("  · indice analitico chiesto ma nessun nome del glossario "
                  "compare in questo volume: la pagina non si aggiunge",
                  file=sys.stderr)
    return testo


def appendice_mappe(mappe: dict, indice, base: Path) -> str:
    """L'appendice delle mappe (ADR-0122): ogni mappa usata nel volume, intera
    con la sua legenda, una per pagina, nell'ordine in cui il volume le usa."""
    righe = []
    for codice in mappe:
        for alt, dove in indice.mappe.get(codice, []):
            righe += [f"![{alt}]({os.path.relpath(dove, base)})", "", "<!-- nuova-pagina -->", ""]
    while righe and righe[-1] in ("", "<!-- nuova-pagina -->"):
        righe.pop()
    corpo = md_to_typ("\n".join(righe), base, capolettera=False)
    return "#capitolo-aperto(\"Appendice: le mappe\", none)\n" + corpo


#: un titolo del sorgente Typst: «=== Testo» a inizio riga; i capitoli si aprono
#: con `#capitolo-aperto(` e le schede PG con `#scheda(`: tutti e due aprono al livello 1
_TITOLO_TYP = re.compile(r"^(=+)\s+(.*)$")
_APRE_LIVELLO_1 = re.compile(r"^\s*#(?:capitolo-aperto|scheda)\(")


def titoli_senza_salti(src: str) -> tuple[str, int]:
    """Nessun salto di livello fra un titolo e il successivo (PDF/UA-1, 7.4.2-1).

    I master saltano un livello in due casi noti: la tabella «Chi si incontra
    in questo capitolo» (`###` subito sotto il titolo del capitolo, ADR-0107)
    e qualche `####` sotto un `##`. Per un lettore di schermo la gerarchia è
    rotta, e typst con `pdf_standards: ua-1` rifiuta di compilare. Qui il
    titolo sale al livello giusto nell'albero dei tag, e l'etichetta
    `<come-N>` dice al tema di disegnarlo come prima: la pagina stampata non
    cambia. Un titolo che era sotto la profondità dell'indice (3) resta
    fuori dall'indice. Restituisce il sorgente e quanti titoli ha spostato.
    """
    righe = src.split("\n")
    etichettato = re.compile(r"<[\w-]+>\s*$")
    # Dentro un capitolo annidato (ADR-0145) il primo livello dei titoli del
    # master diventa la profondità 1, qualunque fosse (`=` o `==`): così due
    # sezioni sorelle restano sorelle nei segnalibri. `cala[i]` è quanto
    # scende ogni titolo del capitolo che comincia alla riga i.
    cala: dict[int, int] = {}
    annidato, inizio, minimo = False, None, None
    for i, r in enumerate(righe + [ANNIDA]):
        aperta = r.strip() == ANNIDA or bool(_APRE_LIVELLO_1.match(r))
        if aperta or i == len(righe):
            if annidato and inizio is not None and minimo:
                cala[inizio] = minimo - 1
            if r.strip() == ANNIDA:
                annidato = True
            inizio, minimo = i, None
            continue
        m = _TITOLO_TYP.match(r)
        if m:
            minimo = min(minimo or 99, len(m.group(1)))
    # `prima`: la profondità dell'ultimo titolo; None prima del primo
    prima, spostati, annidato, giu = None, 0, False, 0
    for i, r in enumerate(righe):
        if r.strip() == ANNIDA:
            # da qui `=` è il livello 2: sotto il capitolo si riparte da 0
            annidato, prima, giu = True, 0, cala.get(i, 0)
            continue
        if _APRE_LIVELLO_1.match(r):
            prima, giu = (0 if annidato else 1), cala.get(i, 0)
            continue
        m = _TITOLO_TYP.match(r)
        if not m:
            continue
        lvl, corpo = len(m.group(1)), m.group(2)
        if etichettato.search(corpo):
            prima = lvl
            continue
        nuovo = max(1, lvl - giu)
        if prima is not None and nuovo > prima + 1:
            nuovo = prima + 1
        if nuovo != lvl:
            # sotto la profondità dell'indice nel master: resta fuori
            # dall'indice stampato, ma il segnalibro lo tiene
            indice = "" if lvl <= 3 else ", outlined: false, bookmarked: true"
            # dentro `[...]` un «1. » o un «- » a inizio riga è un elenco, e il
            # numero sparirebbe dal titolo («7. Che cosa succede, in numeri»)
            corpo = re.sub(r"^(\d+)\.(\s)", r"\1\\.\2", corpo)
            corpo = re.sub(r"^([-+/])(\s)", r"\\\1\2", corpo)
            righe[i] = f"#heading(depth: {nuovo}{indice})[{corpo}] <come-{lvl}>"
            spostati += 1
        prima = nuovo
    return "\n".join(righe), spostati


#: la regola che fa scendere i titoli del corpo sotto il capitolo che li contiene
ANNIDA = "#set heading(offset: 1)"


def titoli_annidati(src: str) -> str:
    """I segnalibri seguono la gerarchia: capitolo, sezione, sottosezione.

    Il capitolo apre con un titolo di livello 1 (`capitolo-aperto`); i titoli
    dei master partono anche loro da `=`, e senza questa regola stavano allo
    stesso livello del capitolo: segnalibri piatti, il difetto dichiarato in
    ADR-0145. I PDF di Paizo (*Burnt Offerings*, 2007) e di Wizards (*Red
    Hand of Doom*, 2006) annidano parte → sezione → sottosezione; PDF/UA-1
    (ISO 14289-1, 7.4.2) chiede che i titoli dicano la struttura vera. Dopo il
    primo capitolo, `offset: 1` fa di ogni `=` un livello 2 nell'albero dei
    tag e nei segnalibri; il tema disegna per `depth`, e la pagina non cambia.
    Il titolo del capitolo ha `level: 1` esplicito e non si sposta.
    """
    if ANNIDA in src:
        return src
    righe = src.split("\n")
    for i, r in enumerate(righe):
        if r.lstrip().startswith("#capitolo-aperto("):
            righe.insert(i + 1, ANNIDA)
            return "\n".join(righe)
    return src


def compila(motore: str, typ: Path, pdf: Path,
            esito_completo: list | None = None, ingressi: dict[str, str] | None = None) -> tuple[subprocess.CompletedProcess, bool]:
    """Un `typst compile` (ADR-0116), col ripiego sui tag PDF dichiarato dal chiamante.

    Typst 0.15.1 ha un bug interno nella costruzione dell'albero dei tag PDF
    («internal error: parent group») su documenti con float dentro strutture
    annidate. I tag sono accessibilità, non impaginazione: se inciampa lì si
    riprova senza, e lo si DICE, invece di consegnare un PDF diverso da quello
    che il comando promette. `motore` è quello di `typst_motore.esigi()`:
    lo decide lui, qui serve solo a dire che il controllo è già stato fatto.
    """
    # Solo i font del repo (scripts/fonts/ più quelli che typst porta con sé),
    # come misura_stampa e varianti_stampa: emoji e simboli non cadono più su
    # un font della macchina che compila (ADR-0130).
    e = typst_motore.compila(typ, pdf, root=ROOT, font=FONTS, pacchetti=PACCHETTI,
                             solo_font_del_repo=True, pdfua=True, pdfa=PDFA, ingressi=ingressi)
    if esito_completo is not None:
        esito_completo.append(e)
    return subprocess.CompletedProcess([motore, "compile", str(typ)], 0 if e.ok else 1, "", e.errore), e.senza_tag


def per_scheda(man: dict, base: Path, tutti: bool, binario: str, nome: str,
               tieni_typ: bool, carta: str = "avorio") -> int:
    """Un PDF per scheda in `<manifest>/schede/`, da mandare a un giocatore solo.

    Non è una comodità: sulla scheda c'è «la cosa che non dici». Girare il
    volume intero nel gruppo brucia i sei segreti prima della prima serata —
    il fascicolo completo è per il DM e per la stampante, i singoli per i
    giocatori. Perciò qui l'apparato è **sempre** spento: una copertina e un
    indice su un foglio solo non hanno senso.
    """
    fuori = base / "schede"
    trovate: list[tuple[str, str]] = []
    for cap, _, f in capitoli(man, base, tutti):
        if cap.get("layout") == "schede":
            trovate += schede_di(cap, base, f)
    if not trovate:
        print("✗ --per-scheda: nessun capitolo «\"layout\": \"schede\"» nel manifest.\n"
              "  È la chiave che accende l'impaginazione a scheda — vedi "
              "docs/how-to/GUIDA-BOOKLET-E-PDF.md §1.2.", file=sys.stderr)
        return 2

    fuori.mkdir(exist_ok=True)
    testa = intestazione(man, apparato=False, base=base, carta=carta)
    for etichetta, corpo in trovate:
        typ = fuori / f"{nome}-{etichetta}.typ"
        pdf = typ.with_suffix(".pdf")
        typ.write_text("\n".join(testa + [corpo, ""]), encoding="utf-8")
        esito, _ = compila(binario, typ, pdf)
        if not tieni_typ:
            typ.unlink(missing_ok=True)
        if esito.returncode != 0:
            print(esito.stderr.strip()[:2000], file=sys.stderr)
            print(f"✗ --per-scheda: compilazione fallita su {etichetta}", file=sys.stderr)
            return 1
    print(f"✓ --per-scheda: {len(trovate)} schede → {fuori.relative_to(ROOT)}/ "
          f"(una a testa, senza frontespizio)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("manifest", help="il manifest del booklet (lo stesso dell'HTML)")
    ap.add_argument("--all", action="store_true", help="tutti i capitoli, ⚠ DM inclusi")
    ap.add_argument("--keep-typ", action="store_true", help="conserva il sorgente .typ generato")
    ap.add_argument("--list", action="store_true", help="elenca i capitoli e esci")
    ap.add_argument("--carta", choices=("avorio", "bianca"), default="avorio",
                    help="«bianca» toglie il fondo avorio: sessanta pagine di fondo pieno "
                         "su una stampante di casa sono una cartuccia")
    ap.add_argument("--formato", choices=("a4", "a5"), default=None,
                    help="«a5» compone il libretto a una colonna (9.6 pt): si impone poi "
                         "due pagine per foglio A4 con «dm volume --imposto», e il corpo "
                         "resta leggibile invece di scendere al 71%%")
    ap.add_argument("--fregio", choices=("destra", "entrambe", "nessuno"), default=None,
                    help="la linguetta del margine esterno (ADR-0184): «destra» solo sulle "
                         "pagine destre (default del tema, come Paizo), «entrambe» anche a "
                         "sinistra (come Wizards), «nessuno» il libro di prima")
    ap.add_argument("--per-scheda", action="store_true",
                    help="in più, un PDF per ogni scheda in schede/ (da mandare a un giocatore solo)")
    args = ap.parse_args()

    mp = Path(args.manifest).resolve()
    if not mp.is_file():
        print(f"✗ manifest non trovato: {mp}", file=sys.stderr)
        return 2
    man = json.loads(mp.read_text(encoding="utf-8"))
    base = mp.parent
    _etichette_per(mp)

    if args.list:
        for cap, t, f in capitoli(man, base, True):
            marchio = f"  [{cap['layout']}]" if cap.get("layout") in ("schede", "carte") else ""
            print(f"  {t}{marchio}  ←  {f.relative_to(ROOT) if ROOT in f.parents else f}")
        return 0

    # La regola di degradazione pulita sta in `binari.py` (ADR-0027): se manca,
    # dice come installarlo ed esce con 2 — prima di aprire qualunque file.
    binario = typst_motore.esigi()
    ingressi = {"fregio": args.fregio} if args.fregio else None

    typ = base / f"{mp.stem.replace('.manifest', '')}.typ"
    pdf = base / f"{mp.stem.replace('.manifest', '')}-STAMPA.pdf"
    try:
        src = sorgente(man, base, args.all, args.carta,
                       args.formato or man.get("formato", "a4"))
    except (SchedaError, carte_tavolo.CarteError) as e:
        print(f"✗ export_booklet_typst: {e}", file=sys.stderr)
        return 1
    src, spostati = titoli_senza_salti(titoli_annidati(src))
    if spostati:
        print(f"  · {spostati} titoli saltavano un livello: nell'albero dei tag salgono "
              "di livello, sulla pagina restano uguali (PDF/UA-1)", file=sys.stderr)
    typ.write_text(src, encoding="utf-8")

    completo: list = []
    esito, degradato = compila(binario, typ, pdf, completo, ingressi)

    if not args.keep_typ:
        typ.unlink(missing_ok=True)
    if esito.returncode != 0:
        print(esito.stderr.strip()[:4000], file=sys.stderr)
        print("✗ export_booklet_typst: compilazione fallita", file=sys.stderr)
        return 1
    if degradato:
        print("  ⚠ tag PDF disattivati: bug interno di typst sull'albero dei tag.\n"
              "    Il volume è completo e i segnalibri ci sono; manca il livello di\n"
              "    accessibilità per i lettori di schermo. Riprovare a ogni aggiornamento\n"
              "    di typst — la riga di fallback si toglie il giorno che compila.",
              file=sys.stderr)

    if completo and completo[0].ok and not completo[0].pdfua:
        print(f"  ⚠ non è PDF/UA-1 (ISO 14289-1): {completo[0].motivo_pdfua}\n"
              "    Il volume è completo; un lettore di schermo lo legge peggio. Il motivo\n"
              "    sta nel master (titolo che salta un livello, immagine senza testo\n"
              "    alternativo): vedi docs/how-to/GUIDA-BOOKLET-E-PDF.md.", file=sys.stderr)
    if completo and completo[0].ok and completo[0].motivo_pdfa:
        print(f"  ⚠ non è PDF/A ({PDFA.upper()}): {completo[0].motivo_pdfa}", file=sys.stderr)
    n = len(capitoli(man, base, args.all))
    ua = ", PDF/UA-1" if completo and completo[0].pdfua else ""
    if completo and completo[0].pdfa:
        ua += f", PDF/{completo[0].pdfa[:-1].upper()}{completo[0].pdfa[-1]}"
    print(f"✓ export_booklet_typst: {n} capitoli → {pdf.relative_to(ROOT)} "
          f"({pdf.stat().st_size // 1024} KB, un volume con segnalibri{ua})")

    if args.per_scheda:
        return per_scheda(man, base, args.all, binario,
                          mp.stem.replace(".manifest", ""), args.keep_typ, args.carta)
    return 0


if __name__ == "__main__":
    sys.exit(main())
