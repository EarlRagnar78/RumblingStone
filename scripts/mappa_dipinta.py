#!/usr/bin/env python3
"""La pipeline ibrida delle mappe dipinte, rifacibile da un solo comando (R-288, ADR-0186).

Lo standard scelto da Jfs il 21/12 («mi piace il pannello a destra»): pianta in bianco e nero e Canny dal
contratto JSON, pittura su Kaggle con due kernel (v5 per i dettagli, v4 per colore e muri: immagini identiche alla v3 votata), poi quattro
post-elaborazioni sulla CPU e le misure. Tutti i numeri stanno in `PARAMETRI-P4.json`, chiave
`standard_mappe_dipinte` (sotto-chiave `eseguibile`); questo script non ne ha di suoi.

Si lancia da `python3 scripts/dm.py mappa-dipinta <azione>` (ADR-0002); gli script degli esperimenti in
`plans/esperimenti/pipeline-ibride-layout-mappe-2026-12-18/` restano com'erano, come prova.

Azioni:
  piano     i passi in ordine, i parametri e ciò che il comando NON fa (non serve nessuna libreria)
  prepara   dalla pianta (PNG del render, mai nel repo): ritaglio e Canny; confronta il Canny dei kernel
  pittura   stampa il comando `kaggle kernels push -p ...` e dice se la regola delle 4 ore lo permette;
            spinge solo con --lancia, e solo se la regola è rispettata (e registra il lancio)
  cpu       i quattro passi sulla CPU: colore, muri, contrasto, strati
  misure    contro gli AP, gate sulla posizione degli oggetti, muri e pavimento

La pittura su Kaggle, il voto cieco di Jfs e il gate d'uscita sulle licenze NON sono qui: `piano` dice perché.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable

SCRIPTS = Path(__file__).resolve().parent
REPO = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))

import kaggle_attesa as KA  # noqa: E402
import mappa_dipinta_passi as P  # noqa: E402

ESPERIMENTO = REPO / "plans" / "esperimenti" / "pipeline-ibride-layout-mappe-2026-12-18"
PARAMETRI = ESPERIMENTO / "PARAMETRI-P4.json"
CONTRATTO_PREDEFINITO = REPO / "07_il Portale Della Forgia Eterna" / "Mappe" / "contratti-json" / "ARC07-STANZA-DELLA-CORONA.json"
PAGINE_AP_PREDEFINITE = Path("/mnt/project-files/pipeline-ibride-2026-12-18/p4/ap")


# ------------------------------------------------------------------ parametri

def tutti_i_parametri(path: Path = PARAMETRI) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def standard(path: Path = PARAMETRI) -> dict:
    """I parametri eseguibili dello standard: `standard_mappe_dipinte.eseguibile`."""
    return tutti_i_parametri(path)["standard_mappe_dipinte"]["eseguibile"]


def nome_uscita(par: dict) -> str:
    return par["pittura"]["file_uscita"].format(scala=par["pittura"]["scala"], seme=par["pittura"]["seme"])


def _chiave_kernel(par: dict, nome: str) -> str:
    for chiave in ("kernel_dettaglio", "kernel_colore"):
        if par["pittura"][chiave]["nome"] == nome:
            return chiave
    noti = [par["pittura"][c]["nome"] for c in ("kernel_dettaglio", "kernel_colore")]
    raise ValueError(f"kernel sconosciuto: {nome!r} ({' | '.join(noti)})")


def cartella_kernel(par: dict, chiave: str, base: Path = ESPERIMENTO) -> Path:
    return base / par["pittura"][chiave]["cartella"]


# ------------------------------------------------------------------ regola delle quattro ore

def _ora(testo: str) -> datetime:
    return datetime.fromisoformat(testo.replace("Z", "+00:00"))


def regola_intervallo(eventi: list[dict], adesso: datetime, ore: float = 4) -> dict:
    """Una richiesta Kaggle ogni `ore` ore per TUTTO il progetto (ADR-0186): conta l'ultimo `lancio` di qualunque kernel.

    Gli `stato` e le `esecuzione` non sono richieste. Restituisce si_puo, l'ultimo lancio e quando si potrà.
    """
    lanci = [e for e in eventi if e.get("ev") == "lancio"]
    if not lanci:
        return {"si_puo": True, "ultimo": None, "prossimo": None, "ore_trascorse": None}
    ultimo = max(lanci, key=lambda e: _ora(e["t"]))
    t = _ora(ultimo["t"])
    prossimo = t + timedelta(hours=ore)
    return {"si_puo": adesso >= prossimo, "ultimo": {"t": ultimo["t"], "slug": ultimo["slug"]},
            "prossimo": prossimo.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "ore_trascorse": round((adesso - t).total_seconds() / 3600, 2)}


def _esegui(cmd: list[str]) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=600)  # nosemgrep: python.lang.security.audit.dangerous-subprocess-use-audit
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def pittura(par: dict, kernel: str, registro: Path | None = None, adesso: datetime | None = None,
            esegui: Callable[[list[str]], tuple[int, str]] = _esegui, scrivi_riga: Callable[[str], None] = print,
            lancia: bool = False) -> int:
    """Il passo su Kaggle: stampa il comando, controlla la regola, spinge solo con `lancia`.

    Mai spinge senza `lancia`; mai spinge a regola rotta (anche con `lancia`); registra il lancio solo se il
    push è riuscito. L'attesa (`kaggle_attesa.py attendi`) e lo scarico dell'uscita restano a chi lancia.
    """
    cartella = cartella_kernel(par, _chiave_kernel(par, kernel))
    meta = json.loads((cartella / "kernel-metadata.json").read_text(encoding="utf-8"))
    slug = meta["id"]
    registro = registro or KA.registro_predefinito()
    adesso = adesso or datetime.now(timezone.utc)
    ore = par["pittura"]["intervallo_ore_fra_richieste"]
    r = regola_intervallo(KA.leggi(registro), adesso, ore)
    cmd = ["kaggle", "kernels", "push", "-p", str(cartella)]
    dest = par["pittura"]["cartella_uscita_kernel"]
    scrivi_riga(f"kernel {kernel} ({slug}): {cartella.relative_to(REPO) if cartella.is_relative_to(REPO) else cartella}")
    scrivi_riga("comando:  " + " ".join(cmd))
    if r["ultimo"]:
        scrivi_riga(f"ultima richiesta del progetto: {r['ultimo']['t']} ({r['ultimo']['slug']}), {r['ore_trascorse']} h fa; "
                    f"registro {registro}")
    else:
        scrivi_riga(f"nessuna richiesta nel registro {registro}")
    if r["si_puo"]:
        scrivi_riga(f"regola delle {ore} ore: rispettata, si può spingere")
    else:
        scrivi_riga(f"regola delle {ore} ore: NON rispettata, non prima di {r['prossimo']}")
    if not lancia:
        scrivi_riga("senza --lancia non spingo niente: il comando sopra lo lanci tu, poi `python3 scripts/kaggle_attesa.py lancio "
                    f"{slug}` se non passi da qui")
    elif not r["si_puo"]:
        scrivi_riga(f"✗ --lancia rifiutato: una richiesta Kaggle ogni {ore} ore per tutto il progetto")
        return 1
    else:
        rc, out = esegui(cmd)
        if rc != 0:
            scrivi_riga(f"✗ il push è fallito (codice {rc}), niente registrato: {out.strip()[-300:]}")
            return 1
        KA.scrivi(registro, {"t": adesso.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "slug": slug, "ev": "lancio"})
        scrivi_riga("✓ spinto e registrato il lancio")
    scrivi_riga("poi:")
    scrivi_riga(f"  python3 scripts/kaggle_attesa.py attendi {slug}")
    scrivi_riga(f"  kaggle kernels output {slug} -p <cartella-locale-fuori-dal-repo>   # l'immagine è {dest}/{nome_uscita(par)}")
    return 0


# ------------------------------------------------------------------ piano

def piano(par: dict, tutti: dict) -> str:
    p, ing, ste = par["pittura"], par["ingresso"], par["strati"]
    ct, kd, kc = par["contrasto"], p["kernel_dettaglio"], p["kernel_colore"]
    pesi, lib = tutti["pesi"], tutti["librerie"]
    forte = ct["forte"]
    righe = [
        "Pipeline ibrida delle mappe dipinte: lo standard di Jfs del 21/12 (R-288, ADR-0186)",
        "Parametri: plans/esperimenti/pipeline-ibride-layout-mappe-2026-12-18/PARAMETRI-P4.json, standard_mappe_dipinte.eseguibile",
        "",
        "1. prepara   (CPU; python3 scripts/dm.py mappa-dipinta prepara --pianta PIANTA.png --uscita DIR)",
        "   Dal contratto JSON si rende la pianta in bianco e nero (`render_map_svg.py --map N --tema pianta`, poi `export_map_png.py --scale 2`).",
        f"   Ritaglio della scacchiera {ing['ritaglio_scacchiera_px']} px, ridimensionato a {ing['dimensione_px']} (Lanczos);",
        f"   Canny {ing['canny'][0]}/{ing['canny'][1]} su luminanza sfocata {ing['sfocatura_gaussiana']}x{ing['sfocatura_gaussiana']}; rosa dei venti azzerata.",
        "   Il Canny sta già dentro i due kernel (costante CANNY): `prepara` dice se coincide con quello rifatto.",
        "",
        "2. pittura   (Kaggle; python3 scripts/dm.py mappa-dipinta pittura --kernel v5|v4 [--lancia])",
        f"   Due kernel script, SDXL base + ControlNet canny: {kd['cartella']} ({kd['nome']}, dettagli) e {kc['cartella']} ({kc['nome']}, la base del resto).",
        f"   Scala ControlNet {p['scala']}, seme {p['seme']}, {tutti['v3_1024']['passi']} passi, CFG {tutti['v3_1024']['cfg']}, {tutti['v3_1024']['risoluzione'][0]}x{tutti['v3_1024']['risoluzione'][1]}, "
        f"scheduler {lib['scheduler']}, GPU {lib['gpu']}, diffusers {lib['diffusers']}, transformers {lib['transformers']}.",
        f"   Pesi: dataset privato con gli originali Hugging Face ({pesi['controlnet_canny_sdxl']['originale']}), SDXL base da Kaggle Models; sha256 verificati nel kernel:",
    ]
    for gruppo in ("sdxl_base", "controlnet_canny_sdxl"):
        for nome, sha in pesi[gruppo]["sha256"].items():
            righe.append(f"     {nome}  {sha}")
    righe += [
        f"   Regola: {p['regola']}. Una richiesta sola ogni {p['intervallo_ore_fra_richieste']} ore, quindi i due kernel si spingono a quattro ore uno dall'altro.",
        f"   Uscita di ogni kernel: {p['cartella_uscita_kernel']}/{nome_uscita(par)}.",
        "",
        "3. colore    (CPU; python3 scripts/dm.py mappa-dipinta cpu --dettaglio V5.png --colore V3.png --contratto C.json --uscita DIR)",
        f"   Luminosità L della v5, canali a e b della v3 sfocati di {par['colore']['sigma_px']:g} px (modo {par['colore']['modo']}, spazio Lab) → 1-colore.png.",
        f"4. muri      le celle {par['muri']['terreno']} del contratto prese dalla v3 (confine sulle linee delle caselle, nessuna sfumatura) → 2-muri.png.",
        f"5. contrasto CLAHE su L di Lab (clip {forte['clahe_clip']}, griglia {forte['clahe_griglia'][0]}x{forte['clahe_griglia'][1]}), poi nitidezza "
        f"addWeighted(im, {forte['unsharp']['peso']}, GaussianBlur(sigma {forte['unsharp']['sigma']}), {forte['unsharp']['peso_sfocata']}) → 3-contrasto.png.",
        f"6. strati    griglia {ste['stile']} (doppio tratto, scalato su larghezza/768), contorno dei muri, coordinate A-J e 01-13, chiavi d'area dal contratto, scala 4,5 m, bussola → 4-strati.png.",
        "   Nessuno dei passi 3-6 è pittura del modello: sono post-elaborazioni sulla CPU, dichiarate tali.",
        "",
        "7. misure    (CPU; python3 scripts/dm.py mappa-dipinta misure --pittura 3-contrasto.png --contratto C.json [--pagine-ap DIR] [--controllo])",
        "   - misura_mappa: sei metriche (saturazione, valore, RMS, colori, bordi, Otsu) contro i cinque AP: gli intervalli stanno nei parametri;",
        "     con --pagine-ap si rimisurano i ritagli, che stanno solo in /mnt e mai nel repo; se mancano il passo dice che li salta;",
        f"   - gate_oggetti: posizione degli oggetti del contratto, soglie AUC >= {par['misure']['gate_oggetti']['soglia_auc']} e richiamo >= {par['misure']['gate_oggetti']['soglia_richiamo']}, "
        "con --controllo gli stessi oggetti spostati: deve bocciare;",
        "   - muri_pavimento: differenza di luminosità, bordi e grana fra le celle muro e quelle di pavimento.",
        "",
        "Cosa il comando NON fa:",
        "  - non dipinge: la pittura è su Kaggle (GPU), `pittura` stampa il comando e spinge solo con --lancia a regola delle 4 ore rispettata;",
        "    non aspetta il kernel e non scarica l'uscita (`kaggle_attesa.py attendi`, `kaggle kernels output`);",
        "  - non sceglie: il voto cieco è di Jfs, e una mappa dipinta non entra finché non lo dà;",
        "  - non fa il gate d'uscita sulle licenze (GATE-USCITA-LICENZE.md, skill rumblingstone-edizione): le immagini dipinte non escono dal repo né dalla macchina;",
        "  - non vede se l'oggetto è quello giusto (il gate misura che nella casella c'è qualcosa) né se la pittura è bella: restano il confronto a vista e il voto;",
        "  - non rifà da solo il colore e l'unione dei muri per un'altra mappa: valgono dove le due pitture hanno la stessa pianta (stesso Canny);",
        "  - non porta nel repo immagini dipinte né pagine degli AP.",
        "",
        "Scarto dichiarato dello standard contro gli AP: " + tutti["standard_mappe_dipinte"]["scarto_dichiarato"],
    ]
    return "\n".join(righe)


# ------------------------------------------------------------------ azioni su file

def _leggi(cv2, path: Path):
    im = cv2.imread(str(path))
    if im is None:
        raise FileNotFoundError(f"immagine non leggibile: {path}")
    return im


def azione_prepara(par: dict, args: argparse.Namespace) -> int:
    cv2, pil = P.libreria("cv2"), P.libreria("PIL.Image")
    ing = par["ingresso"]
    out = Path(args.uscita)
    out.mkdir(parents=True, exist_ok=True)
    rit, can = P.canny_da_pianta(pil.open(args.pianta), ing["ritaglio_scacchiera_px"], ing["dimensione_px"], ing["canny"],
                                 ing["sfocatura_gaussiana"], ing["rosa_dei_venti_a_768"], ing["dimensione_base_rosa_px"])
    rit.save(out / "pianta-ritaglio.png")
    cv2.imwrite(str(out / "canny.png"), can)
    print(f"pianta-ritaglio.png e canny.png in {out} ({can.shape[1]}x{can.shape[0]}, {int((can > 0).sum())} px di bordo)")
    esito = 0
    for chiave in ("kernel_dettaglio", "kernel_colore"):
        k = par["pittura"][chiave]
        testo = (cartella_kernel(par, chiave) / "rs-r288-p4.py").read_text(encoding="utf-8")
        inc = P.canny_incorporato(testo)
        if inc is None:
            print(f"kernel {k['nome']}: nessun Canny incorporato (CANNY): l'ingresso va dato a mano")
        elif inc.shape == can.shape and (inc == can).all():
            print(f"kernel {k['nome']}: il Canny incorporato è identico a quello rifatto")
        else:
            print(f"kernel {k['nome']}: il Canny incorporato è DIVERSO da quello rifatto: la pittura partirebbe da un'altra pianta")
            esito = 1
    return esito


def azione_cpu(par: dict, args: argparse.Namespace) -> int:
    cv2 = P.libreria("cv2")
    contratto = json.loads(Path(args.contratto).read_text(encoding="utf-8"))
    out = Path(args.uscita)
    out.mkdir(parents=True, exist_ok=True)
    det, col = _leggi(cv2, Path(args.dettaglio)), _leggi(cv2, Path(args.colore))
    muri_da = _leggi(cv2, Path(args.muri)) if args.muri else col
    loc = P.trasferisci_colore(det, col, par["colore"]["modo"], par["colore"]["sigma_px"])
    cv2.imwrite(str(out / "1-colore.png"), loc)
    comp = P.composita_muri(loc, muri_da, contratto, par["muri"]["terreno"])
    cv2.imwrite(str(out / "2-muri.png"), comp)
    fin = P.post_contrasto(comp, par["contrasto"]["modo"], par["contrasto"])
    cv2.imwrite(str(out / "3-contrasto.png"), fin)
    stile = args.stile or par["strati"]["stile"]
    T = P.strati(fin, contratto, par["strati"], stile, P.chiavi(contratto), par["muri"]["terreno"])
    T.save(out / "4-strati.png")
    print(f"1-colore.png, 2-muri.png, 3-contrasto.png, 4-strati.png ({T.size[0]}x{T.size[1]}, griglia {stile}) in {out}")
    print("post-elaborazioni sulla CPU, non pittura; le immagini restano fuori dal repo")
    return 0


def azione_misure(par: dict, args: argparse.Namespace) -> int:
    cv2 = P.libreria("cv2")
    mis = par["misure"]
    contratto = json.loads(Path(args.contratto).read_text(encoding="utf-8"))
    im = _leggi(cv2, Path(args.pittura))
    terreno = par["muri"]["terreno"]
    rc = 0
    print("== misura_mappa (contro gli AP) ==")
    try:
        m = P.misura_mappa(im, mis)
        riferimento, fonte = mis["riferimento_ap"], "numeri già misurati sui cinque AP (PARAMETRI-P4.json)"
        pagine = sorted(Path(args.pagine_ap).glob("*.png")) if Path(args.pagine_ap).is_dir() else []
        if pagine:
            riferimento, fonte = {p.stem: P.misura_mappa(_leggi(cv2, p), mis) for p in pagine}, f"{len(pagine)} pagine in {args.pagine_ap}"
        else:
            print(f"pagine AP non trovate in {args.pagine_ap}: salto la rimisura dei ritagli (le pagine stanno solo in /mnt, mai nel repo)")
        c = P.confronta_intervalli(m, riferimento)
        print(f"riferimento: {fonte}")
        for k, v in c.items():
            print(f"  {k:12} {v['valore']:<8} AP {v['intervallo'][0]}-{v['intervallo'][1]}  {'dentro' if v['dentro'] else 'FUORI'}")
        print(f"  dentro su {len(c)}: {sum(v['dentro'] for v in c.values())}")
    except P.LibreriaMancante as e:
        print(f"saltato: {e}")
    print("== gate_oggetti (posizione degli oggetti del contratto) ==")
    g = P.gate_oggetti(im, contratto, mis["gate_oggetti"], controllo=False, terreno=terreno)
    print(f"  {g['celle_oggetto']} celle oggetto, {g['celle_muro']} muro, {g['celle_libere']} libere: AUC {g['auc']} richiamo {g['richiamo']} "
          f"{'PASSA' if g['passa'] else 'NON PASSA'}")
    rc |= 0 if g["passa"] else 1
    if args.controllo:
        k = P.gate_oggetti(im, contratto, mis["gate_oggetti"], controllo=True, terreno=terreno)
        print(f"  controllo (oggetti spostati): AUC {k['auc']} richiamo {k['richiamo']} "
              f"{'NON BOCCIA: il gate non misura la posizione' if k['passa'] else 'bocciato, come deve'}")
        rc |= 1 if k["passa"] else 0
    print("== muri_pavimento ==")
    print(json.dumps(P.muri_pavimento(im, contratto, terreno, mis["muri_pavimento"]["margine_relativo"]), ensure_ascii=False, indent=1))
    return rc


# ------------------------------------------------------------------ riga di comando

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--parametri", type=Path, default=PARAMETRI, help="PARAMETRI-P4.json (predefinito: quello dell'esperimento)")
    sub = ap.add_subparsers(dest="azione", required=True)
    sub.add_parser("piano")
    a = sub.add_parser("prepara")
    a.add_argument("--pianta", required=True, help="PNG del render a pianta (fuori dal repo)")
    a.add_argument("--uscita", required=True)
    a = sub.add_parser("pittura")
    a.add_argument("--kernel", choices=["v4", "v5"], default=None)
    a.add_argument("--lancia", action="store_true", help="spinge davvero (solo a regola delle 4 ore rispettata)")
    a.add_argument("--registro", type=Path, default=None)
    a = sub.add_parser("cpu")
    a.add_argument("--dettaglio", required=True, help="pittura v5 (luminosità)")
    a.add_argument("--colore", required=True, help="pittura v3 (colore e, se manca --muri, anche i muri)")
    a.add_argument("--muri", default=None, help="pittura da cui prendere le celle muro (predefinita: --colore)")
    a.add_argument("--contratto", default=str(CONTRATTO_PREDEFINITO))
    a.add_argument("--uscita", required=True)
    a.add_argument("--stile", choices=["marcata", "ciano", "ap"], default=None)
    a = sub.add_parser("misure")
    a.add_argument("--pittura", required=True, help="la sola scacchiera, senza margini (3-contrasto.png)")
    a.add_argument("--contratto", default=str(CONTRATTO_PREDEFINITO))
    a.add_argument("--pagine-ap", default=str(PAGINE_AP_PREDEFINITE), help="cartella dei ritagli PNG delle pagine AP (solo in /mnt)")
    a.add_argument("--controllo", action="store_true", help="anche il controllo negativo del gate")
    arg = ap.parse_args(argv)
    try:
        par = standard(arg.parametri)
        if arg.azione == "piano":
            print(piano(par, tutti_i_parametri(arg.parametri)))
            return 0
        if arg.azione == "pittura":
            if arg.kernel is None:
                if arg.lancia:
                    print("✗ --lancia vuole --kernel v4 o v5: una richiesta alla volta", file=sys.stderr)
                    return 2
                rc = 0
                for k in ("v5", "v4"):
                    print(f"--- {k}")
                    rc |= pittura(par, k, arg.registro, lancia=False)
                return rc
            return pittura(par, arg.kernel, arg.registro, lancia=arg.lancia)
        if arg.azione == "prepara":
            return azione_prepara(par, arg)
        if arg.azione == "cpu":
            return azione_cpu(par, arg)
        return azione_misure(par, arg)
    except P.LibreriaMancante as e:
        print(f"✗ {e}", file=sys.stderr)
        return 3
    except FileNotFoundError as e:
        print(f"✗ {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
