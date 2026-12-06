"""Flusso residuo riscalato per girare in fp16 (T4, sm75), scritto da noi.

Matematica, non codice: la ricetta `rescale_residual` (S = 1024) descritta
nella PR 17385 di Unsloth (https://github.com/unslothai/unsloth/pull/17385) e
il problema in diffusers#15398 e flux-3-image-klein#12. Il codice di quel
repo sotto `studio/` è AGPL-3.0: qui non ne è stata copiata nessuna riga.

Idea. Il flusso residuo del testo supera 65504 (primo overflow: uscita di
`context_embedder`, 114.919). Si conserva x/S invece di x. L'identità è
esatta se:
  - le proiezioni non hanno bias (la scala passa attraverso);
  - le norme RMS sono invarianti di scala, con eps divisa per S**2;
  - ogni ramo (attenzione, MLP) restituisce il suo contributo diviso per S: il 1/S si piega nei pesi di ingresso e di uscita, così nemmeno il prodotto della proiezione esce da fp16.
Il prodotto interno ai rami resta nell'intervallo fp16 perché l'ingresso
dei rami è già normalizzato.
"""
from __future__ import annotations

import torch
from torch import nn

S = 1024.0


class RMSNorm(nn.Module):
    def __init__(self, dim: int, eps: float = 1e-6):
        super().__init__()
        self.weight = nn.Parameter(torch.ones(dim))
        self.eps = eps
        self.scala = 1.0  # S del flusso che riceve

    def forward(self, x):
        xf = x.float()
        var = xf.pow(2).mean(-1, keepdim=True)
        y = xf * torch.rsqrt(var + self.eps / self.scala**2)
        return (y * self.weight.float()).to(x.dtype)


class Blocco(nn.Module):
    """Blocco pre-norm: x + Ramo(norma(x)), con ramo MLP SwiGLU senza bias."""

    def __init__(self, dim: int, ff: int):
        super().__init__()
        self.norma = RMSNorm(dim)
        self.su = nn.Linear(dim, ff, bias=False)
        self.porta = nn.Linear(dim, ff, bias=False)
        self.giu = nn.Linear(ff, dim, bias=False)
        self.scala = 1.0

    def forward(self, x):
        self.norma.scala = self.scala
        h = self.norma(x)
        ramo = self.giu(torch.nn.functional.silu(self.porta(h)) * self.su(h))
        return x + ramo


class Pila(nn.Module):
    def __init__(self, dim: int = 64, ff: int = 128, n: int = 2):
        super().__init__()
        self.ingresso = nn.Linear(dim, dim, bias=False)
        self.blocchi = nn.ModuleList(Blocco(dim, ff) for _ in range(n))
        self.finale = RMSNorm(dim)
        self.scala = 1.0

    def forward(self, x):
        x = self.ingresso(x)
        for b in self.blocchi:
            b.scala = self.scala
            x = b(x)
        self.finale.scala = self.scala
        return self.finale(x)


def imposta_scala(modello: Pila, s: float) -> Pila:
    """Porta il flusso residuo a x/s. Il 1/s si piega nei pesi dell'ingresso e
    di ogni proiezione d'uscita di ramo (senza bias, quindi esatto), così
    nemmeno il prodotto della proiezione supera l'intervallo di fp16. Si
    applica una volta sola, su un modello a scala 1."""
    assert modello.scala == 1.0, "scala già impostata"
    modello.scala = s
    with torch.no_grad():
        modello.ingresso.weight.div_(s)
        for b in modello.blocchi:
            b.giu.weight.div_(s)
    return modello
