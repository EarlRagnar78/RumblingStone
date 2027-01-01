"""Il gate dei booklet e la conversione markdown → Typst.

Perché questi test esistono: in CI **c'è** typst (dal 2026-08-22) e i volumi si
compilano davvero, ma la compilazione dice solo «sì» o «no». Questi test dicono
*cosa* deve uscire — e coprono, uno per uno, i difetti che erano arrivati fino
ai booklet pubblicati:

  * un'immagine stampata come testo (`!Stemma Oca`);
  * grassetto attaccato a una barra che rompeva l'intero volume;
  * una chiave di manifest che una catena legge e l'altra ignora in silenzio.

Solo `unittest`: la CI non installa pytest.
"""
from __future__ import annotations

import json
import sys
import tempfile
import zlib
import struct
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))

from build_booklet_html import colophon_html  # noqa: E402
from export_booklet_typst import (  # noqa: E402
    CELLE_COLONNA, VOCI_COLOPHON, crediti_typ, dimensioni, e_griglia_mappa, e_mappa, inline,
    intestazione,
    larghezza_visiva, md_to_typ, togli_foglio_in_coda,
)
from build_booklet_html import VOCI_COLOPHON as VOCI_HTML  # noqa: E402
from validate_booklets import carica_schema, controlla_manifest, manifest_del_repo  # noqa: E402
import typst_motore  # noqa: E402


class TestAttributiDelloStatblocco(unittest.TestCase):
    """Le schede scrivono «For 12 Des 14 …» senza virgole: 94 su 99. Diviso
    sulle virgole, il riquadro stampava una coppia sola («For», «12 Des 14 …»):
    lo si è visto quando DEF-4 A.4 ha incluso lo statblocco di Balvar (ADR-0074)."""

    def test_senza_virgole(self):
        from export_booklet_typst import statblocco_typ
        typ = statblocco_typ("gs: 13\nca: 24\npf: 96\nts: Vol +17\n"
                             "attributi: For 12 Des 14 Cos — Int 16 Sag 20 Car 14")
        self.assertIn('("For", "12"), ("Des", "14"), ("Cos", "—"), ("Int", "16"), '
                      '("Sag", "20"), ("Car", "14")', typ)

    def test_con_le_virgole(self):
        from export_booklet_typst import statblocco_typ
        typ = statblocco_typ("gs: 1\nca: 10\npf: 5\nts: x\nattributi: For 12, Des 14")
        self.assertIn('("For", "12"), ("Des", "14")', typ)


class TestImmagini(unittest.TestCase):
    """`![alt](src)` deve diventare una figura, non il testo dell'alt."""

    def setUp(self):
        # La cartella temporanea sta DENTRO il repo: con `--root`, Typst vede
        # solo ciò che sta sotto la radice, e un percorso in /tmp non sarebbe
        # stampabile — il che è la ragione per cui esiste `typ_path`.
        self._tmp = tempfile.TemporaryDirectory(dir=REPO)
        self.base = Path(self._tmp.name)
        # un PNG 4x2 vero: serve la testa IHDR, non il resto
        self.png = self.base / "largo.png"
        self.png.write_bytes(
            b"\x89PNG\r\n\x1a\n" + (13).to_bytes(4, "big") + b"IHDR"
            + (400).to_bytes(4, "big") + (100).to_bytes(4, "big") + b"\x08\x06\x00\x00\x00"
        )
        self.alto = self.base / "alto.png"
        self.alto.write_bytes(
            b"\x89PNG\r\n\x1a\n" + (13).to_bytes(4, "big") + b"IHDR"
            + (100).to_bytes(4, "big") + (400).to_bytes(4, "big") + b"\x08\x06\x00\x00\x00"
        )

    def tearDown(self):
        self._tmp.cleanup()

    def test_dimensioni_png(self):
        self.assertEqual(dimensioni(self.png), (400, 100))

    def test_orizzontale_scavalca_le_colonne(self):
        out = md_to_typ("![Pianta della città](largo.png)", self.base)
        self.assertIn("#figura(", out)
        self.assertIn("larga: true", out)
        self.assertIn("didascalia: [Pianta della città]", out)

    def test_verticale_resta_in_colonna(self):
        out = md_to_typ("![Ritratto](alto.png)", self.base)
        self.assertIn("#figura(", out)
        self.assertNotIn("larga: true", out)

    def test_immagine_mancante_non_e_un_buco_silenzioso(self):
        out = md_to_typ("![Stemma Oca](non-esiste.png)", self.base)
        self.assertNotIn("!Stemma Oca", out)      # il difetto originale
        self.assertIn("immagine mancante", out)

    def test_senza_base_le_immagini_restano_fuori(self):
        """Le schede pregenerate passano dal loro lettore: lì `base` non c'è."""
        self.assertNotIn("#figura(", md_to_typ("![x](y.png)"))

    def test_immagine_in_mezzo_a_una_riga(self):
        out = md_to_typ("Testo prima ![Ritratto](alto.png) testo dopo.", self.base)
        self.assertIn("#figura(", out)
        self.assertIn("Testo prima", out)
        self.assertIn("testo dopo.", out)


class TestEnfasi(unittest.TestCase):
    """I due casi per cui due booklet della campagna non compilavano."""

    def test_grassetto_attaccato_a_una_barra(self):
        self.assertEqual(inline("(il **Seggio**/Deputazione)"),
                         "(il #strong[Seggio]/Deputazione)")

    def test_corsivo_che_contiene_grassetto(self):
        self.assertEqual(inline("*Il peso **(nota.)***"),
                         "#emph[Il peso #strong[(nota.)]]")

    def test_asterisco_che_non_e_enfasi(self):
        self.assertEqual(inline("3 * 4 caselle"), "3 \\* 4 caselle")

    def test_segno_di_struttura_a_inizio_cella_resta_testo(self):
        """«= suo nipote» in una cella di DEF-4 diventava un titolo in Typst."""
        self.assertEqual(inline("= suo nipote"), "\\= suo nipote")
        self.assertEqual(inline("/ 8"), "\\/ 8")
        self.assertEqual(inline("- nota"), "\\- nota")
        # ma un segno attaccato a un numero non è struttura, e resta com'è
        self.assertEqual(inline("+2 alla CA"), "+2 alla CA")
        self.assertEqual(inline("-5 pf"), "-5 pf")

    def test_enfasi_mai_chiusa_non_esce_dal_paragrafo(self):
        """Un master con un asterisco dispari non deve mangiarsi il resto."""
        self.assertTrue(inline("**aperto e mai chiuso").endswith("]"))


class TestDirettiveDiPagina(unittest.TestCase):
    """Appendici e mappe su pagine A4 a una colonna (richiesta DM 2026-09-25)."""

    def test_un_commento_qualsiasi_non_finisce_nel_pdf(self):
        typ = md_to_typ("Testo.\n\n<!-- nota privata\nsu due righe -->\n\nAltro.")
        self.assertNotIn("<!--", typ)
        self.assertNotIn("nota privata", typ)

    def test_pagina_a_una_colonna_si_apre_e_si_chiude(self):
        typ = md_to_typ("<!-- pagina: una-colonna -->\n\n## Appendice\n\nDati.\n\n<!-- /pagina -->\n")
        self.assertIn("#page(columns: 1)[", typ)
        self.assertEqual(typ.count("#page(columns: 1)["), typ.count("\n]"))

    def test_pagina_lasciata_aperta_si_chiude_col_capitolo(self):
        typ = md_to_typ("<!-- pagina: una-colonna -->\n\nDati.")
        self.assertTrue(typ.rstrip().endswith("]"))

    def test_una_mappa_su_pagina_a_una_colonna_non_supera_il_foglio(self):
        """M7-C, verticale, a tutta larghezza usciva dal bordo alto del foglio."""
        with tempfile.TemporaryDirectory(dir=REPO) as d:   # dentro il repo: --root
            (Path(d) / "m.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="820" height="1261"/>')
            dentro = md_to_typ("<!-- pagina: una-colonna -->\n\n![M](m.svg)\n\n<!-- /pagina -->", base=Path(d))
            fuori = md_to_typ("![M](m.svg)", base=Path(d))
        self.assertIn("pagina: true", dentro)
        self.assertNotIn("pagina: true", fuori)

    def test_nuova_pagina_non_viene_assorbita_dal_paragrafo(self):
        typ = md_to_typ("Una riga.\n<!-- nuova-pagina -->\nUn'altra.")
        self.assertIn("#pagebreak(weak: true)", typ.split("\n"))

    def test_foglio_nuovo_apre_su_pagina_dispari(self):
        # stampando fronte e retro, il blocco dopo non condivide il foglio
        typ = md_to_typ("Una riga.\n<!-- foglio-nuovo -->\nUn'altra.")
        self.assertIn('#pagebreak(weak: true, to: "odd")', typ.split("\n"))

    def test_foglio_nuovo_in_fondo_al_volume_non_aggiunge_una_pagina_bianca(self):
        testo = 'a\n#pagebreak(weak: true, to: "odd")\nb\n#pagebreak(weak: true, to: "odd")\n\n'
        self.assertEqual('a\n#pagebreak(weak: true, to: "odd")\nb\n', togli_foglio_in_coda(testo))
        coda = 'b\n#pagebreak(weak: true, to: "odd")\n\n\n#appendice-creature()'
        uscita = togli_foglio_in_coda(coda)
        self.assertNotIn('to: "odd"', uscita)
        self.assertIn('#appendice-creature()', uscita)


class TestMappeCheNonEntranoInColonna(unittest.TestCase):
    """Una mappa o sta in colonna o va su una pagina A4 (richiesta DM 2026-09-25).

    Nel volume della serata le due mappe della Sala di `DEF-2`, larghe 72
    celle, erano stampate nel corpo a due colonne e andavano a capo a brandelli.
    """

    LARGA = "```\n" + "═" * 72 + "\n NORD ▼ [P1 → Stanza della Corona]\n```"
    STRETTA = "```\nA B C\n⬛ ⬛ ⬛\n```"

    def test_un_emoji_vale_due_celle_e_mezza(self):
        self.assertEqual(larghezza_visiva("ab"), 2)
        self.assertEqual(larghezza_visiva("⬛"), 2.5)
        self.assertEqual(larghezza_visiva("🗿\ufe0f"), 2.5)   # il selettore di variante non occupa

    def test_la_griglia_stretta_resta_in_colonna(self):
        typ = md_to_typ("### Mappa\n\n" + self.STRETTA)
        self.assertNotIn("#page(", typ)
        self.assertIn("#griglia(", typ)

    def test_la_griglia_larga_va_su_a4_col_suo_titolo(self):
        typ = md_to_typ("Prima.\n\n### Mappa S-1\n\n> Nota.\n\n" + self.LARGA + "\n\nDopo.")
        righe = typ.split("\n")
        pagina = righe.index("#page(columns: 1)[")
        titolo = next(i for i, r in enumerate(righe) if r.startswith("=== Mappa"))
        griglia = next(i for i, r in enumerate(righe) if r.startswith("#griglia("))
        self.assertLess(pagina, titolo, "il titolo non resta in fondo alla colonna")
        self.assertLess(titolo, griglia)
        self.assertLess(righe.index("Prima."), pagina)

    def test_la_pagina_automatica_si_chiude_alla_sezione_dopo(self):
        typ = md_to_typ("## Mappe\n\n" + self.LARGA + "\n\n### S-2\n\n" + self.LARGA
                        + "\n\n## Altro\n\nTesto.")
        righe = typ.split("\n")
        self.assertEqual(typ.count("#page(columns: 1)["), 1, "le due mappe della sezione stanno insieme")
        self.assertLess(righe.index("]"), next(i for i, r in enumerate(righe) if r.startswith("== Altro")))

    def test_dentro_una_pagina_esplicita_non_se_ne_apre_un_altra(self):
        typ = md_to_typ("<!-- pagina: una-colonna -->\n\n" + self.LARGA + "\n\n<!-- /pagina -->")
        self.assertEqual(typ.count("#page(columns: 1)["), 1)

    def test_la_griglia_non_va_mai_a_capo_nel_tema(self):
        """Il corpo scende finché la riga più larga ci sta; mai il raw nudo."""
        tema = (REPO / "scripts" / "typst" / "tema-rumblingstone.typ").read_text(encoding="utf-8")
        self.assertIn("#let griglia(", tema)
        self.assertNotIn("#raw(", md_to_typ(self.LARGA))

    def test_una_mappa_immagine_fuori_pagina_va_su_a4(self):
        with tempfile.TemporaryDirectory(dir=REPO) as d:
            (Path(d) / "x_map01_sala.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" width="820" height="1261"/>')
            typ = md_to_typ("### Sala\n\n![La Sala](x_map01_sala.svg)", base=Path(d))
        self.assertIn("#page(columns: 1)[", typ)
        self.assertIn("pagina: true", typ)

    def test_riconosce_le_mappe(self):
        self.assertTrue(e_mappa("", "Mappe/rendered/M7C_map01_tenda.svg"))
        self.assertTrue(e_mappa("La mappa della Sala", "x.svg"))
        self.assertFalse(e_mappa("Hella", "PG/Immagini/web/Hella.jpg"))

    def test_un_comando_largo_non_apre_una_pagina(self):
        """Una riga di `bash` in un elenco del Drappo apriva una pagina A4 intera."""
        cmd = "```bash\npython3 scripts/export_booklet_typst.py STANDALONE/homebrew/X.json\n```"
        typ = md_to_typ("### Cosa stampare\n\n" + cmd)
        self.assertNotIn("#page(", typ)
        self.assertIn("larga: true", typ)  # R-056: a 7 pt non entra in colonna

    def test_uno_schema_larghissimo_scavalca_le_colonne(self):
        schema = "```\n" + "─" * 90 + "\n```"
        typ = md_to_typ("### Struttura\n\n" + schema)
        self.assertNotIn("#page(", typ)
        self.assertIn("larga: true", typ)

    def test_riconosce_una_griglia_dalla_forma(self):
        self.assertTrue(e_griglia_mappa(["@north S", "01 ⬛ ⬛"]))
        self.assertTrue(e_griglia_mappa(["⬛ ⬛ ⬛ ⬛ ⬛"] * 3))
        self.assertTrue(e_griglia_mappa(["x"], "MAPPA T-1 — Piano della Terra"))
        self.assertFalse(e_griglia_mappa(["python3 scripts/dm.py volume"], "Rigenerare"))

    def test_ogni_capitolo_si_apre_su_una_pagina_sua(self):
        """Il titolo è un float: senza salto di pagina saliva sopra la coda del
        capitolo di prima. Nel fascicolo dei giocatori gli echi privati di
        Thorik e di Tordek finivano sullo stesso foglio (2026-09-25)."""
        tema = (REPO / "scripts" / "typst" / "tema-rumblingstone.typ").read_text(encoding="utf-8")
        apertura = tema.split("#let capitolo-aperto(", 1)[1].split("\n}\n", 1)[0]
        self.assertIn("pagebreak(weak: true)", apertura)
        self.assertLess(apertura.index("pagebreak("), apertura.index("place("))

    def test_un_ritratto_verticale_non_supera_i_16_cm(self):
        tema = (REPO / "scripts" / "typst" / "tema-rumblingstone.typ").read_text(encoding="utf-8")
        figura = tema.split("#let figura(percorso, didascalia:", 1)[1].split("\n}\n", 1)[0]
        self.assertIn("16cm", figura)
        self.assertIn("alta > tetto", figura)

    def test_la_figura_su_pagina_non_riserva_21_cm(self):
        """`height: 21cm` + `fit: "contain"` faceva una cornice alta 21 cm anche
        per una mappa da 16: la coda della pagina scivolava alla successiva
        (il Palio, 2026-09-25: una riga sola a pagina 4, un fregio a pagina 62)."""
        tema = (REPO / "scripts" / "typst" / "tema-rumblingstone.typ").read_text(encoding="utf-8")
        figura = tema.split("#let figura(percorso, didascalia:", 1)[1].split("\n}\n", 1)[0]
        self.assertNotIn('fit: "contain"', figura)
        self.assertIn("21cm", figura)

    def test_la_soglia_e_quella_misurata(self):
        """217,7 pt di colonna / 4,5 pt di cella Inconsolata a 9 pt."""
        self.assertEqual(CELLE_COLONNA, 48)


class TestCioCheEsceDallaColonna(unittest.TestCase):
    """Il controllo a vista di tutti i volumi dopo la #169 (2026-09-25).

    Tre difetti c'erano già prima della regola delle mappe e nessun gate li
    vedeva, perché il PDF compilava: un percorso in `codice` e una riga da
    compilare `____` non vanno a capo e si stampano sopra la colonna accanto;
    una tabella larga più alta di un foglio, che è un float, esce dal fondo.
    """

    def test_una_riga_da_compilare_si_spezza_ogni_otto(self):
        out = inline("Cosa taglierei: " + "_" * 40)
        self.assertIn("\u200b", out)
        self.assertNotIn("\\_" * 9, out)
        self.assertEqual(out.replace("\u200b", "").count("\\_"), 40, "la lunghezza resta quella")

    def test_una_riga_corta_resta_com_era(self):
        self.assertNotIn("\u200b", inline("Nome: " + "_" * 8))

    def test_il_codice_in_linea_si_spezza_nel_tema(self):
        tema = (REPO / "scripts" / "typst" / "tema-rumblingstone.typ").read_text(encoding="utf-8")
        regola = tema.split("show raw.where(block: false)", 1)[1].split("\n  }\n", 1)[0]
        self.assertIn("sym.zws", regola)
        self.assertIn("\\p{Ll}\\p{Lu}", regola, "PortaleDellaForgiaEterna ha bisogno di un punto")

    def test_le_griglie_non_prendono_punti_di_rottura(self):
        """La regola dei `____` sta nell'esportatore apposta: nel tema toccherebbe
        anche le mappe ASCII, dove andare a capo è il difetto."""
        typ = md_to_typ("```\n" + "_" * 30 + "\n```")
        self.assertNotIn("\u200b", typ)

    @staticmethod
    def _tabella(righe: int, colonne: int = 5) -> str:
        testa = "| " + " | ".join(f"C{k}" for k in range(colonne)) + " |"
        riga = "| " + " | ".join("x" for _ in range(colonne)) + " |"
        sep = "|" + "---|" * colonne
        return "\n".join([testa, sep] + [riga] * righe)

    def test_una_tabella_lunga_va_su_a4_e_non_galleggia(self):
        typ = md_to_typ("### Indice delle 48 aree\n\n" + self._tabella(48))
        righe = typ.split("\n")
        self.assertIn("#page(columns: 1)[", righe)
        self.assertIn("#tabella(5, pagina: true,", righe)
        self.assertLess(righe.index("#page(columns: 1)["),
                        next(i for i, r in enumerate(righe) if r.startswith("=== Indice")))

    def test_una_tabella_da_venti_righe_resta_in_colonna(self):
        """Le tabelle da 18 e 20 righe del Drappo stanno in un foglio."""
        typ = md_to_typ("### Contrade\n\n" + self._tabella(20))
        self.assertNotIn("#page(", typ)
        self.assertIn("#tabella(5,", typ)
        self.assertNotIn("pagina: true", typ)

    def test_il_tema_non_fa_galleggiare_la_tabella_su_pagina(self):
        tema = (REPO / "scripts" / "typst" / "tema-rumblingstone.typ").read_text(encoding="utf-8")
        tabella = tema.split("#let tabella(", 1)[1].split("\n}\n", 1)[0]
        self.assertIn("pagina: false", tabella)
        self.assertIn("if pagina or larga == false { corpo }", tabella)
        self.assertIn("page.columns < 2", tabella)


class TestTabelleLarghe(unittest.TestCase):
    """Una tabella che in colonna va a capo in ogni cella scavalca le due colonne
    (richiesta DM 2026-09-25). Nei tre volumi della #169 erano 100 su 125."""

    TAB = "| A | B | C |\n|---|---|---|\n| x | y | z |"

    def test_il_marcatore_forza_la_tabella_che_segue(self):
        larga = md_to_typ("<!-- tabella: larga -->\n" + self.TAB + "\n\n" + self.TAB)
        self.assertEqual(larga.count("larga: true"), 1, "vale solo per la prima tabella")
        stretta = md_to_typ("<!-- tabella: colonna -->\n" + self.TAB)
        self.assertIn("larga: false", stretta)

    def test_il_marcatore_intera_vale_per_la_sola_tabella_che_segue(self):
        typ = md_to_typ("<!-- tabella: intera -->\n" + self.TAB + "\n\n" + self.TAB)
        self.assertEqual(typ.count("intera: true"), 1, "vale solo per la prima tabella")
        self.assertNotIn("larga: ", typ, "`intera` non decide la larghezza")

    def test_la_tabella_intera_si_porta_il_titolo(self):
        typ = md_to_typ("#### Classe Armatura\n\n<!-- tabella: intera -->\n<!-- colonne: 3 1 -->\n"
                        "| Voce | Bonus |\n|---|---|\n| Base | 10 |\n\nContatto e sprovvista.")
        chiamata = typ.split("#tabella(2,", 1)[1]
        self.assertIn("titolo: [", chiamata.split("\n", 1)[0])
        self.assertIn("Classe Armatura", chiamata.split("\n),", 1)[0])
        self.assertEqual(typ.count("Classe Armatura]") + typ.count("==== Classe Armatura"), 1,
                         "il titolo si sposta, non si copia")

    def test_la_tabella_porta_la_sua_sezione(self):
        typ = md_to_typ("### Le prove di **gruppo**\n\n" + self.TAB)
        self.assertIn('sezione: "Le prove di gruppo"', typ)


@unittest.skipIf(not typst_motore.disponibile(), "typst non installato")
class TestTabelleLargheCompilate(unittest.TestCase):
    """Compilate. Un float non si interroga (`place` non è localizzabile), quindi
    si misura la sua conseguenza: se la tabella scavalca, il testo che la segue
    in colonna riparte dove era; se resta in colonna, la distanza fra i due
    segnaposto è la sua altezza."""

    CELLA = "una frase lunga che in una colonna da otto centimetri va a capo in ogni cella"

    def test_la_tabella_intera_non_si_spezza_fra_due_pagine(self):
        """Parte in fondo alla pagina: senza `intera` le righe si dividono."""
        def pagine(opzione: str) -> list:
            segno = "[#context [#metadata(here().page()) <{}>]x]"
            celle = [segno.format("prima")] + ["[riga]"] * 8 + [segno.format("ultima")]
            with tempfile.TemporaryDirectory(dir=REPO) as d:
                typ = Path(d) / "t.typ"
                typ.write_text(
                    '#import "/scripts/typst/tema-rumblingstone.typ": *\n'
                    '#set page(paper: "a5")\n#v(14cm)\n'
                    f"#tabella(1,{opzione} {', '.join(celle)})\n", encoding="utf-8")
                return [typst_motore.valuta(
                    typ, f"query(<{n}>).{quale}().value", root=REPO,
                    font=REPO / "scripts" / "fonts",
                    pacchetti=REPO / "scripts" / "typst" / "packages")
                    # la testata si ripete: di «prima» conta la prima copia
                    for n, quale in (("prima", "first"), ("ultima", "last"))]

        prima, ultima = pagine("")
        self.assertNotEqual(str(prima), str(ultima), "la prova non mette in crisi la tabella")
        prima, ultima = pagine(" intera: true,")
        self.assertEqual(str(prima), str(ultima))

    def _float(self, corpo: str, colonne: int = 2) -> int:
        """1 se la tabella è uscita dalla colonna, 0 se ci è rimasta."""
        segno = '#context [#metadata(here().position().y.cm()) <{}>]\n'
        with tempfile.TemporaryDirectory(dir=REPO) as d:
            typ = Path(d) / "t.typ"
            typ.write_text(
                '#import "/scripts/typst/tema-rumblingstone.typ": *\n'
                f'#set page(paper: "a4", columns: {colonne})\n'
                + segno.format("prima") + corpo + segno.format("dopo"), encoding="utf-8")
            salto = typst_motore.valuta(
                typ, "query(<dopo>).first().value - query(<prima>).first().value",
                root=REPO, font=REPO / "scripts" / "fonts",
                pacchetti=REPO / "scripts" / "typst" / "packages")
            return 1 if float(salto) < 0.5 else 0

    def _tab(self, testo: str, colonne: int = 3, righe: int = 1, **kw) -> str:
        extra = "".join(f"{k}: {v}, " for k, v in kw.items())
        intestazione = ", ".join(f"[*{c}*]" for c in "ABC"[:colonne])
        celle = ", ".join(f"[{testo}]" for _ in range(3 * colonne * righe))
        return f"#tabella({colonne}, {extra}{intestazione}, {celle})\n"

    def test_quella_alta_in_colonna_scavalca(self):
        # scelta di Jfs, 2026-12-18 («Come gli AP, con guardia 12 cm»): in colonna
        # è più alta di 12 cm (22 cm), e a tutta pagina ci sta come float (10 cm)
        self.assertEqual(self._float(self._tab(self.CELLA, righe=2)), 1)

    def test_quella_corta_a_due_colonne_resta_in_colonna(self):
        self.assertEqual(self._float(self._tab("x", colonne=2)), 0)

    def test_tre_colonne_corte_restano_in_colonna(self):
        # scelta di Jfs, 2026-12-18: da tre colonne non scavalca più se è bassa
        self.assertEqual(self._float(self._tab("x")), 0)

    def test_tre_colonne_che_vanno_a_capo_ma_basse_restano_in_colonna(self):
        self.assertEqual(self._float(self._tab(self.CELLA)), 0)

    def test_il_tema_non_ha_piu_le_regole_di_rapporto_e_di_tre_colonne(self):
        # ADR-0185 superata in parte: tolte la soglia 1,8 e la regola da tre colonne
        tema = (REPO / "scripts" / "typst" / "tema-rumblingstone.typ").read_text(encoding="utf-8")
        self.assertNotIn("TABELLA-SOGLIA", tema)
        self.assertNotIn("TABELLA-COLONNE-LARGHE", tema)
        self.assertIn("stretta > TABELLA-INTERA-IN-COLONNA", tema)

    def test_su_una_pagina_a_una_colonna_non_scavalca(self):
        self.assertEqual(self._float(self._tab(self.CELLA), colonne=1), 0)
        self.assertEqual(self._float(self._tab("x", larga="true"), colonne=1), 0)

    def test_il_marcatore_vince_sulla_misura(self):
        self.assertEqual(self._float(self._tab(self.CELLA, larga="false")), 0)
        self.assertEqual(self._float(self._tab("x", larga="true")), 1)

    def _ultima_riga(self, colonne_tabella: int, **kw) -> dict:
        """Dove finisce l'ultima cella di una tabella più alta della pagina utile:
        y in cm e pagina. Un float non si spezza, e prima di R-169 la coda usciva
        dal margine in fondo (cap. VI di ARC07, 8 pt sotto il corpo)."""
        extra = "".join(f"{k}: {v}, " for k, v in kw.items())
        righe = 70
        celle = ", ".join(f"[riga {i}]" for i in range(colonne_tabella * righe - 1))
        intest = ", ".join(f"[*C{i}*]" for i in range(colonne_tabella))
        ultima = "[#context [#metadata((y: here().position().y.cm(), p: here().page())) <ultima>]fine]"
        with tempfile.TemporaryDirectory(dir=REPO) as d:
            typ = Path(d) / "t.typ"
            typ.write_text(
                '#import "/scripts/typst/tema-rumblingstone.typ": *\n'
                '#set page(paper: "a4", columns: 2, margin: (top: 2cm, bottom: 2.1cm, x: 1.75cm))\n'
                f"Testo prima.\n\n#tabella({colonne_tabella}, {extra}{intest}, {celle}, {ultima})\n\nTesto dopo.\n",
                encoding="utf-8")
            return typst_motore.valuta(
                typ, "query(<ultima>).first().value", root=REPO,
                font=REPO / "scripts" / "fonts",
                pacchetti=REPO / "scripts" / "typst" / "packages")

    def test_la_tabella_piu_alta_della_pagina_non_esce_dal_margine(self):
        """Larga per misura (4 colonne) o forzata: se non sta in una pagina va
        su pagine a una colonna e scorre, e l'ultima riga resta nella gabbia."""
        for m in (self._ultima_riga(4), self._ultima_riga(3, larga="true")):
            self.assertGreater(m["p"], 1, "la tabella deve scorrere su più pagine")
            self.assertLess(m["y"], 29.7 - 2.1, m)


@unittest.skipIf(not typst_motore.disponibile(), "typst non installato")
class TestFiguraSuPaginaCompilata(unittest.TestCase):
    """Compilata davvero: il testo dopo una mappa quadrata comincia sotto la
    mappa, non 21 cm più in basso."""

    def test_il_testo_segue_la_mappa(self):
        with tempfile.TemporaryDirectory(dir=REPO) as d:
            cartella = Path(d)
            (cartella / "quadrata.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1000">'
                '<rect width="1000" height="1000" fill="#963"/></svg>', encoding="utf-8")
            rel = "/" + cartella.relative_to(REPO).as_posix()
            (cartella / "p.typ").write_text(
                '#import "/scripts/typst/tema-rumblingstone.typ": *\n'
                '#set page(paper: "a4", margin: 2cm)\n'
                '#context [#metadata(here().position().y.cm()) <sopra>]\n'
                f'#figura("{rel}/quadrata.svg", pagina: true)\n'
                '#context [#metadata(here().position().y.cm()) <sotto>]\n',
                encoding="utf-8")
            def y(etichetta: str) -> float:
                return float(typst_motore.valuta(
                    cartella / "p.typ", f"query(<{etichetta}>).first().value",
                    root=REPO, font=REPO / "scripts" / "fonts",
                    pacchetti=REPO / "scripts" / "typst" / "packages"))
            salto = y("sotto") - y("sopra")
        # 17 cm di mappa (larga quanto la pagina) più i margini della figura.
        self.assertLess(salto, 19.0, f"la figura occupa {salto:.1f} cm: la cornice è ancora fissa")
        self.assertGreater(salto, 16.5)


class TestTavola(unittest.TestCase):
    """Regola mista (card del DM, 31/12): un'immagine grande va a tutta pagina,
    su doppia pagina se la piega non tocca il soggetto, altrimenti ruotata.
    La scelta la scrive l'autore con `<!-- tavola: ... -->`."""

    SVG = ('<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="1000">'
           '<rect width="1500" height="1000" fill="#963"/></svg>')

    @staticmethod
    def _png(percorso: Path) -> None:
        """Un PNG 3x2 tinta unita, senza dipendenze."""
        def blocco(tipo, dati):
            return (struct.pack(">I", len(dati)) + tipo + dati
                    + struct.pack(">I", zlib.crc32(tipo + dati)))
        righe = (b"\x00" + b"\x99\x66\x33" * 3) * 2
        percorso.write_bytes(b"\x89PNG\r\n\x1a\n"
                             + blocco(b"IHDR", struct.pack(">IIBBBBB", 3, 2, 8, 2, 0, 0, 0))
                             + blocco(b"IDAT", zlib.compress(righe)) + blocco(b"IEND", b""))

    def _typ(self, modo: str, dopo: str = "", nome: str = "v.png") -> str:
        with tempfile.TemporaryDirectory(dir=REPO) as d:
            self._png(Path(d) / "v.png")
            (Path(d) / "v.svg").write_text(self.SVG, encoding="utf-8")
            return md_to_typ(f"<!-- tavola: {modo} -->\n\n{dopo}![L'orda]({nome})\n", base=Path(d))

    def test_la_direttiva_fa_una_tavola(self):
        for modo in ("pagina", "doppia", "ruotata"):
            out = self._typ(modo)
            self.assertIn("#tavola(", out)
            self.assertIn('/v.png"', out)
            self.assertIn(f'"{modo}"', out)
            self.assertNotIn("#figura(", out)

    def test_la_direttiva_non_passa_a_un_altra_immagine(self):
        out = self._typ("doppia", dopo="Un paragrafo in mezzo.\n\n")
        self.assertNotIn("#tavola(", out)
        self.assertIn("#figura(", out)

    def test_un_svg_resta_una_figura(self):
        out = self._typ("pagina", nome="v.svg")
        self.assertNotIn("#tavola(", out)
        self.assertIn("#figura(", out)

    def test_la_direttiva_non_va_in_stampa(self):
        self.assertNotIn("tavola:", self._typ("pagina"))

    def test_didascalia_giu_e_rifilo_arrivano_al_tema(self):
        with tempfile.TemporaryDirectory(dir=REPO) as d:
            self._png(Path(d) / "v.png")
            out = md_to_typ("<!-- tavola: pagina | didascalia=L'orda | giu=3.5 -->\n\n![a](v.png)\n",
                            base=Path(d), abbondanza=3)
        for pezzo in ('didascalia: ', "L'orda", "giu: 3.5mm", "abbondanza: 3mm"):
            self.assertIn(pezzo, out)

    def test_giu_non_numerico_si_scarta(self):
        out = self._typ("pagina | giu=alto")
        self.assertIn("#tavola(", out)
        self.assertNotIn("giu:", out)

    def _disegna(self, chiamata: str, misure=(3000, 1000)):
        """La prima pagina di una tavola, letta con PyMuPDF."""
        import pymupdf
        with tempfile.TemporaryDirectory(dir=REPO) as d:
            cartella = Path(d)
            (cartella / "v.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" width="{0}" height="{1}">'
                '<rect width="{0}" height="{1}" fill="#963"/></svg>'.format(*misure),
                encoding="utf-8")
            rel = "/" + cartella.relative_to(REPO).as_posix()
            (cartella / "p.typ").write_text(
                '#import "/scripts/typst/tema-rumblingstone.typ": *\n'
                + chiamata.format(img=f"{rel}/v.svg") + "\n", encoding="utf-8")
            typst_motore.compila(
                cartella / "p.typ", cartella / "p.pdf", root=REPO,
                font=REPO / "scripts" / "fonts",
                pacchetti=REPO / "scripts" / "typst" / "packages")
            with pymupdf.open(cartella / "p.pdf") as doc:
                pagina = doc[0]
                return pagina.rect, pagina.search_for("DIDA"), pagina.get_pixmap(dpi=20)

    @unittest.skipIf(not typst_motore.disponibile(), "typst non installato")
    def test_la_didascalia_di_una_ruotata_alta_resta_nel_foglio(self):
        foglio, scritte, _ = self._disegna('#tavola("{img}", "ruotata", didascalia: "DIDA")',
                                           misure=(4000, 3000))
        self.assertTrue(scritte and all(r in foglio for r in scritte), (foglio, scritte))

    @unittest.skipIf(not typst_motore.disponibile(), "typst non installato")
    def test_giu_su_un_immagine_bassa_non_lascia_strisce(self):
        _, _, mappa = self._disegna('#tavola("{img}", "pagina", giu: 20mm)')
        self.assertNotEqual(mappa.pixel(mappa.width // 2, 1), (255, 255, 255))

    @unittest.skipIf(not typst_motore.disponibile(), "typst non installato")
    def test_tavole_col_rifilo_compilate(self):
        """doppia e `giu` col rifilo compilano e non aggiungono pagine."""
        with tempfile.TemporaryDirectory(dir=REPO) as d:
            cartella = Path(d)
            self._png(cartella / "v.png")
            rel = "/" + cartella.relative_to(REPO).as_posix()
            (cartella / "p.typ").write_text(
                '#import "/scripts/typst/tema-rumblingstone.typ": *\n'
                f'#tavola("{rel}/v.png", "pagina", abbondanza: 3mm, giu: 3.5mm)\n'
                f'#tavola("{rel}/v.png", "doppia", abbondanza: 3mm, didascalia: "x")\n'
                '#context [#metadata((here().page(), page.width.mm(), page.height.mm())) <fine>]\n',
                encoding="utf-8")
            pagina, _, _ = typst_motore.valuta(
                cartella / "p.typ", "query(<fine>).first().value", root=REPO,
                font=REPO / "scripts" / "fonts",
                pacchetti=REPO / "scripts" / "typst" / "packages")
        self.assertEqual(int(pagina), 3)

    @unittest.skipIf(not typst_motore.disponibile(), "typst non installato")
    def test_pagine_compilate(self):
        """pagina e ruotata: una pagina loro; doppia: due, a partire da una pari."""
        with tempfile.TemporaryDirectory(dir=REPO) as d:
            cartella = Path(d)
            self._png(cartella / "v.png")
            rel = "/" + cartella.relative_to(REPO).as_posix()
            for modo, attesa in (("pagina", 3), ("ruotata", 3), ("doppia", 4)):
                (cartella / "p.typ").write_text(
                    '#import "/scripts/typst/tema-rumblingstone.typ": *\n'
                    '#set page(paper: "a4", margin: 2cm, columns: 2)\n'
                    'prima\n'
                    f'#tavola("{rel}/v.png", "{modo}")\n'
                    'dopo #context [#metadata(here().page()) <dopo>]\n',
                    encoding="utf-8")
                pagina = int(typst_motore.valuta(
                    cartella / "p.typ", "query(<dopo>).first().value", root=REPO,
                    font=REPO / "scripts" / "fonts",
                    pacchetti=REPO / "scripts" / "typst" / "packages"))
                self.assertEqual(pagina, attesa, modo)


class TestCapolettera(unittest.TestCase):

    def test_solo_su_un_paragrafo_abbastanza_lungo(self):
        lungo = "Nel mezzo del cammino di nostra vita mi ritrovai per una selva " \
                "oscura, ché la diritta via era smarrita, e non è cosa da dire."
        self.assertIn("#capolettera(\"N\"", md_to_typ(lungo, capolettera=True))

    def test_un_cappello_di_due_righe_resta_com_e(self):
        self.assertNotIn("#capolettera(", md_to_typ("Due righe soltanto.", capolettera=True))


class TestFormato(unittest.TestCase):
    """A5 è il libretto: una colonna, corpo 9.6 pt.

    Sta accanto all'imposizione (ADR-0027), non al posto suo: imporre
    un volume A4 mette due pagine per foglio e scala tutto al 71%, cioè
    10.2 pt diventano ~7.2. Comporre in A5 e poi imporre tiene il corpo dove si
    legge.
    """

    def test_a4_non_dichiara_niente(self):
        """Il default non finisce nel sorgente: un artefatto pulito si legge."""
        self.assertNotIn("formato:", "\n".join(intestazione({"title": "x"})))

    def test_a5_dichiarato_al_tema(self):
        self.assertIn('formato: "a5"',
                      "\n".join(intestazione({"title": "x"}, formato="a5")))

    def test_il_tema_conosce_il_parametro(self):
        """Anti-drift: se qualcuno rinomina `formato` nel tema, qui si vede."""
        tema = (REPO / "scripts" / "typst" / "tema-rumblingstone.typ").read_text(encoding="utf-8")
        self.assertIn('formato: "a4"', tema)
        self.assertIn('formato == "a5"', tema)


class TestManifestDelRepo(unittest.TestCase):
    """Il gate, sui manifest veri: è il test che tiene onesta la parità."""

    @classmethod
    def setUpClass(cls):
        cls.schema = carica_schema()
        cls.elenco = manifest_del_repo()

    def test_ci_sono_manifest_da_controllare(self):
        self.assertGreaterEqual(len(self.elenco), 5)

    def test_tutti_i_manifest_del_repo_sono_validi(self):
        for m in self.elenco:
            with self.subTest(manifest=m.name):
                errori, _ = controlla_manifest(m, self.schema)
                self.assertEqual(errori, [])

    def test_hb_md_vecchio_viene_segnalato(self):
        # 2026-10-30: HTML rifatto, .hb.md di prima, e nessuno lo vedeva
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "c.md").write_text("# c\n\ntesto nuovo\n", encoding="utf-8")
            mp = Path(d) / "X.manifest.json"
            mp.write_text(json.dumps({"title": "x", "chapters": [{"title": "C", "file": "c.md"}]}),
                          encoding="utf-8")
            self.assertEqual(controlla_manifest(mp, self.schema)[0], [])  # senza .hb.md: libero
            (Path(d) / "X.hb.md").write_text("vecchio\n", encoding="utf-8")
            errori, _ = controlla_manifest(mp, self.schema)
            self.assertTrue(any("X.hb.md non allineato" in e for e in errori), errori)

    def test_griglia_disegnabile_stampata_viene_fermata(self):
        # la griglia vera di S-2, nell'atlante di ARC-07
        atlante = (REPO / "07_il Portale Della Forgia Eterna" / "Mappe" /
                   "ARC07-MAPPE-DEFINITIVO.md").read_text(encoding="utf-8")
        inizio = atlante.rfind("```", 0, atlante.index(" STANZA DELLA CORONA —"))
        griglia = atlante[inizio:atlante.index("```", inizio + 3) + 3] + "\n"
        with tempfile.TemporaryDirectory() as d:
            mp = Path(d) / "X.manifest.json"
            mp.write_text(json.dumps({"title": "x", "chapters": [{"title": "C", "file": "c.md"}]}),
                          encoding="utf-8")
            (Path(d) / "c.md").write_text(griglia, encoding="utf-8")
            errori, _ = controlla_manifest(mp, self.schema)
            self.assertTrue(any("stampata in c.md" in e for e in errori), errori)
            (Path(d) / "c.md").write_text(f"<!-- apparato -->\n{griglia}<!-- /apparato -->\n",
                                          encoding="utf-8")
            self.assertEqual(controlla_manifest(mp, self.schema)[0], [])

    def test_una_chiave_inventata_viene_rifiutata(self):
        with tempfile.TemporaryDirectory() as d:
            cap = Path(d) / "c.md"
            cap.write_text("# c\n\ntesto\n", encoding="utf-8")
            mp = Path(d) / "X.manifest.json"
            mp.write_text(json.dumps({"title": "x", "chapters": [{"file": "c.md"}],
                                      "cover_imagee": "z.png"}), encoding="utf-8")
            errori, _ = controlla_manifest(mp, self.schema)
            self.assertTrue(any("cover_imagee" in e for e in errori))

    def test_un_master_mancante_viene_rifiutato(self):
        with tempfile.TemporaryDirectory() as d:
            mp = Path(d) / "X.manifest.json"
            mp.write_text(json.dumps({"title": "x", "chapters": [{"file": "manca.md"}]}),
                          encoding="utf-8")
            errori, _ = controlla_manifest(mp, self.schema)
            self.assertTrue(any("master mancante" in e for e in errori))


COLOPHON_PIENO = {
    "edizione": "Edizione da tavolo",
    "versione": "v3",
    "data": "2026-09-02",
    "autori": "Il DM",
    "basato_su": "SRD 3.5 · OGL 1.0a",
    "licenza": "Materiale del DM, uso privato.",
    "nota": "Grazie al tavolo.",
}


class TestColophon(unittest.TestCase):
    """La pagina dei crediti: prima del 2026-09-02 i volumi uscivano anonimi."""

    def test_senza_la_chiave_il_volume_esce_come_prima(self):
        # Retrocompatibilità: i dieci manifest che non dichiarano un colophon
        # non devono cambiare di una virgola.
        self.assertIsNone(crediti_typ({"title": "x"}))
        self.assertEqual(colophon_html({"title": "x"}, "piede"), "")

    def test_un_colophon_vuoto_non_produce_una_pagina_bianca(self):
        self.assertIsNone(crediti_typ({"colophon": {}}))
        self.assertEqual(colophon_html({"colophon": {}}, "piede"), "")

    def test_le_voci_dichiarate_finiscono_nel_typst(self):
        typ = crediti_typ({"colophon": COLOPHON_PIENO})
        self.assertTrue(typ.startswith("colophon(voci: ("))
        for valore in ("Edizione da tavolo", "v3", "2026-09-02", "Il DM", "SRD 3.5"):
            self.assertIn(valore, typ)
        self.assertIn('licenza: "Materiale del DM, uso privato."', typ)

    def test_una_voce_sola_resta_una_tupla_valida(self):
        # `(("a", "b"))` in Typst non è un array di uno: è una parentesi.
        # Senza la virgola finale il volume non compila.
        typ = crediti_typ({"colophon": {"versione": "v1"}})
        self.assertIn('(("Versione", "v1"),)', typ)

    def test_le_voci_assenti_non_lasciano_righe_vuote(self):
        typ = crediti_typ({"colophon": {"versione": "v1", "data": "2026-01-01"}})
        self.assertNotIn('""', typ.split("licenza:")[0])

    def test_la_data_non_viene_mai_dedotta(self):
        # Un PDF che prende la data dall'orologio cambia a ogni compilazione e
        # smette di essere byte-identico: il gate di stampa verifica il contrario.
        typ = crediti_typ({"colophon": {"versione": "v1"}})
        self.assertNotIn("Data", typ)

    def test_le_due_catene_ordinano_le_voci_allo_stesso_modo(self):
        # È il test che conta: due catene che ordinano diversamente i crediti
        # producono due edizioni diverse dello stesso volume.
        self.assertEqual(VOCI_COLOPHON, VOCI_HTML)

    def test_la_catena_html_emette_le_stesse_voci(self):
        out = colophon_html({"colophon": COLOPHON_PIENO}, "piede")
        for valore in ("Edizione da tavolo", "v3", "2026-09-02", "Il DM", "SRD 3.5"):
            self.assertIn(valore, out)
        self.assertIn("Materiale del DM, uso privato.", out)
        self.assertIn("Grazie al tavolo.", out)

    def test_il_testo_del_colophon_viene_escapato(self):
        out = colophon_html({"colophon": {"nota": "<script>x</script>"}}, "p")
        self.assertNotIn("<script>", out)

    def test_una_chiave_inventata_dentro_il_colophon_viene_rifiutata(self):
        # Senza la ricorsione sugli oggetti annidati questo refuso passerebbe
        # in silenzio — cioè il difetto che lo schema esiste per impedire.
        schema = carica_schema()
        with tempfile.TemporaryDirectory() as d:
            cap = Path(d) / "c.md"
            cap.write_text("# c\n\ntesto\n", encoding="utf-8")
            mp = Path(d) / "X.manifest.json"
            mp.write_text(json.dumps({"title": "x", "chapters": [{"file": "c.md"}],
                                      "colophon": {"versionee": "v1"}}), encoding="utf-8")
            errori, _ = controlla_manifest(mp, schema)
            self.assertTrue(any("versionee" in e for e in errori), errori)

    def test_un_colophon_valido_passa_il_gate(self):
        schema = carica_schema()
        with tempfile.TemporaryDirectory() as d:
            cap = Path(d) / "c.md"
            cap.write_text("# c\n\ntesto\n", encoding="utf-8")
            mp = Path(d) / "X.manifest.json"
            mp.write_text(json.dumps({"title": "x", "chapters": [{"file": "c.md"}],
                                      "colophon": COLOPHON_PIENO}), encoding="utf-8")
            errori, _ = controlla_manifest(mp, schema)
            self.assertEqual(errori, [])


if __name__ == "__main__":
    unittest.main()


class TestEtichetteAMargineSette(unittest.TestCase):
    """R-056, seconda prova: i blocchi FATTO/LETTURA/NOME/PORTE sono prosa, non
    una griglia. Restano in colonna a 7 pt, a capo con rientro sospeso sotto
    l'etichetta, e il titolo sta con loro (nessun blocco sale sopra il suo titolo)."""

    BLOCCO = (
        "FATTO    Regina, la mula di ventidue anni, batte lo zoccolo contro l'asse e\n"
        "         non smette.\n"
        "LETTURA  Non ha fame e non ha paura del buio.\n"
        "NOME     È passato TRE volte.\n"
        "PORTE    Addestrare Animali CD 12 · COS (dormirci accanto una notte)\n"
    )

    def test_un_blocco_di_etichette_non_e_una_griglia(self):
        typ = md_to_typ("### A4 · Regina\n\n```\n" + self.BLOCCO + "```\n")
        self.assertIn("#etichette(", typ)
        self.assertNotIn("#griglia(", typ)
        self.assertNotIn("larga: true", typ)

    def test_il_testo_resta_quello_del_master(self):
        typ = md_to_typ("### A4 · Regina\n\n```\n" + self.BLOCCO + "```\n")
        for parola in ("Regina, la mula", "batte lo zoccolo", "non smette.", "TRE volte", "COS (dormirci"):
            self.assertIn(parola, typ)

    def test_il_titolo_precede_il_blocco(self):
        righe = md_to_typ("### A4 · Regina\n\n```\n" + self.BLOCCO + "```\n").split("\n")
        titolo = next(i for i, r in enumerate(righe) if "A4" in r and r.startswith("="))
        blocco = next(i for i, r in enumerate(righe) if r.startswith("#etichette("))
        self.assertLess(titolo, blocco)

    def test_una_mappa_resta_griglia(self):
        mappa = "```\n" + "+----+----+\n|    |    |\n+----+----+\n" * 3 + "```\n"
        typ = md_to_typ("### Sala\n\n" + mappa)
        self.assertIn("#griglia(", typ)
        self.assertNotIn("#etichette(", typ)

    def test_il_tema_ha_la_funzione_etichette(self):
        tema = (REPO / "scripts" / "typst" / "tema-rumblingstone.typ").read_text(encoding="utf-8")
        self.assertIn("#let etichette(", tema)


@unittest.skipIf(not typst_motore.disponibile(), "typst non installato")
class TestGrigliaLargaNonSuperata(unittest.TestCase):
    """R-056: un riquadro largo in attesa si colloca prima del testo che lo segue
    (`place.flush()`), altrimenti nel PDF le sezioni successive lo scavalcano."""

    def test_il_testo_seguente_non_scavalca_il_riquadro(self):
        with tempfile.TemporaryDirectory(dir=REPO) as d:
            typ = Path(d) / "t.typ"
            riquadro = "\\n".join(f"riga {i:02d} del riquadro largo" for i in range(30))
            typ.write_text(
                '#import "/scripts/typst/tema-rumblingstone.typ": *\n'
                '#set page(paper: "a4", columns: 2)\n'
                '#for i in range(40) [#par[prima]]\n'
                f'#griglia("{riquadro}", larga: true)\n'
                '#context [#metadata(here().page()) <dopo>]\nDOPO\n', encoding="utf-8")
            opzioni = dict(root=REPO, font=REPO / "scripts" / "fonts",
                           pacchetti=REPO / "scripts" / "typst" / "packages")
            dopo = typst_motore.valuta(typ, "query(<dopo>).first().value", **opzioni)
        # con 40 paragrafi davanti il riquadro va a pagina 2: il testo seguente con lui
        self.assertEqual(int(dopo), 2)


class TestSeguitoDelleEtichette(unittest.TestCase):
    def test_un_sotto_elenco_o_una_riga_a_colonne_resta_griglia(self):
        for coda in ("  - due\n", "         a      b      c\n"):
            typ = md_to_typ("### X\n\n```\nFATTO    uno CD 12\n" + coda + "```\n")
            self.assertNotIn("#etichette(", typ, coda)


@unittest.skipIf(not typst_motore.disponibile(), "typst non installato")
class TestPavimentoDellaGriglia(unittest.TestCase):
    """R-056: 7 pt è il pavimento; si scende solo se a 7 pt andrebbe a capo."""

    def _altezza(self, celle: int) -> float:
        with tempfile.TemporaryDirectory(dir=REPO) as d:
            typ = Path(d) / "t.typ"
            typ.write_text(
                '#import "/scripts/typst/tema-rumblingstone.typ": *\n'
                '#set page(paper: "a4")\n'
                '#let segno(n) = context [#metadata(here().position().y.pt()) #label(n)]\n'
                f'#segno("a")\n#griglia("{"m" * celle}\\n{"m" * celle}")\n#segno("b")\n',
                encoding="utf-8")
            return float(typst_motore.valuta(
                typ, "query(<b>).first().value - query(<a>).first().value",
                root=REPO, font=REPO / "scripts" / "fonts",
                pacchetti=REPO / "scripts" / "typst" / "packages"))

    def test_fra_61_celle_e_la_pagina_si_stampa_a_7_punti(self):
        self.assertGreater(self._altezza(100), self._altezza(200))

    def test_una_griglia_troppo_larga_non_va_a_capo(self):
        # due righe restano due: l'altezza è quella delle righe piccole
        self.assertLess(self._altezza(160), self._altezza(100))


class TestSchemaAsciiStampato(unittest.TestCase):
    def test_schema_a_riquadri_fuori_dall_apparato_viene_fermato(self):
        import validate_booklets as V

        disegno = "```\n" + "┌────────┐\n│ torre  │\n└────────┘\n" * 2 + "```\n"
        with tempfile.TemporaryDirectory() as d:
            m = Path(d) / "m.md"
            m.write_text("# x\n\n" + disegno, encoding="utf-8")
            self.assertEqual(len(V._schemi_ascii_stampati(m, "m.md")), 1)
            m.write_text("# x\n\n<!-- apparato -->\n" + disegno + "<!-- /apparato -->\n", encoding="utf-8")
            self.assertEqual(V._schemi_ascii_stampati(m, "m.md"), [])


class TestCopiaDelDM(unittest.TestCase):
    """La mappa col congegno nascosto non finisce fra le pagine dei giocatori."""

    def _errori(self, nome: str, tag: str, immagine: str) -> list:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / immagine).write_text("<svg/>", encoding="utf-8")
            (base / "cap.md").write_text(f"![mappa]({immagine})\n", encoding="utf-8")
            man = base / nome
            man.write_text(json.dumps({"title": "prova", "chapters": [{"title": "c", "file": "cap.md", "tag": tag}]}),
                           encoding="utf-8")
            errori, _ = controlla_manifest(man, carica_schema())
            return [e for e in errori if "copia del DM" in e]

    def test_nel_volume_dei_giocatori_e_un_errore(self):
        self.assertTrue(self._errori("X-GIOCATORI.manifest.json", "dm", "m7b-copia-DM.svg"))
        self.assertTrue(self._errori("X-GIOCATORI.manifest.json", "dm", "map05_copia-del-dm-non-mostrare.svg"))

    def test_in_un_capitolo_da_consegnare_e_un_errore(self):
        self.assertTrue(self._errori("X-BOOKLET.manifest.json", "player", "m7b-copia-DM.svg"))

    def test_nel_volume_del_dm_passa(self):
        self.assertFalse(self._errori("X-BOOKLET.manifest.json", "dm", "m7b-copia-DM.svg"))

    def test_la_copia_dei_giocatori_passa(self):
        self.assertFalse(self._errori("X-GIOCATORI.manifest.json", "player", "m7b-giocatori.svg"))


@unittest.skipIf(not typst_motore.disponibile(), "typst non installato")
class TestVariantiDelTema(unittest.TestCase):
    """Le chiavi di VARIANTE (R-169, fascicolo cieco): senza --input il libro è
    quello di sempre, con l'input la scelta arriva davvero alla pagina."""

    def _misura(self, ingressi: dict[str, str] | None = None) -> dict:
        with tempfile.TemporaryDirectory(dir=REPO) as d:
            typ = Path(d) / "v.typ"
            typ.write_text(
                '#import "/scripts/typst/tema-rumblingstone.typ": *\n'
                '#show: libro.with(titolo: "Prova")\n'
                'Testo prima.\n\n== Titolo\n'
                '#context [#metadata((x: here().position().x.cm(), y: here().position().y.cm(),'
                ' corpo: text.size.pt(), giustifica: par.justify,'
                ' rientro: par.first-line-indent.amount.to-absolute().pt())) <m>]\n'
                'Un paragrafo qualunque.\n', encoding="utf-8")
            return typst_motore.valuta(
                typ, "query(<m>).first().value", root=REPO,
                font=REPO / "scripts" / "fonts",
                pacchetti=REPO / "scripts" / "typst" / "packages", ingressi=ingressi)

    def test_senza_input_resta_il_libro_di_sempre(self):
        m = self._misura()
        self.assertAlmostEqual(m["corpo"], 10.8, places=1)
        self.assertTrue(m["giustifica"])
        self.assertGreater(m["rientro"], 0)

    def test_margini_ampi_spostano_la_gabbia(self):
        base, ampi = self._misura(), self._misura({"margini": "ampi"})
        self.assertGreater(ampi["x"], base["x"] + 0.2)

    def test_corpo_bandiera_e_rientro_arrivano_al_paragrafo(self):
        m = self._misura({"corpo": "9.6pt", "bandiera": "si", "rientro": "no"})
        self.assertAlmostEqual(m["corpo"], 9.6, places=1)
        self.assertFalse(m["giustifica"])
        self.assertEqual(m["rientro"], 0)

    def test_titoli_ariosi_scendono(self):
        base, ariosi = self._misura(), self._misura({"titoli": "ariosi"})
        self.assertGreater(ariosi["y"], base["y"])

    def test_leggi_tondo_toglie_il_corsivo_e_tiene_il_riquadro(self):
        """Strato di leggibilità (R-169): il box letto ad alta voce in tondo."""
        def stile(ingressi):
            with tempfile.TemporaryDirectory(dir=REPO) as d:
                typ = Path(d) / "l.typ"
                typ.write_text(
                    '#import "/scripts/typst/tema-rumblingstone.typ": *\n'
                    '#show: libro.with(titolo: "Prova")\n'
                    '#leggi[#context [#metadata((stile: repr(text.style), corpo: text.size.pt())) <s>]Brano.]\n',
                    encoding="utf-8")
                return typst_motore.valuta(
                    typ, "query(<s>).first().value", root=REPO,
                    font=REPO / "scripts" / "fonts",
                    pacchetti=REPO / "scripts" / "typst" / "packages", ingressi=ingressi)
        # dal 18/12 il tondo è il default (voto cieco di Jfs); il corsivo resta
        # sotto «riquadro», che il fascicolo 3 usa per rifare il libro di allora
        self.assertEqual(stile({"leggi": "riquadro"})["stile"], '"italic"')
        tondo = stile(None)
        self.assertEqual(tondo["stile"], '"normal"')
        self.assertAlmostEqual(tondo["corpo"], 10.0, places=1)

    def test_il_gruppo_leggibilita_ha_la_base_e_valori_validi(self):
        sys.path.insert(0, str(REPO / "scripts"))
        import varianti_stampa as VS
        self.assertIn("leggibilita", VS.GRUPPI)
        self.assertIn("base", VS.LEGGIBILITA)
        self.assertEqual(VS.GRUPPI["plausibili"], VS.VARIANTI)


    def test_le_partenze_cadono_su_pagina_dispari_nei_due_modi(self):
        """Fascicolo allo stesso inizio (Jfs, 16/12): la riga scelta apre una
        pagina dispari, con il libro di sempre e con la variante."""
        sys.path.insert(0, str(REPO / "scripts"))
        import varianti_stampa as VS
        paragrafo = "Parola " * 60
        corpo = "\n\n".join(f"Paragrafo {i}. {paragrafo}" for i in range(40))
        sorgente = ('#import "/scripts/typst/tema-rumblingstone.typ": *\n'
                    '#show: libro.with(titolo: "Prova")\n\n#nota[\nDentro.\n\nAncora.\n]\n\n'
                    + corpo + "\n")
        righe = sorgente.split("\n")
        self.assertEqual([i for i in VS.partenze(sorgente, "testo", 50, 1)
                          if righe[i] in ("Dentro.", "Ancora.")], [])
        scelta = righe.index(next(r for r in righe if r.startswith("Paragrafo 23.")))
        pagine = []
        for ingressi in (None, {"interlinea": "0.42em"}):
            with tempfile.TemporaryDirectory(dir=REPO) as d:
                typ = Path(d) / "v.typ"
                typ.write_text(VS.con_partenze(sorgente, {scelta: "p001"}), encoding="utf-8")
                pagine.append(typst_motore.valuta(
                    typ, f"query(<{VS.MARCA_COPPIA}>).first().location().page()", root=REPO,
                    font=REPO / "scripts" / "fonts",
                    pacchetti=REPO / "scripts" / "typst" / "packages", ingressi=ingressi))
        self.assertTrue(all(p % 2 == 1 for p in pagine), pagine)


class TestStampaDefettiARC08(unittest.TestCase):
    """Difetti del volume ARC08-S7 chiusi nel motore (la prova di stampa):
    riga d'intestazione vuota, etichetta della mappa in stampa, indice facoltativo."""

    def test_intestazione_vuota_non_si_stampa(self):
        md = "| | |\n|---|---|\n| Aspetto | Tarsamma demoniaca |\n| Voce | Un'Hammerfist |\n"
        typ = md_to_typ(md)
        self.assertIn("Aspetto", typ)
        # la prima riga di dati diventa testata: nessuna cella vuota in testa
        self.assertNotRegex(typ, r"#tabella\(2,[^\n]*\n\s*\[\],\s*\[\],")

    def test_etichetta_di_stampa_della_mappa(self):
        import export_booklet_typst as e
        with tempfile.TemporaryDirectory(dir=REPO / "scripts") as d:
            base = Path(d)
            svg = base / "mappa5.svg"
            svg.write_text('<svg><text>MAPPA 5 REVISED: Il Cuore</text></svg>', encoding="utf-8")
            old = e.CARTELLA_SVG
            e.CARTELLA_SVG = base / "_svg-stampa"
            try:
                copia = e._svg_di_stampa(svg)
                self.assertNotEqual(copia, svg)
                self.assertIn("MAPPA 5: Il Cuore", copia.read_text(encoding="utf-8"))
                # il sorgente resta com'era
                self.assertIn("MAPPA 5 REVISED", svg.read_text(encoding="utf-8"))
            finally:
                e.CARTELLA_SVG = old

    def test_indice_facoltativo_nel_manifest(self):
        import export_booklet_typst as e
        self.assertIn("indice", e.CHIAVI_NOTE)
        self.assertIn("indice: false", "\n".join(e.intestazione({"title": "t", "indice": False})))
        self.assertNotIn("indice: false", "\n".join(e.intestazione({"title": "t"})))


import export_booklet_typst as ex  # noqa: E402


class TestCancelloSchedeETestate(unittest.TestCase):
    """Punti 1 e 4 di ARC08-S7: una scheda che sta in colonna non si divide,
    una tabella non stampa una testata bianca."""

    def test_testata_vuota_non_si_emette(self):
        typ = ex.md_to_typ("|  |  |\n|---|---|\n| Aspetto | alto |\n", ex.ROOT)
        self.assertIn("testata: false", typ)
        self.assertNotIn("\n  [],\n  [],", typ)

    def test_scheda_divisa_fra_colonne(self):
        dove = lambda p, x: {"page": p, "x": f"{x}pt", "y": "50pt"}
        divisa = [["sb-inizio", "A", dove(6, 50)], ["sb-entra", "A", dove(6, 50)],
                  ["sb-fine", "A", dove(6, 310)]]
        intera = [["sb-inizio", "B", dove(6, 310)], ["sb-entra", "B", dove(6, 310)],
                  ["sb-fine", "B", dove(6, 310)]]
        alta = [["sb-inizio", "C", dove(6, 50)], ["sb-fine", "C", dove(7, 50)]]
        self.assertEqual(["A"], ex.schede_divise(divisa + intera + alta))

    @unittest.skipUnless(ex.typst_motore.disponibile(), "typst assente")
    def test_il_cancello_ferma_una_stampa_vera(self):
        with tempfile.TemporaryDirectory(dir=ex.ROOT) as d:
            typ = Path(d) / "divisa.typ"
            typ.write_text('#set page(columns: 2)\n#metadata("A") <sb-inizio>\n'
                           '#metadata("A") <sb-entra>\nsopra\n#colbreak()\nsotto\n'
                           '#metadata("A") <sb-fine>\n', encoding="utf-8")
            self.assertEqual(["A"], ex.controlla_schede(typ))

    def test_tabelle_intere_solo_se_il_manifest_le_chiede(self):
        md = "| a | b |\n|---|---|\n| 1 | 2 |\n"
        self.assertNotIn("unite:", ex.md_to_typ(md, ex.ROOT))
        ex.TABELLE_INTERE = True
        try:
            self.assertIn("unite: true", ex.md_to_typ(md, ex.ROOT))
        finally:
            ex.TABELLE_INTERE = False


class TestControlliDiStampa(unittest.TestCase):
    """Tre controlli del motore, accesi dal manifest con `controlli_stampa`
    (DEF-3): tabelle a più di due colonne a tutta pagina, titoli soli in fondo
    a una colonna o a una pagina, note di lavoro che non vanno in stampa."""

    def setUp(self):
        ex.CONTROLLI_STAMPA = True

    def tearDown(self):
        ex.CONTROLLI_STAMPA = False

    def test_tabella_a_tre_colonne_va_a_tutta_pagina(self):
        md = "| a | b | c |\n|---|---|---|\n| 1 | 2 | 3 |\n"
        self.assertIn("larga: true", ex.md_to_typ(md, ex.ROOT))

    def test_senza_controllo_la_tabella_a_tre_colonne_resta_com_era(self):
        ex.CONTROLLI_STAMPA = False
        md = "| a | b | c |\n|---|---|---|\n| 1 | 2 | 3 |\n"
        self.assertNotIn("larga: true", ex.md_to_typ(md, ex.ROOT))

    def test_read_aloud_si_stampa_da_leggere_ad_alta_voce(self):
        typ = ex.md_to_typ("> **Read-aloud — la porta.** *Il primo colpo.*\n", ex.ROOT)
        self.assertNotIn("Read-aloud", typ)
        self.assertIn("Da leggere ad alta voce", typ)

    def test_tabella_stretta_di_piu_colonne_si_segnala(self):
        dove = lambda p: {"page": p, "x": "60pt", "y": "100pt"}
        segnaposti = [["tab-colonna", 3, dove(4)], ["tab-colonna", 2, dove(5)],
                      ["tab-colonna", 4, dove(6)]]
        self.assertEqual(["3 colonne a pagina 4", "4 colonne a pagina 6"],
                         ex.tabelle_in_colonna(segnaposti))

    def test_titolo_solo_in_fondo_a_pagina_o_colonna(self):
        p = lambda pag, x, y: {"page": pag, "x": f"{x}pt", "y": f"{y}pt"}
        voci = [["titolo", "La Resistenza", p(10, 60, 700)],
                ["testo", "", p(11, 60, 40)],
                ["titolo", "Comparse", p(12, 60, 100)],
                ["testo", "", p(12, 60, 120)],
                ["titolo", "Mezzo", p(13, 60, 700)],
                ["testo", "", p(13, 300, 40)]]
        self.assertEqual(["La Resistenza", "Mezzo"], ex.titoli_soli(voci))

    def test_note_di_lavoro_non_vanno_in_stampa(self):
        testi = ["Il sergente", "Decisioni per il DM", "vedi R-268 e plans/PIANO-X.md",
                 "scripts/dm.py", "Bestiario/mostri/x.md", "Gli orchi"]
        self.assertEqual(["Decisioni per il DM", "R-268", "plans/", ".md", "scripts/", "Bestiario/", ".md"],
                         ex.residui_di_lavoro(testi))
