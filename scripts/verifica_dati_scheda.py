#!/usr/bin/env python3
"""
verifica_dati_scheda.py — una scheda eroe rifatta ha ancora tutti i dati.

La lista di un eroe (TOML in docs/reference/dati-obbligatori/) nomina ogni dato
e ogni regola che la sua scheda deve dare al giocatore, con il contesto
(comune, hammerfist, prove), la fonte e la regex che lo cerca, ancorata alla sua
etichetta. Le regole uguali per tutti stanno in un file incluso. Un dato
assente boccia la scheda, a meno che la lista non lo dichiari [[tolto]] con il
perché e il messaggio (cmsg_) che lo approva, o [[sospeso]] con il perché:
una regola da confermare, stampata a ogni lancio, che non boccia.

Una voce è un DATO di gioco (il default), obbligatorio per ogni scheda, oppure
FORMA (`tipo = "forma"`: riquadri e simili), che insieme agli [[a_vista]] si
pretende solo con --forma, per le schede nate dalla S26. Non giudica la leggibilità,
l'impaginazione né se le regole sono giuste.

    python3 scripts/verifica_dati_scheda.py LISTA.toml SCHEDA.pdf \
        --contesto hammerfist|prove [--forma] [--base BASE.pdf] [--tutto-base] [--mutazioni]

SCHEDA e BASE sono PDF (letti con pdftotext -layout) o .txt. Con --base si
controlla che la lista sia quella giusta (sha256, e i dati che citano la base
come fonte ci sono) e si stampano come AVVISO i numeri della base che nella
scheda non si trovano. Con --mutazioni si toglie dalla sezione dell'eroe una
riga alla volta e un numero alla volta, e si conta quante mancanze il controllo
vede: è la misura di quanto la lista copre quella scheda.

Con --tutto-base non conta solo la lista: ogni frase, titolo e riga della
sezione della base deve esserci nella scheda, tante volte quante nella base.
Le frasi si chiudono a . ; : ! ? · • e alle righe vuote, e un titolo in maiuscole
sta da solo; a capo, spazi, trattini
d'a capo e maiuscole non contano. Una riscrittura vuole un [[tolto]] con
`testo` (la frase della base), perche e approvato. [scheda] ignora è la regex
di ciò che è solo impaginazione (piè di pagina). Vale per qualunque oggetto
abbia una sua lista: scheda di un eroe, di un reparto, pagina di libretto.

Exit: 0 tutti i dati ci sono · 1 manca un dato, o un tolto o la base non
valgono · 2 errore d'uso (file, lista o sezione non trovati).
"""
from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
import tomllib
from pathlib import Path

CAMPI = ("id", "codice", "base", "sha256", "approvazione", "inizio")
CONTESTI = ("comune", "hammerfist", "prove")
TIPI = ("dato", "forma")
_NUMERO = re.compile(r"\+?\d+")
_FINE_FRASE = re.compile(r"[.;:!?·•]+(?=\s|$)|\n[ \t]*\n")
# una riga senza minuscole è un titolo: sta da sola
_TITOLO = re.compile(r"^[^a-zà-öø-ÿ\n]*[A-ZÀ-Ö]{2}[^a-zà-öø-ÿ\n]*$", re.MULTILINE)
_CMSG = re.compile(r"cmsg_\w+")
_CON_SEGNO = re.compile(r"(?<![\w+])\+\d+")
_ETICHETTA = re.compile(r"([^\W\d_]{4,})\s*:?\s+(\d+)\b")


class ErroreUso(Exception):
    pass


def regex(modello: str, dove: str, flags: int = 0) -> re.Pattern:
    try:
        return re.compile(modello, flags)
    except re.error as e:
        raise ErroreUso(f"{dove}: regex non valida ({e})") from e


def toml(percorso: Path) -> dict:
    try:
        return tomllib.loads(percorso.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as e:
        raise ErroreUso(f"{percorso}: {e}") from e


def carica(percorso: Path, contesto: str, forma: bool = True) -> dict:
    """La lista dell'eroe più i file inclusi, coi soli dati del contesto.

    Senza `forma` restano fuori le voci `tipo = "forma"` e ciò che si guarda a vista.
    """
    lista = toml(percorso)
    scheda = lista.get("scheda", {})
    mancano = [c for c in CAMPI if not scheda.get(c)]
    if mancano:
        raise ErroreUso(f"{percorso}: in [scheda] manca {', '.join(mancano)}")
    for chiave in ("approvazione", f"approvazione_{contesto}"):
        v = scheda.get(chiave, "manca")
        if v != "manca" and not _CMSG.search(v):
            raise ErroreUso(f'{percorso}: {chiave} è un id cmsg_ oppure "manca"')
    dati = list(lista.get("dato", []))
    sospesi = list(lista.get("sospeso", []))
    a_vista = list(lista.get("a_vista", []))
    for nome in scheda.get("include", []):
        incluso = toml(percorso.parent / nome)
        dati += incluso.get("dato", [])
        sospesi += incluso.get("sospeso", [])
        a_vista += incluso.get("a_vista", [])
    richiesti = ("id", "nome", "cerca", "contesto", "fonte")
    if not dati or any(not all(d.get(c) for c in richiesti) for d in dati):
        raise ErroreUso(f"{percorso}: servono [[dato]] con {', '.join(richiesti)}")
    if any(d["contesto"] not in CONTESTI for d in dati):
        raise ErroreUso(f"{percorso}: contesto è uno di {', '.join(CONTESTI)}")
    if any(d.get("tipo", "dato") not in TIPI for d in dati):
        raise ErroreUso(f"{percorso}: tipo è uno di {', '.join(TIPI)}")
    tutti = {d["id"] for d in dati}
    dati = [d for d in dati if d["contesto"] in ("comune", contesto)
            and (forma or d.get("tipo") != "forma")]
    if not dati or len({d["id"] for d in dati}) != len(dati):
        raise ErroreUso(f"{percorso}: dati assenti o con lo stesso id nel contesto {contesto}")
    for d in dati:
        d["_re"] = regex(d["cerca"], f"dato {d['id']}", re.IGNORECASE)
    if any(s.get("dato") not in tutti or not s.get("perche") for s in sospesi):
        raise ErroreUso(f"{percorso}: [[sospeso]] vuole il dato di un [[dato]] e il perche")
    lista["dato"], lista["tutti"] = dati, tutti
    lista["sospeso"] = {s["dato"]: s["perche"] for s in sospesi}
    if any(not v.get("nome") for v in a_vista):
        raise ErroreUso(f"{percorso}: [[a_vista]] vuole il nome")
    lista["a_vista"] = [v["nome"] for v in a_vista] if forma else []
    return lista


def testo(percorso: Path) -> str:
    if not percorso.is_file():
        raise ErroreUso(f"{percorso}: file non trovato")
    if percorso.suffix.lower() == ".txt":
        return percorso.read_text(encoding="utf-8")
    try:
        r = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(percorso.resolve()), "-"],
                           capture_output=True, check=True)
    except FileNotFoundError as e:
        raise ErroreUso("pdftotext non c'è (pacchetto poppler-utils)") from e
    except subprocess.CalledProcessError as e:
        raise ErroreUso(f"{percorso}: pdftotext non lo legge") from e
    return r.stdout.decode("utf-8", errors="replace")


def sezione(grezzo: str, scheda: dict, percorso: Path) -> str:
    """La parte che la lista descrive (con le righe), preceduta dalla testata della sua pagina."""
    m = regex(scheda["inizio"], "inizio").search(grezzo)
    if not m:
        raise ErroreUso(f"{percorso}: inizio della sezione non trovato ({scheda['inizio']})")
    fine = None
    if scheda.get("fine"):
        fine = regex(scheda["fine"], "fine").search(grezzo, m.end())
    parte = grezzo[m.start():fine.start() if fine else len(grezzo)]
    if scheda.get("testata"):
        prima = list(regex(scheda["testata"], "testata").finditer(grezzo, 0, m.start()))
        if prima:
            parte = prima[-1].group(0) + "\n" + parte
    return parte


def piatto(parte: str) -> str:
    """Segni uniformati e spazi collassati: è il testo in cui si cerca."""
    parte = parte.replace("\u2212", "-").replace("\u2019", "'")
    parte = re.sub("\u00ad\\s*", "", parte)
    return " ".join(parte.split())


def assenti_in(dati: list[dict], parte: str) -> set[str]:
    p = piatto(parte)
    return {d["id"] for d in dati if not d["_re"].search(p)}


def senza_impaginazione(parte: str, scheda: dict) -> str:
    """Toglie ciò che dipende dalle pagine: l'ignora e le testate ripetute."""
    if scheda.get("ignora"):
        parte = regex(scheda["ignora"], "ignora").sub("", parte)
    if scheda.get("testata"):
        viste = []
        parte = regex(scheda["testata"], "testata").sub(
            lambda m: "" if viste else viste.append(1) or m.group(0), parte)
    return parte


def frase(testo_grezzo: str) -> str:
    return piatto(testo_grezzo).casefold().strip(" .;:!?·•")


def quante(frase_base: str, dove: str) -> int:
    return len(re.findall(rf"(?<![\w+]){re.escape(frase_base)}(?!\w)", dove))


def frasi_mancanti(base: str, parte: str, scheda: dict) -> dict[str, int]:
    """Le frasi della base che nella parte compaiono meno volte che nella base."""
    base, parte = (senza_impaginazione(t, scheda) for t in (base, parte))
    di_base, di_parte = piatto(base).casefold(), piatto(parte).casefold()
    mancanti = {}
    for f in dict.fromkeys(frase(x) for x in _FINE_FRASE.split(_TITOLO.sub("\n\\g<0>\n\n", base))):
        if re.search(r"\w", f):
            differenza = quante(f, di_base) - quante(f, di_parte)
            if differenza > 0:
                mancanti[f] = differenza
    return mancanti


def mutazioni(dati: list[dict], parte: str, confronto: tuple[str, dict] | None = None) -> dict:
    """Toglie una riga alla volta, poi un numero alla volta: quante si vedono.

    Si vede quando sparisce almeno un dato in più di quelli che già mancavano.
    """
    def difetti(testo_scheda: str) -> set:
        visti = assenti_in(dati, testo_scheda)
        if confronto:
            visti |= set(frasi_mancanti(confronto[0], testo_scheda, confronto[1]).items())
        return visti

    base = difetti(parte)
    righe = parte.split("\n")
    casi = {
        "righe": [(r.strip(), "\n".join(righe[:i] + righe[i + 1:]))
                  for i, r in enumerate(righe) if r.strip()],
        "numeri": [(" ".join(parte[max(0, m.start() - 30):m.end() + 15].split()) + f"  [{m.group()}]",
                    parte[:m.start()] + parte[m.end():])
                   for m in _NUMERO.finditer(parte)],
    }
    esito = {}
    for tipo, lista in casi.items():
        inosservati = [cosa for cosa, mutato in lista if not difetti(mutato) - base]
        esito[tipo] = (len(lista) - len(inosservati), len(lista), inosservati)
    return esito


def numeri(parte: str) -> set[str]:
    coppie = {f"{e.lower()} {n}" for e, n in _ETICHETTA.findall(parte)}
    return set(_CON_SEGNO.findall(parte)) | coppie


def verifica(lista: dict, nuova: Path, base: Path | None, contesto: str,
             tutto_base: bool = False) -> int:
    scheda, dati = lista["scheda"], lista["dato"]
    problemi: list[str] = []
    tolti: dict[str, dict] = {}
    tolte_frasi: dict[str, dict] = {}
    for t in lista.get("tolto", []):
        nome = t.get("dato") or t.get("testo", "?")
        if not t.get("testo") and nome not in lista["tutti"]:
            problemi.append(f"tolto «{nome}»: non è un dato della lista")
        elif not t.get("perche"):
            problemi.append(f"tolto «{nome}»: manca il perche")
        elif not _CMSG.search(t.get("approvato", "")):
            problemi.append(f"tolto «{nome}»: approvato non cita un messaggio cmsg_")
        elif t.get("testo"):
            tolte_frasi[frase(t["testo"])] = t
        else:
            tolti[nome] = t

    righe = sezione(testo(nuova), scheda, nuova)
    parte = piatto(righe)
    parte_base = righe_base = None
    # con --tutto-base la base può essere un altro foglio: allora lista e sha256 non la riguardano
    della_lista = base is not None and (not tutto_base or base.name == Path(scheda["base"]).name)
    if base:
        righe_base = sezione(testo(base), scheda, base)
        parte_base = piatto(righe_base)
    if base and not della_lista:
        print(f"{base.name} non è il foglio della lista: sha256 e dati della lista non controllati su di esso")
    if della_lista:
        impronta = hashlib.sha256(base.read_bytes()).hexdigest()
        if impronta != scheda["sha256"]:
            problemi.append(f"sha256 della base diverso: {impronta}, la lista dice {scheda['sha256']}")
        problemi += [f"lista sbagliata: «{d['id']}» non c'è nella base"
                     for d in dati
                     if Path(scheda["base"]).name in d["fonte"] and not d["_re"].search(parte_base)]

    assenti = [d for d in dati if not d["_re"].search(parte)]
    sospesi = lista["sospeso"]
    for d in assenti:
        if d["id"] in sospesi:
            print(f"IN SOSPESO: {d['id']}: {d['nome']}: {sospesi[d['id']]}")
        elif d["id"] in tolti:
            t = tolti[d["id"]]
            print(f"tolto (approvato {t['approvato']}): {d['id']}: {t['perche']}")
        else:
            problemi.append(f"MANCA {d['id']}: {d['nome']} ({d['fonte']})")
    if tutto_base:
        for f, n in frasi_mancanti(righe_base, righe, scheda).items():
            if f in tolte_frasi:
                t = tolte_frasi[f]
                print(f"tolto (approvato {t['approvato']}): «{f}»: {t['perche']}")
            else:
                problemi.append(f"DALLA BASE manca{f' ({n} volte)' if n > 1 else ''}: «{f}»")

    approvazione = scheda.get(f"approvazione_{contesto}", scheda["approvazione"])
    if approvazione == "manca":
        print(f"*** APPROVAZIONE MANCA: nessun messaggio approva i dati del contesto {contesto} ***")
    for p in problemi:
        print(p)
    for nome in lista["a_vista"]:
        print(f"DA GUARDARE A VISTA: {nome}")
    if parte_base is not None:
        spariti = sorted(numeri(parte_base) - numeri(parte))
        if spariti:
            print("AVVISO, numeri della base non trovati (non boccia): " + ", ".join(spariti))
    presenti = len(dati) - len(assenti)
    print(f"{scheda['id']} [{scheda['codice']}] {contesto}, {nuova.name}: {presenti}/{len(dati)} dati presenti, "
          + (f"{n} in sospeso, " if (n := sum(d["id"] in sospesi for d in assenti)) else "")
          + ("BOCCIATA" if problemi else "ACCETTATA"))
    return 1 if problemi else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    ap.add_argument("lista", type=Path, help="lista TOML dei dati obbligatori")
    ap.add_argument("nuova", type=Path, help="scheda da controllare (.pdf o .txt)")
    ap.add_argument("--contesto", required=True, choices=CONTESTI[1:], help="dove si usa la scheda")
    ap.add_argument("--forma", action="store_true",
                    help="pretendi anche la forma (schede nate dalla S26)")
    ap.add_argument("--base", type=Path, help="foglio di partenza della lista (.pdf o .txt)")
    ap.add_argument("--tutto-base", action="store_true",
                    help="ogni frase e numero della base deve esserci (richiede --base)")
    ap.add_argument("--mutazioni", action="store_true",
                    help="misura quante righe e numeri tolti il controllo vede")
    args = ap.parse_args(argv)
    if args.tutto_base and not args.base:
        ap.error("--tutto-base richiede --base")
    try:
        lista = carica(args.lista, args.contesto, args.forma)
        if not args.mutazioni:
            return verifica(lista, args.nuova, args.base, args.contesto, args.tutto_base)
        scheda = lista["scheda"]
        parte = sezione(testo(args.nuova), scheda, args.nuova)
        confronto = None
        if args.tutto_base:
            confronto = (sezione(testo(args.base), scheda, args.base), scheda)
        for tipo, (viste, tot, inosservati) in mutazioni(lista["dato"], parte, confronto).items():
            print(f"{tipo}: {viste}/{tot} viste ({100 * viste // max(tot, 1)}%)")
            for cosa in inosservati[:5]:
                print(f"  passa inosservato: {cosa[:110]}")
        return 0
    except ErroreUso as e:
        print(f"errore: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
