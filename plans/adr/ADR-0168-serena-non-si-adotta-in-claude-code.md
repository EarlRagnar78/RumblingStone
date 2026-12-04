# ADR-0168 — Serena non si adotta in Claude Code, resta in OpenCode

**Stato**: accettata (2026-12-03)
**Data**: 2026-12-03
**Decisione-fonte**: la regola scritta in [ADR-0160](ADR-0160-serena-si-prova-prima-di-adottarla-e-headroom-si-scarta-per-i-thread.md) punto 2 («si adotta solo con almeno −5% sui compiti di codice e nessun peggioramento; altrimenti si scarta e la riga di `AGENTS.md` si corregge»), applicata all'esito della prova del 3/12.
**Rapporti**: chiude il punto 2 di ADR-0160; usa `misura_contesto.py` di [ADR-0158](ADR-0158-il-modello-parte-dal-minimo-misurato-e-il-contesto-si-misura.md) e il canale unstable di [ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md). I punti 3 e 4 di ADR-0160 restano com'erano.

Refuso di titolo: la squash della #548 porta «ADR-0159» nel titolo, ma il file è ADR-0160. Non si rinumera niente.

## Contesto

La prova è in [`plans/esperimenti/serena-ab-2026-12-03/MISURE.md`](../esperimenti/serena-ab-2026-12-03/MISURE.md), con lo script e i file per rifarla. Claude Code 2.1.335, modello sonnet, tre bracci (senza Serena; con Serena; con Serena e un'istruzione a usarla), quattro compiti sul codice, due ripetizioni per cella. Dei 28 run, 22 hanno il jsonl conservato.

- **B contro A**: tra −0,7% e +0,2% su tutti i compiti.
- **C contro A**: T1 +0,3%, T2 −25,0%, T3 +0,7%, T4 −23,8%.
- **Nessun tool di Serena è stato chiamato** nei run conservati, né nel B né nel C, pur con Serena connessa, i due tool disponibili, l'istruzione esplicita e `ToolSearch` consentito. L'agente ha usato Grep, Read, Edit e Bash.
- **Costo di avvio**: 36.400 token con e senza Serena. Le istruzioni MCP passano da 87 a 140 token e i due tool (1,8k) stanno nella lista differita. Il costo fisso è circa +53 token, non i 3,6k di ADR-0160.
- **Effetto collaterale**: a ogni avvio Serena riscrive `.serena/project.yml`, file tracciato (circa 58 righe aggiunte, 44 tolte).

## Decisione

1. **Serena non si adotta in Claude Code.** La regola di ADR-0160 chiedeva almeno −5% con nessun peggioramento. Dove c'è un calo (C in T2 e T4) Serena non c'entra, perché non è stata usata; dove Serena è presente senza istruzione (B) la differenza è nel rumore. `.mcp.json` resta com'è.
2. **Serena resta in OpenCode.** La riga di `AGENTS.md` dice che in Claude Code non è attiva e rimanda a questo ADR.
3. **Il −25% e il −24% non sono un risultato di Serena.** Sono variazione di percorso (T2: quattro turni invece di cinque, una `Read` saltata; T4: scarto di due volte dentro il braccio A) e non sono verificati sulla qualità del risultato. Non si citano come guadagno.
4. **La stima di ADR-0160 sul costo fisso era troppo pessimistica** per Claude Code 2.1.x: i tool differiti non pesano finché nessuno li carica. Il +1,9% sulla lettura dei thread di classe C non si realizza.

## Questione aperta (chiusa)

L'effetto della sola frase di istruzione («non leggere file interi, parti dal panorama dei simboli o da grep») sul consumo va provato da solo, senza Serena, con almeno cinque ripetizioni per braccio. Chiusa dalla #622: la prova è stata fatta e non mostra un effetto affidabile (−1,9%, intervallo da −10,1% a +5,6%), vedi [MISURE.md](../esperimenti/serena-ab-2026-12-03/grep/MISURE.md). La frase non si adotta come regola.

## Alternative considerate

- **Adottare Serena per il calo del braccio C.** Il calo c'è anche dove Serena non è stata mai chiamata: attribuirglielo sarebbe un errore di causa.
- **Forzare l'uso di Serena** (hook, `allowedTools` ridotti a Serena). Cambierebbe il compito della prova, che chiedeva se l'agente la usa quando può; e il repo è per la maggior parte prosa.
- **Rifare la prova con più ripetizioni subito.** Costa circa tre dollari ogni 22 run e non cambia la decisione: senza chiamate a Serena il campione non dice nulla su Serena.

## Le conseguenze

Quello che si guadagna: la riga di `AGENTS.md` torna vera, e il piano non porta più uno strumento «in prova» senza data.

Quello che si paga:

- **Limiti della prova**: file piccoli (13 KB), un solo modello, niente prove sul repo intero, due ripetizioni per cella, qualità dei risultati non confrontata. Un agente che avesse usato Serena su un repo grande potrebbe dare un altro esito, e questa prova non lo esclude.
- **Il perché l'agente non la chiami non è misurato.** Si sa che non lo fa in questo setup, non la causa.
- **Sei run del braccio C sono persi** (sovrascritti dalla ripetizione con `ToolSearch`); di quelli resta solo il conteggio degli strumenti.
- **I dati grezzi stanno fuori dal repo**, in `/mnt/project-files/serena-ab-2026-12-03/grezzi/` (2,7 MB): chi vuole ricontare parte da lì.
- **Il costo della prova**: 2,95 dollari equivalenti sui 22 jsonl conservati.
- **`.serena/project.yml` è rigenerato in formato v2.** Serena 2.1.0 lo riscriveva a ogni avvio (58 righe aggiunte, 44 tolte); il file tracciato è ora quello che Serena produce, con le stesse impostazioni (`project_name`, `language_servers`, `ignored_paths`, `initial_prompt` in italiano), e un secondo avvio in un clone pulito non lo cambia più.

## Come si torna indietro

Basta riscrivere la riga di Serena in `AGENTS.md` e aggiungere il server a `.mcp.json`; `plans/esperimenti/serena-ab-2026-12-03/` dà il metodo per rimisurare. Nessun file generato dipende da questo ADR, oltre a `.claude/rules/`, che `scripts/regole_claude.py` rigenera.
