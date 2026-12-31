"""Interfaccia locale del DM, il ripiego senza Foundry (R-238, ADR-0181 §6).

Un adattatore a parte: parla solo con l'API REST (`scripts/api_rotte.py`) e non importa il motore
(il pacchetto del motore). Disegna i moduli dagli schemi del contratto, così un tool nuovo del manifest compare
senza codice di interfaccia. Si avvia con `python3 -m interfacce.locale` dalla radice del repo.
"""
