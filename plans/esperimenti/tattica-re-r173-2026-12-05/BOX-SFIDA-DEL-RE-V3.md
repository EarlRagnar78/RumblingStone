# La sfida del re, versione 3 (nodo R-173)

Bozza, non canone. Scena 11 di ARC07-DEF-4, il cortile di Hammerfist nel 372 DR.
Scelta di Jfs, a parole e definitiva (2026-12-09): la versione C di
`BOX-SFIDA-DEL-RE.md`, beffarda, con due modifiche. Dopo «ti aspetta qui» entra il
filo dell'ascia preso dalla B; il grido nanico esce dal box della sfida e scatta
solo quando il drago comincia la picchiata. Da qui due testi: il box della sfida e
la riga della picchiata, più la nota di regia per il DM.

## 1. Il box della sfida

> **Read-aloud (Mercer lead, Casa di Davide support) — la sfida del re.** *Il re
> attraversa il cortile col passo di chi va al mercato e si ferma nel mezzo,
> appoggiato all'ascia come a un bastone. Si fa schermo con la mano, guarda su e ride.
> «Tutto qui? Ali da tenda e fiato di palude. Un re l'hai già mangiato, qui, topo
> volante, e ti è bastato per cinquant'anni di vanto.» Su «mangiato» la risata gli
> manca un attimo, poi riparte. «Gli orchi di sotto ti guardano, lo sai? Guardano uno
> sputa-acido che gira in tondo perché ha paura di un vecchio a piedi. Scendi, che ti
> presento il vero potere della montagna. Ce l'hai sotto il naso: è basso, ha la
> barba, e ti aspetta qui.» Sul filo dell'ascia la brina fuma nell'aria del mattino.
> Lassù l'ombra si piega su un'ala, e il re smette di ridere.*

## 2. La picchiata

> **Read-aloud (Salvatore lead) — la picchiata.** *L'ombra chiude le ali e viene giù.
> Il re pianta i piedi e grida in nanico, con tutto il fiato che ha: «Drakh gorûn!»*

## 3. Regia per il DM (non da leggere)

- **Quando si legge la picchiata.** Nel turno del drago, appena dichiara la
  passata verso il cortile e prima che tiri. Se il drago resta in quota e soffia
  da lontano, la riga non si legge: il grido aspetta la picchiata vera.
- **Azione immediata: parlare e posizionarsi.** Con un'azione immediata il re grida
  e si mette in posizione (L13), nel turno del drago `[CANONE — Jfs,
  2026-12-09]`. Nell'SRD l'azione immediata vale una per round e consuma l'azione
  veloce del round dopo (`dnd-35-srd`, `combat.md`, «Action Types per Round»).
- **Azione preparata: segnale e attacco.** Il grido è il segnale: chi aveva
  preparato un'azione sul grido (guardie, baliste, argani) agisce adesso. Il re
  colpisce con l'attacco preparato «quando picchia» (+27 contro il drago:
  *benedizione* e *aiuto* sono tutti e due morale e non si sommano; 173 pf con
  Brynja; fa fede ARC07-DEF-4, A.5).
  Il re aspetta in L13 della griglia M7-B, non sopra il pozzo (T8 è sul lato
  est): mappa `mappa-argani-m7b.png`, A.5.
- **Il re sa dell'acido** `[CANONE — Jfs, 2026-12-09]`. Gli scout gli hanno detto del soffio, e per questo lo
  chiama «sputa-acido» e «fiato di palude»; è il motivo della *Protezione
  dall'energia* (acido) di Sorella Brynja prima dell'alba (stesso file, §3).
- Il box della sfida non ha numeri né regole: protezioni, assorbimento e prove
  stanno nello statblocco.

## Domande aperte per il DM

1. **Nessuno dei due testi chiude su «Che fate?»** (righe 20-21 e 26 di questo file).
   La sfida si ferma prima del combattimento, sul drago che vira; la picchiata
   chiude sul grido, come voleva il compito. `read-aloud-adulti.md` §7 chiede la
   domanda ai PG in fondo a un box di combattimento: la fa il DM a voce, subito
   dopo il grido. Se la vuoi scritta, va aggiunta una riga alla picchiata.
2. **«Lassù l'ombra si piega su un'ala»** (righe 20-21) è mio: nella C «l'ombra si
   piega» stava subito prima del grido. Separando i due momenti, ho lasciato nel
   box il drago che vira, provocato, e ho dato la picchiata vera alla seconda
   riga («chiude le ali e viene giù»). Se preferisci il box fermo sulla brina,
   l'ultima frase cade intera e il box regge.
3. **Posizionarsi con un'azione immediata** (righe 33-35) non è un uso SRD: l'azione
   immediata dell'SRD serve a incantesimi e capacità che la prevedono, e parlare è
   un'azione gratuita. È la tua regola, marcata come tale; se vuoi il re già in L13
   prima del turno del drago, basta l'azione preparata e l'immediata
   resta per il grido.
4. **Il grido nanico** resta `[INFERRED, invenzione provvisoria; base: nessun
   lessico nanico nel canone del repo]`, come nel file delle tre versioni: lo
   statblocco lo marca `[CARD]` (§5).

## Self-check G4

Eseguita il 2026-12-09 dalla radice del repo, sul file com'è adesso. Prima di
scrivere ho letto per intero `italiano-nativo.md`, `read-aloud-adulti.md`,
`editorial-standards.md` e `style-pillars.md`; `fase1.py` sul bersaglio: nessun
archivio, 3 box nel file di partenza, 0 oltre 12 righe, 0 con parentesi.

| Domanda | Comando | Risultato |
|---|---|---|
| 1. Che pilastro guida? | giudizio | sfida: Mercer lead, Casa di Davide support, come la C; picchiata: Salvatore lead, da solo (riga d'azione) |
| 2. Un PG agisce o sceglie? | giudizio, più `ciclo_prosa.py segnala FILE` | i due testi si fermano prima di ogni azione dei PG; la scelta viene dopo il grido (domanda aperta 1). `segnala` dà 1 P1 su «Scendi» (riga 18): è il re che parla al drago, e §1.6 esclude i dialoghi. Lasciato |
| 3. Un'eco? | giudizio | il re risponde al nonno mangiato (la battuta del drago in Scena 11) e ai cinquant'anni di vanto |
| 4. Senza le matricole? | giudizio | nessun nome preso dalle fonti |
| 5. Mondo vivo | giudizio | il re vuole il drago su di sé per il nonno, e lo provoca sull'orda che guarda; il drago vira per conto suo |
| 6. Domanda posta al tavolo? | — | nessuna: non è un caso |
| 7. Tetto del box | `misura_craft.box_read_aloud` e `difetti_dei_box` da Python (la CLI misura i file di gioco del repo, non un file scelto) | sfida 10 righe su 12 (la C era 9), picchiata 2; 0 parentesi; 0 nomi propri contati, l'unica parola nuova è il grido, e sta solo nella picchiata. Oltre 4 frasi e oltre 500 caratteri: la sfida, indicatori del box di luogo, qui è un box di dialogo |
| 8. Misura, correggi, rimisura | `python3 scripts/ciclo_prosa.py segnala FILE` | primo giro 1 segnalazione (la P1 di riga 18), che si difende. Fermo al primo giro: non c'era niente da correggere |
| 9. Riscrittura di un box esistente? | giudizio | è la C con due modifiche di Jfs, scritta accanto e non sopra `BOX-SFIDA-DEL-RE.md`. La catena `dm.py prosa migliora` non serve: la versione l'ha già scelta Jfs, e nessun fatto cambia |
| 10. Checklist dei 30 secondi e §9 | `python3 scripts/validate_prosa.py FILE`; `--documenti FILE` per le note | nessun tic oltre soglia, in tutte e due le passate |
| Refusi | `python3 scripts/validate_lingua.py FILE` | nessun refuso |
| Telecomando | `python3 scripts/misura_box_telecomando.py --check FILE` | 2 box, 0 colpi, esce 0 |
| MQM | `python3 scripts/punteggio_mqm.py FILE` | 100,00 |
| Costrutto italiano | `misura_craft.box_senza_costrutto_italiano` | la picchiata, due frasi d'azione: lasciata, una dislocazione lì rallenterebbe la riga |
| Sensi, leggibilità | `misura_craft.dettagli_sensoriali`, `gulpease` | C prima: sensi 3, Gulpease 71,2. Sfida dopo: sensi 3, Gulpease 67,6; picchiata: sensi 2, Gulpease 69,3. Tutti sopra 60 |
| Metrature nella voce | `misura_craft.metrature_nei_box` | 0 |
| Sintassi | `python3 scripts/misura_sintassi.py --file FILE --per-box` | non eseguita: spaCy e `it_core_news_md` non sono installati |
| Ripetizioni fra box | `misura_ripetizioni_frasi.py` | non eseguita: lavora sui file vivi del repo. La brina sul filo dell'ascia è presa dalla B per scelta di Jfs, e la B non va in gioco |
| Coerenza | lettura di `BOX-SFIDA-DEL-RE.md` (fatti usati) e `STATBLOCCO-RE-E-BRYNJA.md` §2, §3, §5, §6 | nessun fatto contraddetto; il grido solo alla picchiata coincide con lo statblocco (§5, «solo alla picchiata del drago») |

Documentazione da aggiornare: ARC07-DEF-4, Scena 11, con i due testi e la nota di
regia quando R-173 entra nel master; PROPOSTA-RE-THOREK-I.md §8 per il grido;
plans/PIANO-RIPRESA-ORCHESTRATA.md (R-173: la sfida è scelta).

Stato: BOZZA, versione scelta da Jfs. Domande aperte 1-4; nessun file del master toccato.
