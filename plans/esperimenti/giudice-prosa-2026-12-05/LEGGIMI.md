# Giudice automatico della prosa da tavolo (R-168)

Un modello linguistico piccolo, aperto e locale giudica due testi da leggere ad alta voce e sceglie quello che sceglierebbe il DM. Si misura sui voti ciechi del DM. Qui ci sono gli strumenti, i risultati ridotti e la tabella generata.

## Contenuto

- `strumenti/costruisci_set.py`: ricostruisce il set di 83 coppie (59 «qualità» da `qualita-misurabile-2026-10-22/pipeline/VOTI.json`, 24 «ritmo» da `prosa-cieco/ritmo-2026-11-19/`, pari esclusi). Nel repo non c'è `set.json` né testi copiati: il set si rifà. Con `--controlla RIF.json` lo confronta con un set già prodotto (sha256 o lista di coppie); sul set della prova esce lo stesso sha256 `d97003cd…2dc4ca`.
- `strumenti/giudice.py`: le configurazioni `diretto`, `rubrica`, `cot`, `assoluto`, `fewshot`, ogni coppia in tutti e due gli ordini. Riprende da dove si è fermato se il jsonl esiste.
- `strumenti/misura.py`: accordo, Wilson 95%, pari, accordo atteso (pari a mezzo punto), kappa di Cohen, coerenza fra ordini, quota di A.
- `strumenti/tabella.py`: scrive `risultati/RISULTATI.md` da tutti i jsonl presenti, compresi quelli di `risultati/qwen3-14b/` quando arrivano.
- `strumenti/kaggle_giudice_src.py`, `kaggle_costruisci.py`, `kernel-metadata.json`: la stessa prova su GPU Kaggle (transformers, bitsandbytes nf4).
- `risultati/<cfg>.jsonl`: Qwen3-4B-Instruct-2507 Q4_K_M, una riga per (coppia, ordine): `id, ordine, k, cfg, pA, px`, più `ragionamento` e `seguito` per il cot. Il cot è parziale (solo qualità, 36 coppie complete). La prima corsa del cot, con il ragionamento troncato a 400 token, è stata scartata e non è qui.
- `risultati/RISULTATI.md`: generato, non si modifica a mano.

Nessun modello e nessun peso nel repo (`.gitignore` esclude `set.json` e i `.gguf`).

## Rifare la prova in locale (CPU)

```
python3 -m venv venv && . venv/bin/activate
CMAKE_ARGS="-DGGML_NATIVE=ON -DGGML_BLAS=OFF" pip install llama-cpp-python==0.3.38 huggingface_hub scikit-learn
hf download unsloth/Qwen3-4B-Instruct-2507-GGUF Qwen3-4B-Instruct-2507-Q4_K_M.gguf --local-dir modelli
# sha256 del file usato: 3605803b982cb64aead44f6c1b2ae36e3acdb41d8e46c8a94c6533bc4c67e597

cd plans/esperimenti/giudice-prosa-2026-12-05/strumenti
python costruisci_set.py --out set.json
python giudice.py diretto --modello ../../../../modelli/Qwen3-4B-Instruct-2507-Q4_K_M.gguf --out diretto.jsonl
python giudice.py cot --solo qualita --modello ... --out cot.jsonl     # altre: rubrica, assoluto, fewshot
python misura.py diretto.jsonl
python tabella.py
```

`giudice.py` accetta `--set`, `--solo qualita|ritmo`, `--campioni`, `--fili` (default 4). Un jsonl già presente si completa: le righe fatte non si rifanno. Con l'aggiunta di `set.json` accanto ai jsonl, `misura.py` lo legge dalla cartella corrente.

## Rifarla su Kaggle (GPU)

```
python3 strumenti/kaggle_costruisci.py --modello Qwen/Qwen3-14B --cfg diretto,rubrica,fewshot,cot --out CARTELLA/rs-r168-giudice.py
cp strumenti/kernel-metadata.json CARTELLA/     # id e titolo del proprio account
kaggle kernels push -p CARTELLA
python3 scripts/kaggle_attesa.py lancio SLUG
python3 scripts/kaggle_attesa.py attendi SLUG --max-ore 8   # sorveglia lo stato con l'intervallo stimato dai tempi veri
python3 scripts/kaggle_attesa.py semina RIEPILOGO.json SLUG # a corsa finita, registra i tempi veri
kaggle kernels output SLUG -p OUT
```

Da `OUT` si copiano i `<cfg>.jsonl` in `risultati/qwen3-14b/` e si rilancia `strumenti/tabella.py`. Le configurazioni valide per il kernel sono `diretto, rubrica, fewshot, cot, cot5` (cinque campioni a 0,7, maggioranza); l'assoluto non è nel kernel. Nota: nella prova, il kernel del 14B era ancora in coda dopo ore, quindi i suoi risultati non ci sono.

## Licenze (dai metadati dei pacchetti e delle schede dei modelli)

| Componente | Licenza |
|---|---|
| Qwen3-4B-Instruct-2507, Qwen3-14B, GGUF unsloth | Apache 2.0 |
| llama-cpp-python 0.3.38 | MIT |
| scikit-learn 1.9.1 | BSD-3-Clause |
| huggingface_hub 2.6.0 | Apache 2.0 |
| transformers | Apache 2.0 |
| bitsandbytes | MIT |

llama-cpp-python, scikit-learn e huggingface_hub letti dal venv della prova; transformers e bitsandbytes dai metadati su PyPI, perché non sono nel venv locale; i modelli dalla scheda su Hugging Face. Nessuna di queste librerie entra nel repo: sono dipendenze di una prova, fuori dai canali di ADR-0099 finché non servono a un cancello.
