# ADR-0160 — Serena si prova prima di adottarla, Headroom si scarta per i thread

**Stato**: superata in parte da [ADR-0168](ADR-0168-serena-non-si-adotta-in-claude-code.md) (2026-12-03)
**Data**: 2026-11-29
**Decisione-fonte**: richiesta di Jfs del 29/11 di valutare Serena e Headroom per ridurre il contesto dei thread, dopo ADR-0158. Le scelte qui sotto sono una proposta: Jfs le conferma o le cambia.
**Rapporti**: superata in parte da [ADR-0168](ADR-0168-serena-non-si-adotta-in-claude-code.md). Restano validi il punto 3 (Headroom scartata per i thread, con le sue misure) e il punto 4 (la finestra di compattazione da verificare). Sono superati il punto 1 e il punto 2, cioè il piano A/B di Serena, e la stima di 3,6k token fissi: il costo reale misurato è circa +53 token (ADR-0168). Continua [ADR-0158](ADR-0158-il-modello-parte-dal-minimo-misurato-e-il-contesto-si-misura.md) (il contesto si misura, baseline 125.000 token a thread); la prova di Serena usa `misura_contesto.py` e il canale unstable di [ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md); la licenza dei pesi di Headroom è un caso di [ADR-0019](ADR-0019-licenza-dei-pesi-non-del-software.md); `headroom learn` si sovrapporrebbe alla memoria di [ADR-0151](ADR-0151-la-memoria-del-progetto-ha-uno-specchio-e-un-custode.md).

## Contesto

Un thread parte a circa 125.000 token (131k misurati il 19/11) e li rilegge dalla cache a ogni chiamata. ADR-0158 ha tolto ciò che pesava senza servire. Restano due strumenti esterni che promettono di ridurre ancora: Serena, che dà all'agente tool simbolici per leggere solo il pezzo di codice che serve, e Headroom, che comprime i risultati dei tool prima che arrivino al modello. Misure del 29/11.

**Serena 2.1.0** (oraios/serena)

- Licenza: l'applicazione è GPL-3.0-or-later dalla v2 (commit del 14/9/2026; fino alla v1.7.0 era MIT), SolidLSP è MIT, i contributori firmano un CLA. Usarla come strumento esterno non attiva la GPL; vendorizzarla o importarla in `scripts/` sì.
- Nel repo c'è già dal 2/10 (#201-203): `.serena/project.yml` (python, bash, markdown) e la riga «Serena | navigazione del codice» in `AGENTS.md`. Funziona in OpenCode; in Claude Code no, perché `.mcp.json` ha solo `rumblingstone-tools`.
- Costo in contesto, misurato avviando `serena start-mcp-server --context claude-code` e parlando MCP: due tool (`initial_instructions` 403 caratteri, `serena_repl` 4.003; 4.406 in tutto, circa 1,1k token) più la risposta di `initial_instructions`, 10.018 caratteri (circa 2,5k token), che arriva una volta per sessione e resta nel contesto. Fisso: circa 3,6k token.
- Sul repo funziona: `get_symbols_overview` di `scripts/misura_contesto.py` (13.203 caratteri) restituisce 414 caratteri; `find_symbol(main, dm.py)` 211; `find_referencing_symbols` impiega 6,4 secondi al primo uso.
- Al primo uso scarica Pyright 1.1.403 via uvx, bash-language-server via npm con ShellCheck da github.com, marksman da github.com. In un thread cloud servono domini aperti nell'ambiente. La telemetria d'uso anonima è attiva di default (si spegne con `SERENA_USAGE_REPORTING=false`).
- Il beneficio è solo sul codice, e il repo è fatto soprattutto di altro: 2.313 file `.md` contro 632 `.py` (6 MB di Python in `scripts/`). I thread di classe C (costruzione) sono 32 su 89 e hanno 4,45 miliardi dei 13,84 di lettura dalla cache storica.
- Stima: 3,6k token fissi per circa 23.800 chiamate stimate dei thread C fanno 0,086 miliardi, cioè +1,9% della lettura dei C e +0,6% del totale se Serena è caricata sempre. Si ripaga se evita, a inizio thread, la lettura intera di un file da circa 13k caratteri: ~3,2k token risparmiati a ogni chiamata successiva, contro 3,6k di costo fisso. Il pareggio è stretto.
- Il rischio vero è di comportamento: l'agente può continuare a usare `Read` e `Grep` di Claude Code e pagare i tool simbolici senza usarli.

**Headroom 0.45.0** (headroomlabs-ai/headroom)

- Licenza: Apache-2.0, e Apache-2.0 anche i pesi Kompress-v2-base. La scheda dei pesi dice però che due fonti non commerciali del corpus di addestramento pesano il 4,78% e non le nomina. `LICENSES.md` dell'addestramento non è stato letto: da verificare prima di qualunque adozione (ADR-0019).
- Maturità: pre-1.0, 3.836 commit, 683 rami. La telemetria beacon è attiva di default (si spegne con `HEADROOM_BEACON=off` o `HEADROOM_OFFLINE=1`). Esiste una versione Enterprise a pagamento, e il progetto dice che l'OSS «salva meno di quanto potrebbe».
- Architettura: è un proxy locale. `headroom wrap claude` avvia Claude Code con `ANTHROPIC_BASE_URL` verso il proxy. Nei thread cloud il processo `claude` principale lo lancia l'harness (environment-manager, `CLAUDE_CODE_PROVIDER_MANAGED_BY_HOST=1`, `ANTHROPIC_BASE_URL=https://api.anthropic.com`, traffico dietro il proxy dell'agente): dall'interno del thread non si può avvolgere il processo che parla col modello. Si potrebbe avvolgere solo un `claude -p` figlio, utile alla misura e non al risparmio.
- Abbonamento: la tabella del README dà Claude Code «✅» senza note; la discussione #969 riporta token non compressi con Pro. Compatibilità non verificata.
- Prova offline con `compress()` (`HEADROOM_OFFLINE=1`, senza il modello di testo, tokenizer stimato):

  | Payload | Token prima | Dopo | Variazione |
  |---|---|---|---|
  | grep del codice | 8.787 | 6.558 | -25% |
  | JSON grande | 9.796 | 7.067 | -28% |
  | lettura di un file Python | n.d. | n.d. | 0% |
  | lettura di un ADR markdown | n.d. | n.d. | 0% |
  | `git log --stat` | n.d. | n.d. | 0% |
  | `ls -la` | n.d. | n.d. | 0% |
  | `pytest --collect-only` | 14.288 | 14.288 | 0% |

  Il guadagno sta nei payload ripetitivi (JSON, grep) ed è nullo su codice e prosa, che sono il grosso di questo repo. Il modello di testo (Kompress) non è stato provato.
- Il suo server MCP (`headroom_compress`, `headroom_retrieve`, `headroom_stats`) comprime solo su chiamata del modello, dopo che ha già ricevuto il contenuto, quindi non riduce il contesto e in più aggiunge tool. La telemetria si spegne con `HEADROOM_BEACON=off` o `DO_NOT_TRACK=1`. L'unico uso sensato sarebbe comprimere dentro i tool di `rumblingstone-tools` prima che il modello veda l'output, e questo è stato misurato il 3/12 (paragrafo seguente). `headroom learn` scrive su `CLAUDE.md` e `CLAUDE.local.md` e si sovrapporrebbe alla memoria del progetto. Una compressione che cambia i byte dei risultati può rompere i prefissi di cache: il progetto la limita alla «live zone», qui non è stato misurato.
- Misura del 3/12/2026 sugli output di `rumblingstone-tools` (168 tool nel manifest). In un worktree di main si sono eseguiti i 90 tool Python senza argomenti obbligatori, idempotenti e senza scritture, a mani nude e senza argomenti; 29 hanno prodotto più di 500 caratteri. `compress()` di Headroom 0.45.0 (offline, senza il modello di testo, tokenizer stimato) sul totale: 171.637 → 170.896 token, -0,4%. Gli output sono rapporti di testo, non JSON ripetitivo. Esito: la variante «Headroom dentro `rumblingstone-tools`» è scartata, perché il guadagno è trascurabile e la dipendenza pre-1.0 sarebbe in più.
- Dato collaterale, **questione aperta e non decisione**: lanciato senza argomenti, `memoria_storica` stampa 538.649 caratteri (circa 134.700 token). Il server MCP ha un tetto (`TETTO_OUTPUT` = 256 KiB in `scripts/mcp_server.py`, circa 65.000 token) che taglia quell'output, ma lascia passare uno grande. Abbassare il tetto, o far rispondere con l'uso quando mancano gli argomenti, è una proposta da misurare in un lavoro a parte, fuori da questa PR. Altri output grandi: `qualita_mappe` 41.832 caratteri, `collaudo_mappe` 25.914, `validate_prosa` 13.883.

## Decisione

1. **Serena: non scartata, non adottata.** Resta com'è oggi (presente in OpenCode, assente in Claude Code, `.mcp.json` invariato) fino a una prova misurata, da fare dopo il 2/12 alle 07:00 UTC, perché `claude -p` è al limite fino ad allora.
2. **La prova di Serena** è un A/B con `scripts/misura_contesto.py --avvio`, con e senza Serena in `.mcp.json`:
   - soglia sul costo fisso: al più 4k token;
   - tre compiti su codice: trovare chi chiama una funzione in `scripts/`, aggiungere un parametro a una funzione, correggere un test;
   - due ripetizioni per braccio, con `claude -p --output-format stream-json --verbose`;
   - confronto della somma di `cache_read`, `cache_write` e `output`;
   - canale unstable (ADR-0099), con `SERENA_USAGE_REPORTING=false` e contesto `claude-code`;
   - si adotta solo con una riduzione di almeno il 5% sui compiti di codice e nessun peggioramento sui compiti di contenuto. Altrimenti si scarta, e la riga di `AGENTS.md` si corregge.
3. **Headroom: scartato per i thread.** Non si applica all'architettura (il processo che parla col modello è dell'harness) e sul contenuto tipico del repo il guadagno misurato è zero. Si riapre solo se l'ambiente permetterà un `ANTHROPIC_BASE_URL` proprio per il processo principale; in quel caso si legge prima `LICENSES.md` dell'addestramento dei pesi e si prova il modello di testo.
4. **Finestra di compattazione, da verificare.** Secondo il coordinatore, nel thread di contesto `CLAUDE_CODE_AUTO_COMPACT_WINDOW` vale 250000, come in `.claude/settings.json` (PR #546). Il 500000 visto riguarda solo l'ambiente del thread di valutazione. Resta da controllare con `misura_contesto.py --ultima` su un thread di contesto aperto dopo il merge della #546: se risulta 250000, la stima di ADR-0158 sulla compattazione (circa 2,10 miliardi su 2,44) regge; se risulta 500000, non si realizza.

## Alternative considerate

- **Accendere Serena subito in `.mcp.json`.** Costa circa 3,6k token a ogni chiamata, il pareggio è stretto e il repo è per la maggior parte prosa. Senza prova si ripeterebbe l'errore che ADR-0158 ha corretto: contesto caricato senza una misura che lo giustifichi.
- **Scartare Serena.** La riduzione per file letto è reale (414 caratteri contro 13.203), e lo strumento è già nel repo. Manca solo la misura sul comportamento.
- **Avvolgere un `claude -p` figlio con Headroom.** Serve a misurare, non a risparmiare nei thread; la prova offline mostra già dove comprime, e non è dove il repo spende.
- **Il server MCP di Headroom senza proxy.** Aggiunge tool al contesto e non comprime ciò che il modello non ha ancora letto.

## Le conseguenze

Quello che si guadagna: una decisione con i numeri accanto, e una prova con soglia e criterio d'adozione scritti prima di vederne l'esito.

Quello che si paga:

- **Serena resta in sospeso fino a dopo il 2/12**, e la riga di `AGENTS.md` continua a dire «navigazione del codice» per uno strumento che in Claude Code non gira.
- **La stima del costo è un'ipotesi** (23.800 chiamate dei thread C, 3,6k token fissi); la misura dell'A/B può darla diversa, e la prova ha 3 compiti con 2 ripetizioni: il campione è piccolo.
- **Se la prova favorisce Serena, entrano due obblighi**: domini aperti per i download nei thread cloud e la GPL-3.0-or-later da rispettare (strumento esterno, mai codice nel repo).
- **Headroom resta scartato su una prova parziale**: il modello di testo non è stato provato e la cache non è stata misurata. La condizione di riapertura è scritta, ma nessuno la controlla da solo.
- **La finestra di compattazione resta da verificare** con `misura_contesto.py --ultima` su un thread di contesto vero.

## Come si torna indietro

Non cambia nessun file di configurazione: la proposta si ritira togliendo l'ADR. La prova, quando si farà, aggiunge Serena a `.mcp.json` solo nel braccio di misura, e si toglie con `git checkout .mcp.json`.
