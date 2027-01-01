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


class ProvenienzaPerClasse(_ConScheda):
    """Rilievi sulla PR 1194: la provenienza si guarda per classe, non solo per nome."""

    def _giudica(self, riga: str, classe: str):
        return V.incantesimi(self._scheda(f"{classe} 12\n\n**Incantesimi preparati** ({classe})\n{riga}\n", "p.md"))

    def test_un_livello_del_sito_non_accusa_anche_se_il_nome_sta_in_una_lista_vecchia(self):
        # Ancient Knowledge: PCGen lo ha per altre classi, per lo spellthief lo scrive solo il sito
        viol, nv = self._giudica("- 0°: *Ancient Knowledge*", "Spellthief")
        self.assertEqual(viol, [])
        self.assertTrue(any(x["regola"] == "incantesimo.livello" and MOTIVO in x["testo"] for x in nv), nv)
    def test_una_classe_che_ha_il_livello_da_una_fonte_buona_non_lascia_zittire(self):
        # classi combinate: spellthief lo ha dal solo sito, artificer da PCGen
        self.assertTrue(V._dal_sito("dnd35", ["spellthief"], "ancient knowledge"))
        self.assertFalse(V._dal_sito("dnd35", ["spellthief", "artificer"], "ancient knowledge"))

    def test_nessuna_coppia_dal_sito_per_una_lista_che_non_la_eredita(self):
        liste = V._liste("dnd35")[0]
        self.assertEqual([p for p in V._coppie_dal_sito("dnd35") if p[1] not in liste.get(p[0], {})], [])


if __name__ == "__main__":
    unittest.main()
