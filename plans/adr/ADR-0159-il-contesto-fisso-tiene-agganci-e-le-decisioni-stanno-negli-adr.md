# ADR-0159 — Il contesto fisso tiene agganci, e le decisioni definitive stanno negli ADR

**Stato**: proposta (2026-11-29), si conferma con il merge della PR
**Data**: 2026-11-29
**Decisione-fonte**: richiesta di Jfs del 29/11: «Aggiungi un metodo per la gestione del contesto del progetto che usi le best practices della community e di Claude (ho visto molto contesto di scelte che dovrebbero essere definitive: ha senso tenerle lì nel contesto?)».
**Rapporti**: continua [ADR-0141](ADR-0141-le-regole-di-agents-arrivano-con-i-file.md) (le regole per percorso) e [ADR-0158](ADR-0158-il-modello-parte-dal-minimo-misurato-e-il-contesto-si-misura.md) (il contesto si misura); sostituisce il tetto di 12 KB di [ADR-0139](ADR-0139-la-memoria-corta-ha-un-tetto-misurato.md) con 6.656 byte; usa il custode di [ADR-0151](ADR-0151-la-memoria-del-progetto-ha-uno-specchio-e-un-custode.md) e l'archivio di [ADR-0127](ADR-0127-la-memoria-corta-archivia-nel-repo-prima-di-togliere.md).

## Contesto

Il contesto fisso è ciò che entra a ogni chiamata di ogni thread, prima ancora
che si legga un file: il CLAUDE.md del progetto, le regole di `.claude/rules/`
senza `paths:` e l'indice della memoria, `MEMORY.md`. Si paga a ogni turno, e
la cache non lo evita: lo rilegge. ADR-0158 ha misurato che il costo dei thread
sta nella lettura di cache, quindi ciò che sta nell'avvio pesa moltiplicato per
le chiamate.

Una lettura del 29/11 ha trovato in quel perimetro molte righe che non sono
istruzioni per il turno ma decisioni già prese: l'esito di una PR, il motivo di
una scelta, lo stato di un lavoro chiuso. Quelle righe hanno già una casa
(l'ADR, la voce di `plans/MEMORIA-STORICA.md`, la nota tematica della memoria)
e nel contesto fisso restano solo a fare peso.

Misure prima, del 29/11 sul ramo prima delle modifiche:

| Che cosa | Prima |
|---|---|
| `MEMORY.md`, indice della memoria | 12.287 byte, con il tetto di ADR-0139 a 12.288 |
| regola `rs-nucleo`, sempre caricata | 15.490 caratteri |
| compito «master d'arco» (nucleo e regole di percorso) | 23.743 caratteri |

Le fonti da cui si parte, lette il 29/11 su https://code.claude.com/docs/en/memory:
il CLAUDE.md va tenuto sotto le 200 righe; le regole in `.claude/rules/` con
`paths:` si caricano solo quando Claude legge, scrive o modifica un file che
corrisponde; di `MEMORY.md` entrano all'avvio le prime 200 righe o 25 KB. Il
limite della piattaforma è quindi largo, e il nostro tetto lo tiene molto
sotto di proposito, perché il limite dice quanto entra, non quanto serve.

## Decisione

1. **Ogni riga del contesto fisso si assegna a una classe**, e la classe dice
   dove sta.

   | Classe | Che cos'è | Dove sta |
   |---|---|---|
   | A | una regola che vale a ogni turno | una riga di aggancio nel contesto fisso |
   | B | una decisione definitiva o il suo dettaglio | l'ADR e una nota tematica della memoria; nell'indice, al più il rimando |
   | C | un lavoro ancora aperto | una riga corta nell'indice, il dettaglio nella nota «stato-aperto» |
   | D | un fatto chiuso (PR unita, lavoro finito) | tolto dall'indice, dopo averlo archiviato con `memoria_custode.py verifica` e `archivia` |

   Una decisione definitiva non entra nel contesto fisso: ha un ADR, e il
   contesto lo cita. Nell'indice non si scrive lo SHA di `main`, perché
   invecchia al primo merge.

2. **Le regole per compito stanno sotto `paths:`.** Nasce
   `.claude/rules/rs-contenuti-gioco.md` (percorsi di campagna, archi,
   bestiario), che porta la tabella della self-check G4 e il «Key DO / DON'T»
   fuori dal nucleo. In AGENTS.md la tabella G4 sta sotto «### La self-check
   della prosa (G4)». `regole_claude.py` la genera dalla tabella `SEZIONI`.

3. **Due cricchetti**, perché una norma senza misura non regge (ADR-0056):
   - le regole senza `paths:` hanno un tetto in caratteri, la chiave
     `regole_fisse_caratteri` di `plans/contesto/tetto.json` (oggi 13.713);
     `regole_claude.py --check-tetto` esce 1 se lo superano, `--aggiorna-tetto`
     lo abbassa e `--forza` è l'unico modo di alzarlo; lo lancia in CI un test
     di pytest;
   - `MEMORY.md` ha il tetto di 6.656 byte (6,5 KB) in `TETTO_MEMORIA` di
     `memoria_storica.py`, controllato da `--tetto-memoria`.

4. **Anche le note della memoria si sfoltiscono** (aggiunta di Jfs del 29/11:
   98 file, circa 288 KB). Una nota superata si toglie dopo averne salvata una
   copia redatta in `plans/memoria-progetto/`; le note doppie si fondono in una
   per tema. Lo fa il custode (ADR-0151), con `verifica` e `archivia`. Esito:
   98 → 69 note (circa 288 → 215 KB; 31 tolte e salvate redatte in `plans/memoria-progetto/archivio/`, elenco nella nota note-archiviate-2026-11-29).

5. **Correzione a `misura_contesto.py`**: `--aggiorna-tetto` riscriveva il JSON
   cancellando le chiavi che non conosceva, e avrebbe tolto il nuovo tetto delle
   regole. Ora le conserva.

## Alternative considerate

| Opzione | A favore | Contro |
|---|---|---|
| **Classi A-D, regole per percorso, due cricchetti** (scelta) | è la pratica indicata dalla documentazione; si misura; le decisioni restano dove si cercano | la memoria non ha cancello in CI |
| Lasciare il tetto di 12 KB e tagliare a mano quando serve | nessun codice | il tetto, a 12.287 byte su 12.288, non mordeva più |
| Spostare tutto in note di memoria e tenere un indice vuoto | contesto minimo | le note arrivano per pertinenza: una regola di ogni turno finita in nota può non arrivare |
| Un cancello in CI sulla memoria | blocca la deriva | la memoria sta fuori dal repo, la CI non la vede |

## Le conseguenze

Misure dopo, stesso ramo:

| Che cosa | Prima | Dopo |
|---|---|---|
| `MEMORY.md` | 12.287 byte | 3.618 byte (−8.669) |
| `rs-nucleo`, compiti su script, piani, ADR | 15.490 caratteri | 13.713 (−1.777, −11%) |
| compito «skill» | 24.352 | 22.575 |
| compito «configurazione Claude» | 27.265 | 25.488 |
| compito «master d'arco» | 23.743 | 24.138 (+395) |

Il risparmio in token è una stima, con 3,5 caratteri per token: circa 2.480
token a chiamata per l'indice della memoria, che entra sempre, e circa 510
per il nucleo nei compiti che lo caricano. Nel contare i byte come caratteri
l'italiano con le lettere accentate sale di poco, quindi la stima è un po'
alta. È modesto accanto ai 125.000 token di partenza di un thread (circa il
2,4%), e non è una misura: viene da `claude -p /context` nei thread aperti dopo
il merge, con `misura_contesto.py --ultima`.

Quello che si paga:

- **Il master d'arco costa 395 caratteri in più.** La regola nuova ha la sua
  intestazione e le sue due sezioni, e si somma al nucleo sui percorsi di
  campagna. Per chi scrive prosa di gioco il guadagno è zero.
- **La memoria non ha un cancello in CI.** Il tetto lo controlla
  `--tetto-memoria`, lanciato dalla routine del lunedì e dal coordinatore, e il
  custode; nessuno dei due parte da solo a ogni modifica.
- **Le note arrivano per pertinenza.** Una regola spostata dall'indice a una
  nota può non arrivare in un turno che non la richiama: per questo una regola
  di ogni turno è classe A e resta come aggancio.
- **Il guadagno in token delle note è piccolo e incerto.** Le note entrano per
  pertinenza, non tutte a ogni chiamata: quello che si ottiene davvero è che
  non arrivino fatti vecchi, non un avvio più leggero. Il risultato sulle note
  è 98 → 69 note (circa 288 → 215 KB; 31 tolte e salvate redatte in `plans/memoria-progetto/archivio/`, elenco nella nota note-archiviate-2026-11-29) e non entra nella stima dei token qui sopra.
- **L'ADR non basta a far leggere la decisione.** Quello che esce dal contesto
  fisso si ritrova con `memoria_storica.py` e con l'indice degli ADR, ma solo
  se qualcuno lo cerca.
- **Il tetto delle regole fisse non guarda la qualità.** Una sezione spostata
  sotto `paths:` smette di arrivare nei compiti che non toccano quei file.

## Come si torna indietro

- **Le regole**: togliere `contenuti-gioco` dalla tabella `SEZIONI` di
  `regole_claude.py` rimettendo le sue due sezioni nel nucleo, poi
  `python3 scripts/regole_claude.py` e `--aggiorna-tetto --forza`.
- **Il tetto della memoria**: rimettere `TETTO_MEMORIA = 12 * 1024` in
  `scripts/memoria_storica.py`.
- **L'indice della memoria**: le righe tolte sono archiviate nella coda e nello
  specchio del custode; `memoria_custode.py verifica` dice quali.

## Da rivedere se

- l'indice supera il tetto due volte in un mese: allora la memoria va portata
  nella CI o il tetto va rivisto con una misura;
- `misura_contesto.py --ultima` su thread veri mostra un avvio che non scende:
  il risparmio stimato qui va corretto;
- la documentazione di Claude Code cambia i limiti di `MEMORY.md` o il
  caricamento delle regole per percorso.
