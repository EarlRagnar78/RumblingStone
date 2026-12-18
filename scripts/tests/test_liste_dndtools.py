"""R-214: gli incantesimi 3.5 che PCGen e l'SRD non hanno, da srd.dndtools.org.

Le prove di lettura usano pagine finte con le due forme di intestazione che il sito ha;
le prove sui dati guardano il file generato.
"""
from __future__ import annotations

import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "plans/esperimenti/incantesimi-35-2026-11-12"))

import estrai_liste_dndtools as X  # noqa: E402

DATI = REPO / "sistemi/dnd35/dati/liste_incantesimi_dndtools.toml"

PAGINA = """
<p><b><a href="#TWILIGHT LUCK" style="color:black">Twilight Luck</a></b>: luck.</p>
<p><b><a href="#JUSTICE OF THE WYRM KING" style="color:black">Abj Justice of the Wyrm King</a></b>: force.</p>
<h6><a name="TWILIGHT LUCK"></a>TWILIGHT LUCK</h6>
<p class="initial"><i>Abjuration [Good]</i></p>
<span class="stat-block"><b>Level</b>: Sanctified 1</span> <span class="stat-block"><b>Components</b>: V</span>
<h6><a id="JUSTICE OF THE WYRM KING" name="JUSTICE OF THE WYRM KING">JUSTICE OF THE WYRM KING</a></h6>
<p class="initial"><i>Abjuration</i></p>
<span class="stat-block"><b>Level</b>: Sorcerer/wizard 7</span>
<h6><a name="EVIL"></a>EVIL</h6>
"""


class TestLettura(unittest.TestCase):
    def _pagina(self, testo):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        f = Path(d.name) / "spellsx.html"
        f.write_text(testo, encoding="utf-8")
        return f

    def test_le_due_forme_di_intestazione(self):
        f = self._pagina(PAGINA)
        voci = X.leggi_pagina(f)
        self.assertEqual([v["nome"] for v in voci], ["Twilight Luck", "Justice of the Wyrm King"])
        self.assertEqual(voci[0]["scuola"], "abjuration")
        self.assertEqual(voci[0]["livelli"], "Sanctified 1")

    def test_il_refuso_del_sommario_non_entra_nel_nome(self):
        f = self._pagina(PAGINA)
        assert "Abj" not in " ".join(v["nome"] for v in X.leggi_pagina(f))

    def test_senza_scuola_o_livello_non_e_un_incantesimo(self):
        f = self._pagina('<h6><a name="EVIL"></a>EVIL</h6><p>niente</p>')
        self.assertEqual(X.leggi_pagina(f), [])


class TestLivelli(unittest.TestCase):
    def test_sigle_e_classi_unite(self):
        c, d = X.livelli_per_classe("Cleric 4, sorcerer/wizard 3, Pal 2")
        self.assertEqual(c, {"cleric": 4, "sorcerer": 3, "wizard": 3, "paladin": 2})
        self.assertEqual(d, {})

    def test_un_dominio_in_mezzo_all_elenco(self):
        c, d = X.livelli_per_classe("Cleric 4, Incarnum 4, sorcerer/wizard 4")
        self.assertEqual(d, {"incarnum": 4})
        self.assertNotIn("incarnum", c)

    def test_dominio_in_prima_posizione_se_noto(self):
        c, d = X.livelli_per_classe("Seafolk 3, cleric 2", X.DOMINI_DEI_MANUALI)
        self.assertEqual(d, {"seafolk": 3})
        self.assertEqual(c, {"cleric": 2})

    def test_punto_al_posto_della_virgola(self):
        c, _ = X.livelli_per_classe("Cleric 2. sorcerer/wizard 3")
        self.assertEqual((c["cleric"], c["wizard"]), (2, 3))

    def test_il_livello_piu_basso_vince(self):
        c, _ = X.livelli_per_classe("Wmg 3, warmage 2")
        self.assertEqual(c, {"warmage": 2})


class TestDati(unittest.TestCase):
    def test_nessun_nome_e_gia_nelle_altre_liste(self):
        d = tomllib.loads(DATI.read_text(encoding="utf-8"))
        propri = {X._chiave(n) for g in ("liste_dndtools", "domini_dndtools")
                  for livelli in d.get(g, {}).values() for voci in livelli.values() for n in voci}
        propri |= {X._chiave(n) for n in d.get("scuole_dndtools", {})}
        for f in ("liste_incantesimi.toml", "liste_incantesimi_manuali.toml"):
            altro = tomllib.loads((REPO / "sistemi/dnd35/dati" / f).read_text(encoding="utf-8"))
            noti = set()
            for g in ("liste", "liste_manuali", "domini", "domini_manuali"):
                for livelli in altro.get(g, {}).values():
                    for voci in livelli.values():
                        noti.update(X._chiave(n) for n in voci)
            self.assertEqual(propri & noti, set())

    def test_ogni_incantesimo_ha_una_scuola(self):
        d = tomllib.loads(DATI.read_text(encoding="utf-8"))
        assert len(d["scuole_dndtools"]) >= 150
        assert set(d["scuole_dndtools"].values()) <= {
            "abjuration", "conjuration", "divination", "enchantment", "evocation",
            "illusion", "necromancy", "transmutation", "universal"}

    def test_le_liste_arrivano_a_verifica_scheda(self):
        import verifica_scheda as V
        liste, domini, nomi, dai_manuali = V._liste("dnd35")
        import lessico_regole as LR
        self.assertEqual(liste["wizard"][LR.norma("Stormrunner’s Ward")], 2)
        assert LR.norma("Twilight Luck") in liste["sanctified"]
        assert LR.norma("Twilight Luck") in dai_manuali["sanctified"]

    def test_la_scuola_arriva_al_generatore(self):
        import genera_creatura as G
        import lessico_regole as LR
        self.assertEqual(G._scuole_per_nome()[LR.norma("Twilight Luck")], "abjuration")


class ManualiNonRaggiungibili(unittest.TestCase):
    """R-222: i nove manuali con la pagina in 404 sono elencati, con la seconda fonte."""

    def test_nove_manuali_e_nessuno_fra_le_pagine_lette(self):
        elenco = X.MANUALI_NON_RAGGIUNGIBILI
        self.assertEqual(len(elenco), 9)
        self.assertFalse(set(elenco) & set(X.PAGINE))

    def test_un_solo_libro_senza_seconda_fonte(self):
        senza = [k for k, (_, n) in X.MANUALI_NON_RAGGIUNGIBILI.items() if n is None]
        self.assertEqual(senza, ["fc1"])
