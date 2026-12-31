# ADR-0172 — I prompt media hanno un albero per arco e un indice generato

**Stato**: accettata (2026-12-05)
**Data**: 2026-12-05
**Decisione-fonte**: richiesta di Jfs del 5/12 (trovare tutti i prompt media, renderli pronti per Gemini, mappare le lacune, riordinarli in un albero ricercabile e collegato agli archi); per la scena di ARC06, scelta di Jfs su card del 5/12 (due clip).
**Rapporti**: estende [ADR-0015](ADR-0015-standard-prompt-immagine.md) ai prompt di video e musica; lascia in vigore la sua §5 e MS-0312 (i riferimenti di stile alle opere restano nei prompt); [ADR-0005](ADR-0005-confini-ip-uso-non-commerciale.md) per i confini IP; nodo R-167.

## Contesto

`campaign/ai-media-prompts/` era piatta: un indice e undici file numerati, uno per arco più i ritratti. Misurato su main (0a10f40f), prima del lavoro:

- gli undici video chiedevano tutti 15-30 secondi, mentre Omni di Gemini ne fa da 3 a 10;
- nessuna nota di musica dava tempo, durata o «no vocals»;
- il vecchio indice contava sei immagini per ARC07 e il file ne ha cinque;
- dalla cartella di un arco non si arrivava ai suoi prompt, e dai prompt non si tornava all'arco;
- il vecchio indice consigliava «in the style of Alan Lee» e «Frazetta lighting», cioè la forma che ADR-0015 §5 vieta per gli artisti viventi.

Tre file di prompt per immagini (due di ARC07 e uno del Drappo di Tarsilia) li leggono `comfyui_batch.py`, `extract_scene_prompts.py` e i loro test dal percorso in cui stanno.

## Decisione

1. L'albero è `campaign/ai-media-prompts/archi/ARCnn-<slug>/` (un file `ARCnn-prompt-media.md` per la scena e le immagini, un `ARCnn-schede-video-musica.md` per i prompt pronti), più `personaggi/` e `LEGGIMI.md` come guida. Gli spostamenti sono `git mv`, perché la storia dei file resta.
2. Ogni file porta un front matter `prompt_media` (ambito, arco, cartella, rimando, tipi, motori, stadio, id, conteggi). `scripts/indice_prompt.py` lo legge, scrive `INDICE.md` e con `--check` boccia indice vecchio, campi mancanti o fuori dai valori ammessi, rimandi e cartelle inesistenti, id doppi o fuori forma, e un `*/Immagini/PROMPT-*.md` che non sia nel registro. `--cerca TERMINE` cerca negli id, nei titoli e nel testo.
3. I tre file letti dagli script restano dove sono e stanno in `registro-esterni.json`. Il Drappo non rimanda alla campagna: è un modulo autosufficiente.
4. Il collegamento va nei due sensi: ogni cartella d'arco ha un `PROMPT-MEDIA.md` che rimanda all'albero, e ogni file dell'albero ha la riga «Dove si usa». Un `rimando` null è ammesso solo con `motivo_senza_rimando`.
5. I prompt di video e musica sono in inglese, nel formato dei motori (video Omni da 8 secondi, 16:9, 720p, da un fotogramma con «Animate this image»; musica Lyria da 30 secondi, strumentale), e identici per Gemini e per i motori aperti (Wan2.2 TI2V-5B, ACE-Step 1.5) per confrontarli uno contro uno.
6. Lo strumento nasce nel canale testing, con passo non bloccante in CI. Passa a stable dopo 14 giorni e 10 esecuzioni su main senza falsi allarmi, con l'ok del DM. PyYAML è già in `requirements.txt`: nessuna dipendenza nuova.
7. Non si tolgono nomi di opere dai file esistenti (MS-0312). Si toglie dalla guida il consiglio sugli artisti viventi. Le uscite generate restano fuori dal repo e non si trasmettono a chi non è presente.

## Le conseguenze

Quello che si guadagna: un prompt si trova per arco, per tipo o per parola; un file nuovo che non rispetta lo schema fa rosso; l'indice non si scrive a mano e quindi non invecchia in silenzio (il vecchio contava male ARC07). I prompt di video e musica sono eseguibili, e la direzione futura di un lettore audio e video ha un dato da cui partire, con gli id `v-` e `m-`.

Quello che si paga: tre file restano fuori dall'albero e ricordarsi del registro è un passo in più, anche se `--check` lo impone; un percorso cambiato in una quindicina di file, con i rimandi vecchi lasciati solo in CHANGELOG, MEMORIA-STORICA e negli `.hb.md` generati (si rigenerano, non si toccano a mano); uno strumento in più da mantenere, nel canale testing finché non ha le sue corse.

## Alternative scartate

- **Lasciare l'albero piatto.** Costo zero, ma i problemi misurati (nessun collegamento, indice sbagliato) restano, e i nuovi prompt di video e musica non hanno dove stare.
- **Spostare anche i file che gli script leggono.** Un indice completo senza registro, ma bisognava cambiare `comfyui_batch.py`, `extract_scene_prompts.py` e i test, per un guadagno che il registro dà già.
- **Un database o un file JSON centrale al posto del front matter.** Il dato starebbe lontano dal prompt e divergerebbe al primo spostamento; il front matter viaggia col file.

## Aggiornamento 2026-12-23 · Promozione a stable

Ok di Jfs su card (ADR-0099, addendum dello stesso giorno). `indice_prompt.py --check` è nel canale stable: un indice non aggiornato ferma
il merge.
