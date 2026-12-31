# ADR-0184 — Il booklet ha un fregio nel margine esterno, e il carattere resta

**Stato**: accettata (2026-12-18), Jfs ha scelto «solo destre» su card
**Data**: 2026-12-18
**Decisione-fonte**: Jfs, messaggi del 2026-12-18 06:13-06:17 UTC nel thread «Misurare il carattere e aggiungere il fregio dei booklet»
**Superata in parte da**: ADR-0189 (2026-12-19): margine alto a 1,9 cm, testatina tolta, linguetta lunga a destra e a sinistra con nastro nel piede; il carattere (punto 1) e il vincolo di non toccare il testo (punto 3) restano.
**Rapporti**: segue lo standard di fatto (2026-11-08) e ADR-0179 (fonti lette); toccano il tema `tema-rumblingstone.typ` e `misura_stampa.py`; nodo R-287 sotto l'ondata B.

## Contesto

Jfs ha chiesto due cose: sapere se EB Garamond, il carattere dei booklet, è leggibile e se migliora la leggibilità rispetto agli AP di Paizo e Wizards; e fare, nello stile del repo, il fregio che negli AP sta nel margine esterno delle pagine destre e dice in che sezione sei. Le misure sono in `plans/esperimenti/fregio-margine-2026-12-18/MISURE.md`.

Il carattere: l'altezza della x è 4,2 pt contro 3,12 (Paizo) e 3,96 (Wizards), interlinea 1,27 contro 1,33 e 1,10, 61 caratteri per riga contro 65 e 61, contrasto 14,5 contro 20,8 e 16,4. Nessuna misura lo boccia; il contrasto minore è dovuto alla carta avorio e resta oltre il doppio del livello AAA.

Il fregio: Paizo ha una linguetta piena d'angolo, a vivo, senza testo, di un colore per sezione, solo a destra; Wizards ha un'etichetta ruotata «PART I / THE WITCHWOOD» a un quinto dell'altezza, su tutte le pagine. Nessuno dei due mette il numero del capitolo nella linguetta.

## Decisione

1. **Il carattere resta EB Garamond** (OFL). Cambiarlo sarebbe una scelta di gusto, che la regola di Jfs («decide la misura») non autorizza.
2. **Il tema disegna una linguetta nel margine esterno**: parte dall'angolo in alto, 19 pt per il 36 % dell'altezza, a 5 mm dal bordo (dentro l'area che una stampante di casa stampa), con il titolo del volume ruotato e in fondo il numero del capitolo in cifre arabe in un medaglione. Il colore cambia a ogni capitolo (cinque colori, tutti con contrasto almeno 5,6 sull'avorio). Di default solo a destra, come Paizo; `fregio=entrambe` lo mette anche a sinistra, come Wizards; `fregio=nessuno` ridà il libro di prima.
3. **Non può costare densità**: sta tutto nel margine, il corpo di ogni pagina resta identico a main e il numero di pagine non cambia. `scripts/misura_fregio.py --base MAIN.pdf --check` lo verifica; `misura_stampa` non conta più il testo della linguetta come fuori margine né come parola ripetuta.
4. Gli originali degli AP restano in /mnt/project-files; nel repo entrano solo le misure.

## Alternative considerate

| Opzione | A favore | Contro |
|---|---|---|
| **Linguetta nel margine, solo a destra** (scelta) | come Paizo, come ha descritto Jfs, zero righe tolte | a sinistra non c'è: un booklet spillato si sfoglia dal lato destro, ma si legge anche a sinistra |
| Etichetta su tutte le pagine (Wizards) | visibile a ogni pagina | più inchiostro, nessun colore |
| Linguetta a vivo fino al taglio (Paizo) | si vede a pagine chiuse | una stampante di casa la taglia: serve la stampa con abbondanza |
| Cambiare carattere | — | nessuna misura lo motiva |

## Conseguenze

- Ogni booklet ha un fregio da subito; chi non lo vuole passa `fregio=nessuno`.
- Il nome in linguetta è il titolo del volume: se è lungo si accorcia con «…» (mai sotto 7 pt, che è il minimo di `misura_stampa`). Un nome corto per sezione (campo del manifest) è un passo successivo.
- Non è misurato se il fregio aiuti davvero a ritrovarsi: lo dice il DM, alla cieca, con il giudice di R-169.
- Fonti non aperte da questa sessione (rete chiusa): il testo di Legge e Bigelow (2011), WCAG 2.1 SC 1.4.3 e Bringhurst di prima mano; vedi MISURE.md.
