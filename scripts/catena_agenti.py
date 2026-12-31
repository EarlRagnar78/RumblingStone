"""La catena degli agenti per una richiesta mista (ADR-0175, lotto A di R-007).

Due passi, entrambi dati e non codice. ``segnali(prompt, percorsi)`` dice che cosa
tocca il lavoro (D1): le parole del messaggio e i percorsi del diff. ``componi(segnali)``
mette gli agenti a strati (D2): chi produce, chi verifica, ``autore-documenti`` per
ultimo. Un messaggio senza lavoro dà la catena vuota. Il suggerimento resta un
suggerimento (D5): la scelta del primo agente resta a ``instradamento_agenti.scegli``.
"""
from __future__ import annotations

import re
from pathlib import Path

PRODUTTORI = ("autore-master", "autore-prosa-gioco", "integratore-dm",
              "sincronizzatore-giocato", "piattaforma", "cartografo", "impaginatore",
              "art-director", "regolista", "sviluppatore", "custode-memoria")
VERIFICATORI = ("custode-canone", "lettore-a-freddo")
ULTIMO = "autore-documenti"

# Segnale -> (parole del prompt, prefissi dei percorsi del diff).
SEGNALI: "dict[str, tuple[str, tuple[str, ...]]]" = {
    "codice": (r"\b(script|ci rossa|test|hook|pytest|workflow|validator|bug|cache|token|context\w*|\w+\.py)\b",
               ("scripts/", ".github/", "converters/", ".claude/hooks")),
    "motore": (r"\b(dm\.py|dmcore|sottocomando|server mcp)\b", ("scripts/dmcore/",)),
    "piattaforma": (r"\b(promuovi|stable|testing|unstable|rilascio|release|libreria)\b",
                    ("plans/piattaforma", "requirements")),
    "numeri": (r"\b(statblock|scheda|schede|potenzia\w*|gs|cr|boost)\b", ("Bestiario/",)),
    "master": (r"\b(master|stanze|incontri|arc\d+-def|bottega)\b", (r"re:^\d\d_[^/]*/(APPARATO-)?ARC\d+-DEF",)),
    "prosa_gioco": (r"\b(read-aloud|handout|recap|dialoghi?|echi|teaser)\b",
                    ("campaign/recaps/", "campaign/lore/")),
    "immagine": (r"\b(immagini?|ritratt\w*|copertina|prompt immagine)\b",
                 ("campaign/ai-media-prompts/", "Bestiario/tokens/")),
    "mappa": (r"\b(mappa|mappe|battle map|uvtt)\b", (r"re:/Mappe/",)),
    "impaginazione": (r"\b(impagin\w*|booklet|pdf|stampa)\b", (r"re:^booklets?/|/booklets?/",)),
    "giocato": (r"\b(giocato|serata|ramo di gruppo|patch ferme)\b", ("campaign/sessions/",)),
    "memoria": (r"\b(memoria|memory\.md|archivia\w*)\b", ()),  # MEMORIA.md è generata (ADR-0087): non è un segnale
    "documento": (r"\b(adr|guida|piano|readme|documento)\b", ("docs/", "plans/")),
}
# Segnale -> agenti produttori che chiama (le regole come dati).
PRODUCE = {
    "codice": ("sviluppatore",), "motore": ("integratore-dm",),
    "piattaforma": ("piattaforma",), "numeri": ("regolista",),
    "master": ("autore-master",), "prosa_gioco": ("autore-prosa-gioco",),
    "immagine": ("art-director",), "mappa": ("cartografo",),
    "impaginazione": ("impaginatore",), "giocato": ("sincronizzatore-giocato",),
    "memoria": ("custode-memoria",),
}
# Segnale -> verificatori che chiama.
VERIFICA = {
    "master": ("custode-canone", "lettore-a-freddo"),
    "prosa_gioco": ("custode-canone", "lettore-a-freddo"),
    "numeri": ("custode-canone",), "mappa": ("custode-canone",),
    "giocato": ("custode-canone",),
}
# I segnali di sola documentazione non aprono lavoro da soli.
SOLO_DOCUMENTI = {"documento"}


def _percorso_combacia(percorso: str, prefissi: "tuple[str, ...]") -> bool:
    """Un prefisso semplice o, con ``re:``, un'espressione regolare sul percorso."""
    return any(re.search(x[3:], percorso) if x.startswith("re:") else percorso.startswith(x)
               for x in prefissi)


def segnali(prompt: str, percorsi: "list[str] | tuple[str, ...]" = ()) -> "list[str]":
    """I segnali del lavoro, nell'ordine di ``SEGNALI``: parole del prompt o percorsi del diff."""
    out = []
    for nome, (rx, prefissi) in SEGNALI.items():
        if re.search(rx, prompt or "", re.I) or any(
                _percorso_combacia(Path(p).as_posix(), prefissi) for p in percorsi):
            out.append(nome)
    return out


def componi(sig: "list[str]") -> "list[str]":
    """La catena a strati: produttori (il master prima della prosa, D3), verificatori,
    ``autore-documenti`` per ultimo. Vuota se nessun segnale chiede lavoro."""
    if not sig:
        return []
    produttori = {a for s in sig for a in PRODUCE.get(s, ())}
    verificatori = {a for s in sig for a in VERIFICA.get(s, ())}
    scritti = [a for a in PRODUTTORI if a in produttori]
    if not scritti and not (set(sig) & SOLO_DOCUMENTI):
        return []
    out = scritti + [a for a in VERIFICATORI if a in verificatori]
    # Ogni catena con lavoro chiude con la documentazione, una volta.
    return out + [ULTIMO]


# Sopra questa lunghezza (in parole) un messaggio può nascondere lavoro che le parole non nominano.
PAROLE_LUNGO = 60
# Senza segnali, da questa lunghezza in su il silenzio è sospetto (può non essere «nessun lavoro»).
PAROLE_SILENZIO = 20
# Segnali che da soli non dicono quale lavoro sia: tengono la confidenza bassa.
SEGNALI_DEBOLI = {"memoria", "documento"}


def confidenza(prompt: str, percorsi: "list[str] | tuple[str, ...]" = ()) -> str:
    """``alta``, ``media`` o ``bassa``: quanto ci si può fidare che la catena composta sia intera.

    La misura sul set d'oro (R-186) dice che gli errori sono quasi tutti omissioni: la catena
    composta è corta, non sbagliata. Quindi la confidenza scende dove l'omissione è probabile:
    messaggio lungo (poche parole nominano tutto il lavoro), nessun segnale in un messaggio non
    breve, segnale solo debole. Un percorso del diff che combacia è una prova dura e la alza.
    Regole fisse, non tarate sui casi: sono la prima ipotesi, e la misura le giudica."""
    sig = segnali(prompt, percorsi)
    parole = len((prompt or "").split())
    if not sig:
        return "bassa" if parole >= PAROLE_SILENZIO else "alta"
    if set(sig) <= SEGNALI_DEBOLI:
        return "bassa"
    sul_diff = bool(percorsi) and set(segnali("", percorsi)) >= set(sig)
    if parole > PAROLE_LUNGO and not sul_diff:
        return "media"
    return "alta"


def misura_dettaglio(casi: "list[dict]") -> dict:
    """Sui casi con ``catena_attesa``: richiamo (agenti attesi che la catena ha) e precisione
    (agenti composti che erano attesi), medie per caso; i casi con catena e attesa entrambe
    vuote contano 1 su entrambi. Più la confidenza di ogni caso e se la catena era esatta."""
    righe = []
    for c in casi:
        att = c.get("catena_attesa")
        if att is None:
            continue
        got = componi(segnali(c["testo"]))
        a, g = set(att), set(got)
        righe.append({
            "mancano": [x for x in att if x not in g],
            "in_piu": [x for x in got if x not in a],
            "richiamo": len(a & g) / len(a) if a else 1.0,
            "precisione": len(a & g) / len(g) if g else 1.0,
            "esatta": att == got,
            "confidenza": confidenza(c["testo"]),
        })
    n = len(righe)
    por = {k: [r for r in righe if r["confidenza"] == k] for k in ("alta", "media", "bassa")}
    return {
        "casi": n,
        "richiamo": sum(r["richiamo"] for r in righe) / n if n else 0.0,
        "precisione": sum(r["precisione"] for r in righe) / n if n else 0.0,
        "con_omissioni": sum(bool(r["mancano"]) for r in righe),
        "con_eccessi": sum(bool(r["in_piu"]) for r in righe),
        "per_confidenza": {k: (sum(r["esatta"] for r in v), len(v)) for k, v in por.items()},
        "righe": righe,
    }


def misura(casi: "list[dict]") -> "tuple[int, int, float]":
    """Sui casi con ``catena_attesa``: (esatte, totali, Jaccard medio fra attesa e composta).
    La catena attesa è il bersaglio, non una regola: la misura dice quanto ci si avvicina."""
    esatte = tot = 0
    somma = 0.0
    for c in casi:
        att = c.get("catena_attesa")
        if att is None:
            continue
        got = componi(segnali(c["testo"]))
        tot += 1
        esatte += att == got
        u = set(att) | set(got)
        somma += len(set(att) & set(got)) / len(u) if u else 1.0
    return esatte, tot, (somma / tot if tot else 0.0)


def main(argv: "list[str] | None" = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="La catena composta per una richiesta (ADR-0175).")
    ap.add_argument("--misura", action="store_true", help="misura sul set d'oro")
    ap.add_argument("--prova", default="", help="il testo della richiesta")
    ap.add_argument("--percorso", action="append", default=[], help="un percorso del diff")
    a = ap.parse_args(argv)
    if a.misura:
        import json
        oro = Path(__file__).resolve().parents[1] / "plans" / "instradamento" / "agenti-oro.json"
        e, t, j = misura(json.loads(oro.read_text(encoding="utf-8"))["casi"])
        print(f"catena_attesa: {e}/{t} esatte, Jaccard medio {j:.2f}")
        d = misura_dettaglio(json.loads(oro.read_text(encoding="utf-8"))["casi"])
        print(f"richiamo medio {d['richiamo']:.2f}, precisione media {d['precisione']:.2f}; "
              f"casi con agenti mancanti {d['con_omissioni']}/{d['casi']}, "
              f"con agenti in più {d['con_eccessi']}/{d['casi']}")
        print("esatte per confidenza: " + ", ".join(
            f"{k} {v[0]}/{v[1]}" for k, v in d["per_confidenza"].items()))
        return 0
    catena = componi(segnali(a.prova, a.percorso))
    print(" → ".join(catena) if catena else "nessuna catena: il messaggio non chiede lavoro")
    print(f"confidenza: {confidenza(a.prova, a.percorso)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
