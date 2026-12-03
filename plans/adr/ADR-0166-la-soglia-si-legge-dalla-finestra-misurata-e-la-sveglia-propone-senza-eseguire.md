# ADR-0166 — La soglia si legge dalla finestra misurata, e la sveglia propone senza eseguire

**Stato**: proposta (2026-12-03): le soglie sono di Jfs (3/12, 10:58 ora di Roma), i tre gradini sono stati concordati col coordinatore; i valori del gradino b e c vanno confermati con Jfs
**Data**: 2026-12-03
**Decisione-fonte**: Jfs, 3/12: la settimana sotto il 70%, la finestra di 5 ore sotto il 75%; e, alle 10:22Z, la richiesta di una sveglia del coordinatore riusabile in altri progetti
**Rapporti**: nodo R-152 di `plans/PIANO-RIPRESA-ORCHESTRATA.md`; supera in parte [ADR-0163](ADR-0163-il-coordinatore-conta-i-token-prima-di-avviare-thread-in-parallelo.md) (il budget stimato diventa il ripiego, non la regola); canali di [ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md)

## Contesto

ADR-0163 contava il costo equivalente API e lo confrontava con un budget di 300 $ inventato. Lo dichiarava: nessun campo di `get_session` dà la quota residua del piano. Ma `claude -p` in formato stream-json emette un `rate_limit_event` con l'utilizzo delle due finestre dell'abbonamento, la settimana (`seven_day`) e le cinque ore (`five_hour`), ciascuna con `utilization`, `status` e `resetsAt`. È la misura che mancava. Una trace di prova (fixture `stream_json_rate_limit.jsonl`) dà settimana 0,11 e 5 ore 0,31.

Due cose restavano scoperte. Una soglia sul budget stimato non dice nulla sui thread già partiti: ADR-0163 lo ammetteva e rimandava la pausa a R-152. E il coordinatore, a ogni sveglia, deve ancora leggere a mano chi ha finito, chi si è fermato per un limite d'uso e chi consuma troppo.

## Decisione

1. **La soglia si legge dalla finestra misurata.** `contatore_token.py` ha due sottocomandi nuovi: `finestre FILE` registra l'ultima lettura da una trace, `sonda` lancia una chiamata minima a `claude -p` (consuma quota) e la registra. `verdetto` non avvia se la settimana è a 0,70 o più, o le 5 ore a 0,75 o più. Sotto soglia, k è quanto ci sta coi costi per thread di `consumi.json`. Una lettura più vecchia di 30 minuti, osservata nel futuro o già azzerata non comanda: il verdetto ricade sull'euristica di ADR-0163 e dice che è ricaduto.
2. **Tre gradini di pausa**, con `gradino` (uscite 0, 3, 4, 5):
   - **a**: sopra soglia non si avvia nulla;
   - **b**: a soglia più 0,05 su una delle due finestre si mettono in pausa i thread non urgenti fino al reset;
   - **c**: con le 5 ore a 0,90 o più si usa `interrupt_session`, solo come freno d'emergenza.
   Un thread urgente non si ferma mai.
3. **La sveglia propone, non esegue.** `scripts/sveglia_coordinatore.py` legge i JSON di `list_threads` e `get_session`, il piano, la memoria storica, la coda e il registro, e stampa le azioni: `risolvi` (solo con le prove: nodo chiuso con Visto e una voce di memoria o di coda), `manca` (la prova non c'è, nessun gesto), `riprendi` o `programma` dopo `resetsAt`, `attendi`, `pausa`, `emergenza`, più il campo `avvio` che dice se si può avviare. Le azioni le esegue il coordinatore, con `set_thread_resolved`, `message_thread`, `send_later` e `interrupt_session`. Col gradino non valutabile non si avvia: fallisce chiuso.
4. **La sveglia non conosce il repo.** Un file solo, solo stdlib, con `--installa` e `--check-copia` come il contatore. Id dei nodi, campi del piano, prefisso delle voci di memoria, messaggio di ripresa e registro stanno in un JSON di configurazione; i default sono quelli di RumblingStone.

## Le conseguenze

- Il verdetto poggia su una misura e non su una stima, appena il registro ha una lettura fresca. Finché non ce l'ha, vale ancora l'euristica.
- La pausa ferma anche i thread già partiti, cosa che la sola soglia sugli avvii non faceva.
- Una sveglia che non esegue costa un passo in più al coordinatore, che legge le azioni e le compie. In cambio nessun `risolvi` parte senza prova e nessuna interruzione parte da uno script.
- Prova: 118 test (contatore e sveglia), un test per ognuno dei 6 difetti bloccanti e dei 13 maggiori trovati da una lettura a freddo. Su `verdetto 4` nel registro reale il risultato resta ATTENDI prima e dopo, perché l'istantanea è di 502 minuti; il dopo dichiara il ramo euristica.

## I limiti, detti chiaramente

- **La sonda non è stata provata con un vero `claude -p`.** Il comando in `consumi.json` è INFERRED e vale solo per la forma della trace di prova.
- **Il registro reale non ha righe `finestre`.** Il ramo misurato non ha ancora comandato un verdetto vero.
- **I costi per thread sono INFERRED**: 0,03 della settimana e 0,20 delle 5 ore, da un solo banco a 4 corsie che ha preso 0,09 e 0,81. Vanno ricalibrati con letture vere.
- **Il margine del gradino b (0,05) e la soglia del gradino c (0,90) sono INFERRED** e da confermare con Jfs.
- **Non si sa se lo stato `allowed_warning` esista.** Il codice tratta come non permesso ogni stato diverso da `allowed`.
- **La sveglia non è mai girata sui thread veri**, e non c'è una regola su ogni quanto lanciarla.

Se la prima settimana di letture vere mostra un limite scattato con un verdetto AVVIA, si ricalibrano i costi per thread o si abbassano le soglie; poi ADR-0163 e questa passano ad accettate.
