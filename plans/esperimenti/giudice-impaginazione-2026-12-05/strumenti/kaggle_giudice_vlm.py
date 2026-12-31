"""R-169: giudice d'impaginazione su Kaggle T4, prova a verità nota.

Qwen3-VL-8B-Instruct (Apache 2.0, scheda verificata il 2026-12-09, revisione
0c351dd0) a 4 bit (bitsandbytes nf4, calcolo in fp16: la T4 non ha bf16).
Le coppie arrivano da un dataset privato montato in /kaggle/input: per ogni
coppia NN due immagini, NN-1.png e NN-2.png, prodotte da
`scripts/varianti_stampa.py --prova` con le immagini coperte da un rettangolo
grigio. La chiave (quale delle due è peggiorata) NON sale su Kaggle: il
giudice non la vede, il conto si fa in locale con `misura_vlm.py`.

Configurazioni, come nel giudice della prosa di R-168:
- diretto: probabilità dei token A e B al primo token, verdetto secco;
- cot: ragionamento prima del verdetto, tre campioni a temperatura 0,7;
- affiancate: le due pagine in un'immagine sola, A a sinistra, token A e B;
- punto: voto atteso da 1 a 9 di ogni pagina presa da sola, senza ordine.
Diretto, cot e affiancate giudicano ogni coppia in tutti e due gli ordini
(A = prima immagine data). Il 13/12 diretto e cot hanno fatto 13 e 4 su 20 con
un bias di posizione forte: affiancate e punto sono il secondo tentativo.
Uscite in /kaggle/working/giudice/ (jsonl per configurazione e riepilogo.json).
"""
import json, os, subprocess, sys, time
# Xet si pianta su Kaggle a "Downloading bytes 0.00B": va spento PRIMA di importare
# huggingface_hub/transformers.
os.environ["HF_HUB_DISABLE_XET"] = "1"
os.environ["HF_HUB_ENABLE_HF_TRANSFER"] = "0"
os.environ["HF_HUB_DOWNLOAD_TIMEOUT"] = "120"
from pathlib import Path

# RS_RADICE e RS_SOLO_CONTROLLI servono alla prova a secco in locale: con la radice
# finta e i soli controlli il kernel verifica ingressi e token senza GPU e senza pip.
RADICE = Path(os.environ.get("RS_RADICE", "/kaggle"))
SOLO_CONTROLLI = os.environ.get("RS_SOLO_CONTROLLI") == "1"
INGRESSI = RADICE / "input"
W = RADICE / "working" / "giudice"; W.mkdir(parents=True, exist_ok=True)
MODELLO = "@@MODELLO@@"
REVISIONE = "@@REVISIONE@@"
CFG = "@@CFG@@".split(",")
LATO = int("@@LATO@@")  # lato lungo dell'immagine data al modello, in pixel
COPPIE_ATTESE = 20

riep = {"inizio": time.strftime("%Y-%m-%d %H:%M:%S"), "modello": MODELLO, "revisione": REVISIONE,
        "cfg": CFG, "lato": LATO}


def ferma(motivo):
    """Scrive il riepilogo con il motivo e chiude il kernel con errore."""
    riep["errore"] = motivo
    (W / "riepilogo.json").write_text(json.dumps(riep, indent=2))
    print("FERMO:", motivo, flush=True)
    sys.exit(1)


def token_hf():
    """HF_TOKEN dall'ambiente o dai Kaggle Secrets; non si stampa mai."""
    if os.environ.get("HF_TOKEN"):
        return os.environ["HF_TOKEN"], "ambiente"
    try:
        from kaggle_secrets import UserSecretsClient
        return UserSecretsClient().get_secret("HF_TOKEN"), "kaggle secrets"
    except Exception as e:  # segreto assente o non collegato al notebook
        return None, f"assente ({type(e).__name__})"


# ---- controlli d'ingresso: prima di installare o scaricare qualunque cosa ----
coppie = {}
for png in sorted(INGRESSI.rglob("*-[12].png")):
    coppie.setdefault(png.stem[:-2], {})[png.stem[-1]] = png
coppie = {k: v for k, v in coppie.items() if set(v) == {"1", "2"}}
riep["coppie"] = len(coppie)
if len(coppie) != COPPIE_ATTESE:
    ferma(f"coppie trovate {len(coppie)}, attese {COPPIE_ATTESE}: dataset rs-r169-coppie-prova non montato?")

# I pesi vengono prima dal modello ufficiale su Kaggle Models, montato in /kaggle/input
# da "model_sources" (qwen-lm/qwen-3-vl/transformers/8b-instruct/1, Apache 2.0, stessi
# file e stesse dimensioni della revisione HF 0c351dd0, verificato il 2026-12-13).
# Hugging Face resta la riserva, con HF_TOKEN: senza token Hugging Face limita i
# download anonimi per indirizzo, e gli indirizzi di Kaggle sono condivisi.
PERCORSO = None
for cfg in sorted(INGRESSI.rglob("config.json")):
    if (cfg.parent / "model.safetensors.index.json").exists() and \
            "qwen3_vl" in cfg.read_text(errors="ignore"):
        PERCORSO = str(cfg.parent); riep["pesi"] = f"kaggle: {PERCORSO}"; break
TOKEN, riep["token_hf"] = token_hf()
if PERCORSO is None and TOKEN is None:
    ferma("modello non montato in /kaggle/input e nessun HF_TOKEN: aggiungere il modello "
          "o collegare il segreto HF_TOKEN al notebook")
print("coppie", len(coppie), "| pesi", riep.get("pesi", "da scaricare"), "| token", riep["token_hf"], flush=True)
if SOLO_CONTROLLI:
    (W / "riepilogo.json").write_text(json.dumps(riep, indent=2)); sys.exit(0)

riep["gpu"] = subprocess.run("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader",
                             shell=True, capture_output=True, text=True).stdout.strip()
# Versioni fissate: transformers 5.x cambia l'API e vuole huggingface_hub 2.x; torch
# e torchvision restano quelli di Kaggle (vincolo), così pip non riscarica CUDA.
import torch
vincoli = [f"torch=={torch.__version__}"]
try:
    import torchvision
    vincoli.append(f"torchvision=={torchvision.__version__}")
except ImportError:
    pass
Path("/tmp/vincoli.txt").write_text("\n".join(vincoli) + "\n")
pip = subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-c", "/tmp/vincoli.txt",
                      "transformers==4.57.6", "huggingface_hub>=0.34,<1.0", "accelerate>=1.1,<2",
                      "bitsandbytes>=0.46,<0.52"], capture_output=True, text=True)
if pip.returncode:
    ferma("pip: " + pip.stderr[-1500:])
from importlib.metadata import version
riep["versioni"] = {p: version(p) for p in ("torch", "transformers", "huggingface_hub",
                                            "accelerate", "bitsandbytes")}
print("versioni", riep["versioni"], flush=True)
from PIL import Image
from transformers import AutoProcessor, BitsAndBytesConfig, Qwen3VLForConditionalGeneration

t0 = time.time()
if PERCORSO is None:
    from huggingface_hub import snapshot_download
    for tentativo in range(1, 6):  # scarico con ripresa: i file gia' scaricati non si rifanno
        try:
            PERCORSO = snapshot_download(MODELLO, revision=REVISIONE, max_workers=2, token=TOKEN)
            riep["pesi"] = "huggingface"
            break
        except Exception as e:
            print(f"download, tentativo {tentativo}/5 fallito: {type(e).__name__}: {str(e)[:300]}", flush=True)
            if tentativo == 5:
                ferma(f"download: {type(e).__name__}: {str(e)[:300]}")
            time.sleep(20 * tentativo)
print("pesi da", riep["pesi"], flush=True)
proc = AutoProcessor.from_pretrained(PERCORSO)
q = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                       bnb_4bit_compute_dtype=torch.float16)
m = Qwen3VLForConditionalGeneration.from_pretrained(PERCORSO, quantization_config=q,
                                                    device_map="auto", dtype=torch.float16)
m.eval(); riep["carica_s"] = round(time.time() - t0)
tok = proc.tokenizer
IDA = tok.encode("A", add_special_tokens=False)[0]; IDB = tok.encode("B", add_special_tokens=False)[0]

SISTEMA = ("Sei un grafico editoriale esperto di manuali di gioco di ruolo stampati "
           "(Adventure Path di Paizo, moduli di Wizards of the Coast). Giudichi solo "
           "l'impaginazione, non il contenuto del testo.")
DOMANDA = ("Ti mostro due pagine dello stesso libro, A e B, impaginate in modo diverso. "
           "Guarda margini, interlinea, gerarchia dei titoli e riquadri del testo da leggere "
           "ad alta voce. Le aree grigie sono immagini coperte: ignorale. "
           "Quale delle due pagine è impaginata meglio, come in un libro stampato professionale?")
SECCO = DOMANDA + " Rispondi con una sola lettera: A oppure B."
RAGIONATO = (DOMANDA + " Prima descrivi in poche frasi le differenze che vedi, poi chiudi "
             "con una riga «Verdetto: A» oppure «Verdetto: B».")
AFFIANCATE = ("Ti mostro due pagine dello stesso libro affiancate in un'unica immagine: "
              "A è la pagina a sinistra, B quella a destra. " + DOMANDA.split(". ", 1)[1]
              + " Rispondi con una sola lettera: A oppure B.")
PUNTO = ("Ti mostro una pagina di un libro. Guarda margini, interlinea, gerarchia dei titoli "
         "e riquadri del testo da leggere ad alta voce. Le aree grigie sono immagini coperte: "
         "ignorale. Quanto è impaginata bene, rispetto a un libro stampato professionale? "
         "Rispondi con una sola cifra da 1 (pessima) a 9 (eccellente).")
CIFRE = [tok.encode(str(c), add_special_tokens=False) for c in range(1, 10)]
assert all(len(c) == 1 for c in CIFRE), "le cifre non sono un token solo"
CIFRE = [c[0] for c in CIFRE]


def immagine(p):
    im = Image.open(p).convert("RGB")
    s = LATO / max(im.size)
    return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS) if s < 1 else im


def chat(contenuto):
    msgs = [{"role": "system", "content": [{"type": "text", "text": SISTEMA}]},
            {"role": "user", "content": contenuto}]
    return proc.apply_chat_template(msgs, tokenize=True, add_generation_prompt=True, return_dict=True,
                                    return_tensors="pt").to(m.device)


def ingresso(a, b, testo):
    return chat([{"type": "text", "text": "Pagina A:"}, {"type": "image", "image": a},
                 {"type": "text", "text": "Pagina B:"}, {"type": "image", "image": b},
                 {"type": "text", "text": testo}])


def affianca(a, b, spazio=24):
    h = max(a.height, b.height)
    tela = Image.new("RGB", (a.width + b.width + spazio, h), "white")
    tela.paste(a, (0, 0)); tela.paste(b, (a.width + spazio, 0))
    return tela


@torch.no_grad()
def prob_A_affiancate(a, b):
    enc = chat([{"type": "image", "image": affianca(a, b)}, {"type": "text", "text": AFFIANCATE}])
    lg = m(**enc).logits[0, -1, :].float()
    return torch.softmax(lg[[IDA, IDB]], dim=-1)[0].item()


@torch.no_grad()
def voto(p):
    """Voto atteso da 1 a 9 di una pagina sola: nessun ordine, quindi nessun bias di posizione."""
    enc = chat([{"type": "image", "image": p}, {"type": "text", "text": PUNTO}])
    pr = torch.softmax(m(**enc).logits[0, -1, :].float()[CIFRE], dim=-1)
    return float(sum((i + 1) * pr[i].item() for i in range(9)))


@torch.no_grad()
def prob_A(a, b):
    enc = ingresso(a, b, SECCO)
    lg = m(**enc).logits[0, -1, :].float()
    return torch.softmax(lg[[IDA, IDB]], dim=-1)[0].item()


@torch.no_grad()
def ragiona(a, b, k=3, temp=0.7, maxt=350):
    enc = ingresso(a, b, RAGIONATO)
    g = m.generate(**enc, max_new_tokens=maxt, do_sample=True, temperature=temp, top_p=0.8, top_k=20,
                   num_return_sequences=k)
    return tok.batch_decode(g[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)


def verdetto(t):
    v = t.rsplit("Verdetto", 1)[-1] if "Verdetto" in t else ""
    return 1.0 if "A" in v[:6] else 0.0 if "B" in v[:6] else 0.5


torch.manual_seed(20261209)
for cfg in CFG:
    t1 = time.time(); f = open(W / f"{cfg}.jsonl", "w")
    try:
        for cid, lati in coppie.items():
            uno, due = immagine(lati["1"]), immagine(lati["2"])
            if cfg == "punto":
                v1, v2 = voto(uno), voto(due)
                # p1 da 0 a 1: 0,5 a parità, ai bordi con 4 punti di scarto
                p1 = min(1.0, max(0.0, 0.5 + (v1 - v2) / 8))
                r = {"id": cid, "ordine": "12", "k": 0, "cfg": cfg, "v1": v1, "v2": v2, "p1": p1}
                f.write(json.dumps(r) + "\n"); f.flush()
                continue
            for ordine, (a, b) in (("12", (uno, due)), ("21", (due, uno))):
                if cfg == "diretto":
                    righe = [(0, prob_A(a, b), None)]
                elif cfg == "affiancate":
                    righe = [(0, prob_A_affiancate(a, b), None)]
                else:
                    righe = [(j, verdetto(t), t) for j, t in enumerate(ragiona(a, b))]
                for j, pa, testo in righe:
                    # p1: quanto il giudice preferisce l'immagine 1, qualunque sia l'ordine
                    r = {"id": cid, "ordine": ordine, "k": j, "cfg": cfg, "pA": pa,
                         "p1": pa if ordine == "12" else 1 - pa}
                    if testo is not None:
                        r["ragionamento"] = testo
                    f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
            torch.cuda.empty_cache()
    except Exception as e:
        riep[f"{cfg}_errore"] = repr(e)
    f.close(); riep[f"{cfg}_s"] = round(time.time() - t1)
    riep["vram_picco_gb"] = round(torch.cuda.max_memory_allocated() / 2**30, 2)
    (W / "riepilogo.json").write_text(json.dumps(riep, indent=2))
riep["fine"] = time.strftime("%Y-%m-%d %H:%M:%S")
(W / "riepilogo.json").write_text(json.dumps(riep, indent=2))
print(json.dumps(riep, indent=2))
