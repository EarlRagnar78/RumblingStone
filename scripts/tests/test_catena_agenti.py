"""La catena composta per le richieste miste (ADR-0175)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import catena_agenti as ca  # noqa: E402
import instradamento_agenti as ia  # noqa: E402

AGENTI = {p.stem for p in (ia.ROOT / ".claude" / "agents").glob("*.md")}


def _catena(prompt: str, percorsi=()) -> "list[str]":
    return ca.componi(ca.segnali(prompt, percorsi))


class TestComponi(unittest.TestCase):
    def test_nomi_esistono(self) -> None:
        usati = set(ca.PRODUTTORI) | set(ca.VERIFICATORI) | {ca.ULTIMO}
        self.assertFalse(usati - AGENTI)

    def test_misto_senza_duplicati_e_a_strati(self) -> None:
        c = _catena("riscrivi il box read-aloud e correggi lo script del master")
        self.assertEqual(len(c), len(set(c)))
        self.assertEqual(c[-1], "autore-documenti")
        ultimo_prod = max(c.index(a) for a in c if a in ca.PRODUTTORI)
        primo_ver = min(c.index(a) for a in c if a in ca.VERIFICATORI)
        self.assertLess(ultimo_prod, primo_ver)

    def test_il_master_precede_la_prosa(self) -> None:
        c = _catena("master con read-aloud")
        self.assertLess(c.index("autore-master"), c.index("autore-prosa-gioco"))

    def test_regolista_se_il_diff_tocca_il_bestiario(self) -> None:
        self.assertIn("regolista", _catena("rivedi", ["Bestiario/villain/x.md"]))

    def test_vuota_senza_lavoro(self) -> None:
        for t in ("ok", "procedi", ""):
            self.assertEqual(_catena(t), [])

    def test_solo_documento(self) -> None:
        self.assertEqual(_catena("scrivi l'ADR"), ["autore-documenti"])

    def test_ogni_vecchia_catena_e_sottoinsieme_ordinato(self) -> None:
        """Una richiesta tipica per agente: la vecchia catena (i nomi veri) è contenuta, in ordine."""
        tipiche = {
            "autore-prosa-gioco": "riscrivi il box read-aloud della forgia",
            "regolista": "potenzia lo statblock del villain",
        }
        for agente, prompt in tipiche.items():
            nuova = _catena(prompt)
            vecchia = [a for a in ia.CATENE[agente] if a in AGENTI and a != "lettore-a-freddo"]
            it = iter(nuova)
            self.assertTrue(all(a in it for a in vecchia), (agente, vecchia, nuova))

    def test_il_contesto_mostra_la_catena_composta(self) -> None:
        t = "riscrivi il box read-aloud e correggi lo script"
        self.assertIn("catena composta", ia.contesto(ia.scegli(t), t))


class TestMisuraOro(unittest.TestCase):
    def test_catena_attesa_valida_e_misura_non_peggiora(self) -> None:
        import json
        oro = json.loads((ia.ROOT / "plans" / "instradamento" / "agenti-oro.json").read_text("utf-8"))
        for c in oro["casi"]:
            for a in c.get("catena_attesa", []):
                self.assertIn(a, AGENTI)
        esatte, tot, jac = ca.misura(oro["casi"])
        self.assertEqual(tot, 6)
        self.assertGreaterEqual(esatte, 2)
        self.assertGreaterEqual(jac, 0.60)

    def test_il_caso_misto_della_sessione_di_novembre(self) -> None:
        import json
        oro = json.loads((ia.ROOT / "plans" / "instradamento" / "agenti-oro.json").read_text("utf-8"))
        caso = next(c for c in oro["casi"] if c.get("catena_attesa") and len(c["catena_attesa"]) > 5)
        got = ca.componi(ca.segnali(caso["testo"]))
        self.assertTrue({"art-director", "impaginatore", "lettore-a-freddo"} <= set(got))


class TestPercorsiVeri(unittest.TestCase):
    def test_master_e_mappe_dai_percorsi_del_repo(self):
        sig = ca.segnali("", ["07_il Portale Della Forgia Eterna/ARC07-DEF-1-X.md",
                                         "07_il Portale Della Forgia Eterna/Mappe/a.json"])
        self.assertIn("master", sig)
        self.assertIn("mappa", sig)

    def test_memoria_generata_non_e_un_segnale(self):
        self.assertNotIn("memoria", ca.segnali("", ["MEMORIA.md"]))


if __name__ == "__main__":
    unittest.main()
