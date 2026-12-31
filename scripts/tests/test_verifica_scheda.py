"""verifica_scheda.py: talenti e numeri di una scheda in una chiamata (ADR-0124)."""
from __future__ import annotations

import io
import json
import re
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import verifica_scheda as V  # noqa: E402

ABISHAI = ROOT / "Bestiario" / "mostri" / "abishai-azzurro-mano-cr11.md"
KRUSK = ROOT / "Bestiario" / "villain" / "krusk-sfondacancelli-cr14.md"


class Scheda(unittest.TestCase):
    def _esegui(self, *argv):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = V.main([*argv, "--json"])
        return rc, json.loads(buf.getvalue())

    def test_scheda_pulita(self):
        rc, d = self._esegui(str(ABISHAI), "--check")
        self.assertEqual((rc, d["violazioni"]), (0, []))

    def test_talenti_e_numeri_nella_stessa_uscita(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / KRUSK.name
            testo = KRUSK.read_text(encoding="utf-8")
            # un BAB sbagliato e un talento senza il suo prerequisito
            testo = testo.replace("Duro a morire", "Duro a morire, Tiro Preciso", 1)
            testo = re.sub(r"(BAB \+)(\d+)", lambda m: m.group(1) + str(int(m.group(2)) + 3), testo)
            p.write_text(testo, encoding="utf-8")
            rc, d = self._esegui(str(p), "--check")
        self.assertEqual(rc, 1)
        voci = d["violazioni"] + d["non_verificabili"]
        self.assertIn(("talenti", "talento"), {(x["verifica"], x["regola"]) for x in voci})
        for x in d["violazioni"]:
            self.assertTrue({"file", "riga", "verifica", "regola", "atteso", "ha", "fonte"} <= set(x), x)

    def test_un_numero_sbagliato_si_vede_e_corretto_sparisce(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / ABISHAI.name
            giusto = ABISHAI.read_text(encoding="utf-8")
            p.write_text(giusto.replace("BAB +14", "BAB +16"), encoding="utf-8")
            rc, d = self._esegui(str(p), "--check")
            v = [x for x in d["violazioni"] if x["regola"] == "numero.BAB"]
            self.assertEqual((rc, [(x["ha"], x["atteso"]) for x in v]), (1, [(16, 14)]))
            self.assertIsNotNone(v[0]["riga"])
            # l'agente corregge col valore atteso e richiama
            p.write_text(p.read_text(encoding="utf-8").replace("BAB +16", f"BAB +{v[0]['atteso']}"),
                         encoding="utf-8")
            self.assertEqual(self._esegui(str(p), "--check")[0], 0)

    def test_dossier_i_numeri_non_si_giudicano(self):
        p = ROOT / "Bestiario" / "png" / "Lythiel" / "Lythiel.md"
        _, d = self._esegui(str(p))
        self.assertFalse([x for x in d["violazioni"] if x["verifica"] == "numeri"])

    def test_gradi_di_abilita_gonfiati(self):
        # un'abilità alzata di 20: i gradi minimi superano il massimo (dadi vita + 3)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / ABISHAI.name
            testo = ABISHAI.read_text(encoding="utf-8")
            self.assertEqual(V.abilita(ABISHAI), ([], []))
            riga = next(r for r in testo.splitlines() if V.RIGA_ABILITA.search(r))
            nuova = re.sub(r"\+(\d+)", lambda m: f"+{int(m.group(1)) + 20}", riga, count=1) \
                if not V.RIGA_ABILITA.search(riga).start(1) else None
            m = V.RIGA_ABILITA.search(riga)
            gonfia = re.sub(r"\+(\d+)", lambda k: f"+{int(k.group(1)) + 20}", m.group(1), count=1)
            p.write_text(testo.replace(riga, riga[:m.start(1)] + gonfia + riga[m.end(1):]), encoding="utf-8")
            del nuova
            viol, _ = V.abilita(p)
        self.assertIn("gradi.massimo", {x["regola"] for x in viol})
        v = next(x for x in viol if x["regola"] == "gradi.massimo")
        self.assertGreater(v["ha"], v["atteso"])

    def test_gradi_classe_fuori_dal_plugin_non_si_giudica(self):
        # Krusk ha il Berserker Furioso, che dal 2026-11-12 il plugin conosce
        # (classi_manuali.toml): la classe ignota qui è inventata.
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / KRUSK.name
            p.write_text(KRUSK.read_text(encoding="utf-8").replace("Berserker Furioso 7", "Spaccatutto di Nessuno 7"),
                         encoding="utf-8")
            viol, nv = V.abilita(p)
        self.assertEqual(viol, [])
        self.assertTrue(any(x["regola"] == "gradi.punti" for x in nv))
        self.assertEqual(V.abilita(KRUSK), ([], []))

    def test_regole_dei_gradi_nei_due_plugin(self):
        from dmcore import sistemi as S
        d35, pf = S.dati("dnd35", "creature.gradi"), S.dati("pf1e", "creature.gradi")
        self.assertEqual((d35["regole"]["massimo_piu"], d35["regole"]["primo_dado"]), (3, 4))
        self.assertEqual((pf["regole"]["massimo_piu"], pf["regole"]["primo_dado"]), (0, 1))
        self.assertEqual((d35["classi"]["rogue"], d35["tipi"]["outsider"], d35["chiave"]["hide"]), (8, 8, "Des"))
        self.assertEqual((pf["classi"]["rogue"]["gradi"], pf["tipi"]["outsider"], pf["chiave"]["stealth"]),
                         (8, 6, "Des"))

    def test_sola_lettura(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / KRUSK.name
            shutil.copy(KRUSK, p)
            prima = p.read_bytes()
            self._esegui(str(p))
            self.assertEqual(p.read_bytes(), prima)

    def test_percorso_inesistente(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(V.main(["non/esiste.md"]), 2)


class ClassiDeiManuali(unittest.TestCase):
    """Le classi 3.5 fuori SRD (classi_manuali.toml, ADR-0124 §8)."""

    def test_classe_dei_manuali_entra_nei_conti(self):
        from dmcore import progressione as P
        assert P.classe("warlock") == (6, ("vol",), 0.75)
        assert P.classe("berserker furioso") == P.classe("frenzied berserker")
        # il Ninja (Complete Adventurer) sta solo nella pagina fuori sitemap di dndtools (R-212)
        assert P.classe("ninja") == (6, ("rifl",), 0.75)
        # il Lord of Tides (Sandstorm): l'indice di dndtools ha il collegamento rotto (R-213)
        assert P.classe("lord of tides") == (8, ("temp", "vol"), 0.75)
        # una classe dell'SRD non viene mai sostituita da un manuale
        assert P.classe("fighter") == (10, ("temp",), 1.0)


    def test_classe_dei_manuali_solo_a_nome_intero(self):
        from dmcore import progressione as P
        # «tempest» (Complete Adventurer) non deve leggere «Cantore delle tempeste 2»
        assert P.CLASSE_LIVELLO.findall("Bardo 12 / Cantore delle tempeste 2") == [("Bardo", "12")]
        assert P.CLASSE_LIVELLO.findall("Umano Warlock 6") == [("Warlock", "6")]
        assert P.CLASSE_LIVELLO.findall("Guerriera 4") == [("Guerrier", "4")]


    def test_classe_su_cui_le_fonti_divergono_resta_sconosciuta(self):
        from dmcore import progressione as P
        from dmcore import sistemi as S
        manuali = S.dati("dnd35", "creature.costruzione")["classi_manuali"]
        divergenti = [n for n, v in manuali.items() if v.get("diverge")]
        assert divergenti and all(P.classe(n) is None for n in divergenti)
        assert all(not P.manuale_affidabile(manuali[n]) for n in divergenti)


    def test_punti_abilita_di_una_classe_dei_manuali(self):
        import verifica_scheda as VS
        from dmcore import sistemi as S
        regole = S.dati("dnd35", "creature.gradi")
        assert VS._punti_di_classe(regole, "scout") == 8
        assert VS._punti_di_classe(regole, "fighter") == 2



class Incantesimi(unittest.TestCase):
    """Gli incantesimi scritti per livello contro le liste del plugin (ADR-0124 §10)."""

    SCHEDA = ("# Prova\n\n```statblocco\ngs: 5\ntipo: Medium humanoid (human), Chierico 5, LN\n```\n\n"
              "**Incantesimi da chierico** (LI 5, CD 13 + livello):\n"
              "- 3° (2+1): *dissolvi magie*, *preghiera*; dominio: *protezione dall'energia*\n"
              "- 2° (3+1): *aiuto*, *blocca persone* (CD 15)\n"
              "- 1° (4+1): *benedizione*, *scudo della fede*\n")

    def _giudica(self, testo):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "prova-cr5.md"
            p.write_text(testo, encoding="utf-8")
            return V.incantesimi(p)

    def test_scheda_pulita(self):
        self.assertEqual(self._giudica(self.SCHEDA), ([], []))

    def test_livello_troppo_basso(self):
        viol, _ = self._giudica(self.SCHEDA.replace("*benedizione*", "*benedizione*, *colpo infuocato*"))
        self.assertEqual([(v["regola"], v["atteso"], v["ha"]) for v in viol], [("incantesimo.livello", 5, 1)])

    def test_fuori_lista(self):
        viol, _ = self._giudica(self.SCHEDA.replace("*aiuto*", "*palla di fuoco*"))
        self.assertEqual([v["regola"] for v in viol], ["incantesimo.lista"])
        self.assertEqual(viol[0]["riga"], 10)

    def test_slot_piu_alto_si_accetta(self):
        self.assertEqual(self._giudica(self.SCHEDA.replace("*preghiera*", "*preghiera*, *benedizione*"))[0], [])

    def test_nome_fuori_dalle_liste_non_si_giudica(self):
        viol, nv = self._giudica(self.SCHEDA.replace("*aiuto*", "*lampo oscuro di Nessuno*"))
        self.assertEqual(viol, [])
        self.assertEqual([x["regola"] for x in nv], ["incantesimo.nome"])

    def test_virgola_dentro_la_parentesi_non_spezza_il_nome(self):
        """«(1 round, poi Volontà nega)» non diventa un incantesimo «poi Volontà nega)» (2026-11-27)."""
        self.assertEqual(self._giudica(self.SCHEDA.replace("*blocca persone* (CD 15)",
                                                           "*blocca persone* (CD 15) (1 round, poi Volontà nega)")), ([], []))

    def test_forma_inglese_greater_si_legge(self):
        """«greater dispel magic» è «Dispel Magic, Greater» dell'SRD: di 6° per il chierico."""
        viol, nv = self._giudica(self.SCHEDA.replace("*benedizione*", "*benedizione*, *greater dispel magic*"))
        self.assertEqual(nv, [])
        self.assertEqual([(v["regola"], v["atteso"]) for v in viol], [("incantesimo.livello", 6)])

    def test_variante_del_lessico_si_legge(self):
        """«Risata incontenibile» senza Tasha è una variante del lessico: fuori lista per il chierico."""
        viol, nv = self._giudica(self.SCHEDA.replace("*aiuto*", "*risata incontenibile*"))
        self.assertEqual(nv, [])
        self.assertEqual([v["regola"] for v in viol], ["incantesimo.lista"])

    def test_senza_classe_da_nessuna_parte_non_si_giudica(self):
        self.assertEqual(self._giudica(self.SCHEDA.replace("Incantesimi da chierico", "Incantesimi")
                                       .replace("Chierico 5, ", "").replace("*aiuto*", "*palla di fuoco*")), ([], []))

    def test_intestazione_senza_classe_prende_quella_del_tipo(self):
        """«Prepared Spells:» non nomina la classe: vale l'unica classe incantatrice
        scritta con il livello più sopra (erano 94 righe su 203 fuori dal controllo)."""
        viol, _ = self._giudica(self.SCHEDA.replace("Incantesimi da chierico", "Incantesimi")
                                .replace("*aiuto*", "*palla di fuoco*"))
        self.assertEqual([(v["regola"], v["atteso"]) for v in viol], [("incantesimo.lista", "lista cleric")])

    def test_righe_fra_intestazione_e_lista(self):
        testo = self.SCHEDA.replace("livello):\n", "livello):\n\n- Livello incantatore 5.\n- Esempio di preparazione:\n")
        viol, _ = self._giudica(testo.replace("*aiuto*", "*palla di fuoco*"))
        self.assertEqual([v["regola"] for v in viol], ["incantesimo.lista"])

    def test_un_incantesimo_che_si_chiama_incantesimi_non_e_un_intestazione(self):
        testo = self.SCHEDA.replace("- 3° (2+1)", "- 4° (1): *immunità agli incantesimi*\n- 3° (2+1)")
        viol, _ = self._giudica(testo.replace("*aiuto*", "*palla di fuoco*"))
        self.assertEqual([v["regola"] for v in viol], ["incantesimo.lista"])

    def test_un_intervallo_di_livelli_non_e_una_riga(self):
        self.assertEqual(self._giudica(self.SCHEDA + "- 1–4: *colpo infuocato*, *silenzio*\n"), ([], []))

    def test_lista_di_un_manuale(self):
        """La lista del warmage viene dai manuali (PCGen): Fireball c'è, Bless no."""
        testo = ("# Prova\n\n**Warmage 6**\n\n**Warmage Spells Known** (CL 6):\n"
                 "- 3rd: *Fireball*\n- 1st: *Magic Missile*, *Bless*\n")
        viol, _ = self._giudica(testo)
        self.assertEqual([(v["regola"], v["incantesimo"]) for v in viol], [("incantesimo.lista", "Bless")])

    def test_classe_che_pesca_dalle_liste_altrui(self):
        """L'anima prescelta lancia dalla lista del chierico; due classi nell'intestazione sommano le liste."""
        testo = "# Prova\n\n**Favored Soul Spells Known** (CL 7th):\n- 3rd: *Prayer*, *Fireball*\n"
        viol, _ = self._giudica(testo)
        self.assertEqual([v["incantesimo"] for v in viol], ["Fireball"])
        due = "# Prova\n\n**Incantesimi** (Bardo 8 + Accordo Sublime 1):\n- 4°: *Confusion*, *Dimension Door*\n- 1°: *Cat's Grace*\n"
        viol, _ = self._giudica(due)
        self.assertEqual([(v["incantesimo"], v["atteso"], v["ha"]) for v in viol], [("Cat's Grace", 2, 1)])

    def test_una_parola_comune_non_e_una_classe(self):
        """«innato» è il nome italiano del wilder, ma in una frase non nomina la classe."""
        testo = self.SCHEDA.replace("**Incantesimi da chierico**", "**Incantesimi da chierico** (sommato all'innato)")
        self.assertEqual(self._giudica(testo), ([], []))

    def test_fonte_dei_manuali(self):
        liste, _, _, dai_manuali = V._liste("dnd35")
        self.assertIn("warmage", liste)
        self.assertGreater(len(dai_manuali["bard"]), 100)
        self.assertNotIn("fireball", liste["cleric"])   # le voci con condizione (divinità) restano fuori

    def test_liste_nei_due_plugin(self):
        from dmcore import sistemi as S
        d35, pf = S.dati("dnd35", "creature.liste_incantesimi"), S.dati("pf1e", "creature.liste_incantesimi")
        self.assertIn("Fireball", d35["liste"]["wizard"]["3"])
        self.assertIn("Flame Strike", d35["domini"]["sun"]["5"])
        self.assertIn("Fireball", pf["liste"]["wizard"]["3"])


class RequisitoANome(unittest.TestCase):
    """R-401: divinità, lingua e regione richieste da una classe di prestigio, contro la scheda."""

    def _giudica(self, classe: str, *righe: str):
        testo = "\n".join(["# Prova", "", "```statblocco", "gs: 8",
                           f"tipo: Medium humanoid (dwarf), Cleric 7 / {classe} 1, LG",
                           "attributi: For 12 Des 10 Cos 12 Int 14 Sag 16 Car 12", "```", "", *righe, ""])
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "prova-cr8.md"
            p.write_text(testo, encoding="utf-8")
            viol, nv = V.prestigio(p)
        return {x["regola"] for x in viol}, " ".join(x["testo"] for x in nv)

    def test_requisito_a_nome_divinita_sbagliata(self):   # il caso che non deve passare
        viol, _ = self._giudica("Hammer of Moradin", "**Divinità**: Tyr")
        self.assertIn("prestigio.divinita", viol)

    def test_requisito_a_nome_divinita_giusta(self):
        viol, nv = self._giudica("Hammer of Moradin", "Divinità: **Moradin**, padre dei nani")
        self.assertNotIn("prestigio.divinita", viol)
        self.assertNotIn("divinità: moradin", nv)

    def test_requisito_a_nome_senza_dichiarazione_o_in_prosa_non_e_violazione(self):
        for righe in ((), ("**Divinità**: bestemmia affettuosamente **Tyr**",), ("Divinità: Lliira",)):
            viol, nv = self._giudica("Hammer of Moradin", *righe)
            self.assertNotIn("prestigio.divinita", viol, righe)
            self.assertIn("divinità: moradin", nv, righe)

    def test_requisito_a_nome_lingua(self):
        viol, _ = self._giudica("Dragon Disciple", "Linguaggi: comune, nanico")
        self.assertIn("prestigio.lingue", viol)
        viol, nv = self._giudica("Dragon Disciple", "Linguaggi: comune, draconico")
        self.assertNotIn("prestigio.lingue", viol)
        self.assertNotIn("le lingue", nv)
        viol, nv = self._giudica("Dragon Disciple")
        self.assertNotIn("prestigio.lingue", viol)
        self.assertIn("le lingue", nv)

    def test_requisito_a_nome_regione(self):
        viol, _ = self._giudica("Hammer of Moradin", "Regione: Rashemen")
        self.assertIn("prestigio.regione", viol)
        viol, nv = self._giudica("Hammer of Moradin", "Regione: Spine of the World")
        self.assertNotIn("prestigio.regione", viol)
        self.assertNotIn("la regione", nv)
        viol, _ = self._giudica("Hammer of Moradin", "Regione: le montagne a nord della valle")
        self.assertNotIn("prestigio.regione", viol)


class ClasseDiPrestigioEOggetto(unittest.TestCase):
    """R-319: BAB e TS di una classe di prestigio e potenziamento dell'oggetto, se la scheda li dichiara con la fonte."""

    TEMPESTAS = ROOT / "Bestiario" / "png" / "Tempestas" / "Tempestas.md"
    MAEWEN = ROOT / "Bestiario" / "png" / "Maewen" / "Maewen.md"

    def _numeri(self, testo: str, nome: str):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / nome
            d.mkdir()
            p = d / f"{nome}.md"
            p.write_text(testo, encoding="utf-8")
            viol, nv = V.numeri(p)
        return viol, {x["regola"] for x in nv}

    def test_ts_del_cantore_dichiarati_con_la_fonte_tornano(self):
        _, nv = self._numeri(self.TEMPESTAS.read_text(encoding="utf-8"), "Tempestas")
        self.assertFalse({"numero.Temp", "numero.Rifl", "numero.Vol"} & nv)

    def test_ts_senza_fonte_restano_non_verificabili(self):
        testo = self.TEMPESTAS.read_text(encoding="utf-8")
        testo = re.sub(r"`\[Private source — Frostburn, p\. 70, verificato[^`]*`", "", testo)
        _, nv = self._numeri(testo, "Tempestas")
        self.assertTrue({"numero.Temp", "numero.Rifl", "numero.Vol"} <= nv)

    def test_ts_che_non_sommano_non_diventano_verdi(self):
        testo = self.TEMPESTAS.read_text(encoding="utf-8").replace("Rifl +3, Vol +3 `[Private", "Rifl +2, Vol +3 `[Private")
        _, nv = self._numeri(testo, "Tempestas")
        self.assertIn("numero.Rifl", nv)
        self.assertNotIn("numero.Vol", nv)

    def test_bab_dichiarato_dalla_classe_di_prestigio(self):
        testo = self.TEMPESTAS.read_text(encoding="utf-8")
        self.assertIn("Cantore delle tempeste 3 BAB di classe +1, Temp +1", testo)
        _, nv = self._numeri(testo, "Tempestas")
        self.assertNotIn("numero.BAB", nv)
        senza = testo.replace("BAB di classe +1, ", "")
        _, nv = self._numeri(senza, "Tempestas")
        self.assertIn("numero.BAB", nv)        # senza il BAB dichiarato lo scarto resta
        sbagliato = testo.replace("BAB di classe +1, ", "BAB di classe +2, ")
        _, nv = self._numeri(sbagliato, "Tempestas")
        self.assertIn("numero.BAB", nv)

    def test_una_classe_che_non_e_nel_tipo_non_conta(self):
        testo = self.TEMPESTAS.read_text(encoding="utf-8").replace("Cantore delle tempeste 3 BAB di classe +1, Temp +1", "Mietitore di nubi 3 BAB di classe +1, Temp +1")
        _, nv = self._numeri(testo, "Tempestas")
        self.assertIn("numero.Temp", nv)

    def test_amuleto_dei_pugni_nel_colpo_senz_armi(self):
        _, nv = self._numeri(self.MAEWEN.read_text(encoding="utf-8"), "Maewen")
        self.assertNotIn("numero.attacco", nv)

    def test_senza_amuleto_l_attacco_resta_non_verificabile(self):
        testo = self.MAEWEN.read_text(encoding="utf-8").replace("amuleto dei pugni potenti +1", "amuleto di legno").replace(
            "amuleto dei pugni possenti +1", "amuleto di legno")
        _, nv = self._numeri(testo, "Maewen")
        self.assertIn("numero.attacco", nv)

    def test_amuleto_non_spiega_un_attacco_con_un_arma(self):
        testo = self.MAEWEN.read_text(encoding="utf-8").replace(
            "Mischia colpo senz'armi +8/+3", "Mischia bastone da viaggio +8/+3", 1)
        _, nv = self._numeri(testo, "Maewen")
        self.assertIn("numero.attacco", nv)



PREGEN = ROOT / "10-stand-alone" / "Il-Drappo-di-Tarsilia" / "PREGEN-SEI-SCHEDE-PF1E.md"
PG_SCHEDE = ROOT / "PG" / "schede"


class PregenPF1e(unittest.TestCase):
    """Le sei pregenerate PF1e (R-324): sei schede, non una; un numero sbagliato si vede (ADR-0126)."""

    def _esegui(self, *argv):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = V.main([*argv, "--json"])
        return rc, json.loads(buf.getvalue())

    def test_pregen_pf1e_sei_schede(self):
        rc, d = self._esegui(str(PREGEN))
        self.assertEqual(d["schede"], 6)
        # la violazione sull'iniziativa di Tesio (+2 col talento Iniziativa Migliorata) è corretta: +6
        self.assertEqual(d["violazioni"], [])

    def test_pregen_pf1e_sbagliata_bocciata(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / PREGEN.name
            testo = PREGEN.read_text(encoding="utf-8")
            # la CA della prima scheda (Vanna Corsari) è 10+5+2+1 = 18: la si gonfia a 19
            self.assertIn("**CA** 18, contatto 11", testo)
            p.write_text(testo.replace("**CA** 18, contatto 11", "**CA** 19, contatto 11", 1), encoding="utf-8")
            rc, d = self._esegui(str(p), "--check")
        self.assertEqual(rc, 1)
        v = [x for x in d["violazioni"] if x["regola"] == "numero.CA"]
        self.assertEqual([(x["ha"], x["atteso"]) for x in v], [(19, 18)], d["violazioni"])
        self.assertIn("VANNA", str(v[0].get("scheda", "")).upper())

    def _variante(self, prima, dopo):
        testo = PREGEN.read_text(encoding="utf-8")
        self.assertIn(prima, testo)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / PREGEN.name
            p.write_text(testo.replace(prima, dopo, 1), encoding="utf-8")
            return self._esegui(str(p))[1]

    def test_meno_unicode_non_salta_la_scheda(self):
        d = self._variante("**Des** 13 (+1)", "**Des** 9 (\u22121)")
        self.assertIn(("numero.contatto", 9), [(x["regola"], x["atteso"]) for x in d["violazioni"]], d["violazioni"])

    def test_riga_illeggibile_si_dichiara(self):
        for prima, dopo, regola in (("**CA** 18, contatto 11", "**CA** 18, contatto: 11", "numero.CA"),
                                    ("**Des** 13 (+1)", "**Des** tredici", "numero.CA"),
                                    ("**Iniziativa** +", "**Iniziativa** circa +", "numero.iniziativa")):
            d = self._variante(prima, dopo)
            self.assertIn(regola, [x["regola"] for x in d["non_verificabili"] if x["verifica"] == "difese"
                                   and x["scheda"].startswith("1")], dopo)

    def test_taglia_la_ca_di_nocca_si_verifica(self):
        d = self._variante("**CA** 18, contatto 15", "**CA** 19, contatto 15")
        v = [(x["ha"], x["atteso"]) for x in d["violazioni"] if x["regola"] == "numero.CA"]
        self.assertEqual(v, [(19, 18)], d["violazioni"])

    def test_fuori_dalle_pregenerate_si_conta_e_si_taglia_come_prima(self):
        # un master senza recinti con più «Talenti» resta una scheda, e la copia generata non ricontata
        arco = ROOT / "08_La Battaglia Di Hammerfist" / "ARC08-01-GUIDA-DM.md"
        self.assertEqual(self._esegui(str(arco))[1]["schede"], 1)
        hb = PREGEN.parent / "homebrew" / "DRAPPO-FASCICOLO-SCHEDE.hb.md"
        d = self._esegui(str(hb))[1]
        self.assertEqual((d["schede"], d["violazioni"]), (1, []))

    def test_il_titolo_nei_master_resta_quello_piu_vicino(self):
        for recinto in (["```statblocco", "Talenti: Allerta", "```"], ["Talenti: Allerta"]):
            righe = ["## Capitolo", "### Grimjaw", *recinto, "## Altro", "### Gorthak", *recinto[:-1],
                     recinto[-1] if len(recinto) > 1 else "Talenti: Robustezza"]
            self.assertEqual([b["titolo"] for b in V._blocchi_dei_fatti(righe, "dnd35")], ["Grimjaw", "Gorthak"])

    def test_pg_schede_una_per_pg(self):
        rc, d = self._esegui(str(PG_SCHEDE))
        self.assertEqual(d["schede"], 4)
        self.assertEqual(d["violazioni"], [])


if __name__ == "__main__":
    unittest.main()
