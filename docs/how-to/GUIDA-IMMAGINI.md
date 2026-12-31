# Guida completa — generare le immagini della campagna

> Forma: **guida pratica** ([Diátaxis](../../plans/adr/ADR-0123-la-documentazione-segue-diataxis.md)).

> **Cosa copre**: dal «mi servirebbe un'illustrazione di questa scena» fino
> all'immagine incorporata nel booklet. Quale generatore usare per cosa, come
> si scrive un prompt che funziona davvero, come si prepara l'intero arco in
> un comando, dove salvare i risultati e come agganciarli, e cosa fare quando
> il modello sbaglia.
>
> **Regole dietro**: [ADR-0015](../../plans/adr/ADR-0015-standard-prompt-immagine.md)
> (standard dei prompt) · [ADR-0005](../../plans/adr/ADR-0005-confini-ip-uso-non-commerciale.md)
> (confini IP) · [ADR-0013 §3](../../plans/adr/ADR-0013-standard-generazione-booklet-sessioni.md)
> (spoiler). Le **mappe tattiche** non stanno qui: sono
> [GUIDA-MAPPE](GUIDA-MAPPE.md) (questa guida copre le immagini *d'atmosfera*).

---

## 0. TL;DR

```bash
# 1. prepara le schede-prompt di tutto l'arco (estrae le scene dai master)
python3 scripts/dm.py prompts "07_il Portale Della Forgia Eterna"

# 2. apri il file generato, scrivi i prompt nelle schede che ti servono
#    07_.../Immagini/PROMPT-IMMAGINI-07ILP.md

# 3. genera: PRIMA la scena-madre, poi le altre agganciate ad essa
# 4. salva in <arco>/Immagini/, registra nell'atlante asset, e usa
```

---

## 1. Quale generatore, per cosa

Nessuno è «il migliore»: cambiano per come reagiscono al prompt.

| Generatore | Va forte su | Debolezze | Come parlargli |
|---|---|---|---|
| **Nano Banana 2 / Gemini** | scene complesse con molti elementi; **ritocchi a parole** («stessa immagine ma il verde più freddo») | a volte addolcisce i toni cupi | regge **prompt lunghi**: incollalo tutto, comprese le note di scala |
| **ChatGPT / GPT Image** | oggetti singoli, carte, artefatti, ritratti puliti | tende a **scrivere testo** dove non serve; prompt lunghi lo confondono | accorcia: togli le note tecniche finali, aggiungi sempre *«no text anywhere in the image»* |
| **ComfyUI locale** ([setup](../../scripts/comfyui-local/README.md)) | partire da una **mappa già renderizzata** e «dipingerla»; controllo totale, nessun costo per immagine | serve una GPU; curva di apprendimento | vedi `hero-map-comfyui.md` nella skill mapmaking |

**Regola pratica**: scene → Gemini · oggetti e carte → GPT Image · hero map da
una mappa esistente → ComfyUI.

### 1.1 ⚖️ Se generi in locale, la licenza sta nei **pesi**, non nel software

È il punto dove si sbaglia più facilmente, e l'errore si scopre un anno dopo.
ComfyUI è GPL-3.0 e non limita ciò che produce; **i pesi del modello sì**
([ADR-0019](../../plans/adr/ADR-0019-licenza-dei-pesi-non-del-software.md)):

| Pesi | Licenza | Uso qui |
|---|---|---|
| **SDXL** | OpenRAIL++-M — commerciale ammesso | ✅ **default**: ControlNet e LoRA più maturi, gira su 8 GB di VRAM |
| **FLUX.1 [schnell]** | **Apache 2.0** | ✅ se serve testo leggibile in-immagine o la garanzia più solida |
| **FLUX.1 [dev]** | Non-Commercial v2.0 | ❌ **vietato**: la licenza esclude anche l'uso «indirettamente connesso ad attività commerciali» |

E ogni immagine generata porta la sua riga in `PROVENIENZA.txt`: **file · modello
· licenza · seed · data**. Senza quella riga non si committa — è l'unica cosa che
rende la scelta reversibile fra un anno.

### 1.2 Generare una **serie** invece di dieci immagini sciolte

Dalla GUI si producono immagini; **una serie ripetibile no**. Fra un anno, con due
tavole da rifare, non si sa più né il prompt esatto né il seed:

```bash
python3 scripts/comfyui_batch.py --lista      # cosa manca, senza toccare niente
python3 scripts/comfyui_batch.py --dry-run    # i prompt composti, senza rete
python3 scripts/comfyui_batch.py              # genera i mancanti
```

`comfyui_batch.py` legge i prompt **dal markdown** (che resta il master), compone
look comune e ancora storica, fissa i seed, POSTa i workflow all'API locale di
ComfyUI e scrive le righe di `PROVENIENZA.txt`. Rifiuta i pesi non commerciali da
solo. Vuole prompt **annotati**: il formato è una riga di commento HTML, e
l'esemplare compilato è
`10-stand-alone/Il-Drappo-di-Tarsilia/ALLEGATI/immagini/` (prompt + `README.md` con la
procedura completa, gate di rifiuto incluso).

### 1.2-bis Quello che si butta, e perché

`PROVENIENZA.txt` registra **la scelta**. Ma il lavoro vero dell'art director non
è scegliere: è **buttare** — e quel giudizio, finché non lo si scrive, non lascia
traccia. Fra un anno, chi rifà la serie ripercorre gli stessi vicoli ciechi uno
per uno, perché nessuno gli ha detto che li avevi già percorsi.

Da qui `SCARTI.txt`, accanto al primo e con la stessa forma:

```
<id> · seed <n> · reroll <k> · <motivo>
```

Il motivo è **testo libero e obbligatorio**. Un reroll senza motivo **non parte**:

```bash
python3 scripts/comfyui_batch.py --solo ritratto-vanna --reroll 1 --forza \
    --motivo «tre dita alla mano sinistra, e la posa non regge l'inquadratura»
```

Senza `--motivo` lo script esce **2**, prima di leggere, scrivere o chiamare la
rete: un rifiuto che non si sa spiegare non deve nemmeno cominciare. E scrivere
«brutta» non serve a nessuno — serve la frase che l'anno prossimo ti risparmia
il tentativo.

> Il **gate di rifiuto** — quando un'immagine si butta invece di tenerla perché
> «è già venuta» — sta in `skills/rumblingstone-art-direction/SKILL.md` §6, e si
> applica **il giorno dopo**, non subito dopo quaranta generazioni.

### 1.3 Prima di generare: la direzione artistica

Se stai per fare **più di un'immagine** che devono stare insieme (una serie di
ritratti, le tavole di un modulo), i venti minuti meglio spesi non sono sul
prompt: sono sulle sei leve della skill
[`rumblingstone-art-direction`](../../skills/rumblingstone-art-direction/SKILL.md)
— ancora storica, schede-personaggio, lock di seed e luce, e soprattutto il
**gate di rifiuto**, cioè quando un'immagine si butta invece di tenerla perché
«è già venuta».

---

## 2. Come si scrive un prompt che funziona

### 2.1 La struttura: due paragrafi, sempre

1. **La scena**: cosa si vede, in prosa concreta;
2. **La direzione artistica**: resa, luce, palette, mood, composizione.

In **inglese** (i modelli lo seguono meglio); note e commenti in italiano.

### 2.2 Un esempio smontato

Dal prompt della soglia di Terros, pezzo per pezzo — e *perché* ogni pezzo c'è:

| Frammento | A cosa serve |
|---|---|
| *«a chamber as wide as a market square»* | **scala per paragone**: il modello non sa cosa siano «60 m», ma sa quanto è grande una piazza |
| *«three small silhouettes stand at the near edge for scale, backs to the viewer»* | **figure di scala**: senza, il modello disegna una stanzetta |
| *«beyond the slab's rim there is no floor at all — only void»* | **cosa è sbagliato** nel posto: è il dettaglio che rende memorabile una scena |
| *«geodes drift past like fish too large for the lantern they circle»* | una similitudine concreta batte tre aggettivi |
| *«it does not move. It does not breathe.»* | dice al modello cosa **non** fare: qui serve ambiguità, non un mostro |
| *«lighting from two sources only: …»* | vincolare le sorgenti di luce è ciò che rende le immagini di un arco **coerenti** |

### 2.3 I tre trucchi che hanno fatto la differenza

1. **Scala per paragone, mai metrature.** «Larga quanto la sala di una
   locanda» funziona; «Ø 60 m» no. (È la stessa regola dei read-aloud,
   ADR-0014: descrivi da avventuriero, non da architetto.)
2. **La posa racconta il carattere.** Per Durik non ho chiesto «un cane
   guardiano»: ho chiesto che si mettesse **di traverso fra qualcuno e il
   pericolo**, *prima ancora di guardarsi intorno*. Il canone («Protegge
   Hella») entra nell'immagine come **gesto**, non come didascalia.
3. **Dì cosa NON è.** «Non è un costrutto: è QUALCUNO», «niente piastre,
   niente ingranaggi, niente giunti». I negativi dentro la prosa pesano più
   della lista `Da evitare`.

### 2.4 La lista dei negativi

Sempre presente, sempre almeno: `text, letters, watermark, signature,
modern objects, cartoon`. Poi i negativi **specifici della scena** (per
Durik: `golem, robot, mechanical joints, collar, snarling, cute cartoon dog`).

### 2.5 Formati

| Uso | Aspect ratio |
|---|---|
| splash / apertura di scena | **16:9** |
| handout, carta artefatto | **3:4** |
| token, ritratto PNG | **1:1** |
| copertina booklet | **2:3** o 3:4 |

---

## 3. Preparare un arco intero

```bash
python3 scripts/dm.py prompts "<cartella dell'arco>"          # genera/aggiorna le schede
python3 scripts/dm.py prompts "<cartella dell'arco>" --list   # solo l'elenco delle scene
```

Lo script estrae **tutti i read-aloud** dei master (ARC-07: 46 scene), ne
ricava fonte, sezione ed estratto, censisce le immagini già presenti, e
scrive una **scheda per scena** in `<arco>/Immagini/PROMPT-IMMAGINI-<TAG>.md`.
I prompt li scrivi tu (o li chiedi a un agente: *«compila la scheda 14»*).

**Rigenerare non ti fa perdere niente**: le schede già scritte restano dove
sono, quelle che hai aggiunto a mano (artefatti, ritratti — scene senza
read-aloud) vengono riportate in coda, e a parità di contenuto il file esce
identico byte per byte.

### 3.1 La bibbia visiva e la scena-madre (il pezzo che rende un set)

In testa al file c'è la **bibbia visiva** dell'arco: palette, sorgenti di
luce, resa. Compilala una volta.

Poi scegli la **scena-madre** — l'ambiente più rappresentativo — e:

1. genera **quella per prima**, iterando finché non è giusta;
2. per tutte le altre, aggiungi al prompt:
   *«same world, same palette and lighting as the previous image»*;
3. nelle schede, annota a quale scena si agganciano.

Per ARC-07 la scena-madre è la **soglia della camera di Terros** (scheda 10):
fissa mithral + verde smeraldo + nero-violetto, e le due sole sorgenti di luce.

### 3.2 Chi può vedere cosa

Ogni scheda ha il campo **Destinatario**:

- **`pg`**, mostrabile ai giocatori: ritrae qualcosa che hanno già vissuto,
  o è deliberatamente ambiguo (la soglia di Terros è `pg` perché il guardiano
  sembra ancora solo roccia);
- **`dm`**, spoiler: non esce prima del suo momento (il ritorno di Durik).

Un'immagine mostrata troppo presto brucia una scena esattamente come un
titolo rivelatore: vale la stessa disciplina degli handout (ADR-0013 §3).

---

## 4. Cosa fare del risultato

### 4.1 Dove va e come si chiama

```
<arco>/Immagini/<scena-descrittiva>.webp        # o .png
```

Nomi **descrittivi**, non `image_final_2.png`: seguono lo stile di quelli già
in repo (`camera-nodo-terra.webp`, `ilCuoreDiMoradin.png`).

### 4.2 Alleggerire prima di committare

I generatori sfornano PNG enormi. Due strade:

```bash
# ridimensiona (Pillow) — 1600px di lato lungo è più che sufficiente per stampa A4
python3 -c "from PIL import Image; im=Image.open('in.png'); im.thumbnail((1600,1600), Image.LANCZOS); im.save('out.png', optimize=True)"

# oppure converti in webp (batch, ImageMagick)
bash converters/Image-to-webp/conver_webp_new.sh <cartella>
```

> Nota: nei **booklet** ci pensa il builder — un'immagine oltre 600 KB viene
> ricompressa in JPEG a 1400px **solo per l'embed** (nel repo resta
> l'originale). Ma un PNG da 12 MB nel repo resta 12 MB per sempre: ridimensiona.

### 4.2-bis La copia dice ancora di essere generata

I master di Gemini e di ChatGPT portano un manifesto C2PA firmato: dichiara che
l'immagine è fatta da un modello. La copia leggera di `web/` lo perde quando
viene ricompressa, quindi `build_image_derivatives.py` riscrive la dichiarazione
nella copia col campo standard IPTC `DigitalSourceType` (ADR-0132). I pixel non
cambiano.

```bash
python3 scripts/provenienza_immagini.py            # quante copie la dichiarano
python3 scripts/provenienza_immagini.py --scrivi   # la mette dove manca
python3 scripts/provenienza_immagini.py --check    # il cancello dei test
```

Il termine viene dal manifesto firmato del master. Se il manifesto non ne dà
uno, o non c'è, vale un marcatore scritto a mano nella riga di quel file in
`PROVENIENZA.txt`, nella stessa cartella del master:

```text
il-drappo.png · … · sorgente digitale IPTC: compositeWithTrainedAlgorithmicMedia · …
```

La riga deve cominciare col nome del file seguito da ` · `. I termini accettati
sono `trainedAlgorithmicMedia` (generata da un modello) e
`compositeWithTrainedAlgorithmicMedia` (composta con parti generate), uno solo
per riga. La prosa della riga non conta, e un manifesto che dà un termine
prevale sul marcatore. Senza l'uno né l'altro la copia resta senza etichetta:
lo strumento non indovina.

### 4.3 Agganciarla dove serve

| Dove | Come |
|---|---|
| **Atlante asset dell'arco** | aggiungi la riga in `ARC*-ATLANTE-ASSET.md`: file · scena/parte · **quando mostrarla** |
| **Copertina di un booklet** | campo `"cover_image"` nel manifest ([GUIDA-BOOKLET-E-PDF §3](GUIDA-BOOKLET-E-PDF.md)) |
| **Dentro un capitolo o un handout** | `![Didascalia](percorso/relativo/immagine.png)` nel markdown — il builder la incorpora da sé |
| **La scheda del prompt** | segna lo stato ✅ e il nome del file generato: così sai cos'è già fatto |

Esempio reale di handout con immagine:
`09_…/homebrew/HANDOUT-MAPPA-CHANNATHGATE.hb.md`.

---

## 5. Se il risultato non va

| Sintomo | Perché e cosa fare |
|---|---|
| **Scrive testo / rune illeggibili** | tipico di GPT Image → aggiungi *«no text anywhere in the image»* e metti `text, letters` nei negativi |
| **Le immagini non sembrano un set** | non hai agganciato alla scena-madre → rigenera con *«same world, same palette and lighting as the previous image»*, e vincola le sorgenti di luce nel prompt |
| **La stanza sembra piccola** | mancano i riferimenti di scala → aggiungi il paragone («grande come una piazza») **e** figure umane di spalle in primo piano |
| **Il soggetto «posa» invece di agire** | descrivi il **gesto** e il suo motivo, non l'aspetto: «si mette fra X e Y prima ancora di guardarsi intorno» |
| **Anatomia sbagliata** (creature) | dì di che *tipo* è («legge come un levriero che corre: petto profondo, gambe lunghe») e come sono fatti i materiali («il mithral segue le linee dei tendini») |
| **Troppo colorato / da videogioco** | vincola la palette a 3 colori e chiedi *«muted palette, painterly, visible brushwork»* |
| **Il modello mette un mostro dove serviva ambiguità** | scrivilo esplicito: *«it does not move, it does not breathe»* + negativo `creature clearly alive` |
| **Immagine bella ma inutilizzabile in stampa** | rigenerala nel formato giusto (§2.5): un 16:9 non entra in una carta 3:4 |

---

## 6. Checklist prima di mostrare o committare

- [ ] **Spoiler**: la scheda dice `pg`? Se dice `dm`, è il suo momento?
- [ ] **IP** (ADR-0005): nessun nome di artista vivente nel prompt, nessuna
      immagine altrui usata come reference
- [ ] Nome file descrittivo, in `<arco>/Immagini/`
- [ ] Ridimensionata (≤ ~2 MB) prima del commit
- [ ] Riga aggiunta all'**atlante asset** con «quando mostrarla»
- [ ] Scheda del prompt aggiornata a ✅ col nome del file
- [ ] Immagine adottata: la sua voce in
      [`PROMPT-ADOTTATI.md`](../../campaign/ai-media-prompts/PROMPT-ADOTTATI.md)
      (prompt veri, modifiche in ordine; se manca, «prompt non conservato»)
- [ ] Se va in un booklet: rigenerato con `dm.py booklet <manifest>`

---

## 7. Dove sta il resto

| Cosa | Dove |
|---|---|
| Lo standard dei prompt (anatomia, bibbia visiva, spoiler) | [ADR-0015](../../plans/adr/ADR-0015-standard-prompt-immagine.md) |
| **Il mestiere**: coerenza di un set, schede-personaggio, lock, gate di rifiuto | [`rumblingstone-art-direction`](../../skills/rumblingstone-art-direction/SKILL.md) |
| **Quale modello si può usare** e cosa si registra | [ADR-0019](../../plans/adr/ADR-0019-licenza-dei-pesi-non-del-software.md) |
| Esemplare compilato (46 scene, 3 prompt scritti) | `07_il Portale Della Forgia Eterna/Immagini/PROMPT-IMMAGINI-07ILP.md` |
| Vocabolario di stile e confini IP | `skills/rumblingstone-mapmaking/references/stile-illustrazione-handout.md` |
| Hero map da una mappa renderizzata (GPU) | `skills/rumblingstone-mapmaking/references/hero-map-comfyui.md` · [`scripts/comfyui-local/README.md`](../../scripts/comfyui-local/README.md) |
| Mappe tattiche (tutt'altro flusso) | [GUIDA-MAPPE](GUIDA-MAPPE.md) |
| Incorporare le immagini nei booklet | [GUIDA-BOOKLET-E-PDF](GUIDA-BOOKLET-E-PDF.md) |
| Cosa si può condividere | [GUIDA-CONDIVISIONE-IP](GUIDA-CONDIVISIONE-IP.md) |

## 8. Ambienti e personaggi con la pipeline ibrida (R-050)

Regole nate dal Drappo di Tarsilia (v1→v28, dicembre 2026) e valide per ogni
immagine ambientale fatta con FLUX 3 Image Klein (deroga ADR-0019 §1-ter). Fonte
verbatim delle richieste del DM: `/mnt/project-files/ambienti-flux-r050-2026-12-03/regole-drappo/messaggi-jfs.md`.

### 8.1 Le richieste del DM e la regola generale

Richieste del DM, in ordine (fonte: `/mnt/project-files/ambienti-flux-r050-2026-12-03/regole-drappo/messaggi-jfs.md`, riscontrate il 2026-12-25):

| Data (2026, UTC) | Richiesta, in sintesi | Regola generale |
|---|---|---|
| 12-04 05:21 | la via con un riquadro per oggetto è FLUX 3 Klein; «vai in deroga alla adr» per i due fogli | licenza e deroga ADR-0019 §1-bis, registrate |
| 12-05 06:38 | misurare la distanza anche per i personaggi, e usare le tecniche che riducono la distanza in entrambi i casi | schema standard per personaggi e ambienti |
| 12-18 05:53 | Drappo: personaggi «diversi e simili a quelli di gemini», abiti e oggetti diversi, non solo facce | ogni figura ha abito e oggetto suo |
| 12-18 06:23 | scegliere il seme che minimizza la distanza da Gemini | il seme si sceglie con la misura |
| 12-18 10:22 | analizzare l'immagine Gemini: oggetti in mano e abiti diversi, controllare i dettagli | confronto figura per figura con Gemini |
| 12-19 13:57 | «Per il drappo prendi quello che minimizza la distanza» | il seme si sceglie con la misura |
| 12-19 16:19 | «braccia che non esistono», «oggetti strani»: controllare e fixare | conteggio di arti e oggetti prima di mostrare |
| 12-19 16:26 | astrolabio nelle mani della dama in basso a destra; confrontare numero e tipi di oggetti con Gemini | oggetti e numero come in Gemini |
| 12-20 13:33 | collana: misurare la distanza; Gemini a sinistra, la nostra a destra | confronto affiancato, Gemini a sinistra |
| 12-20 14:49 | per il Drappo: immagine al centro con Gemini a sinistra | layout di confronto del Drappo |
| 12-20 14:51 | volto del vecchio «strano»; volti e abiti delle fanciulle quasi uguali; rimettere astrolabio e oggetti | ogni volto e ogni abito distinti dai vicini |
| 12-20 14:53 | abiti e copricapi diversi, confrontare con Gemini | copricapo distinto per figura |
| 12-20 14:54 | astrolabio in mano alla dama «fatto meglio», sembra un medaglione | oggetto riconoscibile |
| 12-22 11:42 | testa mozzata sulla dama col drappo rosso; copricapi e acconciature diversi come in Gemini; astrolabio troppo grande, di dimensioni simili a Gemini | verifica di coerenza, dimensioni come in Gemini |
| 12-22 12:58 | rifare la dama, il vecchio con 4 sopracciglia; cavalieri simili a Gemini, rimuovere cavalli e figure incomplete; passo di verifica di coerenza di volti e corpi | verifica prima di mostrare |
| 12-22 18:35 | commento sul confronto v22: «dama gigante», considerare le dimensioni delle figure rispetto a Gemini | scala relativa come in Gemini |
| 12-24 17:04 | v22 da allineare a Gemini: «cugini brutti e vecchi» | allineamento a Gemini |
| 12-25 06:55 | approvazione della v28: «tieni in conto tutte le regole e i fix… anche per altre immagini ambientali» | le regole valgono per tutte le ambientali |

Regola generale: **il set di figure si confronta con Gemini figura per figura**
(scala, abito, copricapo, oggetti in mano, numero di oggetti e di arti), non per
impressione d'insieme.

### 8.2 Tecniche che hanno funzionato

- **Riferimento col volto sfocato**: GaussianBlur 40 sul volto, denoise
  0.80-1.00 (funzione `graf()` in `coda.kernel.txt`). Il riferimento col volto intero
  ricopiava il volto. Maschera del volto sfumata con GaussianBlur 10.
- **Ritaglio per figura**: un ritaglio per ogni volto, rigenerato e reincollato
  con maschera ellittica, colore allineato in Lab sull'anello attorno al volto
  (`comp27.py`).
- **Semi multipli per ritaglio**, scelti a occhio e con la misura; l'immagine
  finale non ha un seed unico (vedi PROVENIENZA).
- **Ritocco locale su CPU** (`fix28.py`): pulizia del fumo, contorno del pezzo
  nero, maschera di contrasto sul cappello.

### 8.3 Tecniche fallite

- Riferimento col volto intero: ricopia il volto e ne copia le fattezze.
- Solo prosa, senza riquadri: gli oggetti e le posizioni non tornano (ADR-0019 §1-bis).
- Un solo seme e nessun confronto con Gemini: il DM ha scartato le versioni
  con la scala sbagliata e gli abiti uguali.

### 8.4 Lista di controllo, prima di mostrare un'immagine

Da fare **allo zoom**, ritagliando a piena risoluzione (mai sulla miniatura).

1. Numero di figure e posizione rispetto a Gemini (`verifica.py --riferimento`).
2. Scala dei volti: scarto oltre il 20% rispetto a Gemini è da rifare.
3. Per ogni figura: abito e colore distinti dai vicini.
4. Copricapi distinti (berretto, cappello, velo, rete).
5. Oggetti in mano: quali e quanti, confrontati con Gemini; l'astrolabio deve
   essere in mano a chi lo tiene in Gemini.
6. Arti: nessun braccio o mano in più o senza corpo. Contare anche i piedi,
   compresi quelli coperti da fumo o da altre figure.
7. Bordi: barba, lembi di manica, bordo dei ritagli.
8. Incarnato coerente, nessun testo o runa.
9. Il confronto affiancato ha Gemini a sinistra.

#### Esiti sulle prime due immagini (2026-12-25)

**Drappo v28**, confrontata con Gemini sul gruppo frontale:

| Figura o gruppo | Esito |
|---|---|
| Teste delle nove figure | 4 oltre il 20% di scarto di scala; la peggiore è il vecchio col libro, +38% |
| Uomo con la barba | bordo sinistro della barba netto |
| Un lembo di manica | si capisce poco che cosa sia |
| Donna col velo | manca la fascia bianca |
| Ragazzo | manca il neo |
| Incarnato, in generale | meno porcellana di Gemini |
| Cavalieri sullo sfondo | non coerenti: circa 6 contro circa 9, in posizioni diverse |

Jfs ha approvato la v28 con questi difetti: l'approvazione non li cancella. Restano limiti noti
dell'immagine: non si rilancia per correggerli.

**Limiti della prova.** La misura a pixel (la distanza di `misura_ritaglio.py`)
non è stata fatta su questo confronto. Sulla Ruota è stata guardata allo zoom
solo la zona in basso a sinistra; il resto dell'immagine non è verificato.
`verifica.py` sulla Ruota dà 57 segnalazioni, in gran parte falsi positivi, e
quindi non sostituisce lo zoom.

### 8.5 verifica.py: cosa segnala e cosa no

Script: `plans/esperimenti/r050-drappo-ibrida/verifica.py` (copia del
verificatore di `/mnt/project-files/ambienti-flux-r050-2026-12-03/verifica-coerenza/`). Rileva volti (YuNet), persone e cavalli (RT-DETR),
sopracciglia (OWLv2). **Non copre** mani, occhi, volti sotto i 30 px, oggetti,
abiti, né volti simili fra loro.

Falsi positivi osservati (prova del 2026-12-25):
- «figure sovrapposte in verticale» su una folla: 36 sulla Ruota, un avviso e non un errore;
- «cavaliere senza cavallo» sui cavalieri in gradinata e su chi è in primo piano;
- «tagliata dal bordo» su figure al limite del dipinto;
- la soglia dello script è 18%, la regola del DM è 20%: un volto a +19% è
  segnalato e non è fuori regola.

### 8.6 Lanci Kaggle

- Un job alla volta; al massimo **uno ogni 4 ore** per tutto il progetto.
- Prima di lanciare, leggere `consumi/kaggle-attesa.jsonl` (dato del DM del
  2026-12-11: «una richiesta ogni 4 ore»).
- Utente Kaggle: nei file del repo si scrive il segnaposto `UTENTE-KAGGLE`.
- Gli script e i parametri del lancio sono in
  `plans/esperimenti/r050-drappo-ibrida/` (vedi il README lì).

## 9. La base approvata: da dove parte ogni immagine e ogni mappa

Richiesta di Jfs del 31/12 ([ADR-0207](../../plans/adr/ADR-0207-ogni-immagine-e-mappa-parte-da-una-base-approvata.md),
proposta): una scena o una mappa nuova parte dalla migliore già approvata nella
sua categoria, con le correzioni già provate, per avere uno stile uniforme.
Immagini e mappe hanno categorie separate.

### 9.1 Il registro

[`docs/reference/basi-approvate.toml`](../reference/basi-approvate.toml) è
l'unico elenco. Ogni voce dice file, data, messaggio di approvazione, modello,
prompt, seme e parametri quando si conoscono, che cosa è congelato e che cosa si
può cambiare; quello che manca sta in `mancano`. Ogni categoria ha al massimo una
voce `riferimento`.

| Categoria | Base | Nota |
|---|---|---|
| Scena di giorno con figura | cavaliere sul drago, versione Gemini | scelta dal DM il 31/12; congelata; la prova Klein è superata |
| Scena notturna | orda di notte | a canone dal 31/12 |
| Carta di gioco | scheda di esempio del campale | id del messaggio di approvazione mancante |
| Stendardo del Drappo | tavola v28 | vale solo per quel modulo |
| Ritratto a mezzo busto | Balvar Fuocospento, capofila della serie ARC-07 | taglio, luce e resa; fatti con Canva AI, con Klein il livello va dimostrato |
| Ritratto a figura intera | manca | stile della serie ARC-07; sarà quello scelto fra Grimjaw e l'orog |
| Veduta panoramica di giorno | `08_La Battaglia Di Hammerfist/immagini/hammerfist-s1-orda-di-giorno.webp` | adottata il 31/12 |
| Mappe: panoramica giorno e notte, tattica di giorno, interni, percorso a fogli | vedi il registro | |
| Mappa tattica di notte, mappa di territorio o città | manca | |

Jfs ha confermato il 31/12 il foglio delle candidate
(`/mnt/project-files/basi-approvate/candidate-figure-ambienti.jpg`): valgono le
basi che il foglio mostrava con un'immagine. Una categoria che manca resta mancante: nessuna
candidata si promuove senza il suo sì. Le immagini di terzi, compresi i token
sotto `Bestiario/tokens/` che portano arte altrui, non sono basi né riferimenti
per ciò che va nel repo pubblico.

### 9.2 La procedura

1. **Scegli la base.** Cerca nel registro la voce `riferimento` della categoria.
   Se la categoria manca, lo si dice a Jfs, si prende lo stile della categoria più
   vicina e il risultato resta una bozza.
2. **Applica le correzioni note** della tabella 9.3 (e, per le figure, di §8.2 e
   §8.4).
3. **Cambia solo ciò che è chiesto.** Quello che la voce dichiara `congelato` non
   si tocca. Per una mappa si parte dai dati della base (`sorgente`: contratto
   JSON o script), non da un foglio bianco, e numeri, reparti, distanze e quote si
   controllano sul testo dell'arco.
4. **Confronta accanto.** Base e nuovo alla stessa dimensione, figura per figura o
   segno per segno. Se si capisce meno della base, non si mostra. Sulle mappe a
   griglia si lanciano anche `verifica_mappe.py` e `qualita_mappe.py`, con la
   copia del DM separata da quella dei giocatori.
5. **Passa il cancello di 9.4.** Un'immagine che non lo passa non si mostra.
6. **Mostra a Jfs.** Solo col suo sì il file entra nel registro; la base
   precedente passa a `superata` e il suo file si conserva. Nella riga di
   `PROVENIENZA.txt` si scrive `base: <id>`, oppure `senza base: <motivo>`.

### 9.3 Le prove: cosa ha funzionato e cosa è stato bocciato

#### Figura intera

| Cosa | Esito | Perché, o condizione |
|---|---|---|
| Ritratti e personaggi con il riferimento C0 (voto del 03/12) | resta | pari con la variante C2: nessun motivo per cambiare |
| Riferimento col volto sfocato, denoise 0,80-1,00, ritaglio per figura, più semi, ritocco su CPU | funziona | dettaglio in §8.2 |
| Volto intero come riferimento, sola prosa senza riquadri, un solo seme senza confronto | bocciato | dettaglio in §8.3 |
| Stile fiammingo del Drappo per i nuovi ritratti | scartato il 31/12 | dal Drappo si prendono le correzioni tecniche; per i ritratti lo stile viene dalla serie ARC-07 (messaggio del DM del 31/12), per le scene dal cavaliere |
| Ritratti dei villain col kernel del 31/12 | non provato | preparato e non lanciato |

#### Le correzioni del Drappo nel kernel dei ritratti

Richiesta di Jfs del 31/12: nei ritratti dei villain entrano tutte le correzioni
provate sul Drappo. Il kernel parte dal solo testo, quindi alcune non si possono
usare, e quelle già misurate neutre o peggiori restano fuori.

| Correzione | Nel kernel | Motivo |
|---|---|---|
| Klein Base, 50 passi, CFG 4 | sì | sul distillato vince oltre lo scarto fra semi solo sulla Ruota |
| Più semi e confronto | sì, quattro | un seme solo senza confronto è già bocciato |
| Prompt in prosa, negativo vuoto | sì | il negativo non ha effetto |
| Conteggi in positivo (una figura, due braccia, un'arma) | sì | non garantiscono: si ricontano sull'uscita |
| Richiesta di niente scritte, detta in positivo | sì | non basta: si controlla al cancello 9.4 |
| Mani descritte nel dettaglio | no | qui sono chiuse nei guanti d'arme |
| Riquadri e colore per figura | no | una sola figura |
| Riferimento col volto sfocato, immagine di Gemini come riferimento | no | il kernel non ha riferimenti, e dei villain non c'è un'immagine approvata |
| Ritaglio rigenerato e reincollato, ritocco per regioni a 0,60 | dopo, sui difetti | il ritocco guadagna 0,01, dentro lo scarto fra semi |
| Ritocco su CPU | dopo, se serve | |
| Colore di Reinhard, colore per regioni | no | neutri |
| Guida img2img, ReferenceLatent | no | neutri o peggiori |
| Il migliore di otto scelto con CLIP | no | +0,022 sul Drappo, −0,004 sulla Ruota |
| Riscrittore di prompt Qwen | no | su T4 è fallito sei volte su sei |
| Real-ESRGAN per ingrandire | no | mai misurato |
| Patina di tela antica | no | lo stile dei ritratti è quello della serie ARC-07 |

#### Scena ambientale

| Cosa | Esito | Perché, o condizione |
|---|---|---|
| FLUX 3 Image Klein con un riquadro per oggetto, int8 su T4 | funziona | composizione corretta in 12 prove su 12 |
| Klein 4B per mettere il mercato al centro | bocciato | 12 prove, con testo, JSON e due fasi |
| Img2img da schizzo con denoise 0,8 | bocciato | disegno piatto |
| Tavole ambientali C0 e C3 (voto del 03/12) | scartate | |
| «no text» nel prompt | non basta | non toglie le pseudo-scritte |
| Guida disegnata più prompt, denoise 0,55 | funziona | è l'orda di notte a canone |
| Txt2img Klein, rifinitura e ritaglio a mano (cavaliere, 31/12) | superata | volto bocciato dal DM: il testo chiedeva una maschera che la scheda non ha |
| Gemini, un testo lungo e dettagliato in un blocco solo | funziona | sulla scena del cavaliere ha superato Klein (31/12); è la versione adottata |
| Vedute larghe di giorno del 31/12 | non promosse | schiere a strisce, merlatura incollata; voti 3,5-5 |
| Vedute da vicino della colonna | difetti | volti clonati, elmi vichinghi su soldati che paiono uomini, mano degli stendardi nera |
| Veduta d'insieme con particolari | bocciata da Jfs il 30/12 | da lontano si vede solo ciò che si vede a occhio nudo; di notte fuochi e buio |
| Colonna che viene verso l'osservatore, di giorno | bocciata il 30/12 | passa di lato, da destra a sinistra |

Per una scena con figure il testo per Gemini si prepara sempre accanto al lancio
Kaggle, con i divieti in coda perché il servizio non ha il campo negativo. Il
seme non si imposta: il file che esce si tiene. Nei testi con hobgoblin si dice
la pelle (bruno-rossastra, viso arancio): senza, Gemini li ha fatti verdi.

Ogni uscita passa da un lettore a freddo senza contesto, con domande fisse (razza
delle figure in primo piano, segni di fazione, direzione, distanza, niente fuori
mappa, niente cloni) e voto da dipinto di almeno 7. La scheda è in
`/mnt/project-files/ambienti-flux-r050-2026-12-03/veduta-orda-r386/v7-epica/LETTORE-A-FREDDO.md`.
Un lettore che non riceve la domanda sulla razza delle figure ha promosso una
tavola con le figure sbagliate.

#### Mappa

| Regola o prova | Esito | Messaggio (prefisso `cmsg_019sykApdKEBBe8D8NJyiFEG`) |
|---|---|---|
| Orda, Torrione e drago in un solo foglio | approvata | `RxeGTJbfd6fbmqTAVPLYN2` |
| Ciò che è stato detto perfetto non si ritocca | regola di Jfs | `MNHeV5m5zpWgubJFAweurJ` |
| Numeri e cartelli non coprono le icone | correzione chiesta | `RxeGTJbfd6fbmqTAVPLYN2` |
| Icone, segnalini e macchine d'assedio visibili | richiesta | `BKAUBrE959jwd88uwB26mr` |
| Orda a 7,5 m per quadretto, in più fogli | approvata | `3JqzFbnshKDcWuvGcnHD6s` |
| Quote a cartiglio sui dislivelli, mai inventate | approvata | `7BASqb6nQUFn7niYJ2kxoM` |
| Il drago sta dove lo mette la sua tattica | richiesta | `3JqzFbnshKDcWuvGcnHD6s` |
| Salita ripida dritta | bocciata: va a gradoni e gomiti | `PxaDC96MMPitUbGpkoC8Zo` |
| Ronde in fila | bocciate: posti di guardia credibili | `9he7VKS8yDYMQBvHLsrYfG` |
| Di notte senza ripari nominati, o con luci forti | bocciata | `9he7VKS8yDYMQBvHLsrYfG` |
| Fogli nuovi che si capiscono meno di quelli approvati | bocciati | `YTXkWnj8zdidWgEYcEq26e` |
| Lettere in un cerchio al posto dei segni | bocciate | `5o2ku86qM2mA6q4oqunyA6` |
| Vedute a volo senza massa, con accampamento | bocciate: l'orda è in marcia | `JyWKPsHMw1dM6xeU87FD2B` |
| Scala tattica 1,5 m, niente nei muri o a mezz'aria | regola di Jfs del 16/12 | id mancante |
| Taglie Media 1, Grande 4, Enorme 9 quadretti; segnalini dorati per pregenerati e Re | approvato il 23/12 | id mancante |

Nelle due panoramiche di riferimento il cartello «TESTA» copre un cartiglio di
quota e la barra di scala tocca il cartello «CODA»: sono congelate, si segnala e
non si corregge senza la richiesta di Jfs.

### 9.4 Il cancello prima di mostrare un'immagine con figure

Richiesta di Jfs del 31/12: niente glitch, mani e dita corrette, gli umani ne
hanno cinque. Il cancello blocca: basta un punto fallito e l'immagine si scarta
o si ritocca.

| Controllo | Passa se |
|---|---|
| Dita | ogni mano visibile ha il numero giusto: cinque per gli umani; per le altre razze il numero della scheda, e cinque se la scheda non lo dice |
| Pollice e presa | il pollice sta dal lato giusto e la mano tiene davvero arma, redini o asta |
| Arti e armi | interi, senza pezzi in più, mancanti o interrotti |
| Fusioni | nessuna parte del corpo si fonde con un'altra, con l'arma o con la veste |
| Volto | volto e occhi simmetrici, a meno che la scheda chieda una cicatrice o un occhio perso |
| Scritte | nessuna scritta o pseudo-scritta |
| Elmi, maschere e accessori del viso | hanno spessore, un attacco e un appoggio credibili (calotta sul capo, imbottitura, sottogola) e non coprono il volto più di quanto dice la scheda |

Il controllo lo fa un lettore a freddo, senza contesto, su **ritagli ingranditi**
di ogni mano e di ogni volto. L'immagine intera non basta: un dito in più a
quella scala non si vede. Il lettore riporta per ogni mano il numero di dita
contate, o «non contabile».

Elmi, maschere e trofei si controllano due volte: contro la scheda **prima** di
scrivere il prompt, e sul ritaglio del volto dopo. Il caso di partenza è il
cavaliere sul drago del 31/12: il prompt chiedeva una maschera di mandibola che
il master non prevede, e l'osso è venuto incollato al naso. L'ha visto Jfs, non
il cancello.

Il prompt da solo non basta. Si scelgono pose che riducono il rischio (guanti
d'arme chiusi sull'elsa, la seconda mano dietro lo scudo, niente dita
intrecciate) e il difetto residuo di mani e volti si corregge con un ritocco
locale (inpainting) con la maschera disegnata sull'immagine scelta. Questo
ritocco sul Klein non è ancora provato.

