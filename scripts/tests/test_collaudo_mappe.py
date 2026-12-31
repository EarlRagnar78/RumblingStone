"""collaudo_mappe (ADR-0082, PIANO-COLLAUDO-E-GENERAZIONE-MAPPE V1).

Ogni controllo ha un caso che deve mordere e uno che deve tacere: un
controllo che non si e' mai visto rosso non si sa se funziona.
"""

import json
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
import collaudo_mappe as C  # noqa: E402


def _master(cartella: Path, nome: str, righe: list[str], direttive: list[str] = (),
            legenda: str = "") -> Path:
    corpo = ["## MAPPA PROVA", "", "```",
             "COL →  " + " ".join(chr(65 + i) for i in range(len(righe[0])))]
    corpo += [f"{i:02d}    {r}" for i, r in enumerate(righe, 1)]
    if legenda:
        corpo.append("LEGENDA · " + legenda)
    corpo += list(direttive) + ["```", ""]
    p = cartella / nome
    p.write_text("\n".join(corpo), encoding="utf-8")
    return p


def _codici(percorso: Path) -> list[str]:
    testo = percorso.read_text(encoding="utf-8")
    esiti = [C.Collaudo(percorso, i, g, {}).esegui()
             for i, g in enumerate(C.R.extract_maps(testo), 1)]
    return [r["codice"] for e in esiti for r in e.rilievi if not r["deroga"]]


STANZA = [
    "🏰🏰🏰🚪🏰🏰",
    "🏰⬜⬜⬜⬜🏰",
    "🏰⬜🔵⬜⬜🏰",
    "🏰⬜⬜🔴⬜🏰",
    "🏰🏰🏰🏰🏰🏰",
]


class TestCollaudo(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def test_una_stanza_pulita_non_ha_errori(self):
        p = _master(self.tmp, "ok.md", STANZA, ["@north N"])
        self.assertEqual([c for c in _codici(p) if C.CLASSE[c] == "E"], [])

    def test_il_nord_e_obbligatorio_nelle_tattiche(self):
        p = _master(self.tmp, "n.md", STANZA)
        self.assertIn("nord/mancante", _codici(p))

    def test_una_strategica_non_riceve_i_controlli_tattici(self):
        p = _master(self.tmp, "s.md", STANZA, ["@tipo strategica"])
        self.assertNotIn("nord/mancante", _codici(p))

    def test_simbolo_ignoto(self):
        righe = [r for r in STANZA]
        righe[1] = "🏰⬜🦄⬜⬜🏰"
        p = _master(self.tmp, "i.md", righe, ["@north N"])
        self.assertIn("simbolo/ignoto", _codici(p))

    def test_un_simbolo_locale_dichiarato_non_e_ignoto(self):
        righe = [r for r in STANZA]
        righe[1] = "🏰⬜🦄⬜⬜🏰"
        p = _master(self.tmp, "l.md", righe, ["@north N"], legenda="🦄 statua del cavallo")
        self.assertNotIn("simbolo/ignoto", _codici(p))

    def test_la_legenda_locale_non_rovescia_un_universale(self):
        """Il difetto del Cuore della Montagna: ⬛ muratura usato come pavimento."""
        p = _master(self.tmp, "f.md", STANZA, ["@north N"], legenda="⬛ pavimento di caverna")
        self.assertIn("legenda/funzione-opposta", _codici(p))

    def test_porta_sospesa(self):
        righe = [r for r in STANZA]
        righe[2] = "🏰⬜🔵🚪⬜🏰"
        p = _master(self.tmp, "p.md", righe, ["@north N"])
        self.assertIn("posa/nel-muro", _codici(p))

    def test_una_fila_di_porte_e_un_varco_solo(self):
        righe = ["🏰🚪🚪🚪🏰🏰"] + STANZA[1:]
        p = _master(self.tmp, "r.md", righe, ["@north N"])
        self.assertEqual(_codici(p).count("posa/nel-muro"), 0)

    def test_una_barricata_che_chiude_meta_arco_non_mura_l_arco(self):
        """Il falso positivo trovato sulla fucina del 1372: una fila di porte
        e' un varco solo, e basta che una sua cella si attraversi."""
        righe = ["🏰🏰🏰🏰🏰🏰",
                 "🏰⬜🔵⬜⬜🏰",
                 "🏰📦📦⬜⬜🏰",
                 "🏰🚪🚪🚪🏰🏰"]
        p = _master(self.tmp, "b1.md", righe, ["@north N"])
        self.assertNotIn("posa/nel-muro", _codici(p))

    def test_una_barricata_che_chiude_tutto_l_arco_lo_mura(self):
        righe = ["🏰🏰🏰🏰🏰🏰",
                 "🏰⬜🔵⬜⬜🏰",
                 "🏰📦📦📦⬜🏰",
                 "🏰🚪🚪🚪🏰🏰"]
        p = _master(self.tmp, "b2.md", righe, ["@north N"])
        self.assertIn("posa/nel-muro", _codici(p))

    def test_unita_irraggiungibile(self):
        righe = ["🏰🏰🏰🏰🏰🏰",
                 "🏰⬜🔵🏰⬜🏰",
                 "🏰⬜⬜🏰🔴🏰",
                 "🏰🏰🏰🏰🏰🏰"]
        p = _master(self.tmp, "u.md", righe, ["@north N"])
        self.assertIn("raggiungibile/unita", _codici(p))

    def test_la_diagonale_non_passa_l_angolo_di_un_muro(self):
        """SRD: niente diagonale oltre l'angolo di un muro."""
        righe = ["🏰🏰🏰🏰🏰",
                 "🏰🔵🏰🏰🏰",
                 "🏰🏰🔴⬜🏰",
                 "🏰🏰🏰🏰🏰"]
        p = _master(self.tmp, "d.md", righe, ["@north N"])
        self.assertIn("raggiungibile/unita", _codici(p))

    def test_la_diagonale_passa_una_fossa(self):
        """SRD: la diagonale passa oltre una fossa, che non e' un muro."""
        righe = ["🏰🏰🏰🏰🏰",
                 "🏰🔵🕳🏰🏰",
                 "🏰🕳🔴⬜🏰",
                 "🏰🏰🏰🏰🏰"]
        p = _master(self.tmp, "f2.md", righe, ["@north N"])
        self.assertNotIn("raggiungibile/unita", _codici(p))

    def test_la_scala_senza_gemella_morde(self):
        righe = [r for r in STANZA]
        righe[1] = "🏰🔽⬜⬜⬜🏰"
        p = _master(self.tmp, "sc.md", righe, ["@north N"])
        self.assertIn("posa/fra-livelli", _codici(p))

    def test_la_scala_con_la_gemella_giusta_tace(self):
        sotto = _master(self.tmp, "sotto.md", [r.replace("🚪", "🏰") for r in STANZA[:1]] +
                        ["🏰🔼⬜⬜⬜🏰"] + STANZA[2:], ["@north N", "@collega B02 ; sopra.md C02"])
        sopra = [r for r in STANZA]
        sopra[1] = "🏰⬜🔽⬜⬜🏰"
        su = _master(self.tmp, "sopra.md", sopra, ["@north N", f"@collega C02 ; {sotto.name} B02"])
        self.assertNotIn("posa/fra-livelli", _codici(su))
        self.assertNotIn("posa/fra-livelli", _codici(sotto))

    def test_due_scale_nello_stesso_verso_mordono(self):
        a = [r for r in STANZA]
        a[1] = "🏰🔽⬜⬜⬜🏰"
        _master(self.tmp, "b.md", a, ["@north N"])
        p = _master(self.tmp, "a.md", a, ["@north N", "@collega B02 ; b.md B02"])
        self.assertIn("posa/fra-livelli", _codici(p))

    def test_la_gemella_fuori_mappa_con_il_motivo_tace(self):
        """D12: il livello 0 di Hammerfist non ha una griglia; lo si dichiara."""
        a = [r for r in STANZA]
        a[1] = "🏰🔼⬜⬜⬜🏰"
        p = _master(self.tmp, "f.md", a, ["@north N",
                    "@collega B02 ; fuori mappa ; il livello 0 non ha una griglia tattica"])
        self.assertNotIn("posa/fra-livelli", _codici(p))

    def test_la_gemella_fuori_mappa_senza_motivo_morde(self):
        a = [r for r in STANZA]
        a[1] = "🏰🔼⬜⬜⬜🏰"
        p = _master(self.tmp, "g.md", a, ["@north N", "@collega B02 ; fuori mappa ; sopra"])
        self.assertIn("posa/fra-livelli", _codici(p))

    def test_il_compilatore_scrive_la_gemella(self):
        import compile_map_json as J
        spec = {"title": "Prova della scala", "map_size": [6, 5],
                "structures": [{"type": "🔽", "at": [1, 1], "collega": "sotto.md#2 C03"}]}
        J.validate(spec)
        self.assertIn("@collega B02 ; sotto.md#2 C03", J._annotation_lines(spec))

    def test_il_compilatore_rifiuta_la_gemella_su_un_braciere(self):
        import compile_map_json as J
        with self.assertRaises(J.SpecError):
            J.validate({"title": "Prova della scala", "map_size": [6, 5],
                        "structures": [{"type": "🏮", "at": [1, 1], "collega": "sotto.md C03"}]})

    def test_la_porta_segreta_non_va_ai_giocatori(self):
        righe = ["🏰🏰🏰❔🏰🏰"] + STANZA[1:]
        master = _master(self.tmp, "m.md", righe, ["@north N"])
        giocatori = _master(self.tmp, "g.md", righe, ["@north N", "@vista giocatori"])
        self.assertNotIn("posa/solo-master", _codici(master))
        self.assertIn("posa/solo-master", _codici(giocatori))

    def test_una_deroga_motivata_sospende_il_codice(self):
        p = _master(self.tmp, "dr.md", STANZA,
                    ["@deroga nord/mancante ; la mappa e' un dettaglio senza orientamento"])
        self.assertNotIn("nord/mancante", _codici(p))

    def test_una_deroga_senza_motivo_non_vale(self):
        p = _master(self.tmp, "dv.md", STANZA, ["@deroga nord/mancante ; boh"])
        self.assertIn("nord/mancante", _codici(p))

    def test_un_grande_non_passa_un_corridoio_largo_uno(self):
        righe = ["🏰🏰🏰🏰🏰🏰🏰🏰",
                 "🏰⬜⬜🏰🏰🏰🔵🏰",
                 "🏰⬜🔴⬜⬜⬜⬜🏰",
                 "🏰🏰🏰🏰🏰🏰🏰🏰"]
        p = _master(self.tmp, "g2.md", righe, ["@north N", "@taglia C03 ; Grande"])
        self.assertIn("ingombro/grande", _codici(p))

    def test_un_grande_passa_dove_c_e_spazio(self):
        righe = ["🏰🏰🏰🏰🏰🏰",
                 "🏰⬜⬜⬜⬜🏰",
                 "🏰⬜🔴⬜🔵🏰",
                 "🏰⬜⬜⬜⬜🏰",
                 "🏰🏰🏰🏰🏰🏰"]
        p = _master(self.tmp, "g3.md", righe, ["@north N", "@taglia C03 ; Grande"])
        self.assertNotIn("ingombro/grande", _codici(p))

    def test_il_json_e_la_cli(self):
        p = _master(self.tmp, "j.md", STANZA)
        out = self.tmp / "r.json"
        self.assertEqual(C.main([str(p), "--json", str(out)]), 0)
        dati = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(dati["schema"], "map_findings/1")
        self.assertEqual(dati["mappe"][0]["distanza_giocabilita"], C.PESI["nord/mancante"])
        self.assertEqual(C.main([str(p), "--strict"]), 1)
        self.assertEqual(C.main([str(self.tmp / "non-esiste.md")]), 2)

class TestPercorsiDifficili(unittest.TestCase):
    """percorso/solo-*: il bersaglio si raggiunge solo nuotando, nel pericolo, nel folto o sul ciglio."""

    MURO = "🏰🏰🏰🏰🏰🏰🏰"
    CODICI = ("percorso/solo-a-nuoto", "percorso/solo-nel-pericolo",
              "percorso/solo-nel-folto", "percorso/solo-sul-ciglio")

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def _stretto(self, mezzo: str, sotto: str | None = None) -> list[str]:
        """Corridoio largo uno da 🔵 a 🔴 con `mezzo` (3 celle) in mezzo."""
        return [self.MURO, "🏰🔵" + mezzo + "🔴🏰", sotto or self.MURO] + \
               ([self.MURO] if sotto else [])

    def _largo(self, mezzo: str) -> list[str]:
        """Stessa stanza ma con una riga di pavimento libero: la via a terra c'e'."""
        return [self.MURO, "🏰🔵" + mezzo + "🔴🏰", "🏰⬜⬜⬜⬜⬜🏰", self.MURO]

    def _nuovi(self, righe, direttive=()):
        p = _master(self.tmp, "p.md", righe, ["@north N", *direttive])
        return [c for c in _codici(p) if c.startswith("percorso/")]

    def test_la_legenda_dice_quello_che_il_collaudo_assume(self):
        self.assertEqual(C.F["🌲"]["move_cost"], 4)
        self.assertGreaterEqual(C.F["🌲"]["move_cost"], C.COSTO_FOLTO)
        self.assertTrue(C.F["🕳"]["blocks_movement"])
        self.assertEqual(C.F["🕳"]["hazard"]["kind"], "fall")
        self.assertTrue(C.F["🟦"]["swim"])
        self.assertEqual(C.F["🔥"]["hazard"]["severity"], "major")
        self.assertEqual(C.F["🟥"]["hazard"]["severity"], "lethal")

    def test_solo_a_nuoto_morde_e_con_una_via_a_terra_tace(self):
        self.assertEqual(self._nuovi(self._stretto("⬜🟦⬜")), ["percorso/solo-a-nuoto"])
        self.assertEqual(self._nuovi(self._largo("⬜🟦⬜")), [])

    def test_solo_nel_pericolo_morde_con_fuoco_e_con_zona_letale(self):
        for glifo in ("🔥", "🟥"):
            with self.subTest(glifo=glifo):
                self.assertEqual(self._nuovi(self._stretto("⬜" + glifo + "⬜")),
                                 ["percorso/solo-nel-pericolo"])

    def test_solo_nel_pericolo_tace_con_una_via_a_terra(self):
        for glifo in ("🔥", "🟥"):
            with self.subTest(glifo=glifo):
                self.assertEqual(self._nuovi(self._largo("⬜" + glifo + "⬜")), [])

    def test_solo_nel_folto_morde_e_con_una_via_a_terra_tace(self):
        self.assertEqual(self._nuovi(self._stretto("⬜🌲⬜")), ["percorso/solo-nel-folto"])
        self.assertEqual(self._nuovi(self._largo("⬜🌲⬜")), [])

    def test_solo_sul_ciglio_morde_e_con_una_via_lontana_dal_dirupo_tace(self):
        stretto = self._stretto("⬜⬜⬜", sotto="🏰🏰🕳🕳🕳🏰🏰")
        self.assertEqual(self._nuovi(stretto), ["percorso/solo-sul-ciglio"])
        largo = [self.MURO, "🏰🔵⬜⬜⬜🔴🏰", "🏰⬜⬜⬜⬜⬜🏰", "🏰⬜🕳🕳🕳⬜🏰", self.MURO]
        self.assertEqual(self._nuovi(largo), [])

    def test_un_obiettivo_conta_come_un_bersaglio(self):
        righe = [self.MURO, "🏰🔵⬜🟦⬜⭐🏰", self.MURO]
        self.assertEqual(self._nuovi(righe), ["percorso/solo-a-nuoto"])

    def test_senza_pg_nessun_rilievo(self):
        for mezzo in ("⬜🟦⬜", "⬜🔥⬜", "⬜🌲⬜"):
            with self.subTest(mezzo=mezzo):
                righe = [self.MURO, "🏰⬜" + mezzo + "🔴🏰", self.MURO]
                self.assertEqual(self._nuovi(righe), [])
        righe = [self.MURO, "🏰⬜⬜⬜⬜🔴🏰", "🏰🏰🕳🕳🕳🏰🏰", self.MURO]
        self.assertEqual(self._nuovi(righe), [])

    def test_una_deroga_motivata_sospende_il_rilievo(self):
        righe = self._stretto("⬜🟦⬜")
        motivo = "il fossato e' voluto: si passa a nuoto"
        self.assertGreaterEqual(len(motivo), C.MOTIVO_MINIMO)
        self.assertEqual(self._nuovi(righe, [f"@deroga percorso/solo-a-nuoto ; {motivo}"]), [])

    def test_una_deroga_troppo_breve_non_vale(self):
        righe = self._stretto("⬜🟦⬜")
        self.assertEqual(self._nuovi(righe, ["@deroga percorso/solo-a-nuoto ; boh"]),
                         ["percorso/solo-a-nuoto"])

    def _spessori(self, righe, *altre):
        p = _master(self.tmp, "s.md", righe, ["@north N", *altre])
        out = self.tmp / "s.json"
        C.main([str(p), "--json", str(out)])
        dati = json.loads(out.read_text(encoding="utf-8"))
        return [r for r in dati["mappe"][0]["rilievi"] if r["codice"].startswith("percorso/")]

    def test_dice_quanto_e_spesso_l_ostacolo_nel_messaggio_e_nel_json(self):
        muro9 = "🏰" * 9
        casi = (("percorso/solo-a-nuoto", "🟦"), ("percorso/solo-nel-pericolo", "🔥"),
                ("percorso/solo-nel-folto", "🌲"))
        for codice, glifo in casi:
            for celle, testo in ((1, "almeno 1 quadretto, 1,5 m"), (3, "almeno 3 quadretti, 4,5 m"),
                                 (4, "almeno 4 quadretti, 6 m")):
                with self.subTest(codice=codice, celle=celle):
                    mezzo = "⬜" + glifo * celle + "⬜" * (4 - celle)
                    [r] = self._spessori([muro9, "🏰🔵" + mezzo + "🔴🏰", muro9])
                    self.assertEqual(r["codice"], codice)
                    self.assertIn(": " + testo + ";", r["messaggio"])
                    self.assertEqual(r["spessore"], {"celle": celle, "metri": celle * 1.5})

    def test_i_metri_seguono_la_scala_della_griglia(self):
        [r] = self._spessori(self._stretto("🟦🟦🟦"), "GRIGLIA 7 colonne × 3 righe · 3 m/quadretto")
        self.assertEqual(r["spessore"], {"celle": 3, "metri": 9})
        self.assertIn("almeno 3 quadretti, 9 m;", r["messaggio"])

    def test_lo_spessore_del_ciglio_conta_le_celle_lungo_il_dirupo(self):
        [r] = self._spessori(self._stretto("⬜⬜⬜", sotto="🏰🏰🕳🕳🕳🏰🏰"))
        self.assertEqual(r["codice"], "percorso/solo-sul-ciglio")
        self.assertEqual(r["spessore"], {"celle": 3, "metri": 4.5})

    def test_lo_spessore_e_quello_della_via_piu_sottile_non_della_piu_corta(self):
        righe = [self.MURO, "🏰🔵🟦🟦🟦🔴🏰", "🏰⬜🏰🏰🏰⬜🏰", "🏰⬜⬜🟦⬜⬜🏰", self.MURO]
        [r] = self._spessori(righe)
        self.assertEqual(r["spessore"]["celle"], 1)

    def test_con_piu_bersagli_vale_il_minimo_e_la_cella_resta_la_prima(self):
        # ⭐ dietro due celle d'acqua, 🔴 dietro una: la cella e' la prima in ordine di riga
        righe = [self.MURO, "🏰⭐🟦🟦🔵🏰🏰", "🏰🏰🏰🏰🟦🏰🏰", "🏰🏰🏰🏰🔴🏰🏰", self.MURO]
        [r] = self._spessori(righe)
        self.assertEqual(r["cella"], "B02")
        self.assertEqual(r["spessore"]["celle"], 1)

    def test_gli_altri_rilievi_non_hanno_spessore(self):
        p = _master(self.tmp, "n.md", self._stretto("⬜🟦⬜"))
        esito = C.Collaudo(p, 1, C.R.extract_maps(p.read_text(encoding="utf-8"))[0], {}).esegui()
        altri = [r for r in esito.rilievi if not r["codice"].startswith("percorso/")]
        self.assertTrue(altri)
        self.assertFalse(any("spessore" in r for r in altri))

    def test_sono_avvisi_di_classe_a_e_non_errori(self):
        for codice in self.CODICI:
            self.assertEqual(C.CLASSE[codice], "A")
        p = _master(self.tmp, "a.md", self._stretto("⬜🟦⬜"), ["@north N"])
        self.assertEqual(C.main([str(p), "--strict"]), 0)


class TestDisegnoMancante(unittest.TestCase):
    """Un marcatore che nomina una struttura o un oggetto vuole un disegno."""

    @classmethod
    def setUpClass(cls):          # segni di R-346: opt-in
        cls._stile, C.R.STILE = C.R.STILE, "simboli"
        cls.addClassCleanup(lambda: setattr(C.R, "STILE", cls._stile))

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def _codici_di(self, direttive, righe=STANZA):
        return _codici(_master(self.tmp, "d.md", righe, ["@north N", *direttive]))

    def test_morde_sul_marcatore_di_un_oggetto_sul_solo_pavimento(self):
        self.assertIn("disegno/mancante", self._codici_di(["@mark 1 ; B2 ; La statua del re"]))

    def test_tace_se_il_nome_e_solo_un_luogo_di_riferimento(self):
        self.assertNotIn("disegno/mancante", self._codici_di(["@mark 1 ; B2 ; Il chierico, accanto alla statua"]))

    def test_tace_se_la_casella_ha_il_suo_simbolo(self):
        righe = [STANZA[0], "🏰🗿⬜⬜⬜🏰", *STANZA[2:]]
        self.assertNotIn("disegno/mancante", self._codici_di(["@mark 1 ; B2 ; La statua del re"], righe))

class TestSimboloCoperto(unittest.TestCase):
    """R-346: nessun segnalino o riquadro copre una balista, una chiocciola o un altro riquadro."""

    @classmethod
    def setUpClass(cls):          # segni di R-346: opt-in
        cls._stile, C.R.STILE = C.R.STILE, "simboli"
        cls.addClassCleanup(lambda: setattr(C.R, "STILE", cls._stile))

    setUp = TestDisegnoMancante.setUp
    _codici_di = TestDisegnoMancante._codici_di

    def test_morde_sul_segnalino_accanto_alla_balista(self):
        righe = [STANZA[0], "🏰🔵🎯⬜⬜🏰", *STANZA[2:]]
        self.assertIn("posa/coperta", self._codici_di(["@zone C2-C2 ; balista"], righe))

    def test_tace_a_due_quadretti(self):
        righe = [STANZA[0], "🏰🔵⬜🎯⬜🏰", *STANZA[2:]]
        self.assertNotIn("posa/coperta", self._codici_di(["@zone D2-D2 ; balista"], righe))


class TestPortaSottoIlCamminamento(unittest.TestCase):
    """Un muro col camminamento in cima: per le regole 🔳, disegnato 🏰 (@veste).
    La porta che ci passa sotto sta fra due muri."""

    RIGHE = [
        "⬜⬜⬜⬜⬜⬜",
        "🔳🔳🚪🚪🔳🔳",
        "⬜⬜⬜⬜⬜⬜",
    ]

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def test_la_veste_di_muro_regge_la_porta(self):
        p = _master(self.tmp, "v.md", self.RIGHE,
                    ["@north N", "@veste A2-B2 ; 🔳 ; 🏰", "@veste E2-F2 ; 🔳 ; 🏰"])
        self.assertNotIn("posa/nel-muro", _codici(p))

    def test_senza_veste_la_porta_resta_sospesa(self):
        p = _master(self.tmp, "p.md", self.RIGHE, ["@north N"])
        self.assertIn("posa/nel-muro", _codici(p))

    def test_un_muro_da_un_lato_solo_non_basta(self):
        p = _master(self.tmp, "u.md", self.RIGHE, ["@north N", "@veste A2-B2 ; 🔳 ; 🏰"])
        self.assertIn("posa/nel-muro", _codici(p))


class TestFreccePercorso(unittest.TestCase):
    """Una freccia di @path passa solo dove si cammina e arriva libera (stile simboli)."""

    RIGHE = [
        "🏰❔🏰🏰🏰🏰",
        "⬜⬜🗿⬜⬜⬜",
        "⬜⬜🗿⬜⬜⬜",
        "⬜⬜⬜⬜⬜⬜",
    ]

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def codici(self, *direttive):
        p = _master(self.tmp, "f.md", self.RIGHE, ["@north N", "@stile simboli", *direttive])
        return _codici(p).count("freccia/bloccata")

    def test_la_freccia_libera_arriva_al_tunnel(self):
        self.assertEqual(self.codici("@path Fuga ; A4 B3 B1 ; #2c8c3c"), 0)

    def test_non_attraversa_una_statua(self):
        self.assertEqual(self.codici("@path Fuga ; D4 C2 B1 ; #2c8c3c"), 1)

    def test_non_taglia_l_angolo_di_un_muro(self):
        self.assertEqual(self.codici("@path Fuga ; A2 B1 ; #2c8c3c"), 1)

    def test_non_finisce_nel_muro(self):
        self.assertEqual(self.codici("@path Fuga ; A4 A2 A1 ; #2c8c3c"), 1)

    def test_nessuna_pedina_nominata_all_arrivo(self):
        self.assertEqual(self.codici("@path Fuga ; A4 B3 B1 ; #2c8c3c", "@mark 1 ; B2 ; Borin ; BG"), 1)

    def test_la_cosa_che_si_muove_non_blocca_se_stessa(self):
        self.assertEqual(self.codici("@path La statua scorre ; C3 D3 ; #6b4c36"), 0)

    def test_senza_lo_stile_nuovo_non_si_controlla(self):
        p = _master(self.tmp, "v.md", self.RIGHE, ["@north N", "@path Fuga ; D4 C2 B1 ; #2c8c3c"])
        self.assertNotIn("freccia/bloccata", _codici(p))


class TestOggettoSpostabile(unittest.TestCase):
    """«@spostabile c1-c2 ; motivo»: la statua davanti alla porta segreta si
    sposta, quindi la porta non e' murata e la freccia ci passa."""

    RIGHE = [
        "🏰🏰❔🏰🏰🏰",
        "⬜⬜🗿⬜⬜⬜",
        "⬜⬜⬜⬜⬜⬜",
        "⬜⬜⬜⬜⬜⬜",
    ]
    FUGA = "@path Fuga ; C4 C1 ; #2c8c3c"

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def codici(self, *direttive):
        p = _master(self.tmp, "s.md", self.RIGHE, ["@north N", "@stile simboli", self.FUGA, *direttive])
        return _codici(p)

    def test_senza_dichiararlo_la_porta_e_murata_e_la_freccia_bloccata(self):
        c = self.codici()
        self.assertIn("posa/nel-muro", c)
        self.assertIn("freccia/bloccata", c)

    def test_dichiarato_spostabile_la_porta_si_apre_e_la_freccia_passa(self):
        c = self.codici("@spostabile C2-C2 ; la statua scorre e scopre la porta")
        self.assertNotIn("posa/nel-muro", c)
        self.assertNotIn("freccia/bloccata", c)

    def test_senza_un_motivo_non_vale(self):
        self.assertIn("posa/nel-muro", self.codici("@spostabile C2-C2 ; si"))


if __name__ == "__main__":
    unittest.main()

