"""La sesta regola d'oro, provata all'indietro.

Un cancello che non si e' mai visto bocciare non e' un cancello: e' una
speranza con un exit code. Queste prove lo fanno bocciare apposta, e poi
verificano che i quattro passi non siano vuoti sul repo vero.

⚠️ `unittest`, non funzioni nude: la CI gira `python -m unittest discover`, che
importa il modulo ma **non esegue** una funzione fuori da una TestCase. La
prima stesura era fatta di funzioni nude e in CI girava a vuoto — lo stesso
difetto silenzioso che questa regola esiste per prevenire.
"""
from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FASE1 = ROOT / "scripts" / "fase1.py"


class TestFase1(unittest.TestCase):

    def corri(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(FASE1), *args],
                              capture_output=True, text=True, cwd=ROOT)

    def test_su_un_file_vivo_esce_zero(self):
        r = self.corri("--check", "plans/INDEX.md")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_su_un_archivio_dichiarato_morde(self):
        """Il difetto vero del 2026-09-20: nove box contati dentro uno snapshot."""
        snap = next(ROOT.rglob("_SNAPSHOT-STORICO.md"), None)
        self.assertIsNotNone(snap, "il repo non ha piu' nessuno snapshot dichiarato")
        bersaglio = next(f for f in sorted(snap.parent.glob("*.md"))
                         if f.name != "_SNAPSHOT-STORICO.md")
        r = self.corri("--check", str(bersaglio.relative_to(ROOT)))
        self.assertEqual(r.returncode, 1, "un archivio dichiarato deve far uscire 1")
        self.assertIn("archivi dichiarati", r.stdout)

    def test_il_tetto_taglia_gli_elenchi_per_bersaglio(self):
        """R-117, terzo lotto: con molti bersagli l'uscita non cresce senza fine."""
        r = self.corri("07_*/*.md")
        righe = [x for x in r.stdout.splitlines() if x.startswith(("    📜", "    ⛔", "    🌿"))]
        tutte = [x for x in self.corri("--limite", "0", "07_*/*.md").stdout.splitlines()
                 if x.startswith(("    📜", "    ⛔", "    🌿"))]
        self.assertLessEqual(len(righe), 3 * 8, r.stdout)
        self.assertGreater(len(tutte), len(righe), "con --limite 0 si vede tutto")
        self.assertIn("--limite 0", r.stdout, "il taglio si dichiara")
        # un archivio si nomina sempre: chi legge non deve modificarlo per un elenco corto
        archivi = [x for x in tutte if x.startswith("    ⛔")]
        self.assertGreater(len(archivi), 1)
        stretta = self.corri("--limite", "1", "07_*/*.md").stdout.splitlines()
        self.assertEqual([x for x in stretta if x.startswith("    ⛔")], archivi)

    def test_il_tetto_non_nasconde_un_archivio_a_check(self):
        snap = next(ROOT.rglob("_SNAPSHOT-STORICO.md"))
        bersaglio = next(f for f in sorted(snap.parent.glob("*.md"))
                         if f.name != "_SNAPSHOT-STORICO.md")
        vivi = [str(p.relative_to(ROOT)) for p in sorted((ROOT / "plans").glob("PIANO-*.md"))[:5]]
        r = self.corri("--check", "--limite", "1", *vivi, str(bersaglio.relative_to(ROOT)))
        self.assertEqual(r.returncode, 1, r.stdout)

    def test_limite_negativo_esce_due(self):
        self.assertEqual(self.corri("--limite", "-1", "plans/INDEX.md").returncode, 2)


    def test_un_modello_che_non_pesca_niente_e_rumoroso(self):
        """La lezione di `misura_craft.espandi`: uno zero muto e' peggio di un errore."""
        r = self.corri("cartella-che-non-esiste/**/*.md")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("non pesca niente", r.stdout + r.stderr)

    def test_i_quattro_passi_ci_sono_tutti(self):
        r = self.corri("plans/INDEX.md")
        for passo in ("1 · IL REGISTRO DELLE NORME",
                      "2 · L'ALGORITMO A STRATI",
                      "3 · I DATI CHE IL REPO GIA' POSSIEDE",
                      "4 · LE MISURE DI OGGI"):
            self.assertIn(passo, r.stdout, f"passo mancante: {passo}")

    def test_nessun_passo_torna_vuoto_sul_repo_vero(self):
        """Un passo vuoto e' un bersaglio che nessun dato del repo conosce."""
        r = self.corri("07_il Portale Della Forgia Eterna/ARC07-DEF-4-*.md")
        self.assertIn("con un misuratore vero", r.stdout)
        self.assertIn("Nomi propri della campagna: **3", r.stdout,
                      "il registro dei nomi si e' svuotato")
        self.assertIn("box read-aloud", r.stdout)
        self.assertIn("L0 · CANONE", r.stdout)

    def test_le_tre_fonti_della_misura_portano_il_loro_stato(self):
        """Lo stato e' letto dal filesystem, non scritto in prosa.

        🔎 Questa prova si e' aggiornata da sola il 2026-09-21, ed e' il punto:
        cercava «🔵 pianificato, NON esiste» perche' `punteggio_mqm.py` non
        c'era, e ha cominciato a fallire **il giorno in cui e' stato scritto**.
        Ora verifica l'invariante vera: ogni fonte porta uno stato, e lo stato
        corrisponde all'esistenza del file che la prova.
        """
        r = self.corri("plans/INDEX.md")
        self.assertIn("Le tre fonti della misura", r.stdout)
        sys.path.insert(0, str(ROOT / "scripts"))
        import fase1

        for _descrizione, prova, _dove in fase1.FONTI_DELLA_MISURA:
            atteso = "🟢 in vigore" if (ROOT / prova).exists() else "🔵 pianificato"
            self.assertIn(atteso, r.stdout,
                          f"{prova}: lo stato stampato non corrisponde al filesystem")

    def test_riconosce_il_registro_di_chi_legge(self):
        """ADR-0035: un bersaglio misto dichiara che sono due lotti, non uno."""
        r = self.corri("plans/INDEX.md",
                       "07_il Portale Della Forgia Eterna/ARC07-DEF-4-*.md")
        self.assertIn("parlano al TAVOLO", r.stdout)
        self.assertIn("parlano al REPO", r.stdout)
        self.assertIn("due lotti", r.stdout)

    def test_la_sesta_regola_nomina_un_comando_che_esiste(self):
        """ADR-0053 applicata ad `AGENTS.md`: un rimando inventato e' un difetto."""
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("scripts/fase1.py", agents,
                      "la sesta regola non nomina il suo comando")
        self.assertTrue(FASE1.exists())


class TestRamiAccanto(unittest.TestCase):
    """Lotto 4i-2: il lavoro rimasto nei rami, mostrato prima di riscriverlo."""

    def _esegui(self, trovati: dict, registro: dict, bersaglio: str) -> str:
        import io
        from contextlib import redirect_stdout
        from unittest import mock
        sys.path.insert(0, str(ROOT / "scripts"))
        import contenuti_nei_rami as cnr
        import fase1
        buf = io.StringIO()
        # Il test non dipende dal clone vero: nei thread il clone può essere
        # shallow, e allora fase1 non misura i rami (rosso solo lì, 2026-11-19).
        with mock.patch.object(cnr, "shallow", lambda *a, **k: False), \
                mock.patch.object(cnr, "riferimenti", lambda base: ["pr/1"]), \
                mock.patch.object(cnr, "mai_arrivati", lambda base, refs: trovati), \
                mock.patch.object(cnr, "leggi_registro", lambda: registro), redirect_stdout(buf):
            fase1.rami_accanto([ROOT / bersaglio])
        return buf.getvalue()

    def test_mostra_solo_cio_che_e_ancora_aperto(self):
        trovati = {"plans/APERTO.md": ["pr/1"], "plans/CHIUSO.md": ["pr/1"],
                   "plans/SENZA.md": ["pr/1"], "altrove/X.md": ["pr/1"]}
        registro = {"rami": [], "file": [
            {"percorso": "plans/APERTO.md", "stato": "da-decidere", "dove": "D1"},
            {"percorso": "plans/CHIUSO.md", "stato": "portato", "dove": "ADR"},
            {"percorso": "altrove/X.md", "stato": "da-decidere", "dove": "D1"}]}
        out = self._esegui(trovati, registro, "plans/INDEX.md")
        self.assertIn("plans/APERTO.md", out)
        self.assertIn("plans/SENZA.md", out)
        self.assertNotIn("plans/CHIUSO.md", out, "un file con un posto chiuso e' rumore")
        self.assertNotIn("altrove/X.md", out, "non e' accanto al bersaglio")
        self.assertIn("1 senza posto, 2 in attesa del DM", out)

    def test_un_clone_senza_rami_non_e_un_errore(self):
        from unittest import mock
        sys.path.insert(0, str(ROOT / "scripts"))
        import contenuti_nei_rami as cnr
        import fase1

        def rotto(base):
            raise RuntimeError("niente rami")
        with mock.patch.object(cnr, "riferimenti", rotto), mock.patch("sys.stdout"):
            fase1.rami_accanto([ROOT / "plans/INDEX.md"])  # non solleva


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
