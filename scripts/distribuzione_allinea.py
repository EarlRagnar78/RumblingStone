#!/usr/bin/env python3
"""Allineamento di EarlRagnar78/Rumblingstone a una release stable (R-138, ADR-0162).

Un solo senso: dal tag di gsamuele78 al repo di distribuzione. Costruisce un commit
con l'albero del tag sopra il `main` di destinazione (fast-forward, niente conflitti:
vince gsamuele78), lo spinge su `allineamento/<tag>`, apre la PR con l'elenco dei file
che sovrascrive e accende l'auto-merge in squash.

Senza `--applica` non scrive nulla e stampa il piano. Prima di scrivere ricontrolla che `main` di destinazione
sia ancora la base del piano; dopo la PR chiude le altre PR `allineamento/*` più vecchie, aperte su `main` (solo lassù). Prima della prima PR crea il ramo
`archivio/pre-allineamento` dal `main` di destinazione, se manca; se non riesce, si ferma.
Si rifiuta di partire se il tag non è una stable (vX.Y.Z), se destinazione o regole non
sono a posto, se il tag è più vecchio dell'ultima stable locale (salvo `--consenti-vecchio`) o non sta sulla storia
di main, o se l'albero del tag contiene indirizzi e-mail non anonimi.
`chiudi_altre` chiude solo le PR con tag strettamente minore del corrente, anche quando l'albero è già allineato.
Solo stdlib, `git` e `gh` del runner. Il token si legge da DISTRIB_TOKEN, mai da argv.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import distribuzione_dry_run as dry  # noqa: E402

DEST = dry.DEST
SORGENTE = "gsamuele78/RumblingStone"  # lì si fa lo sviluppo: questo script non vi scrive mai (Jfs, 5/12)
ARCHIVIO = "archivio/pre-allineamento"
ATTESA_UNIONE = 600  # secondi: l'auto-merge aspetta i controlli lassù
STABLE = re.compile(r"^v\d+\.\d+\.\d+$")
# indirizzi che non identificano una persona: noreply@ su qualsiasi dominio, il noreply di GitHub, domini di esempio, git@
EMAIL = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
EMAIL_OK = re.compile(r"(@users\.noreply\.github\.com|@noreply\.|@example\.|^noreply@|^git@)", re.I)
MAX_FILE_IN_PR = 40
# pagine di terzi salvate come fonte (indirizzi di altri, già pubblici nel repo): non sono dati di Jfs
ESCLUSI = [":(exclude)Bestiario/pregen-pcgen", ":(exclude)00_Red Hand Of Doom", ":(icase,exclude)*license*"]


def tag_stable(tag: str) -> list[str]:
    """Una release stable è vX.Y.Z; i candidati (-rc, -beta) non si distribuiscono."""
    return [] if STABLE.fullmatch(tag or "") else [f"«{tag}» non è una release stable (vX.Y.Z)"]


def chiave_versione(tag: str) -> tuple[int, int, int]:
    return tuple(int(x) for x in tag[1:].split("."))  # type: ignore[return-value]


def tag_vecchio(tag: str, tutti: list[str], consenti: bool = False) -> list[str]:
    """Un tag più vecchio dell'ultima stable non si distribuisce (porterebbe indietro la destinazione), salvo scelta esplicita."""
    stabili = [t for t in tutti if STABLE.fullmatch(t)]
    ultima = max(stabili, key=chiave_versione, default=None)
    if consenti or ultima is None or chiave_versione(tag) >= chiave_versione(ultima):
        return []
    return [f"«{tag}» è più vecchio dell'ultima stable {ultima}: serve --consenti-vecchio per distribuirlo"]


def tag_su_main(tag: str, cartella: str = ".") -> list[str]:
    """Il tag deve esistere ed essere un antenato della testa (main): un tag su un ramo laterale non si distribuisce."""
    r = subprocess.run(  # nosemgrep: python.lang.security.audit.dangerous-subprocess-use-audit
        ["git", "merge-base", "--is-ancestor", f"refs/tags/{tag}", "HEAD"], cwd=cartella, capture_output=True, text=True, timeout=60)
    if r.returncode == 0:
        return []
    if r.returncode == 1:
        return [f"«{tag}» non sta sulla storia di main"]
    return [f"«{tag}» non verificabile sulla storia di main: {r.stderr.strip()[:150]}"]


def email_personali(testo: str) -> list[str]:
    """Indirizzi e-mail trovati in `testo` che non sono anonimi (limite: non vede altri dati personali)."""
    return sorted({m for m in re.findall(EMAIL, testo) if not EMAIL_OK.search(m)})


AMMESSE = "plans/distribuzione-email-ammesse.txt"


def ammesse(cartella: str = ".") -> set[str]:
    """Indirizzi di terzi già rivisti (crediti, librerie, esempi), uno per riga, dal `main` che lancia il job."""
    f = Path(cartella) / AMMESSE
    righe = f.read_text(encoding="utf-8").splitlines() if f.exists() else []
    return {x.strip().lower() for x in righe if x.strip() and not x.startswith("#")}


def controllo_dati_personali(tag: str, cartella: str = ".") -> list[str]:
    """Il cancello degli indirizzi. `tag` può essere anche `HEAD`: la CI lo lancia sull'albero committato prima del tag (R-138)."""
    rif = tag if tag == "HEAD" else f"refs/tags/{tag}"
    r = subprocess.run(  # nosemgrep: python.lang.security.audit.dangerous-subprocess-use-audit
        ["git", "grep", "-I", "-h", "-o", "-E", EMAIL, rif, "--", ".", *ESCLUSI],
        cwd=cartella, capture_output=True, text=True, timeout=300)
    if r.returncode not in (0, 1):
        return [f"controllo dati personali non riuscito: {r.stderr.strip()[:150]}"]
    trovati = [m for m in email_personali(r.stdout) if m.lower() not in ammesse(cartella)]
    if not trovati:
        return []
    # i valori non si stampano: finirebbero nel log pubblico del job
    return [f"{len(trovati)} indirizzi e-mail non anonimi nell'albero del tag: ripulire e rifare il tag, o rivederli in {AMMESSE}"]


def corpo_pr(tag: str, nostri: int, loro: int, file_diversi: list[str], totale: int) -> str:
    elenco = "\n".join(f"- `{n}`" for n in file_diversi[:MAX_FILE_IN_PR])
    altri = f"\n- … e altri {totale - MAX_FILE_IN_PR}" if totale > MAX_FILE_IN_PR else ""
    return (
        f"Allineamento automatico alla release stable **{tag}** di gsamuele78/RumblingStone "
        f"([ADR-0162](https://github.com/gsamuele78/RumblingStone/blob/main/plans/adr/"
        f"ADR-0162-la-distribuzione-su-earlragnar78-e-un-allineamento-automatico-a-ogni-stable.md)).\n\n"
        f"L'albero di questa PR è quello del tag: in caso di differenza vince gsamuele78. "
        f"Lo stato precedente di `main` resta nel ramo `{ARCHIVIO}`.\n\n"
        f"Prima dell'allineamento: {nostri} commit solo di gsamuele78, {loro} solo qui. "
        f"File che cambiano o spariscono: **{totale}**.\n\n{elenco}{altri}\n\n"
        f"Auto-merge in squash acceso: si unisce da sola quando i controlli passano.\n"
    )


def _gh(args: list[str], token: str, corpo: dict | None = None):
    r = subprocess.run(  # nosemgrep: python.lang.security.audit.dangerous-subprocess-use-audit
        ["gh", "api", *args, *(["--input", "-"] if corpo is not None else [])], capture_output=True, text=True, timeout=90,
        input=json.dumps(corpo) if corpo is not None else None,
        env={**os.environ, "GH_TOKEN": token})
    if r.returncode:
        raise RuntimeError(f"gh api {args[0] if args[0][0] != '-' else args[1]}: {r.stderr.strip()[:200]}")
    return json.loads(r.stdout) if r.stdout.strip() else {}


def vincolo_sola_destinazione(dest: str) -> None:
    """Le scritture vanno solo su EarlRagnar78/Rumblingstone: né rami, né tag, né file su gsamuele78."""
    if dest != DEST or dest.lower() == SORGENTE.lower():
        raise RuntimeError(f"scrittura rifiutata: solo {DEST} si può scrivere, non «{dest}»")


def _scrivi(args: list[str], token: str, dest: str, corpo: dict | None = None):
    """Unica porta delle scritture via API: il percorso deve stare sotto il repo di destinazione."""
    vincolo_sola_destinazione(dest)
    percorso = next(x for x in args if x.startswith("repos/") or x == "graphql")
    if percorso != "graphql" and not percorso.startswith(f"repos/{dest}/"):
        raise RuntimeError(f"scrittura rifiutata fuori da {dest}: {percorso}")
    return _gh(args, token, corpo)


def _git(args: list[str], cartella: str, env: dict | None = None) -> str:
    return dry._run(["git", *args], cartella, env)


def _sha_ramo(ramo: str, dest: str, token: str) -> str | None:
    """Lo sha di un ramo della destinazione, o None se il ramo non esiste (404); ogni altro errore sale."""
    try:
        r = _gh([f"repos/{dest}/git/ref/heads/{ramo}"], token)
    except RuntimeError as e:
        if "404" in str(e) or "Not Found" in str(e):
            return None
        raise
    try:
        return r["object"]["sha"]
    except (KeyError, TypeError) as e:
        raise RuntimeError(f"risposta inattesa sul ramo {ramo} di {dest}: {type(e).__name__}") from e


def albero_allineato(tag: str, base: str, cartella: str = ".") -> str:
    """Albero del tag, ma con `.github/` quello di destinazione: i workflow di sviluppo e i segreti DISTRIB_*
    non vanno su EarlRagnar78 (e il push non chiederebbe il permesso `workflows` all'App)."""
    with tempfile.TemporaryDirectory() as d:
        env = {**os.environ, "GIT_INDEX_FILE": str(Path(d) / "indice")}
        _git(["read-tree", f"refs/tags/{tag}"], cartella, env)
        _git(["rm", "-r", "--cached", "--force", "--quiet", "--ignore-unmatch", ".github"], cartella, env)
        if _git(["ls-tree", base, ".github"], cartella).strip():
            _git(["read-tree", "--prefix=.github/", f"{base}:.github"], cartella, env)
        return _git(["write-tree"], cartella, env).strip()


def confronto(tag: str, base: str, cartella: str = ".") -> dict:
    """L'albero che si vuole sulla destinazione (tag, con `.github/` di `base`) e i file che lo separano da `base`."""
    albero = albero_allineato(tag, base, cartella)
    nomi = [n for n in _git(["diff", "--name-only", base, albero], cartella).split("\n") if n]
    return {"albero": albero, "nomi": nomi}


def piano(tag: str, dest: str, token: str, cartella: str = ".", consenti_vecchio: bool = False) -> dict:
    """Misure e condizioni, senza scrivere. `problemi` vuoto vuol dire che si può applicare."""
    problemi = tag_stable(tag)
    out: dict = {"destinazione": dest, "tag": tag}
    if problemi:
        return {**out, "problemi": problemi}
    problemi += tag_su_main(tag, cartella)
    if not problemi:
        tutti = _git(["tag", "--list", "v*"], cartella).split()
        problemi += tag_vecchio(tag, tutti, consenti_vecchio)
    if problemi:
        return {**out, "problemi": problemi}
    problemi += controllo_dati_personali(tag, cartella)
    repo = _gh([f"repos/{dest}"], token)
    problemi += dry.impostazioni(repo)
    regole = _gh([f"repos/{dest}/rules/branches/main"], token)
    problemi += dry.regole_main(regole)
    for r in regole:
        n = (r.get("parameters") or {}).get("required_approving_review_count", 0)
        if r.get("type") == "pull_request" and n:
            problemi.append(f"la regola chiede {n} approvazioni: l'auto-merge non partirebbe")
    url = f"https://github.com/{dest}.git"
    env = dry._env_git(token)
    _git(["fetch", "--quiet", "--no-tags", url, "main"], cartella, env)
    base = _git(["rev-parse", "FETCH_HEAD"], cartella).strip()
    nomi = confronto(tag, base, cartella)["nomi"]  # contro l'albero voluto, non contro il tag grezzo: niente PR vuote
    nostri = int(_git(["rev-list", "--count", f"FETCH_HEAD..refs/tags/{tag}"], cartella))
    loro = int(_git(["rev-list", "--count", f"refs/tags/{tag}..FETCH_HEAD"], cartella))
    out.update({"base_destinazione": base, "commit_nostri": nostri, "commit_loro": loro,
                "file_diversi": len(nomi), "primi_file": nomi[:20], "gia_allineato": not nomi,
                "ramo_pr": f"allineamento/{tag}", "ramo_archivio": ARCHIVIO})
    out["_nomi"] = nomi
    out["problemi"] = problemi
    return out


def _controlla_base(p: dict, dest: str, token: str) -> str | None:
    """Prima di scrivere: `main` di destinazione è ancora la base del piano, e l'archivio (se c'è) è la sua storia."""
    base = p["base_destinazione"]
    attuale = _sha_ramo("main", dest, token)
    if attuale != base:
        raise RuntimeError(f"main di {dest} è cambiato dopo il piano ({str(attuale)[:9]} invece di {base[:9]}): ripianificare e rilanciare")
    archivio = _sha_ramo(ARCHIVIO, dest, token)
    if archivio is not None and archivio != base:
        # alle release successive main è avanzato sull'archivio: va bene se l'archivio è un suo antenato
        stato = _gh([f"repos/{dest}/compare/{archivio}...{base}"], token).get("status")
        if stato != "ahead":
            raise RuntimeError(f"il ramo {ARCHIVIO} ({archivio[:9]}) non è nella storia di main ({base[:9]}, confronto: {stato}): mi fermo, serve un controllo a mano")
    return archivio


def _main_invariato(p: dict, dest: str, token: str) -> None:
    """Ripete il controllo sulla corsa: `main` di destinazione deve essere ancora la base del piano."""
    attuale = _sha_ramo("main", dest, token)
    if attuale != p["base_destinazione"]:
        raise RuntimeError(f"main di {dest} è cambiato durante l'allineamento ({str(attuale)[:9]} invece di {p['base_destinazione'][:9]}): ripianificare e rilanciare")


def _stesso_repo(x: dict | None, dest: str) -> bool:
    return ((x or {}).get("full_name") or "").lower() == dest.lower()


def _pr_su_main(pr: dict, dest: str) -> bool:
    """La PR sta sulla destinazione: base `main` del repo e ramo di testa nello stesso repo (niente fork)."""
    b, h = pr.get("base") or {}, pr.get("head") or {}
    return b.get("ref") == "main" and _stesso_repo(b.get("repo"), dest) and _stesso_repo(h.get("repo"), dest)


def chiudi_altre(ramo: str, dest: str, token: str) -> list[int]:
    """Chiude, solo sulla destinazione, le PR `allineamento/<tag>` aperte su main con tag strettamente minore del corrente."""
    vincolo_sola_destinazione(dest)
    corrente = ramo.removeprefix("allineamento/")
    if not STABLE.fullmatch(corrente):
        return []
    chiuse = []
    for pr in _gh([f"repos/{dest}/pulls?state=open&base=main&per_page=100"], token):
        testa = (pr.get("head") or {}).get("ref", "")
        altro = testa.removeprefix("allineamento/")
        if (not testa.startswith("allineamento/") or testa == ramo or not STABLE.fullmatch(altro)
                or chiave_versione(altro) >= chiave_versione(corrente) or not _pr_su_main(pr, dest)):
            continue
        _scrivi(["-X", "POST", f"repos/{dest}/issues/{pr['number']}/comments"], token, dest,
                {"body": f"Chiusa dall'allineamento automatico: superata da `{ramo}`, che porta l'albero di una release più recente."})
        _scrivi(["-X", "PATCH", f"repos/{dest}/pulls/{pr['number']}"], token, dest, {"state": "closed"})
        chiuse.append(pr["number"])
    return chiuse


def applica(p: dict, tag: str, dest: str, token: str, cartella: str = ".", esito: dict | None = None) -> dict:
    """Le scritture, nell'ordine: archivio, ramo, PR, auto-merge, chiusura delle PR superate. Ognuna si può ripetere.

    `esito` si riempie man mano: se una scrittura cade, chi ha passato il dizionario sa cosa era già stato scritto."""
    vincolo_sola_destinazione(dest)
    esito = {} if esito is None else esito
    if p["gia_allineato"]:
        esito.update({"scritto": False, "motivo": "l'albero di destinazione è già quello del tag"})
        esito["chiuse"] = chiudi_altre(p["ramo_pr"], dest, token)
        if esito["chiuse"]:
            esito["scritto"] = True
        return esito
    env = dry._env_git(token)
    url = f"https://github.com/{dest}.git"
    if _controlla_base(p, dest, token) is None:
        try:
            _scrivi(["-X", "POST", f"repos/{dest}/git/refs"], token, dest,
                    {"ref": f"refs/heads/{ARCHIVIO}", "sha": p["base_destinazione"]})
            esito["archivio"] = "creato"
            esito["scritto"] = True
        except RuntimeError:
            if _sha_ramo(ARCHIVIO, dest, token) is None:
                raise  # non è la corsa con un altro run: mi fermo
            esito["archivio"] = "già presente (creato da un altro run)"
        if _sha_ramo(ARCHIVIO, dest, token) is None:
            raise RuntimeError("il ramo d'archivio non risulta creato: mi fermo")
    else:
        esito["archivio"] = "già presente"
    ramo = p["ramo_pr"]
    ident = {**env, "GIT_AUTHOR_NAME": "rumblingstone-distribuzione", "GIT_COMMITTER_NAME": "rumblingstone-distribuzione",
             "GIT_AUTHOR_EMAIL": "distribuzione@users.noreply.github.com",
             "GIT_COMMITTER_EMAIL": "distribuzione@users.noreply.github.com"}
    albero = albero_allineato(tag, p["base_destinazione"], cartella)
    data = _git(["log", "-1", "--format=%cI", f"refs/tags/{tag}"], cartella).strip()
    ident = {**ident, "GIT_AUTHOR_DATE": data, "GIT_COMMITTER_DATE": data}  # stesso tag, stesso commit: il rilancio non rifà i controlli
    sha = _git(["commit-tree", albero, "-p", p["base_destinazione"],
                "-m", f"Allineamento a {tag} (R-138, ADR-0162)"], cartella, ident).strip()
    atteso = _sha_ramo(ramo, dest, token) or ""  # vuoto = il ramo non deve esistere: se un altro run l'ha creato, il push si rifiuta
    _git(["push", "--quiet", url, f"{sha}:refs/heads/{ramo}", f"--force-with-lease=refs/heads/{ramo}:{atteso}"], cartella, env)
    esito["commit"] = sha
    esito["scritto"] = True
    _main_invariato(p, dest, token)
    # riusa la PR solo se è una sola e sta davvero su main della destinazione; due candidate sono un'ambiguità
    candidate = [x for x in _gh([f"repos/{dest}/pulls?state=open&head={dest.split('/')[0]}:{ramo}&per_page=100"], token)
                 if _pr_su_main(x, dest) and (x.get("head") or {}).get("ref") == ramo]
    if len(candidate) > 1:
        raise RuntimeError(f"{len(candidate)} PR aperte su {ramo}: mi fermo, ne serve una sola")
    if candidate:
        pr = candidate[0]
        esito["pr"] = "già aperta, aggiornata"
    else:
        pr = _scrivi(["-X", "POST", f"repos/{dest}/pulls"], token, dest, {
            "title": f"Allineamento alla release {tag}", "head": ramo, "base": "main",
            "body": corpo_pr(tag, p["commit_nostri"], p["commit_loro"], p["_nomi"], p["file_diversi"])})
        esito["pr"] = "aperta"
    esito["numero"] = pr["number"]
    if not _stesso_repo((pr.get("base") or {}).get("repo"), dest):
        raise RuntimeError("la PR non dichiara di stare sulla destinazione (base.repo assente o diverso): mi fermo")
    try:
        _scrivi(["graphql", "-f", "query=mutation($id:ID!){enablePullRequestAutoMerge(input:{pullRequestId:$id,mergeMethod:SQUASH}){pullRequest{autoMergeRequest{enabledAt}}}}",
                 "-f", f"id={pr['node_id']}"], token, dest)
        esito["auto_merge"] = True
    except RuntimeError as e:
        # senza controlli obbligatori la PR è già «clean» e l'auto-merge non si accende: si unisce in squash, sempre lassù
        if "clean" not in str(e).lower():
            raise
        _main_invariato(p, dest, token)
        _scrivi(["-X", "PUT", f"repos/{dest}/pulls/{pr['number']}/merge"], token, dest, {"merge_method": "squash", "sha": sha})
        esito["auto_merge"] = "unita subito: nessun controllo obbligatorio"
    esito["chiuse"] = chiudi_altre(ramo, dest, token)
    return esito


def _esiste(args: list[str], token: str) -> dict | None:
    """Una GET che può rispondere 404: None se non c'è, ogni altro errore sale."""
    try:
        return _gh(args, token)
    except RuntimeError as e:
        if "404" in str(e) or "Not Found" in str(e):
            return None
        raise


def pubblica(tag: str, dest: str, token: str, cartella: str = ".", attesa: int = 0, passo: int = 20, esito: dict | None = None) -> dict:
    """Dopo l'unione, mette su EarlRagnar78 il tag e la Release del tag di gsamuele78 (ADR-0162).

    Tag e Release stanno sul `main` di destinazione, ma solo se il suo albero è quello voluto per il tag
    (`albero_allineato`): un `main` che non è ancora (o non è più) allineato non si tagga. Il tag è leggero,
    non si sposta se esiste già altrove, e la Release non si rifà se c'è. Si può ripetere. `attesa` sono i secondi
    da aspettare l'unione dell'auto-merge, che non è istantanea."""
    vincolo_sola_destinazione(dest)
    esito = {} if esito is None else esito
    url = f"https://github.com/{dest}.git"
    env = dry._env_git(token)
    scadenza = time.monotonic() + attesa
    while True:
        _git(["fetch", "--quiet", "--no-tags", url, "main"], cartella, env)
        testa = _git(["rev-parse", "FETCH_HEAD"], cartella).strip()
        if _git(["rev-parse", f"{testa}^{{tree}}"], cartella).strip() == albero_allineato(tag, testa, cartella):
            break
        if time.monotonic() >= scadenza:
            esito["pubblicato"] = "main di destinazione non ha ancora l'albero del tag: tag e Release non creati"
            return esito
        time.sleep(passo)
    rif = _esiste([f"repos/{dest}/git/ref/tags/{tag}"], token)
    if rif is None:
        _scrivi(["-X", "POST", f"repos/{dest}/git/refs"], token, dest, {"ref": f"refs/tags/{tag}", "sha": testa})
        esito["tag"] = f"creato su {testa[:9]}"
        esito["scritto"] = True
    else:
        esito["tag"] = f"già presente su {str(rif['object']['sha'])[:9]}"
    if _esiste([f"repos/{dest}/releases/tags/{tag}"], token) is None:
        nostra = _esiste([f"repos/{SORGENTE}/releases/tags/{tag}"], token) or {}
        _scrivi(["-X", "POST", f"repos/{dest}/releases"], token, dest, {
            "tag_name": tag, "name": nostra.get("name") or tag,
            "body": (nostra.get("body") or "") + f"\n\nCopia della release {tag} di {SORGENTE} (ADR-0162).",
            "draft": False, "prerelease": False})
        esito["release"] = "creata"
        esito["scritto"] = True
    else:
        esito["release"] = "già presente"
    esito["pubblicato"] = tag
    return esito


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tag", required=True, help="release stable da distribuire, per esempio v1.1.0")
    ap.add_argument("--dest", default=DEST)
    ap.add_argument("--applica", action="store_true", help="senza questo non scrive nulla")
    ap.add_argument("--consenti-vecchio", action="store_true", help="distribuisce anche un tag più vecchio dell'ultima stable")
    a = ap.parse_args(argv)
    token = os.environ.get("DISTRIB_TOKEN", "")
    if not token:
        print("manca il token: variabile DISTRIB_TOKEN", file=sys.stderr)
        return 2
    esito: dict = {}
    try:
        p = piano(a.tag, a.dest, token, consenti_vecchio=a.consenti_vecchio)
        if not p["problemi"] and a.applica:
            applica(p, a.tag, a.dest, token, esito=esito)
            pubblica(a.tag, a.dest, token, attesa=ATTESA_UNIONE, esito=esito)
            p["esito"] = esito
    except (RuntimeError, ValueError, OSError, KeyError, TypeError, subprocess.SubprocessError) as e:
        p = {"destinazione": a.dest, "tag": a.tag, "problemi": [f"fallito: {str(e)[:250].replace(token, '***')}"]}
        if esito:
            p["esito"] = esito  # scritture già fatte prima dell'errore: non si nascondono
    p.pop("_nomi", None)
    p["scrive"] = bool(esito.get("scritto"))
    print(json.dumps(p, ensure_ascii=False, indent=2))
    return 1 if p["problemi"] else 0


if __name__ == "__main__":
    sys.exit(main())
