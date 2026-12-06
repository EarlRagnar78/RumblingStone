"""indice_prompt.py: l'indice dei prompt media si genera, si controlla e si cerca (ADR-0172).

Su una radice finta (cartella temporanea) e, per l'ultimo test, sul repo vero.
"""
from __future__ import annotations

import io
import json
import sys
from contextlib import redirect_stdout
from pathlib import Path

import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import indice_prompt as IP  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
ALBERO = "campaign/ai-media-prompts"
ASSENTE = object()


def fm(**kw) -> str:
    base = {"ambito": "arco", "arco": "ARC01", "cartella": "01_Miniera/",
            "rimando": "01_Miniera/PROMPT-MEDIA.md", "tipi": ["immagine"],
            "motori": ["generico"], "stadio": "bozza", "immagini": 2, "video": 1}
    base.update(kw)
    righe = ["---", "prompt_media:"]
    for k, v in base.items():
        if v is ASSENTE:
            continue
        righe.append(f"  {k}: {json.dumps(v, ensure_ascii=False)}")
    righe += ["---", ""]
    return "\n".join(righe)


def scrivi(radice: Path, rel: str, testo: str) -> None:
    p = radice / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(testo, encoding="utf-8")


def prepara(r: Path) -> Path:
    (r / "01_Miniera").mkdir()
    scrivi(r, "01_Miniera/PROMPT-MEDIA.md",
           "Vedi [albero](../campaign/ai-media-prompts/archi/ARC01-miniera/ARC01-prompt-media.md).\n")
    scrivi(r, f"{ALBERO}/archi/ARC01-miniera/ARC01-prompt-media.md",
           fm() + "# ARC 01 — La miniera\n\nUn pozzo nero.\n")
    scrivi(r, f"{ALBERO}/archi/ARC01-miniera/ARC01-schede-video-musica.md",
           fm(tipi=["video", "musica"], motori=["gemini-omni", "ace-step-1.5"], stadio="pronto",
              immagini=ASSENTE, video=ASSENTE, id=["v-arc01-pozzo", "m-arc01-pozzo"],
              fonte="ARC01-prompt-media.md") + "# ARC01 · Schede\n\nPrompt pronti.\n")
    scrivi(r, f"{ALBERO}/personaggi/pg.md",
           fm(ambito="personaggi", arco="tutti", cartella="Bestiario/",
              rimando="Bestiario/README.md", immagini=24, video=ASSENTE) + "# Atlante PG\n\nThorik.\n")
    scrivi(r, f"{ALBERO}/standalone/drappo.md",
           fm(ambito="stand-alone", arco="drappo", cartella="01_Miniera/", immagini=ASSENTE, video=ASSENTE)
           + "# Drappo\n")
    scrivi(r, "Bestiario/README.md", "[prompt](../campaign/ai-media-prompts/personaggi/pg.md)\n")
    scrivi(r, "01_Miniera/Immagini/PROMPT-RITRATTI.md", "# Ritratti\n\nTordek con la barba.\n")
    reg = {"file": [{
        "percorso": "01_Miniera/Immagini/PROMPT-RITRATTI.md", "ambito": "arco", "arco": "ARC01",
        "cartella": "01_Miniera/", "rimando": "01_Miniera/PROMPT-MEDIA.md", "tipi": ["immagine"],
        "motori": ["comfyui-flux"], "stadio": "pronto", "immagini": 13, "generato_da": None,
        "perche_fuori": "letto da comfyui_batch"}]}
    scrivi(r, f"{ALBERO}/registro-esterni.json", json.dumps(reg, ensure_ascii=False))
    scrivi(r, f"{ALBERO}/LEGGIMI.md", "# Guida\n\nnon indicizzata\n")
    return r


def esegui(radice: Path, *args: str) -> tuple[int, str]:
    out = io.StringIO()
    with redirect_stdout(out):
        rc = IP.main(["--radice", str(radice), *args])
    return rc, out.getvalue()


def genera(radice: Path) -> str:
    assert esegui(radice, "--scrivi")[0] == 0
    return (radice / ALBERO / "INDICE.md").read_text(encoding="utf-8")


CASI_ROTTI = [
    ("senza", "front matter"),
    ("stadio", "stadio"),
    ("ambito", "ambito"),
    ("tipo", "tipi"),
    ("cartella", "cartella"),
    ("rimando", "rimando"),
    ("senzalink", "link verso"),
    ("campo", "motori"),
    ("idsbagliato", "id"),
]


def _rompi(radice: Path, rotto: str) -> None:
    rel = f"{ALBERO}/archi/ARC01-miniera/ARC01-prompt-media.md"
    if rotto == "senza":
        scrivi(radice, rel, "# solo titolo\n")
    elif rotto == "stadio":
        scrivi(radice, rel, fm(stadio="finito") + "# T\n")
    elif rotto == "ambito":
        scrivi(radice, rel, fm(ambito="boh") + "# T\n")
    elif rotto == "tipo":
        scrivi(radice, rel, fm(tipi=["fumetto"]) + "# T\n")
    elif rotto == "cartella":
        scrivi(radice, rel, fm(cartella="non/esiste/") + "# T\n")
    elif rotto == "rimando":
        scrivi(radice, rel, fm(rimando="01_Miniera/NONC'E.md") + "# T\n")
    elif rotto == "senzalink":
        scrivi(radice, "01_Miniera/PROMPT-MEDIA.md", "nessun link qui\n")
    elif rotto == "campo":
        scrivi(radice, rel, fm(motori=ASSENTE) + "# T\n")
    elif rotto == "idsbagliato":
        scrivi(radice, rel, fm(id=["pozzo"]) + "# T\n")


class TestIndicePrompt(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.radice = prepara(Path(self._tmp.name))

    def test_check_boccia_front_matter_sbagliato(self):
        for rotto, atteso in CASI_ROTTI:
            with self.subTest(rotto=rotto):
                with tempfile.TemporaryDirectory() as d:
                    radice = prepara(Path(d))
                    genera(radice)
                    _rompi(radice, rotto)
                    rc, out = esegui(radice, "--check")
                    self.assertEqual(rc, 1, out)
                    self.assertIn(atteso, out)
                    righe = [r for r in out.splitlines() if r.strip()]
                    self.assertTrue(any(r.startswith(("campaign/", "01_Miniera/")) for r in righe), out)

    def test_genera_intestazione_e_ordine_delle_sezioni(self):
        radice = self.radice
        t = genera(radice)
        assert "generato da scripts/indice_prompt.py" in t[:300]
        assert "non si modifica a mano" in t
        assert t.index("## ARC01") < t.index("## Personaggi") < t.index("## Stand-alone")
        assert "LEGGIMI.md)" not in t.split("## ARC01")[1]

    def test_arc_in_ordine_numerico(self):
        radice = self.radice
        for n in ("00", "09", "02"):
            scrivi(radice, f"{ALBERO}/archi/ARC{n}-x/ARC{n}-prompt-media.md",
                   fm(arco=f"ARC{n}", cartella="01_Miniera/") + f"# ARC{n}\n")
        t = genera(radice)
        pos = [t.index(f"## ARC{n}") for n in ("00", "01", "02", "09")]
        assert pos == sorted(pos)

    def test_link_relativi_con_spazi_codificati(self):
        radice = self.radice
        d = radice / "07_il Portale"
        d.mkdir()
        scrivi(radice, "07_il Portale/Immagini/PROMPT-X.md", "# X\n")
        scrivi(radice, "07_il Portale/IDX.md", "[a](../campaign/ai-media-prompts/archi/x.md)\n")
        reg = json.loads((radice / ALBERO / "registro-esterni.json").read_text())
        reg["file"].append({**reg["file"][0], "percorso": "07_il Portale/Immagini/PROMPT-X.md",
                            "arco": "ARC07", "cartella": "07_il Portale/", "rimando": "07_il Portale/IDX.md"})
        (radice / ALBERO / "registro-esterni.json").write_text(json.dumps(reg), encoding="utf-8")
        t = genera(radice)
        assert "(../../07_il%20Portale/Immagini/PROMPT-X.md)" in t
        assert "(archi/ARC01-miniera/ARC01-prompt-media.md)" in t
        assert esegui(radice, "--check")[0] == 0

    def test_tabelle_incrociate_e_id(self):
        radice = self.radice
        t = genera(radice)
        for titolo in ("## Per tipo", "## Per motore", "## Per stadio", "## Id"):
            assert titolo in t
        assert "| `v-arc01-pozzo` |" in t and "| `m-arc01-pozzo` |" in t
        assert "comfyui-flux" in t and "gemini-omni" in t

    def test_deterministico_e_senza_date(self):
        radice = self.radice
        a = genera(radice)
        b = genera(radice)
        assert a == b
        assert not any(w in a for w in ("2026-", "2025-"))

    def test_check_passa_dopo_scrivi(self):
        radice = self.radice
        genera(radice)
        rc, out = esegui(radice, "--check")
        assert rc == 0, out

    def test_check_boccia_indice_vecchio(self):
        radice = self.radice
        genera(radice)
        p = radice / ALBERO / "INDICE.md"
        p.write_text(p.read_text() + "\nriga a mano\n", encoding="utf-8")
        rc, out = esegui(radice, "--check")
        assert rc == 1 and "INDICE.md non è aggiornato" in out

    def test_check_boccia_indice_assente(self):
        radice = self.radice
        rc, out = esegui(radice, "--check")
        assert rc == 1 and "INDICE.md" in out


    def test_id_duplicato(self):
        radice = self.radice
        scrivi(radice, f"{ALBERO}/archi/ARC01-miniera/ARC01-altro.md",
               fm(id=["v-arc01-pozzo"], tipi=["video"]) + "# Altro\n")
        rc, out = esegui(radice, "--check")
        assert rc == 1 and "duplicato" in out

    def test_rimando_null_solo_con_motivo(self):
        radice = self.radice
        rel = f"{ALBERO}/personaggi/pg.md"
        scrivi(radice, rel, fm(ambito="personaggi", arco="tutti", cartella="Bestiario/", rimando=None) + "# PG\n")
        rc, out = esegui(radice, "--check")
        assert rc == 1 and "motivo_senza_rimando" in out
        scrivi(radice, rel, fm(ambito="personaggi", arco="tutti", cartella="Bestiario/", rimando=None,
                               motivo_senza_rimando="modulo autosufficiente") + "# PG\n")
        genera(radice)
        assert esegui(radice, "--check")[0] == 0

    def test_registro_file_inesistente(self):
        radice = self.radice
        (radice / "01_Miniera/Immagini/PROMPT-RITRATTI.md").unlink()
        rc, out = esegui(radice, "--check")
        assert rc == 1 and "registro-esterni.json" in out and "non esiste" in out

    def test_prompt_immagini_non_registrato(self):
        radice = self.radice
        scrivi(radice, "02_X/Immagini/PROMPT-NUOVO.md", "# nuovo\n")
        scrivi(radice, "10-stand-alone/M/ALLEGATI/immagini/PROMPT-Y.md", "# y\n")
        rc, out = esegui(radice, "--check")
        assert rc == 1
        assert "02_X/Immagini/PROMPT-NUOVO.md" in out
        assert "10-stand-alone/M/ALLEGATI/immagini/PROMPT-Y.md" in out
        assert "non è nel registro" in out

    def test_cerca_in_albero_e_registro(self):
        radice = self.radice
        rc, out = esegui(radice, "--cerca", "POZZO")
        assert rc == 0
        assert f"{ALBERO}/archi/ARC01-miniera/ARC01-prompt-media.md:" in out
        assert "v-arc01-pozzo" in out
        rc, out = esegui(radice, "--cerca", "tordek")
        assert "01_Miniera/Immagini/PROMPT-RITRATTI.md:3: Tordek con la barba." in out
        rc, out = esegui(radice, "--cerca", "non sta da nessuna parte")
        assert rc == 1 and out.strip() == ""
        assert "LEGGIMI" not in esegui(radice, "--cerca", "indicizzata")[1]

    def test_il_repo_vero_passa_il_check(self):
        out = io.StringIO()
        with redirect_stdout(out):
            rc = IP.main(["--check"])
        assert rc == 0, out.getvalue()


if __name__ == "__main__":
    unittest.main()
