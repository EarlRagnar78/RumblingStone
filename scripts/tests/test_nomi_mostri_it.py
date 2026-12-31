"""Nomi italiani dei mostri 3.5 (R-435): ogni coppia di lessico_it_35.tsv è univoca e dichiara la fonte.

Il lato italiano viene da un elenco amatoriale (2004, con voci 3.0), il lato inglese da un indice amatoriale
(Crystal Keep). Il testo dei PDF non sta nel repo: qui si controllano solo nomi, tipo, pagina e fonte.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
TSV = RADICE / "scripts" / "lessico_it_35.tsv"
SRD_MOSTRI = Path.home() / ".cache" / "rumblingstone" / "srd" / "srd-v3.5-md-c7f30a0ce11a" / "monsters"
FONTE_IT = "elenco amatoriale"
FONTE_EN = "Crystal Keep"


def righe_mostri() -> list[dict]:
    """Le righe tipo «mostro» del tsv, con le quattro colonne."""
    out = []
    for riga in TSV.read_text(encoding="utf-8").splitlines():
        if riga.startswith("#") or riga.startswith("italiano\t") or "\t" not in riga:
            continue
        cols = riga.split("\t")
        if len(cols) == 4 and cols[2] == "mostro":
            out.append({"it": cols[0], "srd35": cols[1], "tipo": cols[2], "abb": cols[3]})
    return out


class NomiMostriItaliani(unittest.TestCase):
    def setUp(self) -> None:
        self.righe = righe_mostri()
        self.nuove = [r for r in self.righe if FONTE_EN in r["abb"]]

    def test_ci_sono_coppie_da_elenco_e_indice(self) -> None:
        # Criterio: il lotto abbina per GS, tipo e taglia, e la prova del 30/12 ne dà 66 univoche.
        self.assertGreaterEqual(len(self.nuove), 60)

    def test_ogni_coppia_nuova_dichiara_la_fonte_e_il_nome_non_ufficiale(self) -> None:
        for r in self.nuove:
            with self.subTest(riga=r["it"]):
                self.assertIn(FONTE_IT, r["abb"])
                self.assertIn("nome non ufficiale", r["abb"])
                self.assertRegex(r["abb"], r"MM p\d{3}")

    def test_i_nomi_italiani_non_si_ripetono(self) -> None:
        chiavi = [r["it"].lower() for r in self.righe]
        doppi = {c for c in chiavi if chiavi.count(c) > 1}
        self.assertEqual(doppi, set())

    def test_nessun_inglese_si_ripete_fra_le_coppie_nuove(self) -> None:
        inglesi = [r["srd35"] for r in self.nuove]
        self.assertEqual(len(inglesi), len(set(inglesi)))

    def test_il_nome_inglese_e_nell_srd_quando_la_cache_c_e(self) -> None:
        if not SRD_MOSTRI.is_dir():
            self.skipTest("cache SRD 3.5 assente: il riscontro si fa con riscontro_srd.py")
        testo = "\n".join(p.read_text(encoding="utf-8") for p in SRD_MOSTRI.glob("*.md"))
        for r in self.nuove:
            with self.subTest(riga=r["srd35"]):
                self.assertIn(r["srd35"], testo)

    def test_le_coppie_nuove_non_duplicano_quelle_gia_presenti(self) -> None:
        gia = {r["it"].lower() for r in self.righe if FONTE_EN not in r["abb"]}
        self.assertEqual({r["it"].lower() for r in self.nuove} & gia, set())

    def test_nessun_mostro_nuovo_ha_gia_un_nome_italiano(self) -> None:
        # Un mostro che il lessico nomina già (da un'altra fonte) non riceve un secondo nome.
        gia = {r["srd35"].lower() for r in self.righe if FONTE_EN not in r["abb"]}
        self.assertEqual({r["srd35"].lower() for r in self.nuove} & gia, set())


if __name__ == "__main__":
    unittest.main()
