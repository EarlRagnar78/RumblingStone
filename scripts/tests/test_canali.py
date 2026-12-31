"""Il registro dei canali (ADR-0099, P1): ogni pacchetto ha il suo, e il piano lo ripete uguale."""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import binari  # noqa: E402
import yaml  # noqa: E402

RADICE = Path(__file__).resolve().parent.parent.parent
PIANO = RADICE / "plans" / "PIANO-PIATTAFORMA-DI-SVILUPPO.md"
CI = RADICE / ".github" / "workflows" / "ci.yml"

#: Eccezioni note alla regola «nessun passo bloccante usa un componente non stable»:
#: ciascuna e' una domanda aperta per il DM (card), non un'abitudine. Chi la
#: risolve (promuove il componente o rende non bloccante il passo) toglie la voce.
ESENTI_PASSO_BLOCCANTE: dict[tuple[str, str], str] = {
}


def _canale_della_riga(ultima_cella: str) -> str | None:
    """Il primo nome di canale che compare nell'ultima cella: e' quello che la riga dichiara."""
    m = re.search(r"\b(unstable|testing|stable)\b", ultima_cella)
    return m.group(1) if m else None


class TestRegistroCanali(unittest.TestCase):
    def test_ogni_requisito_ha_un_canale(self):
        mancano = sorted(set(binari.requisiti()) - set(binari.CANALI))
        self.assertEqual(mancano, [], f"pacchetti in requirements*.txt senza canale in binari.CANALI: {mancano}")

    def test_ogni_canale_ha_il_suo_requisito(self):
        orfani = sorted(set(binari.CANALI) - set(binari.requisiti()))
        self.assertEqual(orfani, [], f"voci di binari.CANALI senza riga nei requirements: {orfani}")

    def test_i_canali_sono_validi_e_le_date_ben_formate(self):
        for nome, (canale, dal, nota) in binari.CANALI.items():
            self.assertIn(canale, binari.CANALI_VALIDI, nome)
            self.assertTrue(dal is None or re.fullmatch(r"\d{4}-\d{2}-\d{2}", dal), nome)
            self.assertTrue(nota, f"{nome}: la nota dice perche' sta li'")

    def test_nessun_stable_senza_versione(self):
        liberi = [n for n, (c, _, _) in binari.CANALI.items()
                  if c == "stable" and binari.requisiti().get(n) == "libera"]
        self.assertEqual(liberi, [], f"stable senza versione ne' pavimento: {liberi}")

    def test_la_tabella_si_genera_dal_registro(self):
        t = binari.tabella_canali()
        for nome in binari.CANALI:
            self.assertIn(f"| {nome} |", t)

    def test_il_piano_ripete_i_canali_del_registro(self):
        """Il cancello: la tabella di §2 e il registro non possono dire cose diverse."""
        testo = PIANO.read_text(encoding="utf-8")
        sez = testo.split("## §2", 1)[1].split("\n## §3", 1)[0]
        visti, discordanze = set(), []
        for riga in sez.splitlines():
            if not riga.startswith("|") or riga.startswith("|---"):
                continue
            celle = [c.strip() for c in riga.strip().strip("|").split(" | ")]
            if len(celle) < 3:
                continue
            canale = _canale_della_riga(celle[-1].lower())
            if canale is None:
                continue
            prima = celle[0].lower().replace("_", "-")
            for nome, (c_reg, _, _) in binari.CANALI.items():
                if re.search(rf"(?<![\w-]){re.escape(nome)}(?![\w-])", prima):
                    visti.add(nome)
                    if c_reg != canale:
                        discordanze.append(f"{nome}: registro {c_reg}, piano {canale}")
        self.assertEqual(discordanze, [])
        self.assertEqual(sorted(set(binari.CANALI) - visti), [], "pacchetti del registro che il piano non nomina")

    def test_nessun_passo_bloccante_usa_un_componente_non_stable(self):
        """Il terzo punto di P1, nei limiti dichiarati: un passo senza `continue-on-error`
        (nel passo e nel job) non NOMINA, nel suo comando, un pacchetto testing o unstable.
        Non vede cio' che un passo installa con `-r file` (requirements-dev.txt porta
        pre-commit, pip-audit e scikit-learn) ne' cio' che i test importano: per questo
        «nessuna eccezione» vale per i nomi scritti, non per l'installazione."""
        wf = yaml.safe_load(CI.read_text(encoding="utf-8"))
        non_stable = {n: c for n, (c, _, _) in binari.CANALI.items() if c != "stable"}
        # alias con cui il pacchetto compare nei comandi
        alias = {"scikit-learn": ("scikit-learn", "sklearn")}
        trovati = {}
        for job, v in wf["jobs"].items():
            if v.get("continue-on-error"):
                continue
            for passo in v.get("steps", []):
                if passo.get("continue-on-error"):
                    continue
                testo = (passo.get("run") or "") + " " + str(passo.get("with") or "")
                for nome in non_stable:
                    for forma in alias.get(nome, (nome,)):
                        if re.search(rf"(?<![\w-]){re.escape(forma)}(?![\w-])", testo):
                            trovati[(job, nome)] = passo.get("name", "?")
        nuovi = {k: v for k, v in trovati.items() if k not in ESENTI_PASSO_BLOCCANTE}
        self.assertEqual(nuovi, {}, f"passi bloccanti che usano componenti non stable: {nuovi}")
        # un'eccezione che non serve piu' va tolta: la lista non deve invecchiare
        superate = sorted(set(ESENTI_PASSO_BLOCCANTE) - set(trovati))
        self.assertEqual(superate, [], f"eccezioni che non corrispondono piu' a un passo: {superate}")


class TestPassiNonBloccanti(unittest.TestCase):
    """R-128: ogni `continue-on-error` di ci.yml dice canale e data, nel suo passo o job."""

    def test_ogni_passo_non_bloccante_ha_canale_e_data(self):
        righe = CI.read_text(encoding="utf-8").split("\n")
        canale = re.compile(r"# canale: (unstable|testing|stable) dal \d{4}-\d{2}-\d{2}")
        senza = []
        for i, riga in enumerate(righe):
            m = re.match(r"( +)(?:- )?continue-on-error:", riga)
            if not m:
                continue
            inizio = i - 1
            capo = r" {6}- " if len(m.group(1)) > 4 else r" {2}[\w-]+:\s*$"
            while not re.match(capo, righe[inizio]):
                inizio -= 1
            while righe[inizio - 1].strip().startswith("#"):
                inizio -= 1
            fine = i + 1
            while fine < len(righe) and righe[fine].strip().startswith("#"):
                fine += 1
            if not canale.search("\n".join(righe[inizio:fine])):
                senza.append(f"ci.yml:{i + 1}")
        self.assertEqual(senza, [])


if __name__ == "__main__":
    unittest.main()
