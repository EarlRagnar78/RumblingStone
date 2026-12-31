# Guida: accendere, scrivere e provare un plugin di `dm.py`

> Forma: **guida pratica** (Diátaxis). Il contratto di `plugin.toml`, gli hook e i permessi di
> scrittura stanno nel [riferimento dei plugin](../reference/RIFERIMENTO-PLUGIN-DM.md); la scelta
> dell'architettura nell'ADR-0193. Qui si fa: tutto in locale, senza Foundry e senza rete.

I comandi partono dalla radice del repo. Un plugin gira con tutti i privilegi di `dm.py`:
accendi solo plugin che hai letto.

## 1 · Accendere un plugin

Un plugin che non è elencato in `integrazioni.toml` non si carica mai, nemmeno se la sua cartella
esiste. Il file spiega le sue chiavi, ciascuna con un esempio.

```bash
python3 scripts/dm.py integrazioni                      # elenco: ● acceso, ○ spento
python3 scripts/dm.py integrazioni abilita esempio      # attivo = true nel file
python3 scripts/dm.py integrazioni disabilita esempio   # attivo = false
python3 scripts/dm.py integrazioni --check              # il file e ogni plugin elencato rispettano il contratto
python3 scripts/dm.py integrazioni --check-commenti     # ogni chiave del file ha un commento con un esempio
```

`abilita` e `disabilita` cambiano solo `attivo` e lasciano i tuoi commenti; non partono con
`--sola-lettura`. Dopo l'accensione i comandi del plugin sono nel registro:

```bash
python3 scripts/dm.py registro --json | grep esempio/   # la chiave esempio/saluta
```

## 2 · Scriverne uno dall'esempio

1. Copia `plugin-esempio/` in `plugins/<nome>/`, senza `__pycache__` (un plugin vero e finito è
   `plugins/immagini/`). Sono ammesse solo `plugins/` e `plugin-esempio/`: un
   percorso fuori da lì è un errore.
2. In `plugins/<nome>/plugin.toml` cambia `nome` (minuscole, cifre e `_`, da 2 a 32 caratteri), la
   `versione`, la `descrizione`, `capacita` e i comandi; togli o aggiorna `[[dipendenze_esterne]]`,
   che nell'esempio dice ComfyUI. Un comando che scrive file dichiara `scrive = true`.
3. In `plugins/<nome>/plugin.py` tieni gli hook che ti servono: `dm_registra`, `dm_verifica`,
   `dm_su_sessione_chiusa`, `dm_su_spegnimento`, `dm_su_accensione`. Un hook che manca non è un errore. Rinomina anche il controllo
   dell'esempio (`esempio.sempre_ok`), che altrimenti compare con il nome sbagliato.
4. Aggiungi la tabella a `integrazioni.toml`, spenta:

```toml
[plugin.NOME]
attivo = false
cartella = "plugins/NOME"
```

5. Controlla il contratto, con file e riga di ogni difetto:

```bash
python3 scripts/dm.py plugin --check plugins/NOME
python3 scripts/dm.py integrazioni --check
```

6. Accendilo e guarda la salute (sezione 4): `integrazioni abilita NOME`, poi
   `doctor --plugin NOME`.

## 3 · Provarlo senza Foundry né rete

Tutto ciò che segue è locale e non apre connessioni.

| Che cosa | Comando |
|---|---|
| il manifest rispetta lo schema | `python3 scripts/dm.py plugin --check plugins/NOME` |
| l'elenco è valido | `python3 scripts/dm.py integrazioni --check` |
| i comandi sono nel registro e il registro coincide col parser | `python3 scripts/dm.py registro --check` |
| la salute del plugin | `python3 scripts/dm.py doctor --plugin NOME` |
| il contratto di ogni plugin elencato, e di una copia accesa dell'esempio in una cartella temporanea (la vedi solo se fallisce) | `python3 -m pytest -q scripts/tests/test_contratto_plugin.py` |
| lo spento resta spento | `python3 -m pytest -q scripts/tests/test_contratto_plugin.py -k spento` |

La suite di contratto prende da sola i plugin di `integrazioni.toml`: un plugin nuovo ci entra
senza modificarla. Per provare in sicurezza un plugin non tuo, lascialo spento: `plugin --check`,
`integrazioni --check` e la suite sul plugin spento non eseguono il suo codice.

## Spegnere e riaccendere

`python3 scripts/dm.py integrazioni disabilita NOME` riscrive solo la riga `attivo`. Da quel momento i tool del plugin non sono nel registro, nel catalogo MCP e nell'API, e nessuna riga del suo codice si carica. `abilita NOME` li riporta come erano: `plugin.toml` e il resto di `integrazioni.toml` non cambiano, e il registro torna identico (c'è un test che lo prova). I file che il plugin ha scritto restano.

Un plugin che tiene risorse sue può definire `dm_su_spegnimento()`, che parte prima dello spegnimento, e `dm_su_accensione()`, che parte dopo l'accensione. Se falliscono si vede un avviso e l'interruttore scatta lo stesso. Un server MCP o un'API già avviati non si accorgono del cambio: si riavviano.

I tool del manifest che un plugin possiede si dichiarano in `strumenti` di `plugin.toml`. `dm.py integrazioni --check` boccia un tool importato da un altro script, un tool in due plugin e un tool che non usa né la rete né un eseguibile esterno.

## 4 · Leggere `doctor`

`python3 scripts/dm.py doctor` stampa la diagnosi dell'ambiente e, in coda, i controlli di ogni
plugin acceso; `--plugin NOME` ne guarda uno solo e `--json` aggiunge la chiave `plugin`.
Ogni controllo ha uno stato:

- `ok`: il controllo è passato;
- `avviso`: qualcosa non va ma il plugin funziona; non fa uscire 1;
- `errore`: il plugin è rotto, con il luogo (file e riga) dove guardare; fa uscire 1;
- `saltato`: il plugin dichiara di non aver fatto il controllo, col motivo.

Un hook che lancia, un `SystemExit` o un `plugin.toml` fuori contratto sono errori del plugin e non
un guasto di `doctor`. Un plugin spento ha un solo controllo `saltato`.

## I limiti

Che cosa questa guida e le prove locali non coprono:

- **Servizi remoti, GPU e Foundry.** Un plugin che parla con ComfyUI, con un server o con Foundry
  si prova qui solo fino al suo contratto: il manifest, il registro e l'hook di verifica. Che il
  servizio risponda lo scopri con il servizio acceso.
- **I comandi dei plugin non si eseguono ancora.** Il registro li elenca e le interfacce generate
  li mostrano, ma l'esecutore dei comandi di un plugin non c'è (R-237): si prova che siano dichiarati
  bene, non che facciano ciò che dicono. Il `scrive` del manifest è una dichiarazione, non una misura.
- **`doctor` esegue il codice del plugin acceso**, senza sottoprocesso, senza limite di tempo e
  senza rilevare le scritture dell'hook: un hook che si blocca blocca `doctor`.
- **La suite di contratto** guarda le scritture solo nella cartella del plugin e nei file di primo
  livello di una radice di prova; non vede `/tmp`, `$HOME` o il cwd. Gli hook girano con argomenti
  finti.
- **Un plugin acceso ha tutti i privilegi di `dm.py`.** Il controllo dei percorsi impedisce di
  caricare un modulo fuori da `plugins/` e `plugin-esempio/`, ma non limita ciò che il codice fa
  una volta caricato.
- **Gli entry point** (plugin installati con pip) non sono previsti: per la scelta e le misure vedi
  l'ADR-0193.

Dove guardare dopo: il [riferimento dei plugin](../reference/RIFERIMENTO-PLUGIN-DM.md) per le
chiavi di `plugin.toml` e gli hook, `plugin-esempio/` per un plugin che si accende.
