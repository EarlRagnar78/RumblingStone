#!/usr/bin/env python3
"""validate_specchietti.py — il formato degli specchietti lato giocatore degli artefatti.

Nodo R-172. Il difetto che il controllo presidia: un giocatore che dopo anni di
D&D 3.5 non conosce una regola usa un artefatto per ciò che non fa, e il DM
scopre l'errore a tavolo. Lo «specchietto» è la pagina che dice, potere per
potere, cosa fa, cosa NON fa, che azione costa e quanto si usa, cosa resta
dopo, e cosa chiedere al DM prima di dichiarare l'azione.

Il formato (un file `*SPECCHIETTO-GIOCATORE.md` per artefatto, nella sua cartella
sotto `PG/Artefatti/Artefatti-Pg/`):

  - titolo `# SPECCHIETTO — …`;
  - per ogni potere un blocco `## Nome` con ESATTAMENTE cinque righe
    `- **Etichetta:** testo`, in quest'ordine: Fa, Non fa, Tipo di azione e usi,
    Dopo l'uso, Chiedi al DM;
  - nessuna etichetta vuota (almeno 15 caratteri: «—», «nulla», «n/d» non bastano; fa eccezione
    `Tipo di azione e usi`, che si controlla sull'azione);
  - `Tipo di azione e usi` comincia con un'azione nota (Sempre attivo, Gratuita,
    Rapida, Immediata, Movimento, Standard, Round completo, Minuti), poi « · » e
    gli usi (a volontà, 1/giorno, 3/settimana, 1/scena, …); «Sempre attivo» può
    stare da solo;
  - in fondo un commento `<!-- NOTE PER IL DM … -->` con almeno una fonte
    («SRD», «PF1e» o «scheda»);
  - un `##` «Come si usa» o «Avviso…» non è un potere e non si controlla.

In senso inverso: ogni cartella-artefatto (una cartella con una scheda del
giocatore o un HTML di poteri non-DM) deve avere uno specchietto, salvo gli
esclusi dichiarati in `ESCLUSI` col motivo. I poteri della scheda (tabelle
`| Potere |`) che non compaiono come `##` nello specchietto sono un AVVISO.

Gli specchietti che mancano sono un avviso finché il nodo R-172 non chiude: il
modo severo `--richiedi-tutti` li rende errore, e in CI va acceso dopo.

Perché un file nuovo e non un'estensione di `validate_pg.py`: quello controlla
`PG/schede/*.yaml` (modificatori con fonte, aritmetica, deriva) con dati e
schema suoi; qui si legge Markdown di prosa in un'altra cartella, con regole di
forma e nessun dato condiviso. Unirli darebbe un file con due responsabilità
senza una riga in comune. Stdlib soltanto: il parser è una regex per riga e non
c'è una libreria standard per «Markdown con cinque puntati obbligatori».

Uso: python3 scripts/validate_specchietti.py [--json] [--richiedi-tutti] [--radice DIR]
Exit: 0 = formato valido (e, con --richiedi-tutti, nessuno specchietto manca) ·
      1 = errori · 2 = errore d'uso
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARTEFATTI = ROOT / "PG" / "Artefatti" / "Artefatti-Pg"

ETICHETTE = ["Fa", "Non fa", "Tipo di azione e usi", "Dopo l'uso", "Chiedi al DM"]
MIN_CARATTERI = 15
AZIONI = ["Sempre attivo", "Gratuita", "Rapida", "Immediata", "Movimento",
          "Standard", "Round completo", "Minuti"]
FONTI = ("SRD", "PF1e", "scheda")

# Cartelle sotto ARTEFATTI che non sono un artefatto da specchiettare, col motivo.
# Chiave: percorso relativo (prefisso). Una voce che non corrisponde a niente è
# innocua; una cartella nuova va dichiarata qui o ha il suo specchietto.
ESCLUSI = {
    "Artemis/Cerebromorphosis": "sistema di crisi e intervento divino del DM, non un oggetto che il PG usa",
    "PrestigeClass": "classi di prestigio: privilegi di classe, non poteri di un artefatto",
}

DIR_SALTATE = {"Old", "_ARCHIVIO", ".git"}
SCHEDA_RX = re.compile(r"scheda[-_ ]?(giocatore|pg)", re.I)
BULLET_RX = re.compile(r"^- \*\*(.+?):\*\*\s*(.*?)\s*$")
NOTE_RX = re.compile(r"<!--\s*NOTE PER IL DM(.*?)-->", re.S)
ESCLUSI_TITOLO = ("come si usa", "avviso")


@dataclass
class Rilievo:
    file: Path
    riga: int
    messaggio: str

    def formato(self, base: Path = ROOT) -> str:
        try:
            nome = self.file.relative_to(base)
        except ValueError:
            nome = self.file
        return f"{nome}:{self.riga}: {self.messaggio}"


@dataclass
class Esito:
    errori: list = field(default_factory=list)
    avvisi: list = field(default_factory=list)
    mancanti: list = field(default_factory=list)
    esclusi: list = field(default_factory=list)
    specchietti: int = 0
    artefatti: int = 0

    def codice(self, richiedi_tutti: bool = False) -> int:
        return 1 if self.errori or (richiedi_tutti and self.mancanti) else 0


def normalizza(s: str) -> str:
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def _blocchi(righe):
    """[(riga, titolo, [(riga, riga_testo)])] per ogni `## ` non escluso."""
    out, corrente = [], None
    for i, r in enumerate(righe, 1):
        if r.startswith("## "):
            titolo = r[3:].strip()
            if titolo.lower().startswith(ESCLUSI_TITOLO):
                corrente = None
            else:
                corrente = (i, titolo, [])
                out.append(corrente)
        elif corrente is not None and not r.lstrip().startswith("<!--"):
            corrente[2].append((i, r))
    return out


def controlla_file(path: Path):
    """Ritorna (errori, titoli dei poteri) per un file specchietto."""
    errori = []

    def err(riga, msg):
        errori.append(Rilievo(path, riga, msg))

    testo = path.read_text(encoding="utf-8")
    righe = testo.splitlines()
    if not any(r.startswith("# SPECCHIETTO — ") for r in righe):
        err(1, "manca il titolo «# SPECCHIETTO — …»")
    blocchi = _blocchi(righe)
    if not blocchi:
        err(1, "nessun potere: serve almeno un blocco «## Nome del potere»")
    for riga0, titolo, corpo in blocchi:
        punti = [(n, m) for n, r in corpo if (m := BULLET_RX.match(r))]
        if len(punti) != len(ETICHETTE):
            err(riga0, f"«{titolo}»: servono esattamente cinque righe «- **Etichetta:** testo», ce ne sono {len(punti)}")
        else:
            nomi = [m.group(1) for _, m in punti]
            if nomi != ETICHETTE:
                err(riga0, f"«{titolo}»: ordine o etichette sbagliati ({', '.join(nomi)}); atteso: {', '.join(ETICHETTE)}")
        for n, m in punti:
            et, tx = m.group(1), m.group(2)
            if et not in ETICHETTE:
                continue
            if et != "Tipo di azione e usi" and len(tx) < MIN_CARATTERI:
                err(n, f"«{titolo}»: «{et}» vuota o troppo corta (almeno {MIN_CARATTERI} caratteri di testo vero, non «—», «nulla», «n/d»)")
            elif et == "Tipo di azione e usi":
                # niente minimo di lunghezza: «Sempre attivo» e' valido e corto;
                # un testo vuoto o «—» cade comunque in «azione sconosciuta»
                testa, sep, usi = tx.partition(" · ")
                azione = next((a for a in AZIONI if re.match(rf"{re.escape(a)}\b", testa)), None)
                if azione is None:
                    err(n, f"«{titolo}»: «{et}»: azione sconosciuta «{testa}»; ammesse: {', '.join(AZIONI)}")
                elif azione != "Sempre attivo" and not usi.strip():
                    err(n, f"«{titolo}»: «{et}»: «{azione}» senza gli usi dopo « · » (a volontà, 1/giorno, 3/settimana, 1/scena…)")
    m = NOTE_RX.search(testo)
    ultimo = blocchi[-1][0] if blocchi else 0
    if not m:
        err(len(righe) or 1, "manca in fondo il commento «<!-- NOTE PER IL DM … -->»")
    else:
        riga_nota = testo[:m.start()].count("\n") + 1
        if riga_nota < ultimo:
            err(riga_nota, "il commento «NOTE PER IL DM» deve stare in fondo, dopo l'ultimo potere")
        if not any(f.lower() in m.group(1).lower() for f in FONTI):
            err(riga_nota, "«NOTE PER IL DM» senza un riferimento a fonte («SRD», «PF1e» o «scheda»)")
    return errori, [t for _, t, _ in blocchi]


def poteri_scheda(path: Path):
    """Nomi (prima cella) delle righe sotto una tabella con intestazione `Potere`."""
    nomi, dentro = [], False
    for r in path.read_text(encoding="utf-8").splitlines():
        if not r.lstrip().startswith("|"):
            dentro = False
            continue
        celle = [c.strip() for c in r.strip().strip("|").split("|")]
        if celle and celle[0].lower() == "potere":
            dentro = True
        elif dentro and celle and not set(celle[0]) <= set("-: "):
            nome = re.sub(r"[*_`]", "", celle[0]).strip()
            if nome:
                nomi.append(nome)
    return nomi


def _sono_artefatto(d: Path) -> bool:
    for f in d.iterdir():
        if not f.is_file():
            continue
        n = f.name
        if n.endswith("SPECCHIETTO-GIOCATORE.md"):
            return True
        if SCHEDA_RX.search(n) and n.endswith(".md") and not n.endswith(".hb.md"):
            return True
        if n.lower().endswith(".html") and not n.lower().endswith("_dm.html"):
            return True
    return False


def trova_artefatti(radice: Path, esclusi: dict):
    """(artefatti, esclusi) come percorsi relativi in forma POSIX; scende dalle
    cartelle e si ferma alla prima che e' un artefatto o un escluso."""
    trovati, saltati = [], []

    def cammina(d: Path):
        for sub in sorted(p for p in d.iterdir() if p.is_dir() and p.name not in DIR_SALTATE):
            rel = sub.relative_to(radice).as_posix()
            if any(rel == k or rel.startswith(k + "/") for k in esclusi):
                if _sono_artefatto(sub) or any(rel == k for k in esclusi):
                    saltati.append(rel)
                continue
            if _sono_artefatto(sub):
                trovati.append(rel)
            else:
                cammina(sub)

    cammina(radice)
    return trovati, saltati


def _specchietti_in(d: Path):
    return sorted(p for p in d.rglob("*SPECCHIETTO-GIOCATORE.md")
                  if not DIR_SALTATE & set(p.relative_to(d).parts))


def controlla(radice: Path, esclusi: dict = None) -> Esito:
    esclusi = ESCLUSI if esclusi is None else esclusi
    e = Esito()
    if not radice.is_dir():
        return e
    artefatti, e.esclusi = trova_artefatti(radice, esclusi)
    e.artefatti = len(artefatti)
    for rel in artefatti:
        d = radice / rel
        files = _specchietti_in(d)
        if not files:
            e.mancanti.append(rel)
            continue
        titoli = []
        for f in files:
            errori, t = controlla_file(f)
            e.errori += errori
            titoli += t
            e.specchietti += 1
        norm = [normalizza(t) for t in titoli]
        for scheda in sorted(d.glob("*.md")):
            if not (SCHEDA_RX.search(scheda.name) and not scheda.name.endswith(".hb.md")):
                continue
            for nome in poteri_scheda(scheda):
                n = normalizza(nome)
                if n and not any(n == t or n in t or t in n for t in norm if t):
                    e.avvisi.append(Rilievo(scheda, 1, f"potere «{nome}» della scheda senza un blocco «##» nello specchietto"))
    return e


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--richiedi-tutti", action="store_true",
                    help="modo severo: un artefatto senza specchietto e' un errore")
    ap.add_argument("--radice", type=Path, default=ARTEFATTI)
    a = ap.parse_args(argv)
    if not a.radice.is_dir():
        print(f"errore: cartella inesistente: {a.radice}", file=sys.stderr)
        return 2
    e = controlla(a.radice)
    codice = e.codice(a.richiedi_tutti)
    if a.json:
        print(json.dumps({
            "errori": [r.formato(a.radice) for r in e.errori],
            "avvisi": [r.formato(a.radice) for r in e.avvisi],
            "mancanti": e.mancanti, "esclusi": e.esclusi,
            "specchietti": e.specchietti, "artefatti": e.artefatti,
            "esito": codice}, ensure_ascii=False, indent=2))
        return codice
    for r in e.errori:
        print(f"ERRORE  {r.formato(a.radice)}")
    for r in e.avvisi:
        print(f"avviso  {r.formato(a.radice)}")
    if e.mancanti:
        tipo = "ERRORE " if a.richiedi_tutti else "avviso "
        print(f"{tipo} mancano {len(e.mancanti)} specchietti: {', '.join(e.mancanti)}")
    for rel in e.esclusi:
        print(f"escluso {rel}: {next(v for k, v in ESCLUSI.items() if rel == k or rel.startswith(k + '/'))}")
    print(f"specchietti: {e.specchietti} file, {e.artefatti - len(e.mancanti)}/{e.artefatti} artefatti coperti, "
          f"{len(e.errori)} errori, {len(e.avvisi)} avvisi, {len(e.mancanti)} mancanti")
    return codice


if __name__ == "__main__":
    sys.exit(main())
