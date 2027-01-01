#!/usr/bin/env python3
"""R-408: le varianti di classe di Unearthed Arcana come opzioni spente, nomi e numeri.

Uso: estrai_varianti_ua.py PCGEN_DIR [--scrivi] [--check]
  PCGEN_DIR  il clone di BahamutDragon/pcgen (sola lettura)
Senza --scrivi stampa i conti per gruppo; con --scrivi riscrive il toml; con --check esce 1 se il toml
su disco non è quello che l'estrattore produce.

Si leggono le righe `CATEGORY:ACF` e gli stili di combattimento del monaco di ua_abilities_class.lst.
Di ogni riga restano nome, classe, pagina, i nomi dei privilegi sostituiti (da TYPE) e di quelli
concessi col livello (da ABILITY). I testi (DESC) e le formule (BONUS) non si leggono nei dati.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
USCITA = ROOT / "sistemi" / "dnd35" / "dati" / "varianti_ua.toml"
SORGENTE = Path("data/35e/wizards_of_the_coast/supplement/unearthed_arcana/ua_abilities_class.lst")
PCGEN = "BahamutDragon/pcgen@d353e9b"
#: la scelta «di base» di PCGen, non una variante
BASE = {"Rage Choice ~ Rage", "Bard Variant ~ Regular Bard"}
MARCHE = {"ACF", "Internal", "RageChoice", "BardVariant", "Totem Barbarian", "MonkFightingStyle",
          "MonkFightingStyleAlt"}


def _parole(s: str) -> str:
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", s)


def voce(riga: str) -> "dict | None":
    """Una riga .lst → la variante, o None se la riga non ne è una."""
    campi = [c for c in riga.split("\t") if c.strip()]
    if not campi or riga.startswith("#"):
        return None
    nome, tag = campi[0].strip(), {}
    for c in campi[1:]:
        k, _, v = c.strip().partition(":")
        tag.setdefault(k, []).append(v)
    key = tag.get("KEY", [""])[0]
    tipo = tag.get("TYPE", [""])[0].split(".")
    stile = "MonkFightingStyleAlt" in tipo
    if not (stile or tag.get("CATEGORY") == ["ACF"]) or key in BASE:
        return None
    v: dict = {"nome": nome}
    spec = re.search(r"PREVARGTEQ:Wizard(\w+)LVL,1", riga)
    if stile:
        v["classe"], v["gruppo"] = "Monk", "stile di combattimento del monaco"
    elif spec:
        v["classe"], v["specialista"], v["gruppo"] = "Wizard", spec.group(1), "specialista mago"
    elif key.startswith("Totem Barbarian ~"):
        v["classe"], v["gruppo"] = "Barbarian", "totem del barbaro"
    elif key.startswith("Rage Choice ~"):
        v["classe"], v["gruppo"] = "Barbarian", "ira del barbaro"
    elif "BardVariant" in tipo:
        v["classe"], v["gruppo"] = "Bard", "variante del bardo"
    else:
        v["classe"], v["gruppo"] = key.split(" ~ ")[0], "privilegio alternativo"
    if pagina := re.search(r"\d+", tag.get("SOURCEPAGE", [""])[0]):
        v["pagina"] = int(pagina.group(0))
    classe = v["classe"]
    if sost := [_parole(t.removeprefix(classe)) for t in tipo if t.startswith(classe) and t not in MARCHE]:
        v["sostituisce"] = sost
    concede = []
    for a in tag.get("ABILITY", []):
        pezzi = a.split("|")[2:]
        nomi = [p for p in pezzi if not p.startswith(("PRE", "!PRE"))]
        livello = re.search(r"PREVARGTEQ:\w+LVL,(\d+)", a)
        for n in nomi:
            if n == key:
                continue
            concede.append({"nome": n.split(" ~ ")[-1], "livello": int(livello.group(1)) if livello else 1})
    if concede:
        v["concede"] = concede
    v["spenta"] = True
    return v


def varianti(pcgen: Path) -> list[dict]:
    righe = (pcgen / SORGENTE).read_text(encoding="utf-8", errors="replace").splitlines()
    return [v for r in righe if (v := voce(r))]


def _val(x) -> str:
    if isinstance(x, list) and x and isinstance(x[0], dict):
        return "[" + ", ".join("{ " + ", ".join(f"{k} = {_val(y)}" for k, y in d.items()) + " }" for d in x) + "]"
    return json.dumps(x, ensure_ascii=False)


def _toml(voci: list[dict]) -> str:
    testa = (
        "# sistemi/dnd35/dati/varianti_ua.toml — le varianti di classe di Unearthed Arcana, opzioni SPENTE\n#\n"
        "# GENERATO da plans/esperimenti/r408-varianti-ua/estrai_varianti_ua.py dai dati PCGen 3.5\n"
        f"# ({PCGEN}, ua_abilities_class.lst), letti in sola lettura. Non si corregge a mano.\n"
        "# Solo nomi e numeri (R-408): nessun testo. Nessuno strumento le applica a una scheda.\n"
        "# Limiti: le formule dei bonus non si estraggono; dove PCGen non scrive la pagina, manca.\n"
        "# Le varianti che sono classi intere (cloistered cleric, thug, …) stanno in classi_manuali.toml\n"
        "# e classi_nomi.toml e qui non si ripetono.\n"
    )
    blocchi = ["\n".join(["[[varianti_classe]]", *(f"{k} = {_val(x)}" for k, x in v.items())]) for v in voci]
    return testa + "\n" + "\n\n".join(blocchi) + "\n"


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    voci = varianti(Path(args[0]))
    testo = _toml(voci)
    conti = Counter(v["gruppo"] for v in voci)
    print(f"{len(voci)} varianti ({', '.join(f'{k} {n}' for k, n in conti.items())})")
    if "--scrivi" in argv:
        USCITA.write_text(testo, encoding="utf-8")
        print("scritto:", USCITA.relative_to(ROOT))
    if "--check" in argv:
        if not USCITA.exists() or USCITA.read_text(encoding="utf-8") != testo:
            print("ERRORE: diverso da quello dell'estrattore:", USCITA.relative_to(ROOT))
            return 1
        print("ok: il toml è quello che l'estrattore produce")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
