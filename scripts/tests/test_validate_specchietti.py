"""Test per validate_specchietti.py (nodo R-172): il formato degli specchietti
lato giocatore degli artefatti dei PG, e l'elenco degli artefatti che ne
mancano. Tutte le fixture stanno in tmp_path: nessun test legge o scrive i file
veri del repo, tranne `test_cartella_reale_gira`, che solo li legge."""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import validate_specchietti as vs  # noqa: E402

BLOCCO = """## Salto fiammeggiante

- **Fa:** salti di fuoco lungo la linea di movimento fino a nove metri.
- **Non fa:** non ti fa volare e non ignora i muri o i soffitti bassi.
- **Tipo di azione e usi:** Movimento · 1/giorno
- **Dopo l'uso:** il braciere resta spento fino al prossimo riposo lungo.
- **Chiedi al DM:** quanto è alto il soffitto e se la distanza è già misurata?
"""
NOTE = "<!-- NOTE PER IL DM\nFonte: SRD, scheda del giocatore.\n-->\n"


def specchietto(blocchi=BLOCCO, note=NOTE, titolo="# SPECCHIETTO — Bracieri\n"):
    return f"{titolo}\n{blocchi}\n{note}"


def crea(tmp_path, cartella="Tordek", testo=None, scheda=True):
    d = tmp_path / cartella
    d.mkdir(parents=True, exist_ok=True)
    if scheda:
        (d / "00_X-SCHEDA-GIOCATORE-STATO-ATTUALE.md").write_text("# s\n", encoding="utf-8")
    if testo is not None:
        (d / "00_X-SPECCHIETTO-GIOCATORE.md").write_text(testo, encoding="utf-8")
    return d


SCHEDA = """# Scheda

| Potere | Effetto |
|---|---|
| **Salto fiammeggiante** | salta |
| **Scudo di brace** (1/giorno) | protegge |
"""


def messaggi(esito):
    return [r.messaggio for r in esito.errori]


def _etichetta_mancante(tmp_path, etichetta):
    blocco = "\n".join(r for r in BLOCCO.splitlines() if not r.startswith(f"- **{etichetta}:**"))
    crea(tmp_path, testo=specchietto(blocco))
    e = vs.controlla(tmp_path, esclusi={})
    assert e.codice() == 1
    assert any("righe" in m and "cinque" in m for m in messaggi(e))

def _etichetta_vuota(tmp_path, etichetta, vuoto):
    righe = []
    for r in BLOCCO.splitlines():
        if r.startswith(f"- **{etichetta}:**"):
            r = f"- **{etichetta}:** {vuoto}"
            if etichetta == "Tipo di azione e usi":
                continue  # il suo errore e' un altro: provato a parte
        righe.append(r)
    if etichetta == "Tipo di azione e usi":
        righe.insert(4, f"- **{etichetta}:** {vuoto}")
    crea(tmp_path, testo=specchietto("\n".join(righe)))
    e = vs.controlla(tmp_path, esclusi={})
    assert e.codice() == 1
    assert any(etichetta in m for m in messaggi(e))


class TestSpecchietti(unittest.TestCase):

    def test_caso_buono(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            crea(tmp_path, testo=specchietto())
            e = vs.controlla(tmp_path, esclusi={})
            assert e.errori == [] and e.mancanti == [] and e.specchietti == 1
            assert e.codice(richiedi_tutti=True) == 0

    def test_etichetta_mancante(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            for etichetta in vs.ETICHETTE:
                with self.subTest(etichetta=etichetta):
                    _etichetta_mancante(tmp_path / etichetta.replace(" ", "_"), etichetta)

    def test_etichetta_vuota(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            for etichetta in vs.ETICHETTE:
                for vuoto in ["—", "nulla", "n/d", "corto"]:
                    with self.subTest(etichetta=etichetta, vuoto=vuoto):
                        _etichetta_vuota(tmp_path / f"{abs(hash((etichetta, vuoto)))}", etichetta, vuoto)

    def test_ordine_sbagliato(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            righe = BLOCCO.splitlines()
            righe[2], righe[4] = righe[4], righe[2]
            crea(tmp_path, testo=specchietto("\n".join(righe)))
            assert any("ordine" in m for m in messaggi(vs.controlla(tmp_path, esclusi={})))

    def test_azione_sconosciuta(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            b = BLOCCO.replace("Movimento · 1/giorno", "Volando · 1/giorno")
            crea(tmp_path, testo=specchietto(b))
            e = vs.controlla(tmp_path, esclusi={})
            assert e.codice() == 1
            assert any("azione" in m.lower() for m in messaggi(e))

    def test_azione_senza_usi(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            b = BLOCCO.replace("Movimento · 1/giorno", "Movimento")
            crea(tmp_path, testo=specchietto(b))
            assert any("usi" in m for m in messaggi(vs.controlla(tmp_path, esclusi={})))

    def test_sempre_attivo_senza_usi_va_bene(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            b = BLOCCO.replace("Movimento · 1/giorno", "Sempre attivo")
            crea(tmp_path, testo=specchietto(b))
            assert vs.controlla(tmp_path, esclusi={}).errori == []

    def test_commento_dm_mancante(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            crea(tmp_path, testo=specchietto(note=""))
            assert any("NOTE PER IL DM" in m for m in messaggi(vs.controlla(tmp_path, esclusi={})))

    def test_commento_dm_senza_fonte(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            crea(tmp_path, testo=specchietto(note="<!-- NOTE PER IL DM\nniente\n-->\n"))
            assert any("fonte" in m for m in messaggi(vs.controlla(tmp_path, esclusi={})))

    def test_titolo_mancante(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            crea(tmp_path, testo=specchietto(titolo="# Altro\n"))
            assert any("SPECCHIETTO —" in m for m in messaggi(vs.controlla(tmp_path, esclusi={})))

    def test_sezioni_escluse_non_contano(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            extra = "## Come si usa\n\nSolo prosa.\n\n## Avviso per il tavolo\n\n- **Fa:** x\n\n"
            crea(tmp_path, testo=specchietto(extra + BLOCCO))
            assert vs.controlla(tmp_path, esclusi={}).errori == []

    def test_nessun_potere(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            crea(tmp_path, testo=specchietto(blocchi=""))
            assert any("nessun potere" in m for m in messaggi(vs.controlla(tmp_path, esclusi={})))

    def test_riga_nel_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            b = BLOCCO.replace("Movimento · 1/giorno", "Volando · 1/giorno")
            crea(tmp_path, testo=specchietto(b))
            r = vs.controlla(tmp_path, esclusi={}).errori[0]
            assert r.riga == 7 and "SPECCHIETTO-GIOCATORE.md:7" in r.formato(tmp_path)

    def test_artefatto_senza_specchietto(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            crea(tmp_path, "Tordek", testo=specchietto())
            crea(tmp_path, "Hella")
            e = vs.controlla(tmp_path, esclusi={})
            assert e.mancanti == ["Hella"]
            assert e.codice() == 0  # modo normale: avviso
            assert e.codice(richiedi_tutti=True) == 1

    def test_artefatto_riconosciuto_dagli_html(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            d = tmp_path / "Anello"
            d.mkdir()
            (d / "01_Anello.html").write_text("<p>x</p>", encoding="utf-8")
            (d / "01_Anello_DM.html").write_text("<p>x</p>", encoding="utf-8")
            assert vs.controlla(tmp_path, esclusi={}).mancanti == ["Anello"]

    def test_solo_html_dm_non_e_un_artefatto(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            d = tmp_path / "Solo"
            d.mkdir()
            (d / "01_Solo_DM.html").write_text("<p>x</p>", encoding="utf-8")
            assert vs.controlla(tmp_path, esclusi={}).mancanti == []

    def test_esclusi_con_motivo(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            crea(tmp_path / "PrestigeClass", "lord")
            e = vs.controlla(tmp_path, esclusi={"PrestigeClass": "classe di prestigio"})
            assert e.mancanti == [] and e.esclusi == ["PrestigeClass"]

    def test_cartelle_di_archivio_ignorate(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            crea(tmp_path, "Tordek", testo=specchietto())
            crea(tmp_path / "Tordek", "_ARCHIVIO", testo="rotto")
            e = vs.controlla(tmp_path, esclusi={})
            assert e.errori == [] and e.mancanti == []


    def test_potere_della_scheda_senza_blocco_e_avviso(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            d = crea(tmp_path, testo=specchietto())
            (d / "00_X-SCHEDA-GIOCATORE-STATO-ATTUALE.md").write_text(SCHEDA, encoding="utf-8")
            e = vs.controlla(tmp_path, esclusi={})
            assert e.errori == [] and e.codice(richiedi_tutti=True) == 0
            assert len(e.avvisi) == 1 and "Scudo di brace" in e.avvisi[0].messaggio

    def test_confronto_nomi_normalizzato(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            d = crea(tmp_path, testo=specchietto().replace("Salto fiammeggiante", "SALTO  Fiammeggiante!"))
            (d / "00_X-SCHEDA-GIOCATORE-STATO-ATTUALE.md").write_text(
                SCHEDA.replace("| **Scudo di brace** (1/giorno) | protegge |\n", ""), encoding="utf-8")
            assert vs.controlla(tmp_path, esclusi={}).avvisi == []

    def test_cli_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            crea(tmp_path, "Tordek", testo=specchietto())
            crea(tmp_path, "Hella")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                codice = vs.main(["--radice", str(tmp_path), "--json", "--richiedi-tutti"])
            dati = json.loads(buf.getvalue())
            assert codice == 1 and dati["mancanti"] == ["Hella"] and dati["specchietti"] == 1

    def test_cartella_reale_gira(self):
        """La cartella vera si legge senza eccezioni; in modo normale non blocca
        finche' mancano specchietti (il modo severo e' per dopo la chiusura di R-172)."""
        e = vs.controlla(vs.ARTEFATTI, esclusi=vs.ESCLUSI)
        assert e.errori == [], [r.formato(ROOT) for r in e.errori]
        assert e.codice() == 0


if __name__ == "__main__":
    unittest.main()
