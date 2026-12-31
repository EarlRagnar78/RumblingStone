"""Le schermate curate delle funzioni essenziali (R-238 lotto 2, ADR-0181 §6).

Ogni schermata è solo una scelta di tool del catalogo, con un titolo e una riga di aiuto: i moduli
restano quelli generati dagli schemi. Un tool assente dal catalogo si dice, non si nasconde.
"""
from __future__ import annotations

import json
from dataclasses import dataclass

from . import moduli, pagine


@dataclass(frozen=True)
class Blocco:
    tool: str
    titolo: str
    aiuto: str = ""


@dataclass(frozen=True)
class Schermata:
    slug: str
    titolo: str
    intro: str
    blocchi: tuple[Blocco, ...] = ()


SCHERMATE: tuple[Schermata, ...] = (
    Schermata("serata", "Preparare la serata", "Incontro, tesoro, griglia e controllo del corredo.", (
        Blocco("suggest_encounter", "Proporre un incontro"),
        Blocco("suggest_loot", "Proporre il tesoro"),
        Blocco("suggest_map", "Scegliere una griglia"),
        Blocco("validate_corredo", "Controllare il corredo da stampare"))),
    Schermata("scheda", "Cercare una scheda", "Creature, PNG e antagonisti del Bestiario.", (
        Blocco("cerca_scheda", "Cerca o apri una scheda",
               "Scrivi le parole nel primo campo, oppure il percorso di una scheda .md dentro Bestiario/ nel secondo."),)),
    Schermata("stato", "Stato della campagna", "Il cruscotto §0 di campaign/state.md.", (
        Blocco("leggi_stato", "Leggere un'altra sezione",
               "Il numero della sezione, oppure l'elenco dei titoli."),)),
    Schermata("chiusura", "Chiudere la sessione", "Le domande di fine sessione: scrivono il log."),
    Schermata("materiali", "Recap, handout e booklet", "I materiali da portare al tavolo.", (
        Blocco("session_recap", "Recap della sessione", "Per i giocatori, senza spoiler."),
        Blocco("hype_homebrew", "Handout e recap in Homebrewery"),
        Blocco("build_booklet_html", "Booklet in pergamena"),
        Blocco("export_booklet_typst", "Booklet in PDF"))),
    Schermata("mappa", "Rendere una mappa", "Dalla griglia al disegno.", (
        Blocco("render_map_svg", "Disegnare la mappa"),
        Blocco("validate_maps", "Controllare le griglie"),
        Blocco("export_uvtt", "Esportare per il tavolo virtuale"))),
)
PER_SLUG = {s.slug: s for s in SCHERMATE}


def indice() -> str:
    voci = "".join(f'<li><a href="/schermata/{s.slug}">{pagine.esc(s.titolo)}</a> '
                   f'<small>{pagine.esc(s.intro)}</small></li>' for s in SCHERMATE)
    return f'<h2>Funzioni essenziali</h2><ul>{voci}</ul><h2>Tutti i tool</h2>'


def blocco(b: Blocco, tool: dict | None, predefiniti: dict[str, str] | None = None) -> str:
    aiuto = f"<p><small>{pagine.esc(b.aiuto)}</small></p>" if b.aiuto else ""
    if tool is None:
        return (f'<section><h2>{pagine.esc(b.titolo)}</h2>'
                f'{pagine.errore(f"Il tool {b.tool} non è in questo catalogo.")}</section>')
    form = moduli.modulo(tool.get("inputSchema", {}), "/tool/" + b.tool, predefiniti)
    # un riquadro per blocco: ogni modulo ha il suo esito
    ident = f"esito-{b.tool}"
    form = form.replace('hx-target="#esito"', f'hx-target="#{ident}"')
    return (f'<section><h2>{pagine.esc(b.titolo)}</h2>{aiuto}{form}'
            f'<div id="{ident}" aria-live="polite"></div></section>')


def schema_domande(domande: list[dict]) -> dict:
    """Le domande di `session_wizard --domande` come schema d'ingresso, con titolo e tipo."""
    tipi = {"intero": {"type": "integer"}, "testo_lungo": {"type": "array"},
            "json": {"type": "json"}}
    return {"properties": {d["chiave"]: {**tipi.get(d["tipo"], {"type": "string"}), "title": d["titolo"]}
                           for d in domande}}


def chiusura(domande: list[dict]) -> str:
    form = moduli.modulo(schema_domande(domande), "/schermata/chiusura")
    return ('<p>Un campo vuoto prende il valore predefinito. L\'invio scrive il log della sessione '
            f'sul ramo di gruppo.</p>{form}<div id="esito" aria-live="polite"></div>')


def risposte(domande: list[dict], inviato: dict[str, str]) -> str:
    """Le risposte del modulo come testo JSON per `--risposte-json`."""
    return json.dumps(moduli.argomenti(schema_domande(domande), inviato), ensure_ascii=False)
