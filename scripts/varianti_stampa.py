#!/usr/bin/env python3
"""varianti_stampa.py — le varianti di impaginazione di un booklet, misurate e
messe alla cieca (piano dello standard di stampa, D3 e I6).

Compila lo stesso booklet una volta per variante, passando al tema i valori
con ``typst compile --input``; misura ogni PDF con ``misura_stampa`` e scarta
la variante che peggiora una misura con tetto rispetto al libro di sempre.
Con le varianti rimaste prepara il fascicolo per la scelta alla cieca del DM:
coppie di pagine con lo stesso testo, una per versione, in ordine casuale, e
la chiave in un file a parte.

    python3 scripts/varianti_stampa.py MANIFEST.json --out CARTELLA [--seme N]

Le varianti sono in ``VARIANTI`` (le plausibili, fascicoli 1 e 2) e in
``LEGGIBILITA`` (lo strato di leggibilità, fascicolo 3), che si sceglie con
``--gruppo leggibilita``; una variante nuova si aggiunge lì e nel tema
(`VARIANTE` in tema-rumblingstone.typ).
"""
from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import export_booklet_typst as ex  # noqa: E402
import misura_stampa as ms  # noqa: E402
import typst_motore  # noqa: E402

#: nome → (valori per il tema, cosa cambia rispetto al libro di sempre, quali pagine mostrare)
VARIANTI: dict[str, tuple[dict[str, str], str, str]] = {
    "base": ({}, "il libro di sempre: corpo 10,8, interlinea 1,30, box da leggere in tondo",
             "testo"),
    "interlinea-stretta": ({"interlinea": "0.42em"},
                           "interlinea stretta, vicina a Red Hand of Doom (1,10)", "testo"),
    "leggi-colore": ({"leggi": "colore"},
                     "box da leggere senza riquadro, in corsivo colorato", "leggi"),
    # Il fascicolo cieco di R-169: scelte plausibili, ognuna fatta da un manuale
    # stampato vero, perché il voto del DM calibri il giudice su differenze reali.
    "margini-ampi": ({"margini": "ampi"}, "gabbia più stretta, margini vicini alle AP Paizo",
                     "testo"),
    "corpo-piccolo": ({"corpo": "9.6pt"}, "corpo del testo 9,6 pt invece di 10,8", "testo"),
    "titoli-grandi": ({"titoli": "grandi"}, "titoli di un gradino più grandi", "titoli"),
    "titoli-ariosi": ({"titoli": "ariosi"}, "più spazio sopra e sotto i titoli", "titoli"),
    "bandiera": ({"bandiera": "si"}, "testo a bandiera, non giustificato", "testo"),
    "senza-rientro": ({"rientro": "no"}, "paragrafi senza rientro, separati da uno spazio",
                      "testo"),
}

#: Il fascicolo cieco 3 di R-169, lo strato di leggibilità: ogni variante sposta
#: la base verso una regola tipografica con fonte, non verso le AP. Corpo
#: 10-12 pt e interlinea 120-145% del corpo: Butterick, «Practical Typography»;
#: 45-75 caratteri per riga: Bringhurst, «The Elements of Typographic Style».
#: La base misura 10,2 pt, 60 caratteri, interlinea 1,27: già dentro, al bordo
#: basso del corpo. Si sceglie con ``--gruppo leggibilita``. Il fascicolo è
#: stato votato il 18/12 contro il libro di allora (10,2 pt, box in corsivo):
#: le chiavi lo fissano, perché il default del tema da quel giorno è cambiato.
_ALLORA = {"corpo": "10.2pt", "leggi": "riquadro"}
LEGGIBILITA: dict[str, tuple[dict[str, str], str, str]] = {
    "base": (dict(_ALLORA), "il libro fino al 18/12: corpo 10,2, box da leggere in corsivo",
             "testo"),
    "corpo-grande": ({**_ALLORA, "corpo": "10.8pt"}, "corpo del testo 10,8 pt invece di 10,2",
                     "testo"),
    "interlinea-ariosa": ({**_ALLORA, "interlinea": "0.75em"},
                          "interlinea più ariosa, circa 1,40", "testo"),
    "leggi-tondo": ({**_ALLORA, "leggi": "tondo"},
                    "box da leggere in tondo a 10 pt invece del corsivo a 9,4", "leggi"),
    "leggibile": ({**_ALLORA, "corpo": "10.6pt", "interlinea": "0.7em", "leggi": "tondo"},
                  "le tre insieme, più misurate: corpo 10,6, interlinea ~1,36, box in tondo",
                  "testo"),
}
GRUPPI = {"plausibili": VARIANTI, "leggibilita": LEGGIBILITA}

#: Solo per la prova a verità nota del giudice d'impaginazione (R-169): pagine
#: peggiorate di proposito, che lo scarto di `peggiora` non deve fermare e che
#: nessun fascicolo per il DM contiene. Stessa forma di ``VARIANTI``; la terza
#: voce dice quali pagine mostrare: «titoli» quelle con un titolo, «leggi»
#: quelle con un box da leggere, «testo» le pagine piene di testo.
PROVE: dict[str, tuple[dict[str, str], str, str]] = {
    "prova-margini": ({"prova": "margini"}, "gabbia quasi al bordo del foglio", "testo"),
    "prova-titoli": ({"prova": "titoli"}, "titoli al corpo del testo, senza peso né colore",
                     "titoli"),
    "prova-riquadro": ({"prova": "riquadro"}, "box da leggere senza fondo né filetto", "leggi"),
    "prova-interlinea": ({"interlinea": "0.15em"}, "interlinea quasi a zero", "testo"),
}

#: Le misure che una variante non può peggiorare (le stesse con tetto in CI).
MISURE_CON_TETTO = ("testi_sotto_minimo", "fuori_margine", "schede_spezzate", "font_non_incorporati",
                    "rimandi_sbagliati")

#: Il fascicolo «allo stesso inizio» (R-169, voto di Jfs del 16/12): in ogni
#: coppia le due pagine partono dalla stessa parola. Prima di ogni passo scelto
#: il sorgente riceve un salto a pagina dispari e una marca; senza, ogni
#: variante ricomponeva il volume e alla pagina ritrovata il testo era già
#: scivolato (in 13 coppie su 40 meno del 55% di parole in comune). La pagina
#: dispari tiene uguali i margini speculari dei due lati.
MARCA_COPPIA = "rs-coppia"
#: Caratteri di sorgente fra due partenze: una pagina piena ne tiene circa 5.000,
#: e una partenza troppo vicina alla precedente ne accorcerebbe la pagina.
DISTANZA_PARTENZE = 5000
#: Il numero di pagina in basso, coperto quando i due lati non hanno lo stesso
#: numero (misurato sul volume di ARC-07: «⬦ 51 ⬦» fra y 799 e 811).
ZONA_NUMERO = (230, 788, 365, 822)


def _profondita(righe: list[str]) -> list[int]:
    """Per ogni riga, quante parentesi quadre o tonde restano aperte prima di
    essa: un salto di pagina vale solo al livello più esterno del documento."""
    fuori, aperte = [], 0
    for riga in righe:
        fuori.append(aperte)
        prima = ""
        for c in riga:
            if prima != "\\":
                aperte += (c in "[(") - (c in "])")
            prima = c
        aperte = max(aperte, 0)
    return fuori


def partenze(sorgente: str, mostra: str, quante: int, seme: int,
             gia: list[int] | tuple[int, ...] = ()) -> list[int]:
    """Le righe del sorgente da cui far partire una pagina: titoli di sezione,
    box da leggere o paragrafi lunghi, secondo ``mostra``; al livello esterno,
    lontane fra loro e da quelle ``gia`` scelte."""
    righe = sorgente.split("\n")
    profondita = _profondita(righe)
    inizio = [0]
    for r in righe:
        inizio.append(inizio[-1] + len(r) + 1)

    def adatta(i: int) -> bool:
        r = righe[i]
        if profondita[i] or i == 0 or righe[i - 1].strip():
            return False
        if mostra == "titoli":
            return r.startswith(("== ", "=== "))
        if mostra == "leggi":
            return r.startswith("#leggi[")
        return len(r) > 200 and r[:1].isalpha()

    candidate = [i for i in range(len(righe)) if adatta(i)]
    random.Random(seme).shuffle(candidate)
    scelte = list(gia)
    for i in candidate:
        if all(abs(inizio[i] - inizio[j]) >= DISTANZA_PARTENZE for j in scelte):
            scelte.append(i)
            if len(scelte) - len(gia) == quante:
                break
    return scelte[len(gia):]


def con_partenze(sorgente: str, righe_scelte: dict[int, str]) -> str:
    """Il sorgente con un salto a pagina dispari e la marca ``rs-coppia``
    prima di ogni riga scelta (riga → nome della coppia)."""
    righe = sorgente.split("\n")
    for i in sorted(righe_scelte, reverse=True):
        righe.insert(i, f'#pagebreak(weak: true, to: "odd")#metadata("{righe_scelte[i]}") '
                        f"<{MARCA_COPPIA}>")
    return "\n".join(righe)


def compila_variante(mp: Path, nome: str, valori: dict[str, str], cartella: Path,
                     scelte: dict[int, str] | None = None) -> Path:
    """Compila e misura una variante in un processo a parte.

    Il typst di PyPI tiene in memoria il mondo di ogni compilazione: sul volume
    di ARC-07 (300 pagine, 20 MB) sei varianti nello stesso processo passano
    gli 11 GB e il sistema lo uccide (misurato il 2026-12-15). Un processo per
    variante restituisce la memoria a ogni giro."""
    import multiprocessing
    proc = multiprocessing.get_context("spawn").Process(
        target=_compila_e_misura, args=(mp, nome, valori, cartella, scelte))
    proc.start()
    proc.join()
    if proc.exitcode != 0:
        raise RuntimeError(f"{nome}: la compilazione è uscita con {proc.exitcode}")
    return cartella / f"{nome}.pdf"


def sorgente_del_volume(mp: Path) -> str:
    man = json.loads(mp.read_text(encoding="utf-8"))
    return ex.sorgente(man, mp.parent, True, formato=man.get("formato", "a4"))


def _compila_e_misura(mp: Path, nome: str, valori: dict[str, str], cartella: Path,
                      scelte: dict[int, str] | None = None) -> Path:
    man = json.loads(mp.read_text(encoding="utf-8"))
    typ = mp.parent / f".{mp.name.replace('.manifest.json', '')}.{nome}.typ"
    pdf = cartella / f"{nome}.pdf"
    sorgente = sorgente_del_volume(mp)
    if scelte:
        sorgente = con_partenze(sorgente, scelte)
    typ.write_text(sorgente, encoding="utf-8")
    ingressi = dict(valori)
    try:
        esito = typst_motore.compila(typ, pdf, root=ROOT, font=ex.FONTS, pacchetti=ex.PACCHETTI,
                                     solo_font_del_repo=True, ingressi=ingressi)
        if not esito.ok:
            raise RuntimeError(f"{nome}: typst non compila\n{esito.errore[-1500:]}")
        schede = schede_con(typ, ingressi)
        pagine_leggi = interroga(typ, ingressi, "query(<leggi>).map(m => m.location().page())")
        pagine_titoli = interroga(typ, ingressi,
                                  "query(heading).map(h => h.location().page())")
        partite = interroga(typ, ingressi, f"query(<{MARCA_COPPIA}>)"
                            ".map(m => (m.value, m.location().page()))") if scelte else []
    finally:
        typ.unlink(missing_ok=True)
    misura = ms.misura_pdf(pdf, schede, man.get("formato", "a4"))
    misura["interlinea"] = interlinea(pdf)
    misura["pagine_leggi"] = sorted(set(pagine_leggi))
    misura["pagine_titoli"] = sorted(set(pagine_titoli))
    if scelte:
        # Pagina da 1 della query typst → indice da 0 del PDF.
        misura["partenze"] = {k: p - 1 for k, p in partite}
    (cartella / f"{nome}.json").write_text(
        json.dumps({k: v for k, v in misura.items() if k != "dettaglio"}, indent=1,
                   ensure_ascii=False), encoding="utf-8")
    return pdf


def interroga(typ: Path, ingressi: dict[str, str], espressione: str):
    """Un `typst eval` sul documento, con gli stessi ingressi della variante."""
    return typst_motore.valuta(typ, espressione, root=ROOT, font=ex.FONTS, pacchetti=ex.PACCHETTI,
                               solo_font_del_repo=True, ingressi=ingressi)


def schede_con(typ: Path, ingressi: dict[str, str]) -> list[dict]:
    """Come ``misura_stampa.interroga_schede``, con gli stessi --input della variante."""
    return ms.accoppia_segnaposti(interroga(typ, ingressi, (
        "query(selector(<sb-inizio>).or(<sb-fine>))"
        ".map(m => (str(m.label), m.value, m.location().page()))")))


def interlinea(pdf: Path) -> float | None:
    """La distanza mediana fra due righe del corpo, diviso il corpo.

    Il corpo è il più frequente su tutto il volume. Preso dalla prima pagina
    con righe lunghe (il colophon, in corpo minore) la misura guardava solo le
    righe del colophon e dava 1,37 su ogni variante, interlinea stretta compresa
    (fascicolo cieco del 15/12)."""
    import pymupdf
    pagine = []
    for pagina in pymupdf.open(pdf):
        righe = []
        for b in pagina.get_text("dict")["blocks"]:
            for r in b.get("lines", []):
                sp = [s for s in r["spans"] if s["text"].strip()]
                if sp and len("".join(s["text"] for s in sp)) > 40:
                    dim = max(sp, key=lambda s: len(s["text"]))["size"]
                    righe.append((round(r["bbox"][0]), r["bbox"][3], dim))
        pagine.append(righe)
    tutte = [round(d, 1) for righe in pagine for _, _, d in righe]
    if not tutte:
        return None
    corpo = statistics.mode(tutte)
    salti = []
    for righe in pagine:
        for x in {x for x, _, _ in righe}:
            ys = sorted(y for xx, y, d in righe if abs(xx - x) < 30 and abs(d - corpo) < 0.3)
            salti += [b - a for a, b in zip(ys, ys[1:]) if 0 < b - a < corpo * 2]
    return round(statistics.median(salti) / corpo, 2) if salti else None


def peggiora(base: dict, variante: dict) -> list[str]:
    return [m for m in MISURE_CON_TETTO
            if ms.valore(variante, m) > ms.valore(base, m)]


def pagine_campione(pdf: Path, pagine: list[int] | None, quante: int, seme: int,
                    minimo: int = 20) -> list[str]:
    """Una riga di testo di alcune pagine: l'ancora con cui ritrovare la stessa
    pagina nelle altre versioni. ``pagine``: solo fra queste (i box da leggere).
    ``minimo``: le righe lunghe che una pagina deve avere per entrare."""
    import pymupdf
    doc = pymupdf.open(pdf)
    candidate = []
    for n, pagina in enumerate(doc, 1):
        # Le pagine della query typst coincidono con l'indice da 0 del PDF
        # (misurato: il box da leggere della pagina 75 sta all'indice 75).
        if n < 4 or n > len(doc) - 3 or (pagine is not None and n - 1 not in pagine):
            continue
        testo = [s["text"].strip() for b in pagina.get_text("dict")["blocks"]
                 for r in b.get("lines", []) for s in r["spans"]
                 if len(s["text"].strip()) > 50 and ". . ." not in s["text"]]
        if len(testo) > minimo:
            candidate.append(testo[len(testo) // 2][:45])
    random.Random(seme).shuffle(candidate)
    return candidate[:quante]


def pagina_con(pdf: Path, ancora: str) -> int | None:
    import pymupdf
    for n, pagina in enumerate(pymupdf.open(pdf)):
        if pagina.search_for(ancora):
            return n
    return None


def fascicolo_cieco(coppie: list[tuple[str, Path, Path, str]], out: Path, seme: int) -> dict:
    """Un PDF a coppie affiancate e la chiave: quale lato è quale versione."""
    import pymupdf
    rnd = random.Random(seme)
    doc = pymupdf.open()
    chiave = {}
    for i, (variante, base_pdf, var_pdf, ancora) in enumerate(coppie, 1):
        pagine = [(base_pdf, "base"), (var_pdf, variante)]
        rnd.shuffle(pagine)
        sorgenti = [(pymupdf.open(p), pagina_con(p, ancora), nome) for p, nome in pagine]
        if any(n is None for _, n, _ in sorgenti):
            continue
        w, h = sorgenti[0][0][0].rect.width, sorgenti[0][0][0].rect.height
        foglio = doc.new_page(width=2 * w + 20, height=h + 40)
        foglio.insert_text((20, 26), f"Coppia {len(chiave) + 1}: sinistra o destra?", fontsize=14)
        for lato, (d, n, _) in enumerate(sorgenti):
            foglio.show_pdf_page(pymupdf.Rect(lato * (w + 20), 40, lato * (w + 20) + w, 40 + h), d, n)
        chiave[str(len(chiave) + 1)] = {"sinistra": sorgenti[0][2], "destra": sorgenti[1][2],
                                        "ancora": ancora}
    # Un booklet corto non ha pagine da 4 a n-3 con abbastanza testo: nessuna
    # coppia. pymupdf rifiuta di salvare un PDF senza pagine (ValueError), e
    # lo script moriva con un traceback dopo aver compilato tutte le varianti.
    if len(doc):
        doc.save(out)
    else:
        # Un CIECO.pdf di una corsa precedente non deve sopravvivere: il DM lo
        # aprirebbe credendolo il fascicolo di questa.
        out.unlink(missing_ok=True)
    return chiave


def fascicolo_stesso_inizio(coppie: list[tuple[str, Path, int, Path, int, str]], out: Path,
                            seme: int, copri: tuple[float, float, float, float] | None = ZONA_NUMERO
                            ) -> dict:
    """Come ``fascicolo_cieco``, con le pagine già trovate: (variante, PDF base,
    pagina base, PDF variante, pagina variante, partenza), pagine da 0. Il
    numero di pagina si copre: i due lati partono dalla stessa parola ma non
    stanno alla stessa pagina, e il numero direbbe quale lato è più corto."""
    import pymupdf
    rnd = random.Random(seme)
    doc = pymupdf.open()
    chiave = {}
    for variante, base_pdf, nb, var_pdf, nv, partenza in coppie:
        pagine = [(base_pdf, nb, "base"), (var_pdf, nv, variante)]
        rnd.shuffle(pagine)
        sorgenti = []
        for p, n, nome in pagine:
            # la pagina sola, col numero tolto anche dal testo del PDF: coperto
            # a vista ma selezionabile, il numero resterebbe leggibile
            sola = pymupdf.open()
            sola.insert_pdf(pymupdf.open(p), from_page=n, to_page=n)
            if copri:
                sola[0].add_redact_annot(pymupdf.Rect(copri))
                sola[0].apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE)
            sorgenti.append((sola, n, nome))
        w, h = sorgenti[0][0][0].rect.width, sorgenti[0][0][0].rect.height
        foglio = doc.new_page(width=2 * w + 20, height=h + 40)
        foglio.insert_text((20, 26), f"Coppia {len(chiave) + 1}: sinistra o destra?", fontsize=14)
        for lato, (d, n, _) in enumerate(sorgenti):
            x = lato * (w + 20)
            foglio.show_pdf_page(pymupdf.Rect(x, 40, x + w, 40 + h), d, 0)
            if copri:
                foglio.draw_rect(pymupdf.Rect(x + copri[0], 40 + copri[1], x + copri[2],
                                              40 + copri[3]), color=None, fill=(0.78, 0.78, 0.78))
        chiave[str(len(chiave) + 1)] = {"sinistra": sorgenti[0][2], "destra": sorgenti[1][2],
                                        "partenza": partenza,
                                        "pagine": [sorgenti[0][1] + 1, sorgenti[1][1] + 1]}
    if len(doc):
        doc.save(out)
    else:
        out.unlink(missing_ok=True)
    return chiave


def stesso_inizio(mp: Path, out: Path, quante: int, seme: int,
                  ricompila: bool = True,
                  varianti: dict | None = None) -> tuple[dict, dict]:
    """Il fascicolo cieco allo stesso inizio: sceglie le partenze nel sorgente
    (``quante`` per variante, un seme per variante), compila ogni variante con
    le stesse partenze, scarta quelle che peggiorano una misura con tetto e
    mette in coppia le pagine che partono dalla stessa riga."""
    varianti = VARIANTI if varianti is None else varianti
    sorgente = sorgente_del_volume(mp)
    scelte: dict[int, str] = {}
    per_variante: dict[str, list[str]] = {}
    # prima le varianti con poche righe adatte (i box da leggere sono una decina)
    ordine = sorted((n for n in varianti if n != "base"),
                    key=lambda n: ("leggi", "titoli").index(varianti[n][2])
                    if varianti[n][2] in ("leggi", "titoli") else 2)
    for i, nome in enumerate(ordine):
        mostra = varianti[nome][2]
        righe = partenze(sorgente, mostra, quante, seme + i, tuple(scelte))
        per_variante[nome] = []
        for r in righe:
            scelte[r] = f"p{len(scelte) + 1:03d}"
            per_variante[nome].append(scelte[r])
    pdf, misure = {}, {}
    for nome, (valori, _, _) in varianti.items():
        pdf[nome] = (compila_variante(mp, nome, valori, out, scelte) if ricompila
                     else out / f"{nome}.pdf")
        misure[nome] = json.loads((out / f"{nome}.json").read_text(encoding="utf-8"))
    coppie = []
    for nome, nomi in per_variante.items():
        if peggiora(misure["base"], misure[nome]):
            continue
        for k in nomi:
            nb, nv = misure["base"]["partenze"].get(k), misure[nome]["partenze"].get(k)
            if nb is not None and nv is not None:
                coppie.append((nome, pdf["base"], nb, pdf[nome], nv, k))
    random.Random(seme).shuffle(coppie)
    chiave = fascicolo_stesso_inizio(coppie, out / "CIECO.pdf", seme)
    return chiave, misure


def coppie_di_prova(pdf: dict[str, Path], misure: dict[str, dict], quante: int,
                    seme: int) -> list[tuple[str, str, int, int]]:
    """Per ogni prova, ``quante`` pagine ritrovate nella base e nella versione
    peggiorata: (prova, ancora, pagina base, pagina peggiorata), da 0."""
    coppie = []
    for nome, (_, _, mostra) in PROVE.items():
        pagine = {"leggi": misure["base"].get("pagine_leggi"),
                  "titoli": misure["base"].get("pagine_titoli")}.get(mostra)
        trovate = 0
        # Più candidate del necessario: una riga che nella versione peggiorata
        # va a capo in un altro punto non si ritrova, e quella pagina si salta.
        # Le pagine con un box da leggere hanno meno righe lunghe: il box le spezza.
        minimo = 8 if mostra == "leggi" else 20
        for ancora in pagine_campione(pdf["base"], pagine, quante * 6, seme, minimo):
            nb, np_ = pagina_con(pdf["base"], ancora), pagina_con(pdf[nome], ancora)
            if nb is None or np_ is None:
                continue
            coppie.append((nome, ancora, nb, np_))
            trovate += 1
            if trovate == quante:
                break
    return coppie


def rendi_pagina(pdf: Path, n: int, uscita: Path, dpi: int = 110,
                 copri: tuple[float, float, float, float] | None = None) -> None:
    """La pagina ``n`` (da 0) come PNG, con ogni immagine coperta da un
    rettangolo grigio: le coppie della prova escono dal repo verso il giudice,
    e i ritratti dei PG non escono senza il sì del DM. I peggiorati della prova
    toccano testo, margini, titoli e box, che restano visibili."""
    import pymupdf
    pagina = pymupdf.open(pdf)[n]
    for info in pagina.get_image_info():
        pagina.draw_rect(pymupdf.Rect(info["bbox"]), color=None, fill=(0.78, 0.78, 0.78),
                         overlay=True)
    if copri:
        pagina.draw_rect(pymupdf.Rect(copri), color=None, fill=(0.78, 0.78, 0.78), overlay=True)
    pagina.get_pixmap(dpi=dpi).save(uscita)


def prova_verita_nota(mp: Path, out: Path, quante: int, seme: int, dpi: int = 110) -> dict:
    """Le coppie della prova a verità nota: per ognuna due immagini, 1 e 2 in
    ordine casuale, e nella chiave quale delle due è peggiorata."""
    pdf, misure = {}, {}
    for nome, valori in [("base", {})] + [(n, v[0]) for n, v in PROVE.items()]:
        pdf[nome] = compila_variante(mp, nome, valori, out)
        misure[nome] = json.loads((out / f"{nome}.json").read_text(encoding="utf-8"))
    rnd = random.Random(seme)
    cartella = out / "coppie"
    cartella.mkdir(exist_ok=True)
    chiave = {}
    coppie = coppie_di_prova(pdf, misure, quante, seme)
    rnd.shuffle(coppie)
    for i, (nome, ancora, nb, np_) in enumerate(coppie, 1):
        lati = [("base", nb), (nome, np_)]
        rnd.shuffle(lati)
        for lato, (versione, n) in enumerate(lati, 1):
            rendi_pagina(pdf[versione], n, cartella / f"{i:02d}-{lato}.png", dpi)
        chiave[f"{i:02d}"] = {"prova": nome, "peggiorata": 1 if lati[0][0] == nome else 2,
                              "ancora": ancora, "pagine": [lati[0][1] + 1, lati[1][1] + 1]}
    (out / "CHIAVE-PROVA.json").write_text(json.dumps(
        {"prove": {n: PROVE[n][1] for n in PROVE}, "coppie": chiave, "misure": misure},
        indent=1, ensure_ascii=False), encoding="utf-8")
    return chiave


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("manifest")
    ap.add_argument("--out", required=True, help="cartella del fascicolo cieco (fuori dal repo)")
    ap.add_argument("--seme", type=int, default=20261029)
    ap.add_argument("--coppie", type=int, default=4, help="coppie per variante")
    ap.add_argument("--prova", action="store_true",
                    help="prova a verità nota del giudice (R-169): base contro pagine peggiorate "
                         "di proposito, coppie come immagini e CHIAVE-PROVA.json")
    ap.add_argument("--stesso-inizio", action="store_true",
                    help="in ogni coppia le due pagine partono dalla stessa parola, su pagina "
                         "dispari, col numero di pagina coperto (R-169, scelta di Jfs del 16/12)")
    ap.add_argument("--gruppo", choices=sorted(GRUPPI), default="plausibili",
                    help="con --stesso-inizio: le varianti plausibili del fascicolo 2 o quelle "
                         "di leggibilità del fascicolo 3 (R-169)")
    args = ap.parse_args(argv)
    mp, out = Path(args.manifest), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if args.stesso_inizio:
        varianti = GRUPPI[args.gruppo]
        chiave, misure = stesso_inizio(mp, out, args.coppie, args.seme, varianti=varianti)
        for nome in varianti:
            peggio = [] if nome == "base" else peggiora(misure["base"], misure[nome])
            print(f"{nome:22} {misure[nome]['pagine']:>4}  "
                  f"{'scartata: peggiora ' + ', '.join(peggio) if peggio else 'tenuta'}")
        (out / "CHIAVE.json").write_text(json.dumps(
            {"varianti": {n: varianti[n][1] for n in varianti}, "coppie": chiave,
             "misure": misure}, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"{'✓' if chiave else '✗'} {len(chiave)} coppie in {out / 'CIECO.pdf'}; "
              "la chiave in CHIAVE.json")
        return 0 if chiave else 1
    if args.prova:
        chiave = prova_verita_nota(mp, out, args.coppie, args.seme)
        attese = args.coppie * len(PROVE)
        print(f"{'✓' if len(chiave) == attese else '✗'} {len(chiave)} coppie su {attese} in "
              f"{out / 'coppie'}; la chiave in CHIAVE-PROVA.json")
        return 0 if len(chiave) == attese else 1
    pdf, misure = {}, {}
    for nome, (valori, _, _) in VARIANTI.items():
        pdf[nome] = compila_variante(mp, nome, valori, out)
        misure[nome] = json.loads((out / f"{nome}.json").read_text(encoding="utf-8"))
    print(f"{'variante':22} {'pag':>4} {'interl':>6} {'<7pt':>5} {'marg':>5} {'spezz':>5}  esito")
    tenute = []
    for nome, (_, descrizione, _) in VARIANTI.items():
        m = misure[nome]
        peggio = [] if nome == "base" else peggiora(misure["base"], m)
        esito = "scartata: peggiora " + ", ".join(peggio) if peggio else "tenuta"
        print(f"{nome:22} {m['pagine']:>4} {m['interlinea'] or '-':>6} {m['testi_sotto_minimo']:>5} "
              f"{m['fuori_margine']:>5} {m['schede_spezzate']:>5}  {esito}")
        if nome != "base" and not peggio:
            tenute.append(nome)
    coppie, provate = [], 0
    for i, nome in enumerate(tenute):
        mostra = VARIANTI[nome][2]
        pagine = {"leggi": misure["base"].get("pagine_leggi"),
                  "titoli": misure["base"].get("pagine_titoli")}.get(mostra)
        minimo = 8 if mostra == "leggi" else 20
        # Più candidate del necessario, come in `coppie_di_prova`: una variante
        # che cambia la giustezza manda a capo le righe altrove, e una riga che
        # non si ritrova nella variante farebbe sparire la coppia dal fascicolo.
        # Un seme per variante: con lo stesso tutte userebbero le stesse pagine.
        trovate = 0
        for ancora in pagine_campione(pdf["base"], pagine, args.coppie * 6,
                                      args.seme + i, minimo):
            provate += 1
            if pagina_con(pdf["base"], ancora) is None or pagina_con(pdf[nome], ancora) is None:
                continue
            coppie.append((nome, pdf["base"], pdf[nome], ancora))
            trovate += 1
            if trovate == args.coppie:
                break
    random.Random(args.seme).shuffle(coppie)
    chiave = fascicolo_cieco(coppie, out / "CIECO.pdf", args.seme)
    (out / "CHIAVE.json").write_text(json.dumps(
        {"varianti": {n: VARIANTI[n][1] for n in VARIANTI}, "coppie": chiave,
         "misure": misure}, indent=1, ensure_ascii=False), encoding="utf-8")
    if chiave:
        print(f"✓ {len(chiave)} coppie in {out / 'CIECO.pdf'}; la chiave in CHIAVE.json")
        return 0
    if not coppie and not provate:
        # Nessuna variante tenuta, o nessuna pagina con abbastanza testo: non e' un errore.
        print("✓ nessuna coppia da mettere alla cieca (nessuna variante tenuta o booklet troppo "
              "corto): niente CIECO.pdf; le misure sono in CHIAVE.json")
        return 0
    # Coppie fornite e nessuna ritrovata nei PDF: l'ancora non corrisponde, e un
    # fascicolo vuoto dato per buono farebbe scegliere il DM su niente.
    print(f"✗ {len(coppie) or provate} coppie in ingresso, nessuna ritrovata nei PDF: "
          "niente CIECO.pdf (l'ancora di testo non compare in una delle due versioni)", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
