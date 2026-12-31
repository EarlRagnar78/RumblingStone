#!/usr/bin/env python3
"""validate_booklets.py — il gate dei booklet: manifest, immagini, e la stampa vera.

Perché esiste. I booklet li leggono **due catene** — `build_booklet_html.py`
(schermo/Homebrewery, ADR-0013) e `export_booklet_typst.py` (stampa, ADR-0020) —
e fino al 2026-08-22 nessuno verificava né che le due leggessero le stesse
chiavi né che il volume da stampa compilasse. Il risultato: due booklet della
campagna non avevano **mai** compilato, e tredici immagini del Palio uscivano
in stampa come testo (`!Stemma Oca`). Difetti così non si scoprono guardando il
codice: si scoprono compilando.

Cosa controlla, in ordine di quanto fa male se salta:

1. **il manifest** contro `schemas/booklet_manifest.schema.json` — chiavi note,
   tipi, valori ammessi. Una chiave scritta male è una funzione che sparisce in
   silenzio;
2. **i file esistono** — capitoli, copertina, introduzione;
3. **le immagini dei master esistono** — è il controllo che avrebbe fermato il
   Palio: un `![...](...)` che punta a un file assente diventa un buco; una
   mappa generata entra solo come pianta in stampa con la sua legenda (ADR-0106);
   una griglia che il renderer sa disegnare non si stampa (va la pianta);
   il `.hb.md` committato è quello che il manifest produce oggi;
4. **la parità fra le catene** — quali chiavi consuma ognuna, e quali restano
   inattive da una parte (avviso, non errore: `header` in stampa *deve* restare
   inattiva, perché lì la testatina segue il capitolo);
5. **la stampa** (`--stampa`, richiede il binario `typst`) — compila ogni
   manifest e verifica che il PDF esista, non sia un guscio vuoto, **abbia i
   segnalibri** e non stampi **apparato di lavoro** oltre il tetto del volume
   in `apparato-residui.json` (ADR-0070, con PyMuPDF). È il gate che in CI trasforma «compilava sul portatile del DM»
   in un fatto verificato.

Uso:
    python3 scripts/validate_booklets.py                 # tutti i manifest del repo
    python3 scripts/validate_booklets.py M.manifest.json # solo questo
    python3 scripts/validate_booklets.py --stampa        # + compila davvero
    python3 scripts/validate_booklets.py --json          # esito machine-readable

Dipendenze: stdlib. `--stampa` richiede il binario `typst` (Apache 2.0) e senza
di quello **salta** il controllo dichiarandolo, invece di fingere di averlo fatto.

Exit code: 0 = tutto verde · 1 = almeno un errore · 2 = uso errato.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "scripts" / "schemas" / "booklet_manifest.schema.json"
ESPORTATORE = ROOT / "scripts" / "export_booklet_typst.py"

sys.path.insert(0, str(ROOT / "scripts"))
import typst_motore  # noqa: E402  (ADR-0116)
from dmcore.testo import difetti_blocchi  # noqa: E402

# Chi consuma cosa. La fonte di verità è lo schema (campo `description`), qui
# c'è la lettura operativa: se una chiave non compare in nessuna delle due, è
# una chiave morta e va tolta dal manifest.
SOLO_HTML = {"header", "player_footer", "cover_tag", "out"}
SOLO_STAMPA = {"front_matter", "carta", "capolettera", "fregio", "chi_si_incontra", "pagine_nei_rimandi"}

IMMAGINE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")


def carica_schema() -> dict:
    return json.loads(SCHEMA.read_text(encoding="utf-8"))


def _tipo_ok(valore, atteso: str) -> bool:
    return {
        "string": isinstance(valore, str),
        "boolean": isinstance(valore, bool),
        "array": isinstance(valore, list),
        "object": isinstance(valore, dict),
    }.get(atteso, True)


def _controlla_oggetto(dato: dict, schema: dict, dove: str, errori: list[str]) -> None:
    """Il sottoinsieme di JSON Schema che questi manifest usano davvero.

    Niente libreria esterna: `required`, `additionalProperties`, `type`, `enum`
    e `anyOf` coprono per intero il contratto. Aggiungere una regola qui è
    meglio che aggiungere una dipendenza al repo.
    """
    for chiave in schema.get("required", []):
        if chiave not in dato:
            errori.append(f"{dove}: manca la chiave obbligatoria «{chiave}»")
    proprieta = schema.get("properties", {})
    if schema.get("additionalProperties") is False:
        for chiave in dato:
            if chiave not in proprieta:
                errori.append(f"{dove}: chiave sconosciuta «{chiave}» "
                              f"(nessuna delle due catene la legge: o è un refuso o va tolta)")
    for chiave, valore in dato.items():
        sotto = proprieta.get(chiave)
        if not sotto:
            continue
        if "type" in sotto and not _tipo_ok(valore, sotto["type"]):
            errori.append(f"{dove}.{chiave}: atteso {sotto['type']}, trovato {type(valore).__name__}")
            continue
        if "enum" in sotto and valore not in sotto["enum"]:
            errori.append(f"{dove}.{chiave}: valore «{valore}» non ammesso "
                          f"(ammessi: {', '.join(map(str, sotto['enum']))})")
        if sotto.get("type") == "array" and isinstance(valore, list):
            for i, voce in enumerate(valore):
                if isinstance(voce, dict) and isinstance(sotto.get("items"), dict):
                    _controlla_oggetto(voce, sotto["items"], f"{dove}.{chiave}[{i}]", errori)
        # Un oggetto annidato (`colophon`) va sotto contratto come tutto il resto:
        # senza questa riga un refuso fra le sue chiavi passerebbe in silenzio —
        # cioe' proprio il difetto che lo schema esiste per impedire.
        if sotto.get("type") == "object" and isinstance(valore, dict):
            _controlla_oggetto(valore, sotto, f"{dove}.{chiave}", errori)


MAPPA = re.compile(r"_map\d\d_[^/]*\.svg$")


def _mappa_di_stampa(src: str, nome: str, master: Path) -> list[str]:
    """Una mappa generata entra nel booklet solo come pianta in stampa, con la
    sua legenda nello stesso master (ADR-0106): la pergamena e gli altri temi
    nella gabbia A4 scendono sotto i 7 pt e i filtri diventano raster."""
    if not MAPPA.search(src) or re.search(r"_legenda\d*\.svg$", src):
        return []
    if Path(src).parent.name != "rendered-stampa-pianta":
        return [f"mappa «{src}» in {nome}: nel booklet va la pianta in stampa "
                f"(rendered-stampa-pianta/, render_map_svg.py --tema pianta --stampa)"]
    base = src.removesuffix(".svg")
    # tutti i fogli della legenda che stanno sul disco (R-346: più d'uno se non entra in pagina)
    fogli = [f"{base}_legenda.svg"]
    while (master.parent / f"{base}_legenda{len(fogli) + 1}.svg").is_file():
        fogli.append(f"{base}_legenda{len(fogli) + 1}.svg")
    testo = master.read_text(encoding="utf-8")
    return [f"mappa «{src}» in {nome} senza la sua legenda ({Path(f).name})" for f in fogli if f not in testo]


APPARATO = re.compile(r"<!-- apparato -->.*?<!-- /apparato -->", re.S)


def _copia_del_dm(mp: Path, man: dict, cap: dict, src: str) -> list[str]:
    """Una mappa con «copia-dm» nel nome porta i segreti della scena: non entra
    in un manifest dei giocatori né in un capitolo da consegnare."""
    if not re.search(r"copia-(del-)?dm", Path(src).name, re.I):
        return []
    per_giocatori = "GIOCATOR" in mp.name.upper() or "GIOCATOR" in str(man.get("banner", "")).upper()
    if per_giocatori or cap.get("tag") == "player":
        return [f"mappa «{src}» in {cap['file']}: è la copia del DM e questo è materiale dei giocatori"]
    return []


def _griglie_stampate(master: Path, nome: str) -> list[str]:
    """Una griglia di mappa che il renderer sa disegnare non va in stampa: al
    suo posto va la pianta, e la griglia resta nel sorgente come apparato
    (ADR-0106). Le griglie schematiche, che il renderer non legge, restano."""
    sys.path.insert(0, str(ROOT / "scripts"))
    import render_map_svg as R  # noqa: PLC0415

    testo = APPARATO.sub("", master.read_text(encoding="utf-8"))
    return [f"griglia «{g['title'][:60]}» stampata in {nome}: metti la pianta "
            f"(rendered-stampa-pianta/) e la griglia fra <!-- apparato --> e <!-- /apparato -->"
            for g in R.extract_maps(testo)]


RECINTO = re.compile(r"^```([^\n]*)\n(.*?)^```", re.S | re.M)
BOX = re.compile(r"[\u2500-\u257F]")


def _schemi_ascii_stampati(master: Path, nome: str) -> list[str]:
    """Uno schema disegnato a caratteri (una sezione, una carta non in scala, una
    linea del tempo) non va in stampa: diventa uno schema di render_schemi.py o
    una tabella, e il disegno resta come apparato (ADR-0106 §5). Si riconosce dai
    caratteri di riquadro in un recinto senza linguaggio."""
    testo = APPARATO.sub("", master.read_text(encoding="utf-8"))
    errori = []
    for m in RECINTO.finditer(testo):
        if m.group(1).strip() not in ("", "text", "txt"):
            continue
        if len(BOX.findall(m.group(2))) >= 20:
            prima = next((r.strip() for r in m.group(2).splitlines() if r.strip()), "")
            errori.append(f"schema ASCII «{prima[:50]}» stampato in {nome}: fanne uno schema "
                          f"(scripts/render_schemi.py) o una tabella, e il disegno fra "
                          f"<!-- apparato --> e <!-- /apparato -->")
    return errori


def _blocchi_chiusi(man: dict, base: Path, rel) -> list[str]:
    """Ogni sorgente del volume ha i blocchi `storico`/`consegna`/`apparato`
    chiusi senza ambiguità, e i suoi titoli arrivano in stampa (R-352)."""
    nomi = [man.get("intro_md")]
    for cap in man.get("chapters", []):
        if isinstance(cap, dict):
            nomi += [cap.get(k) for k in ("file", "apertura", "chiusura")]
    errori = []
    for nome in dict.fromkeys(n for n in nomi if n):
        f = (base / nome).resolve()
        if f.is_file():
            errori += [f"{rel}: {nome}:{n}: {d}"
                       for n, d in difetti_blocchi(f.read_text(encoding="utf-8"))]
    return errori


def _hb_allineato(mp: Path, rel) -> list[str]:
    """Il .hb.md committato è quello che il manifest produce oggi. Si rifà
    con l'HTML (ADR-0003), ma nessuno lo controllava: il 2026-10-30 tre volumi
    di ARC-07 avevano l'HTML nuovo e il .hb.md di prima, senza il capitolo del
    barile. Si controlla solo dove il .hb.md esiste: generarlo resta una scelta."""
    sys.path.insert(0, str(ROOT / "scripts"))
    import build_booklet_html as B  # noqa: PLC0415

    try:
        out = B.percorso_hb(mp)
        if not out.is_file():
            return []
        atteso = B.testo_hb(mp)[1]
    except Exception as e:  # un manifest rotto è già un errore sopra
        return [f"{rel}: .hb.md non generabile — {e}"]
    if out.read_text(encoding="utf-8") != atteso:
        return [f"{rel}: {out.name} non allineato ai capitoli — "
                f"python3 scripts/build_booklet_html.py {rel} --format hb"]
    return []


def controlla_manifest(mp: Path, schema: dict) -> tuple[list[str], list[str]]:
    """(errori, avvisi) di un manifest: struttura, file, immagini, parità."""
    errori: list[str] = []
    avvisi: list[str] = []
    rel = mp.relative_to(ROOT) if ROOT in mp.parents else mp
    try:
        man = json.loads(mp.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return [f"{rel}: JSON non valido — {e}"], []
    base = mp.parent

    _controlla_oggetto(man, schema, str(rel), errori)

    for chiave in ("cover_image", "intro_md", "fregio"):
        if man.get(chiave) and not (base / man[chiave]).resolve().is_file():
            errori.append(f"{rel}.{chiave}: file mancante «{man[chiave]}»")

    for i, cap in enumerate(man.get("chapters", [])):
        if not isinstance(cap, dict) or "file" not in cap:
            continue
        f = (base / cap["file"]).resolve()
        if not f.is_file():
            errori.append(f"{rel}.chapters[{i}]: master mancante «{cap['file']}»")
            continue
        # Le immagini dei master: il controllo che avrebbe fermato il Palio.
        for alt, src in IMMAGINE.findall(f.read_text(encoding="utf-8")):
            if re.match(r"^[a-z]+://", src):
                avvisi.append(f"{rel}: immagine remota in «{cap['file']}» ({src}): "
                              f"in stampa non entra")
                continue
            if not (f.parent / src).resolve().is_file():
                errori.append(f"{rel}: immagine mancante «{src}» "
                              f"(citata in {cap['file']}, alt «{alt}»)")
            errori.extend(f"{rel}: {e}" for e in _mappa_di_stampa(src, cap["file"], f))
            errori.extend(f"{rel}: {e}" for e in _copia_del_dm(mp, man, cap, src))
        errori.extend(f"{rel}: {e}" for e in _griglie_stampate(f, cap["file"]))
        errori.extend(f"{rel}: {e}" for e in _schemi_ascii_stampati(f, cap["file"]))

    errori += _blocchi_chiusi(man, base, rel)
    errori += _hb_allineato(mp, rel)

    inattive_stampa = sorted(set(man) & SOLO_HTML)
    if inattive_stampa:
        avvisi.append(f"{rel}: chiavi che valgono solo per la catena HTML "
                      f"({', '.join(inattive_stampa)}) — in stampa restano inattive")
    return errori, avvisi


def controlla_volume(mp: Path, pdf: Path) -> list[str]:
    """Il PDF è un volume: non un guscio, e con i segnalibri se ha l'indice.

    La usa anche `validate_corredo.py --stampa`, che compila i volumi del
    corredo: così quei volumi si compilano una volta sola in CI e passano gli
    stessi controlli (lotto 7e di PIANO-AVVENTURE-COMMUNITY, 2026-10-22).
    """
    rel = mp.relative_to(ROOT) if ROOT in mp.parents else mp
    dati = pdf.read_bytes()
    problemi = []
    if len(dati) < 20_000:
        problemi.append(f"{rel}: PDF di {len(dati)} byte — è un guscio, non un volume")
    man = json.loads(mp.read_text(encoding="utf-8"))
    if man.get("front_matter", True) and b"/Outlines" not in dati:
        problemi.append(f"{rel}: PDF senza segnalibri — l'indice del volume è la "
                        f"ragione per cui esiste questa catena")
    return problemi


def manifest_dei_corredi() -> set[Path]:
    """I manifest che un `*.corredo.json` del repo dichiara come suoi volumi."""
    import validate_corredo as vc  # noqa: PLC0415
    return {m for c in vc.corredi_del_repo() for m in vc.manifest_del_corredo(c)}


def prova_stampa(mp: Path) -> list[str]:
    """Compila il volume e verifica che sia un volume: pagine e segnalibri.

    Il PDF esce accanto al manifest, dove l'esportatore lo mette sempre. Se non
    c'era prima, viene tolto dopo il controllo: un gate non lascia artefatti
    nell'albero di lavoro di chi lo esegue.
    """
    rel = mp.relative_to(ROOT) if ROOT in mp.parents else mp
    pdf = mp.parent / f"{mp.stem.replace('.manifest', '')}-STAMPA.pdf"
    cera_prima = pdf.is_file()
    try:
        esito = subprocess.run(
            [sys.executable, str(ESPORTATORE), str(mp), "--all"],
            capture_output=True, text=True, cwd=ROOT,
        )
        if esito.returncode != 0:
            coda = (esito.stderr or esito.stdout).strip().splitlines()[-6:]
            return [f"{rel}: la stampa fallisce — " + " / ".join(coda)]
        if not pdf.is_file():
            return [f"{rel}: la stampa dice di essere riuscita ma il PDF non c'è"]
        problemi = controlla_volume(mp, pdf)
        # L'apparato di lavoro stampato (ADR-0070): contro il tetto del volume.
        # Senza PyMuPDF non si misura, e `main` lo dice una volta.
        import validate_corredo as vc  # noqa: PLC0415 (importa questo modulo)
        pagine = vc.testo_del_pdf(pdf)
        if pagine is not None:
            problemi += vc.controlla_apparato(mp, pagine)
        return problemi
    finally:
        if not cera_prima:
            pdf.unlink(missing_ok=True)


def manifest_del_repo() -> list[Path]:
    fuori = []
    for p in sorted(ROOT.glob("**/*.manifest.json")):
        if p.name == "tools.manifest.json" or "/build/" in p.as_posix():
            continue
        fuori.append(p)
    return fuori


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("manifest", nargs="*", help="i manifest da controllare (default: tutti)")
    ap.add_argument("--stampa", action="store_true",
                    help="compila davvero ogni volume con typst e controlla i segnalibri")
    ap.add_argument("--salta-corredo", action="store_true",
                    help="con --stampa: non compila i volumi di un corredo, che "
                         "validate_corredo.py --stampa compila e misura (la CI li "
                         "compilava due volte)")
    ap.add_argument("--spiega", action="store_true",
                    help="elenca per esteso gli avvisi di parità fra le due catene")
    ap.add_argument("--json", action="store_true", help="esito machine-readable su stdout")
    args = ap.parse_args()

    elenco = [Path(m).resolve() for m in args.manifest] or manifest_del_repo()
    for m in elenco:
        if not m.is_file():
            print(f"✗ manifest non trovato: {m}", file=sys.stderr)
            return 2
    schema = carica_schema()

    errori: list[str] = []
    avvisi: list[str] = []
    for m in elenco:
        e, a = controlla_manifest(m, schema)
        errori += e
        avvisi += a

    stampati = 0
    saltati_corredo = 0
    saltata = ""
    if args.stampa:
        if not typst_motore.disponibile():
            saltata = ("typst non c'è (né il pacchetto PyPI né la CLI): controllo di stampa SALTATO "
                       "(vedi docs/how-to/GUIDA-BOOKLET-E-PDF.md §4)")
        elif not errori:
            try:
                import pymupdf  # noqa: F401, PLC0415
            except ImportError:
                saltata = ("PyMuPDF assente: l'apparato stampato NON è misurato "
                           "(pip install -r requirements-dev.txt, ADR-0070)")
            del_corredo = manifest_dei_corredi() if args.salta_corredo else set()
            for m in elenco:
                if m in del_corredo:
                    saltati_corredo += 1
                    continue
                errori += prova_stampa(m)
                stampati += 1
        else:
            saltata = "errori di manifest: la stampa non è stata provata"

    if args.json:
        print(json.dumps({
            "manifest": len(elenco), "errori": errori, "avvisi": avvisi,
            "stampati": stampati, "stampa_saltata": saltata,
            "saltati_corredo": saltati_corredo,
        }, ensure_ascii=False, indent=2))
        return 1 if errori else 0

    if args.spiega:
        for a in avvisi:
            print(f"  · {a}")
    elif avvisi:
        print(f"  · {len(avvisi)} avvisi di parità fra le due catene (--spiega per l'elenco)")
    for e in errori:
        print(f"  ✗ {e}", file=sys.stderr)
    if saltata:
        print(f"  ⚠ {saltata}", file=sys.stderr)
    if errori:
        print(f"✗ validate_booklets: {len(errori)} errori su {len(elenco)} manifest",
              file=sys.stderr)
        return 1
    coda = f", {stampati} compilati davvero" if stampati else ""
    if saltati_corredo:
        coda += (f", {saltati_corredo} del corredo lasciati a "
                 "validate_corredo.py --stampa")
    print(f"✓ validate_booklets: {len(elenco)} manifest{coda} — ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
