"""R-398: la progressione delle classi di prestigio epiche contro `epic/epic-prestige-classes.md`.

La fonte ha 22 intestazioni «##», di cui una («Epic Prestige Classes») apre una sezione: le classi sono 21,
12 progressioni oltre il 10° livello e 9 classi di prestigio solo epiche.
"""
from __future__ import annotations

import html
import re
import sys
import tomllib
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_epico_oggetti import cache_srd, epico

ROOT = Path(__file__).resolve().parents[2]
DATI = ROOT / "sistemi" / "dnd35" / "dati"
EPICHE = ("Agent Retriever", "Cosmic Descryer", "Divine Emissary", "Epic Infiltrator", "Guardian Paramount",
          "High Proselytizer", "Legendary Dreadnought", "Perfect Wight", "Union Sentinel")


def prestigio() -> dict:
    return {x["nome"]: x for x in epico().get("classi_prestigio", [])}


def toml(nome: str) -> dict:
    with open(DATI / nome, "rb") as f:
        return tomllib.load(f)


def fonte() -> "dict[str, str]":
    srd = cache_srd()
    if not srd:
        raise unittest.SkipTest("cache SRD assente (RS_SRD_CACHE)")
    pezzi = re.split(r"^## (.+?)\s*$", (srd / "epic" / "epic-prestige-classes.md").read_text(encoding="utf-8"), flags=re.M)
    return {n: c for n, c in zip(pezzi[1::2], pezzi[2::2]) if n != "Epic Prestige Classes"}


class Prestigio(unittest.TestCase):
    def test_conti(self):
        p = prestigio()
        self.assertEqual(len(p), 21)
        self.assertEqual(sorted(n for n, x in p.items() if x["tipo"] == "epica"), sorted(EPICHE))

    def test_tabelle_lette_a_mano(self):
        p = prestigio()
        a = p["Epic Arcane Archer"]
        self.assertEqual((a["dado_vita"], a["punti_abilita"], a["talento_bonus_ogni"], a["talento_bonus_primo"]), (8, 4, 4, 14))
        self.assertEqual(a["righe"][0], ["11th", "Enchant arrow +6"])
        g = p["Guardian Paramount"]
        self.assertEqual((g["dado_vita"], g["punti_abilita"], g["talento_bonus_ogni"], g["talento_bonus_primo"]), (10, 4, 3, 1))
        self.assertEqual(p["Divine Emissary"]["talento_bonus_ogni"], 10)
        self.assertNotIn("talento_bonus_ogni", p["Union Sentinel"])

    def test_la_fonte_che_si_contraddice_si_dichiara(self):
        p = prestigio()
        self.assertEqual({n for n, x in p.items() if "discorde" in x}, {"Epic Arcane Trickster", "Epic Shadowdancer", "Epic Dwarven Defender"})
        self.assertNotIn("talento_bonus_primo", p["Epic Shadowdancer"])

    def test_le_errata_dell_elh_stanno_sopra_la_copia_srd(self):
        p = prestigio()
        d = p["Epic Dwarven Defender"]
        self.assertEqual(d["colonne"], ["Level", "AC Bonus", "Special"])
        self.assertEqual([r[1] for r in d["righe"]], ["+4", "+4", "+5", "+5", "+5", "+6", "+6", "+6", "+7", "+7"])
        self.assertEqual([r[0] for r in d["righe"] if "bonus feat" in r[2].lower()], ["13th", "16th", "19th"])
        self.assertNotIn("talento_bonus_primo", d)
        ombre = [r[1] for r in p["Epic Shadowdancer"]["righe"] if "HD each" in r[1]]
        self.assertEqual([re.search(r"of (\d+) HD", t).group(1) for t in ombre], ["9", "11", "13"])

    def test_i_talenti_uniti_dalla_fonte_sono_due(self):
        t = prestigio().get("Epic Arcane Trickster", {}).get("talenti_bonus", [])
        self.assertIn("Automatic Silent Spell", t)
        self.assertIn("Automatic Still Spell", t)

    def test_dado_vita_punti_e_tabella_di_ogni_classe_sono_quelli_della_fonte(self):
        blocchi, p = fonte(), prestigio()
        self.assertEqual(set(p), set(blocchi))
        for nome, testo in blocchi.items():
            with self.subTest(nome):
                self.assertEqual(p[nome]["dado_vita"], int(re.search(r"\*\*Hit Die:\*\* d(\d+)", testo).group(1)))
                punti = re.search(r"\*\*Skill Points at Each (?:Additional )?Level:\*\* (\d+)", testo)
                self.assertEqual(p[nome]["punti_abilita"], int(punti.group(1)))
                tab = re.search(r"<table.*?</table>", testo, re.S).group(0)
                celle = [html.unescape(re.sub(r"<[^>]+>", "", c)) for c in re.findall(r"<td[^>]*>(.*?)</td>", tab, re.S)]
                # la Table 1-18 delle errata aggiunge una colonna: i livelli restano quelli della copia SRD
                colonne = len(re.findall(r"<th[^>]*>", tab))
                self.assertEqual([r[0] for r in p[nome]["righe"]], celle[::colonne])
                if nome != "Epic Dwarven Defender":
                    self.assertEqual(sum(len(r) for r in p[nome]["righe"]), len(celle))


class DatiGiaNelRepo(unittest.TestCase):
    """I numeri che il repo aveva già per queste classi (ranghi per livello, dado vita) restano quelli della fonte."""

    def test_punti_abilita_dei_gradi(self):
        punti = toml("gradi.toml")["classi"]
        for nome, x in prestigio().items():
            self.assertEqual(punti[nome.lower()], x["punti_abilita"], nome)

    def test_dado_vita_e_punti_delle_classi_dei_manuali(self):
        classi = toml("classi_manuali.toml")["classi_manuali"]
        for nome in EPICHE:
            x = prestigio().get(nome)
            self.assertTrue(x, nome)
            c = classi[nome.lower()]
            self.assertEqual((c["dv"], c["punti"]), (x["dado_vita"], x["punti_abilita"]), nome)


if __name__ == "__main__":
    unittest.main()
