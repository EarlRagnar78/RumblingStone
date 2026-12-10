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

    def test_la_taglia_diversa_resta_dubbio(self):
        _, nv = danno(tipo="Large outsider, CE")
        self.assertTrue(nv)


if __name__ == "__main__":
    unittest.main()
