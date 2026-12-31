"""R-219: il dado degli attacchi naturali dalla creatura base nominata dal titolo (ADR-0126, residuo 2)."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import verifica_scheda as V  # noqa: E402

SCHEDA = """# {titolo}
**Faction**: prova | **CR**: 5

```statblocco
gs: 5
tipo: {tipo}
ca: 17
ca-dettaglio: ({ca})
pf: 40
pf-dado: {dadi}
ts: Temp +6, Rifl +2, Vol +2
attributi: For 21 Des 10 Cos 15 Int 6 Sag 10 Car 7
attacchi:
  - {attacco}
```
"""


def danno(**campi) -> "tuple[list[dict], list[dict]]":
    dati = dict(titolo="Bebilith (guardiano) [TRANSCRIBED — SRD]", tipo="Huge outsider, CE",
                ca="-2 taglia, +1 Des, +13 naturale", dadi="12d8+60", attacco="Mischia morso +17 (2d6+8)")
    dati.update(campi)
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "prova.md"
        p.write_text(SCHEDA.format(**dati), encoding="utf-8")
        return V.danno(p)


class TestDannoNaturaleDalTitolo(unittest.TestCase):
    def test_il_nome_del_titolo(self):
        self.assertEqual(V._nome_del_titolo("# Bebilith (guardiano) [SRD]\n"), "bebilith")
        self.assertEqual(V._nome_del_titolo("# Ogre Skullcrusher [TRANSCRIBED — web]\n"), "ogre skullcrusher")
        self.assertEqual(V._nome_del_titolo("# Phantom Fungus [SRD]\n"), "phantom fungus")

    def test_il_titolo_con_il_nome_della_creatura_da_la_base(self):
        viol, nv = danno()
        self.assertEqual(([x["regola"] for x in viol], [x["testo"] for x in nv]), ([], []))

    def test_un_dado_sbagliato_diventa_uno_scarto(self):
        viol, _ = danno(attacco="Mischia morso +17 (1d4+8)")
        self.assertEqual([(x["regola"], x["ha"]) for x in viol], [("numero.danno.dado", "1d4")])

    def test_un_titolo_che_contiene_il_nome_non_basta(self):
        _, nv = danno(titolo="Bebilith Skullcrusher [TRANSCRIBED — web]")
        self.assertIn("il dado viene dalla creatura", nv[0]["testo"])

    def test_la_taglia_diversa_scala_il_dado_della_base(self):
        """Bebilith è Huge: un morso Large ha il dado di un passo sotto (SRD, Improving Monsters)."""
        viol, nv = danno(tipo="Large outsider, CE")
        self.assertEqual(nv, [])
        self.assertEqual([(x["regola"], x["ha"], x["atteso"]) for x in viol][0][0], "numero.danno.dado")


class TestFormaSelvatica(unittest.TestCase):
    """La forma selvatica del druido dà il dado dell'animale (SRD 3.5, Druid, Wild Shape)."""
    FORMA = dict(titolo="Orso druidico", tipo="Large animal (forma selvatica: orso bruno), Druido 10",
                 ca="-1 taglia, +5 naturale", dadi="10d8+40")

    def test_il_dado_giusto_passa(self):
        viol, nv = danno(attacco="Mischia 2 artigli +14 (1d8+8) e morso +9 (2d6+4)", **self.FORMA)
        self.assertEqual(([x["regola"] for x in viol], nv), ([], []))

    def test_il_dado_sbagliato_e_uno_scarto(self):
        viol, _ = danno(attacco="Mischia morso +14 (1d6+8)", **self.FORMA)
        self.assertEqual([x["regola"] for x in viol], ["numero.danno.dado"])

    def test_una_forma_sconosciuta_resta_non_verificabile(self):
        _, nv = danno(attacco="Mischia morso +14 (2d6+8)", **dict(self.FORMA, tipo="Large animal (forma selvatica: grifone rosa), Druido 10"))
        self.assertIn("il dado viene dalla creatura", nv[0]["testo"])

    def test_una_taglia_diversa_scala_il_dado(self):
        """Orso bruno Large, morso 2d6: a taglia Media il morso è 1d8 (un passo giù, SRD)."""
        forma = dict(self.FORMA, tipo="Medium animal (forma selvatica: orso bruno), Druido 10")
        viol, nv = danno(attacco="Mischia morso +14 (1d8+8)", **forma)
        self.assertEqual(([x["regola"] for x in viol], nv), ([], []))
        viol, _ = danno(attacco="Mischia morso +14 (2d6+8)", **forma)
        self.assertEqual([(x["regola"], x["atteso"]) for x in viol], [("numero.danno.dado", "1d8")])

    def test_sotto_il_livello_minimo_per_la_taglia_resta_non_verificabile(self):
        """Large dall'8° livello da druido (SRD 3.5): a Druido 7 la forma non è legale e non si legge."""
        att = "Mischia morso +14 (2d6+8)"
        _, nv = danno(attacco=att, **dict(self.FORMA, tipo="Large animal (forma selvatica: orso bruno), Druido 7"))
        self.assertTrue(nv)
        viol, nv = danno(attacco=att, **dict(self.FORMA, tipo="Large animal (forma selvatica: orso bruno), Druido 8"))
        self.assertEqual((viol, nv), ([], []))

    def test_i_dv_della_forma_non_superano_il_livello_da_druido(self):
        """Dire bear: Large, 12 DV. A Druido 8 la taglia c'è ma i dadi vita no (SRD 3.5, Wild Shape)."""
        att = "Mischia morso +14 (2d8+8)"
        _, nv = danno(attacco=att, **dict(self.FORMA, tipo="Large animal (forma selvatica: dire bear), Druido 8"))
        self.assertTrue(nv)
        viol, nv = danno(attacco=att, **dict(self.FORMA, tipo="Large animal (forma selvatica: dire bear), Druido 12"))
        self.assertEqual((viol, nv), ([], []))

    def test_senza_livello_da_druido_resta_non_verificabile(self):
        _, nv = danno(attacco="Mischia morso +14 (2d6+8)",
                      **dict(self.FORMA, tipo="Large animal (forma selvatica: orso bruno)"))
        self.assertTrue(nv)

    def test_la_forma_vince_sul_titolo_col_nome_della_creatura(self):
        viol, nv = danno(attacco="Mischia morso +14 (2d6+8)", **dict(self.FORMA, titolo="Brown Bear [SRD]"))
        self.assertEqual(([x["regola"] for x in viol], nv), ([], []))

    def test_la_forma_non_diventa_la_base_dei_dv_e_del_gs(self):
        """Il druido in forma d'orso non ha i 6 DV razziali dell'orso: solo i dadi degli attacchi si leggono."""
        import io, contextlib
        import conformita_statblocchi as C
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "prova.md"
            p.write_text(SCHEDA.format(**dict(titolo="Orso druidico", tipo=self.FORMA["tipo"], ca=self.FORMA["ca"],
                                              dadi="10d8+2d12", attacco="Mischia morso +14 (2d6+8)")), encoding="utf-8")
            testo = p.read_text(encoding="utf-8")
            with contextlib.redirect_stderr(io.StringIO()):
                sb = list(C._recinti_del_master(testo))[0]["sb"]
            self.assertIsNone(V._base_del_blocco(testo, sb, True, "dnd35", dal_titolo=True))
            self.assertIsNotNone(V._forma_selvatica(sb, "dnd35"))


SCHEDA_AVANZATA = """# Myconid Guard (guardia) [TRANSCRIBED — homebrew 3.5]
**Faction**: aberration | **CR**: 6 | **Source**: Myconid Guard, Monster Manual II (OGL, non SRD), avanzato a 8 DV e taglia Grande con Improving Monsters dell'SRD | **Status**: transcribed

```statblocco
gs: 6
tipo: {tipo}
taglia: {taglia}
ca: 12
ca-dettaglio: ({ca})
pf: 68
pf-dado: 8d8+32
ts: Temp +10, Rifl +2, Vol +4
attributi: For 22 Des 10 Cos 19 Int 11 Sag 15 Car 14
attacchi:
  - Mischia schianto +11 ({dado}+6)
```
"""


def avanzata(**campi) -> "dict[str, list[dict]]":
    """(violazioni, non verificabili) di danno e di armatura naturale per una guardia Myconid avanzata."""
    dati = dict(tipo="Large plant, 8d8+32", taglia="Grande", ca="-1 taglia, +3 naturale", dado="1d8")
    dati.update(campi)
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "prova.md"
        p.write_text(SCHEDA_AVANZATA.format(**dati), encoding="utf-8")
        vd, nd = V.danno(p)
        vc, nc = V.creatura_base(p)
    return {"viol": vd + vc, "nv": [x for x in nd + nc if x["regola"] in ("numero.danno", "numero.CA.naturale")]}


class TestAvanzataDiUnaTaglia(unittest.TestCase):
    """Medium → Large (SRD, Improving Monsters): il dado dell'attacco naturale sale di un passo, l'armatura naturale di +2."""

    def test_i_numeri_giusti_passano(self):
        r = avanzata()
        self.assertEqual(([x["regola"] for x in r["viol"]], r["nv"]), ([], []))

    def test_il_dado_della_base_non_scalato_e_uno_scarto(self):
        r = avanzata(dado="1d6")
        self.assertEqual([(x["regola"], x["atteso"], x["ha"]) for x in r["viol"]], [("numero.danno.dado", "1d8", "1d6")])

    def test_l_armatura_naturale_della_base_senza_il_passo_e_uno_scarto(self):
        r = avanzata(ca="-1 taglia, +1 naturale")
        self.assertEqual([(x["regola"], x["atteso"], x["ha"]) for x in r["viol"]], [("numero.CA.naturale", 3, 1)])

    def test_due_passi_scalano_il_dado_sulla_catena(self):
        """Medium → Huge: il dado sale di due passi lungo la catena dei dadi singoli (1d6 → 1d8 → 2d6)."""
        r = avanzata(tipo="Huge plant, 8d8+32", taglia="Enorme", ca="-2 taglia, +8 naturale", dado="2d6")
        self.assertEqual([x["regola"] for x in r["nv"]], [])
        self.assertEqual([x["regola"] for x in r["viol"] if x["regola"] == "numero.danno.dado"], [])
        r = avanzata(tipo="Huge plant, 8d8+32", taglia="Enorme", ca="-2 taglia, +8 naturale", dado="2d8")
        self.assertEqual([(x["regola"], x["atteso"]) for x in r["viol"] if x["regola"] == "numero.danno.dado"],
                         [("numero.danno.dado", "2d6")])


if __name__ == "__main__":
    unittest.main()
