#!/usr/bin/env python3
"""Registro della scala dei modelli per gli agenti di `.claude/agents/`.

L'idea, chiesta da Jfs il 27/11: un agente parte dal modello più basso che
basta, sale di un gradino quando la sua ultima esecuzione è andata male, e
torna giù quando il problema è risolto. La scala è haiku → sonnet → opus →
fable.

La regola, precisata da Jfs il 4/12: si sale solo quando ci sono errori, un
gradino per ogni esecuzione fallita di fila; appena una esecuzione riesce,
quella parte del task è finita e si torna al gradino minimo del task (quello
del frontmatter dell'agente, o della chiamata). Non si resta in alto «per
sicurezza».

Le scale sono due (Jfs 4/12: «se ci sono errori salire di livello, se non
c'è miglioramento misurato tornare al livello più basso»). Prima si sale di
sforzo, low → medium → high, che costa meno; solo dall'ultimo gradino di
sforzo, o se l'agente non dichiara uno sforzo, si sale di modello. Sempre un
gradino solo. `max` resta fuori: sul banco R-020 non ha mai migliorato.

Canale unstable (ADR-0099), SOLO registro: l'hook non cambia mai il modello
(nessun `updatedInput`, niente su stdout) ed esce sempre 0. Scrive una riga
con agente, sessione, modello e sforzo di partenza, gradini che la scala
avrebbe scelto, esito dell'esecuzione precedente e motivo. Con quelle righe si
misura se la scala servirebbe, prima di farla scegliere davvero.

Il registro è condiviso fra i thread: `$SCALA_MODELLI_REGISTRO` se c'è,
altrimenti `/mnt/project-files/consumi/scala-modelli.jsonl` se la cartella
esiste, altrimenti `.claude/.scala-modelli.jsonl` (ignorato da git). Il
registro locale muore col container, quello condiviso no.

La misura del miglioramento. Finché l'hook registra soltanto, l'esecuzione
dopo un fallimento gira allo stesso gradino: se riesce, la salita non
serviva; se fallisce di nuovo, la salita era giustificata. `--riepilogo` conta
le due cose per agente, ed è il numero da portare a Jfs prima di far scegliere
l'hook.

`--coordinamento FILE` misura il coordinatore sul registro dei giri della
sveglia (`giri.jsonl`): giri saltati, azioni rimaste pendenti, giri con azioni
mai segnate, minuti fra giro e segnatura. `--errori FILE` aggiunge gli errori
che solo una persona vede (card sbagliate, rimandi), una riga JSON per errore
con `ora` e `tipo`. `--taglio ORA` divide prima e dopo, per confrontare due
livelli di sforzo.

La partenza è il `model:` del frontmatter dell'agente; se manca, il `model`
chiesto nella chiamata; se manca anche quello, il gradino più basso.
L'esito dell'ultima esecuzione dello stesso agente si legge dalla trascrizione
(`transcript_path`): conta come fallita se il tool_result è un errore o se il
resoconto contiene «🔴».

Uso:
  python3 scripts/scala_modelli.py --hook        # stdin: il JSON dell'hook PreToolUse
  python3 scripts/scala_modelli.py --riepilogo   # conti per agente
  python3 scripts/scala_modelli.py --coordinamento giri.jsonl [--errori F] [--taglio ORA] [--json]

Blocco in `.claude/settings.json`, sotto `hooks.PreToolUse`:
  {"matcher": "Agent",
   "hooks": [{"type": "command",
              "command": "python3 \"$CLAUDE_PROJECT_DIR/scripts/scala_modelli.py\" --hook",
              "timeout": 5}]}
Solo stdlib.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRO_LOCALE = ROOT / ".claude" / ".scala-modelli.jsonl"
CONDIVISO = Path("/mnt/project-files/consumi")
AGENTI = ROOT / ".claude" / "agents"
GRADINI = ["haiku", "sonnet", "opus", "fable"]
SFORZI = ["low", "medium", "high"]
GIRO_ATTESO_MIN = 20  # la sveglia gira ogni 20 minuti (CONTROLLO-PROGRAMMATO.md)


def registro_predefinito(ambiente: dict | None = None, condiviso: Path = CONDIVISO) -> Path:
    ambiente = os.environ if ambiente is None else ambiente
    if ambiente.get("SCALA_MODELLI_REGISTRO"):
        return Path(ambiente["SCALA_MODELLI_REGISTRO"])
    try:
        if condiviso.is_dir():  # su un mount di rete può sollevare EACCES, EIO, ESTALE
            return condiviso / "scala-modelli.jsonl"
    except OSError:
        pass
    return REGISTRO_LOCALE


# «🔴 aperti: 0» è il conto di chiusura di un verificatore che non ha trovato nulla
_ROSSO_A_ZERO = re.compile(r"🔴\s*aperti\s*:\s*0(?!\d)")


def ha_rosso(testo: str) -> bool:
    return "🔴" in _ROSSO_A_ZERO.sub("", testo)
CODA_MAX = 4_000_000  # della trascrizione si legge solo la coda: l'hook deve essere rapido


def gradino(modello: str | None) -> str | None:
    if not modello:
        return None
    m = modello.lower()
    return next((g for g in GRADINI if g in m), None)


def sforzo(valore: str | None) -> str | None:
    v = (valore or "").strip().lower()
    return v if v in SFORZI else None


def campo_dichiarato(agenti: Path, agente: str, campo: str) -> str | None:
    if not re.fullmatch(r"[\w.:-]+", agente or ""):
        return None
    f = agenti / f"{agente}.md"
    try:
        testo = f.read_text(encoding="utf-8")
    except OSError:
        return None
    fm = re.match(r"---\n(.*?)\n---", testo, re.S)
    if not fm:
        return None
    m = re.search(rf"^{campo}:\s*['\"]?([^'\"\n#]+?)['\"]?\s*$", fm.group(1), re.M)
    return m.group(1) if m else None


def modello_dichiarato(agenti: Path, agente: str) -> str | None:
    return campo_dichiarato(agenti, agente, "model")


def scala(partenza: str, fallita: bool) -> str:
    i = GRADINI.index(partenza)
    return GRADINI[min(i + 1, len(GRADINI) - 1)] if fallita else partenza


def sali(modello: str, sforzo_partenza: str | None, fallimenti: int) -> tuple[str, str | None]:
    """Un gradino per fallimento di fila: prima lo sforzo, poi il modello.

    Zero fallimenti (l'ultima esecuzione è riuscita, o non ce n'è una): si torna
    al minimo del task, cioè alla partenza.
    """
    sforzo_ora = sforzo_partenza
    for _ in range(max(0, int(fallimenti))):
        if sforzo_ora and SFORZI.index(sforzo_ora) < len(SFORZI) - 1:
            sforzo_ora = SFORZI[SFORZI.index(sforzo_ora) + 1]
        else:
            modello = scala(modello, True)
    return modello, sforzo_ora


def _testo(contenuto) -> str:
    if isinstance(contenuto, str):
        return contenuto
    if isinstance(contenuto, list):
        return "\n".join(_testo(c.get("text", c.get("content", ""))) if isinstance(c, dict) else str(c)
                         for c in contenuto)
    return ""


def ultima_esecuzione(trascrizione: Path | None, agente: str) -> tuple[bool, str] | None:
    """(fallita, motivo) dell'ultima esecuzione conclusa dello stesso agente, o None."""
    esiti = esecuzioni(trascrizione, agente)
    return esiti[-1] if esiti else None


def di_fila(esiti: list[tuple[bool, str]]) -> int:
    """Quante esecuzioni sono fallite di fila, contando dall'ultima."""
    n = 0
    for fallita, _ in reversed(esiti):
        if not fallita:
            break
        n += 1
    return n


def esecuzioni(trascrizione: Path | None, agente: str) -> list[tuple[bool, str]]:
    """(fallita, motivo) di ogni esecuzione conclusa dell'agente, in ordine."""
    if not trascrizione:
        return []
    try:
        with trascrizione.open("rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - CODA_MAX))
            righe = f.read().decode("utf-8", errors="replace").splitlines()
    except OSError:
        return []
    usi: dict[str, str] = {}
    tutte: list[tuple[bool, str]] = []
    for riga in righe:
        try:
            d = json.loads(riga)
        except json.JSONDecodeError:
            continue
        msg = d.get("message")
        if not isinstance(msg, dict) or not isinstance(msg.get("content"), list):
            continue
        extra = d.get("toolUseResult") if isinstance(d.get("toolUseResult"), dict) else {}
        for c in msg["content"]:
            if not isinstance(c, dict):
                continue
            if c.get("type") == "tool_use" and c.get("name") == "Agent":
                usi[c.get("id")] = (c.get("input") or {}).get("subagent_type") or "general-purpose"
            elif c.get("type") == "tool_result" and usi.get(c.get("tool_use_id")) == agente:
                testo = _testo(c.get("content")) + "\n" + str(extra.get("handbackReport") or "")
                if c.get("is_error") or str(extra.get("status", "")).lower() in ("error", "failed"):
                    tutte.append((True, "ultima esecuzione in errore"))
                elif ha_rosso(testo):
                    tutte.append((True, "ultima esecuzione con 🔴 nel resoconto"))
                else:
                    tutte.append((False, "ultima esecuzione riuscita"))
    return tutte


def decidi(dato: dict, agenti: Path) -> dict:
    ingresso = dato.get("tool_input") or {}
    agente = ingresso.get("subagent_type") or "general-purpose"
    chiesto = ingresso.get("model")
    dichiarato = modello_dichiarato(agenti, agente)
    partenza = gradino(dichiarato) or gradino(chiesto) or GRADINI[0]
    origine = ("frontmatter" if gradino(dichiarato) else "chiamata" if gradino(chiesto)
               else "il più basso")
    sforzo_chiesto = ingresso.get("effort")
    sforzo_dichiarato = campo_dichiarato(agenti, agente, "effort")
    sforzo_partenza = sforzo(sforzo_dichiarato) or sforzo(sforzo_chiesto)
    tp = dato.get("transcript_path")
    tutte = esecuzioni(Path(tp) if tp else None, agente)
    esito = tutte[-1] if tutte else None
    fallita, motivo = esito if esito else (False, "nessuna esecuzione precedente")
    fila = di_fila(tutte)
    scelto, sforzo_scelto = sali(partenza, sforzo_partenza, fila)
    return {
        "ora": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "sessione": dato.get("session_id"),
        "agente": agente,
        "chiesto": chiesto,
        "dichiarato": dichiarato,
        "partenza": partenza,
        "origine_partenza": origine,
        "scelto": scelto,
        "sforzo_chiesto": sforzo_chiesto,
        "sforzo_dichiarato": sforzo_dichiarato,
        "sforzo_partenza": sforzo_partenza,
        "sforzo_scelto": sforzo_scelto,
        "esito_precedente": None if esito is None else ("fallita" if fallita else "riuscita"),
        "fallimenti_di_fila": fila,
        "motivo": motivo,
    }


def _esito(r: dict) -> str | None:
    """Esito dell'esecuzione precedente; le righe vecchie lo hanno solo nel motivo."""
    if r.get("esito_precedente") in ("fallita", "riuscita"):
        return r["esito_precedente"]
    motivo = str(r.get("motivo", ""))
    if "riuscita" in motivo:
        return "riuscita"
    if "errore" in motivo or "🔴" in motivo:
        return "fallita"
    return None


def _jsonl(percorso: Path) -> list[dict]:
    try:
        righe = percorso.read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    fuori = []
    for riga in righe:
        try:
            d = json.loads(riga)
        except json.JSONDecodeError:
            continue
        if isinstance(d, dict):
            fuori.append(d)
    return fuori


def riepilogo(registro: Path) -> dict[str, dict[str, int]]:
    """Per agente: chiamate, salite proposte, e dopo ogni fallimento che cosa è successo.

    `ripresa_senza_salire`: l'esecuzione dopo il fallimento, allo stesso gradino, è
    riuscita (la salita non serviva). `fallita_di_nuovo`: è fallita anche lei (la
    salita era giustificata). La coppia si cerca nella stessa sessione; le righe
    senza sessione formano una sessione sola.
    """
    conti: dict[str, dict[str, int]] = {}
    precedente: dict[tuple, dict] = {}
    for r in _jsonl(registro):
        agente = r.get("agente", "?")
        c = conti.setdefault(agente, {"chiamate": 0, "salite": 0, "salite_sforzo": 0,
                                      "ripresa_senza_salire": 0, "fallita_di_nuovo": 0})
        c["chiamate"] += 1
        sale_modello = r.get("scelto") != r.get("partenza")
        sale_sforzo = r.get("sforzo_scelto") != r.get("sforzo_partenza")
        c["salite"] += sale_modello or sale_sforzo
        c["salite_sforzo"] += sale_sforzo
        chiave = (r.get("sessione"), agente)
        prima = precedente.get(chiave)
        if prima is not None and _esito(prima) == "fallita":
            esito = _esito(r)
            if esito == "riuscita":
                c["ripresa_senza_salire"] += 1
            elif esito == "fallita":
                c["fallita_di_nuovo"] += 1
        precedente[chiave] = r
    return conti


def _minuti(a: datetime, b: datetime) -> float:
    return (b - a).total_seconds() / 60


def _quando(testo) -> datetime | None:
    try:
        d = datetime.fromisoformat(str(testo).replace("Z", "+00:00"))
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def coordinamento(giri: list[dict], errori: list[dict], giro_min: int = GIRO_ATTESO_MIN) -> dict:
    """Errori di coordinamento in un tratto del registro dei giri.

    - `giri_saltati`: per ogni intervallo fra due giri, i giri attesi che mancano
      (un intervallo di 50 minuti con passo 20 ne salta 1).
    - `pendenti`: azioni di un giro che nessuno ha segnato prima del giro dopo
      (il passo della catena saltato).
    - `giri_non_segnati`: giri con azioni trovate e nessuna riga `eseguite`.
    - `minuti_alla_segnatura`: media dei minuti fra il giro e la sua segnatura.
    - `errori_a_mano`: gli errori che solo una persona vede, per tipo.
    """
    soli_giri = sorted((g for g in giri if g.get("tipo") == "giro" and _quando(g.get("ora"))),
                       key=lambda g: _quando(g["ora"]))
    segnate: dict[datetime, datetime] = {}
    for r in giri:
        if r.get("tipo") == "eseguite" and _quando(r.get("giro")) and _quando(r.get("ora")):
            g = _quando(r["giro"])
            segnate[g] = min(segnate.get(g, _quando(r["ora"])), _quando(r["ora"]))
    saltati = 0
    for a, b in zip(soli_giri, soli_giri[1:]):
        # tolleranza di un quarto di passo: a 20 minuti, 25 non salta, 50 ne salta uno, 70 due
        saltati += max(0, int((_minuti(_quando(a["ora"]), _quando(b["ora"])) + giro_min / 4)
                              // giro_min) - 1)
    # l'ultimo giro non ha ancora avuto il tempo di essere segnato
    con_azioni = [g for g in soli_giri[:-1] if g.get("trovate")]
    ritardi = [_minuti(_quando(g["ora"]), segnate[_quando(g["ora"])])
               for g in con_azioni if _quando(g["ora"]) in segnate]
    per_tipo: dict[str, int] = {}
    for e in errori:
        per_tipo[str(e.get("tipo", "altro"))] = per_tipo.get(str(e.get("tipo", "altro")), 0) + 1
    n = len(soli_giri)
    errori_tot = (saltati + sum(len(g.get("pendenti") or []) for g in soli_giri)
                  + sum(1 for g in con_azioni if _quando(g["ora"]) not in segnate)
                  + sum(per_tipo.values()))
    return {
        "giri": n,
        "dal": soli_giri[0]["ora"] if soli_giri else None,
        "al": soli_giri[-1]["ora"] if soli_giri else None,
        "giri_saltati": saltati,
        "pendenti": sum(len(g.get("pendenti") or []) for g in soli_giri),
        "giri_non_segnati": sum(1 for g in con_azioni if _quando(g["ora"]) not in segnate),
        "minuti_alla_segnatura": round(sum(ritardi) / len(ritardi), 1) if ritardi else None,
        "errori_a_mano": per_tipo,
        "errori": errori_tot,
        "errori_per_giro": round(errori_tot / n, 3) if n else None,
    }


def coordinamento_tagliato(giri: list[dict], errori: list[dict], taglio: datetime | None) -> dict:
    if taglio is None:
        return {"tutto": coordinamento(giri, errori)}

    def prima(r: dict, campo: str) -> bool:
        q = _quando(r.get(campo))
        return q is not None and q < taglio

    campo = lambda r: "giro" if r.get("tipo") == "eseguite" else "ora"  # noqa: E731
    return {
        "prima": coordinamento([r for r in giri if prima(r, campo(r))],
                               [e for e in errori if prima(e, "ora")]),
        # gli errori senza ora valida restano nel «dopo», per non perderli
        "dopo": coordinamento([r for r in giri if not prima(r, campo(r))],
                              [e for e in errori if not prima(e, "ora")]),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    modo = ap.add_mutually_exclusive_group(required=True)
    modo.add_argument("--hook", action="store_true", help="legge il JSON dell'hook da stdin")
    modo.add_argument("--riepilogo", action="store_true", help="conti per agente")
    modo.add_argument("--coordinamento", type=Path, metavar="GIRI",
                      help="errori di coordinamento dal registro dei giri della sveglia")
    ap.add_argument("--errori", type=Path, help="errori segnati a mano (JSONL: ora, tipo)")
    ap.add_argument("--taglio", help="ora ISO: divide il conto in prima e dopo")
    ap.add_argument("--json", action="store_true", help="con --coordinamento: uscita JSON")
    ap.add_argument("--registro", type=Path, default=None, help=argparse.SUPPRESS)
    ap.add_argument("--agenti", type=Path, default=AGENTI, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    if (a.errori or a.taglio or a.json) and not a.coordinamento:
        print("scala_modelli: --errori, --taglio e --json valgono solo con --coordinamento",
              file=sys.stderr)
        return 2
    registro = a.registro or registro_predefinito()

    if a.coordinamento:
        taglio = _quando(a.taglio) if a.taglio else None
        if a.taglio and taglio is None:
            print(f"scala_modelli: --taglio non è un'ora ISO: {a.taglio}", file=sys.stderr)
            return 2
        conti = coordinamento_tagliato(_jsonl(a.coordinamento),
                                       _jsonl(a.errori) if a.errori else [], taglio)
        if a.json:
            print(json.dumps(conti, ensure_ascii=False, indent=2))
            return 0
        for nome, c in conti.items():
            print(f"{nome}: {c['giri']} giri ({c['dal']} → {c['al']}), {c['errori']} errori, "
                  f"{c['errori_per_giro']} per giro")
            print(f"  giri saltati {c['giri_saltati']} · pendenti {c['pendenti']} · "
                  f"giri non segnati {c['giri_non_segnati']} · minuti alla segnatura "
                  f"{c['minuti_alla_segnatura']} · a mano {c['errori_a_mano'] or 0}")
        return 0

    if a.riepilogo:
        conti = riepilogo(registro)
        if not conti:
            print(f"scala_modelli: registro vuoto ({registro})")
        for agente, c in sorted(conti.items()):
            print(f"{agente:<28} {c['chiamate']:>4} chiamate, {c['salite']:>3} salite "
                  f"({c['salite_sforzo']} di sforzo); dopo un fallimento: "
                  f"{c['ripresa_senza_salire']} riuscite senza salire, "
                  f"{c['fallita_di_nuovo']} fallite di nuovo")
        return 0

    # Hook: qualunque cosa succeda, esce 0 e non scrive su stdout.
    try:
        dato = json.loads(sys.stdin.read() or "{}")
        if isinstance(dato, dict):
            testo = json.dumps(decidi(dato, a.agenti), ensure_ascii=False) + "\n"
            for dove in dict.fromkeys([registro, REGISTRO_LOCALE]):  # ripiego se il condiviso cade
                try:
                    dove.parent.mkdir(parents=True, exist_ok=True)
                    with dove.open("a", encoding="utf-8") as f:
                        f.write(testo)
                    break
                except OSError as e:
                    print(f"scala_modelli: {dove}: {e}", file=sys.stderr)
    except Exception as e:  # noqa: BLE001 — un registro non deve mai fermare un agente
        print(f"scala_modelli: {e}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
