"""R-336: titoli brevi dell'indice e rimandi «§» convertiti in numeri di pagina.

Il modulo è `dmcore.indice_stampa`: lavora sul sorgente Typst già generato,
quindi qui bastano pezzi di Typst scritti a mano, senza compilare niente.
"""
import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dmcore import indice_stampa as ix  # noqa: E402


# ── rimandi ──────────────────────────────────────────────────────────────────

MASTER = """#capitolo-aperto("II · Master", none)
== §2 — INGRESSO
== §8 — BOSS: TERROS
=== 8c. Manuale
== §9 — IL RITUALE
== §11 — ECHI
"""


def _converti(regia: str, altro: str = "", direttive=None):
    typ = MASTER + '#capitolo-aperto("I · Regia", none)\n== 0. Fotografia\n== 4. Canone nuovo\n' + regia + "\n" + altro
    capitoli = {"II · Master": ix.Capitolo("II · Master", master=1),
                "I · Regia": ix.Capitolo("I · Regia", direttive=direttive or {})}
    esito = ix.applica_a(typ, capitoli, profondita=2)
    return esito


def _ultima(e) -> str:
    return [r for r in e.typ.split("\n") if r.strip()][-1]


def _riga(testo: str, **kw) -> str:
    """La riga convertita, con i segni di pagina ridotti a P<chiave>."""
    e = _converti(testo, **kw)
    ultima = _ultima(e)
    ids = {v: k for k, v in e.chiavi.items()}

    def nome(m):
        chiavi = [ids.get(i, i).split(":")[1] for i in re.findall(r'"(rs-a-\d+)"', m.group(2))]
        return {"pag": "PAG", "num": "NUM"}[m.group(1)] + "<" + ",".join(chiavi) + ">"

    return re.sub(r"#rs-(pag|num)\(\(([^)]*)\)\);", nome, ultima)


class TestIndiceStampa(unittest.TestCase):

    # ── titoli brevi ─────────────────────────────────────────────────────────────

    def test_breve_dichiarato_sotto_il_titolo(self):
        md = "## §5 — INCONTRO 1: GLI XORN\n<!-- breve: Gli Xorn (EL 13) -->\n\ntesto\n"
        titoli = ix.leggi_direttive(md)
        assert titoli[ix.norma("§5 — INCONTRO 1: GLI XORN")].breve == "Gli Xorn (EL 13)"

    def test_breve_lontano_dal_titolo_non_conta(self):
        md = "## Titolo\n\ntesto\n<!-- breve: No -->\n"
        assert ix.norma("Titolo") not in ix.leggi_direttive(md)

    def test_rimandi_dichiarati_per_la_sezione(self):
        md = "### Il Ritorno\n<!-- rimandi: master 2 -->\n"
        assert ix.leggi_direttive(md)[ix.norma("Il Ritorno")].rimandi == 2

    def test_breve_automatico_niente_maiuscolo_gridato(self):
        corpus = "Gli Xorn stanno nella foresta, e la foresta canta. Il Tempio di Mithral."
        assert ix.titolo_breve_auto("§5 — INCONTRO 1: GLI XORN DELLA FORESTA (grigio, ma DURO)",
                                    corpus) == "Gli Xorn della foresta"
        assert ix.titolo_breve_auto("§6-bis — IL TEMPIO DI MITHRAL", corpus) == "Il Tempio di Mithral"

    def test_breve_automatico_senza_icone_e_numero(self):
        assert ix.titolo_breve_auto("✉ Hint — Thorik", "") == "Hint — Thorik"
        assert ix.titolo_breve_auto("0. Fotografia della vigilia (canone)", "") == "Fotografia della vigilia"

    # ── chiavi di sezione ────────────────────────────────────────────────────────

    def test_chiave_del_titolo(self):
        assert ix.chiave_sezione("§0-bis — QUICK") == ("0-bis", True)
        assert ix.chiave_sezione("7a. Raggiungere il Tempio") == ("7a", False)
        assert ix.chiave_sezione("8c-2b. La lotta") == ("8c-2b", False)
        assert ix.chiave_sezione("MAPPE (scala 1,5 m)") == ("MAPPE", True)
        assert ix.chiave_sezione("Il momento") == (None, False)

    def test_fra_parentesi_diventa_vedi(self):
        assert _riga("Terros (§8); poi") == "Terros (vedi PAG<8>); poi"
        assert _riga("(§8, Contingenze).") == "(vedi PAG<8>, Contingenze)."

    def test_gruppo_fra_parentesi(self):
        assert _riga("vedi (§8/§9)") == "vedi (vedi PAG<8,9>)"

    def test_senza_parentesi_titolo_e_pagina(self):
        assert _riga("Si legge §9 stasera") == "Si legge «Il rituale», PAG<9> stasera"

    def test_preposizioni(self):
        assert _riga("il rito del §9 parte") == "il rito di «Il rituale», PAG<9> parte"
        assert _riga("come al §9") == "come in «Il rituale», PAG<9>"
        assert _riga("sta nel §9") == "sta in «Il rituale», PAG<9>"
        assert _riga("torna dal §9") == "torna da «Il rituale», PAG<9>"
        assert _riga("copri il §9 della") == "copri «Il rituale», PAG<9> della"
        assert _riga("Nel §9 succede") == "In «Il rituale», PAG<9> succede"
        assert _riga("la tabella del #strong[§9]") == "la tabella di #strong[«Il rituale», PAG<9>]"

    def test_il_nome_c_e_gia(self):
        assert _riga("master §8 qui") == "master, PAG<8> qui"
        assert _riga("Echo Ledger §11.") == "Echo Ledger, PAG<11>."

    def test_titolo_fra_virgolette_dopo_il_rimando(self):
        assert _riga("Tieni aperto il §8c «Manuale del guardiano»") == \
            "Tieni aperto «Manuale del guardiano», PAG<8c>"

    def test_fase_dopo_il_rimando(self):
        assert _riga("sulla scelta del §9 Fase 1.") == "sulla scelta di «Il rituale», Fase 1, PAG<9>."

    def test_cella_sola(self):
        assert _riga("  [§8],") == "  [NUM<8>],"
        assert _riga("  [#strong[§8c]],") == "  [#strong[NUM<8c>]],"

    def test_ambiguita_prima_il_capitolo_poi_il_master(self):
        # «§4 qui sotto» è il 4 della regia; «§0» della regia non esiste come «§»
        assert _riga("leggi la (§4 qui sotto)") == "leggi la (vedi PAG<4> qui sotto)"
        assert _converti("x (§4 qui sotto)").chiavi["I · Regia:4"] in _converti("x (§4 qui sotto)").typ
        # il capitolo ha la sua sezione «§»: vince sul master
        e = _converti("x (§2)", altro="== §2 — LA MIA\n(§2)")
        assert "I · Regia:2" in e.chiavi
        assert e.chiavi["I · Regia:2"] in _ultima(e)

    def test_sezione_con_rimandi_dichiarati_fuori_dal_volume(self):
        e = _converti("=== Il Ritorno\n(§8)", direttive={ix.norma("Il Ritorno"): ix.Direttiva(rimandi=2)})
        assert _ultima(e) == "(sez.~8)"
        assert e.senza_pagina

    def test_riga_di_tabella_qualificata_dal_master(self):
        e = _converti('#tabella(2,\n  [cap. II],\n  [Hella (§9)],\n  [«Altrove»],\n  [gli occhi (§8)],\n)')
        righe = e.typ.rstrip("\n").split("\n")
        assert "#rs-p((" in righe[-4]          # in tabella la forma breve
        assert righe[-2] == "  [gli occhi (sez.~8)],"

    def test_il_titolo_si_aggiunge_solo_la_prima_volta_e_se_porta_altrove(self):
        typ = ('#capitolo-aperto("I · Uno", none)\n== §1 — GLI XORN\nleggi il §1 oggi.\n'
               '#capitolo-aperto("II · Due", none)\nleggi il §1 oggi.\ne al §1 domani.\n')
        e = ix.applica_a(typ, {"I · Uno": ix.Capitolo("I · Uno", master=1)})
        righe = [r for r in e.typ.split("\n") if "leggi" in r or "domani" in r]
        assert "«" not in righe[0] and "#rs-p((" in righe[0]      # stesso capitolo
        assert "«Gli " in righe[1]                               # altrove, prima volta
        assert righe[2].startswith("e a #rs-p((")                  # già detto

    def test_in_tabella_il_rimando_e_solo_p_n(self):
        e = _converti("#tabella(2,\n  [provano a fermarlo → §9, poi §8 B],\n  [vedi il §2 «Ingresso»],\n)")
        righe = e.typ.rstrip("\n").split("\n")
        assert "#rs-p((" in righe[-3] and "«" not in righe[-3] and "vedi" not in righe[-3]
        assert "));~B" in righe[-3]
        assert "#rs-pag" in righe[-2]          # il titolo c'è già: resta la forma piena

    def test_in_tabella_la_preposizione_si_accorda_col_numero(self):
        e = _converti("#tabella(2,\n  [Nel §9 si chiude; torna],\n  [quello del §11 basta],\n)")
        righe = e.typ.rstrip("\n").split("\n")
        assert righe[-3].startswith("  [A #rs-p((")          # «Nel p. 9» non si legge
        assert righe[-2].startswith("  [quello di #rs-p((")

    def test_master_senza_numero_con_due_master_va_dove_la_sezione_e_una_sola(self):
        typ = ('#capitolo-aperto("I · Uno", none)\n== §1 — A\n'
               '#capitolo-aperto("II · Due", none)\n== §2 — B\n'
               '#capitolo-aperto("III · Tre", none)\nnel master §1 sta tutto.\n')
        e = ix.applica_a(typ, {"I · Uno": ix.Capitolo("I · Uno", master=1),
                               "II · Due": ix.Capitolo("II · Due", master=2),
                               "III · Tre": ix.Capitolo("III · Tre")})
        assert '#rs-pag(("rs-a-1", ));' in _ultima(e)

    def test_documento_esterno_senza_pagina(self):
        e = _converti("vale l'ADR-0014 §2, il mostro")
        assert _ultima(e) == "vale l'ADR-0014 sez.~2, il mostro"
        assert _riga("la scheda dei Bracieri, al §9") == "la scheda dei Bracieri, alla sez.~9"

    def test_sottosezione_senza_titolo_ripiega_sulla_madre(self):
        e = _converti("(§8b)")
        assert e.ripieghi == {"8b": "8"}

    def test_dentro_una_stringa_solo_il_titolo(self):
        assert _ultima(_converti('#griglia("vedi §9 qui")')) == '#griglia("vedi «Il rituale» qui")'

    def test_titoli_stampati_senza_segno(self):
        e = _converti("=== MAPPA T-2 — AGGUATO (§9, tattica)")
        assert "§" not in e.typ
        assert re.search(r"^== Boss: Terros|^== BOSS: TERROS", e.typ, re.M)

    def test_il_rif_pagina_di_prima_se_ne_va(self):
        assert "rif-pagina" not in _converti('(cap. II §9#rif-pagina("II", "§9");)').typ

    def test_indice_voci_e_gruppi(self):
        typ = MASTER + '=== MAPPA T-1 — PIANO\n=== Sotto sezione\n#capitolo-aperto("✉ Hint — Thorik", none)\n== Cosa\n'
        capitoli = {"II · Master": ix.Capitolo("II · Master", master=1),
                    "✉ Hint — Thorik": ix.Capitolo("✉ Hint — Thorik", lettera=True, breve="Per Thorik")}
        typ_fuori = ix.applica_a(typ, capitoli, profondita=2).typ
        voci = re.findall(r'#metadata\(\(g: "(\w+)", t: "([^"]*)"\)\) <rs-voce>', typ_fuori)
        assert ("mappa", "T-1 · Piano") in voci
        assert ("lettera", "Per Thorik") in voci
        assert ("voce", "Ingresso") in voci
        assert not any(t in ("Manuale", "Cosa", "Sotto sezione") for _, t in voci)
        solo = ix.applica_a(typ, capitoli, profondita=1).typ
        assert '"voce"' not in solo and '"mappa"' not in solo

    def test_rimandi_a_un_nome_e_non_a_un_numero(self):
        assert _riga("vedi §Echo e §«Il dono»") == "vedi sezione Echo e sezione «Il dono»"

    def test_dell_introduzione_entra_solo_il_titolo(self):
        typ = "= Il quadro\n== Sotto\n" + MASTER
        voci = re.findall(r't: "([^"]*)"', ix.applica_a(typ, {}).typ)
        assert "Il quadro" in voci and "Sotto" not in voci

    def test_il_volume_che_cita_i_capitoli_tiene_il_numero_romano(self):
        nome = "II · Il Piano della Terra"
        typ = f'#capitolo-aperto("{nome}", none)\n'
        cap = {nome: ix.Capitolo(nome, breve="Il Piano")}
        assert 't: "II · Il Piano"' in ix.applica_a(typ, cap, romani=True).typ
        assert 't: "Il Piano"' in ix.applica_a(typ, cap).typ

    def test_un_nome_fra_virgolette_non_e_un_documento(self):
        assert _riga("(il ramo «I due rami»), §9.") == "(il ramo «I due rami»), «Il rituale», PAG<9>."
        assert _riga("La sua scheda è nel Piano, §9.") == "La sua scheda è nel Piano, «Il rituale», PAG<9>."

    def test_il_capitolo_citato_per_titolo(self):
        typ = ('#capitolo-aperto("V · Il barile sulla tenda di Zog", none)\n== §10 — Dopo\n'
               '#capitolo-aperto("VI · La tenda", none)\nvedi «Il barile sulla tenda» §10.\n')
        e = ix.applica_a(typ, {})
        assert "«Il barile sulla tenda», #rs-pag" in e.typ and not e.senza_pagina

    def test_il_titolo_di_una_tabella_perde_il_numero(self):
        assert 'sezione: "Come si pronunciano"' in _converti(
            '#tabella(2, sezione: "§2 · Come si pronunciano",\n)').typ

    def test_un_file_del_repo_resta_senza_pagina(self):
        e = _converti('vedi (#raw("ARC08-11") §9)')
        assert _ultima(e) == 'vedi (#raw("ARC08-11") sez.~9)'

    def test_un_titolo_con_le_virgolette_non_le_raddoppia(self):
        typ = '== §9 — «La Forgia ricorda»\n\nvedi §9 e basta\n'
        assert "««" not in ix.applica_a(typ, {}).typ

    def test_la_lettera_dopo_il_rimando(self):
        assert _riga("cosa diventa, §11 C. Se") == "cosa diventa, «Echi», punto C, PAG<11>. Se"

    def test_un_titolo_fatto_del_solo_numero_non_resta_vuoto(self):
        e = ix.applica_a(MASTER + "== §6\n", {})
        assert "== sezione 6" in e.typ and 't: ""' not in e.typ

    def test_la_lettera_di_una_pista_resta_maiuscola(self):
        assert ix.titolo_breve_auto("Pista A — la mano che paga", "") == "Pista A — la mano che paga"

    def test_il_livello_va_in_pagina_e_non_in_indice(self):
        typ = '#capitolo-aperto("II · Master", none)\n== §5 — GLI XORN\n'
        d = ix.leggi_direttive("## §5 — GLI XORN\n<!-- breve: Gli Xorn -->\n<!-- livello: EL 13 -->\n")
        fuori = ix.applica_a(typ, {"II · Master": ix.Capitolo("II · Master", direttive=d)}).typ
        self.assertIn("== GLI XORN #context [(EL 13)];", fuori)
        self.assertIn('t: "Gli Xorn"', fuori)

    def test_nessuna_voce_d_indice_porta_el_o_gs(self):
        d = {ix.norma("Gli Xorn"): ix.Direttiva(breve="Gli Xorn (EL 13)")}
        fuori = ix.applica_a('#capitolo-aperto("M", none)\n== Gli Xorn\n',
                             {"M": ix.Capitolo("M", direttive=d)}).typ
        self.assertIn('t: "Gli Xorn"', fuori)

    def test_la_nota_di_livello_gia_nel_titolo_non_entra_nel_segnalibro(self):
        fuori = ix.applica_a("== Terros (CR 15 · duro) — boss\n", {}).typ
        self.assertIn("#context [(CR 15 · duro)];", fuori)

    def test_il_gs_dopo_il_trattino_e_con_la_tilde(self):
        self.assertEqual(ix.fuori_dai_segnalibri("Tintore — GS 1/3"), "Tintore#context [ — GS 1/3];")
        self.assertIn("#context [(EL \\~13-14)];", ix.fuori_dai_segnalibri("Duro (EL \\~13-14)"))
        fuori = ix.applica_a('#capitolo-aperto("M", none)\n== Tintore — GS 1/3\n', {}).typ
        self.assertIn('t: "Tintore"', fuori)

class TestDiChiEIlRimando(unittest.TestCase):
    """Un «§» non casca mai su un documento a caso."""

    def _vol(self, typ: str, capitoli: dict):
        e = ix.applica_a(typ, capitoli, profondita=2)
        nomi = {v: k for k, v in e.chiavi.items()}
        return e, [nomi[i] for i in re.findall(r'"(rs-a-\d+)"', _ultima(e))]

    DUE = ('#capitolo-aperto("I · Uno", none)\n== §2 — PRIMA\n== §7 — SETTE\n'
           '#capitolo-aperto("II · Due", none)\n== §2 — SECONDA\n== §3 — TERZA\n')

    @staticmethod
    def _capitoli(**altri):
        return {"I · Uno": ix.Capitolo("I · Uno", master=1),
                "II · Due": ix.Capitolo("II · Due", master=2), **altri}

    def test_due_master_senza_direttiva_si_segnala(self):
        e, dove = self._vol(self.DUE + '#capitolo-aperto("III · Note", none)\nvedi (§2).\n',
                            self._capitoli())
        self.assertEqual(e.ambigui, [("III · Note", "2", ["I · Uno", "II · Due"])])
        self.assertEqual(dove, [])

    def test_un_solo_master_ha_la_sezione(self):
        e, dove = self._vol(self.DUE + '#capitolo-aperto("III · Note", none)\nvedi (§3).\n',
                            self._capitoli())
        self.assertEqual((e.ambigui, dove), ([], ["II · Due:3"]))

    def test_il_paragrafo_nudo_di_un_master_non_va_in_un_altro(self):
        e, dove = self._vol(self.DUE + 'vedi (§7).\n', self._capitoli())
        self.assertEqual((dove, len(e.senza_pagina)), ([], 1))

    def test_chi_numera_senza_segno_parla_delle_sue(self):
        typ = self.DUE + '#capitolo-aperto("III · Supplemento", none)\n== 2. La caduta\nvedi (§2).\n'
        _, dove = self._vol(typ, self._capitoli())
        self.assertEqual(dove, ["III · Supplemento:2"])

    def test_un_nome_dichiarato_cita_il_capitolo(self):
        capitoli = self._capitoli(**{"III · Il barile": ix.Capitolo("III · Il barile", detto="supplemento")})
        typ = self.DUE + '#capitolo-aperto("III · Il barile", none)\n== 10. Dopo\n' \
            '#capitolo-aperto("II · Due", none)\n'
        for frase in ("vedi (supplemento, §10).", "le righe del §10 del supplemento."):
            _, dove = self._vol(typ + frase + "\n", dict(capitoli))
            self.assertEqual(dove, ["III · Il barile:10"], frase)

    def test_il_nome_del_file_cita_il_capitolo(self):
        capitoli = {"I · Regole": ix.Capitolo("I · Regole", file="P2D-PALIO-AVVENTURA"),
                    "II · Campagna": ix.Capitolo("II · Campagna", file="P2D-PALIO-INTEGRAZIONE")}
        typ = ('#capitolo-aperto("I · Regole", none)\n== 2. Ruoli\n'
               '#capitolo-aperto("II · Campagna", none)\n== 2. Consiglio\n'
               '#capitolo-aperto("I · Regole", none)\nil voto (INTEGRAZIONE §2).\n')
        _, dove = self._vol(typ, capitoli)
        self.assertEqual(dove, ["II · Campagna:2"])

    def test_elenco_nella_stessa_riga_resta_nello_stesso_documento(self):
        typ = self.DUE + '#capitolo-aperto("III · Note", none)\n== §2 — QUI\nleggi DEF-2 §3, §2.\n'
        _, dove = self._vol(typ, self._capitoli())
        self.assertEqual(dove, ["II · Due:3", "II · Due:2"])

    def test_riga_di_una_tabella_e_del_capitolo_stesso(self):
        typ = self.DUE + '#capitolo-aperto("III · Note", none)\nil portale (§2, riga 6).\n'
        e, dove = self._vol(typ, self._capitoli())
        self.assertEqual((dove, e.ambigui, len(e.senza_pagina)), ([], [], 1))

    def test_direttiva_con_un_nome(self):
        capitoli = self._capitoli(**{
            "III · Il barile": ix.Capitolo("III · Il barile", detto="supplemento"),
            "IV · Note": ix.Capitolo("IV · Note", direttive={
                ix.norma("Variante"): ix.Direttiva(rimandi="supplemento")})})
        typ = self.DUE + ('#capitolo-aperto("III · Il barile", none)\n== 2. La caduta\n'
                          '#capitolo-aperto("IV · Note", none)\n== Variante\nvedi (§2).\n')
        _, dove = self._vol(typ, capitoli)
        self.assertEqual(dove, ["III · Il barile:2"])
        self.assertEqual(ix.leggi_direttive("## T\n<!-- rimandi: Supplemento -->\n")["t"].rimandi,
                         "supplemento")

    def test_ripiego_7a_su_7_solo_se_7a_non_ha_titolo(self):
        typ = ('#capitolo-aperto("I · Uno", none)\n== §7 — SETTE\n=== 7a. Il salto\nvedi (§7a).\n')
        capitoli = {"I · Uno": ix.Capitolo("I · Uno", master=1)}
        e, dove = self._vol(typ, capitoli)
        self.assertEqual((dove, e.ripieghi), (["I · Uno:7a"], {}))
        e, dove = self._vol(typ.replace("=== 7a. Il salto\n", ""), capitoli)
        self.assertEqual((dove, e.ripieghi), (["I · Uno:7"], {"7a": "7"}))
        self.assertIn("§7a→§7", ix.riassunto(e))

    def test_il_rimando_usa_il_titolo_che_sta_in_pagina(self):
        typ = ('#capitolo-aperto("I · Uno", none)\n== §1 — HIGHLIGHT PER PG\n'
               '== §2 — GLI XORN DELLA FORESTA\n'
               '#capitolo-aperto("II · Due", none)\nleggi il §1 e poi vedi §2.\n')
        capitoli = {"I · Uno": ix.Capitolo("I · Uno", master=1, direttive={
            ix.norma("§1 — HIGHLIGHT PER PG"): ix.Direttiva(breve="Il momento di ogni PG"),
            ix.norma("§2 — GLI XORN DELLA FORESTA"): ix.Direttiva(breve="Gli Xorn")})}
        e = ix.applica_a(typ, capitoli, corpus="Il highlight per i PG.")
        self.assertIn("«Highlight per PG»", _ultima(e))
        self.assertIn("«Gli Xorn»", _ultima(e))


class TestIlCancelloDellOrdine(unittest.TestCase):
    """`misura_ordine` legge l'indice e i segnalibri, che non hanno più il «§»."""

    def test_un_capitolo_numerato_tiene_il_nome_del_manifest(self):
        capitoli = {"III · Il cast: chi c'è": ix.Capitolo("III · Il cast: chi c'è", breve="La cassetta del DM"),
                    "IV · La cassetta del DM: cast": ix.Capitolo("IV · La cassetta del DM: cast",
                                                               breve="La cassetta del DM")}
        typ = "".join(f'#capitolo-aperto({json.dumps(c, ensure_ascii=False)}, none)\n== Sezione\n'
                      for c in capitoli)
        voci = ix.applica_a(typ, capitoli, romani=True).typ
        self.assertIn('t: "III · Il cast: chi c\'è"', voci)
        self.assertIn('t: "IV · La cassetta del DM"', voci)

    def test_le_regole_dei_ruoli_non_cercano_il_segno(self):
        radice = Path(__file__).resolve().parents[2]
        con_segno = [f"{m.name}: {r['titolo']}" for m in radice.glob("**/*.manifest.json")
                     for r in json.loads(m.read_text(encoding="utf-8")).get("ruoli_sezioni", [])
                     if "§" in r["titolo"] + r.get("riassume", "")]
        self.assertEqual(con_segno, [])


class TestTitoliEDirettive(unittest.TestCase):

    def test_un_titolo_corto_non_si_taglia(self):
        for titolo in ("Giorno 3 — la Corsa", "Mappa T-1 — il piano", "3.2 · Variante: la lotta"):
            self.assertIn(titolo.split()[-1], ix.titolo_breve_auto(titolo, ""))

    def test_un_titolo_lunghissimo_si_ferma_solo_se_resta_intero(self):
        lungo = "Il tramonto sulle mura di Hammerfist — " + "parole " * 8
        self.assertEqual(ix.titolo_breve_auto(lungo, ""), "Il tramonto sulle mura di Hammerfist")
        monco = "Giorno 3 — " + "parole " * 12
        self.assertIn("parole", ix.titolo_breve_auto(monco, ""))

    def test_sigle_e_nomi_delle_mappe_restano(self):
        corpus = "a 3 m dal png, il pg e la mappa m"
        self.assertEqual(ix.titolo_breve_auto("PG E PNG SULLA MAPPA M7-A", corpus),
                         "PG e PNG sulla mappa M7-A")

    def test_una_direttiva_non_fa_di_una_sezione_uno_scontro(self):
        import domande_developer as dd
        md = "## 7b. La porta\n<!-- livello: EL 11 -->\n\nUna stanza vuota.\n"
        self.assertEqual(dd.analizza(md), dd.analizza(md.replace("<!-- livello: EL 11 -->\n", "")))

    def test_una_direttiva_in_fondo_al_file_si_toglie(self):
        from dmcore.testo import togli_blocchi_storici
        for nota in ("<!-- breve: X -->", "<!-- detto: supplemento -->", "<!-- livello: EL 3 -->"):
            self.assertNotIn(nota, togli_blocchi_storici("## Titolo\n" + nota))

