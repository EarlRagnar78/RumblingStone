#!/usr/bin/env python3
"""gpu_orchestra.py — orchestratore dei motori GPU gratuiti (R-050b, ADR-0167).

Un adattatore per ogni motore (Kaggle, Modal, Lightning, ZeroGPU) con la stessa
interfaccia `invia / stato / scarica` (piu' `annulla` e `configurato`); sopra,
uno scheduler piccolo che sceglie per VRAM richiesta, quota residua e coda e
ripiega sul motore successivo (l'idea del failover di SkyPilot, senza cluster
e senza server).

Sottocomandi:
  stato                  per ogni motore: configurato? quota residua, job precedente
  scegli                 l'ordine in cui i motori verrebbero provati, e perche' gli
                         altri sono scartati; non lancia niente
  lancia                 invia sul primo motore adatto; se resta in coda oltre N
                         minuti, o da' errore o quota, annulla e passa al successivo
  scarica                scarica le uscite del motore che ha lanciato
  controllo-settimanale  rilegge poche pagine di quote e il feed di SkyPilot, le
                         confronta con l'ultima lettura salvata e STAMPA un rapporto
                         con le proposte per una card. Non cambia motori ne' ordine.

Confronti ciechi: `--cieco` vuole `--motore` e non ripiega mai sugli altri, perche'
due immagini da motori diversi non si confrontano alla cieca.

Solo libreria standard. I token stanno in un file locale FUORI dal repo
(`RS_GPU_TOKEN_FILE`, default ~/.config/rumblingstone/gpu-token.env, permessi 0600,
un solo account per servizio) o nell'ambiente; non si stampano ne' si scrivono
mai, e anche l'output dei comandi esterni viene ripulito dai loro valori. Lo
stato (stato.json) sta fuori dal repo: `RS_GPU_DIR` o ~/.local/state/rumblingstone/gpu-orchestra.

STATO DI PROVA: nessun adattatore e' stato eseguito su un servizio vero.
Kaggle: comandi letti dall'`--help` della CLI 2.2.5. Modal: scritto dalla
conoscenza dell'SDK. Lightning e ZeroGPU: non implementati, restituiscono
`non_implementato` e lo scheduler passa oltre. Vedi ADR-0167.
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import html
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

QUI = Path(__file__).resolve().parent
RADICE_REPO = QUI.parent
APP_MODAL = QUI / "gpu_orchestra_apps" / "modal_app.py"
PREFERENZA = ["kaggle", "lightning", "modal", "zerogpu"]  # Modal dopo: chiede la carta

# Variabili che contengono segreti: i valori non escono mai.
VARIABILI_SEGRETE = ["KAGGLE_API_TOKEN", "KAGGLE_KEY", "MODAL_TOKEN_ID",
                     "MODAL_TOKEN_SECRET", "LIGHTNING_API_KEY"]
# Variabili ammesse nel file dei token: i segreti e il nome utente di Kaggle.
VARIABILI_AMMESSE = VARIABILI_SEGRETE + ["KAGGLE_USERNAME", "RS_KAGGLE_USERNAME"]

PERIODI_S = {"giornaliera": 86400, "settimanale": 7 * 86400, "mensile": 30 * 86400, "una_tantum": None}


class ErroreOrchestra(Exception):
    """Errore d'uso o di configurazione, da stampare e uscire con 2."""


# ---------------------------------------------------------------- dati

@dataclass
class Profilo:
    """Cio' che lo scheduler sa di un motore. I numeri sono letti il 03/12/2026 sulle
    pagine ufficiali (RICERCA-GPU-GRATIS.md) e le quote in minuti sono STIME."""
    vram_gb: int
    costo: int                      # 0 gratis, 1 chiede una carta
    ha_coda: bool                   # la coda si osserva dallo stato del job
    quota_tipo: str                 # giornaliera | settimanale | mensile | una_tantum
    quota_totale_min: float
    durata_max_min: Optional[float] = None   # tetto per chiamata, se c'e'


@dataclass
class Risposta:
    esito: str                      # lanciato | quota | errore | non_implementato
    handle: dict = field(default_factory=dict)
    nota: str = ""


@dataclass
class Lavoro:
    nome: str
    vram_gb: int
    durata_min: float
    kernel: str
    cieco: bool = False
    motore: Optional[str] = None
    attesa_coda_min: float = 20.0


@dataclass
class Scelta:
    ordine: list
    scartati: dict


@dataclass
class Esito:
    codice: int
    motore: Optional[str]
    scartati: dict = field(default_factory=dict)


@dataclass
class Fonte:
    id: str
    motore: Optional[str]
    url: str
    tipo: str                       # pagina | release | catalogo
    cautela: Optional[str] = None


# ---------------------------------------------------------------- utilita'

def ripulisci(testo, segreti):
    testo = testo or ""
    for v in segreti:
        if v and len(v) >= 4:
            testo = testo.replace(v, "***")
    return testo


def segreti_di(env):
    return [env.get(n) for n in VARIABILI_SEGRETE if env.get(n)]


def adesso():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def dentro_il_repo(p, radice_repo=RADICE_REPO):
    try:
        Path(p).expanduser().resolve().relative_to(Path(radice_repo).resolve())
        return True
    except ValueError:
        return False


def carica_token(percorso, radice_repo=RADICE_REPO):
    """Legge il file dei token (righe NOME=valore). Assente: vuoto. Dentro il repo o con
    permessi piu' larghi di 0600: errore, senza mai citare un valore."""
    p = Path(percorso).expanduser()
    if dentro_il_repo(p, radice_repo):
        raise ErroreOrchestra("il file dei token sta dentro il repo: spostalo fuori (token mai nel repo)")
    if not p.exists():
        return {}
    if p.stat().st_mode & 0o077:
        raise ErroreOrchestra(f"permessi troppo larghi su {p}: chmod 0600")
    env = {}
    for riga in p.read_text().splitlines():
        riga = riga.strip()
        if not riga or riga.startswith("#") or "=" not in riga:
            continue
        k, v = riga.split("=", 1)
        k, v = k.strip(), v.strip().strip('"').strip("'")
        if k in VARIABILI_AMMESSE and v:
            env[k] = v
    return env


def cartella_stato(percorso=None, radice_repo=RADICE_REPO):
    d = Path(percorso or os.environ.get("RS_GPU_DIR")
             or Path.home() / ".local/state/rumblingstone/gpu-orchestra").expanduser()
    if dentro_il_repo(d, radice_repo):
        raise ErroreOrchestra("la cartella di stato sta dentro il repo: scegline una fuori (RS_GPU_DIR o --dir)")
    d.mkdir(parents=True, exist_ok=True)
    return d


def stato_vuoto():
    return {"versione": 1,
            "job": {"motore": None, "esito": None, "orario": None, "handle": {}},
            "tentativi": [], "pubblicazioni": {}, "quote": {},
            "coda_osservata_min": {}, "osservazioni": {}}


def leggi_stato(d):
    p = Path(d) / "stato.json"
    base = stato_vuoto()
    if p.exists():
        try:
            base.update(json.loads(p.read_text()))
        except Exception:
            pass
    return base


def scrivi_stato(d, st):
    d = Path(d)
    tmp = d / "stato.json.tmp"
    tmp.write_text(json.dumps(st, indent=2, ensure_ascii=False))
    tmp.replace(d / "stato.json")


def esegui_comando(env, timeout_default=300):
    """Un esecutore che lancia senza shell, con i token nell'ambiente del figlio, e
    ripulisce l'output dai loro valori. Ritorna (codice, testo)."""
    amb = dict(os.environ)
    amb.update({k: v for k, v in env.items() if v})
    segreti = segreti_di(amb)

    def esegui(cmd, **kw):
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, env=amb,
                               timeout=kw.get("timeout", timeout_default), cwd=kw.get("cwd"))
            return r.returncode, ripulisci((r.stdout or "") + (r.stderr or ""), segreti)
        except FileNotFoundError:
            return 127, "comando non trovato: " + cmd[0]
        except subprocess.TimeoutExpired:
            return 124, "tempo scaduto: " + " ".join(cmd[:3])
    return esegui


def classifica(testo):
    """Da un testo di stato o di errore a: quota | coda | completo | in_corso | errore | ignoto."""
    t = (testo or "").lower()
    if re.search(r"quota|limit reached|maximum .*gpu|too many|rate limit", t):
        return "quota"
    if "queued" in t or "pending" in t:
        return "coda"
    if "complete" in t:
        return "completo"
    if "running" in t:
        return "in_corso"
    if "error" in t or "fail" in t or "cancel" in t:
        return "errore"
    return "ignoto"


def ha_modulo(nome):
    try:
        return importlib.util.find_spec(nome) is not None
    except Exception:
        return False


def _slug(nome):
    return re.sub(r"[^a-z0-9]+", "-", nome.lower()).strip("-") or "prova"


@contextlib.contextmanager
def _con_env(env):
    """Per l'SDK Modal, che legge i token da os.environ: li mette per il tempo della chiamata."""
    vecchi = {k: os.environ.get(k) for k in env}
    os.environ.update({k: v for k, v in env.items() if v})
    try:
        yield
    finally:
        for k, v in vecchi.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


# ---------------------------------------------------------------- adattatori

class Motore:
    """L'interfaccia comune. `ctx` e' un dict: dir (cartella di lavoro), env (token),
    esegui (esecutore di comandi esterni)."""
    nome = ""
    profilo: Profilo

    def variabili(self, env):
        return {}

    def configurato(self, env):
        return (True, [])

    def invia(self, lavoro, ctx):
        raise NotImplementedError

    def stato(self, handle, ctx):
        raise NotImplementedError

    def annulla(self, handle, ctx):
        return False, "non supportato"

    def scarica(self, handle, dest, ctx):
        raise NotImplementedError


class Kaggle(Motore):
    nome = "kaggle"
    profilo = Profilo(vram_gb=16, costo=0, ha_coda=True, quota_tipo="settimanale",
                      quota_totale_min=30 * 60)  # 30 h «o piu'», letto 03/12/2026

    def _utente(self, env):
        return env.get("RS_KAGGLE_USERNAME") or env.get("KAGGLE_USERNAME")

    def _token(self, env):
        return bool(env.get("KAGGLE_API_TOKEN") or (env.get("KAGGLE_USERNAME") and env.get("KAGGLE_KEY")))

    def variabili(self, env):
        return {"KAGGLE_API_TOKEN": bool(env.get("KAGGLE_API_TOKEN")),
                "KAGGLE_USERNAME o RS_KAGGLE_USERNAME": bool(self._utente(env))}

    def configurato(self, env):
        env = env or {}
        motivi = []
        if not shutil.which("kaggle", path=env.get("PATH")):
            motivi.append("CLI 'kaggle' non nel PATH (pip install kaggle)")
        if not self._token(env):
            motivi.append("manca KAGGLE_API_TOKEN (o KAGGLE_USERNAME+KAGGLE_KEY)")
        if not self._utente(env):
            motivi.append("manca KAGGLE_USERNAME (serve per lo slug del kernel)")
        return (not motivi, motivi)

    def invia(self, lavoro, ctx):
        slug = f"{self._utente(ctx['env'])}/rs-gpu-orchestra-{_slug(lavoro.nome)}"
        kdir = Path(ctx["dir"]) / "kaggle"
        kdir.mkdir(parents=True, exist_ok=True)
        shutil.copy(lavoro.kernel, kdir / "kernel.py")
        meta = {"id": slug, "title": "rs gpu orchestra " + _slug(lavoro.nome), "code_file": "kernel.py",
                "language": "python", "kernel_type": "script", "is_private": True,
                "enable_gpu": True, "enable_internet": True,
                "dataset_sources": [], "competition_sources": [], "kernel_sources": []}
        (kdir / "kernel-metadata.json").write_text(json.dumps(meta, indent=2))
        cod, out = ctx["esegui"](["kaggle", "kernels", "push", "-p", str(kdir),
                                  "--accelerator", "NvidiaTeslaT4"])
        if cod != 0:
            return Risposta("quota" if classifica(out) == "quota" else "errore", nota=out.strip()[-400:])
        return Risposta("lanciato", handle={"slug": slug}, nota=out.strip()[-200:])

    def stato(self, handle, ctx):
        cod, out = ctx["esegui"](["kaggle", "kernels", "status", handle["slug"]])
        if cod != 0:
            return "errore", out.strip()[-300:]
        return classifica(out), out.strip()[-200:]

    def annulla(self, handle, ctx):
        cod, out = ctx["esegui"](["kaggle", "kernels", "delete", handle["slug"], "-y"])
        return cod == 0, out.strip()[-200:]

    def scarica(self, handle, dest, ctx):
        cod, out = ctx["esegui"](["kaggle", "kernels", "output", handle["slug"], "-p", str(dest)],
                                 timeout=1800)
        return cod == 0, out.strip()[-300:]


class Modal(Motore):
    """Scritto dalla conoscenza dell'SDK, MAI eseguito. Da verificare al primo uso:
    add_local_file, Volume.from_name(create_if_missing), Function.from_name().spawn(),
    FunctionCall.from_id().get(timeout=0), .cancel()."""
    nome = "modal"
    # $30 al mese su L4 a $0.74/h = circa 2430 minuti: calcolo sul listino, non misurato.
    profilo = Profilo(vram_gb=24, costo=1, ha_coda=False, quota_tipo="mensile", quota_totale_min=2430)
    APP, FUNZIONE = "rs-gpu-orchestra", "genera"

    def variabili(self, env):
        return {"MODAL_TOKEN_ID": bool(env.get("MODAL_TOKEN_ID")),
                "MODAL_TOKEN_SECRET": bool(env.get("MODAL_TOKEN_SECRET"))}

    def configurato(self, env):
        env = env or {}
        motivi = []
        if not ha_modulo("modal"):
            motivi.append("SDK non installato (pip install modal)")
        if not shutil.which("modal", path=env.get("PATH")):
            motivi.append("CLI 'modal' non nel PATH")
        for k, v in self.variabili(env).items():
            if not v:
                motivi.append("manca " + k)
        return (not motivi, motivi)

    def invia(self, lavoro, ctx):
        env = dict(ctx["env"], RS_GPU_KERNEL=str(Path(lavoro.kernel).resolve()))
        cod, out = esegui_comando(env)(["modal", "deploy", str(APP_MODAL)], timeout=1800)
        if cod != 0:
            return Risposta("quota" if classifica(out) == "quota" else "errore", nota=out.strip()[-400:])
        try:
            import modal  # opzionale, solo qui
            with _con_env(ctx["env"]):
                fc = modal.Function.from_name(self.APP, self.FUNZIONE).spawn()
            return Risposta("lanciato", handle={"function_call_id": fc.object_id})
        except Exception as e:
            return Risposta("errore", nota="spawn: " + ripulisci(repr(e), segreti_di(ctx["env"])))

    def stato(self, handle, ctx):
        try:
            import modal
            with _con_env(ctx["env"]):
                fc = modal.FunctionCall.from_id(handle["function_call_id"])
                try:
                    fc.get(timeout=0)
                    return "completo", ""
                except TimeoutError:
                    return "in_corso", "in coda o in esecuzione (Modal non distingue)"
        except Exception as e:
            return "errore", ripulisci(repr(e), segreti_di(ctx["env"]))[-300:]

    def annulla(self, handle, ctx):
        try:
            import modal
            with _con_env(ctx["env"]):
                modal.FunctionCall.from_id(handle["function_call_id"]).cancel()
            return True, ""
        except Exception as e:
            return False, ripulisci(repr(e), segreti_di(ctx["env"]))[-200:]

    def scarica(self, handle, dest, ctx):
        cod, out = ctx["esegui"](["modal", "volume", "get", "rs-gpu-orchestra-out", "uscite", str(dest)],
                                 timeout=1800)
        return cod == 0, out.strip()[-300:]


class _Scheletro(Motore):
    """Un motore le cui chiamate non sono state verificate: non lancia niente."""
    motivo = ""

    def invia(self, lavoro, ctx):
        return Risposta("non_implementato", nota=self.motivo)

    def stato(self, handle, ctx):
        return "ignoto", "scheletro"

    def scarica(self, handle, dest, ctx):
        return False, "scheletro"


class Lightning(_Scheletro):
    """SCHELETRO. L'API dell'SDK non e' stata verificata (la pagina docs dava 404).
    Letto e non provato: Studio(...), studio.start(machine=Machine.L4), studio.run(...),
    studio.stop(). Mancano: invio del kernel, esecuzione in background, scarico, coda,
    creazione della chiave. T4 16 GB, L4 24 GB; 5 crediti una tantum (circa 380 minuti
    di L4 a 0.79 $/h se un credito vale un dollaro: NON verificato)."""
    nome = "lightning"
    profilo = Profilo(vram_gb=16, costo=0, ha_coda=False, quota_tipo="una_tantum", quota_totale_min=380)
    motivo = "adattatore Lightning solo scheletro: da verificare al primo uso"

    def variabili(self, env):
        return {"LIGHTNING_API_KEY": bool(env.get("LIGHTNING_API_KEY"))}

    def configurato(self, env):
        env = env or {}
        motivi = []
        if not ha_modulo("lightning_sdk"):
            motivi.append("SDK non installato (pip install lightning-sdk)")
        if not env.get("LIGHTNING_API_KEY"):
            motivi.append("manca LIGHTNING_API_KEY")
        return (not motivi, motivi)


class ZeroGPU(_Scheletro):
    """BOZZA. Non e' un motore da kernel: accetta solo app Gradio (niente ComfyUI) e 60 s
    a chiamata, 5 minuti al giorno sull'account gratis. Serve per immagini singole, non
    per le prove lunghe; lo scheduler lo scarta quando la durata stimata supera il tetto."""
    nome = "zerogpu"
    profilo = Profilo(vram_gb=48, costo=0, ha_coda=False, quota_tipo="giornaliera",
                      quota_totale_min=5, durata_max_min=1)
    motivo = "ZeroGPU: bozza Gradio non provata, nessun invio da kernel"

    def variabili(self, env):
        return {"HF_TOKEN": bool(env.get("HF_TOKEN"))}

    def configurato(self, env):
        return (False, ["bozza non provata: nessun invio implementato"])


def motori_predefiniti():
    return {m.nome: m for m in (Kaggle(), Lightning(), Modal(), ZeroGPU())}


# ---------------------------------------------------------------- scheduler

def convalida_lavoro(lav):
    if lav.cieco and not lav.motore:
        raise ErroreOrchestra("un confronto cieco vuole il motore fisso: passa --motore")
    if lav.vram_gb <= 0 or lav.durata_min <= 0:
        raise ErroreOrchestra("VRAM e durata devono essere positive")


def quota_residua(motore, quote, ora):
    q = quote.get(motore.nome) or {}
    usato = q.get("usato_min", 0.0)
    az = q.get("azzera_il")
    if az is not None and ora >= az:
        usato = 0.0
    return motore.profilo.quota_totale_min - usato


def scegli(lav, motori, quote, coda_osservata, ora, env=None):
    """L'ordine in cui provare i motori. Filtri: configurato, VRAM, durata massima per
    chiamata, quota residua. Ordine: prima i gratuiti, poi la coda osservata piu' corta,
    poi l'ordine in cui i motori sono stati passati (la preferenza)."""
    env = env or {}
    nomi = [m.nome for m in motori]
    if lav.motore and lav.motore not in nomi:
        raise ErroreOrchestra(f"motore sconosciuto: {lav.motore} (validi: {', '.join(nomi)})")
    ok, scartati = [], {}
    for i, m in enumerate(motori):
        if lav.motore and m.nome != lav.motore:
            continue
        p = m.profilo
        conf, motivi = m.configurato(env)
        res = quota_residua(m, quote, ora)
        if not conf:
            scartati[m.nome] = "non configurato: " + "; ".join(motivi)
        elif p.vram_gb < lav.vram_gb:
            scartati[m.nome] = f"VRAM {p.vram_gb} GB sotto i {lav.vram_gb} GB richiesti"
        elif p.durata_max_min is not None and p.durata_max_min < lav.durata_min:
            scartati[m.nome] = f"durata massima {p.durata_max_min:g} min sotto i {lav.durata_min:g} stimati"
        elif res < lav.durata_min:
            scartati[m.nome] = f"quota residua {max(res, 0):.0f} min sotto i {lav.durata_min:g} stimati"
        else:
            ok.append((p.costo, coda_osservata.get(m.nome, 0.0), i, m))
    ok.sort(key=lambda x: x[:3])
    return Scelta([x[3] for x in ok], scartati)


def _chiudi(st, t, salva):
    t["fine"] = adesso()
    st["tentativi"].append(t)
    if salva:
        salva(st)


def esegui(lav, motori, st, cartella, env, dormi=time.sleep, orologio=time.monotonic,
           intervallo_s=30.0, salva=None, ora=None):
    """Invia sul primo motore adatto; su coda lunga, errore o quota annulla e passa al
    successivo. Con `lav.motore` fisso non passa mai ad altri."""
    convalida_lavoro(lav)
    ora = time.time() if ora is None else ora
    sc = scegli(lav, motori, st["quote"], st["coda_osservata_min"], ora, env)
    esegui_cmd = esegui_comando(env)
    ctx = {"dir": Path(cartella), "env": env, "esegui": esegui_cmd}
    for m in sc.ordine:
        t = {"motore": m.nome, "inizio": adesso()}
        if st["pubblicazioni"].get(m.nome, 0) >= 1 and not st.get("ricomincia"):
            t["esito"] = "gia_pubblicato"
            t["nota"] = "una sola pubblicazione per motore"
            _chiudi(st, t, salva)
            continue
        st["pubblicazioni"][m.nome] = st["pubblicazioni"].get(m.nome, 0) + 1
        r = m.invia(lav, ctx)
        if r.esito != "lanciato":
            t.update(esito=r.esito, nota=r.nota)
            _chiudi(st, t, salva)
            continue
        q = st["quote"].setdefault(m.nome, {"usato_min": 0.0, "azzera_il": None})
        periodo = PERIODI_S[m.profilo.quota_tipo]
        if q.get("azzera_il") is None and periodo:
            q["azzera_il"] = ora + periodo
        elif q.get("azzera_il") is not None and ora >= q["azzera_il"]:
            q["usato_min"], q["azzera_il"] = 0.0, ora + (periodo or 0)
        q["usato_min"] = q.get("usato_min", 0.0) + lav.durata_min   # stima, non misura
        st["job"] = {"motore": m.nome, "esito": "lanciato", "orario": adesso(),
                     "handle": r.handle, "lavoro": lav.nome}
        if not m.profilo.ha_coda:
            t["esito"] = "in_corso_o_coda"
            st["job"]["esito"] = "in_corso_o_coda"
            _chiudi(st, t, salva)
            return Esito(0, m.nome, sc.scartati)
        inizio = orologio()
        while True:
            s, nota = m.stato(r.handle, ctx)
            if s in ("in_corso", "completo"):
                t["esito"] = s
                st["job"]["esito"] = s
                _chiudi(st, t, salva)
                return Esito(0, m.nome, sc.scartati)
            if s in ("errore", "quota"):
                t.update(esito=s, nota=nota)
                break
            trascorso = orologio() - inizio
            if trascorso >= lav.attesa_coda_min * 60:
                t.update(esito="coda_troppo_lunga", nota=f"oltre {lav.attesa_coda_min:g} minuti")
                st["coda_osservata_min"][m.nome] = max(trascorso / 60.0, lav.attesa_coda_min)
                break
            dormi(intervallo_s)
        ok_a, _ = m.annulla(r.handle, ctx)
        t["annullato"] = ok_a
        st["job"] = {"motore": None, "esito": t["esito"], "orario": adesso(), "handle": {}}
        _chiudi(st, t, salva)
    st["job"] = {"motore": None, "esito": "nessun_motore_disponibile", "orario": adesso(), "handle": {}}
    if salva:
        salva(st)
    return Esito(2, None, sc.scartati)


def scarica(st, motori, cartella, env, dormi=time.sleep, attendi_min=0.0, intervallo_s=30.0,
            dest=None, orologio=time.monotonic):
    """Scarica dal motore del job in stato. Ritorna (ok, destinazione o messaggio)."""
    n = st["job"].get("motore")
    if not n or not st["job"].get("handle"):
        return False, "nessun lancio attivo nello stato: usa prima 'lancia'"
    m, h = motori[n], st["job"]["handle"]
    ctx = {"dir": Path(cartella), "env": env, "esegui": esegui_comando(env)}
    fine = orologio() + attendi_min * 60
    while True:
        s, nota = m.stato(h, ctx)
        if s == "completo":
            break
        if s in ("errore", "quota"):
            st["job"]["esito"] = s
            return False, f"job in {s}: {nota}"
        if orologio() >= fine:
            return False, f"non ancora completo ({s}): riprova piu' tardi"
        dormi(intervallo_s)
    d = Path(dest or Path(cartella) / "uscite" / n)
    d.mkdir(parents=True, exist_ok=True)
    ok, nota = m.scarica(h, d, ctx)
    st["job"]["esito"] = "scaricato" if ok else "scarico_fallito"
    return ok, str(d) if ok else "scarico fallito: " + nota


# ---------------------------------------------------------------- controllo settimanale

FONTI = [
    Fonte("kaggle-quote", "kaggle", "https://www.kaggle.com/docs/efficient-gpu-usage", "pagina"),
    Fonte("modal-prezzi", "modal", "https://modal.com/pricing", "pagina"),
    Fonte("lightning-prezzi", "lightning", "https://lightning.ai/pricing", "pagina"),
    Fonte("zerogpu-quote", "zerogpu", "https://huggingface.co/docs/hub/spaces-zerogpu", "pagina"),
    Fonte("skypilot-release", None, "https://api.github.com/repos/skypilot-org/skypilot/releases/latest",
          "release"),
    Fonte("gpufinder", None, "https://gpufinder.dev/api-access", "catalogo",
          cautela="API pubblica, affidabilita e licenza dei dati da verificare prima di fidarsene"),
]
FONTI_URL = [f.url for f in FONTI]

_RIGA_QUOTA = re.compile(r"(?i)\b(quota|hours?|minutes?|credits?|free|month|week|day|concurren\w*|gpu)\b")


def scarica_testo(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "gpu-orchestra/1 (controllo settimanale)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:   # noqa: S310 - solo lettura, URL fissi
        return r.read(2_000_000).decode("utf-8", "replace")


def righe_di_quota(testo):
    """Le righe di una pagina che parlano di quote: una parola chiave e una cifra."""
    testo = re.sub(r"(?is)<(script|style).*?</\1>", " ", testo)
    testo = html.unescape(re.sub(r"<[^>]+>", "\n", testo))
    viste, righe = set(), []
    for r in testo.splitlines():
        r = re.sub(r"\s+", " ", r).strip()
        if 3 <= len(r) <= 240 and re.search(r"\d", r) and _RIGA_QUOTA.search(r) and r not in viste:
            viste.add(r)
            righe.append(r)
    return righe[:60]


def controllo_settimanale(fonti, fetch, precedenti, oggi, con_cautela=False):
    """Legge le fonti, confronta con l'ultima lettura e ritorna il rapporto. Non scrive
    niente e non tocca motori ne' ordine: le proposte sono per una card di Jfs."""
    osservazioni, proposte, non_lette, saltate = {}, [], [], []
    for f in fonti:
        if f.cautela and not con_cautela:
            saltate.append(f.id)
            continue
        try:
            testo = fetch(f.url)
        except Exception:   # rete, HTTP, tempo: la fonte e' «non letta», non un errore
            non_lette.append(f.id)
            prec = precedenti.get(f.id)
            if prec:
                osservazioni[f.id] = prec    # si tiene l'ultima lettura buona
            continue
        prec = precedenti.get(f.id)
        if f.tipo == "release":
            try:
                v = json.loads(testo).get("tag_name", "")
            except (ValueError, AttributeError):
                non_lette.append(f.id)
                continue
            osservazioni[f.id] = {"versione": v, "letta_il": oggi}
            if prec and prec.get("versione") != v:
                proposte.append({"fonte": f.id, "motore": f.motore, "azione": "card",
                                 "aggiunte": [v], "rimosse": [prec.get("versione", "")],
                                 "testo": f"SkyPilot {prec.get('versione')} -> {v}: leggere le note di rilascio "
                                          "e decidere se serve l'adattatore opzionale (RunPod, Vast)."})
        elif f.tipo == "catalogo":
            sha = hashlib.sha256(testo.encode()).hexdigest()[:16]
            osservazioni[f.id] = {"sha": sha, "letta_il": oggi, "cautela": f.cautela}
            if prec and prec.get("sha") != sha:
                proposte.append({"fonte": f.id, "motore": None, "azione": "card", "aggiunte": [], "rimosse": [],
                                 "testo": "Il catalogo e' cambiato: leggerlo a mano, " + f.cautela + "."})
        else:
            righe = righe_di_quota(testo)
            osservazioni[f.id] = {"righe": righe, "letta_il": oggi}
            if prec is not None:
                vecchie = prec.get("righe", [])
                agg = [r for r in righe if r not in vecchie]
                rim = [r for r in vecchie if r not in righe]
                if agg or rim:
                    proposte.append({"fonte": f.id, "motore": f.motore, "azione": "card",
                                     "aggiunte": agg, "rimosse": rim,
                                     "testo": f"La pagina di quote di {f.motore} e' cambiata: "
                                              "rivedere profilo e ordine prima di fidarsi dei vecchi numeri."})
    return {"oggi": oggi, "osservazioni": osservazioni, "proposte": proposte,
            "non_lette": non_lette, "saltate": saltate,
            "nota": "Per i motori gratuiti non c'e' un'API standard: si leggono poche pagine di quote. "
                    "Motori nuovi: nessuna scoperta automatica, il rapporto propone e decide Jfs."}


def stampa_rapporto(rapp, st, motori, ora):
    righe = [f"# Controllo settimanale dei motori GPU ({rapp['oggi']})", ""]
    righe.append("## Quote rilette (stato locale, stime)")
    for n, m in motori.items():
        righe.append(f"- {n}: residua {quota_residua(m, st['quote'], ora):.0f} su {m.profilo.quota_totale_min:g} min "
                     f"({m.profilo.quota_tipo})")
    righe += ["", "## Proposte per una card (nessun cambio fatto)"]
    if not rapp["proposte"]:
        righe.append("- nessuna: le pagine lette non sono cambiate dall'ultima lettura salvata")
    for p in rapp["proposte"]:
        righe.append(f"- {p['fonte']}: {p['testo']}")
        righe += [f"    + {r}" for r in p["aggiunte"][:8]] + [f"    - {r}" for r in p["rimosse"][:8]]
    if rapp["non_lette"]:
        righe += ["", "## Fonti non lette", *[f"- {i}" for i in rapp["non_lette"]]]
    if rapp["saltate"]:
        righe += ["", "## Fonti saltate (cautela, usa --con-cautela)", *[f"- {i}" for i in rapp["saltate"]]]
    righe += ["", rapp["nota"]]
    return "\n".join(righe)


# ---------------------------------------------------------------- riga di comando

def _ambiente():
    env = dict(os.environ)
    tf = os.environ.get("RS_GPU_TOKEN_FILE") or str(Path.home() / ".config/rumblingstone/gpu-token.env")
    env.update(carica_token(tf))
    return env


def _motori_in_ordine(args):
    tutti = motori_predefiniti()
    txt = getattr(args, "motori", None) or os.environ.get("RS_GPU_MOTORI")
    nomi = [x.strip() for x in txt.split(",") if x.strip()] if txt else list(PREFERENZA)
    ignoti = [n for n in nomi if n not in tutti]
    if ignoti:
        raise ErroreOrchestra("motori sconosciuti: " + ", ".join(ignoti) + " (validi: " + ", ".join(tutti) + ")")
    return [tutti[n] for n in nomi]


def _lavoro(args):
    lav = Lavoro(nome=args.nome, vram_gb=args.vram, durata_min=args.durata_min,
                 kernel=getattr(args, "kernel", None) or "", cieco=args.cieco, motore=args.motore,
                 attesa_coda_min=getattr(args, "attesa_coda_minuti", 20.0))
    convalida_lavoro(lav)
    return lav


def cmd_stato(args, d, env):
    st = leggi_stato(d)
    ora = time.time()
    motori = _motori_in_ordine(args)
    print("ordine: " + ", ".join(m.nome for m in motori))
    j = st["job"]
    print(f"ultimo job: motore={j.get('motore')} esito={j.get('esito')} orario={j.get('orario')}")
    ctx = {"dir": d, "env": env, "esegui": esegui_comando(env)}
    for m in motori:
        ok, motivi = m.configurato(env)
        print(f"\n[{m.nome}] configurato: {'si' if ok else 'no'}")
        for k, v in m.variabili(env).items():
            print(f"    {k}: {'presente' if v else 'assente'}")   # mai il valore
        for mo in motivi:
            print(f"    - {mo}")
        print(f"    VRAM {m.profilo.vram_gb} GB; quota residua {quota_residua(m, st['quote'], ora):.0f} min "
              f"({m.profilo.quota_tipo}, stima)")
        if j.get("motore") == m.nome and j.get("handle") and ok and not args.senza_rete:
            s, nota = m.stato(j["handle"], ctx)
            print(f"    job: {s} {nota}")
    return 0


def cmd_scegli(args, d, env):
    lav = _lavoro(args)
    st = leggi_stato(d)
    sc = scegli(lav, _motori_in_ordine(args), st["quote"], st["coda_osservata_min"], time.time(), env)
    for i, m in enumerate(sc.ordine, 1):
        print(f"{i}. {m.nome}")
    for n, motivo in sc.scartati.items():
        print(f"scartato {n}: {motivo}")
    return 0 if sc.ordine else 2


def cmd_lancia(args, d, env):
    lav = _lavoro(args)
    if not lav.kernel or not Path(lav.kernel).exists():
        raise ErroreOrchestra(f"kernel non trovato: {lav.kernel or '(manca --kernel)'}")
    st = leggi_stato(d)
    st["ricomincia"] = bool(args.ricomincia)
    if args.ricomincia:
        st["pubblicazioni"] = {}
    e = esegui(lav, _motori_in_ordine(args), st, d, env, intervallo_s=args.intervallo_secondi,
               salva=lambda s: scrivi_stato(d, s))
    st.pop("ricomincia", None)
    scrivi_stato(d, st)
    for n, motivo in e.scartati.items():
        print(f"scartato {n}: {motivo}")
    if e.codice == 0:
        print(f"lanciato su {e.motore}. Poi: scarica")
    else:
        print("nessun motore ha accettato il lavoro. Colab: apri il notebook a mano (colab/COLAB-ISTRUZIONI.md).")
    return e.codice


def cmd_scarica(args, d, env):
    st = leggi_stato(d)
    ok, msg = scarica(st, motori_predefiniti(), d, env, attendi_min=args.attendi_minuti,
                      intervallo_s=args.intervallo_secondi, dest=args.dest)
    scrivi_stato(d, st)
    print(("scaricato in " + msg) if ok else msg)
    return 0 if ok else 1


def cmd_controllo(args, d, env):
    st = leggi_stato(d)
    oggi = time.strftime("%Y-%m-%d")
    rapp = controllo_settimanale(FONTI, lambda u: scarica_testo(u), st["osservazioni"], oggi,
                                 con_cautela=args.con_cautela)
    print(stampa_rapporto(rapp, st, motori_predefiniti(), time.time()))
    if args.salva:
        st["osservazioni"].update(rapp["osservazioni"])
        scrivi_stato(d, st)
    return 1 if rapp["proposte"] else 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dir", help="cartella di stato, fuori dal repo (default RS_GPU_DIR)")
    p.add_argument("--motori", help="ordine di preferenza, es. kaggle,modal (o RS_GPU_MOTORI)")
    sub = p.add_subparsers(dest="cmd", required=True)

    def lavoro_args(s):
        s.add_argument("--nome", default="prova")
        s.add_argument("--vram", type=int, default=16, help="VRAM richiesta in GB")
        s.add_argument("--durata-min", type=float, default=30, help="durata stimata in minuti")
        s.add_argument("--motore", help="motore fisso: nessun ripiego sugli altri")
        s.add_argument("--cieco", action="store_true", help="confronto cieco: richiede --motore")

    a = sub.add_parser("stato")
    a.add_argument("--senza-rete", action="store_true")
    a.set_defaults(f=cmd_stato)
    b = sub.add_parser("scegli")
    lavoro_args(b)
    b.set_defaults(f=cmd_scegli)
    c = sub.add_parser("lancia")
    lavoro_args(c)
    c.add_argument("--kernel")
    c.add_argument("--attesa-coda-minuti", type=float, default=20)
    c.add_argument("--intervallo-secondi", type=float, default=30)
    c.add_argument("--ricomincia", action="store_true", help="permette una nuova pubblicazione per motore")
    c.set_defaults(f=cmd_lancia)
    s = sub.add_parser("scarica")
    s.add_argument("--dest")
    s.add_argument("--attendi-minuti", type=float, default=0)
    s.add_argument("--intervallo-secondi", type=float, default=30)
    s.set_defaults(f=cmd_scarica)
    k = sub.add_parser("controllo-settimanale")
    k.add_argument("--salva", action="store_true", help="salva le osservazioni come base della prossima lettura")
    k.add_argument("--con-cautela", action="store_true", help="legge anche le fonti da verificare (GPU Finder)")
    k.set_defaults(f=cmd_controllo)
    args = p.parse_args(argv)
    try:
        # prima l'uso, poi il disco: un confronto cieco senza motore non tocca niente
        if args.cmd in ("scegli", "lancia"):
            convalida_lavoro(Lavoro(args.nome, args.vram, args.durata_min, "", args.cieco, args.motore))
        d = cartella_stato(args.dir)
        return args.f(args, d, _ambiente())
    except ErroreOrchestra as e:
        print(f"errore: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
