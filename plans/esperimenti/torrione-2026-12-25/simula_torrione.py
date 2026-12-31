#!/usr/bin/env python3
"""Simulatore: scontro al torrione (Scena 4, Fase 2 «Dopo l'allarme») e fuga dagli orchi.

Regole come da ARC08-DEF-1-OMBRA-SULLA-MONTAGNA.md, Scena 4 Fase 2 (righe ~740-1045):
- soglia di LOST: sergente sotto 25 pf, oppure 4 scout morti (fine round);
- dal round successivo: il sergente suona il corno (se non e' silenziato) e,
  sotto 25 pf, fugge; due guardie corrono ai tornanti (24 m a round, 6 sulla
  ghiaia) e gridano al 3° round dopo la soglia: il grido e' il corno della pattuglia;
- dal corno (round H): pattuglia (3 goblin su worg) al round H+7, se viva;
  cinquanta orchi al crinale al round H+10 (il d10 sul tavolo, fisso);
- orchi: 6 m a round, 24 in piano (corsa), 6 sulla ghiaia; danno 2d4+6;
- primo colpo dei PG: i dormienti si svegliano tutti;
- Equilibrio (scheda): Nala +4, Borin/Harbek −5 (Des +1, armatura −6, verificata
  su Thorin Runaforte, la scheda con Des +1 e armatura −6), Yrsa −5 (NON verificata:
  non c'e' la sua scheda in ABILITA-PREGEN.md), Dara +4 (Des +4, nessuna penalita');
- «Quando si parte» (round dal corno, al piu' tardi): Dara 6 (cima), Borin e
  Harbek 8 (piede, armatura pesante), Yrsa 9 (piede), Nala 10 (fuoco);
  se la torre e' sgombra prima, si parte subito; se la pattuglia e' viva e
  arrivata, sbarra l'imbocco e nessuno parte (CANONE del master: la pattuglia tappa
  l'imbocco);
- ritirata: una prova di Destrezza contrapposta a quella dell'orco (+1), a pari
  vince l'eroe (Dex: Borin, Harbek, Yrsa +1; Dara, Nala +4); chi perde e' preso,
  due orchi (2d4+6) a round; ritenta la prova ogni round, se riesce e' via;
- ghiaia: i «bravi» passano senza prova (passo sicuro); i «male» scendono di
  corsa e tirano Equilibrio CD 10 a ogni tratto di ghiaia: fallire di 5 o piu' =
  caduta, 3d6, e si atterra sul tornante di sotto (la prova si rifa' da li');
- chi e' ancora sulla torre quando arrivano gli orchi: circondato, perde per
  round 50 (Nala, Dara), 20 (Borin, Harbek: INFERRED, il master non lo dice), 5 (Yrsa).

Seme fisso (20261225).

Assunzioni INFERRED da dichiarare al DM:
- l'imbocco e' il punto 0 del sentiero di 150 m; i tornanti alternano 10 m di
  pietra e 10 m di ghiaia a partire da quelli piani;
- il sergente attacca con le sue due spade come da scheda (GS 6, CA 21, 50 pf);
- Nala spende l'azione in Silenzio sul sergente: Volonta' d20+6 contro CD 16,
  Silenzio riuscito se il sergente fallisce (il TS del master).
"""
import argparse
import math
import random

SEME = 20261225
PAT_ARRIVA = 7          # round dal corno: la pattuglia arriva (d10 sul tavolo)
ORC_ARRIVA = 10         # round dal corno: gli orchi sul crinale
CORRIDORI_GRIDO = 2     # round dopo la soglia: il grido dei corridori (testo: «al 2° round gridano»)
INCONTRO_ROUND = 3      # round di cengia prima dell'incontro con la pattuglia che sale (INFERRED)
WORG_CONTATTO = 1       # Ascoltare del worg (+7) con 18 m di distanza (−6): +1
MS_BONUS = {"Dara": 19, "Nala": 14, "Harbek": -5, "Borin": -5, "Yrsa": -5}   # Muoversi Silenziosamente, testo
WORG_INI = 2            # iniziativa del worg (Des +2), pattuglia()
BENE_LIKE = ("bene", "uniti")   # «bene» e «bene e uniti» giocano allo stesso modo, salvo l'attesa
PASSO_TESTO = 12.0      # passo di discesa del testo: 12 m a round (220 m, 19 round)
P_GRIDO_90M = 0.40      # la pattuglia sente il grido a 90 m: Ascoltare CD 20, worg +7 -> d20 >= 13 (8/20)
BENE_PRIMA_PATTUGLIA = False  # scelta di chi gioca bene (sensibilita': False = come prima)
BENE_OFF = 1            # chi gioca bene esce il round dopo il corno (il corno e' il round 1 del conteggio)
def arrivo_imbocco(s, ci):
    """Conteggio dei round inclusi (testo): partire al round s e impiegare ci round vuol dire
    essere all'imbocco alla FINE del round s+ci-1 (es. Dara: parte al 6, 6..10, fine del 10)."""
    return s + ci - 1
CENGIA_CI = {"Nala": 1, "Yrsa": 2, "Harbek": 3, "Borin": 3, "Dara": 5}  # rounds dal torrione all'imbocco (testo)
SOGLIA_SERG = 25        # pf del sergente: sotto, suona (se puo') e fugge
LOST_SCOUT = 4          # scout morti per la soglia
ORC_PIANO, ORC_GHIAIA = 24.0, 6.0
ORC_ATK, ORC_MOD = 9, 6  # +9 con falcione, 2d4+6
ORC_DEX = 1             # Destrezza contrapposta degli orchi
CENGIA_M = 220.0        # lunghezza della cengia, m (4 fogli: 54+60+51+55; REGOLE-4-FOGLI, DM 25/12)
QUOTA_CIMA_M = 60.0     # quota del ciglio in cima; il fondo e' 0 (tutto il dislivello della cengia)
SENT = CENGIA_M
RIFL_CD, SCAL_CD = 15, 15   # TS Riflessi per non cadere (20 se spinto), Scalare per risalire
CIRCONDATI = {"Nala": 50, "Dara": 50, "Borin": 20, "Harbek": 20, "Yrsa": 5}


def contesa(rng, bon_a, bon_b):
    """Prova contrapposta (main #1125): d20+bonus contro d20+bonus. Vince il totale piu' alto;
    a pari totale vince il bonus piu' alto; a pari bonus l'eroe si ritira (vince lui).
    Restituisce True se vince a."""
    ta = rng.randint(1, 20) + bon_a
    tb = rng.randint(1, 20) + bon_b
    if ta != tb:
        return ta > tb
    if bon_a != bon_b:
        return bon_a > bon_b
    return True


def dadi(rng, n, s):
    return sum(rng.randint(1, s) for _ in range(n))


def attacco(rng, bonus, ca, dado, mod, crit_min, mult):
    """Un attacco SRD: 1 naturale manca, 20 colpisce; critico confermato con un secondo tiro."""
    nat = rng.randint(1, 20)
    if nat == 1:
        return 0
    if not (nat == 20 or nat + bonus >= ca):
        return 0
    n, s = dado
    danno = dadi(rng, n, s) + mod
    if nat >= crit_min and rng.randint(1, 20) + bonus >= ca:
        danno *= mult
    return danno


def equilibrio(rng, eq):
    """Equilibrio CD 10 su un tratto di ghiaia: 'ok', 'inciampo' (fallisce di 1-4) o 'caduta' (di 5+)."""
    tiro = rng.randint(1, 20) + eq
    if tiro <= 5:
        return "caduta"
    if tiro < 10:
        return "inciampo"
    return "ok"


def _p(nome, pf, ca, ini, spd, equil, atks, pg=False, riflessi=0, scalare=0, **extra):
    d = dict(nome=nome, pf=pf, pf_max=pf, ca=ca, ini=ini, spd=spd, equil=equil, atks=atks, pg=pg,
             riflessi=riflessi, scalare=scalare, appeso=False,
             vivo=True, fuori=False, morto=False, fuggito=False, dorme=False,
             svegliato=False, sergente=False, corre=False, attivo=False, silenziato=False,
             dex=0, ghiaia=spd, mult=4, parte=None, circ=0)
    d.update(extra)
    return d


def gruppo_base():
    """Nala, Harbek, Dara, Yrsa: i quattro giocatori (ipotesi di lavoro, da confermare)."""
    return [
        _p("Nala", 90, 20, 4, 6, 4, [(14, (1, 6), 3, 15, 2), (9, (1, 6), 3, 15, 2)],
           pg=True, dex=4, ghiaia=6, mult=4, parte=10, silenzio=True, riflessi=14, scalare=2),
        _p("Harbek", 114, 22, 1, 6, -5, [(13, (1, 8), 5, 20, 2), (8, (1, 8), 5, 20, 2)],
           pg=True, dex=1, ghiaia=6, mult=3, parte=8, circ=20, riflessi=5, scalare=-3),
        _p("Dara", 102, 20, 4, 6, 4, [(20, (1, 8), 6, 20, 3), (15, (1, 8), 6, 20, 3), (10, (1, 8), 6, 20, 3)],
           pg=True, dex=4, ghiaia=12, mult=4, parte=6, circ=50, riflessi=11, scalare=18),
        _p("Yrsa", 114, 32, 1, 9, -5, [(19, (1, 10), 18, 20, 3), (14, (1, 10), 18, 20, 3), (9, (1, 10), 18, 20, 3)],
           pg=True, dex=1, ghiaia=9, mult=3, parte=9, circ=5, riflessi=8, scalare=1),
    ]


def gruppo_con_borin():
    """Come sopra, ma Borin al posto di Harbek (la versione con il nano di DM)."""
    g = gruppo_base()
    g[1] = _p("Borin", 142, 26, 0, 6, -5, [(21, (1, 8), 9, 20, 3), (16, (1, 8), 9, 20, 3), (11, (1, 8), 9, 20, 3)],
              pg=True, dex=1, ghiaia=6, mult=3, parte=8, circ=20, riflessi=5, scalare=-1)
    return g


def scout(vedetta=False):
    """Sergente (A.4) e nove hobgoblin: due di guardia, sette dormienti.
    Con vedetta=True l'ultimo dormiente e' la vedetta in cima (variante C): gia' fra gli scout."""
    lst = [_p("Sergente", 50, 21, 4, 6, 0, [(11, (1, 8), 6, 19, 2), (6, (1, 8), 6, 19, 2)], sergente=True, svegliato=True)]
    for i in range(9):
        guardia = i < 2
        ved = vedetta and i == 8
        lst.append(_p(f"Hob{i+1}", 23, 19, 1, 6, 0, [(6, (1, 8), 1, 19, 2)],
                      svegliato=guardia or ved, dorme=not (guardia or ved), vedetta=ved, guardia=guardia))
    return lst


def pattuglia():
    """Tre goblin su tre worg. Goblin: scimitarra +7 (1d4, 18-20). Worg: morso +9 (1d8+4)."""
    lst = []
    for i in range(3):
        lst.append(_p(f"Goblin{i+1}", 42, 19, 4, 15, 0, [(7, (1, 4), 0, 18, 2)], svegliato=True))
        lst.append(_p(f"Worg{i+1}", 51, 14, 2, 15, 0, [(9, (1, 8), 4, 20, 2)], svegliato=True))
    return lst


def _ghiaia(x):
    return int(x // 10) % 2 == 1


def _precipita(rng, p, x):
    """Cade fino alla base: 1d6 ogni 3 m di quota del ciglio, max 20d6 (SRD Falling, 10 piedi)."""
    h = QUOTA_CIMA_M * (1 - min(x, CENGIA_M) / CENGIA_M)
    p["pf"] -= dadi(rng, min(20, math.ceil(h / 3)), 6)
    p["fuori"] = True
    if p["pf"] <= -10:
        p["vivo"], p["morto"] = False, True


def _scivola(rng, p, x, n, cadute):
    """Equilibrio fallito di 5+: TS Riflessi per afferrarsi al ciglio; se fallisce, cade alla base."""
    cadute.add(n)
    if rng.randint(1, 20) + p["riflessi"] >= RIFL_CD:
        p["appeso"] = True
    else:
        _precipita(rng, p, x)


SOGLIE = {
    # nome: (descrizione)
    "attuale": "sergente sotto 25 pf, o 4 scout morti (regola in vigore)",
    "serg_meta": "sergente a meta' pf o meno (<= 25 di 50)",
    "scout1": "primo scout morto",
    "scout2": "due scout morti",
    "serg_meta_o_scout2": "sergente a meta' pf o meno, o due scout morti",
    "serg_meta_o_scout1": "sergente a meta' pf o meno, o primo scout morto",
    "pg_meta": "un PG a meta' pf o meno (segnale di difficolta' dei PG, non del sergente)",
    "A_guardie": "sergente a meta' pf OPPURE le due guardie a terra (lettura adottata)",
    "B_guardie": "sergente a meta' pf E le due guardie a terra",
    "A_scout2": "sergente a meta' pf OPPURE due scout a terra (qualsiasi)",
    "B_scout2": "sergente a meta' pf E due scout a terra (qualsiasi)",
}
SERG_META = 25          # meta' di 50 pf (base del sergente)


def guardie_morte(sc):
    """Quante delle due guardie (quelle che girano e corrono ai tornanti) sono a terra."""
    return sum(1 for y in sc if y.get("guardia") and not y["vivo"])


def soglia_scattata(soglia, morti_scout, sergente, party=None, sc=None):
    """True quando la soglia di LOST e' raggiunta a fine round (il corno parte al turno successivo)."""
    if soglia == "attuale":
        return morti_scout >= LOST_SCOUT or sergente["pf"] < SOGLIA_SERG
    if soglia == "serg_meta":
        return sergente["pf"] <= SERG_META
    if soglia == "scout1":
        return morti_scout >= 1
    if soglia == "scout2":
        return morti_scout >= 2
    if soglia == "serg_meta_o_scout2":
        return sergente["pf"] <= SERG_META or morti_scout >= 2
    if soglia == "serg_meta_o_scout1":
        return sergente["pf"] <= SERG_META or morti_scout >= 1
    if soglia == "A_guardie":        # lettura adottata: sergente a meta' OPPURE due guardie a terra
        return sergente["pf"] <= SERG_META or guardie_morte(sc) >= 2
    if soglia == "B_guardie":        # sergente a meta' E due guardie a terra
        return sergente["pf"] <= SERG_META and guardie_morte(sc) >= 2
    if soglia == "A_scout2":         # sergente a meta' OPPURE due scout a terra (qualsiasi)
        return sergente["pf"] <= SERG_META or morti_scout >= 2
    if soglia == "B_scout2":         # sergente a meta' E due scout a terra
        return sergente["pf"] <= SERG_META and morti_scout >= 2
    if soglia == "pg_meta":
        return any(p["vivo"] and p["pf"] <= p["pf_max"] / 2 for p in party)
    raise ValueError(f"soglia ignota: {soglia}")


def partita(rng, strategia, party, patrol_viva=True, silenzio=True, orc_corsa=ORC_PIANO, max_r=120, variante="A", soglia="attuale", pat_top=False):
    """variante: A = il corno del sergente solo dopo la soglia (default, come il master);
    B = il sergente suona al suo primo turno ingaggiato (fermabile solo uccidendolo prima o con silenzio);
    C = come A, piu' la vedetta in cima (un dormiente, Hob9) che suona al round 1 ed e' fuori dalla mischia."""
    """Una partita: torre, corno, pattuglia, partenze, fuga. Restituisce l'esito e i round."""
    P = {p["nome"]: p for p in party}
    # pattuglia a 90 m (card 25/11): 6 round in salita a 15 m (testo); in cima (sensibilita'): 1d4 round
    # il corno e' il round 1: il round k del testo e' H+k-1
    pat_off = (rng.randint(1, 4) if pat_top else PAT_ARRIVA) - 1
    sc = scout(vedetta=(variante == "C"))
    pat = pattuglia() if patrol_viva else []
    H = None                 # round del corno (allarme)
    H_by = None              # chi suona: "sergente", "guardie", "vedetta"
    lost = None
    corre_da = None
    grido = None
    allarme = None           # round del primo colpo dei PG
    silenzio_usato = False
    patrol_attiva_r = None
    orc_r = None
    morti_scout = 0
    fuga = {}                # nome -> metri percorsi dall'imbocco
    partenze = {}            # nome -> round di partenza
    held = {}                # nome -> metri, chi tiene la presa sul sentiero
    arrivo = {}              # nome -> round in cui arriva all'imbocco (solo strategia bene)
    diario = {}              # nome -> arrivo all'imbocco, se la pattuglia era viva, se e' passato
    tie_fatti = set()
    visto = {}              # nome -> True se la pattuglia lo ha visto sulla cengia (si ferma)        # PG gia' passati attraverso il pareggio con la pattuglia
    escaped, cadute = set(), set()
    contatto = False
    orc_x = None
    orc_n, orc_hp = 50, 30
    r = 0
    while r < max_r:
        r += 1
        # 1) Il grido dei corridori: se il corno non e' suonato, la pattuglia lo sente
        if corre_da is not None and grido is None and r == corre_da + CORRIDORI_GRIDO:
            if any(y["vivo"] and y["corre"] for y in sc):
                grido = r
                if H is None and pat and rng.random() < (1.0 if pat_top else P_GRIDO_90M):
                    H = r
                    H_by = "guardie"
        # 2) Pattuglia e orchi, dal corno
        if H is not None and pat and patrol_attiva_r is None and r == H + pat_off:
            patrol_attiva_r = r
            for p in pat:
                p["attivo"] = True
        if H is not None and orc_x is None and r == H + ORC_ARRIVA - 1:
            orc_x = 0.0
            orc_r = r
        pat_attiva = [p for p in pat if p["vivo"] and p["attivo"]]
        attivi_torre = [y for y in sc if y["vivo"] and not y["fuggito"] and (y["sergente"] or y["svegliato"])]
        attivi_torre += pat_attiva
        torre = [p for p in party if p["vivo"] and not p["fuori"] and p["nome"] not in fuga]
        torre_sgombra = not attivi_torre
        # 3) Partenze: il round di partenza (tabella «Quando si parte», il bene esce subito),
        # poi il tempo di cengia (CENGIA_CI, conteggio dei round inclusi); all'imbocco passa
        # solo se la pattuglia non e' ancora sull'imbocco a quel round
        if H is not None:
            for p in torre:
                nome = p["nome"]
                if nome not in arrivo:
                    if torre_sgombra:
                        s_part = r
                    elif strategia == "uniti" and nome != "Dara":
                        # i tre aspettano Dara: partono il round dopo che lei e' passata all'imbocco;
                        # se lei e' morta o fuori, parte il bene; se e' bloccata e la pattuglia e' all'imbocco
                        # (round 6), vanno in quattro a affrontarla
                        d = P.get("Dara")
                        if "Dara" in partenze:
                            s_part = partenze["Dara"] + 1
                        elif d is None or not d["vivo"] or d["fuori"]:
                            s_part = H + BENE_OFF
                        elif r >= H + PAT_ARRIVA:
                            s_part = r
                        else:
                            s_part = None
                    elif strategia in BENE_LIKE:
                        s_part = H + BENE_OFF
                    else:
                        s_part = H + p["parte"] - 1     # «parte al piu' tardi al round k»: k = H+k-1
                    if s_part is not None and r >= s_part:
                        arrivo[nome] = arrivo_imbocco(max(r, s_part), CENGIA_CI.get(nome, 3))
                passa = bool(nome in arrivo and r >= arrivo[nome] and not pat_attiva)
                if (nome in arrivo and r >= arrivo[nome] and pat_attiva and patrol_attiva_r == r
                        and nome not in tie_fatti):
                    # pareggio: la pattuglia arriva all'imbocco nello stesso round (round 6 del testo).
                    # Conta l'iniziativa: d20+iniziativa del PG contro d20+2 del worg, a parita' vince il worg
                    tie_fatti.add(nome)
                    passa = rng.randint(1, 20) + p["ini"] > rng.randint(1, 20) + WORG_INI
                if nome in arrivo and r >= arrivo[nome] and nome not in diario:
                    diario[nome] = dict(arrivo=r, pattuglia_viva=bool(pat_attiva), passa=passa)
                if passa:
                    fuga[nome] = 0.0
                    partenze[nome] = r
        torre = [p for p in torre if p["nome"] not in fuga]
        # 4) Chi e' ancora sulla torre quando arrivano gli orchi
        if orc_x is not None and r > orc_r:
            for p in torre:
                contatto = True
                p["pf"] -= CIRCONDATI.get(p["nome"], 20)
                if p["pf"] <= -10:
                    p["vivo"], p["morto"] = False, True
                elif p["pf"] <= 0:
                    p["fuori"] = True
        # 5) Turni in iniziativa
        ordine = torre + attivi_torre
        ordine.sort(key=lambda x: -(rng.randint(1, 20) + x["ini"]))
        for x in ordine:
            if not x["vivo"] or x["fuggito"] or x["fuori"]:
                continue
            if x["pg"]:
                if x["nome"] in fuga:
                    continue
                if x["nome"] == "Nala" and strategia in BENE_LIKE and silenzio and not silenzio_usato and H is None:
                    s = next((y for y in sc if y["sergente"] and y["vivo"] and not y["fuggito"]), None)
                    if s is not None:
                        silenzio_usato = True
                        if rng.randint(1, 20) + 6 < 16:   # Volonta' del sergente contro CD 16
                            s["silenziato"] = True
                        continue
                # i corridori (guardie che scendono ai tornanti) sono fuori portata di mischia:
                # 24 m a round, dal round dopo la soglia; si colpiscono solo se la pattuglia non li ha gia' lasciati
                if strategia in BENE_LIKE:
                    cand = [y for y in sc if y["vivo"] and not y["fuggito"] and not y["corre"] and (y["sergente"] or y["svegliato"])]
                    cand += pat_attiva
                    cand.sort(key=lambda y: (0 if y["sergente"] else 1 if y["corre"] else 2, y["pf"]))
                    if pat_attiva and (BENE_PRIMA_PATTUGLIA or strategia == "uniti"):
                        # chi gioca bene sa che la pattuglia tappa l'imbocco: la colpisce per prima
                        ids = {id(q) for q in pat_attiva}
                        cand.sort(key=lambda y: 0 if id(y) in ids else 1)
                else:
                    cand = [y for y in sc if y["vivo"] and not y["fuggito"] and not y["corre"]] + pat_attiva
                    cand = [rng.choice(cand)] if cand else []
                if not cand:
                    continue
                t = cand[0]
                if allarme is None:          # il primo colpo sveglia i dormienti
                    allarme = r
                    for y in sc:
                        if y["dorme"]:
                            y["dorme"] = False
                            y["svegliato"] = True
                dan = sum(attacco(rng, b, t["ca"], dado, mod, cm, mu) for (b, dado, mod, cm, mu) in x["atks"])
                t["pf"] -= dan
                if t["pf"] <= 0:
                    t["vivo"] = False
                    if t in sc and not t["sergente"]:
                        morti_scout += 1
            else:
                if x.get("vedetta") and r == 1:
                    if H is None:
                        H = r             # la vedetta suona al primo round
                    continue
                if x["sergente"]:
                    if (lost is not None or variante == "B") and H is None and not x["silenziato"]:
                        H = r                 # il corno: l'allarme
                        H_by = "sergente"
                        # suonare costa la sua azione: niente attacco in questo turno
                        if x["pf"] < SOGLIA_SERG:
                            x["fuggito"] = True
                        continue
                    if x["pf"] < SOGLIA_SERG:
                        x["fuggito"] = True   # sotto la soglia fugge verso il campo
                        continue
                if x["corre"] or not x["svegliato"]:
                    continue                  # i corridori corrono, i dormienti dormono
                vivi = [p for p in torre if p["vivo"] and not p["fuori"] and p["nome"] not in fuga]
                if not vivi:
                    continue
                t = rng.choice(vivi)
                dan = sum(attacco(rng, b, t["ca"], dado, mod, cm, mu) for (b, dado, mod, cm, mu) in x["atks"])
                t["pf"] -= dan
                if t["pf"] <= -10:
                    t["vivo"], t["morto"] = False, True
                elif t["pf"] <= 0:
                    t["fuori"] = True
        # 6) Fine round: la soglia di LOST, i corridori
        if lost is None and soglia_scattata(soglia, morti_scout, sc[0], party, sc):
            lost = r
            guardie = [y for y in sc if y["vivo"] and not y["sergente"] and y["svegliato"] and not y["fuggito"]]
            for y in guardie[:2]:
                y["corre"] = True
            corre_da = r
        # 7) La fuga: gli orchi avanzano se nessuno tiene la presa
        if orc_x is not None and orc_n > 0 and not held:
            orc_x += ORC_GHIAIA if _ghiaia(orc_x) else orc_corsa
        act = [n for n in fuga if n not in escaped and P[n]["vivo"] and not P[n]["fuori"]]
        # contatto: solo il piu' indietro; a pari vince l'eroe
        while orc_x is not None and orc_n > 0 and act:
            rear = min(act, key=lambda n: fuga[n])
            if orc_x < fuga[rear]:
                break
            contatto = True
            vince = contesa(rng, P[rear]["dex"], ORC_DEX)
            if rear in held:
                if vince:
                    held.pop(rear)
                    escaped.add(rear)
                    act.remove(rear)
                    continue
                break
            if vince:
                escaped.add(rear)
                act.remove(rear)
                continue
            held[rear] = fuga[rear]
            break
        # chi tiene la presa: due orchi lo attaccano, lui colpisce gli orchi
        for n in list(held):
            p = P[n]
            for _ in range(2):
                if orc_n <= 0:
                    break
                p["pf"] -= attacco(rng, ORC_ATK, p["ca"], (2, 4), ORC_MOD, 18, 2)
            if p["pf"] <= -10:
                p["vivo"], p["morto"] = False, True
                held.pop(n)
            elif p["pf"] <= 0:
                p["fuori"] = True
                held.pop(n)
            else:
                orc_hp -= sum(attacco(rng, b, 16, dado, mod, cm, mu) for (b, dado, mod, cm, mu) in p["atks"])
                if orc_hp <= 0:
                    orc_n -= 1
                    orc_hp = 30
        # movimento di chi e' in fuga e non e' preso
        for n in list(fuga):
            p = P[n]
            if n in escaped or n in held or not p["vivo"] or p["fuori"]:
                continue
            # incontro con la pattuglia che sale (testo: «chi passa l'imbocco in tempo trova comunque la
            # pattuglia piu' in basso»; INFERRED). Dopo 3 round di cengia (90 m a 15 m in salita, 12 m in
            # discesa) il PG e' sulla pattuglia: Muoversi Silenziosamente (bonus del testo) contro Ascoltare
            # del worg (+7, −1 ogni 3 m, 18 m di distanza = +1). Se fallisce, e' visto e si ferma finche'
            # la pattuglia vive (ipotesi piu' semplice: niente combattimento sulla cengia).
            pat_vive = any(q["vivo"] for q in pat)
            if pat_vive and H is not None and n not in visto and r >= partenze.get(n, r) + INCONTRO_ROUND:
                visto[n] = not contesa(rng, MS_BONUS.get(n, 0), WORG_CONTATTO)
            if pat_vive and visto.get(n):
                continue
            x = fuga[n]
            if p["appeso"]:
                tiro = rng.randint(1, 20) + p["scalare"]
                if tiro >= SCAL_CD:
                    p["appeso"] = False          # risale sul sentiero, nessun passo questo round
                elif tiro <= SCAL_CD - 6:        # fallisce di 5 o piu'
                    _precipita(rng, p, x)
                continue
            if _ghiaia(x):
                # testo (apparato, SRD Scree): la ghiaia non toglie velocita'; il passo e' 12 m a round
                v = PASSO_TESTO if strategia in BENE_LIKE else p["ghiaia"]
                if strategia == "male":
                    e = equilibrio(rng, p["equil"])
                    if e == "caduta":
                        _scivola(rng, p, x, n, cadute)
                        continue
                    if e == "inciampo":
                        v = 0
            else:
                v = PASSO_TESTO if strategia in BENE_LIKE else p["spd"] * p["mult"]
            fuga[n] = x + v
            if fuga[n] >= SENT:
                escaped.add(n)
        # 8) Fine partita
        vivi_torre = [p for p in party if p["vivo"] and not p["fuori"] and p["nome"] not in fuga]
        fuga_aperta = [n for n in fuga if n not in escaped and P[n]["vivo"] and not P[n]["fuori"]]
        if H is None and torre_sgombra:
            break
        if not vivi_torre and not fuga_aperta:
            break
    morti = sorted(n for n, p in P.items() if p["morto"])
    nemici_vivi = any(y["vivo"] and not y["fuggito"] for y in sc) or any(p["vivo"] for p in pat)
    if H is None:
        if not any(p["vivo"] for p in party):
            esito = "tutti persi"
        elif nemici_vivi:
            esito = "vittoria silenziosa (dormienti vivi)"
        elif morti:
            esito = "vittoria con morti"
        else:
            esito = "vittoria e partenza pulita"
    elif not escaped:
        esito = "tutti persi"
    elif morti:
        esito = "morti"
    elif cadute or any(p["fuori"] for p in party):
        esito = "fuga con caduti"
    elif contatto:
        esito = "fuga riuscita"
    else:
        esito = "vittoria e partenza pulita"
    sergente = sc[0]
    return dict(esito=esito, corno=H, corno_da=H_by, lost=lost, pattuglia_r=patrol_attiva_r, orchi_r=orc_r,
                allarme=allarme, partenze=partenze, escaped=sorted(escaped), cadute=sorted(cadute),
                morti=morti, grido=grido, diario=diario,
                pf_persi=sum(p["pf_max"] - p["pf"] for p in party),
                a_terra=sum(1 for p in party if p["pf"] <= 0),
                allarme_fine=H is not None,   # corno suonato: dal sergente, o dal grido sentito dalla pattuglia
                # morto prima di poter suonare: morto senza aver suonato e non silenziato da Nala
                sergente_morto_prima=(not sergente["vivo"]) and H_by != "sergente" and not sergente["silenziato"],
                sergente_suona=H_by == "sergente")


def scenario(seed, strategia, gruppo_fn, patrol_viva=True, silenzio=True, n=2000, orc_corsa=ORC_PIANO,
             variante="A", soglia="attuale"):
    """Esegue n partite con il seme; restituisce gli esiti (conteggi) e le metriche per 100 partite.

    Metriche (per 100): silenzio = nessun corno; partenza_pulita = corno e fuga senza morti ne' caduti;
    almeno_un_morto = qualche PG morto; sergente_morto_prima = sergente morto prima di poter suonare;
    corno_sergente = corno suonato dal sergente stesso."""
    rng = random.Random(seed)
    conta = {}
    m = dict(silenzio=0, partenza_pulita=0, almeno_un_morto=0, sergente_morto_prima=0, corno_sergente=0, corno=0)
    for _ in range(n):
        res = partita(rng, strategia, gruppo_fn(), patrol_viva=patrol_viva, silenzio=silenzio,
                      orc_corsa=orc_corsa, variante=variante, soglia=soglia)
        conta[res["esito"]] = conta.get(res["esito"], 0) + 1
        if res["corno"] is None:
            m["silenzio"] += 1
        else:
            m["corno"] += 1
            if res["escaped"] and not res["morti"] and not res["cadute"]:
                m["partenza_pulita"] += 1
        if res["morti"]:
            m["almeno_un_morto"] += 1
        if res["sergente_morto_prima"]:
            m["sergente_morto_prima"] += 1
        if res["sergente_suona"]:
            m["corno_sergente"] += 1
    conta["_per100"] = {k: round(100 * v / n, 2) for k, v in m.items()}
    return conta


def tabella(seed=SEME, n=2000, orc_corsa=ORC_PIANO, variante="A", soglia="attuale"):
    righe = []
    for nome, fn in [("base (Nala, Harbek, Dara, Yrsa)", gruppo_base), ("con Borin al posto di Harbek", gruppo_con_borin)]:
        for strat in ["bene", "male"]:
            for pat in [True, False]:
                c = scenario(seed, strat, fn, patrol_viva=pat, silenzio=True, n=n, orc_corsa=orc_corsa,
                             variante=variante, soglia=soglia)
                righe.append((nome, strat, "viva" if pat else "uccisa", c))
    return righe


def riga_metriche(nome, strat, pat, c):
    """Una riga per 100 partite: esiti e metriche (silenzio, partenza pulita, morto, sergente)."""
    m = c.pop("_per100")
    tot = sum(c.values())
    esiti = "; ".join(f"{k} {100*v/tot:.1f}%" for k, v in sorted(c.items(), key=lambda kv: -kv[1]))
    return (f"{nome} | {strat} | pattuglia {pat} | silenzio {m['silenzio']:.1f} | corno {m['corno']:.1f} "
            f"(sergente {m['corno_sergente']:.1f}) | partenza pulita dopo corno {m['partenza_pulita']:.1f} | "
            f"almeno un morto {m['almeno_un_morto']:.1f} | sergente morto prima di suonare "
            f"{m['sergente_morto_prima']:.1f} | {esiti}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=2000)
    ap.add_argument("--orc-corsa", type=float, default=ORC_PIANO)
    ap.add_argument("--variante", choices=["A", "B", "C"], default="A")
    ap.add_argument("--soglia", choices=list(SOGLIE), default="attuale")
    ap.add_argument("--tutte-le-soglie", action="store_true", help="una tabella per ogni soglia")
    a = ap.parse_args()
    for sog in (list(SOGLIE) if a.tutte_le_soglie else [a.soglia]):
        print(f"variante {a.variante} | soglia {sog}: {SOGLIE[sog]}")
        for nome, strat, pat, c in tabella(n=a.n, orc_corsa=a.orc_corsa, variante=a.variante, soglia=sog):
            print(riga_metriche(nome, strat, pat, c))


def discesa_sola(rng, p, corsa, n=20000):
    """Un eroe solo sulla cengia, da solo contro gli orchi (horn al round 0, orchi al ORC_ARRIVA).
    corsa=True: scende di corsa e tira Equilibrio sui tratti di ghiaia (il «male»).
    corsa=False: cammina, nessuna prova di Equilibrio (il «bene»). La contesa con gli orchi
    e' una Destrezza contrapposta, una volta, poi ogni round se e' presa (come partita)."""
    conta = {"via": 0, "precipita": 0, "morte_caduta": 0, "morte_orchi": 0, "preso_vivo": 0}
    for _ in range(n):
        q = dict(p, pf=p["pf"], vivo=True, morto=False, fuori=False, appeso=False)
        start = q["parte"]
        x, orc, contesa, presa, cad = 0.0, None, False, False, set()
        esito = None
        for t in range(1, 200):
            if t >= ORC_ARRIVA and orc is None:
                orc = 0.0
            if orc is not None and not presa:
                orc += ORC_GHIAIA if _ghiaia(orc) else ORC_PIANO
            if t < start:
                continue
            if orc is not None and orc >= x and not contesa:
                contesa = True
                if contesa(rng, q["dex"], ORC_DEX):
                    esito = "via"
                    break
                presa = True
            if presa:
                if contesa(rng, q["dex"], ORC_DEX):
                    esito = "via"
                    break
                for _ in range(2):
                    q["pf"] -= attacco(rng, ORC_ATK, q["ca"], (2, 4), ORC_MOD, 18, 2)
                if q["pf"] <= -10:
                    esito = "morte_orchi"
                    break
                continue
            if q["appeso"]:
                tiro = rng.randint(1, 20) + q["scalare"]
                if tiro >= SCAL_CD:
                    q["appeso"] = False
                elif tiro <= SCAL_CD - 6:
                    _precipita(rng, q, x)
                    esito = "precipita"
                    break
                continue
            if _ghiaia(x):
                v = q["ghiaia"]
                if corsa:
                    e = equilibrio(rng, q["equil"])
                    if e == "caduta":
                        cad.add(1)
                        if rng.randint(1, 20) + q["riflessi"] >= RIFL_CD:
                            q["appeso"] = True
                        else:
                            _precipita(rng, q, x)
                            esito = "precipita"
                            break
                        continue
                    if e == "inciampo":
                        v = 0
            else:
                v = q["spd"] * q["mult"]
            x += v
            if x >= SENT:
                esito = "via"
                break
        if esito is None:
            esito = "via" if not presa else "preso_vivo"
        if esito == "morte_orchi":
            conta["morte_orchi"] += 1
        elif esito == "precipita":
            conta["precipita"] += 1
            if q["morto"]:
                conta["morte_caduta"] += 1
        elif esito == "preso_vivo":
            conta["preso_vivo"] += 1
        else:
            conta["via"] += 1
    return {k: round(100 * v / n, 2) for k, v in conta.items()}


if __name__ == "__main__" and False:
    pass
