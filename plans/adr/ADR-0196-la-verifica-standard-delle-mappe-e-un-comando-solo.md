# ADR-0196 · La verifica standard delle mappe è un comando solo, e blocca ciò che oggi è a zero

**Stato**: proposta (2026-12-22)
**Data**: 2026-12-22
**Decisione-fonte**: richiesta di Jfs del 22/12: «magari diventa la verifica standard per le mappe?».
**Rapporti**: sta sopra [ADR-0082](ADR-0082-la-mappa-si-collauda-come-grafo-prima-che-come-immagine.md) (collaudo), [ADR-0098](ADR-0098-la-qualita-delle-mappe-si-misura-con-uno-standard.md) (qualità) e R-266 (372-1372); cambia [ADR-0194](ADR-0194-il-collaudo-del-pathfinding-e-pesato.md) in un punto: i `percorso/*` restano di classe A, ma la verifica standard li blocca. Nodo: R-340.

## Contesto

Per sapere se una mappa passa servivano tre comandi, ognuno con la sua idea di errore, e in CI la qualità e la sovrapposizione fra il 372 e il 1372 restavano rapporti che non fermavano niente.

## Alternative considerate

| Opzione | A favore | Contro |
|---|---|---|
| Tre comandi separati, come prima | niente da mantenere | chi disegna deve sapere quale avviso conta |
| `--strict` sui tre | nessun codice | rosso dal primo giorno: avvisi di soglie non calibrate e rilievi 372-1372 aperti |
| **Uno script che li chiama e decide** (scelta) | una risposta sola; non misura niente di suo | una regola di blocco in più da tenere allineata |

## Decisione

1. La verifica standard è `python3 scripts/verifica_mappe.py`, con i master come argomenti o senza (il corpus del collaudo, `plans/` escluso). In CI è un passo bloccante.
2. **Blocca** (exit 1) solo ciò che oggi è a zero: i rilievi E del collaudo, i quattro `percorso/*`, gli errori di `qualita_mappe`. `@deroga <codice> ; <motivo>` li spegne.
3. **Avvisa** (exit 0): `m1`, `m2`, `m4`; gli altri avvisi di collaudo e qualità; i 10 rilievi della sovrapposizione 372-1372, anche quando non si riesce a misurarla; le 4 mappe senza una seconda via (M7C, M7-D, M7-E, GSC-1).
4. Un avviso diventa blocco con la regola di ADR-0099 adattata: almeno 14 giorni e 10 corse della CI su `main`, zero falsi allarmi non spiegati, e solo quando è a zero. Serve l'ok di Jfs.
5. L'exit 2 dice che la verifica non ha guardato. Due casi nascono per non dare un verde vuoto: un file passato a mano senza nessuna mappa letta, e una riga di griglia che nessuna mappa raccoglie (fence non chiuso o `~~~`, BOM, meno di tre righe). Escono 2 anche file illeggibili o mancanti, corpus vuoto, dipendenze mancanti e `--json` non scrivibile.

## Le conseguenze

Misura del 2026-12-22 sul corpus predefinito: 72 mappe in 1288 file, 0 bloccanti, 107 avvisi (71 di collaudo, 26 di qualità, 10 di sovrapposizione).

Quello che si paga: un `percorso/*` voluto (un fossato, una vasca) ora chiede la deroga scritta prima del merge. Gli avvisi nel rapporto testuale sono contati per codice; cella e messaggio si leggono con `--json` o con il comando che li ha prodotti.

Un verde non dice che la mappa è buona. Limiti dichiarati:

- le porte chiuse sono contate aperte;
- il telo 🎪 è contato come muro;
- il volo non è modellato;
- lo strumento non vede tutto: la lettura a freddo del 22/12 lo ha confermato, e il collaudatore a freddo di ADR-0082 resta.

**Da rivedere se** un blocco ferma a torto una mappa: torna avviso con una PR, come in ADR-0099.
