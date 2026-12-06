# Turni elusi (R-160)

Qui `scripts/stato_compito.py` scrive `<id>.json` quando l'hook Stop lascia uscire un turno dopo tre blocchi senza Stato dichiarato, e `hook-push` lo fa committare prima del `git push`. Il passo `elusi` di `.github/workflows/piano.yml` boccia la PR che ha aggiunto un eluso finché accanto non c'è `<id>.sanato.json`, scritto da `python3 scripts/stato_compito.py sana ID --motivo "…"`. Riferimento: `docs/reference/RIFERIMENTO-PIANO-DI-RIPRESA.md` §2.5.
