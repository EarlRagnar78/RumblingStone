# R-304 · mutmut su formule e parser

## In breve, per Jfs

`mutmut` rompe il codice apposta, un pezzetto alla volta, e guarda se le prove
se ne accorgono. Un «mutante sopravvissuto» è un guasto che nessuna prova vede.

Sui quattro file provati i guasti inventati sono 358. Prima ne passavano
inosservati **131**, dopo **21**. Ho aggiunto 22 prove in
`scripts/tests/test_mutazioni_r304.py`. I 21 rimasti in pratica non contano: non
cambiano il risultato (`utf-8` scritto `UTF-8`), toccano solo il testo di
commenti e messaggi, oppure contano solo se manca la cartella del repo.

Il buco più serio era nel controllo delle formule: con un guasto di una parola
(`or` che diventa `and`) una chiamata a una funzione vietata passava il
controllo senza segnalazioni, e le prove restavano verdi. Ora c'è una prova.

Nessun difetto trovato nel codice com'è oggi: sono cambiate solo le prove.
La CI esegue solo un giro piccolo, su `dmcore/config.py`, per sapere che lo
script parte ancora; non mette soglie e non blocca.

## Come rifarlo

```bash
python3 -m venv /tmp/venv-r304 && . /tmp/venv-r304/bin/activate
pip install -r requirements-dev.txt          # mutmut==3.10.0
D=plans/esperimenti/standard-vs-custom-2026-12-21
SENZA_NUOVI=1 $D/mutmut-giro.sh              # conto «prima»
$D/mutmut-giro.sh                            # conto «dopo»
cd /tmp/mutmut-r304.XXXXXX                   # la cartella stampata alla fine
mutmut results                               # i sopravvissuti
mutmut show <nome>                           # il guasto di uno
```

Lo script lavora su una copia in `/tmp`, quindi nel repo non restano
`mutants/` né cache. Nella copia fa tre cose che il repo non vuole:

- rinomina `scripts/` in `src/` con un link `scripts -> src`. mutmut dà ai
  moduli il nome del percorso e toglie solo il prefisso `src.`, mentre le prove
  importano `dmcore.formule`;
- toglie i `@cache` di `formule.py`, perché mutmut 3 non muta le funzioni
  decorate e `_formule` (il caricamento e il controllo delle formule) sarebbe
  rimasta fuori;
- scrive il `setup.cfg` con la configurazione. Nel repo non ce n'è una.

Documentazione letta: il README di mutmut 3 su GitHub (`boxed/mutmut`) e il
sorgente di 3.10.0 (`configuration.py`, `file_mutation.py`, `file_utils.py`).

## Numeri

Python 3.13, 4 processi, sopravvissuti su mutanti generati.

| Bersaglio | Mutanti | Sopravvissuti prima | Dopo |
|---|---|---|---|
| `scripts/dmcore/formule.py` | 187 | 60 | 4 |
| `scripts/dmcore/config.py` (R-301) | 55 | 24 | 12 |
| `scripts/suggest_map.py`, `leggi_template` e `load_templates` (R-301) | 36 | 14 | 3 |
| `scripts/tools_manifest.py`, `validate` e `_percorso` (R-302) | 80 | 33 | 2 |
| Totale | 358 | 131 | 21 |

Nessun timeout e nessun mutante senza prove. Il conto «prima» è lo stesso (131)
aggiungendo alle prove `ALTRE="determinism mcp_server storico
verificatori_in_ci prova_del_nove_2"`.

Tempo per giro, compresa la copia: **1 min 50 s - 2 min** il «prima»,
**1 min 02 s** il «dopo» (misurati con `time`).

## Che cosa contava

- `formule.py`: la chiamata vietata che passava il controllo; una formula
  difettosa che si caricava senza errore; la radice passata a `formule`,
  `formula` e `problemi` ignorata; `problemi` che si fermava al primo plugin o
  alla prima formula difettosa; un plugin senza formule.
- `config.py`: riscrivere un gruppo già scritto; la riga `group: nome` nel file;
  lettura e scrittura in UTF-8 quando la codepage di sistema non lo è; errori
  che dicono quale file.
- `suggest_map.py`: `_file` e `_id` di ogni template; un template rotto
  segnalato su stderr e non su stdout; UTF-8.
- `tools_manifest.py`: ogni errore dice tool e campo; una voce che non è un
  oggetto non ferma le altre; la soglia di 20 caratteri di `use_case`; l'uscita
  con 2 senza `jsonschema`, provata anche dentro il processo.

## I 21 rimasti, e perché

| Quanti | Guasto | Perché resta |
|---|---|---|
| 3 | `utf-8` diventa `UTF-8` (`config` 2, `suggest_map` 1) | equivalente |
| 3 | `_valutatore`: `previously_parsed` tolto o `None`, espressione `None` | equivalente sul risultato: l'albero già analizzato o la rianalisi danno lo stesso numero |
| 1 | `default_flow_style=False` tolto | equivalente: è il valore predefinito di `safe_dump` |
| 1 | `use_case`, `or ""` diventa `or "XXXX"` | equivalente: un `use_case` di quattro lettere è già bocciato |
| 3 | `mkdir(parents=...)` in `write_group` | conta solo se la radice del repo non esiste |
| 6 | maiuscole nel commento di testa di `group.yaml` | testo per chi legge il file |
| 4 | maiuscole o `XX` intorno a un messaggio (`leggi_template` 2, `validate` 1, elenco di `formula` 1) | una prova sul testo intero si romperebbe a ogni ritocco |

## Limiti

- mutmut muta solo dentro le funzioni. Le costanti di modulo (`NODI`,
  `OPERATORI`, `FUNZIONI`, `CAPACITA`) non sono contate: la lista bianca delle
  formule la provano le 50 espressioni ostili di `test_formule.py`.
- Le prove usate sono una scelta, scritta nello script. La suite intera non
  gira nella copia: `test_mcp_sola_lettura`, `test_verifica_sezione6` e
  `test_tool_decidono` controllano il repo vero e lì falliscono.
- Di `tools_manifest.py` si mutano solo le funzioni di R-302. Copertura, emit e
  riga di comando non sono misurati.
- La prova della codepage sostituisce `io.text_encoding`, che `pathlib` usa in
  Python 3.13: simula il portatile non UTF-8, non lo è.
- `@cache` tolto nella copia: il conto vale per la logica, non per il
  comportamento della cache.
- Il punteggio dice che una prova si accorge del guasto, non che la regola di
  gioco sia giusta.
