"""genera_fogli_salita: otto fogli dal codice, credito in una fascia a parte.

I pixel non si confrontano qui: dipendono dai caratteri della macchina e da
Chromium, che la CI non ha per questo script (canale unstable, ADR-0099).
"""
import io
import sys
import unittest
import xml.etree.ElementTree as ET
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import genera_fogli_salita as G  # noqa: E402


class TestFogliSalita(unittest.TestCase):
    def test_otto_fogli_validi_e_ripetibili(self):
        primi = dict(G.fogli())
        assert sorted(primi) == sorted(f"foglio{n}-{t}" for n in (1, 2, 3, 4) for t in ("giocatori", "dm"))
        assert primi == dict(G.fogli())
        for svg in primi.values():
            ET.fromstring(svg)

    def test_il_credito_sta_solo_nella_fascia(self):
        fascia = G.striscia_credito()
        ET.fromstring(fascia)
        assert G.CREDITO in fascia
        for nome in ("game-icons.net", "CC BY 3.0", "falling di sbed", "wind-slap e wolf-head di Lorc", "ricolorate"):
            assert nome in G.CREDITO
        # il foglio non si ridisegna: allungarlo ricampionerebbe tutta l'immagine
        assert all(G.CREDITO not in svg for _, svg in G.fogli())

    def test_senza_node_esce_con_uno(self):
        err = io.StringIO()
        with mock.patch.object(G.shutil, "which", lambda _: None), redirect_stderr(err):
            assert G.main([]) == 1
        assert "node" in err.getvalue()

    def test_main_passa_la_fascia_e_gli_otto_fogli_al_rasterizzatore(self):
        chiamate = []

        class Esito:
            returncode = 0

        def finto(cmd):
            chiamate.append([Path(c).name for c in cmd])
            assert all(Path(c).is_file() for c in cmd[3:])
            return Esito()

        with mock.patch.object(G.shutil, "which", lambda _: "node"), mock.patch.object(G.subprocess, "run", finto):
            assert G.main([]) == 0
            [cmd] = chiamate
            assert cmd[1] == "genera_fogli_salita.js" and cmd[3] == "credito.svg" and len(cmd) == 12
            Esito.returncode = 1
            assert G.main([]) == 1
