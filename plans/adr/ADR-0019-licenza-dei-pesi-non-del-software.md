# ADR-0019 — Per le immagini generate, la licenza sta nei pesi (o nel contratto), non nel software

**Stato**: accettata
**Data**: 2026-08-15
**Decisione-fonte**: domanda del DM del 2026-08-15, *«c'è un tool per la
generazione di immagini open source di qualità professionale che possa essere
automatizzato?»*, e la verifica delle licenze che ne è seguita
(`plans/RICERCA-TOOL-ESTERNI-DM-2026-08.md` §3-ter).

## Contesto

Il repo ha già le regole su **cosa** si può chiedere a un generatore: ADR-0005
(confini IP) e ADR-0015 §5 vietano di nominare illustratori viventi e di usare
tavole altrui come style reference. Quelle regole coprono il **prompt**.

Non coprivano il pezzo che nel 2026 conta di più, ed è controintuitivo: **il
software di generazione e i pesi del modello hanno licenze diverse**, e quella che
decide cosa si può fare delle immagini è la seconda.

ComfyUI è GPL-3.0 e non pone limiti su ciò che produce. Ma i pesi:

- **FLUX.1 [dev]** gira sotto *BFL Non-Commercial License v2.0*, che vieta l'uso
  *«non commerciale»* definito in modo largo: esclude ogni uso «direttamente o
  indirettamente connesso ad attività commerciali». Un modulo che un giorno
  potrebbe finire su una piattaforma di vendita **non può** contenere immagini
  fatte con quei pesi;
- **FLUX.1 [schnell]** è **Apache 2.0**: nessuna restrizione d'uso;
- **SDXL** è *OpenRAIL++-M*: uso commerciale ammesso, con restrizioni d'uso
  (use-based) che non toccano il materiale da gioco.

Il rischio concreto: si generano dieci ritratti col modello più bello, si
impaginano, e **un anno dopo**, quando il DM decide di pubblicare, bisogna
rifare tutto perché nessuno ha annotato con cosa erano stati fatti.

## Decisione

### 1. Il modello si sceglie per licenza, poi per qualità

| Pesi | Licenza | Uso nel repo |
|---|---|---|
| **SDXL** | OpenRAIL++-M — commerciale ammesso | ✅ **default**: ecosistema ControlNet/LoRA maturo, gira su 8 GB |
| **FLUX.1 [schnell]** | **Apache 2.0** | ✅ quando serve testo leggibile in-immagine o la garanzia più solida |
| **FLUX.1 [dev]** | Non-Commercial v2.0 | ❌ **vietato** su qualsiasi asset destinato a un artefatto del repo |
| **FLUX 3 Image Klein** | FLUX Kommunity License v1.0 — commerciale solo sotto 5 milioni di dollari di ricavi | 🟡 **deroga** del 2026-12-04 per i riquadri (§1-bis), estesa il 2026-12-05 ad ambienti e personaggi (§1-ter) |

La riga da tenere: **se un asset entra in un artefatto versionato, i suoi pesi
devono permettere l'uso commerciale**, indipendentemente dal fatto che oggi il
repo non venda niente. La decisione sul commerciale non è presa (ADR-0005), e
proprio per questo non va **preclusa** da una scelta tecnica fatta oggi.

### 1-bis. Deroga per FLUX 3 Image Klein (2026-12-04)

**Contesto.** Il posizionamento esatto degli oggetti (mercato al centro, fiume a
destra, otto cavalieri sull'anello) non si ottiene con la prosa: lo mostrano le
prove di R-050, dodici fogli letti alla cieca. L'unica via ufficiale con un
riquadro per ogni oggetto è FLUX 3 Image Klein, che accetta nel prompt una
tabella di elementi con `bbox` `[y_min, x_min, y_max, x_max]` su una griglia
0-1000. I suoi pesi sono sotto la *FLUX Kommunity License v1.0*: uso commerciale
delle immagini solo per chi ha ricavi lordi annualizzati sotto 5 milioni di
dollari. Non rispetta la riga del §1, che chiede pesi senza limite di ricavi.

**Decisione.** Jfs (messaggio del 2026-12-04 05:21 UTC): *«provalo tanto non
faremo mai 5 milioni di ricavi quindi vai in deroga alla adr in questo caso grazie»*.
La deroga vale **solo** per FLUX 3 Image Klein e solo per i pesi, non per il
resto del §1: FLUX.1 [dev] resta vietato. Il progetto resta «Qualifying User»
della licenza finché i ricavi di Jfs e degli affiliati restano sotto la soglia.

**Obblighi che la licenza porta, e che il repo accetta:**

1. **Provenienza**: ogni immagine fatta con questi pesi ha la riga del §2 con
   modello `FLUX 3 Image Klein`, licenza `FLUX Kommunity License v1.0 (deroga ADR-0019 §1-bis)`.
2. **Filtri**: la licenza chiede di non togliere né aggirare i filtri di
   contenuto del modello. Nessuno script del repo li disattiva.
3. **Dichiarazione AI**: dove un'immagine esce dal repo (booklet, handout,
   PDF) resta dichiarata come generata da IA, come già chiede `rumblingstone-edizione`.
4. **Niente ridistribuzione dei pesi** nel repo, e niente addestramento di altri
   modelli sulle sue uscite (la licenza lo tratta come Derivative).
5. **Soglia**: se i ricavi di Jfs e degli affiliati si avvicinano a 5 milioni, o
   se un'edizione a pagamento esce con immagini così fatte, la deroga si riapre
   (gate d'uscita di `rumblingstone-edizione`).

**Conseguenze.** Più facile: il posizionamento per riquadri entra nella cassetta
degli attrezzi. Più difficile: un'immagine di questo modello non entra in un
prodotto di un terzo che non sia a sua volta sotto soglia, e il giorno in cui
Jfs vendesse oltre la soglia le immagini vanno rifatte o la licenza comprata
(bfl.ai/licensing). I pesi si scaricano da un mirror aperto
(`ml-resources/flux-3-image-klein-comfy`, stessi sha256) perché il repo
ufficiale chiede l'accettazione con un account.

### 1-ter. La deroga copre le ricette standard di ambienti e personaggi (2026-12-05)

**Contesto.** Il §1-bis dava la deroga per i riquadri. Le prove di R-050 hanno poi mostrato che FLUX 3 con prosa v5 e riquadri è la combinazione che ha ridotto di più la distanza da Gemini, e Jfs vuole farne due ricette standard e automatiche, una per i personaggi e una per gli ambienti (la Ruota, il Drappo).

**Decisione.** Jfs (messaggio del 2026-12-05 06:38 UTC, cmsg_019sykApdKEBBe8D8NJyiFEGGxkuPyDjjEm15kaoMUoyn8): *«[…] diventino standard per la generazione di immagini in maniera automatica utilizzabili con flux 3 in deroga alla limitazione sotto i 5 milioni di profitto che con questo progetto non riuscirò mai a farli»*. La deroga del §1-bis vale quindi per **qualunque immagine fatta con FLUX 3 Image Klein per questo progetto**, personaggi compresi, con gli stessi cinque obblighi e la stessa soglia. Resta **solo** per FLUX 3 Image Klein: un motore nuovo non la eredita, e per ciascuno decide Jfs su card ([ADR-0170](ADR-0170-i-motori-di-immagini-nuovi-entrano-in-prova-ogni-mese-e-diventano-stable-con-una-card.md)).

**Limiti che restano.** I personaggi della campagna non si generano senza il sì di Jfs sul singolo soggetto; i ritratti del Drappo di Tarsilia sono pregenerati di un modulo stand-alone e seguono la regola del modulo. Per i volti la misura usa YuNet (MIT) e SFace (Apache-2.0), che hanno licenza commerciale.

**Conseguenze.** Un'edizione a pagamento con immagini FLUX 3 riapre la deroga, come al punto 5 del §1-bis. Le ricette entrano nel repo come workflow ComfyUI versionati, con pesi, sha256 e licenza nel registro delle prove.

### 2. Ogni immagine generata porta la sua riga di provenienza

In `<cartella>/PROVENIENZA.txt`, una riga per file:

```
<file> · <modello e versione> · <licenza dei pesi> · seed <n> · <data> · <chi>
```

Senza quella riga l'immagine **non si committa**. Non è burocrazia: è l'unica
cosa che rende la scelta reversibile fra un anno.

### 2-bis. Se l'immagine viene da un SERVIZIO, non da pesi locali

Il §1 ragiona sui **pesi**, perché il caso previsto era ComfyUI in locale. Le venti
immagini del Drappo sono arrivate invece da **Gemini**, e lì di pesi non ce ne sono:
vale il **contratto di servizio**, che è una cosa diversa e cambia due volte.

| | Pesi locali | Servizio |
|---|---|---|
| **Cosa governa** | la licenza dei pesi | i termini del servizio, che **cambiano nel tempo** |
| **Riproducibilità** | seed → identica | **nessun seed esposto**: l'immagine è irripetibile |
| **Provenienza** | la scrivi tu | **firmata C2PA** dal servizio, e verificabile |

Le due regole che ne discendono, e che valgono da qui in avanti:

1. **Con un servizio, il master È l'artefatto.** Senza seed non si rigenera: i PNG
   originali vanno versionati e trattati come **sorgente**, non come output. È
   l'unica eccezione consapevole ad ADR-0003 in tutto il repo.
2. **I termini si rileggono prima di pubblicare, non una volta per sempre.** Al
   2026-08-15 Google non rivendica la proprietà del generato e ne consente l'uso
   commerciale nel rispetto delle policy, ma è una clausola contrattuale, non una
   licenza perpetua come Apache o OFL, e nessuno garantisce che sia identica fra un
   anno.

⚠️ **E un fatto che non è una restrizione ma va saputo**: un'immagine puramente
generata con ogni probabilità **non è tutelabile da copyright**. Si può usare e
anche vendere; non si può impedire ad altri di riusarla. Per un modulo amatoriale
non cambia niente; per un'edizione a pagamento è una cosa da sapere prima.

### 3. Le immagini di terzi restano sotto ADR-0005

Questo ADR aggiunge una regola sui **pesi**; non allenta niente su ciò che si può
chiedere. Il divieto di nominare illustratori viventi e di usare immagini altrui
come reference resta identico.

### 4. Chi genera, degrada pulito

Uno script che pilota un generatore **non deve fallire a metà** se il generatore
non c'è: dice quale binario manca, come si installa, ed esce con codice pulito. I
segnaposto vettoriali esistenti restano validi come artefatto consegnabile.

## Conseguenze

- Più facile: la scelta del modello smette di essere una questione di gusto e
  diventa una riga di tabella. E un asset generato oggi è ancora utilizzabile il
  giorno in cui si decidesse di pubblicare.
- Più difficile / rinunce: **si rinuncia al modello con la resa migliore**
  (FLUX.1 [dev]) per una ragione che oggi è ipotetica. **Accettato**: rifare dieci
  immagini costa più che accettare una resa leggermente inferiore adesso.
- Da rivisitare: **quando esce una licenza nuova**, o se il DM decide
  definitivamente per l'uso non commerciale, nel qual caso il §1 si allarga.

## Copertura

- `skills/rumblingstone-art-direction/SKILL.md` §7: il ciclo, con la provenienza
  come ultimo passo
- [`docs/how-to/GUIDA-IMMAGINI.md`](../../docs/how-to/GUIDA-IMMAGINI.md) §1: la
  tabella dei generatori, con la colonna licenza
- [ADR-0015](ADR-0015-standard-prompt-immagine.md): cosa si può chiedere
- [ADR-0005](ADR-0005-confini-ip-uso-non-commerciale.md): il perimetro IP generale
