"""R-221: estrae nomi, disciplina, tipo e livello delle manovre dei Tome of Battle.

Fonti (cache fuori dal repo, in /tmp/est/r221):
- srd.dndtools.org, srd/magic/bladeMagic/maneuvers.html (elenco per livello)
- srd.dndtools.org, srd/magic/shadowMagic/mysteries.html (elenco dei misteri per percorso), srd/magic/pactMagic/vestiges.html (tabella dei vestigi) e srd/magic/truenameMagic/utterances.html (enunciati per lessico e livello)
- PCGen (BahamutDragon/pcgen, data/35e), tome_of_battle/tob_abilities.lst tome_of_magic/tm_spells.lst e tome_of_magic/tm_abilities.lst e magic_of_incarnum/moi_abilities.lst (solo campi di chiave, tipo, livello, CD, chakra)

Non copia testo di regola: le descrizioni non si leggono. Scrive solo
sistemi/dnd35/dati/sottosistemi_residui.toml. Lanciare con: python3 -I <questo file> <maneuvers.html> <tob_abilities.lst> <mysteries.html> <tm_spells.lst> <vestiges.html> <tm_abilities.lst> <utterances.html> <moi_abilities.lst>
"""
from __future__ import annotations

import html
from html.parser import HTMLParser
import re
import sys
from pathlib import Path

DISCIPLINE = {  # il sito le scrive abbreviate nei titoli di livello: Devo, Diam, Set
    "Desert": "Desert Wind", "Devo": "Devoted Spirit", "Diam": "Diamond Mind",
    "Iron": "Iron Heart", "Set": "Setting Sun", "Shadow": "Shadow Hand",
    "Stone": "Stone Dragon", "Tiger": "Tiger Claw", "White": "White Raven",
}
TIPI = ("Strike", "Boost", "Counter", "Stance")
ENTRATA = re.compile(r"([A-Z][A-Za-z'’\- ]{1,60}?): (Strike|Boost|Counter|Stance)—")
LIVELLO = re.compile(r"(\d)(?:ST|ND|RD|TH) LEVEL")


class _SoloTesto(HTMLParser):
    """Il testo di una pagina, senza script e stile; ogni tag separa con uno spazio."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.pezzi: "list[str]" = []
        self._muto = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._muto += 1
        self.pezzi.append(" ")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._muto:
            self._muto -= 1
        self.pezzi.append(" ")

    def handle_data(self, data):
        if not self._muto:
            self.pezzi.append(data)


def testo_dndtools(percorso: Path) -> str:
    lettore = _SoloTesto()
    lettore.feed(percorso.read_text(encoding="utf-8", errors="replace"))
    lettore.close()
    return re.sub(r"\s+", " ", "".join(lettore.pezzi))


def manovre_dndtools(percorso: Path, nomi_pcgen: "frozenset[str]" = frozenset()) -> dict:
    """Ritorna {(disciplina, nome): (tipo, livello)} dall'elenco per livello del sito."""
    s = testo_dndtools(percorso)
    s = s[s.index("MANEUVER AND STANCE LISTS"):]
    marcatori = list(LIVELLO.finditer(s))
    out: dict = {}
    for i, m in enumerate(marcatori):
        fine = marcatori[i + 1].start() if i + 1 < len(marcatori) else len(s)
        blocco = s[m.end():fine]
        livello = int(m.group(1))
        disciplina = None
        for e in ENTRATA.finditer(blocco):
            nome = e.group(1).strip()
            prima, _, resto = nome.partition(" ")
            # Un nome che inizia come una disciplina («Iron Guard's Glare», «Shadow Garrote») è un nome,
            # non un titolo: dentro un blocco già aperto, se PCGen conosce il nome intero lo si tiene intero.
            e_nome_intero = disciplina is not None and chiave_nome(nome) in nomi_pcgen
            if prima in DISCIPLINE and resto and not e_nome_intero:
                disciplina, nome = DISCIPLINE[prima], resto
            nome = nome.replace("’", "'")
            if disciplina is None:
                raise SystemExit(f"disciplina non trovata per {nome!r} (livello {livello})")
            chiave = (disciplina, nome)
            if chiave in out:
                raise SystemExit(f"duplicato dndtools {chiave}")
            out[chiave] = (e.group(2), livello)
    return out


def manovre_pcgen(percorso: Path) -> dict:
    """Ritorna {(disciplina, nome): (tipo, livello)} dai campi strutturati di PCGen."""
    out: dict = {}
    for riga in percorso.read_text(encoding="utf-8", errors="replace").splitlines():
        if "Martial Discipline" not in riga or "Martial Study" in riga:
            continue
        campi = riga.split("\t")
        nome = campi[0].strip()
        if nome.endswith(", Novice"):  # la variante da Novizio è un'altra voce: fuori da questo giro
            continue
        if nome.endswith(", Greater"):  # PCGen scrive «Nome, Greater» dove il sito scrive «Greater Nome»
            nome = "Greater " + nome[: -len(", Greater")]
        tipo_campo = re.search(r"TYPE:SpecialAttack\.([^\t]*)", riga)
        livello = re.search(r"PREVARGTEQ:InitiatorManueverLVL,(\d)", riga)
        if not tipo_campo or not livello:
            continue
        parti = tipo_campo.group(1).split("\t")[0].split(".")
        tipo = next((p for p in reversed(parti) if p in TIPI), None)
        disc = next((p for p in parti if p.endswith(" Discipline")), None)
        if not tipo or not disc:
            continue
        chiave = (disc.replace(" Discipline", ""), nome)
        val = (tipo, int(livello.group(1)))
        if chiave in out and out[chiave] != val:
            raise SystemExit(f"PCGen discorde con sé stesso per {chiave}: {out[chiave]} / {val}")
        out[chiave] = val
    return out


def chiave_nome(nome: str) -> str:
    return re.sub(r"[^a-z0-9]", "", nome.lower().replace("’", "'").replace("'", ""))


SEZIONI_OMBRA = (("apprendista", "APPRENTICE PATH MYSTERIES"), ("iniziato", "INITIATE PATH MYSTERIES"),
                 ("maestro", "MASTER PATHS"))


def misteri_dndtools(percorso: Path) -> list:
    """Misteri della magia delle ombre dall'elenco della pagina: nome, categoria, percorso, livello."""
    s = testo_dndtools(percorso)
    s = s[s.index("FUNDAMENTAL MYSTERIES"):]
    if "Level/School" in s:
        s = s[:s.index("Level/School")]
    nomi_fond = re.findall(r"(?:^|\. )([A-Z][A-Za-z' ,\-]+?) : ", s[len("FUNDAMENTAL MYSTERIES"):s.index("APPRENTICE PATH")].strip())
    out = [{"nome": n.strip(), "categoria": "fondamentale", "percorso": "", "livello": 0} for n in nomi_fond]
    inizi = [(c, s.index(m)) for c, m in SEZIONI_OMBRA]
    for i, (categoria, a) in enumerate(inizi):
        b = inizi[i + 1][1] if i + 1 < len(inizi) else len(s)
        blocco = s[a:b]
        blocco = blocco[blocco.index("MYSTERIES") + 9 if "MYSTERIES" in blocco[:40] else blocco.index("PATHS") + 5:]
        percorso_corrente = None
        for m in re.finditer(r"(?:([A-Z][A-Z' ]+?) )?(\d) ([A-Z][A-Za-z' ,\-]+?) : ", blocco):
            if m.group(1):
                percorso_corrente = re.sub(r"\b(Of|And|The)\b", lambda x: x.group(1).lower(), m.group(1).strip().title())
            out.append({"nome": m.group(3).strip(), "categoria": categoria,
                        "percorso": percorso_corrente, "livello": int(m.group(2))})
    conti = {c: sum(1 for v in out if v["categoria"] == c) for c in ("fondamentale", "apprendista", "iniziato", "maestro")}
    if conti != {"fondamentale": 9, "apprendista": 21, "iniziato": 21, "maestro": 18}:
        raise SystemExit(f"la pagina non ha i conti del libro (9/21/21/18): {conti}")
    return out


def misteri_pcgen(percorso: Path) -> "set[str]":
    """Nomi dei misteri delle ombre (voci «Shadow Mystery ~ Nome») nell'elenco di incantesimi di PCGen."""
    nomi = set()
    for riga in percorso.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.search(r"KEY:Shadow Mystery ~ ([^\t]+)", riga)
        if m:
            nomi.add(m.group(1).strip())
    return nomi


def unisci_misteri(dnd: list, pc: "set[str]") -> "tuple[list, list]":
    """Confronto per nome fra le due fonti: ritorna (voci con fonti, nomi solo PCGen)."""
    chiavi_pc = {chiave_nome(n): n for n in pc}
    visti = set()
    voci = []
    for v in dnd:
        k = chiave_nome(v["nome"])
        if k in visti:
            raise SystemExit(f"duplicato dndtools {v['nome']!r}")
        visti.add(k)
        # il nome combacia solo dopo la normalizzazione (maiuscole, punteggiatura): lo si conta a parte
        normalizzato = k in chiavi_pc and chiavi_pc[k] != v["nome"]
        voci.append({**v, "fonti": ["dndtools", "pcgen"] if k in chiavi_pc else ["dndtools"],
                     "normalizzato": normalizzato})
    solo_pc = sorted(n for k, n in chiavi_pc.items() if k not in visti)
    return voci, solo_pc


ORDINALI = {"1st": 1, "2nd": 2, "3rd": 3, "4th": 4, "5th": 5, "6th": 6, "7th": 7, "8th": 8, "Epic": 0}
RIGA_VESTIGIO = re.compile(r"(1st|2nd|3rd|[4-8]th|Epic) ([A-Z][A-Za-z'\- ]+?) (\d+|\S) (Yes|No)\b")

TITOLO_VESTIGIO = re.compile(r"([A-Z][A-Z'\-, ]+?) Vestige Level: (\w+) Binding DC: (\d+)")


def vestigi_dndtools(percorso: Path) -> list:
    """Vestigi del patto dalla tabella della pagina: nome, livello (0 = epico), CD di legame, requisito speciale.
    Due vestigi hanno lo stesso nome nella tabella (Astaroth): il nome intero si prende dal titolo della scheda."""
    s = testo_dndtools(percorso)
    tabella = s[s.index("Vestige Level"):s.index("VESTIGE DESCRIPTIONS")]
    tabella = tabella.replace("Vestige Level Vestige Binding DC Special Requirement", " ")
    titoli = {}
    for m in TITOLO_VESTIGIO.finditer(s[s.index("VESTIGE DESCRIPTIONS"):]):
        titoli.setdefault((ORDINALI.get(m.group(2)), int(m.group(3))), []).append(m.group(1).replace("VESTIGE DESCRIPTIONS ", "").title())
    righe = []
    for m in RIGA_VESTIGIO.finditer(tabella):
        dc = int(m.group(3)) if m.group(3).isdigit() else None
        if (dc is None) != (m.group(1) == "Epic"):  # la CD manca solo ai vestigi epici
            raise SystemExit(f"CD mancante o inattesa per {m.group(2)!r} ({m.group(1)})")
        righe.append({"nome": m.group(2).strip(), "livello": ORDINALI[m.group(1)], "dc": dc,
                      "requisito": m.group(4) == "Yes"})
    per_nome = {}
    for r in righe:
        per_nome.setdefault(r["nome"], []).append(r)
    for nome, gruppo in per_nome.items():
        if len(gruppo) > 1:  # stesso nome in due righe: si distingue con il titolo intero della scheda
            for r in gruppo:
                intero = [t for t in titoli.get((r["livello"], r["dc"]), []) if t.lower().startswith(nome.lower() + ",")]
                if len(intero) != 1:
                    raise SystemExit(f"vestigio omonimo non distinguibile: {nome} {r}")
                r["nome"] = re.sub(r"\b(Of|The|And)\b", lambda x: x.group(1).lower(), intero[0])
    for r in righe:
        r["nome"] = r["nome"].replace("’", "'")
    per_livello = {l: sum(1 for r in righe if r["livello"] == l) for l in range(9)}
    if per_livello != {0: 4, 1: 5, 2: 5, 3: 6, 4: 10, 5: 5, 6: 9, 7: 3, 8: 4}:
        raise SystemExit(f"la tabella dei vestigi non ha i conti attesi (4 epici, 5/5/6/10/5/9/3/4): {per_livello}")
    nomi = [chiave_nome(r["nome"]) for r in righe]
    if len(nomi) != len(set(nomi)):
        raise SystemExit("nomi di vestigi duplicati dopo la distinzione")
    return righe


def vestigi_pcgen(percorso: Path) -> dict:
    """Vestigi di PCGen (tm_abilities.lst, voci «Vestige ~ Nome»): livello, CD di legame, requisito speciale."""
    out = {}
    for riga in percorso.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.search(r"KEY:Vestige ~ ([^\t]+)", riga)
        if not m:
            continue
        lv = re.search(r"BinderMaxVestigeLVL,(\d)", riga)
        dc = re.search(r"ASPECT:Binding DC\|(\d+)", riga)
        sp = re.search(r"ASPECT:Special Requirement\|(Yes|No)", riga)
        if not (lv and dc and sp):
            raise SystemExit(f"voce di vestigio incompleta in PCGen: {m.group(1)}")
        out[m.group(1).strip()] = {"livello": int(lv.group(1)), "dc": int(dc.group(1)), "requisito": sp.group(1) == "Yes"}
    return out


def unisci_vestigi(dnd: list, pc: dict) -> "tuple[list, list, list]":
    """Confronto per nome: (voci, discordanze, nomi solo PCGen). Una discordanza non entra fra le voci."""
    chiavi_pc = {chiave_nome(n): (n, v) for n, v in pc.items()}
    voci, discordanze, visti = [], [], set()
    for v in dnd:
        k = chiave_nome(v["nome"])
        visti.add(k)
        if k not in chiavi_pc:
            voci.append({**v, "fonti": ["dndtools"]})
            continue
        altro = chiavi_pc[k][1]
        if (altro["livello"], altro["dc"], altro["requisito"]) != (v["livello"], v["dc"], v["requisito"]):
            discordanze.append({"nome": v["nome"], "dndtools": v, "pcgen": altro})
            continue
        voci.append({**v, "fonti": ["dndtools", "pcgen"]})
    solo_pc = sorted(n for k, (n, _) in chiavi_pc.items() if k not in visti)
    return voci, discordanze, solo_pc


# Nell'elenco «Master of the Four Winds», nella scheda di dettaglio della stessa pagina «MASTER THE FOUR WINDS»:
# si tiene il nome dell'elenco e la differenza è dichiarata nella nota del toml (il libro non c'è per decidere).
NOMI_DIVERSI_NELLA_SCHEDA = {"masterofthefourwinds": "masterthefourwinds"}
LESSICI = {"EVOLVING MIND": "Evolving Mind", "CRAFTED TOOL": "Crafted Tool", "PERFECTED MAP": "Perfected Map"}


def enunciati_dndtools(percorso: Path, attesi: int = 65, gruppi: int = 15) -> list:
    """Enunciati del truenaming (Tome of Magic) dall'elenco per lessico e livello della pagina.
    La pagina serve l'apostrofo dei possessivi come un byte che si legge U+FFFD: nei nomi, lettera + U+FFFD + «s»
    torna «'» (inferenza dal modello, non dal libro). Riscontro interno, per nome, fra il livello dell'elenco e quello
    della scheda di dettaglio della stessa pagina (non è una seconda fonte). Una discordanza di nome fra elenco e
    scheda è dichiarata in NOMI_DIVERSI_NELLA_SCHEDA, non assorbita in silenzio."""
    s = testo_dndtools(percorso)
    s = s[s.index("LEXICON OF THE EVOLVING MIND "):]
    taglio = s.index("LEXICON OF THE EVOLVING MIND U", 10)
    elenco, dettagli = s[:taglio], s[taglio:]
    out = []
    for blocco in re.split(r"(?=LEXICON OF THE )", elenco):
        m = re.match(r"LEXICON OF THE ([A-Z ]+?) (?=\d)", blocco)
        if not m:
            continue
        lessico = LESSICI[m.group(1)]
        for sez in re.split(r"(?=\d(?:ST|ND|RD|TH)-LEVEL UTTERANCES)", blocco)[1:]:
            livello = int(sez[0])
            corpo = sez.split("UTTERANCES", 1)[1].strip()
            for e in re.finditer(r"(?:^|\. )([A-Z][^:.]*?) : ", corpo):
                nome = re.sub(r"(?<=[a-z])\ufffd(?=s\b)", "'", e.group(1).strip())
                out.append({"nome": nome, "lessico": lessico, "livello": livello})
    schede = {}
    for nome, livello in re.findall(r"([A-Z][A-Z'\u2019\ufffd ,\-]+?) Level: (\d)", dettagli):
        schede[chiave_nome(nome.replace("\u2019", "'"))] = int(livello)
    for v in out:
        k = chiave_nome(v["nome"])
        k = NOMI_DIVERSI_NELLA_SCHEDA.get(k, k)
        if k not in schede:
            raise SystemExit(f"enunciato senza scheda di dettaglio: {v['nome']!r}")
        if schede[k] != v["livello"]:
            raise SystemExit(f"livello discorde fra elenco e scheda per {v['nome']!r}: {v['livello']} / {schede[k]}")
    if len(out) != attesi or len({chiave_nome(v["nome"]) for v in out}) != attesi or len({(v["lessico"], v["livello"]) for v in out}) != gruppi:
        raise SystemExit(f"la pagina non ha i conti attesi ({attesi} enunciati distinti in {gruppi} gruppi): {len(out)}")
    if any("\ufffd" in v["nome"] for v in out):
        raise SystemExit("un nome ha ancora un carattere di sostituzione")
    return out


CLASSI_INCARNUM = ("Incarnate", "Soulborn", "Totemist")
CHAKRA_ATTESI = {"Arms", "Brow", "Crown", "Feet", "Hands", "Heart", "Shoulders", "Soul", "Throat", "Totem", "Waist"}


def soulmeld_pcgen(percorso: Path) -> list:
    """Soulmeld del Magic of Incarnum da PCGen (moi_abilities.lst): una voce per coppia (classe, nome), con le chakra.
    Si leggono solo le voci base (TYPE che inizia con SpecialQuality.Soulmeld.): le varianti «(Feet)» e «(Unbound)» sono
    gli stessi soulmeld già legati o liberi e non sono voci a sé. PCGen dà a volte più chakra per lo stesso soulmeld e
    chakra diverse da una classe all'altra (il Totemist ha la chakra del totem): si tiene la lista di ogni classe."""
    voci: dict = {}
    for riga in percorso.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.search(rf"KEY:({'|'.join(CLASSI_INCARNUM)}) Soulmeld ~ ([^\t]+)", riga)
        tipo = re.search(r"TYPE:([^\t]+)", riga)
        if not m or not tipo or not tipo.group(1).startswith("SpecialQuality.Soulmeld."):
            continue
        chakre = sorted({p[len("Chakra"):] for p in tipo.group(1).split(".") if p.startswith("Chakra")})
        if not chakre or not set(chakre) <= CHAKRA_ATTESI:
            raise SystemExit(f"chakra inattese per {m.group(2)!r}: {chakre}")
        chiave = (m.group(1), m.group(2).strip())
        if chiave in voci:
            raise SystemExit(f"soulmeld duplicato in PCGen: {chiave}")
        voci[chiave] = chakre
    return [{"nome": n, "classe": c, "chakre": ch} for (c, n), ch in sorted(voci.items(), key=lambda kv: (kv[0][1], kv[0][0]))]


def scrivi(manovre: list, discordanze: list, ombra: list, patto: list, patto_discordanze: list, truename: list,
          incarnum: list, destinazione: Path) -> None:
    righe = [
        "# Scritto da plans/esperimenti/r221-sottosistemi-residui/estrai_sottosistemi.py:",
        "# non si modifica a mano. Fonti: srd.dndtools.org (manovre, misteri delle ombre, vestigi, enunciati del truenaming) e PCGen (tob_abilities.lst, tm_spells.lst, tm_abilities.lst, moi_abilities.lst).",
        "# Solo nomi e numeri (disciplina, tipo, livello, CD, chakra): nessuna descrizione di regola.",
        "# [Private source — Tome of Battle e Tome of Magic (D&D 3.5), solo nomi e numeri]: fuori SRD, come in gs.toml e",
        "# nella GUIDA-MARCATURE; vale per le tabelle [tob], [ombra], [patto] e [truename].",
        "# [Private source — Magic of Incarnum (D&D 3.5), solo nomi e chakra]: fuori SRD; vale per la tabella [incarnum].",
        "",
        "[tob]",
        'fonti = ["dndtools", "pcgen"]',
        'nota = "una voce con una sola fonte è dichiarata con fonti = [una]; le discordanze sono fuori dalle voci"',
        "",
        f"conti = {{ voci = {len(manovre)}, con_due_fonti = {sum(1 for v in manovre if len(v['fonti']) == 2)}, "
        f"con_una_fonte = {sum(1 for v in manovre if len(v['fonti']) == 1)} }}",
        "",
    ]
    righe += ["manovre = ["]
    for v in manovre:
        f = ", ".join(f'"{x}"' for x in v["fonti"])
        righe.append(
            f'  {{ nome = "{v["nome"]}", disciplina = "{v["disciplina"]}", '
            f'tipo = "{v["tipo"]}", livello = {v["livello"]}, fonti = [{f}] }},'
        )
    righe += ["]", "", "discordanze = ["]
    for d in discordanze:
        righe.append(
            f'  {{ nome = "{d["nome"]}", disciplina = "{d["disciplina"]}", '
            f'dndtools = {d["dndtools"]}, pcgen = {d["pcgen"]} }},'
        )
    righe += ["]", ""]
    due = sum(1 for v in ombra if len(v["fonti"]) == 2)
    righe += [
        "[ombra]",
        'fonti = ["dndtools", "pcgen"]',
        'nota = "magia delle ombre del Tome of Magic: solo nomi, categoria, percorso e livello del percorso (dalla sola dndtools); confronto per nome senza maiuscole né punteggiatura, sulla chiave di PCGen (KEY), e i nomi che combaciano solo così sono contati a parte"',
        f"conti = {{ voci = {len(ombra)}, con_due_fonti = {due}, con_una_fonte = {len(ombra) - due}, "
        f"nome_riscontrato_dopo_normalizzazione = {sum(1 for v in ombra if v.get('normalizzato'))} }}",
        "",
        "misteri = [",
    ]
    for v in ombra:
        f = ", ".join(f'"{x}"' for x in v["fonti"])
        righe.append(
            f'  {{ nome = "{v["nome"]}", categoria = "{v["categoria"]}", percorso = "{v["percorso"]}", '
            f'livello = {v["livello"]}, fonti = [{f}] }},'
        )
    righe += ["]", ""]
    due_p = sum(1 for v in patto if len(v["fonti"]) == 2)
    righe += [
        "[patto]",
        'fonti = ["dndtools", "pcgen"]',
        f'nota = "vestigi del Tome of Magic: solo nome, livello (0 = epico), CD di legame e requisito speciale; confronto per nome senza maiuscole né punteggiatura su livello, CD e requisito; PCGen ne ha {due_p} su {len(patto)}, gli altri hanno la sola dndtools e lo dichiarano; i vestigi epici non hanno CD"',
        f"conti = {{ voci = {len(patto)}, con_due_fonti = {due_p}, con_una_fonte = {len(patto) - due_p}, discordanze = {len(patto_discordanze)} }}",
        "",
        "vestigi = [",
    ]
    for v in patto:
        f = ", ".join(f'"{x}"' for x in v["fonti"])
        cd = f'cd = {v["dc"]}, ' if v["dc"] is not None else ""
        righe.append(
            f'  {{ nome = "{v["nome"]}", livello = {v["livello"]}, epico = {"true" if v["livello"] == 0 else "false"}, '
            f'{cd}requisito = {"true" if v["requisito"] else "false"}, fonti = [{f}] }},'
        )
    righe += ["]", ""]
    for d in patto_discordanze:
        righe += ["[[patto.discordanze]]", f'nome = "{d["nome"]}"', ""]
    righe += [
        "[truename]",
        'fonti = ["dndtools"]',
        'nota = "enunciati del truenaming (Tome of Magic): solo nome, lessico e livello; PCGen non elenca gli enunciati (ha solo i privilegi di classe del Truenamer), quindi ogni voce ha la sola dndtools, dichiarata (ADR-0126 D-D); la pagina serve l\'apostrofo dei possessivi come carattere di sostituzione e nei dati torna apostrofo ASCII per inferenza dal modello lettera, carattere, s; i livelli dell\'elenco sono riscontrati per nome con le schede di dettaglio, e «Master of the Four Winds» ha nella scheda il titolo «Master the Four Winds»: si tiene il nome dell\'elenco; la deroga alle due fonti per dato viene da ADR-0126 D-D e dal nodo R-221"',
        f"conti = {{ voci = {len(truename)}, con_due_fonti = 0, con_una_fonte = {len(truename)} }}",
        "",
        "enunciati = [",
    ]
    for v in truename:
        righe.append(f'  {{ nome = "{v["nome"]}", lessico = "{v["lessico"]}", livello = {v["livello"]}, fonti = ["dndtools"] }},')
    righe += ["]", ""]
    righe += [
        "[incarnum]",
        'fonti = ["pcgen"]',
        'nota = "soulmeld del Magic of Incarnum: solo nome, classe e chakra, una voce per coppia classe-nome; la sola fonte è PCGen (moi_abilities.lst, voci base «Soulmeld»), dichiarata (ADR-0126 D-D e nodo R-221): srd.dndtools.org non ha un elenco dei soulmeld, solo le pagine delle classi; perimetro: le tre classi Incarnate, Soulborn e Totemist (restano fuori i soulmeld delle classi di prestigio e delle razze, come Necrocarnate e Totem Giant); alcuni soulmeld hanno due chakra e il Totemist ha in più la chakra del totem; il token spurio TotemistChakraXyX di PCGen non è una chakra e si scarta; essentia, legami e poteri non sono in questa tabella"',
        f"conti = {{ voci = {len(incarnum)}, nomi = {len({v['nome'] for v in incarnum})}, con_due_fonti = 0, con_una_fonte = {len(incarnum)} }}",
        "",
        "soulmeld = [",
    ]
    for v in incarnum:
        ch = ", ".join(f'"{c}"' for c in v["chakre"])
        righe.append(f'  {{ nome = "{v["nome"]}", classe = "{v["classe"]}", chakre = [{ch}], fonti = ["pcgen"] }},')
    righe += ["]", ""]
    for sottosistema, motivo in (
        ("poteri_psionici_per_nome", "non ancora cercato in questo giro (R-176 lotto B)"),
    ):
        righe += ["[[non_coperti]]", f'sottosistema = "{sottosistema}"', f'motivo = "{motivo}"', ""]
    destinazione.write_text("\n".join(righe), encoding="utf-8")


def main(argv: list) -> int:
    if len(argv) != 9:
        print("uso: estrai_sottosistemi.py <maneuvers.html> <tob_abilities.lst> <mysteries.html> <tm_spells.lst> "
              "<vestiges.html> <tm_abilities.lst> <utterances.html> <moi_abilities.lst>", file=sys.stderr)
        return 2
    pc = manovre_pcgen(Path(argv[2]))
    dnd = manovre_dndtools(Path(argv[1]), frozenset(chiave_nome(n) for (_, n) in pc))
    manovre, discordanze = [], []
    dnd = {(d, chiave_nome(n)): (v, n) for (d, n), v in dnd.items()}
    pc = {(d, chiave_nome(n)): (v, n) for (d, n), v in pc.items()}
    tutte = sorted(set(dnd) | set(pc), key=lambda k: (k[0], k[1]))
    for chiave in tutte:
        disc, _ = chiave
        nome = (dnd.get(chiave) or pc[chiave])[1]
        a = dnd[chiave][0] if chiave in dnd else None
        b = pc[chiave][0] if chiave in pc else None
        if a and b:
            if a[1] != b[1] or a[0] != b[0]:
                discordanze.append({"nome": nome, "disciplina": disc,
                                    "dndtools": f'"{a[0]}/{a[1]}"', "pcgen": f'"{b[0]}/{b[1]}"'})
                continue
            fonti = ["dndtools", "pcgen"]
            tipo, livello = a
        else:
            tipo, livello = a or b
            fonti = ["dndtools"] if a else ["pcgen"]
        manovre.append({"nome": nome, "disciplina": disc, "tipo": tipo,
                        "livello": livello, "fonti": fonti})
    ombra, solo_pcgen = unisci_misteri(misteri_dndtools(Path(argv[3])), misteri_pcgen(Path(argv[4])))
    if solo_pcgen:
        print(f"misteri solo in PCGen: {solo_pcgen}")
    patto, patto_discordanze, patto_solo_pcgen = unisci_vestigi(vestigi_dndtools(Path(argv[5])), vestigi_pcgen(Path(argv[6])))
    if patto_solo_pcgen or patto_discordanze:
        print(f"vestigi solo in PCGen: {patto_solo_pcgen}; discordanze: {[d['nome'] for d in patto_discordanze]}")
    truename = enunciati_dndtools(Path(argv[7]))
    incarnum = soulmeld_pcgen(Path(argv[8]))
    scrivi(manovre, discordanze, ombra, patto, patto_discordanze, truename, incarnum, Path(__file__).resolve().parents[3] / "sistemi/dnd35/dati/sottosistemi_residui.toml")
    print(f"voci {len(manovre)}, due fonti {sum(len(v['fonti']) == 2 for v in manovre)}, "
          f"una fonte {sum(len(v['fonti']) == 1 for v in manovre)}, discordanze {len(discordanze)}; "
          f"misteri delle ombre {len(ombra)}; vestigi {len(patto)} ({sum(len(v['fonti']) == 2 for v in patto)} a due fonti); "
          f"enunciati del truenaming {len(truename)} (una fonte); soulmeld {len(incarnum)} (una fonte)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
