"""Un gruppo dichiarato da un richiamo conserva il suo segno (R-346).

La #1129 ha rinominato «Balestrieri Torre Est» in «Torre Est: 10 balestrieri»:
il ruolo si legge dal nome, e dieci pedine sono rimaste dischi senza balestra
sulla 2A approvata. Qui il richiamo di una schiera deve dare un ruolo alla sua
casella, su ogni mappa con «@stile simboli».
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import render_map_svg as R  # noqa: E402

# Schiere disegnate come dischi senza segno nelle mappe che Jfs ha approvato:
# la colonna mista dei superstiti di 3Y (nani e portatori).
SENZA_SEGNO_APPROVATI = ("Colonna superstiti",)

MASTER = sorted(ROOT.glob("0[0-9]_*/**/*.md"))


def _mappe():
    for f in MASTER:
        for g in R.extract_maps(f.read_text(encoding="utf-8")):
            if R.stile_nuovo(g):
                yield f"{f.stem}:{g['title'][:30]}", g


def _macchia(rows, rm, da):
    emoji = rows[da[1] + rm][da[0]]
    viste, coda = {da}, [da]
    while coda:
        c, r = coda.pop()
        for p in ((c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)):
            riga = rows.get(p[1] + rm, [])
            if p not in viste and 0 <= p[0] < len(riga) and riga[p[0]] == emoji:
                viste.add(p)
                coda.append(p)
    return viste


def senza_segno(grid):
    """I richiami di una schiera (tre o più pedine alleate) rimasti senza ruolo."""
    ann = R.parse_annotations(grid["annotations"])
    rows, rm = grid["rows"], min(grid["rows"])
    ruoli = R._ruoli(rows, ann)
    esito = []
    for m in ann["marks"]:
        p = (m["coord"][0], m["coord"][1] - rm)
        emoji = rows[m["coord"][1]][p[0]]
        if m.get("sigla") or m.get("capo") or emoji != "🔵" or m["text"].startswith(SENZA_SEGNO_APPROVATI):
            continue
        if len(_macchia(rows, rm, p)) >= 3 and p not in ruoli:
            esito.append(m["text"])
    return esito


class TestSegnoDeiGruppi(unittest.TestCase):

    def test_ogni_schiera_ha_il_suo_segno(self):
        mappe = list(_mappe())
        self.assertTrue(mappe, "nessuna mappa con lo stile nuovo")
        for nome, grid in mappe:
            with self.subTest(nome):
                self.assertEqual(senza_segno(grid), [])

    def test_la_prova_vede_il_nome_che_non_comincia_dal_ruolo(self):
        finta = {"rows": {1: ["🔵"] * 3}, "annotations": ["@mark 1 ; A1 ; Torre Est: 3 balestrieri"]}
        self.assertEqual(senza_segno(finta), ["Torre Est: 3 balestrieri"])
        finta["annotations"] = ["@mark 1 ; A1 ; Balestrieri Torre Est: 3"]
        self.assertEqual(senza_segno(finta), [])

    def test_la_copia_dm_della_3z_e_il_foglio_comune_piu_la_rotta_del_round_4(self):
        mappe = ROOT / "08_La Battaglia Di Hammerfist" / "Mappe"

        def leggi(nome):
            testo = (mappe / nome).read_text(encoding="utf-8")
            return next(g for g in R.extract_maps(testo) if "3Z" in g["title"])

        comune = leggi("Hammerfist-L3-REVISED-Ultra-Clear.md")
        dm = leggi("ARC08-MAPPA-3Z-COPIA-DM.md")
        self.assertEqual(dm["rows"], comune["rows"])
        in_piu = [a for a in dm["annotations"] if a not in comune["annotations"]]
        self.assertEqual(len(in_piu), 1)
        self.assertTrue(in_piu[0].startswith("@path Round 4"))
        self.assertEqual([a for a in comune["annotations"] if a not in dm["annotations"]], [])
