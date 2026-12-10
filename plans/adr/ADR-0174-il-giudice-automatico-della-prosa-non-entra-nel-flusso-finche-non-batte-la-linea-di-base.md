# ADR-0174 — Il giudice automatico della prosa non entra nel flusso finché non batte la linea di base

**Stato**: accettata (2026-12-05)
**Data**: 2026-12-05
**Decisione-fonte**: Jfs, 5/12: provare un giudice automatico della qualità della prosa, misurare se migliora e se si applica al repo, con licenze compatibili, e integrarlo nel passaggio unstable, testing, stable; «prima di bocciare, se ci sono dubbi, fammi una prova di testi con la scelta del giudice e il perché»; tarare il giudice con le pratiche della community e misurare il miglioramento di ciascuna. Il coordinatore ha aggiunto: ogni pratica si misura da sola e si tiene solo ciò che migliora, il giudice affianca il voto cieco e non lo sostituisce, se l'accordo è basso si scarta con il motivo scritto.
**Rapporti**: segue [ADR-0089](ADR-0089-un-llm-locale-per-la-prosa-si-misura-prima.md) (un giudice automatico entra come aiuto solo sopra κ 0,60 col DM) e [ADR-0036](ADR-0036-misurare-il-miglioramento-non-lo-stato.md); affianca [ADR-0093](ADR-0093-la-prosa-migliora-se-la-sceglie-il-dm-alla-cieca.md), che resta l'ultima parola sulla prosa; applica [ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md) (tre canali); stesso metro delle misure di [ADR-0170](ADR-0170-i-motori-di-immagini-nuovi-entrano-in-prova-ogni-mese-e-diventano-stable-con-una-card.md); nodo R-168. Gli strumenti e i risultati stanno in `plans/esperimenti/giudice-prosa-2026-12-05/`.

## Contesto

Il repo misura i difetti della prosa e non la sua qualità; la qualità la decide il voto cieco del DM (ADR-0093), che costa tempo a ogni lotto. Un giudice automatico, locale e con licenza aperta, darebbe un secondo parere a costo quasi nullo. Se funzionasse, si metterebbe prima di chiedere il voto al DM; se non funziona, farebbe passare per buono un testo che non lo è.

La verità a cui si misura sono 83 coppie votate alla cieca dal DM: 59 di qualità (`qualita-misurabile-2026-10-22/pipeline/VOTI.json`) e 24 di ritmo (`prosa-cieco/ritmo-2026-11-19`). Il set è rumoroso, perché ogni voto è di una persona sola. `costruisci_set.py` lo ricostruisce identico (sha256 `d97003cd…2dc4ca`).

La linea di base da battere è il modello a tratti con spaCy, che ha già fatto 39 coppie su 59, cioè 0,661 con intervallo di Wilson al 95% [0,534; 0,769]. «Vince il testo più lungo» fa 0,508.

Le pratiche dello standard di fatto sono state provate una alla volta, sullo stesso modello e sullo stesso set: confronto a coppie in due ordini con la media (MT-Bench, arXiv 2306.05685; EQ-Bench Creative Writing v3), probabilità dei token A e B al posto del testo del verdetto (G-Eval), rubrica di sei criteri, esempi calibrati presi da un'altra fonte, voto assoluto da 1 a 10 con valore atteso, ragionamento prima del verdetto con un secondo passo se il testo è troncato. LitBench (arXiv 2507.00769) dà i riferimenti: miglior giudice pronto 73%, reward model addestrati 78% su migliaia di coppie. Con 83 coppie un addestramento non si fa.

## Le misure

Modello: Qwen3-4B-Instruct-2507 Q4_K_M, su CPU, sottoinsieme qualità (59 coppie). Fonte: `risultati/RISULTATI.md`, generato da `tabella.py`.

| Configurazione | Accordo | Wilson 95% | Kappa di Cohen | Coerenza fra ordini |
|---|---|---|---|---|
| diretto | 0,644 | [0,517; 0,754] | 0,286 | 0,458 |
| rubrica | 0,458 | [0,337; 0,583] | −0,124 | 0,424 |
| assoluto | 0,576 | [0,449; 0,694] | 0,150 | 1,000 per costruzione |
| fewshot | 0,492 | [0,368; 0,616] | −0,040 | 0,322 |
| cot (36 coppie, parziale) | 0,542 con 11 pari a mezzo punto | | 0,192 | 0,306 |
| base spaCy | 0,661 | [0,534; 0,769] | | |

Sul ritmo il diretto fa 0,708 [0,508; 0,851] su 24 coppie: l'intervallo è troppo largo per dire altro.

Nessuna configurazione batte la linea di base, e ogni pratica aggiunta al diretto peggiora il 4B. Il bias di posizione è la causa che si vede: la coerenza fra i due ordini sta fra 0,25 e 0,46, e il cot sceglie A l'82% delle volte. `PROVA-DEI-VERDETTI.md` mostra il meccanismo su quattro coppie col ragionamento del giudice: nella coppia giro2-8 la stessa frase è «cliché» in un ordine e «autentica» nell'altro. Il cot ha un limite di 2 ore di corsa, per questo copre 36 coppie e non 59.

Costi: circa 6 secondi a chiamata su 4 CPU per le configurazioni a probabilità, circa 70 secondi per il cot.

Licenze: Qwen3 Apache 2.0, llama-cpp-python MIT, scikit-learn BSD-3, transformers Apache 2.0, bitsandbytes MIT, huggingface_hub Apache 2.0. Nessuna deroga è necessaria, a differenza di FLUX 3 (ADR-0019, ADR-0170).

Il 14B (Qwen3-14B in nf4 su GPU Kaggle, kernel privato `rs-r168-giudice`, configurazioni diretto, rubrica, fewshot, cot, cot5) è stato lanciato alle 11:35 UTC del 5/12 ed era ancora in coda alle 17:17, perché la quota di due sessioni GPU era occupata. Il 9/12 è stato rilanciato con il modello intero sulla GPU (`device_map={"": 0}`): su una T4 `device_map="auto"` ne spostava una parte sulla CPU e il caricamento falliva. La coda GPU di Kaggle contava allora circa 2000 job. La sera del 9/12 il 14B è stato rimandato, per lasciare il posto GPU alla prova di R-169, e si rilancia dopo R-169. Non è misurato. Nella prima versione il cot ha 400 token, e un verdetto non letto vale 0,5, quindi il suo cot andrà forse rifatto con più spazio.

## Decisione

1. **Il giudice LLM locale non entra nel flusso.** Nessun file in `scripts/` e nessun sotto-comando di `dm.py` finché un giudice non supera la linea di base: accordo sopra 0,661 sul sottoinsieme qualità, con il limite basso di Wilson sopra 0,5, e κ di Cohen col DM di almeno 0,60, la soglia che ADR-0089 ha già fissato per un giudice automatico. Il 4B arriva a 0,286.
2. **Il 4B è scartato.** Motivo: accordo massimo 0,644 con Wilson che include 0,5, kappa al massimo 0,286, coerenza fra ordini sotto 0,46. Con un accordo così il suo parere non si distingue da quello di una moneta.
3. **Il 14B resta da misurare, e la sua misura decide se si riapre.** Stesso set, stesso metro, stessi strumenti già pronti: si copiano i jsonl in `risultati/qwen3-14b/` e si rilancia `strumenti/tabella.py`. Il nodo R-168 resta aperto fino a quella misura, con qualunque esito. La misura viene dopo R-169, che ha la precedenza sul posto GPU.
4. **Il giudice, se mai passa, affianca il voto cieco e non lo sostituisce.** ADR-0093 non cambia: il DM vota alla cieca, il giudice dà un secondo numero accanto al suo. Un disaccordo fra i due si mostra al DM, non lo decide la macchina.
5. **Annotazione per `dm.py`.** Se un giudice supera la soglia, l'integrazione futura è `dm.py giudice` (o un sotto-comando della misura della prosa), nel canale unstable di ADR-0099 e non prima. Passa a testing solo dopo una seconda misura su coppie nuove, non usate per tarare, che confermi la soglia. La promozione a stable passa da una card a Jfs, come ogni promozione (ADR-0099, ADR-0158). Finché non succede, nessuna riga di `dm.py` e di `scripts/tools.manifest.json` lo nomina.
6. **Le strade successive, dichiarate senza ottimismo.** Un giudice Claude via API: è il miglior risultato in EQ-Bench, ma ha un costo a chiamata e un'auto-preferenza da dichiarare quando i testi sono scritti da Claude, che è il caso del repo. Un reward model alla LitBench: oggi non ha dati, ne servono centinaia di coppie votate, mentre il set del DM ne ha 83. Nessuna delle due si apre senza che la misura del 14B lo chieda o che il DM voti altre coppie.

## Alternative considerate

- **Tenere il 4B come filtro grossolano.** Scartata: con la coerenza fra ordini sotto 0,46 il filtro sceglie secondo la posizione del testo, e un filtro che scarta a caso fa perdere testi buoni.
- **Aggiungere pratiche finché il numero sale.** Scartata dalla misura: quattro pratiche su cinque hanno peggiorato il diretto, e cercare la combinazione fortunata su 83 coppie è adattarsi al rumore.
- **Addestrare un reward model con i voti del DM.** Scartata per ora: 83 coppie non bastano, il riferimento pubblico ne usa migliaia.
- **Sostituire il voto cieco.** Mai: ADR-0093 dice che la prosa è migliorata solo se la sceglie il DM alla cieca, e i numeri dicono dove guardare.

## Le conseguenze

Quello che si guadagna: il giudice non entra con un numero che non regge, e chi lo riapre trova la prova, il set e gli strumenti già pronti, con il motivo scritto per cui il 4B è fuori. Il flusso del repo non cambia.

Quello che si paga: il lavoro del 4B non serve a niente di diretto; il set di verità è piccolo e rumoroso, e con 59 coppie l'intervallo di Wilson è largo circa 0,24, quindi un giudice migliore del base di pochi punti non si distinguerebbe comunque; il 14B dipende da una coda GPU che non controlliamo, e il suo risultato può arrivare dopo giorni. Il cot del 4B è parziale per un limite di tempo, e il suo 0,542 va letto con quella riserva.

**Da rivedere se**: la misura del 14B supera la soglia del punto 1; oppure il DM vota altre coppie e il set supera le 200, e allora il reward model ha dati.
