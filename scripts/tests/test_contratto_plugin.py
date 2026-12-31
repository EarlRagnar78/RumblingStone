"""R-316: il test di contratto di ogni plugin, una suite sola.

La suite non conosce i plugin per nome. Prende tutti quelli elencati in `integrazioni.toml`
(più una copia accesa del plugin di esempio, perché nel repo l'elenco può avere solo plugin
spenti) e a ognuno chiede le stesse cose: il manifest rispetta il contratto, i comandi dichiarati
entrano nel registro con il «scrive» giusto, il verificatore risponde nella forma prevista, il
plugin non scrive fuori da dove deve. Un plugin spento non lascia comandi nel registro e non
carica codice. Aggiungere un plugin all'elenco lo fa entrare qui senza toccare questo file.

Il confine, dichiarato: la scrittura si guarda con l'hash del contenuto nella cartella del plugin
(escluso __pycache__) e, per le radici di prova, nei file di primo livello della radice; non
nelle sottocartelle, in /tmp, in $HOME o nel cwd. Si provano gli hook dm_registra, dm_verifica e
dm_su_sessione_chiusa; i comandi dei plugin non hanno ancora un esecutore (R-237).
"""
from __future__ import annotations

import hashlib
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import dm  # noqa: E402
from dmcore import doctor_plugin as dp  # noqa: E402
from dmcore import integrazioni as ig  # noqa: E402
from dmcore import plugin_manifest as pm  # noqa: E402
from dmcore import registro as reg  # noqa: E402

CHIAVI_CONTROLLO = {"controllo", "stato", "motivo", "luogo"}


_TEMP: list[Path] = []


def tearDownModule():
    for t in _TEMP:
        shutil.rmtree(t, ignore_errors=True)
    for m in [m for m in sys.modules if m.startswith("dm_plugin_")]:
        sys.modules.pop(m, None)


def _radice_con_esempio(attivo: bool) -> Path:
    t = Path(tempfile.mkdtemp())
    _TEMP.append(t)
    shutil.copytree(ROOT / "plugin-esempio", t / "plugin-esempio", ignore=shutil.ignore_patterns("__pycache__"))
    (t / ig.FILE).write_text(
        f'[plugin.esempio]\nattivo = {"true" if attivo else "false"}\ncartella = "plugin-esempio"\n',
        encoding="utf-8")
    return t


def plugin_da_provare() -> list[tuple[str, Path, str, dict]]:
    """(etichetta, radice, nome, voce) di ogni plugin elencato nel repo, più l'esempio acceso."""
    trovati = [(f"repo:{n}", ROOT, n, v) for n, v in sorted(ig.leggi(ROOT).items())]
    r = _radice_con_esempio(True)
    trovati += [(f"copia:{n}", r, n, v) for n, v in sorted(ig.leggi(r).items())]
    return trovati


def _istantanea(cartella: Path, radice: Path) -> dict[str, str]:
    """Hash dei file della cartella del plugin; per una radice di prova anche quelli di primo livello."""
    basi = [(cartella, True)]
    if radice != ROOT:
        basi.append((radice, False))
    visti: dict[str, str] = {}
    for base, ricorsivo in basi:
        for p in (base.rglob("*") if ricorsivo else base.glob("*")):
            if p.is_file() and "__pycache__" not in p.parts:
                visti[str(p)] = hashlib.sha256(p.read_bytes()).hexdigest()
    return visti


def difetti_di_contratto(radice: Path, nome: str, voce: dict) -> list[str]:
    """Tutto ciò che il contratto chiede a un plugin acceso. Vuoto: il plugin lo rispetta."""
    out: list[str] = []
    cart = ig.cartella_del_plugin(radice, voce["cartella"])
    prima = _istantanea(cart, radice)
    for d in pm.controlla(cart):
        out.append(f"{nome}: plugin.toml riga {d['riga']}: {d['messaggio']}")
    if out:
        return out
    dati = ig._manifest(cart) or {}
    if dati.get("nome") != nome:
        out.append(f"{nome}: il plugin.toml dichiara «{dati.get('nome')}»")
    # i comandi dichiarati entrano nel registro, con il «scrive» del manifest
    attesi = {f"{nome}/{c}": bool(v.get("scrive")) for c, v in dati.get("comandi", {}).items()}
    r = reg.costruisci(dm.costruisci_parser(), voci_plugin=ig.voci_di_plugin(radice))
    presenti = {v["chiave"]: v["scrive"] for v in r.voci() if v["plugin"] == nome and "/" in v["chiave"]}
    # i tool del manifest dichiarati in «strumenti» sono suoi nel registro, con il «scrive» del manifest (R-317)
    for t in dati.get("strumenti", []):
        v = r.get(t)
        if v is None or v["plugin"] != nome:
            out.append(f"{nome}: il tool «{t}» di «strumenti» non è nel registro come suo")
    if presenti != attesi:
        out.append(f"{nome}: comandi nel registro {sorted(presenti)} ≠ dichiarati {sorted(attesi)} "
                   f"o «scrive» diverso dal manifest")
    # il verificatore risponde nella forma prevista e non segnala errori
    controlli = dp.verifica_plugin(radice, nome, voce)
    if not controlli:
        out.append(f"{nome}: il verificatore non dice niente")
    visti = {c.get("controllo") for c in controlli}
    for t in dati.get("strumenti", []):
        if f"{nome}.{t}" not in visti:
            out.append(f"{nome}: il verificatore non controlla il tool «{t}» di «strumenti»")
    for c in controlli:
        if set(c) != CHIAVI_CONTROLLO:
            out.append(f"{nome}: controllo con chiavi {sorted(c)}")
        elif c["stato"] not in dp.STATI:
            out.append(f"{nome}: stato «{c['stato']}» non previsto")
        elif c["stato"] == "errore":
            out.append(f"{nome}: {c['controllo']}: {c['motivo']}")
    # nessuna scrittura non dichiarata dagli hook (import compreso: lo snapshot è preso all'inizio)
    try:
        mod = ig.carica_modulo(radice, nome, voce)
        for hook, args in (("dm_registra", (reg.Registro(),)), ("dm_verifica", ()), ("dm_su_sessione_chiusa", ({},))):
            f = getattr(mod, hook, None)
            if callable(f):
                f(*args)
    except Exception as e:  # un hook che crolla è un difetto del plugin
        out.append(f"{nome}: l'hook lancia {type(e).__name__}: {e}")
    if _istantanea(cart, radice) != prima:
        out.append(f"{nome}: gli hook hanno scritto file nella cartella del plugin o nella radice")
    return out


class TestContrattoPlugin(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plugin = plugin_da_provare()

    def test_suite_gira_su_tutti_i_plugin_accesi(self):
        accesi = [p for p in self.plugin if ig.acceso(p[3])]
        self.assertTrue(accesi, "la suite deve avere almeno un plugin acceso da provare")
        for etichetta, radice, nome, voce in accesi:
            with self.subTest(plugin=etichetta):
                self.assertEqual(difetti_di_contratto(radice, nome, voce), [])

    def test_suite_include_ogni_plugin_di_integrazioni_toml(self):
        import tomllib
        elencati = set(tomllib.loads((ROOT / ig.FILE).read_text(encoding="utf-8")).get("plugin", {}))
        provati = {e.split(":", 1)[1] for e, *_ in self.plugin if e.startswith("repo:")}
        self.assertEqual(provati, elencati)

    def test_spento_non_lascia_comandi_nel_registro(self):
        spenti = [p for p in self.plugin if not ig.acceso(p[3])]
        spenti.append(("copia-spenta:esempio", _radice_con_esempio(False), "esempio",
                       {"attivo": False, "cartella": "plugin-esempio"}))
        for etichetta, radice, nome, voce in spenti:
            with self.subTest(plugin=etichetta):
                sys.modules.pop(f"dm_plugin_{nome}", None)
                r = reg.costruisci(dm.costruisci_parser(), voci_plugin=ig.voci_di_plugin(radice))
                self.assertEqual([v for v in r.voci() if v["plugin"] == nome], [])
                self.assertEqual([v for v in ig.voci_di_plugin(radice) if v["plugin"] == nome], [])
                self.assertNotIn(nome, dict(ig.gestore(radice).list_name_plugin()))
                with self.assertRaises(ig.ErroreCaricamento):
                    ig.carica_modulo(radice, nome, voce)
                self.assertEqual([c["stato"] for c in dp.verifica_plugin(radice, nome, voce)], ["saltato"])
                self.assertNotIn(f"dm_plugin_{nome}", sys.modules)

    def test_spento_non_esegue_il_codice_del_plugin(self):
        r = _radice_con_esempio(False)
        marcatore = r / "eseguito.txt"
        (r / "plugin-esempio" / "plugin.py").write_text(
            f"from pathlib import Path\nPath({str(marcatore)!r}).write_text('x')\nraise RuntimeError('non deve partire')\n",
            encoding="utf-8")
        sys.modules.pop("dm_plugin_esempio", None)
        voce = ig.leggi(r)["esempio"]
        ig.voci_di_plugin(r)
        ig.gestore(r)
        dp.verifica_plugin(r, "esempio", voce)
        dp.raccogli(r)
        self.assertFalse(marcatore.exists())
        self.assertNotIn("dm_plugin_esempio", sys.modules)

    def test_spento_con_un_valore_che_non_e_vero_resta_spento(self):
        r = _radice_con_esempio(False)
        (r / ig.FILE).write_text('[plugin.esempio]\nattivo = "true"\ncartella = "plugin-esempio"\n', encoding="utf-8")
        self.assertTrue(ig.controlla(r), "una stringa al posto di true è un difetto dell'elenco")
        self.assertEqual(ig.voci_di_plugin(r), [])


class TestLaSuiteSiAccorge(unittest.TestCase):
    """Una suite che non sa fallire non prova niente: tre plugin rotti, tre difetti."""

    def _con(self, sostituzioni: dict[str, str], modulo: str | None = None) -> tuple[Path, dict]:
        r = _radice_con_esempio(True)
        f = r / "plugin-esempio" / "plugin.toml"
        testo = f.read_text(encoding="utf-8")
        for a, b in sostituzioni.items():
            self.assertIn(a, testo)
            testo = testo.replace(a, b)
        f.write_text(testo, encoding="utf-8")
        if modulo is not None:
            (r / "plugin-esempio" / "plugin.py").write_text(modulo, encoding="utf-8")
        return r, ig.leggi(r)["esempio"]

    def test_manifest_fuori_contratto_e_un_difetto(self):
        r, voce = self._con({'canale = "unstable"': 'canale = "sconosciuto"'})
        d = difetti_di_contratto(r, "esempio", voce)
        self.assertTrue(any("plugin.toml riga" in x and "sconosciuto" in x for x in d), d)

    def test_hook_che_scrive_nella_radice_e_un_difetto(self):
        r, voce = self._con({})
        (r / "plugin-esempio" / "plugin.py").write_text(
            "from pathlib import Path\n"
            "def dm_verifica():\n"
            f"    (Path({str(r)!r}) / 'scritto.txt').write_text('x')\n"
            "    return []\n", encoding="utf-8")
        d = difetti_di_contratto(r, "esempio", voce)
        self.assertTrue(any("hanno scritto file" in x for x in d), d)

    def test_verificatore_con_stato_inventato_e_un_difetto(self):
        r, voce = self._con({}, modulo=(
            "def dm_verifica():\n"
            "    return [{'controllo': 'x', 'stato': 'forse', 'motivo': '', 'luogo': ''}]\n"))
        d = difetti_di_contratto(r, "esempio", voce)
        self.assertTrue(any("forse" in x for x in d), d)

    def test_un_plugin_nuovo_entra_nella_suite_senza_toccarla(self):
        r = _radice_con_esempio(True)
        shutil.copytree(r / "plugin-esempio", r / "plugins" / "altro")
        p = r / "plugins" / "altro" / "plugin.toml"
        p.write_text(p.read_text(encoding="utf-8").replace('nome = "esempio"', 'nome = "altro"'), encoding="utf-8")
        with (r / ig.FILE).open("a", encoding="utf-8") as f:
            f.write('\n[plugin.altro]\nattivo = true\ncartella = "plugins/altro"\n')
        self.assertEqual(ig.controlla(r), [])
        nomi = {n for n, v in ig.leggi(r).items() if ig.acceso(v)}
        self.assertEqual(nomi, {"esempio", "altro"})
        for n in sorted(nomi):
            with self.subTest(plugin=n):
                self.assertEqual(difetti_di_contratto(r, n, ig.leggi(r)[n]), [])


if __name__ == "__main__":
    unittest.main()
