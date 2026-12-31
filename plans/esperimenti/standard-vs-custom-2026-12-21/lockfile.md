# R-306 · Lockfile con hash (uv) contro il bundle attuale

**Data**: 2026-12-26 · **Ramo**: r306 (= origin/main bfc23e7a) · **Canale**: unstable (ADR-0099)
**Perimetro**: solo pip. Non tocca requirements, script, piano né il bundle. Lavoro in `/tmp/lock`, fuori dal repo.
**Versioni**: uv 0.11.32 (la stessa fissata in CI).
**Verifica a freddo** (26/12): comandi rilanciati in una cartella temporanea nuova con cache uv vuota; le correzioni sono già nel testo.

## Riassunto per Jfs

Il lock è un elenco delle versioni esatte dei pacchetti Python, ciascuna con l'impronta (hash) dei suoi file: se un file scaricato è diverso, l'installazione si ferma. `uv`, che la CI usa già, lo genera.

**Cosa copre.**
- I pacchetti di `requirements.txt`, `requirements-dev.txt` e `requirements-mcp-sdk.txt`, compresi quelli che si tirano dietro.
- Per `requirements.txt` l'installazione con controllo delle impronte è riuscita su linux-x64.

**Cosa non copre.**
- Non contiene i pacchetti: per installare senza rete sul portatile serve ancora il bundle.
- Non copre le due librerie copiate nel repo (`LIBRERIE.toml`), che hanno già le loro impronte, né i programmi fuori da pip (typst, Blender, ComfyUI).
- `requirements-completo.txt` non si risolve con le impostazioni normali. Ci si riesce solo allentando una protezione contro i pacchetti falsi con lo stesso nome, oppure cambiando il modo di scaricare torch.
- Su linux-arm64, macOS e Windows l'installazione non è stata provata, e non si sa se Dependabot aggiorna bene un file con le impronte.

**Raccomandazione.** Un lock per ciascuno dei tre file, nel formato che `pip` legge già, generato da uno script e controllato in CI con un passo che avvisa senza bloccare. Il bundle resta com'è. Il formato nuovo `pylock.toml` per ora no: Dependabot non lo legge.

**Costo.** Uno script di poche decine di righe e un passo in CI; a ogni aggiornamento delle dipendenze il lock va rigenerato. Prima di adottarlo va provato su un ramo il comportamento di Dependabot.

**Cosa decidi tu.**
1. Adottare il lock come sopra, oppure restare con il solo bundle. Consiglio di adottarlo, con la prova su Dependabot come condizione: il passo non blocca niente e si toglie cancellando lo script e i file.
2. Cosa fare di `requirements-completo.txt`. Consiglio di lasciarlo per ora senza lock: la CI non lo installa e si può aggiungere in seguito.

## 1 · La misura: uv pip compile --generate-hashes

Comando: `cd /tmp/lock && uv pip compile <file> --generate-hashes --python-version 3.13 -o <out>`; conteggi con `grep -cE '^[A-Za-z0-9_.-]+==' <out>` (pacchetti) e `grep -o 'sha256:' <out> | wc -l` (hash, uno per file di wheel/sdist).

| File | Esito | Pacchetti | Hash (file) | Tempo |
|---|---|---|---|---|
| requirements.txt | ✅ rc 0 | 33 | 798 | 1,3 s |
| requirements-dev.txt | ✅ rc 0 | 85 | 1610 | 0,5 s |
| requirements-mcp-sdk.txt | ✅ rc 0 | 28 | 454 | 0,5 s |
| requirements-completo.txt (flag di default) | ❌ rc 1 | — | — | 1,8 s |
| requirements-completo.txt (`--index-strategy unsafe-best-match`) | ✅ rc 0 | 137 + 1 URL | 2778 | 0,6 s (cache calda) |
| requirements-completo.txt (`unsafe-best-match --prerelease=allow`) | ✅ rc 0, da scartare | 135 + 1 URL | 2615 | 0,6 s (cache calda) |

Nella verifica i tempi dei primi tre file sono stati 0,5 s ciascuno e quello del fallimento 1,7 s: dipendono da cache e rete, i conteggi coincidono.

Il fallimento di `completo`, nel messaggio di uv: «pip-audit>=2.10.1 depends on requests>=2.31.0 and only requests==2.28.1 is available», poi «pip-audit>=2.10.1 depends on requests>=3.0.0» e «spacy==3.8.21 depends on requests==2.28.1». Le ultime due frasi sono deduzioni del risolutore sulle sole versioni che vede, non i requisiti dei pacchetti. Su PyPI `spacy` 3.8.21 chiede `requests>=2.13.0,<3.0.0` e `pip-audit` 2.10.1 chiede `requests>=2.31.0`: sono compatibili. Il file chiede `spacy>=3.8.21`, senza fissarlo.

La causa: l'indice PyTorch (`--extra-index-url` in `requirements-completo.txt`) pubblica `requests` nella sola 2.28.1. Con `first-index` uv si ferma al primo indice che ha il pacchetto, quello aggiunto, e non guarda PyPI (protezione dal dependency confusion).

| Variante | Esito | requests | spacy |
|---|---|---|---|
| `--index-strategy unsafe-best-match` | rc 0 | 2.34.2 | 3.8.21 |
| `--index-strategy unsafe-first-match` | rc 0 | 2.34.2 | 3.8.21 |
| `unsafe-best-match --prerelease=allow` | rc 0 | 2.34.2 | **4.0.0.dev3** (e `scipy==2.0.0rc1`, `numpy==2.6.0rc1`, altre pre-release) |
| `--prerelease=allow` da solo | rc 1 | — | — |
| `--torch-backend cpu`, riga `--extra-index-url` tolta da una copia del file | rc 0 | 2.34.2 | 3.8.21 |
| `--torch-backend cpu`, riga lasciata | rc 1 | — | — |

Il lock di `completo` non riporta l'indice: `uv pip install --dry-run --require-hashes -r <lock>` senza altri flag fallisce con «there is no version of torch==2.15.0+cpu». L'installazione con l'indice passato a mano non è stata provata.

**Marker e piattaforme**: `uv pip compile requirements.txt --universal` dà 33 pacchetti, come la prova normale, e **zero** marker. Questo non vuol dire che le versioni valgano ovunque: con `--python-platform aarch64-apple-darwin` e il bersaglio predefinito di uv (macOS 13) il lock ha 37 pacchetti, con `onnxruntime==1.23.2` al posto di 1.32.0 e in più `coloredlogs`, `humanfriendly`, `mpmath`, `sympy`. Con `MACOSX_DEPLOYMENT_TARGET=14.0` torna a 33 con `onnxruntime==1.32.0`. Il lock di `completo` (variante `unsafe-best-match`) contiene `bpy==5.3.1`, `torch==2.15.0+cpu`, `torchvision==0.29.2+cpu` e la URL di `it_core_news_md` (`grep -E '^(torch|torchvision|bpy)==|^it[_-]core'`).

## 2 · pylock.toml (PEP 751)

Comando: `uv pip compile requirements.txt --generate-hashes --python-version 3.13 -o pylock.toml`: rc 0, 33 blocchi `[[packages]]`, `lock-version = "1.0"`, `created-by = "uv"`, `requires-python = ">=3.13"`, 66 `sha256` (30 sdist e 36 wheel). Le wheel sono solo quelle linux-x86_64 della macchina di prova. Con `--universal -o pylock.uni.toml` (rc 0) restano 33 pacchetti e 30 sdist, e le wheel salgono a 545.

Fonti lette (21/12 e 26/12):
- Doc uv, *Locking environments*, https://docs.astral.sh/uv/pip/compile/ (letta il 26/12): «To sync an environment with a PEP 751 `pylock.toml` file: `uv pip sync pylock.toml`». La pagina non mostra `-o pylock.toml`; l'aiuto del comando sì: `uv pip compile --help` di 0.11.32 dice «Write the compiled requirements to the given `requirements.txt` or `pylock.toml` file» ed elenca `--format pylock.toml`. L'output è quindi una funzione dichiarata.
- uv issue #12584, https://github.com/astral-sh/uv/issues/12584 (letta da ricerca, non riaperta nella verifica): pylock come formato di `uv export` e di `uv pip install`.
- Dependabot issue #12094, https://github.com/dependabot/dependabot-core/issues/12094 (letta il 26/12): «PEP 751 pylock.toml support», stato **Open**.
- PEP 751, https://peps.python.org/pep-0751/: citato dal rapporto, non riletto qui.

Limite: ho letto le fonti via ricerca e scraping, non da Context7; per la sintassi di `pylock` non ho aperto la PEP intera.

## 3 · Confronto con bundle_offline.py e LIBRERIE.toml

Letti: `scripts/bundle_offline.py` (159 righe): `pip download --only-binary=:all:` per `requirements.txt` su quattro piattaforme (`PIATTAFORME`), zip con `BUNDLE.json` (sha256 per file), `installa` con `pip install --no-index`. `scripts/dmcore/_vendor/LIBRERIE.toml` (32 righe): due librerie portate dentro il pacchetto, simpleeval 1.0.8 e pluggy 1.6.0, con sha256 per wheel e per file. Lo sha256 dei file è ricontrollato in `scripts/tests/test_formule.py` (riga 128); `test_integrazioni.py` legge lo stesso TOML. Esiste un secondo `LIBRERIE.toml`, `interfacce/locale/LIBRERIE.toml` (htmx), fuori da questo confronto.

Prova della copertura pip: `bundle_offline.scarica_ruote` per le quattro piattaforme, su `requirements.txt` → 33 wheel ciascuna, stessi 33 nomi del lock, e gli sha256 di tutte le wheel sono nel lock. `pip download --platform` valuta i marker sulla macchina che scarica; il controllo con `uv --python-platform` dà gli stessi 33 nomi su linux-x64, linux-arm64 e windows-x64, e su macOS solo col bersaglio 14 (§1).

| Cosa | Lock con hash (uv) | Bundle attuale | Prova |
|---|---|---|---|
| Pacchetti pip di `requirements.txt`, transitivi inclusi | ✅ 33, con hash | ✅ 33 wheel per piattaforma | `uv pip compile`; download sopra |
| Hash dei file | ✅ per file, in forma pip | ✅ sha256 per file in `BUNDLE.json` | letto `bundle_offline.py` righe 78, 112 |
| Quattro piattaforme (linux-x64, linux-arm64, macos-arm64, windows-x64) | ⚠️ un file con gli hash di tutte; su macOS vale da 14 in su | ✅ wheel per ogni etichetta | download e confronto hash sulle quattro; installazione provata solo su linux-x64 |
| Sdist | ✅ (hash di sdist incluso) | ❌ solo wheel (`--only-binary`) | letto `bundle_offline.py` riga 55 |
| Installazione con hash | ✅ `--require-hashes` | ⚠️ `--no-index`, senza hash pip | prova sotto |
| Uso offline sul portatile del DM | ❌ il lock non contiene le wheel | ✅ zip con wheel | `bundle_offline.py installa` |
| Vendor `simpleeval` e `pluggy` (LIBRERIE.toml) | ❌ non sono in `requirements*.txt` | ❌ non scaricati (stanno nel repo, non in una wheel) | `grep -rn LIBRERIE.toml scripts`: `dmcore/` e tre file di test |
| Binari (typst CLI, Blender, ComfyUI) | ❌ fuori da pip | ❌ fuori dal bundle | `scripts/binari.py` (registro, non letto riga per riga) |
| `completo`: bpy, torch CPU, modello spaCy | ⚠️ solo cambiando strategia d'indice o con `--torch-backend cpu`; in installazione serve l'indice PyTorch | ❌ `completo` non è nel bundle | §1 |

## 4 · Installazione con hash

Comando: `uv venv /tmp/lock/venv-hash --python 3.13` poi `uv pip install --require-hashes -r requirements.lock.txt` → rc 0 (cache calda: il tempo non è rappresentativo).

Il lock è in `requirements.lock.txt` (33 pacchetti, prodotto da `uv pip compile requirements.txt --generate-hashes --python-version 3.13`). Il test non tocca la rete del repo e non copre `completo`.

Installazione offline, provata nella verifica su linux-x64: in un venv nuovo `pip install --no-index --find-links <wheel scaricate> --require-hashes -r requirements.lock.txt` → rc 0. Le wheel vengono dal download di §3, non dal lock.

## 5 · Decisione raccomandata e costo

**Raccomandata**: un lock con hash in forma `requirements` (`requirements.lock.txt`, uno per file `requirements*.txt` che la CI usa), generato da uno script di `piattaforma`, con un passo CI non bloccante `pip install --require-hashes -r requirements.lock.txt`. Il bundle resta com'è: il lock è un controllo di integrità, non un sostituto. `LIBRERIE.toml` resta com'è.

- **Chi rigenera**: lo script (a creare, con misura e `--check` nel gate), lanciato da `piattaforma`. Costo: uno script di poche decine di righe, più un passo CI.
- **Dependabot**: monitora `pip` in `.github/dependabot.yml` su `/` (requirements.txt e requirements-dev.txt). **Non verificato** se Dependabot aggiorna un requirements con hash `--hash=` in modo corretto: la fonte non è stata letta. Prima di adottarlo serve una prova su un ramo.
- **Pylock**: **non adottare ora**. uv lo scrive, ma Dependabot non lo legge (#12094 aperta). Se si rivede, va generato con `--universal`.
- **`completo`**: la scelta è fra `--index-strategy unsafe-best-match` (o `unsafe-first-match`), che allenta la protezione sugli indici per tutti i pacchetti, e `--torch-backend cpu`, che chiede di togliere la riga `--extra-index-url` dal file da cui si compila (quella riga serve a `pip install -r`). Serve una decisione del DM; il consiglio è di lasciare per ora `completo` senza lock, perché la CI non lo installa. `--prerelease=allow` va escluso: porta versioni di prova.

**Restano aperti**: l'installazione su linux-arm64, macOS e Windows; l'installazione del lock di `completo`; la prova di Dependabot su un lock con hash; la scelta per `completo`; la verifica di `binari.py` (non fatta); i `requirements.txt` sotto `converters/`, che la CI installa e che questa misura non ha toccato.
