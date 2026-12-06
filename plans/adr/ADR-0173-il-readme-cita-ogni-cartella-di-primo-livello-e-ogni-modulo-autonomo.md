# ADR-0173 — Il README cita ogni cartella di primo livello e ogni modulo autonomo

**Stato**: accettata (2026-12-05)
**Data**: 2026-12-05
**Decisione-fonte**: Jfs, 5/12: il README è vecchio, non cita le tre stand-alone, e dal rilascio 1.1.0 si aspettava la documentazione aggiornata.
**Rapporti**: nodo R-174 di [ADR-0161](ADR-0161-il-lavoro-rimasto-ha-un-registro-con-caselle-e-una-misura.md); estende [ADR-0153](ADR-0153-la-documentazione-segue-la-struttura.md) senza uno script nuovo (una norma, un rilevatore).

## Contesto

Il tag `v1.1.0` c'è e `10-stand-alone/` ha quattro moduli, ma il README ne citava uno solo, il Drappo di Tarsilia, e parlava di «ventinove diagrammi» quando erano trenta. I controlli esistenti non potevano accorgersene: `documentazione_allineata.py` guardava agenti, script, workflow, hook e ADR, e `validate_docs.py` controlla che i percorsi citati esistano, non che una cartella esistente sia citata. Una parte di primo livello nuova poteva entrare in main senza che nessuno la scrivesse nel punto da cui si parte.

## Decisione

`documentazione_allineata.py` riconosce due tipi in più, la cartella di primo livello e il modulo di `10-stand-alone/`, e li cerca nel `README.md`.

- `--rispetto-a REF` ferma la PR che aggiunge una cartella o un modulo non citato; `--debito` conta quelle già scoperte, dentro il tetto di `plans/debito-documentazione.json` (cricchetto invariato).
- Una cartella è citata se compare con la barra finale o da sola fra apici inversi (`00_Red Hand Of Doom`). Un nome in una frase o in un titolo non conta, corto o lungo («docs» non cita `docs/`, «*Il Giardino di Sale e Calce*» non cita il modulo), e `Calce` non vale per `Calce PF1e`; i fratelli si contano da tutte le cartelle del livello, non solo da quelle nuove. Lo spazio scritto `%20` in un link vale come lo spazio.
- Le cartelle che iniziano con un punto non si contano. Il blocco del README scritto dal bot (#666, #667) non si tocca, per scelta di Jfs.
- Il README ha la tabella delle cartelle con `10-stand-alone/`, `converters/` e `asset-esterni/`, la sezione «I moduli autonomi» e il rimando a `sistemi.toml`; `docs/INDEX.md` ha la sezione «Moduli autonomi»; `docs/how-to/RILASCIO.md` ha il passo che lancia il controllo prima del tag.

Alternative scartate: uno script nuovo (due rilevatori per la stessa norma); un controllo che legge solo i nomi senza barra (falsi positivi sui nomi comuni).

## Le conseguenze

Misura del 5/12: con l'estensione e il README fermo `--debito` dava 111, cioè 106 più cinque lacune (`asset-esterni/`, `converters/` e tre stand-alone); dopo l'aggiornamento torna a 106. Le regole sempre caricate stanno a 13940 caratteri, il tetto, dopo la riga sui punti d'ingresso dei moduli in AGENTS.md.

Quello che si paga: il README si allunga di una tabella e di una sezione, e ogni cartella nuova di primo livello chiede una riga lì nella stessa PR.

Un errore di `git ls-files` ferma il controllo con codice 2 invece di dare un elenco vuoto, e un submodule vale come cartella anche dentro `10-stand-alone/`. La regola (d) di `--attiva` guarda anche cartelle e moduli nuovi: il README fermo da 30 giorni mentre ne entra uno chiede la revisione.

Il controllo non guarda i file di primo livello (MEMORIA.md, CENSIMENTO-*, PIANO-*.md, sistemi.toml): il README non li cita e non c'è ancora una regola su quali debbano esserlo. Citare una cartella non prova che la sua descrizione sia ancora vera: la revisione a ogni rilascio (R-080) resta un passo umano.
