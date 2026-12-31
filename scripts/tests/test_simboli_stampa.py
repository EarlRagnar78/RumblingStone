"""R-348: i simboli nei booklet da stampa (conversione e controllo)."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import export_booklet_typst as ex  # noqa: E402
import misura_stampa as ms  # noqa: E402


class TestTitoli(unittest.TestCase):
    def test_nessun_simbolo_nei_titoli_a_ogni_livello(self):
        typ = ex.md_to_typ("# ⚠️ Uno\n\n## ✉ Due\n\n###### ⭐ Sei → sette\n")
        self.assertIn("= Uno", typ)
        self.assertIn("== Due", typ)
        self.assertIn("====== Sei → sette", typ)

    def test_titolo_citato_in_un_riquadro(self):
        self.assertNotIn("✅", ex.alleggerisci("> ### ✅ CANONE GIOCATO"))


class TestTesto(unittest.TestCase):
    def a(self, md):
        return ex.alleggerisci(md)

    def test_spunte_e_sigle_davanti_a_testo(self):
        self.assertEqual(self.a("✅ **giocato** e ❌ no"), "**giocato** e no")
        self.assertEqual(self.a("🔮 Artemis — la porta · 🌙 Hella"), "Artemis — la porta · Hella")
        self.assertEqual(self.a("**⏱️ Durata**"), "**Durata**")
        self.assertEqual(self.a("crollati** 🙂; il resto"), "crollati**; il resto")

    def test_cella_di_solo_simbolo_e_dato_in_coda_restano(self):
        self.assertEqual(self.a("| ✅ | ❌ |"), "| ✅ | ❌ |")
        self.assertEqual(self.a("| **1** ✅ | 🛡️ |"), "| **1** ✅ | 🛡️ |")

    def test_restano_disegnati_mappa_e_glifi(self):
        riga = "⚠️ ✉ 🟢 🟡 🔴 poi 🌱 G02, ✝️ E11, +150 ❓ e ✓ ► ① → fine"
        self.assertEqual(self.a(riga), riga)

    def test_recinti_intatti(self):
        md = "```\n✅ 🛡️ Thorik\n```"
        self.assertEqual(self.a(md), md)

    def test_sigla_citata_resta(self):
        md = "Trovi i momenti marcati 🌙.\n\n3. 🌙 **Poi** legge."
        self.assertEqual(self.a(md), md)

    def test_sigla_citata_resta_anche_dentro_un_riquadro(self):
        typ = ex.md_to_typ("Trovi i momenti marcati 🌙.\n\n> - 🌙 Poi legge")
        self.assertEqual(typ.count("🌙"), 2)
        self.assertEqual(ex.md_to_typ("> - 🌙 Poi legge", citate=frozenset("🌙")).count("🌙"), 1)

    def test_la_citazione_vuole_la_parola_intera(self):
        self.assertEqual(ex.sigle_citate("i disegnati ⚒ e i contrassegnati 🌙"), frozenset())
        self.assertEqual(ex.sigle_citate("marcata 🌙, segnati ⚒️"), {"🌙", "⚒"})

    def test_il_simbolo_che_e_il_dato_resta(self):
        for riga in ("✅ / ❌",
                     "Legenda: ✅ = vinta, ❌ = persa",
                     "**✅** entra",
                     "Solo chi ha 🛡️ o ⚒️ passa",
                     "| ✅ / ❌ | **✅** entra |"):
            self.assertEqual(self.a(riga), riga)

    def test_il_simbolo_che_decora_se_ne_va_anche_a_meta_frase(self):
        self.assertEqual(self.a("Il momento di 🛡️ Thorik"), "Il momento di Thorik")
        self.assertEqual(self.a("- ✅ «Va bene»"), "- «Va bene»")

    def test_esito_nominato_diventa_parola(self):
        self.assertEqual(self.a("il suo esito ❌ della tabella"),
                         "il suo esito di fallimento della tabella")

    def test_con_inerte_la_spunta_sparisce_senza_parole_aggiunte(self):
        md = "| C | Su Terros |\n|---|---|\n| a | ✅ +2 |\n| b | ❌ **inerte** |\n| c | ✅ |"
        fuori = self.a(md)
        self.assertIn("| a | +2 |", fuori)
        self.assertIn("| b | **inerte** |", fuori)
        self.assertIn("| c | ✅ |", fuori)  # di solo simbolo: il dato resta
        self.assertNotIn("Attivo", fuori)

    def test_il_fiorellino_non_e_in_elenco(self):
        self.assertEqual(self.a("fine ❦ qui"), "fine qui")
        self.assertEqual(ms.icone_fuori_elenco_in("a ❦"), ["❦"])


class TestStacco(unittest.TestCase):
    def test_il_segno_solo_senza_titolo_dopo(self):
        self.assertIn("#fregio()", ex.md_to_typ("uno\n\n---\n\ndue"))
        for dopo in ("## Titolo", "> ### Titolo citato", "<!-- nuova-pagina -->\n\n## T", ""):
            typ = ex.md_to_typ(f"uno\n\n---\n\n{dopo}")
            self.assertIn("#stacco()", typ, dopo)
            self.assertNotIn("#fregio()", typ, dopo)

    def test_due_stacchi_di_fila_un_segno_solo(self):
        typ = ex.md_to_typ("uno\n\n---\n\n---\n\ndue")
        self.assertEqual(typ.count("#fregio()"), 1)


class TestControllo(unittest.TestCase):
    def test_spunte_e_sigle_nel_sorgente(self):
        self.assertEqual(ms.spunte_nel_sorgente("[✅ giocato],"), ["1: ✅ giocato],"])
        self.assertEqual(len(ms.spunte_nel_sorgente("🛡️ #strong[Thorik]")), 1)
        for pulito in ("[✅],", "#strong[1] ✅],", '#griglia("✅ a")', "marcati 🌙. poi 🌙 legge"):
            self.assertEqual(ms.spunte_nel_sorgente(pulito), [], pulito)

    def test_il_controllo_non_conta_il_simbolo_che_e_il_dato(self):
        for riga in ("✅ / ❌", "Legenda: ✅ = vinta, ❌ = persa", "#strong[✅] entra",
                     "Solo chi ha 🛡️ o ⚒️ passa"):
            self.assertEqual(ms.spunte_nel_sorgente(riga), [], riga)
        self.assertEqual(len(ms.spunte_nel_sorgente("disegnati ⚒ poi ⚒ Tordek")), 1)

    def test_icone_fuori_elenco(self):
        self.assertEqual(ms.icone_fuori_elenco_in("a 🎚️ b"), ["🎚"])
        self.assertEqual(ms.icone_fuori_elenco_in("✅ drawn mancata"), ["✅"])
        self.assertEqual(ms.icone_fuori_elenco_in("🌱 ⚔ ✓ → ⬦ ═"), [])

    def test_mappe_e_diagrammi_non_contano(self):
        def pagina(*fonts):
            class Pagina:
                def get_text(self, *a):
                    spans = [{"text": "🌟 x", "font": f, "size": 9} for f in fonts]
                    return {"blocks": [{"lines": [{"spans": spans}]}]}
            return Pagina()

        self.assertEqual(ms.icone_fuori_elenco(pagina("Inconsolata-Regular", "NotoColorEmoji")), [])
        self.assertEqual(ms.icone_fuori_elenco(pagina("NewCMMath-Regular")), [])
        # codice in linea dentro una frase non scusa la riga
        self.assertEqual(ms.icone_fuori_elenco(pagina("EBGaramond-Regular", "Inconsolata-Regular")),
                         ["🌟", "🌟"])

    def test_titoli(self):
        class Pagina:
            def get_text(self, *a):
                span = {"text": "⚠ Avviso", "font": "Cinzel-SemiBold", "size": 12}
                return {"blocks": [{"lines": [{"spans": [span]}]}]}

        class Doc(list):
            def get_toc(self):
                return [[1, "✉ Echi", 1], [2, "Pulito → sì", 1]]

        trovati = ms.simboli_nei_titoli(Doc([Pagina()]))
        self.assertEqual([t for _, t in trovati], ["✉ Echi", "⚠ Avviso"])

    def test_i_tre_hanno_tetto_zero(self):
        for m in ("simboli_nei_titoli", "spunte_nel_testo", "icone_fuori_elenco"):
            self.assertIn(m, ms.CON_TETTO)


class TestElenco(unittest.TestCase):
    def test_ogni_disegno_esiste(self):
        dati = json.loads((ROOT / "scripts/typst/simboli.json").read_text(encoding="utf-8"))
        for _, file, _ in dati["disegnati"]:
            self.assertTrue((ROOT / "scripts/typst/stemmi" / file).is_file(), file)
        self.assertTrue((ROOT / "scripts/typst/stemmi/rombo.svg").is_file())



class TestSigleDiColonna(unittest.TestCase):
    """La sigla che ripete l'intestazione della sua colonna (S1 sotto «Sinergia»)."""

    TABELLA = ("| Sinergia | Effetto |\n|---|---|\n"
               "| **S1 — Paradox** (Corona) | a |\n| **S3 — Alba** | b |")

    def test_la_sigla_non_richiamata_se_ne_va_e_resta_il_nome(self):
        fuori = ex.alleggerisci(self.TABELLA)
        self.assertIn("| **Paradox** (Corona) | a |", fuori)
        self.assertIn("| **Alba** | b |", fuori)

    def test_la_sigla_richiamata_nel_capitolo_resta(self):
        fuori = ex.alleggerisci(self.TABELLA + "\n\nPoi usa S3.")
        self.assertIn("**S3 — Alba**", fuori)
        self.assertIn("| **Paradox**", fuori)

    def test_la_sigla_richiamata_da_un_altro_capitolo_resta(self):
        citate = ex.sigle_citate("vedi la sinergia S3 del capitolo II, e le sinergie S1")
        self.assertEqual(citate, {"S1", "S3"})
        self.assertEqual(ex.sigle_citate("la Corona allo stadio S3"), frozenset())
        self.assertIn("**S3 — Alba**", ex.alleggerisci(self.TABELLA, citate))

    def test_solo_le_colonne_dell_elenco(self):
        for md in ("| Serata | x |\n|---|---|\n| **S1** | a |",
                   "| Sinergia | x |\n|---|---|\n| **G1 — Alba** | a |",
                   "| x | Sinergia |\n|---|---|\n| S1 — a | b |"):
            self.assertEqual(ex.alleggerisci(md), md)

    def test_nel_master_di_terros(self):
        md = (ROOT / "07_il Portale Della Forgia Eterna/ARC07-DEF-1-PIANO-TERRA-TERROS.md"
              ).read_text(encoding="utf-8")
        typ = ex.md_to_typ(md)
        for nome in ("Paradox Blessing", "Corona+Anello attiva", "Colpo dell'Alba Oscura",
                     "Trinità Divina"):
            self.assertIn(f"#strong[{nome}]", typ.replace("\\", ""))
        self.assertNotRegex(typ, r"\bS[1-4] —")


if __name__ == "__main__":
    unittest.main()
