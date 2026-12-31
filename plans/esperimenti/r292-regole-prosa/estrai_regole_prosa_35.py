#!/usr/bin/env python3
"""R-292 lotto 20: le regole di combattimento e di magia scritte in prosa, come nomi e numeri.

Uso: estrai_regole_prosa_35.py SRD35_DIR [--scrivi] [--check]
  SRD35_DIR  la cache di olimot/srd-v3.5-md (basic-rules-and-legal/combat-ii-...md e spells/magic-overview.md)

Il tipo d'azione si legge solo nel primo capoverso della sezione e resta vuoto se quel capoverso non lo dice
(Disarm, Grapple e altri). Dal capitolo «Special Attacks» di Combat II, per ognuno dei 13 attacchi speciali (i 12 della tabella
del capitolo più Mounted Combat): il tipo di azione, se il testo dice che l'attacco provoca un attacco di opportunità (`testo_cita_aoo`: è la presenza della frase nel testo, non un giudizio sulla regola) e i
modificatori numerici che il testo cita, nell'ordine. Dal «Magic Overview»: le tre portate standard con
base e incremento per livello, i tipi di durata, i tipi di bersaglio e i tempi di lancio. Nessuna frase
dell'SRD è copiata (ADR-0126: solo nomi e numeri): i modificatori sono numeri, il resto sono etichette.
Con --check esce 1 se il toml su disco non è quello che l'estrattore produce.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRD = "olimot/srd-v3.5-md@c7f30a0c"
OUT = ROOT / "sistemi" / "dnd35" / "dati" / "regole_prosa.toml"
ATTACCHI_ATTESI = 13
AZIONI = ("full-round", "standard", "move", "free", "swift", "immediate")


def _pulisci(t: str) -> str:
    t = html.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\u2013", "-").replace("\u2212", "-").replace("\u2019", "'")
    return re.sub(r"\s+", " ", t)


def attacchi(testo: str) -> list[dict]:
    testo = testo.split("\n## Special Attacks", 1)[1]
    testo = re.split(r"\n## ", testo, maxsplit=1)[0]
    out = []
    for blocco in re.split(r"^### ", testo, flags=re.M)[1:]:
        nome, _, corpo = blocco.partition("\n")
        primo = _pulisci(corpo.strip().split("\n\n", 1)[0])
        corpo = _pulisci(corpo)
        # il tipo d'azione si legge solo nel primo capoverso: più avanti compaiono azioni di altre manovre
        # un capoverso che comincia con un'etichetta in grassetto è una regola a sé (Mounted Combat), non la frase sull'attacco
        azione = "" if primo.startswith("**") else next(
            (m.group(1) for m in re.finditer(r"\b(full-round|standard|move|free|swift|immediate) action", primo)), "")
        provoca = bool(re.search(r"provokes? an attack of opportunity", corpo))
        # «you don't take the -4 penalty» nega il modificatore: non è un numero della regola
        senza_negati = re.sub(r"\b(?:don't|do not|doesn't) take the [+-]\d+", " ", corpo)
        modificatori = re.findall(r"(?<![\w.])([+-]\d+)(?!\d*\s*(?:feet|ft))", senza_negati)
        out.append({"nome": nome.strip(), "azione": azione, "testo_cita_aoo": provoca, "modificatori": modificatori})
    return out


def magia(testo: str) -> dict:
    t = _pulisci(testo)
    t = t.replace("*", "")
    portate = {}
    for nome in ("Close", "Medium", "Long"):
        m = re.search(rf"{nome}: The spell reaches as far as (\d+) feet", t)
        if not m:
            raise ValueError(f"portata {nome}: frase non trovata")
        base = int(m.group(1))
        resto = t[m.end():m.end() + 140]
        m2 = re.match(r"(?: away from you)?\. The maximum range increases by (\d+) feet for every two full caster levels", resto)
        m3 = re.match(r" \+ (\d+) feet per caster level", resto)
        if not (m2 or m3):
            raise ValueError(f"portata {nome}: incremento per livello non trovato")
        inc, ogni = (int(m2.group(1)), 2) if m2 else (int(m3.group(1)), 1)
        portate[nome.lower()] = {"base_piedi": base, "piedi_per_incremento": inc, "livelli_per_incremento": ogni}
    durata = re.findall(r"\*\*([^*:]+):\*\*", testo.split("### Duration", 1)[1].split("### Saving Throw", 1)[0])
    bersagli = re.findall(r"\*\*([^*:]+):\*\*", testo.split("### Aiming a Spell", 1)[1].split("### Duration", 1)[0])
    # solo la sezione «Casting Time»: «1 round» e «1 minute» compaiono anche nelle durate
    ct = _pulisci(testo.split("### Casting Time", 1)[1].split("### Range", 1)[0]) if "### Casting Time" in testo else ""
    tempi = {"standard": "1 standard action" in ct, "round": "1 round" in ct, "minute": "1 minute" in ct, "free": "1 free action" in ct}
    return {"portate": portate, "durate": [d.strip() for d in durata], "bersagli": [b.strip() for b in bersagli],
            "tempi_di_lancio": [k for k, v in tempi.items() if v]}


def leggi(srd: Path) -> dict:
    c2 = (srd / "basic-rules-and-legal" / "combat-ii-movement-modifiers-and-special-actions.md").read_text(encoding="utf-8")
    mo = (srd / "spells" / "magic-overview.md").read_text(encoding="utf-8")
    return {"attacchi": attacchi(c2), "magia": magia(mo)}


def riscontro(d: dict) -> list[str]:
    err = []
    if len(d["attacchi"]) != ATTACCHI_ATTESI:
        err.append(f"attacchi speciali: {len(d['attacchi'])} trovati, {ATTACCHI_ATTESI} attesi")
    if set(d["magia"]["portate"]) != {"close", "medium", "long"}:
        err.append("portate: mancano close, medium o long")
    if not {"Instantaneous", "Permanent", "Concentration"} <= set(d["magia"]["durate"]):
        err.append("durate: mancano Instantaneous, Permanent o Concentration")
    return err


def _j(s) -> str:
    import json
    return json.dumps(s, ensure_ascii=False)


def testo(d: dict) -> str:
    r = ["# sistemi/dnd35/dati/regole_prosa.toml — generato da plans/esperimenti/r292-regole-prosa/estrai_regole_prosa_35.py",
         f"# da SRD 3.5, {SRD} (Open Game Content, OGL 1.0a). Non si corregge a mano.",
         "# Solo nomi e numeri: tipo d'azione, attacco di opportunità e modificatori citati dal testo (R-292, lotto 20).",
         "# `modificatori` sono le menzioni numeriche in ordine, non regole distinte: lo stesso valore può comparire due volte.",
         "# `testo_cita_aoo` è la presenza della frase affermativa nel testo, non un giudizio sulla regola.",
         "# `durate` e `bersagli` sono le etichette in grassetto delle sezioni Duration e Aiming a Spell, non tipi in senso stretto.", ""]
    for a in d["attacchi"]:
        r += ["[[attacchi_speciali]]", f"nome = {_j(a['nome'])}", f"azione = {_j(a['azione'])}",
              f"testo_cita_aoo = {str(a['testo_cita_aoo']).lower()}", f"modificatori = {_j(a['modificatori'])}", ""]
    for nome, p in d["magia"]["portate"].items():
        r += [f"[portate.{nome}]", f"base_piedi = {p['base_piedi']}", f"piedi_per_incremento = {p['piedi_per_incremento']}",
              f"livelli_per_incremento = {p['livelli_per_incremento']}", ""]
    r += ["[magia]", f"durate = {_j(d['magia']['durate'])}", f"bersagli = {_j(d['magia']['bersagli'])}",
          f"tempi_di_lancio = {_j(d['magia']['tempi_di_lancio'])}", ""]
    return "\n".join(r)


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    d = leggi(Path(args[0]))
    err = riscontro(d)
    for e in err:
        print("ERRORE:", e)
    print(f"{len(d['attacchi'])} attacchi speciali, {len(d['magia']['portate'])} portate, {len(d['magia']['durate'])} durate, {len(d['magia']['bersagli'])} bersagli")
    if err:
        return 1
    t = testo(d)
    if "--scrivi" in argv:
        OUT.write_text(t, encoding="utf-8")
    if "--check" in argv and (not OUT.exists() or OUT.read_text(encoding="utf-8") != t):
        print("ERRORE: regole_prosa.toml non è quello che l'estrattore produce")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
