#!/usr/bin/env python3
"""Fascicoli brevi della scaramuccia: il testo viene dai tre file ARC08-05/06/07,
i disegni a trattini diventano i disegni veri e i fogli diventano tabelle.

    python3 fascicoli.py CARTELLA_MAPPE MOMENTI_PDF CARTELLA_USCITA
    python3 fascicoli.py --media CARTELLA_MAPPE_MEDIA CARTELLA_USCITA
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pymupdf
import typst

ARCO = Path(__file__).resolve().parents[3] / "08_La Battaglia Di Hammerfist"

TESTA = r'''#set page(paper: "a4", margin: (x: 13mm, top: 12mm, bottom: 12mm),
  numbering: "1", number-align: right)
#set text(font: "Libertinus Serif", size: 10pt, lang: "it")
#set par(justify: false, leading: 0.55em, spacing: 0.75em)
#show heading.where(level: 1): it => block(below: 6pt, text(size: 17pt, fill: rgb("#6b1f14"), it.body))
#show heading.where(level: 2): it => block(above: 9pt, below: 5pt, sticky: true, text(size: 12.5pt, fill: rgb("#6b1f14"), it.body))
#show heading.where(level: 3): it => block(above: 7pt, below: 4pt, sticky: true, text(size: 11pt, it.body))
#set table(stroke: 0.5pt + luma(120), inset: 4pt)
#show table: set text(size: 9.5pt)
#show figure: set block(breakable: false)
#show table: set block(breakable: false)
#show quote: it => block(above: 4pt, below: 6pt, fill: rgb("#f2ead8"), inset: 7pt, width: 100%, breakable: false, it.body)
#let blockquote(body) = quote(block: true, body)
#let horizontalrule = line(length: 100%, stroke: 0.4pt)
#let q = box(width: 4.2mm, height: 4.2mm, stroke: 0.8pt, baseline: 0.8mm)
#let gq = box(width: 6.5mm, height: 6.5mm, stroke: 1pt, baseline: 1.5mm)
#let caselle(n) = range(n).map(i => gq + h(if calc.rem(i + 1, 5) == 0 { 3mm } else { 1mm })).join()
#let riga = box(width: 100%, height: 8mm, stroke: (bottom: 0.5pt + luma(110)))
'''


def leggi(numero):
    testo = next(ARCO.glob(f"ARC08-{numero}-*.md")).read_text()
    return re.sub(r"<!--.*?-->", "", testo, flags=re.S)


def sezione(testo, titolo, fine=r"\n## "):
    corpo = testo[testo.index(titolo):]
    taglio = re.search(fine, corpo[len(titolo):])
    return corpo if not taglio else corpo[: len(titolo) + taglio.start()]


def in_typst(markdown, blocchi):
    """md -> typst con pandoc; ogni blocco fra ``` diventa il sostituto, in ordine."""
    conta = iter(range(len(blocchi)))
    md = re.sub(r"\n```.*?\n```", lambda _: f"\n\nXXBLOCCO{next(conta)}XX\n", markdown, flags=re.S)
    typ = subprocess.run(["pandoc", "-f", "markdown", "-t", "typst", "--wrap=none"], input=md,
                         capture_output=True, text=True, check=True).stdout
    for i, sostituto in enumerate(blocchi):
        typ = typ.replace(f"XXBLOCCO{i}XX", sostituto)
    typ = re.sub(r"(?m)^<[^>\n]+>\n", "", typ)          # etichette dei titoli
    typ = re.sub(r"(?m)^(.*#strong\[Da leggere ad alta voce\.\].*)$", r"#block(sticky: true)[\1]", typ)
    return typ


def foglio(testo, nome):
    """Un foglio di coppia a pagina intera, da scrivere a matita."""
    blocco = re.search(r"```\n(.*?)\n```", sezione(testo, f"## Il foglio dei {nome}"), re.S).group(1)
    ordini = re.findall(r"(?m)^(Colpire|Caricare|Tenere) +(rosso \+ \d+|non si tira) +(bianco \+ \d+)", blocco)
    gesti = re.search(r"GESTO(.*?)\n\n", blocco, re.S).group(1)
    gesti = [re.split(r" {2,}", r.strip(), maxsplit=1) for r in gesti.strip().splitlines()]
    turni = re.findall(r"(?m)^ +(\d) +\| (\w+) +\| (\w+)", blocco)
    out = ["#set text(size: 11.5pt)\n#show table: set text(size: 11.5pt)\n#set table(inset: 5.5pt)\n", f"= Il foglio dei {nome}\n"]
    if nome == "Veterani":
        chi = "Yrsa e Harbek"
    else:
        chi = "Dara e Nala"
    out.append(f"*{chi}.*\n")
    out.append("#table(columns: (1fr, 1fr, 1fr), [*Ordine del reparto*], [*Dado rosso*], [*Dado bianco*], "
               + " ".join(f"[{a}], [{b}], [{c}]," for a, b, c in ordini) + ")\n")
    out.append("#table(columns: (22mm, 1fr), [*Chi*], [*Gesto dell'eroe*], "
               + " ".join(f"[{a}], [{b}]," for a, b in gesti) + ")\n")
    if nome == "Veterani":
        out.append("*Harbek, una volta ciascuno:* #h(2mm) #q colpo infuocato #h(4mm) #q barriera di lame #h(4mm) #q cura\n")
    out.append("#q Nala ha cantato: da adesso +1 a tutti i dadi del reparto. \\\n#v(1mm)#q L'altro reparto è caduto: da adesso −1 a tutti i dadi del reparto.\n")
    righe = " ".join(f"[*{r}*], [{g}], [{f}], [ ], [ ], [ ]," for r, g, f in turni)
    out.append("#table(columns: (16mm, 18mm, 18mm, 26mm, 24mm, 1fr), rows: (auto, 18mm, 18mm, 18mm, 18mm), "
               "align: horizon, [*Round*], [*Guida*], [*Gesto*], [*Cerchio: dif./ass.*], [*Ordine*], "
               f"[*Che gesto, e contro chi*], {righe})\n")
    out.append("#grid(columns: (1fr, 1fr), gutter: 6mm,\n"
               "table(columns: (1fr, auto), [*Rosso, sulla difesa*], [*Briganti*], [più basso], [nessuno], [da uguale a +4], [1], [+5 a +9], [2], [+10 o più], [3]),\n"
               "table(columns: (1fr, auto), [*Bianco, sull'assalto*], [*Soldati persi*], [uguale o più alto], [nessuno], [più basso di 1-5], [1], [più basso di 6-10], [2], [11 o più], [3, eroe ferito]))\n")
    out.append("Eroe ferito (nel prossimo round, −2 a Combattere):\n#riga\n")
    return "#[\n" + "\n".join(out) + "\n]"


def giocatori(mappe, immagini):
    t = leggi("05")
    corpo = t[: t.index("## Il foglio dei Veterani")]
    disegno = lambda f, w, nota: f'#figure(image("{f}", width: {w}), caption: [{nota}], supplement: none, numbering: none)'
    blocchi = [
        disegno(immagini["a"], "84%", "Il tavolo pronto. Cerchi: i briganti. Quadrati: i nani. Tondi col volto: gli eroi. Il cerchio da solo, sulla riva lontana, è dove aspettano i Mazzieri."),
        "",
        disegno(immagini["b"], "68%", "Alla fine del round 1: restano 7 briganti a sinistra e 9 a destra, e in ogni coppia chi guidava ora fa il gesto.")
        + "\n\nLa fila delle caselle dei briganti sta in alto sulla mappa, non su questo foglio. Prima: nessuna barrata. Dopo: sei su diciotto.",
        "#table(columns: (1fr, 1fr, 1fr), [*Round 1*], [*Prima*], [*Dopo*], [Difesa / assalto], [], [20 / 30], [Ordine], [], [Colpire], "
        "[Che gesto, e contro chi], [], [Combattere, sinistra], [Soldati persi], [nessuno], [uno])",
    ]
    corpo = corpo.replace("«Il foglio dei Veterani» o «Il foglio dei\n   Balestrieri», più avanti", "«Il foglio dei Veterani» o «Il foglio dei\n   Balestrieri»")
    testo = in_typst(corpo.replace("# La scaramuccia al ponte\n", "", 1), blocchi)
    dadi = sezione(t, "## I due dadi")
    tabelle = re.findall(r"(?m)((?:^\|.*\|\n)+)", dadi)
    casi = sezione(t, "## Se succede questo")
    voci = re.split(r"\n(?=- )", casi.split("\n", 1)[1].strip())
    pro = ("= Il promemoria: tenetelo davanti\n\n#set text(size: 10.5pt)\n#grid(columns: (1fr, 1fr), gutter: 7mm,\n[*Rosso + ordine (o eroe), contro la difesa.*\n\n"
           + in_typst(tabelle[0], []) + "],\n[*Bianco + ordine, contro l'assalto.*\n\n" + in_typst(tabelle[1], []) + "])\n\n"
           + "#grid(columns: (1fr, 1fr), gutter: 7mm, [" + in_typst("\n".join(voci[:3]), []) + "], [" + in_typst("\n".join(voci[3:]), []) + "])\n")
    mappa = f'#set page(flipped: true, margin: 6mm, numbering: none)\n#image("{immagini["mappa"]}", width: 100%, height: 100%, fit: "contain")'
    seg = f'#set page(flipped: false, margin: 0mm)\n#image("{immagini["segnalini"]}", width: 210mm)'
    return "\n".join([
        TESTA, '= La scaramuccia al ponte', '#columns(2, gutter: 6mm)[', testo, ']',
        '#pagebreak(weak: true)', '#block(stroke: 1pt, inset: 10pt, width: 100%, height: 50%)[#[', pro, ']]',
        '#pagebreak()', foglio(t, "Veterani"), '#pagebreak()', foglio(t, "Balestrieri"),
        '#pagebreak()', mappa, '#pagebreak()', seg])


def master():
    t = leggi("06")
    t = re.sub(r" Conto a\s+tavolino, `\[GENERATO\]` da `scaramuccia\.py` \(20\.000 partite per riga\): manca ancora la prova al tavolo\.",
               " Sono conti al computer: manca la prova al tavolo.", t)
    annota = ("#table(columns: (1fr, 13mm, 13mm, 13mm, 13mm), rows: 9mm, [], [*Round 1*], [*Round 2*], [*Round 3*], [*Round 4*], "
              + " ".join(f"[{r}], [], [], [], []," for r in ("Minuti", "Caselle annerite", "Veterani persi", "Balestrieri persi")) + ")\n"
              + "\n".join(f"{r}\n#riga" for r in ("Regola cercata per più di 30 secondi, quale", "Qualcuno non sapeva che cosa fare: chi e quando",
                                                   "Il calcolo sbagliato più spesso", "Ho dovuto inventare una regola: quale", "Esito, e a che round")))
    testo = in_typst(t.replace("# La scaramuccia al ponte: il foglio del DM\n", "", 1), [annota])
    r = leggi("07")
    r = r[: r.index("## La battaglia media")].split("\n", 1)[1]
    minuti = ("Data #box(width: 40mm, stroke: (bottom: 0.5pt)) Esito #box(width: 50mm, stroke: (bottom: 0.5pt)) Finita al round #q 1 #q 2 #q 3 #q 4\n\n"
              "#table(columns: (1fr, auto, auto, auto, auto), [*Minuti*], [fino a 5], [6-9], [10-15], [più di 15], "
              + " ".join(f"[{n}], [#q], [#q], [#q], [#q]," for n in ("Preparazione", "Round 1", "Round 2", "Round 3", "Round 4")) + ")")
    due = "#riga\n#riga"
    resoconto = in_typst(r, [minuti, due, due, due, "#q sì #h(3mm) #q no #h(3mm) #q nessuno è stato ferito\n\nPerché\n#riga"])
    return "\n".join([TESTA, "= La scaramuccia al ponte: il foglio del DM", "#columns(2, gutter: 6mm)[", testo, "]",
                      "#pagebreak(weak: true)", "= Dopo la partita", resoconto])


def foglio_settore(testo, nome):
    """Il foglio di un settore della battaglia media, a pagina intera."""
    b = re.search(r"```\n(.*?)\n```", sezione(testo, f"## Il foglio del {nome}"), re.S).group(1)
    reparti = [n for n in re.findall(r"([A-Z][\w']*(?: di \w+)?)  +(?:□ ){5}□", b)]
    ordini = re.findall(r"(?m)^(Colpire|Caricare|Tenere) +(rosso \+ \d+|non si tira) +(bianco \+ \d+) +(rosso \+ \d+|non si tira) +(bianco \+ \d+)", b)
    gesti = re.search(r"GESTO(.*?)\n\nround", b, re.S).group(1)
    voci = []
    for r in gesti.strip().splitlines():
        parti = re.split(r" {2,}", r.strip(), maxsplit=1)
        if len(parti) == 2 and parti[0] in ("Yrsa", "Nala", "Harbek", "Dara", "tutti", "tutte"):
            voci.append(parti)
        else:
            voci[-1][1] += " " + r.strip()
    voci = [v for v in voci if "□" not in v[1]]   # le caselle da segnare stanno sotto la tabella
    primo, secondo = ("Yrsa", "Nala") if nome == "Mulino" else ("Harbek", "Dara")
    out = ["#set text(size: 11pt)\n#show table: set text(size: 10.5pt)\n", f"= Il foglio del {nome}\n",
           f"*{primo} e {secondo}.* #h(4mm) Le *tacche* si segnano sulla mappa, accanto al nome del settore: alla terza il settore cade.\n"]
    out.append("*Morale*, per tutti: si segna sulla mappa, col sassolino. Comincia da 2.\n")
    out.append("Soldati, annerite chi cade. " + " #h(6mm) ".join(f"*{r}* #h(2mm) #range(6).map(i => q).join(h(1mm))" for r in reparti) + "\n")
    out.append(f"#table(columns: (1fr, 1fr, 1fr, 1fr, 1fr), [*Ordine*], [*{reparti[0]}: rosso*], [*bianco*], [*{reparti[1]}: rosso*], [*bianco*], "
               + " ".join("[" + "], [".join(o) + "]," for o in ordini) + ")\nA ogni dado dei reparti sommate il morale, da −2 a +2.\n")
    out.append("#table(columns: (18mm, 1fr), [*Chi*], [*Gesto dell'eroe*], " + " ".join(f"[{a}], [{t}]," for a, t in voci) + ")\n")
    if nome == "Mulino":
        out.append("#q Nala ha cantato: da adesso +1 ai dadi dei due reparti.\n")
    else:
        out.append("*Harbek, una volta ciascuno:* #h(2mm) #q colpo infuocato #h(3mm) #q barriera di lame #h(3mm) #q cura #h(3mm) #q muro di pietra\n")
    righe = " ".join(f"[*{r}*], [#range(4).map(i => q).join(h(0.8mm))], [], [], [], []," for r in range(1, 7))
    out.append(f"#table(columns: (13mm, 24mm, 1fr, 1.3fr, 1fr, 1.3fr), rows: (auto, {', '.join(['12mm'] * 6)}), align: horizon, "
               f"[*Round*], [*Caduti qui*], [*Ordine {primo}*], [*Gesto {primo}*], [*Ordine {secondo}*], [*Gesto {secondo}*], {righe})\n"
               "Meno di 4 caduti nel settore: una tacca, salvo che siano caduti tutti e due i cerchi. Oltre 4 non serve segnare. "
               + ("Contano anche i mercenari che Dara fa cadere qui.\n" if nome == "Mulino" else "Quelli che Dara fa cadere al Mulino contano al Mulino.\n"))
    out.append("#grid(columns: (1fr, 1fr), gutter: 6mm,\n"
               "table(columns: (1fr, auto), [*Rosso, sulla difesa*], [*Mercenari*], [più basso], [nessuno], [da uguale a +4], [1], [+5 a +9], [2], [+10 o più], [3]),\n"
               "table(columns: (1fr, auto), [*Bianco, sull'assalto*], [*Soldati persi*], [uguale o più alto], [nessuno], [più basso di 1-5], [1], [più basso di 6-10], [2], [11 o più], [3, eroe ferito]))\n")
    out.append("Eroe ferito (nel prossimo round, −2 a Combattere):\n#riga\n")
    return "#[\n" + "\n".join(out) + "\n]"


def media_giocatori():
    t = leggi("08")
    corpo = t[: t.index("## Come si gioca il duello")].replace("# Il mulino e il granaio\n", "", 1)
    prima = ("#table(columns: (1fr, 1fr, 1fr), [*Prima*], [*La Guardia, Yrsa*], [*I Veterani, Nala*], "
             "[Mercenari davanti], [11], [11], [Soldati], [6], [6], [Chi attacca chi], [Guardia e Yrsa: il cerchio di sinistra], [Veterani: il cerchio di destra], [Gesto], [Combattere], [cantare: +1 ai due reparti])")
    dopo = ("#table(columns: (1fr, 1fr, 1fr), [*Dopo*], [*La Guardia*], [*I Veterani*], [Mercenari davanti], [9], [10], [Soldati], [6], [5])\n\n"
            "Sul foglio del Mulino, round 1: tre caselle annerite su quattro in «Caduti qui», un soldato annerito ai Veterani di Nala. Sulla mappa: *una tacca* su tre al Mulino.")
    mappa = ('#place(auto, float: true, scope: "parent", figure(image("tavolo.png", width: 68%), '
             'caption: [Il tavolo pronto. Il mulino a sinistra, il granaio a destra.], supplement: none, numbering: none))')
    # celle un filo più strette dei 6pt di pandoc: le regole devono stare nelle pagine 1-3
    testo = in_typst(corpo, [mappa, prima, dopo]).replace("inset: 6pt", "inset: 4.5pt")
    testo = testo.replace("#strong[Tutti:]", "#block(sticky: true)[#strong[Tutti:]]")
    duello = "## Come si gioca il duello" + sezione(t, "## Come si gioca il duello", r"\n## Il foglio")[len("## Come si gioca il duello"):]
    modulo = ("#table(columns: (16mm, 1fr, 34mm), rows: (auto, 12mm, 12mm), align: horizon, [*Chi*], [*Punti ferita*], [*Incantesimi*], "
              "[], [], [#q colpo \\\n#q barriera], [], [], [#q #q suggestione])\n\nGiri: #q 1 #h(2mm) #q 2 #h(2mm) #q 3 #h(2mm) #q 4 #h(8mm) Ordine dei turni\n#riga")
    duello = in_typst(duello.replace("## Come si gioca il duello", "", 1), [modulo]).replace("inset: 6pt", "inset: 4.5pt")
    dadi = sezione(t, "## I due dadi")
    tabelle = re.findall(r"(?m)((?:^\|.*\|\n)+)", dadi)
    voci = re.split(r"\n(?=- )", sezione(t, "## Se succede questo").split("\n", 1)[1].strip())
    pro = ("= Il promemoria: tenetelo davanti\n\n#set text(size: 10.5pt)\n#grid(columns: (1fr, 1fr), gutter: 7mm,\n[*Rosso + ordine (e morale) o eroe, contro la difesa.*\n\n"
           + in_typst(tabelle[0], []) + "],\n[*Bianco + ordine e morale, contro l'assalto.*\n\n" + in_typst(tabelle[1], []) + "])\n\n"
           + "*Alla fine del round*, settore per settore: meno di 4 mercenari caduti, una tacca, salvo che siano caduti tutti e due i cerchi. Alla terza il settore cade.\n\n"
           + "#grid(columns: (1fr, 1fr), gutter: 7mm, [" + in_typst("\n".join(voci[:2]), []) + "], [" + in_typst("\n".join(voci[2:]), []) + "])\n")
    piena = lambda f: f'#pagebreak()\n#set page(flipped: true, margin: 6mm, numbering: none)\n#image("{f}", width: 100%, height: 100%, fit: "contain")'
    return "\n".join([
        TESTA, "= Il mulino e il granaio", "#columns(2, gutter: 6mm)[", "#set text(size: 9.6pt)\n#set par(leading: 0.5em, spacing: 0.65em)", testo, "]",
        "#pagebreak(weak: true)", "= Come si gioca il duello", "#columns(2, gutter: 6mm)[", "#set text(size: 9.4pt)\n#set par(leading: 0.48em, spacing: 0.6em)\n#show table: set text(size: 9pt)", duello, "]",
        "#pagebreak(weak: true)", "#block(stroke: 1pt, inset: 10pt, width: 100%)[#[", pro, "]]",
        "#pagebreak()", foglio_settore(t, "Mulino"), "#pagebreak()", foglio_settore(t, "Granaio"),
        piena("battaglia.png"), piena("duello.png"),
        '#pagebreak()\n#set page(flipped: false, margin: 0mm)\n#image("segnalini.png", width: 297mm)' if False else
        '#pagebreak()\n#set page(flipped: true, margin: 0mm)\n#image("segnalini.png", width: 297mm)'])


def media_master():
    t = leggi("09")
    t = t[t.index("# Il mulino"):]
    t = re.sub(r" Conto a\s+tavolino, `\[GENERATO\]` da `battaglia_media\.py` \(20\.000 partite per riga\):\s+manca ancora la prova al tavolo\.",
               " Sono conti al computer: manca la prova al tavolo.", t)
    t = re.sub(r"Conto a tavolino, `\[GENERATO\]` da `duello_capitano\.py` \(20\.000 duelli\s+per riga\), coi", "Conti al computer, coi", t)
    for da, a in (("cinque copie di `ARC08-08`, senza le ultime tre pagine: quattro ai giocatori, una per voi", "cinque copie delle pagine 1-4 del fascicolo dei giocatori (le regole e il duello): quattro ai giocatori, una per voi. Della pagina 5 (il promemoria), due copie: una per settore"),
                  ("una copia sola delle ultime tre: il duello, il foglio del Mulino, quello del Granaio", "due copie delle pagine 6 e 7, i fogli del Mulino e del Granaio, su fogli separati: una a giocatore"),
                  ("l'ultima pagina di `ARC08-07`, la parte sul mulino e il granaio: si compila alla fine", "questo fascicolo, solo per voi: l'ultima pagina si compila alla fine"),
                  ("la mappa della battaglia e quella del duello, un A4 ciascuna", "i due fogli delle mappe, solo fronte e in orizzontale: la battaglia e il duello"),
                  ("i segnalini da ritagliare:", "il foglio dei segnalini, solo fronte, da ritagliare:"),
                  ("Poi compilate insieme la seconda parte di `ARC08-07`", "Poi compilate insieme la pagina «Dopo la battaglia»"),
                  ("`ARC08-08`", "il fascicolo dei giocatori"), ("in il fascicolo", "nel fascicolo"), ("di il fascicolo", "del fascicolo")):
        t, n = re.subn(r"\s+".join(map(re.escape, da.split())), a, t)
        assert n or " il fascicolo" in da, da
    annota = ("#table(columns: (1fr, 9mm, 9mm, 9mm, 9mm, 9mm, 9mm), rows: 9mm, [], [*R1*], [*R2*], [*R3*], [*R4*], [*R5*], [*R6*], "
              + " ".join(f"[{r}]," + " []," * 6 for r in ("Minuti", "Caduti Mulino", "Caduti Granaio", "Morale")) + ")\n"
              + "\n".join(f"{r}\n#riga" for r in ("Urgenza: chi è andato", "Duello: a che round, chi, giri, esito, minuti", "Muro di pietra: a che round, è servito",
                                                   "Regola cercata per più di 30 secondi, quale", "Il calcolo sbagliato più spesso", "Ho dovuto inventare una regola: quale", "Esito")))
    t = t.replace("# Il mulino e il granaio: il foglio del DM\n", "", 1)
    conduci = sezione(t, "## Conduci il round")      # una pagina sola, a colonna intera
    prima, dopo = (in_typst(p, b) for p, b in zip(t.split(conduci), ([], [annota])))
    conduci = in_typst(conduci.split("\n", 1)[1], []).replace("inset: 6pt", "inset: 4.5pt")
    r = leggi("07")
    r = r[r.index("## La battaglia media"):].split("\n", 1)[1]
    r = r.replace("Si compila come la prima parte, sugli appunti di `ARC08-09` §6.", "Si compila subito dopo la battaglia, con quello che avete annotato.")
    esito = ("Data #box(width: 35mm, stroke: (bottom: 0.5pt)) #h(3mm) Esito: #q vinta #q mezza vittoria #q persa\n\n"
             "Tacche alla fine: Mulino #q #q #q #h(4mm) Granaio #q #q #q #h(4mm) Minuti in tutto #box(width: 25mm, stroke: (bottom: 0.5pt))\n\n"
             "Duello: #q non giocato #q vinto #q perso #h(4mm) Chi #box(width: 45mm, stroke: (bottom: 0.5pt)) round #box(width: 10mm, stroke: (bottom: 0.5pt)) giri #box(width: 10mm, stroke: (bottom: 0.5pt)) minuti #box(width: 10mm, stroke: (bottom: 0.5pt))")
    regole = ("Morale di partenza 2: #q sì #q no. Perché\n#riga\nMuro di pietra e ispirare competenza: #q sì #q no. Perché\n#riga")
    casi = re.findall(r"(?m)^(.*?\?) +□ sì +□ no +□ mai$", r)   # le sette regole di prova, lette dal foglio
    sette = " \\\n".join(f"{c} #q sì #q no #q mai" for c in casi)
    fine = in_typst(r, [esito, regole, sette])
    return "\n".join([TESTA, "= Il mulino e il granaio: il foglio del DM", "#columns(2, gutter: 6mm)[", prima, "]",
                      "#pagebreak(weak: true)", "= Conduci il round", conduci,
                      "#pagebreak(weak: true)", "#columns(2, gutter: 6mm)[", "#set text(size: 9.5pt)\n#set par(leading: 0.48em, spacing: 0.6em)\n#show table: set text(size: 9pt)", dopo, "]",
                      "#pagebreak(weak: true)", "= Dopo la battaglia", fine])


def scrivi(uscita, prefisso, immagini_in, sorgenti):
    with tempfile.TemporaryDirectory() as cartella:
        c = Path(cartella)
        immagini_in(c)
        uscita.mkdir(parents=True, exist_ok=True)
        for nome, sorgente in sorgenti:
            (c / f"{nome}.typ").write_text(sorgente)
            pdf = uscita / f"{prefisso}-{nome}.pdf"
            typst.compile(str(c / f"{nome}.typ"), output=str(pdf))
            print(pdf.name, pymupdf.open(pdf).page_count, "pagine")


def main_media(mappe, uscita):
    mappe = Path(mappe)

    def immagini(c):
        for da, a in (("mappa-battaglia-A4", "battaglia"), ("mappa-duello-A4", "duello"), ("segnalini-media-A4", "segnalini")):
            pymupdf.open(mappe / f"{da}.pdf")[0].get_pixmap(dpi=300).save(c / f"{a}.png")
        pagina = pymupdf.open(mappe / "mappa-battaglia-A4.pdf")[0]
        r = pagina.rect
        pagina.get_pixmap(dpi=300, clip=pymupdf.Rect(0, r.height * 0.02, r.width, r.height * 0.72)).save(c / "tavolo.png")

    scrivi(Path(uscita), "battaglia-media", immagini, (("giocatori", media_giocatori()), ("master", media_master())))


def main(mappe, momenti, uscita):
    mappe, uscita = Path(mappe), Path(uscita)
    with tempfile.TemporaryDirectory() as cartella:
        c = Path(cartella)
        doc = pymupdf.open(momenti)
        for i, k in enumerate("ab"):
            doc[i].get_pixmap(dpi=300, clip=pymupdf.Rect(0, 28, 241, 302)).save(c / f"{k}.png")
        shutil.copy(mappe / "mappa-A4.png", c / "mappa.png")
        pymupdf.open(mappe / "segnalini.pdf")[0].get_pixmap(dpi=300).save(c / "segnalini.png")
        immagini = {"a": "a.png", "b": "b.png", "mappa": "mappa.png", "segnalini": "segnalini.png"}
        uscita.mkdir(parents=True, exist_ok=True)
        for nome, sorgente in (("giocatori", giocatori(mappe, immagini)), ("master", master())):
            (c / f"{nome}.typ").write_text(sorgente)
            pdf = uscita / f"scaramuccia-{nome}.pdf"
            typst.compile(str(c / f"{nome}.typ"), output=str(pdf))
            print(pdf.name, pymupdf.open(pdf).page_count, "pagine")


if __name__ == "__main__":
    if sys.argv[1] == "--media":
        main_media(*sys.argv[2:4])
    else:
        main(*sys.argv[1:4])
