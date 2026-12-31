# ADR-0183: Il riallineo del README cede alle PR in auto-merge

**Stato**: proposta (2026-12-10)
**Data**: 2026-12-10
**Decisione-fonte**: coordinatore, 10/12 20:54 (trovare chi apre i riallinei e proporre una modifica misurata) e 20:56 (via alla proposta consigliata, nodo R-243, tipo CI/workflow).
**Rapporti**: corregge un effetto di ADR-0161 e di R-142 (il blocco `piano:inizio/fine` del README scritto da un solo job, con una PR a ramo fisso). Numero dichiarato qui: `plans/adr-prenotati.json` si aggiorna dal ramo che lo porta su main.

## Contesto

A ogni push su main il job «readme» di `.github/workflows/piano.yml` lancia `piano_ripresa.py --aggiorna-readme`. Se il blocco cambia, forza il ramo `piano/readme`, apre o aggiorna la PR e le accende l'auto-merge. La regola di main vuole i controlli richiesti aggiornati alla punta (`strict_required_status_checks_policy`), quindi ogni merge del riallineo rende behind le PR già in coda, e dirty quelle che toccano il README.

`python3 scripts/piano_corse.py --misura-readme --ore 30` sul 9-10/12: 20 riallinei uniti, 424 minuti dall'apertura al merge (mediana 17), 16 PR in auto-merge colpite. Tutte e 16 sono entrate in coda dopo l'apertura del riallineo: il coordinatore accoda la PR seguente una quarantina di secondi dopo ogni merge, quando il riallineo è appena partito. Un controllo solo all'apertura del riallineo, la proposta consigliata del 20:54, avrebbe evitato 0 colpi su 16.

## Decisione

1. `piano_corse.py --coda-readme` legge le PR aperte ed esce 3 se ce n'è una non bozza con l'auto-merge acceso, fuori da `piano/readme`; esce 0 se non ce n'è o se l'API non risponde, così il riallineo procede come prima.
2. Il job «readme» chiama `--coda-readme` prima di forzare il ramo: con la coda piena non apre e non aggiorna niente. Il merge dell'ultima PR in coda è un push su main e fa ripartire il job, che scrive il blocco di tutte in una volta.
3. Dopo aver acceso l'auto-merge il job rilegge la coda e, se nel frattempo una PR vi è entrata, lo spegne.
4. Il nuovo `.github/workflows/piano-readme-cede.yml` scatta su `pull_request: auto_merge_enabled`: se la PR non è `piano/readme`, spegne l'auto-merge del riallineo aperto. Il riallineo resta aperto e torna in coda al merge seguente. Sta in un file a parte perché un evento `pull_request` nuovo dentro `piano.yml` farebbe ripartire o saltare gli altri job di quel workflow.
5. `piano_corse.py --misura-readme --ore N` dà riallinei, minuti e PR colpite, con il momento in cui ciascuna è entrata in coda. È la misura dei criteri del nodo.

## Alternative considerate

| Opzione | A favore | Contro |
|---|---|---|
| **Aspettare all'apertura e cedere quando una PR entra in coda** (scelta) | ferma anche i 16 colpi della misura; nessun permesso nuovo | il blocco resta indietro mentre la coda si muove |
| Solo il controllo all'apertura | una riga nel job | 0 colpi evitati su 16 |
| Merge queue di GitHub | è lo standard di fatto per questo problema | non disponibile per un repo di un utente (fino a dove so); cambierebbe tutta la coda |
| Togliere `strict` dalla regola di main | nessuna PR diventa behind | allenta un cancello della CI: serve il sì diretto di Jfs, e le PR entrerebbero senza CI sulla punta |
| Unire il blocco dentro ogni PR del piano | niente PR a parte | è il conflitto che R-142 ha tolto |

## Le conseguenze

Il blocco del README converge quando la coda si ferma: con una PR in coda dietro l'altra, il riallineo aspetta l'ultima. Prima del merge la stima è una ventina di minuti di ritardo per ciclo di merge, la mediana del riallineo di oggi.

Quello che si paga:
- ogni volta che il job riforza `piano/readme` la CI del riallineo riparte, anche se poi cede: i minuti di CI scendono solo se i riallinei uniti scendono, e lo dice la misura a 24 ore;
- se una PR in coda viene chiusa senza merge non c'è push, e il blocco aspetta il merge seguente;
- con l'API muta il job torna al comportamento di prima e il colpo può ripetersi;
- il workflow nuovo spegne l'auto-merge con il token del job: se il permesso manca lo scrive nel riassunto e la PR in coda può finire behind come oggi.
- una PR in auto-merge con i controlli rossi resta in coda finché qualcuno non la sblocca, e per tutto quel tempo il blocco non si riallinea;
- dopo una cessione la PR `piano/readme` resta aperta senza auto-merge: se il blocco torna allineato per un'altra via resta lì, superata, finché non ricapita un diff;
- l'interruttore `PIANO_OFF` è letto nell'`if` del job, come negli altri job di `piano.yml`: vale se la variabile è del repository, non se sta solo nell'environment `piano`.

I criteri a 24 ore (0 PR colpite, meno dei 14 riallinei del 10/12, nessun diff a coda vuota) si leggono dopo il merge con `--misura-readme --ore 24`.

## Correzione dell'11/12: il riallineo va a finestre

La misura a 24 ore dal merge (`--misura-readme --ore 24` su main all'11/12 sera) dà 0 PR colpite, ma 15 riallinei uniti su 50 altri merge, uno più dei 14 del 10/12; nel giorno solare del 10/12 erano 15 su 45. Il criterio non passa e non si cambia: il job partiva a ogni push su `main` e, con la coda vuota, apriva un riallineo dopo quasi ogni merge.

Il job «readme» ora parte dal cron `23 */3 * * *` e a mano, non più dal push. Con il cron, prima di tutto, `piano_corse.py --quiete-readme --minuti 20` legge la data dell'ultimo commit su `main`: se ha meno di 20 minuti il job esce senza aprire niente. La cessione alla coda (`--coda-readme`) e il workflow `piano-readme-cede.yml` restano come sopra; la PR ceduta torna in coda alla corsa seguente del cron.

Quello che si paga:
- il blocco del README resta indietro fino a tre ore, più il tempo della coda;
- al più otto riallinei al giorno, di solito meno, perché una finestra con `main` in movimento salta;
- con l'API muta la quiete vale 0 minuti e il job prosegue, come prima.

Verificato prima del merge, su main con il blocco indietro: `piano_ripresa.py --check-readme` esce 1, ma nessun workflow lo chiama; `piano_ripresa.py --check` (il job «Registro, README e nodo»), `documentazione_allineata.py --debito --check` e `misura_documentazione.py --check` escono 0. Un README indietro non fa diventare rossa la CI delle altre PR.

Si rimisura a 24 ore dall'ingresso della correzione, con gli stessi criteri.

## Correzione del 12/12: il riallineo lo lancia anche il giro dei 20 minuti

Dopo la correzione dell'11/12 il cron `23 */3 * * *` non ha dato la finestra di tre ore: GitHub fa partire le corse schedule di `piano.yml` con 12-17 ore di ritardo. Le corse su `main`, lette dall'API il 12/12: il 7/12 alle 17:09, 20:11, 21:50 e 23:58 sono partite le finestre delle 05:17, 06:43, 08:11 e 10:29 (da 12 a 13,5 ore dopo); l'11/12 alle 01:31 e 03:45 quelle delle 08:11 e 10:29 del 10/12 (circa 17 ore); il 12/12 alle 01:28 (corsa 48913072784, solo «turno» e «promozioni») quella delle 08:11 dell'11/12 (17,3 ore). La finestra delle 00:23 del 12/12 alle 01:35 non era partita; il cron è sul ramo predefinito.

Il giro dei 20 minuti, che gira già con `gh`, chiede `piano_corse.py --serve-readme`: esce 0 se il blocco del README su `main` non è allineato (`piano_ripresa.py --check-readme`), se l'ultimo riallineo (unito, o aperto e aggiornato) ha almeno 3 ore e se `main` è fermo da almeno 20 minuti e se nessuna PR è in auto-merge; 3 altrimenti, e 3 con l'API muta. Il controllo della coda è entrato dopo la prima prova: il dispatch del 12/12 alle 02:21 (corsa 48918646588) ha fatto girare il job, che ha ceduto a #867 in auto-merge; senza quel controllo il giro avrebbe sprecato un lancio a ogni giro in cui la coda era piena. Con 0 il giro lancia `repository_dispatch` con `event_type=piano-readme`, che fa girare il solo job «readme» e passa ancora dalla quiete e dalla coda. Lo stesso si ottiene a mano con `workflow_dispatch` e l'input `job=readme`; con `job=tutti` (il predefinito) un lancio a mano fa girare anche «turno», come prima. Il cron resta come rete di sicurezza.

Si sceglie il giro perché esiste già ogni 20 minuti e non chiede un servizio esterno (scelta del coordinatore del 12/12 01:36). Il `repository_dispatch` è la via che il giro usa già con successo per la sveglia; un `workflow_dispatch` lanciato da un thread il 4/12 aveva dato 403.

Quello che si paga:
- il riallineo dipende dal giro: se i giri si fermano resta il cron, in ritardo;
- un passo in più nel giro, una chiamata all'API e un `--check-readme` ogni 20 minuti;
- il turno di R-157 ragiona sul giorno UTC in cui la corsa parte, e una corsa schedule in ritardo di un giorno conta per il giorno sbagliato. È un limite di R-157, segnato nel nodo R-259 e non corretto qui.
