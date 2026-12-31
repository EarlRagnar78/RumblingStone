"""Le prove di validate_docs non scrivono nel repo (R-375).

La suite gira in parallelo: un documento finto scritto in `plans/adr/` da una
prova lo vedono, nello stesso istante, i controlli che un'altra prova lancia sul
repo vero (`test_misura_documentazione`), che diventano rossi a caso. Qui si
rieseguono le prove di validate_docs registrando ogni scrittura: nessuna deve
cadere dentro il repo.
"""
from __future__ import annotations

import io
import sys
import unittest
from pathlib import Path
from unittest import mock

TESTS = Path(__file__).resolve().parent
ROOT = TESTS.parent.parent
sys.path.insert(0, str(TESTS))


class TestNessunaScritturaNelRepo(unittest.TestCase):
    def test_le_prove_di_validate_docs_scrivono_solo_fuori(self):
        import test_validate_docs

        dentro: list[str] = []
        scrivi = Path.write_text

        def spia(self, *a, **k):
            p = self.resolve()
            if p.is_relative_to(ROOT):
                dentro.append(p.relative_to(ROOT).as_posix())
            return scrivi(self, *a, **k)

        suite = unittest.defaultTestLoader.loadTestsFromModule(test_validate_docs)
        with mock.patch.object(Path, "write_text", spia):
            esito = unittest.TextTestRunner(stream=io.StringIO()).run(suite)

        self.assertTrue(esito.wasSuccessful(), [str(t) for t, _ in esito.errors + esito.failures])
        self.assertEqual(sorted(set(dentro)), [])


if __name__ == "__main__":
    unittest.main()
