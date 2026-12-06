#!/usr/bin/env python3
"""indice_prompt.py — l'indice dei prompt media della campagna (ADR-0172).

Perché esiste
  I prompt per immagini, video e musica stanno in un albero:
  `campaign/ai-media-prompts/archi/ARCnn-<slug>/` (uno per arco),
  `campaign/ai-media-prompts/personaggi/`, più i file elencati in
  `registro-esterni.json`, che restano accanto agli script che li leggono.
  Ogni .md dell'albero dichiara in un front matter YAML (chiave `prompt_media:`)
  di che cosa parla: ambito, arco, cartella, rimando, tipi, motori, stadio,
  conteggi. Questo script legge quei dati, genera `INDICE.md` e controlla che
  l'albero e i suoi puntatori non si sfaldino.

Uso
  python3 scripts/indice_prompt.py [--scrivi]     scrive INDICE.md (default)
  python3 scripts/indice_prompt.py --check        esce 1 su ogni problema
  python3 scripts/indice_prompt.py --cerca TERMINE   id, titoli e testo
  (--radice DIR per provare su una cartella finta)

Che cosa boccia --check, una riga per problema, con il file
  - INDICE.md assente o non aggiornato;
  - front matter mancante, YAML rotto, campo obbligatorio assente o valore non ammesso;
  - `cartella` o `rimando` che non esistono; un `rimando` senza un link verso
    `campaign/ai-media-prompts/` (null ammesso solo con `motivo_senza_rimando`);
  - id non nella forma `v-arcNN-…` / `m-arcNN-…` o ripetuto; `fonte` che non esiste;
  - un file del registro che non esiste;
  - un `*/[Ii]mmagini/PROMPT-*.md` del repo che non è nel registro.

Dipendenze: PyYAML, già in requirements.txt.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
ALBERO = "campaign/ai-media-prompts"
ESCLUSI = {"LEGGIMI.md", "INDICE.md"}
AMBITI = ("arco", "personaggi", "stand-alone")
STADI = ("bozza", "pronto", "provato")
TIPI = ("immagine", "video", "musica", "note-musica")
OBBLIGATORI = ("ambito", "arco", "cartella", "rimando", "tipi", "motori", "stadio")
RE_ID = re.compile(r"^(?P<k>[vm])-arc(?P<n>\d\d)[a-z]?-[a-z0-9]+(-[a-z0-9]+)*$")
RE_ARCO = re.compile(r"^ARC(\d\d)$")
RE_PROMPT_IMG = re.compile(r"^PROMPT-.*\.md$")
SALTA = {".git", "node_modules", "__pycache__", ".venv", "venv"}


@dataclass
class Voce:
    file: str                      # percorso dalla radice, con "/"
    meta: dict
    titolo: str = ""
    esterno: bool = False
    errori: list = field(default_factory=list)

    @property
    def ambito(self) -> str: return self.meta.get("ambito", "")
    @property
    def arco(self) -> str: return str(self.meta.get("arco", ""))
    @property
    def ids(self) -> list: return list(self.meta.get("id") or [])

    def conta(self) -> tuple[int, int, int]:
        """(immagini, video, musica): dai campi, o dagli id dove i campi mancano."""
        img = int(self.meta.get("immagini") or 0)
        vid = self.meta.get("video")
        if vid is None:
            vid = sum(1 for i in self.ids if i.startswith("v-"))
        mus = sum(1 for i in self.ids if i.startswith("m-"))
        return img, int(vid), mus


def _link(percorso: str) -> str:
    return percorso.replace(" ", "%20").replace("(", "%28").replace(")", "%29")


def _relativo(da_dir: str, a: str) -> str:
    rel = os.path.relpath(a, da_dir or ".").replace(os.sep, "/")
    return _link(rel + "/" if a.endswith("/") else rel)


def _front_matter(testo: str):
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n", testo, re.S)
    return m


def _titolo(testo: str) -> str:
    corpo = _front_matter(testo)
    corpo = testo[corpo.end():] if corpo else testo
    for riga in corpo.splitlines():
        if riga.startswith("# "):
            return riga[2:].strip()
    return ""


def _validi(meta: dict, errore, base: Path, cartella_ok: bool = True) -> None:
    """Controlla i campi comuni a front matter e registro; `errore(msg)` per ogni problema."""
    for c in OBBLIGATORI:
        if c not in meta:
            errore(f"campo obbligatorio `{c}` assente")
    if meta.get("ambito") not in AMBITI and "ambito" in meta:
        errore(f"campo `ambito`: «{meta['ambito']}» non ammesso ({'|'.join(AMBITI)})")
    if meta.get("stadio") not in STADI and "stadio" in meta:
        errore(f"campo `stadio`: «{meta['stadio']}» non ammesso ({'|'.join(STADI)})")
    for c, ammessi in (("tipi", TIPI), ("motori", None)):
        if c not in meta:
            continue
        v = meta[c]
        if not isinstance(v, list) or not v or not all(isinstance(x, str) and x for x in v):
            errore(f"campo `{c}`: serve una lista non vuota di stringhe")
        elif ammessi:
            for x in v:
                if x not in ammessi:
                    errore(f"campo `{c}`: «{x}» non ammesso ({'|'.join(ammessi)})")
    arco = meta.get("arco")
    if "arco" in meta and (not isinstance(arco, str) or not arco):
        errore("campo `arco`: serve una stringa")
    elif meta.get("ambito") == "arco" and not RE_ARCO.match(str(arco)):
        errore(f"campo `arco`: «{arco}» non è nella forma ARCnn")
    for c in ("immagini", "video"):
        if meta.get(c) is not None and (not isinstance(meta[c], int) or isinstance(meta[c], bool) or meta[c] < 0):
            errore(f"campo `{c}`: serve un intero >= 0")
    cart = meta.get("cartella")
    if "cartella" in meta and cartella_ok:
        if not isinstance(cart, str) or not (base / cart).is_dir():
            errore(f"campo `cartella`: «{cart}» non esiste")
    if "rimando" in meta:
        rim = meta["rimando"]
        if rim is None:
            if not meta.get("motivo_senza_rimando"):
                errore("campo `rimando` null senza `motivo_senza_rimando`")
        elif not isinstance(rim, str) or not (base / rim).is_file():
            errore(f"campo `rimando`: «{rim}» non esiste")
        else:
            testo = (base / rim).read_text(encoding="utf-8", errors="replace")
            if ALBERO not in testo.replace("%20", " "):
                errore(f"campo `rimando`: «{rim}» non contiene un link verso {ALBERO}/")
    ids = meta.get("id")
    if ids is not None:
        if not isinstance(ids, list):
            errore("campo `id`: serve una lista")
        else:
            for i in ids:
                m = RE_ID.match(str(i))
                if not m:
                    errore(f"campo `id`: «{i}» non è nella forma v-arcNN-… o m-arcNN-…")
                elif RE_ARCO.match(str(arco)) and m["n"] != RE_ARCO.match(str(arco)).group(1):
                    errore(f"campo `id`: «{i}» non è dell'arco {arco}")


def leggi_albero(radice: Path) -> tuple[list, list]:
    """(voci, problemi): voci dell'albero e del registro; problemi = (file, messaggio)."""
    voci: list[Voce] = []
    problemi: list[tuple[str, str]] = []
    base = radice / ALBERO
    for p in sorted(base.rglob("*.md")) if base.is_dir() else []:
        if p.name in ESCLUSI:
            continue
        rel = p.relative_to(radice).as_posix()
        testo = p.read_text(encoding="utf-8")
        m = _front_matter(testo)
        if not m:
            problemi.append((rel, "front matter assente"))
            continue
        try:
            dati = yaml.safe_load(m.group(1))
        except yaml.YAMLError as e:
            problemi.append((rel, f"front matter: YAML non valido ({str(e).splitlines()[0]})"))
            continue
        meta = dati.get("prompt_media") if isinstance(dati, dict) else None
        if not isinstance(meta, dict):
            problemi.append((rel, "front matter senza la chiave `prompt_media`"))
            continue
        voce = Voce(rel, meta, _titolo(testo))
        _validi(meta, lambda msg, r=rel: problemi.append((r, msg)), radice)
        fonte = meta.get("fonte")
        if fonte and not (p.parent / fonte).is_file():
            problemi.append((rel, f"campo `fonte`: «{fonte}» non esiste"))
        voci.append(voce)
    reg = base / "registro-esterni.json"
    regrel = reg.relative_to(radice).as_posix()
    if reg.is_file():
        try:
            elenco = json.loads(reg.read_text(encoding="utf-8")).get("file", [])
        except (json.JSONDecodeError, AttributeError) as e:
            problemi.append((regrel, f"JSON non valido ({e})"))
            elenco = []
        for v in elenco:
            perc = v.get("percorso", "")
            if not perc or not (radice / perc).is_file():
                problemi.append((regrel, f"il file «{perc}» non esiste"))
                continue
            if not v.get("perche_fuori"):
                problemi.append((regrel, f"{perc}: manca `perche_fuori`"))
            _validi(v, lambda msg, r=perc: problemi.append((regrel, f"{r}: {msg}")), radice)
            titolo = _titolo((radice / perc).read_text(encoding="utf-8", errors="replace"))
            voci.append(Voce(perc, v, titolo, esterno=True))
    else:
        problemi.append((regrel, "il registro non esiste"))
    visti: dict[str, str] = {}
    for v in voci:
        for i in v.ids:
            if i in visti:
                problemi.append((v.file, f"id «{i}» duplicato (già in {visti[i]})"))
            visti[i] = v.file
    registrati = {v.file for v in voci if v.esterno}
    for perc in prompt_immagini_nel_repo(radice):
        if perc not in registrati:
            problemi.append((perc, f"PROMPT-*.md in una cartella immagini che non è nel registro ({regrel})"))
    return voci, problemi


def prompt_immagini_nel_repo(radice: Path) -> list:
    trovati = []
    for dirpath, dirnames, nomi in os.walk(radice):
        dirnames[:] = sorted(d for d in dirnames if d not in SALTA)
        if os.path.basename(dirpath) in ("Immagini", "immagini"):
            trovati += [(Path(dirpath) / n).relative_to(radice).as_posix()
                        for n in sorted(nomi) if RE_PROMPT_IMG.match(n)]
    return sorted(trovati)


def _riga_tabella(voce: Voce, dir_indice: str) -> str:
    img, vid, mus = voce.conta()
    nome = Path(voce.file).name + (" (fuori albero)" if voce.esterno else "")
    link = f"[{nome}]({_relativo(dir_indice, voce.file)})"
    titolo = (voce.titolo or "").replace("|", "\\|")
    ids = ", ".join(f"`{i}`" for i in voce.ids)
    return (f"| {link} | {titolo} | {', '.join(voce.meta['tipi'])} | {', '.join(voce.meta['motori'])} "
            f"| {voce.meta['stadio']} | {img} | {vid} | {mus} | {ids} |")


def _chiave_voce(v: Voce):
    return (v.esterno, v.file)


def genera(voci: list) -> str:
    d = ALBERO
    L = ["# Indice dei prompt media", "",
         "<!-- generato da scripts/indice_prompt.py, non si modifica a mano: "
         "per rigenerarlo `python3 scripts/indice_prompt.py` -->", "",
         "Questo indice è **generato da `scripts/indice_prompt.py`**: non si modifica a mano. "
         "La fonte è il front matter `prompt_media` di ogni file dell'albero e il "
         "[registro dei file esterni](registro-esterni.json). Come si usano i prompt: "
         "[LEGGIMI](LEGGIMI.md).", ""]
    testa = "| File | Titolo | Tipi | Motori | Stadio | Immagini | Video | Musica | Id |\n|---|---|---|---|---|---|---|---|---|"

    def sezione(titolo: str, gruppo: list, cartella: str | None):
        L.append(f"## {titolo}")
        L.append("")
        if cartella:
            L.append(f"Cartella: [{cartella}]({_relativo(d, cartella)})")
            L.append("")
        L.append(testa)
        for v in sorted(gruppo, key=_chiave_voce):
            L.append(_riga_tabella(v, d))
        L.append("")

    archi = sorted({v.arco for v in voci if v.ambito == "arco"})
    for a in archi:
        gr = [v for v in voci if v.ambito == "arco" and v.arco == a]
        sezione(a, gr, gr[0].meta.get("cartella"))
    gr = [v for v in voci if v.ambito == "personaggi"]
    if gr:
        sezione("Personaggi", gr, None)
    gr = [v for v in voci if v.ambito == "stand-alone"]
    if gr:
        sezione("Stand-alone", gr, None)

    def incrocio(titolo: str, chiavi_ordinate: list, selettore):
        L.append(f"## {titolo}")
        L.append("")
        L.append("| Valore | File | Dove |\n|---|---|---|")
        for k in chiavi_ordinate:
            gr = sorted((v for v in voci if k in selettore(v)), key=_chiave_voce)
            dove = ", ".join(sorted({_dove(v) for v in gr}))
            L.append(f"| {k} | {len(gr)} | {dove} |")
        L.append("")

    incrocio("Per tipo", sorted({t for v in voci for t in v.meta["tipi"]}), lambda v: v.meta["tipi"])
    incrocio("Per motore", sorted({m for v in voci for m in v.meta["motori"]}), lambda v: v.meta["motori"])
    incrocio("Per stadio", [s for s in STADI if any(v.meta["stadio"] == s for v in voci)],
             lambda v: [v.meta["stadio"]])

    tot = [sum(x) for x in zip(*(v.conta() for v in voci))] if voci else [0, 0, 0]
    L.append("## Totali")
    L.append("")
    L.append(f"{len(voci)} file ({sum(1 for v in voci if v.esterno)} fuori dall'albero), "
             f"{tot[0]} immagini, {tot[1]} video, {tot[2]} brani musicali.")
    L.append("")
    L.append("## Id")
    L.append("")
    L.append("| Id | File |\n|---|---|")
    for i, v in sorted(((i, v) for v in voci for i in v.ids)):
        L.append(f"| `{i}` | [{Path(v.file).name}]({_relativo(d, v.file)}) |")
    L.append("")
    return "\n".join(L)


def _dove(v: Voce) -> str:
    return v.arco if v.ambito == "arco" else (v.ambito if v.ambito != "stand-alone" else f"stand-alone ({v.arco})")


def cerca(radice: Path, voci: list, termine: str) -> list:
    t = termine.lower()
    out = []
    for v in sorted(voci, key=lambda v: v.file):
        testo = (radice / v.file).read_text(encoding="utf-8", errors="replace")
        for n, riga in enumerate(testo.splitlines(), 1):
            if t in riga.lower():
                out.append(f"{v.file}:{n}: {riga.strip()}")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Indice dei prompt media (ADR-0172).")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--scrivi", action="store_true", help="scrive INDICE.md (default)")
    g.add_argument("--check", action="store_true", help="esce 1 se l'indice o i front matter non vanno")
    g.add_argument("--cerca", metavar="TERMINE", help="cerca in id, titoli e testo dell'albero e del registro")
    ap.add_argument("--radice", default=str(ROOT), help="radice del repo (per le prove)")
    a = ap.parse_args(argv)
    radice = Path(a.radice)
    voci, problemi = leggi_albero(radice)
    indice = radice / ALBERO / "INDICE.md"
    if a.cerca:
        righe = cerca(radice, voci, a.cerca)
        print("\n".join(righe))
        return 0 if righe else 1
    if a.check:
        if not problemi:
            nuovo = genera(voci)
            if not indice.is_file():
                problemi.append((f"{ALBERO}/INDICE.md", "INDICE.md non esiste: `python3 scripts/indice_prompt.py`"))
            elif indice.read_text(encoding="utf-8") != nuovo:
                problemi.append((f"{ALBERO}/INDICE.md",
                                 "INDICE.md non è aggiornato: `python3 scripts/indice_prompt.py`"))
        for f, msg in problemi:
            print(f"{f}: {msg}")
        if problemi:
            return 1
        print(f"indice_prompt: {len(voci)} file, front matter e rimandi a posto, INDICE.md aggiornato")
        return 0
    if problemi:
        for f, msg in problemi:
            print(f"{f}: {msg}", file=sys.stderr)
        print("INDICE.md non scritto: correggi i problemi sopra.", file=sys.stderr)
        return 1
    indice.write_text(genera(voci), encoding="utf-8")
    print(f"scritto {indice.relative_to(radice).as_posix()}: {len(voci)} file")
    return 0


if __name__ == "__main__":
    sys.exit(main())
