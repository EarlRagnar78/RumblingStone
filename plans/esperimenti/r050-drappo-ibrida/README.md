# R-050 · Drappo, pipeline ibrida: come rilanciare

Script e parametri del lancio che ha prodotto la v28 del Drappo di Tarsilia.
Niente immagini pesanti: i master e i crops stanno in `/mnt/project-files/`, non nel repo.

## File

| File | Ruolo |
|---|---|
| `build.py` | prepara `crops.json` (ritagli dei nove volti) dal frame v25 |
| `coda.kernel.txt` | genera il kernel Kaggle: pesi FLUX 3 Image Klein, grafo ComfyUI, semi |
| `kernel-metadata.json` | metadati del kernel; `id` con segnaposto `UTENTE-KAGGLE` |
| `comp27.py` | compone i ritagli rigenerati sulla base (v27) |
| `fix28.py` | ritocco locale su CPU (fumo, barba, cappello) → v28 |
| `verifica.py` | verificatore di coerenza (YuNet, RT-DETR, OWLv2); vedi GUIDA-IMMAGINI §8.5 |

## Come rilanciare

1. Sostituire `UTENTE-KAGGLE` in `kernel-metadata.json` con il proprio utente.
2. Leggere `/mnt/project-files/consumi/kaggle-attesa.jsonl`: un job alla volta,
   al massimo uno ogni 4 ore.
3. `kernel-metadata.json` e `coda.kernel.txt` puntano a percorsi di `/mnt/project-files/`
   e a un `kernel` Kaggle precedente (`lancio-v18`): non sono autosufficienti.
4. Verificare con `python3 -I verifica.py IMG OUTDIR --riferimento GEMINI864.png`
   (`--solo-scala` esce dopo la misura dei volti).
   Il Gemini originale sta nella storia git del ramo, a 1536x2752: va portato a 864x1536.

## Limiti

- `build.py` e `comp27.py` leggono percorsi assoluti: il rilancio richiede gli
  stessi file. In `build.py` il percorso `/tmp/claude-0/c17/ver25/v25.png` va
  sostituito con
  `/mnt/project-files/ambienti-flux-r050-2026-12-03/f3k4/finali/A-drappo-s2-v25.png`
  (stessi pixel; è un frame della nostra catena, non un output Gemini).

## Misura della distanza (misura_ritaglio.py)

`misura_ritaglio.py` (copia da `/mnt/project-files/ambienti-flux-r050-2026-12-03/ricetta-ritocco/`)
misura la distanza DINOv2/CLIP fra una regione della nostra immagine e la stessa regione dell'immagine Gemini:
`python3 -I misura_ritaglio.py REF.png x0 y0 x1 y1 cand1.png [cand2.png ...]` (box in frazioni 0-1).
Scarica i modelli `facebook/dinov2-small` e `openai/clip-vit-base-patch32`: serve rete.
Nella ricetta (20/12) il guadagno misurato sul Drappo era +0,01, dentro lo spread 0,01-0,02: la misura non
conferma da sola il miglioramento visibile. Il confronto a occhio resta quello che decide.
