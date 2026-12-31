"""R-292 lotto 11: il 3.5 oltre l'SRD misurato per manuale (l'indice per nome non e' raggiungibile dal container)."""
from __future__ import annotations

import importlib.util
import os
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CARTELLA = ROOT / "plans" / "esperimenti" / "r292-oltre-srd"


def _misura():
    spec = importlib.util.spec_from_file_location("misura_35_oltre_srd", CARTELLA / "misura_35_oltre_srd.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _commesso():
    with open(CARTELLA / "misura.toml", "rb") as f:
        return tomllib.load(f)


class Misura(unittest.TestCase):
    def test_le_cinque_edizioni_e_i_conti_tornano(self):
        d = _commesso()
        self.assertEqual(set(d), {"core-35--1", "supplementals-35--5", "eberron-35--3", "forgotten-realms-35--4", "dragonlance--9"})
        for slug, r in d.items():
            self.assertEqual(r["libri"], r["con_dati"] + len(r["senza_dati"]), slug)
        self.assertEqual(sum(r["libri"] for r in d.values()), 91)
        self.assertEqual(d["supplementals-35--5"]["libri"], 49)

    def test_normalizzazione_dei_titoli(self):
        m = _misura()
        self.assertEqual(m.norm("3.5 Complete Arcane"), m.norm("Complete Arcane"))
        self.assertEqual(m.norm("Player&#39;s Handbook v.3.5"), m.norm("3.5 Players Handbook"))
        self.assertEqual(m.norm("Dragons of Faerûn"), "dragonsoffaerun")

    def test_pagine_sintetiche(self):
        m = _misura()
        with tempfile.TemporaryDirectory() as t:
            for slug in m.EDIZIONI:
                (Path(t) / f"{slug}.html").write_text(
                    '<table><tr><td><a href="x--1/index.html">Complete Arcane</a></td></tr>'
                    '<tr><td><a href="y--2/index.html">Libro Inesistente</a></td></tr></table>', encoding="utf-8")
            r = m.misura(Path(t))
        for slug, x in r.items():
            self.assertEqual(x["libri"], 2, slug)
            self.assertEqual(x["senza_dati"], ["Libro Inesistente"], slug)
            self.assertGreater(x["voci_nei_dati"], 0, slug)

    def test_tutte_le_pagine_dell_indice_sono_lette(self):
        m = _misura()
        riga = '<tr><td><a href="x--{n}/index.html">Libro {n}</a></td></tr>'
        with tempfile.TemporaryDirectory() as t:
            for slug in m.EDIZIONI:
                (Path(t) / f"{slug}.html").write_text("".join(riga.format(n=n) for n in (1, 2)), encoding="utf-8")
            sup = Path(t) / "supplementals-35--5.html"
            sup.write_text(sup.read_text() + '<a href="index.html?page=2" class="page">2</a><a href="index.html?page=3" class="page">3</a>', encoding="utf-8")
            (Path(t) / "supplementals-35--5.p2.html").write_text(riga.format(n=3), encoding="utf-8")
            with self.assertRaises(SystemExit):
                m.libri_sito(Path(t))
            (Path(t) / "supplementals-35--5.p3.html").write_text(riga.format(n=4), encoding="utf-8")
            self.assertEqual(m.libri_sito(Path(t))["supplementals-35--5"], ["Libro 1", "Libro 2", "Libro 3", "Libro 4"])
            # una pagina N uguale a un'altra (cache che ignora il parametro) non si conta due volte
            (Path(t) / "supplementals-35--5.p3.html").write_text(riga.format(n=3), encoding="utf-8")
            with self.assertRaises(SystemExit):
                m.libri_sito(Path(t))

    def test_finestra_di_link_e_pagina_ripetuta(self):
        m = _misura()
        riga = '<tr><td><a href="x--{n}/index.html">Libro {n}</a></td></tr>'
        link = '<a href="index.html?page={p}" class="page">{p}</a>'
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            for slug in m.EDIZIONI:
                (d / f"{slug}.html").write_text(riga.format(n=1), encoding="utf-8")
            sup = d / "supplementals-35--5.html"
            sup.write_text(riga.format(n=1) + link.format(p=2) + link.format(p=3), encoding="utf-8")
            # la pagina 2 mostra una finestra piu' avanti (page=4): la pagina 4 deve esistere
            (d / "supplementals-35--5.p2.html").write_text(riga.format(n=2) + link.format(p=4), encoding="utf-8")
            (d / "supplementals-35--5.p3.html").write_text(riga.format(n=3), encoding="utf-8")
            with self.assertRaises(SystemExit):
                m.libri_sito(d)
            (d / "supplementals-35--5.p4.html").write_text(riga.format(n=4), encoding="utf-8")
            self.assertEqual(len(m.libri_sito(d)["supplementals-35--5"]), 4)
            # una cache che ignora il parametro rende la pagina 1 al posto della 2
            (d / "supplementals-35--5.p2.html").write_text(riga.format(n=1) + link.format(p=2) + link.format(p=3), encoding="utf-8")
            with self.assertRaises(SystemExit):
                m.libri_sito(d)

    def test_il_repo_ha_voci_dei_manuali_piu_usati(self):
        c = _misura().libri_repo()
        for libro in ("Complete Warrior", "Complete Mage", "Tome of Battle"):
            self.assertGreater(c[_misura().norm(libro)], 0, libro)


class Pagine(unittest.TestCase):
    def test_misura_toml_e_quello_che_la_misura_produce(self):
        ark = os.environ.get("RS_ARK_CACHE")
        if not ark:
            self.skipTest("cache delle pagine dei manuali non impostata (RS_ARK_CACHE)")
        self.assertEqual(_misura().main([ark, "--check"]), 0)


if __name__ == "__main__":
    unittest.main()
