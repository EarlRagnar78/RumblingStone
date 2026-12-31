# Strumenti della misura di R-169

Gli script con cui sono state prese le misure del §5 di [`../RICERCA.md`](../RICERCA.md). Sono una prova, non entrano in `scripts/` e nessuna CI li lancia. Servono PyMuPDF e il pacchetto Python `typst` fissato in `requirements.txt` (0.15.2); i font sono quelli del tema.

| Script | Che cosa fa |
|---|---|
| `vedove_orfane.py` | legge le righe di un PDF a due colonne e le ordina per colonna (`analyse`) |
| `wo_geo.py` | il rilevatore di vedove e orfane, solo geometria, sopra `analyse` |
| `sintetico.py` | compila 8 PDF sintetici con typst in `sint/`: 4 con i costi di default, 4 con `widow: 0%, orphan: 0%` |
| `verita_sint.py` | conta vedove e orfane vere nei PDF sintetici, dalle parole marcate `pNwK` |
| `prova_sint.py` | confronta il rilevatore con la verità dei sintetici |
| `riempimento.py` | quota della gabbia coperta da testo, immagini e campiture per pagina (varianti B, L e D) |
| `kaggle_giudice_vlm.py` | il giudice VLM della prova a verità nota, da lanciare come kernel Kaggle privato: segnaposto `@@MODELLO@@`, `@@REVISIONE@@`, `@@CFG@@` (`diretto,cot`), `@@LATO@@` |
| `misura_vlm.py` | il conto in locale: coppie giuste su 20 contro `CHIAVE-PROVA.json`, limite basso di Wilson, inversioni d'ordine, esito per tipo di peggioramento |

Per rifare la misura, da questa cartella:

```bash
mkdir -p sint && python3 sintetico.py
python3 verita_sint.py && python3 prova_sint.py
python3 wo_geo.py BOOKLET.pdf vedove.json
python3 riempimento.py BOOKLET.pdf riempimento.json
```

I PDF dei booklet misurati il 2026-12-05 sono in `/mnt/project-files/booklet-arc07-2026-12-03/`, fuori dal repo; le uscite JSON di quella corsa sono in `/mnt/project-files/giudice-impaginazione-2026-12-05/`.

## La prova a verità nota

Le coppie si fanno con `scripts/varianti_stampa.py MANIFEST --prova --coppie 5`: il tema compila la base e quattro versioni peggiorate (input typst `prova` per margini, titoli e riquadro; interlinea a 0.15em), e per ogni coppia scrive due PNG in ordine casuale, con le immagini coperte da un rettangolo grigio. La chiave (`CHIAVE-PROVA.json`) resta in locale: su Kaggle salgono solo le PNG, come dataset privato. Il kernel scrive un jsonl per configurazione in `/kaggle/working/giudice/`, che `misura_vlm.py CHIAVE-PROVA.json USCITE/` confronta con la chiave. La soglia del piano è 16 coppie su 20.

I pesi del giudice vengono dal modello ufficiale su Kaggle Models: nel `kernel-metadata.json` va `"model_sources": ["qwen-lm/qwen-3-vl/transformers/8b-instruct/1"]` (Apache 2.0, stessi file e dimensioni della revisione Hugging Face `0c351dd0`, verificato il 2026-12-13). Il 13/12 da Kaggle Hugging Face non scaricava un byte, nemmeno con Xet spento o con un token; il kernel prova Hugging Face solo se il modello non è montato.

Prima di installare o scaricare, il kernel controlla gli ingressi e si ferma con il motivo scritto in `riepilogo.json`: 20 coppie montate, e il modello montato oppure un `HF_TOKEN`, letto dall'ambiente o dai Kaggle Secrets e mai stampato. Le versioni sono fissate (transformers 4.57.6, huggingface_hub sotto 1.0, bitsandbytes sotto 0.52), e torch e torchvision restano quelli di Kaggle grazie a un file di vincoli. La prova a secco in locale gira senza GPU: `RS_RADICE=<radice finta con input/> RS_SOLO_CONTROLLI=1 python3 giudice.py`.

Il primo run del 13/12 (configurazioni `diretto,cot`) non ha passato la soglia: 13 e 4 coppie su 20. Il giudice sceglieva per posizione (in diretta la seconda pagina 34 volte su 40, col ragionamento la prima 109 su 120), e scambiando l'ordine il verdetto si capovolgeva in 14 e 17 coppie su 20. Il secondo tentativo usa `affiancate,punto`: le due pagine in un'immagine sola, e il voto da 1 a 9 di ogni pagina presa da sola, che non ha un ordine. Se anche questo resta sotto 16, l'impaginazione si misura con le misure fisse di `misura_stampa.py`.
