#!/usr/bin/env python3
"""Quanto contesto prende un thread di Claude Code, e se cresce.

Un thread del progetto parte da circa 125k token, e una parte si ripete a ogni
chiamata: le skill del repo, per esempio, entravano due volte (copie utente e
copie annidate «RumblingStone:<skill>»). Questo script misura e tiene il conto
a cricchetto, come gli altri `misura_*` del repo.

Due sorgenti:

* la tabella di `claude -p /context`, che non chiama il modello e stampa
  «| Category | Tokens | Percentage |» più la riga «**Tokens:** 39.4k / 500k»;
* una trascrizione `.jsonl` di ~/.claude/projects: chiamate vere, con l'uso
  della cache e gli allegati che il client ha messo nel contesto.

Uso:
  python3 scripts/misura_contesto.py --avvio [--cartella DIR]   # lancia claude -p /context
  python3 scripts/misura_contesto.py --da-file context.txt      # la stessa tabella, salvata
  python3 scripts/misura_contesto.py --trascrizione F.jsonl | --ultima
  python3 scripts/misura_contesto.py --uscite [DIR|F.jsonl] [--limite N]
      # classifica degli script per caratteri messi nel contesto (default: ~/.claude/projects).
      # Attribuisce solo gli script ESEGUITI (python3/bash/diretto, dopo cd, VAR=, timeout);
      # in una catena l'uscita è di tutta la catena e va al primo script («in_catena»).
      # Testo: tetto 10 con avviso «Mostrati N di M» in testa e in coda; --json: tutti.
      # JSON: avvertenza, file_letti, file_scartati, righe_scartate, script_totali, mostrati, uscite.
  ... --json                 uscita per le macchine
  ... --check                esce 1 oltre il tetto (+5%) o con skill doppie
  ... --aggiorna-tetto       abbassa il tetto; lo alza solo con --forza

Codici d'uscita: 0 ok, 1 oltre il tetto o skill doppie (--check),
2 tabella illeggibile (il formato di /context è cambiato) o claude assente.
Canale: testing (ADR-0099). Solo stdlib.
"""
from __future__ import annotations

import argparse
import json
import re
import shlex
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TETTO = ROOT / "plans" / "contesto" / "tetto.json"
TOLLERANZA = 0.05
TIMEOUT = 300
# Non sono costi: lo spazio libero cresce quando il resto cala.
FUORI_TETTO = {"Free space", "Autocompact buffer"}
COS_E = ("Tetto a cricchetto del contesto all'avvio di un thread, letto da "
         "`claude -p /context` con scripts/misura_contesto.py. --check esce 1 se il "
         "totale o una categoria supera il tetto di più del 5%; --aggiorna-tetto lo "
         "abbassa e lo alza solo con --forza. Numeri in token.")


class FormatoIgnoto(ValueError):
    """La tabella di /context non ha la forma che conosciamo."""


def _token(testo: str) -> int:
    t = testo.strip().lstrip("~").replace(",", "")
    m = re.fullmatch(r"([\d.]+)\s*([kKmM]?)", t)
    if not m:
        raise FormatoIgnoto(f"numero di token illeggibile: {testo!r}")
    molt = {"": 1, "k": 1000, "m": 1_000_000}[m.group(2).lower()]
    return round(float(m.group(1)) * molt)


def _base(nome: str) -> str:
    return nome.rsplit(":", 1)[-1]


def doppie(gruppi: list[set[str]]) -> list[str]:
    """Nomi che compaiono con e senza prefisso «X:» (in gruppi diversi o nello stesso).

    Una lista rimandata identica non è un doppione: serve lo stesso nome base
    scritto in due modi diversi.
    """
    scritture: dict[str, set[str]] = {}
    for gruppo in gruppi:
        for nome in gruppo:
            scritture.setdefault(_base(nome), set()).add(nome)
    return sorted(b for b, s in scritture.items() if len(s) > 1)


def leggi_context(testo: str) -> dict:
    righe = testo.splitlines()
    totale = re.search(r"\*\*Tokens:\*\*\s*([\d.,]+\s*[kKmM]?)\s*/\s*([\d.,]+\s*[kKmM]?)", testo)
    if not totale:
        raise FormatoIgnoto("manca la riga «**Tokens:** N / M»")
    modello = re.search(r"\*\*Model:\*\*\s*(\S+)", testo)
    try:
        inizio = next(i for i, r in enumerate(righe)
                      if re.fullmatch(r"\|\s*Category\s*\|\s*Tokens\s*\|\s*Percentage\s*\|", r.strip()))
    except StopIteration:
        raise FormatoIgnoto("manca la tabella «| Category | Tokens | Percentage |»") from None
    categorie: dict[str, int] = {}
    for riga in righe[inizio + 2:]:
        if not riga.strip().startswith("|"):
            break
        celle = [c.strip() for c in riga.strip().strip("|").split("|")]
        if len(celle) != 3:
            raise FormatoIgnoto(f"riga della tabella inattesa: {riga!r}")
        categorie[celle[0]] = _token(celle[1])
    if not categorie:
        raise FormatoIgnoto("tabella delle categorie vuota")
    # La tabella «| Skill | Source | Tokens |», se c'è, dice se una skill entra due volte.
    skill: set[str] = set()
    try:
        s = next(i for i, r in enumerate(righe)
                 if re.fullmatch(r"\|\s*Skill\s*\|\s*Source\s*\|\s*Tokens\s*\|", r.strip()))
        for riga in righe[s + 2:]:
            if not riga.strip().startswith("|"):
                break
            skill.add(riga.strip().strip("|").split("|")[0].strip())
    except StopIteration:
        pass
    return {
        "fonte": "context",
        "modello": modello.group(1) if modello else None,
        "totale": _token(totale.group(1)),
        "finestra": _token(totale.group(2)),
        "categorie": categorie,
        "skill_doppie": doppie([skill]),
    }


def _nomi_skill(allegato: dict) -> set[str]:
    if allegato.get("names"):
        return set(allegato["names"])
    return {m.group(1) for m in re.finditer(r"^- (\S+?)(?::\s|:?$)", allegato.get("content", ""), re.M)}


def leggi_trascrizione(percorso: Path) -> dict:
    visti: set[str] = set()
    contesti: list[int] = []
    somme = {"input": 0, "cache_scrittura_1h": 0, "cache_scrittura_5m": 0, "cache_lettura": 0}
    allegati: dict[str, int] = {}
    liste: list[set[str]] = []
    with percorso.open(encoding="utf-8") as f:
        for riga in f:
            if not riga.strip():
                continue
            try:
                d = json.loads(riga)
            except json.JSONDecodeError:
                continue
            allegato = d.get("attachment")
            if isinstance(allegato, dict):
                tipo = allegato.get("type", "?")
                allegati[tipo] = allegati.get(tipo, 0) + len(json.dumps(allegato, ensure_ascii=False))
                if tipo == "skill_listing":
                    liste.append(_nomi_skill(allegato))
            msg = d.get("message") if d.get("type") == "assistant" else None
            uso = msg.get("usage") if isinstance(msg, dict) else None
            if not uso:
                continue
            ident = msg.get("id")
            if ident in visti:  # la stessa risposta su più righe si conta una volta
                continue
            visti.add(ident)
            cache = uso.get("cache_creation") or {}
            somme["input"] += uso.get("input_tokens", 0)
            somme["cache_scrittura_1h"] += cache.get("ephemeral_1h_input_tokens", 0)
            somme["cache_scrittura_5m"] += cache.get("ephemeral_5m_input_tokens", 0)
            somme["cache_lettura"] += uso.get("cache_read_input_tokens", 0)
            contesti.append(uso.get("input_tokens", 0) + uso.get("cache_creation_input_tokens", 0)
                            + uso.get("cache_read_input_tokens", 0))
    return {
        "fonte": str(percorso),
        "chiamate": len(contesti),
        "contesto_prima": contesti[0] if contesti else 0,
        "contesto_ultima": contesti[-1] if contesti else 0,
        **somme,
        "allegati": dict(sorted(allegati.items())),
        "skill_doppie": doppie(liste),
    }


AVVERTENZA_USCITE = ("Claude Code tronca già l'uscita di Bash nel contesto: il massimo misurato "
                     "è un limite inferiore della stampa vera. Uno script è attribuito solo se il "
                     "comando lo esegue (python3/bash/diretto), non se lo nomina. In una catena "
                     "(a && b, a; b, a | b) l'uscita è di tutta la catena e va al primo script "
                     "eseguito: «in_catena» conta quelle chiamate.")
LIMITE_USCITE = 10
_SCRIPT_PERCORSO = re.compile(r"(?:^|/)scripts/([A-Za-z0-9_]+)\.py$")
_SEPARATORI = re.compile(r"&&|\|\||;|\||\n")
_INTERPRETI = re.compile(r"python(?:3(?:\.\d+)?)?|bash|sh")
_ASSEGNAZIONE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=")
_PREFISSO_MCP = "mcp__rumblingstone-tools__"


def trascrizioni_sotto(base: Path) -> list[Path]:
    """Tutte le .jsonl sotto `base`, sottoagenti compresi."""
    return sorted(p for p in base.rglob("*.jsonl") if p.is_file())


def _parole(segmento: str) -> list[str]:
    segmento = segmento.strip().lstrip("({ ").rstrip(") }")
    try:
        return shlex.split(segmento)
    except ValueError:
        return segmento.split()


def _script_eseguito(segmento: str) -> str | None:
    """Il nome dello script che il segmento ESEGUE, o None (lo legge, lo nomina soltanto)."""
    t = _parole(segmento)
    while t:
        if t[0] == "cd" or _ASSEGNAZIONE.match(t[0]) or t[0] in ("env", "time"):
            # `cd X` consuma un argomento; assegnazioni e prefissi nessuno
            t = t[2:] if t[0] == "cd" else t[1:]
        elif t[0] == "timeout":
            t = t[1:]
            while t and t[0].startswith("-"):
                t = t[1:]
            t = t[1:]  # la durata
        else:
            break
    if not t:
        return None
    if _INTERPRETI.fullmatch(Path(t[0]).name):
        t = t[1:]
        while t and t[0].startswith("-"):
            if t[0] in ("-m", "-c"):
                return None
            t = t[1:]
        t = t[:1]
        return (m.group(1) if (m := _SCRIPT_PERCORSO.search(t[0])) else None) if t else None
    m = _SCRIPT_PERCORSO.search(t[0])
    return m.group(1) if m else None


def script_eseguiti(comando: str) -> list[str]:
    """Gli script eseguiti da un comando Bash, nell'ordine, segmento per segmento."""
    eseguiti = [_script_eseguito(seg) for seg in _SEPARATORI.split(comando)]
    return [n for n in eseguiti if n]


def _script_di(blocco: dict) -> tuple[str | None, bool]:
    """(script a cui va l'uscita, la chiamata è una catena di più script)."""
    nome = blocco.get("name") or ""
    if nome.startswith(_PREFISSO_MCP):
        return nome[len(_PREFISSO_MCP):], False
    if nome == "Bash":
        eseguiti = script_eseguiti((blocco.get("input") or {}).get("command") or "")
        # fase1 è il preambolo di ogni modifica: conta solo se è da sola.
        altri = [n for n in eseguiti if n != "fase1"]
        if altri:
            return altri[0], len(altri) > 1
        if eseguiti:
            return "fase1", len(eseguiti) > 1
    return None, False


def _lunghezza(contenuto) -> int:
    if isinstance(contenuto, str):
        return len(contenuto)
    if isinstance(contenuto, list):
        return sum(len(b.get("text", "")) if isinstance(b, dict) else len(str(b)) for b in contenuto)
    return 0


def leggi_uscite(percorsi: list[Path], stato: dict | None = None) -> list[dict]:
    """Per script: caratteri totali, chiamate, in_catena, media, massimo, ~token; dal più pesante.

    `stato`, se dato, si riempie con `file_letti`, `file_scartati` (illeggibili) e
    `righe_scartate` (JSON non valido o non un oggetto, fra le righe di strumenti).
    """
    stato = stato if stato is not None else {}
    stato.update(file_letti=0, file_scartati=0, righe_scartate=0)
    script_di: dict[str, tuple[str, bool]] = {}
    lunghezze: dict[str, int] = {}
    for percorso in percorsi:
        try:
            with percorso.open(encoding="utf-8", errors="replace") as f:
                for riga in f:
                    if '"tool_' not in riga:
                        continue
                    try:
                        d = json.loads(riga)
                    except json.JSONDecodeError:
                        d = None
                    if not isinstance(d, dict):
                        stato["righe_scartate"] += 1
                        continue
                    msg = d.get("message")
                    blocchi = msg.get("content") if isinstance(msg, dict) else None
                    if not isinstance(blocchi, list):
                        continue
                    for b in blocchi:
                        if not isinstance(b, dict):
                            continue
                        if b.get("type") == "tool_use":
                            nome, catena = _script_di(b)
                            if nome and b.get("id"):
                                script_di[b["id"]] = (nome, catena)
                        elif b.get("type") == "tool_result" and b.get("tool_use_id"):
                            lunghezze[b["tool_use_id"]] = _lunghezza(b.get("content"))
        except OSError:
            stato["file_scartati"] += 1
            continue
        stato["file_letti"] += 1
    per_script: dict[str, list[tuple[int, bool]]] = {}
    for uid, (nome, catena) in script_di.items():
        if uid in lunghezze:
            per_script.setdefault(nome, []).append((lunghezze[uid], catena))
    righe = []
    for n, voci in per_script.items():
        v = [x[0] for x in voci]
        righe.append({"script": n, "caratteri": sum(v), "chiamate": len(v),
                      "in_catena": sum(1 for x in voci if x[1]), "media": round(sum(v) / len(v)),
                      "massimo": max(v), "token": round(sum(v) / 4)})
    return sorted(righe, key=lambda r: (-r["caratteri"], r["script"]))


def avviso_taglio(mostrati: int, totale: int) -> str | None:
    return f"Mostrati {mostrati} di {totale} script (--limite 0 per tutti)" if mostrati < totale else None


def riga_scarti(stato: dict) -> str:
    return (f"Letti {stato['file_letti']} file; scartati {stato['file_scartati']} file illeggibili "
            f"e {stato['righe_scartate']} righe scartate (JSON non valido)")


def stampa_uscite(righe: list[dict], totale: int | None = None, stato: dict | None = None) -> None:
    totale = len(righe) if totale is None else totale
    avviso = avviso_taglio(len(righe), totale)
    print(f"Avvertenza: {AVVERTENZA_USCITE}")
    if stato:
        print(riga_scarti(stato))
    if avviso:
        print(avviso)
    print(f"{'script':<28}{'caratteri':>11}{'chiamate':>10}{'in_catena':>11}{'media':>9}{'massimo':>10}{'~token':>9}")
    for r in righe:
        print(f"{r['script']:<28}{r['caratteri']:>11}{r['chiamate']:>10}{r['in_catena']:>11}{r['media']:>9}"
              f"{r['massimo']:>10}{r['token']:>9}")
    if avviso:
        print(avviso)


def ultima_trascrizione(casa: Path | None = None) -> Path | None:
    base = (casa or Path.home()) / ".claude" / "projects"
    file = [p for p in base.glob("*/*.jsonl") if p.is_file()]
    return max(file, key=lambda p: p.stat().st_mtime) if file else None


def cartella_predefinita(repo: Path = ROOT) -> Path:
    """La cartella dei thread se claude-progetto.sh vi ha scritto CLAUDE.md, se no il repo."""
    md = repo.parent / "CLAUDE.md"
    try:
        if md.is_file() and "claude-progetto.sh" in md.read_text(encoding="utf-8"):
            return repo.parent
    except OSError:
        pass
    return repo


def avvio(cartella: Path) -> dict:
    if not shutil.which("claude"):
        raise FileNotFoundError("claude non è nel PATH")
    versione = subprocess.run(["claude", "--version"], capture_output=True, text=True, timeout=60)
    uscita = subprocess.run(["claude", "-p", "/context"], capture_output=True, text=True,
                            timeout=TIMEOUT, cwd=cartella)
    dati = leggi_context(uscita.stdout)
    dati["claude"] = (versione.stdout.split() or [None])[0]
    dati["cartella"] = str(cartella)
    return dati


def confronta(dati: dict, tetto: dict) -> list[str]:
    oltre = []
    if "totale" in dati and dati["totale"] > tetto.get("totale", 0) * (1 + TOLLERANZA):
        oltre.append(f"totale {dati['totale']} > tetto {tetto['totale']} (+5%)")
    for nome, valore in dati.get("categorie", {}).items():
        if nome in FUORI_TETTO or nome not in tetto.get("categorie", {}):
            continue
        limite = tetto["categorie"][nome]
        if valore > limite * (1 + TOLLERANZA):
            oltre.append(f"{nome} {valore} > tetto {limite} (+5%)")
    return oltre


CHIAVI_SUE = {"_cos_e", "claude", "data", "totale", "categorie"}


def nuovo_tetto(dati: dict, tetto: dict, forza: bool) -> dict:
    def scegli(vecchio: int | None, nuovo: int) -> int:
        return nuovo if vecchio is None or forza or nuovo < vecchio else vecchio
    categorie = {n: scegli(tetto.get("categorie", {}).get(n), v)
                 for n, v in dati["categorie"].items() if n not in FUORI_TETTO}
    return {
        "_cos_e": tetto.get("_cos_e", COS_E),
        "claude": dati.get("claude") or tetto.get("claude"),
        "data": date.today().isoformat(),
        "totale": scegli(tetto.get("totale"), dati["totale"]),
        "categorie": categorie,
        **{k: v for k, v in tetto.items() if k not in CHIAVI_SUE},
    }


def stampa(dati: dict) -> None:
    if dati["fonte"] == "context":
        print(f"Contesto all'avvio: {dati['totale']} / {dati['finestra']} token"
              + (f" (claude {dati['claude']})" if dati.get("claude") else ""))
        for nome, valore in dati["categorie"].items():
            print(f"  {nome:<28} {valore:>8}")
    else:
        print(f"Trascrizione {dati['fonte']}: {dati['chiamate']} chiamate")
        print(f"  contesto prima chiamata {dati['contesto_prima']}, ultima {dati['contesto_ultima']}")
        print(f"  input {dati['input']}, cache scritta 1h {dati['cache_scrittura_1h']}, "
              f"5m {dati['cache_scrittura_5m']}, cache letta {dati['cache_lettura']}")
        for tipo, caratteri in dati["allegati"].items():
            print(f"  allegato {tipo:<26} {caratteri:>8} caratteri")
    if dati["skill_doppie"]:
        print(f"⚠ skill doppie ({len(dati['skill_doppie'])}): {', '.join(dati['skill_doppie'])}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    fonte = ap.add_mutually_exclusive_group(required=True)
    fonte.add_argument("--avvio", action="store_true", help="lancia claude -p /context")
    fonte.add_argument("--da-file", type=Path, help="tabella di /context già salvata")
    fonte.add_argument("--trascrizione", type=Path, help="trascrizione .jsonl")
    fonte.add_argument("--ultima", action="store_true", help="la trascrizione più recente")
    fonte.add_argument("--uscite", nargs="?", const="", metavar="DIR|F.jsonl",
                       help="classifica degli script per caratteri di uscita; senza argomento "
                            "legge ~/.claude/projects (ricorsivo)")
    ap.add_argument("--limite", type=int, default=None, metavar="N",
                    help=f"con --uscite: quanti script (testo: default {LIMITE_USCITE}; --json: "
                         "default tutti; 0 = tutti). Se taglia, l'avviso «Mostrati N di M» sta in testa e in "
                         "coda al testo e su stderr con --json")
    ap.add_argument("--cartella", type=Path, help="dove parte claude (default: cartella dei thread o repo)")
    ap.add_argument("--json", action="store_true", help="uscita per le macchine")
    ap.add_argument("--check", action="store_true", help="esce 1 oltre il tetto o con skill doppie")
    ap.add_argument("--aggiorna-tetto", action="store_true", help="abbassa il tetto")
    ap.add_argument("--forza", action="store_true", help="con --aggiorna-tetto, permette di alzarlo")
    ap.add_argument("--tetto", type=Path, default=TETTO, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)

    if a.limite is not None and a.limite < 0:
        print(f"misura_contesto: --limite deve essere 0 o più (hai scritto {a.limite})", file=sys.stderr)
        return 2
    if a.uscite is not None:
        base = Path(a.uscite) if a.uscite else Path.home() / ".claude" / "projects"
        file = [base] if base.is_file() else trascrizioni_sotto(base)
        if not file:
            print(f"misura_contesto: nessuna trascrizione sotto {base}", file=sys.stderr)
            return 2
        stato: dict = {}
        tutte = leggi_uscite(file, stato)
        limite = a.limite if a.limite is not None else (0 if a.json else LIMITE_USCITE)
        righe = tutte[:limite] if limite > 0 else tutte
        if a.json:
            print(json.dumps({"avvertenza": AVVERTENZA_USCITE, **stato, "script_totali": len(tutte),
                              "mostrati": len(righe), "uscite": righe}, indent=2, ensure_ascii=False))
            if avviso_taglio(len(righe), len(tutte)):
                print(avviso_taglio(len(righe), len(tutte)), file=sys.stderr)
        else:
            stampa_uscite(righe, len(tutte), stato)
        return 0

    try:
        if a.avvio:
            dati = avvio(a.cartella or cartella_predefinita())
        elif a.da_file:
            dati = leggi_context(a.da_file.read_text(encoding="utf-8"))
        else:
            percorso = a.trascrizione or ultima_trascrizione()
            if percorso is None:
                print("misura_contesto: nessuna trascrizione in ~/.claude/projects", file=sys.stderr)
                return 2
            dati = leggi_trascrizione(percorso)
    except FormatoIgnoto as e:
        print(f"misura_contesto: tabella di /context illeggibile: {e}", file=sys.stderr)
        return 2
    except (FileNotFoundError, subprocess.TimeoutExpired) as e:
        print(f"misura_contesto: {e}", file=sys.stderr)
        return 2

    tetto = json.loads(a.tetto.read_text(encoding="utf-8")) if a.tetto.is_file() else {}
    oltre = confronta(dati, tetto) if (a.check and dati["fonte"] == "context" and tetto) else []
    if a.json:
        print(json.dumps({**dati, "oltre_il_tetto": oltre}, indent=2, ensure_ascii=False))
    else:
        stampa(dati)
        for riga in oltre:
            print(f"✗ oltre il tetto: {riga}")
    if a.aggiorna_tetto:
        if dati["fonte"] != "context":
            print("misura_contesto: il tetto si aggiorna solo dalla tabella di /context", file=sys.stderr)
            return 2
        a.tetto.parent.mkdir(parents=True, exist_ok=True)
        a.tetto.write_text(json.dumps(nuovo_tetto(dati, tetto, a.forza), indent=2, ensure_ascii=False)
                           + "\n", encoding="utf-8")
    if a.check and (oltre or dati["skill_doppie"]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
