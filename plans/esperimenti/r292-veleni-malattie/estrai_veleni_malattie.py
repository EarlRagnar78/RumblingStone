#!/usr/bin/env python3
"""R-292 lotto 4: veleni, malattie e maledizioni di 3.5 e PF1e come nomi e numeri.

Uso: estrai_veleni_malattie.py SRD35_DIR PRD_DIR [--scrivi] [--check]
  SRD35_DIR  la cache di olimot/srd-v3.5-md (riscontro_srd.py scarica)
  PRD_DIR    la cache di devonjones/PSRD-Data (book-*.db)
Senza --scrivi stampa i conti; con --scrivi riscrive i due toml; con --check esce 1 se i toml su disco
non sono quelli che l'estrattore produce. Solo nome, via di contagio, CD e tipo del tiro salvezza,
insorgenza, frequenza, danno come stringa di dadi e caratteristica, cura e prezzo: nessuna descrizione.
"""
from __future__ import annotations

import glob
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRD = "olimot/srd-v3.5-md@c7f30a0c"
PRD = "devonjones/PSRD-Data@76ea4784"
TIPI_PF1E = {"poison": "veleni", "disease": "malattie", "curse": "maledizioni"}


def _pulisci(s: str) -> str:
    s = re.sub(r"<sup>.*?</sup>", "", s)
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", re.sub(r"[_*]", "", s)).strip()


def _righe_tabella(testo: str, didascalia: str) -> list[list[str]]:
    m = re.search(r"<caption>" + re.escape(didascalia) + r"</caption><tbody>(.*?)</tbody>", testo, re.S)
    if not m:
        raise SystemExit(f"tabella {didascalia} non trovata")
    righe = []
    for tr in re.findall(r"<tr>(.*?)</tr>", m.group(1), re.S):
        celle = [_pulisci(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
        if len(celle) >= 4 and celle[0] not in ("Poison", "Disease"):
            righe.append(celle)
    return righe


def _via_cd(s: str) -> tuple[str, int | None]:
    m = re.match(r"([A-Za-z ]+?)\s*(?:DC\s*)?(\d+)", s)
    return (m.group(1).strip().lower(), int(m.group(2))) if m else (s.lower(), None)


def veleni_malattie_35(srd_dir: Path) -> dict[str, list[dict]]:
    testo = (srd_dir / "basic-rules-and-legal" / "special-abilities-and-conditions.md").read_text(encoding="utf-8")
    veleni, malattie = [], []
    for r in _righe_tabella(testo, "Table: Poisons"):
        via, cd = _via_cd(r[1])
        v = {"nome": r[0], "via": via, "cd": cd, "danno_iniziale": r[2], "danno_secondario": r[3]}
        m = re.search(r"([\d,]+) gp", r[4])
        if m:
            v["prezzo_mo"] = int(m.group(1).replace(",", ""))
        veleni.append(v)
    for r in _righe_tabella(testo, "Table: Diseases"):
        via, cd = _via_cd(r[1])
        malattie.append({"nome": r[0], "via": via, "cd": cd, "incubazione": r[2], "danno": r[3]})
    return {"veleni": veleni, "malattie": malattie}


def veleni_malattie_pf1e(prd_dir: Path) -> dict[str, list[dict]]:
    viste: dict[tuple[str, str], dict] = {}
    for f in sorted(glob.glob(str(prd_dir / "book-*.db"))):
        c = sqlite3.connect(f)
        for nome, sub, via, ts, insorg, freq, cura, costo in c.execute(
            "select s.name, s.subtype, a.contracted, a.save, a.onset, a.frequency, a.cure, a.cost "
            "from affliction_details a join sections s on s.section_id = a.section_id "
            "where s.subtype in ('poison', 'disease', 'curse')"):
            chiave = (sub, nome.lower().strip())
            if chiave in viste:
                continue
            v = {"nome": nome.strip()}
            if via:
                v["via"] = via
            m = re.search(r"(Fortitude|Reflex|Will)(?: DC (\d+))?", ts or "")
            if m:
                v["ts"] = m.group(1).lower()
                if m.group(2):
                    v["cd"] = int(m.group(2))
            for k, x in (("insorgenza", insorg), ("frequenza", freq), ("cura", cura)):
                if x:
                    v[k] = x
            m = re.search(r"([\d,]+) gp", costo or "")
            if m:
                v["prezzo_mo"] = int(m.group(1).replace(",", ""))
            viste[chiave] = v
    out: dict[str, list[dict]] = {k: [] for k in TIPI_PF1E.values()}
    for (sub, _), v in sorted(viste.items()):
        out[TIPI_PF1E[sub]].append(v)
    return out


def _toml(gruppi: dict[str, list[dict]], titolo: str, fonte: str) -> str:
    def val(v):
        return str(v) if isinstance(v, int) else '"' + str(v).replace("\\", "\\\\").replace('"', '\\"') + '"'
    righe = [f"# {titolo}", "#",
             f"# GENERATO da plans/esperimenti/r292-veleni-malattie/estrai_veleni_malattie.py da {fonte}",
             "# (Open Game Content, OGL 1.0a). Non si corregge a mano. Solo nome, via, CD, tiro salvezza, tempi,",
             "# danni come dadi e prezzo; nessuna descrizione (R-292, lotto 4).", ""]
    for gruppo, voci in gruppi.items():
        for v in voci:
            righe.append(f"[[{gruppo}]]")
            righe += [f"{k} = {val(x)}" for k, x in v.items() if x is not None]
            righe.append("")
    return "\n".join(righe)


def main(argv: list[str]) -> int:
    pos = [a for a in argv if not a.startswith("--")]
    if len(pos) != 2:
        print(__doc__)
        return 2
    g35, gpf = veleni_malattie_35(Path(pos[0])), veleni_malattie_pf1e(Path(pos[1]))
    print("3.5: " + ", ".join(f"{len(v)} {k}" for k, v in g35.items()))
    print("PF1e: " + ", ".join(f"{len(v)} {k}" for k, v in gpf.items()))
    f35 = ROOT / "sistemi/dnd35/dati/veleni_malattie.toml"
    fpf = ROOT / "sistemi/pf1e/dati/veleni_malattie.toml"
    s35 = _toml(g35, "sistemi/dnd35/dati/veleni_malattie.toml — veleni e malattie d'esempio dell'SRD 3.5", f"SRD 3.5, Special Abilities ({SRD})")
    spf = _toml(gpf, "sistemi/pf1e/dati/veleni_malattie.toml — veleni, malattie e maledizioni del PRD PF1e", f"PRD PF1e, tutti i libri ({PRD})")
    if "--scrivi" in argv:
        f35.write_text(s35, encoding="utf-8")
        fpf.write_text(spf, encoding="utf-8")
        return 0
    if "--check" in argv:
        ok = f35.read_text(encoding="utf-8") == s35 and fpf.read_text(encoding="utf-8") == spf
        print("identici" if ok else "DIVERSI")
        return 0 if ok else 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
