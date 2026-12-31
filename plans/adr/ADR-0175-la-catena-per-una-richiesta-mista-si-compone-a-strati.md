# ADR-0175 — La catena per una richiesta mista si compone a strati

**Stato**: proposta (2026-12-05)
**Data**: 2026-12-05
**Decisione-fonte**: Jfs, 30/11 (D3, il master contro la prosa); piano `PIANO-PIPELINE-AGENTI.md`, lotto A.
**Rapporti**: nodo R-007 di [ADR-0161](ADR-0161-il-lavoro-rimasto-ha-un-registro-con-caselle-e-una-misura.md); estende [ADR-0146](ADR-0146-le-skill-di-prosa-si-caricano-per-vincolo.md) e [ADR-0154](ADR-0154-l-instradamento-degli-agenti-si-misura-su-messaggi-veri.md).

## Contesto

`instradamento_agenti.py` sceglie al più due agenti e per ognuno stampa la sua catena fissa (`CATENE`). Una richiesta mista, per esempio «riscrivi il read-aloud e correggi lo script», riceve due catene che non si parlano: nessuno dice chi precede chi, e `autore-documenti` compare due volte. Il lotto A di R-007 era fermo dal 30/11: aspettava la #551 (unita il 30/11) e poi i Visti di R-004, R-005, R-006, già soddisfatti nel codice ma non scritti nel piano.

## Decisione

1. **D1, i segnali sono dati.** `scripts/catena_agenti.py` ha `segnali(prompt, percorsi)`: per ogni segnale una regex sul prompt e i prefissi dei percorsi del diff.
2. **D2, ordine a strati.** `componi(segnali)` mette prima i produttori (il master prima della prosa, D3), poi i verificatori (`custode-canone`, `lettore-a-freddo`), poi `autore-documenti`, una volta. Senza lavoro la catena è vuota. Le regole sono tabelle (`PRODUCE`, `VERIFICA`), non `if`.
3. **D5, il suggerimento resta un suggerimento.** `scegli()` e la misura di ADR-0154 non cambiano; il contesto dell'hook aggiunge «richiesta mista, catena composta» solo quando la catena ha più di due agenti.
4. **D4 e `catena_attesa`**: il cancello legge il diff (`percorsi_del_diff`, `dal_diff`) con i percorsi veri (`NN_*/ARCnn-DEF` per il master, `/Mappe/` per le mappe); `MEMORIA.md` è generata (ADR-0087) e non è un segnale. Il cancello avvisa degli agenti che il diff chiede e la sessione non ha chiamato, senza bloccare (D5). I sei casi di 2026-W49 del set d'oro hanno anche `catena_attesa`; `catena_agenti.py --misura` dice quanto la catena composta ci si avvicina (oggi 2 esatte su 6, Jaccard medio 0,62). È un bersaglio misurato, non un tetto del cancello. Ogni file di `.claude/agents/` dice chi lo precede e chi lo segue nella catena composta.

## Conseguenze

- Il set d'oro non cambia: 4 su 22 giusti sul test prima e dopo, macro-F1 358/2145.
- Le regole sono parole e prefissi: producono falsi positivi («test», «piano») e il lotto non li ha misurati su messaggi veri.
- `CATENE` resta com'è; renderla derivata richiede la misura sui casi misti.

## Aggiornamento del 9/12 (R-186): la confidenza

La misura separata dice che sul set d'oro gli errori della catena composta sono omissioni più che eccessi: richiamo medio 0,72, precisione media 0,90, tre casi su sei con agenti mancanti e uno con agenti in più. Il compositore resta un suggerimento (D5), ma dichiara quanto è sicuro: `confidenza()` dà alta, media o bassa con regole fisse (messaggio oltre 60 parole senza prova dal diff, silenzio in un messaggio da 20 parole in su, segnale solo debole come `memoria` o `documento`). Il contesto dell'hook lo scrive quando non è alta e chiede di controllare se manca lavoro. Sui sei casi le quattro catene sbagliate escono tutte non alte e una esatta esce bassa (falso allarme): con sei casi è un indizio, non una prova. Un classificatore appreso o un modello su menu chiuso aspettano circa cento casi veri e una card a Jfs.
