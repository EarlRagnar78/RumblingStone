# ADR-0167 — I motori GPU gratuiti si orchestrano con uno scheduler piccolo e nostro

**Stato**: proposta (2026-12-03): la scelta è di Jfs (3/12); il codice è nel canale unstable e nessun adattatore ha mai parlato con un servizio vero
**Data**: 2026-12-03
**Decisione-fonte**: Jfs, 3/12: un orchestratore dei motori GPU con la lista dei motori e i token per usarli, che provi le code con un algoritmo scelto sul compito e sulla quota, e un controllo periodico che cerchi soluzioni migliori
**Rapporti**: nodo R-155 di `plans/PIANO-RIPRESA-ORCHESTRATA.md` (proposto come «R-050b», nome che il registro non sa leggere); dipende da R-050 e da ADR-0150 (sulla #519, non ancora su main); licenza dei pesi in [ADR-0019](ADR-0019-licenza-dei-pesi-non-del-software.md); prompt e immagini che passano da terzi in [ADR-0015](ADR-0015-standard-prompt-immagine.md) §5; canali di [ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md)

## Contesto

Il confronto cieco di R-050 ha bisogno di una GPU, e il repo non ne ha una. I motori gratuiti ci sono, ma ognuno ha le sue regole (letti il 03/12/2026 sulle pagine ufficiali, in `RICERCA-GPU-GRATIS.md`):

- Kaggle: circa 30 ore di GPU a settimana «o più», sessioni da 12 ore, coda variabile;
- Modal: 30 $ al mese di credito, L4 a 0,74 $ l'ora, carta obbligatoria per le GPU;
- Lightning: 5 crediti una tantum, telefono richiesto;
- ZeroGPU: 5 minuti al giorno, 60 secondi a chiamata, solo app Gradio.

Il materiale di partenza era un runner scritto per un solo motore alla volta. Nessun adattatore è mai stato eseguito su un servizio vero; Kaggle in coda da ore sulla T4, la P100 ritirata.

## Decisione

1. **Un modulo solo, `scripts/gpu_orchestra.py`**, in sola libreria standard. Ogni motore è un adattatore con la stessa interfaccia: `invia`, `stato`, `scarica`, più `annulla` e `configurato`. Kaggle, Modal, Lightning e ZeroGPU sono i quattro adattatori; un quinto si aggiunge con una classe.
2. **Uno scheduler piccolo**, nostro. Filtra i motori per VRAM richiesta, durata massima per chiamata e quota residua (azzerata a fine periodo); ordina per costo (prima i gratuiti), poi per coda osservata, poi per preferenza. Se un motore dà errore, quota o resta in coda oltre una soglia, annulla e passa al successivo. È l'idea del failover di SkyPilot senza il cluster.
3. **Una sola pubblicazione per motore** per ogni lancio, così una coda lunga non riempie l'account di kernel.
4. **Il confronto cieco ha il motore fisso.** `--cieco` esige `--motore` e non ripiega mai: due immagini da motori diversi non si confrontano alla cieca.
5. **I token stanno in un file locale di Jfs fuori dal repo**, con permessi 0600 e un account per servizio. Il modulo rifiuta un file dentro il repo o con permessi più larghi, non stampa mai un valore (solo «presente» o «assente»), non lo scrive nello stato e ripulisce da esso l'output dei comandi esterni. Anche la cartella di stato sta fuori dal repo.
6. **Il controllo settimanale propone, non cambia.** `controllo-settimanale` rilegge poche pagine di quote, il feed delle release di SkyPilot e, solo con `--con-cautela`, GPU Finder; confronta con l'ultima lettura salvata e stampa un rapporto con proposte da portare su una card. Scrive le osservazioni solo con `--salva`. Non tocca motori, profili o ordine. Esce 1 se ci sono proposte.
7. **Nessuna libreria nuova**: la libreria standard basta, quindi ADR-0099 non scatta. Se SkyPilot dovesse servire per RunPod o Vast, entrerebbe come adattatore opzionale dal canale unstable, con la sua misura.

## Alternative scartate

- **SkyPilot** (Apache-2.0): è lo standard di fatto per il failover fra provider, ma lavora su VM e cluster a pagamento, non ha Kaggle né Lightning, e un job vale una VM. Qui un lancio è un kernel su una quota gratuita. Resta come adattatore opzionale futuro.
- **dstack** (MPL-2.0): chiede un server con stato che qualcuno deve tenere acceso, per un uso sporadico di una persona sola.
- **Modal da solo**: copre uno dei quattro motori, e chiede la carta.
- **Prefect o Dagster**: orchestrano pipeline di dati; porterebbero un'installazione e un server per decidere dove lanciare un job alla settimana.
- **Lo standard di fatto per il confronto** (un harness unico per tutti i motori): non esiste per i piani gratuiti. La misura vera, il tempo GPU per immagine, manca finché nessun adattatore gira.

## Le conseguenze

- Aggiungere un motore costa una classe e un profilo; lo scheduler non cambia.
- Il profilo di quota è una stima scritta nel codice (Kaggle 30 h a settimana, Modal 2.430 minuti al mese calcolati dal listino, Lightning 380 minuti calcolati con un credito a un dollaro, ZeroGPU 5 minuti al giorno). Il consumo registrato è la durata stimata del lavoro, non quella misurata.
- Il controllo non scopre motori nuovi da solo: le pagine di quote sono lette con un euristico a righe, e un cambio di formato produce rumore, non un errore. Decide sempre Jfs.
- Chi lancia da un'altra macchina deve rifare token e stato: nessuno dei due vive nel repo.
- Prompt e immagini passano da terzi ([ADR-0015](ADR-0015-standard-prompt-immagine.md) §5): chi sceglie un motore sceglie anche dove passano.

## I limiti, detti chiaramente

- **Nessun adattatore è stato eseguito su un servizio vero.** I 42 test girano senza rete, con adattatori finti e un guardiano sul socket.
- **Kaggle**: i comandi sono letti dall'aiuto della CLI 2.2.5, non provati. La T4 era in coda da ore e la P100 è stata ritirata.
- **Modal**: scritto dalla conoscenza dell'SDK (`Function.from_name().spawn()`, `FunctionCall.from_id().get(timeout=0)`, `cancel()`), non verificato. Non distingue la coda dall'esecuzione.
- **Lightning**: scheletro, `invia` risponde `non_implementato` e lo scheduler passa oltre.
- **ZeroGPU**: bozza Gradio non provata, scartata dalla durata per qualunque lavoro sopra un minuto.
- **Nessun tempo GPU misurato.**
- **Il controllo settimanale non è agganciato a un job pianificato**; il comando è pronto e va chiesto a Jfs dove farlo girare.

Si passa ad accettata quando Kaggle ha eseguito un lavoro vero con un token di Jfs e il tempo GPU è nello stato.
