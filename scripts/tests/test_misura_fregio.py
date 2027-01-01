"""misura_fregio e misura_carattere: la formula del contrasto, gli intervalli e una linguetta disegnata a mano."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

try:
    import pymupdf
except ImportError:  # pragma: no cover
    pymupdf = None

import misura_carattere  # noqa: E402
import misura_fregio  # noqa: E402
import typst_motore  # noqa: E402

REPO = Path(__file__).resolve().parents[2]


def _pdf(tmp_path: Path, nome: str, con_linguetta: bool, testo: str = "corpo uguale") -> Path:
    doc = pymupdf.open()
    for _ in range(2):
        p = doc.new_page(width=595, height=842)
        p.insert_text((60, 100), testo, fontsize=10)
        if con_linguetta:
            p.draw_rect(pymupdf.Rect(561, 0, 580, 300), color=None, fill=(0.49, 0.17, 0.12))
    out = tmp_path / nome
    doc.save(out)
    return out


def _pdf_con_testo(tmp_path: Path) -> Path:
    """Due pagine di testo corrente in EB Garamond, per misurare il carattere."""
    font = Path(__file__).resolve().parents[1] / "fonts" / "EBGaramond[wght].ttf"
    doc = pymupdf.open()
    riga = "il vecchio nano batteva il ferro nella forgia mentre la brace saliva piano nel buio"
    for _ in range(2):
        p = doc.new_page(width=595, height=842)
        p.insert_font(fontname="eb", fontfile=str(font))
        for k in range(30):
            p.insert_text((60, 80 + k * 13), riga, fontname="eb", fontsize=10)
    out = tmp_path / "t.pdf"
    doc.save(out)
    return out


class TestContrastoEIntervalli(unittest.TestCase):
    def test_contrasto_nero_su_bianco_e_21(self):
        self.assertEqual(round(misura_fregio.contrasto((0, 0, 0), (1, 1, 1)), 1), 21.0)

    def test_contrasto_e_simmetrico(self):
        a, b = (0.5, 0.3, 0.1), (0.96, 0.94, 0.88)
        self.assertEqual(misura_fregio.contrasto(a, b), misura_fregio.contrasto(b, a))

    def test_intervalli(self):
        self.assertEqual(list(misura_fregio._intervallo("21-23")), [21, 22, 23])
        self.assertIsNone(misura_fregio._intervallo(None))
        self.assertEqual(misura_carattere._intervallo("21-22,30"), [21, 22, 30])


@unittest.skipIf(pymupdf is None, "PyMuPDF assente")
class TestLinguetta(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.tmp = Path(self._t.name)

    def test_linguetta_a_destra_misurata(self):
        r = misura_fregio.misura(_pdf(self.tmp, "n.pdf", True), "nostro", None, None)
        self.assertEqual(r["pagine_destre_con_fregio"], 2)
        self.assertEqual(r["pagine_sinistre_con_fregio"], 0)
        self.assertAlmostEqual(r["distanza_bordo_mm"], 15 / (72 / 25.4), delta=0.2)
        self.assertTrue(r["posizione_costante"])

    def test_testo_uguale_a_main_e_testo_cambiato(self):
        base = _pdf(self.tmp, "b.pdf", False)
        r = misura_fregio.misura(_pdf(self.tmp, "n.pdf", True), "nostro", base, None)
        self.assertTrue(r["testo_uguale"])
        self.assertEqual(r["righe_perse"], 0)
        r = misura_fregio.misura(_pdf(self.tmp, "m.pdf", True, testo="un altro corpo"), "nostro", base, None)
        self.assertFalse(r["testo_uguale"])
        self.assertGreater(r["righe_perse"], 0)

    def test_check_esce_1_se_il_testo_cambia(self):
        base = _pdf(self.tmp, "b.pdf", False)
        mod = _pdf(self.tmp, "m.pdf", True, testo="altro")
        self.assertEqual(misura_fregio.main([str(mod), "--base", str(base), "--check"]), 1)
        ok = _pdf(self.tmp, "ok.pdf", True)
        self.assertEqual(misura_fregio.main([str(ok), "--base", str(base), "--check"]), 0)

    def test_intestazione_di_main_non_conta_come_testo_perso(self):
        # la testatina di main (in alto, sopra 59,5 pt) non esiste più col fregio
        doc = pymupdf.open()
        for _ in range(2):
            p = doc.new_page(width=595, height=842)
            p.insert_text((60, 40), "Il Portale della Forgia Eterna", fontsize=8)
            p.insert_text((60, 100), "corpo uguale", fontsize=10)
        base = self.tmp / "h.pdf"
        doc.save(base)
        r = misura_fregio.misura(_pdf(self.tmp, "n.pdf", True), "nostro", base, None)
        self.assertTrue(r["testo_uguale"])

    def test_segue_ripetuto_non_conta(self):
        # un'intestazione di tabella «(segue)» ripetuta su ogni pagina cambia di numero, non di testo
        doc = pymupdf.open()
        for _ in range(2):
            p = doc.new_page(width=595, height=842)
            p.insert_text((60, 100), "corpo uguale", fontsize=10)
            p.insert_text((60, 120), "dell'Orda (segue)", fontsize=10)
        base = self.tmp / "s.pdf"
        doc.save(base)
        r = misura_fregio.misura(_pdf(self.tmp, "n.pdf", True), "nostro", base, None)
        self.assertTrue(r["testo_uguale"])

    def test_check_esce_1_se_il_corpo_cambia(self):
        base = _pdf(self.tmp, "b.pdf", False)
        mod = _pdf(self.tmp, "m.pdf", True, testo="altro")
        self.assertEqual(misura_fregio.main([str(mod), "--base", str(base), "--check"]), 1)
        ok = _pdf(self.tmp, "ok.pdf", True)
        self.assertEqual(misura_fregio.main([str(ok), "--base", str(base), "--check"]), 0)

    def test_carattere_misura_corpo_interlinea_e_x(self):
        try:
            import numpy  # noqa: F401
        except ImportError:
            self.skipTest("numpy assente")
        pdf = _pdf_con_testo(self.tmp)
        r = misura_carattere.misura(pdf, [1, 2], campione=10)
        self.assertEqual(r["corpo_pt"], 10.0)
        self.assertAlmostEqual(r["interlinea"], 1.3, delta=0.01)
        self.assertTrue(0.3 < r["x_height_em"] < 0.5)
        self.assertGreater(r["contrasto_wcag"], 7)
        self.assertGreater(r["angolo_gradi_a_40cm"], 0)
        self.assertEqual(misura_carattere.main([str(pdf), "--pagine", "1-2", "--json"]), 0)


@unittest.skipIf(pymupdf is None or not typst_motore.disponibile(), "PyMuPDF o typst assenti")
class TestFregioCompilato(unittest.TestCase):
    """Il tema compilato: la linguetta porta tre righe, il sottocapitolo non si eredita,
    e col fregio il corpo guadagna spazio rispetto a fregio=nessuno (ADR-0184)."""

    PREAMBOLO = '#import "/scripts/typst/tema-rumblingstone.typ": *\n#show: libro.with(titolo: "Prova", capitolo: "x")\n'

    def _pdf(self, corpo: str, fregio: str) -> "pymupdf.Document":
        with tempfile.TemporaryDirectory(dir=REPO) as d:
            typ = Path(d) / "t.typ"
            typ.write_text(self.PREAMBOLO + corpo, encoding="utf-8")
            pdf = Path(d) / "t.pdf"
            e = typst_motore.compila(typ, pdf, root=REPO, font=REPO / "scripts" / "fonts",
                                     pacchetti=REPO / "scripts" / "typst" / "packages",
                                     ingressi={"fregio": fregio})
            self.assertTrue(e.ok, e.errore)
            return pymupdf.open(pdf)

    @staticmethod
    def _ruotate(pagina) -> list[str]:
        """Le righe di testo ruotato della linguetta, in ordine di lettura (dall'alto)."""
        righe = []
        for b in pagina.get_text("rawdict")["blocks"]:
            for ln in b.get("lines", []):
                if ln["dir"] != (1.0, 0.0):
                    t = "".join(c["c"] for sp in ln["spans"] for c in sp["chars"]).strip()
                    if t:
                        righe.append((round(ln["bbox"][0]), t))
        return [t for _, t in sorted(righe)]

    def test_tre_righe_titolo_capitolo_sottocapitolo(self):
        doc = self._pdf("= I · Uno capitolo\n== §1 · Primo sottocapitolo\n\nTesto.\n", "destra")
        tre = [p for p in doc if misura_fregio._linguette(p, "nostro")]
        self.assertTrue(tre)
        righe = self._ruotate(tre[-1])
        self.assertTrue(any("UNO CAPITOLO" in r.upper() for r in righe), righe)
        self.assertTrue(any("I · UNO" in r.upper() for r in righe), righe)
        self.assertTrue(any("PRIMO SOTTOCAPITOLO" in r.upper() for r in righe), righe)

    def test_il_sottocapitolo_non_passa_al_capitolo_dopo(self):
        # una pagina bianca in più: il capitolo II cade su una pagina destra
        doc = self._pdf("= I · Uno\n== §1 · Primo\n\nTesto uno.\n#pagebreak()\n#pagebreak()\n"
                        "= II · Due\n\nAltro testo.\n", "destra")
        con_linguetta = [p for p in doc if misura_fregio._linguette(p, "nostro")]
        dopo = [p for p in con_linguetta if "II · DUE" in " ".join(self._ruotate(p)).upper()]
        self.assertTrue(dopo, [self._ruotate(p) for p in con_linguetta])
        righe = " ".join(self._ruotate(dopo[0])).upper()
        self.assertNotIn("PRIMO", righe)

    def test_il_sottocapitolo_del_capitolo_si_vede(self):
        doc = self._pdf("= I · Uno\n== §1 · Primo\n\nTesto uno.\n", "destra")
        con_linguetta = [p for p in doc if misura_fregio._linguette(p, "nostro")]
        self.assertTrue(any("PRIMO" in " ".join(self._ruotate(p)).upper() for p in con_linguetta))

    def test_col_fregio_il_corpo_comincia_piu_in_alto(self):
        """Il guadagno: la prima riga del corpo sta più in alto che con fregio=nessuno
        (la testatina non c'è più e il margine alto è 1,9 cm, contro 2,1 cm)."""
        corpo = "".join(f"Riga di prova numero {k}, per misurare dove comincia il corpo.\n\n"
                        for k in range(40))
        def primo_corpo(doc):
            p = doc[2]   # pagina piena di testo, senza la prima pagina del frontespizio
            ys = [ln["ink"].y0 for ln in misura_fregio._righe(p)
                  if ln["dir"] == (1.0, 0.0) and ln["ink"].y1 > 42]
            return min(ys)
        con = self._pdf(corpo, "destra")
        senza = self._pdf(corpo, "nessuno")
        self.assertLess(primo_corpo(con) + 4, primo_corpo(senza))
        self.assertLessEqual(len(con), len(senza))


class TestFregioLungo(unittest.TestCase):
    """La linguetta lunga (fregio=lunga, ADR-0189): a destra e a sinistra, col numero del capitolo,
    un quadratino per parte del capitolo e il nastro in basso col numero di pagina."""

    CORPO = ("= I · Uno\n== Prima parte\n\nTesto uno.\n#pagebreak()\n== Seconda parte\n\nTesto due.\n"
             "#pagebreak()\n== Terza parte\n\nTesto tre.\n#pagebreak()\nAltro testo.\n")

    def setUp(self):
        self.t = TestFregioCompilato()
        self.doc = self.t._pdf(self.CORPO, "lunga")

    def test_linguetta_su_destre_e_sinistre(self):
        lati = {lg["lato"] for p in list(self.doc)[1:] for lg in misura_fregio._linguette(p, "nostro")}
        self.assertEqual(lati, {"destra", "sinistra"})

    def test_un_quadratino_per_parte(self):
        p = self.doc[3]   # pagina 4: la seconda parte (la 2 è l'indice)
        lg = misura_fregio._linguette(p, "nostro")[0]["rect"]
        numeri = sorted(w[4] for w in p.get_text("words") if pymupdf.Rect(w[:4]).intersects(lg) and w[4] in "123")
        # il medaglione del capitolo è un altro «1»: i quadratini sono 1, 2, 3
        self.assertEqual(numeri, ["1", "1", "2", "3"])

    def test_la_parte_corrente_e_in_negativo(self):
        """Il quadratino della parte corrente ha il fondo chiaro (avorio) dentro la linguetta, gli altri no."""
        p = self.doc[3]
        lg = misura_fregio._linguette(p, "nostro")[0]["rect"]
        pieni = [d for d in p.get_drawings() if d.get("fill") and d["rect"].width < 12
                 and 8 < d["rect"].height < 12 and lg.contains(d["rect"])]
        self.assertEqual(len(pieni), 1, pieni)
        # è il quadratino del «2»: il suo testo sta dentro
        num = [w[4] for w in p.get_text("words") if pymupdf.Rect(w[:4]).intersects(pieni[0]["rect"])]
        self.assertEqual(num, ["2"])

    def test_il_nastro_ha_il_numero_di_pagina_e_il_sottocapitolo(self):
        p = self.doc[3]
        basso = " ".join(w[4] for w in p.get_text("words") if w[1] > p.rect.height - 60)
        self.assertIn("4", basso)
        self.assertIn("SECONDA PARTE", basso.upper())

    def test_il_testo_non_cambia_rispetto_a_nessuno(self):
        senza = self.t._pdf(self.CORPO, "nessuno")
        def parole(d):
            return [w[4] for p in d for w in p.get_text("words") if p.rect.height * 0.1 < w[1] < p.rect.height - 60]
        self.assertEqual([w for w in parole(self.doc) if w.isalpha() and w.lower() in ("testo", "uno", "due", "tre", "altro")],
                         [w for w in parole(senza) if w.isalpha() and w.lower() in ("testo", "uno", "due", "tre", "altro")])


class TestNumeroNellaTarga(unittest.TestCase):
    def test_solo_cifre_nell_angolo_basso_esterno(self):
        import misura_stampa
        p = type("P", (), {"rect": type("R", (), {"width": 595.0, "height": 842.0})()})()
        f = misura_stampa._numero_nella_targa
        self.assertTrue(f("31", (560, 790, 572, 806), p))
        self.assertTrue(f("32", (20, 790, 32, 806), p))
        self.assertFalse(f("testo", (20, 790, 32, 806), p))
        self.assertFalse(f("31", (2, 790, 12, 806), p))      # a meno di 5 mm dal bordo
        self.assertFalse(f("31", (560, 825, 572, 838), p))   # troppo in basso


@unittest.skipIf(pymupdf is None or not typst_motore.disponibile(), "PyMuPDF o typst assenti")
class TestCancelloDelPie(unittest.TestCase):
    """Un booklet che esce senza il piè del tema supera il tetto di misura_stampa."""

    def test_conta_le_pagine_senza_pie(self):
        import misura_stampa
        CORPO = "= I · Uno\n\nTesto.\n#pagebreak()\nDue.\n#pagebreak()\nTre.\n"
        uno = {"chapters": [{}]}
        for modo, attese in (("piede", []), ("nessuno", [2, 3, 4])):
            with tempfile.TemporaryDirectory(dir=REPO) as d:
                pdf = Path(d) / "t.pdf"
                doc = TestFregioCompilato()._pdf(CORPO, modo)
                doc.save(pdf)
                self.assertEqual(misura_stampa.pagine_senza_pie(uno, pdf)[:3], attese[:len(doc) - 1], modo)
                for layout in ("carte", "tavole"):
                    self.assertEqual(misura_stampa.pagine_senza_pie({"chapters": [{"layout": layout}]}, pdf), [])
        self.assertIn("pagine_senza_pie", misura_stampa.CON_TETTO)

    def test_testo_sopra_un_immagine_piena_non_e_una_tavola(self):
        import misura_stampa
        doc = pymupdf.open()
        pagina = doc.new_page()
        pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 60, 85), False)
        pix.clear_with(120)
        pagina.insert_image(pagina.rect, pixmap=pix, keep_proportion=False)
        self.assertTrue(misura_stampa._tavola(pagina))
        pagina.insert_text((72, 72), "Testo")
        self.assertFalse(misura_stampa._tavola(pagina))
        doc.close()

    def test_una_tavola_non_conta(self):
        """Una pagina che è tutta immagine (la tavola, 31/12) non porta il piè."""
        import misura_stampa
        with tempfile.TemporaryDirectory(dir=REPO) as d:
            cartella = Path(d)
            (cartella / "v.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="150">'
                '<rect width="100" height="150" fill="#963"/></svg>', encoding="utf-8")
            png = cartella / "v.png"
            pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 200, 300), False)
            pix.clear_with(120)
            pix.save(png)
            rel = "/" + png.relative_to(REPO).as_posix()
            (cartella / "p.typ").write_text(
                '#import "/scripts/typst/tema-rumblingstone.typ": *\n'
                '#show: libro.with(titolo: "t")\n'
                'Testo.\n'
                f'#tavola("{rel}", "ruotata")\n'
                f'#tavola("{rel}", "doppia")\n', encoding="utf-8")
            pdf = cartella / "p.pdf"
            typst_motore.compila(cartella / "p.typ", pdf, root=REPO,
                                 font=REPO / "scripts" / "fonts",
                                 pacchetti=REPO / "scripts" / "typst" / "packages")
            with pymupdf.open(pdf) as doc:
                tavole = {n for n, pag in enumerate(doc, 1) if pag.get_image_info()}
            self.assertEqual(len(tavole), 3)
            senza = misura_stampa.pagine_senza_pie({"chapters": [{}]}, pdf)
        self.assertEqual(tavole & set(senza), set())


class TestPiede(unittest.TestCase):
    """Il piè di pagina scelto da Jfs il 22/12 (fregio=piede, default del tema)."""

    CORPO = TestFregioLungo.CORPO

    def _basso(self, pagina):
        clip = pymupdf.Rect(0, pagina.rect.height - 60, pagina.rect.width, pagina.rect.height)
        return pagina.get_text("text", clip=clip).upper()

    def test_la_bandella_predefinita_ha_il_filo_d_oro(self):
        doc = TestFregioCompilato()._pdf(self.CORPO, "piede")
        p = doc[2]
        oro = [d for d in p.get_drawings()
               if d.get("color") and d["rect"].y0 > p.rect.height - 60 and d["rect"].width > 300
               and [round(c * 255) for c in d["color"]] == [184, 146, 74]]
        self.assertTrue(oro)

    def test_linguetta_solo_sulle_destre(self):
        doc = TestFregioCompilato()._pdf(self.CORPO, "piede")
        lati = {lg["lato"] for p in list(doc)[1:] for lg in misura_fregio._linguette(p, "nostro")}
        self.assertEqual(lati, {"destra"})

    def test_booklet_a_sinistra_capitolo_a_destra_numero_nella_targa(self):
        doc = TestFregioCompilato()._pdf(self.CORPO, "piede")
        sinistra, destra = self._basso(doc[1]), self._basso(doc[2])
        self.assertIn("PROVA", sinistra)
        self.assertNotIn("UNO", sinistra)
        self.assertIn("UNO", destra)
        self.assertNotIn("I ·", destra)
        self.assertIn("2", sinistra.split())
        self.assertIn("3", destra.split())


if __name__ == "__main__":
    unittest.main()
