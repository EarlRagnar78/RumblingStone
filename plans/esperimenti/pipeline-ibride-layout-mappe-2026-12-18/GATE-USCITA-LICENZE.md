# Gate d'uscita delle mappe dipinte (R-288)

Cinque domande di `docs/how-to/GUIDA-CONDIVISIONE-IP.md` §7, applicate alla pipeline pianta, pittura SDXL con ControlNet, strati. Letto il 19/12 (testo della licenza SDXL letto da Hugging Face, `LICENSE.md` del modello base).

**Esito: le immagini dipinte non escono dal repo.** Restano in `/mnt/project-files/pipeline-ibride-2026-12-18/` e nel repo entrano solo parametri, script e misure. Le due caselle aperte in fondo sono chiuse (RICERCA §19); per far entrare una mappa dipinta restano la consegna vera, con `PROVENIENZA.txt`, e il passaggio dalla skill `rumblingstone-edizione`.

| Casella | Esito | Perché |
|---|---|---|
| Caso (§0) | Materiale originale | La pianta viene dal contratto JSON del nostro master; nessuna pagina AP è input della pittura (le pagine Paizo e Wizards servono solo per misure, in `/mnt`, mai nel repo). |
| Va ai giocatori? | Non ancora | La mappa della Stanza della Corona è materiale del DM: un file per i giocatori passa dal filtro anti-spoiler e da `pg-`. |
| Va in pubblico? | No | Niente `pregen-pcgen/`, niente verbatim non-SRD; la nota di §3 serve solo se esce. |
| Illustrazioni | Casella aperta | Nessun artista vivente nel prompt, ma il prompt della v2 e della v3 dice «Paizo adventure path style»: un nome di editore come riferimento di stile. Va tolto dal prompt prima di qualunque uscita, e la prossima esecuzione su Kaggle parte senza (non l'ho rilanciata: Kaggle è occupato e una richiesta ogni 4 ore). La provenienza va scritta in `PROVENIENZA.txt` accanto a ogni immagine che entra. |
| Denaro | No | ADR-0005, uso non commerciale. |

## Licenze dei componenti

| Componente | Licenza | Cosa implica per noi |
|---|---|---|
| SDXL base 1.0 | CreativeML Open RAIL++-M | Il licenziante non rivendica diritti sull'output; chi genera risponde dell'output e dei suoi usi, che non possono violare le restrizioni d'uso del §5 della licenza. Chi ridistribuisce il modello o derivati deve passare quelle restrizioni e una copia della licenza: noi non ridistribuiamo pesi. |
| ControlNet canny SDXL (diffusers) | openrail++ all'origine | I pesi usati arrivano da un mirror di terzi su Kaggle che dichiara «Other»; gli sha256 coincidono con quelli dell'originale (`PARAMETRI-P4.json`). Casella aperta: la licenza del mirror non è quella dell'originale, e per un'uscita va citato l'originale. |
| Texture mattone (`castle_brick_07`, opzione `muri`) | CC0, Poly Haven | Già nel repo con indice e MD5 (`scripts/texture-cc0/`). |
| diffusers, transformers, OpenCV, scikit-image | Apache 2.0, BSD | Librerie dello strumento, non entrano nell'output. |

## Le due caselle aperte (chiuse il 19/12, RICERCA §19)

1. Togliere «Paizo adventure path style» dal prompt e dire in `PROVENIENZA.txt` come è stata fatta l'immagine (modello, versione, semi, parametri).
2. Decidere se il mirror di terzi del ControlNet basta, o se si carica l'originale diffusers come modello Kaggle di Jfs.

Il resto del gate (rating di un lettore a freddo, passaggio dalla skill `rumblingstone-edizione` prima della consegna) resta alla consegna vera di una mappa.
