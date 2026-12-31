"""Veterani nani e cartigli di composizione (`@composizione`) delle mappe d'assedio."""
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import render_map_svg as R  # noqa: E402


def setUpModule():        # i segni di R-346 sono opt-in: queste prove li accendono
    global _STILE_PRIMA
    _STILE_PRIMA, R.STILE = R.STILE, "simboli"


def tearDownModule():
    R.STILE = _STILE_PRIMA


def _svg(note):
    righe = [["⬜"] * 24 for _ in range(12)]
    for r in (2, 3):                     # dieci difensori nell'area A, dieci fuori
        for c in range(1, 6):
            righe[r][c] = "🔵"
            righe[r][c + 14] = "🔵"
    return R.render_svg({"rows": {i + 1: r for i, r in enumerate(righe)}, "filled": set(),
                         "title": "prova", "annotations": list(note), "local_legend": {}}, "prova.md")


class VeteraniNaniTest(unittest.TestCase):
    def test_il_veterano_nano_e_un_disco_blu_coi_galloni(self):
        svg = _svg(["@ruolo B3-F4 ; veterani"])
        pedina = re.search(r'<g class="ruolo" data-ruolo="veterani" data-pedina="🔵">(.*?)</g>', svg).group(1)
        self.assertIn('class="sagoma veterano"', pedina)
        self.assertIn(R.SYMBOLS["🔵"]["fill"], pedina)

    def test_la_legenda_distingue_il_nano_dall_hobgoblin(self):
        svg = _svg(["@ruolo B3-F4 ; veterani"])
        self.assertIn("Veterano nano (due galloni)", svg)
        self.assertNotIn("Hobgoblin veterano", svg)


class ComposizioneTest(unittest.TestCase):
    NOTE = ["@ruolo B3-F4 ; veterani",
            "@composizione B3-F4 ; B7 ; BASTIONE ; 20 veterani ; 1 balestriere ; 4 ingegnere ; 10 - di scorta"]

    def _cartiglio(self, svg):
        return re.search(r'<g class="composizione"[^>]*>(.*?)</g><!--/composizione-->', svg, re.S).group(1)

    def test_il_cartiglio_dice_titolo_e_quantita(self):
        testi = re.findall(r"<text[^>]*>([^<]*)</text>", self._cartiglio(_svg(self.NOTE)))
        self.assertEqual(testi, ["BASTIONE", "20 veterani", "1 balestriere", "4 serventi", "10 di scorta"])

    def test_il_cartiglio_parte_dalla_casella_data_e_ha_un_filo(self):
        svg = _svg(self.NOTE)
        ox, oy = map(float, re.search(r'data-griglia="([^"]+)"', svg).group(1).split()[:2])
        dentro = self._cartiglio(svg)
        x, y = map(float, re.search(r'<rect x="([\d.]+)" y="([\d.]+)"', dentro).groups())
        self.assertEqual((x, y), (ox + R.CELL, oy + 6 * R.CELL))
        self.assertIn('class="filo"', dentro)

    def test_dentro_l_area_tacciono_le_targhette_dei_blocchi(self):
        senza = _svg([])
        con = _svg(["@composizione B3-F4 ; B7 ; BASTIONE ; 10 -"])
        self.assertEqual(senza.count(">×10</text>"), 2)
        self.assertEqual(con.count(">×10</text>"), 1)

    def test_la_forma_breve_della_2a_tace_le_targhette_senza_cartiglio(self):
        svg = _svg(["@composizione B3-F4 ; BASTIONE"])
        self.assertEqual(svg.count(">×10</text>"), 1)
        self.assertNotIn('class="composizione"', svg)

    def test_senza_conto_toglie_la_cifra_e_lascia_il_nome(self):
        nome = ["@mark 1 ; B3 ; Orchi Berserker"]
        self.assertIn(">Orchi Berserker ×10</text>", _svg(nome))
        svg = _svg(nome + ["@forze B3-F4 ; senza conto"])
        self.assertIn(">Orchi Berserker</text>", svg)
        self.assertNotIn("Orchi Berserker ×", svg)
        self.assertEqual(svg.count(">×10</text>"), 1)       # fuori dall'area il conto resta

    def test_una_riga_scritta_male_non_disegna_niente(self):
        self.assertNotIn('class="composizione"', _svg(["@composizione B3-F4 ; B7 ; BASTIONE ; venti veterani"]))


class LegendaDeiNumeriTest(unittest.TestCase):
    """Dove il cartiglio resta di soli numeri, la legenda di stampa dice chi conta ogni segno."""

    @staticmethod
    def _griglia(libera_righe):
        righe = [["⬜"] * 30 if r in libera_righe else ["🔵"] * 30 for r in range(20)]
        return {"rows": {i + 1: r for i, r in enumerate(righe)}, "filled": set(), "title": "prova",
                "annotations": ["@stile simboli", "@composizione A1-AD20 ; A11 ; BASTIONE ; 16 balestriere ; 4 - di scorta"],
                "local_legend": {}}

    def _fogli(self, griglia, tema):
        mappa = R.render_svg(griglia, "prova.md", tema, "mappa", True)
        legenda = " ".join(re.findall(r">([^<>]*)<", "".join(R.pagine_legenda(griglia, "prova.md", tema))))
        return mappa, legenda

    def test_cartiglio_di_soli_numeri_la_legenda_spiega_i_segni(self):
        for tema in ("pergamena", "pianta"):
            with self.subTest(tema=tema):
                mappa, legenda = self._fogli(self._griglia({10}), tema)
                self.assertIn('data-forma="stretta"', mappa)
                self.assertIn("BASTIONE: 16 balestrieri", legenda)
                self.assertIn("BASTIONE: 4 di scorta", legenda)

    def test_la_legenda_non_dipende_da_chi_la_chiede(self):
        # validate_maps rende il foglio con render_svg, il comando con pagine_legenda
        for tema in ("pergamena", "pianta"):
            with self.subTest(tema=tema):
                griglia = self._griglia({10})
                self.assertEqual(R.render_svg(griglia, "prova.md", tema, "legenda", True),
                                 R.pagine_legenda(griglia, "prova.md", tema)[0])

    def test_cartiglio_intero_la_legenda_non_lo_ripete(self):
        for tema in ("pergamena", "pianta"):
            with self.subTest(tema=tema):
                mappa, legenda = self._fogli(self._griglia(set(range(8, 15))), tema)
                self.assertNotIn('data-forma="stretta"', mappa)
                self.assertNotIn("BASTIONE: 16 balestrieri", legenda)


class CostoDelCartiglioTest(unittest.TestCase):
    """Cercare il posto non costa un filo per ogni casella del foglio (validate_maps
    passava da 11 s a 7 minuti). Si contano le chiamate, non i secondi."""

    def test_il_filo_si_calcola_solo_sui_posti_in_gara(self):
        righe = [["⬜"] * 60 for _ in range(60)]
        for r in (2, 3):
            for c in range(1, 6):
                righe[r][c] = "🔵"
        griglia = {"rows": {i + 1: r for i, r in enumerate(righe)}, "filled": set(), "title": "prova",
                   "local_legend": {},
                   "annotations": ["@stile simboli", "@composizione B3-F4 ; B3 ; BASTIONE ; 10 veterani"]}
        with mock.patch.object(R, "_filo_cartiglio", wraps=R._filo_cartiglio) as filo:
            svg = R.render_svg(griglia, "prova.md")
        self.assertIn('class="composizione"', svg)
        self.assertLess(filo.call_count, 2000)


class SoffioInPiantaTest(unittest.TestCase):
    """La pianta di stampa disegna il cono (@soffio) e le rotte (@tratto) come la pergamena."""

    GRIGLIA = {"rows": {i: ["⬜"] * 16 for i in range(1, 13)}, "filled": set(), "title": "prova",
               "annotations": ["@stile simboli", "@zone A1-B2 ; Cono del soffio, 15 m: acido 16d4",
                               "@soffio F8-G9 ; F5-G5 ; E4-H4",
                               "@tratto 1 · 30 m ; 2,2 6,6 ; #7b2cbf ; 4,4 ; Round 1: scende"],
               "local_legend": {}}

    def test_cono_e_rotta_in_pianta_e_in_legenda(self):
        for stampa in (False, True):
            with self.subTest(stampa=stampa):
                svg = R.render_svg(dict(self.GRIGLIA), "prova.md", "pianta", "mappa", stampa)
                self.assertIn('data-quadretti="6"', svg)
                self.assertIn('class="rotta"', svg)
                self.assertNotIn("url(#m_pedine)", svg)
        corpo = float(re.search(r'<g class="tratto">.*?font-size="([\d.]+)"', svg, re.S).group(1))
        largo = float(re.search(r'viewBox="[-\d.]+ [-\d.]+ ([\d.]+)', svg).group(1))
        self.assertGreaterEqual(corpo * R.LARGHEZZA_STAMPA_PT / largo, R.CORPO_STAMPA_PT - 0.1)
        legenda = " ".join(re.findall(r">([^<>]*)<", "".join(R.pagine_legenda(dict(self.GRIGLIA), "prova.md"))))
        self.assertIn("Round 1: scende", legenda)
        self.assertNotIn("A1–B2", legenda)


def _affollata(tema="pergamena", stampa=False, angolo="B2"):
    """Cartiglio richiesto sopra pedine, un edificio, una tettoia e le scale."""
    righe = [["⬜"] * 30 for _ in range(20)]
    for c in range(1, 9):
        righe[1][c] = righe[2][c] = "🔵"
        righe[3][c] = "🔳"
        righe[4][c] = "🎪"
        righe[5][c] = "🪜"
    griglia = {"rows": {i + 1: r for i, r in enumerate(righe)}, "filled": set(), "title": "prova",
               "annotations": ["@stile simboli", f"@composizione B2-I3 ; {angolo} ; BASTIONE ; 16 balestriere"],
               "local_legend": {}}
    if tema == "pianta":
        import render_map_pianta
        return righe, render_map_pianta.render_pianta(griglia, "prova.md", stampa)
    return righe, R.render_svg(griglia, "prova.md", stampa=stampa)


RESE = (("pergamena", False), ("pergamena", True), ("pianta", False), ("pianta", True))


class MarcaFuoriDalCartiglioTest(unittest.TestCase):
    def test_la_marca_di_provenienza_non_si_stampa(self):
        note = ["@quota 620 m ; s.l.m. [CANONE — DM 2026-11-04: piana a 520 m]"]
        self.assertEqual(R._righe_quota({"annotations": note}), ["620 m s.l.m."])


class CoperturaDelCartiglioTest(unittest.TestCase):
    def test_le_somme_cumulate_contano_come_il_conto_posto_per_posto(self):
        import random
        rnd, C = random.Random(7), R.CELL
        for _ in range(200):
            nr, nc = rnd.randint(1, 9), rnd.randint(1, 9)
            piene = [[rnd.random() < 0.5 for _ in range(nc)] for _ in range(nr)]
            box = []
            for _ in range(rnd.randint(0, 30)):
                x, y = rnd.uniform(-C, nc * C), rnd.uniform(-C, nr * C)
                box.append((x, y, x + rnd.uniform(0, 3 * C), y + rnd.uniform(0, 3 * C)))
            w, h = rnd.uniform(5, 5 * C), rnd.uniform(5, 3 * C)
            xs = [4 + i * C / 2 for i in range(rnd.randint(1, 2 * nc))]
            ys = [4 + j * C / 2 for j in range(rnd.randint(1, 2 * nr))]
            attesi = {(x0, y0): (
                sum(piene[r][c]
                    for r in range(int(y0 // C), min(nr, int((y0 + h - 0.01) // C) + 1))
                    for c in range(int(x0 // C), min(nc, int((x0 + w - 0.01) // C) + 1))),
                sum(x0 < b[2] and b[0] < x0 + w and y0 < b[3] and b[1] < y0 + h for b in box))
                for x0 in xs for y0 in ys}
            self.assertEqual(R._coperture(xs, ys, w, h, 0, 0, piene, box), attesi)


class CartiglioAlSicuroTest(unittest.TestCase):
    def test_non_copre_pedine_edifici_tettoie_e_scale(self):
        for tema, stampa in RESE:
            with self.subTest(tema=tema, stampa=stampa):
                righe, svg = _affollata(tema, stampa)
                ox, oy = map(float, re.search(r'data-griglia="([^"]+)"', svg).group(1).split()[:2])
                g = re.search(r'<g class="composizione"[^>]*data-box="([^"]+)"', svg)
                self.assertIsNotNone(g, "il cartiglio c'è anche in questo modo")
                x0, y0, x1, y1 = map(float, g.group(1).split())
                coperte = [(c, r) for r, riga in enumerate(righe) for c, e in enumerate(riga) if e != "⬜"
                           and x0 < ox + (c + 1) * R.CELL and x1 > ox + c * R.CELL
                           and y0 < oy + (r + 1) * R.CELL and y1 > oy + r * R.CELL]
                self.assertEqual(coperte, [])

    def test_il_filo_va_alla_schiera_non_al_png_nominato(self):
        righe = [["⬜"] * 20 for _ in range(10)]
        righe[2][5] = righe[2][9] = "🔵"
        svg = R.render_svg({"rows": {i + 1: r for i, r in enumerate(righe)}, "filled": set(), "title": "prova",
                            "annotations": ["@stile simboli", "@mark 1 ; F3 ; Harbek Runaforte (Clr)",
                                            "@composizione F3-J3 ; F8 ; CERCHIO ; 1 balestriere"],
                            "local_legend": {}}, "prova.md")
        ox = float(re.search(r'data-griglia="([^ ]+)', svg).group(1))
        fine = float(re.search(r'class="filo" d="M[\d.]+ [\d.]+L([\d.]+)', svg).group(1))
        self.assertGreater(fine, ox + 8 * R.CELL)

    def test_in_stampa_il_corpo_e_almeno_quello_della_legenda(self):
        for tema, stampa in RESE:
            if not stampa:
                continue
            with self.subTest(tema=tema):
                _, svg = _affollata(tema, True)
                largo = float(re.search(r'<svg[^>]*width="([\d.]+)"', svg).group(1))
                minimo = R.CORPO_STAMPA_PT * largo / R.LARGHEZZA_STAMPA_PT
                dentro = re.search(r'<g class="composizione".*?</g><!--/composizione-->', svg, re.S).group(0)
                corpi = [float(v) for v in re.findall(r'<text[^>]*font-size="([\d.]+)"', dentro)]
                self.assertTrue(corpi)
                self.assertGreaterEqual(min(corpi), minimo - 0.05)

    def test_a_schermo_il_cartiglio_e_piccolo(self):
        _, svg = _affollata()
        dentro = re.search(r'<g class="composizione".*?</g><!--/composizione-->', svg, re.S).group(0)
        self.assertLessEqual(max(float(v) for v in re.findall(r'<text[^>]*font-size="([\d.]+)"', dentro)), 18)


class AcidoInStampaTest(unittest.TestCase):
    def test_la_strisciata_di_acido_c_e_anche_in_pianta(self):
        import render_map_pianta
        griglia = {"rows": {i: ["⬜"] * 12 for i in range(1, 7)}, "filled": set(), "title": "prova",
                   "annotations": ["@stile simboli", "@acido B2-J5 ; soffio"], "local_legend": {}}
        for stampa in (False, True):
            with self.subTest(stampa=stampa):
                self.assertIn('class="strisciata-acido"',
                              render_map_pianta.render_pianta(griglia, "prova.md", stampa))


if __name__ == "__main__":
    unittest.main()
