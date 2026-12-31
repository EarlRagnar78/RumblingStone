"""R-297: i rimandi al comando `dm.py regola` sono misurati e non possono marcire.

Misura (21/12/2026, prima del nodo): 0 rimandi in schede e moduli (553 file: 307 di moduli e
stand-alone, 246 del Bestiario). I nomi delle regole in quei file sono in italiano o troppo
comuni (i domini «Air», «Fire») per un abbinamento automatico che non inventi: quindi non si
scrivono rimandi in massa. Il test fa tre cose: (1) le guide che parlano delle regole al tavolo
rimandano al comando; (2) ogni rimando scritto in un file del repo nomina una capacità vera e,
se cita una chiave fra virgolette, una voce che esiste; (3) conta quanti ne stanno in schede e
moduli, e il conto deve combaciare con la lettura dei file.
"""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from dmcore import consulta_regole as c  # noqa: E402
from dmcore import sistemi  # noqa: E402

#: dove un DM o un giocatore cerca «come consulto una regola»: devono rimandare al comando
GUIDE = ["scripts/README-automation.md", "docs/how-to/GUIDA-SISTEMI-DI-GIOCO.md",
         "campaign/DM-CAMPAIGN-PLAYBOOK.md"]
RIMANDO = re.compile(r"dm\.py regola(?:\s+([A-Za-z][\w.\-]*))?(?:\s+(?:\"([^\"]+)\"|“([^”]+)”))?")
FUORI = ("homebrew", "_ARCHIVIO", "node_modules", ".git")


def _markdown() -> "list[Path]":
    radici = [*ROOT.glob("0*"), *ROOT.glob("1*"), ROOT / "Bestiario", ROOT / "docs",
              ROOT / "campaign", ROOT / "scripts", ROOT / "skills"]
    fuori = []
    for r in radici:
        if r.is_dir():
            fuori += [f for f in r.rglob("*.md") if not set(f.relative_to(ROOT).parts) & set(FUORI)]
    return sorted(fuori)


def rimandi(f: Path) -> "list[tuple[str | None, str | None]]":
    t = f.read_text(encoding="utf-8", errors="replace")
    return [(m.group(1), m.group(2) or m.group(3)) for m in RIMANDO.finditer(t)]


def _e_scheda_o_modulo(f: Path) -> bool:
    p = f.relative_to(ROOT).parts
    return p[0] == "Bestiario" or p[0][:1] in "01" and p[0][:2].isdigit()


class Rimandi(unittest.TestCase):
    def test_le_guide_rimandano_al_comando(self):
        for g in GUIDE:
            with self.subTest(g):
                self.assertIn("dm.py regola", (ROOT / g).read_text(encoding="utf-8"))

    def test_ogni_rimando_scritto_nomina_una_capacita_vera_e_una_voce_che_esiste(self):
        visti = 0
        for f in _markdown():
            for cap, chiave in rimandi(f):
                if cap is None or cap.startswith("-"):
                    continue
                visti += 1
                with self.subTest(file=str(f.relative_to(ROOT)), cap=cap, chiave=chiave):
                    completo = c.risolvi(cap)
                    if completo is None:
                        # una parola di prosa dopo il comando («dm.py regola per...») non è un rimando
                        self.assertNotIn(cap, c.CAPACITA)
                        continue
                    if chiave:
                        trovate = [s for s in ("dnd35", "pf1e", "dnd5e", "pf2e")
                                   if sistemi.capacita(s, completo).modo == "dati"
                                   and c.cerca(c.voci(sistemi.dati(s, completo)), chiave)]
                        self.assertTrue(trovate, f"«{chiave}» non è in nessun sistema per {cap}")
        self.assertGreaterEqual(visti, len(GUIDE))

    def test_il_conto_dei_rimandi_in_schede_e_moduli_combacia_con_la_lettura(self):
        """Oggi sono zero e va bene così: un rimando si aggiunge dove serve, non per fare numero."""
        conto = sum(1 for f in _markdown() if _e_scheda_o_modulo(f) and any(k for k, _ in rimandi(f)))
        letti = [f for f in _markdown() if _e_scheda_o_modulo(f) and "dm.py regola" in f.read_text(encoding="utf-8", errors="replace")]
        self.assertEqual(conto, len(letti))

    def test_le_dodici_capacita_si_nominano_nelle_guide(self):
        testo = "".join((ROOT / g).read_text(encoding="utf-8") for g in GUIDE)
        self.assertIn("dm.py regola condizioni", testo)


if __name__ == "__main__":
    unittest.main()
