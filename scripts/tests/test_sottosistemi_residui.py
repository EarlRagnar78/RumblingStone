"""R-221: i sottosistemi residui entrano nei dati solo come nomi e numeri, con la loro fonte.

Primo giro: le manovre dei Tome of Battle per nome (disciplina, tipo, livello), da due fonti
per dato o da una sola dichiarata (ADR-0126 addendum 2026-12-10, D-D). Nessuna descrizione
copiata: la chiave `desc` non deve esistere in nessuna voce.
"""
from __future__ import annotations

import importlib.util
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATI = ROOT / "sistemi" / "dnd35" / "dati" / "sottosistemi_residui.toml"

CHIAVI_AMMESSE = {"nome", "disciplina", "tipo", "livello", "fonti"}
FONTI_AMMESSE = {"dndtools", "pcgen"}
DISCIPLINE = {
    "Desert Wind", "Devoted Spirit", "Diamond Mind", "Iron Heart", "Setting Sun",
    "Shadow Hand", "Stone Dragon", "Tiger Claw", "White Raven",
}
TIPI = {"Strike", "Boost", "Counter", "Stance"}


def _estrattore():
    percorso = ROOT / "plans" / "esperimenti" / "r221-sottosistemi-residui" / "estrai_sottosistemi.py"
    spec = importlib.util.spec_from_file_location("estrai_sottosistemi", percorso)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class MarcaFuoriSrd(unittest.TestCase):
    def test_il_file_dichiara_i_manuali_fuori_srd(self):
        # Rilievo di Codex sulla #954: le tabelle dei Tome of Battle e Tome of Magic (non SRD) portano la marca
        # `[Private source — ...]` della GUIDA-MARCATURE, come gs.toml.
        testa = DATI.read_text(encoding="utf-8").split("\n[tob]", 1)[0]
        self.assertIn("[Private source — Tome of Battle e Tome of Magic", testa)
        for tabella in ("[tob]", "[ombra]", "[patto]", "[truename]"):
            self.assertIn(f"\n{tabella}\n", DATI.read_text(encoding="utf-8"))


class SottosistemiResiduiTob(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = tomllib.loads(DATI.read_text(encoding="utf-8"))
        cls.tob = cls.d["tob"]
        cls.m = cls.tob["manovre"]

    def test_le_nove_discipline_ci_sono_tutte(self):
        self.assertEqual({v["disciplina"] for v in self.m}, DISCIPLINE)

    def test_solo_nomi_numeri_e_fonti(self):
        for v in self.m:
            self.assertLessEqual(set(v), CHIAVI_AMMESSE, v.get("nome"))
            self.assertNotIn("desc", v)

    def test_tipo_e_livello_validi(self):
        for v in self.m:
            self.assertIn(v["tipo"], TIPI, v["nome"])
            self.assertTrue(1 <= v["livello"] <= 9, v["nome"])

    def test_nessun_duplicato_per_disciplina(self):
        chiavi = [(v["disciplina"], v["nome"]) for v in self.m]
        self.assertEqual(len(chiavi), len(set(chiavi)))

    def test_ogni_voce_ha_fonti_dichiarate(self):
        for v in self.m:
            self.assertTrue(v["fonti"], v["nome"])
            self.assertLessEqual(set(v["fonti"]), FONTI_AMMESSE, v["nome"])

    def test_il_conto_dichiarato_torna(self):
        conti = self.tob["conti"]
        due = [v for v in self.m if set(v["fonti"]) == FONTI_AMMESSE]
        una = [v for v in self.m if len(v["fonti"]) == 1]
        self.assertEqual(conti["voci"], len(self.m))
        self.assertEqual(conti["con_due_fonti"], len(due))
        self.assertEqual(conti["con_una_fonte"], len(una))
        self.assertEqual(conti["con_due_fonti"] + conti["con_una_fonte"], conti["voci"])

    def test_discordanze_sono_dichiarate_non_risolte_in_silenzio(self):
        # una voce su cui le due fonti non concordano non entra fra le voci: sta nell'elenco
        self.assertIsInstance(self.tob["discordanze"], list)
        nomi = {v["nome"] for v in self.m}
        for d in self.tob["discordanze"]:
            self.assertNotIn(d["nome"], nomi)

    def test_ancora_nota_burning_brand(self):
        # 2° livello, Desert Wind, boost: riscontrato su due fonti (dndtools e PCGen)
        trovate = [v for v in self.m if v["nome"] == "Burning Brand"]
        self.assertEqual(len(trovate), 1)
        v = trovate[0]
        self.assertEqual((v["disciplina"], v["tipo"], v["livello"]), ("Desert Wind", "Boost", 2))
        self.assertEqual(set(v["fonti"]), FONTI_AMMESSE)

    def test_i_nomi_che_iniziano_come_una_disciplina_restano_interi(self):
        # Rilievo di Codex sulla #948: «Iron Guard's Glare», «Shadow Garrote» e «Shadow Noose»
        # erano tagliati come se il primo termine fosse il titolo di una disciplina.
        per_nome = {(v["disciplina"], v["nome"]): v for v in self.m}
        for chiave in (("Devoted Spirit", "Iron Guard's Glare"), ("Shadow Hand", "Shadow Garrote"),
                       ("Shadow Hand", "Shadow Noose")):
            self.assertIn(chiave, per_nome)
            self.assertEqual(set(per_nome[chiave]["fonti"]), FONTI_AMMESSE)
        nomi = {v["nome"] for v in self.m}
        for tagliato in ("Guard's Glare", "Garrote", "Noose"):
            self.assertNotIn(tagliato, nomi)

    def test_fonti_dichiarate_nel_file(self):
        self.assertIn("dndtools", self.tob["fonti"])
        self.assertIn("pcgen", self.tob["fonti"])

    def test_non_coperti_dichiarati(self):
        # sottosistemi che questo giro non copre: restano scritti, non inventati
        non = self.d["non_coperti"]
        nomi = {x["sottosistema"] for x in non}
        self.assertEqual(nomi, {"poteri_psionici_oltre_eph"})


class SottosistemiResiduiOmbra(unittest.TestCase):
    """Magia delle ombre del Tome of Magic: misteri per nome, categoria, percorso e livello (R-221 lotto 3)."""

    @classmethod
    def setUpClass(cls):
        cls.d = tomllib.loads(DATI.read_text(encoding="utf-8"))
        cls.o = cls.d["ombra"]
        cls.m = cls.o["misteri"]

    def test_ombra_solo_nomi_numeri_e_fonti(self):
        for v in self.m:
            self.assertLessEqual(set(v), {"nome", "categoria", "percorso", "livello", "fonti"}, v.get("nome"))
            self.assertNotIn("desc", v)
            self.assertTrue(set(v["fonti"]) <= FONTI_AMMESSE and v["fonti"], v["nome"])

    def test_ombra_i_conti_tornano_e_i_nomi_sono_unici(self):
        conti = self.o["conti"]
        self.assertEqual(conti["voci"], len(self.m))
        self.assertEqual(conti["con_due_fonti"], sum(1 for v in self.m if len(v["fonti"]) == 2))
        self.assertEqual(conti["con_due_fonti"] + conti["con_una_fonte"], conti["voci"])
        nomi = [v["nome"] for v in self.m]
        self.assertEqual(len(nomi), len(set(nomi)))

    def test_ombra_categorie_e_percorsi_del_libro(self):
        # 9 fondamentali, 7 percorsi da apprendista e 7 da iniziato di 3 misteri, 6 percorsi da maestro
        per_cat = {}
        for v in self.m:
            per_cat.setdefault(v["categoria"], []).append(v)
        self.assertEqual({c: len(x) for c, x in per_cat.items()},
                         {"fondamentale": 9, "apprendista": 21, "iniziato": 21, "maestro": 18})
        livelli = {"fondamentale": {0}, "apprendista": {1, 2, 3}, "iniziato": {4, 5, 6}, "maestro": {7, 8, 9}}
        for c, voci in per_cat.items():
            self.assertEqual({v["livello"] for v in voci}, livelli[c], c)
        for c in ("apprendista", "iniziato", "maestro"):
            percorsi = {}
            for v in per_cat[c]:
                percorsi.setdefault(v["percorso"], []).append(v["livello"])
            for nome, lv in percorsi.items():
                self.assertEqual(sorted(lv), list(range(min(lv), min(lv) + 3)), nome)
        self.assertEqual({v["percorso"] for v in per_cat["fondamentale"]}, {""})

    def test_ombra_ancore_note(self):
        per_nome = {v["nome"]: v for v in self.m}
        v = per_nome["Steel Shadows"]
        self.assertEqual((v["categoria"], v["percorso"], v["livello"]), ("apprendista", "Cloak of Shadows", 1))
        self.assertEqual(set(v["fonti"]), FONTI_AMMESSE)
        v = per_nome["Shadow Evocation, Greater"]  # nome con virgola: resta intero
        self.assertEqual((v["categoria"], v["livello"]), ("iniziato", 6))
        self.assertEqual(per_nome["Shadow Time"]["livello"], 9)
        for nome, cat, perc, liv in (("Carpet of Shadow", "apprendista", "Dark Terrain", 1),
                                     ("Step into Shadow", "iniziato", "Ebon Roads", 4),
                                     ("Prison of Night", "maestro", "Ebon Walls", 7)):
            self.assertEqual((per_nome[nome]["categoria"], per_nome[nome]["percorso"], per_nome[nome]["livello"]),
                             (cat, perc, liv))
        self.assertIn("Arrow of Dusk", per_nome)  # il primo fondamentale non si perde

    def test_ombra_i_nomi_riscontrati_solo_dopo_normalizzazione_sono_dichiarati(self):
        # PCGen scrive «Flesh Fails (Greater)» dove il sito scrive «Flesh Fails, Greater»: il confronto
        # ignora maiuscole e punteggiatura, e i cinque casi stanno nei conti invece di sparire dentro i 69.
        self.assertEqual(self.o["conti"]["nome_riscontrato_dopo_normalizzazione"], 5)
        self.assertIn("punteggiatura", self.o["nota"])

    def test_ombra_tutti_riscontrati_su_due_fonti(self):
        # il confronto per nome non lascia nessuna voce a una fonte sola: se cambia, va dichiarato
        self.assertEqual(self.o["conti"]["con_una_fonte"], 0)
        self.assertEqual({tuple(v["fonti"]) for v in self.m}, {("dndtools", "pcgen")})


class SottosistemiResiduiPatto(unittest.TestCase):
    """Patto, i vestigi del Tome of Magic: nome, livello, CD di legame, requisito speciale (R-221 lotto 4)."""

    @classmethod
    def setUpClass(cls):
        cls.d = tomllib.loads(DATI.read_text(encoding="utf-8"))
        cls.p = cls.d["patto"]
        cls.v = cls.p["vestigi"]

    def test_patto_solo_nomi_numeri_e_fonti(self):
        for v in self.v:
            self.assertLessEqual(set(v), {"nome", "livello", "epico", "cd", "requisito", "fonti"}, v["nome"])
            self.assertTrue(v["fonti"] and set(v["fonti"]) <= FONTI_AMMESSE, v["nome"])

    def test_patto_i_conti_tornano_e_i_nomi_sono_unici(self):
        conti = self.p["conti"]
        self.assertEqual(conti["voci"], len(self.v))
        due = sum(1 for v in self.v if len(v["fonti"]) == 2)
        self.assertEqual(conti["con_due_fonti"], due)
        self.assertEqual(conti["con_due_fonti"] + conti["con_una_fonte"], conti["voci"])
        nomi = [v["nome"] for v in self.v]
        self.assertEqual(len(nomi), len(set(nomi)))

    def test_patto_livelli_come_nella_tabella_del_libro(self):
        per_livello = {}
        for v in self.v:
            per_livello[v["livello"]] = per_livello.get(v["livello"], 0) + 1
        self.assertEqual(per_livello, {0: 4, 1: 5, 2: 5, 3: 6, 4: 10, 5: 5, 6: 9, 7: 3, 8: 4})
        self.assertEqual(self.p["conti"]["voci"], 51)

    def test_patto_gli_epici_non_hanno_cd_e_gli_altri_si(self):
        for v in self.v:
            self.assertEqual(v["epico"], v["livello"] == 0, v["nome"])
            self.assertEqual("cd" in v, not v["epico"], v["nome"])
            if "cd" in v:
                self.assertTrue(15 <= v["cd"] <= 35, v["nome"])

    def test_patto_i_due_astaroth_restano_distinti(self):
        per_nome = {v["nome"]: v for v in self.v}
        a = per_nome["Astaroth, Diabolus of Baator"]
        b = per_nome["Astaroth, the Unjustly Fallen"]
        self.assertEqual((a["livello"], a["cd"], a["requisito"]), (4, 20, True))
        self.assertEqual((b["livello"], b["cd"], b["requisito"]), (4, 22, False))
        self.assertNotIn("Astaroth", per_nome)

    def test_patto_ancore_note_su_due_fonti(self):
        per_nome = {v["nome"]: v for v in self.v}
        for nome, livello, cd, req in (("Amon", 1, 20, True), ("Ronove", 1, 15, True), ("Karsus", 3, 25, True),
                                       ("Orthos", 8, 35, True), ("Tenebrous", 4, 21, True)):
            v = per_nome[nome]
            self.assertEqual((v["livello"], v["cd"], v["requisito"]), (livello, cd, req), nome)
            self.assertEqual(set(v["fonti"]), FONTI_AMMESSE, nome)

    def test_patto_le_voci_a_una_fonte_sono_dichiarate_e_senza_discordanze(self):
        una = [v for v in self.v if len(v["fonti"]) == 1]
        self.assertEqual(self.p["conti"]["con_una_fonte"], len(una))
        self.assertTrue(all(v["fonti"] == ["dndtools"] for v in una))
        self.assertEqual(self.p["conti"]["discordanze"], 0)
        self.assertNotIn("discordanze", self.p)


class SottosistemiResiduiTruename(unittest.TestCase):
    """Truenaming, gli enunciati del Tome of Magic: nome, lessico, livello, una sola fonte dichiarata (R-221 lotto 5)."""

    @classmethod
    def setUpClass(cls):
        cls.d = tomllib.loads(DATI.read_text(encoding="utf-8"))
        cls.t = cls.d["truename"]
        cls.v = cls.t["enunciati"]

    def test_truename_solo_nomi_numeri_e_fonte_dichiarata(self):
        for v in self.v:
            self.assertEqual(set(v), {"nome", "lessico", "livello", "fonti"}, v.get("nome"))
            self.assertEqual(v["fonti"], ["dndtools"], v["nome"])
        self.assertEqual(self.t["conti"], {"voci": 65, "con_due_fonti": 0, "con_una_fonte": 65})
        self.assertIn("ADR-0126", self.t["nota"])

    def test_truename_conti_per_lessico_e_livello(self):
        per = {}
        for v in self.v:
            per[(v["lessico"], v["livello"])] = per.get((v["lessico"], v["livello"]), 0) + 1
        self.assertEqual(len(self.v), 65)
        self.assertEqual({k: n for k, n in per.items() if k[0] == "Evolving Mind"},
                         {("Evolving Mind", 1): 5, ("Evolving Mind", 2): 8, ("Evolving Mind", 3): 8,
                          ("Evolving Mind", 4): 8, ("Evolving Mind", 5): 8, ("Evolving Mind", 6): 6})
        self.assertEqual({k: n for k, n in per.items() if k[0] == "Crafted Tool"},
                         {("Crafted Tool", l): 2 for l in range(1, 6)})
        self.assertEqual({k: n for k, n in per.items() if k[0] == "Perfected Map"},
                         {("Perfected Map", l): 3 for l in range(1, 5)})

    def test_truename_nomi_unici_senza_caratteri_di_sostituzione(self):
        nomi = [v["nome"] for v in self.v]
        self.assertEqual(len(nomi), len(set(nomi)))
        for n in nomi:
            self.assertNotIn("\ufffd", n)

    def test_truename_ancore_note(self):
        per_nome = {v["nome"]: v for v in self.v}
        for nome, lessico, livello in (("Defensive Edge", "Evolving Mind", 1), ("Knight's Puissance", "Evolving Mind", 1),
                                        ("Archer's Eye", "Evolving Mind", 2), ("Keen Weapon", "Crafted Tool", 1),
                                        ("Word of Nurturing, Greater", "Evolving Mind", 6),
                                        ("Deny Passage", "Perfected Map", 4),
                                        ("Master of the Four Winds", "Perfected Map", 3)):
            self.assertEqual((per_nome[nome]["lessico"], per_nome[nome]["livello"]), (lessico, livello), nome)
        self.assertNotIn("Knights Puissance", per_nome)

    def _pagina(self, schede_livelli=(1, 1, 2)):
        elenco = ("LEXICON OF THE EVOLVING MIND 1ST-LEVEL UTTERANCES Knight\ufffds Puissance : Ally gains +2. "
                  "Word of Nurturing, Minor : Heal. 2ND-LEVEL UTTERANCES Archer\ufffds Eye : See. "
                  "LEXICON OF THE CRAFTED TOOL 1ST-LEVEL UTTERANCES Keen Weapon : Edge. ")
        dettagli = ("LEXICON OF THE EVOLVING MIND Utterances form the bulk. "
                    f"KNIGHT\u2019S PUISSANCE Level: {schede_livelli[0]} Duration: 1 round "
                    f"WORD OF NURTURING, MINOR Level: {schede_livelli[1]} Duration: 1 round "
                    f"ARCHER\u2019S EYE Level: {schede_livelli[2]} Duration: 1 round "
                    "KEEN WEAPON Level: 1 Duration: 1 round")
        return f"<html><body>{elenco}{dettagli}</body></html>"

    def _leggi(self, pagina, **kw):
        import tempfile
        with tempfile.TemporaryDirectory() as cartella:
            f = Path(cartella) / "u.html"
            f.write_text(pagina, encoding="utf-8")
            return _estrattore().enunciati_dndtools(f, **kw)

    def test_truename_il_parser_ripristina_gli_apostrofi_e_divide_per_lessico(self):
        voci = self._leggi(self._pagina((1, 1, 2)), attesi=4, gruppi=3)
        per_nome = {v["nome"]: (v["lessico"], v["livello"]) for v in voci}
        self.assertEqual(per_nome, {"Knight's Puissance": ("Evolving Mind", 1), "Word of Nurturing, Minor": ("Evolving Mind", 1),
                                    "Archer's Eye": ("Evolving Mind", 2), "Keen Weapon": ("Crafted Tool", 1)})

    def test_truename_il_parser_ferma_un_livello_discorde_fra_elenco_e_scheda(self):
        with self.assertRaises(SystemExit) as r:
            self._leggi(self._pagina((1, 2, 1)), attesi=4, gruppi=3)  # il livello della scheda di «Word of Nurturing» è sbagliato
        self.assertIn("livello discorde", str(r.exception))

    def test_truename_il_parser_ferma_i_conti_sbagliati(self):
        with self.assertRaises(SystemExit) as r:
            self._leggi(self._pagina((1, 1, 2)))  # attesi di default: i 65 del libro
        self.assertIn("conti attesi", str(r.exception))


UNO_INCARNATE = {"Incarnate": 1, "Soulborn": 0, "Totemist": 0}


class SottosistemiResiduiIncarnum(unittest.TestCase):
    """Incarnum, i soulmeld del Magic of Incarnum: nome, classe, chakra, fonte unica dichiarata (R-221 lotto 6)."""

    CHAKRA = {"Arms", "Brow", "Crown", "Feet", "Hands", "Heart", "Shoulders", "Soul", "Throat", "Totem", "Waist"}

    @classmethod
    def setUpClass(cls):
        cls.d = tomllib.loads(DATI.read_text(encoding="utf-8"))
        cls.i = cls.d["incarnum"]
        cls.v = cls.i["soulmeld"]

    def test_incarnum_solo_nomi_classi_chakra_e_fonte_dichiarata(self):
        for v in self.v:
            self.assertEqual(set(v), {"nome", "classe", "chakre", "fonti"}, v.get("nome"))
            self.assertEqual(v["fonti"], ["pcgen"], v["nome"])
            self.assertTrue(v["chakre"] and set(v["chakre"]) <= self.CHAKRA, v["nome"])
        self.assertEqual(self.i["fonti"], ["pcgen"])
        self.assertIn("ADR-0126", self.i["nota"])

    def test_incarnum_i_conti_tornano(self):
        self.assertEqual(self.i["conti"], {"voci": 117, "nomi": 89, "con_due_fonti": 0, "con_una_fonte": 117})
        self.assertEqual(len(self.v), 117)
        self.assertEqual(len({v["nome"] for v in self.v}), 89)
        coppie = [(v["classe"], v["nome"]) for v in self.v]
        self.assertEqual(len(coppie), len(set(coppie)))
        per_classe = {}
        for v in self.v:
            per_classe[v["classe"]] = per_classe.get(v["classe"], 0) + 1
        self.assertEqual(per_classe, {"Incarnate": 47, "Soulborn": 32, "Totemist": 38})

    def test_incarnum_senza_varianti_legate_o_libere(self):
        for v in self.v:
            self.assertNotIn("(", v["nome"], v["nome"])  # «Acrobat Boots (Feet)» e «(Unbound)» non sono soulmeld a sé

    def test_incarnum_ancore_note(self):
        per = {(v["classe"], v["nome"]): v["chakre"] for v in self.v}
        self.assertEqual(per[("Incarnate", "Acrobat Boots")], ["Feet"])
        self.assertEqual(per[("Incarnate", "Adamant Pauldrons")], ["Shoulders"])
        self.assertEqual(per[("Incarnate", "Lammasu Mantle")], ["Arms", "Shoulders"])
        self.assertEqual(per[("Totemist", "Lammasu Mantle")], ["Arms", "Shoulders", "Totem"])

    def test_incarnum_il_parser_ignora_le_varianti_e_ferma_i_doppioni(self):
        import tempfile
        base = ("Boots\tKEY:Incarnate Soulmeld ~ Boots\tTYPE:SpecialQuality.Soulmeld.ChakraFeet.Incarnate\n"
                "Boots (Feet)\tKEY:Incarnate Soulmeld ~ Boots (Feet)\tTYPE:SpecialQuality.IncarnateSoulmeldApplied.Boot\n"
                "Boots (Unbound)\tKEY:Incarnate Soulmeld ~ Boots (Unbound)\tTYPE:SpecialQuality.IncarnateSoulmeldApplied\n")
        with tempfile.TemporaryDirectory() as cartella:
            f = Path(cartella) / "m.lst"
            f.write_text(base, encoding="utf-8")
            self.assertEqual(_estrattore().soulmeld_pcgen(f, attesi=UNO_INCARNATE), [{"nome": "Boots", "classe": "Incarnate", "chakre": ["Feet"]}])
            f.write_text(base + base.splitlines()[0] + "\n", encoding="utf-8")
            with self.assertRaises(SystemExit):
                _estrattore().soulmeld_pcgen(f, attesi=UNO_INCARNATE)
            f.write_text("X\tKEY:Soulborn Soulmeld ~ X\tTYPE:SpecialQuality.Soulmeld.ChakraNowhere\n", encoding="utf-8")
            with self.assertRaises(SystemExit):
                _estrattore().soulmeld_pcgen(f, attesi={"Incarnate": 0, "Soulborn": 1, "Totemist": 0})

    def test_incarnum_un_lst_incompleto_ferma_l_estrattore(self):
        import tempfile
        riga = "Prova\tKEY:Totemist Soulmeld ~ Prova\tTYPE:SpecialQuality.Soulmeld.ChakraArms\n"
        with tempfile.TemporaryDirectory() as cartella:
            f = Path(cartella) / "m.lst"
            f.write_text(riga, encoding="utf-8")
            with self.assertRaises(SystemExit) as r:
                _estrattore().soulmeld_pcgen(f)  # attesi di default: i conti del libro
            self.assertIn("conti attesi", str(r.exception))
            self.assertEqual(len(_estrattore().soulmeld_pcgen(f, attesi={"Incarnate": 0, "Soulborn": 0, "Totemist": 1})), 1)


class ConfrontoVestigi(unittest.TestCase):
    """unisci_vestigi: il confronto per nome non nasconde le discordanze, epici compresi."""

    @classmethod
    def setUpClass(cls):
        cls.e = _estrattore()

    def test_vestigio_concorde_ha_due_fonti(self):
        dnd = [{"nome": "Amon", "livello": 1, "dc": 20, "requisito": True}]
        pc = {"Amon": {"livello": 1, "dc": 20, "requisito": True}}
        voci, disc, solo = self.e.unisci_vestigi(dnd, pc)
        self.assertEqual((voci[0]["fonti"], disc, solo), (["dndtools", "pcgen"], [], []))

    def test_cd_diversa_e_una_discordanza_fuori_dalle_voci(self):
        dnd = [{"nome": "Amon", "livello": 1, "dc": 20, "requisito": True}]
        pc = {"Amon": {"livello": 1, "dc": 21, "requisito": True}}
        voci, disc, _ = self.e.unisci_vestigi(dnd, pc)
        self.assertEqual((voci, [d["nome"] for d in disc]), ([], ["Amon"]))

    def test_un_epico_senza_cd_che_in_pcgen_ha_una_cd_e_una_discordanza(self):
        dnd = [{"nome": "Gaia", "livello": 0, "dc": None, "requisito": True}]
        pc = {"Gaia": {"livello": 9, "dc": 30, "requisito": True}}
        voci, disc, _ = self.e.unisci_vestigi(dnd, pc)
        self.assertEqual((voci, [d["nome"] for d in disc]), ([], ["Gaia"]))

    def test_nome_con_punteggiatura_diversa_si_riscontra_e_solo_pcgen_si_dichiara(self):
        dnd = [{"nome": "Dahlver-Nar", "livello": 2, "dc": 17, "requisito": True}]
        pc = {"Dahlver Nar": {"livello": 2, "dc": 17, "requisito": True}, "Fantasma": {"livello": 1, "dc": 15, "requisito": False}}
        voci, disc, solo = self.e.unisci_vestigi(dnd, pc)
        self.assertEqual((voci[0]["fonti"], disc, solo), (["dndtools", "pcgen"], [], ["Fantasma"]))

    def test_senza_pcgen_la_voce_e_a_fonte_unica_dichiarata(self):
        dnd = [{"nome": "Kas", "livello": 4, "dc": 25, "requisito": False}]
        voci, disc, solo = self.e.unisci_vestigi(dnd, {})
        self.assertEqual((voci[0]["fonti"], disc, solo), (["dndtools"], [], []))


class SottosistemiResiduiPoteri(unittest.TestCase):
    """Poteri psionici dell'SRD (Expanded Psionics Handbook) per nome, lista e livello, a due fonti (R-221 lotto 7)."""

    PSION_WILDER = {1: 42, 2: 29, 3: 22, 4: 17, 5: 12, 6: 12, 7: 12, 8: 8, 9: 7}
    PSYCHIC_WARRIOR = {1: 34, 2: 23, 3: 16, 4: 11, 5: 5, 6: 5}

    @classmethod
    def setUpClass(cls):
        cls.d = tomllib.loads(DATI.read_text(encoding="utf-8"))
        cls.p = cls.d["poteri"]
        cls.v = cls.p["poteri"]
        cls.e = _estrattore()

    def test_poteri_i_conti_del_libro_per_lista_e_livello(self):
        for lista, attesi in (("psion_wilder", self.PSION_WILDER), ("psychic_warrior", self.PSYCHIC_WARRIOR)):
            conto = {}
            for v in self.v:
                if v["lista"] == lista:
                    conto[v["livello"]] = conto.get(v["livello"], 0) + 1
            self.assertEqual(conto, attesi, lista)
        self.assertEqual(len(self.v), 255)

    def test_poteri_conti_dichiarati_e_due_fonti_concordi(self):
        c = self.p["conti"]
        self.assertEqual((c["voci"], c["psion_wilder"], c["psychic_warrior"]), (255, 161, 94))
        self.assertEqual((c["con_due_fonti"], c["con_una_fonte"]), (255, 0))
        self.assertEqual(c["nome_riscontrato_dopo_normalizzazione"], 2)  # Déjà Vu e Insanity
        self.assertTrue(all(v["fonti"] == ["dndtools", "pcgen"] for v in self.v))

    def test_poteri_una_voce_per_lista_e_nome_senza_descrizioni(self):
        chiavi = [(v["lista"], v["nome"]) for v in self.v]
        self.assertEqual(len(chiavi), len(set(chiavi)))
        for v in self.v:
            self.assertEqual(set(v), {"nome", "lista", "livello", "fonti"})

    def test_poteri_il_nome_e_quello_dell_srd(self):
        nomi = {v["nome"] for v in self.v}
        self.assertIn("Déjà Vu", nomi)
        self.assertIn("Insanity", nomi)
        self.assertNotIn("Insanity, Psionic", nomi)

    def test_poteri_il_parser_legge_liste_e_livelli_e_ferma_un_doppione(self):
        import tempfile
        pagina = ("<h6>1ST-LEVEL PSION/WILDER POWERS</h6>"
                  '<p class="initial"><b><a href="#a">Alfa</a></b>: x</p>'
                  '<h6>2ND-LEVEL PSYCHIC WARRIOR POWERS</h6>'
                  '<p class="initial"><b><a href="#b">Beta</a></b>: y</p>'
                  '<h6>EGOIST (PSYCHOMETABOLISM) DISCIPLINE POWERS</h6>'
                  '<p class="initial"><b><a href="#c">Gamma</a></b>: z</p>')
        with tempfile.TemporaryDirectory() as cartella:
            f = Path(cartella) / "p.html"
            f.write_text(pagina, encoding="utf-8")
            self.assertEqual(self.e.poteri_dndtools(f), {("psion_wilder", "Alfa"): 1, ("psychic_warrior", "Beta"): 2})
            f.write_text(pagina.replace("Beta", "Alfa").replace("2ND-LEVEL PSYCHIC WARRIOR", "2ND-LEVEL PSION/WILDER"), encoding="utf-8")
            with self.assertRaises(SystemExit):
                self.e.poteri_dndtools(f)

    def test_poteri_pcgen_salta_le_voci_con_condizione_di_disciplina(self):
        import tempfile
        riga = lambda n, c: f"{n}\t\tTYPE:Psionic\t{c}\tSCHOOL:X\n"
        testo = (riga("Uno", "CLASSES:Psychic Warrior=2\tCLASSES:Psion=2[PREVARGTEQ:PsionicEgoist,1]")
                 + riga("Due", "CLASSES:Psion,Wilder=5") + riga("Tre", "CLASSES:Psion=4[PREVARGTEQ:PsionicSeer,1]\tCLASSES:PsiSpell=4"))
        with tempfile.TemporaryDirectory() as cartella:
            f = Path(cartella) / "x.lst"
            f.write_text(testo, encoding="utf-8")
            self.assertEqual(self.e.poteri_pcgen(f), {("psychic_warrior", "Uno"): 2, ("psion_wilder", "Due"): 5})

    def test_poteri_pcgen_scarta_la_sola_parte_condizionata_di_un_campo_con_pipe(self):
        import tempfile
        riga = lambda n, c: f"{n}\t\tTYPE:Psionic\t{c}\tSCHOOL:X\n"
        testo = (riga("Uno", "CLASSES:Psychic Warrior=2|Psion=3[PREVARGTEQ:PsionicNomad,1]")
                 + riga("Due", "CLASSES:Psion=3[PREVARGTEQ:PsionicSeer,1]|Wilder=4")
                 + riga("Tre", "CLASSES:Psychic Warrior=2|Psion,Wilder=3"))
        with tempfile.TemporaryDirectory() as cartella:
            f = Path(cartella) / "x.lst"
            f.write_text(testo, encoding="utf-8")
            self.assertEqual(self.e.poteri_pcgen(f), {("psychic_warrior", "Uno"): 2, ("psion_wilder", "Due"): 4,
                                                      ("psychic_warrior", "Tre"): 2, ("psion_wilder", "Tre"): 3})

    def test_poteri_unisci_normalizza_gli_accenti_e_ferma_i_livelli_discordi(self):
        dnd = {("psion_wilder", "Déjà Vu"): 1, ("psion_wilder", "Insanity"): 7, ("psychic_warrior", "Alfa"): 2}
        pc = {("psion_wilder", "Deja Vu"): 1, ("psion_wilder", "Insanity, Psionic"): 7, ("psychic_warrior", "Alfa"): 3,
              ("psion_wilder", "Fantasma"): 1}
        voci, disc, solo, norm = self.e.unisci_poteri(dnd, pc)
        self.assertEqual(sorted(v["nome"] for v in voci), ["Déjà Vu", "Insanity"])
        self.assertEqual([d["nome"] for d in disc], ["Alfa"])
        self.assertEqual((solo, norm), (["Fantasma"], 2))


if __name__ == "__main__":
    unittest.main()
