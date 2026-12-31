# ADR-0192 · Dove esiste uno standard maturo si adotta, e il nostro resta solo se la misura lo boccia

**Stato**: proposta (2026-12-21); la card sui plugin è decisa (21/12), restano due card di Jfs
**Data**: 2026-12-21
**Decisione-fonte**: Jfs, 21/12/2026: configurazione, progettazione e adesione dei plugin seguono le buone pratiche della community, e in tutto il progetto una soluzione nostra con un equivalente diffuso e ben provato si sostituisce, per ridurre i problemi di un'idea non gestita e non verificata
**Rapporti**: applica [ADR-0118](ADR-0118-un-numero-entra-solo-se-la-regola-lo-calcola.md) e la regola «standard di fatto» del 2026-11-08; allarga l'eccezione di [ADR-0037](ADR-0037-stdlib-only-e-le-sue-eccezioni.md) come già deciso il 27/11; non tocca [ADR-0181](ADR-0181-il-motore-del-dm-ha-una-porta-e-le-interfacce-sono-adattatori.md), dopo la scelta di Jfs del 21/12 di tenere l'elenco (la registra la #1003); conferma [ADR-0191](ADR-0191-la-pr-di-rilascio-si-apre-da-sola-in-bozza.md) e [ADR-0137](ADR-0137-la-memoria-storica-si-scrive-a-ogni-blocco-di-lavoro-non-solo-al-merge.md)

## Contesto

Il repo ha circa 85.500 righe in `scripts/`, 10.500 in `dmcore` e 167 script con un `argparse` ciascuno. Una parte è già sullo standard (`ruff`, `pytest`, `uv`, `typst` da PyPI, `simpleeval`, `scikit-learn`, `pre-commit`, Dependabot). Una parte no: due parser YAML scritti a mano, un validatore del manifest che copia gli enum dello schema nel codice, un server MCP con JSON-RPC a mano, undici script che chiamano GitHub ognuno a modo suo. Il censimento completo, con le fonti, è in [`docs/audit/standard-vs-custom-2026-12-21.md`](../../docs/audit/standard-vs-custom-2026-12-21.md).

## Alternative considerate

| Opzione | A favore | Contro |
|---|---|---|
| Sostituire tutto ciò che ha un equivalente | meno codice da mantenere | molte sostituzioni costano più di quanto rendono: il rilascio, i link e `argparse` sono già stati valutati o non hanno un guadagno |
| Tenere tutto com'è | nessun rischio di regressione | i difetti degli strumenti scritti a mano restano nostri |
| **Tre classi con una misura per ognuna** (scelta) | ogni sostituzione ha il suo prima/dopo, e ogni «tenere» ha il suo motivo | richiede un nodo per ogni misura |

## Decisione

1. Ogni componente proprio ha una di tre classi: **sostituire** (standard maturo, costo basso), **misurare** (esiste, ma costo e beneficio non sono dimostrati), **tenere** (motivo scritto e verificabile).
2. Quattro sostituzioni sono proposte subito: PyYAML al posto dei due parser (R-301), lo schema vero per il manifest (R-302), un solo helper per GitHub (R-303), `mutmut` per le mutazioni (R-304).
3. Un'adozione che aggiunge una dipendenza compilata o un binario va a Jfs su card: l'SDK MCP porta `pydantic` e altri tredici pacchetti, e ADR-0181 aveva già scartato FastAPI per lo stesso motivo.
4. Prima di ogni nodo si cerca con `memoria_storica.py` una decisione più recente: il primo giro di questo censimento non aveva visto ADR-0191, ADR-0137 e ADR-0084, e le righe corrispondenti sono state corrette.
5. Ogni ADR di sostituzione cita le pagine lette con la data. Dove una fonte non è raggiungibile lo dice. Il 21/12, dopo l'apertura dei tre host da parte di Jfs, sono state lette PEP 751, la specifica delle Agent Skills e gli scaricamenti di pypistats.

## Le conseguenze

- La parte più grande del codice proprio (orchestrazione, memoria, mappe, booklet, circa 8.500 righe solo per piano e sveglia) non ha un equivalente della community. Il nodo R-308 la guarda funzione per funzione, ma non garantisco una sostituzione.
- Le quattro sostituzioni toccano meno di 700 righe. Il guadagno è nella qualità dei parser e dei validatori, non nel volume.
- L'adozione è misurata con gli scaricamenti degli ultimi 30 giorni, che includono CI e dipendenze transitive; GitHub esterno non è leggibile, quindi stelle e ultimi commit mancano. Lo dice il rapporto.
- Una scelta è presa: plugin, si tiene l'elenco e si adotta il resto della prassi (R-309 è aperto). Il server MCP lo decide la misura (Jfs, 21/12: si tiene il server a mano, l'SDK entra in canale testing con un banco di prova in CI e sale a stable dopo 10 run verdi su main in 14 giorni; soglie e N in R-305). Resta la numerazione degli ADR; R-310 resta `[!]` fino alla risposta.

## Aggiornamento del 21/12 (R-302): jsonschema e non fastjsonschema

ADR-0112 aveva scelto `fastjsonschema` per i dati di gioco di una skill. Per il manifest dei tool Jfs ha scelto `jsonschema` sulla card: è il più diffuso (748 mln di scarichi in 30 giorni contro 133), e porta con sé quattro pacchetti, fra cui una ruota compilata (`rpds-py`), che il bundle offline scarica per piattaforma. Misura prima e dopo in `plans/esperimenti/standard-vs-custom-2026-12-21/MISURE-R302.md`: 22 difetti iniettati su 22 presi contro 19, e 28 non conformità del manifest vero che il validatore a mano non vedeva. Resta una incoerenza dichiarata: il componente è in canale testing e il cancello che lo usa è bloccante.

## Aggiornamento del 22/12 (R-305): la soglia di avvio dell'SDK è cambiata dopo la misura

La soglia fissata prima di misurare, avvio dell'SDK entro 3 volte quello del server a mano, è fallita: 0,6 s contro 0,04 s, 16 volte. Il rapporto non decide più e si riporta soltanto. Al suo posto vale un tetto assoluto di 1,5 s fino a `initialize` (mediana di 5), cambiato dopo la misura e dichiarato qui. Jfs il 22/12: «va bene 1.5s max».

Il tetto è una soglia del test, non un'attesa: il server con SDK si usa appena risponde a `initialize` e non aspetta nessun tempo. Se parte in 0,6 s, il client lavora a 0,6 s.
