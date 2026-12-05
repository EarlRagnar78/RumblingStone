# ADR-0170 — I motori di immagini nuovi entrano in prova ogni mese e diventano stable con una card

**Stato**: accettata (2026-12-05)
**Data**: 2026-12-05
**Decisione-fonte**: Jfs, 5/12 06:44 UTC (cmsg_019sykApdKEBBe8D8NJyiFEGNJXne2fLG68VMcAKGum1dC): *«ogni mese si cerca se ci sono motori migliori di FLUX 3 usabili su Kaggle»*; il motore nuovo va in testing con le stesse tecniche e, se riduce la distanza da Gemini senza errori dopo un periodo, passa a stable al posto di FLUX 3.
**Rapporti**: applica [ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md) (tre canali) ai motori di immagini; usa il controllo settimanale e il registro di [ADR-0167](ADR-0167-i-motori-gpu-gratuiti-si-orchestrano-con-uno-scheduler-piccolo-e-nostro.md); la licenza dei pesi resta quella di [ADR-0019](ADR-0019-licenza-dei-pesi-non-del-software.md); nodo R-050.

## Contesto

Le immagini del repo escono oggi da FLUX 3 Image Klein su Kaggle, in deroga ADR-0019 §1-bis e §1-ter. La scelta è del 4/12 e si è basata su dodici fogli letti alla cieca, non su un confronto con tutti i motori in giro. I modelli aperti escono ogni poche settimane, e nessuno li guarda: il giorno in cui ne esce uno che sta più vicino alle immagini Gemini, o con pesi che non chiedono deroghe, lo si scopre per caso.

Esiste già tutto quello che serve per fare il confronto senza inventare niente: la misura della distanza da Gemini (DINOv2 su patch e CLS, identità del volto per i ritratti), i semi fissi, lo spread fra semi come soglia del rumore, il registro dei lanci su Kaggle e la routine del lunedì.

## Decisione

1. **Una ricerca al mese**, il primo lunedì, dentro `controllo-settimanale` della routine del lunedì (#627). Cerca modelli text-to-image con pesi aperti, nuovi o aggiornati dall'ultima ricerca, e li scrive nella issue «Stato del piano». Propone, non lancia: la regola 6 di ADR-0167 vale anche qui.
2. **Chi può candidarsi.** Pesi scaricabili senza carta di credito e senza account a pagamento; licenza che passa ADR-0019 §1 (uso commerciale senza soglia) oppure una deroga scritta da Jfs su card; gira su una T4 di Kaggle (16 GB, in int8, fp8 o simili) o su ZeroGPU entro la durata massima per chiamata.
3. **Testing.** Il candidato passa dallo stesso banco di FLUX 3: stesse didascalie v5, stessi sei semi, stesse ricette standard (personaggi e ambienti), stessa misura. Entra in testing se la mediana della distanza da Gemini sale oltre lo spread fra semi, sia sugli ambienti (la Ruota, il Drappo) sia sui ritratti, e se il giudice non conta oggetti mancanti o sbagliati in più di FLUX 3. Se vince solo su una delle due famiglie, resta in unstable e la ricerca del mese dopo lo riprova.
4. **Stable.** Come ADR-0099: almeno 14 giorni e tre corse complete del banco con semi diversi, nessuna in errore per colpa del motore (la quota esaurita non conta), e in ciascuna il vantaggio sopra lo spread. Il passaggio **non è automatico**: la issue mette in tavola la tabella prima/dopo con fonte, licenza e rischi, e Jfs decide su card. Se è sì, il motore diventa il riferimento delle ricette e FLUX 3 scende a testing, con la possibilità di tornare il giorno stesso (ADR-0099, punto 4).
5. **Le ricette sono dati, non codice del motore.** Un candidato riusa le stesse didascalie, i riquadri e i semi; cambiano solo il workflow ComfyUI e i pesi, entrambi con sha256 e licenza fissati nel registro. Un motore che chiede di cambiare la prosa o i riquadri non è confrontabile: si misura a parte e non entra in testing.
6. **Riuso.** Registro delle prove e `kaggle_attesa.py` per l'attesa dei kernel; nessun codice nuovo oltre alla riga della ricerca mensile.

## Alternative considerate

- **Promozione automatica a stable.** Scartata: cambia il motore di tutte le immagini e può cambiare la licenza dei pesi. Le promozioni a stable passano da una card (ADR-0099, ADR-0158).
- **Ricerca continua con un feed.** Più rumore che segnale: i candidati veri sono pochi al mese, e un lunedì al mese basta.
- **Giudicare i candidati a occhio.** Il confronto cieco di Jfs resta l'ultima parola sulla resa, ma da solo non scala a ogni modello nuovo. La misura filtra, il cieco conferma.

## Le conseguenze

Quello che si guadagna: il motore delle immagini non è più una scelta del 4/12 che invecchia, e un modello migliore o con licenza più larga entra con una misura e una card, non per sentito dire.

Quello che si paga: una corsa del banco per ogni candidato, cioè qualche ora di T4 su una quota gratuita e, nei giorni di coda lunga, ore di attesa. Lo spread fra semi è 0,01-0,02 sulla patch DINOv2: un vantaggio più piccolo non si vede, e un candidato che migliora poco resta fuori anche se lo meriterebbe. Un motore nuovo può anche migliorare la distanza da Gemini peggiorando altro (dita, testo nelle immagini) che la misura non vede: per questo il giudice conta gli oggetti e la card porta anche i fogli.

**Da rivedere se**: dopo sei ricerche mensili nessun candidato è mai entrato in testing (la ricerca costa più di quanto rende), o se un motore stable cambia licenza.

## Addendum del 5/12: il flusso fp16 per le T4, da riscrivere e non da copiare

Decisione-fonte: Jfs, 5/12 10:52 (cmsg_019sykApdKEBBe8D8NJyiFEGJ5kF8VKH3McAKPZsJDrHy6); ordine del coordinatore delle 10:53 UTC.

**Contesto.** Su una T4 (sm75, niente bf16 nativo) FLUX 3 Klein in fp16 puro dà un'immagine nera: il flusso residuo del testo esce da 65504 (primo overflow: uscita di `context_embedder`, 114.919). Fonti: diffusers#15398, black-forest-labs/flux-3-image-klein#12, ricetta `rescale_residual` (S = 1024) della PR 17385 di Unsloth e PR 17223 per l'attenzione fp16. Non esistono, a quanto trovato il 5/12, pesi fp16 «per T4» né un nodo ComfyUI equivalente. Le patch di Unsloth stanno sotto `studio/backend/core/inference/`. Il README del repo dichiara pacchetto base Apache 2.0 e componenti opzionali come Studio AGPL-3.0; le intestazioni dei singoli file non sono state lette, quindi si assume AGPL.

**Decisione.**
1. Nessuna riga copiata da `studio/`. Si riscrive dalla matematica, con la fonte nel docstring: residuo conservato come x/S, ogni ramo divide il suo contributo per S (il 1/S è piegato nei pesi di ingresso e di uscita, così nemmeno il prodotto della proiezione esce da fp16), eps delle norme RMS divisa per S². È esatta perché le proiezioni non hanno bias e le norme sono invarianti di scala.
2. Modulo `plans/esperimenti/fp16-flux3-2026-12-05/rescale_residuo.py` e test `scripts/tests/test_rescale_residuo_fp16.py`: su un blocco piccolo l'fp16 ingenuo va in overflow, quello riscalato resta finito e dista dal fp32 meno di 0,05.
3. Prova su FLUX 3 vero in F3K5, braccio «dtype»: int8 (0,665), bf16 diviso su due T4, fp16 riscalato. Si adotta solo se riduce tempo o distanza da Gemini oltre lo spread fra semi.
4. L'attenzione fp16 (PR 17223) non è ancora scritta: si aggiunge in F3K5 con lo stesso criterio.

**Quello che si paga.** Un hook nostro da mantenere e un test su un blocco giocattolo che non prova il modello vero. Si evita un obbligo AGPL sul repo; resta non verificato che una riscrittura dalla stessa formula non somigli troppo all'originale (la formula non è proteggibile, il codice sì, e qui non c'è copia). Il guadagno atteso è di tempo, non di qualità: i 34-38 s per 1024² dichiarati da Unsloth non sono misurati da noi.
