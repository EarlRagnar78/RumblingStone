#!/usr/bin/env python3
"""riscontri.py — le fonti riga per riga dei nomi oltre l'SRD (R-402, R-403, R-404).

Una riga con la sola copia di D&D Tools (dnd.arkalseif.info) è una «fonte secondaria,
da confermare». La conferma una seconda fonte: PCGen, l'indice di Crystal Keep o
l'errata ufficiale, con il manuale e la pagina che scrivono. Qui si cercano le
citazioni nei PDF e si scrivono in `riscontri_nomi.toml`: solo nome, manuale e pagina.

Uso (i PDF non sono nel repo; `pdftotext` di poppler):
  python3 -I riscontri.py CARTELLA_INDICI CARTELLA_ERRATA [--check]
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import tomllib
import unicodedata
import zipfile
from pathlib import Path

QUI = Path(__file__).resolve().parent
ROOT = QUI.parents[2]
DATI = ROOT / "sistemi" / "dnd35" / "dati"
ESCE = QUI / "riscontri_nomi.toml"
DA_CONFERMARE = "fonte secondaria, da confermare"
#: le tabelle che hanno righe da riscontrare: file del repo, tabella, chiave di uscita
TABELLE = (("liste_incantesimi_nomi.toml", "voci_nomi", "incantesimi"),
           ("classi_nomi.toml", "classi_nomi", "classi"),
           ("talenti_nomi.toml", "talenti_nomi", "talenti"))


def fonte(da: str, manuale: str, pagina: "int | None") -> dict:
    """Una fonte di una riga: la pagina c'è, o la sua assenza è dichiarata."""
    return {"da": da, "manuale": manuale, **({"pagina": pagina} if pagina else {"pagina_assente": True})}


def stato(fonti: "list[dict]") -> str:
    return "confermata" if len({f["da"] for f in fonti}) > 1 else DA_CONFERMARE


def toml_fonti(fonti: "list[dict]") -> str:
    def v(x):
        return "true" if x is True else json.dumps(x, ensure_ascii=False)
    return "[" + ", ".join("{ " + ", ".join(f"{k} = {v(x)}" for k, x in f.items()) + " }" for f in fonti) + "]"


def carica() -> dict:
    return tomllib.loads(ESCE.read_text(encoding="utf-8")) if ESCE.exists() else {}


def _nome(nome: str) -> str:
    return r"\s+".join(map(re.escape, nome.replace("’", "'").split()))


def cerca_incantesimo(nome: str, testo: str) -> "list[tuple[str, int]]":
    """«Citygate(DR317 p35)»: il nome intero subito prima di manuale e pagina."""
    rx = rf"(?<![A-Za-z] )(?<![A-Za-z]){_nome(nome)}\s*\(([A-Z][A-Za-z0-9]{{1,6}})\s*p(\d+)\)"
    return sorted({(m.group(1), int(m.group(2))) for m in re.finditer(rx, testo.replace("’", "'"))})


def cerca_classe(nome: str, testo: str) -> "list[tuple[str, int]]":
    """Nella prima colonna dell'indice delle classi: nome, descrizione fra parentesi, «(RoD p111)»."""
    nome = re.sub(r"\s*\([^)]*\)$", "", nome)
    rx = (rf"(?m)^[ \t]*{_nome(nome)}\s*(?:\((?!p\.)(?:[^()]|\([^()]*\)){{0,250}}\)\s*)?"
          r"\(([A-Z][A-Za-z0-9]{1,6})\s*p(\d+)\)")
    return sorted({(m.group(1), int(m.group(2))) for m in re.finditer(rx, testo.replace("’", "'"), re.I)})


def chiave_nome(nome: str) -> str:
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode().lower())


def indice_talenti(testo: str) -> "dict[str, list[tuple[str, int]]]":
    """Le prime due colonne dell'indice dei talenti. Una voce è il nome al rientro k-1, le
    eventuali righe di seguito e il «[Tipo]» al rientro k (le tabelle per razza rientrano
    di più); poi «(PH2 p80)». Le righe più rientrate sono dell'altra colonna."""
    righe = testo.splitlines()
    rientro = [len(r) - len(r.lstrip()) for r in righe]
    voci: list = []          # (riga del nome, nome)
    for i, riga in enumerate(righe):
        if not riga.lstrip().startswith("["):
            continue
        k, seguito = rientro[i], []
        for j in range(i - 1, max(i - 12, -1), -1):
            pezzo = re.split(r"\s{2,}", righe[j].strip())[0]
            if not pezzo or rientro[j] > k:
                continue
            if rientro[j] == k and pezzo[0] not in "([":
                seguito.insert(0, pezzo)
                continue
            if rientro[j] == k - 1 and pezzo[0].isupper():
                voci.append((j, " ".join([pezzo, *seguito])))
            break
    out: dict = {}
    for n, (inizio, nome) in enumerate(voci):
        fine = voci[n + 1][0] if n + 1 < len(voci) else len(righe)
        for m in re.finditer(r"\(([A-Z][A-Za-z0-9]{1,6})\s*p(\d+)\)", "\n".join(righe[inizio:min(fine, inizio + 16)])):
            lista = out.setdefault(chiave_nome(nome), [])
            if (m.group(1), int(m.group(2))) not in lista:
                lista.append((m.group(1), int(m.group(2))))
    return out


def cerca_errata(nome: str, testo: str) -> "list[int]":
    """«Page 158: Venomfire Spell» in un'errata ufficiale."""
    rx = rf"(?mi)^\s*Page\s+(\d+):\s*{_nome(nome)}\s+Spell\s*$"
    return sorted({int(m.group(1)) for m in re.finditer(rx, testo.replace("’", "'"))})


def stesso_manuale(sigla: str, manuale: str) -> bool:
    """La sigla dell'indice può indicare quel manuale: le sue lettere vi compaiono in ordine,
    dalla prima. Una sigla della rivista (DRnnn) è la prima stampa di un nome ripreso dopo."""
    if re.fullmatch(r"DR\d+", sigla):
        return True
    pieno = iter(re.sub(r"[^a-z]", "", manuale.lower()))
    lettere = sigla.lower()
    return re.sub(r"[^a-z]", "", manuale.lower()).startswith(lettere[:1]) and all(x in pieno for x in lettere)


def _pdf(file: Path, *opzioni: str) -> str:
    r = subprocess.run(["pdftotext", *opzioni, str(file), "-"], capture_output=True, check=True)
    return r.stdout.decode("utf-8", errors="replace")


def _dubbie(file: str, tabella: str) -> "dict[str, list[str]]":
    """I nomi di una tabella che hanno, di loro, la sola copia del sito, coi manuali del sito."""
    f = DATI / file
    if not f.exists():
        return {}
    voci = tomllib.loads(f.read_text(encoding="utf-8"))[tabella]
    return {n: [x["manuale"] for x in v.get("fonti", []) if x["da"] == "arkalseif"] for n, v in sorted(voci.items())
            if {x["da"] for x in v.get("fonti", [])} <= {"arkalseif", "indice-crystal-keep", "errata"}}


def raccogli(indici: Path, errata: Path) -> "dict[str, dict]":
    testi = {f.name: _pdf(f, "-layout") for f in sorted(indici.glob("*Classes*.pdf"))}
    colonne = [_pdf(f, "-layout", "-x", "0", "-y", "0", "-W", "125", "-H", "1000")
               for f in sorted(indici.glob("*Classes*.pdf"))]
    with tempfile.TemporaryDirectory() as t:
        totale = 0
        for z in sorted(errata.glob("*.zip")):
            with zipfile.ZipFile(z) as arch:
                for n in arch.namelist():
                    if n.lower().endswith(".pdf") and "errata" in n.lower():
                        totale += arch.getinfo(n).file_size           # le errata sono pochi MB in tutto
                        if totale > 500_000_000:
                            raise SystemExit(f"{z.name}: le errata estratte superano 500 MB")
                        (Path(t) / Path(n).name).write_bytes(arch.read(n))
        err = [(f.stem, _pdf(f)) for f in sorted(Path(t).glob("*.pdf"))]
    talenti: dict = {}
    interi = [_pdf(f, "-layout") for f in sorted(indici.glob("*Feats*.pdf"))]
    for f in sorted(indici.glob("*Feats*.pdf")):
        talenti.update(indice_talenti(_pdf(f, "-layout", "-x", "0", "-y", "0", "-W", "215", "-H", "1000")))
    out: dict = {}
    for file, tabella, chiave in TABELLE:
        for nome, manuali in _dubbie(file, tabella).items():
            trovate: list = []
            if chiave == "incantesimi":
                for testo in testi.values():
                    trovate += [("indice-crystal-keep", m, p) for m, p in cerca_incantesimo(nome, testo)]
                for sigla, testo in err:
                    libro = re.sub(r"_?Errata.*$", "", sigla, flags=re.I)
                    trovate += [("errata", re.sub(r"(?<=[a-z])(?=[A-Z])", " ", libro), p)
                                for p in cerca_errata(nome, testo)]
            elif chiave == "talenti":
                refs = list(talenti.get(chiave_nome(nome), []))
                for testo in interi:          # e le liste in coda, «Nome(PGF p135)»
                    refs += cerca_incantesimo(nome, testo)
                trovate += [("indice-crystal-keep", m, p) for m, p in refs
                            if any(stesso_manuale(m, x) for x in manuali)]
            else:
                for testo in colonne:
                    trovate += [("indice-crystal-keep", m, p) for m, p in cerca_classe(nome, testo)
                                if any(stesso_manuale(m, x) for x in manuali)]
            if trovate:
                out.setdefault(chiave, {})[nome] = [fonte(*x) for x in sorted(set(trovate))]
    return out


def scrivi(dati: dict) -> str:
    righe = ["# riscontri_nomi.toml — seconde fonti dei nomi oltre l'SRD (R-402, R-403, R-404)",
             "# Generato da riscontri.py dagli indici di Crystal Keep e dalle errata ufficiali. Non si scrive a mano.",
             "# Solo nome, manuale e pagina; mai il testo (ADR-0126)."]
    for chiave in sorted(dati):
        righe += ["", f"[{chiave}]"]
        righe += [f"{json.dumps(n, ensure_ascii=False)} = {toml_fonti(f)}" for n, f in sorted(dati[chiave].items())]
    return "\n".join(righe) + "\n"


def main(argv: "list[str]") -> int:
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 2:
        print(__doc__)
        return 2
    testo = scrivi(raccogli(Path(args[0]), Path(args[1])))
    if "--check" in argv:
        ok = ESCE.exists() and ESCE.read_text(encoding="utf-8") == testo
        print("✓ aggiornato" if ok else "✗ da rigenerare")
        return 0 if ok else 1
    ESCE.write_text(testo, encoding="utf-8")
    print({k: len(v) for k, v in tomllib.loads(testo).items()})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
