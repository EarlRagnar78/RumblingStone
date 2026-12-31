# ADR-0199 · Nei booklet da stampa i titoli non portano simboli, nel testo ne restano pochi e il rombo separa solo dove non c'è un titolo

**Stato**: accettata (2026-12-23); Jfs ha scelto sulle prove, ha visto il booklet di Terros composto dal ramo e chiesto tre correzioni, fatte; la rilettura dopo le correzioni precede il merge
**Data**: 2026-12-23
**Decisione-fonte**: Jfs, 2026-12-23. Versione «leggera» e separatore «A, rombo e due punti» (`cmsg_019sykApdKEBBe8D8NJyiFEGDZQLdxNHvVr1tkCDDvbYhT`); il rombo solo negli stacchi senza titolo dopo, altrove spazio (`cmsg_019sykApdKEBBe8D8NJyiFEGXNmExS7vnbJQ9Ub2erHPeF`); ogni scelta di stampa approvata diventa standard, mai una correzione file per file (`cmsg_019sykApdKEBBe8D8NJyiFEG9TLzacvhnaa16sKLVgpYEw`).
**Rapporti**: completa [ADR-0198](ADR-0198-l-indice-porta-titoli-brevi-e-i-rimandi-stampano-la-pagina.md) e tocca il tema come [ADR-0197](ADR-0197-il-pie-di-pagina-ha-la-targa-il-filo-d-oro-e-una-tinta-per-capitolo.md). Lo standard di stampa intero è in [RIFERIMENTO-STANDARD-DI-STAMPA](../../docs/reference/RIFERIMENTO-STANDARD-DI-STAMPA.md). Nodo: R-348.

## Contesto

I booklet stampavano le emoji dei master: 237 righe di titolo con un simbolo in
16 booklet e 211 segnalibri. Quasi tutte ripetevano il testo accanto. Lo stacco
fra due parti usava un fiorellino (❦), anche sopra un titolo che separava già.

## Il confronto con gli Adventure Path

| Volume | Che cosa fa | Pagine |
|---|---|---|
| *Burnt Offerings* (PF1e) | riquadro con emblema; la lettera ai giocatori sta in un riquadro intitolato «Handout 1»; etichette in grassetto | 16 e 43; 20; 41 |
| *Red Hand of Doom* (3.5) | riquadri fra filetti | 8 e 44 (numeri stampati) |
| *Season of Ghosts, Player's Guide* | riquadri colorati; etichette come «RARE» | 3; 12 |

La guida di *Season of Ghosts* non è un'avventura e pesa meno come confronto.
Le pagine di *Red Hand of Doom* sono state riaperte per questo ADR; le altre
vengono dalla lettura fatta nel thread con Jfs. In nessuna delle pagine citate
un simbolo nel titolo dice il tipo di contenuto: lo dicono le parole, il
riquadro o l'etichetta.

## Decisione

1. **Nessun simbolo nei titoli**, a ogni livello, nei segnalibri, nel titolo di
   capitolo e nel piè. Un capitolo che porta la busta senza la parola «handout»
   nel nome prende sopra il titolo l'etichetta «HANDOUT».
2. **Nel testo restano** il rombo degli avvisi, la pergamena quando si cita un
   handout, cerchio, triangolo e quadrato per i tre esiti, i simboli delle
   mappe e i glifi di testo (frecce, numeri cerchiati).
3. **Si tolgono** spunte, croci e sigle quando precedono parole, e le icone
   decorative che non sono simboli di mappa.
4. **Dove il simbolo è il dato resta**: una cella di soli simboli, una spunta a
   fine voce, una sigla che il testo nomina («i momenti marcati 🌙»), una spunta
   sola nel suo neretto, due simboli in coppia («✅ / ❌», «🛡️ o ⚒️»). Dove
   toglierlo lascerebbe la frase senza senso entra una parola («esito di
   fallimento»). Nelle tabelle con «inerte» la spunta si toglie e basta, senza
   parole al suo posto: l'esito si capisce dal confronto.
5. **Il separatore** è il rombo con due punti, solo negli stacchi senza un
   titolo dopo. Se segue un titolo, o il capitolo finisce, resta lo spazio.
6. **L'elenco consentito** sta in `scripts/typst/simboli.json`, letto dal tema,
   dall'esportatore e da `misura_stampa.py`, che ha tre tetti a zero:
   `simboli_nei_titoli`, `spunte_nel_testo`, `icone_fuori_elenco`.

7. **La prima pagina** (copertina o frontespizio, sempre una destra) non ha
   piè né numero, in ogni booklet, compresi quelli senza frontespizio. Il
   frontespizio sta in una pagina: una copertina alta si rimpicciolisce.
8. **Nessun fiorellino** (❦, ❧, ☙), nemmeno sul frontespizio. `misura_stampa.py`
   ha due tetti a zero in più: `pie_in_prima_pagina` e `fiorellini`.

9. **La sigla che ripete l'intestazione della sua colonna** e che niente
   richiama si toglie in stampa: sotto «Sinergia», «S1 — Paradox Blessing»
   diventa «Paradox Blessing». Vale per le colonne elencate in
   `sigle_di_colonna` di `scripts/typst/simboli.json`; oggi solo «Sinergia».
   La sigla resta se il capitolo la richiama fuori dalla sua cella, o se un
   altro capitolo la nomina con la parola intera («la sinergia S1»). Le chiavi
   d'area delle mappe non sono in elenco.
10. **La prima colonna delle tabelle va a bandiera**, con la sillabazione
    accesa: nella cella stretta dei nomi la giustificazione apriva buchi fra le
    parole. Se la tabella scavalca le colonne lo decide ancora la tabella tutta
    giustificata, così l'impaginazione non cambia.

I master non cambiano: la regola sta in `export_booklet_typst.py` e nel tema.

## Le tre correzioni di Jfs sul booklet composto (2026-12-23)

Vista la stampa di Terros, Jfs ha chiesto tre cose: via «Attivo:» senza
rimettere la spunta, via il fiorellino di pagina 1, nessun piè sulla pagina
iniziale. Sono i punti 4, 7 e 8. Togliendo il fiorellino si è visto che nel
booklet del DM del Drappo e nel fascicolo delle schede il frontespizio passava
sulla pagina 2: ora stanno in una, e i due volumi hanno una pagina in meno.

## Le sigle di colonna e le celle (2026-12-23, scelta del DM)

Il DM ha chiesto di togliere S1-S4 dalla tabella delle sinergie di Terros.
Nei 22 booklet nessun capitolo le richiama: le altre «S1»-«S4» sono serate,
decisioni, aree e lo stadio della Corona. Non è servito scrivere nessun «vedi
pagina N». Le altre tabelle con lo stesso doppione non sono state toccate: in
elenco solo «Sinergia», e un'altra colonna si aggiunge dopo una scelta.

Se un giorno una sigla di colonna viene richiamata, la regola la lascia dov'è.
La sostituzione del richiamo col nome e la pagina (ADR-0198) non è automatica.

La bandiera su tutte le celle è stata provata e scartata: sui 22 booklet le
pagine passavano da 1430 a 1445, e la tabella delle sinergie saliva a tutta
pagina sopra il suo titolo.

| Prova sui 22 booklet (base 1430 pagine) | Pagine | Che cosa resta |
|---|---:|---|
| tutte le celle a bandiera | 1445 | sette volumi più lunghi |
| tutte a bandiera, soglia misurata sulla tabella giustificata | 1441 | quattro volumi più lunghi |
| **prima colonna a bandiera, soglia giustificata** (scelta) | 1430 | gli spazi delle altre colonne |
| limiti di giustificazione di Typst su tutte le celle | 1429 | attenua i buchi e non li vieta |

## Alternative

- **Disegnare tutti i simboli al posto delle emoji** (la «proposta A», provata
  sul ramo): ogni icona aveva il suo disegno, titoli compresi. Jfs ha scelto la
  versione leggera.
- **Il rombo in ogni stacco**: dove segue un titolo il segno è di troppo, e lì
  gli AP lasciano lo spazio.
- **Ripulire i master a mano**: la regola andrebbe rifatta per ogni file nuovo.

## Le conseguenze

Misure sui 22 manifest, main 295b8929 contro il ramo: righe di titolo con un
simbolo da 237 a 0, segnalibri con un simbolo da 211 a 0, pagine da 1436 a
1425, 604 stacchi di cui 36 col rombo. `misura_stampa.py --tutti --check` è
verde sui 22.

Quello che si paga:

- i simboli delle mappe restano anche nella prosa, compresi ⭐, 🎯 e ✨, che a
  volte sono solo decorazione;
- spunte e sigle si controllano sul sorgente typst, perché sul PDF sono
  disegni;
- le righe tutte in monospazio o delle legende SVG non entrano nel controllo
  delle icone;
- una sigla nominata in prosa resta solo nella forma «marcati X» o «segnati X»;
- che il testo senza il simbolo dica ancora l'esito lo giudica chi rilegge;
- la catena HTML e Homebrewery stampa ancora le emoji.
