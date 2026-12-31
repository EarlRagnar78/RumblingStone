"""R-298: i sistemi minimi della prova della guida (5e e PF2e) restano coerenti."""
import importlib.util
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ESTRATTORE = ROOT / "plans" / "esperimenti" / "r298-prova-guida" / "estrai_condizioni_minime.py"
ABILITA = ROOT / "plans" / "esperimenti" / "r320-abilita-5x-pf2e" / "estrai_abilita_5x_pf2e.py"
PERICOLI = ROOT / "plans" / "esperimenti" / "r320-pf2e-pericoli" / "estrai_pericoli_pf2e.py"


def carica_estrattore():
    """Il modulo dell'esperimento si carica nel test che lo usa: se la cartella si archivia, gli altri test restano."""
    spec = importlib.util.spec_from_file_location("estrai_condizioni_minime", ESTRATTORE)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
CAT = set(tomllib.loads((ROOT / "sistemi" / "catalogo.toml").read_text(encoding="utf-8"))["capacita"])


class TestProvaNuoviSistemi(unittest.TestCase):
    def prova(self, sid, minimo, con_dati_attesi=("regole.condizioni",)):
        s = tomllib.loads((ROOT / "sistemi" / sid / "sistema.toml").read_text(encoding="utf-8"))
        self.assertEqual(set(s["capacita"]), CAT)
        con_dati = [c for c, v in s["capacita"].items() if "dati" in v]
        self.assertEqual(sorted(con_dati), sorted(con_dati_attesi))
        d = tomllib.loads((ROOT / "sistemi" / sid / "dati" / "condizioni.toml").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(d["condizioni"]), minimo)
        self.assertEqual(len(d["condizioni"]), len(set(d["condizioni"])))

    def test_dnd5e(self):
        self.prova("dnd5e", 15, ("regole.abilita_usi", "regole.condizioni", "regole.veleni_malattie"))

    def test_5e_veleni(self):
        """R-320 lotto 2: i 14 veleni dell'SRD 5.2.1, con CD e tiro salvezza su tutti; nessuna descrizione."""
        d = tomllib.loads((ROOT / "sistemi" / "dnd5e" / "dati" / "veleni_malattie.toml").read_text(encoding="utf-8"))
        self.assertEqual(set(d), {"veleni"})
        v = d["veleni"]
        self.assertEqual(len(v), 14)
        self.assertEqual(len({x["nome"] for x in v}), 14)
        for x in v:
            self.assertIn(x["via"], {"ingested", "inhaled", "contact", "injury"}, x["nome"])
            self.assertGreater(x["prezzo_mo"], 0, x["nome"])
            self.assertIn("cd", x, x["nome"])
            self.assertEqual(x["ts"], "constitution", x["nome"])
            self.assertFalse({"descrizione", "description", "testo"} & set(x), x["nome"])
        # Burnt Othur Fumes: 3d6 al primo tiro fallito, 1d6 a ogni tiro fallito successivo
        othur = next(x for x in v if x["nome"] == "Burnt Othur Fumes")
        self.assertEqual((othur["danni"], othur["danni_successivi"]), ("3d6", "1d6"))
        # Pale Tincture: 1d6 al primo tiro fallito e 1d6 a ogni tiro ripetuto ogni 24 ore
        pale = next(x for x in v if x["nome"] == "Pale Tincture")
        self.assertEqual((pale["danni"], pale["danni_successivi"], pale["ogni_ore"]), ("1d6", "1d6", 24))
        self.assertEqual(sorted(x["nome"] for x in v if "danni_successivi" in x), ["Burnt Othur Fumes", "Pale Tincture"])

    def test_estrattore_veleni_5e_legge_il_testo_e_rifiuta_un_api_cambiata(self):
        """Il lotto 2 estrae CD, dadi e durata dal testo; se l'API cambia forma si ferma, non scrive a metà."""
        spec = importlib.util.spec_from_file_location(
            "estrai_veleni_5x", ROOT / "plans" / "esperimenti" / "r320-5x-veleni" / "estrai_veleni_5x.py")
        if spec is None or not Path(spec.origin).exists():
            self.skipTest("esperimento archiviato")
        v = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(v)
        r = v.veleno({"name": "Prova", "type": "injury", "cost": 150, "description":
                      "A creature makes a DC 13 Constitution saving throw, taking 6 (1d12) Poison damage on a failed save or half as much damage "
                      "on a successful one, and has the Poisoned condition for 2 hours."})
        self.assertEqual(r, {"nome": "Prova", "via": "injury", "prezzo_mo": 150, "cd": 13, "ts": "constitution",
                             "danni": "1d12", "tipo_danni": "poison", "meta_danni_se_riesce": True,
                             "durata": "2", "unita_durata": "hour"})
        with self.assertRaises(SystemExit):
            v.veleno({"name": "Senza prezzo", "type": "injury", "description": "x"})
        with self.assertRaises(SystemExit):
            v.veleno({"name": "Prezzo storto", "type": "injury", "cost": "150", "description": "x"})

    def test_estrattore_pf2e_rifiuta_un_indice_che_perde_un_gruppo_atteso(self):
        """Rilievo di Codex (P2) sulla #1010: senza Core Rulebook o senza la fonte d'avventura `--scrivi` non scrive liste monche."""
        if not ESTRATTORE.exists():
            self.skipTest("esperimento archiviato")
        EST = carica_estrattore()
        base = [{"name": "Blinded", "source": ["Player Core"]}, {"name": "Blinded", "source": ["Core Rulebook"]},
                {"name": "Off-Guard", "source": ["Player Core"]}, {"name": "Flat-Footed", "source": ["Core Rulebook"]},
                {"name": "Routed", "source": ["Kingmaker Adventure Path"]}]
        ok = EST.nomi_pf2e(base)
        self.assertEqual(ok["condizioni"], ["Blinded", "Off-Guard"])
        self.assertEqual(ok["legacy"], ["Flat-Footed"])
        self.assertEqual(ok["avventura_per_fonte"], {"Kingmaker Adventure Path": 1})
        for tolta in ("Core Rulebook", "Kingmaker Adventure Path", "Player Core"):
            voci = [v for v in base if tolta not in v["source"]]
            with self.assertRaises(SystemExit, msg=tolta) as e:
                EST.nomi_pf2e(voci)
            self.assertIn(tolta, str(e.exception))
        with self.assertRaises(SystemExit):  # una fonte mai vista non finisce fra le condizioni d'avventura
            EST.nomi_pf2e(base + [{"name": "X", "source": ["GM Core"]}])

    def test_pf2e_pericoli_e_afflizioni(self):
        """R-320 lotto 3: pericoli, malattie e maledizioni di PF2e in regola e legacy; d'avventura solo il conto per fonte."""
        t = tomllib.loads((ROOT / "sistemi" / "pf2e" / "dati" / "trappole.toml").read_text(encoding="utf-8"))
        a = tomllib.loads((ROOT / "sistemi" / "pf2e" / "dati" / "veleni_malattie.toml").read_text(encoding="utf-8"))
        conto = lambda v: len(v) if isinstance(v, list) else sum(v.values())  # noqa: E731
        self.assertEqual({k: conto(v) for k, v in t.items()},
                         {"pericoli": 111, "pericoli_legacy": 53, "pericoli_avventura_per_fonte": 627})
        self.assertEqual(sum(conto(v) for v in a.values()), 145)
        for base, tot in (("malattie", 45), ("maledizioni", 100)):
            self.assertEqual(conto(a[base]) + conto(a[base + "_legacy"]) + conto(a[base + "_avventura_per_fonte"]), tot)
        for d in (t, a):
            for lista, voci in d.items():
                if lista.endswith("_avventura_per_fonte"):  # Product Identity: nessun nome, solo conti
                    self.assertIsInstance(voci, dict, lista)
                    self.assertTrue(all(isinstance(n, int) for n in voci.values()), lista)
                    continue
                for x in voci:
                    self.assertFalse({"descrizione", "description", "testo", "text"} & set(x), x["nome"])
                    self.assertIn("fonte", x)
        for lista, fonte in (("pericoli", t), ("malattie", a), ("maledizioni", a)):
            nomi = [x["nome"] for x in fonte[lista]]
            self.assertEqual(len(nomi), len(set(nomi)), lista)

    def test_estrattore_pericoli_pf2e_rifiuta_un_indice_che_perde_una_fonte_attesa(self):
        """R-320 lotto 3: come per le condizioni, un indice senza GM Core o senza Core Rulebook non scrive liste monche."""
        if not PERICOLI.exists():
            self.skipTest("esperimento archiviato")
        spec = importlib.util.spec_from_file_location("estrai_pericoli_pf2e", PERICOLI)
        EST = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(EST)
        voce = lambda i, n, f, c, d: {"id": i, "name": n, "primary_source": f, "primary_source_category": c, "release_date": d}  # noqa: E731
        base = [voce("a", "Pit", "Core Rulebook", "Rulebooks", "2019"), voce("b", "Pit", "GM Core", "Rulebooks", "2023"),
                voce("c", "Bog", "Alfa", "Adventure Paths", "2020")]
        ok = EST.classifica(base, EST.ATTESE["hazard"])
        self.assertEqual([r["fonte"] for r in ok["regola"]], ["GM Core"])
        self.assertEqual([r["fonte"] for r in ok["legacy"]], ["Core Rulebook"])
        self.assertEqual(ok["avventura"], {"Alfa": 1})
        for tolta in EST.ATTESE["hazard"]:
            with self.assertRaises(SystemExit, msg=tolta) as e:
                EST.classifica([v for v in base if v["primary_source"] != tolta], EST.ATTESE["hazard"])
            self.assertIn(tolta, str(e.exception))
        with self.assertRaises(SystemExit):  # una categoria di fonte mai vista non passa in silenzio
            EST.classifica(base + [voce("d", "X", "Zeta", "Magazines", "2024")], EST.ATTESE["hazard"])
        # le fonti attese valgono per ogni categoria, passando da lavori(): una cache senza GM Core non scrive
        import json, os, sys, tempfile
        def hit(i, n, f, c):
            return {"_source": voce(i, n, f, c, "2023")}
        completo = {"hazard": [hit("h1", "Pit", "Core Rulebook", "Rulebooks"), hit("h2", "Pit", "GM Core", "Rulebooks")],
                    "disease": [hit("d1", "Rot", "Gamemastery Guide", "Rulebooks"), hit("d2", "Rot", "GM Core", "Rulebooks")],
                    "curse": [hit("c1", "Hex", "Gamemastery Guide", "Rulebooks"), hit("c2", "Hex", "GM Core", "Rulebooks")]}
        def scrivi_cache(d):
            for cat, hits in completo.items():
                (Path(d) / f"{cat}.json").write_text(json.dumps({"hits": {"total": {"value": len(hits)}, "hits": hits}}), encoding="utf-8")
        vecchio = os.environ.get("RS_PF2E_CACHE")
        try:
            with tempfile.TemporaryDirectory() as d:
                os.environ["RS_PF2E_CACHE"] = d
                scrivi_cache(d)
                self.assertEqual(set(EST.lavori()), {"trappole.toml", "veleni_malattie.toml"})
                for cat in ("disease", "curse"):  # senza GM Core in quella categoria l'indice è monco
                    privo = [h for h in completo[cat] if h["_source"]["primary_source"] != "GM Core"]
                    (Path(d) / f"{cat}.json").write_text(json.dumps({"hits": {"total": {"value": 1}, "hits": privo}}), encoding="utf-8")
                    with self.assertRaises(SystemExit, msg=cat) as e:
                        EST.lavori()
                    self.assertIn("GM Core", str(e.exception))
                    scrivi_cache(d)
                (Path(d) / "curse.json").unlink()  # cache dichiarata e incompleta: errore, mai la rete
                with self.assertRaises(SystemExit) as e:
                    EST.lavori()
                self.assertIn("curse.json", str(e.exception))
                (Path(d) / "curse.json").write_text("{}", encoding="utf-8")  # forma della risposta cambiata
                with self.assertRaises(SystemExit) as e:
                    EST.lavori()
                self.assertIn("forma", str(e.exception))
                scrivi_cache(d)
                (Path(d) / "curse.json").write_text(json.dumps({"hits": {"total": {"value": 5}, "hits": []}}), encoding="utf-8")
                with self.assertRaises(SystemExit) as e:  # size troncato
                    EST.lavori()
                self.assertIn("size", str(e.exception))
        finally:
            if vecchio is None:
                os.environ.pop("RS_PF2E_CACHE", None)
            else:
                os.environ["RS_PF2E_CACHE"] = vecchio
        # --scrivi e --check insieme non riscrivono i dati: uscita 2
        vecchi = sys.argv
        try:
            sys.argv = ["estrai_pericoli_pf2e.py", "--scrivi", "--check"]
            self.assertEqual(EST.main(), 2)
        finally:
            sys.argv = vecchi
        # le chiavi dei conti per fonte non hanno a capo
        self.assertEqual(EST.classifica([voce("z", "Y", "Pathfinder #1: Z\r\n", "Adventure Paths", "2020")])["avventura"],
                         {"Pathfinder #1: Z": 1})

    def test_abilita_5e_e_pf2e(self):
        """R-320 lotto 4: `regole.abilita_usi` per 5e (18) e PF2e (17 di Player Core, 17 legacy, 16 d'avventura solo come conto)."""
        d5 = tomllib.loads((ROOT / "sistemi" / "dnd5e" / "dati" / "abilita_usi.toml").read_text(encoding="utf-8"))
        d2 = tomllib.loads((ROOT / "sistemi" / "pf2e" / "dati" / "abilita_usi.toml").read_text(encoding="utf-8"))
        self.assertEqual(set(d5), {"abilita"})
        self.assertEqual(len(d5["abilita"]), 18)
        self.assertEqual({x["caratteristica"] for x in d5["abilita"]}, {"Str", "Dex", "Int", "Wis", "Cha"})  # nessuna abilità di 5e usa Costituzione
        self.assertEqual(next(x for x in d5["abilita"] if x["nome"] == "Sleight of Hand")["caratteristica"], "Dex")
        self.assertEqual(set(d2), {"abilita", "abilita_legacy", "abilita_avventura_per_fonte"})
        self.assertEqual((len(d2["abilita"]), len(d2["abilita_legacy"])), (17, 17))
        self.assertEqual(d2["abilita_avventura_per_fonte"], {"Kingmaker Adventure Path": 16})
        self.assertEqual({x["fonte"] for x in d2["abilita"]}, {"Player Core"})
        self.assertEqual(next(x for x in d2["abilita"] if x["nome"] == "Athletics")["caratteristica"], "Str")
        for d in (d5, d2):  # nessuna descrizione, nessun nome d'avventura (Product Identity)
            for x in d["abilita"]:
                self.assertFalse({"descrizione", "description", "testo", "text"} & set(x), x["nome"])
        self.assertNotIn("Warfare", {x["nome"] for x in d2["abilita"] + d2["abilita_legacy"]})

    def test_estrattore_abilita_rifiuta_un_indice_monco_o_un_api_cambiata(self):
        """R-320 lotto 4: fonti attese, caratteristica illeggibile, fonte nuova, API con un numero diverso di voci, `--scrivi --check`."""
        if not ABILITA.exists():
            self.skipTest("esperimento archiviato")
        import json, os, sys, tempfile
        spec = importlib.util.spec_from_file_location("estrai_abilita_5x_pf2e", ABILITA)
        EST = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(EST)
        v = lambda n, f, a=("Dexterity",): {"name": n, "primary_source": f, "attribute": list(a)}  # noqa: E731
        base = [v("Acrobatics", "Player Core"), v("Acrobatics", "Core Rulebook"), v("Warfare", "Kingmaker Adventure Path", ())]
        ok = EST.abilita_pf2e(base)
        self.assertEqual([x["nome"] for x in ok["abilita"]], ["Acrobatics"])
        self.assertEqual([x["fonte"] for x in ok["legacy"]], ["Core Rulebook"])
        self.assertEqual(ok["avventura"], {"Kingmaker Adventure Path": 1})
        for tolta in ("Player Core", "Core Rulebook", "Kingmaker Adventure Path"):
            with self.assertRaises(SystemExit, msg=tolta) as e:
                EST.abilita_pf2e([x for x in base if x["primary_source"] != tolta])
            self.assertIn(tolta, str(e.exception))
        with self.assertRaises(SystemExit):  # caratteristica non leggibile
            EST.abilita_pf2e(base + [v("Rotta", "Player Core", ())])
        with self.assertRaises(SystemExit):  # fonte nuova
            EST.abilita_pf2e(base + [v("X", "GM Core")])
        self.assertEqual(EST.abilita_pf2e(base + [v("Y", "Player Core\r\n")])["abilita"][-1]["nome"], "Y")  # a capo ripulito
        vecchio = os.environ.get("RS_5X_CACHE")
        try:
            with tempfile.TemporaryDirectory() as d:
                os.environ["RS_5X_CACHE"] = d
                with self.assertRaises(SystemExit) as e:  # cache dichiarata e vuota: errore, mai la rete
                    EST.abilita_5e()
                self.assertIn("skills.json", str(e.exception))
                (Path(d) / "skills.json").write_text(json.dumps({"count": 1, "results": [{"index": "a", "url": "/x"}]}), encoding="utf-8")
                with self.assertRaises(SystemExit) as e:  # un numero di voci diverso da 18 si guarda, non si scrive
                    EST.abilita_5e()
                self.assertIn("18", str(e.exception))
        finally:
            if vecchio is None:
                os.environ.pop("RS_5X_CACHE", None)
            else:
                os.environ["RS_5X_CACHE"] = vecchio
        # la mappa delle caratteristiche e il percorso dalla cache dell'indice (forma, size troncato, file mancante)
        tutte = [v(n, "Player Core", (a,)) for n, a in (("A", "Strength"), ("B", "Dexterity"), ("C", "Constitution"),
                 ("D", "Intelligence"), ("E", "Wisdom"), ("F", "Charisma"))] + [v("Warfare", "Kingmaker Adventure Path", ()), v("A", "Core Rulebook", ("Strength",))]
        self.assertEqual([x["caratteristica"] for x in EST.abilita_pf2e(tutte)["abilita"]], ["Str", "Dex", "Con", "Int", "Wis", "Cha"])
        with self.assertRaises(SystemExit) as e:  # in Core Rulebook ma non in Player Core: non è legacy
            EST.abilita_pf2e(base + [v("Orfana", "Core Rulebook")])
        self.assertIn("Orfana", str(e.exception))
        vecchio = os.environ.get("RS_PF2E_CACHE")
        try:
            with tempfile.TemporaryDirectory() as d:
                os.environ["RS_PF2E_CACHE"] = d
                with self.assertRaises(SystemExit) as e:
                    EST.abilita_pf2e()
                self.assertIn("skill.json", str(e.exception))
                caso = lambda corpo: (Path(d) / "skill.json").write_text(json.dumps(corpo), encoding="utf-8")  # noqa: E731
                caso({"hits": {"total": {"value": 9}, "hits": [{"_source": x} for x in base]}})
                with self.assertRaises(SystemExit) as e:  # size troncato
                    EST.abilita_pf2e()
                self.assertIn("size", str(e.exception))
                caso({"hits": {}})
                with self.assertRaises(SystemExit) as e:  # forma della risposta cambiata
                    EST.abilita_pf2e()
                self.assertIn("forma", str(e.exception))
                caso({"hits": {"total": {"value": 3}, "hits": [{"_source": x} for x in base]}})
                self.assertEqual(EST.abilita_pf2e()["avventura"], {"Kingmaker Adventure Path": 1})
        finally:
            if vecchio is None:
                os.environ.pop("RS_PF2E_CACHE", None)
            else:
                os.environ["RS_PF2E_CACHE"] = vecchio
        vecchi = sys.argv
        try:
            sys.argv = ["estrai_abilita_5x_pf2e.py", "--scrivi", "--check"]
            self.assertEqual(EST.main(), 2)
        finally:
            sys.argv = vecchi

    def test_licenze_e_limiti_dei_dati_5x_e_pf2e(self):
        """R-321: la licenza di Archives of Nethys è in LICENSES.md e le trappole di 5e dicono il loro motivo vero."""
        lic = (ROOT / "LICENSES.md").read_text(encoding="utf-8")
        for parola in ("Archives of Nethys", "Community Use Policy", "Open Game License", "Product Identity", "Section 15"):
            self.assertIn(parola, lic)
        ogl = (ROOT / "OGL.txt").read_text(encoding="utf-8")
        for voce in ("The Archives of Nethys", "Pathfinder Core Rulebook (Second Edition)", "Pathfinder GM Core", "Pathfinder Player Core", "Pathfinder Gamemastery Guide"):
            self.assertIn(voce, ogl)
        s = tomllib.loads((ROOT / "sistemi" / "dnd5e" / "sistema.toml").read_text(encoding="utf-8"))
        motivo = s["capacita"]["regole.trappole"]["non_supportato"]
        self.assertIn("endpoint", motivo)
        self.assertNotIn("sistema minimo", motivo)

    def test_pf2e(self):
        self.prova("pf2e", 42, ("regole.abilita_usi", "regole.condizioni", "regole.trappole", "regole.veleni_malattie"))

    def test_pf2e_nomi_veri(self):
        """Lotto 1: la prima prova prendeva 57 stringhe, 15 in minuscolo o con valore («clumsy 1»): rimandi, non condizioni."""
        d = tomllib.loads((ROOT / "sistemi" / "pf2e" / "dati" / "condizioni.toml").read_text(encoding="utf-8"))
        self.assertEqual(len(d["condizioni"]), 42)
        for n in d["condizioni"]:
            self.assertTrue(n[0].isupper() and not any(c.isdigit() for c in n), n)
        self.assertEqual(d["legacy"], ["Flat-Footed"])
        # Product Identity: i nomi d'avventura non entrano in un repo pubblico, solo il conto per fonte
        self.assertEqual(d["avventura_per_fonte"], {"Kingmaker Adventure Path": 14})
        self.assertNotIn("avventura", d)
        self.assertFalse(set(d["condizioni"]) & set(d["legacy"]))


if __name__ == "__main__":
    unittest.main()
