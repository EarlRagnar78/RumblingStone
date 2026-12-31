"""Plugin di esempio (R-312): gli hook pluggy che il contratto prevede.

Si carica solo con `attivo = true` nella tabella `[plugin.esempio]` di
`integrazioni.toml` (R-236), che nel repo è spenta: serve a mostrare la forma.
Le funzioni `dm_*` non hanno bisogno di decoratori, il caricatore le marca.
Un hook che il plugin non implementa non è un errore.
"""
from __future__ import annotations


def dm_registra(registro):
    """Aggiunge i comandi del plugin al registro (R-311)."""


def dm_verifica():
    """Il controllo di salute: un elenco di {controllo, stato, motivo, luogo}."""
    return [{"controllo": "esempio.sempre_ok", "stato": "ok", "motivo": "nessuna dipendenza", "luogo": ""}]


def dm_su_sessione_chiusa(esito):
    """Chiamato a fine sessione; l'esempio non fa niente."""
