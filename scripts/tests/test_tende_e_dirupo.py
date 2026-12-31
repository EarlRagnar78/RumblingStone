"""Tende, dirupo e carri coi segni di R-346 (`@tenda`, `@dirupo`, 🛢 detto «carro»):
ciò che il testo nomina si riconosce dal disegno, e nessuna rotta lo attraversa."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import render_map_pianta as P  # noqa: E402
import render_map_svg as R  # noqa: E402
from tests.test_collaudo_mappe import _codici, _master  # noqa: E402


def setUpModule():        # i segni di R-346 sono opt-in: queste prove li accendono
    global _STILE_PRIMA
    _STILE_PRIMA, R.STILE = R.STILE, "simboli"


def tearDownModule():
    R.STILE = _STILE_PRIMA


def _griglia(note, celle=()):
    righe = [["⬜"] * 12 for _ in range(8)]
    for c, r, e in celle:
        righe[r][c] = e
    return {"rows": {i + 1: r for i, r in enumerate(righe)}, "filled": set(), "title": "prova",
            "annotations": list(note), "local_legend": {}}


def _rese(griglia):
    yield R.render_svg(griglia, "prova.md")
    for stampa in (False, True):
        yield P.render_pianta(griglia, "prova.md", stampa)


def _legenda(griglia):
    return "".join(R.pagine_legenda(griglia, "prova.md", "pianta"))


class CancelloSfondatoTest(unittest.TestCase):
    def test_la_targhetta_non_migra_su_un_portone_lontano(self):
        lontano = (R.Box(100, 100, 160, 140), R.Box(100, 139, 160, 141))
        zona = R.Box(100, 900, 160, 920)          # il varco sfondato: qui non c'e' piu' un portone
        self.assertIsNone(R._portone_della_zona(zona, [lontano]))

    def test_il_portone_in_piedi_resta_il_bersaglio(self):
        qui = (R.Box(100, 880, 160, 940), R.Box(100, 939, 160, 941))
        lontano = (R.Box(100, 100, 160, 140), R.Box(100, 139, 160, 141))
        zona = R.Box(110, 900, 150, 920)
        self.assertEqual(R._portone_della_zona(zona, [lontano, qui]), qui)


class TendaTest(unittest.TestCase):
    def test_ogni_tenda_ha_il_suo_disegno_in_tutte_le_rese(self):
        g = _griglia(["@tenda B2-C3", "@tenda F2-G3"], [(1, 1, "🔴")])
        for svg in _rese(g):
            self.assertEqual(svg.count('class="tenda"'), 2)
        self.assertIn("Tenda", _legenda(g))

    def test_il_telo_sta_sotto_le_pedine(self):
        svg = R.render_svg(_griglia(["@tenda B2-C3"], [(1, 1, "🔴")]), "prova.md")
        self.assertIn("url(#g_", svg[svg.index('class="tenda"'):])     # la pedina viene dopo


class DirupoTest(unittest.TestCase):
    NOTE = ["@dirupo A1-C8 ; E ; 40 m"]

    def _griglia(self):
        return _griglia(self.NOTE, [(c, r, "⛰") for c in range(3) for r in range(8)])

    def test_il_dirupo_dice_la_caduta_in_tutte_le_rese(self):
        for svg in _rese(self._griglia()):
            self.assertIn('class="dirupo"', svg)
            self.assertIn('class="ciglio"', svg)
            self.assertIn("DIRUPO −40 m", svg)

    def test_la_legenda_dice_dirupo_e_non_montagne(self):
        testo = _legenda(self._griglia())
        self.assertIn("Dirupo", testo)
        self.assertNotIn("Montagne", testo)


class CarroTest(unittest.TestCase):
    def _griglia(self):
        return _griglia(["@zone B4-D4 ; Carri dei rifornimenti"], [(c, 3, "🛢") for c in (1, 2, 3)])

    def test_il_barile_detto_carro_si_disegna_da_carro(self):
        for svg in _rese(self._griglia()):
            self.assertEqual(svg.count('class="carro"'), 3 + (1 if 'class="voce-carro"' in svg else 0))

    def test_la_legenda_dice_carro_e_non_barile(self):
        testo = _legenda(self._griglia())
        self.assertIn("Carro", testo)
        self.assertNotIn("Barile", testo)

    def test_senza_la_parola_resta_un_barile(self):
        svg = R.render_svg(_griglia([], [(1, 3, "🛢")]), "prova.md")
        self.assertNotIn('class="carro"', svg)


class RottaTest(unittest.TestCase):
    """La freccia non attraversa una tenda né un dirupo."""
    CAMPO = ["⬜⬜⬜⬜⬜⬜"] * 4

    def _bloccate(self, *direttive):
        p = _master(Path(tempfile.mkdtemp()), "m.md", self.CAMPO, ["@stile simboli", *direttive])
        return _codici(p).count("freccia/bloccata")

    def test_attraverso_la_tenda(self):
        self.assertEqual(self._bloccate("@tenda C1-D2", "@path giro ; A1 F1"), 1)

    def test_attraverso_il_dirupo(self):
        self.assertEqual(self._bloccate("@dirupo C1-D4 ; E ; 40 m", "@path giro ; A1 F1"), 1)

    def test_accanto_passa(self):
        self.assertEqual(self._bloccate("@tenda C1-D2", "@path giro ; A3 F3"), 0)



class PonteDiPietraTest(unittest.TestCase):
    def test_il_ponte_di_pietra_non_ha_tavole(self):
        g = _griglia(["@zone C2-D7 ; Ponte di pietra, senza parapetti"],
                     [(c, r, "🌉") for c in (2, 3) for r in range(1, 7)])
        svg = R.render_svg(g, "prova.md")
        self.assertIn('class="ponte-pietra"', svg)
        self.assertNotIn('class="tavola"', svg)
        self.assertIn("Ponte di pietra", _legenda(g))
        self.assertNotIn("Ponte / passerella", _legenda(g))


class DirupoDueCigliTest(unittest.TestCase):
    def test_un_vuoto_fra_due_sponde_ha_due_cigli_e_una_scritta(self):
        g = _griglia(["@dirupo A2-L7 ; NS ; 60 m"])
        svg = R.render_svg(g, "prova.md")
        self.assertEqual(svg.count('class="ciglio"'), 2)
        self.assertEqual(svg.count("DIRUPO −60 m"), 1)


class PedineInScalaTest(unittest.TestCase):
    """«@pedine 5»: il numero di pedine di un reparto segue la scala scritta in legenda."""

    def _griglia(self, quante):
        return _griglia(["@pedine 5", "@mark 1 ; B2 ; 20 War Adepts"], [(c, 1, "🔴") for c in range(1, 1 + quante)])

    def _codici(self, quante):
        with tempfile.TemporaryDirectory() as d:
            riga = "⬜" + "🔴" * quante + "⬜" * (9 - quante)
            righe = ["⬜" * 10, riga, "⬜" * 10]
            return _codici(_master(Path(d), "p.md", righe,
                                   ["@north N", "@stile simboli", "@pedine 5", "@mark 1 ; B2 ; 20 War Adepts"]))

    def test_morde_se_il_reparto_ha_troppe_pedine(self):
        self.assertIn("pedine/scala", self._codici(8))

    def test_tace_se_il_numero_segue_la_scala(self):
        self.assertNotIn("pedine/scala", self._codici(4))

    def test_un_reparto_di_due_pedine_tiene_il_suo_nome(self):
        g = _griglia(["@pedine 5", "@mark 1 ; B2 ; 10 Shamani"], [(1, 1, "🔴"), (2, 1, "🔴")])
        self.assertIn("10 Shamani", [x["nome"] for x in R._gruppi(g["rows"], R.parse_annotations(g["annotations"]))])

    def test_la_legenda_dice_la_scala(self):
        self.assertIn("1 pedina = 5 creature", _legenda(self._griglia(4)))

if __name__ == "__main__":
    unittest.main()


class CrepeTest(unittest.TestCase):
    """`@crepe <area>`: il muro lesionato si riconosce dal disegno (MAPPA 4)."""

    def _griglia(self):
        return _griglia(["@crepe B2-D4"], [(c, r, "🏰") for c in range(1, 4) for r in range(1, 4)])

    def test_le_crepe_ci_sono_in_tutte_le_rese_e_in_legenda(self):
        for svg in _rese(self._griglia()):
            self.assertIn('class="crepe"', svg)
        self.assertIn("Crepe", _legenda(self._griglia()))

    def test_le_crepe_stanno_sopra_il_muro(self):
        svg = R.render_svg(self._griglia(), "prova.md")
        self.assertGreater(svg.index('class="crepe"'), svg.index("url(#t_"))


class ArieteTest(unittest.TestCase):
    def test_il_tronco_detto_ariete_si_disegna_da_ariete(self):
        g = _griglia(["@zone B4-B4 ; Ariete gigante"], [(1, 3, "🪵")])
        for svg in _rese(g):
            self.assertIn('class="ariete"', svg)
        testo = _legenda(g)
        self.assertIn("Ariete", testo)
        self.assertNotIn("Detriti e travi", testo)


class BrecciaTest(unittest.TestCase):
    """La MAPPA 4: la breccia si sale, le crepe si vedono anche sul camminamento."""
    CINTA = "@zone A2-L3 ; Camminamento della cinta sud, 3 m, merlatura a sud"

    def test_le_crepe_stanno_sopra_il_camminamento(self):
        g = _griglia([self.CINTA, "@crepe B2-J3"], [(c, r, "🏰") for c in range(12) for r in (1, 2)])
        for svg in _rese(g):
            self.assertIn('class="camminamento"', svg)
            self.assertGreater(svg.index('class="crepe"'), svg.rindex('class="camminamento"'))

    def test_le_macerie_di_una_breccia_non_sono_un_ghiaione(self):
        celle = [(c, r, "🏰") for c in range(12) for r in (1, 2)]
        celle += [(c, r, "🪨") for c in range(4, 8) for r in (3, 4, 5)]
        g = _griglia([self.CINTA], celle)
        self.assertIn("Ghiaione", R.render_svg(g, "prova.md"))
        g = _griglia([self.CINTA, "@zone E4-H6 ; Breccia con rampa di macerie"], celle)
        for svg in _rese(g):
            self.assertNotIn("Ghiaione", svg)
