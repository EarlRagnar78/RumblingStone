# ADR-0194 · I percorsi difficili si segnalano con il grafo del collaudo, senza una libreria di grafi

**Stato**: proposta (2026-12-22), in attesa del verdetto di Jfs sulle sette mappe che perdono un punto
**Data**: 2026-12-22
**Decisione-fonte**: richiesta di Jfs del 22/12 nel thread «Verificare il pathfinding nelle mappe»: controllare che le aperture e i percorsi delle mappe siano davvero praticabili per giocatori, PNG, mostri e armate, con acqua, fuochi, boschi fitti e dirupi, e adottare le buone pratiche della community se la misura mostra un miglioramento.
**Rapporti**: estende [ADR-0082](ADR-0082-la-mappa-si-collauda-come-grafo-prima-che-come-immagine.md) (il collaudo come grafo) e [ADR-0084](ADR-0084-il-collaudo-delle-mappe-e-uno-strumento-di-sviluppo.md) (strumento di sviluppo, avvisi che non bloccano); applica [ADR-0192](ADR-0192-dove-esiste-uno-standard-maturo-si-adotta-e-il-nostro-resta-solo-se-la-misura-lo-boccia.md) (standard maturo prima, soluzione nostra solo se la misura la boccia). Nodo: R-331.

## Contesto

`scripts/collaudo_mappe.py` risponde a «ci si arriva?» con un grafo a due stati: una cella si attraversa o no. La legenda funzionale (`scripts/legend.json`) dice di più: `swim` per l'acqua, `hazard` con severità fino a `lethal`, `move_cost` fino a 4 per il bosco fitto e le ragnatele, un `hazard` di tipo `fall` sui vuoti. Il collaudo non legge nessuno di questi campi. Una zattera di detriti circondata da acqua, o un obiettivo dietro un fuoco, risultano «raggiungibili», e per un esercito o per una creatura che non nuota non lo sono.

Il rapporto del thread (`/mnt/project-files/pathfinding-mappe-2026-12-22/RAPPORTO.md`) ha provato un banco con NetworkX e `scipy.ndimage` su 96 mappe tattiche e 24 mutanti: i mutanti con acqua o fuoco nel taglio sono trovati 6 su 6 dal banco e 0 su 6 dal collaudo attuale. Il banco ha dichiarato i suoi limiti: i mutanti li sceglie lo stesso programma che li rileva, e i mutanti con muro, acqua o fuoco nel taglio stanno tutti sulla stessa mappa (Hammerfist-L3, mappa 4).

## Le fonti, e quanto ne ho letto

- Justin Alexander, *Jaquaying the Dungeon* (The Alexandrian): più ingressi, anelli, collegamenti fra livelli. Pagina originale non raggiungibile dal container, letti solo i riassunti di terzi. Il criterio è già in `qualita_mappe.py` e qui non cambia.
- Formato Universal VTT: letta la descrizione di Dungeondraft e il supporto di Roll20, non la specifica campo per campo. Dice che i portali bloccano vista e movimento ma si aprono, e che muri e luci sono dati a parte. Non dice nulla su costi di terreno: nessun controllo ne viene.
- `skimage.graph` (`route_through_array`, `MCP_Geometric`): letto tramite ricerca, non dalla pagina. Dà il cammino di costo minimo su una matrice di costi con diagonali geometriche (√2), diverse dal 5-10-5 dell'SRD che il collaudo usa già.
- Joris Dormans, *Adventures in Level Design*: letto solo l'abstract. Separa la missione (chiave, serratura, obiettivo) dallo spazio. Il contratto delle mappe non modella le chiavi, quindi l'idea resta fuori da questo lotto.
- NetworkX: usato nel banco della v. 3.7; la documentazione non era raggiungibile.

Non ho trovato una prassi della community per le armate su mappe tattiche di questa scala, né per i camminamenti temporanei di un assedio.

## Alternative considerate

| Opzione | A favore | Contro |
|---|---|---|
| NetworkX per il lotto A | cammini pesati, punti di articolazione e tagli minimi pronti | non è in `requirements-dev.txt`; per il lotto A non serve: basta togliere celle dal grafo e rifare la BFS |
| `skimage.graph` | già in `requirements-dev.txt` | costo geometrico √2 invece di 5-10-5: due regole di movimento nello stesso strumento |
| `scipy.sparse.csgraph` | già in `requirements-dev.txt` (scipy ≥ 1.18.1), Dijkstra multi-sorgente | serve solo quando i costi entrano nel grafo (lotto B, se si fa) |
| **La stessa BFS del collaudo, con le celle del terreno difficile tolte** (scelta) | nessuna dipendenza, stesse regole di movimento, una funzione di 40 righe | non dà un costo, dice solo «da qui non si arriva più» |

Sul banco sintetico di una griglia 120×80 `scipy.sparse.csgraph` costruisce il grafo in 62 ms contro 134 ms di NetworkX e risolve Dijkstra da una sorgente in 4,8 ms contro 50 ms: dieci volte più veloce. NetworkX resterebbe utile per i punti di articolazione e il taglio minimo, che il lotto A non usa.

## Decisione

1. Quattro avvisi di classe A, mai errori: `percorso/solo-a-nuoto`, `percorso/solo-nel-pericolo`, `percorso/solo-nel-folto`, `percorso/solo-sul-ciglio`. Ognuno toglie dal grafo un tipo di terreno (acqua con `swim`; `hazard` `major` o `lethal`; `move_cost` da 4 in su; la cella accanto a un vuoto con `hazard` `fall` che blocca il passo) e segnala le unità e gli obiettivi che i PG non raggiungono più. La cella di partenza dei PG e quella del bersaglio restano nel grafo.
2. Si usa la BFS del collaudo e le sue regole di movimento. Nessuna dipendenza nuova: né NetworkX né `skimage.graph`.
3. La deroga è quella che c'è: `@deroga <codice> ; <motivo>`, motivo di almeno 15 caratteri. I quattro avvisi valgono anche per le mappe strategiche, che gli altri controlli tattici saltano.
4. Il lotto B, le opere d'assedio temporanee (una passerella, un ponte di barche, una scala d'assalto) come costo nel grafo per il tipo di attacco, è un nodo-lotto separato e parte solo dopo una misura. Se i costi entrano nel grafo si usa `scipy.sparse.csgraph`; NetworkX solo per articolazioni e tagli.

I codici dei nomi dicono `percorso/`, non `raggiungibile/` come proponeva il rapporto: `raggiungibile/` è la famiglia degli errori E, e un avviso con lo stesso prefisso si confonde.

## Le conseguenze

Misura contro main sul corpus di 104 mappe: errori E da 4 a 4, avvisi da 87 a 94 (3 a nuoto, 2 nel pericolo, 2 nel folto, 0 sul ciglio), voto medio di `qualita_mappe` da 96,404 a 96,337. Sette mappe perdono un punto e restano «buone»: M7-E-gallerie-1372 (A16, 3 unità), Hammerfist-L2 mappa 2A (AC73, 4 obiettivi raggiungibili solo a nuoto: il fossato), Foresta in Fiamme P1B (X09), GSC-2 e QM-2 (E18), GSC-5 e QM-5 (Q14, la vasca). **Non ho verificato se siano difetti o scelte volute**: la decisione sta al DM, mappa per mappa, e per ogni scelta voluta si scrive una deroga con il suo motivo.

Quello che si paga: sette righe di deroga, se tutte sono volute, e un punto di voto per mappa finché non si deroga. Se risultassero tutte volute l'avviso rende poco, ma costa una riga per mappa e protegge le mappe nuove.

Quello che il lotto non fa: non misura i costi (un bosco fitto rallenta e non blocca), non dice la larghezza dei passaggi per le armate, non legge la quota, non modella chiavi e serrature, non considera le opere temporanee. Sono i nodi seguenti, e ognuno parte da una misura.

Aggiornamento del 2026-12-22 (R-341): ogni rilievo `percorso/*` dice anche il minimo di celle di quel terreno da attraversare per arrivare al bersaglio più facile, con i metri alla scala della griglia (campo JSON `spessore`). La funzione calcola ora quel minimo con una BFS a pesi 0 e 1 sulle stesse regole di movimento, invece di togliere le celle dal grafo; chi ha almeno una cella è segnalato, e sul corpus codici, celle, classi e deroghe non cambiano. Lo spessore conta celle di un terreno alla volta, non il movimento speso: il punto sui costi qui sopra resta vero.

Le sensibilità dei quattro avvisi sono provate da 11 test (`TestPercorsiDifficili`) su mappe costruite apposta, non da una validazione su mappe vere: l'avviso sul ciglio non trova nulla nel corpus, quindi non è mai stato visto su un caso reale.
