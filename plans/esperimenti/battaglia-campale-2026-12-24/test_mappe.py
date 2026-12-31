"""Il booklet delle mappe si ricostruisce dai sorgenti. Serve reportlab, che non è nel repo."""
import os
import subprocess
import sys
from pathlib import Path

import pymupdf
import pytest

pytest.importorskip("reportlab")
MAPPE = Path(__file__).parent / "mappe"
ORDINE = ["genera-ponte", "genera-mulino-granaio", "genera-duello", "genera-segnalini",
          "genera-A-scala-nella-roccia", "genera-B-carro-al-guado", "monta"]


def test_booklet_delle_mappe_di_otto_pagine(tmp_path):
    ambiente = dict(os.environ, RS_MAPPE_USCITA=str(tmp_path))
    for nome in ORDINE:
        subprocess.run([sys.executable, str(MAPPE / f"{nome}.py")], env=ambiente, check=True, capture_output=True)
    assert pymupdf.open(tmp_path / "booklet-mappe.pdf").page_count == 8
