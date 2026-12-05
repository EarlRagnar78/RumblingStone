# «Parti da grep»: una frase nel prompt di sistema non fa risparmiare token

Prova del 3 dicembre 2026, nodo R-016, per il confronto Serena in
[ADR-0160](../../../adr/ADR-0160-serena-si-prova-prima-di-adottarla-e-headroom-si-scarta-per-i-thread.md).
Il coordinatore ha chiesto un controllo che non usa Serena: se basta dire
all'agente di cercare con `Grep` e di leggere solo le righe che servono, il
consumo sul codice scende da solo?

Esito: nessun effetto misurabile. Il totale scende dell'1,9%, ma l'intervallo
di confidenza al 95% va da -10,1% a +5,6% e include lo zero. La frase non si
adotta come regola. Non vuol dire che `grep` sia peggio di Serena o di altro:
vuol dire che questa prova, con questa dimensione, non vede differenza.

## Il disegno

Due bracci, senza Serena in nessuno dei due:

- **A**, controllo: `claude -p` come viene.
- **G**: lo stesso comando con `--append-system-prompt` e la frase «Per il
  codice: cerca con Grep il nome del simbolo e leggi solo l'intervallo di righe
  che serve (Read con offset e limit); non leggere interi file.»

Il comando di entrambi: `claude -p --model sonnet --output-format stream-json
--verbose --permission-mode acceptEdits`, con `Read`, `Grep`, `Glob`, `Edit` e
`Bash(python3:*)` consentiti. Ogni braccio lavora in un worktree proprio dello
stesso commit (`6f038ac6`), ripulito prima di ogni run. Cinque ripetizioni per
quattro compiti per due bracci fanno 40 run, con l'ordine dei bracci alternato
a ogni cella.

I compiti, tutti su `scripts/misura_contesto.py`:

| Compito | Che cosa chiede | Verifica |
|---|---|---|
| T1 | chi chiama `leggi_context`, con file e righe; sola lettura | la risposta nomina `misura_contesto.py` e dà numeri di riga |
| T2 | aggiungere a `avvio` il parametro `timeout: int \| None = None` | `ast` trova la firma con `timeout` |
| T3 | correggere nel codice un bug seminato in `scegli`, dentro `nuovo_tetto` ([`bug-T3.patch`](bug-T3.patch)) | `pytest` verde su `test_aggiorna_tetto_abbassa_e_non_alza_senza_forza` |
| T4 | rinominare `doppie` in `skill_doppie` | `def skill_doppie(` presente e nessun residuo di `doppie` negli script |

La metrica è `cache_read + cache_write + output` dall'evento `result` di ogni
run, la stessa di `misura_contesto.py --avvio`. Prima di ogni ottavo run
`contatore_token.py` controlla il gradino: la prova si ferma se esce dal
gradino 0, cioè sopra 0,38 di settimana e 0,57 delle cinque ore (soglie di
stop: 0,70 e 0,75). Non si è fermata.

## I numeri

Token per compito, mediana e media delle cinque ripetizioni.

| Compito | A mediana | G mediana | Δ mediana | A media | G media | corretti A / G |
|---|---|---|---|---|---|---|
| T1 | 114.006 | 114.151 | +0,1% | 114.015 | 114.149 | 5/5 · 5/5 |
| T2 | 229.311 | 229.777 | +0,2% | 217.941 | 218.108 | 5/5 · 5/5 |
| T3 | 359.088 | 354.882 | -1,2% | 395.117 | 333.260 | 5/5 · 5/5 |
| T4 | 233.895 | 289.715 | +23,9% | 235.452 | 278.812 | 5/5 · 5/5 |

Totale: A 4.812.630, G 4.721.647 token (-1,9%). Costo: A 2,60 dollari, G 2,57.
Intervallo di confidenza al 95% sul totale, bootstrap con 5.000
ricampionamenti per cella: da -10,1% a +5,6%.

Chiamate di strumento sui 20 run per braccio:

| Braccio | Grep | Read | Edit | Bash |
|---|---|---|---|---|
| A | 21 | 4 | 32 | 30 |
| G | 29 | 15 | 30 | 15 |

Venti run su venti sono corretti in entrambi i bracci.

Distribuzioni dove la media inganna:

- T3 A: 356.811, 358.244, 359.088, 360.543, **540.900**. La media di T3 (-15,7%
  a favore di G) viene tutta dal valore a 540.900; la mediana dà -1,2%.
- T3 G: 295.535, 297.463, 354.882, 358.225, 360.197.
- T4 A: 231.307, 231.804, 233.895, 240.023, 240.232.
- T4 G: 234.930, 289.612, 289.715, 289.791, 290.013. Quattro run su cinque
  stanno intorno a 290.000, contro i 231.000-240.000 di A.

## Che cosa dicono

- T1 e T2 sono pari: una ricerca di un simbolo e una modifica su una funzione
  costano uguale con o senza la frase. A cerca già con `Grep` e legge poco,
  senza che glielo si chieda.
- T3 non si legge: senza l'outlier di A le due distribuzioni si sovrappongono.
- T4 va contro la frase: con G l'agente fa più `Grep` e più `Read` (15 contro
  4 `Read` in totale) e meno `Bash`, e il rinomino costa di più. La causa non
  è stata cercata. Un controllo a campione di due run (A-T4-1 e G-T4-2) non
  conferma l'ipotesi più ovvia, un rinomino in blocco con `sed` da una parte e
  a pezzi dall'altra: A ha usato tre `Edit`, G un `sed` e poi `Edit`. Con
  cinque ripetizioni non si distingue da una scelta di percorso.

## Limiti

- Cinque ripetizioni per cella. La varianza di percorso è alta (l'outlier di
  T3 è il 50% sopra la mediana) e l'intervallo lo mostra: largo quindici
  punti.
- Un solo modello, `sonnet`; non si sa se `opus` si comporti allo stesso modo.
- Quattro compiti sintetici, tutti su un file solo e su un solo repo. Non
  coprono una ricerca che attraversa molti file, dove il guadagno di un
  indice simbolico dovrebbe vedersi di più.
- La verifica di T1 è lasca: controlla che la risposta nomini il file e dia un
  numero di due o tre cifre, non che le righe siano giuste.
- Un solo giorno e un solo commit; nessun confronto con Serena nello stesso
  giro. Il confronto con Serena sta nell'esperimento della #620 e nella sua decisione, [ADR-0168](../../../adr/ADR-0168-serena-non-si-adotta-in-claude-code.md).

## Come si rilancia

Servono due worktree dello stesso commit, `g-A` e `g-G`, e il `claude` CLI
autenticato. Dalla radice del repo:

```bash
git worktree add /percorso/wt/g-A <commit>
git worktree add /percorso/wt/g-G <commit>
python3 plans/esperimenti/serena-ab-2026-12-03/grep/g-driver.py \
    --repo . --worktrees /percorso/wt --out /percorso/grezzi
```

`g-run.py` esegue un solo run
(`g-run.py A T3 1 /percorso/wt/g-A --out /percorso/grezzi`). Ogni run scrive il
suo `jsonl` in `--out` e una riga di sintesi su `risultati.jsonl`. Il driver
controlla il contatore dei token e si ferma, con uscita 3, se esce dal gradino 0.
Per T3 il bug si applica con `git apply bug-T3.patch`, che vale sul commit
`6f038ac6`: su un commit più recente `misura_contesto.py` può essere cambiato e
la patch va rifatta.

La tabella di sopra si ricostruisce dai `jsonl` grezzi sommando
`cache_read_input_tokens`, `cache_creation_input_tokens` e `output_tokens`
dell'evento `result`; il bootstrap è un ricampionamento con reinserimento
delle cinque ripetizioni di ogni cella, 5.000 volte.

## Dove stanno i grezzi

I 40 `jsonl` e `risultati.jsonl` (4,9 MB) restano fuori dal repo, in
`/mnt/project-files/serena-ab-2026-12-03/grep/grezzi/`.
