# ADR-0177 — Ogni nodo del piano dichiara la sua milestone, e la milestone si calcola dai nodi

**Stato**: accettata (2026-12-09, card di Jfs: «Legare le milestone al piano master», opzione D)
**Data**: 2026-12-09
**Decisione-fonte**: Jfs, 9/12, thread «Legare le milestone al piano master»: come tenere le milestone coerenti con il completamento del piano e con la sua espansione. Jfs ha scelto l'opzione D della proposta, e le assegnazioni per ondata sulla stessa card (sotto, nelle «Scelte di Jfs»).
**Rapporti**: nodo R-184 di [ADR-0161](ADR-0161-il-lavoro-rimasto-ha-un-registro-con-caselle-e-una-misura.md); estende [ADR-0152](ADR-0152-la-milestone-pronta-si-misura-su-main.md) (la milestone pronta si misura su main) con un tipo di criterio che legge il piano; applica [ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md) (il nodo è in `unstable`).

## Contesto

Le milestone v1.1.0…v1.5.0 hanno criteri misurati su main (ADR-0152) e il piano master ha i suoi nodi (ADR-0161). I due elenchi non si parlavano. Misura del 9/12 su main, prima del lavoro:

| Misura | Valore |
|---|---|
| Nodi del piano | 150, di cui 15 fatti |
| Nodi con un campo che li lega a una milestone | 0 |
| Nodi legati a una milestone solo dal titolo | 6 (R-030..R-035, ondata D) |
| Riferimenti a nodi R-nnn in `plans/milestone.json` | 0 |
| Criteri falsi su v1.2.0, v1.3.0, v1.4.0, v1.5.0 | 2, 5, 4, 8 |
| Contatori GitHub (aperte/chiuse) su v1.2.0, v1.3.0, v1.4.0, v1.5.0 | 0/76, 4/53, 0/4, 8/46 |

Due fatti pesano. I contatori di GitHub non dicono la prontezza: v1.2.0 e v1.4.0 non hanno issue o PR aperte, la barra segna 100% e il rilevatore le dà non pronte, con 2 e 4 criteri falsi. Una barra sulle PR misura il lavoro già unito, non l'uscita. E quando un nodo si chiude nessuna milestone se ne accorge, quando se ne apre uno nessuna lo conta: la coerenza reggeva solo perché sei nodi dell'ondata D erano scritti a mano.

Lo standard della comunità, dalle fonti lette il 9/12:

- GitHub raggruppa issue e PR in una milestone e ne mostra aperte e chiuse ([About milestones](https://docs.github.com/en/issues/using-labels-and-milestones-to-track-work/about-milestones)), e per i Projects consiglia di spezzare il lavoro grande, di rendere visibile come i pezzi entrano nell'obiettivo e di avere una fonte unica ([Best practices for Projects](https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/best-practices-for-projects)).
- Kubernetes dà a ogni funzione un documento (KEP) con criteri di graduazione e un issue di tracciamento assegnato alla milestone del rilascio; a ogni «enhancements freeze» il sottogruppo del rilascio verifica che ogni KEP abbia i suoi criteri e lo marca tracked o at risk, e dichiara che solo il 60-70% dei KEP iscritti entra nel rilascio ([Enhancing Kubernetes one KEP at a Time](https://www.kubernetes.dev/blog/2022/08/11/enhancing-kubernetes-one-kep-at-a-time/)). La checklist di firma chiede il rimando fra issue, milestone e cartella del KEP, e il KEP-2572 registra che solo il 5% delle funzioni è arrivato da alpha a GA nel minimo di tre rilasci ([KEP-2572](https://github.com/kubernetes/enhancements/blob/master/keps/sig-release/2572-release-cadence/README.md)).
- Il processo KEP dichiara fra gli scopi quello di «enumerare le milestone di stabilità e i criteri di graduazione», e di riservare le issue di GitHub al lavoro in corso. Motiva il passaggio dalle issue ai documenti con la fatica di tenere aggiornate etichette e milestone a ogni rilascio che una modifica attraversa ([KEP process](https://github.com/kubernetes/enhancements/blob/master/keps/sig-architecture/0000-kep-process/README.md)). È la stessa ragione per cui ADR-0152 ha scartato l'assegnazione a mano delle PR.
- Rust usa un modello a treno: lo sviluppo sta sul ramo principale, ogni sei settimane un rilascio «parte dalla stazione» e passa per il canale beta prima di diventare stabile. Una funzione che manca un treno aspetta il successivo, e la pagina dice che questo riduce la pressione a infilare funzioni non rifinite vicino alla scadenza ([The Rust Programming Language, appendice G](https://doc.rust-lang.org/book/appendix-07-nightly-rust.html)). Ogni funzione instabile ha un issue di tracciamento, da cui parte la stabilizzazione ([rustc-dev-guide, stabilization](https://rustc-dev-guide.rust-lang.org/stabilization-guide.html)).
- Python scrive il calendario di ogni rilascio in un PEP, e dopo la beta 1 nessuna funzione nuova entra ([PEP 745](https://peps.python.org/pep-0745/)). Il [PEP 602](https://peps.python.org/pep-0602/) spiega perché un ciclo regolare funziona: diminuisce la corsa a infilare funzioni prima della beta 1 per il timore che slittino di diciotto mesi, e rende i rilasci più piccoli.
- SemVer dice che il numero segue il tipo di cambiamento: MAJOR per una modifica non retrocompatibile dell'API pubblica, MINOR per una funzione retrocompatibile, PATCH per una correzione; e che il contenuto di una versione rilasciata non si modifica, ogni modifica è una versione nuova (punti 03, 06, 07 e 08 della [specifica 2.0.0](https://semver.org/lang/it/)). Da qui la regola 3 della decisione: una milestone rilasciata non riceve nodi nuovi.
- Keep a Changelog chiede una sezione `Unreleased` in cima, una voce per versione con la data e la dichiarazione che il progetto segue SemVer, e dice che il changelog è per le persone, non per le macchine ([Tenere un Changelog 1.1.0](https://keepachangelog.com/it-IT/1.1.0/)). Il CHANGELOG del repo lo segue già; qui la milestone non lo sostituisce, lo affianca con una misura.
- Milestone, diagramma di Gantt e grafo di dipendenze rispondono a domande diverse. Fonti secondarie, non il PMBOK: la milestone ha durata zero e segna un punto importante ([Master of Project](https://blog.masterofproject.com/project-schedule/)); il Gantt segue l'avanzamento nel tempo e il diagramma di rete mostra le dipendenze ([PMC Lounge](https://www.pmclounge.com/gantt-chart-milestone-chart-and-network-diagram-different-ways-of-depicting-the-project-schedule/)). Il piano è già il grafo (`Dip`, `Ordine`) e `milestone.json` è il punto di uscita; l'ADR non aggiunge un Gantt, perché la regola «senza date» del 10/11 lo renderebbe vuoto.

Letti il 9/12/2026 dalle pagine citate. Dei testi sui rilasci di Kubernetes (enhancements freeze, 60-70% di KEP che entrano, 5% di funzioni da alpha a GA in tre rilasci) restano le fonti già citate sopra: il [blog dei contributori](https://www.kubernetes.dev/blog/2022/08/11/enhancing-kubernetes-one-kep-at-a-time/) e il [KEP-2572](https://github.com/kubernetes/enhancements/blob/master/keps/sig-release/2572-release-cadence/README.md), che ho letto solo per estratti di ricerca e non per intero. Non letti e quindi non citati: la Definition of Done della Scrum Guide, Shape Up e il PMBOK. Le due fonti sul Gantt sono blog, e valgono come indicazione, non come norma.

Il tratto comune: l'elemento di lavoro dichiara a quale rilascio punta, e la prontezza del rilascio si calcola dagli elementi più i criteri di uscita. Dopo un congelamento il lavoro nuovo scivola al treno successivo.

## Decisione

1. **Il nodo ha il campo `Milestone:`.** Il valore è una versione del registro (`v1.1.0`…`v1.5.0`), `continuo` (il lavoro che non blocca un rilascio: automatismi, contesto, campagna) o `da-collocare` (transitorio, per i nodi appena aperti; finisce fra gli avvisi di `--check` e fra le eccezioni di `--milestone`).
2. **`plans/milestone.json` ha un tipo di criterio `piano`**, `id` `nodi-fatti`, campo `milestone`, uno per v1.2.0, v1.3.0, v1.4.0 e v1.5.0. È vero se ogni nodo con quella `Milestone:` è `[x]` con un `Visto` che ha una prova (numero di PR o SHA). L'elenco dei nodi non si ripete nel registro: vive solo nel piano. Una milestone senza nodi dichiarati è vera su questo criterio, e il dettaglio lo dice. Non è stato aggiunto a v1.1.0, già rilasciata.
3. **`piano_ripresa.py --check` fallisce** se un nodo non `[x]` non ha il campo; se il valore non è né una versione del registro né `continuo` né `da-collocare`; se un nodo con `Ramo: campagna` punta a una versione (regola 13, R-111: la campagna non blocca i rilasci).
4. **`piano_ripresa.py --milestone [--json] [--stati FILE]`** stampa per ogni milestone due numeri separati: l'avanzamento (nodi fatti su nodi della milestone) e la prontezza (criteri veri su criteri, letti dall'uscita di `milestone_pronte.py --json` passata con `--stati`). Stampa anche le eccezioni: nodi aperti su una milestone già rilasciata, nodi `da-collocare`, nodi senza campo. Con `--check` esce 1 se ci sono eccezioni o il registro è rotto. Senza `--stati` la prontezza resta «non misurata» e le milestone rilasciate non si riconoscono.
5. **Le PR non si assegnano alle milestone.** Il legame PR→nodo c'è già (`Nodo:` e `Chiude:` nel corpo, controllati da hook), e il nodo porta la milestone. L'assegnazione manuale su GitHub si era fermata il 25/11, e le 145 PR unite senza milestone sono storia, non scopo.
6. **Il lavoro nuovo scivola alla milestone dopo.** Un nodo aperto su una milestone rilasciata è un'eccezione da sistemare, e si sposta alla successiva. Una milestone nuova su GitHub si apre con una card a Jfs, quando serve un nodo che nessuna delle esistenti può contenere.

7. Il controllo «la PR tocca solo il proprio nodo» (`--diff-nodo`) non conta `Milestone:`, come già non conta `Ordine` e `Card`: è la collocazione del nodo nel piano, non il suo contenuto, e la migrazione dei 150 nodi la tocca tutta insieme. Il resto del nodo resta protetto. La CI della #720 l'ha mostrato: senza questa regola la PR sarebbe stata bocciata su ogni nodo.

### Scelte di Jfs del 9/12

Ondata H (R-080..R-085) in v1.5.0; ondate C e F `continuo`; A e B in v1.5.0; ondata D e lotti di regole per titolo (v1.1.0…v1.5.0, le regole in v1.2.0); E (campagna) `continuo`. Ondate G e I `continuo`: è l'opzione consigliata, e la card non ha ancora risposta, quindi se cambia si cambia una riga per nodo.

### Alternative scartate

- **Lo stato di prima** (due elenchi, coerenza a mano): l'ondata D lo mostra, sei nodi su 150 legati e da soli.
- **Assegnare PR e issue alle milestone, come GitHub** (contatori nativi): la misura lo boccia, perché la barra dà 100% su due milestone non pronte.
- **GitHub Projects con un campo «milestone» sincronizzato dal piano**: crea una seconda copia dello stato, contro la fonte unica che GitHub stesso consiglia e contro ADR-0161. Da riconsiderare se Jfs vuole una vista a calendario; richiederebbe un token con scope di progetto che nessuno ha verificato.
- **Generare `milestone.json` dal piano**: nei criteri ci sono cose che non sono nodi (changelog, versione, tag, conferme del DM).
- **Il cammino critico**: il piano ha già `Dip` e `Ordine`, e con WIP=1 il lavoro è quasi seriale; un calcolo del cammino critico non cambierebbe l'ordine. Si riapre se i thread in parallelo passano da 2-4 a più.

## Le conseguenze

Misura del 9/12 dopo il lavoro: 151 nodi (i 150 di prima e R-184), tutti con il campo; 113 `continuo`, 2 su v1.1.0, 7 su v1.2.0, 1 su v1.3.0, 1 su v1.4.0, 27 su v1.5.0. Con `--stati`, l'avanzamento è 0/2 su v1.1.0, 0/7, 0/1, 0/1 e 6/27 (22,2%) su v1.5.0; i criteri veri sono 13/13, 6/12, 5/14, 3/11 e 3/15. I criteri falsi su v1.2.0…v1.5.0 passano da 2, 5, 4, 8 a 3, 6, 5, 9: ognuno guadagna `nodi-fatti` e nessuno ne perde. Nessuna milestone è diventata pronta né meno pronta per questa decisione, ed è il punto: lega i due elenchi, non accelera niente. `--check` sul piano esce 0; `--milestone --stati --check` esce 1 per le due eccezioni sotto.

**Quello che si paga**:

- **Una mappa che è un'ipotesi.** Il 9/12 i nodi fatti erano 15 su 150: la mappa nodo→milestone riguarda lavoro che cambierà. Il campo vale quanto il giudizio di chi lo scrive, e `--check` vede l'assenza e l'incoerenza, non l'errore in buona fede. Lo copre la revisione di Jfs sulle assegnazioni per ondata, e lo scarto si vedrà: in Kubernetes entra nel rilascio il 60-70% di ciò che era iscritto, e qui non c'è motivo di aspettarsi meglio.
- **Due eccezioni oggi.** R-031 e R-036 sono aperti su v1.1.0, già rilasciata (13/13 criteri). `--milestone --check` esce 1 finché uno dei due non passa a una milestone dopo o non si chiude. Non è stato nascosto: la sistemazione è una scelta di giudizio che resta da fare, e per questo il criterio `piano` non è su v1.1.0.
- **Avanzamento e prontezza sono due numeri, e restano due.** Una milestone con molti nodi aperti non è «a rischio» in senso Kubernetes: manca un indicatore di rischio, il rilevatore dice solo pronta o non pronta e `--milestone` il rapporto. v1.5.0 al 22,2% di nodi con 3 criteri veri su 15 non dice quanto manca.
- **Il criterio `piano` è vero senza nodi.** Una milestone a cui nessun nodo punta passa su `nodi-fatti`: se un rilascio perde tutti i suoi nodi per un errore di battitura nel valore, `--check` lo vede (valore fuori registro), ma una dimenticanza totale no.
- **Una dipendenza in più.** `milestone_pronte.py` importa `piano_ripresa.py` per leggere il piano; il vincolo di durata sotto i 2 minuti di ADR-0152 resta, e il criterio non lancia comandi.
- **Il criterio derivato non sostituisce quelli del DM** (`volume-letto-dm`, `serata-letta-dm`): quei nodi restano fermi su Jfs, e la milestone con loro. Le milestone sono cinque e quattro sono lontane.

**Fuori da questa decisione**: il cruscotto del README con le percentuali per milestone (nodo R-105) e la lettura di `--milestone` nel giro della sveglia (thread «Far avanzare il piano in automatico»). Il `--colloca` di R-139 non propone ancora la milestone ai nodi nuovi. Senza queste tre parti il legame c'è ma nessuno lo legge da solo.

**Da rivedere se**: dopo tre rilasci la mappa nodo→milestone richiede più di una correzione a rilascio, o Jfs vuole date (allora si riapre la vista a calendario), o la card su G e I torna con un'altra risposta.
