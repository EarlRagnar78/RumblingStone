# ADR-0186 — La mappa dipinta nasce dalla pianta e la griglia da 1,5 m si disegna dal JSON

**Stato**: proposta (2026-12-18), numero provvisorio: va prenotato in `plans/adr-prenotati.json` su main al via del coordinatore.
**Data**: 2026-12-18
**Decisione-fonte**: il DM (Jfs), 2026-12-18 17:14 e 17:15 UTC, dopo il voto su P4 del nodo R-288: preferisce nettamente la mappa dipinta alla pianta in bianco e nero, vuole sopra una griglia da 1,5 m ben visibile, e conferma il flusso «JSON, pianta in bianco e nero, pianta dipinta, griglia».
**Rapporti**: esito e misure in `plans/esperimenti/pipeline-ibride-layout-mappe-2026-12-18/RICERCA.md` §11 e §12. Il JSON resta il contratto di [ADR-0030](ADR-0030-server-mcp-sui-tool.md) per gli strumenti e della skill `rumblingstone-mapmaking` per le mappe.

## Contesto

La prova P4 ha generato otto immagini della Stanza della Corona con SDXL base e ControlNet canny, partendo dalla pianta deterministica. La disposizione degli oggetti è rimasta. Il gate dei bordi che avevo fissato è fallito (IoU dei muri 0,17-0,29 in sette immagini su otto, richiamo dei bordi 0,02-0,14) perché misura la texture dei mattoni e non la posizione. Il voto di Jfs, non cieco, è per la dipinta. La distanza dagli AP è misurata solo con indicatori su pixel (RICERCA §13-15), e la prova è su una mappa sola. Il voto cieco a quattro del 18/12 ha scelto la v3 (ControlNet 0,6) con un filtro locale di contrasto e nitidezza, dichiarato post-elaborazione e non pittura.

## Decisione

Il flusso delle mappe a cui si vuole una hero map ha quattro passi in quest'ordine:

1. **JSON della mappa**: unica fonte di verità per muri, porte, quote, oggetti e UVTT.
2. **Pianta in bianco e nero**: il render deterministico del JSON (`render_map_svg.py`), che è anche l'ingresso Canny.
3. **Mappa dipinta**: SDXL base più ControlNet canny su Kaggle, a partire dalla pianta, con le scale e i semi provati (0,8 e 1,0, semi 0-3).
4. **Griglia da 1,5 m**: si disegna dal JSON sopra l'immagine dipinta, con doppio tratto (scuro e chiaro) perché si veda su zone chiare e scure. Non si ricava mai dalla pittura. Stile predefinito: `marcata` (scelta di Jfs del 18/12 17:53, più facile da usare al tavolo e da disegnare); il 19/12 Jfs, messe a confronto sulla mappa B la marcata chiara e una griglia ciano, ha preferito la chiara; il ciano resta come opzione; lo stile `ap` (linea sottile, scura e neutra, opacità circa 0,10, come misurata su Red Hand of Doom) resta come opzione per la stampa. Sopra la griglia vanno gli altri strati dal master: contorno dei muri, coordinate, chiavi d'area, scala e bussola.

La hero map è uno strato opzionale. Muri, linee di vista, UVTT e stampa tattica continuano a usare il JSON. Una mappa dipinta entra nel repo solo se passa questi controlli, scritti prima di guardare i risultati: posizione degli oggetti entro una casella dalla pianta (centroidi di pilastri, bracieri, porte), nessun oggetto nei muri o a mezz'aria, e il voto di Jfs per mappa.

## Alternative considerate

| Opzione | A favore | Contro |
|---|---|---|
| **Pianta, pittura, griglia dal JSON** (scelta) | tiene la geometria vera; la pittura è sostituibile | serve un kernel Kaggle per lotto |
| Pittura libera da prompt | più libertà d'immagine | la geometria non è più quella del gioco, nessun gate possibile |
| ComfyUI con Klein sul PC di Jfs | locale, senza coda | non esiste un ControlNet canny ufficiale per Klein al 14/12 |
| Solo pianta in bianco e nero | niente rischi | è la distanza dagli AP che Jfs vuole ridurre |

## Le conseguenze

Quello che si guadagna: un fondo dipinto per le mappe che Jfs sceglie, con la griglia di gioco sempre esatta.

Quello che si paga, e i limiti:
- **Fedeltà dei muri:** provata su una mappa. Muri sottili, scale e più piani non sono provati, e il gate dei bordi non li misura. Il gate sulla posizione degli oggetti va scritto e provato prima del primo lotto.
- **Licenza:** SDXL base è CreativeML OpenRAIL++-M, il ControlNet canny è openrail++, con restrizioni d'uso da riportare. Il ControlNet su Kaggle è un mirror di terzi con sha256 uguale all'originale. Prima che una mappa esca dal repo passa il gate di `rumblingstone-edizione`.
- **Kaggle:** una richiesta ogni 4 ore. Il caricamento dei pesi pesa circa 6 minuti e ogni immagine 35 s, quindi un kernel per lotto di mappe, non uno per mappa. La stima di 20 mappe per 4 semi in poco meno di un'ora non è misurata.
- **Una sola mappa e un voto non cieco:** il guadagno sugli AP resta non misurato fino a un voto cieco su più mappe.
- Le immagini dipinte non vanno nel repo finché il gate di uscita non passa; fino ad allora stanno in `/mnt/project-files/`.

**Prima di scrivere codice:** card a Jfs sul primo lotto, e per il renderer la catena `cartografo` poi `sviluppatore`.

## Attuazione (21/12): lo standard si rifà con un comando

**Contesto.** Il 21/12 alle 06:26 UTC Jfs ha scelto a vista, fra v3 e v5, il pannello a destra: la v5 con il colore della v3 e le celle muro della v3. Ha chiesto di documentare tutte le tecniche e i parametri e di lasciare la pipeline eseguibile da `dm.py`. Fino a quel giorno gli script dell'esperimento erano sette file da lanciare a mano, con i parametri sparsi fra file e RICERCA.

**Decisione.**
- `python3 scripts/dm.py mappa-dipinta <azione>` esegue lo standard: `piano` (passi, parametri e limiti), `prepara` (ritaglio e Canny, con il confronto col Canny dei kernel), `pittura`, `cpu` (colore, muri, contrasto, strati), `misure` (sei metriche contro gli AP, gate sugli oggetti, muri e pavimento). Il codice sta in `scripts/mappa_dipinta.py` e `scripts/mappa_dipinta_passi.py`.
- I numeri non sono nel codice: stanno in `PARAMETRI-P4.json`, chiave `standard_mappe_dipinte.eseguibile`. Gli script dell'esperimento restano com'erano, come prova.
- **La pittura non parte da sola.** `pittura` stampa `kaggle kernels push -p ...` e spinge solo con `--lancia`, e solo se l'ultimo `lancio` di qualunque kernel nel registro di `kaggle_attesa.py` ha più di 4 ore (regola di Jfs: una richiesta ogni 4 ore per tutto il progetto). Il lancio si registra solo se il push riesce. I due kernel dello standard (v5 per i dettagli, v3 per colore e muri) si spingono quindi a quattro ore uno dall'altro.
- Lo standard del 21/12 sostituisce quello del 19/12 (v3 con filtro forte), che resta in `PARAMETRI-P4.json` come precedente. Passi CPU: luminosità della v5 con a e b di Lab della v3 sfocati di 6 px, celle muro dalla v3, CLAHE clip 2,5 con nitidezza 1,6/-0,6 sigma 2, strati `marcata` con le chiavi d'area dal contratto.
- Guida passo per passo: `docs/how-to/GUIDA-MAPPA-DIPINTA.md`.

**Alternative considerate** (le ha confrontate chi ha scritto questa sezione; Jfs non le ha discusse).

| Opzione | Esito |
|---|---|
| Un comando per tutta la catena, Kaggle compreso, che spinge da solo | scartata: una richiesta ogni 4 ore per tutto il progetto è una quota di Jfs, e un comando che la consuma per effetto collaterale la brucia |
| Lasciare i sette script e documentare solo l'ordine | scartata: i parametri restavano sparsi fra script e RICERCA |
| Parametri dentro il codice del comando | scartata: ogni numero cambiato diventerebbe una modifica di codice, e il motivo si perde |

**Le conseguenze.**
- Si guadagna: la mappa dipinta si rifà con gli stessi numeri, i passi CPU sono provati su pitture sintetiche (`scripts/tests/test_mappa_dipinta.py`) e rifatti, strati compresi, sulle pitture vere del 19/12 con differenza massima 0 contro gli script.
- Si paga una dipendenza nuova, `opencv-python-headless` 5.1.0.95, in canale **testing** ([ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md)); senza, `prepara`, `cpu` e `misure` escono con 3 e dicono cosa installare. Serve l'ok del DM sulla PR #943.
- Resta fuori dal comando: la pittura su Kaggle, l'attesa e lo scarico, il voto cieco di Jfs, il gate d'uscita sulle licenze (skill `rumblingstone-edizione`) e la verifica che l'oggetto nella casella sia quello giusto.
- Le misure dichiarate contro gli AP (RMS 0,250, bordi 0,257, separazione 0,204) valgono per l'immagine con gli strati ritagliata alla scacchiera. `misure` su `3-contrasto.png` dà numeri diversi (0,230, 0,2354, 0,212): la differenza è nell'immagine misurata, non in OpenCV (misurato il 21/12).
- Una sola mappa e un solo seme restano provati. Il ritaglio della pianta e il colore dalla v3 valgono per la Stanza della Corona.
