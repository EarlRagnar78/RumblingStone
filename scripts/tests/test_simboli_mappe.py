"""Leggibilità dei segnalini d'unità (R-346, prototipo).

Un segnalino con nome porta la sua sigla dentro il cerchio, e la legenda
la ripete; la forma cambia con l'affiliazione (APP-6: forma, non solo
colore), così il segnalino si legge anche in bianco e nero.
"""
import json
import math
import re
import sys
import unittest
from pathlib import Path

import jsonschema

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
import compile_map_json as C  # noqa: E402
import render_map_svg as R  # noqa: E402


def setUpModule():        # i segni di R-346 sono opt-in: queste prove li accendono
    global _STILE_PRIMA
    _STILE_PRIMA, R.STILE = R.STILE, "simboli"


def tearDownModule():
    R.STILE = _STILE_PRIMA


class SiglaTest(unittest.TestCase):
    def test_sigla_dal_nome_proprio(self):
        self.assertEqual(R._sigla("Re Thorek XIII (barella) (8 PF, morente)"), "RT")
        self.assertEqual(R._sigla("Harbek Runaforte (Clr)"), "HR")
        self.assertEqual(R._sigla("Dara Occhiolesto (Rgr)"), "DO")

    def test_sigla_ignora_la_parte_descrittiva(self):
        self.assertEqual(R._sigla("Anello difensivo — arco OVEST (guerrieri)"), "AD")

    def test_sigla_vuota_se_non_c_e_testo(self):
        self.assertEqual(R._sigla(""), "")


class FormaUnitaTest(unittest.TestCase):
    def test_ogni_affiliazione_ha_una_forma_sua(self):
        # forma diversa per le quattro affiliazioni principali: si legge in B/N
        forme = {R._forma_unita(e, 10, 10, 5) for e in ("🔵", "🔴", "🟡", "🟢")}
        self.assertEqual(len(forme), 4)

    def test_il_nemico_e_un_rombo(self):
        self.assertIn("<polygon", R._forma_unita("🔴", 10, 10, 5))

    def test_il_pg_resta_un_cerchio(self):
        self.assertIn("<circle", R._forma_unita("🔵", 10, 10, 5))


class IndicazioniTest(unittest.TestCase):
    def test_il_mark_su_unita_porta_la_sigla_in_legenda(self):
        ann = {"north": 0, "paths": [], "zones": [],
               "marks": [{"n": "5", "coord": (4, 10), "text": "Re Thorek XIII (barella)", "sigla": "RT"}]}
        con = R._testi_indicazioni(ann, unita={(4, 10)})
        senza = R._testi_indicazioni(ann)
        self.assertTrue(con[0].startswith("RT · E10 — "), con[0])
        self.assertTrue(senza[0].startswith("E10"), senza[0])


class SiglaEsplicitaTest(unittest.TestCase):
    def test_il_parser_legge_la_sigla_dichiarata(self):
        ann = R.parse_annotations(["@mark 5 ; AJ10 ; Re Thorek XIII (barella) ; RT"])
        self.assertEqual(ann["marks"][0]["sigla"], "RT")
        self.assertEqual(R._sigle_mappa(ann, {ann["marks"][0]["coord"]}), {ann["marks"][0]["coord"]: "RT"})

    def test_senza_sigla_dichiarata_c_e_il_ripiego(self):
        ann = R.parse_annotations(["@mark 2 ; AA11 ; Anello difensivo — arco OVEST (guerrieri)"])
        self.assertEqual(R._sigla(ann["marks"][0]["text"]), "AD")


class DueLettereTest(unittest.TestCase):
    def test_borin_giuraferro_e_bg(self):
        self.assertEqual(R._sigla("Borin Giuraferro (Ftr)"), "BG")

    def test_un_nome_di_una_parola_ha_due_lettere(self):
        self.assertEqual(R._sigla("Ozyrrandion"), "OZ")

    def _sigle(self, *voci):
        marks = [{"n": str(i), "coord": (i, 1), "text": t, "sigla": s} for i, (t, s) in enumerate(voci)]
        return list(R._assegna_sigle(marks).values())

    def test_le_coincidenze_restano_di_due_lettere_e_distinte(self):
        voci = [("Borin Giuraferro", ""), ("Bram Gelsi", ""), ("Bera Gunn", "")]
        sigle = self._sigle(*voci)
        self.assertEqual(sigle, ["BG", "BE", "BU"])
        self.assertEqual(sigle, self._sigle(*voci))  # deterministico

    def test_la_dichiarata_vince_sulla_derivata(self):
        self.assertEqual(self._sigle(("Borin Giuraferro", ""), ("Bo", "BG")), ["BI", "BG"])

    def test_una_dichiarata_di_tre_lettere_non_passa(self):
        self.assertEqual(self._sigle(("Borin Giuraferro", "BOR")), ["BG"])

    def test_le_sigle_riservate_non_si_usano(self):
        marks = [{"n": "1", "coord": (0, 1), "text": "Borin Giuraferro", "sigla": ""}]
        self.assertNotEqual(R._assegna_sigle(marks, {"BG"})[(0, 1)], "BG")

    def test_il_compilatore_rifiuta_la_sigla_lunga(self):
        spec = {"title": "prova", "map_size": [10, 10], "base_terrain": "⬜",
                "units": [{"token": "🔵", "at": [1, 1], "sigla": "BOR"}]}
        with self.assertRaisesRegex(C.SpecError, "sigla"):
            C.validate(spec)
        spec["units"][0]["sigla"] = "BG"
        C.validate(spec)


def _griglia(righe, annotazioni=()):
    return {"rows": {i + 1: list(r) for i, r in enumerate(righe)}, "filled": set(),
            "title": "prova", "annotations": list(annotazioni), "local_legend": {}}


def _gruppi(svg, classe):
    return re.findall(rf'<g class="{classe}"([^>]*)>', svg)


class ElementiContinuiTest(unittest.TestCase):
    def test_il_parapetto_e_una_linea_sola_sul_lato_fuori(self):
        svg = R.render_svg(_griglia(["🪨🧱🏰🏰⬜"] * 4), "p.md")
        (attr,), = [_gruppi(svg, "parapetto")]
        self.assertIn('data-lato="O"', attr)

    def test_il_muretto_isolato_ha_i_merli_come_il_parapetto(self):
        svg = R.render_svg(_griglia(["⬜⬜⬜⬜⬜", "⬜⬜🧱⬜⬜", "⬜⬜⬜⬜⬜"]), "p.md")
        self.assertEqual(len(_gruppi(svg, "parapetto")), 1)
        self.assertNotIn('href="#pr_parapet"', svg)

    def test_la_scala_di_una_cella_e_disegnata_come_le_altre(self):
        svg = R.render_svg(_griglia(["⬜⬜⬜⬜⬜", "⬜⬜🪜⬜⬜", "⬜⬜⬜⬜⬜"]), "p.md")
        self.assertIn('data-celle="1"', _gruppi(svg, "scala")[0])

    def test_la_scala_e_un_corpo_solo_con_la_freccia_del_percorso(self):
        righe = ["⬜🪜🪜🪜🪜⬜"] * 2 + ["⬜⬜⬜⬜⬜⬜"]
        svg = R.render_svg(_griglia(righe, ["@path Assalto su per la scala ; E1 B1"]), "p.md")
        (attr,), = [_gruppi(svg, "scala")]
        self.assertIn('data-sale="O"', attr)

    def test_senza_verso_nei_dati_niente_freccia(self):
        svg = R.render_svg(_griglia(["⬜🪜🪜⬜"] * 2 + ["⬜⬜⬜⬜"]), "p.md")
        (attr,), = [_gruppi(svg, "scala")]
        self.assertIn('data-sale=""', attr)

    def test_la_zona_scala_copre_anche_le_celle_con_le_unita(self):
        righe = ["🔴🔴🪜🪜"] * 2 + ["⬜⬜⬜⬜"]
        svg = R.render_svg(_griglia(righe, ["@zone A1-D2 ; Scala ovest"]), "p.md")
        self.assertIn('data-celle="8"', _gruppi(svg, "scala")[0])

    def test_la_porta_larga_e_un_corpo_solo(self):
        svg = R.render_svg(_griglia(["🏰🚪🚪🚪🏰"] * 2 + ["⬜⬜⬜⬜⬜"]), "p.md")
        self.assertEqual(len(_gruppi(svg, "porta")), 1)

    def test_la_roccia_in_massa_e_terreno_e_i_detriti_restano(self):
        massa = R.render_svg(_griglia(["🪨🪨⬜⬜⬜"] * 4), "p.md")
        self.assertEqual(len(_gruppi(massa, "pendio")), 1)
        detriti = R.render_svg(_griglia(["🪨🪨⬜⬜⬜", "⬜⬜⬜⬜⬜", "⬜⬜⬜⬜⬜"]), "p.md")
        self.assertEqual(_gruppi(detriti, "pendio"), [])


class ScalaDiPiantaTest(unittest.TestCase):
    """La scala come in pianta: bordi pieni, gradini a passo costante, freccia
    in salita, quote solo dai dati, pietra come strato separabile."""

    RIGHE = ["⬜⬜⬜⬜⬜⬜"] + ["⬜🪜🪜🪜🪜⬜"] * 2 + ["⬜⬜⬜⬜⬜⬜"]
    ZONA = "@zone B2-E3 ; Scala: sale a est, da +80 a +100 m"

    def _svg(self, note=(), righe=None, tema="pergamena"):
        return R.render_svg(_griglia(righe or self.RIGHE, list(note)), "p.md", tema)

    def _scala(self, svg):
        return re.search(r'<g class="scala".*?</g><!--/scala-->', svg, re.S).group(0)

    def test_due_bordi_pieni_lungo_la_rampa(self):
        bordi = re.search(r'class="bordi" d="([^"]+)" [^>]*stroke-width="([\d.]+)"', self._scala(self._svg()))
        self.assertEqual(bordi.group(1).count("h"), 2)
        self.assertGreaterEqual(float(bordi.group(2)), 2)

    def test_gradini_a_passo_costante_su_tutta_la_rampa(self):
        d = re.search(r'class="gradini" d="([^"]+)"', self._scala(self._svg())).group(1)
        x = [float(v) for v in re.findall(r"M([\d.]+) ", d)]
        passi = {round(b - a) for a, b in zip(x, x[1:])}
        self.assertEqual(len(passi), 1)
        self.assertEqual(len(x), 4 * 3 - 1)

    def test_il_verso_si_legge_anche_dal_testo(self):
        g = self._scala(self._svg([self.ZONA]))
        self.assertIn('data-sale="E"', g)
        self.assertIn('class="freccia"', g)

    def test_il_verso_mancante_si_segnala(self):
        g = self._scala(self._svg())
        self.assertIn('data-verso="mancante"', g)
        self.assertNotIn('class="freccia"', g)

    def test_le_quote_solo_se_i_dati_le_dicono(self):
        con = self._svg([self.ZONA])
        self.assertEqual(re.findall(r'class="quota-scala" data-quota="([^"]+)"', con), ["+80 m", "+100 m"])
        self.assertNotIn("quota-scala", self._svg(["@zone B2-E3 ; Scala: sale a est"]))

    def test_la_sola_quota_di_arrivo(self):
        svg = self._svg(["@zone B2-E3 ; Scala: sale a est, arriva a +10,5 m"])
        self.assertEqual(re.findall(r'data-quota="([^"]+)"', svg), ["+10,5 m"])

    def test_il_pianerottolo_e_un_rettangolo_senza_gradini(self):
        righe = ["🪜🪜⬜⬜🪜🪜"] * 2 + ["⬜⬜⬜⬜⬜⬜"]
        svg = self._svg(["@zone C1-D2 ; Pianerottolo"], righe)
        piano = re.search(r'<g class="pianerottolo".*?</g>', svg, re.S).group(0)
        self.assertIn("<rect", piano)
        self.assertNotIn("gradini", piano)

    def test_la_pietra_e_uno_strato_che_si_puo_togliere(self):
        g = self._scala(self._svg([self.ZONA]))
        pietra = re.search(r'<path class="pietra"[^>]*/>', g)
        self.assertIsNotNone(pietra)
        nudo = g.replace(pietra.group(0), "")
        for parte in ("bordi", "gradini", "freccia"):
            self.assertIn(f'class="{parte}"', nudo)

    def test_il_tema_pianta_disegna_lo_stesso_corpo(self):
        svg = self._svg([self.ZONA], tema="pianta")
        self.assertIn('class="gradini"', svg)
        self.assertNotRegex(svg, r'<use href="#pr_stairs[^"]*" x=')


class PozzaAcidoTest(unittest.TestCase):
    def test_la_pozza_ha_voce_e_disegno_suoi(self):
        spec = R.SYMBOLS["🧫"]
        self.assertEqual((spec["it"], spec["prop"]), ("Pozza d'acido", "pr_acido"))
        self.assertIn('id="pr_acido"', R.PROPS["pr_acido"])
        svg = R.render_svg(_griglia(["⬜⬜⬜⬜⬜", "⬜⬜🧫⬜⬜", "⬜⬜⬜⬜⬜"]), "p.md")
        self.assertIn('href="#pr_acido"', svg)


class GruppiTest(unittest.TestCase):
    RIGHE = ["🔴🔴🔴⬜⬜⬜"] * 2 + ["🔴🔴🔴🔴🔴🔴"] * 3
    NOTE = ["@mark 1 ; A1 ; Coda ovest ai piedi della scala, 6 fanti",
            "@mark 2 ; C4 ; Anello difensivo — arco SUD (verso la porta) (guerrieri)"]

    def _gruppi(self, righe, note):
        g = _griglia(righe, note)
        return R._gruppi(g["rows"], R.parse_annotations(g["annotations"]))

    def test_due_blocchi_attaccati_restano_due_gruppi_contati_dalle_pedine(self):
        gruppi = self._gruppi(self.RIGHE, self.NOTE)
        self.assertEqual([(x["nome"], x["n"]) for x in gruppi], [("Coda ovest ai piedi", 6), ("Arco SUD", 18)])

    def test_il_conto_che_non_torna_col_testo_si_segnala(self):
        (g,) = self._gruppi(["🔵🔵⬜"] * 3, ["@mark 1 ; A1 ; Scorta, 9 guerrieri"])
        self.assertEqual((g["n"], g["dichiarati"]), (6, 9))

    def test_il_gruppo_ha_contorno_e_nome_col_numero(self):
        svg = R.render_svg(_griglia(self.RIGHE, self.NOTE), "p.md")
        self.assertEqual(svg.count('<g class="gruppo"'), 2)
        self.assertIn(">Coda ovest ai piedi ×6</text>", svg)

    def test_la_zona_che_coincide_col_gruppo_non_si_scrive_due_volte(self):
        svg = R.render_svg(_griglia(["🔴🔴🔴⬜⬜⬜"] * 2, ["@zone A1-C2 ; Coda, 6 orchi"]), "p.md")
        self.assertNotIn(">Coda, 6 orchi</text>", svg.split("INDICAZIONI")[0])


class CapoTest(unittest.TestCase):
    RIGHE = ["⬜⬜⬜⬜⬜⬜", "⬜🔴⬜⬜⬜⬜", "⬜⬜⬜⬜⬜⬜", "⬜⬜⬜⬜⬜⬜", "⬜⬜⬜⬜⬜⬜"]
    NOTE = ["@taglia B2 ; Enorme", "@mark 1 ; B2 ; Ozyrrandion (GS 15) ; ; capo"]

    def test_il_capo_ha_sigla_ingombro_e_rombo_scuro(self):
        svg = R.render_svg(_griglia(self.RIGHE, self.NOTE), "p.md")
        (attr,) = _gruppi(svg, "capo")
        self.assertIn('data-lato="3"', attr)
        self.assertIn(">OZ</text>", svg)
        self.assertIn("OZ · B2 — Ozyrrandion", svg)

    def test_l_ingombro_del_capo_assorbe_le_sue_pedine(self):
        righe = ["⬜⬜⬜⬜⬜⬜"] + ["⬜🟣🟣🟣⬜⬜"] * 3 + ["⬜⬜⬜⬜⬜⬜"]
        svg = R.render_svg(_griglia(righe, self.NOTE), "p.md")
        self.assertEqual(len(_gruppi(svg, "capo")), 1)
        self.assertEqual(svg.count('<g class="gruppo"'), 0)
        mappa = svg.split("LEGENDA")[0]
        self.assertNotIn('fill="url(#g_9b5de5)"', mappa)

    def test_il_compilatore_scrive_capo_e_taglia(self):
        spec = {"title": "prova", "map_size": [10, 10], "base_terrain": "⬜",
                "units": [{"token": "🔴", "at": [1, 1], "name": "Drago", "capo": True, "taglia": "Enorme"}]}
        C.validate(spec)
        righe = C._annotation_lines(spec)
        self.assertIn("@taglia B02 ; Enorme", [r.replace("B2 ", "B02 ") for r in righe])
        self.assertIn("; Drago ;  ; capo", " ".join(righe))

    def test_il_compilatore_rifiuta_un_ingombro_fuori_mappa(self):
        spec = {"title": "prova", "map_size": [10, 10], "base_terrain": "⬜",
                "units": [{"token": "🔴", "at": [9, 9], "capo": True, "taglia": "Grande"}]}
        with self.assertRaisesRegex(C.SpecError, "ingombro"):
            C.validate(spec)


class TorreTest(unittest.TestCase):
    RIGHE = ["🔳🔳🔳🔳🔳⬜"] * 4 + ["🔳🔳🧱🧱🔳⬜", "⬜⬜⬜⬜⬜⬜"]

    def _torri(self, testo, righe=None):
        svg = R.render_svg(_griglia(righe or self.RIGHE, [f"@zone A1-E5 ; {testo}"]), "p.md")
        return _gruppi(svg, "torre"), svg

    def test_il_bastione_ha_muro_merli_ombra_e_quota_dai_dati(self):
        (attr,), svg = self._torri("Bastione Nord B1, +120 m")
        self.assertIn('data-quota="+120 m"', attr)
        for classe in ('class="ombra"', 'class="muro"', 'class="merlo"'):
            self.assertIn(classe, svg)
        self.assertIn(">+120 m</text>", svg)
        self.assertEqual(_gruppi(svg, "parapetto"), [])  # i muretti dentro li porta il muro

    def test_la_quota_sul_cortile_si_legge(self):
        (attr,), _ = self._torri("Bastione G2, 15 m sul cortile esterno: 15 × 12 m")
        self.assertIn('data-quota="15 m"', attr)

    def test_senza_quota_nei_dati_non_si_inventa(self):
        (attr,), _ = self._torri("Bastione Sud G2: 40 nani + 2 baliste")
        self.assertIn('data-quota=""', attr)

    def test_la_torre_di_celle_torre_ha_la_sua_altezza(self):
        righe = ["🗼⬜⬜⬜⬜⬜"] * 4 + ["🗼🗼🗼🗼🗼⬜", "⬜⬜⬜⬜⬜⬜"]
        (attr,), svg = self._torri("Torre Est: 9 × 9 m, +20 m, 2 baliste", righe)
        self.assertIn('data-quota="+20 m"', attr)
        self.assertNotIn('href="#pr_tower"', svg)

    def test_la_quota_non_copre_le_pedine_ne_la_loro_targhetta(self):
        celle = {(c, r) for c in range(6) for r in range(6)}
        pedine = {(c, r) for c in range(6) for r in (2, 3)}
        targhetta = {(c, 4) for c in range(6)}
        svg = R._quota_torre(celle, "+20 m", 0, 0, pedine | targhetta)
        y = float(re.search(r'<text x="[^"]+" y="([^"]+)"', svg).group(1))
        self.assertNotIn(int(y // R.CELL), (2, 3, 4))

    def test_una_pedana_o_una_zona_qualsiasi_non_e_una_torre(self):
        for testo in ("Pianerottolo, +100 m", "Piano della Torre Ovest", "Lato sud: torre est"):
            self.assertEqual(self._torri(testo)[0], [], testo)


class EdificioTest(unittest.TestCase):
    RIGHE = ["⬜⬜⬜⬜⬜⬜⬜"] + ["⬜⬛⬛⬛⬛⬛⬜"] * 3 + ["⬜⬛⬛🚪🚪⬛⬜", "⬜⬜⬜⬜⬜⬜⬜"]

    def test_l_edificio_ha_muro_tetto_e_porta_sul_bordo(self):
        svg = R.render_svg(_griglia(self.RIGHE), "p.md")
        (attr,) = _gruppi(svg, "edificio")
        for classe in ('class="muro"', 'class="falda"', 'class="colmo"', 'class="soglia"'):
            self.assertIn(classe, svg)
        self.assertEqual(_gruppi(svg, "porta"), [])  # la porta sta nel muro, non in mezzo
        self.assertIn('data-porte="1"', attr)

    def test_un_masso_di_poche_celle_non_e_un_edificio(self):
        svg = R.render_svg(_griglia(["⬜⬛⬛⬜"] * 2 + ["⬜⬜⬜⬜"]), "p.md")
        self.assertEqual(_gruppi(svg, "edificio"), [])

    def test_la_tenda_ha_telo_chiaro_colmo_e_tiranti(self):
        svg = R.render_svg(_griglia(["⬜⬜⬜⬜⬜⬜⬜"] + ["⬜🎪🎪🎪🎪🎪⬜"] * 3 + ["⬜⬜⬜⬜⬜⬜⬜"]), "p.md")
        self.assertEqual(len(_gruppi(svg, "tenda")), 1)
        for classe in ('class="telo"', 'class="colmo"', 'class="tirante"'):
            self.assertIn(classe, svg)


class OggettiLeggibiliTest(unittest.TestCase):
    def _svg(self, righe, note=()):
        return R.render_svg(_griglia(righe, note), "p.md")

    def test_i_glifi_piccoli_si_disegnano_piu_grandi_della_cella(self):
        for emoji, prop in (("🏮", "pr_brazier"), ("🏗", "pr_crane"), ("⚒", "pr_anvil"),
                            ("🔔", "pr_bell"), ("❔", "pr_secretdoor")):
            svg = self._svg(["⬜⬜⬜", f"⬜{emoji}⬜", "⬜⬜⬜"])
            (largo,) = re.findall(rf'<use href="#{prop}" x="[^"]+" y="[^"]+" width="([^"]+)"[^>]*/>\n?', svg)[:1]
            self.assertGreater(float(largo), R.CELL, emoji)

    def test_la_statua_di_piu_celle_e_una_sola_e_non_un_rombo(self):
        svg = self._svg(["⬜⬜⬜⬜", "⬜🗿🗿⬜", "⬜🗿⬜⬜"])
        self.assertEqual(len(_gruppi(svg, "statua")), 1)
        self.assertNotIn("l10 10-10 10", R.PROPS["pr_statue"])

    def test_la_cella_d_acqua_di_un_pozzo_ha_la_vera_di_pietra(self):
        griglia = ["⬜⬜⬜", "⬜🟦⬜", "⬜⬜⬜"]
        self.assertEqual(len(_gruppi(self._svg(griglia, ["@zone B2-B2 ; Pozzo del 372"]), "pozzo")), 1)
        self.assertEqual(_gruppi(self._svg(griglia), "pozzo"), [])


class LegendaTest(unittest.TestCase):
    def setUp(self):
        self.g = _griglia(["🧱🧱⬜⬜"] * 2, ["@zone A1-B2 ; Cortile"])

    def test_a_schermo_le_righe_non_portano_l_emoji_sorgente(self):
        svg = R.render_svg(self.g, "p.md")
        self.assertNotIn("🧱 —", svg)

    def test_a_schermo_l_area_scritta_sulla_mappa_non_si_ripete(self):
        svg = R.render_svg(self.g, "p.md")
        self.assertNotIn("A1–B2 — Cortile", svg)
        self.assertIn(">Cortile</text>", svg)

    def test_in_stampa_l_area_resta_nelle_indicazioni(self):
        svg = R.render_svg(self.g, "p.md", stampa=True, parte="legenda")
        self.assertIn("Cortile", svg)



# --- R-346 parte B: le scritte non coprono segnalini, simboli e scritte -------

import posa_etichette as P  # noqa: E402


class ContaSovrapposizioniTest(unittest.TestCase):
    def test_conta_per_tipo(self):
        ostacoli = [P.Ostacolo("segnalino", P.Box(0, 0, 10, 10)), P.Ostacolo("simbolo", P.Box(100, 0, 110, 10))]
        scritte = [P.Box(5, 5, 30, 15), P.Box(20, 5, 40, 15), P.Box(105, 0, 130, 10)]
        self.assertEqual(P.conta(scritte, ostacoli),
                         {"segnalino": 1, "simbolo": 1, "scritta": 1, "fuori": 0})

    def test_il_solo_contatto_non_conta(self):
        ostacoli = [P.Ostacolo("segnalino", P.Box(0, 0, 10, 10))]
        self.assertEqual(P.conta([P.Box(10, 0, 30, 10)], ostacoli)["segnalino"], 0)


class CollocaTest(unittest.TestCase):
    CONFINI = P.Box(0, 0, 400, 300)

    def _scritta(self, x=100, y=100, w=60, h=14, **extra):
        return P.Etichetta("zona", "prova", P.Box(x, y, x + w, y + h), [(w, h)], (x, y), **extra)

    def test_si_sposta_dal_segnalino(self):
        ostacoli = [P.Ostacolo("segnalino", P.Box(110, 100, 130, 120))]
        posa, = P.colloca([self._scritta()], ostacoli, [], self.CONFINI)
        self.assertEqual(P.conta([posa.box], ostacoli)["segnalino"], 0)
        self.assertTrue(posa.libera)

    def test_dove_e_libera_non_si_muove(self):
        posa, = P.colloca([self._scritta()], [], [], self.CONFINI)
        self.assertEqual((posa.box.x0, posa.box.y0), (100, 100))
        self.assertIsNone(posa.richiamo)

    def test_due_scritte_non_si_pestano(self):
        pose = P.colloca([self._scritta(), self._scritta()], [], [], self.CONFINI)
        self.assertEqual(P.conta([p.box for p in pose], [])["scritta"], 0)

    def test_lontano_ha_la_linea_di_richiamo(self):
        ostacoli = [P.Ostacolo("segnalino", P.Box(60, 76, 200, 138))]
        posa, = P.colloca([self._scritta()], ostacoli, [], self.CONFINI)
        self.assertIsNotNone(posa.richiamo)
        self.assertTrue(posa.libera)

    def test_senza_posto_si_dice(self):
        ostacoli = [P.Ostacolo("segnalino", self.CONFINI)]
        posa, = P.colloca([self._scritta()], ostacoli, [], self.CONFINI)
        self.assertFalse(posa.libera)

    def test_non_esce_dal_bordo(self):
        posa, = P.colloca([self._scritta(x=380)], [], [], self.CONFINI)
        self.assertEqual(P.conta([posa.box], [], self.CONFINI)["fuori"], 0)

    def test_e_deterministico(self):
        ostacoli = [P.Ostacolo("segnalino", P.Box(i * 30, 100, i * 30 + 20, 120)) for i in range(10)]
        scritte = [self._scritta(x=40 + 25 * i) for i in range(6)]
        self.assertEqual(P.colloca(scritte, ostacoli, [], self.CONFINI),
                         P.colloca(scritte, ostacoli, [], self.CONFINI))


class MappaSenzaSovrapposizioniTest(unittest.TestCase):
    RIGHE = ["⬜" * 12] * 2 + ["⬜⬜🔵🔵🔵🔵🔵🔵⬜🗿⬜⬜"] * 3 + ["⬜" * 12] * 4
    NOTE = ["@zone C3-H5 ; Sala del nucleo coi portatori", "@zone J3-J3 ; Statua del Re",
            "@mark 1 ; D4 ; Nucleo dei portatori"]

    def _griglia(self):
        testo = ["## MAPPA PROVA", "```"]
        testo += [f"{i:02d} {r}" for i, r in enumerate(self.RIGHE, 1)]
        testo += self.NOTE + ["```"]
        return R.extract_maps("\n".join(testo))[0]

    def test_la_misura_vede_il_difetto_di_prima(self):
        m = R.misura_etichette(self._griglia(), colloca=False)
        self.assertGreater(m["segnalino"] + m["simbolo"], 0, m)

    def test_dopo_la_posa_non_resta_niente(self):
        m = R.misura_etichette(self._griglia())
        self.assertEqual((m["segnalino"], m["simbolo"], m["scritta"], m["fuori"]), (0, 0, 0, 0), m)
        self.assertEqual(m["senza_posto"], [])

    def test_le_scritte_stanno_sopra_percorsi_e_segnalini(self):
        svg = R.render_svg(self._griglia(), "prova.md")
        self.assertGreater(svg.index('class="scritta"'), svg.rindex("<ellipse"))

    def test_la_stampa_non_si_tocca(self):
        svg = R.render_svg(self._griglia(), "prova.md", "pergamena", "mappa", True)
        self.assertNotIn('class="scritta"', svg)


class NomeDentroLaSuaAreaTest(unittest.TestCase):
    def test_un_nome_lungo_va_a_capo_nella_sua_area(self):
        confini = P.Box(0, 0, 900, 400)
        area = P.Box(100, 100, 340, 300)
        e = R._scritta_zona("Bastione G1 (Porta Ovest), 15 m sul cortile esterno: 15 × 12 m",
                            area, 0, 900, 400)
        posa, = P.colloca([e], [], [], confini)
        self.assertGreaterEqual(posa.box.x0, area.x0)
        self.assertLessEqual(posa.box.x1, area.x1)

    def test_la_scaletta_di_una_cella_non_si_copre(self):
        rows = {1: ["⬜", "🪜", "⬜"]}
        ost = R._ostacoli_pedine_e_simboli(rows, [1], {"zones": []}, {}, {}, {}, {(1, 0)}, 0, 0)
        self.assertEqual([o.tipo for o in ost], ["simbolo"])


class PostiAttornoTest(unittest.TestCase):
    def test_i_posti_non_diagonali_toccano_un_lato(self):
        a = P.Box(100, 100, 200, 140)
        for x, y in P._attorno(a, 60, 14, 2)[:8]:
            sovrapposto_x = min(a.x1, x + 60) - max(a.x0, x)
            sovrapposto_y = min(a.y1, y + 14) - max(a.y0, y)
            self.assertTrue(sovrapposto_x > 0 or sovrapposto_y > 0, (x, y))


# --- R-346 giro 3: cono, percorsi sotto le pedine, oggetti, verso, misura -----

def _vuota(cols, righe):
    return [["⬜"] * cols for _ in range(righe)]


class ConoTest(unittest.TestCase):
    NOTE = ["@taglia D9 ; Enorme", "@zone B3-G4 ; Cono del soffio, 9 m: acido"]

    def _griglia(self, note=None):
        r = _vuota(8, 10)
        for rn in (7, 8, 9):            # ingombro 3x3, colonne C-E
            for c in (2, 3, 4):
                r[rn][c] = "🟣"
        return _griglia(r, note or self.NOTE)

    def test_la_sagoma_35_del_cono_da_9_metri(self):
        self.assertEqual(R._cono_35(6), [2, 4, 6, 8, 6, 2])
        self.assertEqual(R._cono_35(3), [2, 4, 2])

    def test_il_cono_parte_dal_drago_nella_direzione_della_zona(self):
        svg = R.render_svg(self._griglia(), "p.md")
        (attr,) = _gruppi(svg, "cono")
        self.assertIn('data-dir="N"', attr)
        self.assertIn('data-lato="6"', attr)
        self.assertIn('data-origine="4,7"', attr)   # vertice sul lato nord dell'ingombro

    def test_una_lunghezza_fuori_dai_quadretti_non_si_arrotonda(self):
        # 9,9 m = 6,6 quadretti: l'arco sta a 6,6, non a 7, e contano i centri
        g = self._griglia(["@taglia D9 ; Enorme", "@zone B3-G4 ; Cono del soffio, 9,9 m in pianta"])
        svg = R.render_svg(g, "p.md")
        self.assertIn(f'A{6.6 * R.CELL:.1f} {6.6 * R.CELL:.1f} 0 0 1', svg)
        (k,) = R._coni(g["rows"], sorted(g["rows"]), 8, R.parse_annotations(g["annotations"]))
        vx, vy = k["vertice"]
        for c, r in k["celle"]:
            dx, dy = c + 0.5 - vx, vy - r - 0.5
            self.assertLessEqual(math.hypot(dx, dy), 6.6)
            self.assertLessEqual(abs(dx), dy)

    def test_senza_un_drago_dichiarato_il_cono_non_si_inventa(self):
        svg = R.render_svg(self._griglia(["@zone B3-G4 ; Cono del soffio, 9 m"]), "p.md")
        self.assertEqual(_gruppi(svg, "cono"), [])


class PercorsiSottoLePedineTest(unittest.TestCase):
    def test_il_percorso_si_interrompe_su_ogni_pedina(self):
        r = _vuota(6, 3)
        r[1][2] = "🔵"
        svg = R.render_svg(_griglia(r, ["@path Via ; A2 F2 ; #2c8c3c"]), "p.md")
        maschera = re.search(r'<mask id="m_pedine".*?</mask>', svg, re.S).group(0)
        self.assertEqual(maschera.count("<circle"), 1)
        self.assertIn('<g class="percorso" mask="url(#m_pedine)">', svg)


class OggettiConNomeTest(unittest.TestCase):
    def _scritte(self, emoji, note=()):
        r = _vuota(7, 5)
        r[2][3] = emoji
        svg = R.render_svg(_griglia(r, note), "p.md")
        return re.findall(r'<g class="scritta" data-tipo="oggetto">.*?<text[^>]*>([^<]+)</text>', svg)

    def test_gli_oggetti_ambigui_hanno_la_loro_scritta(self):
        for emoji, nome in (("🗼", "torre"), ("🏗", "gru"), ("🎯", "obiettivo"), ("🧫", "acido"), ("🪜", "scala")):
            self.assertEqual(self._scritte(emoji), [nome], emoji)

    def test_se_i_dati_lo_nominano_gia_non_si_scrive_due_volte(self):
        self.assertEqual(self._scritte("🗼", ["@zone D3-E3 ; torre nord"]), [])
        self.assertEqual(self._scritte("🎯", ["@zone D3-D3 ; Balista"]), [])

    def test_la_scala_su_un_bastione_si_nomina_lo_stesso(self):
        r = [["🔳"] * 6 for _ in range(5)]
        r[1][5] = "🪜"
        svg = R.render_svg(_griglia(r, ["@zone A1-F5 ; Bastione, +120 m"]), "p.md")
        self.assertIn(">scala</text>", svg)

    def test_un_pavimento_non_si_nomina(self):
        self.assertEqual(self._scritte("🟦"), [])


class StatuaSenzaCoprireTest(unittest.TestCase):
    def test_la_statua_a_elle_non_entra_nella_cella_della_pedina(self):
        r = _vuota(5, 4)
        r[1][1] = r[2][1] = r[2][2] = "🗿"
        r[1][2] = "🔵"
        svg = R.render_svg(_griglia(r), "p.md")
        g = re.search(r'<g class="statua">.*?</g>', svg, re.S).group(0)
        x, y, w, h = map(float, re.search(r'<use href="#pr_statue" x="([\d.]+)" y="([\d.]+)" '
                                          r'width="([\d.]+)" height="([\d.]+)"', g).groups())
        ox, oy = map(float, re.search(r'data-origine="([\d.]+),([\d.]+)"', g).groups())
        pedina = P.Box(ox + 2 * R.CELL, oy + R.CELL, ox + 3 * R.CELL, oy + 2 * R.CELL)
        self.assertEqual(P.area(P.Box(x, y, x + w, y + h), pedina), 0)


class SaleDichiarataTest(unittest.TestCase):
    RIGHE = ["⬜⬜⬜⬜", "⬜🪜⬜⬜", "⬜⬜⬜⬜"]

    def test_il_verso_dichiarato_da_la_freccia_senza_scritte_di_zona(self):
        svg = R.render_svg(_griglia(self.RIGHE, ["@sale B2 ; O"]), "p.md")
        (attr,) = _gruppi(svg, "scala")
        self.assertIn('data-sale="O"', attr)
        self.assertNotIn("data-verso", attr)
        self.assertIn('class="freccia"', svg)

    def test_le_quote_dichiarate_col_verso(self):
        svg = R.render_svg(_griglia(self.RIGHE, ["@sale B2 ; N ; +0 ; +10,5 m"]), "p.md")
        self.assertEqual(re.findall(r'data-quota="([^"]+)"', svg), ["+0 m", "+10,5 m"])

    def test_un_intervallo_di_celle(self):
        righe = ["⬜🪜⬜⬜", "⬜🪜⬜⬜", "⬜⬜⬜⬜"]
        svg = R.render_svg(_griglia(righe, ["@sale B1-B2 ; N"]), "p.md")
        self.assertIn('data-sale="N"', _gruppi(svg, "scala")[0])

    def test_un_verso_illeggibile_non_passa(self):
        svg = R.render_svg(_griglia(self.RIGHE, ["@sale B2 ; su"]), "p.md")
        self.assertIn('data-verso="mancante"', _gruppi(svg, "scala")[0])


class SaleNelContrattoTest(unittest.TestCase):
    """`sale` nel JSON: stesso nome della direttiva, dallo schema alla freccia."""

    def _spec(self, *sale):
        return {"title": "Prova", "map_size": [6, 6],
                "structures": [{"type": "🪜", "rect": [1, 1, 1, 3]}],
                "sale": list(sale)}

    def _errori_schema(self, spec):
        schema = json.loads((Path(C.__file__).parent / "schemas" / "tactical_map.schema.json")
                            .read_text(encoding="utf-8"))
        return list(jsonschema.Draft7Validator(schema).iter_errors(spec))

    def _compila(self, spec):
        cols, rows = C.validate(spec)
        return C.emit_master(spec, C.paint(spec, cols, rows))

    def test_lo_schema_accetta_cella_e_rettangolo(self):
        spec = self._spec({"at": [1, 1], "verso": "N"},
                          {"rect": [1, 1, 1, 3], "verso": "S", "quota_da": "+0", "quota_a": "+10,5"})
        self.assertEqual(self._errori_schema(spec), [])

    def test_lo_schema_rifiuta_verso_quota_e_chiavi_ignote(self):
        for voce in ({"at": [1, 1], "verso": "su"}, {"verso": "N"},
                     {"at": [1, 1], "verso": "N", "quota_a": "alta"},
                     {"at": [1, 1], "verso": "N", "salita": True}):
            with self.subTest(voce=voce):
                self.assertTrue(self._errori_schema(self._spec(voce)))

    def test_il_compilatore_scrive_la_direttiva(self):
        md = self._compila(self._spec({"at": [1, 1], "verso": "O"}))
        self.assertIn("\n@sale B2 ; O\n", md)
        md = self._compila(self._spec({"rect": [1, 1, 1, 3], "verso": "N", "quota_a": "+10,5"}))
        self.assertIn("\n@sale B2-B4 ; N ; ; +10,5\n", md)

    def test_dal_json_alla_freccia(self):
        md = self._compila(self._spec({"rect": [1, 1, 1, 3], "verso": "N", "quota_a": "+10,5 m"}))
        (mappa,) = R.extract_maps(md)
        svg = R.render_svg(mappa, "p.md")
        self.assertIn('data-sale="N"', _gruppi(svg, "scala")[0])
        self.assertEqual(re.findall(r'data-quota="([^"]+)"', svg), ["+10,5 m"])

    def test_il_compilatore_rifiuta_cio_che_non_torna(self):
        for voce in ({"at": [1, 1], "verso": "su"}, {"verso": "N"}, {"at": [9, 9], "verso": "N"},
                     {"at": [1, 1], "verso": "N", "quota_a": "alta"}):
            with self.subTest(voce=voce):
                with self.assertRaises(C.SpecError):
                    C.validate(self._spec(voce))

    def test_in_metri_si_converte_come_il_resto(self):
        spec = {"title": "Prova", "units_in": "meters", "map_size": [9, 9],
                "sale": [{"rect": [1.5, 1.5, 1.5, 4.5], "verso": "N"}]}
        self.assertEqual(C.normalize_units(spec)["sale"][0]["rect"], [1, 1, 1, 3])


class MisuraOpereTest(unittest.TestCase):
    def test_conta_le_scritte_sopra_muri_scale_e_percorsi(self):
        r = _vuota(10, 4)
        r[1] = ["🏰"] * 10
        m = R.misura_etichette(_griglia(r, ["@zone A2-J2 ; Muro nord"]), colloca=False)
        self.assertEqual((m["muro"], m["scala"], m["percorso"]), (1, 0, 0))


# --- R-346 ultimo giro: torre, cono, frecce e porta segreta, posa in pianta ----

class UltimoGiroTest(unittest.TestCase):
    def test_la_torre_e_tonda_con_merli_lungo_il_cerchio(self):
        torre = R.PROPS["pr_tower"]
        self.assertIn('<circle class="anello"', torre)
        self.assertEqual(torre.count('class="merlo"'), 10)

    def test_il_cono_ha_i_due_lati_netti_dal_vertice(self):
        r = _vuota(8, 10)
        for rn in (7, 8, 9):
            for c in (2, 3, 4):
                r[rn][c] = "🟣"
        svg = R.render_svg(_griglia(r, ConoTest.NOTE), "p.md")
        lati = re.findall(r'<path class="lato" d="M([\d.]+) ([\d.]+)L', svg)
        self.assertEqual(len(lati), 2)
        self.assertEqual(lati[0], lati[1])

    def _percorso(self, emoji, arrivo):
        r = _vuota(8, 3)
        r[1][4] = emoji
        svg = R.render_svg(_griglia(r, [f"@path Via ; A2 {arrivo} ; #2c8c3c"]), "p.md")
        return svg, re.search(r'<mask id="m_pedine".*?</mask>', svg, re.S).group(0)

    def test_il_percorso_non_copre_scalette_e_porte_segrete(self):
        for emoji in ("🪜", "\U0001F575"):
            emoji = emoji if emoji == "🪜" else SEGRETA
            _, maschera = self._percorso(emoji, "H2")
            self.assertEqual(maschera.count("<rect"), 2, emoji)     # fondo + la cella

    def test_la_punta_non_cade_sulla_porta_segreta(self):
        svg, _ = self._percorso(SEGRETA, "E2")
        gruppo = re.search(r'<g class="percorso".*?</g>', svg, re.S).group(0)
        punta = float(re.findall(r'<path d="M([\d.]+) [\d.]+L', gruppo)[-1])
        cella = float(re.search(r'<mask id="m_pedine".*?<rect x="([\d.]+)"[^>]*fill="#000"',
                                svg, re.S).group(1))
        self.assertLessEqual(punta, cella)

    def test_la_legenda_dice_che_la_freccia_sale(self):
        self.assertIn("la freccia indica la salita", R.render_svg(_griglia([["🪜", "⬜"]]), "p.md"))

    def test_in_pianta_numeri_e_quote_non_coprono_pedine_e_simboli(self):
        r = _vuota(8, 6)
        r[1][1] = r[1][2] = "🔵"
        r[3][5] = "🔵"
        note = ["@mark 2 ; B2 ; Cuoco", "@mark 3 ; C2 ; Scriba", "@mark 4 ; F4 ; Araldo"]
        svg = R.render_svg(_griglia(r, note), "p.md", "pianta")
        pedine = [(float(x), float(y)) for x, y in
                  re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="13[.\d]*" fill="url', svg)]
        bolli = re.findall(r'<g class="scritta" data-tipo="richiamo"><g(?: transform="translate\(([-\d.]+) ([-\d.]+)\)")?>'
                           r'<circle cx="([\d.]+)" cy="([\d.]+)"', svg)
        self.assertEqual((len(pedine), len(bolli)), (3, 3))
        for dx, dy, x, y in bolli:
            bx, by = float(x) + float(dx or 0), float(y) + float(dy or 0)
            for px, py in pedine:
                self.assertGreater(((bx - px) ** 2 + (by - py) ** 2) ** 0.5, 8.5 + 13.5 - 4)


SEGRETA = next(e for e, v in R.SYMBOLS.items() if v.get("prop") == "pr_secretdoor")


class LegendaSoloSimboliInMappaTest(unittest.TestCase):
    """La legenda non nomina un simbolo che in mappa non si vede."""

    NOTE = ["@taglia B2 ; Enorme", "@mark 1 ; B2 ; Ozyrrandion (GS 15) ; ; capo"]
    VOCE = R.SYMBOLS["🟣"]["it"]

    def _legenda(self, righe, **extra):
        svg = R.render_svg(_griglia(righe, self.NOTE), "p.md", **extra)
        return svg.split(">LEGENDA</text>", 1)[1]

    def test_il_simbolo_sostituito_dal_capo_non_ha_voce(self):
        righe = ["⬜⬜⬜⬜⬜⬜", "⬜🟣⬜⬜⬜⬜", "⬜⬜⬜⬜⬜⬜", "⬜⬜⬜⬜⬜⬜"]
        self.assertNotIn(self.VOCE, self._legenda(righe))

    def test_anche_quando_il_capo_occupa_tutto_il_blocco(self):
        righe = ["⬜⬜⬜⬜⬜⬜"] + ["⬜🟣🟣🟣⬜⬜"] * 3 + ["⬜⬜⬜⬜⬜⬜"]
        self.assertNotIn(self.VOCE, self._legenda(righe))

    def test_se_lo_stesso_simbolo_c_e_anche_altrove_la_voce_resta(self):
        righe = ["⬜⬜⬜⬜⬜⬜", "⬜🟣⬜⬜⬜⬜", "⬜⬜⬜⬜⬜⬜", "⬜⬜⬜⬜⬜⬜", "⬜⬜⬜⬜⬜🟣"]
        self.assertIn(self.VOCE, self._legenda(righe))

    def test_in_stampa_il_capo_si_disegna_come_a_schermo(self):
        righe = ["⬜⬜⬜⬜⬜⬜", "⬜🟣⬜⬜⬜⬜", "⬜⬜⬜⬜⬜⬜"]
        self.assertNotIn(self.VOCE, self._legenda(righe, stampa=True, parte="legenda"))


class LineaDelSoffioTest(unittest.TestCase):
    """Stessa zona del cono, testo «Linea … N m»: larga un quadretto, dal drago."""

    def _griglia(self, testo, zona="B3-G4", taglia=True):
        r = _vuota(8, 10)
        for rn in (7, 8, 9):            # ingombro 3x3, colonne C-E
            for c in (2, 3, 4):
                r[rn][c] = "🟣"
        note = (["@taglia D9 ; Enorme"] if taglia else []) + [f"@zone {zona} ; {testo}"]
        return _griglia(r, note)

    def _k(self, g):
        return R._coni(g["rows"], sorted(g["rows"]), 8, R.parse_annotations(g["annotations"]))

    def test_larga_un_quadretto_e_lunga_dai_dati(self):
        (k,) = self._k(self._griglia("Linea del soffio, 9 m: acido"))
        self.assertEqual((k["forma"], k["verso"], k["lato"]), ("linea", "N", 6))
        self.assertEqual(len({c for c, _ in k["celle"]}), 1)
        self.assertEqual(sorted(r for _, r in k["celle"]), [1, 2, 3, 4, 5, 6])  # dal bordo nord del drago

    def test_il_disegno_e_una_linea_e_non_un_cono(self):
        svg = R.render_svg(self._griglia("Linea del soffio, 9 m: acido"), "p.md")
        (attr,) = _gruppi(svg, "linea-soffio")
        self.assertIn('data-dir="N"', attr)
        self.assertIn('data-lato="6"', attr)
        self.assertEqual(_gruppi(svg, "cono"), [])

    def test_va_verso_la_zona_anche_di_lato(self):
        g = self._griglia("Linea del soffio, 3 m", zona="G8-H10")
        (k,) = self._k(g)
        self.assertEqual(k["verso"], "E")
        self.assertEqual(sorted(k["celle"]), [(5, 8), (6, 8)])

    def test_la_linea_non_esce_dalla_griglia(self):
        (k,) = self._k(self._griglia("Linea del soffio, 36 m"))
        self.assertEqual(sorted(r for _, r in k["celle"]), list(range(7)))

    def test_cambiando_solo_il_testo_si_torna_al_cono(self):
        (k,) = self._k(self._griglia("Cono del soffio, 9 m: acido"))
        self.assertEqual(k["forma"], "cono")

    def test_senza_un_drago_la_linea_non_si_inventa(self):
        svg = R.render_svg(self._griglia("Linea del soffio, 9 m", taglia=False), "p.md")
        self.assertEqual(_gruppi(svg, "linea-soffio"), [])


# --- R-346 giro 4: camminamenti, piano sopra il passaggio, portone -----------

class CamminamentoTest(unittest.TestCase):
    OVEST = ["@zone C1-D6 ; Camminamento della cinta ovest, 3 m, merlatura a ovest"]

    def _cinta(self, note=None):
        return _griglia(["⬜🧱🏰🏰⬜⬜"] * 6, self.OVEST if note is None else note)

    def test_il_piano_ha_parapetto_fuori_e_bordo_dentro(self):
        svg = R.render_svg(self._cinta(), "p.md")
        (attr,) = _gruppi(svg, "camminamento")
        self.assertIn('data-lato="O"', attr)
        self.assertIn('data-cordolo="E"', attr)
        self.assertIn('data-celle="18"', attr)      # la fila di 🧱 fuori è il parapetto
        self.assertEqual(_gruppi(svg, "parapetto"), [])
        self.assertIn('class="merlo"', svg)
        self.assertEqual(svg.count('class="bordo"'), 1)

    def test_la_quota_e_solo_quella_scritta(self):
        self.assertIn('data-quota=""', _gruppi(R.render_svg(self._cinta(), "p.md"), "camminamento")[0])
        svg = R.render_svg(self._cinta(["@zone C1-D6 ; Camminamento, 3 m, a 10,5 m, merlatura a ovest"]), "p.md")
        self.assertIn('data-quota="10,5 m"', _gruppi(svg, "camminamento")[0])

    def test_senza_il_lato_della_merlatura_non_si_inventa(self):
        svg = R.render_svg(self._cinta(["@zone C1-D6 ; Camminamento della cinta ovest"]), "p.md")
        self.assertEqual(_gruppi(svg, "camminamento"), [])

    def test_il_bordo_si_apre_dove_arriva_la_rampa(self):
        g = _griglia(["⬜⬜⬜⬜⬜⬜", "⬜🪜🪜🪜⬜⬜", "🏰🏰🏰🏰🏰🏰"],
                     ["@zone A3-F3 ; Camminamento, merlatura a sud", "@sale B2-D2 ; E"])
        svg = R.render_svg(g, "p.md")
        self.assertEqual(svg.count('class="bordo"'), 2)     # interrotto sopra D2, la cima

    def test_la_porta_sta_sotto_il_piano(self):
        g = _griglia(["⬜⬜⬜⬜⬜⬜", "🏰🏰🚪🚪🏰🏰", "⬜⬜⬜⬜⬜⬜"],
                     ["@zone A2-F2 ; Camminamento, merlatura a sud"])
        svg = R.render_svg(g, "p.md")
        self.assertEqual(len(_gruppi(svg, "passaggio")), 1)
        self.assertIn('data-stato="chiuso"', _gruppi(svg, "portone")[0])
        self.assertEqual(_gruppi(svg, "porta"), [])
        self.assertIn('data-celle="6"', _gruppi(svg, "camminamento")[0])

    def test_il_passaggio_detto_dal_testo_e_il_cancello_sfondato(self):
        g = _griglia(["⬜🔵⬜⬜", "🧱🧱🧱🧱", "⬜⬜⬜⬜"],
                     ["@zone A1-D2 ; Camminamento sopra il cancello, a +95 m, merlatura a sud; "
                      "sotto, il passaggio del cancello sfondato"])
        svg = R.render_svg(g, "p.md")
        self.assertIn('data-stato="sfondato"', _gruppi(svg, "portone")[0])
        self.assertIn('data-quota="+95 m"', _gruppi(svg, "camminamento")[0])
        self.assertIn('fill="url(#g_', svg)          # la pedina si disegna sopra il piano

    def test_la_regola_sta_in_legenda_solo_se_c_e_un_camminamento(self):
        self.assertIn("1d6 ogni 3 m", R.render_svg(self._cinta(), "p.md"))
        self.assertNotIn("1d6 ogni 3 m", R.render_svg(self._cinta([]), "p.md"))


# --- R-346 giro 5: ponte levatoio, portone in vista, scritte brevi, pianta ---

class PonteEPortoneTest(unittest.TestCase):
    """Un cancello di 4 quadretti, il ponte crollato davanti e un drago 3×3."""

    NOTE = ["@taglia A3 ; Enorme", "@mark 1 ; A3 ; Fauci (drago) ; FP ; capo",
            "@zone A1-D2 ; Camminamento sopra il cancello, merlatura a sud; sotto, il passaggio sfondato",
            "@zone A1-D1 ; Sopra il cancello, 15 m sul cortile: il cancello è sotto, sfondato",
            "@zone A3-D5 ; Relitto del ponte levatoio nel fossato (crollato il Giorno 2)",
            "@zone B1-C2 ; Cono del soffio, 6 m: acido"]

    def setUp(self):
        self.svg = R.render_svg(_griglia(["⬜⬜⬜⬜⬜", "🧱🧱🧱🧱🟦", "🟣🟣🟣🪵🟦",
                                          "🟣🟣🟣🪵🟦", "🟣🟣🟣🪵🟦"], self.NOTE), "p.md")

    def test_il_ponte_ha_due_bordi_con_asse_e_catena(self):
        (attr,) = _gruppi(self.svg, "ponte")
        self.assertIn('data-larghezza="4"', attr)
        self.assertEqual(self.svg.count('class="asse-bordo"'), 2)
        self.assertEqual(self.svg.count('class="catena"'), 2)

    def test_il_drago_ha_la_taglia_vera_anche_sul_ponte(self):
        self.assertIn('class="capo" data-lato="3"', self.svg)
        punte = self.svg.split('class="capo"')[1].split('<polygon points="')[1].split('"')[0]
        xs = [float(p.split(",")[0]) for p in punte.split()]
        self.assertEqual(max(xs) - min(xs), 3 * 28)

    def test_il_cono_sta_sopra_il_passaggio_e_il_portone(self):
        cono = self.svg.index('class="cono"')
        self.assertLess(self.svg.index('class="varco"'), cono)
        self.assertLess(self.svg.index('class="portone"'), cono)

    def test_il_cono_resta_trasparente(self):
        cono = self.svg[self.svg.index('class="cono"'):].split("</g>")[0]
        fondi = [float(o) for o in re.findall(r'fill="#7bbf3a" opacity="([\d.]+)"', cono)]
        self.assertTrue(fondi)
        self.assertLess(max(fondi), 0.5)

    def test_la_zona_che_ripete_il_camminamento_non_ha_scritta(self):
        scritte = re.findall(r'<g class="scritta" data-tipo="zona">(.*?)</g>', self.svg, re.S)
        testo = " ".join(re.findall(r">([^<>]+)</text>", "".join(scritte)))
        self.assertNotIn("Sopra il cancello", testo)
        self.assertNotIn("Sopra il cancello, 15 m", self.svg)   # la dice già il camminamento: una sola volta
        self.assertIn("Camminamento sopra il cancello", self.svg)
        self.assertNotIn("merlatura a", self.svg)

    def test_le_etichette_lunghe_si_accorciano_e_il_testo_intero_va_in_indicazioni(self):
        scritte = "".join(re.findall(r'<g class="scritta" data-tipo="zona">(.*?)</g>', self.svg, re.S))
        self.assertNotIn("crollato", scritte)
        self.assertIn("(crollato il Giorno 2)", " ".join(re.findall(r">([^<>]+)</text>", self.svg)))

    def test_il_nome_breve(self):
        self.assertEqual(R._nome_breve("Camminamento della cinta sud, 4,5 m, merlatura a sud"),
                         "Camminamento della cinta sud")
        self.assertEqual(R._nome_breve("Rampa piegata, ovest: da +80 a +92 m, rampa di 16,5 m"),
                         "Rampa piegata, ovest")
        self.assertEqual(R._nome_breve("Cono del soffio"), "Cono del soffio")


class PianoSopraIlCancelloTest(unittest.TestCase):
    """Il ponte di muro sopra il portone si legge anche sotto un soffio."""

    def setUp(self):
        self.svg = R.render_svg(_griglia(["⬜⬜⬜⬜⬜", "🧱🧱🧱🧱🟦", "🟣🟣🟣🪵🟦",
                                          "🟣🟣🟣🪵🟦", "🟣🟣🟣🪵🟦"], PonteEPortoneTest.NOTE), "p.md")

    def test_il_cono_passa_anche_sopra_il_piano_senza_coprirlo(self):
        # niente piano ridisegnato: il soffio è il livello più alto e traspare
        self.assertNotIn('class="piano-sopra"', self.svg)
        self.assertLess(self.svg.index('class="merlo-interno"'), self.svg.index('class="cono"'))

    def test_sul_cancello_il_bordo_interno_e_sottile_ma_c_e(self):
        alti = [float(h) for h in re.findall(r'height="([\d.]+)" class="bordo"', self.svg)]
        self.assertTrue(alti, "nessun bordo interno")
        self.assertEqual(set(alti), {float(R._MERLO_SUL_PASSAGGIO - 4)})     # tutto sopra il portone

    def test_il_portone_sta_dentro_lo_spessore_del_muro(self):
        portone = self.svg.split('class="portone"')[1].split('</g></g>')[0]
        self.assertIn('class="battente"', portone)
        self.assertIn('class="arco-apertura"', portone)
        self.assertIn('class="stipite"', portone)
        self.assertNotIn('class="arco-portone"', self.svg)
        faccia = float(re.search(r'data-faccia="([\d.]+)"', portone).group(1))
        ys = [float(y) for pts in re.findall(r'<polygon points="([^"]+)"', portone)
              for y in (p.split(",")[1] for p in pts.split())]
        ys += [float(y) for d in re.findall(r' d="([^"]+)"', portone)
               for y in re.findall(r"[ML]-?[\d.]+ (-?[\d.]+)", d)]
        self.assertLessEqual(max(ys), faccia)                    # niente sporge dal muro
        self.assertGreaterEqual(min(ys), faccia - 3 * R.CELL)

    def test_il_piano_sopra_il_passaggio_resta_pieno(self):
        ombra = re.search(r'<g class="passaggio"><rect [^>]*opacity="([\d.]+)"', self.svg)
        self.assertLessEqual(float(ombra.group(1)), 0.15)


class RichiamoTest(unittest.TestCase):
    def test_il_richiamo_non_passa_sopra_un_segnalino(self):
        from posa_etichette import Box, Etichetta, Ostacolo, colloca, taglia
        e = Etichetta("richiamo", "3", Box(200, 200, 214, 214), [(15, 15)], (200, 182))
        unita = Box(196, 180, 218, 198)
        muri = [Box(150, 182, 195, 250), Box(219, 182, 270, 250), Box(195, 215, 219, 250)]
        ostacoli = [Ostacolo("segnalino", unita)] + [Ostacolo("simbolo", b) for b in muri]
        posa, = colloca([e], ostacoli, [], Box(0, 0, 600, 600))
        self.assertFalse(posa.richiamo and taglia(*posa.richiamo, unita), posa)

    def test_il_richiamo_non_taglia_un_oggetto_di_scena(self):
        from posa_etichette import Box, Etichetta, Ostacolo, colloca, taglia
        e = Etichetta("richiamo", "3", Box(200, 200, 214, 214), [(15, 15)], (200, 182))
        incudine = Box(196, 180, 218, 198)
        muri = [Box(150, 182, 195, 250), Box(219, 182, 270, 250), Box(195, 215, 219, 250)]
        ostacoli = [Ostacolo("simbolo", incudine, True)] + [Ostacolo("simbolo", b) for b in muri]
        posa, = colloca([e], ostacoli, [], Box(0, 0, 600, 600))
        self.assertFalse(posa.richiamo and taglia(*posa.richiamo, incudine), posa)

    def test_di_un_area_alta_il_nome_scorre_lungo_il_lato(self):
        from posa_etichette import Box, Etichetta, Ostacolo, colloca
        e = Etichetta("zona", "Scala", Box(100, 100, 128, 324), [(60, 14)], (101, 102))
        piena = Ostacolo("simbolo", Box(60, 60, 128, 360))            # la scala stessa e il muro
        ingombri = [Ostacolo("simbolo", Box(128, 90, 240, 120)), Ostacolo("simbolo", Box(128, 190, 240, 236), True)]
        posa, = colloca([e], [piena] + ingombri, [], Box(0, 0, 600, 600))
        self.assertIsNone(posa.richiamo, posa)                        # accanto, senza linea


class PiantaMuraTest(unittest.TestCase):
    """Il tema pianta disegna il camminamento, le arcate e le scale come la pergamena."""

    RIGHE = ["🔳🔳🔳🔳🔳", "🔳🟫🟫🟫🔳", "🔳🪜🟫🟫🔳", "🔳🪜🟫🟫🔳", "🔳⬜🟫🟫🔳", "🔳🔳🚪🔳🔳"]
    NOTE = ["@zone A1-E1 ; Camminamento nord a +10,5 m",
            "@zone A6-E6 ; Camminamento sud a +10,5 m, merlatura a sud",
            "@zone A1-A6 ; Camminamento ovest a +10,5 m, merlatura a ovest",
            "@zone E1-E6 ; Camminamento est a +10,5 m, merlatura a est",
            "@sale B3-B4 ; S"]

    def _svg(self, note=None):
        return R.render_svg(_griglia(self.RIGHE, self.NOTE if note is None else note), "p.md", tema="pianta")

    def test_i_merli_stanno_sui_due_lati_come_in_pergamena(self):
        svg = self._svg()
        perg = R.render_svg(_griglia(self.RIGHE, self.NOTE), "p.md")
        for classe in ('class="merlo"', 'class="merlo-interno"'):
            self.assertGreater(svg.count(classe), 0)
            self.assertEqual(svg.count(classe), perg.count(classe), classe)

    def test_la_porta_e_il_portone_della_pergamena(self):
        perg = R.render_svg(_griglia(self.RIGHE, self.NOTE), "p.md")
        self.assertEqual(_gruppi(self._svg(), "varco"), _gruppi(perg, "varco"))

    def test_la_rampa_ha_un_terreno_solo(self):
        import render_map_pianta as P
        base = {1: ["t_dais", None, "t_earth"], 2: ["t_dais", "t_dais", "t_floor"],
                3: ["t_dais", "t_earth", "t_earth"]}
        P._uniforma_rampe(base, [{(1, 0), (1, 1), (1, 2)}], [1, 2, 3], lambda r, c: base[r + 1][c])
        self.assertEqual({base[n][1] for n in (1, 2, 3)}, {"t_earth"})

    def test_senza_zone_di_camminamento_la_porta_resta_porta(self):
        svg = self._svg([])
        self.assertEqual(_gruppi(svg, "arcata"), [])
        self.assertEqual(_gruppi(svg, "camminamento"), [])


# --- R-346 giro 6: contatti fra piani, terreno sotto le pedine, scritte ---

class ContattoTraPianiTest(unittest.TestCase):
    """Niente merli né cordoli fra due piani calpestabili che si toccano."""

    def _svg(self, testo="Camminamento sopra il cancello, unisce il bastione, merlatura a sud"):
        righe = ["🔳🔳🔳🔳⬜⬜⬜⬜"] * 2 + ["🔳🔳🔳🔳⬜⬜⬜⬜"] * 2 + ["⬜⬜⬜⬜🧱🧱🧱🧱"]
        return R.render_svg(_griglia(righe, ["@zone A1-D5 ; Bastione G1", f"@zone E3-H5 ; {testo}"]), "p.md")

    def _merli_est(self, svg):
        torre = svg.split('class="torre"')[1].split("</g>")[0]
        x_est = 46 + 4 * 28 - 8
        y0 = 80 + 2 * 28
        return [y for x, y in re.findall(r'class="merlo" x="([\d.]+)" y="([\d.]+)"', torre)
                if abs(float(x) + 7.56 / 2 - (x_est + 6)) < 8 and y0 < float(y) < y0 + 2 * 28]

    def test_il_bastione_non_ha_merli_dove_arriva_il_camminamento(self):
        self.assertEqual(self._merli_est(self._svg()), [])

    def test_se_i_dati_dicono_unisce_il_muro_si_apre(self):
        self.assertIn('class="accesso"', self._svg())

    def test_se_i_dati_non_dicono_nulla_il_muro_non_si_apre_c_e_solo_la_porta(self):
        svg = self._svg("Camminamento della cinta, merlatura a sud")
        self.assertEqual(self._merli_est(svg), [])
        self.assertNotIn('class="accesso"', svg)
        self.assertEqual(svg.count('class="vano-porta"'), 1)

    def test_il_cordolo_si_apre_verso_un_altro_camminamento(self):
        righe = ["⬜⬜⬜⬜⬜⬜"] * 4
        g = _griglia(righe, ["@zone A1-C4 ; Camminamento ovest, merlatura a ovest",
                             "@zone D2-F3 ; Camminamento nord, merlatura a sud"])
        cordoli = [(float(w), float(h)) for w, h in re.findall(
            r'width="([\d.]+)" height="([\d.]+)" class="bordo"', R.render_svg(g, "p.md"))]
        self.assertEqual(sorted(h for w, h in cordoli if h > w), [28.0, 28.0])     # sopra e sotto il contatto


class TerrenoSottoLePedineTest(unittest.TestCase):
    def test_la_pedina_accanto_a_scala_e_roccia_sta_sul_terreno(self):
        rows = {1: ["🏰", "🪜", "🔴", "🔴", "🟫"]}
        base = R._resolve_bases(rows, 5)[1]
        self.assertEqual(base[2:4], ["t_earth", "t_earth"])
        self.assertEqual(base[1], "t_wall")            # la scala resta com'era

    def test_la_pedina_fra_due_muri_resta_sul_muro(self):
        self.assertEqual(R._resolve_bases({1: ["🏰", "🔴", "🏰"]}, 3)[1][1], "t_wall")


class ScritteGiro6Test(unittest.TestCase):
    def test_il_riquadro_e_largo_quanto_il_testo(self):
        e = R._scritta_zona("Rampa", R.Box(100, 100, 400, 200), 46, 600, 600)
        self.assertAlmostEqual(e.forme[0][0], R._largo("Rampa", 10.5) + 6, places=2)
        self.assertNotAlmostEqual(R._largo("iiii", 10.5), R._largo("MMMM", 10.5))

    def test_il_nome_del_camminamento_stretto_va_lungo_il_muro(self):
        g = _griglia(["⬜🧱🔳🔳⬜⬜⬜⬜"] * 14, ["@zone B1-D14 ; Camminamento della cinta ovest, merlatura a ovest"])
        svg = R.render_svg(g, "p.md")
        (scritta,) = re.findall(r'<g class="scritta" data-tipo="zona">(.*?)</g>', svg, re.S)
        self.assertIn("rotate(-90", scritta)
        x, w = map(float, re.search(r'<rect x="([\d.]+)" y="[\d.]+" width="([\d.]+)"', scritta).groups())
        self.assertTrue(46 + 28 <= x and x + w <= 46 + 4 * 28, (x, w))

    def test_indicazioni_su_due_colonne(self):
        note = [f"@mark {i} ; {chr(65 + i)}1 ; Voce numero {i}" for i in range(1, 9)]
        svg = R.render_svg(_griglia(["⬜" * 36] * 3, note), "p.md")
        parte = svg.split("INDICAZIONI")[1].split("LEGENDA")[0]
        xs = {x for x in re.findall(r'<text x="([\d.]+)" y="[\d.]+" font-size="11"', parte)}
        self.assertEqual(len(xs), 2, xs)


# --- R-346 giro 7: gradini col varco nei merli, bordo sotto le pedine, torre ---

class Giro9Test(unittest.TestCase):
    """Torri ai due capi di un cancello: scritte fuori, merli sottili sul
    passaggio, gradini fra i merli, un solo sistema di quote."""

    RIGHE = (["⬜" * 16] * 2
             + ["🔳🔳🔳🔳🏰🏰⬜⬜⬜⬜🏰🏰🔳🔳🔳🔳",
                "🔳🎯🔵🔳🏰🏰⬜⬜⬜⬜🏰🏰🔳🔵🎯🔳",
                "🔳⬜⬜🔳🧱🧱🚪🚪🚪🚪🧱🧱🔳⬜⬜🔳",
                "🔳🔳🔳🔳⬜⬜⬜⬜⬜⬜⬜⬜🔳🔳🔳🔳"]
             + ["🟦" * 16] * 3)
    NOTE = ["@zone A3-D6 ; Torre Ovest: alta 20 m, 1 balista",
            "@zone M3-P6 ; Torre Est: alta 20 m, 1 balista",
            "@zone E3-L5 ; Camminamento della cinta, a +95 m, merlatura a sud; sotto, il passaggio del cancello",
            "@zone E3-F5 ; Gradini dal camminamento alla Torre Ovest: scala graduale, varco nei merli"]

    def setUp(self):
        self.registro = {}
        self.svg = R.render_svg(_griglia(self.RIGHE, self.NOTE), "p.md", registro=self.registro)

    def test_i_nomi_delle_torri_stanno_fuori_sotto_e_uguali(self):
        from posa_etichette import area
        pose = {e.testo: (e.ancora, p.box) for e, p in zip(self.registro["etichette"], self.registro["pose"])
                if e.testo.startswith("Torre")}
        self.assertEqual(len(pose), 2)
        for torre, nome in pose.values():
            self.assertGreaterEqual(nome.y0, torre.y1, "sotto la torre")
        (a, na), (b, nb) = pose.values()
        self.assertEqual(na.y0 - a.y1, nb.y0 - b.y1, "uguali sui due lati")
        for specie in ("balista", "scala"):
            self.assertIn(specie, self.registro["opere"])
            self.assertEqual([1 for p in self.registro["pose"] for c in self.registro["opere"][specie]
                              if area(p.box, c) > 6], [], specie)

    def test_sul_cancello_merli_sottili_e_i_gradini_stanno_fra_i_merli(self):
        def rett(classe, testo):
            return [tuple(map(float, m)) for m in re.findall(
                rf'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)" class="{classe}"', testo)]
        fronte = self.svg.split('<g class="varco">')[1]
        cancello, cinta = rett("merlo", fronte), rett("merlo", self.svg.split('<g class="varco">')[0])
        self.assertTrue(cancello and cinta)
        self.assertLess(max(h for *_, h in cancello), min(h for *_, h in cinta) * 0.75)
        interni = rett("merlo-interno", self.svg)
        sul_varco = [h for x, _, _, h in interni if min(c[0] for c in cancello) - 1 <= x <= max(c[0] for c in cancello)]
        self.assertTrue(sul_varco)
        self.assertLess(max(sul_varco), max(h for *_, h in interni) * 0.75)
        scala = self.svg.split('class="scala"')[1]
        _, y, _, h = map(float, re.search(
            r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"', scala).groups())
        x_scala = float(re.search(r'<rect x="([\d.]+)"', scala).group(1))
        for classe in ("merlo", "merlo-interno"):
            for mx, my, mw, mh in rett(classe, self.svg):
                if x_scala <= mx < x_scala + 2 * R.CELL:
                    self.assertFalse(my < y + h and y < my + mh, f"{classe} coperto dai gradini")
            colonne = [int((mx - 46) // R.CELL) for mx, *_ in rett(classe, self.svg)]
            self.assertIn(4, colonne, f"{classe} manca accanto alla cima dei gradini")

    def test_con_le_quote_col_segno_le_altezze_nude_non_hanno_targa(self):
        targhe = re.findall(r'<g class="quota[^"]*"[^>]*>(?:(?!</g>).)*?>([^<>]*\d m)</text>', self.svg, re.S)
        self.assertIn("+95 m", targhe)
        self.assertEqual([t for t in targhe if not t.startswith("+")], [])
        senza = R.render_svg(_griglia(self.RIGHE, self.NOTE[:2]), "p.md")
        self.assertIn('data-quota="20 m"', senza)      # da sole restano: un sistema c'è già


class GradiniColVarcoTest(unittest.TestCase):
    NOTE = ["@zone A1-C5 ; Camminamento della cinta, 4,5 m, merlatura a sud",
            "@zone D1-H5 ; Bastione G1",
            "@zone A1-C3 ; Gradini dal camminamento al bastione G1: scala graduale, varco nei merli del bastione"]

    def _svg(self, muro="🏰"):
        righe = [muro * 3 + "🔳" * 5] * 3 + ["🏰🏰🏰" + "🔳" * 5] * 2
        return R.render_svg(_griglia(righe, self.NOTE), "p.md")

    def test_la_scaletta_si_disegna_anche_dove_la_griglia_ha_il_muro(self):
        for muro in ("🏰", "🪜"):
            (attr,) = _gruppi(self._svg(muro), "scala")
            self.assertIn('data-sale="E"', attr)        # sale verso il bastione
            self.assertIn('data-celle="9"', attr)

    def test_il_bastione_ha_il_varco_dove_arrivano_i_gradini(self):
        self.assertEqual(self._svg().count('class="accesso"'), 3)
        self.assertEqual(self._svg().count('class="stipite-varco"'), 2)


class BordoSottoLePedineTest(unittest.TestCase):
    def test_il_cordolo_esce_dalla_casella_dove_sta_una_pedina(self):
        g = _griglia(["⬜⬜⬜⬜", "⬜🔵⬜⬜", "🏰🏰🏰🏰"], ["@zone A2-D3 ; Camminamento, merlatura a sud"])
        cordoli = re.findall(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="[\d.]+" class="bordo"',
                             R.render_svg(g, "p.md"))
        sotto = {float(y) for x, y, w in cordoli if float(x) == 46 + 28}
        altri = {float(y) for x, y, w in cordoli if float(x) != 46 + 28}
        self.assertEqual((len(sotto), len(altri)), (1, 1))
        self.assertLess(sotto.pop(), altri.pop())      # sul lato nord: esce più su, fuori dalla casella


class ScritteETitoliGiro7Test(unittest.TestCase):
    def test_la_scritta_non_sta_sul_muro_del_bastione(self):
        righe = ["🔳" * 6 + "⬜" * 14] * 6
        g = _griglia(righe, ["@zone A1-F6 ; Bastione B1",
                             "@zone F3-F3 ; Scala chiusa nella roccia al bastione B1"])
        registro = {}
        R.render_svg(g, "p.md", registro=registro)
        muro = R._ostacoli_torre({(c, r) for c in range(6) for r in range(6)}, 46, 80)
        for posa in registro["pose"]:
            for o in muro:
                self.assertLessEqual(P.area(posa.box, o.box), 6.0, posa.box)

    def test_il_filetto_comincia_dopo_il_titolo(self):
        svg = R.render_svg(_griglia(["⬜" * 36] * 3, ["@mark 1 ; A1 ; Voce"]), "p.md")
        for titolo in ("INDICAZIONI", "LEGENDA"):
            x = float(re.search(rf'<text x="([\d.]+)"[^>]*>{titolo}</text>\s*<path d="M([\d.]+)', svg).group(2))
            self.assertGreaterEqual(x, 46 + R._largo(titolo, 12) + 2 * len(titolo) + 6)


class Giro3Test(unittest.TestCase):
    def test_il_punto_e_virgola_nel_testo_non_diventa_una_sigla(self):
        ann = R.parse_annotations(["@mark 17 ; BX57 ; Riserva: veterani; il DM la manda (GS 3-4)"])
        self.assertEqual(ann["marks"][0]["sigla"], "")
        self.assertEqual(ann["marks"][0]["text"], "Riserva: veterani; il DM la manda (GS 3-4)")

    def test_una_cella_sola_non_si_scrive_come_intervallo(self):
        ann = R.parse_annotations(["@zone F9-F9 ; Scala", "@zone A1-B2 ; Sala"])
        righe = R._testi_indicazioni(ann)
        self.assertEqual(righe, ["F9 — Scala", "A1–B2 — Sala"])

    def test_la_scritta_di_un_bastione_non_ripete_la_quota_del_bollino(self):
        self.assertEqual(R._senza_quota("Bastione Nord B1, +120 m", "+120 m"), "Bastione Nord B1")
        self.assertEqual(R._senza_quota("B2 a +120 m, balista", "+120 m"), "B2, balista")
        self.assertEqual(R._senza_quota("Torre Est", ""), "Torre Est")

    def test_fra_i_gradini_del_varco_e_la_rampa_non_c_e_il_filo(self):
        rampa = [(0, 0), (1, 0), (0, 1), (1, 1)]
        varco = [(0, 2), (1, 2)]
        rampe = [{"celle": set(varco), "sale": "E", "varco": True}, {"celle": set(rampa), "sale": ""}]
        R._apri_approdi(rampe)
        self.assertEqual(rampe[1]["aperti"], {(0, 1, "S"), (1, 1, "S")})
        self.assertEqual(rampe[0]["aperti"], {(0, 2, "N"), (1, 2, "N")})
        svg = R._corpo_scala({**rampe[1], "da": "", "a": ""}, 0, 0, lambda c, r: None)
        c = R.CELL
        fili = "".join(re.findall(r'<path (?:class="bordi" )?d="([^"]*)" stroke="#(?:14100a|241c10)"', svg))
        self.assertNotIn(f" {2 * c}h", fili)
        self.assertIn("M0 0h", fili)

    def test_la_zona_di_una_scala_non_ha_il_tratteggio_attorno(self):
        righe = ["⬜⬜⬜⬜⬜", "⬜🪜🪜🪜⬜", "⬜⬜⬜⬜⬜"]
        svg = R.render_svg(_griglia(righe, ["@zone B2-D2 ; Scala"]), "p.md")
        self.assertNotIn('stroke-dasharray="5 4"', svg)

    def test_le_targhette_dei_gruppi_scansano_le_rampe(self):
        import posa_etichette as P
        rampa = P.Ostacolo("rampa", P.Box(0, 0, 100, 40))
        confini = P.Box(0, 0, 400, 400)
        def posa(tipo):
            e = P.Etichetta(tipo, "x", P.Box(40, 40, 60, 60), [(50.0, 16.0)], (20.0, 10.0))
            return P.colloca([e], [rampa], [], confini)[0].box
        self.assertEqual(P.area(posa("gruppo"), rampa.box), 0.0)
        self.assertGreater(P.area(posa("zona"), rampa.box), 0.0)


def _fortino(extra=(), ultima="🧱🧱🧱🧱🧱🧱🧱🧱🧱🧱"):
    """Torre 4×4 a sinistra, camminamento che la tocca a est, merlatura a sud."""
    righe = ["🟫🟫🟫🟫🟫🟫🟫🟫🟫🟫",
             "🗼🗼🗼🗼🟫🟫🟫🟫🟫🟫",
             "🗼⬜⬜🗼🏰🏰🏰🏰🏰🏰",
             "🗼🪜🔵🗼🏰🏰🏰🏰🏰🏰",
             "🗼🎯🗼🗼" + ultima[:6],
             "🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩"]
    return _griglia(righe, ["@zone A2-D5 ; Torre Ovest: +20 m",
                            "@zone E3-J5 ; Camminamento della cinta sud, a 12 m, merlatura a sud",
                            "@zone B4-B4 ; Scala a chiocciola interna: da +80 a +100 m", *extra])


class TorreCorpoTest(unittest.TestCase):
    def test_il_piano_copre_tutta_la_torre(self):
        # sotto i merli e le pedine c'è il piano della torre, non il prato
        svg = R.render_svg(_fortino(), "t.md")
        c = R.CELL
        self.assertRegex(svg, rf'<rect class="piano-torre" [^>]*width="{4 * c}" height="{4 * c}"')

    def test_la_chiocciola_e_disegnata_tonda(self):
        svg = R.render_svg(_fortino(), "t.md")
        self.assertIn('class="chiocciola"', svg)
        self.assertNotIn('class="scala"', svg)

    def test_il_camminamento_entra_dalla_porta(self):
        svg = R.render_svg(_fortino(), "t.md")
        self.assertIn('class="vano-porta"', svg)

    def test_con_la_scala_chiusa_nessuna_porta_dal_camminamento(self):
        svg = R.render_svg(_fortino(["@zone B3-B3 ; Scala chiusa nella roccia alla torre"]), "t.md")
        self.assertNotIn('class="vano-porta"', svg)


class RampaPiegataTest(unittest.TestCase):
    def setUp(self):
        righe = ["🟫🟫🟫🟫🟫🟫", "🟫🪜🪜🪜🪜🟫", "🟫🪜🪜🪜🪜🟫", "🟫🪜🪜🪜🪜🟫", "🏰🏰🏰🏰🏰🏰"]
        self.svg = R.render_svg(_griglia(righe, [
            "@zone B2-E4 ; Rampa piegata: da +80 a +92 m",
            "@zone A5-F5 ; Camminamento, merlatura a sud"]), "r.md")

    def test_piega_a_elle_con_la_freccia(self):
        d = re.search(r'class="scala piegata".*?<path class="freccia-elle" d="([^"]*)"', self.svg, re.S)
        self.assertIsNotNone(d)
        self.assertEqual(d.group(1).count("L"), 2)

    def test_quote_di_piede_e_di_cima(self):
        self.assertIn('data-quota="+80 m"', self.svg)
        self.assertIn('data-quota="+92 m"', self.svg)


class PonteInteroTest(unittest.TestCase):
    def test_le_celle_ponte_fanno_un_impalcato_continuo_con_catene(self):
        righe = ["⬜⬜⬜⬜", "🟦🌉🌉🟦", "🟦🌉🌉🟦", "🟦🌉🌉🟦"]
        svg = R.render_svg(_griglia(righe, ["@zone B2-C4 ; Ponte levatoio"]), "p.md")
        self.assertIn('data-stato="intero"', svg)
        self.assertIn('class="catena"', svg)
        ys = [float(y) for y in re.findall(r'<rect class="tavola" x="[\d.]+" y="([\d.]+)"', svg)]
        passi = {round(b - a, 1) for a, b in zip(ys, ys[1:])}
        self.assertEqual(passi, {R.CELL / 2})


class CancelloTest(unittest.TestCase):
    def setUp(self):
        righe = ["🏰🏰🏰🏰🏰🏰", "🏰🏰🏰🏰🏰🏰", "🧱🧱🚪🚪🧱🧱", "🟦🟦🟦🟦🟦🟦"]
        self.svg = R.render_svg(_griglia(righe, [
            "@zone A1-F2 ; Camminamento sopra il cancello, merlatura a sud",
            "@path Ritirata ; C4 C1 ; #2c8c3c"]), "c.md")

    def test_la_porta_davanti_al_muro_e_un_portone_a_due_ante(self):
        portone = self.svg.split('class="portone"')[1].split('</g></g>')[0]
        self.assertEqual(portone.count('class="battente"'), 2)

    def test_il_portone_non_ha_tondini(self):
        portone = self.svg[self.svg.index('class="portone"'):].split('</g></g>')[0]
        self.assertNotIn("<circle", portone)

    def test_il_percorso_si_interrompe_sotto_il_piano(self):
        self.assertIn('class="percorso" mask="url(#m_ritirata)"', self.svg)
        maschera = re.search(r'<mask id="m_ritirata".*?</mask>', self.svg, re.S).group(0)
        self.assertIn('class="sotto"', maschera)


class TorreAccantoAllaScalaTest(unittest.TestCase):
    def test_la_torre_tonda_non_copre_la_scala(self):
        righe = ["⬜⬜⬜⬜⬜⬜⬜", "⬜⬜⬜⬜⬜⬜⬜", "⬜🪜🪜🪜🗼⬜⬜", "⬜⬜⬜⬜⬜⬜⬜", "⬜⬜⬜⬜⬜⬜⬜"]
        ((cx, _, r),) = _tonde(R.render_svg(_griglia(righe), "t.md"))
        self.assertGreaterEqual(cx - r, 46 + 4 * 28)


class MerliSopraIlCancelloTest(unittest.TestCase):
    def test_i_merli_sul_passaggio_sono_piu_sottili_di_quelli_accanto(self):
        righe = ["⬜⬜⬜⬜⬜⬜", "🏰🏰🏰🏰🏰🏰", "🧱🧱🚪🚪🧱🧱"]
        svg = R.render_svg(_griglia(righe[:2] + ["🧱🧱🚪🚪🚪🚪"], [
            "@zone A2-B2 ; Camminamento, merlatura a sud",
            "@zone C2-F2 ; Camminamento sopra il cancello, merlatura a sud; sotto, il passaggio"]), "m.md")
        alti = sorted({float(h) for h in re.findall(r'height="([\d.]+)" class="merlo"', svg)})
        self.assertEqual(alti, [R._MERLO_SUL_PASSAGGIO, R.CELL * 0.62 + 5])

    def test_accanto_al_cancello_il_bordo_interno_resta_spesso(self):
        svg = R.render_svg(_griglia(["⬜⬜⬜⬜⬜⬜", "🏰🏰🏰🏰🏰🏰", "🧱🧱🚪🚪🚪🚪"], [
            "@zone A2-B2 ; Camminamento, merlatura a sud",
            "@zone C2-F2 ; Camminamento sopra il cancello, merlatura a sud; sotto, il passaggio"]), "m.md")
        alti = {float(h) for h in re.findall(r'height="([\d.]+)" class="bordo"', svg)}
        self.assertGreaterEqual(max(alti), 10, alti)
        self.assertLessEqual(min(alti), max(alti) / 2)

    def test_sul_passaggio_il_passo_e_piu_fitto(self):
        svg = R.render_svg(_griglia(["⬜⬜⬜⬜⬜⬜⬜⬜"] + ["🏰🏰🚪🚪🚪🚪🏰🏰"] * 2 + ["⬜⬜⬜⬜⬜⬜⬜⬜"], [
            "@zone A2-H3 ; Camminamento sopra il cancello, merlatura a sud; sotto, il passaggio"]), "m.md")
        for classe in ("merlo", "merlo-interno"):
            larghi = [float(m) for m in re.findall(rf'<rect x="[^"]*" y="[^"]*" width="([\d.]+)" '
                                                   rf'height="[^"]*" class="{classe}"', svg)]
            stretti = [w for w in larghi if w < R.CELL / 2]
            self.assertEqual(len(stretti), 2 * 4, classe)     # due per quadretto sui quattro del varco
            self.assertEqual(len(larghi) - len(stretti), 4, classe)
        self.assertLessEqual(R._MERLO_SUL_PASSAGGIO, (R.CELL * 0.62 + 5) / 2)


class CopertureTest(unittest.TestCase):
    """R-346: nessun segnalino, riquadro o struttura copre un altro."""

    NOTE = ["@zone C2-C2 ; balista"]

    def _c(self, righe, note):
        return R.coperture(_griglia(righe, note))

    def test_il_segnalino_accanto_alla_balista_la_copre(self):
        esito = self._c(["⬜⬜⬜⬜⬜⬜", "⬜🔵🎯⬜⬜⬜"], self.NOTE)
        self.assertIn(("balista", (2, 2), "pedina", (1, 2)), esito)

    def test_a_due_quadretti_non_la_copre(self):
        self.assertEqual(self._c(["⬜⬜⬜⬜⬜⬜", "🔵⬜🎯⬜⬜⬜"], self.NOTE), [])

    def test_il_segnalino_accanto_alla_chiocciola_la_copre(self):
        esito = self._c(["⬜⬜⬜⬜", "⬜🔵🪜⬜"], ["@zone C2-C2 ; Scala a chiocciola"])
        self.assertIn(("chiocciola", (2, 2), "pedina", (1, 2)), esito)

    def test_due_riquadri_accavallati(self):
        righe = ["🔵🔵🔵⬜", "🔵🔵🔵⬜", "⬜⬜🔴🔴", "⬜⬜🔴🔴"]
        self.assertEqual(self._c(righe, []), [])
        righe = ["🔵🔵🔵⬜", "🔵🔵🔵⬜", "🔵🔴🔴🔴", "🔵🔴🔴🔴"]
        self.assertTrue([v for v in self._c(righe, []) if v[0] == "riquadro" and v[2] == "riquadro"])

    def test_in_torre_due_schiere_vicine_non_accavallano_i_riquadri(self):
        righe = ["🗼🗼🗼🗼🗼🗼", "🗼🔵🔵🔵🔵🗼", "🗼🔵🔵🔵🔵🗼", "🗼🔴🔴🔴🔴🗼", "🗼🔴🔴🔴🔴🗼", "🗼🗼🗼🗼🗼🗼"]
        g = _griglia(righe, ["@zone A1-F6 ; Torre Ovest, alta 20 m"])
        self.assertTrue(R._torri(g["rows"], sorted(g["rows"]), R.parse_annotations(g["annotations"])))
        self.assertEqual(R.coperture(g), [])


class RaccordoTorrettaTest(unittest.TestCase):
    """R-346: fra la torretta (o il vuoto) e i merli esterni non resta lastrico."""

    def _svg(self, extra):
        righe = ["🧱🏰🏰🏰⬜⬜"] * 8
        return R.render_svg(_griglia(righe, ["@zone A1-D8 ; Camminamento ovest, merlatura a ovest"] + extra), "t.md")

    def test_la_torretta_si_raccorda_al_filo_dei_merli(self):
        svg = self._svg(["@torretta B3-D5 ; ferrata S"])
        x, w = map(float, re.search(r'class="torretta-corpo" x="([\d.]+)" y="[\d.]+" width="([\d.]+)"', svg).groups())
        merlo = re.search(r'<g class="camminamento".*?<rect x="([\d.]+)" y="[\d.]+" width="([\d.]+)" '
                          r'height="[\d.]+" class="merlo"', svg, re.S)
        self.assertLessEqual(x, float(merlo.group(1)) + float(merlo.group(2)) + 0.1)    # dal merlo
        self.assertAlmostEqual(x + w, R.MARGIN + 4 * R.CELL, delta=0.1)

    def test_i_merli_della_torretta_allargata_restano_dentro(self):
        svg = self._svg(["@torretta B3-D5 ; ferrata S"])
        corpo = svg.split('class="torretta-corpo"')[1].split('class="chiocciola-torretta"')[0]
        y0 = float(re.search(r' y="([\d.]+)"', corpo).group(1))
        alto = float(re.search(r' height="([\d.]+)"', corpo).group(1))
        for y, h in re.findall(r'<rect x="[\d.]+" y="([\d.]+)" width="[\d.]+" height="([\d.]+)"', corpo):
            self.assertLessEqual(float(y) + float(h), y0 + alto + 0.1)

    def test_il_taglio_del_camminamento_arriva_al_merlo(self):
        svg = self._svg(["@vuoto B6-D6"])
        self.assertIn('<rect class="raccordo-vuoto"', svg)

    def test_il_segno_di_continuazione_dice_dove_va(self):
        svg = self._svg(["@continua A8-D8 ; S ; continua 6 m"])
        self.assertIn('class="continua"', svg)
        self.assertIn(">continua 6 m</text>", svg)


class AsseDellaTorrettaTest(unittest.TestCase):
    """R-346, commento del DM: porta bassa, ponticello, chiocciola e porta alta su un asse solo."""

    def _assi(self, riga, lato, celle):
        nome = "ovest" if lato == "ovest" else "est"
        svg = R.render_svg(_griglia([riga] * 8, [
            f"@zone {celle[0]} ; Camminamento {nome}, merlatura a {nome}", f"@torretta {celle[1]} ; ferrata S ; porta N",
            f"@vuoto {celle[2]}", f"@ponticello {celle[3]}"]), "t.md")
        def mezzo(motivo):
            x, w = map(float, re.search(motivo, svg, re.S).groups())
            return x + w / 2
        porta = lambda tipo: mezzo(rf'data-tipo="{tipo}"><rect x="([\d.]+)" y="[\d.]+" width="([\d.]+)"')
        chiocciola = float(re.search(r'class="chiocciola-torretta"><circle cx="([\d.]+)"', svg).group(1))
        return {"porta bassa": porta("ferrata"), "porta alta": porta("porta"), "chiocciola": chiocciola,
                "ponticello": mezzo(r'class="ponticello"><rect x="([\d.]+)" y="[\d.]+" width="([\d.]+)"')}

    def test_ovest_ed_est_hanno_tutto_al_centro_della_casella_di_mezzo(self):
        for riga, lato, celle, colonna in (
                ("🧱🏰🏰🏰⬜⬜", "ovest", ("A1-D8", "B3-D5", "B6-D6", "C6"), 2),
                ("⬜⬜🏰🏰🏰🧱", "est", ("C1-F8", "C3-E5", "C6-E6", "D6"), 3)):
            asse = R.MARGIN + (colonna + 0.5) * R.CELL
            for cosa, x in self._assi(riga, lato, celle).items():
                self.assertAlmostEqual(x, asse, delta=0.05, msg=f"{lato}: {cosa}")


class PercorsoSulleScaleTest(unittest.TestCase):
    def test_la_ritirata_non_corre_sopra_la_scala_l_assalto_si(self):
        righe = ["⬜⬜⬜⬜⬜", "🪜🪜🪜🪜🪜"]
        for nome, maschera in (("Ritirata", "m_ritirata"), ("Assalto", "m_pedine")):
            svg = R.render_svg(_griglia(righe, [f"@path {nome} ; A2 E2 ; #2c8c3c"]), "s.md")
            self.assertIn(f'class="percorso" mask="url(#{maschera})"', svg)


class GruppoInteroTest(unittest.TestCase):
    def test_il_numero_conta_anche_la_fila_rada(self):
        righe = ["🔵🔵🔵🔵⬜", "🔵🔵🔵🔵⬜", "⬜🔵⬜🔵⬜"]
        self.assertEqual([g["n"] for g in R._gruppi(_griglia(righe, [])["rows"], R.parse_annotations([]))], [10])

    def test_la_pedina_con_un_suo_richiamo_resta_fuori(self):
        righe = ["🔵🔵🔵🔵⬜", "🔵🔵🔵🔵⬜", "⬜🔵⬜⬜⬜"]
        griglia = _griglia(righe, ["@mark 1 ; B3 ; Nala"])
        g = R._gruppi(griglia["rows"], R.parse_annotations(griglia["annotations"]))
        self.assertEqual([x["n"] for x in g], [8])


class QuoteConvenzioneTest(unittest.TestCase):
    """Chiara col segno = quota assoluta; nera senza segno = altezza dal piano."""

    def _chip(self, svg, quota):
        m = re.search(r'<g class="quota[^>]*><rect [^>]*?fill="(#[0-9a-f]+)"[^>]*/><text [^>]*>'
                      + re.escape(quota) + "<", svg)
        self.assertIsNotNone(m, quota)
        return m.group(1)

    def _cammino(self, quota):
        return R.render_svg(_griglia(["⬜⬜⬜⬜⬜⬜", "🏰🏰🏰🏰🏰🏰", "🏰🏰🏰🏰🏰🏰"],
                                     [f"@zone A2-F3 ; Camminamento, a {quota}, merlatura a sud"]), "q.md")

    def test_col_segno_la_targhetta_e_chiara(self):
        self.assertEqual(self._chip(self._cammino("+95 m"), "+95 m"), "#f6eed6")

    def test_senza_segno_la_targhetta_e_nera(self):
        self.assertEqual(self._chip(self._cammino("10,5 m"), "10,5 m"), "#1a140a")

    def test_la_legenda_dice_la_convenzione(self):
        self.assertIn("targhetta nera senza segno", self._cammino("10,5 m"))

    def test_senza_quote_nessuna_riga(self):
        self.assertNotIn("targhetta nera", R.render_svg(_griglia(["⬜⬜"], []), "n.md"))


class BersaglioNellaTorreTest(unittest.TestCase):
    def test_sul_muro_perimetrale_si_disegna_verso_l_interno(self):
        area = {(c, r) for c in range(4) for r in range(4)}
        self.assertEqual(R._rientro(1, 3, [(area, "")]), (0, -R._RIENTRO))
        self.assertEqual(R._rientro(0, 0, [(area, "")]), (R._RIENTRO, R._RIENTRO))
        self.assertEqual(R._rientro(1, 1, [(area, "")]), (0, 0))
        self.assertEqual(R._rientro(9, 9, [(area, "")]), (0, 0))


class QuotaDellaTorreTest(unittest.TestCase):
    def test_non_sta_nella_fila_del_muro(self):
        area = {(c, r) for c in range(6) for r in range(6)}
        pezzo = R._quota_torre(area, "20 m", 0, 0, set())
        y = float(re.search(r'<rect x="[^"]*" y="([\d.]+)"', pezzo).group(1))
        self.assertGreaterEqual(y, R.CELL)


class DentroLaTorreTest(unittest.TestCase):
    """Sul piano di una torre le cose stanno dentro il muro, non sui merli."""
    AREA = {(c, r) for c in range(10) for r in range(8)}

    def test_le_pedine_del_bordo_stanno_dentro_il_muro(self):
        for c, r in ((0, 0), (9, 7)):
            dx, dy = R._dentro(c, r, [(self.AREA, "")])
            for v, n, d in ((c, 10, dx), (r, 8, dy)):
                centro = (v + 0.5) * R.CELL + d
                self.assertGreater(centro - R.CELL * 0.37, R._SPESSORE)
                self.assertLess(centro + R.CELL * 0.37, n * R.CELL - R._SPESSORE)

    def test_fuori_dalle_torri_niente_cambia(self):
        self.assertEqual(R._dentro(20, 20, [(self.AREA, "")]), (0, 0))

    def test_il_riquadro_segue_le_pedine_e_si_ritira_dalle_scalette(self):
        g = {"celle": {(c, r) for c in range(10) for r in range(1, 3)}, "rett": (0, 1, 10, 2)}
        sinistra, sopra, destra, sotto = R._margini_gruppo(g, [(self.AREA, "")], {(3, 0)})
        self.assertGreater(min(sinistra, destra), R._SPESSORE)
        self.assertGreaterEqual(sopra, R._RITIRO)


class PortaDavantiTest(unittest.TestCase):
    def test_sul_passaggio_i_merli_stanno_sui_due_lati_sopra_il_portone(self):
        righe = ["🏰🏰🏰🏰🏰🏰", "🏰🏰🏰🏰🏰🏰", "🧱🧱🚪🚪🧱🧱", "🟦🟦🟦🟦🟦🟦"]
        svg = R.render_svg(_griglia(righe, ["@zone A1-F2 ; Camminamento, merlatura a sud"]), "c.md")
        fuori = svg.count('class="merlo" x=') + len(re.findall(r'class="merlo" fill', svg))
        self.assertNotIn('data-sopra="1"', svg)
        # quattro quadretti di muro, uno per quadretto; due di passaggio, due per quadretto
        self.assertEqual(len(re.findall(r'class="merlo" fill="#f1e8cc"', svg)), 8, fuori)
        self.assertEqual(svg.count('class="merlo-interno"'), 8)
        ultimo_battente = svg.rindex('class="battente"')
        self.assertGreater(svg.rindex('class="merlo" fill'), ultimo_battente)      # il parapetto sta sopra

class NomeDelCancelloTest(unittest.TestCase):
    def test_il_nome_del_cancello_sta_fuori_dal_corpo_e_richiama_la_soglia(self):
        righe = ["🟫🟫🟫🟫🟫🟫🟫🟫"] * 3 + ["🏰🏰🏰🏰🏰🏰🏰🏰", "🧱🧱🧱🚪🚪🧱🧱🧱"] + ["🟦🟦🟦🟦🟦🟦🟦🟦"] * 3
        registro = {}
        svg = R.render_svg(_griglia(righe, ["@zone A4-H5 ; Camminamento, merlatura a sud",
                                            "@zone D5-E5 ; Cancello principale: luce 6 m"]), "c.md",
                           registro=registro)
        P = R.posa.__globals__
        (i,) = [i for i, e in enumerate(registro["etichette"]) if e.testo.startswith("Cancello")]
        posa = registro["pose"][i]
        varco = svg.split('<g class="varco">')[1].split("</g></g>")[0]
        punti = [tuple(map(float, q.split(","))) for pts in re.findall(r'<polygon points="([^"]*)"', varco)
                 for q in pts.split()]
        corpo = P["Box"](min(x for x, _ in punti), min(y for _, y in punti),
                         max(x for x, _ in punti), max(y for _, y in punti))
        self.assertEqual(P["area"](posa.box, corpo), 0, (posa.box, corpo))
        self.assertIsNotNone(posa.richiamo)
        faccia = float(re.search(r'class="portone"[^>]*data-faccia="([\d.]+)"', svg).group(1))
        (luce,) = R._box_ante(svg)     # la linea finisce nel portone, fra gli stipiti, non sul muro accanto
        px, py = posa.richiamo[0]
        self.assertTrue(luce.x0 + 5 <= px <= luce.x1 - 5, (px, luce))
        self.assertTrue(luce.y1 - 2 <= py <= faccia, (py, luce, faccia))
        for ante in R._box_ante(svg):
            self.assertFalse(P["taglia"](*posa.richiamo, ante))
        (ax, ay), (bx, by) = posa.richiamo
        self.assertLessEqual(((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5, 60)


class RichiamoSullaPedinaTest(unittest.TestCase):
    def test_la_linea_tocca_il_tondo_della_pedina(self):
        P = R.posa.__globals__
        Box, Etichetta = P["Box"], P["Etichetta"]
        e = Etichetta("richiamo", "3", Box(100, 100, 128, 128), [(15, 15)], (60, 160), dati={"raggio": 10})
        lontani = [c[3] for c in P["candidati"](e, Box(0, 0, 300, 300)) if c[3]]
        self.assertTrue(lontani)
        for (ax, ay), _ in lontani:
            self.assertAlmostEqual(((ax - 114) ** 2 + (ay - 114) ** 2) ** 0.5, 10, places=3)


class CamminamentoSenzaGradiniTest(unittest.TestCase):
    def test_il_nome_del_camminamento_non_punta_ai_gradini(self):
        righe = ["🏰🏰🏰🏰🪜🪜"] * 2 + ["🧱🧱🧱🧱🧱🧱"]
        registro = {}
        R.render_svg(_griglia(righe, ["@zone A1-F3 ; Camminamento della cinta sud, merlatura a sud",
                                      "@zone E1-F2 ; Gradini dal camminamento (+92) al bastione"]), "c.md",
                     registro=registro)
        (nome,) = [e for e in registro["etichette"] if e.testo.startswith("Camminamento")]
        self.assertLessEqual(nome.ancora.x1, 46 + 4 * 28 - 14)     # non sul filo del gradino


class MappaCompattaTest(unittest.TestCase):
    def test_due_porte_lontane_fanno_due_portoni(self):
        righe = ["🟫🟫🟫🟫🟫🟫🟫🟫"] * 2 + ["🔳🔳🚪🚪🔳🔳🚪🔳"] + ["🟦🟦🟦🟦🟦🟦🟦🟦"]
        svg = R.render_svg(_griglia(righe, ["@zone A3-H3 ; Camminamento sud, merlatura a sud"]), "c.md")
        self.assertEqual(svg.count('<g class="portone"'), 2)
        primo, secondo = R._box_ante(svg)
        self.assertLessEqual(max(primo.x1 - primo.x0, secondo.x1 - secondo.x0), 2 * 28)

    def test_una_porta_di_un_quadretto_non_e_due_pali(self):
        righe = ["🟫🟫🟫🟫"] * 2 + ["🔳🚪🔳🔳"] + ["🟦🟦🟦🟦"]
        svg = R.render_svg(_griglia(righe, ["@zone A3-D3 ; Camminamento sud, merlatura a sud"]), "c.md")
        (ante,) = R._box_ante(svg)
        self.assertGreaterEqual(ante.x1 - ante.x0, 16)
        xs = [float(q.split(",")[0]) for pts in re.findall(r'<polygon points="([^"]*)" class="stipite"', svg)
              for q in pts.split()]
        self.assertGreaterEqual(min(xs), 46 + 28 - 2)
        self.assertLessEqual(max(xs), 46 + 2 * 28 + 2)

    def test_un_numero_puo_stare_sul_cielo(self):
        ostacoli = R._ostacoli_pedine_e_simboli(
            {1: ["☁️"] * 3}, [1], {"zones": [], "marks": [], "paths": []}, {}, {}, {}, set(), 0, 0)
        self.assertEqual(ostacoli, [])

    def test_la_torre_in_un_angolo_sta_nel_riquadro(self):
        righe = ["🟫🟫🟫🟫"] * 3 + ["🟫🟫🟫🗼"]
        ((cx, cy, r),) = _tonde(R.render_svg(_griglia(righe), "t.md"))
        self.assertLessEqual(cx + r, 46 + 4 * 28)
        self.assertLessEqual(cy + r, 80 + 4 * 28)

    def test_la_rosa_sta_fuori_dalla_griglia_anche_col_capo_nell_angolo(self):
        righe = ["🟫🟫🟫🟫🟫🟫🟫🔴"] + ["🟫🟫🟫🟫🟫🟫🟫🟫"] * 5
        svg = R.render_svg(_griglia(righe, ["@mark 1 ; H1 ; Il drago ; SK ; capo", "@taglia H1 ; Enorme"]), "b.md")
        self.assertLess(_fondo_rosa(svg), 80)


def _fondo_rosa(svg):
    m = re.search(r'class="rosa-venti" data-centro="\S+ ([^"]+)" data-raggio="([^"]+)" data-corpo="([^"]+)"', svg)
    cy, r, c = map(float, m.groups())
    return cy + r + 1.2 * c


class TorreInPiantaTest(unittest.TestCase):
    def test_il_simbolo_isolato_ha_muro_merli_e_scala_a_chiocciola(self):
        torre = R.PROPS["pr_tower"]
        self.assertGreaterEqual(torre.count('class="merlo"'), 8)
        self.assertIn('class="anello"', torre)
        self.assertIn('class="chiocciola-mini"', torre)

    def test_la_rosa_sta_tutta_nella_cornice(self):
        svg = R.render_svg(_griglia(["🟫🟫🟫🟫"] * 4), "b.md")
        y0 = float(re.search(r'viewBox="\S+ (\S+)', svg)[1])
        cy = float(re.search(r'class="rosa-venti" data-centro="\S+ ([^"]+)"', svg)[1])
        c = float(re.search(r'data-corpo="([^"]+)"', svg)[1])
        self.assertGreater(cy - 1.8 * c - c, y0 + 9)     # la «N» sta dentro il filetto
        self.assertLess(_fondo_rosa(svg), 80)            # e tutta sopra la griglia

    def test_la_porta_a_terra_nel_muro_della_torre(self):
        righe = ["🟫🟫🟫🟫🟫"] + ["🟫🔳🔳🔳🔳", "🟫🚪🔳🔳🔳", "🟫🔳🔳🔳🔳", "🟫🔳🔳🔳🔳"]
        svg = R.render_svg(_griglia(righe, ["@zone B2-E5 ; Torre est: in pianta"]), "t.md")
        corpo = svg.split('<g class="torre"')[1].split("</g><!--/torre-->")[0]
        self.assertEqual(corpo.count('class="porta-a-terra"'), 1)
        self.assertNotIn('href="#pr_door', svg.split('<g class="torre"')[1][:len(corpo)])

    def test_la_chiocciola_di_quattro_caselle_e_grande(self):
        righe = ["🔳🔳🔳🔳", "🔳🪜🪜🔳", "🔳🪜🪜🔳", "🔳🔳🔳🔳"]
        svg = R.render_svg(_griglia(righe, ["@zone A1-D4 ; Torre est: in pianta",
                                            "@zone B2-C3 ; Scala a chiocciola"]), "t.md")
        (r,) = re.findall(r'<g class="chiocciola"><circle cx="[\d.]+" cy="[\d.]+" r="([\d.]+)"', svg)
        self.assertGreater(float(r), 24)


class PozzoDalRichiamoTest(unittest.TestCase):
    def test_un_richiamo_che_dice_pozzo_disegna_il_pozzo(self):
        svg = R.render_svg(_griglia(["🟫🟫🟫", "🟫🟦🟫", "🟫🟫🟫"],
                                    ["@mark 8 ; B2 ; Il pozzo sulla cisterna"]), "p.md")
        self.assertIn('<g class="pozzo">', svg)


class SigleInsiemeTest(unittest.TestCase):
    def test_nelle_indicazioni_gli_alleati_con_sigla_stanno_di_seguito(self):
        svg = R.render_svg(_griglia(["🔵🟫🔵"], ["@mark 2 ; A1 ; Primo ; PR", "@mark 7 ; B1 ; Un luogo",
                                                  "@mark 11 ; C1 ; Secondo ; SE"]), "s.md")
        testo = svg.split("INDICAZIONI")[1]
        self.assertLess(testo.index("Secondo"), testo.index("Un luogo"))


class ParapettoEApprodoTest(unittest.TestCase):
    SCALA = ["🟫🟫🟫🟫🟫🟫", "🟫🪜🪜🪜🪜🟫", "🔳🔳🔳🔳🔳🔳"]
    NOTE = ["@zone A3-F3 ; Camminamento, merlatura a sud", "@zone B2-E2 ; Salita: rampa lungo il muro",
            "@sale B2-E2 ; E"]

    def test_i_merli_sono_spessi_anche_sul_lato_interno(self):
        svg = R.render_svg(_griglia(self.SCALA, self.NOTE), "p.md")
        (h,) = {float(v) for v in re.findall(r'height="([\d.]+)" class="merlo" fill="#f1e8cc" stroke="#1a140a" '
                                             r'stroke-width="2.4"', svg)}
        self.assertGreaterEqual(h, 15)
        dentro = {float(v) for v in re.findall(r'height="([\d.]+)" class="merlo-interno"', svg)}
        self.assertEqual(dentro, {h})          # il lato interno è merlato come quello esterno

    def test_la_scala_finisce_in_un_pianerottolo_aperto_sul_piano(self):
        svg = R.render_svg(_griglia(self.SCALA, self.NOTE), "p.md")
        (attr,) = re.findall(r'<g class="approdo"([^>]*)>', svg)
        self.assertIn('data-cella="E2"', attr)
        self.assertIn('data-aperti="S"', attr)
        corpo = svg.split('<g class="approdo"')[1].split("</g><!--/approdo-->")[0]
        self.assertIn('class="soglia"', corpo)
        self.assertIn('class="freccia-approdo"', corpo)       # la linea gira dentro il camminamento

    def test_dal_lato_dei_merli_non_si_apre_niente(self):
        righe = ["🔳🔳🔳🔳🔳🔳", "🟫🪜🪜🪜🪜🟫"]
        svg = R.render_svg(_griglia(righe, ["@zone A1-F1 ; Camminamento, merlatura a sud",
                                            "@sale B2-E2 ; E"]), "p.md")
        self.assertNotIn('class="approdo"', svg)

    def test_nella_rampa_piegata_il_pianerottolo_e_largo_come_il_braccio(self):
        righe = ["🟫🪜🪜🪜🪜🔳", "🟫🪜🪜🪜🪜🔳", "🟫🪜🪜🪜🪜🔳", "🔳🔳🔳🔳🔳🔳"]
        note = ["@zone A4-F4 ; Camminamento, merlatura a sud", "@zone F1-F4 ; Torre est: in pianta",
                "@zone B1-E3 ; Rampa piegata: da +80 a +92 m"]
        svg = R.render_svg(_griglia(righe, note), "p.md")
        corpo = svg.split('<g class="approdo"')[1].split("</g><!--/approdo-->")[0]
        larghi = [float(w) for w in re.findall(r'<rect class="pianerottolo-scala"[^>]* width="([\d.]+)"', corpo)]
        self.assertEqual(larghi, [42.0])

    def test_la_scala_chiusa_non_ha_pianerottolo_fuori(self):
        note = self.NOTE[:1] + ["@zone B2-E2 ; Scala chiusa nella roccia", "@sale B2-E2 ; E"]
        self.assertNotIn('class="approdo"', R.render_svg(_griglia(self.SCALA, note), "p.md"))


class TestataEGhiaioneTest(unittest.TestCase):
    def test_in_cima_alla_scala_c_e_il_muretto_dove_non_si_passa(self):
        righe = ["🔳🟫", "🔳🪜", "🔳🪜", "🔳🪜"]
        svg = R.render_svg(_griglia(righe, ["@zone A1-A4 ; Camminamento, merlatura a ovest",
                                            "@sale B2-B4 ; N"]), "p.md")
        corpo = svg.split('<g class="approdo"')[1].split("</g><!--/approdo-->")[0]
        lati = sorted(re.findall(r'class="muretto-testata" data-lato="(\w)"', corpo))
        self.assertEqual(lati, ["E", "N"])          # aperto solo a ovest, sul camminamento

    def test_il_ghiaione_fuori_dalla_cinta_ha_nome_e_voce(self):
        righe = ["🪨🪨🧱🟫🟫", "🪨🪨🔳🟫🟫", "🪨🪨🔳🟫🟫", "🪨🪨🔳🟫🟫", "🪨🪨🔳🟫🟫", "🪨🪨🔳🟫🟫"]
        svg = R.render_svg(_griglia(righe, ["@zone C1-C6 ; Camminamento, merlatura a ovest"]), "g.md")
        self.assertEqual(svg.count(">Ghiaione, non si sale</text>"), 1)
        self.assertIn("fuori dalla cinta non si sale", svg)

    def test_senza_cinta_il_pendio_non_dice_che_non_si_sale(self):
        svg = R.render_svg(_griglia(["🪨🪨🪨🟫"] * 4), "c.md")
        self.assertIn('class="pendio"', svg)
        self.assertNotIn("non si sale", svg)


def _tonde(svg):
    return [(float(x), float(y), float(r)) for x, y, r in
            re.findall(r'<g class="torre-tonda" data-cx="([\d.]+)" data-cy="([\d.]+)" data-r="([\d.]+)"', svg)]


class TorreTondaTest(unittest.TestCase):
    def test_campana_e_portone_ai_due_lati_restano_liberi(self):
        righe = ["🟫🟫🟫🟫🟫🟫"] * 3 + ["🔒🏰🗼🔔🏰🏰", "🟫🟫🟫🟫🟫🟫"]
        ((cx, cy, r),) = _tonde(R.render_svg(_griglia(righe), "t.md"))
        for c in (0, 3):        # portone in A4, campana in D4: il cerchio al più li sfiora
            x0, y0 = 46 + c * 28, 80 + 3 * 28
            dx, dy = max(x0 - cx, 0, cx - x0 - 28), max(y0 - cy, 0, cy - y0 - 28)
            self.assertGreaterEqual((dx * dx + dy * dy) ** 0.5, 1.4 * 28, c)

    def test_le_nuvole_sotto_la_torre_non_le_si_disegnano_sopra(self):
        svg = R.render_svg(_griglia(["☁️☁️☁️"] * 2 + ["🟫🗼🟫"] + ["🟫🟫🟫"]), "t.md")
        senza = R.render_svg(_griglia(["☁️☁️☁️"] * 2 + ["🟫🟫🟫"] + ["🟫🟫🟫"]), "t.md")
        self.assertLess(svg.count("nt_2601"), senza.count("nt_2601"))

    def test_la_torre_di_una_casella_e_tonda_larga_tre_e_non_copre_la_campana(self):
        righe = ["🟫🟫🟫🟫🟫"] * 2 + ["🟫🟫🗼🔔🟫"] + ["🟫🟫🟫🟫🟫"] * 2
        ((cx, cy, r),) = _tonde(R.render_svg(_griglia(righe), "t.md"))
        self.assertEqual(r, 42)
        self.assertLessEqual(cx + r, 46 + 3 * 28)       # la campana è in D3
        self.assertLessEqual(cy - r, 80 + 1 * 28)       # sporge verso l'esterno, a nord

    def test_la_torre_non_copre_la_scala_accanto(self):
        righe = ["🟫🟫🟫🟫🟫"] * 2 + ["🪜🪜🗼🟫🟫"] + ["🟫🟫🟫🟫🟫"] * 2
        ((cx, cy, r),) = _tonde(R.render_svg(_griglia(righe), "t.md"))
        x1, y0 = 46 + 2 * 28, 80 + 2 * 28        # la scala finisce in B3
        dx, dy = max(cx - x1, 0), max(y0 - cy, 0, cy - y0 - 28)
        self.assertGreaterEqual((dx * dx + dy * dy) ** 0.5, 1.4 * 28)

    def test_la_zona_che_dice_tonda_si_disegna_tonda(self):
        righe = ["🔳🔳🔳🔳"] * 4
        svg = R.render_svg(_griglia(righe, ["@zone A1-D4 ; Torre est: tonda, 6 × 6 m"]), "t.md")
        self.assertEqual(_tonde(svg), [(46 + 56, 80 + 56, 56)])
        self.assertNotIn('<g class="torre" ', svg)


class VolanteTest(unittest.TestCase):
    def test_le_caselle_di_chi_vola_non_fanno_schiera(self):
        svg = R.render_svg(_griglia(["🔴🔴🔴🔴", "🔴🔴🔴🔴"], [
            "@mark 1 ; A1 ; Prima ; V1", "@taglia A1 ; Grande", "@volo A1",
            "@mark 2 ; C1 ; Seconda ; V2", "@taglia C1 ; Grande", "@volo C1"]), "v.md")
        self.assertNotIn('class="gruppo"', svg)

    NOTE = ["@mark 1 ; A1 ; Il drago ; SK ; capo", "@taglia A1 ; Enorme", "@volo A1 ; ~45 m",
            "@mark 2 ; E1 ; La prima viverna ; V1", "@taglia E1 ; Grande", "@volo E1"]
    RIGHE = ["🔴🔴🔴🟫🔴🔴", "🔴🔴🔴🟫🔴🔴", "🔴🔴🔴🟫🟫🟫"]

    def test_chi_vola_ha_le_ali_lo_spazio_e_la_scritta(self):
        svg = R.render_svg(_griglia(self.RIGHE, self.NOTE), "v.md")
        self.assertEqual(svg.count('<g class="volante"'), 2)
        self.assertEqual(svg.count('class="ala"'), 6)     # due per creatura, due in legenda
        self.assertIn(">in volo · ~45 m</text>", svg)
        self.assertIn(">in volo</text>", svg)
        self.assertIn(">V1</text>", svg)
        self.assertIn("Nemico in volo", svg)


class ScritteAlLoroPostoTest(unittest.TestCase):
    def test_il_richiamo_obbligato_non_taglia_la_pedina_sulla_soglia(self):
        P = R.posa.__globals__
        Box, Etichetta, Ostacolo = P["Box"], P["Etichetta"], P["Ostacolo"]
        soglia = Box(100, 100, 196, 123)
        pedina = Ostacolo("segnalino", Box(131, 110, 165, 144))
        e = Etichetta("zona", "Cancello", soglia, [(60, 14)], (118, 170),
                      dati={"richiamo": True, "richiamo_obbligato": True})
        (posa,) = R.posa([e], [pedina], [], Box(0, 0, 300, 300))
        self.assertIsNotNone(posa.richiamo)
        self.assertFalse(P["taglia"](*posa.richiamo, pedina.box))

    def test_il_richiamo_obbligato_c_e_ed_e_corto(self):
        P = R.posa.__globals__
        Box, Etichetta, Ostacolo = P["Box"], P["Etichetta"], P["Ostacolo"]
        ante = Box(100, 100, 196, 133)
        pedina = Ostacolo("segnalino", Box(130, 60, 166, 90))
        e = Etichetta("zona", "Cancello", ante, [(60, 24)], (118, 74), dati={"richiamo_obbligato": True})
        (posa,) = R.posa([e], [pedina, Ostacolo("simbolo", ante)], [], Box(0, 0, 300, 300))
        self.assertIsNotNone(posa.richiamo)
        (ax, ay), (bx, by) = posa.richiamo
        self.assertLessEqual(((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5, 40)
        self.assertFalse(P["taglia"](*posa.richiamo, pedina.box))

    def test_un_richiamo_non_attraversa_le_altre_pedine(self):
        P = R.posa.__globals__
        Box, Etichetta, Ostacolo = P["Box"], P["Etichetta"], P["Ostacolo"]
        mia = Box(28, 28, 56, 56)
        altre = [Ostacolo("segnalino", Box(x, y, x + 20, y + 20))
                 for x, y in ((4, 4), (32, 4), (60, 4), (4, 32), (60, 32))]
        e = Etichetta("richiamo", "3", mia, [(15, 15)], (32, -20))
        (posa,) = R.posa([e], altre + [Ostacolo("segnalino", mia)], [], Box(0, -60, 200, 200))
        for o in altre:
            if posa.richiamo:
                self.assertFalse(P["taglia"](*posa.richiamo, o.box), o)

    def test_una_scritta_non_entra_dove_e_vietato(self):
        P = R.posa.__globals__
        Box, Etichetta = P["Box"], P["Etichetta"]
        e = Etichetta("zona", "x", Box(0, 0, 40, 40), [(30, 10)], (45, 10), dati={"vieta": [Box(40, 0, 90, 40)]})
        (posa,) = R.posa([e], [], [], Box(-100, -100, 200, 200))
        self.assertEqual(P["area"](posa.box, Box(40, 0, 90, 40)), 0)


class RampaSulPavimentoTest(unittest.TestCase):
    def test_una_rampa_contro_il_muro_non_prende_il_muro_come_fondo(self):
        rows = {1: ["🏰", "🪜", "🟫"], 2: ["🏰", "🪜", "🟫"]}
        base = R._resolve_bases(rows, 3)
        R._fondo_rampe(base, [{"celle": {(1, 0), (1, 1)}}], [1, 2])
        self.assertEqual(base[1][1], base[1][2])
        self.assertEqual(base[2][1], base[2][2])


class PortoneLiberoTest(unittest.TestCase):
    def test_le_ante_sono_un_ostacolo_per_le_scritte(self):
        righe = ["🏰🏰🏰🏰🏰🏰", "🏰🏰🏰🏰🏰🏰", "🧱🧱🚪🚪🧱🧱", "🟦🟦🟦🟦🟦🟦"]
        registro = {}
        svg = R.render_svg(_griglia(righe, ["@zone A1-F2 ; Camminamento, merlatura a sud"]), "c.md",
                           registro=registro)
        ante = R._box_ante(svg)
        self.assertEqual(len(ante), 1)
        self.assertIn(ante[0], [o.box for o in registro["ostacoli"]])


class ScritteTest(unittest.TestCase):
    def test_il_riquadro_che_taglia_il_camminamento_non_si_disegna(self):
        righe = ["⬜⬜⬜⬜⬜", "🏰🏰🏰🏰🏰", "⬜⬜⬜⬜⬜"]
        svg = R.render_svg(_griglia(righe, ["@zone A2-E2 ; Camminamento, merlatura a sud",
                                            "@zone B1-D3 ; Nucleo"]), "n.md")
        self.assertNotIn('stroke-dasharray="5 4"', svg)
        self.assertIn(">Nucleo<", svg)

    def test_la_quota_di_cima_non_copre_la_freccia(self):
        righe = ["⬜⬜⬜⬜⬜⬜", "🪜🪜🪜⬜⬜⬜"]
        svg = R.render_svg(_griglia(righe, ["@zone A2-C2 ; Scala: da +80 a +100 m", "@sale A2-C2 ; E"]), "q.md")
        fine = float(re.search(r'<g class="scala"[^>]*><rect x="([\d.]+)"', svg).group(1)) + 3 * R.CELL
        x = float(re.search(r'data-quota="\+100 m"><rect x="([\d.]+)"', svg).group(1))
        self.assertGreaterEqual(x, fine - 2)

    def test_il_pozzo_del_nucleo_ha_il_suo_nome(self):
        righe = ["⬜⬜⬜", "⬜🟦⬜", "⬜⬜⬜"]
        svg = R.render_svg(_griglia(righe, ["@zone A1-A1 ; Nucleo: fucina, pozzo"]), "z.md")
        self.assertIn('class="pozzo"', svg)
        self.assertIn(">pozzo<", svg)

    def test_il_giorno_dice_che_cosa_succede(self):
        self.assertEqual(R._nome_breve("Giorno 2, all'alba: giganti sulla rampa (posizione suggerita: x)"),
                         "Giorno 2, all'alba: giganti sulla rampa")


class BalistaTest(unittest.TestCase):
    RIGHE = ["🟫🟫🟫", "🟫🎯🟫", "🟫🟫🟫", "🟫🔴🟫"]

    def test_il_bersaglio_nella_zona_che_dice_balista_e_una_balista(self):
        svg = R.render_svg(_griglia(self.RIGHE, ["@zone A1-C3 ; Torre Est: 2 baliste"]), "b.md")
        self.assertEqual(svg.count('<g class="balista"'), 2)     # in pianta e in legenda
        self.assertIn('data-verso="S"', svg)                    # punta verso il nemico
        self.assertNotIn(">balista</text>", svg)          # il disegno basta
        self.assertIn(">Balista: macchina", svg)
        self.assertNotIn("Obiettivo tattico", svg)

    def test_col_nemico_piu_a_sud_tira_a_sud_anche_se_sta_di_lato(self):
        righe = ["🎯🟫🟫🟫🟫🟫🟫🟫", "🟫🟫🟫🟫🟫🟫🟫🟫", "🟫🟫🟫🟫🟫🟫🟫🔴"]
        svg = R.render_svg(_griglia(righe, ["@zone A1-A1 ; Balista"]), "b.md")
        self.assertIn('class="balista" data-verso="S" transform="translate(60 94)', svg)

    def test_senza_la_parola_resta_un_obiettivo(self):
        svg = R.render_svg(_griglia(self.RIGHE), "b.md")
        self.assertNotIn('class="balista"', svg)
        self.assertIn("Obiettivo tattico", svg)


class MerliSuDueLatiTest(unittest.TestCase):
    NOTE = ["@zone A1-F4 ; Camminamento, merlatura a sud"]

    def test_il_lato_interno_ha_i_merli_spessi_come_fuori(self):
        svg = R.render_svg(_griglia(["🏰🏰🏰🏰🏰🏰"] * 4, self.NOTE), "p.md")
        fuori = re.findall(r'width="([\d.]+)" height="([\d.]+)" class="merlo" ', svg)
        dentro = re.findall(r'width="([\d.]+)" height="([\d.]+)" class="merlo-interno" ', svg)
        self.assertEqual(len(dentro), 6)
        self.assertEqual(set(dentro), set(fuori))

    def test_si_apre_dove_si_entra_nel_bastione(self):
        righe = ["⬜🔳🔳🔳🔳⬜"] * 4 + ["🏰🏰🏰🏰🏰🏰"] * 2
        svg = R.render_svg(_griglia(righe, ["@zone A5-F6 ; Camminamento, merlatura a sud",
                                            "@zone B1-E4 ; Bastione nord"]), "p.md")
        self.assertEqual(svg.count('class="merlo-interno"'), 2)


class ScalaChiusaTest(unittest.TestCase):
    def test_la_scala_chiusa_e_una_chiocciola(self):
        svg = R.render_svg(_griglia(["🔳🔳🔳", "🔳🪜🔳", "🔳🔳🔳"], ["@zone B2-B2 ; Scala chiusa nel bastione"]), "s.md")
        self.assertIn('<g class="chiocciola">', svg)


class TagliaVeraTest(unittest.TestCase):
    def test_il_capo_enorme_sul_ponte_resta_tre_per_tre(self):
        svg = R.render_svg(_griglia(["🟦🟣🟣🟣🟦", "🟦🟣🟣🟣🟦", "🟦🟣🟣🟣🟦", "🟦🌉🌉🌉🟦"],
                                    ["@taglia B1 ; Enorme", "@zone B1-D4 ; Ponte levatoio",
                                     "@mark 1 ; B1 ; Il drago ; FP ; capo", "@volo B1 ; 15 m"]), "f.md")
        self.assertIn('<g class="volante" data-lato="3">', svg)
        self.assertIn(">in volo · 15 m</text>", svg)
        rett = re.search(r'<g class="volante" data-lato="3"><rect x="[\d.]+" y="[\d.]+" width="([\d.]+)"', svg)
        self.assertEqual(float(rett.group(1)), 3 * 28 - 3)

    def test_il_nemico_grande_che_non_e_capo_occupa_due_per_due(self):
        svg = R.render_svg(_griglia(["🔴🔴🟫", "🔴🔴🟫"], ["@taglia A1 ; Grande",
                                                           "@mark 1 ; A1 ; Troll ; T1"]), "t.md")
        self.assertIn('<g class="capo" data-lato="2">', svg)
        self.assertNotIn('class="gruppo"', svg)


class SoloIlSimboloTest(unittest.TestCase):
    def test_balista_e_chiocciola_non_hanno_la_scritta_in_mappa(self):
        righe = ["🔳🔳🔳🔳🔳🔳", "🔳🎯🔳🔳🪜🔳", "🔳🔳🔳🔳🔳🔳"]
        svg = R.render_svg(_griglia(righe, ["@zone B2-B2 ; Balista",
                                            "@zone E2-E2 ; Scala chiusa nel bastione: 5 round"]), "s.md")
        in_mappa = svg.split(">INDICAZIONI</text>")[0]
        self.assertNotRegex(in_mappa, r">[Bb]alista</text>")
        self.assertNotRegex(in_mappa, r">Scala[^<]*</text>")
        self.assertIn("Scala chiusa nel", svg.split(">INDICAZIONI</text>")[1])      # resta nelle indicazioni


class CantatriceTest(unittest.TestCase):
    def test_le_cantatrici_hanno_la_nota_e_nessuna_scritta_di_schiera(self):
        svg = R.render_svg(_griglia(["🔵🔵🔵🔵🔵🟫"], ["@mark 4 ; A1 ; Cantitrici della Pietra (Clr/Brd 11)"]), "c.md")
        self.assertEqual(svg.count('<g class="cantatrice"'), 6)       # cinque in pianta, una in legenda
        self.assertNotIn('class="gruppo"', svg)
        self.assertNotIn("×5", svg)
        self.assertIn(">Cantatrice (bardo)</text>", svg)


class CreaturaGrandeTest(unittest.TestCase):
    """Chi dichiara una taglia occupa nell'SVG le caselle di quella taglia."""

    CASI = (("Grande", 2, "🔴", " ; GT ; capo", False), ("Enorme", 3, "🔴", " ; FP ; capo", False),
            ("Grande", 2, "🔴", " ; T1", False), ("Grande", 2, "🔴", "", False),
            ("Enorme", 3, "🔴", " ; FP ; capo", True), ("Grande", 2, "🔵", " ; OR", False))

    def test_occupa_le_caselle_giuste(self):
        for taglia, lato, emoji, sigla, volo in self.CASI:
            with self.subTest(taglia=taglia, emoji=emoji, sigla=sigla, volo=volo):
                righe = ["🟫" * 6] + ["🟫" + emoji * lato + "🟫" * (5 - lato)] * lato
                note = [f"@taglia B2 ; {taglia}"] + ([f"@mark 1 ; B2 ; La creatura{sigla}"] if sigla else []) \
                    + (["@volo B2"] if volo else [])
                svg = R.render_svg(_griglia(righe, note), "c.md")
                (lati,) = re.findall(r'<g class="(?:capo|volante|alleato-grande)" data-lato="\d"><rect '
                                     r'x="([\d.]+)" y="([\d.]+)" width="([\d.]+)"', svg)
                x, y, w = map(float, lati)
                self.assertEqual((x, y, w), (46 + 28 + 1.5, 80 + 28 + 1.5, lato * 28 - 3))
                self.assertNotIn('class="gruppo"', svg)


class SenzaMerlaturaNelleIndicazioniTest(unittest.TestCase):
    def test_il_lato_della_merlatura_non_si_stampa(self):
        svg = R.render_svg(_griglia(["🏰" * 30] * 3, ["@zone A1-AD3 ; Camminamento nord a 10,5 m, merlatura a nord"]),
                           "p.md")
        self.assertNotIn("merlatura a", svg)
        self.assertIn("Camminamento nord a 10,5 m", svg)


class TorreTondaPorteTest(unittest.TestCase):
    """La torre senza accesso è il solo anello; dove un camminamento la tocca ha
    la porta, e con la porta la chiocciola."""

    def test_senza_accesso_e_un_anello_vuoto_con_i_camminamenti_due_porte(self):
        righe = ["🟫" * 7] * 2 + ["🟫🟫🟫🗼🟫🟫🟫"] + ["🟫" * 7] * 2
        chiusa = R.render_svg(_griglia(righe, ["@zone D3-D3 ; torre nord, con le campane"]), "t.md")
        tonda = chiusa.split('class="torre-tonda"')[1].split("</g>")[0]
        self.assertNotIn('class="gradini"', tonda)
        self.assertNotIn("porta-a-terra", chiusa)
        mura = ["🟫" * 9] + ["🔳🔳🔳🔳🗼🔳🔳🔳🔳", "🔳" * 9] + ["🟫" * 9] * 2
        svg = R.render_svg(_griglia(mura, ["@zone A2-I3 ; Camminamento nord a 10,5 m, merlatura a nord"]), "t.md")
        self.assertEqual(svg.count('<g class="porta-a-terra" transform="rotate('), 2)
        self.assertIn('class="gradini"', svg.split('class="torre-tonda"')[1])


class PortaDiFerroTest(unittest.TestCase):
    """La porta di ferro nel parapetto del bastione guarda il camminamento."""

    def test_sta_sul_lato_del_camminamento_ha_la_sua_voce_e_nessuna_scritta(self):
        righe = ["🔳🔳🔳🔳⬜⬜"] * 3 + ["🔳🔳🔳🚪⬜⬜"] + ["⬜🏰🏰🏰⬜⬜"] * 3
        note = ["@zone A1-D4 ; Bastione Nord B1, +120 m",
                "@zone B5-D7 ; Camminamento della cinta, merlatura a est",
                "@zone D4-D4 ; Porta di ferro sbarrata da dentro, dal camminamento alla scala chiusa"]
        for tema in ("pergamena", "pianta"):
            svg = R.render_svg(_griglia(righe, note), "p.md", tema=tema)
            self.assertIn('class="porta-ferrata" data-lato="S"', svg, tema)
            porta = svg.split('class="porta-ferrata"')[1].split("<!--/porta-->")[0]
            for classe in ("varco-parapetto", "anta", "arco-apertura"):     # si vede che ci si passa
                self.assertIn(f'class="{classe}"', porta, tema)
            self.assertIn("Porta di ferro sbarrata da dentro", svg)
            self.assertNotIn(">Porta di ferro</text>", svg)


class FasceDiTerrenoTest(unittest.TestCase):
    """Con le fasce di terreno ai margini, dentro la mappa c'è solo l'altezza
    sulla fascia."""

    def test_margini_con_la_quota_e_dentro_solo_altezze(self):
        righe = ["🔳🔳🔳🔳⬜⬜⬜⬜"] * 4 + ["⬜🔵⬜⬜⬜⬜⬜⬜"] * 4 + ["🏰" * 8] * 3
        note = ["@fascia 1-8 ; +100 m ; cortile interno",
                "@zone A1-D4 ; Bastione Nord B1, +120 m",
                "@zone A9-H11 ; Camminamento sud, a +92 m, merlatura a sud"]
        for tema in ("pergamena", "pianta"):
            svg = R.render_svg(_griglia(righe, note), "p.md", tema=tema)
            margini = re.findall(r'<g class="fascia-terreno" data-quota="([^"]*)"', svg)
            self.assertEqual(margini, ["+100 m", "+100 m"], tema)      # a sinistra e a destra
            targhe = re.findall(r'<g class="quota[^"]*"[^>]*>(?:(?!</g>).)*?>([^<>]*\d m)</text>', svg, re.S)
            if tema == "pergamena":
                self.assertEqual(targhe, ["20 m"])      # il camminamento è fuori fascia: senza targa
            self.assertNotIn(">+92 m</text>", svg)
            self.assertRegex(svg, r'^<svg [^>]*width="\d+" height="\d+"')


class VoloAltezzaTest(unittest.TestCase):
    def test_la_quota_di_chi_vola_ha_la_targhetta_nera(self):
        svg = R.render_svg(_griglia(["🔴🔴🔴"] * 3, ["@taglia A1 ; Enorme", "@volo A1 ; 15 m",
                                                    "@mark 1 ; A1 ; Drago ; FP ; capo"]), "v.md")
        self.assertRegex(svg, r'fill="#1a140a"[^>]*/><text[^>]*fill="#fdf6e0">in volo · 15 m</text>')


class RampaLontanaDaiGradiniTest(unittest.TestCase):
    def test_la_rampa_piegata_arriva_dal_lato_opposto_ai_gradini(self):
        righe = ["🟫🪜🪜🪜🪜🟫🟫🟫", "🟫🪜🪜🪜🪜🟫🟫🟫", "🏰🏰🏰🏰🏰🏰🏰🏰", "🏰🏰🏰🏰🏰🏰🏰🏰"]
        note = ["@zone A3-H4 ; Camminamento, merlatura a sud", "@zone B1-E2 ; Rampa piegata",
                "@zone G3-H4 ; Gradini dal camminamento al bastione: scala graduale, varco nei merli del bastione"]
        g = _griglia(righe, note)
        svg = R.render_svg(g, "p.md")
        (verso,) = re.findall(r'<g class="scala piegata"[^>]*data-piega="(\w)"', svg)
        self.assertEqual(verso, "O")

class Giro36Test(unittest.TestCase):
    def _svg(self, celle, note=(), legenda=None):
        g = _griglia(["".join(r) for r in celle], list(note))
        if legenda:
            g["local_legend"] = R._parse_local_legend(legenda)
        return R.render_svg(g, "t.md")

    def test_in_volo_sul_cielo_la_creatura_si_disegna(self):
        # la casella resta «zona aerea»: a dire che c'è una creatura è @volo
        svg = self._svg([["☁"] * 4] * 3, ["@mark 1 ; A1 ; Wyvern 1 ; V1", "@taglia A1 ; Grande", "@volo A1"])
        self.assertIn('class="volante" data-lato="2"', svg)
        self.assertIn(">V1</text>", svg)

    def test_la_stella_dell_altare_si_chiama_come_la_dice_la_mappa(self):
        svg = self._svg([["⭐", "⬜", "⬜", "⬜"]], legenda="⭐ l'Altare con il Cuore di Moradin")
        self.assertNotIn("Obiettivo primario", svg)
        self.assertIn("Altare con il Cuore di Moradin", svg)

    def test_senza_nome_di_mappa_resta_la_voce_generica(self):
        self.assertIn("Obiettivo primario", self._svg([["⭐", "⬜", "⬜", "⬜"]]))


class Giro37Test(unittest.TestCase):
    """R-346: il segno occupa le caselle da 1,5 m della sua taglia (Media 1, Grande 4, Enorme 9)."""

    def _svg(self, righe, note=(), scala=3.0):
        g = _griglia(righe, list(note))
        g["scale_m"] = scala
        return R.render_svg(g, "t.md")

    def _impronte(self, svg):
        return [float(w) for w in re.findall(r'<rect class="impronta" x="[\d.-]+" y="[\d.-]+" width="([\d.]+)"', svg)]

    def test_media_grande_enorme_a_3_metri(self):
        for ruolo, lato in (("orco", 1), ("gigante", 2), ("drago", 3)):
            note = [f"@ruolo A1-A1 ; {ruolo}"] + (["@mark 1 ; D4 ; Fauci"] if ruolo == "drago" else [])
            impronte = self._impronte(self._svg(["🔴⬜⬜⬜"] + ["⬜⬜⬜⬜"] * 3, note))
            self.assertEqual(impronte, [lato * R.CELL / 2], ruolo)

    def test_a_un_metro_e_mezzo_la_media_riempie_il_quadretto(self):
        self.assertEqual(self._impronte(self._svg(["🔴⬜"], ["@ruolo A1-A1 ; orco"], 1.5)), [R.CELL])

    def test_le_forze_si_contano_in_creature(self):
        svg = self._svg(["⬜⬜⬜⬜", "🔴🔴🔴🔴", "⬜⬜⬜⬜"], ["@ruolo A2-D2 ; orco", "@forze A2-D2 ; 10 orco"])
        self.assertEqual(self._impronte(svg), [R.CELL / 2] * 10)
        self.assertIn("×10<", svg)
        self.assertNotIn("×4<", svg)

    def test_il_nome_della_schiera_mista_si_dichiara(self):
        svg = self._svg(["🟣🟣🟣🟣"], ["@forze A1-D1 ; 2 gigante ; 3 - ; nome Giganti ed élite"])
        self.assertIn("Giganti ed élite ×5<", svg)

    def test_grandi_e_medie_insieme_non_si_sovrappongono(self):
        svg = self._svg(["🟣🟣🟣", "🟣🟣🟣"], ["@forze A1-C2 ; 2 gigante ; 8 -"])
        caselle = []
        for x, y, w in re.findall(r'<rect class="impronta" x="([\d.]+)" y="([\d.]+)" width="([\d.]+)"', svg):
            n = round(float(w) / (R.CELL / 2))
            caselle += [(round(float(x) / (R.CELL / 2)) + i, round(float(y) / (R.CELL / 2)) + j)
                        for i in range(n) for j in range(n)]
        self.assertEqual((len(caselle), len(set(caselle))), (16, 16))

    def test_a_3_metri_senza_forze_non_si_contano_le_caselle(self):
        svg = self._svg(["⬜⬜⬜⬜", "🔴🔴🔴🔴", "⬜⬜⬜⬜"], ["@ruolo A2-D2 ; orco"])
        self.assertNotIn("×4<", svg)

    def test_griglia_fine_e_scala_solo_a_3_metri(self):
        tre, uno = self._svg(["⬜⬜"]), self._svg(["⬜⬜"], scala=1.5)
        self.assertIn('class="griglia-fine"', tre)
        self.assertIn("1 quadretto = 3 m = 4 caselle da 1,5 m", tre)
        self.assertNotIn('class="griglia-fine"', uno)

    def test_catapulta_3_metri_e_balista_1_5(self):
        tre = self._svg(["🎯⬜"], ["@zone A1-A1 ; Catapulta"])
        self.assertIn(f'class="catapulta-ingombro" data-metri="3"', tre)
        uno = self._svg(["🎯⬜"], ["@zone A1-A1 ; Balista"], 1.5)
        self.assertIn(f'class="balista-ingombro" data-metri="1.5"', uno)

    def test_una_macchina_su_quattro_caselle_e_una_sola_a_6_metri(self):
        for nome, classe in (("Catapulta", "catapulta"), ("Ariete", "ariete")):
            segno = "🎯" if nome == "Catapulta" else "🪵"
            with self.subTest(nome=nome):
                svg = self._svg([segno * 2 + "⬜", segno * 2 + "⬜"], [f"@zone A1-B2 ; {nome}"])
                self.assertEqual(svg.count(f'class="{classe}-ingombro" data-metri="6"'), 1)
                self.assertNotIn(f'class="{classe}-ingombro" data-metri="3"', svg)


if __name__ == "__main__":
    unittest.main()

# --- R-346: la stampa standard (pianta) ha gli stessi simboli della pergamena ---

# le classi che dicono un simbolo o una struttura: se una c'è in un tema e
# manca nell'altro, i due disegni si sono disallineati
_SIMBOLI_COMUNI = ("balista", "cantatrice", "volante", "ala", "alleato-grande", "capo", "chiocciola",
                   "torre-tonda", "camminamento", "merlo", "merlo-interno", "bordo", "passaggio",
                   "pedina-nominata", "scala", "ruolo")


class ParitaTemiStampaTest(unittest.TestCase):
    RIGHE = ["⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜",
             "⬜⬜⬜⬜⬜⬜🗼⬜⬜⬜⬜⬜",
             "⬜⬜⬜⬜⬜⬜⬜⬜⬜🎯⬜⬜",
             "⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜",
             "🟣⬜⬜⬜🔵⬜⬜⬜🔵🔵⬜⬜",
             "⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜",
             "⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⚫🔴",
             "🔳🔳🔳🔳🔳🔳🪜⬜⬜⬜⬜⬜",
             "🔳🔳🔳🔳🔳🔳⬜⬜⬜⬜⬜⬜",
             "⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜"]
    NOTE = ["@zone A8-F9 ; Camminamento sud a +10,5 m, merlatura a sud",
            "@zone J3-J3 ; Balista",
            "@zone G8-G8 ; Scala a chiocciola chiusa",
            "@mark 1 ; A5 ; Fauci di Palude ; FP ; capo",
            "@taglia A5 ; grande",
            "@volo A5 ; 15 m",
            "@mark 2 ; E5 ; Gorthak ; GK",
            "@taglia E5 ; grande",
            "@mark 3 ; I5 ; Cantatrici",
            "@mark 4 ; K7 ; Il comandante ; CM ; capo"]

    def _svg(self, tema, stampa=False, parte="mappa"):
        return R.render_svg(_griglia(self.RIGHE, self.NOTE), "p.md", tema=tema, stampa=stampa, parte=parte)

    @staticmethod
    def _classi(svg):
        return {c for v in re.findall(r'class="([^"]+)"', svg) for c in v.split()} & set(_SIMBOLI_COMUNI)

    def test_ogni_simbolo_c_e_nei_due_temi_a_schermo_e_in_stampa(self):
        attesi = {"balista", "cantatrice", "volante", "ala", "alleato-grande", "capo", "chiocciola",
                  "torre-tonda", "camminamento", "merlo", "merlo-interno"}
        riferimento = self._classi(self._svg("pergamena"))
        self.assertLessEqual(attesi, riferimento)
        for tema in ("pergamena", "pianta"):
            for stampa in (False, True):
                with self.subTest(tema=tema, stampa=stampa):
                    self.assertEqual(self._classi(self._svg(tema, stampa)), riferimento)

    def test_le_voci_di_legenda_ci_sono_ovunque(self):
        for tema in ("pergamena", "pianta"):
            for stampa, parte in ((False, "mappa"), (True, "legenda")):
                with self.subTest(tema=tema, stampa=stampa):
                    svg = self._svg(tema, stampa, parte)
                    for voce in ("Balista:", "Cantatrice (bardo)", "Nemico in volo"):
                        self.assertIn(voce, svg)
                    for classe in ("balista", "cantatrice", "ala"):
                        self.assertIn(classe, self._classi(svg))

    def test_balista_e_chiocciola_non_hanno_etichetta_sulla_mappa(self):
        for tema in ("pergamena", "pianta"):
            with self.subTest(tema=tema):
                zone = _testi_zona_stampa(self._svg(tema, True))
                self.assertEqual(zone, ["a"])    # resta solo la lettera del camminamento

    def test_in_stampa_la_quota_di_volo_si_legge(self):
        for tema in ("pergamena", "pianta"):
            with self.subTest(tema=tema):
                svg = self._svg(tema, True)
                volante = svg.split('class="volante"')[1].split('class="', 1)
                larga = float(re.search(r'<svg[^>]* width="([\d.]+)"', svg).group(1))
                minimo = R.CORPO_STAMPA_PT * larga / R.LARGHEZZA_STAMPA_PT
                quota = re.search(r'font-size="([\d.]+)"[^>]*>15 m<', svg)
                self.assertIsNotNone(quota, volante[0])
                self.assertGreaterEqual(float(quota.group(1)), minimo - 0.1)

    def test_in_stampa_nessuna_scritta_sulla_mappa_sotto_il_corpo_minimo(self):
        for tema in ("pergamena", "pianta"):
            with self.subTest(tema=tema):      # mappa larga: in pagina si stringe molto
                larghe = [r + "⬜" * 60 for r in self.RIGHE]
                svg = R.render_svg(_griglia(larghe, self.NOTE), "p.md", tema=tema, stampa=True)
                larga = float(re.search(r'<svg[^>]* width="([\d.]+)"', svg).group(1))
                minimo = R.CORPO_STAMPA_PT * larga / R.LARGHEZZA_STAMPA_PT
                piccole = [(c, t) for c, t in re.findall(r'<text[^>]*font-size="([\d.]+)"[^>]*>([^<]*)<', svg)
                           if float(c) < minimo - 0.1]
                self.assertEqual(piccole, [])

    def test_le_forme_distinguono_nemici_da_alleati_senza_colore(self):
        forma = lambda e: R._forma_unita(e, 10, 10, 8).split()[0]
        self.assertEqual(forma("🔵"), "<circle")
        for nemico in ("🔴", "⚫", "🟣", "🟡", "🟢"):
            self.assertNotEqual(forma(nemico), "<circle", nemico)


# --- R-346 giro 8: i ruoli si riconoscono, il capo non mangia un posto ----------

def _ruoli_disegnati(svg):
    return re.findall(r'class="ruolo" data-ruolo="([a-z]+)" data-pedina="(.)"', svg)


class RuoliTest(unittest.TestCase):
    RIGHE = ["🔵🔵⬜🔵🔵⬜🔵🔵⬜🔵🔵⬜🔵🔵", "⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜", "🔵🔵⬜🔵🔵⬜🔴🔴⬜⬜⬜⬜⬜⬜"]
    NOTE = ["@mark 1 ; A1 ; Guardie Reali (elite)", "@mark 2 ; D1 ; Nani d'Élite (cuneo) (GS 4)",
            "@mark 3 ; G1 ; Balestrieri Torre Ovest (GS 3)", "@mark 4 ; J1 ; Ingegneri da Guerra (GS 3)",
            "@mark 5 ; M1 ; Difensori bastione (GS 3)",
            "@mark 6 ; A3 ; Riserva: 2 unità di balestrieri e 1 di veterani",
            "@mark 7 ; D3 ; Anello esterno (Guerrieri veterani)", "@mark 8 ; G3 ; Orog Guardie Nere (élite)"]

    def _svg(self, **k):
        return R.render_svg(_griglia(self.RIGHE, self.NOTE), "r.md", **k)

    def test_ogni_ruolo_ha_il_suo_disegno_e_i_fanti_nessuno(self):
        for tema in ("pergamena", "pianta"):
            with self.subTest(tema=tema):
                corpo = self._svg(tema=tema).split("LEGENDA")[0].split("Legenda")[0]
                visti = _ruoli_disegnati(corpo)
                self.assertEqual({k: visti.count(k) for k in set(visti)},
                                 {("reale", "🔵"): 2, ("elite", "🔵"): 2, ("balestriere", "🔵"): 2,
                                  ("ingegnere", "🔵"): 2, ("orog", "🔴"): 2})

    def test_la_legenda_nomina_i_ruoli_presenti(self):
        for tema, stampa, parte in (("pergamena", False, "mappa"), ("pianta", True, "legenda")):
            svg = self._svg(tema=tema, stampa=stampa, parte=parte)
            for voce in ("Guardia reale", "Élite", "Balestriere", "Ingegnere"):
                self.assertIn(voce, svg, (tema, voce))


class SagomeNostreTest(unittest.TestCase):
    """Le mappe vanno nei booklet: i segni dei ruoli sono disegnati da noi."""

    def test_ogni_ruolo_ha_la_sua_sagoma_e_niente_game_icons(self):
        forme = {}
        for ruolo in ("reale", "elite", "balestriere", "ingegnere"):
            svg = R._disegno_ruolo("🔵", 14, 14, 10, ruolo)
            forme[ruolo] = tuple(re.findall(r'<path class="sagoma[^"]*"[^>]* d="([^"]+)"', svg))
            self.assertTrue(forme[ruolo], ruolo)
        self.assertEqual(len(set(forme.values())), 4)
        self.assertEqual(len(forme["reale"]), 2, "scudo e corona")
        self.assertFalse((SCRIPTS / "icone_ruoli.json").exists())
        self.assertNotIn("game-icons.net](", (SCRIPTS.parent / "LICENSES.md").read_text(encoding="utf-8")
                         .split("icone dei ruoli")[-1] if "icone dei ruoli" in
                         (SCRIPTS.parent / "LICENSES.md").read_text(encoding="utf-8") else "")


class RuoloDichiaratoTest(unittest.TestCase):
    """Ingegneri sparsi a squadre: il ruolo si dichiara per caselle, senza un
    richiamo ciascuno, e la squadra non si conta con la schiera che tocca."""

    RIGHE = ["🔵🔵🔵🔵⬜"] * 3 + ["🔵🔵🔵🔵⬜"]
    NOTE = ["@mark 1 ; A1 ; Difensori bastione (GS 3-4)", "@ruolo A4-D4 ; ingegnere"]

    def test_le_caselle_dichiarate_hanno_il_ruolo_e_un_conto_loro(self):
        g = _griglia(self.RIGHE, self.NOTE)
        ann = R.parse_annotations(g["annotations"])
        ruoli = R._ruoli(g["rows"], ann)
        self.assertEqual({p for p, r in ruoli.items() if r == "ingegnere"}, {(c, 3) for c in range(4)})
        self.assertEqual(sorted(x["n"] for x in R._gruppi(g["rows"], ann)), [4, 12])

    def test_un_richiamo_sulla_squadra_dichiarata_non_passa_il_ruolo_ai_vicini(self):
        g = _griglia(self.RIGHE, self.NOTE + ["@mark 2 ; B4 ; Ingegneri da Guerra (GS 3)"])
        ruoli = R._ruoli(g["rows"], R.parse_annotations(g["annotations"]))
        self.assertEqual({p for p, r in ruoli.items() if r == "ingegnere"}, {(c, 3) for c in range(4)})


class NominatoDentroLaSchieraConRuoloTest(unittest.TestCase):
    def test_il_capo_in_mezzo_non_spezza_la_schiera(self):
        g = _griglia(["🔵🔵🔵🔵🔵🔵🔵"] * 3, ["@mark 1 ; A1 ; Nani d'Élite (cuneo)", "@mark 2 ; D3 ; Borin ; BG"])
        (gruppo,) = R._gruppi(g["rows"], R.parse_annotations(g["annotations"]))
        self.assertEqual((gruppo["ruolo"], gruppo["n"]), ("elite", 20))


class QuotaDiTorrePienaTest(unittest.TestCase):
    """Un bastione pieno di pedine: la quota va sulla fila del bordo libera, non sui segnalini."""

    def test_a_interno_pieno_la_quota_va_sul_bordo_libero(self):
        celle = {(c, r) for c in range(6) for r in range(6)}
        pedine = {(c, r) for c in range(6) for r in range(1, 6)}
        pezzo = R._quota_torre(celle, "20 m", 0, 0, pedine)
        box = R._riquadro(pezzo)
        self.assertLessEqual(box.y1, R.CELL, "il riquadro sta tutto nella prima fila, libera")
        self.assertGreaterEqual(box.y0, 0)
        self.assertLess(box.x1, 3 * R.CELL, "di lato: al centro passa il richiamo della schiera")


class QuoteInSezioneTest(unittest.TestCase):
    """La variante con gli indicatori di livello e il profilo di fianco alla mappa."""

    RIGHE = ["⬜⬜⬜⬜⬜⬜"] * 6
    NOTE = ["@livello B2 ; +80 m", "@sezione 1-3 ; +100 m ; cortile interno ; suolo",
            "@sezione 4-6 ; +80 m ; cortile esterno ; suolo", "@sezione 2-2 ; ; porta ; opera ; 10,5"]

    def _svg(self, note):
        return R.render_svg(_griglia(self.RIGHE, note), "prova.md", "pergamena")

    def test_ogni_piano_dichiarato_ha_il_suo_indicatore_e_il_profilo(self):
        svg = self._svg(self.NOTE)
        self.assertEqual(re.findall(r'class="livello" data-quota="([^"]+)"', svg), ["+80 m"])
        self.assertEqual(sorted(re.findall(r'class="quota-sezione" data-quota="([^"]+)"', svg)),
                         ["+100 m", "+80 m"])

    def test_cio_che_non_ha_quota_resta_senza(self):
        self.assertNotIn('data-quota="+110,5 m"', self._svg(self.NOTE))

    def test_senza_dichiarazioni_non_cambia_niente(self):
        svg = self._svg([])
        self.assertNotIn('class="sezione"', svg)
        self.assertNotIn('class="livello"', svg)


class FasceDaZeroTest(unittest.TestCase):
    RIGHE = ["⬜⬜⬜⬜⬜⬜"] * 6

    def test_il_piano_alto_sta_solo_a_margine_e_non_cambia_le_altezze(self):
        note = ["@fascia 1-3 ; +120 m ; piano alto ; margine", "@fascia 1-4 ; +100 m ; cortile interno",
                "@fascia 5-6 ; 0 m ; piana"]
        ann = R.parse_annotations(_griglia(self.RIGHE, note)["annotations"])
        self.assertEqual(R._sul_terreno("+120 m", [2], ann), "20 m")
        svg = R.render_svg(_griglia(self.RIGHE, note), "prova.md", "pergamena")
        self.assertEqual(sorted(re.findall(r'class="fascia-terreno" data-quota="([^"]+)"', svg)),
                         sorted(["+120 m", "+100 m", "0 m"] * 2))

    def test_un_altezza_messa_a_mano_non_ha_il_simbolo_di_livello(self):
        svg = R._livello("12 m", 50, 50)
        self.assertNotIn("<circle", svg)
        self.assertIn(">12 m<", svg)
        self.assertIn("<circle", R._livello("+92 m", 50, 50))

    def test_con_le_fasce_senza_segno_nel_foglio_non_resta_nessuna_quota_col_piu(self):
        note = ["@fascia 1-4 ; 100 m ; cortile interno", "@fascia 5-6 ; 80 m ; cortile esterno",
                "@zone A2-F2 ; Rampa della cinta, da 0 a 12 m", "@sale A2-F2 ; E ; 0 ; 12"]
        svg = R.render_svg(_griglia(["⬜⬜⬜⬜⬜⬜", "🪜🪜🪜🪜🪜🪜", "⬜⬜⬜⬜⬜⬜", "⬜⬜⬜⬜⬜⬜",
                                     "⬜⬜⬜⬜⬜⬜", "⬜⬜⬜⬜⬜⬜"], note), "prova.md", "pergamena")
        svg = re.sub(r"<style.*?</style>", "", svg, flags=re.S)
        self.assertIn("terreno 80 m", svg)
        self.assertIn("Terreno a 80 m", svg)
        self.assertNotRegex(" ".join(re.findall(r">([^<]*)<", svg)), r"\+\d+(?:,\d+)? m\b")

    def test_la_scritta_non_lascia_l_aggettivo_della_quota_tolta(self):
        self.assertEqual(R._senza_quota("Bastione Nord B1, alto 20 m", "20 m"), "Bastione Nord B1")
        self.assertEqual(R._senza_quota("B2, terrazza alta 20 m", "20 m"), "B2")

    def _con_fasce(self, note):
        note = note + ["@zone A2-F2 ; Rampa della cinta, da 0 a 12 m", "@sale A2-F2 ; E ; 0 ; 12"]
        righe = ["⬜⬜⬜⬜⬜⬜", "🪜🪜🪜🪜🪜🪜"] + ["⬜⬜⬜⬜⬜⬜"] * 4
        return R.render_svg(_griglia(righe, note), "prova.md", "pergamena")

    def test_la_voce_quote_elenca_le_fasce_che_la_mappa_ha(self):
        due = self._con_fasce(["@fascia 1-4 ; 100 m ; cortile interno", "@fascia 5-6 ; 80 m ; cortile esterno"])
        testi = " ".join(re.findall(r">([^<]*)<", due))
        self.assertLess(testi.index("Terreno a 80 m · cortile esterno"), testi.index("Terreno a 100 m · cortile interno"))
        una = self._con_fasce(["@fascia 1-6 ; 0 m ; piana"])
        self.assertIn("Terreno a 0 m · piana", " ".join(re.findall(r">([^<]*)<", una)))

    def test_le_fasce_stanno_dentro_la_cornice_e_niente_le_ricopre(self):
        svg = self._con_fasce(["@fascia 1-6 ; 80 m ; cortile esterno"])
        x0, _, largo, _ = map(float, re.search(r'viewBox="([^"]+)"', svg)[1].split())
        # il filetto interno (9 px) sale con la banda della rosa
        y9 = f'{float(re.search(r'viewBox="\S+ (\S+)', svg)[1]) + 9:g}'
        cornici = [(float(x), float(w)) for x, w in
                   re.findall(rf'<rect x="(-?[\d.]+)" y="{y9}" width="([\d.]+)" height="[\d.]+" fill="none"', svg)]
        self.assertEqual(cornici, [(x0 + 9, largo - 18)])
        for x in map(float, re.findall(r'<text x="(-?[\d.]+)"[^>]*rotate\(-90', svg)):
            self.assertTrue(x0 + 9 < x - 7 and x + 7 < x0 + largo - 9, x)
        dopo = svg[svg.index(f'y="{y9}" width='):]
        self.assertNotIn(f'width="45" height=', dopo)      # nessuna carta stesa sopra la cornice

    def test_con_le_sole_fasce_la_voce_quote_c_e_e_non_promette_targhette(self):
        for tema in ("pergamena", "pianta"):
            svg = R.render_svg(_griglia(["🟩🟩🟩🟩🟩🟩"] * 6, ["@fascia 1-6 ; 60 m ; torrione"]), "p.md", tema)
            testi = " ".join(re.findall(r">([^<]*)<", re.sub(r"<style.*?</style>", "", svg, flags=re.S)))
            self.assertIn("Terreno a 60 m · torrione", testi, tema)
            self.assertNotIn("targhette", testi, tema)


class PiantaBussolaELegendaTest(unittest.TestCase):
    NOTE = ["@mark 1 ; E1 ; Il drago", "@taglia E1 ; Grande", "@volo E1 ; 15 m",
            "@zone A3-F4 ; Camminamento del muro"]
    RIGHE = ["⬜⬜⬜⬜🔴⬜", "⬜⬜⬜⬜⬜⬜", "🔳🔳🔳🔳🔳🔳", "🔳🔳🔳🔳🔳🔳", "⬜⬜⬜⬜⬜⬜", "⬜⬜⬜⬜⬜⬜"]

    def test_la_rosa_sta_sopra_la_griglia_anche_con_una_creatura(self):
        svg = R.render_svg(_griglia(self.RIGHE, self.NOTE), "p.md", "pianta")
        self.assertLess(_fondo_rosa(svg), 82)

    def test_le_voci_lunghe_vanno_a_capo_invece_di_finire_coi_puntini(self):
        svg = R.render_svg(_griglia(self.RIGHE, self.NOTE), "p.md", "pianta")
        legenda = svg.split(">Legenda<")[1]
        self.assertIn("tratteggio", legenda)
        self.assertNotIn("…", legenda)

class BloccoDiTorreTest(unittest.TestCase):
    """Un rettangolo di caselle torre è una struttura sola, con o senza zona che la nomina."""
    RIGHE = ["🟩🟩🟩🟩🟩🟩", "🟩🗼🗼🗼🟩🟩", "🟩🗼🗼🗼🟩🟩", "🟩🟩🟩🟩🟩🟩"]

    def test_un_corpo_solo_con_merli_sul_perimetro_e_un_simbolo_al_centro(self):
        for tema in ("pergamena", "pianta"):
            svg = R.render_svg(_griglia(self.RIGHE), "p.md", tema)
            corpi = svg.split('<g class="torre"')[1:]
            self.assertEqual(len(corpi), 1, tema)
            corpo = corpi[0].split("</g><!--/torre-->")[0]
            self.assertGreaterEqual(corpo.count('class="merlo"'), 8)
            self.assertEqual(corpo.count('class="simbolo-torre"'), 1)
            self.assertNotIn('href="#pr_tower"', svg.split(">Legenda<")[0].split("</defs>")[-1])

    def test_la_torre_con_dentro_altro_non_ha_il_simbolo_aggiunto(self):
        note = ["@zone B2-G7 ; Torre ovest: piattaforma"]
        righe = ["🟩" * 8] + ["🟩🔳🔳🔳🔳🔳🔳🟩"] * 6 + ["🟩" * 8]
        svg = R.render_svg(_griglia(righe, note), "p.md")
        self.assertIn('<g class="torre"', svg)
        self.assertNotIn('class="simbolo-torre"', svg)


class SaltoEdArchiTest(unittest.TestCase):
    RIGHE = ["🔳🪜🟫"] * 5

    def _svg(self, note):
        return R.render_svg(_griglia(self.RIGHE, note), "prova.md", "pergamena")

    def test_il_salto_fra_due_piani_del_camminamento_ha_il_suo_bordo(self):
        self.assertIn('class="salto"', self._svg(["@salto A3 ; N"]))
        self.assertNotIn('class="salto"', self._svg([]))

    def test_la_scala_su_archi_ha_le_arcate_a_tratteggio(self):
        svg = self._svg(["@sale B1-B5 ; N", "@archi B1-B4"])
        gruppo = re.search(r'<g class="archi">(.*?)</g>', svg, re.S)
        self.assertIsNotNone(gruppo)
        self.assertIn("stroke-dasharray", gruppo.group(0))


class RampaNelProfiloTest(unittest.TestCase):
    def test_la_scala_nel_profilo_sale_dal_piede_alla_cima(self):
        note = ["@sezione 1-6 ; +80 m ; cortile ; suolo", "@sezione 2-4 ; +110,5 m ; scala ; rampa ; 92"]
        svg = R.render_svg(_griglia(["⬜⬜⬜"] * 6, note), "prova.md", "pergamena")
        self.assertIn('class="rampa-profilo"', svg)
        self.assertIn('data-quota="+110,5 m"', svg)


class NomiNelProfiloTest(unittest.TestCase):
    def test_ogni_nome_alla_stessa_quota_va_su_una_riga_sua(self):
        note = ["@sezione 1-2 ; +110,5 m ; muro della porta ; opera", "@sezione 3-4 ; +110,5 m ; camminamento ; oltre",
                "@sezione 1-6 ; +80 m ; cortile ; suolo"]
        svg = R.render_svg(_griglia(["⬜⬜⬜"] * 6, note), "prova.md", "pergamena")
        gruppo = re.search(r'class="quota-sezione" data-quota="\+110,5 m">(.*?)</g>', svg, re.S)[1]
        self.assertIn(">muro della porta</text>", gruppo)
        self.assertIn(">camminamento</text>", gruppo)


class TorrettaScalareTest(unittest.TestCase):
    """La torretta che porta da un camminamento a quello più alto, col ponticello davanti."""

    RIGHE = ["🏰🏰🏰🟫🟫🟫"] * 6
    NOTE = ["@torretta A1-C3 ; ferrata S ; porta N", "@vuoto A4-C4", "@ponticello B4"]

    def test_la_torretta_ha_muri_chiocciola_e_le_due_porte_dai_lati_detti(self):
        svg = R.render_svg(_griglia(self.RIGHE, self.NOTE), "prova.md", "pergamena")
        torre = re.search(r'<g class="torretta">(.*?)</g><!--torretta-->', svg, re.S)[1]
        self.assertEqual(re.findall(r'class="porta-torretta" data-lato="(\w)" data-tipo="(\w+)"', torre),
                         [("S", "ferrata"), ("N", "porta")])
        self.assertIn('class="chiocciola-torretta"', torre)

    def test_il_vuoto_taglia_il_camminamento_e_il_ponticello_lo_scavalca(self):
        svg = R.render_svg(_griglia(self.RIGHE, self.NOTE), "prova.md", "pergamena")
        self.assertLess(svg.index('class="vuoto"'), svg.index('class="ponticello"'))
        self.assertNotIn('class="torretta"', R.render_svg(_griglia(self.RIGHE), "p.md", "pergamena"))

    def test_nessuna_scritta_sulla_torretta_ne_sul_ponticello(self):
        note = self.NOTE + ["@zone A1-C3 ; Torretta scalare ovest"]
        registro = {}
        R.render_svg(_griglia(self.RIGHE, note), "prova.md", "pergamena", registro=registro)
        ox, oy = next((o.box.x0, o.box.y0) for o in registro["ostacoli"]
                      if (o.box.x1 - o.box.x0, o.box.y1 - o.box.y0) == (3 * R.CELL, 3 * R.CELL))
        for posa_ in registro["pose"]:
            b = posa_.box
            self.assertFalse(b.x0 < ox + 3 * R.CELL and b.x1 > ox and b.y0 < oy + 4 * R.CELL and b.y1 > oy + 3, b)


class RichiamoNonDiSchieraTest(unittest.TestCase):
    def test_un_richiamo_che_non_nomina_una_schiera_non_toglie_il_ruolo(self):
        g = _griglia(["🔵🔵🔵🔵"] * 2, ["@mark 1 ; D1 ; Balestrieri Torre Ovest (GS 3)",
                                        "@mark 2 ; A1 ; Fauci di Palude gira sopra la torre"])
        ruoli = R._ruoli(g["rows"], R.parse_annotations(g["annotations"]))
        self.assertEqual(len(ruoli), 8)


class CapoNonMangiaUnPostoTest(unittest.TestCase):
    RIGHE = ["🔵🔵🔵⬜", "🔵🔵🔵⬜"]
    NOTE = ["@mark 1 ; B1 ; Guardie, 5 guerrieri", "@mark 2 ; A1 ; Re Thorek ; RT"]

    def test_il_nominato_non_si_conta_nel_gruppo(self):
        g = _griglia(self.RIGHE, self.NOTE)
        (gruppo,) = R._gruppi(g["rows"], R.parse_annotations(g["annotations"]))
        self.assertEqual((gruppo["n"], gruppo["dichiarati"]), (5, 5))

    def test_dove_il_segno_basta_resta_solo_il_numero(self):
        g = _griglia(self.RIGHE, ["@mark 1 ; B1 ; Guardie Reali (elite)", self.NOTE[1]])
        svg = R.render_svg(g, "g.md")
        self.assertIn(">×5</text>", svg)
        self.assertNotIn(">Guardie Reali ×", svg)


def _testi_zona_stampa(svg):
    """Le lettere delle zone posate sulla mappa in stampa."""
    return re.findall(r'class="lettera-zona"[^>]*>([^<]+)<', svg)


class ParentesiDellaZonaTest(unittest.TestCase):
    """Il nome di una zona si ferma al primo «;»: se il «;» sta in una parentesi,
    la parentesi va richiusa."""

    def test_il_nome_tagliato_dentro_una_parentesi_la_richiude(self):
        z = R.parse_annotations(["@zone N10-Q13 ; Torrione (18 m; Scalare CD 12; cima)"])["zones"][0]
        self.assertEqual(z["text"], "Torrione (18 m)")
        self.assertEqual(z["intero"], "Torrione (18 m; Scalare CD 12; cima)")

    def test_un_nome_senza_parentesi_aperte_resta_com_e(self):
        z = R.parse_annotations(["@zone K5-L7 ; Rocce (+4 CA) ; riparo"])["zones"][0]
        self.assertEqual(z["text"], "Rocce (+4 CA)")


class VesteTest(unittest.TestCase):
    """«@veste area ; dato ; disegno»: la griglia dice le regole (camminamento
    percorribile), il disegno resta quello approvato."""

    _ZONA = "@zone B1-C4 ; Camminamento di prova, merlatura a ovest"

    def test_le_celle_del_dato_si_disegnano_come_dice_la_veste(self):
        prima = R.render_svg(_griglia(["🧱🏰🏰⬜"] * 4, [self._ZONA]), "p.md")
        dopo = R.render_svg(_griglia(["🏰🔳🔳⬜"] * 4, [self._ZONA, "@veste A1-A4 ; 🏰 ; 🧱",
                                                      "@veste B1-C4 ; 🔳 ; 🏰"]), "p.md")
        self.assertEqual(dopo, prima)

    def test_le_altre_celle_dell_area_restano_e_la_griglia_non_cambia(self):
        g = _griglia(["🔵🔳"], ["@veste A1-B1 ; 🔳 ; 🏰"])
        self.assertEqual(R._vestita(g)["rows"][1], ["🔵", "🏰"])
        self.assertEqual(g["rows"][1], ["🔵", "🔳"])


class OrdaTest(unittest.TestCase):
    """La truppa dell'orda dice il suo tipo: rombo rosso con dentro il segno."""

    def test_il_tipo_si_legge_dal_richiamo_e_il_misto_resta_generico(self):
        casi = {"Fanteria Orchesca (GS 1/2)": "orco", "Orchi Berserker": "orco",
                "Fanteria Hobgoblin Standard": "hobgoblin", "Hobgoblin + Sergente": "hobgoblin",
                "Hobgoblin Veterani + Sergenti": "veterano", "Sergente Hobgoblin (sveglio)": "veterano",
                "Worg Riders (fianco sinistro)": "worg", "Goblin su worg 1": "worg",
                "Troll dell'ariete": "troll", "Giganti delle Colline": "gigante", "Ettin (GS 6)": "ettin",
                "Bugbear Assassini": "bugbear", "Orog Guardie Nere (élite)": "orog",
                "Shamani Draconici (Adepti)": "sacerdote", "War Adepts": "incantatore",
                "Fauci di Palude (Drago Nero Vecchio)": "drago",
                "Inseguitori (Orchi/Hobgoblin)": "", "Giganti, Ettin ed elite residui": "",
                "Guardia 1 (pattuglia)": "", "Ragno gigante": "", "2 Giganti del gelo": "gigante"}
        self.assertEqual({t: R._ruolo_nemico(t) for t in casi}, casi)

    def test_il_tipo_vale_per_tutta_la_schiera_ed_e_un_rombo_rosso(self):
        g = _griglia(["🟡🟡⬜🔴🔴"] * 2, ["@mark 1 ; A1 ; War Adepts", "@mark 2 ; D1 ; Fanteria Orchesca"])
        svg = R.render_svg(g, "p.md")
        self.assertEqual(svg.count('data-ruolo="incantatore"'), 4 + 1)     # + legenda
        self.assertEqual(svg.count('data-ruolo="orco" data-pedina="🔴"'), 4 + 1)
        pedina = re.search(r'data-ruolo="incantatore"[^>]*><polygon[^>]*fill="([^"]+)"', svg)[1]
        self.assertEqual(pedina, R.SYMBOLS["🔴"]["fill"])
        for voce in ("Orco (zanne)", "Incantatore arcano (fiamma)"):
            self.assertIn(voce, svg)
        for voce in ("Nemico standard", "Incantatore nemico"):
            self.assertNotIn(voce, svg)

    def test_il_dato_dichiarato_vale_e_il_generico_resta(self):
        svg = R.render_svg(_griglia(["🔴⬜🔴"], ["@ruolo A1-A1 ; hobgoblin"]), "p.md")
        self.assertIn('data-ruolo="hobgoblin"', svg)
        self.assertIn("Nemico standard", svg)

    def test_il_capo_grande_porta_il_segno_e_la_sigla(self):
        g = _griglia(["🔴🔴", "🔴🔴"], ["@taglia A1 ; Grande", "@mark 1 ; A1 ; Troll dell'ariete ; T1"])
        svg = R.render_svg(g, "p.md")
        capo = re.search(r'<g class="capo" data-lato="2">.*?</g>', svg)[0]
        self.assertIn("sagoma troll", capo)
        self.assertIn(">T1</text>", capo)


    def test_il_tipo_dichiarato_vale_anche_per_il_capo_e_il_re_resta_com_era(self):
        g = _griglia(["🔴🔴", "🔴🔴"], ["@taglia A1 ; Grande", "@mark 1 ; A1 ; Il capotribù ; GT",
                                       "@ruolo A1-A1 ; ettin"])
        capo = re.search(r'<g class="capo" data-lato="2">.*?</g>', R.render_svg(g, "p.md"))[0]
        self.assertIn("sagoma ettin", capo)


    def test_la_legenda_non_nomina_un_segno_che_nessuno_porta(self):
        # in volo o di una casella il capo mostra solo la sigla: la sagoma non c'è
        for note in (["@taglia A1 ; Enorme", "@volo A1 ; 30 m"], []):
            g = _griglia(["🟣🟣🟣"] * 3, [*note, "@mark 1 ; A1 ; Drago Nero ; FP ; capo"])
            self.assertNotIn("Drago (testa di drago)", R.render_svg(g, "p.md"), note)


class EroiTest(unittest.TestCase):
    """PG, pregen e il Re: lo stesso segnalino dorato e la stessa sigla ovunque, dal nome."""

    NOMI = {"Borin Giuraferro (Ftr)": "BG", "Dara e i balestrieri": "DO", "Nala Cantapietre (Brd)": "NC",
            "Harbek Runaforte (Clr)": "HR", "Re Thorek XIII (8 PF)": "RT", "Thorik a nord": "TH",
            "Tordek": "TK", "Artemis, prono": "AR", "THORIK - punta del cuneo": "TH", "Hella + Compagnia": "HE", "Durik, di guardia": "DU",
            "Madre Dagmar Forgiapietra (Clr 14)": "MD"}
    ALTRI = ["Re Thorek I (8 pf)", "Statua del Re Antenato (4 m)", "Le 150 lance di Re Thorek",
             "Treant alleato di Hella", "Il corpo di Hella", "Cuneo centro (Re Thorek in retroguardia)"]

    def test_la_sigla_viene_dal_nome(self):
        marks = R.parse_annotations([f"@mark {i} ; A{i} ; {t}" for i, t in enumerate(self.NOMI, 1)])["marks"]
        self.assertEqual([m.get("sigla") for m in marks], list(self.NOMI.values()))

    def test_chi_non_e_loro_resta_com_era(self):
        marks = R.parse_annotations([f"@mark {i} ; A{i} ; {t}" for i, t in enumerate(self.ALTRI, 1)])["marks"]
        self.assertEqual([m.get("sigla") for m in marks], [""] * len(self.ALTRI))

    def test_anche_col_glifo_del_boss_e_un_tondo_dorato(self):
        for tema in ("pergamena", "pianta"):
            with self.subTest(tema=tema):
                svg = R.render_svg(_griglia(["⚫⬜🔵", "⬜⬜⬜"], ["@mark 1 ; A1 ; Re Thorek XIII", "@mark 2 ; C1 ; Borin"]),
                                   "p.md", tema=tema)
                self.assertEqual(svg.count('class="pedina-nominata"'), 2)
                self.assertNotIn("Boss / comandante", svg)
                self.assertIn(">RT</text>", svg)
                self.assertIn(">Re Thorek XIII", svg if tema == "pianta" else svg.replace("RT · A1 — ", ""))

    def test_senza_pedina_non_se_ne_inventa_una(self):
        svg = R.render_svg(_griglia(["🟫⬜"], ["@mark 1 ; A1 ; Durik, accanto a Hella"]), "p.md")
        self.assertNotIn('class="pedina-nominata"', svg)


class Giro30Test(unittest.TestCase):
    def test_un_blocco_di_soli_nominati_non_ha_conteggio(self):
        note = [f"@mark {i} ; {c}1 ; {t}" for i, (c, t) in
                enumerate(zip("ABCD", ("Borin", "Dara", "Harbek", "Nala")), 1)]
        for modo in (False, True):
            with self.subTest(stampa=modo):
                svg = R.render_svg(_griglia(["🔵🔵🔵🔵", "⬜⬜⬜⬜"], note), "p.md", stampa=modo)
                self.assertNotIn("×0", svg)

    def _treant(self, testo):
        r = _vuota(8, 8)
        for rn in (2, 3, 4):
            for c in (2, 3, 4):
                r[rn][c] = "🟢"
        return R.render_svg(_griglia(r, ["@taglia C3 ; Enorme", f"@mark 5 ; D4 ; {testo}"]), "p.md")

    def test_la_creatura_grande_detta_alleata_ha_la_forma_degli_alleati(self):
        svg = self._treant("Treant alleato di Hella")
        self.assertIn('class="alleato-grande"', svg)
        self.assertNotIn('<g class="capo"', svg)

    def test_senza_quella_parola_resta_il_rombo(self):
        self.assertIn('<g class="capo"', self._treant("Treant corrotto"))


class Giro31Test(unittest.TestCase):
    """La targhetta porta il nome quando dice più del segno."""

    def _nomi(self, emoji, *testi, ruolo=""):
        riga = emoji * 6 + "⬜"
        note = [f"@mark {i} ; {'AB'[i - 1]}2 ; {t}" for i, t in enumerate(testi, 1)]
        if ruolo:
            note.append(f"@ruolo A2-F3 ; {ruolo}")
        g = _griglia(["⬜" * 7, riga, riga, "⬜" * 7], note)
        ann = R.parse_annotations(g["annotations"])
        return [(x["nome"], x["n"]) for x in R._gruppi(g["rows"], ann)]

    def test_il_nome_che_aggiunge_resta(self):
        for emoji, testo, nome, ruolo in (
                ("🔴", "Fanteria Orchesca (GS 1/2)", "Fanteria Orchesca", ""),
                ("🟡", "War Adepts (Incantatori)", "War Adepts", ""),
                ("🟡", "Shamani Draconici (Adepti)", "Shamani Draconici", ""),
                ("🔴", "Testa colonna OVEST, 12 q dal pianerottolo", "Testa colonna OVEST", "orco"),
                ("🔴", "Coda est ai piedi della scala, 22 orchi", "Coda est ai piedi", "orco"),
                ("🔵", "Balestrieri Torre Ovest (GS 3)", "Balestrieri Torre Ovest", "")):
            with self.subTest(testo=testo):
                self.assertEqual(self._nomi(emoji, testo, ruolo=ruolo), [(nome, 12)])

    def test_fra_i_difensori_il_nome_che_ripete_il_segno_si_tace(self):
        for testo in ("Guardie Reali (elite)", "Nani d'Élite (cuneo)", "Balestrieri, cerchio interno NORD"):
            with self.subTest(testo=testo):
                self.assertEqual(self._nomi("🔵", testo), [("", 12)])

    def test_l_orda_tiene_il_nome_anche_se_ripete_il_segno(self):
        for emoji, testo, nome in (("🔴", "Orchi sulla riva del fossato", "Orchi"),
                                   ("🔴", "Worg Riders (fianco destro)", "Worg Riders"),
                                   ("🔴", "Hobgoblin Veterani + Sergenti (GS 1-2)", "Hobgoblin Veterani + Sergenti"),
                                   ("🟣", "Ettin (GS 6)", "Ettin")):
            with self.subTest(testo=testo):
                self.assertEqual(self._nomi(emoji, testo), [(nome, 12)])

    def test_fra_i_difensori_il_nome_deve_nominare_la_truppa(self):
        self.assertEqual(self._nomi("🔵", "Fauci di Palude, gira sopra la torre", ruolo="ingegnere"), [("", 12)])

    def test_articoli_e_parentesi_annidate(self):
        self.assertEqual(self._nomi("🔵", "I 12 balestrieri del centro"), [("", 12)])
        self.assertEqual(R._nome_gruppo("ONDATA 1 (round 3-4): Orchi Berserker (GS 1/2 (furia +4 For))"),
                         "ONDATA 1: Orchi Berserker")

    def test_due_richiami_diversi_nello_stesso_blocco_non_danno_il_nome_a_nessuno(self):
        self.assertEqual(self._nomi("🔴", "Guardia 1 (pattuglia)", "Dormienti Tenda 1", ruolo="hobgoblin"),
                         [("", 12)])

    def test_la_targhetta_di_un_gruppo_non_si_allontana_mai(self):
        import posa_etichette as P
        anc = P.Box(200, 200, 300, 240)
        e = P.Etichetta("gruppo", "Coda ×60", anc, [(60, 18)], (220, 180), dentro=True,
                        dati={"vicina": True})
        muro = [P.Ostacolo("segnalino", P.Box(100, 100, 400, 199)),
                P.Ostacolo("segnalino", P.Box(100, 241, 400, 330)),
                P.Ostacolo("segnalino", P.Box(100, 199, 199, 241)),
                P.Ostacolo("segnalino", P.Box(301, 199, 400, 241))]
        (posa,) = P.colloca([e], muro, [], P.Box(0, 0, 600, 600))
        b = posa.box
        self.assertLessEqual(max(anc.x0 - b.x1, b.x0 - anc.x1, anc.y0 - b.y1, b.y0 - anc.y1), 4)


class Giro32Test(unittest.TestCase):
    """Un 🎯 che i dati nominano si disegna per quello che è."""

    def _svg(self, *note, tema="pergamena"):
        return R.render_svg(_griglia(["⬜" * 7, "⬜🎯⬜⬜⬜🎯⬜", "⬜" * 7], note), "p.md", tema=tema)

    def test_la_catapulta_ha_il_suo_disegno_la_targhetta_e_le_voci(self):
        for tema in ("pergamena", "pianta"):
            with self.subTest(tema=tema):
                svg = self._svg("@zone B2-B2 ; Catapulta", "@zone F2-F2 ; Catapulta", tema=tema)
                self.assertEqual(svg.count('<g class="catapulta"'), 3)      # due sul campo, una in legenda
                self.assertNotIn("Obiettivo tattico", svg)
                self.assertNotIn(">obiettivo", svg)
                self.assertIn("Catapulta: ", svg)
                self.assertIn(">Catapulta<", svg)

    def test_nominata_da_un_richiamo_porta_comunque_la_targhetta(self):
        svg = self._svg("@mark 1 ; B2 ; Catapulta di Grimjaw", "@zone F2-F2 ; Catapulta")
        self.assertIn(">catapulta</text>", svg)

    def test_la_curva_della_pista_non_e_un_bersaglio(self):
        svg = self._svg("@zone B2-B2 ; Curva Nord", "@zone F2-F2 ; Curva Sud")
        self.assertEqual(svg.count('<g class="curva"'), 3)
        self.assertNotIn("Obiettivo tattico", svg)

    def test_quello_che_i_dati_non_dicono_resta_obiettivo(self):
        svg = self._svg("@zone B2-B2 ; Catapulta")
        self.assertIn(">obiettivo</text>", svg)
        self.assertIn("Obiettivo tattico", svg)


class Giro33Test(unittest.TestCase):
    def test_gli_incantatori_sono_arcani_o_sacerdoti(self):
        for testo, ruolo in (("Doom Hand Warpriests (Chierici)", "sacerdote"), ("Shamani Draconici (Adepti)", "sacerdote"),
                             ("Doom Hand Warpriests e Shamani Draconici (chierici e adepti)", "sacerdote"),
                             ("Adepti", "sacerdote"), ("War Adepts (Incantatori)", "incantatore"),
                             ("Stregoni della Mano Rossa", "incantatore")):
            with self.subTest(testo=testo):
                self.assertEqual(R._ruolo_nemico(testo), ruolo)
        self.assertEqual(R._ruolo_nemico("Maghi/Chierici residui"), "misto")
        g = _griglia(["🟡🟡"], ["@mark 1 ; A1 ; Maghi/Chierici residui"])
        svg = R.render_svg(g, "p.md")
        pedina = re.search(r'data-ruolo="misto" data-pedina="🟡"><polygon[^>]*fill="([^"]+)"', svg)
        self.assertEqual(pedina[1], R.SYMBOLS["🔴"]["fill"])     # rombo dell'orda
        self.assertNotEqual(R._SAGOME["sacerdote"], R._SAGOME["incantatore"])
        self.assertEqual(R._VOCI_NEMICI["sacerdote"], "Sacerdote (simbolo sacro)")
        self.assertEqual(R._VOCI_NEMICI["incantatore"], "Incantatore arcano (fiamma)")
        self.assertFalse({"chierico", "sciamano"} & set(R._VOCI_NEMICI))

    def test_il_capo_nominato_e_grande_col_nome(self):
        for testo, nome in (("Gorthak il Trifronte + ariete", "Gorthak"),
                            ("Generale Grimjaw + 4 Orog (Comandante)", "Grimjaw"), ("Krusk lo Sfonda-Cancelli", "Krusk")):
            with self.subTest(testo=testo):
                svg = R.render_svg(_griglia(["⬜⬜⬜", "⬜⚫⬜", "⬜⬜⬜"], [f"@mark 1 ; B2 ; {testo}"]), "p.md")
                self.assertIn(f'<g class="generale" data-nome="{nome}"', svg)
                self.assertIn(f">{nome}</text>", svg)

    def test_le_quote_tingono_l_area_con_un_tratto_per_altezza(self):
        note = ["@fascia 1-2 ; 100 m ; cortile interno", "@fascia 3-4 ; 80 m ; cortile esterno"]
        for tema in ("pergamena", "pianta"):
            with self.subTest(tema=tema):
                svg = R.render_svg(_griglia(["⬜⬜⬜"] * 4, note), "p.md", tema=tema)
                aree = re.findall(r'<rect class="area-quota" data-quota="([^"]+)"[^>]*stroke="([^"]+)"'
                                  r'[^>]*stroke-dasharray="([^"]*)"', svg)
                self.assertEqual([a[0] for a in aree], ["100 m", "80 m"])
                self.assertNotEqual(aree[0][1], aree[1][1])
                self.assertNotEqual(aree[0][2], aree[1][2])
                self.assertIn("Terreno a 100 m", svg)
                self.assertIn("Terreno a 80 m", svg)


class TagliaDeiSegniTest(unittest.TestCase):
    """Il segno è grande quanto la creatura della scheda, sulla scala della mappa."""

    @staticmethod
    def _raggio(svg, ruolo):
        punti = re.search(rf'data-ruolo="{ruolo}" data-pedina="."><polygon points="([^"]+)"', svg)[1]
        xs = [float(p.split(",")[0]) for p in punti.split()]
        return (max(xs) - min(xs)) / 2

    def _svg(self, scala, testo, righe=("⬜⬜⬜⬜⬜", "⬜🔴⬜⬜⬜", "⬜⬜⬜⬜⬜")):
        g = _griglia(list(righe), [f"@mark 1 ; B2 ; {testo}"])
        g["scale_m"] = scala
        return R.render_svg(g, "p.md")

    def test_grande_e_enorme_sono_piu_grandi_di_media(self):
        for scala in (1.5, 3.0):
            with self.subTest(scala=scala):
                media = self._raggio(self._svg(scala, "Bugbear"), "bugbear")
                grande = self._raggio(self._svg(scala, "Giganti delle Colline"), "gigante")
                enorme = self._raggio(self._svg(scala, "Fauci di Palude (Drago Nero Vecchio)"), "drago")
                self.assertGreater(grande, media * 1.25)
                self.assertGreater(enorme, grande * 1.25)
        media = self._raggio(self._svg(1.5, "Bugbear"), "bugbear")
        self.assertAlmostEqual(self._raggio(self._svg(1.5, "Ettin"), "ettin") / media, 2, delta=0.1)

    def test_un_drago_di_quattro_caselle_e_uno_solo(self):
        g = _griglia(["🟣🟣⬜", "🟣🟣⬜"], ["@mark 1 ; A1 ; Fauci di Palude (Drago Nero Vecchio)"])
        svg = R.render_svg(g, "p.md", parte="mappa", stampa=True)
        self.assertEqual(svg.count('data-ruolo="drago" data-pedina="🟣"'), 1)

    def test_il_nome_del_capo_non_copre_la_schiera_che_ha_sotto(self):
        def y(righe):
            g = _griglia(righe, ["@mark 1 ; B2 ; Generale Grimjaw"])
            svg = R.render_svg(g, "p.md")
            targa = float(re.search(r'<text x="[\d.]+" y="([\d.]+)"[^>]*>Grimjaw</text>', svg)[1])
            rombo = re.search(r'<g class="generale"[^>]*><polygon points="([^"]+)"', svg)[1]
            return targa, sum(float(p.split(",")[1]) for p in rombo.split()) / 4
        targa, centro = y(["⬜⬜⬜", "⬜⚫⬜", "⬜⬜⬜"])
        self.assertGreater(targa, centro)
        targa, centro = y(["⬜⬜⬜", "⬜⚫⬜", "⬜🔴⬜"])
        self.assertLess(targa, centro)

    def test_la_legenda_dice_la_taglia(self):
        self.assertIn("Gigante (clava) · Grande", self._svg(3.0, "Giganti delle Colline"))
        self.assertIn("Drago (testa di drago) · Enorme", self._svg(3.0, "Fauci di Palude (Drago Nero Vecchio)"))
        self.assertNotIn("Bugbear (pugnale) ·", self._svg(3.0, "Bugbear"))


class PregenTest(unittest.TestCase):
    def test_i_sei_pregen_hanno_il_segnalino_dorato_dal_nome(self):
        nomi = ("Borin", "Dara", "Harbek", "Nala", "Ragnhild", "Yrsa")
        self.assertEqual([R._sigla_eroe(f"{n} sul bastione") for n in nomi], ["BG", "DO", "HR", "NC", "RG", "YR"])


class Giro35Test(unittest.TestCase):
    def test_un_nome_di_contrada_non_e_un_mostro(self):
        self.assertEqual(R._ruolo_nemico("Torre · Drago · Ombre · Corno (1d6 per giro)"), "")
        self.assertEqual(R._ruolo_nemico("Fauci di Palude (Drago Nero Vecchio)"), "drago")

    def test_le_schiere_dell_orda_hanno_sempre_il_nome(self):
        svg = R.render_svg(_griglia(["⬜⬜⬜⬜⬜⬜", "🔴🔴🔴🔴🔴🔴", "⬜⬜⬜⬜⬜⬜"], ["@mark 1 ; A2 ; Worg Riders"]), "p.md")
        self.assertIn(">Worg Riders ×6</text>", svg)

    def test_80_e_100_metri_si_distinguono_in_grigio(self):
        def grigio(c):
            return sum(int(c[i:i + 2], 16) * k for i, k in ((1, .299), (3, .587), (5, .114))) / 255
        (a, ta), (b, tb) = R._stile_quota("80 m"), R._stile_quota("100 m")
        self.assertGreater(abs(grigio(a) - grigio(b)), 0.3)
        self.assertNotEqual(ta, tb)
        svg = R.render_svg(_griglia(["⬜⬜⬜"] * 4, ["@fascia 1-2 ; 100 m ; alto", "@fascia 3-4 ; 80 m ; basso"]), "p.md")
        self.assertEqual(len(re.findall(r'class="riga-quota"[^>]*stroke-dasharray="14 7"', svg)), 2)

    def test_il_gruppo_di_arcani_e_sacerdoti_ha_i_due_segni(self):
        svg = R.render_svg(_griglia(["🟡🟡"], ["@mark 1 ; A1 ; Maghi/Chierici residui"]), "p.md")
        misto = re.search(r'<g class="ruolo" data-ruolo="misto".*?</g>', svg, re.DOTALL)[0]
        self.assertEqual(misto.count("sagoma "), 2)
        self.assertIn("sagoma sacerdote", misto)
        self.assertIn("sagoma incantatore", misto)


class PortaTest(unittest.TestCase):
    def test_la_porta_ferrata_sta_nel_muro_sul_lato_detto(self):
        svg = R.render_svg(_griglia(["⬜⬜"], ["@porta B1 ; N"]), "p.md")
        x, y, w, h = map(float, re.search(
            r'<g class="porta-ferrata-muro" data-lato="N"><rect x="([\d.]+)" y="([\d.]+)" '
            r'width="([\d.]+)" height="([\d.]+)"', svg).groups())
        self.assertEqual((w, h), (18, 10))
        self.assertEqual(x, R.MARGIN + 28 + 5)
        self.assertEqual(R.parse_annotations(["@porta B1 ; Z"])["porte"], [])

    def test_la_porta_c_e_anche_nella_pianta(self):
        svg = R.render_svg(_griglia(["⬜⬜"], ["@porta B1 ; N"]), "p.md", tema="pianta")
        self.assertIn('class="porta-ferrata-muro"', svg)


class Giro39Test(unittest.TestCase):
    """R-346: le schiere piccole si compattano attorno al centro dell'area."""

    def _svg(self, righe, note):
        g = _griglia(righe, note)
        g["scale_m"] = 3.0
        return R.render_svg(g, "t.md")

    def _pezzi(self, svg):
        return [(float(x), float(y), float(w)) for x, y, w in
                re.findall(r'<rect class="impronta" x="([\d.]+)" y="([\d.]+)" width="([\d.]+)"', svg)]

    def _estremi(self, pezzi):
        return (min(x for x, _, _ in pezzi), max(x + w for x, _, w in pezzi),
                min(y for _, y, _ in pezzi), max(y + w for _, y, w in pezzi))

    def test_i_pezzi_stanno_vicini_e_il_centro_resta(self):
        righe = ["⬜" * 36] * 4
        righe[1] = righe[2] = "🟡" * 36
        for ruolo, n, lato in (("incantatore", 20, 1), ("sacerdote", 10, 1), ("gigante", 8, 2), ("ettin", 2, 2)):
            pezzi = self._pezzi(self._svg(righe, [f"@forze A2-AJ3 ; {n} {ruolo}"]))
            self.assertEqual(len(pezzi), n, ruolo)
            x0, x1, y0, y1 = self._estremi(pezzi)
            area = 36 * R.CELL
            self.assertLess(x1 - x0, area / 4, ruolo)
            centro = sum(self._estremi(self._pezzi(self._svg(righe, ["@forze A2-AJ3 ; 144 orco"])))[:2]) / 2
            self.assertAlmostEqual((x0 + x1) / 2, centro, delta=R.CELL, msg=ruolo)
            caselle = {(round(x / (R.CELL / 2)) + i, round(y / (R.CELL / 2)) + j) for x, y, w in pezzi
                       for i in range(lato) for j in range(lato)}
            self.assertEqual(len(caselle), n * lato * lato, ruolo)

    def test_il_contorno_stringe_sui_pezzi(self):
        righe = ["⬜" * 36, "🟡" * 36, "⬜" * 36]
        svg = self._svg(righe, ["@forze A2-AJ2 ; 10 sacerdote"])
        larghi = [float(w) for w in re.findall(r'<rect x="[\d.]+" y="[\d.]+" width="([\d.]+)" height="[\d.]+" rx="9"', svg)]
        self.assertTrue(larghi)
        self.assertLess(max(larghi), 8 * R.CELL)

    def test_la_fanteria_tiene_il_suo_fronte(self):
        x0, x1, _, _ = self._estremi(self._pezzi(self._svg(["⬜" * 36, "🔴" * 36, "⬜" * 36],
                                                           ["@forze A2-AJ2 ; 30 orco"])))
        self.assertGreater(x1 - x0, 30 * R.CELL)


class SoffioAQuadrettiTest(unittest.TestCase):
    """R-346: un soffio dato a quadretti (cono inclinato) disegna solo quelli, sopra il portone."""

    NOTE = ["@zone A1-B1 ; Cono del soffio, 18 m: acido",
            "@soffio B4-C4 ; A1-B2 ; E1-E1"]

    def setUp(self):
        self.svg = R.render_svg(_griglia(["⬜⬜⬜⬜⬜"] * 4, self.NOTE), "p.md")
        self.cono = self.svg[self.svg.index('class="cono"'):].split("</g></g>")[0]

    def test_solo_i_quadretti_dati(self):
        self.assertIn('data-quadretti="5"', self.cono)
        d = re.search(r'<path d="([^"]+)" fill="url\(#pat_acido\)"', self.cono)[1]
        self.assertEqual(d.count("M"), 5)

    def test_niente_quarto_di_cerchio(self):
        self.assertNotIn('class="arco"', self.cono)
        self.assertNotRegex(self.cono, r'd="M[\d. -]+L[\d. -]+A')

    def test_la_bocca_sta_fra_le_due_caselle(self):
        x, y = map(float, re.search(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="6"', self.cono).groups())
        ox, oy = x - 2 * R.CELL, y - 3.5 * R.CELL
        self.assertEqual((ox % 1, oy % 1), (0, 0))
        self.assertIn('data-origine="2,3.5"', self.svg)


class Giro39VerificaTest(unittest.TestCase):
    """R-346: le maschere bucano dove i pezzi sono disegnati, non dove stanno le celle."""

    def setUp(self):
        righe = ["⬜" * 36, "🟡" * 36, "⬜" * 36]
        g = _griglia(righe, ["@forze A2-AJ2 ; 10 sacerdote", "@path Rotta ; C1 C3 ; #1d6fd8"])
        g["scale_m"] = 3.0
        self.svg = R.render_svg(g, "t.md")

    def _buchi(self, nome):
        maschera = re.search(rf'<mask id="{nome}".*?</mask>', self.svg, re.S)[0]
        return [tuple(map(float, m)) for m in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"', maschera)]

    def test_un_buco_per_pezzo_e_nessuno_sulle_celle_vuote(self):
        pezzi = [(float(x) + float(w) / 2, float(y) + float(w) / 2) for x, y, w in
                 re.findall(r'<rect class="impronta" x="([\d.]+)" y="([\d.]+)" width="([\d.]+)"', self.svg)]
        buchi = self._buchi("m_pedine")
        self.assertEqual(sorted((round(x, 1), round(y, 1)) for x, y, _ in buchi),
                         sorted((round(x, 1), round(y, 1)) for x, y in pezzi))

    def test_un_capo_col_seguito_dice_che_il_segno_e_uno(self):
        def scritto(mark):     # le voci vanno a capo: si rileggono i testi di seguito
            svg = R.render_svg(_griglia(["⬜⬜⬜", "⬜⚫⬜", "⬜⬜⬜"], [mark]), "t.md")
            return " ".join(" ".join(re.findall(r">([^<>]+)</t", svg)).split())
        self.assertIn("il segno è uno solo, per il capo",
                      scritto("@mark 1 ; B2 ; Generale Grimjaw + 4 Orog (Comandante)"))
        self.assertNotIn("il segno è uno solo", scritto("@mark 1 ; B2 ; Generale Grimjaw"))


class Giro40Test(unittest.TestCase):
    """Il cono di acido si distingue dal prato anche in grigio; «in volo, invisibile»."""

    def _soffio(self, testo):
        r = _vuota(8, 10)
        for rn in (7, 8, 9):            # ingombro 3x3, colonne C-E
            for c in (2, 3, 4):
                r[rn][c] = "🟣"
        return R.render_svg(_griglia(r, ["@taglia D9 ; Enorme", f"@zone B3-G4 ; {testo}"]), "t.md")

    def test_il_cono_di_acido_ha_il_suo_tratteggio_il_bordo_a_tratti_e_la_voce(self):
        svg = self._soffio("Cono del soffio, 9 m: acido")
        (_,) = _gruppi(svg, "cono")
        self.assertIn('<pattern id="pat_acido"', svg)
        self.assertIn('fill="url(#pat_acido)"', svg)
        self.assertRegex(svg, r'class="lato"[^>]*stroke-dasharray')
        self.assertIn("Soffio di acido", svg)

    def test_la_linea_di_acido_usa_lo_stesso_segno(self):
        self.assertIn('fill="url(#pat_acido)"', self._soffio("Linea del soffio, 9 m: acido"))

    def test_un_soffio_che_non_e_di_acido_resta_com_era(self):
        svg = self._soffio("Cono del soffio, 9 m: freddo")
        (_,) = _gruppi(svg, "cono")
        self.assertNotIn("pat_acido", svg)
        self.assertNotIn("Soffio di acido", svg)


class Giro41Test(unittest.TestCase):
    """Rombo nella casella, roccia al chiuso, porte rinforzate, pezzi nelle torrette,
    strisciata di acido, rotta a tratti numerati."""

    def test_il_rombo_del_nemico_non_esce_dalla_casella(self):
        svg = R._disegno_pedina("🔴", 14.0, 14.0, False)
        (punti,) = re.findall(r'<polygon points="([^"]+)" fill="url', svg)
        for x, y in (map(float, p.split(",")) for p in punti.split()):
            self.assertLessEqual(abs(x - 14) + abs(y - 14), 12.0)

    def test_al_chiuso_un_blocco_pieno_non_prende_il_tetto(self):
        righe = ["⬜" * 8] + ["⬜" + "⬛" * 6 + "⬜"] * 4 + ["⬜" * 8]
        dentro = R.render_svg(_griglia(righe, ["@tipo tattica interni"]), "t.md")
        fuori = R.render_svg(_griglia(righe, ["@tipo tattica esterno"]), "t.md")
        self.assertNotIn('class="edificio"', dentro)
        self.assertIn('class="edificio"', fuori)

    TORRETTA = ["@torretta B2-D4 ; rinforzata S ; rinforzata N", "@ruolo B3-B3 ; balestriere"]

    def _torretta(self):
        righe = ["⬜⬜⬜⬜⬜", "⬜🏰🏰🏰⬜", "⬜🔵🪜🏰⬜", "⬜🏰🚪🏰⬜", "⬜⬜⬜⬜⬜"]
        return R.render_svg(_griglia(righe, self.TORRETTA), "t.md")

    def test_la_porta_rinforzata_ha_segno_e_voce_suoi(self):
        svg = self._torretta()
        self.assertEqual(svg.count('data-tipo="rinforzata"'), 2)
        self.assertIn("Porta di legno rinforzata di ferro", svg)
        self.assertNotIn("Porta di ferro sbarrata da dentro", svg)

    def test_chi_sta_nella_torretta_si_disegna_sopra_il_suo_corpo(self):
        svg = self._torretta()
        self.assertIn('class="in-torretta"', svg)
        self.assertGreater(svg.index('class="in-torretta"'), svg.index('class="torretta-corpo"'))

    def test_la_strisciata_di_acido_prende_le_sue_caselle(self):
        svg = R.render_svg(_griglia(["⬜⬜⬜⬜⬜⬜"] * 3 + ["🏰🏰🏰🏰🏰🏰"],
                                     ["@acido A1-F4 ; Strisciata di acido"]), "t.md")
        (blocco,) = re.findall(r'<g class="strisciata-acido" data-caselle="(\d+)"', svg)
        self.assertEqual(int(blocco), 6)
        self.assertIn('fill="url(#pat_acido)"', svg)
        self.assertIn('class="breccia"', svg)
        self.assertIn("Strisciata di acido", svg)
        self.assertIn("Soffio di acido", svg)

    def test_la_rotta_a_tratti_porta_numero_e_quota(self):
        note = ["@tratto 4 · 37,5→24 m ; 1,5 3,3 5,1 ; #1d5fbf ; 3,3 ; Picchiata e soffio"]
        svg = R.render_svg(_griglia(["⬜⬜⬜⬜⬜⬜"] * 6, note), "t.md")
        (blocco,) = re.findall(r'<g class="tratto".*?</g>', svg, re.S)
        self.assertIn("4 · 37,5→24 m", blocco)
        self.assertIn("<polygon", blocco)
        self.assertIn("Picchiata e soffio", svg)

    def test_il_segno_invisibile_non_esiste_piu(self):
        self.assertFalse(hasattr(R, "_disegno_invisibile"))

    def test_in_elenco_ogni_testo_ha_il_suo_segno(self):
        note = ["@tratto 1 · prova ; 1,1 3,3 ; #1d5fbf ; 3,3 ; Testo della rotta",
                "@zone A5-B5 ; Testo della zona lungo abbastanza"]
        ann = R.parse_annotations(note)
        testi = R._testi_indicazioni(ann)
        self.assertLess(next(i for i, v in enumerate(testi) if "rotta" in v),
                        next(i for i, v in enumerate(testi) if "zona" in v))
