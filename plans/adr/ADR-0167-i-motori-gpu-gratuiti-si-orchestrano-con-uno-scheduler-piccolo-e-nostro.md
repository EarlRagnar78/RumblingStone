# ADR-0167 — I motori GPU gratuiti si orchestrano con uno scheduler piccolo e nostro

**Stato**: proposta (2026-12-03): la scelta è di Jfs (3/12); il codice è nel canale unstable. Emendata il 3/12 sera: Modal e Lightning escono, perché chiedono la carta di credito
**Data**: 2026-12-03
**Decisione-fonte**: Jfs, 3/12: un orchestratore dei motori GPU con la lista dei motori e i token per usarli, che provi le code con un algoritmo scelto sul compito e sulla quota, e un controllo periodico che cerchi soluzioni migliori. Poi, 3/12 sera: «non voglio motori che vogliono la mia carta di credito»
**Rapporti**: nodo R-155 di `plans/PIANO-RIPRESA-ORCHESTRATA.md` (proposto come «R-050b», nome che il registro non sa leggere); dipende da R-050 e da ADR-0150 (sulla #519, non ancora su main); licenza dei pesi in [ADR-0019](ADR-0019-licenza-dei-pesi-non-del-software.md); prompt e immagini che passano da terzi in [ADR-0015](ADR-0015-standard-prompt-immagine.md) §5; canali di [ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md)

## Contesto

Il confronto cieco di R-050 ha bisogno di una GPU, e il repo non ne ha una. I motori gratuiti ci sono, ma ognuno ha le sue regole (letti il 03/12/2026 sulle pagine ufficiali, in `RICERCA-GPU-GRATIS.md`):

- Kaggle: circa 30 ore di GPU a settimana «o più», sessioni da 12 ore, coda variabile;
- Modal (30 $ al mese, carta obbligatoria per le GPU) e Lightning (5 crediti una tantum, telefono richiesto) erano nel primo disegno e sono stati tolti: vedi la regola 8;
- ZeroGPU: 5 minuti al giorno, 60 secondi a chiamata, solo app Gradio.

Il materiale di partenza era un runner scritto per un solo motore alla volta. Il kernel R-050 su Kaggle era in coda da ore sulla T4 (la P100 è ritirata) e, riletto la sera del 3/12, risultava completato: 6 immagini su 6.

## Decisione

1. **Un modulo solo, `scripts/gpu_orchestra.py`**, in sola libreria standard. Ogni motore è un adattatore con la stessa interfaccia: `invia`, `stato`, `scarica`, più `annulla` e `configurato`. Kaggle e ZeroGPU sono i due adattatori; un terzo si aggiunge con una classe.
2. **Uno scheduler piccolo**, nostro. Filtra i motori per VRAM richiesta, durata massima per chiamata e quota residua (azzerata a fine periodo); ordina per costo (prima i gratuiti), poi per coda osservata, poi per preferenza. Se un motore dà errore, quota o resta in coda oltre una soglia, annulla e passa al successivo. È l'idea del failover di SkyPilot senza il cluster.
3. **Una sola pubblicazione per motore** per ogni lancio, così una coda lunga non riempie l'account di kernel.
4. **Il confronto cieco ha il motore fisso.** `--cieco` esige `--motore` e non ripiega mai: due immagini da motori diversi non si confrontano alla cieca.
5. **I token stanno in un file locale di Jfs fuori dal repo**, con permessi 0600 e un account per servizio. Il modulo rifiuta un file dentro il repo o con permessi più larghi, non stampa mai un valore (solo «presente» o «assente»), non lo scrive nello stato e ripulisce da esso l'output dei comandi esterni. Anche la cartella di stato sta fuori dal repo.
6. **Il controllo settimanale propone, non cambia.** `controllo-settimanale` rilegge poche pagine di quote, il feed delle release di SkyPilot e, solo con `--con-cautela`, GPU Finder; confronta con l'ultima lettura salvata e stampa un rapporto con proposte da portare su una card. Scrive le osservazioni solo con `--salva`. Non tocca motori, profili o ordine. Esce 1 se ci sono proposte.
8. **Solo motori che non chiedono la carta di credito** (Jfs, 3/12 sera). Modal e Lightning non sono adattatori: l'adattatore di Modal era scritto a memoria e non è mai stato eseguito, quello di Lightning era uno scheletro. Il profilo di ogni motore ha `costo=0`, e un test lo esige; un motore che chieda una carta non entra senza una nuova scelta di Jfs.
7. **Nessuna libreria nuova**: la libreria standard basta, quindi ADR-0099 non scatta. Se SkyPilot dovesse servire per RunPod o Vast, entrerebbe come adattatore opzionale dal canale unstable, con la sua misura.

## Alternative scartate

- **SkyPilot** (Apache-2.0): è lo standard di fatto per il failover fra provider, ma lavora su VM e cluster a pagamento, non ha Kaggle, e un job vale una VM. Qui un lancio è un kernel su una quota gratuita. Resta come adattatore opzionale futuro.
- **dstack** (MPL-2.0): chiede un server con stato che qualcuno deve tenere acceso, per un uso sporadico di una persona sola.
- **Modal e Lightning**: scartati il 3/12 sera da Jfs perché chiedono la carta.
- **Prefect o Dagster**: orchestrano pipeline di dati; porterebbero un'installazione e un server per decidere dove lanciare un job alla settimana.
- **Lo standard di fatto per il confronto** (un harness unico per tutti i motori): non esiste per i piani gratuiti. La misura vera, il tempo GPU per immagine, manca finché nessun adattatore gira.

## Le conseguenze

- Aggiungere un motore costa una classe e un profilo; lo scheduler non cambia.
- Il profilo di quota è una stima scritta nel codice (Kaggle 30 h a settimana, ZeroGPU 5 minuti al giorno). Il consumo registrato è la durata stimata del lavoro, non quella misurata.
- Il controllo non scopre motori nuovi da solo: le pagine di quote sono lette con un euristico a righe, e un cambio di formato produce rumore, non un errore. Decide sempre Jfs.
- Chi lancia da un'altra macchina deve rifare token e stato: nessuno dei due vive nel repo.
- Prompt e immagini passano da terzi ([ADR-0015](ADR-0015-standard-prompt-immagine.md) §5): chi sceglie un motore sceglie anche dove passano.

## I limiti, detti chiaramente

- **Kaggle è provato, ma a mano.** Il kernel R-050 (ComfyUI con FLUX.2 klein, 6 immagini) è stato inviato con la CLI, è passato dalla coda ed è completato il 3/12: 1.220 secondi di kernel su due T4 da 15 GB, di cui 230 di preparazione; per immagine 25-50 s a 1536x864 e 42-47 s a 2304x1296 con il modello distillato, 358-376 s con il modello base. Picco di VRAM 9,4-13,3 GB. Dati in `/mnt/project-files/ambienti-flux-r050-2026-12-03/kaggle-uscite-c4c5c6/`. L'adattatore `Kaggle` ha poi fatto il giro intero (`lancia`, `stato`, `scarica`) con un kernel minimo, la sera del 3/12 con il token di Jfs: il kernel `rs-gpu-orchestra-prova-r155` è partito, è risultato completo e ha restituito il suo file di prova. Il kernel era in `in_corso` a fine `lancia` (la coda non si è fatta sentire) e lo stato è passato a `scaricato`.
- **ZeroGPU**: bozza Gradio non provata, scartata dalla durata per qualunque lavoro sopra un minuto.
- **Le quote nei profili sono stime**; il consumo registrato è la durata stimata, non quella misurata.
- **Il controllo settimanale** gira nel job `lunedi` di `piano.yml` dopo la scelta di Jfs del 3/12 (#627), senza `--salva` e senza bloccare il job; non è provato su un runner vero.

Resta da fare perché sia accettata: scrivere nello stato il tempo GPU misurato (oggi `usato_min` è la durata stimata, 3 minuti per la prova), e provare ZeroGPU o toglierlo.

## Seguito del 5/12: quando guardare un kernel in coda

**Contesto.** Il controllo dei kernel Kaggle girava ogni 20 minuti a prescindere. Il 4/12 il kernel F3K4 è rimasto in coda oltre tre ore e mezza, poi ha girato per pochi minuti: venti minuti fissi svegliano il thread per niente nella prima fase e scoprono la fine in ritardo nella seconda. Il tempo in coda non lo registrava nessun file e l'API di Kaggle non lo dà: dice solo lo stato.

**Decisione.** `scripts/kaggle_attesa.py` tiene un registro condiviso di lanci e stati, ne ricava coda e durata, e fissa l'intervallo al 30% della fine stimata (mediana dei campioni più lunghi di quanto è già passato, più la durata mediana), fra 2 e 60 minuti, con jitter del 10%. È lo schema standard del polling con backoff e jitter, con la stima al posto del raddoppio, perché qui l'attesa ha una distribuzione che si può misurare. Con meno di 3 campioni resta il controllo fisso di 20 minuti: nessuna stima finta. Con la quota esaurita non si guarda più. Scelta la frazione dal conto: 0,3 batte il fisso a 20 minuti su controlli, ritardo medio e ritardo p95 sulle corse sintetiche; 0,4 scende a 6,4 controlli ma peggiora il p95 (22,6 contro 18,9).

**Conseguenze.** Meno risvegli del thread durante una coda lunga, fine scoperta prima su un kernel breve. Il costo è un registro in più e una stima che per ora poggia su 5 durate e nessuna coda vera.

**Limiti.** Il confronto prima/dopo è su corse sintetiche e lo dice l'etichetta dell'uscita. I tempi derivati dagli stati sono per eccesso di un intervallo di osservazione. Non guarda l'ora del giorno: con meno di una decina di corse non c'è modo di sapere se la coda dipende dalla fascia oraria.
