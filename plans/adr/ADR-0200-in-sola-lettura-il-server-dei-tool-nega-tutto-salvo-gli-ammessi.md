# ADR-0200 · In sola lettura il server dei tool nega tutto, salvo una lista di ammessi provata

**Stato**: proposta (2026-12-24), attende l'ok di Jfs
**Data**: 2026-12-24
**Rapporti**: restringe la difesa S-5 di [ADR-0030](ADR-0030-server-mcp-sui-tool.md) e
[SPEC-SERVER-MCP](../SPEC-SERVER-MCP.md), sulla porta unica di
[ADR-0181](ADR-0181-il-motore-del-dm-ha-una-porta-e-le-interfacce-sono-adattatori.md); resta
[ADR-0148](ADR-0148-i-fatti-si-verificano-con-script-e-gli-agenti-con-prove-fisse.md). Nodo: R-356.

## Contesto

Il server MCP, l'API REST locale e il server SDK lasciavano partire senza `--allow-write` ogni
tool che il manifest non dichiarava come scrittura del canone o commit: 163 tool su 184. Il flag
del manifest non diceva però se un tool scrive file, va in rete o cambia la macchina, e alcuni
argomenti bastavano a far scrivere un tool di lettura o a farlo uscire dalla sua cartella. Al
timeout, inoltre, si fermava il solo processo figlio.

Cinque revisioni a freddo hanno chiuso un caso per volta, e ogni giro ha trovato un varco nuovo.

## Decisione

1. **Tutto negato salvo gli ammessi.** `scripts/sola_lettura.toml` elenca, per ogni tool, gli
   argomenti e i valori che partono in sola lettura, e i flag di prova senza i quali il tool
   scriverebbe. Un tool, un argomento o un valore che non c'è viene rifiutato. Un tool nuovo
   nasce negato.
2. **Ogni voce ha la sua prova.** `scripts/tests/test_sola_lettura_ammessi.py` lancia ogni voce
   su una copia del repo e boccia un file cambiato, una connessione di rete o un processo non
   previsto. `readOnlyHint` è vero solo per ciò che la prova ha percorso.
3. **Difese che valgono anche con la scrittura.** Un nome che finisce in un percorso non porta
   cartelle; nessun percorso entra in `.git/` o comincia per `~`; nessun valore testuale comincia
   per `-`; i tool che cambiano la macchina fuori dal server, o avviano un server che non
   termina (`side_effects.system`), non sono esposti; lo stdin del tool è chiuso; timeout e
   segnali di chiusura fermano l'intero albero dei processi.

Il criterio è quello di OWASP, negare per difetto e concedere il minimo
([Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html),
«Deny by Default» e «Enforce Least Privileges»; il 2026-12-24 l'indirizzo è stato controllato
con una ricerca, la pagina non era raggiungibile dalla sessione).

## Alternativa scartata

**Esclusioni caso per caso** (lasciare aperto il catalogo e vietare ciò che si scopre, con
`mcp_vietati` e controlli mirati). È la strada seguita per cinque revisioni, ognuna con un buco
nuovo: l'elenco dei divieti dipende da quello che il revisore ha immaginato, e un tool aggiunto
dopo parte aperto. `mcp_vietati` e i controlli sugli argomenti restano, per chi parte con
`--allow-write`, e leggono un percorso dopo la normalizzazione (`./sana` è `sana`).

## I tre piani

| Piano | Che cosa fa |
|---|---|
| Audit | le revisioni a freddo leggono il codice e cercano varchi; i censimenti nei test segnalano flag di uscita, comandi git che scrivono e testi liberi non dichiarati |
| Sviluppo | un tool nuovo entra nel manifest ed è negato; per ammetterlo si scrive la voce in `sola_lettura.toml` e si fa passare la prova |
| Validazione | la suite in CI: la prova sulle voci, i rifiuti, l'albero dei processi |

**Il sottocomando si dice.** In sola lettura un tool con sottocomando parte solo se la chiamata
ne porta esattamente uno fra gli ammessi. Se manca, o è una lista vuota, il programma lo prende
dal primo posizionale: era il caso di `ciclo_prosa` con un file chiamato `./rigenera`, e
`ciclo_prosa` esce dagli ammessi.

**Come si aggiunge una voce.** Si scrive in `scripts/sola_lettura.toml` la tabella del tool con i
soli argomenti che leggono (`argomenti`, `scelte`, `richiesti`), si lancia
`python3 -m pytest -q scripts/tests/test_sola_lettura_ammessi.py`, e se la prova boccia un file
cambiato l'argomento resta fuori. La riga di comando non passa dalla lista.

## Le conseguenze

Il catalogo esposto passa da 184 a 177 tool, e quelli che partono in sola lettura da 163 a 75
(39 con tutti i loro argomenti). Sette tool non sono più esposti. Le interfacce continuano a
elencare i negati, con il motivo.

Quello che si paga:

- restano negati tool di uso comune, fra cui il disegno e l'esportazione delle mappe
  (`render_map_svg`, `compile_map_json`, `export_uvtt`), i booklet, `session_recap`,
  `state_sync`, `state_apply`, `ciclo_prosa` e `dm`; nell'interfaccia locale le schermate «materiali» e
  «mappa» chiedono `--allow-write` per quasi tutto;
- un tool di lettura va ammesso a mano, con la prova;
- la prova allunga la suite (204 s per il solo file, su 4 core);
- la prova non vede ciò che un processo non Python fa fuori dalle cartelle fotografate, i rami
  di codice che gli argomenti di prova non percorrono, né le combinazioni di più argomenti;
- in sola lettura un tool ammesso può leggere qualsiasi file del repo;
- se in CI manca una libreria, il percorso di codice che la usa non viene provato;
- fuori dall'albero che si ferma restano un processo che apre una sessione nuova e un
  `SIGKILL` a chi chiama; su Windows `taskkill` non è provato su quella macchina.
