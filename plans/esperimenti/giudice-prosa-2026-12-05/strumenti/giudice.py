"""Giudice LLM della prosa da tavolo, calibrato sui voti ciechi del DM.

Configurazioni (standard di fatto: MT-Bench, EQ-Bench Creative Writing v3, G-Eval):
  diretto    pairwise, verdetto secco, probabilità dei token A/B (G-Eval)
  rubrica    pairwise con criteri espliciti nel prompt, verdetto secco con probabilità
  cot        criteri + ragionamento breve PRIMA del verdetto (generato), poi verdetto
  assoluto   ogni testo da solo, voto 1-10 pesato sulle probabilità (G-Eval), poi confronto
  fewshot    rubrica + esempi calibrati presi da altre coppie (escluse dal conto)
Ogni coppia si giudica in tutti e due gli ordini (bias di posizione, MT-Bench §3.4).
Uscita: un jsonl per configurazione, una riga per (coppia, ordine).
"""
import argparse, json, math, random, sys, time
from pathlib import Path

CRITERI = """Criteri, in quest'ordine di peso:
1. Si capisce al primo ascolto: chi ascolta vede subito dove è e che cosa ha davanti.
2. Immagini concrete e sensoriali, non astratte né spiegate.
3. Italiano naturale, come lo scriverebbe un buon autore italiano: niente calchi dall'inglese, niente frasi goffe.
4. Ritmo all'orecchio: si legge ad alta voce senza inciampare.
5. Niente cliché, niente enfasi gonfiata, niente spiegazioni di ciò che la scena già mostra.
6. Lascia ai giocatori la voglia di agire."""

SISTEMA = ("Sei un Dungeon Master italiano esperto. Giudichi testi da leggere ad alta voce "
           "ai giocatori al tavolo (box read-aloud) di una campagna fantasy.")

DOMANDA = "Quale dei due testi leggeresti al tavolo, ad alta voce, ai tuoi giocatori?"


def prompt_coppia(a, b, criteri=False, esempi=None, cot=False):
    parti = [DOMANDA]
    if criteri:
        parti.append(CRITERI)
    parti.append("La lunghezza non è un merito; l'ordine in cui compaiono i testi non conta.")
    if esempi:
        for i, e in enumerate(esempi, 1):
            parti.append(f"Esempio {i}.\nTesto A:\n{e['a']}\n\nTesto B:\n{e['b']}\n\nVerdetto: {e['v']}")
        parti.append("Ora il caso da giudicare.")
    parti.append(f"Testo A:\n{a}\n\nTesto B:\n{b}")
    if cot:
        parti.append("Prima ragiona in al massimo cinque frasi, criterio per criterio, citando le parole "
                     "che fanno la differenza. Poi scrivi l'ultima riga esattamente così: «Verdetto: A» oppure «Verdetto: B».")
    else:
        parti.append("Rispondi con una sola lettera: A oppure B.")
    return "\n\n".join(parti)


def prompt_seguito(a, b, ragionamento):
    return prompt_coppia(a, b, criteri=True) .rsplit("\n\n", 1)[0] + (
        "\n\nIl tuo ragionamento:\n" + ragionamento.strip() + "\n\nRispondi con una sola lettera: A oppure B.")


def prompt_assoluto(t):
    return "\n\n".join([
        "Dai un voto da 1 a 10 a questo testo da leggere ad alta voce ai giocatori al tavolo.",
        CRITERI, f"Testo:\n{t}", "Rispondi con un solo numero intero da 1 a 10."])


class Motore:
    def __init__(self, modello, ctx=4096, fili=4, seme=0):
        from llama_cpp import Llama
        self.llm = Llama(model_path=modello, n_ctx=ctx, n_threads=fili, seed=seme, logits_all=True, verbose=False)
        self.tok = {}

    def _ids(self, s):
        if s not in self.tok:
            self.tok[s] = self.llm.tokenize(s.encode(), add_bos=False, special=False)
        return self.tok[s]

    def chat(self, utente, max_tokens=1, temperatura=0.0, prefisso_risposta="", logprobs=20):
        msgs = [{"role": "system", "content": SISTEMA}, {"role": "user", "content": utente}]
        if prefisso_risposta:
            msgs.append({"role": "assistant", "content": prefisso_risposta})
        r = self.llm.create_chat_completion(msgs, max_tokens=max_tokens, temperature=temperatura,
                                            logprobs=bool(logprobs), top_logprobs=logprobs)
        return r

    def prob_lettere(self, utente, lettere=("A", "B"), prefisso=""):
        """Probabilità normalizzata delle lettere al primo token della risposta."""
        r = self.chat(utente, max_tokens=1, logprobs=20, prefisso_risposta=prefisso)
        top = r["choices"][0]["logprobs"]["content"][0]["top_logprobs"]
        p = {l: 0.0 for l in lettere}
        for t in top:
            k = t["token"].strip().strip("«»*:").upper()
            if k in p:
                p[k] += math.exp(t["logprob"])
        s = sum(p.values())
        return {k: (v / s if s else 0.5) for k, v in p.items()}, r["choices"][0]["message"]["content"]


def esegui(cfg, coppie, motore, out, esempi_pool=None, campioni=1):
    fatto = set()
    if out.exists():
        for l in out.open():
            j = json.loads(l); fatto.add((j["id"], j["ordine"], j.get("k", 0)))
    f = out.open("a")
    for c in coppie:
        for ordine in ("xy", "yx"):
            a, b = (c["x"], c["y"]) if ordine == "xy" else (c["y"], c["x"])
            for k in range(campioni):
                if (c["id"], ordine, k) in fatto:
                    continue
                t0 = time.time(); rec = {"id": c["id"], "ordine": ordine, "k": k, "cfg": cfg}
                if cfg in ("diretto", "rubrica", "fewshot"):
                    es = None
                    if cfg == "fewshot":
                        es = esempi_per(c, esempi_pool)
                    p, _ = motore.prob_lettere(prompt_coppia(a, b, criteri=cfg != "diretto", esempi=es))
                    rec["pA"] = p["A"]
                elif cfg == "cot":
                    temp = 0.0 if campioni == 1 else 0.7
                    r = motore.chat(prompt_coppia(a, b, criteri=True, cot=True), max_tokens=500,
                                    temperatura=temp, logprobs=0)
                    testo = r["choices"][0]["message"]["content"]
                    rec["ragionamento"] = testo
                    v = testo.rsplit("Verdetto", 1)[-1] if "Verdetto" in testo else ""
                    rec["pA"] = 1.0 if "A" in v[:6] else 0.0 if "B" in v[:6] else None
                    if rec["pA"] is None:  # ragionamento troncato: secondo passo, verdetto secco sul ragionamento
                        p, _ = motore.prob_lettere(prompt_seguito(a, b, testo))
                        rec["pA"] = p["A"]; rec["seguito"] = True
                elif cfg == "assoluto":
                    sa = voto_assoluto(motore, a); sb = voto_assoluto(motore, b)
                    rec["sA"], rec["sB"] = sa, sb
                    rec["pA"] = 1.0 if sa > sb else 0.0 if sb > sa else 0.5
                # pA = probabilità che vinca il testo in posizione A → riporto a x
                rec["px"] = rec["pA"] if ordine == "xy" else 1 - rec["pA"]
                rec["s"] = round(time.time() - t0, 2)
                f.write(json.dumps(rec, ensure_ascii=False) + "\n"); f.flush()
                print(cfg, c["id"], ordine, k, round(rec["px"], 3), rec["s"], file=sys.stderr)


def voto_assoluto(motore, t):
    p, _ = motore.prob_lettere(prompt_assoluto(t), lettere=tuple(str(i) for i in range(1, 11)))
    return sum(int(k) * v for k, v in p.items())


def esempi_per(c, pool, n=2):
    """Esempi calibrati: coppie di un'ALTRA fonte, ordine bilanciato, scelti col seme dell'id."""
    rng = random.Random(c["id"])
    altri = [e for e in pool if e["fonte"] != c["fonte"]]
    scelti = rng.sample(altri, n)
    out = []
    for i, e in enumerate(scelti):
        if i % 2 == 0:
            out.append({"a": e["x"], "b": e["y"], "v": "A" if e["umano"] == "x" else "B"})
        else:
            out.append({"a": e["y"], "b": e["x"], "v": "B" if e["umano"] == "x" else "A"})
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cfg", choices=["diretto", "rubrica", "cot", "assoluto", "fewshot"])
    ap.add_argument("--modello", required=True)
    ap.add_argument("--set", default="set.json")
    ap.add_argument("--out", required=True)
    ap.add_argument("--campioni", type=int, default=1)
    ap.add_argument("--solo", default="", help="sottoinsieme: qualita|ritmo")
    ap.add_argument("--fili", type=int, default=4)
    a = ap.parse_args()
    coppie = json.load(open(a.set))
    if a.solo:
        coppie = [c for c in coppie if c["sottoinsieme"] == a.solo]
    m = Motore(a.modello, fili=a.fili)
    esegui(a.cfg, coppie, m, Path(a.out), esempi_pool=[c for c in coppie if c["sottoinsieme"] == "qualita"],
           campioni=a.campioni)
