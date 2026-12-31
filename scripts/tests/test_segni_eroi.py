"""Pregen, Re e Madre Dagmar compaiono solo col segnalino dorato, le Cantatrici
con la nota. Controlla ogni mappa dell'Arco 08; con dei file come argomento
(`python3 scripts/tests/test_segni_eroi.py FILE...`) controlla quelli."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import render_map_svg as R  # noqa: E402


def setUpModule():        # i segni di R-346 sono opt-in: queste prove li accendono
    global _STILE_PRIMA
    _STILE_PRIMA, R.STILE = R.STILE, "simboli"


def tearDownModule():
    R.STILE = _STILE_PRIMA

# chi ha il segnalino dorato, come lo può scrivere un richiamo («Dana» è Madre Dagmar)
NOMI = {"BG": r"\bBorin\b", "DO": r"\bDara\b", "NC": r"\bNala\b", "HR": r"\bHarbek\b",
        "RT": r"\bThorek\b(?!\s+[IVL]+\b)", "MD": r"\b(?:Dagmar|Dana)\b"}
_CITAZIONE = re.compile(r"(?:curato da|vicino a|accanto a(?:l)?)\s+(?:Madre\s+)?(?:Dana|Dagmar)", re.IGNORECASE)


def scostamenti(grid: dict) -> list[str]:
    """Che cosa manca in una mappa: un nome senza il suo tondo dorato, le Cantatrici senza nota."""
    ann = R.parse_annotations(grid.get("annotations", []) or [])
    testi = [m["text"] for m in ann["marks"]] + [z["text"] for z in ann["zones"]]
    if not testi:
        return []
    svg = R.render_svg(grid, "p.md")
    dorati = set(re.findall(r'class="pedina-nominata"[^>]*/>(?:(?!<g |<circle class).)*?<text[^>]*>(\w\w)</text>',
                            svg, re.DOTALL))
    detti = [_CITAZIONE.sub("", t) for t in testi]
    esito = [f"{sigla} senza segnalino dorato: «{t}»" for sigla, nome in NOMI.items() if sigla not in dorati
             for t in detti[:len(ann["marks"])] if re.search(nome, t, re.IGNORECASE)]
    if any(re.search(r"\bcant[ai]tric", t, re.IGNORECASE) for t in testi[:len(ann["marks"])]) \
            and 'class="cantatrice"' not in svg:
        esito.append("Cantatrici senza la nota")
    return esito


def mappe(files) -> list[tuple[str, int, dict]]:
    return [(str(f), n, g) for f in files for n, g in enumerate(R.extract_maps(Path(f).read_text("utf-8")), 1)]


def mappe_arco08() -> list:
    return sorted(p for p in ROOT.glob("08_*/**/*.md") if "_ARCHIVIO" not in p.parts)


class SegniEroiTest(unittest.TestCase):
    def test_in_ogni_mappa_dell_arco_08(self):
        viste = mappe(mappe_arco08())
        self.assertGreater(len(viste), 8)
        for f, n, grid in viste:
            with self.subTest(mappa=f"{Path(f).name} #{n}"):
                self.assertEqual(scostamenti(grid), [])

    def test_dana_e_madre_dagmar(self):
        self.assertEqual(R._sigla_eroe("Madre Dana (stazione di cura)"), "MD")


if __name__ == "__main__":
    totale = 0
    for f, n, grid in mappe(sys.argv[1:] or mappe_arco08()):
        esito = scostamenti(grid)
        totale += len(esito)
        print(f"{Path(f).name} #{n} {grid.get('title', '')[:60]}: {'ok' if not esito else esito}")
    sys.exit(1 if totale else 0)
