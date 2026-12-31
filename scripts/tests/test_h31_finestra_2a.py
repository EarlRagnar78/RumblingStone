"""La H3-1 è una finestra della 2A: ogni cella coincide, salvo le differenze dichiarate.

Hammerfist, lotto 3. La mappa H3-1 (cortile sfondato) è il cortile interno della
MAPPA 2A (L2) con la Porta Interna e l'inizio del cortile esterno. La
corrispondenza è fissa: cella H3 (colonna c, riga r) = cella 2A (colonna c+24,
riga r+17), e il contratto della H3-1 deve dire la stessa terra della 2A, salvo
quello che nella scena è cambiato (incendi, pozze d'acido, porta sbarrata).

Il test compila i due contratti **senza** `units` e `movements` (sono i segnalini
e i percorsi, non il terreno) e confronta ogni cella della finestra:

- una differenza che non sta nella lista `DIFFERENZE_VOLUTE` fa fallire il test;
- una voce della lista che non corrisponde più a una differenza reale fa fallire
  il test (la lista non cresce di voci morte).

Se una differenza non si sa giustificare, non si mette in lista: si allinea la
H3-1 alla 2A e si dice perché (vedi il resoconto della PR).
"""
from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import compile_map_json as C  # noqa: E402

MAPPE = ROOT / "08_La Battaglia Di Hammerfist" / "Mappe" / "fortezza-json"
H31 = MAPPE / "HF-H3-1-cortile-sfondato.json"
DUE_A = MAPPE / "HF-2A-fortezza.json"

# cella H3 -> cella 2A: colonna +24, riga +17
OFFSET_COL = 24
OFFSET_RIGA = 17

# Differenze volute: (cella o intervallo H3, simbolo H3, simbolo 2A, motivo).
DIFFERENZE_VOLUTE = [
    ("AL4:AO4", "🔒", "🚪",
     "porta dell'atrio sbarrata dall'interno: gli orchi la sfondano dopo la ritirata; "
     "la 2A la mostra aperta, al giorno 3"),
    ("AB21:AE22", "🔥", "⬜",
     "incendi delle baracche ai lati della Porta Interna, residui del soffio del drago"),
    ("AO21:AR22", "🔥", "⬜",
     "incendi delle baracche ai lati della Porta Interna, residui del soffio del drago"),
    ("Q10", "🧫", "⬜", "pozza d'acido residua del soffio del drago"),
    ("AM14", "🧫", "⬜", "pozza d'acido residua del soffio del drago"),
    ("E29", "🕳", "🌉", "ponticello della torretta ovest: tolto dalla Scena 7; la 2A lo mostra al suo posto"),
    ("BP29", "🕳", "🌉", "ponticello della torretta est, come E29"),
    ("Y19", "🧫", "⬜", "pozza d'acido residua del soffio del drago"),
    ("BA17", "🧫", "⬜", "pozza d'acido residua del soffio del drago"),
]


def _colonna(lettere: str) -> int:
    n = 0
    for ch in lettere:
        n = n * 26 + (ord(ch) - 64)
    return n - 1  # 0-based


def _nome(c: int) -> str:
    s = ""
    c += 1
    while c:
        c, r = divmod(c - 1, 26)
        s = chr(65 + r) + s
    return s


def _celle(voce: str) -> list[tuple[int, int]]:
    """'AL4:AO4' o 'Q10' -> lista di (colonna 0-based, riga 1-based)."""
    parti = voce.split(":")
    da = re.match(r"([A-Z]+)(\d+)$", parti[0])
    a = re.match(r"([A-Z]+)(\d+)$", parti[-1])
    c0, r0 = _colonna(da.group(1)), int(da.group(2))
    c1, r1 = _colonna(a.group(1)), int(a.group(2))
    return [(c, r) for r in range(r0, r1 + 1) for c in range(c0, c1 + 1)]


def _griglia(percorso: Path) -> list[list[str]]:
    spec = json.loads(percorso.read_text(encoding="utf-8"))
    spec["units"] = []
    spec["movements"] = []
    spec = C.normalize_units(spec)
    cols, rows = C.validate(spec)
    return C.paint(spec, cols, rows)


class TestH31FinestraDa2A(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h31 = _griglia(H31)
        cls.due_a = _griglia(DUE_A)

    def test_dimensioni_della_finestra(self):
        self.assertEqual(len(self.h31), 40)
        self.assertEqual(len(self.h31[0]), 72)
        self.assertGreaterEqual(len(self.due_a), OFFSET_RIGA + 40)
        self.assertGreaterEqual(len(self.due_a[0]), OFFSET_COL + 72)

    def test_ogni_cella_coincide_salvo_le_differenze_volute(self):
        attese = {}
        for voce, h, a, _motivo in DIFFERENZE_VOLUTE:
            for c, r in _celle(voce):
                attese[(c, r)] = (h, a)
        inattese = []
        for r in range(1, 41):
            for c in range(72):
                simbolo_h31 = self.h31[r - 1][c]
                simbolo_2a = self.due_a[r - 1 + OFFSET_RIGA][c + OFFSET_COL]
                if simbolo_h31 == simbolo_2a:
                    continue
                if (c, r) in attese and attese[(c, r)] == (simbolo_h31, simbolo_2a):
                    continue
                inattese.append(f"{_nome(c)}{r} (H3-1 {simbolo_h31}, 2A {simbolo_2a})")
        self.assertEqual(inattese, [], "differenze H3-1/2A non dichiarate: " + "; ".join(inattese))

    def test_nessuna_voce_della_lista_e_morta(self):
        morte = []
        for voce, h, a, _motivo in DIFFERENZE_VOLUTE:
            for c, r in _celle(voce):
                simbolo_h31 = self.h31[r - 1][c]
                simbolo_2a = self.due_a[r - 1 + OFFSET_RIGA][c + OFFSET_COL]
                if (simbolo_h31, simbolo_2a) != (h, a):
                    morte.append(f"{_nome(c)}{r}: attesa {h}/{a}, trovata {simbolo_h31}/{simbolo_2a}")
        self.assertEqual(morte, [], "voci della lista non più vere: " + "; ".join(morte))


if __name__ == "__main__":
    unittest.main()
