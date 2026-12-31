"""Scaramucce A e B: il simulatore gira, dà gli stessi conti e premia le scelte buone."""
import importlib.util
from pathlib import Path

import pytest

_f = Path(__file__).parent / "scaramucce-nuove" / "sim.py"
_spec = importlib.util.spec_from_file_location("sim_scaramucce_nuove", _f)
sim = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sim)


@pytest.mark.parametrize("gioca, cfg", [(sim.gioca_a, sim.A), (sim.gioca_b, sim.G)], ids=["A", "B"])
def test_le_scelte_buone_vincono_piu_di_quelle_a_caso(gioca, cfg):
    bene, a_caso = (sim.misura(gioca, cfg, p, 400)[0] for p in (1, 0))
    assert 0 <= a_caso < bene <= 100
    assert sim.misura(gioca, cfg, 1, 400)[0] == bene
