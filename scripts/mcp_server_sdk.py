#!/usr/bin/env python3
"""mcp_server_sdk.py — il server MCP con l'SDK ufficiale, accanto a quello a mano (R-305).

Stessa porta, stesse sei difese: il catalogo, le difese S-1/S-5/S-7, la
costruzione dell'argv e l'esecuzione stanno in `dmcore/esecutore.py` e questo
file non ne ha una copia. Cambia solo il protocollo: JSON-RPC, handshake,
versioni e trasporto li gestisce l'SDK `mcp` (PyPI, MIT, repo
modelcontextprotocol/python-sdk).

È in canale unstable (ADR-0099). Non sostituisce `mcp_server.py` finché la
misura di `misura_mcp_sdk.py` e i run di CI non dicono di sì (ADR-0192, R-305).

    python3 scripts/mcp_server_sdk.py                 # sola lettura (difetto)
    python3 scripts/mcp_server_sdk.py --allow-write   # lascia partire tutto, per la sessione
    python3 scripts/mcp_server_sdk.py --self-check    # verifica l'SDK e il catalogo, non parla il protocollo

stdout è il canale del protocollo: la diagnostica va su stderr.
"""
from __future__ import annotations

import argparse
import contextlib
import signal
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from dmcore import __version__ as VERSIONE_PROGETTO  # noqa: E402
from dmcore.esecutore import (  # noqa: E402
    TIMEOUT, Rifiuto, a_mcp, carica, controlla, costruisci, descrittore, esegui, ferma_ai_segnali, istruzioni, CHIUSURA, visibile,
)

NOME = "rumblingstone-tools"
PARAMETRI = -32602   # JSON-RPC «invalid params», lo stesso codice del server a mano


def costruisci_server(catalogo: dict[str, dict], scrittura: bool = False,
                      timeout: int = TIMEOUT):
    """Il `Server` dell'SDK con i due gestori che servono: elenco e chiamata."""
    from mcp import types
    from mcp.server import Server
    from mcp.shared.exceptions import MCPError

    async def elenca(_ctx, _params) -> types.ListToolsResult:
        return types.ListToolsResult(tools=[
            types.Tool(**descrittore(n, t)) for n, t in sorted(visibile(catalogo, scrittura).items())])

    async def chiama(_ctx, params: types.CallToolRequestParams) -> types.CallToolResult:
        try:
            t = controlla(catalogo, params.name, params.arguments or {}, scrittura)
            argv = costruisci(t, params.arguments or {})
        except Rifiuto as e:                     # come il server a mano: errore del protocollo, -32602
            raise MCPError(PARAMETRI, str(e)) from e
        import anyio.to_thread          # il tool gira in un thread: il ciclo dell'SDK serve ping e cancellazioni
        r = a_mcp(await anyio.to_thread.run_sync(esegui, t, argv, timeout))
        r.pop("_codice", None)
        r.pop("_durata", None)
        return types.CallToolResult(
            isError=r["isError"],
            content=[types.TextContent(type="text", text=c["text"]) for c in r["content"]])

    return Server(NOME, version=VERSIONE_PROGETTO, instructions=istruzioni(scrittura),
                  on_list_tools=elenca, on_call_tool=chiama)


ATTESA_RISPOSTE = 5.0   #: secondi di margine, alla fine di stdin, per le risposte ancora dovute


@contextlib.asynccontextmanager
async def con_drain(lettura, scrittura, attesa: float = ATTESA_RISPOSTE):
    """Fra il trasporto stdio dell'SDK e il server: alla fine di stdin la lettura resta
    aperta finché ogni richiesta letta ha la sua risposta scritta, o scade `attesa`.

    Senza, l'SDK (2.3.0 e 2.4.0, python-sdk #2678) tratta la fine di stdin come chiusura
    immediata e perde le risposte ancora in volo: un client che scrive tutto e chiude
    (`printf ... | server`) ne riceve 3 o 5 su 7. Sul nostro carico: 4 o 5 su 7 senza,
    7 su 7 con (misure in `plans/esperimenti/standard-vs-custom-2026-12-21/`)."""
    import anyio
    import mcp_types as types
    from mcp.shared.message import SessionMessage

    in_volo: set = set()
    server_in, server_in_rx = anyio.create_memory_object_stream[SessionMessage | Exception](64)
    out_tx, server_out = anyio.create_memory_object_stream[SessionMessage](64)

    async def avanti():
        async with server_in:
            async for m in lettura:
                if isinstance(m, SessionMessage) and isinstance(m.message, types.JSONRPCRequest):
                    in_volo.add(m.message.id)
                await server_in.send(m)
            with anyio.move_on_after(attesa):          # fine di stdin: aspetta le risposte, non oltre
                while in_volo:
                    await anyio.sleep(0.01)

    async def indietro():
        async with scrittura:
            async for m in server_out:
                await scrittura.send(m)
                msg = getattr(m, "message", None)
                if isinstance(msg, (types.JSONRPCResponse, types.JSONRPCError)):
                    in_volo.discard(msg.id)

    async with anyio.create_task_group() as tg:
        tg.start_soon(avanti)
        tg.start_soon(indietro)
        yield server_in_rx, out_tx
        await out_tx.aclose()


async def gira(server) -> None:
    from mcp.server.stdio import stdio_server
    ferma_ai_segnali(signal.SIGINT, *CHIUSURA)   # i tool girano in un thread; qui asyncio ha già il suo gestore
    async with stdio_server() as (lettura, scrittura):
        async with con_drain(lettura, scrittura) as (lettura2, scrittura2):
            await server.run(lettura2, scrittura2, server.create_initialization_options())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--allow-write", action="store_true")
    ap.add_argument("--self-check", action="store_true")
    ap.add_argument("--timeout", type=int, default=TIMEOUT)
    a = ap.parse_args(argv)
    try:
        import mcp  # noqa: F401
    except ImportError:
        print("mcp_server_sdk: manca l'SDK `mcp` (pip install mcp)", file=sys.stderr)
        return 2
    catalogo = carica()
    server = costruisci_server(catalogo, a.allow_write, a.timeout)
    if a.self_check:
        print(f"ok · {len(catalogo)} tool · SDK mcp {getattr(mcp, '__version__', '?')}")
        return 0
    import anyio
    anyio.run(gira, server)
    return 0


if __name__ == "__main__":
    sys.exit(main())
