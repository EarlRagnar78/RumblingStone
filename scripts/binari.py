"""binari.py — le dipendenze binarie del repo, e la regola di degradazione.

Il repo aveva deciso due volte di accettare un eseguibile esterno invece di un
toolchain: `typst` per l'edizione da stampa ([ADR-0020]) e `pdfcpu` per
l'imposizione ([ADR-0027]). Dal 2026-11-08 tutti e due arrivano da PyPI
([ADR-0116]: il modulo `typst` e `pdfimpose`), e qui resta la CLI di typst come
ripiego. La regola vale per ogni dipendenza, binaria o no, a **una** condizione,
che è poi la parte che si dimentica di scrivere:

    se il binario manca, lo script dice come installarlo ed ESCE.
    Non fallisce a meta'.

Fallire a metà è il modo in cui una dipendenza opzionale diventa un problema di
fiducia: un PDF di 40 pagine su 96, un file scritto e poi troncato, un errore che
arriva da `subprocess` in inglese e non dice cosa fare. Chi impagina la sera
prima della sessione non ha modo di sapere se il file che ha in mano e' quello
giusto.

La regola sta qui, in un posto solo, perche' con due copie diventano due regole.

Cosa serve per far girare il repo (lotto D di PIANO-QUALITA-DEL-CODICE)
-----------------------------------------------------------------------
La stessa domanda — *«che cosa devo avere installato?»* — aveva tre risposte che
non coincidevano: `dm.py doctor` accettava Python 3.8, la guida di setup ne
chiedeva 3.11, la CI ne installa 3.11; `doctor` aveva la propria lista di
`pandoc` e `xelatex` che questo file non conosceva; e il manifest dei tool
dichiarava otto binari mentre qui ce n'erano due.

Ora la dichiarazione sta qui e basta: `PYTHON_MINIMO`, `TUTTI` (i binari
accettati con un ADR, quelli che uno script pretende con `esigi()`),
`OPZIONALI` (gli altri, che nessuno pretende e la cui assenza toglie una
funzione senza rompere niente), `LIBRERIE` (le dipendenze Python, ADR-0037 e ADR-0084)
e `CATENE`, che dice quale catena di lavoro ha bisogno di cosa. `dm.py doctor`
e la guida di setup leggono da qui.

Codici d'uscita
---------------
`MANCA` (2) e' distinto da 1. Uno script che esce con 2 sta dicendo *«non ho
nemmeno cominciato: manca uno strumento»*, che non e' la stessa cosa di *«ho
provato e non ci sono riuscito»*. La CI puo' distinguerli, e chi legge anche.

Solo stdlib.
"""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path
from typing import NamedTuple

MANCA = 2  # exit code: dipendenza assente. Distinto da 1 = fallimento vero.

#: Versione minima di Python. E' quella che la CI installa e quella che la guida
#: di setup chiede: se cambia, cambia qui e i due posti che la leggono seguono.
#: E' il Python di Debian stable, oggi 3.13 (ADR-0081, D7 di
#: AMBIENTE-RIPRODUCIBILE: «3.13 ovunque»; si sale quando sale Debian). Prima
#: era 3.11, il minimo che il codice regge (`X | None` nelle annotazioni
#: valutate, `tomllib`): numpy 2.5 e scipy 1.18 chiedono gia' 3.12, e la CI su
#: 3.11 non le installava piu' (PR #228).
PYTHON_MINIMO = (3, 13)


class Binario(NamedTuple):
    """Un eseguibile esterno accettato con un ADR, e cosa succede senza."""

    nome: str
    a_cosa_serve: str
    licenza: str
    adr: str
    installa: str
    #: Cosa resta possibile senza. Un ripiego dichiarato e' la differenza fra
    #: una dipendenza opzionale e una dipendenza travestita da opzionale.
    ripiego: str


TYPST = Binario(
    nome="typst",
    a_cosa_serve="il ripiego dell'edizione da stampa, se manca il modulo PyPI «typst»",
    licenza="Apache-2.0",
    adr="ADR-0020",
    installa="""\
  Standard       pip install -r requirements.txt
                 (il modulo PyPI «typst», versione fissata: ADR-0116)
  Ripiego        una CLI typst nel PATH, dal gestore di pacchetti o da
                 github.com/typst/typst/releases: compila, ma se la versione
                 non e' quella di requirements.txt i PDF non sono quelli della CI.""",
    ripiego="basta il modulo PyPI «typst» (lo standard, ADR-0116); senza tutti e due "
            "`export_booklet_pdf.py` continua a produrre i PDF per capitolo con "
            "Chromium. Questo esportatore serve al volume da stampa.",
)

#: I binari che uno script **pretende** con `esigi()`, ciascuno con il suo ADR.
#: Dal 2026-11-08 (ADR-0116) typst e l'imposizione arrivano da PyPI: resta solo
#: la CLI di typst, come ripiego di `typst_motore`.
TUTTI = (TYPST,)


def _opz(nome: str, a_cosa_serve: str, installa: str, ripiego: str) -> Binario:
    """Un binario che nessuno pretende: manca e si perde una funzione, non la catena.

    Non ha un ADR perche' non e' stata una decisione da prendere: `git` c'e'
    ovunque, `chromium` e `pandoc` si installano dal gestore di pacchetti e
    nessuna parte del flusso principale si ferma senza.
    """
    return Binario(nome=nome, a_cosa_serve=a_cosa_serve, licenza="—",
                   adr="—", installa=installa, ripiego=ripiego)


#: Gli altri eseguibili che il repo sa usare. Erano sparsi fra la lista dentro
#: `dm.py doctor`, i campi `external_bins` del manifest e la tabella della guida.
OPZIONALI = (
    _opz("pdftotext", "`verifica_dati_scheda.py`, che legge il testo di una scheda in PDF",
         "  Debian/Ubuntu  sudo apt install poppler-utils\n"
         "  Fedora         sudo dnf install poppler-utils\n"
         "  macOS          brew install poppler",
         "senza, il controllo legge solo schede e basi in .txt."),
    _opz("git", "clonare, versionare, il branch di gruppo (ADR-0007)",
         "  Debian/Ubuntu  sudo apt install git\n"
         "  Fedora         sudo dnf install git\n"
         "  macOS          xcode-select --install",
         "senza git il repo non si clona: in pratica c'e' sempre, ed e' l'unico "
         "di questo gruppo che non ha un ripiego vero."),
    _opz("claude", "eseguire i casi fissi degli agenti (`prove_skill.py esegui`, ADR-0148)",
         "  npm install -g @anthropic-ai/claude-code\n"
         "  (o l'installatore di https://claude.com/claude-code)",
         "senza la CLI i casi non si eseguono, ma `prove_skill.py controlla --agenti`, "
         "`esempi`, `valuta` e `cricchetto` girano lo stesso; la CI non la usa."),
    _opz("kaggle", "lanciare e guardare i kernel GPU su Kaggle (`kaggle_attesa.py`)",
         "  pip install kaggle\n"
         "  poi il token di Kaggle in ~/.kaggle/access_token o in KAGGLE_API_TOKEN",
         "senza la CLI `kaggle_attesa.py` registra e stima lo stesso dal registro "
         "(`stima`, `simula`, `semina`); non può però leggere lo stato di un kernel."),
    _opz("gh", "il workflow Release: allineare le note dei rilasci pubblicati al "
               "CHANGELOG (`release_notes.py sync`, ADR-0100)",
         "  sui runner di GitHub c'e' gia'\n"
         "  Debian/Ubuntu  sudo apt install gh\n"
         "  Fedora         sudo dnf install gh",
         "serve solo in CI; in locale il CHANGELOG si scrive senza, e le note si "
         "allineano al push successivo su main."),
    _opz("bash", "gli script shell: build-skills, sync-skills, install-git-hooks, "
                 "new-campaign-group, avvia_languagetool, Image-to-webp",
         "  Linux/macOS    c'e' gia'\n"
         "  Windows        Git Bash (arriva con Git for Windows) oppure WSL",
         "gli equivalenti in Python esistono per la maggior parte del flusso "
         "(`dm.py skills build`, `dm.py skills sync`); su Windows senza Git Bash "
         "restano fuori gli script shell."),
    _opz("chromium", "i PDF dei booklet e i PNG delle mappe",
         "  Debian/Ubuntu  sudo apt install chromium\n"
         "  Fedora         sudo dnf install chromium\n"
         "  Windows        usa Chrome/Edge: set BOOKLET_CHROME=C:\\...\\chrome.exe\n"
         "  cercato in PATH, in $BOOKLET_CHROME e in /opt/pw-browsers",
         "i booklet restano in HTML, che e' il formato che si legge al tavolo; "
         "il PDF e' per chi stampa."),
    _opz("java", "il server LanguageTool locale, il secondo lettore facoltativo "
                 "(`avvia_languagetool.sh`, ADR-0079): serve Java 17 o superiore",
         "  Debian/Ubuntu  sudo apt install default-jre\n"
         "  Fedora         sudo dnf install java-17-openjdk\n"
         "  macOS          brew install openjdk",
         "il secondo lettore resta spento: `ciclo_prosa.py segnala` funziona lo "
         "stesso con i soli rilevatori del repo, che sono quelli che contano."),
    _opz("mvn", "scaricare una volta i jar di LanguageTool da Maven Central "
                "(`avvia_languagetool.sh`, ADR-0079)",
         "  Debian/Ubuntu  sudo apt install maven\n"
         "  Fedora         sudo dnf install maven\n"
         "  macOS          brew install maven",
         "come per `java`: senza Maven non si scarica LanguageTool e il secondo "
         "lettore non parte; nessun altro passo ne dipende."),
    _opz("blender", "il render 3D delle mappe (`render_map_blender.py`), il passo "
                    "di profondita' che alimenta ControlNet e le tessere degli "
                    "oggetti del tema texture (`build_oggetti_cc0.py`, che accetta "
                    "anche il modulo `bpy`)",
         "  Debian/Ubuntu  sudo apt install blender\n"
         "  Fedora         sudo dnf install blender\n"
         "  macOS          brew install --cask blender\n"
         "  oppure blender.org/download — poi --blender /percorso/a/blender",
         "la geometria si risolve lo stesso: `--piano-solo` scrive il piano di "
         "scena senza Blender, ed e' quello il pezzo deterministico. Senza il "
         "binario mancano solo il PNG e il passo di profondita', che sono "
         "presentazione e non canone. Le tessere degli oggetti si fanno una "
         "volta e si committano: senza Blender il tema texture le legge lo "
         "stesso, e dove mancano restano i glifi."),
    _opz("docker", "l'editor Homebrewery in container (`dm.py hype docker` e `docker-stop`, "
                   "ADR-0004), con Docker Compose",
         "  Linux          https://docs.docker.com/engine/install/\n"
         "  Windows/macOS  https://docs.docker.com/desktop/",
         "resta la via nativa (`dm.py hype setup` e `start`, con Node e MongoDB); "
         "recap, handout e booklet non lo usano."),
    _opz("node", "l'editor Homebrewery in installazione nativa (`dm.py hype setup` e `start`), "
                 "Node 16 o superiore",
         "  https://nodejs.org/en/",
         "resta la via Docker (`dm.py hype docker`); senza nessuna delle due il "
         "`.hb.md` si incolla nel sito di Homebrewery."),
    _opz("npm", "installare e avviare l'editor Homebrewery nativo (`dm.py hype setup` e `start`)",
         "  arriva con Node: https://nodejs.org/en/",
         "come per `node`: la via Docker non lo chiede."),
    _opz("distrobox", "il container di ComfyUI con la GPU dell'host "
                      "(`scripts/comfyui-local/`, `ambiente.py installa --con comfyui`)",
         "  Debian/Ubuntu  sudo apt install distrobox podman\n"
         "  Bazzite        c'e' gia'",
         "niente ComfyUI in locale: le immagini restano quelle committate, e il "
         "tema texture usa modelli CC0 o glifi."),
    _opz("inkscape", "i PNG delle mappe con resa SVG fedele (`--renderer inkscape`)",
         "  Debian/Ubuntu  sudo apt install inkscape\n"
         "  Fedora         sudo dnf install inkscape",
         "il PNG esce da Chromium, che rende bene ma non identico: la differenza "
         "si vede sui tratteggi e sui font incorporati."),
    _opz("pandoc", "`dm.py recap --pdf`, il recap in PDF sobrio",
         "  Debian/Ubuntu  sudo apt install pandoc texlive-xetex\n"
         "  Fedora         sudo dnf install pandoc texlive-xetex",
         "il recap resta in markdown e in HTML, che e' come lo si manda ai "
         "giocatori nove volte su dieci."),
    _opz("xelatex", "il motore che pandoc usa per quel PDF",
         "  arriva con texlive-xetex, vedi pandoc",
         "come pandoc: senza, `recap --pdf` non parte e il recap resta testo."),
    _opz("cwebp", "convertire i master delle immagini in WebP",
         "  Debian/Ubuntu  sudo apt install webp\n"
         "  Fedora         sudo dnf install libwebp-tools",
         "le immagini restano PNG: piu' pesanti nel repo, identiche a vedersi."),
    _opz("shellcheck", "il lint degli script shell (in CI non e' bloccante)",
         "  Debian/Ubuntu  sudo apt install shellcheck\n"
         "  Fedora         sudo dnf install ShellCheck",
         "gli script shell del repo sono cinque e corti: senza shellcheck si "
         "leggono a mano."),
)


class Libreria(NamedTuple):
    """Una dipendenza Python. ADR-0037 dice perche' sono poche, ADR-0084 perche' tcod."""

    nome: str
    modulo: str
    a_cosa_serve: str
    installa: str
    #: `True` se un gate della CI si ferma senza. Il campo esiste perche' la
    #: differenza fra le due e' esattamente questa.
    obbligatoria: bool
    ripiego: str


#: Le librerie non-stdlib degli strumenti (ADR-0037, ADR-0084). `pyyaml` e' un debito
#: dichiarato: sta nel percorso critico della CI, che infatti la installa.
#: `Pillow` no, ed e' il modello di come dovrebbe stare una dipendenza Python.
LIBRERIE = (
    Libreria(
        nome="pyyaml", modulo="yaml",
        a_cosa_serve="il frontmatter delle skill: build, sync, compress, validate",
        installa="  pip install pyyaml",
        obbligatoria=True,
        ripiego="nessuno: `validate_skills.py` e' un gate bloccante e senza "
                "pyyaml esce con 2. E' il debito che ADR-0037 dichiara.",
    ),
    Libreria(
        nome="Pillow", modulo="PIL",
        a_cosa_serve="ricomprimere le immagini grandi, generare i derivati e le "
                     "tessere delle texture CC0 delle mappe",
        installa="  pip install pillow",
        obbligatoria=False,
        ripiego="`build_booklet_html.py` incorpora l'immagine com'e' (file piu' "
                "pesante, resa identica); `build_image_derivatives.py` e "
                "`build_texture_cc0.py` escono dicendo come installarla. Il "
                "renderer delle mappe legge le tessere già fatte senza Pillow.",
    ),
    # ADR-0084 (DM, 2026-10-08): il collaudo delle mappe e' uno strumento di
    # sviluppo e di CI, non della sera. M4 esatta su tutto il corpus: 75 s in
    # libreria standard, 0,7 s con tcod, stesso risultato.
    Libreria(
        nome="tcod", modulo="tcod",
        a_cosa_serve="la linea di vista del collaudo delle mappe (M4 esatta, "
                     "shadowcasting simmetrico); porta con se' numpy",
        installa="  pip install -r requirements-dev.txt",
        obbligatoria=True,
        ripiego="nessuno: `collaudo_mappe.py` esce con 2 e dice come installarla. "
                "Le mappe si disegnano, si renderizzano e si esportano senza.",
    ),
    Libreria(
        nome="scipy", modulo="scipy",
        a_cosa_serve="M1 e M2 del collaudo delle mappe (`scipy.ndimage`)",
        installa="  pip install -r requirements-dev.txt",
        obbligatoria=True,
        ripiego="nessuno: `collaudo_mappe.py` esce con 2, come senza tcod.",
    ),
    Libreria(
        nome="scikit-image", modulo="skimage",
        a_cosa_serve="la misura della resa delle mappe (`misura_resa.py`): SSIM, "
                     "ΔE CIEDE2000, contrasto e bordo di ogni simbolo e terreno",
        installa="  pip install -r requirements-dev.txt",
        obbligatoria=True,
        ripiego="nessuno: `misura_resa.py` esce con 2 e la CI lo installa. Le mappe "
                "si disegnano e si renderizzano senza.",
    ),
    # R-304: canale unstable (ADR-0099), fissata in requirements-dev.txt.
    Libreria(
        nome="mutmut", modulo="mutmut",
        a_cosa_serve="il conto dei mutanti su `formule.py` e sui parser YAML e del "
                     "manifest (`mutmut-giro.sh`)",
        installa="  pip install -r requirements-dev.txt",
        obbligatoria=False,
        ripiego="nessuno: è una misura a mano, fuori CI; il repo gira uguale.",
    ),
    # R-288 (ADR-0186): fissata in requirements-dev.txt (canale testing, ADR-0099).
    Libreria(
        nome="opencv-python-headless", modulo="cv2",
        a_cosa_serve="i passi sulla CPU delle mappe dipinte (`mappa_dipinta.py`): "
                     "colore, CLAHE, Canny, unione dei muri",
        installa="  pip install -r requirements-dev.txt",
        obbligatoria=False,
        ripiego="`dm.py mappa-dipinta piano` e `pittura` funzionano; `prepara`, `cpu` e "
                "`misure` escono con 3 e dicono cosa installare.",
    ),
    # ADR-0154: le metriche dell'instradamento (F1, kappa, baseline) sono di
    # scikit-learn, fissata in requirements-dev.txt (canale testing, ADR-0099).
    Libreria(
        nome="scikit-learn", modulo="sklearn",
        a_cosa_serve="le metriche di `eval_metriche.py` per l'instradamento degli "
                     "agenti e la raccolta dei casi (macro-F1, kappa di Cohen, "
                     "DummyClassifier)",
        installa="  pip install -r requirements-dev.txt",
        obbligatoria=False,
        ripiego="nessuno: `instradamento_agenti.py --eval` e `raccogli_casi_agenti.py` "
                "non misurano senza; l'hook dei prompt gira lo stesso.",
    ),
    # R-302 (ADR-0192): il manifest dei tool si valida contro lo schema con jsonschema,
    # in requirements.txt e quindi nel bundle offline, con le sue quattro dipendenze.
    Libreria(
        nome="jsonschema", modulo="jsonschema",
        a_cosa_serve="la validazione contro gli schemi di `scripts/tools.manifest.json` "
                     "(`tools_manifest.py --check`) e del frontmatter delle skill "
                     "(`validate_skills.py`, solo avviso finché la libreria è in testing)",
        installa="  pip install -r requirements.txt",
        obbligatoria=False,
        ripiego="`tools_manifest.py --check` esce con 2 senza; `validate_skills.py` avvisa e "
                "salta il confronto con lo schema. La CI la installa da requirements.txt.",
    ),
    # R-305 (ADR-0192): il server MCP con l'SDK ufficiale, accanto a quello a mano,
    # canale testing (ADR-0099), fissata in requirements-mcp-sdk.txt.
    Libreria(
        nome="mcp", modulo="mcp",
        a_cosa_serve="il server MCP con l'SDK ufficiale (`mcp_server_sdk.py`) e la sua misura "
                     "contro quello a mano (`misura_mcp_sdk.py`)",
        installa="  pip install -r requirements-mcp-sdk.txt",
        obbligatoria=False,
        ripiego="il server a mano `mcp_server.py`, stable e senza dipendenze: "
                "`mcp_server_sdk.py` esce con 2 senza l'SDK.",
    ),
    # R-139 (ADR-0180): il modo completo di `piano_ripresa.py --colloca`, canale
    # unstable (ADR-0099), versioni fissate in requirements-completo.txt.
    Libreria(
        nome="bm25s", modulo="bm25s",
        a_cosa_serve="il voto BM25 del modo completo di `piano_ripresa.py --colloca` "
                     "(`colloca_ml.py`, dove sta nel piano una richiesta nuova)",
        installa="  pip install -r requirements-completo.txt",
        obbligatoria=False,
        ripiego="`--colloca` ripiega sul modo base (BM25 e Complement Naive Bayes in "
                "stdlib) e lo dichiara nell'uscita.",
    ),
    Libreria(
        nome="mapie", modulo="mapie",
        a_cosa_serve="l'insieme conformale delle ondate possibili nella misura del "
                     "modo completo di `piano_ripresa.py --colloca-misura`",
        installa="  pip install -r requirements-completo.txt",
        obbligatoria=False,
        ripiego="`--colloca` ripiega sul modo base, che ha il suo conformale in "
                "stdlib (stessi insiemi).",
    ),
    Libreria(
        nome="torch", modulo="torch",
        a_cosa_serve="il secondo parere della misura della resa (`misura_resa_appresa.py`, D26)",
        installa="  pip install -r requirements-completo.txt   (torch per CPU e piq)",
        obbligatoria=False,
        ripiego="la misura della resa gira senza: il livello A e il confronto alla "
                "cieca bastano a decidere (ADR-0086); manca solo il secondo parere.",
    ),
    Libreria(
        nome="piq", modulo="piq",
        a_cosa_serve="CLIP-IQA, LPIPS e DISTS per il secondo parere della misura della resa",
        installa="  pip install -r requirements-completo.txt",
        obbligatoria=False,
        ripiego="come per torch: `misura_resa_appresa.py` esce con 2 e dice come installarla.",
    ),
    Libreria(
        nome="bpy", modulo="bpy",
        a_cosa_serve="Blender come modulo Python: le tessere degli oggetti del tema "
                     "texture (`build_oggetti_cc0.py`) e `test_blender_vero.py`, senza "
                     "il binario `blender`",
        installa="  pip install -r requirements-completo.txt   (solo Python 3.13)",
        obbligatoria=False,
        ripiego="il binario `blender` fa lo stesso lavoro; senza tutti e due le "
                "tessere degli oggetti non si rifanno, e il tema texture usa quelle "
                "committate o i glifi.",
    ),
    # ADR-0101 (catena della prosa): la sintassi dei box, facoltativa. Il modello
    # italiano `it_core_news_md` e' CC BY-NC-SA 3.0: si installa nel .venv, non
    # entra mai nel repo, e va bene finche' il progetto resta non commerciale.
    Libreria(
        nome="spacy", modulo="spacy",
        a_cosa_serve="la sintassi dei box (`misura_sintassi.py`: calchi, "
                     "subordinate, profondita') e il tratto `livelli_max` di "
                     "`migliora_prosa.py`, col modello `it_core_news_md`",
        installa="  pip install -r requirements-completo.txt   (spacy e il modello it_core_news_md)",
        obbligatoria=False,
        ripiego="`misura_sintassi.py` esce con 2 e dice come installarla; "
                "`migliora_prosa.py` stima la subordinata spezzata dal numero di "
                "frasi e di subordinanti. Nessun cancello della CI ne dipende.",
    ),
    # Il testo delle pagine stampate: l'apparato in stampa (ADR-0070) e la
    # distanza fra scena e numeri (ADR-0108). AGPL, solo strumento di sviluppo.
    Libreria(
        nome="pymupdf", modulo="pymupdf",
        a_cosa_serve="leggere il testo delle pagine dei PDF stampati: apparato in "
                     "stampa (`validate_booklets --stampa`) e distanza fra scena e "
                     "numeri (`misura_distanza_pagine.py`)",
        installa="  pip install -r requirements-dev.txt",
        obbligatoria=False,
        ripiego="`validate_booklets --stampa` salta il conto dell'apparato e lo "
                "dice; `misura_distanza_pagine.py` esce con 2 e dice come installarla. Il booklet "
                "si stampa uguale.",
    ),
    # ADR-0116: il compilatore typst dentro un modulo Python (typst-py), al
    # posto della CLI scaricata da GitHub Releases.
    Libreria(
        nome="typst-py", modulo="typst",
        a_cosa_serve="l'edizione da stampa: un volume unico con segnalibri veri "
                     "(`export_booklet_typst.py`, via `typst_motore`)",
        installa="  pip install -r requirements.txt",
        obbligatoria=False,
        ripiego="`typst_motore` usa la CLI `typst` se c'e' nel PATH; senza tutte e due "
                "`export_booklet_pdf.py` continua a fare i PDF per capitolo con Chromium.",
    ),
    # ADR-0116, al posto di pdfcpu (ADR-0027): stesso accoppiamento delle pagine
    # su 19 booklet A5. AGPL come pymupdf, che porta con se': strumento, non opera.
    Libreria(
        nome="pdfimpose", modulo="pdfimpose",
        a_cosa_serve="l'imposizione: un libretto da piegare, invece di una risma "
                     "(`dm.py volume --imposto`)",
        installa="  pip install -r requirements.txt",
        obbligatoria=False,
        ripiego="il PDF da stampa resta valido e stampabile pagina per pagina: "
                "l'imposizione e' un di piu' per chi rilega, non un passaggio "
                "obbligato della catena.",
    ),
    # Le immagini ripetute fra i box, frase per frase (RICERCA-GUARDRAIL §8).
    # Porta torch: resta fuori dai requisiti del repo (canale unstable, ADR-0099).
    Libreria(
        nome="sentence-transformers", modulo="sentence_transformers",
        a_cosa_serve="le ripetizioni fra box frase per frase "
                     "(`misura_ripetizioni_frasi.py`, modello MiniLM multilingue)",
        installa="  pip install -r requirements-completo.txt   (porta torch; solo in locale)",
        obbligatoria=False,
        ripiego="`misura_ripetizioni_frasi.py` esce con 2 e dice come installarla. "
                "Nessun cancello della CI ne dipende.",
    ),
    # La fedeltà del riscritto, riga per riga (RICERCA-GUARDRAIL §9). Porta
    # torch: fuori dai requisiti del repo (canale unstable, ADR-0099).
    Libreria(
        nome="transformers", modulo="transformers",
        a_cosa_serve="la fedeltà del riscritto all'originale con un modello NLI "
                     "(`misura_fedelta_nli.py`, dentro `ciclo_prosa revisione` e `misura`)",
        installa="  pip install transformers torch   (solo in locale)",
        obbligatoria=False,
        ripiego="`misura_fedelta_nli.py` esce con 2; `ciclo_prosa` scrive nel documento "
                "che la fedeltà non è stata controllata e prosegue.",
    ),
    Libreria(
        nome="fonttools", modulo="fontTools",
        a_cosa_serve="ricavare i sottoinsiemi dei font OFL che le mappe incorporano",
        installa="  pip install -r requirements-dev.txt",
        obbligatoria=False,
        ripiego="il renderer usa i sottoinsiemi gia' committati; senza fonttools "
                "non si possono solo rigenerare (`build_font_mappe.py` esce con 2).",
    ),
)

#: Cosa serve a ciascuna catena di lavoro. La colonna che mancava: sapere che
#: `typst` esiste non dice se serve stasera.
CATENE = {
    "sessione (prep, recap, state)": (),
    "booklet HTML": (),
    "booklet PDF": ("chromium",),
    "edizione da stampa": ("typst-py",),
    "libretto imposto": ("typst-py", "pdfimpose"),
    "mappe SVG": (),
    "mappe PNG": ("chromium",),
    "collaudo mappe": ("tcod", "scipy"),
    "misura della resa": ("scikit-image", "chromium"),
    "mappe dipinte (passi CPU)": ("opencv-python-headless", "scikit-image"),
    "recap in PDF": ("pandoc", "xelatex"),
    "skill per gli agenti": ("pyyaml", "jsonschema"),
    "prosa misurata (misura, ciclo, mqm, cieco)": (),
    "coerenza fra scene e archi": ("pyyaml",),
    "sintassi della prosa": ("spacy",),
    "collocazione completa delle richieste (S10)": ("scikit-learn", "bm25s", "mapie", "sentence-transformers", "torch"),
    "secondo lettore LanguageTool": ("java", "mvn"),
}


def per_nome(nome: str) -> Binario | Libreria | None:
    """La voce del registro con questo nome, o `None`."""
    for v in (*TUTTI, *OPZIONALI, *LIBRERIE):
        if v.nome == nome:
            return v
    return None


def python_ok() -> bool:
    """Se l'interprete che sta girando basta."""
    return sys.version_info >= PYTHON_MINIMO


def libreria_presente(lib: Libreria) -> bool:
    """Se il modulo si importa. Nessun effetto collaterale oltre l'import."""
    import importlib.util
    spec = importlib.util.find_spec(lib.modulo)
    # Un namespace package non e' la libreria: con scripts/ nel sys.path,
    # `typst` troverebbe la cartella scripts/typst/ del tema (ADR-0116).
    return spec is not None and spec.origin not in (None, "namespace")


def disponibile(nome: str) -> bool:
    """Se la voce del registro con questo nome e' installata.

    Una domanda sola per binari e librerie, perche' chi chiede *«la catena
    parte?»* non ha motivo di sapere quale delle due cose sia.
    """
    voce = per_nome(nome)
    if voce is None:
        raise KeyError(f"nessuna dipendenza si chiama {nome!r} nel registro")
    return trova(voce) is not None if isinstance(voce, Binario) else libreria_presente(voce)


def stato_opzionali() -> list[tuple[Binario, str | None]]:
    """Cosa c'e' e cosa manca fra gli opzionali — per `dm.py doctor`."""
    return [(b, trova(b)) for b in OPZIONALI]


def stato_librerie() -> list[tuple[Libreria, bool]]:
    """Cosa c'e' e cosa manca fra le librerie — per `dm.py doctor`."""
    return [(lib, libreria_presente(lib)) for lib in LIBRERIE]


def messaggio(b: Binario) -> str:
    """Il testo che si stampa quando manca. Dice tre cose: cosa, come, e cosa resta."""
    return (
        f"Il binario «{b.nome}» non è nel PATH. Serve a {b.a_cosa_serve}.\n"
        f"È un singolo eseguibile, {b.licenza} ({b.adr}):\n\n"
        f"{b.installa}\n\n"
        f"Niente panico se non lo installi: {b.ripiego}\n"
    )


def trova(b: Binario) -> str | None:
    """Il percorso dell'eseguibile, o `None`. Nessun effetto collaterale."""
    return shutil.which(b.nome)


def esigi(b: Binario) -> str:
    """Il percorso dell'eseguibile, oppure stampa il modo di installarlo ed **esce**.

    È la regola di degradazione pulita, in una riga di chiamata. Si usa **prima**
    di aprire file di destinazione, non dopo: il punto è non lasciare in giro un
    output a metà.
    """
    percorso = trova(b)
    if percorso is None:
        print(messaggio(b), file=sys.stderr)
        raise SystemExit(MANCA)
    return percorso


def stato() -> list[tuple[Binario, str | None]]:
    """Cosa c'è e cosa manca — per `dm.py doctor`."""
    return [(b, trova(b)) for b in TUTTI]


#: Il canale di ogni pacchetto dei `requirements*.txt` (ADR-0099, P1 di
#: PIANO-PIATTAFORMA-DI-SVILUPPO). La chiave e' il nome normalizzato (minuscolo,
#: `_` come `-`); il valore e' `(canale, dal, nota)`. `dal` e' la data di
#: ingresso nel canale quando il piano la documenta, altrimenti `None`: non si
#: inventa una data che nessun documento porta. La tabella di §2 del piano
#: ripete questi canali e `test_canali.py` boccia la discordanza.
CANALI = {
    "pyyaml": ("stable", None, "stato di campagna e skill"),
    "pillow": ("stable", None, "immagini dei booklet"),
    "tiktoken": ("stable", None, "conteggio dei token delle skill"),
    "markdown-it-py": ("stable", None, "lettura del markdown nei validatori (ADR-0037)"),
    "typst": ("stable", None, "edizione da stampa, fissata (ADR-0116)"),
    "pdfimpose": ("stable", "2026-12-06", "libretto imposto, ==2.10.0, passo bloccante di validate dal 2026-11-19 (ADR-0116)"),
    "pytest": ("stable", None, "corridore dei test"),
    "mutmut": ("unstable", None, "mutanti su formule e parser (R-304), a mano, ==3.10.0, nessun passo CI"),
    "pre-commit": ("unstable", None, "§2: «non si adotta» (A4: hook senza dipendenze); e' ancora in requirements-dev"),
    "pip-audit": ("testing", "2026-09-24", "non bloccante, non e' mai salito"),
    "pymupdf": ("stable", None, "misura dei PDF stampati"),
    "tcod": ("stable", None, "collaudo delle mappe"),
    "numpy": ("stable", None, "collaudo delle mappe"),
    "scipy": ("stable", None, "collaudo delle mappe"),
    "opencv-python-headless": ("testing", "2026-12-21", "passi CPU delle mappe dipinte (R-288, ADR-0186), ==5.1.0.95"),
    "jsonschema": ("testing", "2026-12-21", "validazione contro schema del manifest dei tool (R-302, ADR-0192) e del frontmatter delle skill (R-307); porta rpds-py compilata"),
    "mcp": ("testing", "2026-12-21", "SDK ufficiale del server MCP accanto a quello a mano (R-305, ADR-0192), non bloccante"),
    "scikit-learn": ("testing", "2026-11-27", "metriche dei classificatori (ADR-0154)"),
    "shapely": ("stable", "2026-12-03", "piante delle citta' (ADR-0102, #550)"),
    "fonttools": ("stable", None, "font delle mappe"),
    "scikit-image": ("stable", None, "resa delle mappe"),
    "ruff": ("stable", "2026-11-08", "P3"),
    "pytest-xdist": ("stable", "2026-11-25", "P4, D8"),
    "bpy": ("testing", None, "requirements-completo.txt, fuori CI (ADR-0084)"),
    "torch": ("testing", None, "requirements-completo.txt, fuori CI (ADR-0084); `convertitori` installa torch da converters/, ancora fuori dal registro"),
    "piq": ("testing", None, "requirements-completo.txt, fuori CI (ADR-0084)"),
    "spacy": ("unstable", None, "misura_sintassi, PR #264 e #270"),
    "it-core-news-md": ("unstable", None, "modello di spaCy"),
    "bm25s": ("unstable", None, "modo completo di --colloca, R-139 (ADR-0180), ==0.3.17"),
    "mapie": ("unstable", None, "modo completo di --colloca, R-139 (ADR-0180), ==1.6.0"),
    "sentence-transformers": ("unstable", None, "embedding del modo completo di --colloca, R-139 (ADR-0180), ==6.3.0"),
}

CANALI_VALIDI = ("unstable", "testing", "stable")


def _norma(nome: str) -> str:
    return re.sub(r"[-_.]+", "-", nome).lower()


def requisiti(radice: Path | None = None) -> dict[str, str]:
    """Pacchetto normalizzato -> `esatta` (`==` o URL), `pavimento` (`>=`) o `libera`,
    letto da `requirements*.txt`. Le righe `-r`, le opzioni e i commenti non contano."""
    radice = radice or Path(__file__).resolve().parent.parent
    out: dict[str, str] = {}
    for f in sorted(radice.glob("requirements*.txt")):
        for riga in f.read_text(encoding="utf-8").splitlines():
            riga = riga.split("#", 1)[0].strip()
            if not riga or riga.startswith("-"):
                continue
            m = re.match(r"([A-Za-z][A-Za-z0-9_.-]*)(\[[^\]]*\])?\s*([^;]*)", riga)
            if not m or riga.startswith(("http:", "https:")):
                continue
            spec = m.group(3)
            classe = ("esatta" if re.search(r"==|@", spec) else
                      "pavimento" if re.search(r">=|~=", spec) else "libera")
            nome = _norma(m.group(1))
            ordine = ("libera", "pavimento", "esatta")
            # lo stesso pacchetto in piu' file: vale la dichiarazione piu' stretta
            if nome not in out or ordine.index(classe) > ordine.index(out[nome]):
                out[nome] = classe
    return out


def tabella_canali() -> str:
    """La tabella dei canali dei pacchetti Python, generata dal registro."""
    req = requisiti()
    righe = ["| Pacchetto | Fissata | Canale | Dal | Nota |", "|---|---|---|---|---|"]
    for nome, (canale, dal, nota) in sorted(CANALI.items(),
                                            key=lambda kv: (-CANALI_VALIDI.index(kv[1][0]), kv[0])):
        righe.append(f"| {nome} | {req.get(nome, '—')} | {canale} | {dal or '—'} | {nota} |")
    return "\n".join(righe)


def _riga(simbolo: str, nome: str, coda: str) -> str:
    return f"{simbolo} {nome:12} {coda}"


if __name__ == "__main__":
    import platform

    if "--canali" in sys.argv[1:]:
        print(tabella_canali())
        raise SystemExit(0)

    v = platform.python_version()
    minimo = ".".join(str(n) for n in PYTHON_MINIMO)
    print(_riga("✓" if python_ok() else "✗", "python",
                f"{v}" + ("" if python_ok() else f" — serve >= {minimo}")))

    print("\nBinari accettati con un ADR (uno script li pretende):")
    for b, percorso in stato():
        print(_riga("✓" if percorso else "○", b.nome,
                    percorso or f"assente — {b.ripiego}"))

    print("\nBinari opzionali (senza, si perde una funzione):")
    for b, percorso in stato_opzionali():
        print(_riga("✓" if percorso else "○", b.nome,
                    percorso or f"assente — {b.a_cosa_serve}"))

    print("\nLibrerie Python (ADR-0037):")
    for lib, c_e in stato_librerie():
        etichetta = "obbligatoria" if lib.obbligatoria else "opzionale"
        print(_riga("✓" if c_e else ("✗" if lib.obbligatoria else "○"),
                    lib.nome, f"({etichetta}) " + (lib.a_cosa_serve if c_e
                                                   else f"assente — {lib.ripiego}")))

    print("\nLe catene, e se stasera partono:")
    for catena, servono in CATENE.items():
        mancano = [n for n in servono if not disponibile(n)]
        print(_riga("✓" if not mancano else "○", "",
                    f"{catena:32} " + ("pronta" if not mancano
                                       else "manca " + ", ".join(mancano))))
