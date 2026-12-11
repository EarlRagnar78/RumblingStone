# ADR-0182: Il libro si legge in memoria, nel repo restano l'esito e la pagina

**Stato**: proposta (2026-12-10)
**Data**: 2026-12-10
**Decisione-fonte**: Jfs, richiesta del 2026-12-10 di confrontare le schede di Red Hand of Doom col libro acquistato, a condizione che il libro non entri mai nel repo. Regola del bestiario di Jfs (10/12): un GS sopra la regola non è un'eccezione dichiarata; si parte dalla base e si potenzia con le regole.
**Rapporti**: si appoggia a ADR-0126 (verifica delle schede sulle regole) e a ADR-0118 (varianti del DM). Nodo R-228. Numero dichiarato qui: `plans/adr-prenotati.json` si aggiorna dal ramo che lo porta su main.

## Contesto

Le schede RHoD del Bestiario sono state scritte da fonti di seconda mano. `verifica_scheda.py` le giudica sulle regole dell'SRD e lascia 206 voci non verificabili su 133 schede, perché per molte creature l'SRD non dà la base. Il libro stampato la dà: Jfs ne ha una copia pagata, con filigrana.

Il PDF ha il livello di testo. `pdftotext` e PyMuPDF estraggono senza OCR, e lo stesso vale per tutti i 51 PDF del repo (misurato con `pdftotext` sulle prime cinque pagine di ciascuno). OCRmyPDF (MPL-2.0) e tesseract non servono ora; tesseract non è installato. Si rivaluta se arriva una fonte scansionata.

Il vincolo è di sicurezza: il libro non è nostro da distribuire. Nel repo non entrano né il file, né il testo, né immagini o estratti, né righe di log della CI che ne ripetano i numeri.

## Decisione

1. `scripts/riscontro_libro.py` apre il PDF in memoria (percorso in `RHOD_PDF`, o `/mnt/project-files/WotC-RedHandDoom.pdf`), legge i blocchi delle appendici (pp. 112-125 stampate) e li confronta con la scheda. Non scrive testo su disco. Non stampa i numeri del libro, salvo con `--mostra`, che è solo per il locale. Senza il PDF esce 0: la CI legge soltanto il registro.
2. Nel repo sta `sistemi/dnd35/dati/libro_rhod.toml`: per ogni scheda il nome del blocco, la pagina stampata, la ricetta («libro: warrior 2 → scheda: warrior 3 (+1 livelli)») e l'esito per campo. Nessun numero del libro.
3. Gli esiti per campo sono tre. `torna`: stessa cosa. `potenziato`: la scheda ha più livelli o DV del blocco, il numero cambia per regola. `scarto`: stessi livelli, numero diverso, da guardare. Le schede del Bestiario sono versioni potenziate dei blocchi, quindi `potenziato` non è un difetto.
4. `verifica_scheda.py` usa il registro per tre campi: chiude la voce sulla velocità quando il registro dice `torna` (non cambia con i livelli), e chiude le voci sul dado dei colpi e sul grado di sfida quando `riscontro_libro.py` li ha rifatti dalla ricetta e ha trovato `torna`: i dadi del libro portati alla taglia della scheda (tabella «Increased Damage By Size»), più gli artigli del modello mezzo-drago; il GS del libro più 1 ogni 3 DV aggiunti a una bestia magica, più 1 se la taglia cresce oltre Grande, più il modello (+2 per il mezzo-drago). La voce chiusa porta «libro RHoD p.N» come fonte e compare in `verificate_sul_libro`. Per la CA il registro dice `regola` quando la differenza dal libro a parità di Destrezza ha le sue voci elencate nella scheda (armatura, scudo, oggetti, classe) e `verifica_scheda` ne controlla la somma; `scarto` resta per una CA diversa senza voci. DV razziali restano al verificatore: dipendono dai livelli e il libro da solo non li chiude.
5. Un GS della scheda sopra la regola non si dichiara eccezione per il solo fatto che il libro ha un altro numero. Si parte dal blocco del libro e si potenzia con le regole (`npc-villain-boosting`).

## Alternative considerate

| Opzione | A favore | Contro |
|---|---|---|
| **Lettura in memoria, registro con esito e pagina** (scelta) | il libro non lascia tracce; il confronto si ripete quando cambia una scheda | serve il PDF sulla macchina di chi aggiorna il registro; la CI non rifà il confronto |
| Copiare i blocchi del libro in un file del repo | la CI confronta da sola | il testo del libro entra nel repo: escluso dal vincolo |
| OCR sul PDF | serve per le fonti scansionate | questo PDF ha già il testo; tesseract non è installato, e aggiungerlo non cambia nessun esito |
| Dichiarare ogni scarto come variante del DM | zero lavoro sulle schede | nasconde due difetti veri e contraddice la regola del bestiario |

## Le conseguenze

Misura sull'intero Bestiario con `verifica_scheda.py Bestiario --json`: non verificabili da 206 a 203, violazioni 0, tre voci in `verificate_sul_libro` (hobgoblin regular p.119, hobgoblin veteran p.120, hobgoblin bladebearer p.119). Il registro copre 16 schede.

Il confronto trova due scarti veri. razorfiend-green-cr9 ha gli stessi 10 DV del blocco ma caratteristiche e CA diverse. rethmar-militia-cr05 ha lo stesso DV e caratteristiche diverse. Non sono toccati qui: vanno decisi da Jfs, e il percorso consigliato è riportarli al blocco e poi potenziare.

Quello che si paga: il registro invecchia in silenzio se si cambia una scheda senza rifare il confronto, perché la CI non ha il libro e non se ne accorge. Chi cambia una scheda mappata rilancia `riscontro_libro.py --scrivi` dove ha il PDF. Un secondo costo: il confronto si ferma ai campi che il blocco dà in forma leggibile dalla regex, e un blocco con formato diverso risulta `non_letto`, non `torna`.
