"""Le sei mappe campali in stile v11 si generano dal solo repo."""
import os
import subprocess
import sys

import pytest

pytest.importorskip("pymupdf")
pytest.importorskip("PIL")

QUI = os.path.join(os.path.dirname(__file__), "mappe", "stile-v11")
ATTESE = ["mappa-ponte", "mappa-A-scala", "mappa-B-guado", "mappa-mulino-granaio",
          "mappa-duello", "mappa-rocca"]


def test_le_sei_mappe_si_generano(tmp_path):
    env = dict(os.environ, RS_MAPPE_USCITA=str(tmp_path))
    for script in ("genera-mappe.py", "genera-rocca.py"):
        subprocess.run([sys.executable, "-B", os.path.join(QUI, script)], env=env, check=True,
                       capture_output=True)
    for nome in ATTESE:
        for suffisso in (".png", "-grigio.png", ".pdf"):
            assert (tmp_path / (nome + suffisso)).stat().st_size > 10_000, nome + suffisso
    assert len({(tmp_path / (n + ".png")).read_bytes() for n in ATTESE}) == len(ATTESE)
