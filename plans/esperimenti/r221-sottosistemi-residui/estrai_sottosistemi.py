"""R-221: estrae nomi, disciplina, tipo e livello delle manovre dei Tome of Battle.

Fonti (cache fuori dal repo, in /tmp/est/r221):
- srd.dndtools.org, srd/magic/bladeMagic/maneuvers.html (elenco per livello)
- srd.dndtools.org, srd/magic/shadowMagic/mysteries.html (elenco dei misteri per percorso)
- PCGen (BahamutDragon/pcgen, data/35e), tome_of_battle/tob_abilities.lst e tome_of_magic/tm_spells.lst (solo campi di chiave e di tipo)

Non copia testo di regola: le descrizioni non si leggono. Scrive solo
sistemi/dnd35/dati/sottosistemi_residui.toml. Lanciare con: python3 -I <questo file> <maneuvers.html> <tob_abilities.lst> <mysteries.html> <tm_spells.lst>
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


def scrivi(manovre: list, discordanze: list, ombra: list, destinazione: Path) -> None:
    righe = [
        "# Scritto da plans/esperimenti/r221-sottosistemi-residui/estrai_sottosistemi.py:",
        "# non si modifica a mano. Fonti: srd.dndtools.org (elenco manovre) e PCGen (tob_abilities.lst).",
        "# Solo nomi, disciplina, tipo e livello: nessuna descrizione di regola.",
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
    righe += ["]", "", "[[non_coperti]]", 'sottosistema = "truename"', 'motivo = "elenco dei nomi non trovato nelle pagine dndtools lette"', ""]
    for sottosistema, motivo in (
        ("patto", "non ancora cercato in questo giro"),
        ("incarnum", "non ancora cercato in questo giro"),
        ("poteri_psionici_per_nome", "non ancora cercato in questo giro (R-176 lotto B)"),
    ):
        righe += ["[[non_coperti]]", f'sottosistema = "{sottosistema}"', f'motivo = "{motivo}"', ""]
    destinazione.write_text("\n".join(righe), encoding="utf-8")


def main(argv: list) -> int:
    if len(argv) != 5:
        print("uso: estrai_sottosistemi.py <maneuvers.html> <tob_abilities.lst> <mysteries.html> <tm_spells.lst>",
              file=sys.stderr)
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
    scrivi(manovre, discordanze, ombra, Path(__file__).resolve().parents[3] / "sistemi/dnd35/dati/sottosistemi_residui.toml")
    print(f"voci {len(manovre)}, due fonti {sum(len(v['fonti']) == 2 for v in manovre)}, "
          f"una fonte {sum(len(v['fonti']) == 1 for v in manovre)}, discordanze {len(discordanze)}; "
          f"misteri delle ombre {len(ombra)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
