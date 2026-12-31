"""Le direttive di un congegno sul terreno: balista puntata, impronta d'arrivo,
partenza vuota e voce di legenda taciuta."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import render_map_svg as R  # noqa: E402


def _griglia(note, celle=()):
    righe = [["⬜"] * 12 for _ in range(8)]
    for c, r, e in celle:
        righe[r][c] = e
    return {"rows": {i + 1: r for i, r in enumerate(righe)}, "filled": set(), "title": "prova",
            "annotations": ["@stile simboli", *note], "local_legend": {}}


class CongegnoTest(unittest.TestCase):
    def test_punta_gira_la_balista_verso_il_bersaglio(self):
        svg = R.render_svg(_griglia(["@punta B4 ; H4 ; B1"]), "p.md")
        self.assertIn('class="balista"', svg)
        self.assertIn("rotate(-90)", svg)      # il disegno nasce a sud: a est è un quarto indietro
        self.assertIn(">B1</text>", svg)

    def test_punta_senza_bersaglio_valido_non_disegna(self):
        svg = R.render_svg(_griglia(["@punta B4 ; B4 ; B1"]), "p.md")
        self.assertNotIn(">B1</text>", svg)

    def test_impronta_scrive_dove_cade(self):
        svg = R.render_svg(_griglia(["@impronta D3-F5 ; Il drago cade qui"]), "p.md")
        self.assertIn('class="impronta-arrivo"', svg)
        self.assertIn("cade qui</text>", svg)

    def test_partenza_e_un_cerchio_tratteggiato(self):
        svg = R.render_svg(_griglia(["@partenza E6"]), "p.md")
        self.assertIn('class="partenza"', svg)

    def test_nome_trattino_toglie_la_voce_di_legenda(self):
        celle = [(1, 1, "🔵")]
        con = R.render_svg(_griglia(["@nome 🔵 ; Guardie di prova"], celle), "p.md")
        senza = R.render_svg(_griglia(["@nome 🔵 ; -"], celle), "p.md")
        self.assertIn("Guardie di prova", con)
        self.assertNotIn(">-</text>", senza)
        self.assertNotIn("PG / alleati", senza)

    def test_fossa_coi_pali_e_tronco_intero_prendono_il_posto_dei_segni(self):
        celle = [(1, 3, "💀"), (2, 3, "💀"), (3, 1, "🪵"), (4, 1, "🪵")]
        svg = R.render_svg(_griglia(["@fossa B4-C4 ; Fossa 1", "@tronco D2-E2 ; Pino"], celle), "p.md")
        self.assertIn('class="fossa"', svg)
        self.assertIn(">Fossa 1</text>", svg)
        self.assertIn('class="tronco"', svg)

    def test_massi_legati_hanno_le_corde(self):
        svg = R.render_svg(_griglia(["@legati E5-G6"]), "p.md")
        self.assertIn('class="legati"', svg)

    def test_fuori_scala_toglie_la_barra(self):
        svg = R.render_svg(_griglia(["@fuori-scala"]), "p.md")
        self.assertIn("FUORI SCALA", svg)
        self.assertNotIn("(5 quadretti)", svg)

    def test_fazioni_il_nemico_nominato_non_e_dorato_e_la_legenda_segue(self):
        celle = [(1, 1, "⚫"), (2, 2, "🔵")]
        note = ["@fazioni", "@nome 🔵 ; Guardie di prova", "@mark 1 ; B2 ; Sergente ; SE", "@mark 2 ; C3 ; Borin qui"]
        svg = R.render_svg(_griglia(note, celle), "p.md")
        self.assertIn('stroke="#c8282e" stroke-width="3.2"', svg)
        self.assertEqual(svg.count('class="pedina-nominata"'), 1)
        self.assertIn("Oro: i nostri", svg)
        self.assertNotIn("Guardie di prova", svg)

    def test_nomi_interi_sul_segnalino(self):
        svg = R.render_svg(_griglia(["@nomi-interi", "@mark 1 ; B2 ; Borin e la guardia"], [(1, 1, "🔵")]), "p.md")
        self.assertIn('class="targa-nome"', svg)
        self.assertIn(">BORIN</text>", svg)

    def test_nomi_alternativi_su_due_righe(self):
        svg = R.render_svg(_griglia(["@nomi-interi", "@mark 1 ; B2 ; Borin o Yrsa: la guardia"], [(1, 1, "🔵")]), "p.md")
        self.assertIn(">o YRSA</text>", svg)

    def test_la_legenda_non_nomina_il_teschio_coperto_dalla_fossa(self):
        svg = R.render_svg(_griglia(["@fossa B2-C2 ; Fossa 1", "@nome 💀 ; Teschio di prova"],
                                    [(1, 1, "💀"), (2, 1, "💀")]), "p.md")
        self.assertNotIn("Teschio di prova", svg)
        self.assertIn("Fossa a metà, coi pali", svg)


if __name__ == "__main__":
    unittest.main()
