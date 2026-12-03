"""App Modal di gpu_orchestra (BOZZA, MAI ESEGUITA su Modal).

Esegue lo stesso kernel che gira su Kaggle, dopo aver sostituito il percorso di
uscita /kaggle/working con /out, che e' un Volume Modal ('rs-gpu-orchestra-out',
cartella 'uscite'). Il kernel arriva da RS_GPU_KERNEL, impostata da gpu_orchestra.py.

Da verificare al primo uso: add_local_file, Volume.from_name(create_if_missing),
Function.from_name().spawn(), il supporto torch sulla GPU scelta e se il kernel regge
su L4 (24 GB) come su T4. Nessun token qui: Modal legge MODAL_TOKEN_ID e
MODAL_TOKEN_SECRET dall'ambiente. Nome dell'app e della funzione: gli stessi di
`Modal.APP` e `Modal.FUNZIONE` in gpu_orchestra.py.
"""
import os
from pathlib import Path

import modal

KERNEL = Path(os.environ["RS_GPU_KERNEL"])

app = modal.App("rs-gpu-orchestra")
volume = modal.Volume.from_name("rs-gpu-orchestra-out", create_if_missing=True)
image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("git")
    .pip_install("torch", "torchvision", "torchaudio")
    .add_local_file(str(KERNEL), "/root/kernel_kaggle.py")
)


@app.function(image=image, gpu="L4", timeout=40 * 60, volumes={"/out": volume})
def genera():
    import subprocess
    testo = Path("/root/kernel_kaggle.py").read_text().replace("/kaggle/working", "/out/uscite")
    Path("/root/kernel_modal.py").write_text(testo)
    Path("/out/uscite").mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["python", "/root/kernel_modal.py"])
    volume.commit()
    return r.returncode
