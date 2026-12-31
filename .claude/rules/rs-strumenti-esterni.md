---
paths:
  - ".claude/**"
  - ".mcp.json"
  - "scripts/mcp_server.py"
  - "scripts/claude-progetto.sh"
  - "scripts/tools.manifest.json"
  - "scripts/regole_claude.py"
---
<!-- Generato da scripts/regole_claude.py da AGENTS.md (ADR-0141): si corregge AGENTS.md, poi si rigenera. I percorsi sono dalla radice del repo. -->
## Strumenti esterni: server MCP e skill dei plugin

La configurazione di Claude Code per questo repo sta in `.claude/settings.json`
e `.mcp.json`: sono accesi solo gli strumenti esterni che servono davvero, il
resto è spento o caricato su richiesta.

**Caricati su richiesta, senza chiedere al DM.** I tool MCP sono differiti
(`ENABLE_TOOL_SEARCH`): un agente che ne ha bisogno li carica con `ToolSearch`
e li usa. Le skill generiche rimaste (`pdf-viewer:*`, `review:*`, `tdd:*`) compaiono solo
per nome: si invocano con `Skill` quando il compito lo chiede, e le skill
`rumblingstone-*` hanno sempre la precedenza.

| Server MCP | Quando si usa |
|---|---|
| `rumblingstone-tools` | i tool di `scripts/tools.manifest.json` (quanti sono lo dice `python3 scripts/tools_manifest.py --check`) ([ADR-0030](plans/adr/ADR-0030-server-mcp-sui-tool.md)). Gira in sola lettura: parte solo ciò che `scripts/sola_lettura.toml` elenca, il resto è rifiutato ([ADR-0200](plans/adr/ADR-0200-in-sola-lettura-il-server-dei-tool-nega-tutto-salvo-gli-ammessi.md), ADR-0007) |
| Canva, Fonts | immagini e tipografia (`rumblingstone-art-direction`, `rumblingstone-editoria`) |
| Firecrawl | ricerche di lore e regole sul web |
| Hugging Face | modelli e licenze dei pesi per la hero map ([ADR-0019](plans/adr/ADR-0019-licenza-dei-pesi-non-del-software.md)) |
| tldraw | diagrammi |
| Serena | navigazione del codice, solo in OpenCode; in Claude Code non è attiva ([ADR-0168](plans/adr/ADR-0168-serena-non-si-adotta-in-claude-code.md)) |

**Spenti in questo progetto**: Gmail, Google Drive, Tavily, arxiv, bioRxiv,
r-btw. Gmail, Google Drive, Channel3, Clipkit, Mobbin, Microsoft Learn, MDN,
Shutterstock, bioRxiv, pg-aiguide, Unstructured Transform, Mem0, draw.io e
Context7 sono negati da `permissions.deny` di `.claude/settings.json`, che
toglie i loro tool dal contesto (scelte del DM del 2026-11-19, ADR-0140, e del
2026-11-27, ADR-0158). Se un compito ne richiede uno, l'agente lo dice al DM,
che lo riaccende con `/mcp` o togliendo la regola. I plugin dell'account che il
repo non ha mai usato sono spenti con `enabledPlugins: false`: restano accesi
solo `pdf-viewer`, `review` e `tdd`. I nove plugin di metodo di sviluppo
(`sdd`, `sadd`, `engineering`, `reflexion`, `docs`, `fpf`, `ddd`,
`recursive-decomposition`, `mcp`), riaccesi il 19/11, sono tornati spenti il
27/11 per scelta di Jfs, e le venti skill di `anthropic-skills` sono `off`. Un
agente non può accendere nessuno di questi da solo.

**File generati e vendorizzati**: `.claudeignore` elenca ciò che l'agente non
deve leggere, ma Claude Code non lo legge da solo: `scripts/claudeignore_deny.py`
lo traduce in regole `Read(...)` di `permissions.deny` (ADR-0142), che valgono
anche per Grep e Glob. Le scelte e come tornare indietro sono in
`docs/how-to/GUIDA-CONFIGURAZIONE-CLAUDE.md`.

---

