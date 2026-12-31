"""dmcore.doctor_plugin — il verificatore di ogni plugin e `dm.py doctor` per plugin (R-313, ADR-0193).

Ogni plugin acceso espone `dm_verifica()`: una lista di controlli
`{controllo, stato, motivo, luogo}` con `stato` fra `ok`, `avviso`, `errore` e `saltato`
(un controllo che il plugin dichiara di non aver fatto, con il motivo). Il doctor li raccoglie,
li attribuisce al plugin e dice il luogo (file e riga, dipendenza mancante, permesso, porta).

Un plugin che non si carica, un `plugin.toml` fuori contratto, un hook che lancia un errore o
un controllo malformato sono errori del plugin, non un'eccezione del doctor.

**Il doctor esegue il codice dei plugin accesi** (il modulo e `dm_verifica`), con tutti i
privilegi di `dm.py`. Limiti dichiarati: il verificatore non vede un servizio remoto che
risponde ma sbaglia; non mette un limite di tempo a un hook che si blocca; non rileva un hook che
scrive file (il doctor è dichiarato di sola lettura, ma un plugin acceso è codice del repo). Tutto
ciò che l'hook stampa viene scartato e segnalato con un avviso, perché `--json` resti un solo
oggetto. `SystemExit` dentro il modulo o l'hook è un errore del plugin, non l'uscita del doctor.
"""
from __future__ import annotations

import contextlib
import io
from collections import Counter
from pathlib import Path
from typing import Any

from . import integrazioni as ig
from . import plugin_manifest as pm

STATI = ("ok", "avviso", "errore", "saltato")
CAMPI = ("controllo", "stato", "motivo", "luogo")
VERSIONE = 1


def _c(controllo: str, stato: str, motivo: str, luogo: str = "") -> dict:
    return {"controllo": controllo, "stato": stato, "motivo": motivo, "luogo": luogo}


def _testo(v: Any) -> str:
    return "" if v is None else str(v)


def _normalizza(nome: str, grezzo: Any) -> list[dict]:
    """I controlli che un hook ha restituito, o un errore che dice che cosa non va nella forma."""
    if grezzo is None:
        return [_c(f"{nome}.dm_verifica", "saltato", "il plugin non implementa dm_verifica")]
    if not isinstance(grezzo, list):
        return [_c(f"{nome}.dm_verifica", "errore", f"deve restituire una lista di controlli, non {type(grezzo).__name__}")]
    out: list[dict] = []
    for i, x in enumerate(grezzo):
        if not isinstance(x, dict) or any(k not in x for k in ("controllo", "stato")):
            out.append(_c(f"{nome}.dm_verifica[{i}]", "errore",
                          "controllo malformato: servono almeno «controllo» e «stato»"))
            continue
        if x["stato"] not in STATI:
            out.append(_c(str(x.get("controllo", f"{nome}.dm_verifica[{i}]")), "errore",
                          f"stato «{x['stato']}» non previsto ({', '.join(STATI)})"))
            continue
        out.append(_c(str(x["controllo"]), x["stato"], _testo(x.get("motivo")), _testo(x.get("luogo"))))
    return out


def verifica_plugin(radice: Path, nome: str, voce: dict) -> list[dict]:
    """I controlli di un plugin: contratto di `plugin.toml`, caricamento, nomi e firme degli hook, `dm_verifica`."""
    cart_rel = voce.get("cartella", "")
    if not ig.acceso(voce):
        return [_c(f"{nome}.acceso", "saltato", "il plugin è spento in integrazioni.toml: nessun controllo", ig.FILE)]
    try:
        cart = ig.cartella_del_plugin(radice, cart_rel)
    except ig.ErroreCaricamento as e:
        return [_c(f"{nome}.cartella", "errore", str(e), ig.FILE)]
    out: list[dict] = []
    for d in pm.controlla(cart):
        out.append(_c(f"{nome}.plugin_toml", "errore", d["messaggio"], f"{cart_rel}/{pm.FILE}:{d['riga']}"))
    if out:
        return out + [_c(f"{nome}.dm_verifica", "saltato", "plugin.toml fuori contratto: il plugin non si carica")]
    out.append(_c(f"{nome}.plugin_toml", "ok", "plugin.toml rispetta il contratto", f"{cart_rel}/{pm.FILE}"))
    muto = io.StringIO()
    with contextlib.redirect_stdout(muto), contextlib.redirect_stderr(muto):
        try:
            mod = ig.carica_modulo(radice, nome, voce)
        except (ig.ErroreCaricamento, SystemExit) as e:
            return out + [_c(f"{nome}.caricamento", "errore", _uscita(e), f"{cart_rel}/{pm.FILE}")]
        difetto = ig.difetto_degli_hook(nome, mod)
        if difetto:
            out.append(_c(f"{nome}.hook", "errore", difetto, cart_rel))
        f = getattr(mod, "dm_verifica", None)
        if not callable(f):
            return out + _normalizza(nome, None) + _rumore(nome, muto)
        try:
            grezzo = f()
        except (Exception, SystemExit) as e:  # un hook rotto è un esito del plugin, non un crollo
            return out + [_c(f"{nome}.dm_verifica", "errore", f"l'hook lancia {_uscita(e)}", cart_rel)] + _rumore(nome, muto)
    return out + _normalizza(nome, grezzo) + _rumore(nome, muto)


def _uscita(e: BaseException) -> str:
    return f"SystemExit({e.code})" if isinstance(e, SystemExit) else (
        str(e) if isinstance(e, ig.ErroreCaricamento) else f"{type(e).__name__}: {e}")


def _rumore(nome: str, muto: io.StringIO) -> list[dict]:
    n = len(muto.getvalue())
    return [_c(f"{nome}.stdout", "avviso", f"il plugin ha stampato {n} caratteri: scartati per non rompere --json")] if n else []


def raccogli(radice: Path = ig.ROOT, solo: str | None = None) -> dict[str, Any]:
    """Il rapporto dei plugin: `{versione, ok, errori, avvisi, plugin: {nome: {stato, controlli}}}`."""
    try:
        elenco = ig.leggi(radice)
    except ig.ErroreCaricamento as e:
        return {"versione": VERSIONE, "ok": False, "errori": 1, "avvisi": 0, "saltati": 0, "plugin": {
            "integrazioni": {"stato": "errore", "controlli": [_c("integrazioni.leggi", "errore", str(e), ig.FILE)]}}}
    if solo is not None and solo not in elenco:
        return {"versione": VERSIONE, "ok": False, "errori": 1, "avvisi": 0, "saltati": 0, "plugin": {
            solo: {"stato": "errore", "controlli": [_c(f"{solo}.elenco", "errore",
                                                       f"il plugin «{solo}» non è in {ig.FILE}", ig.FILE)]}}}
    plugin: dict[str, Any] = {}
    for nome, voce in sorted(elenco.items()):
        if solo is not None and nome != solo:
            continue
        controlli = verifica_plugin(Path(radice), nome, voce)
        stati = {c["stato"] for c in controlli}
        stato = ("errore" if "errore" in stati else "avviso" if "avviso" in stati
                 else "saltato" if stati == {"saltato"} else "ok")
        plugin[nome] = {"stato": stato, "controlli": controlli}
    conta = Counter(c["stato"] for p in plugin.values() for c in p["controlli"])
    return {"versione": VERSIONE, "ok": conta["errore"] == 0, "errori": conta["errore"],
            "avvisi": conta["avviso"], "saltati": conta["saltato"], "plugin": plugin}


def testo(rapporto: dict[str, Any]) -> list[str]:
    """Le righe per chi legge: un titolo per plugin e un controllo per riga col suo luogo."""
    segni = {"ok": "✓", "avviso": "⚠", "errore": "✗", "saltato": "○"}
    righe: list[str] = []
    for nome, p in rapporto["plugin"].items():
        righe.append(f"plugin {nome}: {p['stato']}")
        for c in p["controlli"]:
            luogo = f" [{c['luogo']}]" if c["luogo"] else ""
            righe.append(f"  {segni[c['stato']]} {c['controllo']}: {c['motivo']}{luogo}")
    if not rapporto["plugin"]:
        righe.append("nessun plugin in integrazioni.toml")
    return righe
