# ADR-0163 — Il coordinatore conta i token prima di avviare thread in parallelo

**Stato**: proposta (2026-12-03): approvata a voce da Jfs il 3/12 (05:15), da accettare dopo la prima settimana di uso
**Data**: 2026-12-03
**Decisione-fonte**: richiesta di Jfs del 3/12: avviare da 2 a 4 thread insieme quando, sommati con il coordinatore, stanno dentro i token; un contatore totale che il coordinatore possa richiamare; attivato in automatico sul piano e sull'avvio dei thread
**Rapporti**: nodo R-144 di `plans/PIANO-RIPRESA-ORCHESTRATA.md`; misura del contesto di [ADR-0158](ADR-0158-il-modello-parte-dal-minimo-misurato-e-il-contesto-si-misura.md); [ADR-0161](ADR-0161-il-lavoro-rimasto-ha-un-registro-con-caselle-e-una-misura.md); canali di [ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md); superato in parte da [ADR-0166](ADR-0166-la-soglia-si-legge-dalla-finestra-misurata-e-la-sveglia-propone-senza-eseguire.md) (le soglie si leggono dalle finestre misurate; il budget stimato resta il ripiego)

## Contesto

Il piano di ripresa ha decine di nodi pronti, e ogni thread aperto in parallelo consuma la stessa quota del coordinatore. Finora si apriva un thread alla volta, a occhio, e il limite settimanale si scopriva solo quando scattava.

Lo strumento delle sessioni (`get_session`) espone, per ogni sessione dell'account, coordinatore compreso, i token in ingresso e in uscita, la cache letta e scritta, il costo in dollari e il contesto usato. Solo sulla sessione che chiama dà anche lo stato della finestra di 5 ore e il suo reset. È la fonte già usata per `thread.tsv` del 27/11.

Non si legge in nessun modo la quota residua del piano. Il costo è il prezzo equivalente dell'API, e il limite settimanale si vede solo dopo che è scattato. Gli strumenti che la comunità usa per contare, `ccusage` e `/cost`, leggono le trascrizioni locali; ogni thread è un container a sé, quindi nessuno vede gli altri. Per questo non bastano, e il contatore somma i dati del server.

## Decisione

1. **Uno strumento, `scripts/contatore_token.py`** (solo stdlib, canale unstable), con `registra`, `stato`, `verdetto N`, `calibra`, `--installa DIR` e `--check-copia`. Configurazione in `plans/contesto/consumi.json`.
2. **Un registro di istantanee.** `usage` è cumulativo, quindi la spesa della settimana è la differenza dall'ultima istantanea precedente al reset (mercoledì 07:00 UTC). Il registro è `/mnt/project-files/consumi/registro.jsonl`. Dove manca la base, la sessione conta per intero ed è marcata «sovrastima».
3. **La regola del verdetto**, un'euristica e scritta come tale. ATTENDI se la finestra di 5 ore non è «allowed», se la sua istantanea ha più di 30 minuti, o se c'è un limite settimanale registrato dopo il reset. Altrimenti k è il numero di thread che stanno sotto il 70% del budget settimanale, a 31,6 $ per thread (mediana degli 89 thread di `thread.tsv`), al più 4 e al più N. La soglia è quella fissata da Jfs il 3/12 alle 10:58 (ora di Roma): la settimana resta sotto il 70% e la finestra di 5 ore sotto il 75%, perché il resto della quota dell'abbonamento serve ad altri progetti. Oggi il 70% si applica al budget stimato; la finestra di 5 ore al 75% entra con R-152, che legge l'utilizzo misurato delle due finestre. La fonte sta nel campo `soglia_fonte` di `consumi.json` e il verdetto la stampa.
4. **Budget iniziale 300 $, INFERRED.** `calibra` lo ricava dalla spesa della settimana in cui si registra un limite, ma solo se l'istantanea con il limite è presa mentre il limite è ancora attivo: un record visto dopo il reset non calibra.
5. **Il coordinatore non ha il repo.** Usa la copia installata con `--installa /mnt/project-files/consumi/`. Prima di avviare thread chiama `get_session` sulla propria sessione e su quelle dei thread aperti, salva i JSON, poi `registra` e `verdetto N`. Il verdetto entra nel passo di avvio dei thread del piano.

## Le conseguenze

- Il coordinatore può avviare più thread insieme con un numero davanti, e rifiuta quando la finestra è chiusa o i dati sono vecchi.
- Prova su dati veri (3/12, due record reali): 76,98 $ su 300 $ (25,7%), entrambe le sessioni sovrastimate perché alla prima istantanea, finestra «allowed», `verdetto 4` dà AVVIA 4.
- 32 test unittest coprono estrazione, reset settimanale, sovrastima, calibrazione e copia.
- Si paga un passo in più a ogni avvio (due o tre chiamate a `get_session` e due comandi) e un registro da tenere sul volume dei progetti.

## I limiti, detti chiaramente

- **È un'euristica.** Misura il costo equivalente API, non la quota del piano, che nessun campo espone. Un verdetto AVVIA non garantisce che il limite non scatti.
- **Il budget è una stima.** 300 $ è INFERRED; fino al primo limite registrato con `calibra` la soglia del 70% poggia su un numero non verificato. R-152 la sposta sull'utilizzo misurato.
- **La soglia limita gli avvii, non i thread già partiti.** Un thread avviato sotto soglia può portare la settimana oltre il 70%: il contatore non lo ferma. R-152 valuta la pausa del lavoro non urgente.
- **La prima settimana sovrastima.** Senza una base nel registro ogni sessione conta per intero, anche la spesa fatta prima del reset.
- **Il costo per thread è una mediana** di un solo mese di thread; un thread pesante la supera.
- **La copia in `/mnt/project-files/consumi/` può restare indietro** rispetto a `main`. `--check-copia` lo dice (esce 1), ma va lanciato.
- Mai girato nel flusso reale del coordinatore: il primo uso dice se i passi si tengono.

Se la prima settimana mostra un limite scattato con un verdetto AVVIA, si ricalibra il budget o si abbassa la soglia, e l'ADR passa ad accettata con la misura.
