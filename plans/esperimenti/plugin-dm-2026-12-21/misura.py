"""Misura: come si scoprono e si caricano i plugin di dm.py (entry point, importlib, pluggy)."""
import importlib.metadata as im, importlib.util, json, os, shutil, sys, tempfile, time
from pathlib import Path
import pluggy

N = int(sys.argv[1]) if len(sys.argv) > 1 else 20
base = Path(tempfile.mkdtemp())
cart, site = base / "plugin", base / "site"
cart.mkdir(); site.mkdir()
for i in range(N):
    (cart / f"p{i}.py").write_text(
        "import pluggy\nhookimpl = pluggy.HookimplMarker('dm')\n"
        f"@hookimpl\ndef dm_registra(registro):\n    registro['p{i}'] = lambda: {i}\n")
    d = site / f"p{i}-1.0.dist-info"; d.mkdir()
    (d / "METADATA").write_text(f"Metadata-Version: 2.1\nName: p{i}\nVersion: 1.0\n")
    (d / "entry_points.txt").write_text(f"[dm.plugin]\np{i} = p{i}\n")
    shutil.copy(cart / f"p{i}.py", site / f"p{i}.py")

def t(f):
    s = time.perf_counter(); r = f(); return (time.perf_counter() - s) * 1000, r

def con_importlib():
    reg = {}
    for p in sorted(cart.glob("*.py")):
        sp = importlib.util.spec_from_file_location(f"dmplugin_{p.stem}", p)
        m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); m.dm_registra(reg)
    return len(reg)

class Spec:
    @pluggy.HookspecMarker("dm")
    def dm_registra(self, registro): ...

def con_pluggy_file():
    pm = pluggy.PluginManager("dm"); pm.add_hookspecs(Spec); reg = {}
    for p in sorted(cart.glob("*.py")):
        sp = importlib.util.spec_from_file_location(f"dmplugin_{p.stem}", p)
        m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); pm.register(m, name=p.stem)
    pm.hook.dm_registra(registro=reg); return len(reg)

def con_entry_point():
    sys.path.insert(0, str(site)); reg = {}
    for ep in im.entry_points(group="dm.plugin"):
        ep.load().dm_registra(reg)
    sys.path.remove(str(site)); return len(reg)

out = {"N": N}
for nome, f in [("importlib", con_importlib), ("pluggy+importlib", con_pluggy_file), ("entry_point", con_entry_point)]:
    ms, n = t(f); out[nome] = {"ms": round(ms, 1), "caricati": n}
# senza installazione: un clone pulito non ha dist-info
out["entry_point_senza_installazione"] = len(list(im.entry_points(group="dm.plugin")))
# ostile 1: entry point che punta a os:system
d = site / "ostile-1.0.dist-info"; d.mkdir()
(d / "METADATA").write_text("Metadata-Version: 2.1\nName: ostile\nVersion: 1.0\n")
(d / "entry_points.txt").write_text("[dm.plugin]\nostile = os:system\n")
sys.path.insert(0, str(site))
ep = [e for e in im.entry_points(group="dm.plugin") if e.name == "ostile"][0]
out["ostile_os_system_caricato"] = ep.load() is os.system
# ostile 2: due plugin con lo stesso nome di modulo -> collisione
out["ostile_nome_doppio"] = len([e for e in im.entry_points(group="dm.plugin") if e.name == "p0"])
# ostile 3: importlib da cartella fidata rifiuta percorsi fuori (controllo esplicito, 3 righe)
def da_cartella(p):
    p = Path(p).resolve()
    if cart.resolve() not in p.parents: raise PermissionError(p)
    return p
try: da_cartella("/usr/lib/python3/os.py"); out["ostile_fuori_cartella_rifiutato"] = False
except PermissionError: out["ostile_fuori_cartella_rifiutato"] = True
print(json.dumps(out, indent=1))
