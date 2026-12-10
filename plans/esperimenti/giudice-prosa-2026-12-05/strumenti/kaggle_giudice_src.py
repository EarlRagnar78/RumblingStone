"""R-168: giudice della prosa su Kaggle T4. Modello Apache 2.0 a 4 bit (bitsandbytes nf4).
Stesse domande di giudice.py (incorporato), stesso formato d'uscita jsonl.
Configurazioni: diretto, rubrica, fewshot (probabilità dei token A/B al primo token),
cot (ragionamento a temperatura 0), cot5 (cinque campioni a 0.7, maggioranza).
Uscite in /kaggle/working/giudice/."""
import base64, json, math, os, subprocess, sys, time, zlib
from pathlib import Path

W = Path("/kaggle/working/giudice"); W.mkdir(parents=True, exist_ok=True)
SET = json.loads(zlib.decompress(base64.b64decode("@@SET@@")))
SRC = zlib.decompress(base64.b64decode("@@GIUDICE@@")).decode()
G = {"__name__": "giudice"}; exec(SRC, G)
MODELLO = "@@MODELLO@@"
CFG = "@@CFG@@".split(",")
riep = {"inizio": time.strftime("%Y-%m-%d %H:%M:%S"), "modello": MODELLO, "cfg": CFG}
riep["gpu"] = subprocess.run("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader", shell=True,
                             capture_output=True, text=True).stdout.strip()
subprocess.run(f"{sys.executable} -m pip install -q -U bitsandbytes 'transformers>=4.51' accelerate", shell=True, check=True)
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
t0 = time.time()
tok = AutoTokenizer.from_pretrained(MODELLO); tok.padding_side = "left"
if tok.pad_token is None: tok.pad_token = tok.eos_token
q = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16)
m = AutoModelForCausalLM.from_pretrained(MODELLO, quantization_config=q, device_map="auto", torch_dtype=torch.float16)
m.eval(); riep["carica_s"] = round(time.time() - t0)
IDA = tok.encode("A", add_special_tokens=False)[0]; IDB = tok.encode("B", add_special_tokens=False)[0]


def testo_chat(u):
    msgs = [{"role": "system", "content": G["SISTEMA"]}, {"role": "user", "content": u}]
    try:
        return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    except TypeError:
        return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)


@torch.no_grad()
def prob_A(prompts, lotto=4):
    out = []
    for i in range(0, len(prompts), lotto):
        enc = tok([testo_chat(p) for p in prompts[i:i + lotto]], return_tensors="pt", padding=True).to(m.device)
        lg = m(**enc).logits[:, -1, :].float()
        ab = torch.softmax(lg[:, [IDA, IDB]], dim=-1)[:, 0]
        out += ab.tolist()
    return out


@torch.no_grad()
def genera(prompts, k=1, temp=0.0, lotto=4, maxt=600):
    out = []
    for i in range(0, len(prompts), lotto):
        enc = tok([testo_chat(p) for p in prompts[i:i + lotto]], return_tensors="pt", padding=True).to(m.device)
        kw = dict(max_new_tokens=maxt, pad_token_id=tok.pad_token_id, num_return_sequences=k)
        kw.update(dict(do_sample=True, temperature=temp, top_p=0.95) if temp > 0 else dict(do_sample=False))
        g = m.generate(**enc, **kw)
        txt = tok.batch_decode(g[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)
        out += [txt[j * k:(j + 1) * k] for j in range(len(txt) // k)]
    return out


def verdetto(t):
    v = t.rsplit("Verdetto", 1)[-1] if "Verdetto" in t else ""
    return 1.0 if "A" in v[:6] else 0.0 if "B" in v[:6] else None


pool = [c for c in SET if c["sottoinsieme"] == "qualita"]
casi = [(c, o) for c in SET for o in ("xy", "yx")]
for cfg in CFG:
    t1 = time.time(); f = open(W / f"{cfg}.jsonl", "w")
    def ab(c, o): return (c["x"], c["y"]) if o == "xy" else (c["y"], c["x"])
    try:
        if cfg in ("diretto", "rubrica", "fewshot"):
            ps = [G["prompt_coppia"](*ab(c, o), criteri=cfg != "diretto",
                                     esempi=G["esempi_per"](c, pool) if cfg == "fewshot" else None) for c, o in casi]
            pa = prob_A(ps, lotto=2 if cfg == "fewshot" else 4)
            for (c, o), p in zip(casi, pa):
                f.write(json.dumps({"id": c["id"], "ordine": o, "k": 0, "cfg": cfg, "pA": p,
                                    "px": p if o == "xy" else 1 - p}, ensure_ascii=False) + "\n")
        elif cfg in ("cot", "cot5"):
            k, temp = (1, 0.0) if cfg == "cot" else (5, 0.7)
            ps = [G["prompt_coppia"](*ab(c, o), criteri=True, cot=True) for c, o in casi]
            gs = genera(ps, k=k, temp=temp, lotto=4 if k == 1 else 1)
            for (c, o), testi in zip(casi, gs):
                for j, t in enumerate(testi):
                    p = verdetto(t)
                    if p is None:
                        p = prob_A([G["prompt_seguito"](*ab(c, o), t)], lotto=1)[0]
                    f.write(json.dumps({"id": c["id"], "ordine": o, "k": j, "cfg": cfg, "pA": p,
                                        "px": p if o == "xy" else 1 - p, "ragionamento": t}, ensure_ascii=False) + "\n")
    except Exception as e:
        riep[f"{cfg}_errore"] = repr(e)
    f.close(); riep[f"{cfg}_s"] = round(time.time() - t1)
    (W / "riepilogo.json").write_text(json.dumps(riep, indent=2))
riep["fine"] = time.strftime("%Y-%m-%d %H:%M:%S")
(W / "riepilogo.json").write_text(json.dumps(riep, indent=2))
print(json.dumps(riep, indent=2))
