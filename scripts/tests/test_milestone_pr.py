"""milestone_pr.py: la regola che dà una milestone a una PR (ADR-0190).

Prova solo `decidi` e `nodi_della_pr`, che sono funzioni pure: niente rete, niente `gh`.
Solo `unittest`, perché la parità dei due corridori lo chiede (test_i_test_girano_in_ci).
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import milestone_pr as m  # noqa: E402

NODI = {"R-001": "v1.2.0", "R-002": "v1.5.0", "R-003": "continuo", "R-004": "da-collocare"}


def pr(**k) -> dict:
    base = {"number": 1, "state": "closed", "merged_at": "2026-12-10T10:00:00Z", "milestone": "", "title": "x", "body": ""}
    base.update(k)
    return base


class Regola(unittest.TestCase):
    def test_gia_assegnata_non_si_tocca(self):
        self.assertEqual(m.decidi(pr(milestone="v1.2.0 · x"), NODI), (None, "già assegnata"))

    def test_unita_prima_del_23_ottobre(self):
        self.assertEqual(m.decidi(pr(merged_at="2026-10-22T23:59:00Z"), NODI)[0], "v1.0.0")

    def test_unita_il_giorno_del_tag_v110(self):
        self.assertEqual(m.decidi(pr(merged_at="2026-10-23T00:00:00Z"), NODI)[0], "v1.1.0")
        self.assertEqual(m.decidi(pr(merged_at="2026-12-05T20:00:00Z"), NODI)[0], "v1.1.0")

    def test_dopo_il_5_dicembre_vale_il_nodo(self):
        v, r = m.decidi(pr(body="Nodo: R-001\n"), NODI)
        self.assertEqual(v, "v1.2.0")

    def test_il_titolo_vale_se_il_corpo_non_ha_il_nodo(self):
        self.assertEqual(m.decidi(pr(title="R-002: qualcosa"), NODI)[0], "v1.5.0")

    def test_aperta_prende_il_nodo(self):
        self.assertEqual(m.decidi(pr(state="open", merged_at=None, body="Nodo: R-002"), NODI)[0], "v1.5.0")

    def test_continuo_e_da_collocare_si_scelgono_dal_contenuto(self):
        for n in ("R-003", "R-004"):
            self.assertEqual(m.decidi(pr(body=f"Nodo: {n}", file=["sistemi/dnd35/dati/x.toml"]), NODI)[0], "v1.2.0")

    def test_senza_nodo_o_nodo_ignoto_si_sceglie_dal_contenuto(self):
        self.assertEqual(m.decidi(pr(file=["08_La Battaglia/ARC08-DEF-3.md", "MEMORIA.md"]), NODI)[0], "v1.3.0")
        self.assertEqual(m.decidi(pr(body="Nodo: R-999", file=[".github/workflows/x.yml"]), NODI)[0], "v1.5.0")

    def test_solo_registri_di_servizio_va_in_piattaforma(self):
        v, r = m.decidi(pr(file=["MEMORIA.md", "plans/CHANGELOG.md"]), NODI)
        self.assertEqual(v, "v1.5.0")
        self.assertIn("registri", r)

    def test_unita_il_7_dicembre_senza_nodo_e_nella_linea_1_1(self):
        self.assertEqual(m.decidi(pr(merged_at="2026-12-07T08:00:00Z"), NODI)[0], "v1.1.0")
        self.assertEqual(m.decidi(pr(merged_at="2026-12-08T08:00:00Z", file=["sistemi/a.toml"]), NODI)[0], "v1.2.0")

    def test_un_nodo_nuovo_si_legge_dal_piano_del_ramo(self):
        v, _ = m.decidi(pr(state="open", merged_at=None, body="Nodo: R-777", nodi_testa={"R-777": "v1.5.0"}), NODI)
        self.assertEqual(v, "v1.5.0")

    def test_nodi_su_versioni_diverse_non_si_indovinano(self):
        v, r = m.decidi(pr(body="Nodo: R-001\nNodo: R-002\n"), NODI)
        self.assertIsNone(v)
        self.assertIn("versioni diverse", r)

    def test_chiusa_senza_unire_si_salta(self):
        self.assertEqual(m.decidi(pr(merged_at=None), NODI), (None, "chiusa senza unire"))

    def test_il_nodo_si_legge_solo_da_una_riga_sola(self):
        self.assertEqual(m.nodi_della_pr("t", "Vedi Nodo: R-001 nel testo"), [])
        self.assertEqual(m.nodi_della_pr("t", "a\nNodo: R-001\nb"), ["R-001"])


if __name__ == "__main__":
    unittest.main()
