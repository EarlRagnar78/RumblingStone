# R-302: il manifest dei tool contro lo schema, prima e dopo (21/12/2026)

Scelta di Jfs sulla card: `jsonschema`, con tutte le dipendenze nel bundle, ruote compilate comprese.

| Misura | Prima (validatore a mano) | Dopo (`jsonschema`, Draft 7) |
|---|---|---|
| Difetti iniettati presi (`banco_manifest.py`, 22 difetti) | 19 su 22; persi: campo sconosciuto, chiave di `exit_codes` non numerica, `args` che non è una lista (che anzi fa crash con `AttributeError`) | 22 su 22 |
| Il manifest vero: problemi dichiarati | 0 | 28 prima della correzione, 0 dopo: il validatore a mano non vedeva 3 campi mancanti per voce e il campo `mcp_vietati`, che il server MCP usa davvero ma lo schema non conosceva |
| Tempo di `tools_manifest.py --check` (mediana di 5) | 2,75 s | 2,96 s (la sola validazione: 0,06 s) |
| Righe di validazione nel codice | 90, con gli enum copiati dallo schema | 40, nessun enum copiato |
| Peso per piattaforma | 0 | 5 ruote, 574 KB, una compilata (`rpds-py`); il bundle offline le scarica tutte perché parte da `requirements.txt` |

Correzioni al manifest per farlo conformare: 12 voci senza `overwrites` e `generated_header` nelle uscite o senza `required` negli ingressi (messi a `false` e a `true`: sono valori di riposo, non una verifica del comportamento di quei tool), `required` tolto dalle uscite dove lo schema non lo ammette, e `mcp_vietati` aggiunto allo schema.

Limite onesto: `jsonschema` entra in `requirements.txt` e il cancello `tools_manifest --check` è bloccante in CI, ma il componente è in canale testing (ADR-0099). Per ADR-0099 un passo bloccante non dovrebbe dipendere da un componente non stable; `test_canali.py` guarda solo i nomi scritti nei comandi e non lo vede. Resta da promuoverlo a stable con le sue 10 run e 14 giorni.
