# ADR-0162 — La distribuzione su EarlRagnar78 è un allineamento automatico a ogni release stable

**Stato**: accettata (2026-12-02): modello deciso da Jfs, 2026-12-02 (13:26 e 13:30); la configurazione dell'App sull'altro repository resta a Jfs
**Data**: 2026-12-02
**Decisione-fonte**: richiesta di Jfs del 2/12 nel thread «Scrivere il piano di ripresa unificato»
**Rapporti**: nodo R-138 di `plans/PIANO-RIPRESA-ORCHESTRATA.md`; release di [ADR-0100](ADR-0100-il-rilascio-e-una-pr.md); canali di [ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md); GitHub App di R-136

## Contesto

`gsamuele78/RumblingStone` è nato come fork di `EarlRagnar78/Rumblingstone`, un secondo account di Jfs, ed è oggi molto più avanti. Jfs vuole che l'altro repository tenga solo l'ultima release stable e che si aggiorni da solo, mentre tutto lo sviluppo e tutte le release restano su gsamuele78. Lo standard di fatto per questo è un repository di distribuzione che riceve PR automatiche con merge automatico, non un fork che si tira dietro la storia. Dalla sessione di sviluppo non si può leggere l'altro repository, quindi la divergenza reale non è ancora misurata.

## Decisione

1. **Un solo senso, dallo sviluppo alla distribuzione.** A ogni release stable un job di gsamuele78 apre una PR su EarlRagnar78/Rumblingstone e la fa unire in automatico (auto-merge in squash). Nessuna scrittura in senso inverso.
2. **Il contenuto è l'albero del tag.** La PR porta un commit costruito sopra il `main` di EarlRagnar78 con lo stesso albero del tag di release: è un fast-forward, quindi non ci sono conflitti da risolvere. Se qualcosa non torna vince gsamuele78, senza eccezioni.
3. **Prima si misura, poi si scrive.** Prima PR: il job calcola la divergenza (commit avanti e indietro, storia in comune) e la PR elenca i file che sovrascrive. Il job rifiuta di partire se l'albero contiene dati personali.
   **L'archivio sta su EarlRagnar78.** Misurata il 2/12 con `git fetch`: gsamuele78 ha 1.254 commit che EarlRagnar78 non ha, EarlRagnar78 ne ha 15 che gsamuele78 non ha. I 1.254 restano dove sono. Quello che la prima PR toglie dall'albero di EarlRagnar78 sono i suoi 15 commit e il suo stato attuale. Prima della prima PR il job crea da solo, su EarlRagnar78, il ramo `archivio/pre-allineamento` dal suo `main`, se non esiste già, e si ferma se non riesce a crearlo.
4. **Permessi minimi.** Una GitHub App, installata solo su EarlRagnar78/Rumblingstone, con Contents e Pull requests in scrittura; un ruleset con i controlli minimi; auto-merge acceso nelle impostazioni. Chiave e identificativo stanno nell'ambiente `piano`, limitato a `main`, come per R-136.
5. **Canale unstable all'inizio.** Il job nasce in unstable e sale con le regole di ADR-0099; i passi di configurazione sono una card di Jfs con l'opzione consigliata.

## Le conseguenze

- Il repository di distribuzione resta leggibile da chi vuole solo l'ultima stable, e non accumula storia di sviluppo.
- Si perde dall'albero di EarlRagnar78 il suo stato attuale, salvato nel ramo `archivio/pre-allineamento`; si perde la storia comune con il fork originale: è la scelta, ma chi guardasse il confronto fra i due repository vedrebbe una storia diversa.
- Finché Jfs non installa l'App e non attiva l'auto-merge sull'altro repository, il nodo non si può provare; la misura della divergenza richiede il token dell'App o l'accesso del thread a quel repository.
- Un errore nel job può sovrascrivere il contenuto di distribuzione: per questo la PR dichiara in anticipo cosa cambia e l'interruttore `PIANO_OFF` la ferma.

### Addendum 2026-12-05: il vincolo di scrittura, l'innesco e il guardiano dei dati personali

Fonte: richiesta di Jfs del 5/12, con il sì all'esecuzione del nodo R-138. Il codice è `scripts/distribuzione_allinea.py`, il workflow `.github/workflows/distribuzione-allinea.yml`, i test `scripts/tests/test_distribuzione_allinea.py`.

**Perché dopo la v1.1.0 il riallineamento non c'è stato.** Il job di scrittura non era mai esistito. `distribuzione.yml` ha solo il ramo `dry_run`, e la riga R-138 del piano era `[ ]`: la decisione del 2/12 era scritta, il codice no.

**Il vincolo di Jfs.** Si scrive solo su `EarlRagnar78/Rumblingstone`. Su `gsamuele78` il job non crea rami, tag né file. Il vincolo è applicato in tre punti indipendenti:

1. il workflow ha `permissions: contents: read`, quindi il `GITHUB_TOKEN` non scrive su gsamuele78;
2. il token dell'App è emesso per il solo repo `EarlRagnar78/Rumblingstone`;
3. nel codice, `vincolo_sola_destinazione` rifiuta ogni destinazione diversa e `_scrivi` rifiuta ogni percorso API che non stia sotto `repos/<destinazione>/`. Le scritture passano tutte da lì; i test provano il rifiuto.

**`.github/` resta quello di destinazione.** L'albero del commit è quello del tag, tranne `.github/`, che si prende dal `main` di EarlRagnar78. I workflow di sviluppo e i riferimenti ai segreti `DISTRIB_*` non vanno lassù, e il push non tocca file di workflow, quindi l'App non ha bisogno del permesso `workflows`. Servono Contents e Pull requests in scrittura, come già deciso al punto 4. Questo precisa il punto 2 della decisione («stesso albero del tag»): l'albero è lo stesso salvo `.github/`.

**L'innesco è `workflow_run` su «Release».** `release: published` non parte quando la release è creata con `GITHUB_TOKEN` (`release.yml:238-244`): gli eventi di quel token non avviano altri workflow. Il job parte quindi al completamento riuscito di «Release» su push, ricava il tag stable dallo SHA e, se non ne trova, esce senza fare nulla. Dopo una release la scrittura richiede la variabile `DISTRIB_ABILITATA=true`; senza, il job fa la prova a secco. A mano (`workflow_dispatch`) si sceglie il tag e `dry_run`, che per difetto è vero.

**Il guardiano dei dati personali.** Prima di scrivere, `git grep -I` cerca nell'albero del tag gli indirizzi e-mail. Passano i `noreply` di GitHub, i domini di esempio e gli indirizzi rivisti in `plans/distribuzione-email-ammesse.txt`, letto dal `main` che lancia il job. Sono esclusi dalla ricerca i percorsi di terzi salvati come fonte (`Bestiario/pregen-pcgen`, `00_Red Hand Of Doom`, i file di licenza). Un indirizzo non anonimo ferma il job; il log dice quanti sono, non quali, perché il log è pubblico.

**Cosa succede dopo la PR.** Se l'albero di destinazione è già quello del tag, non si scrive. Altrimenti: ramo d'archivio se manca, commit su `allineamento/<tag>`, PR, auto-merge in squash. Se la PR risulta già «clean» (nessun controllo obbligatorio) l'auto-merge non si accende e la PR si unisce subito in squash, sempre solo su EarlRagnar78.

**Correzioni dopo la revisione di Sourcery (stesso giorno)**

- Il guardiano accetta `noreply@` su qualsiasi dominio (una sola regola, `^noreply@`); ogni altro indirizzo nominativo di `@anthropic.com` è un indirizzo personale (qui non si scrive nessun esempio per intero: finirebbe nell'albero del tag e lo fermerebbe; gli indirizzi `@example.*`, come `@example.invalid` di RFC 2606, sono invece esenti).
- Il job da `workflow_dispatch` gira solo da `refs/heads/main`, prima che l'environment esponga segreti e token, e il tag scelto deve essere una release pubblicata (né bozza né prerelease, `releases/tags/<tag>`). Dopo «Release» il job parte anche se è fallito il solo job `notes` (`conclusion` `success` o `failure`, mai `cancelled` o `skipped`): il passo «Decisione» legge `releases/latest` e `published_at` e decide da solo. Un 404 su `releases/latest` vuol dire «niente da distribuire»; ogni altro errore fa fallire il passo.
- Lo strumento è marcato scrittore nel manifest (`writes_canon: true`): il server MCP in sola lettura rifiuta `distribuzione_allinea` e, senza `--allow-write`, nemmeno `--applica` ci arriva.
- `applica` ricontrolla che `main` di destinazione sia ancora la `base_destinazione` del piano, altrimenti si ferma e chiede di ripianificare. Il ramo `archivio/pre-allineamento`, se esiste, deve essere la base o un suo antenato (confronto `ahead`): alle release successive `main` è avanzato sull'archivio, e pretendere l'uguaglianza fermerebbe ogni allineamento dopo il primo. Un archivio fuori dalla storia di `main` ferma tutto.
- Una PR `allineamento/<tag>` già aperta si riusa solo se è una sola, con base `main` della destinazione e testa nello stesso repo; due candidate fermano il job.
- Dopo aver aperto o aggiornato la PR del tag corrente, `chiudi_altre` chiude (solo sulla destinazione, con un commento) le altre PR aperte con testa `allineamento/*` e base `main`, per non lasciare conflitti. Chi rilancia a mano un tag più vecchio chiude quindi la PR del più nuovo, che il rilancio del tag nuovo riapre.
- `piano` misura i file che cambiano e `gia_allineato` contro l'albero voluto (tag con `.github/` di destinazione), non contro il tag grezzo: una destinazione già allineata non apre PR vuote.
- `scrive` nell'esito viene da `scritto`, cioè da quello che `applica` ha davvero scritto; se una scrittura cade a metà, l'esito parziale resta nel JSON.
- Permessi dell'App: Contents e Pull requests in scrittura. La lettura di `rules/branches/main` e di `repos/<destinazione>` richiede Metadata in lettura (sempre incluso); se l'endpoint delle regole rispondesse 403 serve Administration in sola lettura. Questo non è verificabile dal codice: si vede alla prima prova a secco.

**Addendum della seconda revisione (correttezza e sicurezza, stesso giorno)**

- Un tag più vecchio dell'ultima stable non si distribuisce: il passo «Decisione» lo confronta con `releases/latest` (`sort -V`) e `piano` con i tag stable locali, salvo l'input `consenti_vecchio` del dispatch (default `false`), che passa `--consenti-vecchio`. `piano` verifica anche che il tag sia un antenato di `main` (`git merge-base --is-ancestor`); questo non si scavalca.
- `chiudi_altre` chiude solo le PR `allineamento/<tag>` con tag strettamente minore del corrente, e gira anche quando l'albero è già allineato.
- `main` di destinazione si ricontrolla dopo il push e prima del merge di ripiego; il merge passa `sha` del commit dell'esito, e il push usa `--force-with-lease` con lo sha atteso del ramo (vuoto se non deve esistere). Il ripiego sul merge resta legato alla parola «clean» nel messaggio dell'errore GraphQL, ed è coperto da test sia col «clean» sia con un errore diverso.
- Una PR senza `base.repo` fa fermare il job. Una bozza (404 su `releases/tags`) esce con un messaggio chiaro e `exit 0`, senza distribuire.

**Precondizioni da verificare sul sito di GitHub (non dimostrabili dal codice)**

- La seconda App (`DISTRIB_APP_*`) NON è installata su `gsamuele78/RumblingStone`: Settings, Integrations, GitHub Apps, deve comparire solo su EarlRagnar78/Rumblingstone. Il token è limitato a un repo, ma l'installazione sul repo di sviluppo ridarebbe al segreto un canale di scrittura lì.
- L'environment `piano` limita i rami di distribuzione a `main` (Settings, Environments, Deployment branches and tags), così nessun altro ramo legge `DISTRIB_APP_PRIVATE_KEY`.
- Il job gira solo se `github.repository == 'gsamuele78/RumblingStone'`: un fork non lo esegue, anche se eredita il file.

**Residuo noto, non toccato qui**

- La concorrenza `distribuzione` (`cancel-in-progress: false`) resta com'è.
- Il filtro `ESCLUSI` e l'esenzione per `*license*` del guardiano dei dati personali restano com'erano: le pagine di terzi salvate come fonte non sono controllate.

**Limiti dichiarati**

- I file binari non sono controllati (`git grep -I` li salta), e non si leggono EXIF né metadati dei PDF: un dato personale lì dentro passerebbe.
- I conteggi dei commit avanti e indietro, su storie non imparentate, non sono significativi: la PR li riporta, ma la misura che conta è il numero di file che cambiano.
- L'auto-merge può essere bloccato da controlli o approvazioni obbligatorie su EarlRagnar78. Lo script riporta quante approvazioni chiede la regola e in quel caso non parte.
- L'elenco degli indirizzi ammessi è rivisto a mano da chi lo modifica; il guardiano non sa se un indirizzo sia di una persona.

## Addendum 2026-12-06 · Tag e Release lassù

Il primo run vero (v1.1.0) ha portato l'albero su EarlRagnar78 ma non il tag né la Release: l'ADR parlava di «solo l'ultima stable» senza dire che lassù si vedesse la versione, e il job si fermava alla PR. È un buco, non una scelta. Dopo l'unione il job, con lo stesso token dell'App (Contents in scrittura basta), crea il tag leggero e la Release solo se il `main` di destinazione ha già l'albero voluto per il tag (`albero_allineato`): un `main` non ancora unito o già avanzato non si tagga. Aspetta l'auto-merge fino a 10 minuti. Il tag punta al commit di squash di lassù, non a quello di gsamuele78, perché le storie non sono imparentate. Un tag esistente non si sposta, una Release esistente non si rifà, il testo viene dalla Release di gsamuele78 (lettura pubblica). Un rilancio con lo stesso tag, anche a destinazione già allineata, completa ciò che manca. Resta valido il vincolo: tutte le scritture passano da `_scrivi` e vanno solo su EarlRagnar78/Rumblingstone.
