#!/usr/bin/env python3
"""motore_scheda.py — il motore di gioco di una scheda (ADR-0126, D-B-bis e D-B-ter, lotto 11).

Un solo parametro, `motore`, con quattro valori:

- `srd35`: solo ciò che sta nell'SRD 3.5;
- `dnd35`: SRD e manuali 3.5;
- `pf1e`: il Pathfinder 1e;
- `rumblingstone`: la variante della campagna. Ogni elemento vale se sta in uno
  dei tre sistemi, e il sistema che lo decide è il primo dell'ordine SRD →
  3.5 → PF1e dove l'elemento c'è (il «più forte per elemento intero» di D-B è
  questo ordine: la forza di un talento o di un incantesimo non si calcola).
  Un elemento che il sistema della scheda non ha è una forma ibrida: passa solo
  se sta in `sistemi/rumblingstone/ibride.toml`.

Con un motore vincolato un elemento di un altro sistema è una violazione
`motore.fuori`; nella variante una forma ibrida non registrata è
`ibrida.non_dichiarata`. Coperti in questo lotto: i talenti e gli incantesimi
scritti per livello. Classi, oggetti e capacità speciali non hanno ancora il
loro sistema d'origine nei dati: non si giudicano e non si dichiarano coperti.

Sola lettura. Lo strumento che lo usa è `verifica_scheda.py --motore`.
"""
from __future__ import annotations

import sys
import tomllib
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

MOTORI = ("srd35", "dnd35", "pf1e", "rumblingstone")
#: l'ordine in cui la variante cerca l'elemento (SRD → 3.5 → PF1e)
ORDINE = ("srd35", "dnd35", "pf1e")
REGISTRO = Path("sistemi") / "rumblingstone" / "ibride.toml"
#: i sistemi in cui una scheda di quel sistema è «in casa»
IN_CASA = {"dnd35": {"srd35", "dnd35"}, "pf1e": {"pf1e"}}
CAMPI_IBRIDA = ("elemento", "tipo", "origine", "scheda", "fonte", "data")


class ErroreMotore(RuntimeError):
    """Il registro delle ibride non si legge, o una voce è incompleta."""


def _norma(nome: str) -> str:
    import lessico_regole as LR
    return LR.norma(nome)


@lru_cache(maxsize=4)
def _registro(root: Path) -> frozenset:
    f = root / REGISTRO
    if not f.exists():
        return frozenset()
    try:
        voci = tomllib.loads(f.read_text(encoding="utf-8")).get("ibrida", [])
    except tomllib.TOMLDecodeError as e:
        raise ErroreMotore(f"{REGISTRO}: TOML non valido ({e})") from e
    out = set()
    for i, v in enumerate(voci, 1):
        manca = [c for c in CAMPI_IBRIDA if not str(v.get(c, "")).strip()]
        if manca:
            raise ErroreMotore(f"{REGISTRO}: la voce {i} non ha {', '.join(manca)}")
        if v["origine"] not in ORDINE or v["scheda"] not in IN_CASA or v["tipo"] not in ("talento", "incantesimo"):
            raise ErroreMotore(f"{REGISTRO}: la voce {i} ha un valore fuori elenco "
                               f"(origine {v['origine']}, scheda {v['scheda']}, tipo {v['tipo']})")
        out.add((v["tipo"], _norma(v["elemento"]), v["origine"], v["scheda"]))
    return frozenset(out)


def valida_registro(root: Path = ROOT) -> None:
    """Legge il registro ora: solleva `ErroreMotore` se non si legge o una voce è incompleta."""
    _registro(root.resolve())


def registrata(tipo: str, nome: str, origine: str, scheda: str, root: Path = ROOT) -> bool:
    """L'elemento è nel registro delle ibride per quel sistema d'origine e quella scheda."""
    return (tipo, _norma(nome), origine, scheda) in _registro(root.resolve())


def sistemi_del_talento(nome: str) -> "set[str]":
    """In quali sistemi sta il talento: `srd35` (libro «srd…»), `dnd35` (manuali 3.5), `pf1e`.
    Vuoto se nessuna fonte lo conosce."""
    import verifica_talenti as VT
    out: set = set()
    for sistema in ("dnd35", "pf1e"):
        r = VT.risolvi(sistema, nome)
        if not r or r["sistema"] != sistema:
            continue
        if sistema == "pf1e":
            out.add("pf1e")
        else:
            out.add("srd35" if str(r.get("fonte") or "").startswith("srd") else "dnd35")
    return out


@lru_cache(maxsize=None)
def _incantesimi_per_sistema() -> "dict[str, set[str]]":
    """Sistema → nomi normalizzati degli incantesimi nelle sue liste e nei suoi domini."""
    import lessico_regole as LR
    from dmcore import sistemi as S
    out: dict = {"srd35": set(), "dnd35": set(), "pf1e": set()}

    def nomi(gruppi: "list[dict]") -> "set[str]":
        return {LR.norma(n) for g in gruppi for livelli in g.values() for voci in livelli.values() for n in voci}
    d35 = S.dati("dnd35", "creature.liste_incantesimi")
    srd = nomi([d35.get("liste", {}), d35.get("domini", {})])
    man = nomi([d35.get(k, {}) for k in ("liste_manuali", "domini_manuali", "liste_nomi", "domini_nomi")])
    out["srd35"], out["dnd35"] = srd, man - srd
    dpf = S.dati("pf1e", "creature.liste_incantesimi")
    out["pf1e"] = nomi([dpf.get("liste", {}), dpf.get("domini", {})])
    return out


def nome_inglese_talento(nome: str) -> str:
    """Il nome inglese del talento (quello del registro delle ibride), o il nome dato se non si risolve."""
    import verifica_talenti as VT
    for sistema in ("dnd35", "pf1e"):
        r = VT.risolvi(sistema, nome)
        if r and r["sistema"] == sistema:
            return r["en"]
    return nome


def nome_inglese_incantesimo(nome: str, in_italiano: "dict[str, str] | None" = None) -> str:
    """Il nome inglese dell'incantesimo, dalla tabella italiano → inglese del 3.5, o il nome dato."""
    import lessico_regole as LR
    return (in_italiano or {}).get(LR.norma(nome), nome)


def sistemi_dell_incantesimo(nome: str, in_italiano: "dict[str, str] | None" = None) -> "set[str]":
    """In quali sistemi sta l'incantesimo. `in_italiano` è la tabella nome italiano → inglese del 3.5."""
    import lessico_regole as LR
    k = LR.norma(nome)
    forme = {k}
    if in_italiano and k in in_italiano:
        forme.add(LR.norma(in_italiano[k]))
    forme |= ({f[:-1] for f in forme if f.endswith("s")} | {f[:-2] for f in forme if f.endswith("es")}
              | {f + "s" for f in forme})
    return {s for s, nomi in _incantesimi_per_sistema().items() if forme & nomi}


def giudica(motore: str, sistema_scheda: str, tipo: str, nome: str, presenti: "set[str]",
            root: Path = ROOT, canonico: "str | None" = None) -> dict:
    """L'esito di un elemento: {esito, sistema, regola, testo}.

    `esito` è `ok`, `violazione` o `sconosciuto`; `sistema` è quello che decide l'elemento
    (solo per `ok`, e solo nella variante è la scelta dell'ordine SRD → 3.5 → PF1e).
    `canonico` è il nome inglese con cui si cerca nel registro (il nome scritto può essere italiano)."""
    if motore not in MOTORI:
        raise ErroreMotore(f"motore «{motore}» sconosciuto: {', '.join(MOTORI)}")
    if not presenti:
        return {"esito": "sconosciuto", "sistema": None, "regola": "motore.sconosciuto",
                "testo": f"{tipo} «{nome}»: nessuna fonte del repo lo conosce, il motore non si può giudicare"}
    ordinati = [s for s in ORDINE if s in presenti]
    ammessi = {"srd35": {"srd35"}, "dnd35": {"srd35", "dnd35"}, "pf1e": {"pf1e"}}.get(motore)
    dove = ", ".join(ordinati)
    if ammessi is not None:
        if presenti & ammessi:
            return {"esito": "ok", "sistema": next(s for s in ordinati if s in ammessi), "regola": None, "testo": ""}
        return {"esito": "violazione", "sistema": None, "regola": "motore.fuori",
                "testo": f"{tipo} «{nome}» non è del motore {motore} (sta in: {dove})"}
    # la variante: vale se il sistema della scheda lo ha, altrimenti è una forma ibrida da registrare
    casa = IN_CASA.get(sistema_scheda, {sistema_scheda})
    if presenti & casa:
        return {"esito": "ok", "sistema": next(s for s in ordinati if s in presenti), "regola": None, "testo": ""}
    origine = ordinati[0]
    if registrata(tipo, canonico or nome, origine, sistema_scheda, root):
        return {"esito": "ok", "sistema": origine, "regola": None, "testo": ""}
    return {"esito": "violazione", "sistema": origine, "regola": "ibrida.non_dichiarata",
            "testo": f"{tipo} «{nome}» è del {origine} in una scheda {sistema_scheda}: forma ibrida "
                     f"non registrata in {REGISTRO.as_posix()}"}


def main(argv: "list[str] | None" = None) -> int:
    import argparse
    import json
    ap = argparse.ArgumentParser(description="Elenca i motori di gioco e il registro delle forme ibride; "
                                             "esce 1 se il registro non si legge o una voce è incompleta.")
    ap.add_argument("--json", action="store_true", help="uscita JSON")
    a = ap.parse_args(argv)
    try:
        voci = sorted(_registro(ROOT))
    except ErroreMotore as e:
        print(f"motore_scheda: {e}", file=sys.stderr)
        return 1
    if a.json:
        json.dump({"motori": list(MOTORI), "ordine": list(ORDINE), "ibride": [list(v) for v in voci]},
                  sys.stdout, ensure_ascii=False, indent=1)
        print()
    else:
        print(f"motori: {', '.join(MOTORI)} (la variante cerca in ordine {' → '.join(ORDINE)})")
        print(f"ibride registrate in {REGISTRO.as_posix()}: {len(voci)}")
        for tipo, nome, origine, scheda in voci:
            print(f"  {tipo} «{nome}»: {origine} in una scheda {scheda}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
