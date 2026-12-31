"""dmcore.permessi — i permessi di scrittura si applicano e si provano (R-314, ADR-0193 §7).

Tre cose, e nessuna è di fiducia:

1. **La dichiarazione.** `SCRIVE_COMANDI` dice per ogni sottocomando di `dm.py`
   se scrive. `scrive = True` vuol dire che *almeno un modo* del comando scrive
   file; `False` che nessun modo scrive. Nel dubbio è `True`: il costo di un
   falso `True` è un comando rifiutato in sola lettura, quello di un falso
   `False` è canone scritto di nascosto (R-235 ne trovò sei nel manifest).
2. **L'applicazione.** `rifiuto_sola_lettura(voce)` dice perché un comando
   non parte in sola lettura; `dm.py --sola-lettura` lo usa prima di lanciare
   qualunque cosa. Un comando senza dichiarazione è rifiutato come uno che scrive.
3. **La prova.** `istantanea()` fotografa i file di una radice, `toccati()` dice
   che cosa è cambiato fra due foto, `misura_comando()` lancia un comando e
   restituisce i file toccati, e `controlla_dichiarazione()` li confronta con
   `scrive`. Il test di contratto la usa sui comandi dichiarati di sola lettura.

Limite dichiarato: la prova vede solo i file che cambiano dentro la radice che
si fotografa, con gli argomenti che il test sceglie. Non vede una scrittura
fuori dalla radice, né un modo del comando che il test non lancia: per questo
`True` è il valore di riserva e la prova gira solo sui `False`.
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import sys
from pathlib import Path

#: Sottocomando di `dm.py` → (scrive?, perché). Aggiornare qui quando ne nasce uno:
#: `dm.py registro --check` boccia un comando che manca e una voce che non esiste.
SCRIVE_COMANDI: dict[str, tuple[bool, str]] = {
    "api": (False, "serve in sola lettura; --allow-write è rifiutato in sola lettura da dm.py"),
    "ambiente": (True, "installa e ripristina l'ambiente di sviluppo"),
    "asset": (True, "costruisce asset e texture nel repo"),
    "bestiario": (True, "estrae, deriva e rigenera schede del Bestiario"),
    "booklet": (True, "scrive HTML e PDF dei booklet"),
    "corredo": (True, "scrive i volumi e i PDF della serata"),
    "doctor": (False, "controlla e non scrive"),
    "dossier": (True, "scrive il dossier del DM"),
    "gruppo": (True, "crea i file di un gruppo nuovo"),
    "handout": (True, "scrive handout Homebrewery"),
    "hype": (True, "avvia Homebrewery e può scrivere file e container"),
    "mappa-dipinta": (True, "prepara e scrive pianta, strati e misure; --lancia spinge un kernel su Kaggle"),
    "maps": (True, "scrive SVG e piante accanto ai sorgenti"),
    "integrazioni": (True, "abilita e disabilita riscrivono integrazioni.toml"),
    "plugin": (False, "valida plugin.toml e stampa lo schema"),
    "post": (True, "aggiorna gli XP e prepara lo stato di sessione"),
    "prep": (True, "con --refresh rigenera il catalogo dei mostri"),
    "prompts": (True, "con -o scrive le schede dei prompt"),
    "prosa": (True, "alcune azioni riscrivono testi"),
    "recap": (True, "scrive il recap di sessione"),
    "regola": (False, "consulta i dati dei sistemi in sola lettura"),
    "regole": (True, "gli estrattori riscrivono i dati dei plugin di sistema"),
    "registro": (False, "stampa e verifica il registro; --emit-openapi è rifiutato in sola lettura da dm.py"),
    "session": (True, "chiude la sessione e scrive canone"),
    "sistemi": (False, "elenca e controlla i sistemi di gioco"),
    "skills": (True, "ricostruisce e sincronizza le skill"),
    "volume": (True, "esegue la catena editoriale e scrive i PDF"),
}

IGNORATE = {".git", "__pycache__", "node_modules", ".pytest_cache", ".ruff_cache"}


def scrive_di(sottocomando: str) -> bool | None:
    """La dichiarazione di un sottocomando di `dm.py`, o None se manca."""
    voce = SCRIVE_COMANDI.get(sottocomando)
    return voce[0] if voce else None


def rifiuto_sola_lettura(voce: dict) -> str | None:
    """Perché una voce del registro non parte in sola lettura, o None se può partire."""
    if voce.get("scrive") is False:
        return None
    if voce.get("scrive") is None:
        return f"«{voce['chiave']}» non dichiara se scrive: in sola lettura non parte"
    perche = SCRIVE_COMANDI.get(voce["chiave"].removeprefix("dm "), (True, ""))[1]
    return (f"«{voce['chiave']}» scrive file" + (f" ({perche})" if perche else "")
            + ": in sola lettura non parte. Si lancia senza --sola-lettura, su un ramo di gruppo (ADR-0007).")


def istantanea(radice: str | Path) -> dict[str, str]:
    """Il contenuto (sha256) di ogni file sotto `radice`, esclusi `.git` e le cache."""
    base = Path(radice)
    foto: dict[str, str] = {}
    for dirpath, dirnames, nomi in os.walk(base):
        dirnames[:] = [d for d in dirnames if d not in IGNORATE]
        for n in nomi:
            p = Path(dirpath) / n
            try:
                foto[str(p.relative_to(base))] = hashlib.sha256(p.read_bytes()).hexdigest()
            except OSError:
                foto[str(p.relative_to(base))] = "illeggibile"
    return foto


def istantanea_git(radice: str | Path) -> dict[str, str]:
    """Come `istantanea`, ma per un repo grande: i file cambiati o nuovi secondo git,
    col loro contenuto. Due foto uguali vogliono dire nessun file toccato.

    Non vede i file che git ignora né una riscrittura con lo stesso contenuto.
    Legge `status -z`, che non mette i nomi fra virgolette: i nomi con accenti o
    virgolette si leggono giusti."""
    out = subprocess.run(["git", "-c", "core.quotePath=false", "status", "--porcelain=v1", "-z", "-uall"],
                         cwd=radice, capture_output=True, check=True).stdout.decode("utf-8", "replace")
    voci = out.split("\0")
    foto: dict[str, str] = {}
    i = 0
    while i < len(voci):
        voce = voci[i]
        i += 1
        if len(voce) < 4:
            continue
        nome = voce[3:]
        if voce[0] in "RC":            # rinomina o copia: il nome vecchio è il campo dopo
            i += 1
        p = Path(radice) / nome
        foto[nome] = hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else "assente"
    return foto


def toccati(prima: dict[str, str], dopo: dict[str, str]) -> list[str]:
    """I file nuovi, spariti o cambiati fra due foto."""
    return sorted(k for k in set(prima) | set(dopo) if prima.get(k) != dopo.get(k))


def misura_comando(argv: list[str], radice: str | Path, git: bool = False,
                   timeout: int = 300) -> tuple[int, list[str]]:
    """Lancia `argv` con cwd = `radice` e restituisce (codice, file toccati)."""
    foto = istantanea_git if git else istantanea
    prima = foto(radice)
    r = subprocess.run(argv, cwd=radice, capture_output=True, text=True, timeout=timeout)
    return r.returncode, toccati(prima, foto(radice))


def controlla_dichiarazione(chiave: str, scrive: bool | None, file_toccati: list[str]) -> str | None:
    """Il difetto di una dichiarazione contraddetta dalla misura, o None."""
    if scrive is False and file_toccati:
        return (f"«{chiave}» dichiara di non scrivere ma ha toccato "
                f"{len(file_toccati)} file: {', '.join(file_toccati[:5])}")
    return None


def comando_python(*args: str) -> list[str]:
    return [sys.executable, *args]


def rifiuto_di_sottocomando(sottocomando: str) -> str | None:
    """Il rifiuto in sola lettura di un sottocomando di `dm.py`, o None se può partire."""
    return rifiuto_sola_lettura({"chiave": f"dm {sottocomando}", "scrive": scrive_di(sottocomando)})
