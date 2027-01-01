"""Decisione su R-402/R-403/R-404: un numero o un livello che viene da una fonte
secondaria sola (righe di `*_nomi.toml`) non fa una violazione, a meno che PCGen
confermi quel numero. Un caso per verificatore."""
from __future__ import annotations

import importlib.util
import io
import json
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import verifica_scheda as V  # noqa: E402
import verifica_talenti as VT  # noqa: E402
from dmcore import progressione as P  # noqa: E402
from dmcore import talenti as T  # noqa: E402

MOTIVO = "fonte secondaria unica, da confermare"

#: Bone Knight sta solo in classi_nomi.toml: dado, BAB, TS e punti abilità dal solo sito.
SCHEDA = """# prova-cr5

```statblocco
gs: 5
tipo: Medium humanoid (human), Bone Knight 5
taglia: Media
pf: 32
pf-dado: 5d10+5
ts: Temp +9, Rifl +1, Vol +1
iniziativa: +0
attributi: For 10 Des 10 Cos 12 Int 10 Sag 10 Car 10
```

**Statistiche** For 10, Des 10, Cos 12, Int 10, Sag 10, Car 10 · BAB +5; Lotta +5 · **Talenti** Tempra Possente · **Abilità** Intimidire +12, Cavalcare +12, Addestrare Animali +12, Osservare +12, Ascoltare +12, Saltare +12
"""


def _modulo(file: Path):
    spec = importlib.util.spec_from_file_location(file.stem, file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class _ConScheda(unittest.TestCase):
    def _scheda(self, testo: str, nome: str = "prova-cr5.md") -> Path:
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        p = Path(t.name) / nome
        p.write_text(testo, encoding="utf-8")
        return p


class Progressione(_ConScheda):
    def test_una_classe_da_una_fonte_sola_non_da_dado_ne_bab(self):
        self.assertIsNone(P.classe("bone knight"))
        self.assertNotIn("bone knight", P.DADO_DI_CLASSE)

    def test_i_numeri_confermati_da_pcgen_restano(self):
        voce = {"dv": 10, "bab": 1.0, "ts_buoni": [], "stato": "confermata"}
        self.assertFalse(P.manuale_affidabile(voce))
        self.assertTrue(P.manuale_affidabile({**voce, "confermati_pcgen": ["bab", "dv", "ts_buoni"]}))

    def test_i_numeri_della_scheda_non_sono_violazioni_e_il_motivo_si_legge(self):
        viol, nv = V.numeri(self._scheda(SCHEDA))
        self.assertEqual(viol, [])
        self.assertTrue(any(MOTIVO in (x["testo"] + x.get("nota", "")) and "bone knight" in
                            (x["testo"] + x.get("nota", "")).lower() for x in nv), nv)

    def test_un_errore_che_la_classe_non_tocca_resta_violazione(self):
        scheda = re.sub(r" · \*\*Talenti\*\*[^·\n]*", "", SCHEDA).replace("iniziativa: +0", "iniziativa: +7")
        viol, _ = V.numeri(self._scheda(scheda))
        self.assertEqual([x["regola"] for x in viol], ["numero.iniziativa"])


class Scheda(_ConScheda):
    def test_nessuna_violazione_dall_intera_scheda(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = V.main([str(self._scheda(SCHEDA)), "--json", "--check"])
        self.assertEqual((rc, json.loads(buf.getvalue())["violazioni"]), (0, []))


class Abilita(_ConScheda):
    def test_i_punti_abilita_da_una_fonte_sola_non_sono_una_violazione(self):
        viol, nv = V.abilita(self._scheda(SCHEDA))
        self.assertEqual(viol, [])
        self.assertTrue(any(x["regola"] == "gradi.punti" and MOTIVO in x["testo"] for x in nv), nv)


class Estrattore(unittest.TestCase):
    def test_pcgen_conferma_solo_il_numero_uguale(self):
        e = _modulo(ROOT / "plans" / "esperimenti" / "talenti-manuali-35-2026-11-12" / "estrai_talenti_nomi.py")
        numeri = {"car": {"Car": 13}, "lic": 9, "talenti": ["A", "B"]}
        pre = {"PRESTAT:1,CHA=13", "PRECLASS:1,SPELLCASTER=7", "PREABILITY:1,CATEGORY=FEAT,A"}
        self.assertEqual(e.confermati(numeri, pre), ["car"])


class Talenti(unittest.TestCase):
    def _verifica(self, nome: str):
        d = T.dati("dnd35")["talenti"]
        f = {"file": "x.md", "riga": 1, "sistema": "dnd35", "car": {"For": 8, "Des": 8, "Cos": 8, "Int": 8,
             "Sag": 8, "Car": 8}, "bab": 0, "livelli": {"fighter": 1}, "dv": 1, "lic": 0, "senza_regole": [],
             "talenti": [{"en": nome, "sistema": "dnd35", "fonte": d[nome]["libro"], "verificabile": True}]}
        return VT.verifica(f)

    def test_confermata_ma_coi_numeri_del_solo_sito(self):
        d = T.dati("dnd35")["talenti"]
        nome = next(n for n, v in sorted(d.items()) if v.get("stato") == "confermata" and v.get("car")
                    and not any(x["da"] == "pcgen" for x in v["fonti"]))
        viol, nv = self._verifica(nome)
        self.assertEqual(viol, [])
        self.assertTrue(any(x["regola"].startswith("car.") and MOTIVO in x["nota"] for x in nv), nv)

    def test_il_numero_che_pcgen_conferma_fa_ancora_violazione(self):
        viol, _ = self._verifica("Godsight")                 # PRESTAT:1,CHA=13 nei dati PCGen
        self.assertIn("car.Car", [x["regola"] for x in viol])


class Incantesimi(_ConScheda):
    def _giudica(self, riga: str, classe: str = "Chierico"):
        return V.incantesimi(self._scheda(f"{classe} 12\n\n**Incantesimi preparati** ({classe})\n{riga}\n", "p.md"))

    def test_un_livello_da_una_fonte_sola_non_e_una_violazione(self):
        viol, nv = self._giudica("- 2°: *Abate Dracorage*")              # di 4° per il sito
        self.assertEqual(viol, [])
        self.assertTrue(any(x["regola"] == "incantesimo.livello" and MOTIVO in x["testo"] for x in nv), nv)

    def test_fuori_lista_secondo_la_fonte_sola_non_e_una_violazione(self):
        viol, nv = self._giudica("- 4°: *Abate Dracorage*", "Bardo")
        self.assertEqual(viol, [])
        self.assertTrue(any(x["regola"] == "incantesimo.lista" and MOTIVO in x["testo"] for x in nv), nv)

    def test_un_incantesimo_dell_srd_resta_giudicato(self):
        viol, _ = self._giudica("- 1°: *colpo infuocato*")
        self.assertEqual([x["regola"] for x in viol], ["incantesimo.livello"])


class ProvenienzaPerClasse(_ConScheda):
    """Rilievi sulla PR 1194: la provenienza si guarda per classe, non solo per nome."""

    def _giudica(self, riga: str, classe: str):
        return V.incantesimi(self._scheda(f"{classe} 12\n\n**Incantesimi preparati** ({classe})\n{riga}\n", "p.md"))

    def test_un_livello_del_sito_non_accusa_anche_se_il_nome_sta_in_una_lista_vecchia(self):
        # Ancient Knowledge: PCGen lo ha per altre classi, per lo spellthief lo scrive solo il sito
        viol, nv = self._giudica("- 0°: *Ancient Knowledge*", "Spellthief")
        self.assertEqual(viol, [])
        self.assertTrue(any(x["regola"] == "incantesimo.livello" and MOTIVO in x["testo"] for x in nv), nv)
    def test_una_classe_che_ha_il_livello_da_una_fonte_buona_non_lascia_zittire(self):
        # classi combinate: spellthief lo ha dal solo sito, artificer da PCGen
        self.assertTrue(V._dal_sito("dnd35", ["spellthief"], "ancient knowledge"))
        self.assertFalse(V._dal_sito("dnd35", ["spellthief", "artificer"], "ancient knowledge"))

    def test_nessuna_coppia_dal_sito_per_una_lista_che_non_la_eredita(self):
        liste = V._liste("dnd35")[0]
        self.assertEqual([p for p in V._coppie_dal_sito("dnd35") if p[1] not in liste.get(p[0], {})], [])

class RiconfermaSenzaClone(unittest.TestCase):
    """Un clone PCGen assente o vuoto non deve cancellare le conferme già scritte."""

    def test_si_ferma_senza_scrivere(self):
        import importlib.util
        import tempfile
        p = (Path(__file__).resolve().parents[2] / "plans" / "esperimenti"
             / "talenti-manuali-35-2026-11-12" / "estrai_talenti_nomi.py")
        sys.path.insert(0, str(p.parent))
        spec = importlib.util.spec_from_file_location("estrai_talenti_nomi_prova", p)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        with tempfile.TemporaryDirectory() as d, self.assertRaises(SystemExit):
            m.riconferma(Path(d))


if __name__ == "__main__":
    unittest.main()
