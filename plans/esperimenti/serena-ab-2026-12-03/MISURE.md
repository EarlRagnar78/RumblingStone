# Prova A/B di Serena in Claude Code, 3 dicembre 2026

Chiude il punto 2 di [ADR-0160](../../adr/ADR-0160-serena-si-prova-prima-di-adottarla-e-headroom-si-scarta-per-i-thread.md). L'esito e la decisione sono in [ADR-0168](../../adr/ADR-0168-serena-non-si-adotta-in-claude-code.md); qui stanno il metodo e i numeri.

## Metodo

- Claude Code 2.1.335, modello `sonnet`, `claude -p --output-format stream-json --verbose --permission-mode acceptEdits`.
- Tre bracci, ognuno su un worktree usa-e-getta di `main`:
  - **A**: senza Serena.
  - **B**: con Serena 2.1.0, contesto `claude-code`, `SERENA_USAGE_REPORTING=false`, caricata con `--mcp-config` (`serena-mcp.json`).
  - **C**: come B, più `--append-system-prompt` che chiede di usare Serena (`serena_repl` dopo `initial_instructions`) prima di leggere file interi, con `ToolSearch` consentito.
- Quattro compiti sul codice, due ripetizioni per cella:
  - **T1**: trovare i chiamanti di `leggi_context` in `scripts/misura_contesto.py`.
  - **T2**: aggiungere il parametro `timeout` a `avvio`.
  - **T3**: correggere un bug seminato in `nuovo_tetto`/`scegli` (`bug.patch`): il test `test_aggiorna_tetto_abbassa_e_non_alza_senza_forza` fallisce.
  - **T4**: rinominare `doppie` in `skill_doppie`, codice e test.
- Metrica: `cache_read + cache_write + output` dall'evento `result`.
- Lo script è `ab-run.py`. Cammina su percorsi dello scratchpad della sessione che l'ha lanciato: va adattato per rifare la prova.
- I dati grezzi (22 file jsonl, 2,7 MB) non sono nel repo. Restano in `/mnt/project-files/serena-ab-2026-12-03/grezzi/`.

## Quello che c'è e quello che manca

Sono stati eseguiti 28 run. I jsonl conservati sono 22 (A 8, B 6, C 8): B non ha T4. Gli altri 6 sono del braccio C, sovrascritti dalla ripetizione con `ToolSearch` consentito; di quelli resta solo il conteggio degli strumenti stampato a video, senza chiamate a Serena. Le medie qui sotto sono sui 22 conservati.

## Medie per compito e braccio (token)

| Compito | A | B | C | B contro A | C contro A |
|---|---|---|---|---|---|
| T1 | 113.996 | 114.182 | 114.296 | +0,2% | +0,3% |
| T2 | 229.438 | 229.688 | 172.085 | +0,1% | −25,0% |
| T3 | 357.681 | 355.031 | 360.080 | −0,7% | +0,7% |
| T4 | 268.580 | non eseguito | 204.786 | n.d. | −23,8% |

T4 nel braccio A va da 174.737 a 362.422 (due volte di scarto nello stesso braccio); nel braccio C da 175.322 a 234.250.

## Fatto chiave: Serena non è stata mai chiamata

Nei run con il jsonl conservato nessun tool `mcp__serena__*` è stato chiamato: l'agente ha usato Grep, Read, Edit e Bash, anche con l'istruzione esplicita nel prompt di sistema e con `ToolSearch` consentito. Serena risultava `connected` nell'evento `init`, con `initial_instructions` e `serena_repl` disponibili. Nei 6 run sovrascritti il conteggio a video dice lo stesso.

Perciò il −25,0% di T2 e il −23,8% di T4 del braccio C non si possono attribuire a Serena. T2 ha fatto 4 turni invece di 5 e ha saltato una `Read`; T4 varia già del doppio dentro il braccio A. Resta l'ipotesi che conti la sola frase «non leggere file interi». Non è provata, e la qualità dei risultati non è stata confrontata.

## Costo di avvio

Misurato con `misura_contesto.py --avvio`: totale 36.400 token, identico con e senza Serena. Le istruzioni MCP passano da 87 a 140 token; i due tool (circa 1,8k token) stanno nella lista differita e si caricano solo con `ToolSearch`. Il costo fisso reale è circa +53 token, più circa 1,8k e 2,5k una tantum per sessione se l'agente decide di caricarla, cosa che qui non è mai successa. La stima di ADR-0160 (3,6k fissi a ogni chiamata) era troppo pessimistica per Claude Code 2.1.x.

Effetto collaterale: a ogni avvio Serena riscrive il file tracciato `.serena/project.yml` (circa 58 righe aggiunte e 44 tolte, formato della versione 2) e sporca l'albero di lavoro.

## Contatore e costo

Soglie del contatore durante la prova: settimana 0,36 a 0,37, cinque ore 0,39 a 0,46, sempre sotto 0,70 e 0,75. Il costo, sommando `total_cost_usd` dei 22 jsonl conservati, è 2,95 dollari equivalenti.

## Limiti

File piccoli (13 KB), un solo modello, nessuna prova sul repo intero, due ripetizioni per cella, qualità dei risultati non confrontata.

## Il file di progetto di Serena

Serena 2.1.0 riscriveva `.serena/project.yml` a ogni avvio (58 righe aggiunte, 44 tolte). Il file tracciato è ora la sua uscita in formato v2, con le impostazioni del repo intatte; in un clone pulito due avvii di seguito lasciano `git diff` vuoto.
