#!/usr/bin/env python3
"""R-292 lotto 3: le trappole dell'SRD 3.5 e del PRD PF1e come nomi e numeri.

Uso: estrai_trappole.py SRD35_DIR PRD_DIR [--scrivi] [--check]
  SRD35_DIR  la cache di olimot/srd-v3.5-md (riscontro_srd.py scarica)
  PRD_DIR    la cache di devonjones/PSRD-Data (book-*.db)
Senza --scrivi stampa i conti; con --scrivi riscrive i due toml; con --check esce 1 se i toml
su disco non sono quelli che l'estrattore produce. Solo nome, CR, tipo, innesco, ripristino e
numeri (attacco, CD del tiro salvezza, CD di Cercare e Disattivare, prezzo): nessuna descrizione.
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


def _nome(s: str) -> str:
    s = re.sub(r"[_*]", "", s).strip()
    return re.sub(r"\s+", " ", s)


def _num(rx: str, t: str):
    m = re.search(rx, t)
    return int(m.group(1).replace(",", "")) if m else None


def trappole_35(srd_dir: Path) -> list[dict]:
    testo = (srd_dir / "basic-rules-and-legal" / "traps.md").read_text(encoding="utf-8")
    out = []
    for riga in testo.split("\n"):
        m = re.match(r"^\*\*(.+?):_?\*\* CR (\d+); (.*)$", riga)
        if not m:
            continue
        nome, cr, resto = _nome(m.group(1)), int(m.group(2)), m.group(3)
        parti = [p.strip() for p in resto.split(";")]
        tipo = "magic" if parti[0].startswith(("magic", "spell")) else "mechanical"
        innesco = next((e.replace(" trigger", "").strip() for p in parti for e in p.split(",") if "trigger" in e), None)
        ripristino = next((p for p in parti if "reset" in p), "")
        ripristino = next((w for w in ("manual", "automatic", "repair", "no") if w in ripristino), None)
        voce = {"nome": nome, "cr": cr, "tipo": tipo}
        if innesco:
            voce["innesco"] = re.sub(r"\s*[_(].*$", "", innesco.replace("_", "")).strip()
        if ripristino:
            voce["ripristino"] = ripristino
        for chiave, rx in (("attacco", r"Atk \+(\d+)"), ("cd_ts", r"DC (\d+) (?:Reflex|Fortitude|Will)"),
                           ("cerca_cd", r"(?:^|[;,)] ?)Search DC (\d+)"), ("disattiva_cd", r"Disable Device DC (\d+)"),
                           ("prezzo_mo", r"(?:Market Price|Cost):_? ([\d,]+) gp")):
            v = _num(rx, resto)
            if v is not None:
                voce[chiave] = v
        s = re.search(r"DC \d+ (Reflex|Fortitude|Will)", resto)
        if s:
            voce["ts"] = s.group(1).lower()
        out.append(voce)
    return out


def trappole_pf1e(prd_dir: Path) -> list[dict]:
    viste: dict[str, dict] = {}
    for f in sorted(glob.glob(str(prd_dir / "book-*.db"))):
        c = sqlite3.connect(f)
        libro = Path(f).name[5:-3]
        for nome, cr, tipo, perc, disab, trig, reset, eff in c.execute(
            "select s.name, t.cr, t.trap_type, t.perception, t.disable_device, t.trigger, t.reset, t.effect "
            "from trap_details t join sections s on s.section_id = t.section_id"):
            chiave = nome.lower()
            if chiave in viste:
                continue
            voce = {"nome": nome.strip(), "cr": cr, "tipo": tipo or "", "libro": libro}
            if trig:
                voce["innesco"] = trig
            if reset:
                voce["ripristino"] = reset
            for k, v in (("cerca_cd", perc), ("disattiva_cd", disab)):
                m = re.search(r"(\d+)", v or "")
                if m:
                    voce[k] = int(m.group(1))
            e = eff or ""
            m = re.search(r"Atk \+(\d+)", e)
            if m:
                voce["attacco"] = int(m.group(1))
            m = re.search(r"DC (\d+) (Reflex|Fortitude|Will)", e)
            if m:
                voce["cd_ts"], voce["ts"] = int(m.group(1)), m.group(2).lower()
            viste[chiave] = voce
    return sorted(viste.values(), key=lambda v: (str(v["cr"]).zfill(3), v["nome"].lower()))


def _toml(voci: list[dict], titolo: str, fonte: str, con_libro: bool) -> str:
    def val(v):
        return str(v) if isinstance(v, int) else '"' + str(v).replace("\\", "\\\\").replace('"', '\\"') + '"'
    righe = [f"# {titolo}", "#", f"# GENERATO da plans/esperimenti/r292-trappole/estrai_trappole.py da {fonte}",
             "# (Open Game Content, OGL 1.0a). Non si corregge a mano. Solo nome, CR, tipo, innesco, ripristino e",
             "# numeri; nessuna descrizione né dado di danno (R-292, lotto 3).", ""]
    for v in voci:
        righe.append("[[trappole]]")
        for k, x in v.items():
            if k == "libro" and not con_libro:
                continue
            righe.append(f"{k} = {val(x)}")
        righe.append("")
    return "\n".join(righe)


def main(argv: list[str]) -> int:
    pos = [a for a in argv if not a.startswith("--")]
    if len(pos) != 2:
        print(__doc__)
        return 2
    t35 = trappole_35(Path(pos[0]))
    tpf = trappole_pf1e(Path(pos[1]))
    print(f"3.5: {len(t35)} trappole · PF1e: {len(tpf)} trappole")
    f35 = ROOT / "sistemi/dnd35/dati/trappole.toml"
    fpf = ROOT / "sistemi/pf1e/dati/trappole.toml"
    s35 = _toml(t35, "sistemi/dnd35/dati/trappole.toml — le trappole d'esempio dell'SRD 3.5", f"SRD 3.5, Traps ({SRD})", False)
    spf = _toml(tpf, "sistemi/pf1e/dati/trappole.toml — le trappole del PRD PF1e", f"PRD PF1e, tutti i libri ({PRD})", True)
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
