"""sovrapposizione_372_1372: le mappe di Hammerfist del 372 e del 1372 si
sovrappongono (R-266).

Casi sintetici su master e contratti scritti in una cartella temporanea
(oggetto presente, assente, dichiarato assente, scarto d'asse dentro e fuori
tolleranza, ancore che non tornano) e una prova sul corpus vero, marcata
«baseline di R-266», che si aggiorna a lotto L2 fatto.
"""

import contextlib
import copy
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
REPO = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))
import sovrapposizione_372_1372 as S  # noqa: E402

M372 = "372.md"
M1372 = "1372.md"
CONTRATTO = "contratto-1372.json"

# 372: 10 colonne A-J, 8 righe. Statua B-C02, campane I02, porta B-C08.
RIGHE_372 = [
    "🏰🏰🏰🏰🏰🏰🏰🏰🏰🏰",
    "🏰🗿🗿⬜⬜⬜⬜⬜🔔🏰",
    "🏰⬜⬜⬜⬜⬜⬜⬜⬜🏰",
    "🏰⬜⬜⬜⬜⬜⬜⬜⬜🏰",
    "🏰⬜⬜⬜⬜⬜⬜⬜⬜🏰",
    "🏰⬜⬜⬜⬜⬜⬜⬜⬜🏰",
    "🏰⬜⬜⬜⬜⬜⬜⬜⬜🏰",
    "🏰🚪🚪🏰🏰🏰🏰🏰🏰🏰",
]
# 1372: 12 colonne A-L, 8 righe, tutte di terreno: contano le direttive.
RIGHE_1372 = ["⬜" * 12 for _ in range(8)]


def _master(cartella: Path, nome: str, righe: list[str], titolo: str, direttive: list[str]) -> None:
    corpo = [f"## {titolo}", "", "```", titolo,
             "COL →  " + " ".join(chr(65 + i) for i in range(len(righe[0])))]
    corpo += [f"{i:02d}    {r}" for i, r in enumerate(righe, 1)]
    corpo += ["@north N", "@tipo tattica esterno", *direttive, "```", ""]
    (cartella / nome).write_text("\n".join(corpo), encoding="utf-8")


def _dati() -> dict:
    return {
        "schema_version": "1.0",
        "baseline": "2026-12-16",
        "scala_m": 1.5,
        "mappa372": {"file": M372, "titolo": "CORTILE 372"},
        "mappe1372": [
            {"id": "X1", "file": M1372, "titolo": "MAPPA X1", "contratto": CONTRATTO,
             "cortile": {"righe": [1, 8]}},
        ],
        "ancore372": {
            "statua": {"celle": ["B02-C02"], "simboli": ["🗿"]},
            "porta": {"celle": ["B08-C08"], "simboli": ["🚪"]},
            "campane": {"celle": ["I02"], "simboli": ["🔔"]},
        },
        "ancore1372": {
            "statua": {"zona": "^Statua del Re"},
            "porta": {"zona": "^PORTA INTERNA"},
        },
        "oggetti": [
            {"id": "statua", "nome": "Statua del re", "ancora372": "statua",
             "cerca1372": {"testo": ["statua del re"]}},
            {"id": "campane", "nome": "Campane", "ancora372": "campane",
             "cerca1372": {"testo": ["campane"]}},
        ],
        "scarti": [
            {"id": "asse", "nome": "Asse porta-statua",
             "da372": "porta", "su372": "statua", "da1372": "porta", "su1372": "statua",
             "metriche": [{"tipo": "dx", "tolleranza_colonne": 1}]},
        ],
    }


class Mondo:
    """Una cartella con i due master e il contratto, e i dati da misurare."""

    def __init__(self, zone1372=None, contratto=None):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        zone1372 = ["@zone E02-F02 ; Statua del Re Antenato",
                    "@zone E08-F08 ; PORTA INTERNA"] if zone1372 is None else zone1372
        _master(self.dir, M372, RIGHE_372, "CORTILE 372", [])
        _master(self.dir, M1372, RIGHE_1372, "MAPPA X1", zone1372)
        (self.dir / CONTRATTO).write_text(json.dumps(
            contratto or {"scale_m_per_square": 1.5, "structures": [], "units": []}), encoding="utf-8")
        self.dati = _dati()

    def misura(self) -> dict:
        return S.misura(self.dati, self.dir)

    def chiudi(self):
        self._tmp.cleanup()


def _oggetto(rap: dict, id_: str) -> dict:
    return next(o for o in rap["oggetti"] if o["id"] == id_)


def _scarto(rap: dict, id_: str) -> dict:
    return next(s for s in rap["scarti"] if s["id"] == id_)


class Base(unittest.TestCase):
    def mondo(self, **kw) -> Mondo:
        m = Mondo(**kw)
        self.addCleanup(m.chiudi)
        return m


class TestOggetti(Base):
    def test_oggetto_presente(self):
        rap = self.mondo().misura()
        self.assertEqual(_oggetto(rap, "statua")["stato"], "presente")
        self.assertEqual(_oggetto(rap, "statua")["mappe"]["X1"]["presente"], True)

    def test_oggetto_assente_e_un_rilievo(self):
        rap = self.mondo().misura()
        self.assertEqual(_oggetto(rap, "campane")["stato"], "mancante")
        codici = [(r["codice"], r["id"]) for r in rap["rilievi"]]
        self.assertIn(("oggetto/mancante", "campane"), codici)
        self.assertEqual(rap["riepilogo"]["oggetti"],
                         {"totale": 2, "presenti": 1, "mancanti": 1, "dichiarati": 0})

    def test_oggetto_dichiarato_assente_non_e_mancante(self):
        m = self.mondo()
        m.dati["oggetti"][1]["assente_per_scelta"] = {
            "motivo": "le campane non sono mai state rimontate dopo l'incendio",
            "decisione": "Jfs, 2026-12-20, card su R-266"}
        rap = m.misura()
        self.assertEqual(_oggetto(rap, "campane")["stato"], "dichiarato")
        self.assertEqual(rap["riepilogo"]["oggetti"]["dichiarati"], 1)
        self.assertEqual(rap["riepilogo"]["oggetti"]["mancanti"], 0)
        self.assertEqual(rap["riepilogo"]["da_dichiarare"], 0)

    def test_dichiarazione_senza_decisione_non_vale(self):
        m = self.mondo()
        m.dati["oggetti"][1]["assente_per_scelta"] = {"motivo": "una scelta di gioco qualsiasi"}
        rap = m.misura()
        self.assertEqual(_oggetto(rap, "campane")["stato"], "mancante")
        codici = {r["codice"] for r in rap["rilievi"]}
        self.assertIn("dichiarazione/non-valida", codici)

    def test_dichiarazione_con_valori_non_testuali_non_vale(self):
        """`str(None)` non e' vuoto: una decisione nulla passava per una decisione."""
        motivo = "una scelta di gioco qualsiasi"
        for dic in ({"motivo": motivo, "decisione": v} for v in (None, False, 0, [], {}, ["x"])):
            with self.subTest(dic=dic):
                self.assertFalse(S.dichiarazione_valida(dic))
        for motivo_falso in (None, [None] * 3, {"a": "lunga quanto serve"}, 10**20):
            with self.subTest(motivo=motivo_falso):
                self.assertFalse(S.dichiarazione_valida({"motivo": motivo_falso, "decisione": "Jfs"}))

    def test_dichiarato_assente_ma_presente_e_incoerente(self):
        m = self.mondo()
        m.dati["oggetti"][0]["assente_per_scelta"] = {
            "motivo": "la statua e' stata tolta dal cortile", "decisione": "Jfs, 2026-12-20"}
        rap = m.misura()
        self.assertEqual(_oggetto(rap, "statua")["stato"], "presente")
        self.assertIn("dichiarazione/incoerente", {r["codice"] for r in rap["rilievi"]})

    def test_fuori_dal_cortile_non_conta(self):
        m = self.mondo(zone1372=["@zone E02-F02 ; Statua del Re Antenato",
                                 "@zone E08-F08 ; PORTA INTERNA",
                                 "@zone A20-B20 ; Campane della torre"])
        m.dati["mappe1372"][0]["cortile"] = {"righe": [1, 8]}
        rap = m.misura()
        self.assertEqual(_oggetto(rap, "campane")["stato"], "mancante")

    def test_trova_anche_nel_contratto(self):
        contratto = {"scale_m_per_square": 1.5, "units": [],
                     "structures": [{"type": "🔔", "label": "Campane sulla torre",
                                     "rect": [3.0, 1.5, 3.0, 1.5]}]}
        rap = self.mondo(contratto=contratto).misura()
        self.assertEqual(_oggetto(rap, "campane")["stato"], "presente")

    def test_contratto_fuori_dal_cortile_non_conta(self):
        contratto = {"scale_m_per_square": 1.5, "units": [],
                     "structures": [{"type": "🔔", "label": "Campane sulla torre",
                                     "rect": [3.0, 30.0, 3.0, 1.5]}]}
        rap = self.mondo(contratto=contratto).misura()
        self.assertEqual(_oggetto(rap, "campane")["stato"], "mancante")

    def test_oggetto_con_simbolo(self):
        m = self.mondo()
        m.dati["oggetti"][1]["cerca1372"] = {"simboli": ["🔔"]}
        _master(m.dir, M1372, ["⬜" * 11 + "🔔"] + RIGHE_1372[1:], "MAPPA X1",
                ["@zone E02-F02 ; Statua del Re Antenato", "@zone E08-F08 ; PORTA INTERNA"])
        self.assertEqual(_oggetto(m.misura(), "campane")["stato"], "presente")

    def test_mancante_in_una_sola_mappa_e_mancante(self):
        m = self.mondo()
        secondo = copy.deepcopy(m.dati["mappe1372"][0])
        secondo["id"] = "X2"
        secondo["titolo"] = "MAPPA X2"
        m.dati["mappe1372"].append(secondo)
        _master(m.dir, M1372, RIGHE_1372, "MAPPA X1", ["@zone E02-F02 ; Statua del Re Antenato",
                                                      "@zone E08-F08 ; PORTA INTERNA"])
        # X2 ha lo stesso file e quindi lo stesso titolo X1: cerchiamo X2 in un file suo
        _master(m.dir, "1372b.md", RIGHE_1372, "MAPPA X2", ["@zone E08-F08 ; PORTA INTERNA"])
        m.dati["mappe1372"][1]["file"] = "1372b.md"
        rap = m.misura()
        statua = _oggetto(rap, "statua")
        self.assertEqual(statua["stato"], "mancante")
        self.assertEqual(statua["mappe"]["X1"]["presente"], True)
        self.assertEqual(statua["mappe"]["X2"]["presente"], False)


    def test_una_nota_del_contratto_non_fa_presenza(self):
        """Una nota non ha un posto: non prova che l'oggetto stia nel cortile."""
        contratto = {"scale_m_per_square": 1.5,
                     "notes": ["le campane del 372 non ci sono piu'"]}
        rap = self.mondo(contratto=contratto).misura()
        self.assertEqual(_oggetto(rap, "campane")["stato"], "mancante")

    def test_motivo_minimo_al_limite(self):
        corto = "x" * (S.MOTIVO_MINIMO - 1)
        self.assertFalse(S.dichiarazione_valida({"motivo": corto, "decisione": "Jfs"}))
        self.assertFalse(S.dichiarazione_valida({"motivo": f"  {corto}  ", "decisione": "Jfs"}))
        self.assertTrue(S.dichiarazione_valida({"motivo": corto + "x", "decisione": "Jfs"}))
        self.assertEqual(S.MOTIVO_MINIMO, 15)


class TestAsse(Base):
    def test_asse_dentro_tolleranza(self):
        rap = self.mondo().misura()
        s = _scarto(rap, "asse")
        self.assertEqual(s["stato"], "ok")
        self.assertEqual(s["misura372"]["dx"], 0)
        self.assertEqual(s["mappe"]["X1"]["dx"], 0)

    def test_asse_fuori_tolleranza(self):
        m = self.mondo(zone1372=["@zone E02-F02 ; Statua del Re Antenato",
                                 "@zone H08-I08 ; PORTA INTERNA"])
        rap = m.misura()
        s = _scarto(rap, "asse")
        self.assertEqual(s["stato"], "scarto")
        self.assertEqual(s["mappe"]["X1"]["dx"], 3)
        self.assertEqual(s["mappe"]["X1"]["scarto_colonne"], 3)
        self.assertEqual(s["mappe"]["X1"]["scarto_m"], 4.5)
        self.assertIn(("asse/scarto", "asse"), [(r["codice"], r["id"]) for r in rap["rilievi"]])

    def test_scarto_sul_limite_della_tolleranza_e_ok(self):
        m = self.mondo(zone1372=["@zone E02-F02 ; Statua del Re Antenato",
                                 "@zone F08-G08 ; PORTA INTERNA"])
        self.assertEqual(_scarto(m.misura(), "asse")["stato"], "ok")

    def test_scarto_dichiarato(self):
        m = self.mondo(zone1372=["@zone E02-F02 ; Statua del Re Antenato",
                                 "@zone H08-I08 ; PORTA INTERNA"])
        m.dati["scarti"][0]["dichiarato"] = {
            "motivo": "la Porta Interna si e' spostata con la scarpa del 1372",
            "decisione": "Jfs, 2026-12-20"}
        rap = m.misura()
        self.assertEqual(_scarto(rap, "asse")["stato"], "dichiarato")
        self.assertEqual(rap["riepilogo"]["da_dichiarare"], 1)  # solo le campane mancano

    def test_larghezza_e_una_metrica_a_parte(self):
        m = self.mondo(zone1372=["@zone E02-F02 ; Statua del Re Antenato",
                                 "@zone E08-H08 ; PORTA INTERNA"])
        m.dati["scarti"][0]["metriche"] = [{"tipo": "dx", "tolleranza_colonne": 1},
                                           {"tipo": "larghezza", "tolleranza_colonne": 1}]
        s = _scarto(m.misura(), "asse")
        self.assertEqual(s["misura372"]["larghezza"], 2)
        self.assertEqual(s["mappe"]["X1"]["larghezza"], 4)
        self.assertEqual(s["stato"], "scarto")
        self.assertEqual(s["mappe"]["X1"]["fallite"], ["larghezza"])


    def test_il_segno_dello_scarto_conta(self):
        """+7 colonne nel 372 e -7 nel 1372 sono 14 colonne di scarto, non zero."""
        m = self.mondo(zone1372=["@zone H02-I02 ; Statua del Re Antenato",
                                 "@zone A08-B08 ; PORTA INTERNA"])
        m.dati["scarti"][0]["da372"] = "campane"
        s = _scarto(m.misura(), "asse")
        self.assertEqual(s["misura372"]["dx"], 7)
        self.assertEqual(s["mappe"]["X1"]["dx"], -7)
        self.assertEqual(s["mappe"]["X1"]["scarto_colonne"], 14)
        self.assertEqual(s["stato"], "scarto")

    def test_larghezza_piu_stretta_e_uno_scarto(self):
        m = self.mondo(zone1372=["@zone E02-F02 ; Statua del Re Antenato",
                                 "@zone E08-E08 ; PORTA INTERNA"])
        m.dati["scarti"][0]["metriche"] = [{"tipo": "larghezza", "tolleranza_colonne": 0}]
        s = _scarto(m.misura(), "asse")
        self.assertEqual(s["mappe"]["X1"]["scarto_larghezza"], 1)
        self.assertEqual(s["mappe"]["X1"]["fallite"], ["larghezza"])

    def test_scarto_nella_sola_seconda_mappa(self):
        m = self.mondo()
        m.dati["mappe1372"].append({"id": "X2", "file": "1372b.md", "titolo": "MAPPA X2",
                                    "cortile": {"righe": [1, 8]}})
        _master(m.dir, "1372b.md", RIGHE_1372, "MAPPA X2",
                ["@zone E02-F02 ; Statua del Re Antenato", "@zone H08-I08 ; PORTA INTERNA"])
        rap = m.misura()
        s = _scarto(rap, "asse")
        self.assertEqual(s["stato"], "scarto")
        self.assertEqual(s["mappe"]["X1"]["fallite"], [])
        self.assertEqual(s["mappe"]["X2"]["fallite"], ["dx"])
        messaggio = next(r["messaggio"] for r in rap["rilievi"] if r["codice"] == "asse/scarto")
        self.assertIn("X2", messaggio)
        self.assertNotIn("X1", messaggio)

    def test_scarto_con_dichiarazione_non_valida(self):
        m = self.mondo(zone1372=["@zone E02-F02 ; Statua del Re Antenato",
                                 "@zone H08-I08 ; PORTA INTERNA"])
        m.dati["scarti"][0]["dichiarato"] = {"motivo": "si e' spostata con la scarpa"}
        rap = m.misura()
        self.assertEqual(_scarto(rap, "asse")["stato"], "scarto")
        self.assertIsNone(_scarto(rap, "asse")["dichiarato"])
        per_codice = {(r["codice"], r["id"]): r for r in rap["rilievi"]}
        self.assertIn(("dichiarazione/non-valida", "asse"), per_codice)
        self.assertFalse(per_codice[("asse/scarto", "asse")]["dichiarato"])

    def test_scarto_dichiarato_ma_in_tolleranza_e_incoerente(self):
        m = self.mondo()
        m.dati["scarti"][0]["dichiarato"] = {
            "motivo": "la Porta Interna si e' spostata", "decisione": "Jfs, 2026-12-20"}
        rap = m.misura()
        self.assertEqual(_scarto(rap, "asse")["stato"], "ok")
        self.assertIn(("dichiarazione/incoerente", "asse"),
                      [(r["codice"], r["id"]) for r in rap["rilievi"]])


class TestAncore(Base):
    def test_ancora_372_con_simbolo_sbagliato(self):
        m = self.mondo()
        m.dati["ancore372"]["campane"]["simboli"] = ["🗼"]
        rap = m.misura()
        self.assertIn(("ancora/372", "campane"), [(r["codice"], r["id"]) for r in rap["rilievi"]])

    def test_ancora_1372_mancante(self):
        rap = self.mondo(zone1372=["@zone E02-F02 ; Statua del Re Antenato"]).misura()
        self.assertEqual(_scarto(rap, "asse")["stato"], "non-misurato")
        self.assertIn("ancora/1372", {r["codice"] for r in rap["rilievi"]})

    def test_ancora_1372_ambigua(self):
        rap = self.mondo(zone1372=["@zone E02-F02 ; Statua del Re Antenato",
                                   "@zone E08-F08 ; PORTA INTERNA",
                                   "@zone A08-B08 ; PORTA INTERNA bis"]).misura()
        self.assertIn("ancora/1372-ambigua", {r["codice"] for r in rap["rilievi"]})

    def test_mappa_non_trovata_nel_file(self):
        m = self.mondo()
        m.dati["mappe1372"][0]["titolo"] = "NON ESISTE"
        with self.assertRaises(S.ErroreDati):
            m.misura()


class TestDati(unittest.TestCase):
    def test_schema_version_sconosciuta(self):
        d = _dati()
        d["schema_version"] = "9.9"
        with self.assertRaises(S.ErroreDati):
            S.valida_dati(d)

    def test_chiave_mancante(self):
        d = _dati()
        del d["oggetti"]
        with self.assertRaises(S.ErroreDati):
            S.valida_dati(d)

    def test_ancora_che_non_esiste(self):
        d = _dati()
        d["oggetti"][0]["ancora372"] = "inventata"
        with self.assertRaises(S.ErroreDati):
            S.valida_dati(d)

    def test_dati_buoni(self):
        S.valida_dati(_dati())


    def test_elenchi_vuoti_non_danno_verde(self):
        for chiave in ("oggetti", "scarti", "mappe1372"):
            with self.subTest(chiave=chiave):
                d = _dati()
                d[chiave] = []
                with self.assertRaises(S.ErroreDati):
                    S.valida_dati(d)

    def test_dati_malformati(self):
        def metti(*passi):
            *via, ultimo, valore = passi

            def guasta(d):
                for p in via:
                    d = d[p]
                d[ultimo] = valore
            return guasta

        def togli(*passi):
            *via, ultimo = passi

            def guasta(d):
                for p in via:
                    d = d[p]
                del d[ultimo]
            return guasta

        casi = [
            metti("scala_m", "a"), metti("scala_m", None), metti("scala_m", 0),
            metti("scala_m", True), metti("scala_m", float("nan")),
            metti("mappa372", {}), metti("mappa372", "372.md"),
            metti("mappe1372", "x"), metti("mappe1372", ["x"]), togli("mappe1372", 0, "id"),
            togli("mappe1372", 0, "cortile"), metti("mappe1372", 0, "cortile", "righe", [1]),
            metti("mappe1372", 0, "cortile", "righe", ["1", "8"]),
            metti("mappe1372", 0, "contratto", 3),
            metti("ancore372", []), togli("ancore372", "statua", "celle"),
            metti("ancore372", "statua", "celle", []), metti("ancore372", "statua", "celle", [2]),
            metti("ancore372", "statua", "simboli", 1),
            metti("ancore1372", "statua", {}), metti("ancore1372", "statua", "zona", "("),
            metti("oggetti", None), metti("oggetti", ["x"]), togli("oggetti", 0, "id"),
            metti("oggetti", 0, "id", []), togli("oggetti", 0, "nome"),
            metti("oggetti", 0, "ancora372", []),
            metti("oggetti", 0, "cerca1372", {"testo": "statua"}),
            metti("oggetti", 0, "cerca1372", {"testo": ["("]}),
            metti("oggetti", 0, "cerca1372", {"simboli": [1]}),
            metti("oggetti", 0, "mappe", 1),
            metti("scarti", ["x"]), togli("scarti", 0, "nome"), metti("scarti", 0, "da372", []),
            metti("scarti", 0, "metriche", ["dx"]), metti("scarti", 0, "metriche", 1),
            metti("scarti", 0, "metriche", 0, "tolleranza_colonne", True),
            metti("scarti", 0, "metriche", 0, "tolleranza_colonne", float("inf")),
        ]
        for i, guasta in enumerate(casi):
            with self.subTest(caso=i):
                d = _dati()
                guasta(d)
                with self.assertRaises(S.ErroreDati):
                    S.valida_dati(d)


class TestMasterEContratto(Base):
    def test_contratto_malformato(self):
        for testo in (b"[1]", b"\xff\xfe", b"{", b'{"scale_m_per_square": "a"}',
                      b'{"structures": [{"label": "a", "rect": ["a", 1, 1, 1]}]}',
                      b'{"structures": [{"label": "a", "area": {"rect": [1, 1, null, 1]}}]}',
                      b'{"units": [{"name": "a", "at": [1, "b"]}]}',
                      b'{"structures": [{"label": "a", "path": [[1, 1], [2, "b"]]}]}'):
            with self.subTest(testo=testo):
                m = self.mondo()
                (m.dir / CONTRATTO).write_bytes(testo)
                with self.assertRaises(S.ErroreDati):
                    m.misura()

    def test_master_non_utf8(self):
        for nome in (M372, M1372):
            with self.subTest(nome=nome):
                m = self.mondo()
                (m.dir / nome).write_bytes(b"\xff\xfe\xe8")
                with self.assertRaises(S.ErroreDati):
                    m.misura()


class TestRiga(Base):
    def test_riepilogo_a_una_riga(self):
        riga = S.riga_riepilogo(self.mondo().misura())
        self.assertNotIn("\n", riga)
        self.assertIn("1/2", riga)
        self.assertTrue(riga.startswith("sovrapposizione 372-1372"))


class BaseCli(Base):
    def _lancia(self, *argv) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            rc = S.main(list(argv))
        return rc, out.getvalue()

    def _scrivi(self, m: Mondo) -> Path:
        p = m.dir / "dati.json"
        p.write_text(json.dumps(m.dati), encoding="utf-8")
        return p


class TestCli(BaseCli):
    def test_strict_esce_1_con_rilievi(self):
        m = self.mondo()
        p = self._scrivi(m)
        rc, _ = self._lancia("--dati", str(p), "--radice", str(m.dir), "--strict")
        self.assertEqual(rc, 1)

    def test_senza_strict_esce_0(self):
        m = self.mondo()
        rc, out = self._lancia("--dati", str(self._scrivi(m)), "--radice", str(m.dir))
        self.assertEqual(rc, 0)
        self.assertIn("sovrapposizione 372-1372", out)

    def test_strict_esce_0_senza_rilievi(self):
        m = self.mondo()
        m.dati["oggetti"].pop(1)
        rc, _ = self._lancia("--dati", str(self._scrivi(m)), "--radice", str(m.dir), "--strict")
        self.assertEqual(rc, 0)

    def test_json_ripetibile_e_ben_formato(self):
        m = self.mondo()
        p = self._scrivi(m)
        a, b = m.dir / "a.json", m.dir / "b.json"
        self._lancia("--dati", str(p), "--radice", str(m.dir), "--json", str(a))
        self._lancia("--dati", str(p), "--radice", str(m.dir), "--json", str(b))
        self.assertEqual(a.read_bytes(), b.read_bytes())
        rap = json.loads(a.read_text(encoding="utf-8"))
        self.assertEqual(rap["schema_version"], "1.0")
        for chiave in ("oggetti", "scarti", "rilievi", "riepilogo"):
            self.assertIn(chiave, rap)

    def test_dati_inesistenti_esce_2(self):
        rc, _ = self._lancia("--dati", "/non/esiste.json")
        self.assertEqual(rc, 2)

    def test_master_inesistente_esce_2(self):
        m = self.mondo()
        m.dati["mappa372"]["file"] = "non-c-e.md"
        rc, _ = self._lancia("--dati", str(self._scrivi(m)), "--radice", str(m.dir))
        self.assertEqual(rc, 2)


class TestCliErrori(BaseCli):
    def test_file_dati_non_utf8_esce_2(self):
        m = self.mondo()
        p = m.dir / "dati.json"
        p.write_bytes(b"\xff\xfe\xe8")
        rc, _ = self._lancia("--dati", str(p), "--radice", str(m.dir))
        self.assertEqual(rc, 2)

    def test_json_in_cartella_inesistente_esce_2(self):
        m = self.mondo()
        rc, _ = self._lancia("--dati", str(self._scrivi(m)), "--radice", str(m.dir),
                             "--json", str(m.dir / "non" / "c-e.json"))
        self.assertEqual(rc, 2)


class TestBaselineR266(unittest.TestCase):
    """baseline di R-266, misurata il 2026-12-16 sul corpus vero.

    Si aggiorna a lotto L2 fatto: quando un oggetto torna nel cortile del
    1372, o una scelta di Jfs lo dichiara assente, o un asse rientra nella
    tolleranza, l'insieme atteso qui sotto cala. I numeri (colonne, metri,
    quantita') si leggono dal corpus e non si scrivono qui: vale solo che il
    rapporto sia ben formato e che i rilievi siano quelli noti.
    """

    # R-267 (2026-12-20): il nucleo del 372 sta nella 2A e nella H3-1; resta dichiarata solo la larghezza dell'atrio
    OGGETTI_NOTI_MANCANTI = set()
    SCARTI_NOTI = set()

    @classmethod
    def setUpClass(cls):
        cls.dati = S.carica_dati(S.DATI)
        cls.rap = S.misura(cls.dati, REPO)

    def test_rapporto_ben_formato(self):
        rap = self.rap
        ogg = rap["riepilogo"]["oggetti"]
        self.assertEqual(ogg["totale"], len(self.dati["oggetti"]))
        self.assertEqual(ogg["presenti"] + ogg["mancanti"] + ogg["dichiarati"], ogg["totale"])
        self.assertEqual(len(rap["scarti"]), len(self.dati["scarti"]))
        for s in rap["scarti"]:
            self.assertIn(s["stato"], {"ok", "scarto", "dichiarato", "non-misurato"})
        self.assertEqual(rap["schema_version"], "1.0")
        json.dumps(rap)

    def test_nessuna_ancora_rotta(self):
        """Le ancore dei dati tornano con i master: se no, la misura non vale."""
        codici = {r["codice"] for r in self.rap["rilievi"]}
        self.assertFalse({c for c in codici if c.startswith("ancora/")}, self.rap["rilievi"])
        self.assertFalse({s["id"] for s in self.rap["scarti"] if s["stato"] == "non-misurato"})

    def test_rilievi_noti_di_oggi(self):
        mancanti = {o["id"] for o in self.rap["oggetti"] if o["stato"] == "mancante"}
        scarti = {s["id"] for s in self.rap["scarti"] if s["stato"] == "scarto"}
        self.assertEqual(mancanti, self.OGGETTI_NOTI_MANCANTI)
        self.assertEqual(scarti, self.SCARTI_NOTI)
        presenti = {o["id"] for o in self.rap["oggetti"] if o["stato"] == "presente"}
        assenti = {o["id"] for o in self.rap["oggetti"] if o["stato"] == "dichiarato"}
        # la torre est del cortile non esiste piu' nel 1372 (Jfs, 23/12)
        self.assertEqual(assenti, {"torre-est"})
        self.assertEqual(presenti, {o["id"] for o in self.dati["oggetti"]} - assenti)
        dichiarati = {s["id"] for s in self.rap["scarti"] if s["stato"] == "dichiarato"}
        self.assertEqual(dichiarati, {"atrio"})

    def test_gli_scarti_noti_sulle_due_mappe(self):
        fallite = {s["id"]: {mid: v["fallite"] for mid, v in s["mappe"].items()} for s in self.rap["scarti"]}
        # R-267: asse, torre nord e scarto dell'atrio rientrano; resta la sola larghezza del portone
        attese = {"asse": [], "torre-nord": [], "atrio": ["larghezza"]}
        self.assertEqual(fallite, {k: {"2A": v, "H3-1": v} for k, v in attese.items()})

    def test_la_misura_non_scrive_niente(self):
        prima = S.DATI.read_bytes()
        S.misura(self.dati, REPO)
        self.assertEqual(prima, S.DATI.read_bytes())


if __name__ == "__main__":
    unittest.main()
