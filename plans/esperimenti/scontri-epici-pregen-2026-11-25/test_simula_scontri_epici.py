"""Prove del simulatore dei duelli di ARC-08: i tre esiti del comandante,
l'1 e il 20 naturali sui tiri salvezza (SRD 3.5, «Automatic Failures and
Successes»), e l'orog della guardia nera letto dalla sua scheda del Bestiario."""
import importlib.util
import re
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "simula_scontri_epici", Path(__file__).with_name("simula_scontri_epici.py"))
sim = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sim)


def _capo(pf, fuga, iniz):
    def fn():
        return [sim.Nemico("capo", pf, 1, [], rifl=0, iniz=iniz, fuga=fuga, ruolo="boss")]
    return fn


def _esiti(fn, n=200, **kw):
    sim.R.seed(11)
    return [sim.duello(fn, ["Yrsa"], **kw)["esito"] for _ in range(n)]


def test_il_capo_portato_a_zero_non_e_una_fuga():
    # 1 pf, agisce per ultimo: il primo colpo a segno lo abbatte prima del suo turno
    esiti = _esiti(_capo(1, 0.5, -100))
    assert "fugge" not in esiti
    assert esiti.count("abbattuto") > 150


def test_il_capo_sotto_soglia_al_suo_turno_fugge():
    # agisce per primo ed e' gia' sotto la soglia: fugge con tutti i suoi pf
    assert set(_esiti(_capo(1000, 2000, 100))) == {"fugge"}


def test_nessuno_dei_due_esiti():
    assert set(_esiti(_capo(100000, 0, 0), n=20, round_max=2)) == {None}


def test_tiro_salvezza_uno_naturale_fallisce_sempre(monkeypatch):
    monkeypatch.setattr(sim.R, "randint", lambda a, b: 1)
    assert sim.riflessi(40, ts=30, cd=10) == 40
    assert sim.riflessi(40, ts=30, cd=10, eludere=True) == 40


def test_tiro_salvezza_venti_naturale_riesce_sempre(monkeypatch):
    monkeypatch.setattr(sim.R, "randint", lambda a, b: 20)
    assert sim.riflessi(40, ts=0, cd=40) == 20
    assert sim.riflessi(40, ts=0, cd=40, eludere=True) == 0


def _dadi(*primi):
    """randint finto: prima i valori dati, poi sempre 1 (i dadi dei danni)."""
    coda = iter(primi)
    return lambda a, b: next(coda, 1)


def test_conferma_del_critico_uno_naturale_non_conferma(monkeypatch):
    # la conferma e' un altro tiro per colpire: l'1 naturale manca sempre
    # (SRD 3.5, «Combat I», Attack Roll e Critical Hits)
    monkeypatch.setattr(sim.R, "randint", _dadi(20, 1))
    assert sim.colpo(100, 10, (1, 4), 0) == 1


def test_conferma_del_critico_venti_naturale_conferma(monkeypatch):
    # il 20 naturale colpisce sempre, anche contro una CA che il bonus non tocca
    monkeypatch.setattr(sim.R, "randint", _dadi(20, 20))
    assert sim.colpo(0, 1000, (1, 4), 0) == 2


# --- l'orog del simulatore e' quello del Bestiario --------------------
_RADICE = Path(__file__).resolve().parents[3]
_OROG = _RADICE / "Bestiario/mostri/orog-guardia-nera-guerriero6-cr7.md"


def _scheda_orog():
    """I numeri dell'orog dal recinto ```statblocco della sua scheda."""
    blocco = re.search(r"```statblocco\n(.*?)```", _OROG.read_text(encoding="utf-8"), re.S).group(1)

    def campo(regex):
        return re.search(regex, blocco, re.M).groups()

    (ca,) = campo(r"^ca: (\d+)")
    (pf,) = campo(r"^pf: (\d+)")
    (dv,) = campo(r"^pf-dado: (\d+)d")
    (rifl,) = campo(r"^ts: .*Rifl ([+-]\d+)")
    (iniz,) = campo(r"^iniziativa: ([+-]\d+)")
    a1, a2, dmg = campo(r"ascia bipenne \+1 \+(\d+)/\+(\d+) \(1d12\+(\d+)/x3\)")
    return dict(ca=int(ca), pf=int(pf), dv=int(dv), rifl=int(rifl), iniz=int(iniz),
                att=(int(a1), int(a2)), dmg=int(dmg))


def _orog(avanzati):
    return [n for n in sim.grimjaw(avanzati)() if n.nome.startswith("orog")]


def _attesi(s, k):
    # Attacco Poderoso -3 (+6 danni a due mani), Tattico Superiore +2 a colpire;
    # dal round 2 anche la Furia Comandante, +2 a colpire e ai danni
    primo = [(s["att"][0] - 3 + 2 + k, (1, 12), s["dmg"] + 6 + k, 20, 3, ""),
             (s["att"][1] - 3 + 2 + k, (1, 12), s["dmg"] + 6 + k, 20, 3, "")]
    poi = [(b + 2, dd, f + 2, mn, ml, t) for (b, dd, f, mn, ml, t) in primo]
    return primo, poi


def test_orog_del_simulatore_e_quello_del_bestiario():
    s = _scheda_orog()
    primo, poi = _attesi(s, 0)
    orog = _orog(False)
    assert len(orog) == 4
    for o in orog:
        assert (o.pfmax, o.ca, o.rifl, o.iniz) == (s["pf"], s["ca"], s["rifl"], s["iniz"])
        assert o.primo == primo
        assert o.attacchi == poi


def test_orog_avanzato_e_la_scheda_con_l_archetipo_pf1e():
    # Avanzato PF1e, regole rapide: +2 a tutti i tiri e ai danni, +4 alla CA, +2 pf per DV
    s = _scheda_orog()
    primo, poi = _attesi(s, 2)
    for o in _orog(True):
        assert (o.pfmax, o.ca, o.rifl, o.iniz) == (s["pf"] + 2 * s["dv"], s["ca"] + 4, s["rifl"] + 2, s["iniz"] + 2)
        assert o.primo == primo
        assert o.attacchi == poi


# --- il nemico prescelto di Dara (DM 2026-12-25: orchi +4, giganti +2) -----
def _tiri_dara(monkeypatch, **kw):
    """I (bonus, danni fissi) delle frecce di Dara in un round."""
    visti = []

    def finto(bonus, ca, dadi, fisso, *a, **k):
        visti.append((bonus, fisso))
        return 0

    monkeypatch.setattr(sim, "colpo", finto)
    sim.R.seed(3)
    sim.duello(_capo(1000, 0, -100), ["Dara"], round_max=1, **kw)
    return visti


def test_dara_contro_i_giganti_ha_due_a_colpire_e_ai_danni(monkeypatch):
    # dalla torre, Tiro Rapido +19/+19/+14/+9 e 1d8+8 (ARC08-02 §3)
    assert _tiri_dara(monkeypatch, giganti=True) == [(21, 10), (21, 10), (16, 10), (11, 10)]


def test_dara_contro_gli_hobgoblin_non_ha_il_nemico_prescelto(monkeypatch):
    assert _tiri_dara(monkeypatch, giganti=False) == [(19, 8), (19, 8), (14, 8), (9, 8)]


def test_dara_lettura_srd_solo_ai_danni(monkeypatch):
    assert _tiri_dara(monkeypatch, giganti=True, dara_srd=True) == [(19, 10), (19, 10), (14, 10), (9, 10)]


# --- il punto eroe speso per muovere: un attacco solo ---------------------
# Card del DM del 2026-11-26, «movimento col punto eroe e attacco completo»:
# chi compra l'azione di movimento e si muove per arrivare sul nemico fa un
# attacco solo in quel turno (SRD 3.5, movimento + azione standard), non
# l'attacco completo. Il punto non tira dadi: i duelli restano quelli di oggi.
def _duelli_punto(politica, titolo, eroi, n=300):
    fn, giganti = {t: (f, g) for t, f, _c, g in sim.SCENARI}[titolo]
    sim.PUNTO = politica
    try:
        sim.R.seed(f"prova|{titolo}|{'+'.join(eroi)}")
        return [sim.duello(fn, eroi, giganti=bool(giganti)) for _ in range(n)]
    finally:
        sim.PUNTO = None


def test_il_movimento_comprato_col_punto_lascia_un_attacco_solo():
    for titolo, eroi in [("Gorthak, oggi, con lo sportello", ["Borin", "Yrsa"]),
                         ("Grimjaw e quattro orog, oggi: la guardia si aggira", ["Borin", "Yrsa"]),
                         ("Grimjaw e quattro orog, variante: la rampa chiusa, se ne abbatte uno",
                          ["Borin", "Yrsa"]),
                         ("Sergente, oggi (A.4; la scorta non entra)", ["Yrsa"])]:
        assert _duelli_punto("movimento", titolo, eroi) == _duelli_punto(None, titolo, eroi), titolo


# --- Grimjaw del simulatore e' quello del Bestiario --------------------
_GRIMJAW = _RADICE / "Bestiario/villain/Generale_Grimjaw.md"


def _scheda_grimjaw():
    """I numeri di Grimjaw dal recinto ```statblocco del suo file."""
    blocco = re.search(r"```statblocco\n(.*?)```", _GRIMJAW.read_text(encoding="utf-8"), re.S).group(1)

    def campo(regex):
        return re.search(regex, blocco, re.M).groups()

    (ca,) = campo(r"^ca: (\d+)")
    (contatto,) = campo(r"^ca-dettaglio: contatto (\d+)")
    (pf,) = campo(r"^pf: (\d+)")
    (dv,) = campo(r"^pf-dado: (\d+)d")
    (cos,) = campo(r"^attributi: .*Cos (\d+)")
    (rifl,) = campo(r"^ts: .*Rifl ([+-]\d+)")
    (iniz,) = campo(r"^iniziativa: ([+-]\d+)")
    a1, a2, a3, dmg = campo(r"spada bastarda \+1 \+(\d+)/\+(\d+)/\+(\d+) \(1d10\+(\d+)/17-20")
    t1, t2, t3, tdmg = campo(r"arco lungo composito \+1 \+(\d+)/\+(\d+)/\+(\d+) \(1d8\+(\d+)/x3\)")
    return dict(ca=int(ca), contatto=int(contatto), pf=int(pf), dv=int(dv), cos=int(cos),
                rifl=int(rifl), iniz=int(iniz), att=(int(a1), int(a2), int(a3)), dmg=int(dmg),
                tiro=(int(t1), int(t2), int(t3)), tdmg=int(tdmg))


def test_grimjaw_del_simulatore_e_quello_del_bestiario():
    s = _scheda_grimjaw()
    (g,) = [n for n in sim.grimjaw()() if n.nome == "Grimjaw"]
    assert (g.pfmax, g.ca, g.contatto, g.rifl, g.iniz) == (s["pf"], s["ca"], s["contatto"], s["rifl"], s["iniz"])
    # la soglia del Morale: sotto meta' dei pf ripiega dietro la guardia
    assert g.fuga == s["pf"] // 2
    # gli attacchi del simulatore sono quelli della Furia Comandante: +4 For, cioe' +2 a colpire e ai danni
    assert g.attacchi == [(b + 2, (1, 10), s["dmg"] + 2, 17, 2, "") for b in s["att"]]
    # +4 Cos: +2 pf per DV
    assert g.furia_pf == 2 * s["dv"]
    assert g.tiro == [(b, (1, 8), s["tdmg"], 20, 3, "") for b in s["tiro"]]


# --- i pregen del simulatore sono quelli di ARC08-02 §3 ----------------
_SCHEDE = (_RADICE / "08_La Battaglia Di Hammerfist/ARC08-02-SCHEDE-PERSONAGGI-REGOLAMENTO.md")


def _scheda_pregen(nome):
    """La sezione «### **NOME, ...**» di §3."""
    testo = _SCHEDE.read_text(encoding="utf-8")
    testo = testo[testo.index("## **3. SCHEDE DEI PNG GIOCABILI"):testo.index("## **4. GUIDA RAPIDA")]
    return next(b for b in re.split(r"(?m)^### ", testo)[1:] if b.lstrip("*").startswith(nome.upper()))


def test_pregen_del_simulatore_sono_quelli_delle_schede():
    for nome, e in sim.EROI.items():
        s = _scheda_pregen(nome)
        pf = int(re.search(r"\| \*\*PF\*\* \| \*\*(\d+)\*\*", s).group(1))
        ca = int(re.search(r"\| \*\*CA\*\* \| \*\*(\d+)\*\*", s).group(1))
        vol = int(re.search(r"Vol \*\*\+(\d+)\*\*", s).group(1))
        assert (e["pf"], e["ca"], e["vol"]) == (pf, ca, vol), nome
