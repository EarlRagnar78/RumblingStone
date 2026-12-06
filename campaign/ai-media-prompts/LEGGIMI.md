# Prompt media della campagna: come si usano

Forma: guida pratica (ADR-0123).

Qui stanno i prompt per immagini, video e musica della campagna. Ogni arco ha la sua cartella, i personaggi la loro, e [`INDICE.md`](INDICE.md) li elenca tutti con tipo, motore, stadio e identificativi. Le regole di scrittura dei prompt d'immagine sono in [ADR-0015](../../plans/adr/ADR-0015-standard-prompt-immagine.md); la scelta dell'albero e dell'indice è in [ADR-0172](../../plans/adr/ADR-0172-i-prompt-media-hanno-un-albero-e-un-indice.md).

## A cosa serve l'albero

Prima c'erano un indice e undici file piatti, e i prompt di un arco non si trovavano dalla cartella dell'arco. Ora si arriva da due parti: dalla cartella dell'arco (il suo `PROMPT-MEDIA.md` rimanda qui) e da qui verso l'arco (ogni file ha una riga «Dove si usa»). Un prompt si cerca per arco, per tipo o per parola, senza aprire dodici file.

## La struttura

```
campaign/ai-media-prompts/
├── LEGGIMI.md                  questa guida (non è nell'indice)
├── INDICE.md                   generato, non si modifica a mano
├── registro-esterni.json       i file di prompt che restano fuori dall'albero
├── archi/ARCnn-<slug>/
│   ├── ARCnn-prompt-media.md          scena, lore, prompt d'immagine e note
│   └── ARCnn-schede-video-musica.md   prompt pronti per video e musica
└── personaggi/pg-villain-png-creature.md   ritratti di PG, villain, PNG e creature
```

`ARCnn-prompt-media.md` è la fonte della scena: contesto lore, prompt delle immagini di sessione, note. `ARCnn-schede-video-musica.md` ne è la traduzione per il motore, con i prompt da incollare. Dove cambia la scena si corregge la fonte, poi la scheda.

Tre file restano dove sono, perché uno script o un test li legge dal loro percorso: `07_il Portale Della Forgia Eterna/Immagini/PROMPT-IMMAGINI-07ILP.md` (lo rigenera `extract_scene_prompts.py`), `07_…/Immagini/PROMPT-RITRATTI-E-TAVOLE-ARC07.md` e il file d'immagini del Drappo di Tarsilia (letti da `comfyui_batch.py`). Stanno in `registro-esterni.json` e compaiono nell'indice. Il Drappo è un modulo autosufficiente e non rimanda alla campagna. Ogni nuovo `*/Immagini/PROMPT-*.md` va nel registro: `indice_prompt.py --check` boccia quello che manca.

Gli ARC07 hanno cinque immagini nel file dell'arco, più le 131 estratte nel file generato e le 13 tavole dei ritratti.

## Lo schema `prompt_media`

Ogni `.md` dell'albero (tranne `LEGGIMI.md` e `INDICE.md`) comincia con un front matter YAML sotto la chiave `prompt_media`:

```yaml
---
prompt_media:
  ambito: arco
  arco: ARC06
  cartella: "06_Stanza-corona-di-adamantio/"
  rimando: "06_Stanza-corona-di-adamantio/PROMPT-MEDIA.md"
  tipi: [video, musica]
  motori: [gemini-omni, gemini-lyria, wan2.2-ti2v-5b, ace-step-1.5]
  stadio: pronto
  id: [v-arc06a-corona, v-arc06b-caduta, m-arc06-corona]
  fonte: ARC06-prompt-media.md
---
```

| Chiave | Valori |
|---|---|
| `ambito` (obbligatoria) | `arco`, `personaggi`, `stand-alone` |
| `arco` (obbligatoria) | `ARCnn` per gli archi; `tutti` o un'altra stringa per gli altri ambiti |
| `cartella` (obbligatoria) | la cartella del repo a cui i prompt servono; deve esistere |
| `rimando` (obbligatoria) | il file di quella cartella che rimanda qui; deve esistere e contenere un link a `campaign/ai-media-prompts/` |
| `tipi` (obbligatoria) | lista da `immagine`, `video`, `musica`, `note-musica` |
| `motori` (obbligatoria) | lista libera: `gemini-omni`, `gemini-lyria`, `wan2.2-ti2v-5b`, `ace-step-1.5`, `comfyui-flux`, `generico` |
| `stadio` (obbligatoria) | `bozza`, `pronto`, `provato` |
| `id` | lista di identificativi `v-arcNN-<nome>` (video) e `m-arcNN-<nome>` (musica); il numero è quello dell'arco, e l'id non si ripete in tutto l'albero |
| `immagini`, `video` | conteggi interi, dove non si ricavano dagli id |
| `fonte` | il file della stessa cartella da cui la scheda deriva |

Un file senza rimando (lo stand-alone, per esempio) scrive `rimando: null` e aggiunge `motivo_senza_rimando: "…"` con la ragione. Senza il motivo il controllo boccia.

Gli stadi hanno un senso preciso. `bozza`: il prompt c'è, nessuno l'ha eseguito. `pronto`: ha il formato del motore ed è incollabile. `provato`: è stato eseguito e l'esito è stato giudicato col gate di rifiuto (vedi sotto).

## Rigenerare, controllare, cercare

```bash
python3 scripts/indice_prompt.py            # riscrive INDICE.md
python3 scripts/indice_prompt.py --check    # esce 1 se l'indice è vecchio o l'albero è storto
python3 scripts/indice_prompt.py --cerca Corona   # id, titoli e righe di testo che contengono il termine
```

`--check` boccia: indice assente o non aggiornato, front matter mancante o rotto, campo obbligatorio assente o fuori dai valori ammessi, `cartella` o `rimando` che non esistono, id fuori forma o doppio, `fonte` inesistente, un file del registro che non c'è, un `*/Immagini/PROMPT-*.md` che non è nel registro. In CI gira come passo non bloccante, in canale testing.

Dopo aver aggiunto o spostato un file: si scrive il front matter, si lancia lo script senza opzioni, si guarda il diff di `INDICE.md` e poi `--check`. Con `git mv` per gli spostamenti, perché la storia resta.

## Come si usano i prompt

I prompt di video e musica sono in inglese e uguali per i servizi Gemini e per i motori aperti, così il confronto è uno contro uno. Si incolla il blocco com'è.

| Per | Gemini | Motore aperto, stesso testo |
|---|---|---|
| Immagine | Nano Banana (la scheda d'immagine, con le note di scala) | ComfyUI con FLUX (`comfyui_batch.py`) |
| Video | Omni: 8 secondi, 16:9, 720p, partendo da un fotogramma; il prompt comincia con «Animate this image» | Wan2.2 TI2V-5B |
| Musica | Lyria: 30 secondi, strumentale | ACE-Step 1.5 |

Il video parte sempre da un'immagine già approvata dell'arco: la si carica come fotogramma, poi si incolla il prompt. Omni accetta clip brevi, e per questo i prompt video sono scritti per 8 secondi: una sola azione di camera, un solo movimento. Le musiche dichiarano durata, tempo e «no vocals».

Un arco può avere più clip quando lo spoiler lo chiede. ARC06 ne ha due: l'introduzione, che non mostra la caduta di Hella, e il riepilogo, che la mostra e va fatto vedere solo dopo la serata in cui accade.

I motori aperti girano in locale o sui motori GPU gratuiti orchestrati da `gpu_orchestra.py` ([ADR-0167](../../plans/adr/ADR-0167-i-motori-gpu-gratuiti-si-orchestrano-con-uno-scheduler-piccolo-e-nostro.md)). Servizi che chiedono carta di credito non si usano.

## Le regole che valgono su ogni prompt

1. **Riferimenti di stile.** Nei prompt del repo restano i nomi delle opere come riferimento di stile (film, libri, giochi): senza, il motore inventa di più (MS-0312, scelta di Jfs del 4/12). Resta il confine di [ADR-0015](../../plans/adr/ADR-0015-standard-prompt-immagine.md) §5: mai «by <nome>» né «in the style of <artista vivente>», mai immagini altrui come riferimento. Dove serve una maniera pittorica si descrive: pennellata, luce, palette, epoca.
2. **Le uscite non entrano nel repo.** Le immagini, i video e i brani generati restano fuori dal repo pubblico; nel repo stanno i prompt, il nome del motore e l'esito del confronto. Il perché è nei confini IP di [ADR-0005](../../plans/adr/ADR-0005-confini-ip-uso-non-commerciale.md). Un video o un brano non si trasmette a chi non è al tavolo, nemmeno a chi segue la campagna da lontano.
3. **Spoiler.** Il destinatario fa parte del prompt: l'introduzione di un arco non mostra il suo finale, e il riepilogo si mostra dopo la serata. Dove i due momenti sono diversi, le clip sono due.
4. **Il lore.** Faerûn, 1372 DR, niente quinta edizione, niente Spellplague, niente elementi dopo il 1385 DR. Un prompt che contraddice `campaign/state.md` si corregge alla fonte.
5. **Testo e rune.** Nessuna scritta nell'immagine né nel video: i modelli le inventano e in un libro stampato tradiscono la generazione.

## Tecniche e agenti

Per generare un set d'immagini che si somigli e per decidere quali tenere si usano la skill `rumblingstone-art-direction` e l'agente `art-director`: bibbia visiva, scheda-personaggio copiata parola per parola in ogni prompt in cui compare, lock tecnici (seme, luce, camera), brief d'inquadratura con la funzione narrativa. Per eseguire i prompt c'è [`GUIDA-IMMAGINI.md`](../../docs/how-to/GUIDA-IMMAGINI.md).

Il **gate di rifiuto** vale per le immagini e, adattato, per i video: si butta e si rigenera se le mani sono sbagliate a grandezza di stampa, se la luce non viene da dove dice il prompt, se il personaggio non somiglia alla sua scheda, se compare testo, se la simmetria è troppo perfetta, o se l'immagine è corretta e non dice niente. Un'intera clip si butta anche per un movimento di camera che il prompt non chiedeva. Il gate si applica il giorno dopo la generazione, non alla fine della sessione. Il confronto fra motori si fa alla cieca; un prompt passa a `provato` solo dopo.

Per cercare un prompt già scritto prima di scriverne uno nuovo: `python3 scripts/indice_prompt.py --cerca TERMINE`.
