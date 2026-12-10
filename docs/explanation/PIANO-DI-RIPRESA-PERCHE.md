# Perché il lavoro rimasto ha un registro, due livelli di dipendenze e tre canali

> Forma: **spiegazione** ([Diátaxis](../../plans/adr/ADR-0123-la-documentazione-segue-diataxis.md)). Racconta le ragioni delle scelte di [ADR-0161](../../plans/adr/ADR-0161-il-lavoro-rimasto-ha-un-registro-con-caselle-e-una-misura.md) e di `plans/PIANO-RIPRESA-ORCHESTRATA.md`. Comandi, soglie e stato per punto stanno in [RIFERIMENTO-PIANO-DI-RIPRESA](../reference/RIFERIMENTO-PIANO-DI-RIPRESA.md). Scritta il 2026-12-02.

ADR-0161 è «accettata» dal 2/12, con il sì di Jfs sul piano e sul merge della #560. Quello che segue spiega perché il sistema è fatto così; che funzioni è un'altra cosa, e non è ancora provato. Dei quattro job del workflow `piano.yml` ne hanno girato su GitHub due, `controlli` e `visto`, e il secondo senza scrivere il Visto. `lunedi` e `promozioni` non sono mai partiti. Dove una cosa non è stata provata lo dico.

## Un registro, non tanti piani

Il lavoro che restava era sparso in una decina di piani, nelle card, nei thread e nella testa di chi li aveva aperti. Il primo guasto è prevedibile: due fonti dicono cose diverse e nessuno sa quale vale. Il secondo è meno ovvio: un piano grosso ha tanti punti, e senza un metro nessuno vede che alcuni sono vecchi, altri doppi, altri già fatti.

Il registro è un file solo, con un punto per ogni cosa rimasta. Ogni punto ha una casella, una frase che dice quando è finito e un comando che lo prova, oppure la dichiarazione «non verificabile» con il motivo. Un punto senza misura non entra. Alla data di scrittura i punti sono 103 e 19 sono dichiarati non verificabili: il registro non finge che tutto si misuri.

Il piano non aggiunge una burocrazia in più: ne sostituisce una che esisteva senza forma. Se il suo costo supera il guadagno, lo si vedrà dalle misure di cui parlo alla fine.

## Due livelli di dipendenze

Le dipendenze sono di due tipi. `Padre` costruisce un albero: ogni punto sta sotto un'ondata o sotto un altro punto, e le ondate sono le radici. `Dip` sono gli archi trasversali: «questo non si può chiudere finché quello non è chiuso». I due livelli servono a due domande diverse. L'albero risponde a «di che cosa fa parte», e dà i totali per ondata. Gli archi rispondono a «che cosa devo fare prima», e dànno l'ordine.

Lo stato di un'ondata non si scrive: si calcola dai punti sotto di lei. Una cosa che si può calcolare e che si scrive a mano prima o poi diverge.

```mermaid
flowchart LR
  subgraph G["Ondata G"]
    R090["R-090"]
    R093["R-093"]
  end
  subgraph I["Ondata I"]
    R119["R-119 unstable"]
    R120["R-120 testing"]
    R124["R-124 stable"]
  end
  R090 -->|Dip| R093
  R119 -->|Dip| R120
  R120 -->|Dip| R124
  R093 -.->|Visto al merge| V["x e Visto: PR, sha, data, chi"]
```

Il diagramma mostra un esempio dei due livelli: i riquadri sono le ondate (l'albero dei `Padre`), le frecce piene sono le dipendenze fra punti, e la freccia tratteggiata è il Visto che chiude un nodo. I nodi sono veri e stanno nelle ondate indicate; ho scelto solo i cinque che bastano a mostrare le due forme di dipendenza.

I cicli li cerca `graphlib.TopologicalSorter` della libreria standard: non scriviamo un algoritmo che esiste già. Un punto non può partire, cioè passare a `[~]`, se una sua dipendenza non è chiusa. È la regola «ordine di costruzione», e `--check` la applica.

Quando i nodi pronti sono più d'uno, `--ordine` li elenca e il coordinatore ne avvia uno alla volta. Per avviarne più insieme c'è `--paralleli N`: riprende i pronti nello stesso ordine e ne tiene fino a N che non si pestano i piedi, cioè senza un thread già attivo, senza dipendenze fra loro e senza file in comune. Il tetto non lo decide il piano ma `contatore_token.py`: se il verdetto è ATTENDI, o non si riesce a calcolare, la risposta è «niente» e l'uscita è 3. I file del registro (piano, CHANGELOG, INDEX, memoria storica, README) li toccano tutte le PR e non contano, perché il coordinatore le serializza. L'estrazione dei file è un'euristica sugli apici inversi, quindi la proposta si legge prima di avviare.

## La chiusura vuole una prova

La casella `[x]` vale solo con un `Visto`: il numero della PR, lo SHA, la data e chi l'ha chiuso. Senza prova il registro è rotto. Qui serve onestà sul limite: il controllo cerca nel testo un numero di PR o un esadecimale, e non verifica che quella PR esista o sia stata unita. È una prova testuale, che impedisce la chiusura distratta e non quella in malafede.

Chi scrive il Visto è, nel disegno, il workflow, non una persona. Al merge il job `visto` legge dal corpo della PR le righe `Nodo: R-nnn` e `Chiude: sì`, esegue `--visto` e apre una PR in bozza con la sola modifica. La ragione è che chi ha fatto il lavoro tende a dichiararlo finito prima del tempo. Nel solo caso in cui il job è girato davvero, al merge della #560, ha cercato il nodo e il passo che scrive il Visto è stato saltato. Perché non è verificato. Per questo R-093 resta `[ ]`.

```mermaid
sequenceDiagram
  participant T as Thread
  participant H as Hook sul push
  participant P as Pull request
  participant C as Coordinatore
  participant W as Job visto
  T->>H: git push
  H-->>T: passa se un commit ha la riga Nodo
  T->>P: apre la PR con Nodo e Chiude
  P->>P: controlli: --check, --nodo-in, --diff-nodo
  C->>P: merge, una PR alla volta
  P->>W: evento push su main
  W->>W: --visto, README, --check
  W->>P: PR in bozza con il Visto
  C->>P: merge della PR del Visto
```

Il diagramma segue il ciclo di un nodo dal thread al Visto. Le due frecce finali, la PR in bozza e il suo merge, sono il tratto che non ha ancora una corsa riuscita.

## Nessun algoritmo di consenso

Si può pensare che un registro con tanti thread che lo toccano abbia bisogno di un meccanismo di consenso, di versioni concorrenti, di lock. Non ne ha, e la ragione è che il problema non c'è. Il file ha un solo scrittore, il coordinatore. Git dà un ordine totale ai commit. I merge passano uno alla volta. Un thread non modifica il registro: apre una PR che tocca solo il proprio nodo, e `--diff-nodo` fallisce se ne tocca un altro.

Restano due idee prese da quel mondo senza il suo costo. La prima: lo stato è una funzione deterministica del registro, cioè dallo stesso file escono sempre le stesse misure. La seconda: i visti si aggiungono e non si tolgono. Se la misura mensile mostrasse conflitti veri, il punto si riaprirebbe con una card. In questo momento non è mai successo, perché il sistema non ha ancora un mese di vita.

## I tre canali, e da dove vengono

Per la piattaforma di sviluppo (strumenti, CI, versioni) [ADR-0099](../../plans/adr/ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md) usa lo schema di Debian: `unstable` dove si prova, `testing` dove una cosa è in CI senza bloccare, `stable` dove blocca. Il registro lo riprende con il campo `Canale` e con la promozione.

Che cosa viene dalle distribuzioni, e che cosa no:

| Idea | Origine | Che cosa è rimasto qui |
|---|---|---|
| Un pacchetto sale di canale dopo un'età minima, più corta se l'urgenza è alta | britney (Debian) | `ETA_URGENZA`: 10, 5 o 2 giorni per urgenza bassa, media, alta. Per `stable` almeno 14. |
| Chi decide la promozione conta i voti degli utenti | Bodhi (Fedora) | Ridotto a un solo voto: `Ok: Jfs`. Con un solo utente non ha senso un karma. |
| Il motivo per cui un pacchetto non sale è stampato | «excuses» di britney | `--promozioni` stampa `PRONTO` o i motivi. |
| Un bug grave blocca la promozione | Debian | `--blocchi`, un elenco di nodi che passa chi chiama. Il job lo ricava dalle issue con etichetta `bloccante`: non è provato che la lettura funzioni. |

Che cosa non è applicabile: il canale non è una proprietà di un pacchetto con una versione, ma di un nodo del piano; non c'è un archivio che cambia di stato; e per le condizioni di entrata in `testing` (licenza libera, misura prima e dopo, guadagno nominato, ok del DM) il codice controlla solo l'età e che il canale di sotto sia chiuso. Il resto lo dichiara chi apre la PR. La promozione a `stable` aggiunge 10 corse su `main` e `Ok: Jfs`. Dentro lo script non c'è codice che misuri i falsi allarmi né il tempo dei job oltre il 5%.

Il sistema non promuove: `--proponi` scrive una data nel nodo e il job apre una PR in bozza. Cambiare canale è una scelta di Jfs.

```mermaid
flowchart LR
  U["unstable<br/>si prova a mano"] -->|"sotto chiuso, eta per urgenza, nessun blocco"| T["testing<br/>passo CI non bloccante"]
  T -->|"in piu: 14 giorni, 10 corse, Ok Jfs"| S["stable<br/>blocca la CI"]
  S -->|"rilascio: una PR solo da main, ADR-0100"| R["tag e rilascio"]
```

Il diagramma mostra le condizioni che `--promozioni` controlla fra un canale e l'altro, e dove si ferma il sistema: il rilascio è una PR, e [ADR-0100](../../plans/adr/ADR-0100-il-rilascio-e-una-pr.md) lo vuole solo da `main`.

Il 2/12 nessun nodo è pronto. R-120 e R-128 aspettano R-119, ancora aperto. R-124 aspetta R-120 e manca anche l'ok di Jfs. R-014 non ha un canale di sotto da cui dipendere.

## Come CI e test entrano nei canali

La convenzione è semplice: un passo di CI non bloccante porta il commento `# canale: testing dal AAAA-MM-GG`. Nel file `ci.yml` i commenti sono due, a riga 711 e a riga 821, contro sedici righe `continue-on-error: true`. Nessuno script li legge. Non c'è quindi un comando che dica quali passi sono in `testing` e da quanto, né uno che li promuova da solo. I nodi R-128 (il lettore), R-129 (ogni passo e ogni test con il suo canale), R-130 (freschezza di test e CI) e R-131 (la CI di oggi, passo per passo) esistono solo come nodi aperti.

## Le sei difese e i sei limiti

Le sei difese servono a evitare che il sistema stesso diventi il guasto:

1. un interruttore (`PIANO_RIPRESA_OFF`, il file `.piano-off`, la variabile `PIANO_OFF` di GitHub);
2. l'ordine di costruzione, per cui un punto non parte prima delle sue dipendenze;
3. lo schema versionato (`**Schema**: 1`), che fa fallire il controllo se il formato cambia senza migrazione;
4. un file solo con scrittore unico e `--diff-nodo`;
5. permessi minimi nel workflow, `contents: read` di base, e azioni fissate per SHA;
6. lo stato nel repo, per cui un coordinatore nuovo riparte da lì.

Le prime cinque hanno codice e test. La sesta è provata solo dai comandi: nessun coordinatore nuovo ha ancora ripreso a freddo (R-127).

I sei limiti sono i costi che Jfs ha chiesto di tenere sotto controllo: il budget di token per nodo, la lettura del solo ramo che serve, la campagna in un sottografo, la potatura mensile, la ricostruzione da git, la misura mensile della burocrazia. Tutti hanno un comando. Nessuno è completo: il budget è un avviso e non misura i token letti, la ricostruzione legge i messaggi dei commit e non le PR, e i «pezzi persi» sono una stima da righe di rientro.

## Python 3.13, 3.14, 3.15

Il repo gira su Python 3.13 stable. La 3.14 è in CI in prova, non bloccante, in due passi (la suite di test e gli import dei convertitori). La misura del 2/12, riportata nel piano, dice che sta dentro il rumore e che l'uscita dei convertitori è identica in byte. La 3.15 è in beta, non è stata misurata perché l'installazione era stata bloccata, e entra in `unstable` solo se Jfs lo chiede (R-122). Il criterio di ADR-0099 è che Python sale quando sale Debian stable; la 3.14 si rivaluta dopo il 2026-12-09. Non salgo prima per la stessa ragione per cui non salto un canale: è meno rischioso farlo quando la misura c'è.

## Il rischio principale è la burocrazia

Un registro con 103 punti, un hook sul push e quattro job può costare più di quanto fa guadagnare: righe `Nodo:` da scrivere, blocchi che interrompono chi lavora, PR del Visto da unire. Il piano lo dice, e lo misura. `--misura-mensile` stampa una riga con i pezzi persi e i punti oltre 30 giorni; da gennaio 2027 quella riga va nel CHANGELOG, e il nodo R-114 conta anche i blocchi causati dalle regole. ADR-0161 chiede di rivedere la scelta dopo quattro settimane (R-092) se il costo supera il guadagno.

Resta un buco: oggi la riga del mese non è ancora scritta in nessun CHANGELOG, e i blocchi non li conta nessuno. Fino a gennaio questa pagina non può dire se la burocrazia vince.

## Che cosa non so

- Perché il passo del Visto sia stato saltato al merge della #560.
- Se il permesso «Allow GitHub Actions to create and approve pull requests» sia acceso: da qui non si legge (risposta 403). Jfs ha scelto il 9/12 di lasciarlo spento (nodo R-126, chiuso), e i job `visto` e `promozioni` aprono le PR con la App `rumblingstone-piano[bot]`, che non ne ha bisogno.
- Se la protezione di `main` renderà obbligatorio `controlli`. In quel caso le PR aperte con il token del workflow non farebbero partire i controlli e resterebbero in attesa.
- Il comportamento della 3.15.
- La misura della documentazione prima e dopo: lo script che la farebbe non esiste ancora (R-081).

## Dove andare

- Comandi, formato, job e soglie: [RIFERIMENTO-PIANO-DI-RIPRESA](../reference/RIFERIMENTO-PIANO-DI-RIPRESA.md).
- Le regole, con le alternative scartate e i casi in cui rivedere: [ADR-0161](../../plans/adr/ADR-0161-il-lavoro-rimasto-ha-un-registro-con-caselle-e-una-misura.md).
- Il registro: [`plans/PIANO-RIPRESA-ORCHESTRATA.md`](../../plans/PIANO-RIPRESA-ORCHESTRATA.md).
