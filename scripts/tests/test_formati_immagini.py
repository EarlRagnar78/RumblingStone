"""Ogni `Image.open` del repo dichiara i formati che accetta, e il TIFF non c'è.

Perché: ImageMath di Pillow 13.0.0 va in SIGFPE con un TIFF a 32 bit con segno
(GHSA-rr9w-vmjp-9cg9). Non c'è una versione corretta, e nel repo non esiste nessun
TIFF: aprire solo i formati che usiamo toglie la strada al difetto senza aspettare
la correzione. L'esclusione in pip-audit resta, perché quello guarda la versione del
pacchetto e non come la usiamo.

Il censimento: scripts/ e converters/, senza i test, il vendor e gli esperimenti
archiviati (`plans/esperimenti/`, solo lettura). Formati ammessi: PNG, JPEG, WEBP; i due
convertitori di pagine di terzi aggiungono GIF, perché le pagine salvate ne contengono.
"""
from __future__ import annotations

import ast
import io
import unittest
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
AMMESSI = {"PNG", "JPEG", "WEBP"}
AMMESSI_CONVERTITORI = AMMESSI | {"GIF"}
CARTELLE = ("scripts", "converters")
ESCLUSE = ("tests", "_vendor", "node_modules")


def _file():
    for c in CARTELLE:
        for p in sorted((RADICE / c).rglob("*.py")):
            if not any(x in p.parts for x in ESCLUSE):
                yield p


def _aperture(p: Path):
    try:
        albero = ast.parse(p.read_text(encoding="utf-8"))
    except (SyntaxError, UnicodeDecodeError):
        return
    for n in ast.walk(albero):
        if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "open"
                and isinstance(n.func.value, ast.Name) and n.func.value.id == "Image"):
            yield n


class TestFormatiDichiarati(unittest.TestCase):
    def test_ogni_image_open_dichiara_i_formati(self):
        senza, fuori = [], []
        n = 0
        for p in _file():
            ammessi = AMMESSI_CONVERTITORI if "converters" in p.parts else AMMESSI
            for call in _aperture(p):
                n += 1
                kw = [k for k in call.keywords if k.arg == "formats"]
                rel = f"{p.relative_to(RADICE)}:{call.lineno}"
                if not kw:
                    senza.append(rel)
                    continue
                try:
                    valori = set(ast.literal_eval(kw[0].value))
                except (ValueError, TypeError):
                    senza.append(rel + " (formati non letterali)")
                    continue
                if not valori <= ammessi:
                    fuori.append(f"{rel}: {sorted(valori - ammessi)}")
        self.assertGreater(n, 0, "il censimento non ha trovato nessuna apertura: il test non misura")
        self.assertEqual(senza, [], "Image.open senza formats=")
        self.assertEqual(fuori, [], "formati fuori dall'elenco ammesso")


class TestTiffRifiutato(unittest.TestCase):
    def setUp(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow non installata")
        self.Image = Image

    def _bytes(self, formato):
        b = io.BytesIO()
        self.Image.new("RGB", (4, 4)).save(b, formato)
        b.seek(0)
        return b

    def test_un_tiff_non_si_apre(self):
        from PIL import UnidentifiedImageError
        with self.assertRaises(UnidentifiedImageError):
            self.Image.open(self._bytes("TIFF"), formats=("PNG", "JPEG", "WEBP"))

    def test_un_tiff_a_32_bit_con_segno_non_si_apre(self):
        """Il caso del difetto: modo I (32 bit con segno) salvato come TIFF."""
        from PIL import UnidentifiedImageError
        b = io.BytesIO()
        self.Image.new("I", (1, 1)).save(b, "TIFF")
        b.seek(0)
        with self.assertRaises(UnidentifiedImageError):
            self.Image.open(b, formats=("PNG", "JPEG", "WEBP"))

    def test_i_formati_che_usiamo_si_aprono(self):
        for f in ("PNG", "JPEG", "WEBP"):
            with self.Image.open(self._bytes(f), formats=("PNG", "JPEG", "WEBP")) as im:
                self.assertEqual(im.size, (4, 4), f)


if __name__ == "__main__":
    unittest.main()
