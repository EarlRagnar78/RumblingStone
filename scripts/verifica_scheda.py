#!/usr/bin/env python3
"""verifica_scheda.py — tutte le verifiche di regola di una scheda, in una chiamata (ADR-0124).

Scopo
  Un agente che scrive o corregge una scheda chiede al server MCP
  (`rumblingstone-tools`) «che cosa non torna?» e riceve, per ogni difetto,
  la **regola**, il valore **atteso**, quello che la scheda **ha**, la
  **fonte** che decide e `file:riga`. Corregge e richiama finché è pulita.
  Sola lettura: non scrive mai il canone.

  Mette insieme i verificatori che esistono, più il controllo dei gradi:
    talenti  prerequisiti dei talenti (`verifica_talenti`: SRD d20 → manuali
             3.5 → PF1e)
    numeri   pf nella fascia dei dadi vita, BAB, tiri salvezza, lotta,
             attacco, iniziativa (`conformita_statblocchi.giudica`)
    abilita  gradi delle abilità: massimo per abilità e punti disponibili
             (capacità `creature.gradi` del plugin; 3.5 e PF1e)
    incantesimi  ogni incantesimo scritto per livello è nella lista della classe
             (o in un dominio) e non sotto il suo livello (capacità
             `creature.liste_incantesimi`; 3.5 dall'SRD, PF1e dal PRD)
    incantatori  incantesimi al giorno (tabella della classe, incantesimi
             bonus, slot di dominio o di scuola), conosciuti, livello massimo
             lanciabile e CD (capacità `creature.incantatori`; ADR-0126, lotto 3)
    prestigio  i requisiti delle classi di prestigio: bonus di attacco base
             delle altre classi, gradi (massimo prima dell'ingresso e abilità
             scritta), talenti, razza, allineamento, livello d'incantesimo,
             divinità, lingua e regione dichiarate dalla scheda (R-401)
             (capacità `creature.prestigio`; ADR-0126, lotto 3-bis)
    creatura_base  dadi vita razziali e armatura naturale della creatura base
             che la fonte della scheda dichiara («SRD *Ogre* + …»), e il dado
             dei suoi attacchi naturali nel conto del danno (capacità
             `creature.base`; ADR-0126, lotto 5). Una scheda di taglia uguale
             alla base si giudica com'è; un passo in su (Medium fino a
             Colossal) aggiunge l'incremento di armatura naturale delle taglie;
             per l'armatura naturale due passi o più, e un passo in giù, restano
             non verificabili. Il dado dell'attacco naturale segue invece la
             taglia in su e in giù, lungo la catena dei dadi singoli
    grado_di_sfida  il grado di sfida scritto contro livelli di classe (da PG o
             da PNG), eccezioni di razza e creatura base (tabella `[gs]` della
             capacità `creature.costruzione`; ADR-0126, lotto 5)
    velocita  la velocità a terra scritta contro razza, movimento veloce di barbaro e
             monaco, armatura media o pesante (tabella `[movimento]` della capacità
             `creature.costruzione`; ADR-0126, lotto 7)
    difese    resistenza agli incantesimi (razza + livelli di classe, monaco) e
             riduzione del danno del barbaro (tabella `[difese]` della capacità
             `creature.costruzione`; ADR-0126, lotto 7)
    linguaggi i linguaggi automatici della razza e il Druidico del druido nella riga
             dei linguaggi (tabella `[linguaggi]` della capacità
             `creature.costruzione`; ADR-0126, lotto 7)
    ricchezza il valore minimo dell'equipaggiamento (oggetti dal prezzo certo)
             contro quello di un PNG del suo livello effettivo (tabella
             `[oggetti]` della capacità `creature.costruzione`; ADR-0126, lotto 8)
    numero_talenti  quanti talenti: per dadi vita, bonus di classe, umano; fuori
             dal conto quelli concessi dalla classe e quelli dichiarati
             («(B)», «(razziale)», «(dominio)», «(difetto)») (ADR-0126, lotto 4)

  Le regole sono quelle del plugin del sistema della scheda (`sistemi/<id>`).
  Un numero o un livello che viene dal solo sito (righe di `*_nomi.toml`, salvo
  ciò che PCGen conferma) non fa mai una violazione: va fra i non verificabili
  col motivo (R-402–R-404).
  Un livello di incantesimo che viene dal solo sito (righe di `*_nomi.toml`) non fa
  mai una violazione: va fra i non verificabili col motivo (R-402).
  Un conto che il plugin non sa fare non compare: `non_verificabili` dice che
  cosa resta fuori e perché.

Uso
  python3 scripts/verifica_scheda.py Bestiario/png/x.md           # una scheda
  python3 scripts/verifica_scheda.py Bestiario/villain --json     # una cartella, per l'agente
  python3 scripts/verifica_scheda.py x.md --check                 # esce 1 se c'è una violazione
  python3 scripts/verifica_scheda.py x.md --fatti                 # non giudica: talenti, incantesimi,
                                                                  # capacità speciali e righe di «Tattiche»
                                                                  # e «Descrizione», in JSON (ADR-0126);
                                                                  # `blocchi`: una voce per scheda del file

Exit  0 = misura fatta (o nessuna violazione con --check)
      1 = violazioni, solo con --check
      2 = errore d'uso

Solo stdlib.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import verifica_talenti as VT  # noqa: E402
from dmcore import lettura_creatura as L  # noqa: E402
from dmcore import bonus as B  # noqa: E402
from dmcore.sistemi import (MOTIVO_FONTE_UNICA, classe_da_confermare, classi_fuori_srd,  # noqa: E402
                            numeri_confermati)
from dmcore.testo import senza_storia  # noqa: E402

#: campo di conformita_statblocchi → riga della scheda dove cercarlo
ETICHETTE = {"BAB": ("bab", "base attack"), "lotta": ("lotta", "grapple", "bmc"),
             "Temp": ("temp", "fort"), "Rifl": ("rifl", "ref"), "Vol": ("vol", "will"),
             "pf": ("pf", "hp"), "iniziativa": ("iniz", "init"), "attacco": ("attacc", "attack", "melee", "mischia")}


def _leggi(p: Path) -> str:
    """La scheda senza la storia, con le stesse righe (R-359): da qui passa ogni conto."""
    return senza_storia(p.read_text(encoding="utf-8", errors="replace"))


def _riga(testo: str, campo: str) -> "int | None":
    chiavi = ETICHETTE.get(campo, (campo.lower(),))
    for i, r in enumerate(testo.splitlines(), 1):
        if any(k in r.lower() for k in chiavi):
            return i
    return None


#: Tolleranza zero su tiri salvezza e attacco (DM, 2026-11-12). `--tolleranza`
#: la rimette com'era: TS fino a +4 sopra l'atteso, attacco fra −1 e +2.
SEVERO = True


#: R-319. Le classi di prestigio che la lettura non conosce contano zero in BAB e
#: tiri salvezza: se la scheda scrive i loro valori **con la fonte**
#: («Cantore delle tempeste 3 Temp +1, Rifl +3, Vol +3 `[Private source — …]`»), lo
#: scarto che la lettura vede si controlla contro quella somma. Nessuna tabella
#: nostra: il numero è quello della scheda, la verifica è che la somma torni.
#: Il BAB si scrive «BAB di classe +1»: un «BAB +1» nudo lo leggerebbe la lettura come
#: il BAB della creatura (`BAB_SCRITTO`).
_VALORI_CLASSE = re.compile(r"(?P<v>(?:(?:BAB di classe|Temp|Rifl|Vol)\s*[+-]\d+\s*,?\s*)+)")
_FONTE_DICHIARATA = re.compile(r"\[(?:Private source|Fonte|SRD|PRD)[^\]]*\]", re.I)
#: «amuleto dei pugni possenti +1» (3.5: *amulet of mighty fists*; la scheda di Maewen scrive anche
#: «potenti»): potenziamento ai colpi senz'armi, e solo a quelli.
_AMULETO_PUGNI = re.compile(r"(?:amulet of mighty fists|amuleto dei pugni (?:possenti|potenti))\s*\+(\d)", re.I)
_COLPO_SENZ_ARMI = re.compile(r"\b(?:colpo senz['’]armi|senz['’]armi|unarmed strike|pugno|pugni)\b", re.I)


def _prestigio_dichiarato(testo: str, tipo: str, sistema: str) -> "dict[str, int]":
    """{campo: bonus} che le classi del `tipo` ignote alla lettura portano, se dichiarati con la fonte."""
    import conformita_statblocchi as C
    regole = C.regole_conformita(sistema)
    fuori: "dict[str, int]" = {}
    for pezzo in re.split(r"[/,]", tipo.split("·")[0]):
        m = re.match(r"^\s*(?P<nome>[^\d]+?)\s+(?P<liv>\d+)\s*$", pezzo)
        if not m or C._livelli_di_classe(pezzo, regole):
            continue        # non è una classe, o la lettura la conta già
        nome, liv = m.group("nome").strip(), m.group("liv")
        for clausola in re.split(r"[;\n]", testo):
            q = re.search(rf"(?<!\w){re.escape(nome)}\s+{liv}\s+{_VALORI_CLASSE.pattern}(?P<resto>[^;\n]*)",
                          clausola, re.I)
            if not q or not _FONTE_DICHIARATA.search(q.group("resto")):
                continue
            for campo, v in re.findall(r"(BAB|Temp|Rifl|Vol)(?: di classe)?\s*([+-]\d+)", q.group("v")):
                fuori[campo] = fuori.get(campo, 0) + int(v)
            break
    return fuori


def _potenziamento_a_mani_nude(testo: str, mischia: str) -> int:
    """Il bonus dell'amuleto dei pugni dichiarato, se il primo attacco è un colpo senz'armi."""
    m = _AMULETO_PUGNI.search(testo)
    if not m or not _COLPO_SENZ_ARMI.search(re.split(r"[+-]\d", mischia, maxsplit=1)[0]):
        return 0
    return int(m.group(1))


def _classi_dubbie(s: "L.Scheda", sistema: str) -> "list[str]":
    """Le classi con un livello, nel tipo o nel titolo, i cui numeri vengono da una fonte sola."""
    if sistema != "dnd35":
        return []
    testo = f"{s.tipo or ''}\n{s.testo.split(chr(10), 1)[0]}"
    return [f"{n} {m.group(1)}" for n in L.T._DATI.get("classi_nomi", {}) if classe_da_confermare(L.T._DATI, n)
            and (m := re.search(rf"(?<![\w-]){re.escape(n)}\s+(\d{{1,2}})\b", testo, re.I))]


def numeri(p: Path) -> "tuple[list[dict], list[dict]]":
    """(violazioni, non verificabili) dei numeri di una scheda."""
    import conformita_statblocchi as C
    with contextlib.redirect_stdout(io.StringIO()):
        s = L.leggi(p)
        if s is None:
            return [], []
        if not C.del_sistema(p):
            sis = VT.sistema_di(p, s.testo)
            return [], [{"file": VT_rel(p), "riga": None, "verifica": "numeri", "regola": "sistema",
                         "testo": f"i conti di scheda non coprono il sistema {sis}", "fonte": sis}]
        g = C.giudica(s, severo=SEVERO)
    viol, nv = [], []
    dichiarati = B.dichiarati(L.senza_note(s.testo))
    ignote = (VT.leggi(p) or {}).get("classi_ignote") or []
    if not g["verificabile"]:
        nv.append({"file": g["file"], "riga": None, "verifica": "numeri", "regola": "lettura",
                   "testo": "dadi vita o caratteristiche non leggibili: nessun conto parte", "fonte": "srd"})
    prestigio = _prestigio_dichiarato(L.senza_note(s.testo), s.tipo, VT.sistema_di(p, s.testo))
    dubbie = _classi_dubbie(s, VT.sistema_di(p, s.testo))
    perche_dubbie = f"{', '.join(dubbie)}: dado vita, BAB e tiri salvezza da {MOTIVO_FONTE_UNICA}"
    if dubbie:
        nv.append({"file": g["file"], "riga": _riga(s.testo, "tipo"), "verifica": "numeri",
                   "regola": "numero.classe", "testo": perche_dubbie + ": non si contano", "fonte": "3.5 manuali"})
    for campo, (scritto, atteso, scarto) in g["scarti"].items():
        if isinstance(scarto, int) and scarto and (
                scarto == prestigio.get(campo)
                or (campo == "attacco" and scarto == _potenziamento_a_mani_nude(L.senza_note(s.testo), s.mischia))):
            continue        # lo scarto è tutto del bonus che la scheda dichiara con la sua fonte
        voce = {"file": g["file"], "riga": _riga(s.testo, campo), "verifica": "numeri",
                "regola": f"numero.{campo}", "atteso": atteso, "ha": scritto,
                "testo": f"{campo} {scritto}, la regola dà {atteso} (scarto {scarto:+d})"
                if isinstance(scarto, int) else f"{campo} {scritto}, la regola dà {atteso}",
                "fonte": "srd"}
        if campo in B.CAMPI_TS or campo == "attacco":
            contate = B.somma(dichiarati.get(campo, []))[1]
            voce["bonus_contati"] = [{"valore": v.valore, "tipo": v.tipo, "sorgente": v.sorgente}
                                     for v in contate]
            voce["testo"] += ("; bonus dichiarati e contati: "
                              + ", ".join(f"+{v.valore} {v.tipo.replace('_', ' ')} ({v.sorgente})"
                                          for v in contate) if contate
                              else "; la scheda non dichiara nessun bonus su questo numero")
        if "-cr" not in p.name:
            # conformita_statblocchi è collaudato sulle schede `*-cr*.md`; nei dossier
            # («BAB/Lotta: +8 / +10») la lettura prende il numero sbagliato
            voce["nota"] = "scheda a dossier: la lettura dei numeri non è collaudata su questo formato"
        elif ignote:
            voce["nota"] = "classi che la lettura non conosce: " + ", ".join(ignote)
        if dubbie and campo != "iniziativa":   # l'iniziativa non dipende dalla classe
            voce["nota"] = perche_dubbie
        if g["template"]:
            voce["nota"] = f"lo scarto si spiega col template {g['template']}"
        if campo in g["come_la_fonte"]:
            voce["nota"] = "uguale alla fonte trascritta"
        if g["decisione"]:
            voce["nota"] = f"decisione aperta al DM: {g['decisione']}"
        (nv if "nota" in voce else viol).append(voce)
    return viol, nv


def VT_rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else str(p)


def talenti(p: Path) -> "tuple[list[dict], list[dict], list[dict]]":
    f = VT.leggi(p)
    if f is None:
        return [], [], []
    v, nv = VT.verifica(f)
    for x in v + nv:
        x["verifica"] = "talenti"
    ign = [{"file": f["file"], "riga": f["riga"], "verifica": "talenti", "regola": "nome",
            "testo": f"«{n}» non è un talento di nessuna fonte", "fonte": None} for n in f["ignoti"]]
    return v, nv, ign


#: riga delle abilità: «**Abilità**: Ascoltare +12, …», «Skills: Hide +5, …»
RIGA_ABILITA = re.compile(r"(?:^|[\s*·])(?:Abilit[àa]|Skills)\**:?\**\s+(?=[A-ZÀ-Ý])(.+?)(?=\s·\s|\s\*\*[A-ZÀ-Ý]|$)")
VOCE_ABILITA = re.compile(r"([A-Za-zÀ-ú' ]+?)(?:\s*\(([^)]*)\))?\s*([+\-−]\d+)")
#: talenti che danno +2 a due abilità o +3 a una, nominati fuori dalla riga dei talenti:
#: lì non si sa su quale abilità, e il margine vale per tutte
TALENTI_ABILITA = re.compile(r"Skill Focus|Abilità Focalizzata|Alertness|Allerta|Acrobatic|Agile|Athletic|Atletico|"
                             r"Deceitful|Deft Hands|Diligent|Investigator|Magical Aptitude|Negotiator|Nimble Fingers|"
                             r"Persuasive|Persuasivo|Self-Sufficient|Stealthy|Furtivo|Animal Affinity", re.I)


@lru_cache(maxsize=None)
def _abilita_it() -> "dict[str, str]":
    import lessico_regole as LR
    return {LR.norma(v["it"]): v["srd35"].lower() for v in LR.tabella_35() if v["tipo"] == "abilità"}


@lru_cache(maxsize=None)
def _classi_it() -> "dict[str, str]":
    import lessico_regole as LR
    return {v["it"].lower(): v["srd35"].lower() for v in LR.tabella_35()
            if v["tipo"] in ("classe", "classe di prestigio")}


def _punti_di_classe(regole: dict, classe: str) -> "int | None":
    v = regole.get("classi", {}).get(classe)
    if v is None:   # le classi 3.5 fuori SRD (classi_manuali.toml e classi_nomi.toml)
        m = classi_fuori_srd(regole).get(classe) or {}
        if "punti" in (m.get("diverge") or ()) or not numeri_confermati(m, "punti"):
            return None
        return m.get("punti")
    return v.get("gradi") if isinstance(v, dict) else v


def _bonus_dei_talenti(nomi: "list[str]", sistema: str, effetti: dict, chiave: dict,
                       dv: int) -> "tuple[dict[str, int], int]":
    """({abilità: bonus}, bonus su tutte) che i talenti scritti danno alle abilità.

    I numeri sono del plugin (`effetti_talenti`): +2 a due abilità, +3 a una
    scelta. L'abilità scelta sta fra parentesi accanto al talento; se non si
    legge, il bonus vale per tutte (il conto resta una condizione necessaria).
    Dove il bonus cresce coi gradi (PF1e) si prende il più alto che i dadi vita
    permettono. Bonus di talenti diversi sulla stessa abilità si sommano."""
    import lessico_regole as LR
    per: dict[str, int] = {}
    a_tutte = 0
    for nome in nomi:
        r = VT.risolvi(sistema, nome)
        e = effetti.get((r or {}).get("en", "").lower())
        if not e:
            continue
        b = e["bonus_con_gradi"] if dv >= e.get("con_gradi", 10 ** 6) else e["bonus"]
        if e.get("a_scelta"):
            m = re.search(r"[(:]\s*([^)]+)", nome)
            en = _abilita_it().get(LR.norma(m.group(1).strip()), m.group(1).strip().lower()) if m else None
            en = next((k for k in chiave if en and (en == k or en.startswith(k + " "))), None)
            if en is None:
                a_tutte = max(a_tutte, b)
            else:
                per[en] = per.get(en, 0) + b
            continue
        for a in e.get("abilita", []):
            k = next((k for k in chiave if a == k or a.startswith(k + " ")), a)
            per[k] = per.get(k, 0) + b
    return per, a_tutte


def _talenti_d_abilita(nomi: "list[str]", testo: str, sistema: str, regole: dict,
                       dv: int) -> "tuple[dict[str, int], int]":
    """Il bonus dei talenti sulle abilità: dalla riga dei talenti, e se lì non ce
    n'è da dove il testo li nomina («Allerta dal famiglio», una riga dei talenti
    che la lettura non trova): valgono lo stesso, sulle loro abilità."""
    effetti, chiave = regole.get("effetti_talenti", {}), regole["chiave"]
    per, a_tutte = _bonus_dei_talenti(nomi, sistema, effetti, chiave, dv)
    if not per and not a_tutte:
        altrove = [m.group(0) for m in re.finditer(rf"(?:{TALENTI_ABILITA.pattern})(?:\s*\([^)]*\))?", testo, re.I)]
        per, a_tutte = _bonus_dei_talenti(list(dict.fromkeys(altrove)), sistema, effetti, chiave, dv)
    return per, a_tutte



_MEZZOSANGUE = re.compile(r"half[- ]?(?:elf|orc)|mezz['’ ]?(?:elf|orc)|\w+\s*/\s*human|human\s*/\s*\w+", re.I)


def _e_umano(testo: str, nomi) -> bool:
    """Umano, non mezzosangue: il mezzelfo «(elf/human)» e il mezzorco hanno
    sangue umano ma non il talento né i punti abilità in più dell'umano (SRD)."""
    if _MEZZOSANGUE.search(testo):
        return False
    return bool(re.search(rf"\b(?:{'|'.join(nomi)})\b", testo, re.I))


def _salto_da_velocita(testo: str, regole: dict) -> int:
    """Quanto la velocità scritta dà a Saltare (SRD, «Jump»: +4 ogni 10 piedi
    oltre i 30, −6 ogni 10 piedi sotto). 0 se la scheda non scrive una sola
    riga della velocità."""
    r = regole.get("salto")
    righe = list(_RIGA_VELOCITA.finditer(testo))
    if not r or len(righe) != 1:
        return 0
    numero = float(righe[0].group(1).replace(",", "."))
    piedi = round(numero * 5 / 1.5) if righe[0].group(2).lower() == "m" else round(numero)
    passi = (piedi - r["velocita"]) // r["ogni"]
    return passi * (r["piu"] if passi > 0 else r["meno"])


def _razza_senza_dv(senza_dv: dict, dove: str, tipo: str) -> "str | None":
    """Quale razza senza dadi vita razziali di `[mdl]` è la scheda (hobgoblin,
    drow, orco…), o None: una sola deve combaciare, col suo tipo, e senza un
    modello nel titolo."""
    sue = [r for r, rx in senza_dv["nomi"].items() if re.search(rf"(?<![\w-])(?:{rx})(?![\w-])", dove, re.I)
           and re.search(rf"\b{senza_dv['razze'][r]['tipo']}\b", _tipo_en(tipo), re.I)]
    return sue[0] if len(sue) == 1 and not _MODELLO.search(dove) else None


def _razza_srd(dove: str, regole: dict) -> "str | None":
    """Quale delle razze di `[razze]` è la scheda, o None: una sola deve
    combaciare, e nessuna delle «altre» (un duergar è «umanoide (nano)» ma i
    suoi bonus alle abilità non sono quelli del nano)."""
    nomi = regole.get("razze_nomi") or {}
    if any(re.search(rf"\b(?:{n})\b", dove, re.I) for n in nomi.get("altre", [])):
        return None
    if _MEZZOSANGUE.search(dove):
        trovate = [r for r in ("half-elf", "half-orc")
                   if any(re.search(rf"\b(?:{n})\b", dove, re.I) for n in nomi.get(r, []))]
    else:
        trovate = [r for r, v in nomi.items() if r != "altre" and not r.startswith("half-")
                   and any(re.search(rf"\b(?:{n})\b", dove, re.I) for n in v)]
    return trovate[0] if len(trovate) == 1 else None


#: SRD 3.5, Hide: «Size» (le taglie sotto la Media non arrivano qui, vedi _razza_coi_dv)
_NASCONDERSI_DI_TAGLIA = {"Large": -4, "Huge": -8, "Gargantuan": -12, "Colossal": -16}


def _razza_coi_dv(testo: str, dove: str, tipo: str, regole: dict, sistema: str) -> "str | None":
    """Quale creatura coi dadi vita razziali di `[razze_dv]` è la scheda (bugbear, gnoll,
    minotauro…), o None. La dichiara la riga della fonte («SRD *Bugbear* + Rogue 5»);
    altrimenti il suo nome deve stare, solo, nel titolo o nel tipo. In tutti e due i casi
    il tipo della creatura base deve essere quello della scheda, e niente modello nel titolo."""
    from dmcore import creature_base as CB
    tabella = regole.get("razze_dv") or {}
    if not tabella or _MODELLO.search(dove):
        return None
    m = _FONTE_SCHEDA.search(testo)
    trovata = CB.dichiarata(m.group(1), sistema) if m else None
    if trovata is None:
        nomi = [k for k in tabella if re.search(rf"(?<![\w-]){re.escape(k)}s?(?![\w-])", dove, re.I)]
        voci = CB.tabella(sistema)
        trovata = (nomi[0], voci[nomi[0]]) if len(nomi) == 1 and nomi[0] in voci else None
    if trovata is None or trovata[0] not in tabella or trovata[1]["tipo"] not in _tipo_en(tipo):
        return None
    if trovata[1]["taglia"] not in ("Medium", "Large", "Huge", "Gargantuan", "Colossal"):
        return None        # più piccola di Media: il bonus di taglia a Nascondersi non è nella tabella
    return trovata[0]


_RIGA_CA = re.compile(r"^(?:ca-dettaglio:|\W*(?:CA|AC)\b)", re.I)
_MATERIALI = (("mithral", re.compile(r"\bmithr[ai]l", re.I)),
              ("legnoscuro", re.compile(r"\b(?:legno\s*scuro|darkwood)", re.I)))


def _oggetti_della_ca(testo: str, sistema: str) -> "list[list[tuple]]":
    """Per ogni riga della CA con un'armatura o uno scudo della tabella del plugin, le sue voci:
    (tipo, nome, bonus base, Des massima, testo della voce)."""
    from dmcore import classe_armatura as CA
    armature, scudi = CA.tabelle(sistema)
    righe = []
    for riga in testo.splitlines():
        if not _RIGA_CA.search(riga):
            continue
        voci = []
        for v in CA.leggi(riga if "(" in riga else f"({riga})", sistema):
            if v.tipo in ("armatura", "scudo"):
                o = CA._oggetto(v.testo, scudi if v.tipo == "scudo" else armature)
                if o is not None:
                    voci.append((v.tipo, o[0], o[1], o[2], v.testo))
        if voci:
            righe.append(voci)
    return righe


def _penalita_di_prova(testo: str, regole: dict, sistema: str) -> "tuple[int, str]":
    """(penalità minima, da cosa) che armatura e scudo della scheda danno alle prove.

    Si legge la riga della CA, e solo se il file ne ha una sola con un'armatura o
    uno scudo della tabella: con due schede non si sa di chi è la riga delle
    abilità. La penalità è la più bassa possibile: ogni oggetto si conta perfetto
    (−1, ogni armatura magica lo è), il mithral e il legnoscuro tolgono la loro
    parte. Il carico, che può solo alzarla, non si conta."""
    pp = regole.get("penalita_di_prova")
    if not pp:
        return 0, ""
    per_armatura = {(v["ca"], v["des_max"]): v["penalita"] for v in pp["armature"].values()}
    per_scudo = {v["ca"]: v["penalita"] for v in pp["scudi"].values()}
    trovate = []
    for voci in _oggetti_della_ca(testo, sistema):
        tot, nomi = 0, []
        for tipo, nome, ca, des_max, voce in voci:
            piena = per_scudo.get(ca) if tipo == "scudo" else per_armatura.get((ca, des_max))
            if piena is None:
                continue
            meno = next((pp[m] for m, r in _MATERIALI if r.search(voce)), pp["perfetta"])
            tot += max(0, piena - meno)
            nomi.append(nome)
        if nomi:
            trovate.append((tot, ", ".join(nomi)))
    return trovate[0] if len(trovate) == 1 else (0, "")


def _blocchi_dei_dati(p: Path, intero: str) -> "list[dict] | None":
    """Le schede di un file che si giudicano una per una, o None se il file è una scheda sola.

    Un master con più recinti ```statblocco``` si taglia coi suoi recinti (come sempre); un file di
    pregenerate (`_di_pregenerate`) si taglia coi blocchi di `_blocchi_dei_fatti`. Ogni altro file
    resta intero, come prima."""
    import conformita_statblocchi as C
    with contextlib.redirect_stderr(io.StringIO()):
        recinti = list(C._recinti_del_master(intero))
    blocchi = _blocchi_dei_fatti(intero.split("\n"), VT.sistema_di(p, intero))
    if len(recinti) > 1 or (len(blocchi) > 1 and _di_pregenerate(p, intero)):
        return blocchi
    return None


def _scheda_per_scheda(p: Path, giudica) -> "tuple[list[dict], list[dict]]":
    """Applica `giudica(p, testo, riga0, dal_nome)` al file, o a ognuna delle sue schede.

    Un file con più recinti (un master d'arco) si taglia coi blocchi di
    `--fatti`: ogni scheda si giudica da sola, dal suo titolo alla scheda dopo,
    e le sue voci portano il titolo nella chiave `scheda`. `riga0` sono le righe
    che precedono il pezzo nel file; `dal_nome` le parole del nome del file che
    aiutano a riconoscere la razza (vuote in un master, dove il nome del file
    non dice di chi è la scheda)."""
    intero = _leggi(p)
    righe = intero.split("\n")
    blocchi = _blocchi_dei_dati(p, intero)
    if blocchi is None:
        return giudica(p, intero, 0, p.stem.replace("-", " "))
    viol, nv = [], []
    for b in blocchi:
        v, n = giudica(p, "\n".join(righe[b["inizio"] - 1:b["fine"]]), b["inizio"] - 1, "")
        viol += [dict(x, scheda=b["titolo"]) for x in v]
        nv += [dict(x, scheda=b["titolo"]) for x in n]
    return viol, nv


def abilita(p: Path) -> "tuple[list[dict], list[dict]]":
    """(violazioni, non verificabili) dei gradi delle abilità.

    La scheda scrive il bonus totale, non i gradi: i gradi **minimi** che un
    bonus chiede sono bonus − modificatore della caratteristica chiave − margine
    (sinergia +2, razza) − il bonus dei talenti su quell'abilità. Due regole, tutte e due condizioni necessarie:
      gradi.massimo  i gradi minimi di un'abilità non superano il massimo
                     (3.5: dadi vita + 3; PF1e: dadi vita, più 3 d'abilità di classe)
      gradi.punti    la somma dei gradi minimi non supera i punti abilità che
                     classi e dadi vita razziali danno
    e, per chi ha soltanto livelli di classe tutti con l'elenco nel plugin (3.5):
      gradi.massimo.fuori_classe  un'abilità che non è di nessuna delle sue
                     classi ha il massimo dimezzato, e i suoi gradi costano il doppio
    La penalità di armatura alla prova (lotto 6): l'armatura e lo scudo della riga della CA
    abbassano il bonus scritto delle abilità di forza e destrezza che la subiscono, quindi
    alzano i gradi minimi; si conta la più bassa possibile (oggetti perfetti).
    Con margini larghi vede gli errori grossi, non quelli di un punto.
    Un file con più schede si giudica scheda per scheda (`_scheda_per_scheda`)."""
    return _scheda_per_scheda(p, _abilita_di_una_scheda)


def _abilita_di_una_scheda(p: Path, testo: str, riga0: int, dal_nome: str) -> "tuple[list[dict], list[dict]]":
    """Il giudizio di `abilita` su una scheda sola (vedi `_scheda_per_scheda`)."""
    import lessico_regole as LR
    from dmcore import sistemi as S
    f = VT.leggi_testo(testo, p) or {}
    s = L.leggi_testo(testo, p)
    if s is None:
        return [], []
    n_riga, riga = next(((i + 1 + riga0, m.group(1)) for i, r in enumerate(s.testo.splitlines())
                         if (m := RIGA_ABILITA.search(r)) and re.search(r"[+−-]\d", m.group(1))), (None, None))
    if riga is None:
        return [], []
    sistema = VT.sistema_di(p, s.testo)
    rel = VT_rel(p)
    try:
        regole = S.dati(sistema, "creature.gradi")
    except S.ErroreSistemi as e:
        return [], [{"file": rel, "riga": n_riga, "verifica": "abilita", "regola": "sistema",
                     "testo": str(e), "fonte": sistema}]
    car = {k: v for k, v in s.attributi.items() if isinstance(v, int)}
    dv = sum(g.n for g in s.gruppi)
    livelli = f.get("livelli") or {k: v for k, v in L.livelli_di_classe(s).items()}
    ignote = list(f.get("classi_ignote") or [])
    # senza riga dei talenti la lettura non le nomina: le classi da fonte sola si dicono lo stesso
    gia = {x.lower() for x in ignote} | {f"{c} {n}".lower() for c, n in livelli.items()}
    ignote += [x for x in _classi_dubbie(s, sistema) if x.lower() not in gia]
    base = {"file": rel, "riga": n_riga, "verifica": "abilita",
            "fonte": "srd" if sistema == "dnd35" else f"{sistema} prd"}
    if not dv or "Int" not in car:
        return [], [{**base, "regola": "lettura", "testo": "dadi vita o Intelligenza non leggibili"}]
    r = regole["regole"]
    intel = (car["Int"] - 10) // 2
    # il tipo sta nella riga `tipo:` (o «Type»); il più lungo che combacia, perché
    # «monstrous humanoid» contiene «humanoid»
    riga_tipo = next((x for x in s.testo.splitlines() if re.match(r"\W*(?:tipo|type)\b", x, re.I)), s.testo[:400])
    alias = S.dati(sistema, "creature.costruzione").get("alias_tipo", {})
    nomi_tipo = {**{t: t for t in regole["tipi"]}, **{it: en for it, en in alias.items() if en in regole["tipi"]}}
    tipo = next((nomi_tipo[t] for t in sorted(nomi_tipo, key=len, reverse=True)
                 if re.search(rf"\b{re.escape(t)}\b", riga_tipo, re.I)), None)
    # le classi che la lettura dei livelli non conosce ma il plugin dei gradi sì («Druid 9»)
    livelli = dict(livelli)
    for voce in ignote:
        nome, _, n = voce.rpartition(" ")
        livelli[nome] = livelli.get(nome, 0) + int(n)
    razziali = max(0, dv - sum(livelli.values()))
    quote, sconosciute = [], []
    # le abilità di classe (lotto 6 di ADR-0126): si giudica «fuori classe» solo chi ha
    # soltanto livelli di classe, tutti con l'elenco nel plugin; un chierico può avere
    # quelle di ogni dominio, perché i domini non si leggono qui
    elenchi, fuori = regole.get("di_classe") or {}, regole.get("fuori_classe") or {}
    sue: "set[str] | None" = set() if elenchi and fuori and livelli else None
    for classe, n in livelli.items():
        k = classe.lower()
        nomi_classe = (k, VT.T._ALIAS.get(k, k), _classi_it().get(k, k))
        elenco = next((elenchi[c] for c in nomi_classe if c in elenchi), None)
        if sue is not None:
            sue = None if elenco is None else sue | set(elenco)
        if sue is not None and "cleric" in nomi_classe:
            sue |= {a for v in (regole.get("di_dominio") or {}).values() for a in v}
        pt = next((x for x in (_punti_di_classe(regole, c) for c in nomi_classe)
                   if x is not None), None)
        if pt is None:
            sconosciute.append(f"{classe} {n}")
        else:
            quote.append((n, pt))
    if razziali:
        if tipo is None:
            sconosciute.append("tipo della creatura")
        else:
            quote.append((razziali, regole["tipi"][tipo]))
    per_dado = [max(r["minimo_per_dado"], pt + intel) for _, pt in quote]
    punti = sum(n * q for (n, _), q in zip(quote, per_dado)) + (r["primo_dado"] - 1) * max(per_dado, default=0)
    umano = _e_umano(s.testo[:1500], ("human", "umano", "umana"))
    punti += (dv + r["primo_dado"] - 1) * r["umano_per_livello"] if umano else 0
    massimo = dv + r["massimo_piu"] + r.get("bonus_di_classe", 0)
    # margine: sinergia o oggetto +2; razza +2 (mostri: +4, o +8 se la scheda parla di bonus razziali).
    # Il bonus dei talenti non è margine: va solo alle abilità che il talento nomina.
    margine = 2 + (8 if re.search(r"razzial|racial", s.testo, re.I) else 4 if razziali else 2)
    chiave = regole["chiave"]
    da_talento, a_tutte = _talenti_d_abilita(f.get("nomi") or [], s.testo, sistema, regole, dv)
    viol, nv, somma, lette = [], [], 0, 0
    voci = []
    for nome, _, bonus in VOCE_ABILITA.findall(re.sub(r"[*_`]", "", riga)):
        nome = nome.strip()
        en = _abilita_it().get(LR.norma(nome), nome.lower())
        en = next((k for k in chiave if en == k or en.startswith(k + " ")), None)
        if en is not None:
            voci.append((nome, en, bonus))
    # il margine vero (lotto 6 di ADR-0126): per chi ha soltanto livelli di classe ed è di una
    # delle razze dell'SRD, razza e sinergie si contano voce per voce invece del margine fisso
    preciso, scritte = None, {en for _, en, _ in voci}
    if sue is not None and not razziali and regole.get("margine"):
        dove_ = " ".join((riga_tipo, s.testo.split("\n", 1)[0], dal_nome))
        razza_ = _razza_srd(dove_, regole) or _razza_senza_dv(
            S.dati(sistema, "creature.costruzione").get("mdl") or {"razze": {}, "nomi": {}}, dove_, s.tipo or riga_tipo)
        if razza_ is not None and not re.search(r"razzial|racial", s.testo, re.I):
            preciso = regole["razze"].get(razza_, {})
    if razziali and regole.get("margine"):
        # chi ha dadi vita razziali (bugbear, gnoll, minotauro…): il bonus razziale del suo
        # capitolo dei mostri, voce per voce, invece del margine fisso di +4 o +8
        dove_ = " ".join((riga_tipo, s.testo.split("\n", 1)[0], dal_nome))
        coi_dv = _razza_coi_dv(testo, dove_, s.tipo or riga_tipo, regole, sistema)
        if coi_dv is not None:
            from dmcore import creature_base as CB
            preciso = dict(regole["razze_dv"][coi_dv])
            # il modificatore di taglia a Nascondersi (SRD, Hide: Grande −4, Enorme −8, Mastodontica
            # −12, Colossale −16) sta nel bonus scritto: senza, i gradi dedotti di un gigante
            # sarebbero 4 in meno e un'abilità oltre il massimo passerebbe
            di_taglia = _NASCONDERSI_DI_TAGLIA.get(CB.tabella(sistema)[coi_dv]["taglia"], 0)
            if di_taglia:
                preciso["hide"] = preciso.get("hide", 0) + di_taglia
    pp = regole.get("penalita_di_prova") or {}
    penalita, da_armatura = _penalita_di_prova(s.testo, regole, sistema)
    da_velocita = _salto_da_velocita(s.testo, regole) if preciso is not None else 0
    for nome, en, bonus in voci:
        lette += 1
        mod = (car.get(chiave[en], 10) - 10) // 2 if chiave[en] else 0
        talento = max(da_talento.get(en, 0), a_tutte)
        if preciso is not None:
            fonti = [x for x in regole.get("sinergie", {}).get(en, []) if x in scritte]
            margine = regole["margine"]["oggetto"] + preciso.get(en, 0) + regole["margine"]["sinergia"] * len(fonti)
        pen = penalita * (2 if en in pp.get("doppia", ()) else 1) if en in pp.get("abilita", ()) else 0
        if en == "jump":
            margine += da_velocita                       # SRD, Saltare: +4 o −6 ogni 10 piedi di velocità
        minimi = int(bonus.replace("−", "-")) - mod - margine - talento + pen
        if sue is not None and not razziali and not any(a == en or a.startswith(en + " (") for a in sue):
            # fuori classe: il massimo è la metà e ogni grado costa il doppio (SRD, «Skills Summary»)
            tetto = massimo / fuori["massimo_diviso"]
            somma += max(0, minimi) * fuori["costo"]
            if minimi > tetto:
                viol.append({**base, "regola": "gradi.massimo.fuori_classe", "abilita": en,
                             "atteso": f"{tetto:g}", "ha": minimi,
                             "testo": f"{nome} {bonus}: servono almeno {minimi} gradi "
                                      f"(tolti {mod:+d} di caratteristica, {margine} di margine"
                                      + (f" e {talento} dei talenti" if talento else "")
                                      + (f", aggiunti {pen} di penalità di {da_armatura}" if pen else "")
                                      + f"), ma non è un'abilità di nessuna delle sue classi: il massimo è {tetto:g}"})
            continue
        somma += max(0, minimi)
        if minimi > massimo:
            viol.append({**base, "regola": "gradi.massimo", "abilita": en, "atteso": massimo, "ha": minimi,
                         "testo": f"{nome} {bonus}: servono almeno {minimi} gradi "
                                  f"(tolti {mod:+d} di caratteristica, {margine} di margine"
                                  + (f" e {talento} dei talenti" if talento else "")
                                  + (f", aggiunti {pen} di penalità di {da_armatura}" if pen else "")
                                  + f"), il massimo è {massimo}"})
    if sconosciute:
        dubbie = [x for x in sconosciute if classe_da_confermare(L.T._DATI, x.rpartition(" ")[0])]
        nv.append({**base, "regola": "gradi.punti", "testo": "punti abilità non calcolabili: "
                   + ", ".join(sconosciute) + " fuori dalle regole del plugin"
                   + (f"; {', '.join(dubbie)}: punti abilità per livello da {MOTIVO_FONTE_UNICA}" if dubbie else "")})
        nv += [{**v, "nota": "classi che la lettura non conosce: il massimo può essere più alto"} for v in viol]
        return [], nv
    if lette and somma > punti:
        viol.append({**base, "regola": "gradi.punti", "atteso": punti, "ha": somma,
                     "testo": f"le abilità scritte chiedono almeno {somma} gradi, "
                              f"classi e dadi vita ne danno {punti}"})
    return viol, nv


# --- incantesimi: sono nella lista della classe, al livello scritto? (ADR-0124 §10) ---

#: «- 5° (3+1): *colpo infuocato* (CD 19), …», «Level 3: Dispel Magic, …», «**2°** — *aiuto*»
RIGA_LIVELLO = re.compile(r"^\s*(?:[-*•]\s*)?\**(?:Level\s+|Livello\s+)?(\d)(?:°|º|st|nd|rd|th)?\**\s*"
                          r"(?:\([^)]*\))?\s*\**\s*[:—–-]\s*(\S.*)$", re.I)
#: come una scheda nomina la classe che lancia
CLASSI_INCANTATRICI = {"chieric": "cleric", "cleric": "cleric", "clr": "cleric", "mag[oa]\\b": "wizard", "wizard": "wizard",
                       "wiz": "wizard", "stregon": "sorcerer", "sorcerer": "sorcerer", "sor\\b": "sorcerer",
                       "bard": "bard", "brd": "bard", "druid": "druid", "drd": "druid", "paladin": "paladin",
                       "pal\\b": "paladin", "ranger": "ranger", "rgr": "ranger"}
TESTA_INCANTESIMI = re.compile(r"incantesimi|spells", re.I)


@lru_cache(maxsize=None)
def _incantesimi_it() -> "dict[str, str]":
    import lessico_regole as LR
    out: dict = {}
    for v in LR.tabella_35():
        if v["tipo"] != "incantesimo":
            continue
        # anche le varianti del lessico («Risata incontenibile» senza Tasha)
        for it in [v["it"], *(v.get("varianti") or "").split("|")]:
            if it.strip():
                out.setdefault(LR.norma(it), v["srd35"])
    return out


_GRADO_EN = re.compile(r"^(greater|lesser|mass|improved)\s+(.+)$")


def _forma_srd(k: str) -> str:
    """«greater dispel magic» → «dispel magic greater»: l'SRD scrive «Dispel Magic, Greater»."""
    m = _GRADO_EN.match(k)
    return f"{m.group(2)} {m.group(1)}" if m else k


def _pezzi_della_lista(testo: str) -> "list[str]":
    """La lista divisa alle virgole e ai punti e virgola fuori da parentesi tonde e quadre:
    «dardo incantato* (4 dardi, 1d4+1)» resta un pezzo solo."""
    pezzi, buf, prof = [], [], 0
    for ch in testo:
        if ch in "([":
            prof += 1
        elif ch in ")]" and prof:
            prof -= 1
        if ch in ",;" and prof == 0:
            pezzi.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    pezzi.append("".join(buf))
    return pezzi


@lru_cache(maxsize=None)
def _liste(sistema: str) -> "tuple[dict, dict, dict, dict]":
    """(classe → {nome normalizzato: livello}, dominio → idem, nome normalizzato →
    nome della fonte, classe → nomi che vengono dai manuali).

    Ordine delle fonti (DM, 2026-11-12): prima la lista dell'SRD, poi quella dei
    manuali 3.5 (`liste_manuali`, da PCGen: solo nomi e livelli). Una classe che
    pesca dalle liste altrui (`liste_prese`: anima prescelta → chierico, accordo
    sublime → bardo, stregone, mago) eredita quelle liste."""
    import lessico_regole as LR
    from dmcore import sistemi as S
    d = S.dati(sistema, "creature.liste_incantesimi")
    nomi: dict = {}

    def piatta(gruppo: dict) -> dict:
        out: dict = {}
        for chiave, livelli in gruppo.items():
            for liv, voci in livelli.items():
                for n in voci:
                    k = LR.norma(n)
                    nomi.setdefault(k, n)
                    out.setdefault(chiave, {})[k] = min(int(liv), out.get(chiave, {}).get(k, 9))
        return out
    liste, domini = piatta(d.get("liste", {})), piatta(d.get("domini", {}))
    dai_manuali: dict = {}
    # I manuali da PCGen, poi quelli che PCGen non ha da dndtools (R-214) e quelli
    # che mancavano ancora per nome (R-402).
    for gruppo in ("liste_manuali", "liste_dndtools", "liste_nomi"):
        for chiave, voci in piatta(d.get(gruppo, {})).items():
            for k, liv in voci.items():
                if k not in liste.setdefault(chiave, {}):
                    liste[chiave][k] = liv
                    dai_manuali.setdefault(chiave, set()).add(k)
    # I domini dei manuali hanno un prefisso: valgono solo dove la scheda segna
    # l'incantesimo come di dominio. Senza il segno, un chierico prenderebbe per
    # buono qualunque incantesimo che uno dei 102 domini dei manuali concede.
    for gruppo in ("domini_manuali", "domini_dndtools", "domini_nomi"):
        for chiave, voci in piatta(d.get(gruppo, {})).items():
            for k, liv in voci.items():
                domini.setdefault("manuali:" + chiave, {}).setdefault(k, liv)
    for chiave, altre in d.get("liste_prese", {}).items():
        if chiave in liste and chiave not in altre:
            continue          # ha una lista sua
        for altra in altre:
            for k, liv in liste.get(altra, {}).items():
                if altra == chiave:
                    continue
                mia = liste.setdefault(chiave, {})
                mia[k] = min(liv, mia.get(k, 9))
                if k in dai_manuali.get(altra, ()):
                    dai_manuali.setdefault(chiave, set()).add(k)
    return liste, domini, nomi, dai_manuali


@lru_cache(maxsize=None)
def _solo_dal_sito(sistema: str) -> "frozenset[str]":
    """Gli incantesimi che stanno soltanto in `liste_nomi` e `domini_nomi` (R-402): i loro
    livelli per classe vengono dal solo sito, PCGen non ne dà nessuno."""
    import lessico_regole as LR
    from dmcore import sistemi as S
    d = S.dati(sistema, "creature.liste_incantesimi")

    def nomi_di(*gruppi: str) -> "set[str]":
        return {LR.norma(n) for g in gruppi for livelli in d.get(g, {}).values()
                for voci in livelli.values() for n in voci}
    return frozenset(nomi_di("liste_nomi", "domini_nomi")
                     - nomi_di("liste", "liste_manuali", "liste_dndtools", "domini", "domini_manuali",
                               "domini_dndtools"))


@lru_cache(maxsize=None)
def _coppie_dal_sito(sistema: str) -> "frozenset[tuple[str, str]]":
    """Le coppie (classe, nome) il cui livello viene solo da `liste_nomi`: un nome può
    stare in una lista di PCGen per una classe e avere dal solo sito il livello di un'altra."""
    import lessico_regole as LR
    from dmcore import sistemi as S
    d = S.dati(sistema, "creature.liste_incantesimi")

    def coppie(*gruppi: str) -> "set[tuple[str, str]]":
        return {(c, LR.norma(n)) for g in gruppi for c, livelli in d.get(g, {}).items()
                for voci in livelli.values() for n in voci}
    vecchie = coppie("liste", "liste_manuali", "liste_dndtools")
    nuove = coppie("liste_nomi") - vecchie
    proprie = {c for c, _ in vecchie | nuove}
    for classe, altre in d.get("liste_prese", {}).items():
        if classe in proprie and classe not in altre:
            continue          # ha una lista sua, come in `_liste`
        nuove |= {(classe, n) for c, n in list(nuove) if c in altre and (classe, n) not in vecchie}
    return frozenset(nuove)


def _dal_sito(sistema: str, classi: "list[str]", k: str) -> bool:
    """Il livello di `k` per queste classi viene solo dal sito? Con classi combinate
    basta una fonte buona perché il giudizio resti."""
    if k in _solo_dal_sito(sistema):
        return True
    liste, coppie = _liste(sistema)[0], _coppie_dal_sito(sistema)
    return (any((c, k) in coppie for c in classi)
            and not any(k in liste.get(c, {}) and (c, k) not in coppie for c in classi))


@lru_cache(maxsize=None)
def _classi_dei_manuali(sistema: str) -> "list[tuple[re.Pattern, str]]":
    """Le classi con una lista che l'SRD non ha, come le nomina una scheda: il nome
    inglese e, dove il lessico lo dà, quello italiano. Le più lunghe per prime
    («savage bard» prima di «bard»)."""
    from dmcore import sistemi as S
    try:
        liste = _liste(sistema)[0]
    except S.ErroreSistemi:
        return []
    srd = set(CLASSI_INCANTATRICI.values())
    it = {k: v.get("it") for k, v in classi_fuori_srd(L.T._DATI).items()} if sistema == "dnd35" else {}
    out = []
    for nome in sorted(liste, key=len, reverse=True):
        if nome in srd or len(nome) < 5 or not re.fullmatch(r"[a-z' -]+", nome):
            continue
        for forma in filter(None, (nome, it.get(nome))):
            # una parola sola («adept», «innato») è anche una parola comune: vale
            # solo con il livello dopo («Adept 5») o come «Healer Spells»
            coda = r"(?!\w)" if " " in forma else r"(?=\s*\**\s*\d|\s+spells\b)"
            out.append((re.compile(r"(?<!\w)" + re.escape(forma) + coda, re.I), nome))
    return out


def _classi_nella_riga(riga: str, sistema: str) -> "set[str]":
    trovate = {v for k, v in CLASSI_INCANTATRICI.items() if re.search(r"\b" + k, riga, re.I)}
    for rx, nome in _classi_dei_manuali(sistema):
        m = rx.search(riga)
        if m:
            # «savage bard» non è anche «bard»
            trovate -= {v for v in trovate if v in m.group(0).lower()}
            return trovate | {nome}
    return trovate


#: quante righe non vuote possono stare fra l'intestazione e la lista («Livello
#: incantatore 14…», «Esempio di preparazione:»)
FRA_TESTA_E_LISTA = 4
CLASSE_CON_LIVELLO = r"\s*\**\s*\d{1,2}\b"


def _classe_che_lancia(righe: "list[str]", i: int, sistema: str = "dnd35") -> "str | None":
    """La classe che lancia la riga i: quella nominata dall'intestazione degli
    incantesimi più vicina sopra; se l'intestazione non la nomina («Prepared
    Spells:»), l'unica classe incantatrice scritta con il suo livello più sopra
    nello stesso blocco («Chierico 12»)."""
    testa = None
    altro = 0
    for j in range(i, max(-1, i - 20), -1):
        r = righe[j]
        if j != i and RIGA_LIVELLO.match(r):
            continue                                   # un'altra riga della lista
        if TESTA_INCANTESIMI.search(r):
            testa = j
            break
        if j != i and r.strip():
            altro += 1
            if altro > FRA_TESTA_E_LISTA or r.lstrip().startswith("#"):
                return None                            # fra la lista e l'intestazione c'è dell'altro
    if testa is None:
        return None
    riga = righe[testa] if testa != i else righe[testa].split("—")[0]
    trovate = _classi_nella_riga(riga, sistema)
    if trovate:
        # «Bardo 8 + Accordo Sublime 1»: la lista è l'unione delle due
        return "+".join(sorted(trovate))
    for j in range(testa - 1, max(-1, testa - 40), -1):
        r = righe[j]
        if re.match(r"\s*(?:---+|\*\*\*+)\s*$", r):
            return None                                # finisce il blocco della creatura
        con_livello = {c for c in _classi_nella_riga(r, sistema)
                       if any(re.search(rx.pattern + CLASSE_CON_LIVELLO, r, re.I)
                              for rx, n in _classi_dei_manuali(sistema) if n == c)
                       or any(re.search(r"\b" + k + r"[a-z]*" + CLASSE_CON_LIVELLO, r, re.I)
                              for k, v in CLASSI_INCANTATRICI.items() if v == c)}
        if con_livello:
            return "+".join(sorted(con_livello))
        if r.lstrip().startswith("#") and j < testa - 1:
            return None
    return None


def incantesimi(p: Path) -> "tuple[list[dict], list[dict]]":
    """(violazioni, non verificabili) degli incantesimi scritti per livello.

    Regole: `incantesimo.lista` (l'incantesimo non è nella lista della classe né
    in un dominio), `incantesimo.livello` (è scritto a un livello più basso del
    suo; più alto si accetta, è uno slot superiore o un talento di metamagia).
    Un nome che le liste non hanno (manuali, nomi propri) non è verificabile."""
    testo = _leggi(p)
    sistema = VT.sistema_di(p, testo)
    from dmcore import sistemi as S
    try:
        liste, domini, nomi, dai_manuali = _liste(sistema)
    except S.ErroreSistemi:   # il sistema non ha liste di classe
        return [], []
    import lessico_regole as LR
    it = _incantesimi_it() if sistema == "dnd35" else {}
    righe = testo.splitlines()
    viol, nv = [], []
    for i, riga in enumerate(righe):
        m = RIGA_LIVELLO.match(riga)
        if not m or "*" not in m.group(2) and not re.search(r"\bLevel\b", riga):
            continue
        if re.match(r"\d", m.group(2)):      # «1–4: cura, …» è un intervallo, non un livello
            continue
        classe = _classe_che_lancia(righe, i, sistema)
        if classe is None or not all(c in liste for c in classe.split("+")):
            continue
        sua: dict = {}
        for c in classe.split("+"):
            for nome_k, liv in liste[c].items():
                sua[nome_k] = min(liv, sua.get(nome_k, 9))
        manuale = set().union(*(dai_manuali.get(c, set()) for c in classe.split("+")))
        scritto = int(m.group(1))
        di_dominio = False
        for pezzo in _pezzi_della_lista(re.sub(r"\((?:CD|DC)[^)]*\)", "", m.group(2))):
            if re.search(r"\bdomini[oa]\b|\bdomain\b", pezzo, re.I):
                di_dominio = True
            dominio = di_dominio or bool(re.search(r"\((?:D|d)\)|\bD\b\s*$", pezzo))
            nome = re.sub(r"\b(?:domini[oa]|domain)\s*:?|\([^)]*\)|[×x]\s*\d+\b|\bD\s*$", "", pezzo).strip(" *_.·")
            k = LR.norma(nome)
            if not k or len(k) < 3 or re.fullmatch(r"[\d+ /]+", k):
                continue
            k = LR.norma(it[k]) if k in it else k
            if k not in nomi and _forma_srd(k) in nomi:
                k = _forma_srd(k)
            dal_sito = _dal_sito(sistema, classe.split("+"), k)
            base = {"file": VT_rel(p), "riga": i + 1, "verifica": "incantesimi", "incantesimo": nome,
                    "fonte": "prd" if sistema != "dnd35" else "3.5 manuali (solo sito)" if dal_sito else
                    "3.5 manuali (PCGen)" if k in manuale else "srd"}
            if k not in nomi:
                nv.append({**base, "regola": "incantesimo.nome", "atteso": None, "ha": None,
                           "testo": f"«{nome}» non è nelle liste del plugin {sistema}"})
                continue
            suo = sua.get(k)
            da_dominio = min((d[k] for n_d, d in domini.items()
                              if k in d and (dominio or not n_d.startswith("manuali:"))), default=None)
            if suo is None and da_dominio is not None and "cleric" in classe.split("+"):
                suo = da_dominio
            elif suo is not None and dominio and da_dominio is not None:
                suo = min(suo, da_dominio)
            # ciò che viene solo dal sito non accusa la scheda
            dove, coda = (nv, f"; classe e livello da {MOTIVO_FONTE_UNICA}") if dal_sito else (viol, "")
            if suo is None:
                dove.append({**base, "regola": "incantesimo.lista", "atteso": f"lista {classe}", "ha": "fuori lista",
                             "testo": f"{nomi[k]} non è nella lista {classe}{coda}"})
            elif scritto < suo:
                dove.append({**base, "regola": "incantesimo.livello", "atteso": suo, "ha": scritto,
                             "testo": f"{nomi[k]} è di {suo}° livello per {classe}, la scheda lo scrive al {scritto}°{coda}"})
    return viol, nv


_LI = re.compile(r"(?:\bLI|\bCL|incantatore di|livello (?:dell['’]\s*)?incantatore)\s*(\d{1,2})", re.I)
_SPECIALISTA = re.compile(r"specialist|scuol[ae] proibit|prohibited school|\b(?:abiurator|ammaliator|divinator|evocator|"
                          r"illusionist|invocator|necromant|trasmutator)", re.I)
_CAR = {"Sag": r"(?:Sag|Wis)", "Int": r"Int", "Car": r"(?:Car|Cha)"}


#: I segreti del Maestro del Sapere (SRD 3.5, «Loremaster»): Newfound Arcana dà un
#: incantesimo bonus di 1°, More Newfound Arcana uno di 2°.
_SEGRETI = ((re.compile(r"(?<!Altro )(?<!More )\b(?:Arcano Ritrovato|Newfound Arcana)\b", re.I), 1),
            (re.compile(r"\b(?:Altro Arcano Ritrovato|More Newfound Arcana)\b", re.I), 2))


def _con_i_segreti(attesi: "list[tuple[int, int]] | None", intorno: str) -> "list[tuple[int, int]] | None":
    """Gli slot attesi più quelli dei segreti del Maestro del Sapere scritti vicino alla lista."""
    if not attesi:
        return attesi
    attesi = list(attesi)
    for rx, liv in _SEGRETI:
        if rx.search(intorno) and liv < len(attesi) and attesi[liv][0] >= 0:
            attesi[liv] = (attesi[liv][0], attesi[liv][1] + 1)
    return attesi


def _sezione(righe: "list[str]", i: int) -> str:
    """Il testo fra il titolo sopra la riga i e il titolo successivo: la scheda di
    quella creatura, non quelle accanto nello stesso file."""
    su = next((j for j in range(i, -1, -1) if righe[j].lstrip().startswith("#")), 0)
    giu = next((j for j in range(i + 1, len(righe)) if righe[j].lstrip().startswith("#")), len(righe))
    return "\n".join(righe[su:giu])


def _testa_della_lista(righe: "list[str]", i: int) -> "int | None":
    """L'intestazione degli incantesimi sopra la riga i (come `_classe_che_lancia`)."""
    altro = 0
    for j in range(i, max(-1, i - 20), -1):
        r = righe[j]
        if j == i or RIGA_LIVELLO.match(r):
            continue                 # una riga della lista non è l'intestazione, anche se nomina «incantesimi»
        if TESTA_INCANTESIMI.search(r):
            return j
        if r.strip():
            altro += 1
            if altro > FRA_TESTA_E_LISTA or r.lstrip().startswith("#"):
                return None
    return None


def _livello_scritto(riga: str, classe: str) -> "int | None":
    """Il livello di `classe` scritto nella riga. «conosciuti e al giorno da
    stregone 9» vince su «Stregone 6»: è la scheda che dice con quale riga
    della tabella lancia (un mostro che somma i livelli innati)."""
    nomi = [k for k, v in CLASSI_INCANTATRICI.items() if v == classe]
    for k in nomi:
        m = re.search(r"(?:conosciuti|al giorno)[^;:)]*?\bda\s+" + k + r"[a-z]*\s*(\d{1,2})\b", riga, re.I)
        if m:
            return int(m.group(1))
    for k, v in CLASSI_INCANTATRICI.items():
        if v == classe:
            m = re.search(r"\b" + k + r"[a-z]*\s*(?:di\s*)?\**\s*(\d{1,2})\b", riga, re.I)
            if m:
                return int(m.group(1))
    return None


def _punteggio_che_lancia(righe: "list[str]", testa: int, car: str) -> "int | None":
    """Il punteggio della caratteristica: quello che l'intestazione dichiara
    («con Sag 24»), altrimenti la riga delle caratteristiche più vicina nella
    stessa sezione, sopra e poi sotto. Le righe «era:» sono numeri vecchi."""
    rx = re.compile(r"\b" + _CAR[car] + r"\b\s*\**:?\s*(\d{1,2})\b", re.I)
    pezzo = righe[testa][TESTA_INCANTESIMI.search(righe[testa]).start():]
    m = rx.search(pezzo)
    if m:
        return int(m.group(1))
    intera = re.compile(r"\b(?:For|Str)\b\s*\**:?\s*\d", re.I)
    for passo, limite in ((-1, 80), (1, 40)):
        j = testa
        for _ in range(limite):
            j += passo
            if not 0 <= j < len(righe) or righe[j].lstrip().startswith("#"):
                break
            m = rx.search(righe[j])
            if m and intera.search(righe[j]) and not re.search(r"\bera\b", righe[j][:m.start()]):
                return int(m.group(1))
    return None


def incantatori(p: Path) -> "tuple[list[dict], list[dict]]":
    """Incantesimi al giorno, conosciuti, livello massimo e CD (ADR-0126, lotto 3).

    Regole `numero.incantesimi.al_giorno`, `.conosciuti`, `.livello`, `.cd`. Una
    lista di cui non si legge la classe, il livello o la caratteristica torna fra
    i non verificabili, una volta per lista."""
    from dmcore import magia as M
    from dmcore import sistemi as S
    testo = _leggi(p)
    sis = VT.sistema_di(p, testo)
    try:
        M.tabelle(sis)
    except S.ErroreSistemi:
        return [], []
    righe = testo.splitlines()
    viol, nv = [], []
    liste: "dict[int, dict | None]" = {}
    fonte = "srd" if sis == "dnd35" else "prd"

    def nota(riga: int, perche: str) -> None:
        nv.append({"file": VT_rel(p), "riga": riga + 1, "verifica": "incantatori", "regola": "numero.incantesimi",
                   "fonte": fonte, "testo": perche})

    for i, riga in enumerate(righe):
        m = M.RIGA.match(riga)
        if not m or "*" not in m.group("resto") or re.match(r"\d", m.group("resto")):
            continue
        testa = _testa_della_lista(righe, i)
        if testa is None:
            continue
        if testa not in liste:
            liste[testa] = None
            classe = _classe_che_lancia(righe, i, sis)
            if classe is None:
                nota(testa, "non si legge quale classe lancia questa lista")
                continue
            if M.classe(classe, sis) is None:
                nota(testa, f"«{classe}» non ha una tabella degli incantesimi nel plugin {sis}")
                continue
            dati = M.classe(classe, sis)
            t = righe[testa]
            pezzo = t[TESTA_INCANTESIMI.search(t).start():]
            li = _LI.search(pezzo)
            # il LI del ranger e del paladino è metà del livello di classe (3.5) o il livello − 3
            # (PF1e): la tabella vuole il livello di classe, che si cerca sopra la lista
            livello = _livello_scritto(pezzo, classe) or (
                int(li.group(1)) if li and classe not in ("paladin", "ranger") else None)
            # una classe di prestigio alza il livello con cui la lista si lancia (ADR-0126, lotto 3-ter)
            pr = _prestigio_nel_tipo(righe, testa, classe, sis)
            if pr and not (livello and _livello_scritto(pezzo, classe) is None and classe in ("paladin", "ranger")):
                base, piu, parti, dubbio = pr
                come = f"{classe} {base} + " + " + ".join(parti) if parti else f"{classe} {base}, nessun livello in più"
                if dubbio:
                    if livello != base + piu:
                        nota(testa, f"livello d'incantatore non giudicabile ({come}): {dubbio}")
                elif livello is None:
                    livello = base + piu
                elif livello != base + piu:
                    viol.append({"file": VT_rel(p), "riga": testa + 1, "verifica": "incantatori", "fonte": fonte,
                                 "regola": "numero.incantesimi.livello_incantatore", "atteso": base + piu, "ha": livello,
                                 "testo": f"la lista si lancia da {classe} {livello}, le classi danno {base + piu} ({come})"})
            if livello is None:
                for j in range(testa - 1, max(-1, testa - 40), -1):
                    if righe[j].lstrip().startswith("#") or re.match(r"\s*(?:---+|\*\*\*+)\s*$", righe[j]):
                        break
                    livello = _livello_scritto(righe[j], classe)
                    if livello:
                        break
            if not livello:
                nota(testa, f"non si legge il livello di {classe}")
                continue
            punti = _punteggio_che_lancia(righe, testa, dati["caratteristica"])
            if punti is None:
                nota(testa, f"non si legge {dati['caratteristica']}, la caratteristica che lancia")
                continue
            intorno = "\n".join(righe[max(0, testa - 60):testa + 60])
            foc = (2 if re.search(r"Focalizzat[oi] Superior|Greater Spell Focus", intorno, re.I)
                   else 1 if re.search(r"Incantesimi Focalizzati|Spell Focus", intorno, re.I) else 0)
            spec = classe == "wizard" and bool(_SPECIALISTA.search(intorno))
            var = dati.get("variante_del_dm")
            liste[testa] = {"classe": classe, "livello": livello, "punti": punti, "foc": foc, "testa": testa,
                            "prove": [(_con_i_segreti(M.al_giorno(classe, livello, punti, x, spec),
                                                      _sezione(righe, testa)),
                                       M.conosciuti(classe, livello, x), [])
                                      for x in ([sis, var] if var else [sis])],
                            "variante": var, "car": dati["caratteristica"]}
            scritti = M.leggi_al_giorno(pezzo)
            if scritti:
                da_zero = dati["al_giorno"]["20"][0] >= 0
                for attesi, _, scarti in liste[testa]["prove"]:
                    scarti += [(testa, {"campo": "incantesimi.al_giorno", "scritto": x["scritto"], "atteso": x["atteso"],
                                        "nota": f"incantesimi al giorno di {x['livello']}°, tabella più incantesimi bonus"})
                               for x in M.giudica_dichiarati(scritti, attesi, da_zero)]
        lista = liste[testa]
        if lista is None:
            continue
        for attesi, noti, scarti in lista["prove"]:
            scarti += [(i, x) for x in M.giudica_riga(int(m.group("liv")), m.group("par") or "", m.group("resto"),
                                                      attesi, noti, lista["punti"], lista["foc"])]
    for lista in filter(None, liste.values()):
        scarti = lista["prove"][0][2]
        chi = f"{lista['classe']} {lista['livello']}, {lista['car']} {lista['punti']}"
        if lista["variante"] and scarti and not [x for _, x in lista["prove"][1][2] if x["campo"] != "incantesimi.cd"]:
            # la scheda segue la tabella che il DM ha scelto per questa classe: è una forma
            # ibrida dichiarata, va nel registro delle regole custom (D-B-ter, lotto 11)
            if any(x["campo"] != "incantesimi.cd" for _, x in scarti):
                nv.append({"file": VT_rel(p), "riga": lista["testa"] + 1, "verifica": "incantatori", "fonte": fonte,
                           "regola": "numero.incantesimi.variante",
                           "testo": f"{chi}: gli slot e i conosciuti seguono la tabella {lista['variante']} scelta dal DM "
                                    f"per questa classe, non quella del {sis}: forma ibrida da registrare"})
            scarti = [(r, x) for r, x in scarti if x["campo"] == "incantesimi.cd"]
        for r, x in scarti:
            viol.append({"file": VT_rel(p), "riga": r + 1, "verifica": "incantatori", "fonte": fonte,
                         "regola": f"numero.{x['campo']}", "atteso": x["atteso"], "ha": x["scritto"],
                         "testo": f"{x['campo']} {x['scritto']}, la regola dà {x['atteso']} ({x['nota']}; {chi})"})
    return viol, nv


def _prestigio_nel_tipo(righe: "list[str]", testa: int, classe: str,
                        sistema: str) -> "tuple[int, int, list[str], str | None] | None":
    """(livelli di `classe`, livelli in più, come, dubbio) dalla riga `tipo:` sopra
    la lista, se nomina `classe` e almeno una classe di prestigio. None altrimenti."""
    from dmcore import prestigio as PR
    tipo = next((righe[j] for j in range(testa, -1, -1) if righe[j].lstrip().lower().startswith("tipo:")), None)
    if tipo is None:
        return None
    base, prestigi, altre = 0, [], []
    for pezzo in re.split(r"[,/]", tipo.split(":", 1)[1]):
        m = re.match(r"\s*([A-Za-zÀ-ú' -]+?)\s+(\d{1,2})\b", pezzo)
        if not m:
            continue
        nome, n = m.group(1).strip(), int(m.group(2))
        en = _prestigio_en(nome, sistema)
        if en:
            prestigi.append((en, n))
            continue
        k = nome.lower()
        lancia = "wizard" if k in VT.SPECIALISTI else next(
            (v for rx, v in CLASSI_INCANTATRICI.items() if re.match(rx, k)), None)
        if lancia == classe:
            base += n
        elif lancia:
            altre.append(lancia)
    if not prestigi or not base:
        return None
    return (base, *PR.avanzamento(classe, prestigi, altre, sistema))


def _prestigio_en(nome: str, sistema: str) -> "str | None":
    """Il nome inglese della classe di prestigio, se il plugin ne ha i requisiti."""
    from dmcore import prestigio as PR
    k = nome.strip().lower()
    return next((c for c in (k, VT.T._ALIAS.get(k, k), _classi_it().get(k, k)) if PR.classe(c, sistema)), None)


def _gradi_che_il_bonus_regge(s: "L.Scheda", sistema: str) -> "tuple[dict[str, int], set[str]] | None":
    """{abilità: bonus scritto − modificatore di caratteristica} e le abilità di
    Forza e Destrezza, dove la penalità di armatura può nascondere dei gradi."""
    import lessico_regole as LR
    from dmcore import sistemi as S
    from dmcore.magia import mod as M_mod
    riga = next((m.group(1) for r in s.testo.splitlines()
                 if (m := RIGA_ABILITA.search(r)) and re.search(r"[+−-]\d", m.group(1))), None)
    if riga is None:
        return None
    regole_g = S.dati(sistema, "creature.gradi")
    chiave = regole_g["chiave"]
    car = {k: v for k, v in s.attributi.items() if isinstance(v, int)}
    # la penalità di armatura e scudo (la più bassa possibile, come nel lotto 6) abbassa il bonus scritto:
    # i gradi che il bonus regge sono quelli di prima della penalità
    pp = regole_g.get("penalita_di_prova") or {}
    penalita, _ = _penalita_di_prova(s.testo, regole_g, sistema)

    def pen_di(en: str) -> int:
        return penalita * (2 if en in pp.get("doppia", ()) else 1) if en in pp.get("abilita", ()) else 0
    regge: dict[str, int] = {}
    for nome, _, bonus in VOCE_ABILITA.findall(re.sub(r"[*_`]", "", riga)):
        en = _abilita_it().get(LR.norma(nome.strip()), nome.strip().lower())
        en = next((k for k in chiave if en == k or en.startswith(k + " ")), None)
        if en is None:
            continue
        mod = M_mod(car.get(chiave[en], 10)) if chiave[en] else 0
        regge[en] = max(regge.get(en, -99), int(bonus.replace("−", "-")) - mod + pen_di(en))
    return regge, {k for k, c in chiave.items() if c in ("For", "Des")}


#: «Requisito speciale (Assassino): ha ucciso …; …» — come la scheda ha soddisfatto i requisiti non numerici
_REQUISITO_SPECIALE = re.compile(r"^[>*\s-]*\**Requisit[oi] special[ei]\**\s*\(([^)]+)\)\s*:\**\s*(.+)$", re.I | re.M)


def _speciali_dichiarati(testo: str, nomi: "set[str]") -> int:
    """Quante voci dichiara la scheda per la classe di prestigio (una per «;»); 0 se non c'è la riga."""
    for m in _REQUISITO_SPECIALE.finditer(testo):
        if m.group(1).strip().lower() in nomi:
            return len([v for v in m.group(2).split(";") if len(v.strip()) >= 8])
    return 0


#: «Divinità: Moradin», «Regione: Shaar»: etichetta a inizio riga o dopo «·», «|», «.», e un nome maiuscolo
_NOME_DICHIARATO = {campo: re.compile(
    rf"(?:^[>\s*|-]*|[.·|]\s*)\**(?i:{etichette})\**\s*:\**\s*\**"
    r"([A-ZÀ-Ý][\w'’-]*(?: (?:of |the )*[\w'’-]+){0,3}?)\**\s*(?=$|[,;.(·|\[—])")
    for campo, etichette in (("divinita", "divinit[aà]|deity|patrono|patron"), ("regione", "regione|region"))}


def _nomi_dichiarati(testo: str) -> dict:
    """Divinità, regione e riga dei linguaggi che la scheda dichiara; None se mancano o sono più d'una."""
    righe = [r for r in testo.splitlines() if not _RIGA_DI_STORIA.match(r)]

    def uno(regex) -> "str | None":
        trovati = [m.group(1) for r in righe for m in regex.finditer(r)]
        return trovati[0] if len(trovati) == 1 else None
    return {**{campo: uno(regex) for campo, regex in _NOME_DICHIARATO.items()}, "linguaggi": uno(_RIGA_LINGUAGGI)}


def prestigio(p: Path) -> "tuple[list[dict], list[dict]]":
    """(violazioni, non verificabili) dei requisiti delle classi di prestigio
    (ADR-0126, lotto 3-bis). Regole `prestigio.bab`, `.gradi.massimo`, `.gradi`,
    `.talenti`, `.razza`, `.allineamento`, `.incantesimi`, `.divinita`,
    `.lingue`, `.regione`; i requisiti che non si riducono a un numero o a un
    nome vanno fra i non verificabili (`prestigio.speciali`)."""
    import lessico_regole as LR
    from dmcore import prestigio as PR
    from dmcore import sistemi as S
    s = L.leggi(p)
    if s is None:
        return [], []
    f = VT.leggi(p) or {}
    sistema = VT.sistema_di(p, s.testo)
    livelli = dict(f.get("livelli") or L.livelli_di_classe(s))
    ignote = []
    for voce in f.get("classi_ignote") or []:
        nome, _, n = voce.rpartition(" ")
        livelli[nome.lower()] = livelli.get(nome.lower(), 0) + int(n)
        ignote.append(nome.lower())
    righe = s.testo.splitlines()
    n_riga = next((i + 1 for i, r in enumerate(righe) if r.lower().startswith("tipo:")), 1)
    base = {"file": VT_rel(p), "riga": n_riga, "verifica": "prestigio"}
    try:
        dati = PR.requisiti(sistema)
    except S.ErroreSistemi:
        dati = None
    costruzione = S.dati(sistema, "creature.costruzione")
    di_prestigio = {**costruzione.get("prestigio", {}),
                    **{k: v for k, v in classi_fuori_srd(costruzione).items() if v.get("prestigio")}}
    viol, nv = [], []
    dichiarati = _nomi_dichiarati(s.testo)
    linguaggi_it = {k.lower(): v for k, v in (costruzione.get("linguaggi") or {}).get("nomi", {}).items()}
    for nome, n in livelli.items():
        k = nome.lower()
        en = _prestigio_en(nome, sistema) if dati else None
        if en is None:
            if any(c in di_prestigio for c in (k, VT.T._ALIAS.get(k, k), _classi_it().get(k, k))):
                nv.append({**base, "regola": "prestigio", "fonte": sistema,
                           "testo": f"{nome} {n}: classe di prestigio senza requisiti nel plugin {sistema}"})
            continue
        req = PR.classe(en, sistema)
        tot = max(sum(g.n for g in s.gruppi), sum(livelli.values()))
        altri = [g for g in s.gruppi if g.nome.lower() != k]
        bab_prima = None
        if s.composizione_nota and len(altri) == len(s.gruppi) - 1 and sum(g.n for g in s.gruppi) == tot <= 20:
            bab_prima = PR.bab_di(altri)
        gradi = _gradi_che_il_bonus_regge(s, sistema)
        scritti = (f.get("talenti") or []) + (f.get("senza_regole") or [])
        fatti = {
            "bab_prima": bab_prima,
            "gradi_massimi": tot - n + S.dati(sistema, "creature.gradi")["regole"]["massimo_piu"],
            "abilita": gradi[0] if gradi else None, "incerte": gradi[1] if gradi else (),
            "talenti": {PR.senza_parentesi(x["en"]) for x in scritti}
                       | {PR.senza_parentesi(x) for x in VT.talenti_concessi({c: v for c, v in livelli.items() if c != nome})},
            "talenti_ignoti": bool(f.get("ignoti")) or not f,
            "razza": s.tipo or "",
            "razze_it": {v["srd35"].lower(): (v["it"].lower(),) for v in LR.tabella_35() if v["tipo"] == "razza"},
            "allineamento": (f.get("fisici") or VT.fatti_fisici(s))["allineamento"],
            "classi": {x: v for c, v in livelli.items() if c != nome for x in (c, VT.T._ALIAS.get(c, c))},
            "car": {k: v for k, v in s.attributi.items() if isinstance(v, int)},
            "classi_ignote": any(c in ignote or c in di_prestigio or _classi_it().get(c, c) in di_prestigio
                                 for c in livelli if c != nome),
            "speciali_dichiarati": _speciali_dichiarati(s.testo, {k, en.lower(), PR.senza_parentesi(nome)}),
            "linguaggi_it": linguaggi_it, **dichiarati,
        }
        scarti, incerti = PR.giudica(req, fatti, sistema)
        chi = f"{nome} {n}"
        if req.get("diverge"):      # più libri danno requisiti diversi: lo scarto è un dubbio
            incerti = [{**x, "nota": x["nota"] + " (la classe ha requisiti diversi in più manuali)"}
                       for x in scarti] + incerti
            scarti = []
        for x in scarti:
            viol.append({**base, "fonte": req["fonte"], "regola": f"prestigio.{x['campo']}",
                         "atteso": x["atteso"], "ha": x["scritto"], "testo": f"{chi}: {x['nota']}"})
        for x in incerti:
            nv.append({**base, "fonte": req["fonte"], "regola": f"prestigio.{x['campo']}",
                       "testo": f"{chi}: {x['nota']}"})
    return viol, nv


#: un talento che la scheda dichiara fuori dal conto per livello: «(B)» del mostro,
#: «(razziale)», «[dominio]», «(difetto)», «(tratto)»
_FUORI_CONTO = re.compile(r"\(B\)|razzial|racial|domini|domain|difett|flaw|tratt[oi]\b|\btrait", re.I)


def numero_talenti(p: Path) -> "tuple[list[dict], list[dict]]":
    """(violazioni, non verificabili) del numero dei talenti (ADR-0126, lotto 4).

    I talenti scritti, tolti quelli che la classe concede per nome e quelli che
    la scheda dichiara fuori dal conto, devono essere quanti ne danno i dadi
    vita e i talenti bonus delle classi (`dmcore.talenti`), più quello
    dell'umano. Regola `numero.talenti`: di più è una violazione, di meno pure
    (uno slot non speso). Con una classe di cui il plugin non conosce i talenti
    bonus il conto resta un dubbio."""
    from dmcore import sistemi as S
    f = VT.leggi(p)
    s = L.leggi(p)
    if f is None or s is None:
        return [], []
    sistema, T = f["sistema"], VT.T
    costruzione = S.dati(sistema, "creature.costruzione")
    in_piu = costruzione.get("talenti_in_piu", {})
    bonus = T.dati(sistema)["bonus"]
    livelli: dict[str, int] = {}
    for k, v in f["livelli"].items():
        k = k if k in bonus else T._ALIAS.get(k, k) if T._ALIAS.get(k, k) in bonus else k
        livelli[k] = livelli.get(k, 0) + v
    note = set(costruzione.get("classi", {})) | set(bonus)
    ignote = list(f["classi_ignote"]) + [k for k in livelli if k not in note and T._ALIAS.get(k, k) not in note]
    tot = max(f["dv"], L.dv_totali(s.testo) or 0, sum(livelli.values()))
    # la composizione dei dadi vita non letta, o un umanoide con più di tre dadi «razziali» e
    # nessuna classe: sono livelli di una classe che la lettura non ha visto
    if not s.composizione_nota or any(g.nome == "classe non dichiarata" for g in s.gruppi) or (
            not livelli and any(g.nome == "humanoid" and g.n > 3 for g in s.gruppi)):
        ignote.append("una classe non letta")
    en_di = {c: (c if c in T.CLASSI_EN_IT else T._ALIAS.get(c, c)) for c in livelli}
    concessi = {PR_senza(t) for _, t in T.concessi(sistema, livelli)} | {PR_senza(t) for t in VT.talenti_concessi(livelli)}
    for d in in_piu.get("domini", {}).values():
        if any(livelli.get(c) or livelli.get(T._ALIAS.get(c, c)) for c in d["classi"]) and re.search(
                rf"(?:domin\w+|domains?)\b[^\n]*\b(?:{'|'.join(d['nomi'])})\b", s.testo, re.I):
            concessi |= {PR_senza(t) for t in d["talenti"]}
    contati, fuori, ignoti = 0, 0, 0
    for nome in f["nomi"]:
        r = VT.risolvi(sistema, nome)
        if _FUORI_CONTO.search(nome):
            fuori += 1
        elif r and PR_senza(r["en"]) in concessi:
            fuori += 1
        elif r is None and (len(nome.split()) > 6 or re.search(r"[.:;«»]|\b(?:era|sono|non|che)\b", nome)):
            ignoti += 1          # prosa finita nella riga, non un nome: il conto resta un dubbio
        else:
            contati += 1         # anche un nome che la lettura non conosce è un talento scritto
    minimo = T.generali(sistema, tot) + len(T.bonus_di_classe(sistema, livelli))
    umano = _e_umano(s.tipo or "", in_piu.get("razza_umana", ["human"]))
    minimo += in_piu.get("umano", 0) if umano else 0
    massimo = minimo + sum(1 for c, n in livelli.items()
                           for lv in in_piu.get("capacita_o_talento", {}).get(en_di[c], ()) if lv <= n)
    base = {"file": f["file"], "riga": f["riga"], "verifica": "numero_talenti", "regola": "numero.talenti",
            "fonte": "srd" if sistema == "dnd35" else f"{sistema} prd"}
    atteso = str(minimo) if minimo == massimo else f"{minimo}-{massimo}"
    come = (f"{T.generali(sistema, tot)} per {tot} dadi vita, {len(T.bonus_di_classe(sistema, livelli))} bonus di classe"
            + (", 1 da umano" if umano and in_piu.get("umano") else "")
            + (f"; {fuori} fuori dal conto (concessi dalla classe o dichiarati)" if fuori else ""))
    if minimo <= contati <= massimo:
        return [], []
    testo = (f"la scheda conta {contati} talenti, la regola ne dà {atteso} ({come})")
    if ignote:
        return [], [{**base, "testo": testo + f"; i talenti bonus di {', '.join(ignote)} non sono nel plugin"}]
    if ignoti:
        return [], [{**base, "testo": testo + f"; la riga ha {ignoti} voci di prosa che non si contano"}]
    if contati > massimo:
        testo += "; un talento fuori dal conto va dichiarato accanto al nome: (B), (razziale), (dominio), (difetto)"
    return [{**base, "atteso": atteso, "ha": contati, "testo": testo}], []


def PR_senza(nome: str) -> str:
    return re.sub(r"\s*\(.*$", "", nome).strip().lower()


def classe_armatura(p: Path) -> "tuple[list[dict], list[dict]]":
    """La CA dei recinti della scheda, ricostruita dalle sue voci (ADR-0126, lotto 1-bis)."""
    import conformita_statblocchi as C
    from dmcore import classe_armatura as CA
    testo = _leggi(p)
    sis = VT.sistema_di(p, testo)
    if sis != "dnd35":
        return [], []          # il PF1e ha già contatto, sprovvista e DMC nel cancello dei moduli
    viol, nv = [], []
    with contextlib.redirect_stderr(io.StringIO()):
        blocchi = list(C._recinti_del_master(testo))
    righe = testo.split("\n")
    for b in blocchi:
        sb = b["sb"]
        riga = next((i + 1 for i in range(b["riga"] - 1, min(len(righe), b["riga"] + 40))
                     if righe[i].startswith("ca:")), b["riga"])
        scarti, non = CA.giudica(C._int(sb.ca), sb.ca_dettaglio or "",
                                 C._mod_caratteristica(sb.attributi or "", "Des"), testo, sis)
        base = {"file": VT_rel(p), "riga": riga, "verifica": "numeri", "fonte": "srd"}
        for x in scarti:
            viol.append(dict(base, regola=f"numero.{x['campo']}", atteso=x["atteso"], ha=x["scritto"],
                             testo=f"{x['campo']} {x['scritto']}, la regola dà {x['atteso']} ({x['nota']})"))
        for x in non:
            nv.append(dict(base, regola="numero.CA", testo=x["nota"]))
        # sensi e CD: gli stessi conti che il cancello dei moduli fa sui recinti dei master
        for x in C.conti_del_recinto(b, {}, sis):
            if x["campo"] == "sensi" or x["campo"].startswith("CD"):
                campo = x["campo"].replace(" ", "_")
                viol.append(dict(base, riga=b["riga"], regola=f"numero.{campo}", atteso=x["atteso"],
                                 ha=x["scritto"],
                                 testo=f"{x['campo']} {x['scritto']}, la regola dà {x['atteso']} ({x['nota']})"))
    return viol, nv


#: l'avanzamento per dadi vita che la fonte dichiara: «avanzamento a 8 DV», «advanced to 8 HD»
_AVANZAMENTO_DICHIARATO = re.compile(r"(?:avanzament\w+|advance[d]?)\s+(?:a|to)\s+(\d+)\s*(?:DV|HD|dadi vita)\b", re.I)
_FONTE_SCHEDA = re.compile(r"\*\*(?:Source|Fonte)\*\*\s*:?\s*([^|\n]*)", re.I)
_TAGLIE_IT = {"minuscola": "Fine", "minuta": "Diminutive", "piccolissima": "Tiny", "piccola": "Small",
              "media": "Medium", "grande": "Large", "enorme": "Huge", "mastodontica": "Gargantuan",
              "colossale": "Colossal"}
_TIPI_IT = {"gigante": "giant", "umanoide mostruoso": "monstrous humanoid", "umanoide": "humanoid",
            "bestia magica": "magical beast", "animale": "animal", "aberrazione": "aberration",
            "esterno": "outsider", "non morto": "undead", "costrutto": "construct", "drago": "dragon",
            "elementale": "elemental", "folletto": "fey", "melma": "ooze", "vegetale": "plant",
            "parassita": "vermin"}


def _nome_del_titolo(testo: str) -> str:
    """Il nome della creatura nel titolo della scheda: quello che sta prima di «(», «[» o «—»."""
    primo = testo.split("\n", 1)[0].lstrip("# ").strip()
    return re.split(r"\s*(?:[(\[]|\s[—–-]\s)", primo, maxsplit=1)[0].strip().lower()


def _base_dal_titolo_esatto(testo: str, sistema: str) -> "tuple[str, dict] | None":
    """La base che il titolo dichiara: solo se il titolo è il suo nome esatto (R-322, lotto B3).

    «Myconid Sovereign (sovrano miconide)» dichiara «myconid sovereign». Non la dichiara un titolo che
    contiene la base con un nome proprio o un archetipo («Ogre Skullcrusher», «Flind (Gnoll Elite)»),
    né un titolo il cui nome la riga Source fa dire a un'altra base. I livelli di classe nel titolo
    («Loxo Warrior 4») non sono il nome: si tolgono prima del confronto."""
    from dmcore import creature_base as CB
    if CB._ARCHETIPO.search(testo.split("\n", 1)[0]):
        return None
    nome = re.sub(r"\s+[a-zà-ú]+\s+\d+$", "", _nome_del_titolo(testo))
    chiave = next((k for c, k in CB._nomi(sistema) if nome in (c, c + "s")), None)
    if chiave is None:
        return None
    m = _FONTE_SCHEDA.search(testo)
    altra = CB.dichiarata(m.group(1), sistema) if m and m.group(1).strip() else None
    if altra is not None and altra[0] != chiave:
        return None
    return chiave, CB.tabella(sistema)[chiave]


#: «Large animal (forma selvatica: orso bruno), Druido 10»: la scheda è la forma dell'animale
_FORMA_SELVATICA = re.compile(r"forma selvatica\s*:\s*([^),;]+)", re.I)


#: SRD 3.5, «Druid», Wild Shape: livello da druido minimo per la taglia dell'animale
_LIVELLO_FORMA = {"Small": 5, "Medium": 5, "Large": 8, "Tiny": 11, "Huge": 15}


def _forma_selvatica(sb, sistema: str) -> "tuple[str, dict, bool] | None":
    """La creatura che il `tipo` dichiara come forma selvatica del druido, o None.

    SRD 3.5, «Druid», Wild Shape: chi la assume prende gli attacchi naturali della forma, e il dado è
    quello dell'animale. La forma deve essere un nome che la tabella conosce per intero, mai una parte."""
    from dmcore import creature_base as CB
    m = _FORMA_SELVATICA.search(sb.tipo or "")
    if not m:
        return None
    nome = m.group(1).strip().lower()
    chiave = next((k for c, k in CB._nomi(sistema) if nome in (c, c + "s")), None)
    voce = CB.tabella(sistema).get(chiave) if chiave else None
    if not voce or voce.get("tipo") != "animal":
        return None
    # SRD 3.5, «Druid», Wild Shape: la taglia della forma dipende dal livello da druido; sotto la soglia
    # (o per una taglia che la tabella qui sotto non ha) la forma non è legale o non si sa: non verificabile
    liv = re.search(r"\b(?:druido|druid)\s+(\d+)\b", sb.tipo or "", re.I)
    minimo = _LIVELLO_FORMA.get(voce.get("taglia", ""))
    if not liv or minimo is None or int(liv.group(1)) < minimo:
        return None
    # e i dadi vita dell'animale non superano il livello da druido (SRD 3.5, Wild Shape)
    if not isinstance(voce.get("dv"), int) or voce["dv"] > int(liv.group(1)):
        return None
    dove = ((sb.taglia or "") + " " + (sb.tipo or "")).lower()
    taglia = next((en for it, en in _TAGLIE_IT.items() if re.search(rf"\b{it}\b", dove)), None) or next(
        (en for en in _TAGLIE_IT.values() if re.search(rf"\b{en.lower()}\b", dove)), None)
    return chiave, voce, taglia == voce["taglia"]


def _base_del_blocco(testo: str, sb, un_blocco: bool, sistema: str,
                     dal_titolo: bool = False, col_modello: bool = False) -> "tuple[str, dict, bool] | None":
    """(nome, voce, stessa taglia) della creatura base che la scheda dichiara, o None.

    La dichiara la riga della fonte («SRD *Ogre* + …», solo se il file ha un
    blocco solo). Il sottotipo non basta: un flind è «umanoide (gnoll)» e non è
    uno gnoll. Un drago vero (col colore scritto) ha per base la sua taglia.
    Vale solo se il tipo della base è quello del blocco: «MM Rakshasa + Rogue 3»
    su un umanoide è il cultista di un rakshasa, non un rakshasa."""
    from dmcore import creature_base as CB
    tipo_ = (sb.tipo or "").lower()
    for it, en in _TIPI_IT.items():
        tipo_ = tipo_.replace(it, en)
    dove = (sb.taglia or "").lower() + " " + tipo_
    taglia = next((en for it, en in _TAGLIE_IT.items() if re.search(rf"\b{it}\b", dove)), None) or next(
        (t for t in _TAGLIE_IT.values() if re.search(rf"\b{t.lower()}\b", dove)), None)
    trovata = None
    if un_blocco:
        m = _FONTE_SCHEDA.search(testo)
        trovata = CB.dichiarata(m.group(1), sistema, col_modello=col_modello) if m else None
    if trovata is None and un_blocco and dal_titolo:
        # il titolo è il nome della creatura e basta («Bebilith (guardiano) [SRD]»): vale solo se
        # è proprio il nome di una creatura base, mai se la contiene («Ogre Skullcrusher»)
        trovata = _base_dal_titolo_esatto(testo, sistema)
    if trovata is None and ("dragon" in tipo_ or (not tipo_ and un_blocco)):
        # un drago vero: il colore sta nel tipo o, con un blocco solo, nel titolo della scheda
        trovata = CB.drago((sb.tipo or "") + (" " + testo.split("\n", 1)[0] if un_blocco else ""), taglia, sistema)
        if trovata:
            return trovata[0], trovata[1], True
    if trovata is None:
        return None
    # un modello che cambia il tipo (il fantasma fa morto vivente un animale): il tipo del blocco non è quello della base
    if trovata[1]["tipo"] not in tipo_ and not (col_modello and "undead" in tipo_):
        return None
    return trovata[0], trovata[1], taglia == trovata[1]["taglia"]


#: Le righe con cui il DM dichiara una variante sua (campaign/REGOLE-CUSTOM.md): la riga deve
#: portare il numero che la scheda scrive, e chi l'ha deciso (DM, una voce RC o un ADR)
_VARIANTE_NATURALE = re.compile(r"^>?\s*armatura naturale (?:diversa|sopra|oltre|sotto)[^\n]*", re.I | re.M)
_VARIANTE_GS = re.compile(r"^>?\s*grado di sfida (?:diverso|sopra|oltre|sotto)[^\n]*", re.I | re.M)


def _variante_del_dm(schema: "re.Pattern", testo: str, numero: str) -> bool:
    """Vero se una riga di `schema` dichiara proprio quel `numero` come scelta del DM."""
    for m in schema.finditer(testo):
        riga = m.group(0).replace("−", "-")
        primo = re.search(r":\s*([+-]?\d+(?:/\d+)?)", riga)      # il numero dichiarato è il primo dopo i due punti
        if re.search(r"\b(?:DM|RC-\d+|ADR-\d+)\b", riga) and primo and primo.group(1) == numero:
            return True
    return False


_NATURALE_SCRITTA = re.compile(r"([+-]?\d+)\s*(?:naturale|natural|nat\b)", re.I)


def _passo_dalla_base(trovata, sb, sistema: str) -> "dict | None":
    """Il passo di taglia (SRD, *Improving Monsters*) fra la creatura base e la scheda, se la tabella lo dà."""
    from dmcore import creature_base as CB
    if not trovata or trovata[2] or "taglia" not in trovata[1]:
        return None
    return CB.passo_di_taglia(trovata[1]["taglia"], _taglia_del_blocco(sb) or "", sistema)


def _taglia_del_blocco(sb) -> "str | None":
    """La taglia del blocco col nome dell'SRD («Large»), dalla riga della taglia o dal tipo."""
    dove = (sb.taglia or "").lower() + " " + (sb.tipo or "").lower()
    return next((en for it, en in _TAGLIE_IT.items() if re.search(rf"\b{it}\b", dove)), None) or next(
        (t for t in _TAGLIE_IT.values() if re.search(rf"\b{t.lower()}\b", dove)), None)


def _naturale_col_modello(p: Path, testo: str, sis: str, blocchi: list) -> "tuple[list[dict], list[dict], bool]":
    """L'armatura naturale di chi porta un modello dell'SRD (ADR-0126, lotto 5, nona parte).

    Vale per le schede con un blocco solo e un solo modello riconosciuto nel tipo, nel titolo o nel
    nome del file. Lo scheletro ha il numero della sua taglia. Gli altri stanno sopra la base: la base
    si conosce solo per chi è fatto di livelli di classe e ha nel tipo una razza della fonte (0, il
    coboldo +1); altrimenti si giudica il minimo che il modello dà da solo. Il terzo valore dice se
    il modello ha preso in carico l'armatura naturale del blocco."""
    from dmcore import gs as GS
    from dmcore import sistemi as S
    if len(blocchi) != 1:
        return [], [], False
    sb = blocchi[0]["sb"]
    tabella = S.dati(sis, "creature.costruzione").get("gs") or {}
    dove = " ".join((sb.tipo or "", testo.split("\n", 1)[0], p.stem.replace("-", " ")))
    noto = GS.modello_noto(dove, tabella)
    if not noto or "naturale" not in noto[1]:
        return [], [], False
    nome, regola = noto[0], noto[1]["naturale"]
    base = {"file": VT_rel(p), "riga": blocchi[0]["riga"], "verifica": "creatura_base", "fonte": "srd",
            "regola": "numero.CA.naturale"}
    nat = _NATURALE_SCRITTA.search((sb.ca_dettaglio or "").replace("−", "-"))
    tipo = sb.tipo or ""
    della_razza = None
    if any(re.search(rf"\b(?:{e})\b", tipo, re.I) for e in tabella.get("razze_fonte", [])):
        della_razza = next((n for e, n in (tabella.get("modelli_gs") or {}).get("naturale_razze", []) if re.search(rf"\b(?:{e})\b", tipo, re.I)), 0)
    if della_razza is None:
        # la base che la fonte dichiara («SRD Hell Hound + Half-Fiend»), se ha la stessa taglia:
        # l'armatura naturale cambia con la taglia, non coi dadi vita né coi livelli di classe
        from dmcore import creature_base as CB
        fonte = _FONTE_SCHEDA.search(testo)
        trovata = CB.dichiarata(fonte.group(1), sis, col_modello=True) if fonte else None
        if trovata and "naturale" in trovata[1] and trovata[1].get("taglia") == _taglia_del_blocco(sb):
            della_razza = trovata[1]["naturale"]
    atteso = GS.naturale_col_modello(regola, _taglia_del_blocco(sb), della_razza)
    if atteso is None:
        return [], [dict(base, testo=f"«{nome}»: la scheda non scrive la taglia, l'armatura naturale del modello non si riscontra")], True
    if not nat:
        quanto = f"{atteso['esatto']:+d}" if "esatto" in atteso else f"almeno {atteso['minimo']:+d}"
        # «contatto 11, alla sprovvista 16» non è un conto: serve almeno un addendo col segno
        if re.search(r"[+-]\d+\s+[A-Za-zÀ-ú]", (sb.ca_dettaglio or "").replace("−", "-")) \
                and atteso.get("esatto", atteso.get("minimo", 0)) > 0:
            return [dict(base, atteso=quanto, ha="nessuna",
                         testo=f"«{nome}»: il modello dà armatura naturale {quanto} e la scheda non la scrive nella CA")], [], True
        return [], [dict(base, testo=f"«{nome}»: la scheda non scrive gli addendi della CA, l'armatura naturale del modello ({quanto}) non si riscontra")], True
    ha = int(nat.group(1))
    if _variante_del_dm(_VARIANTE_NATURALE, testo, f"{ha:+d}"):
        return [], [], True
    if "esatto" in atteso:
        if ha != atteso["esatto"]:
            return [dict(base, atteso=atteso["esatto"], ha=ha,
                         testo=f"armatura naturale {ha:+d}: col modello «{nome}» la regola dà {atteso['esatto']:+d} "
                               f"(un bonus in più va dichiarato con la sua sorgente)")], [], True
        return [], [], True
    if ha < atteso["minimo"]:
        return [dict(base, atteso=f"almeno {atteso['minimo']:+d}", ha=ha,
                     testo=f"armatura naturale {ha:+d}: il modello «{nome}» da solo dà {atteso['minimo']:+d}")], [], True
    return [], [dict(base, testo=f"«{nome}»: armatura naturale {ha:+d}, il modello dà {atteso['minimo']:+d} sopra la base "
                                 f"e la base non è nei dati: il di più non si riscontra")], True


_CARATTERISTICA_SCRITTA = re.compile(r"\b(For|Des|Cos|Int|Sag|Car)\s*[:=]?\s*(\d+|[—–-])(?![\w+])")
_VARIANTE_CARATTERISTICHE = re.compile(r"^>?\s*caratteristiche diverse dal modello[^\n]*", re.I | re.M)


def _caratteristiche_col_modello(p: Path, testo: str, sis: str, blocchi: list) -> "tuple[list[dict], list[dict]]":
    """Le caratteristiche di chi porta un modello dell'SRD (ADR-0126, lotto 5, decima parte).

    Vale per le schede con un blocco solo e un solo modello riconosciuto. I punteggi che il modello
    toglie o fissa si giudicano sempre. Gli aumenti si giudicano sopra la creatura base che la fonte
    dichiara («MM Dire Lion + Skeleton template»), se la taglia è la stessa e non ci sono livelli di
    classe: il punteggio scritto non può stare sotto base più aumento. Sopra può starci (un punto ogni
    quattro dadi vita, gli oggetti). Una violazione sola per scheda, con tutti i punteggi."""
    from dmcore import creature_base as CB
    from dmcore import gs as GS
    from dmcore import sistemi as S
    if len(blocchi) != 1:
        return [], []
    sb = blocchi[0]["sb"]
    tabella = S.dati(sis, "creature.costruzione").get("gs") or {}
    dove = " ".join((sb.tipo or "", testo.split("\n", 1)[0], p.stem.replace("-", " ")))
    noto = GS.modello_noto(dove, tabella)
    if not noto or "caratteristiche" not in noto[1]:
        return [], []
    nome, regola = noto[0], noto[1]["caratteristiche"]
    voce = {"file": VT_rel(p), "riga": blocchi[0]["riga"], "verifica": "creatura_base", "fonte": "srd",
            "regola": "numero.caratteristiche.modello"}
    scritte = {c.lower(): (None if not v.isdigit() else int(v))
               for c, v in _CARATTERISTICA_SCRITTA.findall((sb.attributi or "").replace("−", "-"))}
    if not scritte:
        return [], [dict(voce, testo=f"«{nome}»: la scheda non scrive le caratteristiche, quelle del modello non si riscontrano")]
    if _VARIANTE_CARATTERISTICHE.search(testo) and re.search(r"\b(?:DM|RC-\d+|ADR-\d+)\b", _VARIANTE_CARATTERISTICHE.search(testo).group(0)):
        return [], []
    # la base: quella che la fonte dichiara, anche se accanto nomina il modello
    fonte = _FONTE_SCHEDA.search(testo)
    trovata = CB.dichiarata(fonte.group(1), sis, col_modello=True) if fonte else None
    base, perche = None, "la fonte non dichiara una creatura base dell'SRD"
    if trovata and trovata[1].get("car"):
        tipo = sb.tipo or ""
        nomi = sorted(set(_classi_it()) | set(_classi_it().values()), key=len, reverse=True)
        classi = re.search(rf"\b(?:{'|'.join(map(re.escape, nomi))})\s+\d+\b", tipo, re.I)
        if classi:
            perche = f"{trovata[0]} con livelli di classe: i punteggi di partenza non sono quelli dell'SRD"
        elif _taglia_del_blocco(sb) != trovata[1]["taglia"]:
            perche = f"taglia diversa da quella di {trovata[0]} ({trovata[1]['taglia']})"
        else:
            base = trovata[1]["car"]
    attese = GS.caratteristiche_col_modello(regola, base)
    scarti = []
    for car in ("for", "des", "cos", "int", "sag", "car"):
        a = attese.get(car)
        if a is None or car not in scritte:
            continue
        ha, sigla = scritte[car], car.capitalize()
        if "senza" in a and ha is not None:
            scarti.append((sigla, str(ha), "—"))
        elif "esatto" in a and ha != a["esatto"]:
            scarti.append((sigla, "—" if ha is None else str(ha), str(a["esatto"])))
        elif "minimo" in a and (ha is None or ha < a["minimo"]):
            scarti.append((sigla, "—" if ha is None else str(ha), f"almeno {a['minimo']}"))
    viol, nv = [], []
    if scarti:
        su = f" sopra {trovata[0]}" if base else ""
        viol.append(dict(voce, atteso=", ".join(f"{c} {a}" for c, _, a in scarti),
                         ha=", ".join(f"{c} {h}" for c, h, _ in scarti),
                         testo=f"caratteristiche {', '.join(f'{c} {h}' for c, h, _ in scarti)}: il modello «{nome}»{su} dà "
                               f"{', '.join(f'{c} {a}' for c, _, a in scarti)} (una scelta diversa va dichiarata)"))
    if base is None and regola.get("piu"):
        nv.append(dict(voce, testo=f"«{nome}»: {perche}, gli aumenti del modello "
                                   f"({', '.join(f'{c.capitalize()} {n:+d}' for c, n in regola['piu'].items())}) non si riscontrano"))
    return viol, nv


def creatura_base(p: Path) -> "tuple[list[dict], list[dict]]":
    """Dadi vita razziali e armatura naturale della creatura base dichiarata (ADR-0126, lotto 5)."""
    import conformita_statblocchi as C
    testo = _leggi(p)
    sis = VT.sistema_di(p, testo)
    viol, nv = [], []
    with contextlib.redirect_stderr(io.StringIO()):
        blocchi = list(C._recinti_del_master(testo))
    mv, mn, col_modello = _naturale_col_modello(p, testo, sis, blocchi)
    viol += mv
    nv += mn
    cv, cn = _caratteristiche_col_modello(p, testo, sis, blocchi)
    viol += cv
    nv += cn
    for b in blocchi:
        sb = b["sb"]
        trovata = _base_del_blocco(testo, sb, len(blocchi) == 1, sis)
        solo_ca = False
        if trovata is None and len(blocchi) == 1:
            # una scheda avanzata («avanzato a 8 DV e taglia Grande») non dichiara la base nella fonte, ma
            # la nomina il titolo: vale solo per il passo di taglia, dove i dadi vita non sono quelli della base
            dal_titolo = _base_del_blocco(testo, sb, True, sis, dal_titolo=True)
            if dal_titolo and not dal_titolo[2] and _passo_dalla_base(dal_titolo, sb, sis):
                trovata, solo_ca = dal_titolo, True
        if trovata is None:
            continue
        nome, voce, stessa = trovata
        if "dv" not in voce:
            continue               # un drago vero: dalla taglia vengono solo gli attacchi
        base = {"file": VT_rel(p), "riga": b["riga"], "verifica": "creatura_base", "fonte": "srd"}
        if not solo_ca:
            # dadi vita razziali: «4d8» dell'ogre deve stare nei dadi scritti
            dadi = " ".join(x for x in (sb.pf_dado or "", sb.tipo or "") if x)
            scritti = re.findall(r"(\d+)d(\d+)", dadi)
            if scritti and voce.get("drago") and not any(n == str(voce["dv"]) for n, _ in scritti):
                # un drago vero cresce di dadi vita dentro la sua età (riga «Advancement»): non è un errore
                nv.append(dict(base, regola="numero.dv.razziali",
                               testo=f"dadi vita {'+'.join(f'{n}d{f}' for n, f in scritti)} contro i {voce['dv']}d12 di "
                                     f"{nome}: avanzato per dadi vita o di un'altra categoria d'età"))
            elif scritti and isinstance(voce["dv"], int):
                fonte = _FONTE_SCHEDA.search(testo) if len(blocchi) == 1 else None
                av = _AVANZAMENTO_DICHIARATO.search(fonte.group(1)) if fonte else None
                if av and int(av.group(1)) > voce["dv"] and (av.group(1), str(voce["dado"])) in scritti:
                    pass  # la fonte dichiara l'avanzamento («avanzamento a 8 DV») e i dadi scritti sono quelli
                elif (str(voce["dv"]), str(voce["dado"])) not in scritti:
                    viol.append(dict(base, regola="numero.dv.razziali", atteso=f"{voce['dv']}d{voce['dado']}",
                                     ha="+".join(f"{n}d{f}" for n, f in scritti),
                                     testo=f"dadi vita {'+'.join(f'{n}d{f}' for n, f in scritti)}: la creatura base "
                                           f"{nome} porta {voce['dv']}d{voce['dado']} razziali"))
            elif not scritti:
                nv.append(dict(base, regola="numero.dv.razziali",
                               testo=f"la scheda non scrive i dadi vita: i {voce['dv']}d{voce['dado']} di {nome} non si riscontrano"))
        # armatura naturale: la base, se la taglia è la stessa
        if col_modello:
            continue               # l'armatura naturale l'ha giudicata il modello
        nat = _NATURALE_SCRITTA.search((sb.ca_dettaglio or "").replace("−", "-"))
        from dmcore import gs as GS
        from dmcore import sistemi as S
        dichiarato = voce.get("drago") and GS.modello(sb.tipo or "", S.dati(sis, "creature.costruzione").get("gs") or {})
        if "naturale" not in voce:
            # la fonte della base (new.dndtools) non dà l'armatura naturale: un dato mancante non è uno zero
            if nat:
                nv.append(dict(base, regola="numero.CA.naturale",
                               testo=f"armatura naturale {nat.group(1)}: la base {nome} non ha l'armatura naturale nei dati"))
        elif nat and dichiarato:
            # un modello dichiarato nel tipo («Avanzato») cambia l'armatura naturale del drago
            nv.append(dict(base, regola="numero.CA.naturale",
                           testo=f"«{dichiarato}» nel tipo: l'armatura naturale di {nome} ({voce['naturale']:+d}) "
                                 f"cambia col modello e non si riscontra"))
        elif nat and stessa:
            ha = int(nat.group(1))
            if ha != voce["naturale"] and not _variante_del_dm(_VARIANTE_NATURALE, testo, f"{ha:+d}"):
                viol.append(dict(base, regola="numero.CA.naturale", atteso=voce["naturale"], ha=ha,
                                 testo=f"armatura naturale {ha:+d}: la creatura base {nome} ha {voce['naturale']:+d} "
                                       f"(un bonus in più va dichiarato con la sua sorgente)"))
        elif nat and (passo := _passo_dalla_base(trovata, sb, sis)):
            atteso = voce["naturale"] + passo["naturale"]
            ha = int(nat.group(1))
            if ha != atteso and not _variante_del_dm(_VARIANTE_NATURALE, testo, f"{ha:+d}"):
                viol.append(dict(base, regola="numero.CA.naturale", atteso=atteso, ha=ha,
                                 testo=f"armatura naturale {ha:+d}: la creatura base {nome} ha {voce['naturale']:+d}, "
                                       f"più {passo['naturale']:+d} per la taglia {_taglia_del_blocco(sb)} "
                                       f"(SRD, Improving Monsters): {atteso:+d}"))
        elif nat and not stessa:
            nv.append(dict(base, regola="numero.CA.naturale",
                           testo=f"taglia diversa da quella di {nome} ({voce['taglia']}): l'armatura naturale non si riscontra"))
    return viol, nv


#: dove stanno i salvataggi PCGen che le schede citano (ADR-0126, lotto delle razze)
_PREGEN = Path(__file__).resolve().parents[1] / "Bestiario" / "pregen-pcgen"
_STAT_PCG = (("STR", "For"), ("DEX", "Des"), ("CON", "Cos"), ("INT", "Int"), ("WIS", "Sag"), ("CHA", "Car"))
#: i modelli che cambiano le caratteristiche in un .pcg; il resto di TEMPLATESAPPLIED
#: (sottorazza «Hill Dwarf», capacità come «RighteousMightDR» o «Bite») non le tocca
_MODELLO_PCG = re.compile(r"half-?(?:fiend|celestial|dragon)|draconic|fiendish|celestial|vampire|lich|"
                          r"skeleton|zombie|lycanthrop|ghost|juvenile|adult|young|wyrm|hatchling|SIZE_|"
                          r"LEVEL_ADJUSTMENT", re.I)
#: gli oggetti dell'SRD che danno un bonus di potenziamento a una caratteristica: la scheda
#: può scriverla con l'oggetto o senza, ed è legale in tutti e due i casi
_OGGETTI_CARATTERISTICA = ((re.compile(r"Gauntlets of Ogre Power", re.I), "For", 2),
                           (re.compile(r"Belt of Giant Strength \+(\d)", re.I), "For", None),
                           (re.compile(r"Gloves of Dexterity \+(\d)", re.I), "Des", None),
                           (re.compile(r"Amulet of Health \+(\d)", re.I), "Cos", None),
                           (re.compile(r"Headband of Intellect \+(\d)", re.I), "Int", None),
                           (re.compile(r"Periapt of Wisdom \+(\d)", re.I), "Sag", None),
                           (re.compile(r"Cloak of Charisma \+(\d)", re.I), "Car", None))
#: un export (HTML, PDF, testo) scrive i punteggi finali: quando la scheda lo cita, la fonte è lui
_EXPORT = re.compile(r"\.(?:html?|pdf|txt)\b", re.I)
#: le razze senza modificatori alle caratteristiche (SRD, «Races»)
_SENZA_MODIFICATORI = {"human", "half-elf"}


@lru_cache(maxsize=1)
def _salvataggi_pcg() -> "dict[str, Path]":
    return {q.name: q for q in _PREGEN.rglob("*.pcg")} if _PREGEN.is_dir() else {}


def _modificatori_della_razza(razza: str, sistema: str) -> "dict[str, int] | None":
    """I modificatori razziali alle caratteristiche di una razza come PCGen la scrive
    («Orc», «Minotaur»): dalla tabella `[[razze]]` del plugin, altrimenti dalla creatura
    base dell'SRD (punteggio − 10, o − 11 se dispari: la base dei mostri è 10/11). None
    se la razza non si conosce."""
    from dmcore import creature_base as CB
    from dmcore import sistemi as S
    nome = razza.strip().lower()
    if nome in _SENZA_MODIFICATORI:
        return {}
    for r in S.dati(sistema, "creature.costruzione").get("razze") or []:
        if r["nome"] == nome:
            return dict(r["modificatori"])
    voce = CB.tabella(sistema).get(nome) or CB.tabella(sistema).get(nome.replace(" ", ""))   # «Hell Hound» → «hellhound»
    if voce is None or len(voce.get("car") or {}) != 6:
        return None
    return {it: v - (10 if v % 2 == 0 else 11) for (_, it), v in
            zip(_STAT_PCG, (voce["car"][k] for k in ("for", "des", "cos", "int", "sag", "car")))
            if v - (10 if v % 2 == 0 else 11)}


def _aumenti_dei_modelli(nomi: "list[str]", sistema: str) -> "dict[str, int] | None":
    """Gli aumenti alle caratteristiche dei modelli che un .pcg applica (`[gs.modelli_gs]`, riga «Abilities»
    dei «Creating a …» dell'SRD), sommati; None se un modello non è nei dati o non ha aumenti fissi
    (un modello con punteggi tolti o fissati, come lo scheletro, non si somma e resta non verificabile)."""
    from dmcore import sistemi as S
    dati = (S.dati(sistema, "creature.costruzione").get("gs") or {}).get("modelli_gs") or {}
    somma: "dict[str, int]" = {}
    for nome in nomi:
        voce = next((dati[m] for m in dati.get("ordine", [])
                     if any(re.search(e, nome, re.I) for e in dati[m]["nomi"])), None)
        car = (voce or {}).get("caratteristiche") or {}
        if not car.get("piu") or car.get("senza") or car.get("fisse") or car.get("almeno"):
            return None
        for k, v in car["piu"].items():
            somma[k.capitalize()] = somma.get(k.capitalize(), 0) + v   # nei dati «for», qui «For»
    return somma


def caratteristiche_dalla_fonte(p: Path) -> "tuple[list[dict], list[dict]]":
    """Le caratteristiche di una scheda che cita un salvataggio PCGen (ADR-0126, lotto
    delle razze; scelta del DM sulla card del 2026-11-20). Il .pcg scrive il punteggio
    prima della razza (`STAT:STR|SCORE:14`): la scheda deve dare quello più i
    modificatori razziali SRD, con o senza il bonus degli oggetti che il .pcg porta
    (guanti della potenza dell'orco…). La riga `attributi` è quella fuori dall'ira e da
    ogni effetto temporaneo: l'acquisto a punti sta già nel .pcg. Non si giudicano: una
    scheda trascritta da un export (ha già i punteggi finali), un modello applicato nel
    .pcg, una razza che non si conosce, una scheda con più dadi vita del salvataggio
    (avanzata) o un file con più blocchi. Se la scheda cita più .pcg, basta che uno combaci."""
    import conformita_statblocchi as C
    testo = _leggi(p)
    citati = [q for n, q in _salvataggi_pcg().items() if n in testo]
    if not citati:
        return [], []
    fonte = _FONTE_SCHEDA.search(testo)
    if fonte and _EXPORT.search(fonte.group(1)):
        return [], []          # la scheda è trascritta da un export, che ha già la razza dentro
    with contextlib.redirect_stderr(io.StringIO()):
        blocchi = list(C._recinti_del_master(testo))
    base = {"file": VT_rel(p), "verifica": "caratteristiche", "regola": "numero.caratteristiche.fonte",
            "fonte": "srd"}
    if not blocchi:
        return [], []          # un elenco che nomina il .pcg, senza una scheda
    if len(blocchi) != 1:
        return [], [dict(base, testo=f"{len(blocchi)} blocchi nel file: non si sa a quale va il .pcg")]
    sb, riga = blocchi[0]["sb"], blocchi[0]["riga"]
    base["riga"] = riga
    scritte = {c: int(v) for c, v in re.findall(r"\b(For|Des|Cos|Int|Sag|Car)\s+(\d+)", sb.attributi or "")}
    if len(scritte) != 6:
        return [], [dict(base, testo="la scheda non scrive le sei caratteristiche")]
    sistema = VT.sistema_di(p, testo)
    dadi = sum(int(n) for n, _ in re.findall(r"(\d+)d(\d+)", sb.pf_dado or "")) or sum(
        int(n) for n in re.findall(r"\b[A-Za-zÀ-ÿ]+\s+(\d{1,2})\b", sb.tipo or ""))
    scarti, nv = [], []
    for q in citati:
        pcg = q.read_text(encoding="utf-8", errors="replace")
        stat = dict(re.findall(r"^STAT:(\w+)\|SCORE:(\d+)", pcg, re.M))
        razza = (re.search(r"^RACE:([^|\n]*)", pcg, re.M) or [None, ""])[1]
        modelli = [x.strip() for x in re.findall(r"TEMPLATESAPPLIED:\[NAME:([^]|~]*)", pcg)
                   if _MODELLO_PCG.search(x)]
        mod = _modificatori_della_razza(razza, sistema)
        # Un modello dell'SRD con gli aumenti nei dati (mezzo-immondo, mezzo-celestiale…) si somma alla razza:
        # il .pcg scrive i punteggi prima della razza e del modello. Un modello senza aumenti noti
        # (Draconic Creature, di un manuale) lascia la scheda non verificabile.
        if modelli and mod is not None:
            aumenti = _aumenti_dei_modelli(modelli, sistema)
            if aumenti is not None:
                mod = {k: mod.get(k, 0) + aumenti.get(k, 0) for k in set(mod) | set(aumenti)}
                modelli = []
        if modelli or mod is None or len(stat) < 6:
            nv.append(dict(base, testo=f"{q.name}: " + (f"modello {', '.join(modelli)} nel .pcg" if modelli else
                                                        f"razza «{razza}» senza modificatori noti" if mod is None else
                                                        "caratteristiche non leggibili")))
            continue
        livelli = sum(int(n) for n in re.findall(r"^CLASS:[^\n]*?\|LEVEL:(\d+)", pcg, re.M))
        if dadi and livelli and dadi != livelli:
            nv.append(dict(base, testo=f"{q.name}: {livelli} livelli nel .pcg, {dadi} dadi vita nella scheda "
                                       f"(avanzata oltre il salvataggio): gli aumenti di livello non si riscontrano"))
            continue
        attese = {it: int(stat[en]) + mod.get(it, 0) for en, it in _STAT_PCG}
        oggetti = {}
        # un oggetto che l'insieme d'equipaggiamento del .pcg tiene solo nello zaino («Carried»,
        # «Not Carried») non dà il suo bonus: conta chi è indossato, o chi non sta in nessun insieme
        posti = {}
        for posto, valore in re.findall(r"^EQUIPSET:([^|\n]+)\|ID:[\d.]+\|VALUE:([^|\n]+)", pcg, re.M):
            posti.setdefault(valore.strip(), set()).add(posto.strip())
        for nome_o in re.findall(r"^EQUIPNAME:([^|\n]+)", pcg, re.M):
            if posti.get(nome_o.strip()) and posti[nome_o.strip()] <= {"Carried", "Not Carried"}:
                continue
            for rx, car, fisso in _OGGETTI_CARATTERISTICA:
                if (m := rx.search(nome_o)):
                    oggetti[car] = max(oggetti.get(car, 0), fisso or int(m.group(1)))
        # legale con l'oggetto e senza; l'ira e gli altri effetti temporanei non stanno nella riga
        diverse = [(it, scritte[it], attese[it]) for _, it in _STAT_PCG
                   if scritte[it] not in (attese[it], attese[it] + oggetti.get(it, 0))]
        if not diverse:
            return [], []
        scarti.append((q.name, razza, [(it, h, a, a + oggetti.get(it, 0)) for it, h, a in diverse]))
    if not scarti:
        return [], nv
    nome, razza, diverse = scarti[0]
    return [dict(base, atteso={it: a for it, _, a, _ in diverse}, ha={it: h for it, h, _, _ in diverse},
                 testo=f"caratteristiche {', '.join(f'{it} {h}' for it, h, _, _ in diverse)}: {nome} ({razza}) "
                       f"più i modificatori razziali dà "
                       + ", ".join(f"{it} {a}" + (f" ({o} con l'oggetto)" if o != a else "") for it, _, a, o in diverse))], nv


def grado_di_sfida(p: Path) -> "tuple[list[dict], list[dict]]":
    """Il grado di sfida scritto contro quello che danno livelli, razza e creatura base (ADR-0126, lotto 5)."""
    import conformita_statblocchi as C
    from dmcore import gs as GS
    from dmcore import sistemi as S
    s = L.leggi(p)
    if s is None:
        return [], []
    # il grado si legge dalla riga del blocco: «1/2» resta una frazione
    m = re.search(r"^\s*gs\s*:\s*(\d+\s*/\s*\d+|\d+(?:[.,]\d+)?)\s*$", s.testo, re.M | re.I)
    ha = GS.frazione(m.group(1).replace(" ", "")) if m else None
    if ha is None:
        return [], []
    sistema = VT.sistema_di(p, s.testo)
    tabella = S.dati(sistema, "creature.costruzione").get("gs")
    if not tabella:
        return [], []
    righe = s.testo.splitlines()
    n_riga = next((i + 1 for i, r in enumerate(righe) if re.match(r"\s*gs\s*:", r, re.I)), 1)
    base = {"file": VT_rel(p), "riga": n_riga, "verifica": "grado_di_sfida", "fonte": sistema}
    f = VT.leggi(p) or {}
    it = _classi_it()
    livelli: dict[str, int] = {}
    for nome, n in dict(f.get("livelli") or L.livelli_di_classe(s)).items():
        en = it.get(nome.lower(), nome.lower())
        livelli[en] = livelli.get(en, 0) + n
    for voce in f.get("classi_ignote") or []:
        nome, _, n = voce.rpartition(" ")
        livelli[nome.lower()] = livelli.get(nome.lower(), 0) + int(n)
    # le classi che il `tipo` nomina e nessuna tabella conosce (di prestigio, dei manuali): livelli da PG
    tipo = (s.tipo or "")
    for nome, n in re.findall(r"(?:^|[,/])\s*([A-Za-zÀ-ú' -]+?)\s+(\d+)(?=\s*(?:[,/(]|$))", tipo):
        k = re.sub(r"^ex[- ]", "", nome.strip().lower())
        en = "wizard" if k in VT.SPECIALISTI else it.get(k, VT.T._ALIAS.get(k, k))
        if en not in livelli and k not in livelli and k.split()[-1] not in livelli and it.get(k.split()[-1]) not in livelli:
            livelli[en] = int(n)
    if not s.composizione_nota:
        return [], [dict(base, regola="numero.gs",
                         testo="la scheda non scrive la composizione dei dadi vita: il grado di sfida non si ricostruisce")]
    classi_nei_gruppi = sum(g.n for g in s.gruppi
                            if it.get(g.nome.lower(), L._P.ABBREVIAZIONI.get(g.nome.lower(), g.nome.lower())) in livelli
                            or g.nome.lower() in livelli)
    dv_razziali = sum(g.n for g in s.gruppi) - classi_nei_gruppi
    # una classe che la lettura dei dadi non conosce lascia i suoi dadi al tipo: sono livelli, non dadi razziali
    dv_razziali = max(0, dv_razziali - max(0, sum(livelli.values()) - classi_nei_gruppi))
    with contextlib.redirect_stderr(io.StringIO()):
        blocchi = list(C._recinti_del_master(s.testo))
    trovata = _base_del_blocco(s.testo, blocchi[0]["sb"], len(blocchi) == 1, sistema, dal_titolo=True) if blocchi else None
    dove = " ".join((s.tipo or "", righe[0] if righe else "", p.stem.replace("-", " ")))
    # la base dichiarata accanto a un modello, che qui sa applicare il suo grado: i non morti, e chi dichiara
    # nel `tipo` un archetipo noto (R-245, «archetipo Gigante»)
    noto = GS.modello_noto(dove, tabella)
    if trovata is None and blocchi and ("undead" in (blocchi[0]["sb"].tipo or "").lower()
                                        or (noto is not None and noto[0] == "giant")):
        trovata = _base_del_blocco(s.testo, blocchi[0]["sb"], len(blocchi) == 1, sistema, col_modello=True)
    voce = trovata[1] if trovata else None
    if voce is None and dv_razziali > 1:
        # per il grado di sfida basta il nome: lo confermano il tipo e, in `GS.atteso`, i dadi vita razziali
        from dmcore import creature_base as CB
        tipo_en = (s.tipo or "").lower()
        for it_, en_ in _TIPI_IT.items():
            tipo_en = tipo_en.replace(it_, en_)
        altri = tuple((tabella.get("nomi_base") or {}).items())
        for come, chiave in altri + CB._nomi(sistema):
            v = CB.tabella(sistema).get(chiave) or {}
            if re.search(rf"\b{re.escape(come)}s?\b", dove, re.I) and v.get("tipo") and v["tipo"] in tipo_en \
                    and "dv" in v and v.get("gs") is not None:
                voce = v
                break
    esito = GS.atteso(livelli, dv_razziali, voce, dove, tabella, dichiarata=trovata is not None,
                      stessa_taglia=trovata[2] if trovata else None)
    if "perche" in esito:
        # la variante che il DM ha deciso (riga «Grado di sfida diverso dalla regola: N», DM-canon) vale
        # anche dove la regola non ha la base: il numero è la decisione, non un conto da rifare
        if _variante_del_dm(_VARIANTE_GS, s.testo, GS.scritto(ha)):
            return [], []
        perche = esito["perche"]
        if trovata is None and "avanzata per dadi vita" in perche:
            # il titolo non dichiara la base (R-322, lotto B3): nessun avanzamento si conta da una base solo trovata per nome
            perche = (f"la scheda non dichiara la sua base: il titolo «{_nome_del_titolo(s.testo)}» non è il nome "
                      f"esatto di una creatura base (archetipo, nome proprio o altra base nella fonte): "
                      f"il conto dei dadi vita non si fa")
        return [], [dict(base, regola="numero.gs", testo=perche)]
    if esito["min"] <= ha <= esito["max"] or _variante_del_dm(_VARIANTE_GS, s.testo, GS.scritto(ha)):
        return [], []
    atteso = GS.scritto(esito["min"]) if esito["min"] == esito["max"] else (
        f"da {GS.scritto(esito['min'])} a {GS.scritto(esito['max'])}")
    return [dict(base, regola="numero.gs", atteso=atteso, ha=GS.scritto(ha),
                 testo=f"grado di sfida {GS.scritto(ha)}, la regola dà {atteso} ({esito['conto']}); "
                       f"uno scarto va dichiarato con la sua ragione")], []


def _base_col_modello_di_attacchi(p: Path, testo: str, sb, sistema: str) -> "tuple[str, dict, bool] | None":
    """La base dichiarata con gli attacchi naturali che un modello dell'SRD le aggiunge (mezzo-immondo).

    SRD 3.5, «Half-Fiend»: due artigli e un morso; dove la base ha già l'attacco si usa il dado migliore.
    I dadi del modello valgono per una creatura Media: per le altre taglie la base resta senza il modello."""
    from dmcore import gs as GS
    from dmcore import sistemi as S
    trovata = _base_del_blocco(testo, sb, True, sistema, dal_titolo=True, col_modello=True)
    if trovata is None or not trovata[2] or trovata[1].get("taglia") != "Medium":
        return None
    tabella = S.dati(sistema, "creature.costruzione").get("gs") or {}
    noto = GS.modello_noto(" ".join((sb.tipo or "", p.stem.replace("-", " "))), tabella)
    if noto is None or "attacchi_medio" not in noto[1]:
        return None
    def media(d: str) -> float:
        n, f = d.split("d")
        return int(n) * (int(f) + 1) / 2
    uniti = {k: dict(v) for k, v in (trovata[1].get("attacchi") or {}).items()}
    for k, v in noto[1]["attacchi_medio"].items():
        if k not in uniti or media(v["dado"]) > media(uniti[k]["dado"]):
            uniti[k] = dict(v)
    return trovata[0], dict(trovata[1], attacchi=uniti), True


def danno(p: Path) -> "tuple[list[dict], list[dict]]":
    """Dado, bonus e critico delle armi della tabella (ADR-0126, lotto 2)."""
    import conformita_statblocchi as C
    from dmcore import danno as D
    testo = _leggi(p)
    sis = VT.sistema_di(p, testo)
    viol, nv = [], []
    with contextlib.redirect_stderr(io.StringIO()):
        blocchi = list(C._recinti_del_master(testo))
    righe = testo.split("\n")
    for i, b in enumerate(blocchi):
        sb = b["sb"]
        # i talenti stanno nel recinto o nella prosa che lo segue: fino al recinto dopo
        fine = blocchi[i + 1]["riga"] - 1 if i + 1 < len(blocchi) else len(righe)
        intorno = testo if len(blocchi) == 1 else "\n".join(righe[b["riga"] - 1:fine])
        scudo = bool(re.search(r"scudo|shield|buckler|brocchiere", sb.ca_dettaglio or "", re.I))
        mod_for = C._mod_caratteristica(sb.attributi or "", "For")
        for att in sb.attacchi:
            riga = next((n + 1 for n in range(b["riga"] - 1, min(len(righe), b["riga"] + 60))
                         if att.strip()[:40] in righe[n]), b["riga"])
            base = {"file": VT_rel(p), "riga": riga, "verifica": "numeri", "fonte": "srd"}
            # la forma selvatica dichiarata nel tipo vince su titolo e fonte: la forma non è la razza,
            # serve solo ai dadi degli attacchi, e i DV e il GS restano al druido
            trovata = _forma_selvatica(sb, sis) if len(blocchi) == 1 else None
            if trovata is None:
                trovata = _base_del_blocco(testo, sb, len(blocchi) == 1, sis, dal_titolo=True)
            if trovata is None and len(blocchi) == 1:
                trovata = _base_col_modello_di_attacchi(p, testo, sb, sis)
            passo = _passo_dalla_base(trovata, sb, sis)
            # il dado di un attacco naturale segue la taglia in su e in giù, sulla scala intera
            passi_dado = None
            if trovata and "taglia" in trovata[1]:
                from dmcore import creature_base as CB
                passi_dado = CB.passi_tra(trovata[1]["taglia"], _taglia_del_blocco(sb) or "")
            scarti, non = D.giudica(att, mod_for, sb.tipo or "", intorno, scudo, sb.ca_dettaglio or "", sis,
                                    creatura=trovata[:2] if trovata and (trovata[2] or passo or passi_dado is not None) else None,
                                    passi_dalla_base=passi_dado if passi_dado is not None else (passo["passi"] if passo else 0))
            for x in scarti:
                viol.append(dict(base, regola=f"numero.{x['campo']}", atteso=x["atteso"], ha=x["scritto"],
                                 testo=f"{x['campo']} {x['scritto']}, la regola dà {x['atteso']} ({x['nota']})"))
            for x in non:
                nv.append(dict(base, regola="numero.danno", testo=x["nota"]))
    return viol, nv


#: «**Vista cieca (Str)**», «- **Aura di paura (Sop)**:», «Spell Resistance (Su)»
_CAPACITA = re.compile(r"(?:\*{1,2}|_{1,2})\s*([^*_()]{2,70}?)\s*\((Str|Sop|Mag|Ex|Su|Sp)\)\s*(?:\*{1,2}|_{1,2})|"
                       r"(?:\*{1,2}|_{1,2})\s*([^*_()]{2,70}?)\s*(?:\*{1,2}|_{1,2})\s*\((Str|Sop|Mag|Ex|Su|Sp)\)|"
                       r"^#{1,6}\s*([^*_()#]{2,70}?)\s*\((Str|Sop|Mag|Ex|Su|Sp)\)")
#: l'etichetta di una sezione di prosa: titolo («### Tattiche») o grassetto a inizio riga («**Tattiche**:»)
_SEZIONE = re.compile(r"^\s*(?:[-*•]\s+)?(?:#{1,6}\s*|\*\*\s*)(Tattiche|Tactics|Descrizione|Description)\b", re.I)
_TITOLO = re.compile(r"^\s*(?:#{1,6}\s|---+\s*$)")
_ALTRA_SEZIONE = re.compile(r"^\s*(?:#{1,6}\s|\*\*[A-ZÀ-Ý][^*]{1,40}\*\*|---+\s*$)")


def fatti(p: Path) -> dict:
    """I fatti di una scheda che un controllo di coerenza può incrociare con la
    prosa (ADR-0126; chiesti dal controllo di coerenza della storia, regola S8):
    talenti, incantesimi e capacità speciali con il nome canonico e la riga, e
    le righe di inizio e fine di ogni «Tattiche» e «Descrizione» del file (un
    booklet ne ha più d'una). Sola lettura: non giudica nulla. Un nome che il
    plugin non conosce ha `canonico` nullo. I talenti sono quelli della prima
    riga «Talenti» del file, come nel resto dello strumento; `blocchi` dà una
    voce per scheda del file (titolo, righe di inizio e fine, talenti): un
    incantesimo, una capacità o una «Tattiche» è della scheda che ne contiene
    la riga (`blocco_di`)."""
    import lessico_regole as LR
    from dmcore import magia as M
    from dmcore import sistemi as S
    testo = _leggi(p)
    righe = testo.splitlines()
    # i confini delle sezioni si cercano nel file com'è: una riga «**Benchmark**» le chiude anche se non si legge
    grezze = p.read_text(encoding="utf-8", errors="replace").splitlines()
    sistema = VT.sistema_di(p, testo)
    f = VT.leggi(p)
    scheda = L.leggi(p) is not None
    if f is None:    # un file che la lettura delle schede non riconosce: resta la riga «Talenti»
        n, riga = next(((i + 1, m.group(1)) for i, r in enumerate(righe) if (m := VT.RIGA.match(r))), (None, ""))
        f = {"riga": n, "nomi": list(VT.pezzi(riga)) if n else []}
    talenti_ = [{"nome": n, "canonico": (VT.risolvi(sistema, n) or {}).get("en"), "riga": f.get("riga")}
                for n in f.get("nomi") or []]
    try:
        nomi = _liste(sistema)[2]
    except S.ErroreSistemi:
        nomi = {}
    it = _incantesimi_it() if sistema == "dnd35" else {}
    incantesimi_, capacita, sezioni = [], [], {}
    for i, riga in enumerate(righe):
        m = M.RIGA.match(riga)
        if m and "*" in m.group("resto") and not re.match(r"\d", m.group("resto")):
            della_riga = []
            for pezzo in re.split(r"[,;]", re.sub(r"\([^()]*\)|\[[^\]]*\]|[(\[].*$", "", m.group("resto"))):
                volte = re.search(r"[×x]\s*(\d+)\b", pezzo)
                nome = re.sub(r"\b(?:domini[oa]|domain)\s*:?|\([^)]*\)|[×x]\s*\d+\b|\bD\s*$", "", pezzo).strip(" *_.·")
                k = LR.norma(nome)
                if not k or len(k) < 3 or re.fullmatch(r"[\d+ /]+", k):
                    continue
                k = LR.norma(it[k]) if k in it else k
                if k not in nomi and _forma_srd(k) in nomi:
                    k = _forma_srd(k)
                della_riga.append({"nome": nome, "canonico": nomi.get(k), "livello": int(m.group("liv")),
                                   "usi": m.group("par") or None, "volte": int(volte.group(1)) if volte else 1,
                                   "riga": i + 1})
            # Fuori da una scheda riconosciuta «1° …» è spesso un elenco di prosa: la riga
            # conta solo se almeno un nome è un incantesimo che il plugin conosce.
            if scheda or any(x["canonico"] for x in della_riga):
                incantesimi_ += della_riga
        for c in _CAPACITA.finditer(riga):
            capacita.append({"nome": (c.group(1) or c.group(3) or c.group(5)).strip(" -:·"),
                             "tipo": c.group(2) or c.group(4) or c.group(6), "riga": i + 1})
        s = _SEZIONE.match(riga)
        if s:
            chiave = "tattiche" if s.group(1).lower().startswith("ta") else "descrizione"
            if not any(v["inizio"] <= i + 1 <= v["fine"] for v in sezioni.get(chiave, [])):
                # Un titolo si chiude al titolo dopo (dentro ha i suoi grassetti: «**Round 1**»);
                # un'etichetta in grassetto si chiude all'etichetta dopo.
                ferma = _TITOLO if riga.lstrip().startswith("#") else _ALTRA_SEZIONE
                fine = i
                for j in range(i + 1, len(righe)):
                    if ferma.match(grezze[j]):
                        break
                    if grezze[j].strip():
                        fine = j
                sezioni.setdefault(chiave, []).append({"inizio": i + 1, "fine": fine + 1})
    blocchi = _blocchi_dei_fatti(righe, sistema)
    return {"file": VT_rel(p), "sistema": sistema, "talenti": talenti_, "incantesimi": incantesimi_,
            "capacita_speciali": capacita, "tattiche": sezioni.get("tattiche", []),
            "descrizione": sezioni.get("descrizione", []), "blocchi": blocchi}


def blocco_di(blocchi: "list[dict]", riga: int) -> "int | None":
    """L'indice del blocco di `fatti()["blocchi"]` che contiene la riga, o None."""
    return next((k for k, b in enumerate(blocchi) if b["inizio"] <= riga <= b["fine"]), None)


_RECINTO_SB = re.compile(r"^```statblocco\s*$")
_CA_DI_PREGEN = re.compile(r"^\*\*CA\*\*[^\n]*contatto[^\n]*colto alla sprovvista", re.M)
_INTESTAZIONE = re.compile(r"^#{1,6}\s+(.+?)\s*$")
_TITOLO_DI_SCHEDA = re.compile(r"^#{1,2}\s")
#: la scheda dei fatti di un PG (`PG/schede/*.md`, generata da render_pg.py): una scheda, senza blocchi
_SCHEDA_DEI_FATTI = re.compile(r"^#\s+.+?\s+—\s+scheda dei fatti\s*$", re.M)


def _ha_forma_di_pregenerate(testo: str) -> bool:
    """Nessun recinto statblocco e la riga «**CA** …, contatto …» delle pregenerate."""
    return bool(_CA_DI_PREGEN.search(testo)) and not any(map(_RECINTO_SB.match, testo.split("\n")))


def _di_pregenerate(p: Path, testo: str) -> bool:
    """Un master di pregenerate: non la sua copia generata `.hb.md`, che ripeterebbe le stesse schede (R-324)."""
    return not p.name.endswith(".hb.md") and _ha_forma_di_pregenerate(testo)


def _blocchi_dei_fatti(righe: "list[str]", sistema: str) -> "list[dict]":
    """Le schede di un file, una per blocco: titolo, righe di inizio e fine, talenti.

    Un blocco comincia a ogni recinto ```statblocco``` e, fuori dai recinti, a
    ogni riga «Talenti» che ha un titolo fra sé e l'inizio del blocco prima (un
    secondo «Talenti» sotto lo stesso titolo è la stessa scheda riscritta, e una
    riga citata con «>» è una nota). Il blocco parte dal titolo che lo precede e
    finisce dove parte il successivo (gli stessi talenti riscritti più sotto non
    aprono un blocco); con una scheda sola il blocco è tutto il
    file. Un recinto senza talenti seguito dai talenti in prosa è una scheda
    sola. I talenti sono quelli della prima riga «Talenti» non citata del blocco."""
    partenze: "list[int]" = []          # indice (da 0) della riga che apre un blocco
    pregen = _ha_forma_di_pregenerate("\n".join(righe))
    dentro, ultimo, suoi = False, -1, None          # `suoi`: i talenti del blocco aperto, o None
    for i, r in enumerate(righe):
        m = None if r.lstrip().startswith(">") else VT.RIGA.match(r)
        nomi = {x.lower() for x in VT.pezzi(m.group(1))} if m else None
        if _RECINTO_SB.match(r):
            dentro, suoi = True, None
            partenze.append(i)
            ultimo = i
        elif dentro:
            dentro = r.strip() != "```"
            suoi = nomi if suoi is None and m else suoi
            ultimo = i
        elif m:
            # un recinto senza talenti seguito dai talenti in prosa è una scheda sola, e
            # gli stessi talenti riscritti più sotto sono ancora la stessa scheda
            if not partenze or (suoi is not None and not nomi <= suoi
                                and any(_INTESTAZIONE.match(x) for x in righe[ultimo + 1:i])):
                partenze.append(i)
                suoi = nomi
            suoi = nomi if suoi is None else suoi
            ultimo = i
    inizi = []
    for k, i in enumerate(partenze):
        prima = partenze[k - 1] if k else -1
        sopra = [j for j in range(i, prima, -1) if _INTESTAZIONE.match(righe[j])]
        # nelle pregenerate il titolo della scheda è il «##», non il «### Statistiche» che gli sta sotto
        t = next((j for j in sopra if pregen and _TITOLO_DI_SCHEDA.match(righe[j])), sopra[0] if sopra else None)
        # con una scheda sola il blocco è il file; con più schede parte dal suo titolo
        inizi.append(0 if len(partenze) == 1 else (t if t is not None else i))
    fuori = []
    for k, i in enumerate(inizi):
        fine = (inizi[k + 1] if k + 1 < len(inizi) else len(righe)) - 1
        t = next((m.group(1) for j in range(i if pregen else partenze[k], i - 1, -1)
                  if (m := _INTESTAZIONE.match(righe[j]))), fuori[-1]["titolo"] if fuori else "")
        n, riga = next(((j + 1, m.group(1)) for j in range(i, fine + 1)
                        if not righe[j].lstrip().startswith(">") and (m := VT.RIGA.match(righe[j]))), (None, ""))
        fuori.append({"titolo": re.sub(r"[*#`]", "", t).strip() if k >= len(fuori) else t, "inizio": i + 1, "fine": fine + 1,
                      "talenti": [{"nome": x, "canonico": (VT.risolvi(sistema, x) or {}).get("en"), "riga": n}
                                  for x in (VT.pezzi(riga) if n else [])]})
    return fuori


_RIGA_VELOCITA = re.compile(r"^velocita:\s*(\d+(?:[.,]\d+)?)\s*(m|ft)\b(.*)$", re.M | re.I)
#: ciò che cambia la velocità e che il conto non sa: oggetti e incantesimi nominati nella scheda…
_ALTRA_VELOCITA = re.compile(r"stivali del(?:la velocit|l'andatura)|boots of speed|\bhaste\b|\*velocit[àa]\*|"
                             r"longstrider|passo veloce|expeditious|ritirata rapida", re.I)
#: …e ciò che la riga stessa della velocità dichiara fra parentesi
_NOTA_VELOCITA = re.compile(r"stivali|boots|sella|mount|carico|encumb|armored|armatura|corazza", re.I)


def velocita(p: Path) -> "tuple[list[dict], list[dict]]":
    """La velocità a terra scritta contro razza, classe e armatura (ADR-0126, lotto 7).

    Solo per chi ha soltanto livelli di classe ed è di una delle razze di
    `[movimento.razze]`: velocità della razza, più il movimento veloce del
    barbaro (non in armatura pesante) o del monaco (senza armatura né scudo),
    ridotta dall'armatura media o pesante se la razza rallenta. Il mithral conta
    una categoria più leggera. Chi nomina stivali della velocità o un incantesimo che la cambia, o
    scrive una nota nella riga stessa, non è una violazione: è un non verificabile.
    Un file con più schede si giudica scheda per scheda (`_scheda_per_scheda`)."""
    return _scheda_per_scheda(p, _velocita_di_una_scheda)


def _con_le_razze_del_core(sistema: str, gradi: dict) -> dict:
    """`gradi` con `razze_nomi` (come una scheda chiama le sette razze del Core). Il PRD PF1e ha le stesse
    sette razze dell'SRD 3.5, e i nomi con cui una scheda le scrive non vengono da nessuno dei due: se
    il plugin non li ha, si prendono da quelli del 3.5 (R-223)."""
    from dmcore import sistemi as S
    if gradi.get("razze_nomi") or sistema == "dnd35":
        return gradi
    return {**gradi, "razze_nomi": S.dati("dnd35", "creature.gradi").get("razze_nomi") or {}}


def _creatura_per_la_velocita(testo: str, sistema: str) -> "tuple[str, int] | dict | None":
    """(nome, velocità a terra in piedi) della creatura base che la scheda dichiara nella fonte
    (ADR-0126, lotto 7, settima parte); un dubbio (dict) se la base c'è ma la taglia è un'altra;
    None se la scheda non dichiara una base, ha più blocchi o la base non cammina."""
    import conformita_statblocchi as C
    with contextlib.redirect_stderr(io.StringIO()):
        blocchi = list(C._recinti_del_master(testo))
    if len(blocchi) != 1:
        return None
    trovata = _base_del_blocco(testo, blocchi[0]["sb"], True, sistema)
    if trovata is None or "vel" not in trovata[1]:
        return None
    if not trovata[2]:
        return {"regola": "numero.velocita",
                "testo": f"taglia diversa da quella di {trovata[0]} ({trovata[1]['taglia']}): la velocità non si riscontra"}
    return trovata[0], trovata[1]["vel"]


def _velocita_di_una_scheda(p: Path, testo: str, riga0: int, dal_nome: str) -> "tuple[list[dict], list[dict]]":
    """Il giudizio di `velocita` su una scheda sola (vedi `_scheda_per_scheda`)."""
    from dmcore import sistemi as S
    s = L.leggi_testo(testo, p)
    if s is None:
        return [], []
    sistema = VT.sistema_di(p, s.testo)
    try:
        mv = S.dati(sistema, "creature.costruzione").get("movimento")
        gradi = _con_le_razze_del_core(sistema, S.dati(sistema, "creature.gradi"))
    except S.ErroreSistemi:
        return [], []
    righe = list(_RIGA_VELOCITA.finditer(s.testo))
    if not mv or len(righe) != 1:
        return [], []
    m = righe[0]
    n_riga = s.testo[:m.start()].count("\n") + 1 + riga0
    base = {"file": VT_rel(p), "riga": n_riga, "verifica": "velocita", "fonte": sistema}
    numero = float(m.group(1).replace(",", "."))
    ha = round(numero * mv["piedi_per_metro_e_mezzo"] / 1.5) if m.group(2).lower() == "m" else round(numero)
    f = VT.leggi_testo(testo, p) or {}
    livelli: dict[str, int] = {}
    it = _classi_it()
    for nome, n in dict(f.get("livelli") or L.livelli_di_classe(s)).items():
        en = it.get(nome.lower(), nome.lower())
        livelli[en] = livelli.get(en, 0) + n
    ignote = f.get("classi_ignote") or []
    velocita_razze = dict(mv["razze"])
    if not livelli or sum(g.n for g in s.gruppi) != sum(livelli.values()) + sum(
            int(v.rpartition(" ")[2]) for v in ignote):
        # dadi vita razziali: la velocità è quella della creatura base che la fonte dichiara
        razza = _creatura_per_la_velocita(testo, sistema)
        if razza is None:
            return [], []
        if isinstance(razza, dict):
            return [], [{**base, **razza}]
        velocita_razze[razza[0]] = razza[1]
        razza = razza[0]
    else:
        dove = " ".join((s.tipo or "", s.testo.split("\n", 1)[0], dal_nome))
        razza = _razza_srd(dove, gradi) or _razza_senza_dv(
            S.dati(sistema, "creature.costruzione").get("mdl") or {"razze": {}, "nomi": {}}, dove, s.tipo or "")
        if razza is None or razza not in mv["razze"]:
            return [], []
    if ignote:
        return [], [{**base, "regola": "numero.velocita",
                     "testo": "velocità non ricostruibile: " + ", ".join(ignote) + " fuori dalle regole del plugin"}]
    oggetti = _oggetti_della_ca(s.testo, sistema)
    per_armatura = {(a["ca"], a["des_max"]): a["categoria"] for a in mv["armature"].values()}
    ordine = ["leggera", "media", "pesante"]

    def _riga_della_ca(voci) -> "tuple[str | None, bool, str]":
        categoria, scudo, nome_armatura = None, False, ""
        for tipo, nome, ca, des_max, voce in voci:
            if tipo == "scudo":
                scudo = True
                continue
            c = (mv["armature"].get(nome) or {}).get("categoria") or per_armatura.get((ca, des_max))
            if c is None:
                continue
            if _MATERIALI[0][1].search(voce):               # mithral: una categoria più leggera
                c = ordine[max(0, ordine.index(c) - 1)]
            categoria, nome_armatura = c, nome
        return categoria, scudo, nome_armatura

    # più righe della CA (il blocco e la prosa che lo ripete) valgono come una sola se dicono la stessa
    # cosa per la velocità: stessa categoria d'armatura e stesso scudo
    giudizi = [_riga_della_ca(voci) for voci in oggetti]
    if len({g[:2] for g in giudizi}) > 1:
        return [], [{**base, "regola": "numero.velocita",
                     "testo": "velocità non ricostruibile: più righe della CA con un'armatura diversa"}]
    categoria, scudo, nome_armatura = giudizi[0] if giudizi else (None, False, "")
    atteso, perche = velocita_razze[razza], [f"{razza} {velocita_razze[razza]}"]
    barbaro = mv["classi"].get("barbarian") or {}
    if livelli.get("barbarian") and barbaro and categoria not in barbaro.get("non_in", []):
        atteso += barbaro["piu"]
        perche.append(f"barbaro +{barbaro['piu']}")
    monaco = (mv["classi"].get("monk") or {}).get("per_livello") or []
    if livelli.get("monk") and monaco and categoria is None and not (scudo and (mv["classi"].get("monk") or {}).get("scudo_toglie", True)):
        piu = monaco[min(livelli["monk"], len(monaco)) - 1]
        if piu:
            atteso += piu
            perche.append(f"monaco +{piu}")
    if _STIVALI_DEL_BALZO.search(s.testo):
        # SRD: «increase the wearer's base land speed by 10 feet» (bonus di potenziamento): sale la velocità base,
        # e l'armatura riduce poi quella nuova (tabella 40 → 30, 50 → 35)
        atteso += 10
        perche.append("stivali della falcata e del balzo +10")
    if categoria in mv["rallentano"] and razza not in mv["non_rallenta"]:
        atteso = mv["ridotta"].get(str(atteso), atteso)
        perche.append(f"ridotta da {nome_armatura} ({categoria})")
    if livelli.get("monk") and not scudo and _SCUDO_NOMINATO.search(s.testo):
        # il monaco perde la velocità con lo scudo, ma la scheda ne nomina uno che la tabella del plugin non riconosce
        # (il PF1e ha solo i nomi inglesi del PRD): non si sa se la perde
        return [], [{**base, "regola": "numero.velocita",
                     "testo": f"velocità {m.group(1)} {m.group(2)}: la scheda nomina uno scudo che la tabella non riconosce, "
                              "e il monaco con lo scudo perde la velocità"}]
    if ha == atteso:
        return [], []
    testo = f"velocità {m.group(1)} {m.group(2)} ({ha} piedi), la regola dà {atteso} piedi ({', '.join(perche)})"
    if categoria is None and ha == mv["ridotta"].get(str(atteso)) and (
            not _CA_CON_LE_VOCI.search(s.testo) or _ARMATURA_SENZA_NOME.search(s.testo)):
        # la velocità è quella di chi porta un'armatura media o pesante, e la scheda non scompone la CA
        # o scrive «+11 armatura» senza dire quale (il nome sta nell'equipaggiamento, R-223)
        return [], [{**base, "regola": "numero.velocita",
                     "testo": testo + "; è la velocità ridotta da un'armatura, e la scheda "
                     + ("scrive l'armatura senza dire quale" if _ARMATURA_SENZA_NOME.search(s.testo)
                        else "non scompone la CA")}]
    if _ALTRA_VELOCITA.search(s.testo) or _NOTA_VELOCITA.search(m.group(3)):
        return [], [{**base, "regola": "numero.velocita",
                     "testo": testo + "; la scheda nomina un oggetto, un incantesimo o una nota che la cambia"}]
    return [{**base, "regola": "numero.velocita", "atteso": atteso, "ha": ha, "testo": testo}], []


#: gli stivali che danno +10 piedi alla velocità base (SRD 3.5, d20srd.org/srd/magicItems/wondrousItems.htm)
_STIVALI_DEL_BALZO = re.compile(r"stivali della falcata e del balzo|stivali degli scatti e dei salti|"
                                r"boots of striding(?: and springing)?", re.I)
#: la scheda nomina uno scudo (italiano o inglese)
_SCUDO_NOMINATO = re.compile(r"\bscud[oi]\b|\bshield\b|\bbuckler\b|\bbrocchier", re.I)
#: una voce della CA che dà un bonus di armatura senza nominarla («+11 armatura»): la categoria non si legge
_ARMATURA_SENZA_NOME = re.compile(r"[+]\d+\s+(?:armatura|armor)\b(?!\s+(?:naturale|natural))", re.I)
#: una riga della CA che ne scrive le voci («+5 corazza di piastre», «+1 Des»)
_CA_CON_LE_VOCI = re.compile(r"^(?:ca-dettaglio:|.*\b(?:CA|AC)\b).*[+]\d+\s+[A-Za-zà]", re.M)
_SCRITTA_RI = re.compile(r"(?<![\w/])(?:RI|SR|resistenza agli incantesimi|spell resistance)\b[\s:*]*(\d+)([^|·\n]{0,60})",
                         re.I)
_SCRITTA_RD = re.compile(r"(?<![\w/])(?:RD|DR|riduzione del danno|damage reduction)\b[\s:*]*(\d+)\s*/\s*(?:—|–|-)(?![\w])",
                         re.I)
#: righe che raccontano la storia della scheda, non la scheda: citazioni, «era:», registri delle correzioni
#: le citazioni; «Boost log», «era:» e il resto della storia mancano già da `s.testo` (R-359)
_RIGA_DI_STORIA = re.compile(r"^\s*>")
#: ciò che dà o cambia la resistenza agli incantesimi e che il conto non sa
_ALTRA_RI = re.compile(r"(?:manto|mantello|mantle|veste|robe) (?:della|of) (?:resistenza agli incantesimi|spell resistance)|"
                       r"\*(?:resistenza agli incantesimi|spell resistance)\*|holy aura|unholy aura|aura (?:sacra|sacrilega)",
                       re.I)


def difese(p: Path) -> "tuple[list[dict], list[dict]]":
    """Resistenza agli incantesimi e riduzione del danno contro razza e classe (ADR-0126, lotto 7).

    RI: la razza di `[difese.ri.razze]` dà N + i livelli di classe; il monaco dà
    livello + 10 dal 13°; vale la più alta. RD: il barbaro ha N/— per livello.
    Chi dovrebbe averla e non la scrive è una violazione. Una nota accanto al
    numero, o un oggetto o un incantesimo che la dà, fanno di uno scarto un non
    verificabile. Più numeri diversi nella scheda: non verificabile."""
    from dmcore import sistemi as S
    s = L.leggi(p)
    if s is None:
        return [], []
    sistema = VT.sistema_di(p, s.testo)
    try:
        d = S.dati(sistema, "creature.costruzione").get("difese")
    except S.ErroreSistemi:
        return [], []
    if not d:
        return [], []
    try:
        creature = S.dati(sistema, "creature.base").get("creature_base", {})
    except S.ErroreSistemi:
        creature = {}
    f = VT.leggi(p) or {}
    livelli: dict[str, int] = {}
    it = _classi_it()
    for nome, n in dict(f.get("livelli") or L.livelli_di_classe(s)).items():
        en = it.get(nome.lower(), nome.lower())
        livelli[en] = livelli.get(en, 0) + n
    dadi_vita = sum(g.n for g in s.gruppi)
    dove = " ".join((s.tipo or "", s.testo.split("\n", 1)[0], p.stem.replace("-", " ")))
    righe = [(i + 1, r) for i, r in enumerate(s.testo.split("\n")) if not _RIGA_DI_STORIA.match(r)]
    base = {"file": VT_rel(p), "verifica": "difese", "fonte": sistema}
    viol, nv = [], []

    # resistenza agli incantesimi: la razza conta i livelli di classe, cioè i dadi vita oltre quelli della
    # razza (una razza che la tabella delle creature non ha, come il drow, non ne ha di suoi)
    attese = []
    razze = [r for r, nomi in d["ri"]["nomi"].items()
             if any(re.search(rf"\b(?:{n})\b", dove, re.I) for n in nomi)
             and re.search(rf"\b{creature.get(r, {}).get('tipo', 'humanoid')}\b", s.tipo or "", re.I)]
    if len(razze) == 1:
        suoi = creature.get(razze[0], {}).get("dv", 0)
        di_classe = dadi_vita - suoi if dadi_vita >= suoi and dadi_vita else sum(livelli.values())
        attese.append((d["ri"]["razze"][razze[0]] + di_classe,
                       f"{razze[0]} {d['ri']['razze'][razze[0]]} + {di_classe} livelli di classe"))
    for classe, v in d["ri"]["classi"].items():
        if livelli.get(classe, 0) >= v["dal"]:
            attese.append((livelli[classe] + v["piu"], f"{classe} {livelli[classe]} + {v['piu']}"))
    if attese:
        atteso, perche = max(attese)
        scritte = [(n, int(m.group(1)), m.group(2)) for n, r in righe for m in _SCRITTA_RI.finditer(r)]
        numeri = sorted({x[1] for x in scritte})
        riga = scritte[0][0] if scritte else 1
        b = {**base, "riga": riga, "regola": "numero.RI"}
        if not scritte:
            viol.append({**b, "atteso": atteso, "ha": None,
                         "testo": f"senza resistenza agli incantesimi, la regola dà RI {atteso} ({perche})"})
        elif len(numeri) > 1:
            nv.append({**b, "testo": f"RI non ricostruibile: la scheda ne scrive più d'una ({', '.join(map(str, numeri))})"})
        elif numeri[0] != atteso:
            testo = f"RI {numeri[0]}, la regola dà {atteso} ({perche})"
            if _ALTRA_RI.search(s.testo) or re.match(r"\s*\**\s*\(", scritte[0][2]):
                nv.append({**b, "testo": testo + "; la scheda nomina un oggetto, un incantesimo o una nota che la cambia"})
            else:
                viol.append({**b, "atteso": atteso, "ha": numeri[0], "testo": testo})

    # riduzione del danno N/—
    for classe, v in d["rd"]["classi"].items():
        n = livelli.get(classe, 0)
        if not n:
            continue
        atteso = v["per_livello"][min(n, len(v["per_livello"])) - 1]
        scritte = [(i, int(m.group(1))) for i, r in righe for m in _SCRITTA_RD.finditer(r)]
        numeri = sorted({x[1] for x in scritte})
        b = {**base, "riga": scritte[0][0] if scritte else 1, "regola": "numero.RD"}
        perche = f"{classe} di {n}° livello"
        if not scritte and atteso:
            viol.append({**b, "atteso": atteso, "ha": None,
                         "testo": f"senza riduzione del danno, la regola dà RD {atteso}/— ({perche})"})
        elif len(numeri) > 1:
            nv.append({**b, "testo": f"RD non ricostruibile: la scheda ne scrive più d'una ({', '.join(f'{x}/—' for x in numeri)})"})
        elif scritte and numeri[0] != atteso:
            viol.append({**b, "atteso": atteso, "ha": numeri[0],
                         "testo": f"RD {numeri[0]}/—, la regola dà {atteso}/— ({perche})"})
    viol_i, nv_i = _immunita_del_tipo(s, d.get("immunita") or {}, righe, base)
    return viol + viol_i, nv + nv_i


def _immunita_del_tipo(s, dati: dict, righe: "list[tuple[int, str]]", base: dict) -> "tuple[list[dict], list[dict]]":
    """Le immunità che il tipo dà (SRD, tratti dei tipi) devono stare nella scheda: o la
    formula «tratti dei non morti» / «undead traits», o ogni immunità nominata in una riga
    che dice «immune». Chi ha un punteggio di Intelligenza non è «mindless»: l'immunità
    all'influenza mentale gli si chiede solo se il tipo la dà da sola (vegetali, non morti)."""
    if not dati:
        return [], []
    prima = re.split(r"[(,/]", s.tipo or "", maxsplit=1)[0]
    tipi = [k for k in dati["tipi"]
            if re.search(rf"(?<![\w-])(?<!mezzo )(?:{k}|{dati['nomi'][k]})\b", prima, re.I)]
    if len(tipi) != 1:
        return [], []
    tipo = tipi[0]
    nome = dati["nomi"][tipo]
    testo = "\n".join(r for _, r in righe)
    if re.search(rf"tratti\s+(?:(?:de[il]|dei|degli|da|del tipo)\s+)?(?:{nome})|\b{tipo} traits\b", testo, re.I):
        return [], []
    attese = list(dati["tipi"][tipo])
    # chi è «mindless» perde l'immunità se ha Intelligenza; il PRD PF1e dà al costrutto l'immunità senza condizione
    senza_mente = tipo in dati.get("senza_mente", ("construct", "ooze", "vermin"))
    if senza_mente and re.search(r"\bInt\.?\s+\d", testo):
        attese = [x for x in attese if x != "influenza mentale"]
    di_immunita = " ".join(r for _, r in righe if re.search(r"immun", r, re.I))
    mancano = [x for x in attese if not re.search(dati["parole"][x], di_immunita, re.I)]
    if not mancano:
        return [], []
    riga = next((n for n, r in righe if re.search(r"immun", r, re.I)), 1)
    return [{**base, "riga": riga, "regola": "tratti.immunita", "atteso": attese, "ha": None,
             "testo": f"il tipo «{tipo}» dà immunità che la scheda non scrive: {', '.join(mancano)} "
                      f"(basta «tratti del tipo»; SRD, tratti dei tipi)"}], []


_RIGA_LINGUAGGI = re.compile(r"(?:^|[.·|]\s*)\W*(?:linguaggi|lingue|languages)\b\W*:?\**\s*([^·|\n]*)", re.I)


def linguaggi(p: Path) -> "tuple[list[dict], list[dict]]":
    """I linguaggi che razza e classe danno da soli stanno nella riga dei linguaggi (ADR-0126, lotto 7).

    Solo per chi scrive una riga «Linguaggi» (una sola, fuori dalle righe di
    storia): una delle sette razze dell'SRD, o una razza senza dadi vita razziali
    (hobgoblin, orco, drow…), ha i suoi linguaggi automatici, il druido ha il Druidico. Quanti linguaggi in più si possono avere non si
    giudica: dipende da regione e gradi che la scheda non scrive.
    Un file con più schede si giudica scheda per scheda (`_scheda_per_scheda`)."""
    return _scheda_per_scheda(p, _linguaggi_di_una_scheda)


def _linguaggi_di_una_scheda(p: Path, testo: str, riga0: int, dal_nome: str) -> "tuple[list[dict], list[dict]]":
    """Il giudizio di `linguaggi` su una scheda sola (vedi `_scheda_per_scheda`)."""
    from dmcore import sistemi as S
    s = L.leggi_testo(testo, p)
    if s is None:
        return [], []
    sistema = VT.sistema_di(p, s.testo)
    try:
        d = S.dati(sistema, "creature.costruzione").get("linguaggi")
        gradi = _con_le_razze_del_core(sistema, S.dati(sistema, "creature.gradi"))
    except S.ErroreSistemi:
        return [], []
    if not d:
        return [], []
    trovate = [(n + 1 + riga0, m.group(1)) for n, r in enumerate(s.testo.split("\n")) if not _RIGA_DI_STORIA.match(r)
               for m in _RIGA_LINGUAGGI.finditer(r)]
    if len(trovate) != 1:
        return [], []
    n_riga, scritti = trovate[0]
    attesi, perche = [], []
    dove = " ".join((s.tipo or "", s.testo.split("\n", 1)[0], dal_nome))
    razza = _razza_srd(dove, gradi) or _razza_senza_dv(
        S.dati(sistema, "creature.costruzione").get("mdl") or {"razze": {}, "nomi": {}}, dove, s.tipo or "")
    if razza in d["razze"]:
        attesi += d["razze"][razza]
        perche.append(razza)
    f = VT.leggi_testo(testo, p) or {}
    it = _classi_it()
    for nome in dict(f.get("livelli") or L.livelli_di_classe(s)):
        en = it.get(nome.lower(), nome.lower())
        if en in d["classi"]:
            attesi += [x for x in d["classi"][en] if x not in attesi]
            perche.append(en)
    mancano = [x for x in attesi if not re.search(rf"\b(?:{d['nomi'][x]})\b", scritti, re.I)]
    if not mancano:
        return [], []
    return [{"file": VT_rel(p), "riga": n_riga, "verifica": "linguaggi", "fonte": sistema,
             "regola": "tratti.linguaggi", "atteso": attesi, "ha": scritti.strip(),
             "testo": f"la riga dei linguaggi non ha {', '.join(mancano)}, che {' e '.join(perche)} dà da sé "
                      f"(SRD, linguaggi automatici)"}], []


_TESTA_EQUIP = re.compile(r"^\W*(?:equipaggiamento|altro equipaggiamento|equipment|possessions|(?:combat |other )?gear|"
                          r"oggetti magici|magic items)\b", re.I)
#: «· **Equipaggiamento** …» dentro la riga delle Statistiche (la forma di ADR-0091): fino alla voce dopo
_EQUIP_NELLA_RIGA = re.compile(r"·\s*\*\*((?:altro\s+)?equipaggiamento(?:\s+da\s+combattimento)?)\*\*:?\s*(.+?)"
                               r"(?=\s·\s+\*\*|$)", re.I)
_FINE_EQUIP = re.compile(r"^\s*(?:#{1,6}\s|---+\s*$|\*\*[^*|]{2,60}\*\*\s*:?\s*$|```)")


def _righe_dell_equipaggiamento(testo: str) -> "list[tuple[int, str]]":
    """Le righe che elencano l'equipaggiamento: quella che comincia con «Equipaggiamento» (o «Gear»,
    «Possessions»…) e, se è un titolo o finisce lì, l'elenco o la tabella che la segue."""
    out, dentro = [], False
    for n, r in enumerate(testo.split("\n"), 1):
        if _TESTA_EQUIP.match(r) and not _RIGA_DI_STORIA.match(r):
            resto = _TESTA_EQUIP.sub("", r, count=1).strip(" *:#")
            dentro = len(resto) < 12 or r.lstrip().startswith("#")
            if not dentro:
                out.append((n, r))
        elif dentro:
            if _FINE_EQUIP.match(r):
                dentro = False
            elif r.strip() and not _RIGA_DI_STORIA.match(r):
                out.append((n, r))
        elif "·" in r and not _RIGA_DI_STORIA.match(r):
            out += [(n, m.group(2)) for m in _EQUIP_NELLA_RIGA.finditer(r)]
    return out


def _senza_la_copia(testo: str, oggetti: "list[tuple[int, tuple[str, int]]]") -> "list[tuple[int, tuple[str, int]]]":
    """Una scheda scrive l'equipaggiamento due volte, nel recinto `statblocco` e nella prosa sotto:
    è lo stesso equipaggiamento, e si conta una volta sola, dalla parte che ne riconosce di più."""
    nel_recinto, dentro = set(), False
    for n, r in enumerate(testo.split("\n"), 1):
        if r.lstrip().startswith("```"):
            dentro = not dentro
        elif dentro:
            nel_recinto.add(n)
    blocco = [o for o in oggetti if o[0] in nel_recinto]
    prosa = [o for o in oggetti if o[0] not in nel_recinto]
    if not blocco or not prosa:
        return oggetti
    return blocco if sum(o[1][1] for o in blocco) >= sum(o[1][1] for o in prosa) else prosa


_PREFISSI_OGGETTO = (("ring of ", "anell[oi]"), ("rod of ", "vergh?[ae]"), ("staff of ", "baston[ei]"))
_NUMERI_IT = {"un": 1, "una": 1, "uno": 1, "due": 2, "tre": 3, "quattro": 4, "cinque": 5, "sei": 6}
_QUANTI = r"(?:(\d+|un[ao]?|due|tre|quattro|cinque|sei)\s+)?"
_PREP = r"(?:di|del|dello|della|dei|degli|delle|dell['’]|of)\s*"


def _schema_del_nome(nome: str) -> str:
    """Il nome di un oggetto come espressione regolare: spazi liberi, la virgola del lessico facoltativa."""
    return r"\s+".join(re.escape(x) for x in nome.replace(",", " ").split()).replace("'", "['’]")


@lru_cache(maxsize=None)
def _oggetti_del_lessico(sistema: str) -> "tuple[tuple[re.Pattern, str], ...]":
    """(schema, chiave del prezzo senza «+N») dei nomi italiani e inglesi del lessico che hanno un
    prezzo nel plugin. Un anello, una verga o un bastone che il lessico chiama col solo effetto
    («Protezione») vuole davanti la parola dell'oggetto."""
    import lessico_regole as LR
    from dmcore import sistemi as S
    prezzi = S.dati(sistema, "creature.costruzione")["oggetti"]["prezzi"]
    basi = {re.sub(r"\s*\+\d+$", "", k) for k in prezzi}
    out = []
    for v in LR.tabella_35():
        if v["tipo"] != "oggetto magico":
            continue
        en = v["srd35"].lower().replace("’", "'").strip()
        # un nome di una parola sola vale solo se è quello inglese: «Ventaglio» (wind fan) in una
        # riga dell'equipaggiamento può essere un ventaglio qualunque
        nomi = [n for n in [v["it"], v["srd35"]] + (v.get("varianti") or "").split("|")
                if len(n) >= 6 and (" " in n.strip() or n == v["srd35"])]
        if en in basi:
            out += [(re.compile(rf"(?<!\w){_schema_del_nome(n)}(?!\w)", re.I), en) for n in nomi]
            continue
        for prefisso, parola in _PREFISSI_OGGETTO:
            if prefisso + en in basi:
                out += [(re.compile(rf"(?<!\w)(?:{parola}|{prefisso.split()[0]}s?)\s+{_PREP}{_schema_del_nome(n)}(?!\w)",
                                    re.I), prefisso + en) for n in nomi]
    return tuple(sorted(out, key=lambda x: -len(x[0].pattern)))


_MATERIALE = r"mithr[ai]l|adamantin[eoa]|adamantio"
_PERFETTA = r"perfett[oaie]|masterwork|mwk"
_MATERIALE_DOPO = re.compile(rf"\s*(?:(?:di|in|d['’])\s*)?(?<!\w)({_MATERIALE})(?!\w)", re.I)
_MATERIALE_PRIMA = re.compile(rf"(?<!\w)({_MATERIALE})\s+$", re.I)


@lru_cache(maxsize=None)
def _bastoni_del_lessico(sistema: str) -> "dict[str, str]":
    """Nome italiano o inglese dell'effetto («fuoco», «fire») → chiave del prezzo («staff of fire»).
    La parola «bastone» davanti la chiede chi cerca: qui un nome corto non è un rischio."""
    import lessico_regole as LR
    from dmcore import sistemi as S
    prezzi = S.dati(sistema, "creature.costruzione")["oggetti"]["prezzi"]
    out = {k[len("staff of "):]: k for k in prezzi if k.startswith("staff of ")}
    for v in LR.tabella_35():
        chiave = "staff of " + v["srd35"].lower().strip()
        if v["tipo"] == "oggetto magico" and chiave in prezzi:
            for n in [v["it"]] + (v.get("varianti") or "").split("|"):
                if n.strip():
                    out.setdefault(n.strip().lower(), chiave)
    return out


@lru_cache(maxsize=None)
def _capacita_del_lessico(sistema: str) -> "dict[str, tuple[tuple[re.Pattern, dict], ...]]":
    """Per armi e armature, (schema, {bonus} o {mo}) delle capacità speciali coi nomi del lessico.
    L'ultima vocale è libera: «affilata» e «affilato» sono la stessa capacità."""
    import lessico_regole as LR
    from dmcore import sistemi as S
    cap = S.dati(sistema, "creature.costruzione")["oggetti"].get("capacita") or {}
    nomi: dict[str, set[str]] = {}
    for v in LR.tabella_35():
        if v["tipo"] in ("oggetto magico", "proprietà magica"):
            en = re.sub(r"\s*\((?:ex|su|sp)\)$", "", v["srd35"].lower().replace("’", "'").strip())
            nomi.setdefault(en, {en}).update(n.lower() for n in [v["it"]] + (v.get("varianti") or "").split("|") if n)
    out = {}
    for che, voci in cap.items():
        schemi = []
        for en, valore in voci.items():
            for n in nomi.get(en, {en}):
                s = _schema_del_nome(n)
                s = re.sub(r"[aoei]$", "[aoei]", s) if n != en else s
                schemi.append((re.compile(rf"(?<!\w){s}(?!\w)", re.I), valore, en))
        out[che] = tuple(sorted(schemi, key=lambda x: -len(x[0].pattern)))
    return out


def _oggetti_col_prezzo(riga: str, d: dict, sistema: str) -> "list[tuple[str, int]]":
    """Gli oggetti della riga che hanno un prezzo certo: quelli di `[[oggetti.nomi]]` e del lessico,
    armature, scudi e armi «+N» con le capacità speciali scritte accanto, pozioni e pergamene di
    un incantesimo, bacchette con le cariche scritte. Ogni tratto della riga conta una volta."""
    from dmcore import classe_armatura as CA
    from dmcore import sistemi as S
    trovati, presi = [], []

    def libero(a: int, b: int) -> bool:
        return all(b <= x or a >= y for x, y in presi)

    def quanti(parola: "str | None") -> int:
        return 1 if not parola else int(parola) if parola.isdigit() else _NUMERI_IT.get(parola.lower(), 1)

    for voce in d["nomi"]:
        for m in re.finditer(voce["schema"], riga, re.I):
            nome = voce["nome"].replace("N", m.group(1)) if "N" in voce["nome"] else voce["nome"]
            if nome in d["prezzi"] and libero(*m.span()):
                presi.append(m.span())
                trovati.append((nome, d["prezzi"][nome]))
    # armature, scudi e armi: potenziamento più le capacità speciali del tratto fino alla virgola
    armature, scudi = CA.tabelle(sistema)
    armi = [n for a in S.dati(sistema, "creature.armi").get("armi", []) for n in a["nomi"]]
    capacita = _capacita_del_lessico(sistema)
    categorie = {(v["ca"], v["des_max"]): v["categoria"]
                 for v in S.dati(sistema, "creature.costruzione").get("movimento", {}).get("armature", {}).values()}

    comuni, perfetta = d.get("comuni") or {}, d.get("perfetta") or {}
    inglesi = {(v["ca"], v["des_max"]): k
               for k, v in S.dati(sistema, "creature.costruzione").get("movimento", {}).get("armature", {}).items()}
    prezzo_arma = {n: comuni.get("armi", {}).get(re.sub(r"\s*\(\d+\)$", "", a["nome"].lower()), 0)
                   for a in S.dati(sistema, "creature.armi").get("armi", []) for n in a["nomi"]}

    def base(nome: str, che: str, acciaio: bool = False) -> int:
        """Il prezzo dell'oggetto comune: l'arma di taglia Media, l'armatura, lo scudo meno caro col suo bonus."""
        if che == "arma":
            return 0 if nome in scudi or nome in armature else prezzo_arma.get(nome, 0)
        if nome in scudi:
            return comuni.get("scudi_acciaio" if acciaio else "scudi", {}).get(str(scudi[nome][0]), 0)
        return comuni.get("armature", {}).get(inglesi.get(armature.get(nome), ""), 0)

    def per_la_forza(nome: str, dopo: str) -> "tuple[int, str]":
        """Quanto costa in più l'arco composito fatto per una Forza scritta accanto: «(For +1)», «(+2 Str)»."""
        if "composit" not in nome.lower():
            return 0, ""
        m = _FORZA_DELL_ARCO.match(dopo)
        punti = int(m.group(1) or m.group(2)) if m else 0
        che_arco = "longbow" if re.search(r"lung|long", nome, re.I) else "shortbow"
        return punti * (comuni.get("arco_forza") or {}).get(che_arco, 0), f" (For +{punti})" if punti else ""

    def in_piu(materiale: "str | None", nome: str, che: str) -> "tuple[int, str]":
        """Quanto costa in più l'oggetto di adamantio o di mithral, se la tabella ha la sua categoria."""
        if not materiale:
            return 0, ""
        chiave = "mithral" if materiale.lower().startswith("mith") else "adamantine"
        if che == "arma" and (nome in scudi or nome in armature):
            return 0, ""                                # uno scudo fra le armi: la tabella non lo prezza
        categoria = "arma" if che == "arma" else "scudo" if nome in scudi else categorie.get(armature.get(nome))
        mo = (d.get("materiali") or {}).get(chiave, {}).get(categoria, 0)
        return mo, f" di {chiave.replace('adamantine', 'adamantio')}" if mo else ""
    for nomi, tabella, che in ((list(armature) + list(scudi), d["potenziamento"]["armatura"], "armatura"),
                               (armi, d["potenziamento"]["arma"], "arma")):
        for nome in sorted(set(nomi), key=len, reverse=True):
            if che == "arma" and any(re.fullmatch(s, nome, re.I) for s in _AMMO.values()):
                continue                                # proiettili: il potenziamento vale per 50, più sotto
            # «spada lunga infuocata +1 …» oppure, all'inglese, «+1 flaming longsword»; un'arma anche
            # al plurale («due spade corte +1», «+1 daggers (2)»)
            s = "|".join(re.escape(x) for x in dict.fromkeys((nome, _plurale(nome), nome + "s"))) if che == "arma" \
                else re.escape(nome)
            for m in re.finditer(rf"(?<!\w)(?:{s})(?!\w)((?:\s+[^\W\d]+(?:['’][^\W\d]+)?){{0,3}})\s*\+(\d+)(?!\d)([^,;|()]*)"
                                 rf"|(?<![\w+])\+(\d+)\s+((?:[^\W\d]+\s+){{0,3}}?)(?:{s})(?!\w)", riga, re.I):
                n = int(m.group(2) or m.group(4))
                if not (1 <= n <= len(tabella) and libero(*m.span())) or _DENTRO_POZIONE.search(riga[:m.start()]):
                    continue                            # «pozione di scudo della fede +2» non è uno scudo
                # quanti pezzi: il numero davanti («due spade corte +1») o fra parentesi dopo («… (2)»)
                prima_ = re.search(rf"(?<!\w)(\d+|un[ao]?|due|tre|quattro|cinque|sei)\s+$", riga[:m.start()], re.I)
                dopo_ = re.match(r"\s*\((\d+)\)", riga[m.end():])
                pezzi = int(dopo_.group(1)) if dopo_ else quanti(prima_.group(1)) if prima_ else 1
                acciaio = nome in scudi and bool(_ACCIAIO.search(m.group(0)) or _ACCIAIO.match(riga[m.end():]))
                # una capacità conta solo se sta attaccata al nome o al bonus («spadone sacrilego +2»,
                # «spada lunga +1 infuocata e affilata»): più in là può essere un nome proprio
                bonus, mo, dette = 0, 0, []
                # il materiale conta come le capacità: attaccato al nome o al bonus, prima o dopo
                tratti = [m.group(1), m.group(3)] if m.group(2) else [m.group(5), ""]
                materiale = None
                for i, tratto in enumerate(tratti):
                    mm = _MATERIALE_DOPO.match(tratto) if i else _MATERIALE_DOPO.search(tratto)
                    if mm and not materiale:
                        materiale, tratti[i] = mm.group(1), tratto[:mm.start()] + tratto[mm.end():]
                prima = _MATERIALE_PRIMA.search(riga[:m.start()])
                materiale = materiale or (prima.group(1) if prima else None)
                for tratto in tratti:
                    resto = tratto
                    while True:
                        resto = re.sub(r"^\s*(?:e\s+|and\s+)?", "", resto)
                        c = next(((s.match(resto), v, en) for s, v, en in capacita.get(che, ()) if s.match(resto)), None)
                        if c is None:
                            break
                        resto = resto[c[0].end():]
                        bonus += c[1].get("bonus", 0)
                        mo += c[1].get("mo", 0)
                        dette.append(c[2])
                if n + bonus > len(tabella):
                    bonus, mo, dette = 0, 0, []     # oltre la tabella: resta il solo potenziamento
                piu, detto = in_piu(materiale, nome, che)
                presi.append(m.span())
                # un oggetto magico è di fattura perfetta: prezzo comune, fattura, potenziamento. Il mithral
                # e l'adamantio hanno la fattura già nel loro prezzo
                fattura = 0 if piu else perfetta.get(che, 0) if base(nome, che) else 0
                arco, per_forza = per_la_forza(nome, riga[m.end():])
                trovati.append((f"{f'{pezzi} × ' if pezzi > 1 else ''}{nome} +{n}{detto}"
                                f"{''.join(' ' + x for x in dette)}{_D_ACCIAIO if acciaio and 'steel' not in nome else ''}"
                                f"{per_forza} ({che})",
                                (tabella[n + bonus - 1] + mo + piu + base(nome, che, acciaio) + fattura + arco) * pezzi))
    # lo stesso senza il «+N» dopo il nome: «mithral chainmail», «+1 mithral full plate», «ascia di adamantio»
    for nomi, tabella, che in ((list(armature) + list(scudi), d["potenziamento"]["armatura"], "armatura"),
                               (armi, d["potenziamento"]["arma"], "arma")):
        for nome in sorted(set(nomi), key=len, reverse=True):
            for m in re.finditer(rf"(?:\+(\d+)\s+)?(?<!\w)({_MATERIALE})\s+{re.escape(nome)}(?!\w)"
                                 rf"|(?<!\w){re.escape(nome)}\s+(?:di|in|d['’])\s*({_MATERIALE})(?!\w)", riga, re.I):
                piu, detto = in_piu(m.group(2) or m.group(3), nome, che)
                n = int(m.group(1) or 0)
                if not piu or n > len(tabella) or not libero(*m.span()):
                    continue
                presi.append(m.span())
                trovati.append((f"{nome}{f' +{n}' if n else ''}{detto} ({che})",
                                piu + base(nome, che) + (tabella[n - 1] if n else 0)))
    # pozioni e pergamene di un incantesimo, bacchette con le cariche scritte
    incantesimi = _incantesimi_it()
    for parole, prefisso, tabella in ((r"pozion[ei]|oli[oi]|potions?|oils?", "potion of ", d["prezzi"]),
                                      (r"pergamen[ae]|scrolls?", "", d.get("pergamene", {})),
                                      (r"bacchett[ae]|wands?", "wand of ", d["prezzi"])):
        for m in re.finditer(rf"(?<!\w){_QUANTI}(?:{parole})\s+{_PREP}[*_]*([^*_,;|()×]+?)[*_]*\s*"
                             rf"(?:[×x]\s*(\d+)\s*)?(?:\((\d+)\s+(?:cariche|charges)\)|\((\d+)\)|\(|[,;|.]|$)", riga, re.I):
            import lessico_regole as LR
            detto = m.group(2).strip()
            forza = re.search(r"\s*(\+\d)$", detto)                # «pozione di scudo della fede +2»
            detto = detto[:forza.start()] if forza else detto
            en = incantesimi.get(LR.norma(detto), detto).lower().replace("’", "'")
            # più voci per lo stesso incantesimo (livello dell'incantatore diverso): vale la meno cara
            # e più voci per la stessa pozione con la forza nel nome («barkskin +2», «protection from
            # arrows 10/magic»): anche lì la meno cara
            chiavi = sorted((k for k in tabella if k == prefisso + en
                             or re.match(rf"{re.escape(prefisso + en)} [(+\d]", k)), key=lambda k: tabella[k])
            if forza:
                chiavi = [k for k in chiavi if f" {forza.group(1)} " in k]
            if not chiavi or not libero(*m.span()):
                continue
            if prefisso == "wand of ":
                if not m.group(4):
                    continue
                mo, n = tabella[chiavi[0]] * min(int(m.group(4)), 50) // 50, 1
            else:
                mo, n = tabella[chiavi[0]], quanti(m.group(1)) * int(m.group(3) or m.group(5) or 1)
            presi.append(m.span())
            trovati.append((f"{n} × {chiavi[0]}" if n > 1 else chiavi[0], mo * n))
    # bastoni: solo con le cariche scritte, in proporzione alle 50 di un bastone nuovo
    for m in re.finditer(rf"(?<!\w)(?:baston[ei]|staffs?)\s+{_PREP}[*_]*([^*_,;|()]+?)[*_]*\s*"
                         rf"\([^()]*?(\d+)\s+(?:cariche|charges)\)", riga, re.I):
        chiave = _bastoni_del_lessico(sistema).get(re.sub(r"\s+", " ", m.group(1).strip().lower()))
        if chiave and libero(*m.span()):
            presi.append(m.span())
            trovati.append((f"{chiave} ({m.group(2)} cariche)", d["prezzi"][chiave] * min(int(m.group(2)), 50) // 50))
    # gli altri oggetti che il lessico nomina
    for schema, chiave in _oggetti_del_lessico(sistema):
        for m in schema.finditer(riga):
            piu = re.match(r"\s*\+(\d+)", riga[m.end():])
            nome = f"{chiave} +{piu.group(1)}" if piu and f"{chiave} +{piu.group(1)}" in d["prezzi"] else chiave
            if nome in d["prezzi"] and libero(*m.span()):
                presi.append(m.span())
                trovati.append((nome, d["prezzi"][nome]))
    # armi, armature e scudi comuni, con la fattura perfetta se sta scritta accanto. Un nome corto
    # («pelle», «rete») conta solo se è di fattura perfetta: da solo può essere un'altra cosa
    for nomi, che in ((list(armature) + list(scudi), "armatura"), (armi, "arma")):
        for nome in sorted(set(nomi), key=len, reverse=True):
            mo = base(nome, che)
            if mo < 1 or any(re.fullmatch(s, nome, re.I) for s in _AMMO.values()):
                continue                                # i proiettili si contano più sotto, col loro numero
            for m in re.finditer(rf"(?<!\w)(?:({_PERFETTA})\s+)?{re.escape(nome)}(?!\w)"
                                 rf"(?:\s+(?:[^\W\d]+\s+){{0,2}}?(?:di\s+fattura\s+)?({_PERFETTA})(?!\w))?", riga, re.I):
                fine = bool(m.group(1) or m.group(2))
                if (len(nome) < 6 and not fine) or not libero(*m.span()) or _DENTRO_POZIONE.search(riga[:m.start()]):
                    continue
                acciaio = nome in scudi and bool(_ACCIAIO.search(m.group(0)) or _ACCIAIO.match(riga[m.end():]))
                presi.append(m.span())
                arco, per_forza = per_la_forza(nome, riga[m.end():])
                trovati.append((f"{nome}{' perfetta' if fine else ''}{_D_ACCIAIO if acciaio and 'steel' not in nome else ''}"
                                f"{per_forza} ({che})",
                                base(nome, che, acciaio) + (perfetta.get(che, 0) if fine else 0) + arco))
    # proiettili magici: il prezzo del potenziamento è per 50 (SRD, nota a «Table: Weapons»), più la
    # fattura perfetta di ognuno e il prezzo comune; «+1 frost bolts (6)», «5 frecce infuocate +1»
    ammo = comuni.get("ammo") or {}
    for chiave, s in _AMMO.items():
        per = ammo.get(chiave)
        if not per:
            continue
        for m in re.finditer(rf"(?<!\w){_QUANTI}(?:\+(\d)\s+((?:[\w'’-]+\s+){{0,2}}?)(?:{s})|(?:{s})((?:\s+[^\W\d]+){{0,2}}?)\s*\+(\d))"
                             rf"(?!\w)\s*(?:\((\d+)\))?", riga, re.I):
            n, tratto = int(m.group(2) or m.group(5)), (m.group(3) or m.group(4) or "")
            quante = int(m.group(6)) if m.group(6) else quanti(m.group(1)) if m.group(1) else 0
            if not quante or not libero(*m.span()):
                continue                                # senza il numero dei proiettili il prezzo non c'è
            # «dwarf-bane»: la capacità è bane, il nemico scelto non cambia il prezzo
            bonus, mo, dette, resto = 0, 0, [], re.sub(r"[\w'’]+-bane\b", "bane", tratto, flags=re.I)
            while True:
                resto = re.sub(r"^\s*(?:e\s+|and\s+)?", "", resto)
                c = next(((x.match(resto), v, en) for x, v, en in capacita.get("arma", ()) if x.match(resto)), None)
                if c is None:
                    break
                resto, bonus, mo = resto[c[0].end():], bonus + c[1].get("bonus", 0), mo + c[1].get("mo", 0)
                dette.append(c[2])
            if resto.strip() or n + bonus > len(d["potenziamento"]["arma"]):
                continue                                # una parola che il conto non conosce: non si prezza
            presi.append(m.span())
            l_uno = (d["potenziamento"]["arma"][n + bonus - 1] + mo) / 50 + perfetta.get("proiettile", 0) \
                + comuni["armi"].get(chiave, 0) / per
            trovati.append((f"{quante} × {chiave} +{n}{''.join(' ' + x for x in dette)}", int(l_uno * quante)))

    def voce_intera(schema: str):
        """Lo schema quando è tutta la voce dell'elenco (fra virgole), col numero davanti o fra parentesi."""
        return re.finditer(rf"(?:^|[,;:])\s*{_QUANTI}(?:({_PERFETTA})\s+)?{schema}(?:\s+({_PERFETTA}))?"
                           rf"\s*(?:\((\d+)\)|[×x]\s*(\d+))?\s*(?=$|[,;.])", riga, re.I)

    # proiettili comuni che sono tutta la voce: «arrows (20)», «10 quadrelli perfetti»
    for chiave, s in _AMMO.items():
        for m in voce_intera(rf"(?:{s})") if ammo.get(chiave) else ():
            if not libero(*m.span()):
                continue
            n = int(m.group(4) or m.group(5) or 0) or quanti(m.group(1))
            fine = bool(m.group(2) or m.group(3))
            uno = comuni["armi"].get(chiave, 0) / ammo[chiave] + (perfetta.get("proiettile", 0) if fine else 0)
            presi.append(m.span())
            trovati.append((f"{n} × {chiave}{' perfetti' if fine else ''}", int(uno * n)))
    # un'arma comune che è tutta la voce: anche col nome corto, al plurale, a più pezzi, e a 0 mo
    for nome in sorted(set(armi), key=len, reverse=True):
        if nome not in prezzo_arma or nome in scudi or nome in armature:
            continue
        for m in voce_intera(rf"{re.escape(nome)}(?:e?s)?"):
            if not libero(*m.span()):
                continue
            n = int(m.group(4) or m.group(5) or 0) or quanti(m.group(1))
            fine = bool(m.group(2) or m.group(3))
            uno = prezzo_arma[nome] + (perfetta.get("arma", 0) if fine else 0)
            presi.append(m.span())
            trovati.append((f"{f'{n} × ' if n > 1 else ''}{nome}{' perfetta' if fine else ''} (arma)", int(uno * n)))
    # le merci dell'SRD (attrezzatura, sostanze alchemiche, attrezzi, cavalcature): un nome di più
    # parole vale dovunque nella riga, uno di una parola sola quando è tutta la voce
    for schema, chiave, sciolto in _merci_del_lessico(sistema):
        for m in (re.finditer(rf"(?<!\w){_QUANTI}(){schema}()\s*(?:\((\d+)\)|[×x]\s*(\d+))?", riga, re.I)
                  if sciolto else voce_intera(schema)):
            if not libero(*m.span()):
                continue
            n = int(m.group(4) or m.group(5) or 0) or quanti(m.group(1))
            presi.append(m.span())
            trovati.append((f"{f'{n} × ' if n > 1 else ''}{chiave}", comuni["merci"][chiave] * n))
    return trovati


#: ciò che sta davanti a un nome dentro una pozione, una pergamena o una bacchetta («pozione di scudo della fede»)
_DENTRO_POZIONE = re.compile(r"(?<!\w)(?:pozion[ei]|oli[oi]|potions?|oils?|pergamen[ae]|scrolls?|bacchett[ae]|wands?)\s+"
                             r"(?:di|del|dello|della|dei|degli|delle|dell['’]|of)\s*[^,;|()]*$", re.I)
#: la Forza per cui è fatto un arco composito, scritta fra parentesi subito dopo: «(For +1)», «(+2 Str)»
_FORZA_DELL_ARCO = re.compile(r"\s*\(\s*(?:\+(\d)\s*(?:For|Str)\w*|(?:For|Str)\w*\s*\+(\d))\s*\)", re.I)
#: lo scudo d'acciaio costa più di quello di legno (SRD, «Table: Armor and Shields»)
_ACCIAIO = re.compile(r"\s*(?:d['’]\s*|di\s+|in\s+)?(?<!\w)(?:acciaio|metallo|steel|metal)(?!\w)", re.I)
_D_ACCIAIO = " d'acciaio"
_NON_PLURALE = frozenset({"da", "di", "a", "del", "della", "dello", "dei", "con", "in", "e", "ad"})


def _plurale(nome: str) -> str:
    """Il plurale italiano del nome di un'arma, fino alla prima preposizione («spada corta» →
    «spade corte», «ascia da battaglia» → «asce da battaglia»). Un nome inglese resta com'è."""
    fuori, fermo = [], False
    for p in nome.split(" "):
        fermo = fermo or p in _NON_PLURALE
        if not fermo:
            for a, b in (("cia", "ce"), ("gia", "ge"), ("ca", "che"), ("ga", "ghe"), ("co", "chi"), ("go", "ghi"),
                         ("io", "i"), ("a", "e"), ("o", "i"), ("e", "i")):
                if p.endswith(a):
                    p = p[:-len(a)] + b
                    break
        fuori.append(p)
    return " ".join(fuori)


#: come una scheda scrive i proiettili di `[oggetti.comuni.ammo]` (la chiave è quella di «Table: Weapons»)
_AMMO = {"arrows": r"arrows?|frecc(?:ia|e)", "bolts": r"(?:crossbow\s+)?bolts?|quadrell[oi]",
         "bullets, sling": r"sling\s+bullets?|proiettil[ei]\s+da\s+fionda", "shuriken": r"shuriken"}


@lru_cache(maxsize=None)
def _merci_del_lessico(sistema: str) -> "tuple[tuple[str, str, bool], ...]":
    """(schema, chiave del prezzo, vale dovunque) delle merci di `[oggetti.comuni.merci]`: il nome
    dell'SRD nei due ordini («holy symbol, wooden», «wooden holy symbol»), al plurale, con la
    fattura perfetta scritta in tre modi, e i nomi italiani del lessico (`equipaggiamento`)."""
    import lessico_regole as LR
    from dmcore import sistemi as S
    merci = (S.dati(sistema, "creature.costruzione").get("oggetti", {}).get("comuni") or {}).get("merci") or {}
    italiani: dict[str, list[str]] = {}
    for v in LR.tabella_35():
        if v["tipo"] == "equipaggiamento":
            en = re.sub(r"\s*\([^)]*\)", "", v["srd35"]).lower().replace("’", "'").strip()
            italiani.setdefault(en, []).extend(
                re.sub(r"\s*\([^)]*\)", "", n).strip() for n in [v["it"]] + (v.get("varianti") or "").split("|") if n)
    out = []
    for chiave in merci:
        testa, _, coda = chiave.partition(", ")
        forme = {chiave}
        if coda and " or " not in chiave and not re.search(r"\d", chiave):
            forme |= {f"{coda} {testa}", f"{testa} {coda}"}
        forme |= set(italiani.get(chiave, []))
        for f in forme:
            s = re.escape(f).replace("\\ ", r"\s+").replace("'", "['’]")
            s = re.sub(r"masterwork", f"(?:{_PERFETTA})", s)
            # SRD, «Holy Symbol»: il simbolo sacrilego è come quello sacro
            s = (s.replace("holy", "(?:un)?holy") if "symbol" in f else s) + r"(?:e?s)?"
            out.append((s + r"(?!\w)", chiave, " " in f.strip() and len(f) >= 8))
    return tuple(sorted(out, key=lambda x: -len(x[0])))


_MODELLO = re.compile(r"half[- ]|mezzo?[- ]?(?:drag|immond|celest)|vampir|lich\b|licantrop|lycanthrop|\bwere|mannar|"
                      r"fantasma|ghost|scheletr|skelet|zombi|celestial|fiendish|immondo|template|modello|archetip", re.I)


def _tipo_en(tipo: str) -> str:
    tipo = tipo.lower()
    for it, en in _TIPI_IT.items():
        tipo = tipo.replace(it, en)
    return tipo


#: La riga con cui il DM dichiara che l'equipaggiamento supera la tabella per scelta sua
_SOPRA_LA_TABELLA = re.compile(r"^>?\s*equipaggiamento (?:sopra|oltre) la tabella[^\n]*\b(?:DM|ADR-\d+)\b", re.I | re.M)


def ricchezza(p: Path) -> "tuple[list[dict], list[dict]]":
    """Il valore dell'equipaggiamento contro quello di un PNG del suo livello (ADR-0126, lotto 8).

    Si sommano solo gli oggetti dal prezzo certo (oggetti con un nome del
    lessico, armi e armature «+N» con le capacità speciali attaccate, pozioni,
    pergamene, bacchette con le cariche scritte), quindi la somma è un minimo:
    se il minimo supera il valore della tabella dei PNG per il livello, la
    scheda ha più equipaggiamento di quello che il suo GS conta. Il livello è
    quello effettivo: dadi vita più il modificatore di livello della creatura
    base, o della razza senza dadi vita razziali (`[mdl]`: hobgoblin, drow,
    orco…); se né razza né base si conoscono, o la scheda nomina un modello,
    uno scarto è un non verificabile. Sotto la tabella non si dice niente.
    Una creatura base che non avanza per classe («Advancement» dell'SRD) e
    senza livelli di classe ha un tesoro, non l'equipaggiamento di un PNG
    (SRD, «Improving Monsters»): lo scarto è un non verificabile
    `equipaggiamento.da_png` e la tabella non la giudica. Una riga
    «Equipaggiamento sopra la tabella: … DM …» dichiara lo scarto come scelta
    del DM, e la verifica tace, anche se un modello nel titolo non lascia
    leggere il livello effettivo."""
    return _scheda_per_scheda(p, _ricchezza_di_una_scheda)


#: le classi da PNG del PRD (Core, «NPC Classes»): per chi ha solo queste vale la colonna «PNG base» della Tabella 14-9
_CLASSI_DA_PNG = {"adept", "aristocrat", "commoner", "expert", "warrior"}


def _oggetti_pf1e(png: dict, prd: "dict | None", scheda) -> dict:
    """I dati di `oggetti` come li ha il 3.5, per il PF1e (R-216): la Tabella 14-9 e i prezzi del PRD.

    La colonna è «PNG base» se tutte le classi della scheda sono da PNG, altrimenti «eroico» (la più alta, che
    non dà falsi rossi). Ciò che il PRD non prezza in una tabella sola (scudi, materiali, pergamene, archi
    compositi) non entra nel conto: la somma resta un minimo. Nomi e tabelle delle armi del Core sono quelli del 3.5."""
    from dmcore import sistemi as S
    if not prd or "base" not in png.get("png", png):
        return {}
    tab = png.get("png", png)
    classi = L.livelli_di_classe(scheda)
    solo_png = bool(classi) and set(classi) <= _CLASSI_DA_PNG
    d35 = S.dati("dnd35", "creature.costruzione")["oggetti"]
    pot = prd.get("potenziamento") or {}
    return {
        "png": {"per_livello": tab["base"] if solo_png else tab["eroico"]},
        "nomi": d35["nomi"],
        "prezzi": {k: v["mo"] for k, v in (prd.get("prezzi") or {}).items() if isinstance(v, dict) and "mo" in v},
        "comuni": {"armi": (prd.get("comuni") or {}).get("armi", {}), "armature": (prd.get("comuni") or {}).get("armature", {})},
        "potenziamento": {
            "arma": [pot[f"arma +{n}"] for n in range(1, 11) if f"arma +{n}" in pot],
            "armatura": [pot[k] for n in range(1, 11) for k in (f"armatura o scudo +{n} armor", f"armatura o scudo +{n} armor/shield") if k in pot],
        },
        "capacita": prd.get("capacita") or {},
        "perfetta": d35.get("perfetta") or {},
    }


def _ricchezza_di_una_scheda(p: Path, testo: str, riga0: int, dal_nome: str) -> "tuple[list[dict], list[dict]]":
    """Il giudizio di `ricchezza` su una scheda sola: `testo` è il file o il pezzo
    di un master, `riga0` le righe che lo precedono nel file, `dal_nome` le
    parole del nome del file che aiutano a riconoscere la razza (vuote in un
    master, dove il nome del file non dice di chi è la scheda)."""
    import conformita_statblocchi as C
    from dmcore import sistemi as S
    s = L.leggi_testo(testo, p)
    if s is None:
        return [], []
    sistema = VT.sistema_di(p, s.testo)
    try:
        d = S.dati(sistema, "creature.costruzione").get("oggetti")
        gradi = S.dati(sistema, "creature.gradi")
    except S.ErroreSistemi:
        return [], []
    tavole = sistema
    if d and "per_livello" not in d.get("png", {}):
        # PF1e: la Tabella 14-9 ha due colonne e i prezzi vengono dal PRD (R-216)
        d = _oggetti_pf1e(d, S.dati(sistema, "creature.costruzione").get("prezzi_prd"), s)
        tavole = "dnd35"        # armi e armature del Core: stesse tabelle e stessi nomi italiani dell'SRD 3.5
        if not gradi.get("razze_nomi"):
            # le sette razze del Core hanno modificatore di livello 0 anche nel PRD; le altre restano non verificabili
            gradi = {**gradi, "razze_nomi": S.dati("dnd35", "creature.gradi").get("razze_nomi") or {}}
    if not d or "per_livello" not in d.get("png", {}):
        return [], []
    with contextlib.redirect_stderr(io.StringIO()):
        blocchi = list(C._recinti_del_master(s.testo))
    if len(blocchi) > 1:
        return [], []
    righe = _righe_dell_equipaggiamento(s.testo)
    oggetti = _senza_la_copia(s.testo, [(n, o) for n, r in righe for o in _oggetti_col_prezzo(r, d, tavole)])
    # una classe che la lettura dei dadi non conosce («Diviner 5») manca dai gruppi: valgono i dadi vita dichiarati
    dadi_vita = max(sum(g.n for g in s.gruppi), L.dv_totali(s.testo) or 0)
    if not oggetti or not dadi_vita:
        return [], []
    totale = sum(o[1] for _, o in oggetti)
    tabella = d["png"]["per_livello"]
    base = {"file": VT_rel(p), "riga": oggetti[0][0] + riga0, "verifica": "ricchezza", "fonte": sistema,
            "regola": "equipaggiamento.valore"}
    elenco = ", ".join(f"{nome} {mo}" for _, (nome, mo) in oggetti)
    if totale <= tabella[min(dadi_vita, len(tabella)) - 1]:
        return [], []
    dove = " ".join((s.tipo or "", s.testo.split("\n", 1)[0], dal_nome))
    mdl = 0 if _razza_srd(dove, gradi) else None
    if mdl is None:
        # una razza senza dadi vita razziali (hobgoblin, drow, orco…): il suo modificatore di livello
        senza_dv = S.dati(sistema, "creature.costruzione").get("mdl") or {"razze": {}, "nomi": {}}
        sua = _razza_senza_dv(senza_dv, dove, s.tipo or "")
        if sua:
            mdl = senza_dv["razze"][sua]["mdl"]
    if mdl is None and blocchi:
        trovata = _base_del_blocco(s.testo, blocchi[0]["sb"], True, sistema)
        if trovata and trovata[1].get("avanza") != "classe" and not L.livelli_di_classe(s):
            # SRD, «Improving Monsters»: l'equipaggiamento di un PNG spetta solo a chi avanza per classe
            return [], [dict(base, regola="equipaggiamento.da_png",
                             testo=f"equipaggiamento per almeno {totale} mo ({elenco}), ma «{trovata[0]}» non avanza "
                                   f"per classe e la scheda non ha livelli di classe: per l'SRD («Improving "
                                   f"Monsters») ha un tesoro, non l'equipaggiamento di un PNG, e la Tabella 4-23 "
                                   f"non la giudica")]
        if trovata and isinstance(trovata[1].get("mdl"), int):
            mdl = trovata[1]["mdl"]
    if mdl is None and _SOPRA_LA_TABELLA.search(s.testo):
        # il DM ha dichiarato lo scarto: se il modello nel titolo impedisce di leggere il livello effettivo,
        # la dichiarazione basta (card 11/12/2026, Vreek: orco avanzato, il modificatore di livello è 0)
        return [], []
    if mdl is None:
        return [], [dict(base, testo=f"equipaggiamento per almeno {totale} mo ({elenco}) contro i "
                                     f"{tabella[min(dadi_vita, len(tabella)) - 1]} mo di un PNG di {dadi_vita} dadi "
                                     f"vita, ma il modificatore di livello della razza non si conosce")]
    livello = dadi_vita + mdl
    if livello > len(tabella):
        return [], [dict(base, testo=f"livello effettivo {livello}: la tabella dei PNG si ferma al {len(tabella)}°")]
    limite = tabella[livello - 1]
    if totale <= limite or _SOPRA_LA_TABELLA.search(s.testo):
        return [], []
    return [dict(base, atteso=f"al più {limite} mo", ha=f"almeno {totale} mo",
                 testo=f"equipaggiamento per almeno {totale} mo ({elenco}) contro i {limite} mo di un PNG di "
                       f"livello effettivo {livello} ({'PRD PF1e, Tabella 14-9' if sistema == 'pf1e' else 'DMG 3.5, Tabella 4-23'}): l'equipaggiamento in più va "
                       f"dichiarato e conta nel GS")], []


#: «Psion 4», «Psychic Warrior 5», «Psion di 5° livello», «Psion (livello 5)»: la classe psionica col suo livello
_PSIONICA = re.compile(r"(?<![\w'’-])(Psion|Psionico|Wilder|Psychic Warrior|Guerrier[oa] Psichic[oa])"
                       r"(?:\s+(\d{1,2})\b|\s+di\s+(\d{1,2})\s*[°º]?\s*(?:livello)?|\s*\(\s*(?:livello|lv\.?|level)\s*(\d{1,2})\s*\))", re.I)
#: i punti potere scritti: «punti potere 25», «Punti Potere (PP): 99», «punti potere al giorno: 99», «Power Points/Day: 99», «PP: 37»
_PUNTI_POTERE = re.compile(r"(?:(?:punti potere|power points)(?:\s*\(PP\))?(?:\s*(?:al giorno|totali|/\s*(?:day|giorno)|per day))?|(?<![\w])PP(?:\s*/\s*(?:day|giorno))?)"
                           r"\s*:?\**\s*(\d{1,3})\b", re.I)
#: le classi di prestigio che manifestano: con una di loro nel file il livello di manifestatore non è quello della classe base
_PSIONICA_DI_PRESTIGIO = re.compile(r"Cerebremancer|Elocat(?:er|or)|Metamind|Psion Uncarnate|Psionic Fist|Pyrokineticist|"
                                    r"Thrallherd|War Mind|Soulknife|Psychic Theurge|Ebon Saint|Ectopic Adept|"
                                    r"Flayerspawn Psychic|Illumine Soul|Anarchic Initiate|Psychic Assassin|Cosmic Descryer|"
                                    r"Divine Oracle|Lurk|Psionic Sage", re.I)
#: ciò che dà punti potere oltre alla tabella e alla caratteristica: talento, razza, oggetto (SRD psionico: Psionic Talent
#: +2, Elan, Duergar, Half-giant, Maenad, Skin of the Psion). La scheda che li ha non si giudica: il conto non si chiude
_PUNTI_IN_PIU = re.compile(r"Psionic Talent|Dote Psionica|Talento Psionico|\bElan\b|\bDuergar|Half-giant|Mezzo-gigante|"
                           r"Maenad|Skin of the Psion|Pelle dello Psion|Psicorona|Psicrown|Cognizance Crystal", re.I)
_CAR_PSIONICA = {"Int": r"Int", "Sag": r"(?:Sag|Wis)", "Car": r"(?:Car|Cha)"}
_SEPARATORE = re.compile(r"\s*(?:---+|\*\*\*+|___+)\s*$")
_VECCHIO = re.compile(r"^\s*[-*>]*\s*(?:era|was)\s*:", re.I)


def _in_blocco_era(righe: "list[str]", j: int) -> bool:
    """La riga sta dentro un elenco «- era: …» (numeri di una versione vecchia)."""
    if _VECCHIO.match(righe[j]):
        return True
    rientro = len(righe[j]) - len(righe[j].lstrip())
    for k in range(j - 1, max(-1, j - 12), -1):
        r = righe[k]
        if not r.strip():
            continue
        r_rientro = len(r) - len(r.lstrip())
        if r_rientro < rientro:
            if _VECCHIO.match(r):
                return True
            rientro = r_rientro
    return False


def psionici(p: Path) -> "tuple[list[dict], list[dict]]":
    """I punti potere al giorno di Psion, Wilder e Psychic Warrior (ADR-0126, lotto 9).

    Regola `numero.psionici.punti`: i punti potere scritti sono quelli della tabella
    della classe al livello della scheda, più i punti in più della caratteristica
    chiave (Int, Car, Sag: «Table: Ability Modifiers and Bonus Power Points»). Senza
    tolleranza, come i tiri salvezza (D-A): un punto in più o in meno è una
    violazione. Un giudizio per classe e livello. Non si giudicano, e vanno fra i
    non verificabili: una classe psionica di prestigio nel file, due classi psioniche
    vicino ai punti, un talento, una razza o un oggetto che danno punti in più (Psionic
    Talent, Elan, Duergar…), il livello o la caratteristica che non si leggono. Non si
    leggono i numeri «era:», i punti dentro una parentesi (il costo di un potere, un
    talento), le righe di tesoro (gp, mo), le note («>») e i punti di una scheda senza
    classe psionica (poteri razziali). Poteri conosciuti e livello massimo sono nei
    dati ma una scheda li elenca di rado: non si giudicano ancora."""
    from dmcore import sistemi as S
    testo = _leggi(p)
    sis = VT.sistema_di(p, testo)
    try:
        dati = S.dati(sis, "creature.psionici")
    except S.ErroreSistemi:
        return [], []
    righe = testo.splitlines()
    viol, nv, giudicati = [], [], set()
    nomi = {n: c for c, d in dati["classi"].items() for n in d["nomi"]}

    def nota(i: int, perche: str) -> None:
        nv.append({"file": VT_rel(p), "riga": i + 1, "verifica": "psionici", "regola": "numero.psionici.punti",
                   "fonte": "srd", "testo": perche})

    def classi_della_riga(j: int, trovate: dict) -> None:
        if righe[j].lstrip().startswith(">") or re.search(r"manifesta|prerequisito", righe[j], re.I) \
                or _in_blocco_era(righe, j):
            return
        for c in _PSIONICA.finditer(righe[j]):
            liv = c.group(2) or c.group(3) or c.group(4)
            trovate.setdefault(nomi[c.group(1).lower()], int(liv))

    for i, riga in enumerate(righe):
        m = _PUNTI_POTERE.search(riga)
        if not m or _in_blocco_era(righe, i) or riga.lstrip().startswith(">"):
            continue
        prima = riga[:m.start()]
        if (prima.count("(") > prima.count(")") and not riga.lstrip().startswith("#")) or re.search(r"\b(?:gp|mo|sp|cp|monete)\b", riga, re.I):
            continue          # il costo di un potere, un talento, un tesoro: non è la riserva
        scritti = int(m.group(1))
        trovate: dict = {}
        for j in range(i, max(-1, i - 16), -1):
            classi_della_riga(j, trovate)
            if trovate or (j < i and (righe[j].lstrip().startswith("#") or _SEPARATORE.match(righe[j]))):
                break
        if not trovate:
            continue          # punti potere di una creatura senza classe psionica (poteri razziali): non è di questa regola
        if len(trovate) > 1 or _PSIONICA_DI_PRESTIGIO.search(testo):
            nota(i, f"punti potere {scritti}: più classi che manifestano nel file ({', '.join(trovate)}), il livello di "
                    f"manifestatore non è quello di una classe sola")
            continue
        (classe, livello), = trovate.items()
        if (classe, livello) in giudicati:
            continue
        giudicati.add((classe, livello))
        d = dati["classi"][classe]
        if not 1 <= livello <= 20:
            nota(i, f"punti potere {scritti}: livello {livello} fuori dalla tabella")
            continue
        extra = _PUNTI_IN_PIU.search(testo)
        if extra:
            nota(i, f"punti potere {scritti} di {classe} {livello}: il file nomina «{extra.group(0)}», che dà punti in più "
                    f"della tabella e della caratteristica: il conto non si chiude")
            continue
        rx = re.compile(r"\b" + _CAR_PSIONICA[d["caratteristica"]] + r"\b\s*\**:?\s*(\d{1,2})\b", re.I)
        punteggio = None
        for passo, limite in ((0, 1), (-1, 80), (1, 40)):
            j = i
            for _ in range(limite):
                j += passo
                if not 0 <= j < len(righe) or (passo and (righe[j].lstrip().startswith("#") or _SEPARATORE.match(righe[j]))):
                    break
                for mm in rx.finditer(righe[j]):
                    if re.search(r"\bera\b", righe[j][:mm.start()]) or _in_blocco_era(righe, j):
                        continue
                    if passo == 0 or re.search(r"\b(?:For|Str)\b\s*\**:?\s*\d", righe[j]):
                        punteggio = int(mm.group(1))
                        break
                if punteggio is not None:
                    break
            if punteggio is not None:
                break
        if punteggio is None:
            nota(i, f"punti potere {scritti} di {classe} {livello}: non si legge {d['caratteristica']}, la caratteristica chiave")
            continue
        base = d["punti_al_giorno"][livello - 1]
        bonus = max(0, (punteggio // 2 - 5) * livello // 2)
        if scritti != base + bonus:
            viol.append({"file": VT_rel(p), "riga": i + 1, "verifica": "psionici", "fonte": "srd",
                         "regola": "numero.psionici.punti", "atteso": base + bonus, "ha": scritti,
                         "testo": f"punti potere {scritti}, la regola dà {base + bonus} ({classe} {livello}: {base} dalla "
                                  f"tabella, {bonus} da {d['caratteristica']} {punteggio})"})
    return viol, nv


#: Warlock e Swordsage (ADR-0126, lotto 9, seconda parte). Il livello si legge solo se è scritto accanto al nome della classe.
_WARLOCK_LIV = re.compile(r"\bWarlock\b\s*\(?\s*(\d{1,2})\b(?!\s*(?:d\d|\*|°\s*(?:di|del)\s*\w+\s+livello\b))", re.I)
_SWORDSAGE_LIV = re.compile(r"\bSwordsage\b\s*\(?\s*(\d{1,2})\b(?!\s*d\d)", re.I)
_BLAST = re.compile(r"Eldritch Blast\b[^0-9+\n]{0,12}?(\d{1,2})d6", re.I)
_BLAST_BASE = re.compile(r"Danno Base\W{0,6}(\d{1,2})d6", re.I)
_INVOCAZIONI = re.compile(r"Invocazioni Known\s*\((\d{1,2})\s+totali|Invocazioni (?:Known|conosciute)\s*:\**\s*(\d{1,2})\b(?!\s*d)|\b(\d{1,2})\s+invocazioni\s+conosciute", re.I)
#: ciò che cambia i dadi o le invocazioni oltre alla tabella (classi di prestigio del Warlock): la scheda non si giudica
_INVOCAZIONI_IN_PIU = re.compile(r"Eldritch (?:Disciple|Master|Knight)|Hellfire|Dragonfire Adept|Mortal Hunter", re.I)
#: i talenti che danno invocazioni in più: il conto delle invocazioni non si chiude, i dadi sì
_INVOCAZIONI_TALENTO = re.compile(r"Extra Invocation|Invocazione Extra|Invocazione Aggiuntiva", re.I)


def invocazioni(p: Path) -> "tuple[list[dict], list[dict]]":
    """Dadi di eldritch blast e invocazioni conosciute del Warlock, manovre dello Swordsage (ADR-0126, lotto 9).

    Regola `numero.invocazioni.warlock`: i dadi di eldritch blast e le invocazioni conosciute scritti
    sono quelli della tabella del Warlock al livello della scheda (Complete Arcane; due fonti concordi,
    dndtools e realmshelps). Senza tolleranza (D-A). Non si giudicano, e vanno fra i non verificabili:
    più livelli di Warlock diversi nel file, un talento o una classe di prestigio che cambiano i dadi o
    le invocazioni (Extra Invocation, Eldritch Disciple…), i numeri «era:» e le note. Lo Swordsage ha una
    sola fonte per manovre e stanze: ogni livello scritto è un non verificabile dichiarato, mai giudicato."""
    from dmcore import sistemi as S
    testo = _leggi(p)
    try:
        dati = S.dati(VT.sistema_di(p, testo), "creature.invocazioni")
    except S.ErroreSistemi:
        return [], []
    righe = testo.splitlines()
    viol, nv = [], []

    def nota(i: int, perche: str, regola: str = "numero.invocazioni.warlock", fonte: str = "srd-3.5-complete-arcane") -> None:
        nv.append({"file": VT_rel(p), "riga": i + 1, "verifica": "invocazioni", "regola": regola, "fonte": fonte,
                   "testo": perche})

    for i, riga in enumerate(righe):
        m = _SWORDSAGE_LIV.search(riga)
        if m and not _in_blocco_era(righe, i) and not riga.lstrip().startswith(">"):
            nota(i, f"Swordsage {m.group(1)}: manovre conosciute, pronte e stanze hanno una sola fonte (dndtools), non si giudicano",
                 "numero.invocazioni.swordsage", "srd-3.5-tome-of-battle")
    livelli = {}
    for i, riga in enumerate(righe):
        if _in_blocco_era(righe, i) or riga.lstrip().startswith(">") or riga.lstrip().startswith("#"):
            continue
        for m in _WARLOCK_LIV.finditer(riga):
            livelli.setdefault(int(m.group(1)), i)
    d = dati["warlock"]
    letture, in_codice = [], False
    for i, riga in enumerate(righe):
        if riga.lstrip().startswith("```"):
            in_codice = not in_codice
            continue
        if not re.search(r"Eldritch Blast|Invocazioni Known|invocazioni\s+conosciute|Danno Base", riga, re.I):
            continue
        if in_codice or _in_blocco_era(righe, i):
            continue
        if riga.lstrip().startswith(">") or re.search(r"\b(?:gp|mo)\b", riga):
            if re.search(r"Eldritch Blast\W{0,12}\d+d6|Invocazioni Known\s*\(\d", riga, re.I):
                nota(i, "dadi o invocazioni del Warlock in una nota o in una riga di tesoro: non si leggono")
            continue
        if re.search(r"per \d+ livell|ogni \d+ livell|\+\s*\d+d6(?!\s*(?:di\s+)?(?:fuoco|freddo|elettric|acido|sonic|energia|fire|cold|acid|electric))|\(CL|\bRing\b|\bAnello\b|Bastone|\bStaff\b|Essence|Danno Base.*\b(?:arma|spad|ascia)",
                     riga, re.I) and not _BLAST_BASE.search(riga):
            if re.search(r"Eldritch Blast", riga, re.I) and re.search(r"\d+d6", riga):
                nota(i, "eldritch blast con un oggetto, una formula o più termini nella riga: non è la sola tabella del Warlock")
            continue
        trovato = False
        for rx, cosa in ((_BLAST, "blast"), (_BLAST_BASE, "blast")):
            for m in rx.finditer(riga):
                if rx is _BLAST_BASE and not re.search(r"Warlock|Eldritch", riga, re.I):
                    continue
                letture.append((i, cosa, int(m.group(1)))); trovato = True
        for m in _INVOCAZIONI.finditer(riga):
            letture.append((i, "invocazioni", int(next(g for g in m.groups() if g)))); trovato = True
        if not trovato and re.search(r"Eldritch Blast.*\d+d6|Invocazioni\s+(?:Known|conosciute)\W*\d", riga, re.I):
            nota(i, "dadi o invocazioni del Warlock scritti in una forma che la lettura non conosce")
    if not letture:
        return viol, nv
    if not livelli:
        for i, cosa, n in letture:
            nota(i, f"{cosa} {n}: il livello di Warlock non si legge")
        return viol, nv
    if len(livelli) > 1 or _INVOCAZIONI_IN_PIU.search(testo):
        for i, cosa, n in letture:
            nota(i, f"{cosa} {n}: nel file i livelli di Warlock sono {sorted(livelli)} o c'è una classe o un talento che cambia i "
                    f"dadi o le invocazioni: il livello non è uno solo")
        return viol, nv
    (liv,) = livelli
    if not 1 <= liv <= 20:
        for i, cosa, n in letture:
            nota(i, f"{cosa} {n}: livello di Warlock {liv} fuori dalla tabella")
        return viol, nv
    attesi = {"blast": d["blast"][liv - 1], "invocazioni": d["invocazioni_conosciute"][liv - 1]}
    for i, cosa, n in letture:
        if cosa == "invocazioni" and _INVOCAZIONI_TALENTO.search(testo):
            nota(i, f"invocazioni conosciute {n}: il file ha un talento che dà invocazioni in più, il conto non si chiude")
            continue
        if n != attesi[cosa]:
            nome = "dadi di eldritch blast" if cosa == "blast" else "invocazioni conosciute"
            viol.append({"file": VT_rel(p), "riga": i + 1, "verifica": "invocazioni", "fonte": "srd-3.5-complete-arcane",
                         "regola": "numero.invocazioni.warlock", "atteso": attesi[cosa], "ha": n,
                         "testo": f"{nome} {n}, la tabella del Warlock {liv} dà {attesi[cosa]}"})
    return viol, nv

def motore(p: Path, scelto: str) -> "tuple[list[dict], dict]":
    """(violazioni, esito) del motore di gioco (ADR-0126, D-B-bis e D-B-ter, lotto 11).

    Talenti e incantesimi scritti per livello sono giudicati dal motore dichiarato
    (`motore_scheda.py`): fuori motore è `motore.fuori`, una forma ibrida non
    registrata è `ibrida.non_dichiarata`. Limite ereditato da `fatti`: dei talenti conta
    la prima riga «Talenti» del file, quindi un file con più schede (PREGEN) ne copre una. `esito` conta gli elementi `giudicati`,
    quelli di cui nessuna fonte dice il sistema (`sconosciuti`, non giudicabili) e
    `scelte`: per ogni elemento giudicato, il sistema che lo decide (nella
    variante, il primo di SRD → 3.5 → PF1e dove l'elemento sta)."""
    import motore_scheda as MS
    f = fatti(p)
    it = _incantesimi_it() if f["sistema"] == "dnd35" else {}
    viol, esito = [], {"giudicati": 0, "sconosciuti": 0, "scelte": []}
    for tipo, voci in (("talento", f["talenti"]), ("incantesimo", f["incantesimi"])):
        visti: set = set()
        for v in voci:
            nome = v["nome"]
            if (tipo, nome) in visti:
                continue
            visti.add((tipo, nome))
            presenti = MS.sistemi_del_talento(nome) if tipo == "talento" else MS.sistemi_dell_incantesimo(nome, it)
            canonico = MS.nome_inglese_talento(nome) if tipo == "talento" else MS.nome_inglese_incantesimo(nome, it)
            r = MS.giudica(scelto, f["sistema"], tipo, nome, presenti, canonico=canonico)
            if r["esito"] == "sconosciuto":
                esito["sconosciuti"] += 1
                continue
            esito["giudicati"] += 1
            if r["esito"] == "violazione":
                viol.append({"file": f["file"], "riga": v.get("riga"), "verifica": "motore", "regola": r["regola"],
                             "atteso": scelto, "ha": ", ".join(s for s in MS.ORDINE if s in presenti),
                             "testo": r["testo"], "fonte": f["sistema"]})
            else:
                esito["scelte"].append({"file": f["file"], "riga": v.get("riga"), "tipo": tipo,
                                        "elemento": nome, "sistema": r["sistema"]})
    return viol, esito


#: i campi del riscontro col libro che chiudono una voce non verificabile, e la regola che chiudono.
#: La velocità non cambia con i livelli: se la scheda dice quanto il libro il numero stampato è la fonte.
#: Il danno dei colpi e il grado di sfida si chiudono solo quando `riscontro_libro.py` li ha rifatti dalla
#: ricetta (dado del libro portato alla taglia, GS del libro più DV, taglia e modello) e ha trovato `torna`.
#: Gli altri campi cambiano con i livelli e restano al verificatore (R-228; registro `libro_rhod.toml`).
_CAMPI_DAL_LIBRO = {"velocita": "numero.velocita", "danno": "numero.danno", "gs": "numero.gs"}


@lru_cache(maxsize=1)
def _registro_libro() -> dict:
    """Esiti, pagina e ricetta del riscontro col libro (sistemi/dnd35/dati/libro_rhod.toml); mai testo del libro."""
    import tomllib
    f = ROOT / "sistemi" / "dnd35" / "dati" / "libro_rhod.toml"
    if not f.exists():
        return {}
    with f.open("rb") as fh:
        return tomllib.load(fh).get("scheda", {})


def dal_libro(voci: "list[dict]") -> "tuple[list[dict], list[dict]]":
    """(voci ancora non verificabili, voci chiuse dal libro con la sua pagina)."""
    reg = _registro_libro()
    restano, chiuse = [], []
    for v in voci:
        r = reg.get(v["file"])
        campo = next((c for c, regola in _CAMPI_DAL_LIBRO.items() if regola == v["regola"]), None)
        if r and campo and r.get("esito", {}).get(campo) == "torna":
            chiuse.append({**v, "fonte": f"libro RHoD p.{r['pagina']}", "libro": r["libro"]})
        else:
            restano.append(v)
    return restano, chiuse


_CA_PREGEN = re.compile(r"\*\*CA\*\*\s*(\d+),\s*contatto\s*(\d+),\s*colto alla sprovvista\s*(\d+)"
                        r"(?:\s*\*?\(([^)]*)\))?")
_DES_PREGEN = re.compile(r"\*\*Des\*\*\s*\d+\s*\(([+-]\d+)\)")
_INIZ_PREGEN = re.compile(r"\*\*Iniziativa\*\*\s*([+-]\d+)")
_VOCE_CA_PREGEN = re.compile(r"([+-]\d+)\s+([\w ]+?)\s*(?=,|$)")
#: i bonus che la CA elenca (dove entrano): la CA intera, il contatto (senza armatura, scudo, naturale),
#: la sprovvista (senza Destrezza e schivata). PF1e, Core Rulebook, «Classe Armatura».
_CA_ENTRA = {"armatura": {"ca", "sprovvista"}, "scudo": {"ca", "sprovvista"}, "naturale": {"ca", "sprovvista"},
             "Des": {"ca", "contatto"}, "deviazione": {"ca", "contatto", "sprovvista"},
             "schivata": {"ca", "contatto"}, "taglia": {"ca", "contatto", "sprovvista"}}


def pregen_pf1e(p: Path) -> "tuple[list[dict], list[dict]]":
    """(violazioni, non verificabili) della CA e dell'iniziativa delle schede senza recinti (R-324).

    Le pregenerate scrivono «**CA** 18, contatto 11, colto alla sprovvista 17 (+5 armatura, +2 scudo, +1 Des)»
    e «**Iniziativa** +5» accanto alle caratteristiche. La CA è 10 più le voci elencate, più la Destrezza se la
    lista non la nomina; il contatto è 10 più Destrezza, deviazione e schivata; la sprovvista è 10 più armatura,
    scudo, naturale e deviazione (senza Destrezza). L'iniziativa è la Destrezza, più 4 con Iniziativa Migliorata
    (PRD, «Iniziativa»). La taglia vale per tutte e tre. Una voce che la regola non conosce, o una riga
    che il lettore non capisce, si dichiara fra i non verificabili."""
    testo = _leggi(p)
    # un file con recinti ```statblocco``` lo giudica il cancello dei moduli
    if not _di_pregenerate(p, testo):
        return [], []
    sis = VT.sistema_di(p, testo)
    fonte = "prd" if sis == "pf1e" else "srd"
    righe = testo.split("\n")
    viol, nv = [], []
    for b in _blocchi_dei_fatti(righe, sis):
        # il meno tipografico «−» vale come il trattino
        blocco = "\n".join(righe[b["inizio"] - 1:b["fine"]]).replace("\u2212", "-")
        base = {"file": VT_rel(p), "verifica": "difese", "fonte": fonte, "scheda": b["titolo"]}
        des = _DES_PREGEN.search(blocco)
        m = _CA_PREGEN.search(blocco)
        it = _INIZ_PREGEN.search(blocco)
        for etichetta, campo, letta in (("**CA**", "numero.CA", m and des),
                                        ("**Iniziativa**", "numero.iniziativa", it and des)):
            if etichetta in blocco and not letta:
                riga = b["inizio"] + blocco[:blocco.index(etichetta)].count("\n")
                nv.append(dict(base, riga=riga, regola=campo,
                               testo=f"riga {etichetta} o Destrezza in una forma che il lettore non capisce"))
        if not des:
            continue
        mod = int(des.group(1))
        if m:
            voci = [(int(x.group(1)), x.group(2).strip()) for x in _VOCE_CA_PREGEN.finditer(m.group(4) or "")]
            ignote = sorted({n for _, n in voci if n not in _CA_ENTRA})
            riga = b["inizio"] + blocco[:m.start()].count("\n")
            if ignote:
                nv.append(dict(base, riga=riga, regola="numero.CA",
                               testo=f"voci di CA che la regola non legge: {', '.join(ignote)}"))
            else:
                nomina_des = any(n == "Des" for _, n in voci)
                attese = {
                    "CA": 10 + sum(v for v, _ in voci) + (0 if nomina_des else mod),
                    "contatto": 10 + mod + sum(v for v, n in voci if "contatto" in _CA_ENTRA[n] and n != "Des"),
                    "sprovvista": 10 + sum(v for v, n in voci if "sprovvista" in _CA_ENTRA[n]),
                }
                scritte = {"CA": int(m.group(1)), "contatto": int(m.group(2)), "sprovvista": int(m.group(3))}
                for campo, atteso in attese.items():
                    if scritte[campo] != atteso:
                        viol.append(dict(base, riga=riga, regola=f"numero.{campo}", atteso=atteso,
                                         ha=scritte[campo], testo=f"{campo} {scritte[campo]}, la regola dà {atteso}"))
        if it:
            atteso = mod + (4 if re.search(r"Iniziativa\s+Migliorata", blocco) else 0)
            if int(it.group(1)) != atteso:
                riga = b["inizio"] + blocco[:it.start()].count("\n")
                viol.append(dict(base, riga=riga, regola="numero.iniziativa", atteso=atteso,
                                 ha=int(it.group(1)), testo=f"iniziativa {it.group(1)}, la regola dà {atteso:+d}"))
    return viol, nv


def _schede_lette(p: Path, letta: bool) -> int:
    """Quante schede conta il file: una per blocco nelle pregenerate, una per gli altri file letti."""
    testo = _leggi(p)
    if _di_pregenerate(p, testo):
        return len(_blocchi_dei_fatti(testo.split("\n"), VT.sistema_di(p, testo)))
    return 1 if letta or _SCHEDA_DEI_FATTI.search(testo) else 0


def main(argv: "list[str] | None" = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("percorsi", nargs="+", type=Path, help="schede o cartelle")
    ap.add_argument("--json", action="store_true", help="uscita JSON per l'agente")
    ap.add_argument("--check", action="store_true", help="esce 1 se c'è almeno una violazione")
    ap.add_argument("--fatti", action="store_true",
                    help="non giudica: stampa in JSON, per scheda, talenti, incantesimi, capacità speciali "
                         "e le righe di «Tattiche» e «Descrizione»")
    ap.add_argument("--tolleranza", action="store_true",
                    help="rimette la tolleranza di prima su tiri salvezza (+4) e attacco (−1…+2)")
    ap.add_argument("--motore", choices=("srd35", "dnd35", "pf1e", "rumblingstone"), default=None,
                    help="vincola il motore di gioco (ADR-0126, D-B-bis): un talento o un incantesimo di un altro "
                         "sistema è `motore.fuori`; con `rumblingstone` vale ciò che sta in uno dei tre sistemi e "
                         "una forma ibrida non registrata in sistemi/rumblingstone/ibride.toml è "
                         "`ibrida.non_dichiarata`. Senza, vale il sistema dichiarato dal file")
    a = ap.parse_args(argv)
    global SEVERO
    SEVERO = not a.tolleranza
    percorsi = [p if p.is_absolute() else ROOT / p for p in a.percorsi]
    for p in percorsi:
        if not p.exists():
            print(f"verifica_scheda: {p} non esiste", file=sys.stderr)
            return 2
    if a.fatti:
        tutti = [fatti(p) for p in VT.schede(percorsi)]
        json.dump([f for f in tutti if any(f[k] for k in f if k not in ("file", "sistema"))], sys.stdout,
                  ensure_ascii=False, indent=1)
        print()
        return 0
    viol, nv, lette, dal_libro_chiuse = [], [], 0, []
    if a.motore:
        import motore_scheda as MS
        try:
            MS.valida_registro()
        except MS.ErroreMotore as e:
            print(f"verifica_scheda: {e}", file=sys.stderr)
            return 2
    dal_motore = {"valore": a.motore, "giudicati": 0, "sconosciuti": 0, "scelte": []}
    for p in VT.schede(percorsi):
        if a.motore:
            mv, esito = motore(p, a.motore)
            viol += mv
            dal_motore["giudicati"] += esito["giudicati"]
            dal_motore["sconosciuti"] += esito["sconosciuti"]
            dal_motore["scelte"] += esito["scelte"]
        tv, tn, ti = talenti(p)
        nvv, nn = numeri(p)
        av, an = abilita(p)
        iv, inn = incantesimi(p)
        cv, cn = classe_armatura(p)
        dv, dn = danno(p)
        mv, mn = incantatori(p)
        pv, pn = prestigio(p)
        qv, qn = numero_talenti(p)
        bv, bn = creatura_base(p)
        xv, xn = caratteristiche_dalla_fonte(p)
        bv, bn = bv + xv, bn + xn
        gv, gn = grado_di_sfida(p)
        ev, en_ = velocita(p)
        fv, fn = difese(p)
        lv, ln = linguaggi(p)
        rv, rn = ricchezza(p)
        sv, sn = psionici(p)
        wv, wn = invocazioni(p)
        kv, kn = pregen_pf1e(p)
        viol += kv
        nv += kn
        letta = bool(tv or tn or ti or nvv or nn or av or an or iv or inn or cv or cn or dv or dn or mv or mn
                     or pv or pn or L.leggi(p))
        lette += _schede_lette(p, letta)
        viol += tv + nvv + cv + dv + av + iv + mv + pv + qv + bv + gv + ev + fv + lv + rv + sv + wv
        restano, chiuse = dal_libro(tn + ti + nn + cn + dn + an + inn + mn + pn + qn + bn + gn + en_ + fn + ln + rn + sn + wn)
        dal_libro_chiuse += chiuse
        nv += restano
    if a.json:
        uscita = {"schede": lette, "violazioni": viol, "non_verificabili": nv, "verificate_sul_libro": dal_libro_chiuse}
        if a.motore:
            uscita["motore"] = dal_motore
        json.dump(uscita, sys.stdout, ensure_ascii=False, indent=1)
        print()
    else:
        for v in viol:
            dove = f"{v['file']}:{v['riga']}" if v.get("riga") else v["file"]
            nome = f"{v['talento_it']} — manca " if v["verifica"] == "talenti" else ""
            print(f"{dove}: [{v['verifica']}] {nome}{v['testo']}  [regola {v['regola']}, fonte {v['fonte']}]")
        print(f"{'✗' if viol else '✓'} verifica_scheda: {lette} schede, {len(viol)} violazioni in "
              f"{len({v['file'] for v in viol})} schede, {len(nv)} voci non verificabili"
              + (f", {len(dal_libro_chiuse)} chiuse sul libro" if dal_libro_chiuse else ""))
        if a.motore:
            print(f"  motore {a.motore}: {dal_motore['giudicati']} elementi giudicati, "
                  f"{dal_motore['sconosciuti']} senza sistema noto (non giudicati)")
    return 1 if (a.check and viol) else 0


if __name__ == "__main__":
    sys.exit(main())
