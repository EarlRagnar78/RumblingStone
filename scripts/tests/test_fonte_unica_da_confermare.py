"""Decisione su R-402: un livello che viene da una fonte
secondaria sola (righe di `*_nomi.toml`) non fa una violazione."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import verifica_scheda as V  # noqa: E402

MOTIVO = "fonte secondaria unica, da confermare"


class _ConScheda(unittest.TestCase):
    def _scheda(self, testo: str, nome: str = "prova-cr5.md") -> Path:
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        p = Path(t.name) / nome
        p.write_text(testo, encoding="utf-8")
        return p


class Incantesimi(_ConScheda):
    def _giudica(self, riga: str, classe: str = "Chierico"):
        return V.incantesimi(self._scheda(f"{classe} 12\n\n**Incantesimi preparati** ({classe})\n{riga}\n", "p.md"))

    def test_un_livello_da_una_fonte_sola_non_e_una_violazione(self):
        viol, nv = self._giudica("- 2°: *Abate Dracorage*")              # di 4° per il sito
        self.assertEqual(viol, [])
        self.assertTrue(any(x["regola"] == "incantesimo.livello" and MOTIVO in x["testo"] for x in nv), nv)

    def test_fuori_lista_secondo_la_fonte_sola_non_e_una_violazione(self):
        viol, nv = self._giudica("- 4°: *Abate Dracorage*", "Bardo")
        self.assertEqual(viol, [])
        self.assertTrue(any(x["regola"] == "incantesimo.lista" and MOTIVO in x["testo"] for x in nv), nv)

    def test_un_incantesimo_dell_srd_resta_giudicato(self):
        viol, _ = self._giudica("- 1°: *colpo infuocato*")
        self.assertEqual([x["regola"] for x in viol], ["incantesimo.livello"])


if __name__ == "__main__":
    unittest.main()
