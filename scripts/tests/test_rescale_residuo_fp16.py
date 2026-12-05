import copy
import importlib.util
import pathlib
import unittest

try:
    import torch
except ImportError:  # la prova su Python 3.14 (non bloccante) non ha torch: lì le prove si saltano
    torch = None

P = pathlib.Path(__file__).resolve().parents[2] / "plans/esperimenti/fp16-flux3-2026-12-05/rescale_residuo.py"
m = None
if torch is not None:
    spec = importlib.util.spec_from_file_location("rescale_residuo", P)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)


def _modello():
    torch.manual_seed(3)
    mod = m.Pila()
    with torch.no_grad():
        mod.ingresso.weight.mul_(30000.0)  # il residuo esce dall'intervallo fp16
    return mod


@unittest.skipIf(torch is None, "torch non installato")
class RescaleResiduo(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(3)
        self.x = 20 * torch.randn(1, 8, 64)

    def test_fp16_naive_va_in_overflow(self):
        ref = copy.deepcopy(_modello()).half()
        y = ref(self.x.half())
        self.assertFalse(bool(torch.isfinite(y).all()))

    def test_riscalato_fp16_segue_fp32(self):
        fp32 = _modello()
        y32 = fp32(self.x)
        r = m.imposta_scala(copy.deepcopy(_modello()).half(), m.S)
        y16 = r(self.x.half()).float()
        self.assertTrue(bool(torch.isfinite(y16).all()))
        self.assertLess((y16 - y32).abs().max().item(), 0.05)

    def test_scala_uno_identica_a_fp32(self):
        a = _modello()(self.x)
        b = m.imposta_scala(_modello(), 1.0)(self.x)
        torch.testing.assert_close(a, b)

    def test_scala_qualunque_esatta_in_fp32(self):
        a = _modello()(self.x)
        b = m.imposta_scala(_modello(), 1024.0)(self.x)
        torch.testing.assert_close(a, b, rtol=1e-4, atol=1e-4)


if __name__ == "__main__":
    unittest.main()
