# Riferimento: l'API REST locale di `dm.py`

> Forma: **riferimento** (Diátaxis). Il perché della scelta è nell'ADR-0181 §3 (server a libreria
> standard, Starlette solo se una soglia fallisce); il registro da cui nasce il contratto
> nell'ADR-0193. Il server è `scripts/api_rotte.py`, il contratto OpenAPI 3.1 è
> `docs/tools/openapi.json`, generato da `dm.py registro --emit-openapi`.

L'API è un adattatore sopra la stessa porta del server MCP: l'esecutore di `dmcore` con le sue
difese (allowlist, niente shell, argomenti validati sullo schema, percorsi confinati,
sola lettura, tempo e taglia) e la stessa busta JSON versionata.

## Come si avvia

```bash
export DM_API_TOKEN=$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')
python3 scripts/dm.py api                    # 127.0.0.1:8765, sola lettura
python3 scripts/dm.py api --porta 0          # la porta la sceglie il sistema
python3 scripts/dm.py api --allow-write      # lascia partire anche i tool che scrivono canone
python3 scripts/dm.py api --check            # il contratto coincide col registro e con le rotte; esce 1 se no
```

Il token viene sempre da `DM_API_TOKEN` (almeno 16 caratteri): senza, il server non parte e dice come generarlo. Non lo genera e non lo stampa, così non finisce nei log. All'avvio stampa su stderr solo l'indirizzo. `--allow-write` non parte con
`--sola-lettura`. Il canone si scrive su un ramo di gruppo con l'occhio del DM sopra (ADR-0007):
il default è la sola lettura, come per il server MCP.

In sola lettura parte solo ciò che `scripts/sola_lettura.toml` elenca, tool per tool e argomento
per argomento; il resto risponde 403, con il comando che accende il permesso (per mappe e booklet:
[guida dell'interfaccia](../how-to/GUIDA-INTERFACCIA-LOCALE.md#attivare-mappe-e-booklet-dal-server)) ([ADR-0200](../../plans/adr/ADR-0200-in-sola-lettura-il-server-dei-tool-nega-tutto-salvo-gli-ammessi.md)).
Per ammettere un tool o un argomento si aggiunge la voce e si fa passare
`python3 -m pytest -q scripts/tests/test_sola_lettura_ammessi.py`.

## Le rotte

Tutte chiedono `Authorization: Bearer TOKEN`.

| Rotta | Che cosa fa |
|---|---|
| `GET /v1/salute` | versione, `sola_lettura`, numero dei tool |
| `GET /v1/tool` | l'elenco dei tool esposti, con lo schema d'ingresso (come `tools/list` di MCP); in sola lettura gli ammessi mostrano i soli argomenti ammessi e gli altri dichiarano che non partono |
| `GET /v1/motori` | `versione`, `sistemi_attivi` (da `sistemi.toml`) e `motori` (i valori di `motore`) |
| `POST /v1/tool/{nome}` | esegue il tool con gli argomenti nel corpo JSON; risponde 200 con la busta |
| `GET /v1/lavori/{id}` | stato di un lavoro: `in_corso` o `finito`, con la busta quando ha finito |

```bash
T="$DM_API_TOKEN"
curl -s -H "Authorization: Bearer $T" http://127.0.0.1:8765/v1/salute
curl -s -H "Authorization: Bearer $T" -X POST -d '{"check": true}' http://127.0.0.1:8765/v1/tool/regole_claude
```

**Motori di regole.** `motori` è l'`enum` del parametro `motore` dei tool che lo vincolano
(`srd35`, `dnd35`, `pf1e`, `rumblingstone`), letto dal manifest; nel contratto è
`components.schemas.Motore`. Non si restringe ai sistemi attivi, che stanno nell'altro campo. Un
`motore` fuori elenco passato a un tool è rifiutato con 422.

**Lavori lunghi.** Con l'intestazione `Prefer: respond-async` (RFC 7240, §4.1: il client dice
di preferire una risposta asincrona e il server può rispondere 202) il server avvia il tool in un
filo, risponde `202 Accepted` con `Location: /v1/lavori/ID` e `Preference-Applied:
respond-async`, e il client interroga il lavoro. Un parametro dopo il token (`respond-async;
wait=5`) è ignorato. I lavori in corso o in coda sono al massimo 32: oltre, `429` con
`Retry-After`. Un lavoro finito si conserva finché non ne arrivano più di 200: poi il più
vecchio si scarta e la sua rotta dà 404.

**Esiti.** 200 busta (anche con `ok: false`: un'uscita ≠ 0 è un risultato); 202 lavoro avviato;
400 corpo non valido; 401 token mancante o sbagliato (con `WWW-Authenticate: Bearer`); 403 il tool o l'argomento
non è ammesso (in sola lettura, o vietato al server), o l'Host non è ammesso; 404 tool, rotta o lavoro
sconosciuto; 405 metodo non ammesso (con `Allow`); 413 corpo oltre 1 MiB; 422 argomenti che non
rispettano lo schema; 429 troppi lavori; 501 `Transfer-Encoding` (serve `Content-Length`);
500 guasto interno, con il dettaglio su stderr e non nella risposta.

## Che cosa difende

- **Solo loopback.** `Server` non ha un parametro dell'indirizzo: si lega a 127.0.0.1 e basta.
  L'intestazione `Host` deve essere `127.0.0.1:PORTA` o `localhost:PORTA`, altrimenti 403: è la
  difesa contro il DNS rebinding.
- **Token.** Confronto a tempo costante (`hmac.compare_digest`). Il 404 e il 405 arrivano prima
  del controllo del token: le rotte sono pubbliche nel contratto e non escono dati.
- **Niente CORS.** Il server non invia intestazioni CORS e non risponde a `OPTIONS`: un browser
  non può fare richieste autenticate da un'altra origine.
- **Sola lettura.** Ciò che non è fra gli ammessi è rifiutato con 403 prima di costruire la
  riga di comando, anche con `Prefer: respond-async`: un rifiuto non diventa mai un lavoro.
- **Risorse.** Corpo massimo 1 MiB, tempo massimo per tool (`--timeout`, 120 s), 15 s di silenzio
  del client sul socket, tetto ai lavori in coda.

## Soglie di ADR-0181, misurate (22/12/2026, 4 CPU)

| Soglia | Misura |
|---|---|
| `scripts/api_rotte.py` entro 400 righe | 307 righe |
| carico 20 richieste al secondo per 10 s, mediana sotto 200 ms (`python3 scripts/tests/carico_api.py --check`) | `GET /v1/salute`: 200 richieste, 0 errori, mediana 1,1 ms, p95 1,4 ms. `POST /v1/tool/regole_claude` (un tool vero, un processo figlio per richiesta): 200 richieste, 0 errori, mediana 31–40 ms, p95 47 ms |
| un caso vero che chieda WebSocket o un flusso di eventi | nessuno: i lavori lunghi si interrogano |

Nessuna soglia fallisce, quindi Starlette con uvicorn non entra.

## Limiti dichiarati

- Niente HTTPS, WebSocket o flusso di eventi. Un solo utente locale fidato: il token sta nella
  memoria del processo e nell'ambiente di chi lo avvia.
- `ThreadingHTTPServer` usa un filo per connessione: va bene per un uso locale, non per un
  carico di rete. Il carico misurato ha 20 richieste al secondo, non di più.
- I lavori vivono nella memoria del processo e si perdono allo spegnimento; i processi figli di
  un lavoro in corso non vengono fermati con il server.
- `esegui` tiene in memoria l'uscita del processo figlio prima di troncarla a 256 KiB: la taglia
  è limitata nel risultato, non nella RAM.
- Il messaggio di un guasto di un lavoro può contenere percorsi locali.
- Il contratto non ha ancora un client generato né una prova da un modulo di Foundry (R-240); i
  comandi dei plugin non hanno un esecutore (vedi la [guida dei plugin](../how-to/GUIDA-PLUGIN-DI-DM.md)).
- Il contratto è un file di 660 KB circa, perché ogni tool ha la sua rotta con lo schema
  d'ingresso e d'uscita; le risposte comuni stanno in `components`.
