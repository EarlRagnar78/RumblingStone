# Un misuratore automatico della qualità editoriale dei booklet

> **Nodo**: R-169 · **Data**: 2026-12-05 · **Stato**: ricerca chiusa; Jfs (card del 5/12) voterà il fascicolo cieco dopo la prova a verità nota
> **Domanda di Jfs (5/12)**: esiste un misuratore automatico dello standard editoriale dei booklet di stampa, come il giudice della prosa (R-168, in lavoro fuori da main: `/mnt/project-files/giudice-prosa-2026-12-05/`), applicabile a questo repo?

## La risposta breve

Per la parte che si può contare, il repo ne ha già uno, e più completo di quello che offre la community libera. Per la parte di giudizio (gerarchia, equilibrio della pagina, densità, uso al tavolo) uno strumento pronto non esiste: esiste un metodo, il giudice visione-linguaggio a coppie, con studi che lo danno vicino ai giudizi umani su allineamento e spazio bianco e lontano sui dettagli piccoli. Applicarlo qui è possibile, ma oggi non si può calibrare: i voti ciechi di Jfs sull'impaginazione sono 8 coppie, e solo 4 hanno un esito netto (le altre 4 sull'interlinea sono finite 2 a 2). Prima del giudice serve un fascicolo cieco nuovo.

## 1 · Che cosa il repo misura già

| Area | Strumento | Che cosa dice | Che cosa non dice |
|---|---|---|---|
| Correttezza tecnica del PDF | `misura_stampa.py` (registro `docs/audit/stampa-booklet.json`, convergenza di typst, ADR-0144) | font non incorporati, testo sotto 7 pt, corpo mediano, fuori margine, dpi delle immagini, immagini tagliate, schede spezzate, rimandi sbagliati, pagine con immagine, parole ripetute | vedove e orfane, rapporto fra titoli e testo, bellezza (lo dichiara il suo docstring) |
| Conformità di formato | veraPDF PDF/UA-1 e PDF/A-2a (ADR-0129, ADR-0131), `test_pdfua.py` | accessibilità e archiviazione | PDF/X per la tipografia commerciale: nessuno strumento libero completo (§3.1) |
| Tipografia | `validate_tipografia.py` | gerarchia dei titoli, caratteri per riga con le metriche vere, colori per daltonici | equilibrio della pagina |
| Struttura del volume | `misura_distanza_pagine.py --volume` (ADR-0122, soglie in `docs/audit/volume-booklet.json`) | S1-S5: introduzione di capitolo, chiavi testo-mappa, mappa entro una pagina, appendice, ritratto | come appare la pagina |
| Schede e tavolo | `misura_statblocchi_booklet.py` (ADR-0105), `misura_standard_tavolo.py` (ADR-0107), taglia e portata (ADR-0128) | schede intere e complete, ciò che serve al DM al tavolo | |
| Ordine della serata | `misura_ordine.py` (ADR-0145, ruoli nel manifest) | regole d'ordine prese da RHoD e dalle AP | |
| Corredo | `validate_corredo.py --stampa --rigoroso`, `validate_booklets.py` | il pacchetto della serata è completo | |
| Mappe | `misura_resa.py` (WCAG, SSIM, ΔE2000), `misura_resa_appresa.py` (CLIP-IQA, LPIPS, DISTS, ADR-0086), ADR-0106 | leggibilità e resa delle mappe | |
| Confronto con gli AP | `standard-stampa/CONFRONTO-PAIZO-AP-2026-10-29.md` in /mnt (raster), confronto delle strutture | distanza dai riferimenti Paizo e WotC | è un confronto fatto una volta, che nessuna CI rifà |

Il precedente più vicino al giudice cercato è `misura_resa_appresa`: metriche apprese come secondo parere, accanto al cieco del DM, mai al suo posto (ADR-0086). Il giudizio sulle varianti di impaginazione, oggi, lo dà la decisione D3 del piano dello standard di stampa (ADR-0105): le varianti con errori misurabili si scartano con `varianti_stampa.py`, fra quelle senza errori sceglie il DM alla cieca.

## 2 · I ciechi di Jfs sull'impaginazione

| Cieco | Fonte in /mnt/project-files | Coppie | Esito |
|---|---|---|---|
| Varianti di stampa, 29/10 | `standard-stampa/cieco-2026-10-29/` (VOTO.json, CHIAVE.json) | 8 | leggi-colore: base 4, variante 0; interlinea stretta 0,42em: base 2, variante 2 |
| Mappe M7-H, 30/10 | `standard-stampa/cieco-mappe-2026-10-30/` | 1 terna | vince la pianta (ADR-0106) |

Gli altri ciechi in /mnt (`anteprima-volume-2026-11-19`, `cieco-a-ritmo-2026-11-19`) giudicano prosa, non impaginazione.

Con 8 coppie anche un giudice che le indovinasse tutte avrebbe un intervallo di Wilson al 95% fra circa 0,68 e 1: non si distingue da un giudice mediocre fortunato. Jfs ha votato tutte e 8 le coppie; sull'interlinea ha scelto 2 volte la base e 2 la variante. Quelle 4 non servono a misurare l'accordo: un giudice che desse sempre «base» farebbe 2 su 4 come uno che desse sempre «variante», e non c'è un lato peggiore noto contro cui contare. Il giudice della prosa (R-168) parte da un set più grande, e per questo lì la calibrazione ha senso.

## 3 · Che cosa offre la community

### 3.1 · Il preflight

Il preflight di stampa (font, risoluzione, spazio colore, abbondanze, copertura d'inchiostro) è l'unica parte con standard ISO e strumenti maturi, e il repo ne copre già la parte che serve a una stampa domestica o in copisteria.

- **veraPDF** valida PDF/A e PDF/UA, non PDF/X. Per PDF/X esistono solo progetti parziali o non liberi (un preflight su PDFBox per X-1a e X-3 ancora in sviluppo, jPDFPreflight commerciale).
- **Ghostscript, device `ink_cov`/`inkcov`** ([sorgente](https://sources.debian.org/src/ghostscript/10.06.0~dfsg-3/devices/gdevicov.c), [documentazione dei device](https://ghostscript.readthedocs.io/en/latest/Devices.html)): copertura CMYK per pagina, calcolata sul raster di Ghostscript e non sull'inchiostro vero della stampante. Utile solo se un giorno si stampa in tipografia con un tetto di copertura; oggi Ghostscript non è nel container e i booklet si stampano in RGB.

### 3.2 · Le metriche di layout

- **AIM, Aalto Interface Metrics** (Oulasvirta et al., UIST 2018): codice aperto, 17 metriche (affollamento, equilibrio, simmetria, contrasto) validate contro le percezioni degli utenti. Sono pensate per interfacce grafiche, non per pagine a due colonne con riquadri e schede: andrebbero provate sulle nostre pagine prima di crederci.
- **Vedove, orfane, righe corte** sono la regola tipografica più antica e condivisa (Chicago Manual of Style, Bringhurst). Typst le governa con i costi `widow`, `orphan`, `hyphenation` e `runt` di `text.costs`, che in 0.15 valgono tutti 100% di default. Per `widow` e `orphan` il valore è un interruttore: «`0%` allows widows/orphans; anything else, including the default of `100%`, prevents them» ([riferimento di `text`](https://typst.app/docs/reference/text/text/), letto il 2026-12-05). Il tema del repo non li cambia (`grep -n costs scripts/typst/tema-rumblingstone.typ` non trova niente). Misurate sui due booklet dell'arco 07 sono 0 e 0 (§5): misura_stampa non le conta, ma typst le evita già.

### 3.3 · I giudici visione-linguaggio

- **Haraguchi et al. 2024** (SIGGRAPH Asia, [arXiv 2410.08885](https://arxiv.org/abs/2410.08885)): su banner perturbati di proposito, GPT-4o segue le annotazioni di 60 persone su allineamento, sovrapposizione e spazio bianco meglio delle metriche euristiche, ma non vede le differenze piccole. È il risultato più vicino al nostro caso: due versioni dello stesso contenuto, una peggiorata.
- **MLLM-as-a-Judge** (Chen et al., ICML 2024, [arXiv 2402.04788](https://arxiv.org/abs/2402.04788)): i modelli multimodali vanno d'accordo con gli umani nel confronto a coppie, poco nei voti assoluti e nella classifica; preferiscono le risposte più lunghe. Da qui la scelta delle coppie e del doppio ordine.
- **UICrit** (Duan et al., UIST 2024, [arXiv 2407.08850](https://arxiv.org/abs/2407.08850)): 3.059 critiche di sette designer su 983 schermate; gli esempi few-shot scelti per somiglianza alzano la qualità delle critiche generate. Dice che gli esempi calibrati contano, e che il set di riferimento lo scrivono i designer, non il modello.

Titoli e numeri di questi tre studi vengono dagli abstract arXiv, letti il 2026-12-05; i testi interi no. Nessuno di questi studi riguarda pagine di manuali di gioco, né l'italiano, né modelli liberi di piccola taglia. Il trasferimento al nostro caso va misurato.

### 3.4 · Modelli liberi

Qwen3-VL esiste in 2B, 4B, 8B e 32B densi, con licenza Apache 2.0 sulle schede che ho visto ([rapporto tecnico](https://arxiv.org/abs/2511.21631), [scheda 2B](https://huggingface.co/Qwen/Qwen3-VL-2B-Thinking)); la licenza di ogni taglia va verificata sulla sua scheda prima dell'adozione (skill `rumblingstone-edizione`). Che un 8B quantizzato a 4 bit entri nei 16 GB di una T4 di Kaggle è un'ipotesi da contare (pesi più cache delle immagini), non una misura. Gemma ha termini propri e non è una licenza OSI.

## 4 · Decisione proposta (forma ADR)

**Contesto.** Il repo misura la correttezza tecnica e la struttura dei booklet, e lascia il giudizio estetico al cieco del DM (piano dello standard di stampa, D3). La community non offre un misuratore pronto del giudizio editoriale; offre un metodo, il giudice VLM a coppie, con accordo dimostrato sulle perturbazioni grossolane e non sui dettagli. I voti ciechi di Jfs sull'impaginazione sono troppo pochi per calibrarlo.

**Decisione.**
1. Le vedove e le orfane non diventano una misura nuova: typst le impedisce di default e sui booklet reali sono zero. Basta una guardia che fallisca se il tema o il motore portano `text.costs` di `widow` o `orphan` a `0%`, l'unico valore che le permette; il rilevatore geometrico resta in `strumenti/` di questa cartella come prova, non entra in `scripts/`.
2. Il giudice VLM a coppie si costruisce in canale **unstable** sullo stesso telaio del giudice della prosa (R-168, `giudice.py` in `/mnt/project-files/giudice-prosa-2026-12-05/`): almeno due configurazioni, rubrica con verdetto secco e rubrica con ragionamento prima del verdetto; ogni coppia in tutti e due gli ordini; voto a maggioranza su 3 corse; un Qwen3-VL di taglia scelta dopo averne verificato la licenza sulla scheda, su Kaggle T4.
3. Prima di misurarlo su Jfs, il giudice passa una prova di sensibilità a verità nota: almeno 20 coppie in cui una versione è peggiorata di proposito (margini, interlinea, gerarchia dei titoli, riquadro spezzato). `varianti_stampa.py` oggi non le sa fare: ha tre varianti, nessuna peggiorata, e scarta quelle che peggiorano le misure con tetto. Serve una variante di prova marcata, che lo scarto lasci passare solo in questa prova. Si va avanti solo se il giudice riconosce la versione peggiorata in almeno 16 coppie su 20 (con 20 coppie il limite basso di Wilson di 16/20 è circa 0,58); se no, non vale la pena chiedere tempo a Jfs.
4. La calibrazione vera usa un fascicolo cieco nuovo di almeno 40 coppie di varianti plausibili, votato da Jfs. Il giudice sale a **testing** solo se l'accordo con Jfs, contate solo le coppie con una preferenza, ha il limite basso di Wilson sopra 0,6 e il verdetto cambia invertendo l'ordine in non più del 10% delle coppie. Si usa Wilson sull'accordo e non il κ ≥ 0,6 di ADR-0086 perché qui una coppia ha un esito binario e una risposta di riferimento sola, quella di Jfs; il κ si riporta accanto, come in `misura_resa_appresa`; a **stable** mai da solo: resta un secondo parere accanto al cieco di Jfs, come `misura_resa_appresa`.
5. Il metro sono le AP pubblicate di Wizards e Paizo, non i nostri booklet migliori (Jfs, 5/12: DEF-4 e DEF-5 sono il minimo da cui partire, e devono poter migliorare anche loro). Prova e fascicolo hanno quindi tre poli: pagine di AP come polo alto (Burnt Offerings ed estratti di RHoD già caricati da Jfs, i confronti di `standard-stampa/` in /mnt), le pagine dei booklet di DEF-4 e DEF-5 come polo di partenza, le nostre varianti in mezzo. Dai confronti a coppie si ricava una scala unica (modello di Bradley-Terry), e il giudice risponde a «quanto distiamo dalle AP», non solo a «battiamo DEF-4/5». Le coppie AP contro nostro non hanno lo stesso testo: il giudice lì confronta anche immagini, lingua e contenuto, quindi su quelle si misura solo la distanza complessiva, e l'accordo con Jfs si calcola a parte sulle coppie a testo uguale. Gli originali Wizards e Paizo restano in /mnt/project-files: nel repo entrano solo misure, ricette e citazioni brevi.
6. L'integrazione in `dm.py` è futura: un passo `dm.py volume --giudice` che stampa il parere accanto alle misure, senza bloccare.

**Le conseguenze.** Si paga un fascicolo di circa 40 coppie da votare (stima non misurata: circa un'ora di Jfs, a un minuto e mezzo per coppia) e qualche ora di GPU Kaggle, da contare nella prova a verità nota. Si guadagna, se il giudice regge, un filtro che scarta le varianti peggiori prima che arrivino a Jfs. Se non regge, si scarta con la misura in mano e resta la parte deterministica, che migliora comunque. Rischio dichiarato: un giudice tarato su un solo valutatore impara i gusti di Jfs, non uno standard; con un solo DM questo è anche ciò che serve, ma va scritto.

## 5 · Le misure di partenza

Misurate il 2026-12-05 sui PDF di `/mnt/project-files/booklet-arc07-2026-12-03/` (SERATA v3, 182 pagine; VOLUME v1.4, 293 pagine) con PyMuPDF. Gli script e il comando per rifarla sono in [`strumenti/`](strumenti/LEGGIMI.md).

**Vedove e orfane.** Rilevatore geometrico a due colonne, provato prima su 8 PDF sintetici compilati con typst 0.15.2: con i costi di default 0 casi veri e 0 trovati; con `widow: 0%, orphan: 0%` 5 orfane e 12 vedove vere, trovate tutte, nessun falso positivo. Sui booklet reali: 0 orfane e 0 vedove in tutti e due; i 3 casi dubbi, guardati a vista, erano falsi allarmi (la colonna destra comincia con un riquadro o un paragrafo nuovo). Limite: la recall è provata solo sul sintetico; il rilevatore non vede i paragrafi spezzati attraverso un riquadro o una tabella.

**Riempimento della pagina** (area coperta da testo, immagini e campiture vettoriali dentro la gabbia, escluse prima e ultima pagina):

| Booklet | Mediana | 10° percentile | 90° percentile | Pagine sotto il 40% |
|---|---|---|---|---|
| SERATA | 0,75 | 0,39 | 0,85 | 20 su 180 |
| VOLUME | 0,75 | 0,24 | 0,85 | 45 su 291 |

Le pagine quasi vuote guardate a vista sono legende di mappa o elenchi di zone con il resto della pagina bianco, e pagine di sola mappa. La soglia del 40% è soltanto il punto in cui un giudice, umano o automatico, dovrebbe guardare. Questa è la parte del giudizio («la pagina è equilibrata?») che un conteggio non chiude.

**Difetto trovato di passaggio.** Nel testo dei PDF restano segni `>` di citazione markdown non convertiti: SERATA a pagina 12, VOLUME alle pagine 37, 38 e 264 (37 occorrenze in tutto dalla ricerca sul testo, una sola pagina controllata a vista). Va a un nodo a parte: è un controllo di testo, non di impaginazione.

## 6 · Le prove del giudice (2026-12-13/15)

**Prova a verità nota** (punto 3): 20 coppie dal volume e dalla serata di ARC-07, cinque per peggioramento (margini quasi a zero, interlinea quasi a zero, titoli al corpo del testo, read-aloud senza fondo né filetto), prodotte con `varianti_stampa.py --prova`. Soglia: 16/20. Le pagine e la chiave restano in `/mnt/project-files/giudice-impaginazione-2026-12-05/prova-verita-nota/`; i PNG su Kaggle sono solo pagine nostre.

| Giudice | Esatte su 20 | Limite basso di Wilson | Note |
|---|---|---|---|
| Qwen3-VL-8B, verdetto secco (v2) | 13 | 0,43 | sceglie B in 34 voti su 40 |
| Qwen3-VL-8B, ragionamento prima (v2) | 4 | 0,08 | sceglie A in 109 voti su 120 |
| Qwen3-VL-8B, pagine affiancate (v3) | 8 | 0,26 | 20 inversioni su 20: sceglie per posizione |
| Qwen3-VL-8B, voto 1-9 per pagina sola (v3) | 11 | 0,34 | riquadro 1/5 |
| Misure fisse, tutte e sei | 14 | 0,48 | margini 4/5, interlinea 5/5, riquadro 3/5, titoli 2/5 |
| Qwen3.8-27B, media dei due ordini | 9 | 0,26 | 18,9 GB di VRAM su 2×T4 |
| Qwen3.8-27B, voto per pagina | 11 | 0,34 | |
| **Misure fisse, 8B media a spareggio** | **18** | **0,70** | margini 5/5, interlinea 5/5, titoli 5/5, riquadro 3/5 |
| Misure fisse, 8B voto per pagina a spareggio | 17 | 0,64 | |
| Misure fisse, 27B media a spareggio | 16 | 0,58 | |

Le misure fisse (`r169-ablazione/misure_fisse.py` in /mnt) sono sei rilevatori a pixel sui soli segni da carattere: margini, interlinea, gerarchia dei titoli, riquadri, grigio della pagina, fiumi. Ognuna si confronta con la distribuzione delle pagine AP (mediana e MAD, scarto oltre 6 MAD), e due pagine che distano meno di 0,25 sono pari. Da sola nessuna arriva a 16: margini e interlinea separano 5/5 il loro peggioramento, fiumi non scattano mai, titoli e riquadri a metà. Le coppie del riquadro 07, 15 e 17 sono mute per costruzione: il read-aloud di quelle pagine usa lo stile `nota`, non `leggi`, e la variante non lo tocca. Il tetto della prova era quindi 17/20 per chi guarda solo il riquadro.

Il giudice che passa è la combinazione: le misure decidono, l'8B rompe i pari. Il 27B non migliora sull'8B e costa il triplo di memoria, quindi esce dalla rosa.

Riserve, scritte prima di guardare il fascicolo:
- le combinazioni provate sono sei sulle stesse 20 coppie, e i rilevatori sono stati scritti sapendo quali peggioramenti c'erano. Il 18/20 è ottimista per costruzione;
- il bias di posizione dei VLM resta in tutte le configurazioni: lo spareggio lo contiene solo perché le misure decidono quasi sempre;
- la prova vera è il fascicolo cieco a testo uguale, con varianti plausibili e non peggiorate di proposito.

**Fascicolo cieco** (punto 4; sbloccato dalla condizione di Jfs del 5/12). Otto varianti plausibili contro il libro di sempre, cinque coppie l'una, dal volume di ARC-07. Le varianti sono chiavi di `VARIANTE` nel tema, lette da `typst --input`; senza input il libro non cambia (`TestVariantiDelTema` in `scripts/tests/test_booklets.py`):

| Variante | Cosa cambia | Pagine mostrate |
|---|---|---|
| interlinea-stretta | interlinea 0,5 em invece di 0,62 | testo |
| leggi-colore | read-aloud in corsivo colorato senza riquadro, come Wizards e Paizo | read-aloud |
| margini-ampi | gabbia più stretta, margini vicini a quelli delle AP Paizo | testo |
| corpo-piccolo | corpo 9,6 pt invece di 10,2 | testo |
| titoli-grandi | titoli di un gradino più grandi | titoli |
| titoli-ariosi | più spazio sopra e sotto i titoli | titoli |
| bandiera | testo a bandiera invece che giustificato | testo |
| senza-rientro | paragrafi separati da spazio, senza rientro della prima riga | testo |

Una variante che peggiora una misura con tetto (`MISURE_CON_TETTO`) si scarta prima del fascicolo. Il 15/12 ne sono uscite due: margini-ampi (2 elementi fuori margine) e bandiera (5). Il fascicolo ha quindi 40 coppie su sei varianti: sette per interlinea-stretta, corpo-piccolo, titoli-grandi, titoli-ariosi e senza-rientro, cinque per leggi-colore (le pagine con un read-aloud lungo abbastanza sono poche). Il libro di sempre sta a sinistra in 21 coppie su 40. La base del fascicolo è identica a quella di main (293 pagine su 293 con lo stesso testo, 12 pagine su 12 con gli stessi pixel).

Limite dichiarato: le due pagine di una coppia partono dalla stessa riga, ma una variante che cambia l'ingombro sposta il resto della pagina e il numero di pagina. Il voto confronta quindi due pagine intere, non lo stesso testo in due vesti.

La misura dell'interlinea dava 1,37 a ogni variante: prendeva il corpo dalla prima pagina con righe lunghe, cioè dal colophon. Ora il corpo è il più frequente nel volume (base 1,27, interlinea-stretta 1,07), con il suo test. La chiave resta in /mnt e non va a Jfs prima del voto. Dal voto si calcolano accordo (Wilson) e κ del giudice ibrido sulle sole coppie con una preferenza, e la scala Bradley-Terry delle varianti.

Difetto trovato di passaggio: nel tema `show heading: set block(above:…, below:…, sticky: true)` non raggiunge il titolo, perché la regola successiva lo ridisegna come testo. Misurato con «ariosi»: stessa posizione con e senza. Va verificato se anche `sticky` è senza effetto sul libro di sempre; se sì, un titolo può restare in fondo alla colonna senza il suo testo. Nodo a parte.

## 7 · I voti ciechi di Jfs e il default nuovo (2026-12-18)

**Fascicolo cieco 2**, 41 coppie a testo uguale (`varianti_stampa --stesso-inizio`), base contro sei varianti plausibili. Jfs preferisce la base 28 volte su 36 decise (Wilson basso 0,62): leggi-colore 0 a 6, corpo-piccolo 1 a 6, senza-rientro 0 a 5, titoli e interlinea stretta quasi pari. Le misure fisse tarate sulle AP concordano con Jfs in 13 coppie su 23 (Wilson basso 0,37, κ 0,16): riconoscono una pagina rovinata, non scelgono fra due pagine accettabili. Il criterio pre-registrato (Wilson basso > 0,6) fallisce già con le misure, e un 8B perfetto sui pari arriverebbe al più a 26/36: il run su Kaggle non si è fatto.

**Strato di leggibilità.** Regole con fonte: occhio sopra 0,2° alla distanza di lettura (Legge & Bigelow, 2011), corpo 10-12 pt e interlinea 120-145% (Butterick), 45-75 caratteri per riga (Bringhurst), contrasto almeno 7:1 (WCAG AAA). Misure sulle pagine (occhio = altezza mediana di «x» e «z» a 1200 dpi):

| | corpo | occhio | interlinea | interlinea su occhio | caratteri per riga | contrasto |
|---|---|---|---|---|---|---|
| RHoD (Wizards) | 9,8 pt | 1,46 mm | 1,10 | 2,60 | 60 | 16,3 |
| Burnt Offerings (Paizo) | 9,0 pt | 1,12 mm | 1,33 | 3,76 | 64 | 20,8 |
| base fino al 18/12 | 10,2 pt | 1,52 mm | 1,27 | 3,00 | 61 | 14,5 |
| corpo-grande | 10,8 pt | 1,61 mm | 1,27 | 3,01 | 57 | 14,5 |
| leggibile | 10,6 pt | 1,57 mm | 1,35 | 3,22 | 58 | 14,5 |

Nessuna delle due AP vince su tutto: RHoD ha l'occhio, Paizo l'interlinea. Lo standard non prende il meglio di ciascuna ma un insieme di vincoli che tengono insieme: occhio almeno 1,46 mm, interlinea fra 1,20 e 1,45 e almeno tre volte l'occhio, 45-66 caratteri, contrasto almeno 7:1. Base e varianti ci stanno tutte, quindi lo standard fa da guardia e la scelta resta al voto.

**Fascicolo cieco 3**, 22 coppie, base contro varianti più leggibili. La variante vince 16 a 4, due pari (Wilson 0,58-0,92), 10 S e 10 D: corpo-grande 7 a 1, leggibile 5 a 2, leggi-tondo 4 a 1.

**Default nuovo.** Jfs ha scelto su card (18/12): corpo 10,8 pt e box da leggere in tondo. Il fascicolo 3 resta riproducibile, perché le varianti di leggibilità partono dalla base di allora (`_ALLORA` in `varianti_stampa.py`).

**Quanto costa, misurato.** Sui 23 manifest, contro il tema di prima (25bfb685): pagine da 1.355 a 1.430 (+5,5%), il volume d'arco da 294 a 316. Testo fuori margine 181 prima e dopo, tutto nel Drappo e già noto. Pagine corte da 5 a 6: la nuova è la SERATA p. 132, col solo fregio di fine capitolo (R-290).

Il corpo più grande ha scoperto due difetti del tema, corretti qui:
- il volume d'arco non convergeva più. La scheda di Terros (DEF-1, Scena 8), alta quasi due colonne, cadeva con 239,39 pt liberi contro una soglia di 239,47 (`qui < colonna * 0.33`), e a ogni giro andava a capo e tornava. La soglia scende a un quarto di colonna. È la stessa classe di difetto di ADR-0144: una scelta presa su `here()` dentro un riquadro che sposta se stesso;
- nel volume dei giocatori della serata la scheda del Treant di Adamantio si spezzava fra due pagine, perché col modo `qui` era sempre spezzabile. Su una pagina a una colonna ora segue la regola di `entrambe`: non si spezza se sta in una pagina.

`parole_ripetute`, misura ancora in prova, sale in dieci volumi insieme alle righe (il booklet della notte da 11.433 a 12.640).

Limiti:
- una preferenza non è velocità di lettura: una prova tipo MNREAD non si è fatta;
- per variante i campioni sono piccoli (5-8 coppie decise);
- il box in tondo resta a 10 pt, sotto il corpo a 10,8: questa combinazione precisa non è stata votata;
- il fascicolo 2 confrontava le varianti con la base a 10,2: con la base nuova quei voti valgono come direzione, non come misura.
