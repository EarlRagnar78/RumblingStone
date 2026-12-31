# Riferimento dei plugin di `dm.py`

> Forma: **riferimento** (Diátaxis). Descrive il contratto di `plugin.toml`
> come è oggi in codice (R-312). Il perché è in
> [ADR-0193](../../plans/adr/ADR-0193-dm-py-e-un-nucleo-piccolo-con-plugin-accesi-da-un-file.md).
> Non confonderlo con i plugin di sistema di gioco
> ([riferimento](RIFERIMENTO-PLUGIN-DI-SISTEMA.md)), che sono dati.

## Che cosa è un plugin

Una cartella del repo con un file `plugin.toml`, un modulo Python con gli hook
e un verificatore. Esistono il contratto e il suo validatore (R-312), l'elenco
`integrazioni.toml` con il caricatore (R-236) e `dm.py doctor` per plugin (R-313). Per accendere, scrivere e provare un plugin passo per passo c'è la [guida](../how-to/GUIDA-PLUGIN-DI-DM.md) (R-318).
Un plugin si carica solo se `integrazioni.toml` lo elenca con
`attivo = true`; `plugin-esempio/` mostra la forma ed è spento.

## Accendere un plugin: `integrazioni.toml` (R-236)

Ogni tabella `[plugin.NOME]` ha `attivo` (booleano) e `cartella` (relativa alla
radice del repo, solo `plugins/<nome>` o `plugin-esempio`). `NOME` coincide col
`nome` del `plugin.toml`; `nucleo` è riservato al motore. Lo schema è
`scripts/schemas/integrazioni.schema.json`; il file ha ogni chiave spiegata da un
commento. Un plugin spento o non elencato non esegue una riga del suo codice: i
suoi comandi entrano nel registro leggendo `plugin.toml`, che è un dato, e solo
se il plugin è acceso. `attivo` vale solo come booleano `true`: una stringa come
`"no"` non accende niente e `integrazioni --check` la segnala.

```
python3 scripts/dm.py integrazioni                    # elenco
python3 scripts/dm.py integrazioni abilita esempio    # o disabilita
python3 scripts/dm.py integrazioni --check [--json]   # esce 1 con file e riga di ogni difetto
python3 scripts/dm.py integrazioni --check-commenti   # esce 1 se una chiave del file non ha «Esempio: chiave = …» (R-318)
```

`abilita` e `disabilita` riscrivono solo la riga `attivo`, lasciano commenti e
terminatori di riga, ricontrollano il testo con lo schema prima di scrivere e
scrivono con un file temporaneo e `os.replace`.

## Il caricamento (R-236)

- `importlib.util.spec_from_file_location`, solo per un plugin elencato e acceso,
  con la cartella nel formato dello schema e sotto `plugins/` o `plugin-esempio/`;
  `..`, percorsi assoluti e collegamenti simbolici (anche di una cartella
  intermedia) sono rifiutati, e il modulo deve essere un file della cartella.
- Gli entry point non si usano (ADR-0193: in un clone senza installazione ne
  trovano 0 su 10 e accettano `os:system`).
- pluggy 1.6.0 sta in `scripts/dmcore/_vendor/pluggy/` con versione e sha256 per
  file in `LIBRERIE.toml` (un test li ricontrolla) e gestisce solo gli hook
  `dm_registra`, `dm_verifica`, `dm_su_sessione_chiusa`, `dm_su_spegnimento` e `dm_su_accensione` (R-317). La chiave `strumenti` elenca i tool del manifest che il plugin possiede; `comandi` è facoltativa se c'è almeno un tool in `strumenti`. Il pluggy del sistema
  (quello di pytest) è un altro pacchetto e non si mescola.
- Il modulo ha il nome `dm_plugin_NOME` in `sys.modules`. Un modulo che lancia
  un errore diventa un errore di caricamento che nomina il plugin.

Limiti dichiarati. Il percorso del file è chiuso, il contenuto no: un plugin
acceso gira con tutti i privilegi di `dm.py` e può importare i moduli di
`scripts/`. Fra il controllo del percorso e l'esecuzione c'è una finestra
(TOCTOU) che conta solo per chi può già scrivere nel repo. I due piloti, ComfyUI
(in `plugins/immagini`) e l'editor Homebrewery (in `plugins/homebrewery`),
passano da qui.

## Nomi e firme degli hook (R-309)

Nomi e argomenti degli hook li controlla pluggy, sul modulo caricato e senza
chiamare nessun hook: una funzione `dm_*` scritta nel modulo con un nome che non
è fra i cinque (`dm_verfica`) o con un argomento senza default che la specifica
non ha è un difetto. Argomenti in meno, o in più con un default, sono ammessi:
è la regola di pluggy.

Il controllo gira in tre posti: `dm.py doctor` (controllo `NOME.hook` in stato
`errore`), il test di contratto, che passa dal verificatore, e `gestore()`, che
lancia `PluginValidationError`. `integrazioni --check` non lo fa, perché non
esegue il codice dei plugin; `abilita` e `disabilita` nemmeno.

`dm_registra` e `dm_su_sessione_chiusa` sono dichiarati e controllati, ma oggi
nessun comando di `dm.py` li chiama: un plugin che li implementa non ottiene
niente.

## Il verificatore e `doctor` (R-313)

`dm_verifica()` restituisce una lista di `{controllo, stato, motivo, luogo}`.
`stato` è `ok`, `avviso`, `errore` o `saltato`: `saltato` è un controllo che il
plugin dichiara di non aver fatto, col motivo, perché un verificatore che tace
sui controlli non fatti mente per omissione. `luogo` dice dove guardare (file e
riga, dipendenza mancante, permesso, porta).

Il doctor aggiunge i suoi controlli: `plugin.toml` fuori contratto (con
`file:riga`), cartella non ammessa, plugin che non si carica, hook che lancia un
errore o `SystemExit`, controllo malformato o con stato non previsto. Sono errori
del plugin, non eccezioni del doctor. Un plugin spento ha un solo controllo
`saltato` e lo stato `saltato`; uno senza `dm_verifica` ha `saltato`, non errore.

```
python3 scripts/dm.py doctor                      # diagnosi + plugin, esce 1 se un plugin ha un errore
python3 scripts/dm.py doctor --plugin esempio     # solo quel plugin (nome fuori elenco: esce 1)
python3 scripts/dm.py doctor --json               # aggiunge la chiave «plugin»
```

Il rapporto è `{versione, ok, errori, avvisi, saltati, plugin: {nome: {stato,
controlli}}}`. Con `doctor --json` le chiavi del doctor di prima restano e si
aggiunge `plugin`; `doctor --plugin NOME --json` stampa il rapporto intero. Gli
avvisi dei plugin non fanno uscire 1, nemmeno senza `--ci`; gli errori sì, anche
con `--ci`. Il contenuto è nel registro (`dm doctor` ha `--plugin` e `--json`
nello schema d'ingresso), quindi lo ereditano le interfacce generate (R-315); la
prova da REST arriva con R-237.

Limiti dichiarati. **Il doctor esegue il codice dei plugin accesi**, con tutti i
privilegi di `dm.py`: avverte con una riga, ma non isola l'hook in un
sottoprocesso. Non mette un limite di tempo (un hook che si blocca blocca il
doctor), non rileva un hook che scrive file e scarta ciò che l'hook stampa,
segnalandolo con un avviso, perché `--json` resti un solo oggetto. Non vede un
servizio remoto che risponde ma sbaglia.

## Il test di contratto (R-316)

`scripts/tests/test_contratto_plugin.py` è una suite sola, che non conosce i plugin per nome:
prende tutti quelli elencati in `integrazioni.toml`, più una copia accesa di `plugin-esempio/`
(nel repo l'elenco può avere solo plugin spenti, e una suite senza un plugin acceso non prova
niente). Aggiungere un plugin all'elenco lo fa entrare nella suite senza toccarla.

A ogni plugin acceso chiede: il `plugin.toml` rispetta lo schema; i comandi dichiarati stanno nel
registro con il `scrive` del manifest; `dm_verifica` risponde con `{controllo, stato, motivo,
luogo}` e uno `stato` previsto, senza errori, con un controllo `NOME.TOOL` per ogni voce di
`strumenti`; nomi e firme degli hook sono quelli della specifica; gli hook (`dm_registra`, `dm_verifica`,
`dm_su_sessione_chiusa`) non cambiano nessun file della cartella del plugin né quelli di primo
livello di una radice di prova. A ogni plugin spento, quelli dell'elenco
compresi: nessuna voce nel registro, nessun plugin nel gestore e nessun modulo in `sys.modules`;
che nessun codice parta lo prova una copia spenta con un `plugin.py` che scriverebbe un file e
lancerebbe un errore.

```bash
python3 -m pytest -q scripts/tests/test_contratto_plugin.py          # tutta la suite
python3 -m pytest -q scripts/tests/test_contratto_plugin.py -k spento # solo i plugin spenti
```

Tre plugin rotti (manifest fuori contratto, hook che scrive, stato inventato) e uno nuovo che
entra da solo sono provati nella stessa suite: una suite che non sa fallire non prova niente.

Limiti dichiarati. La scrittura si guarda con l'hash del contenuto nella cartella del plugin
(escluso `__pycache__`) e nei file di primo livello della radice di prova; non nelle sottocartelle,
in `/tmp`, in `$HOME` o nel cwd. Gli hook girano con argomenti finti (un registro vuoto, `{}` come
esito di sessione): un hook che scrive solo con dati veri di sessione non si vede. Non c'è un
limite di tempo: un hook che si blocca blocca la suite, e un plugin acceso del repo vero viene
provato con il suo codice, anche se è lento o usa la rete. I comandi dei plugin non hanno ancora
un esecutore, quindi si prova il registro e non l'esecuzione (R-237); il confronto fra `scrive` del
manifest e del registro nasce dalla stessa fonte, e vale come guardia contro una regressione del
caricatore, non come prova che il comando non scriva.

## Il file `plugin.toml`

| Chiave | Tipo | Obbligatoria | Regola |
|---|---|---|---|
| `nome` | stringa | sì | comincia con una lettera minuscola, poi minuscole, cifre e `_`, da 2 a 32 caratteri; è la tabella `[plugin.<nome>]` di `integrazioni.toml` |
| `versione` | stringa | sì | `MAJOR.MINOR.PATCH` |
| `descrizione` | stringa | sì | almeno 8 caratteri |
| `canale` | stringa | sì | `unstable`, `testing` o `stable` (ADR-0099) |
| `modulo` | stringa | sì | un file `.py` che sta nella cartella del plugin |
| `capacita` | elenco di stringhe | no | nomi come `esempio.saluto` |
| `dipendenze_esterne` | elenco di tabelle | no | `nome` e `tipo` (`pacchetto`, `binario`, `servizio`) obbligatori; `obbligatoria` (booleano) e `nota` facoltativi |
| `comandi` | tabella di tabelle | sì | almeno un `[comandi.<nome>]` |

Ogni comando ha `riassunto`, `scrive` (booleano), `ingresso` e `uscita`.
`ingresso` è uno schema con `type = "object"`; `uscita` è uno schema con `type`
fra `object`, `array` e `string`. `scrive = true` vuol dire che il comando
scrive file: `dm.py --sola-lettura` lo rifiuta (sezione «I permessi di scrittura»). Una chiave che lo
schema non conosce è un errore.

## Come si prova, in locale

```
python3 scripts/dm.py plugin --schema                    # lo schema JSON
python3 scripts/dm.py plugin --check plugin-esempio      # valida una cartella
python3 scripts/dm.py plugin --check CARTELLA --json     # un oggetto JSON
```

Ogni difetto esce come `file:riga: messaggio` e il comando esce 1. Per partire
si copia `plugin-esempio/` e si cambiano i valori: ogni chiave ha sopra il
commento che la spiega.

## Che cosa il validatore non vede

- Non importa il modulo: non sa se `dm_registra` esiste né se funziona.
- Non guarda se `ingresso` e `uscita` sono schemi JSON validi dentro: controlla
  solo che siano oggetti con `type`.
- Non sa se un comando che dichiara `scrive = false` scrive davvero: non lo
  misura nemmeno il test di contratto (R-316), che confronta manifest e registro; l'esecuzione
  dei comandi arriva con R-237.
- Non controlla le dipendenze esterne: dire se un servizio risponde è il
  verificatore del plugin (sezione «Il verificatore e `doctor`»).
- La riga di un difetto è quella della chiave o della tabella; in una tabella
  in linea indica la riga della chiave che la contiene. Il localizzatore è
  euristico: salta le stringhe su più righe e gli elenchi aperti, e dove non
  capisce il TOML ricade sulla riga dell'antenato più vicino.
- Non segue il percorso fuori dalla cartella: rifiuta `modulo` con un
  collegamento simbolico; il controllo di percorso vero è del caricatore
  (sezione sul caricamento).

## Il validatore

`scripts/dmcore/plugin_manifest.py` applica `scripts/schemas/plugin.schema.json`
(JSON Schema 2020-12, sottoinsieme: `type`, `required`, `properties`,
`additionalProperties`, `enum`, `pattern`, `items`, `minLength`,
`minProperties`, `propertyNames`). Lo scrive il repo, e non `jsonschema`,
perché serve la riga del difetto in un file TOML; un test confronta l'esito
con `jsonschema` quando è installato.

## I permessi di scrittura (R-314)

Ogni comando dichiara se scrive. Per i sottocomandi di `dm.py` la dichiarazione
è la tabella `SCRIVE_COMANDI` in `scripts/dmcore/permessi.py`: `True` vuol dire
che almeno un modo del comando scrive file, `False` che nessun modo scrive.
Nel dubbio è `True`, perché un falso `True` costa un comando rifiutato in sola
lettura e un falso `False` costa canone scritto di nascosto. Oggi dichiarano di
non scrivere `doctor`, `plugin`, `regola`, `registro` e `sistemi`; `integrazioni` è `True` perché `abilita` e `disabilita` riscrivono `integrazioni.toml`.

- **Si applica**: `python3 scripts/dm.py --sola-lettura <sottocomando>` esce 2 e
  dice perché se il sottocomando scrive o non dichiara se scrive. Il flag vale
  anche messo dopo il sottocomando e abbreviato (`--sola`).
- **Si prova**: `test_permessi_plugin.py` fotografa i file prima e dopo, lancia
  i comandi che dichiarano di non scrivere e fa fallire il test se uno tocca un
  file. Un comando di un plugin che dichiara `scrive = false` non entra
  ancora nella stessa prova: i comandi dei plugin non hanno un esecutore (R-237).
- **Non si vede**: una scrittura fuori dal repo, un file che git ignora, un modo del comando che il test
  non lancia, e una scrittura che lascia il file uguale. Per questo la prova gira
  solo sui comandi dichiarati `False` e con gli argomenti che il test sceglie.

## Le interfacce generate dal registro (R-315)

Il server MCP, il contratto dell'API REST e la riga di comando nascono dal
registro dei comandi, e nessuno li scrive a mano.

| Interfaccia | Da dove nasce | Dove sta |
|---|---|---|
| MCP | `interfacce.catalogo_mcp(registro)`: un descrittore per voce esponibile | `mcp_server.py`, `tools/list` |
| REST | `interfacce.openapi(registro)`: una rotta `POST /v1/tool/<nome>` per voce esponibile, OpenAPI 3.1 | `docs/tools/openapi.json` |
| Riga di comando | il parser di `dm.py` (`costruisci_parser()`), letto dal registro | `dm.py <sottocomando>` |

`python3 scripts/dm.py registro --check-interfacce` esce 1 se le tre cose non
coincidono più con il registro; `--emit-openapi` riscrive `openapi.json` e va
rilanciato quando cambia il manifest o il registro (`tools_manifest.py --emit-all`
non lo rigenera), e non parte con `--sola-lettura`. Il server REST non c'è
ancora: R-237 lo scriverà leggendo `openapi.json`, e il contratto è verificato
ma non servito. Il controllo confronta il catalogo MCP col solo nucleo del
manifest; i sottocomandi li confronta col parser da cui il registro nasce.

Aggiungere un comando è aggiungere una voce al registro: compare nel catalogo
MCP e in `openapi.json` senza altro codice (prova: `test_interfacce.py -k voce_nuova`).
La voce di un tool porta `nome_mcp`, `descrizione` e `annotazioni`: MCP e REST le leggono da lì.
Le voci che arrivano dai plugin compariranno quando R-236 caricherà i plugin.
