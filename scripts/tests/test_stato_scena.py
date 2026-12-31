"""R-274: lo schema dello stato di una scena e il suo verificatore."""
from __future__ import annotations

import contextlib
import copy
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
import compile_map_json as cmj  # noqa: E402
import export_uvtt  # noqa: E402
import render_map_svg  # noqa: E402
import stato_scena  # noqa: E402

REPO = SCRIPTS.parent
ESEMPIO = SCRIPTS / "schemas" / "esempi" / "stato_scena.json"
HAMMERFIST = sorted((REPO / "08_La Battaglia Di Hammerfist/Mappe/fortezza-json").glob("*.json"))

# 7×5: un muro verticale in colonna 3 con un varco in basso (riga 4) e una stanza
# chiusa nell'angolo in alto a destra.
SPEC = {
    "title": "Prova", "map_size": [7, 5], "base_terrain": "🟩",
    "structures": [
        {"type": "🏰", "line": [[3, 0], [3, 3]]},
        {"type": "🏰", "line": [[5, 0], [5, 1], [6, 1]]},
    ],
}


def token(ident, cella, **altro):
    return {"id": ident, "nome": ident, "fazione": "PG", "cella": cella, **altro}


def stato(*tokens, **altro):
    return {"mappa": "m.json", "fase": "prova", "ingressi": [[0, 0]], "token": list(tokens), **altro}


def verifica(s, spec=SPEC):
    return stato_scena.verifica(s, stato_scena.Mappa(spec))


def esegui(*argomenti):
    """Codice d'uscita e stdout di `stato_scena.main`."""
    uscita = io.StringIO()
    with contextlib.redirect_stdout(uscita), contextlib.redirect_stderr(io.StringIO()):
        codice = stato_scena.main([str(a) for a in argomenti])
    return codice, uscita.getvalue()


class TestStatoScena(unittest.TestCase):

    def cartella(self):
        temporanea = tempfile.TemporaryDirectory()
        self.addCleanup(temporanea.cleanup)
        return Path(temporanea.name)

    def test_esempio_del_repo_passa_con_check(self):
        codice, out = esegui(*["--check"])
        assert codice == 0
        assert "✓" in out

    def test_stato_sano_senza_rilievi(self):
        assert verifica(stato(token("a", [1, 1]), token("b", [4, 4]))) == ([], [])

    def test_rifiuti_di_una_cella(self):
        for cella, parola in [
    ([7, 0], "fuori dalla mappa"),
    ([0, 5], "fuori dalla mappa"),
    ([3, 1], "dentro un ostacolo"),
]:
            with self.subTest(cella=cella, parola=parola):
                errori, _ = verifica(stato(token("a", cella)))
                assert len(errori) == 1 and parola in errori[0]

    def test_rifiuti_sovrapposizione_e_id_ripetuto(self):
        errori, _ = verifica(stato(token("a", [1, 1]), token("b", [1, 1])))
        assert len(errori) == 1 and "sovrapposto a «a»" in errori[0]
        errori, _ = verifica(stato(token("a", [1, 1]), token("a", [2, 2])))
        assert len(errori) == 1 and "id ripetuto" in errori[0]

    def test_rifiuti_ostili_dallo_schema(self):
        for rotto in [
    {"cella": [-1, 0]}, {"cella": [1.5, 0]}, {"cella": [1.0, 0]}, {"cella": [1]}, {"pf": 3},
    {"quota_m": 10**400},
    {"iniziativa": {"risultato": 10}},
]:
            with self.subTest(rotto=rotto):
                s = stato(token("a", [1, 1]))
                s["token"][0].update(rotto)
                assert stato_scena.errori_schema(s)

    def test_rifiuti_campo_mancante(self):
        for campo in ["mappa", "fase", "ingressi", "token"]:
            with self.subTest(campo=campo):
                s = stato(token("a", [1, 1]))
                del s[campo]
                assert stato_scena.errori_schema(s)

    def test_rifiuti_mappa_fuori_dalla_radice(self):
        """Il contratto fuori radice è valido: lo ferma solo il confinamento."""
        tmp_path = self.cartella()
        radice = tmp_path / "radice"
        radice.mkdir()
        fuori = tmp_path / "fuori.json"
        fuori.write_text(json.dumps(SPEC), encoding="utf-8")
        for riferimento in ("../fuori.json", str(fuori)):
            with self.assertRaisesRegex(stato_scena.Illeggibile, "esce dalla radice"):
                stato_scena.carica_mappa(riferimento, radice)
        (radice / "dentro.json").write_text(json.dumps(SPEC), encoding="utf-8")
        assert stato_scena.carica_mappa("dentro.json", radice).colonne == 7

    def test_rifiuti_mappa_assente_o_illeggibile(self):
        tmp_path = self.cartella()
        for riferimento in ["non-esiste.json", "a\x00b"]:
            with self.subTest(riferimento=riferimento):
                with self.assertRaises(stato_scena.Illeggibile):
                    stato_scena.carica_mappa(riferimento, tmp_path)

    def test_rifiuti_contratto_ostile(self):
        for rotto in [
    {"structures": [1]}, {"regions": "x"}, {"lights": [1]}, {"hazards": [None]},
    {"units": [1]}, {"deroghe": 1}, {"units_in": "meters", "structures": [1]},
]:
            with self.subTest(rotto=rotto):
                with self.assertRaises(stato_scena.Illeggibile):
                    stato_scena.Mappa({**SPEC, **rotto})

    def test_rifiuti_json_ostile(self):
        tmp_path = self.cartella()
        for testo in ["[" * 100000, '{"round": NaN}', '{"round": Infinity}']:
            with self.subTest(testo=testo):
                file = tmp_path / "s.json"
                file.write_text(testo, encoding="utf-8")
                codice, out = esegui(*[str(file)])
                assert codice == 2

    def test_rifiuti_un_file_rotto_non_ferma_gli_altri(self):
        tmp_path = self.cartella()
        rotto = tmp_path / "rotto.json"
        rotto.write_text("{", encoding="utf-8")
        codice, out = esegui(*[str(rotto), str(ESEMPIO)])
        assert codice == 2
        assert f"✓ {ESEMPIO}" in out

    def test_rifiuti_check_senza_esempi(self):
        tmp_path = self.cartella()
        with mock.patch.object(stato_scena, "ESEMPI", tmp_path):
            codice, out = esegui(*["--check"])
            assert codice == 1

    def test_rifiuti_stato_illeggibile_esce_2(self):
        tmp_path = self.cartella()
        rotto = tmp_path / "rotto.json"
        rotto.write_text("{", encoding="utf-8")
        codice, out = esegui(*[str(rotto)])
        assert codice == 2

    def test_raggiungibilita_stanza_chiusa(self):
        errori, _ = verifica(stato(token("chiuso", [6, 0])))
        assert errori == ["token «chiuso»: nessun ingresso raggiunge la cella [6, 0]"]

    def test_raggiungibilita_dal_varco_e_da_un_secondo_ingresso(self):
        assert verifica(stato(token("a", [6, 4])))[0] == []
        assert verifica(stato(token("chiuso", [6, 0]), ingressi=[[0, 0], [6, 0]]))[0] == []

    def test_raggiungibilita_ingresso_rifiutato(self):
        for ingresso, parola in [([9, 9], "fuori dalla mappa"), ([3, 0], "ostacolo")]:
            with self.subTest(ingresso=ingresso, parola=parola):
                errori, _ = verifica(stato(token("a", [1, 1]), ingressi=[[0, 0], ingresso]))
                assert len(errori) == 1 and errori[0].startswith("ingresso") and parola in errori[0]

    def test_raggiungibilita_vale_ogni_ingresso_non_solo_l_ultimo(self):
        s = stato(token("a", [1, 1]), token("chiuso", [6, 0]), ingressi=[[6, 0], [0, 0]])
        s["token"][1]["cella"] = [6, 0]
        assert verifica(s)[0] == []
        s["ingressi"].reverse()
        assert verifica(s)[0] == []

    def test_raggiungibilita_dalla_grata_si_vede(self):
        spec = {**SPEC, "structures": [{"type": "🥅", "line": [[2, 0], [2, 4]]}]}
        assert stato_scena.Mappa(spec).vista([0, 2], [4, 2])

    def test_raggiungibilita_ingresso_nel_muro(self):
        errori, _ = verifica(stato(token("a", [1, 1]), ingressi=[[3, 0]]))
        assert errori == ["ingresso [3, 0]: dentro un ostacolo (🏰)"]

    def test_raggiungibilita_porta_aperta_per_il_passo_chiusa_per_la_vista(self):
        spec = copy.deepcopy(SPEC)
        spec["structures"] = [{"type": "🏰", "line": [[3, 0], [3, 4]]}, {"type": "🚪", "at": [3, 2]}]
        mappa = stato_scena.Mappa(spec)
        assert stato_scena.verifica(stato(token("a", [6, 2])), mappa)[0] == []
        assert not mappa.vista([1, 2], [5, 2])

    def test_raggiungibilita_vista_bloccata_e_libera(self):
        mappa = stato_scena.Mappa(SPEC)
        assert not mappa.vista([1, 1], [4, 1])
        assert mappa.vista([1, 4], [6, 4])
        assert mappa.vista([0, 0], [2, 3])

    def test_raggiungibilita_vista_nello_spigolo(self):
        """Sullo spigolo la vista passa fra un muro e un vuoto, non fra due muri."""
        base = {"title": "Spigolo", "map_size": [3, 3], "base_terrain": "🟩"}
        uno = stato_scena.Mappa({**base, "structures": [{"type": "🏰", "at": [1, 0]}]})
        due = stato_scena.Mappa({**base, "structures": [{"type": "🏰", "at": [1, 0]},
                                                        {"type": "🏰", "at": [0, 1]}]})
        assert uno.vista([0, 0], [1, 1])
        assert not due.vista([0, 0], [1, 1])

    def test_raggiungibilita_vista_e_simmetrica(self):
        mappa = stato_scena.Mappa(SPEC)
        celle = [(x, y) for x in range(7) for y in range(5)]
        assert all(mappa.vista(a, b) == mappa.vista(b, a) for a in celle for b in celle if a != b)

    def test_raggiungibilita_vista_da_riga_di_comando(self):
        codice, out = esegui(*[str(ESEMPIO), "--vista", "thorik", "tordek"])
        assert codice == 0
        assert "vista thorik → tordek: libera" in out
        codice, out = esegui(*[str(ESEMPIO), "--vista", "thorik", "nessuno"])
        assert codice == 2

    def test_quadratura(self):
        for dimensioni, errore in [
    ((700, 500), False), ((714, 500), False), ((716, 500), True), ((700, 800), True),
]:
            with self.subTest(dimensioni=dimensioni, errore=errore):
                assert bool(stato_scena.errore_cella(*dimensioni, stato_scena.Mappa(SPEC))) is errore

    def test_quadratura_da_immagine(self):
        tmp_path = self.cartella()
        from PIL import Image

        s = json.loads(ESEMPIO.read_text(encoding="utf-8"))
        file = tmp_path / "s.json"
        file.write_text(json.dumps(s), encoding="utf-8")
        buona, storta = tmp_path / "q.png", tmp_path / "r.png"
        Image.new("L", (330, 330)).save(buona)
        Image.new("L", (330, 400)).save(storta)
        codice, out = esegui(*[str(file), "--immagine", str(buona)])
        assert codice == 0
        codice, out = esegui(*[str(file), "--immagine", str(storta)])
        assert codice == 1
        assert "non quadrata" in out
        codice, out = esegui(*[str(file), "--immagine", str(file)])
        assert codice == 2
        altro = tmp_path / "g.gif"
        Image.new("L", (330, 330)).save(altro)
        codice, out = esegui(*[str(file), "--immagine", str(altro)])
        assert codice == 2

    def test_quadratura_immagine_enorme(self):
        tmp_path = self.cartella()
        from PIL import Image

        file = tmp_path / "g.png"
        Image.new("1", (100, 100)).save(file)
        with mock.patch.object(Image, "MAX_IMAGE_PIXELS", 100):
            codice, out = esegui(*[str(ESEMPIO), "--immagine", str(file)])
            assert codice == 2

    def test_quota_lettura(self):
        for testo, atteso in [
    ("12 m ; s.l.m.", 12.0), ("12,5 metri", 12.5), ("−3 m", -3.0), ("+4 m ; sul canale", 4.0),
    ("40 piedi", None), ("40 ft", None), ("in alto", None), (None, None),
]:
            with self.subTest(testo=testo, atteso=atteso):
                assert stato_scena.quota_in_metri(testo) == atteso

    def test_quota_fuori_tolleranza_e_errore(self):
        spec = {**SPEC, "quota": "12 m ; s.l.m."}
        assert verifica(stato(token("a", [1, 1], quota_m=12.5)), spec) == ([], [])
        assert verifica(stato(token("a", [1, 1], quota_m=11.5)), spec) == ([], [])
        assert verifica(stato(token("a", [1, 1], quota_m=11.4)), spec)[0]
        errori, _ = verifica(stato(token("a", [1, 1], quota_m=12.6)), spec)
        assert len(errori) == 1 and "quota 12.6 m" in errori[0]

    def test_quota_illeggibile_e_avviso(self):
        for quota in [None, "40 piedi ; s.l.m."]:
            with self.subTest(quota=quota):
                spec = {**SPEC, **({"quota": quota} if quota else {})}
                errori, avvisi = verifica(stato(token("a", [1, 1], quota_m=3)), spec)
                assert errori == [] and len(avvisi) == 1 and "non confrontata per a" in avvisi[0]

    def test_uvtt_coordinate_coincidono_con_export(self):
        """La cella di un token e quella di una luce del contratto danno lo stesso punto UVTT."""
        spec = {**SPEC, "lights": [{"at": [2, 3]}]}
        griglia = cmj.paint(spec, 7, 5)
        master = cmj.emit_master(spec, griglia)
        mappa_md = render_map_svg.extract_maps(master)[0]
        uvtt = export_uvtt.build_uvtt(mappa_md, 100, explicit_lights=spec["lights"])
        assert uvtt["lights"][0]["position"] == stato_scena.centro_uvtt([2, 3])
        assert uvtt["resolution"]["map_size"] == {"x": 7, "y": 5}

    def test_uvtt_coordinate_e_muri_del_master_compilato(self):
        """La griglia del verificatore ha i muri che l'export UVTT vede nel master."""
        for contratto in HAMMERFIST:
            with self.subTest(contratto=contratto):
                spec = cmj.normalize_units(json.loads(contratto.read_text(encoding="utf-8")))
                colonne, righe = cmj.validate(spec)
                master = cmj.emit_master({**spec, "units": []}, cmj.paint({**spec, "units": []}, colonne, righe))
                matrice = export_uvtt._grid_matrix(render_map_svg.extract_maps(master)[0])
                attesi = {(x, y) for y, riga in enumerate(matrice) for x, c in enumerate(riga)
                          if c.replace("️", "") in {s.replace("️", "") for s in
                                                         (export_uvtt.WALL_SYMS | export_uvtt.DOOR_SYMS) - {"🥅"}}}
                assert stato_scena.Mappa(json.loads(contratto.read_text(encoding="utf-8"))).opache == attesi

    def test_contratti_hammerfist_si_caricano(self):
        assert len(HAMMERFIST) == 15  # HF-1A1 in archivio; HF-M4A-C sono i danni della mappa 4, più il bivacco di notte
        for contratto in HAMMERFIST:
            mappa = stato_scena.carica_mappa(str(contratto.relative_to(REPO)))
            assert mappa.colonne > 0 and mappa.componenti()
