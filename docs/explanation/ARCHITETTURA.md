# Architettura di RumblingStone

> Forma: **spiegazione** ([Diátaxis](../../plans/adr/ADR-0123-la-documentazione-segue-diataxis.md)).

Come è fatto il repo e come girano le sue catene, con un diagramma per
ognuna. I diagrammi sono in Mermaid: GitHub li disegna da solo, e in locale
li mostra qualunque editor con l'anteprima Markdown.

Una scelta che si rifà a uno standard cita la fonte letta, con indirizzo e
data di lettura ([ADR-0179](../../plans/adr/ADR-0179-le-decisioni-su-uno-standard-citano-la-fonte-letta.md)):
gli ADR citati qui la riportano, e questa pagina rimanda a loro.

Chi cerca **perché** una cosa è fatta così trova la decisione negli ADR
([`plans/adr/`](../../plans/adr/)), citati sotto ogni diagramma. Chi cerca
**come si usa** uno strumento parte dal
[registro dei tool](../tools/README.md), che è generato dal manifest.

## Indice

1. [Il sistema e chi lo usa](#1-il-sistema-e-chi-lo-usa)
2. [Le parti del repo](#2-le-parti-del-repo)
3. [L'infrastruttura software](#3-linfrastruttura-software)
4. [Come si integrano strumenti e fonti](#4-come-si-integrano-strumenti-e-fonti)
5. [La regola che tiene insieme tutto](#5-la-regola-che-tiene-insieme-tutto)
6. [I casi d'uso](#6-i-casi-duso)
7. [I rami](#7-i-rami)
8. [La serata: prima, al tavolo, dopo](#8-la-serata-prima-al-tavolo-dopo)
9. [Il ciclo del master e il giro delle letture](#9-il-ciclo-del-master-e-il-giro-delle-letture)
10. [La prosa si misura, poi decide il DM](#10-la-prosa-si-misura-poi-decide-il-dm)
11. [La catena delle mappe](#11-la-catena-delle-mappe)
12. [La catena dei booklet](#12-la-catena-dei-booklet)
13. [La catena delle skill](#13-la-catena-delle-skill)
14. [Il giro di una modifica: dal thread al merge](#14-il-giro-di-una-modifica-dal-thread-al-merge)
    - 14.1 [Agenti, hook e cancelli del thread](#141-agenti-hook-e-cancelli-del-thread)
    - 14.2 [Il registro dei nodi, il consumo e la sveglia del coordinatore](#142-il-registro-dei-nodi-il-consumo-e-la-sveglia-del-coordinatore)
    - 14.3 [Dalla richiesta al nodo, alla milestone, alla sveglia](#143-dalla-richiesta-al-nodo-alla-milestone-alla-sveglia)
15. [Le decisioni del DM](#15-le-decisioni-del-dm)
16. [La piattaforma e i suoi tre canali](#16-la-piattaforma-e-i-suoi-tre-canali)
17. [Il rilascio](#17-il-rilascio)
18. [Il flusso della qualità: mappe, moduli, regole, stampa](#18-il-flusso-della-qualità-mappe-moduli-regole-stampa)
19. [Il motore delle regole e i sistemi di gioco](#19-il-motore-delle-regole-e-i-sistemi-di-gioco)
20. [Da dove viene un fatto, un termine, un numero](#20-da-dove-viene-un-fatto-un-termine-un-numero)
21. [Dove sta cosa](#21-dove-sta-cosa)

---

## 1. Il sistema e chi lo usa

Il repo è una campagna di D&D 3.5 (Red Hand of Doom portata nella Valle di
Cannath, Forgotten Realms 1372 DR), con due moduli autonomi in Pathfinder 1e,
più gli strumenti che la preparano, la controllano e la stampano. Gli
strumenti non conoscono nessun gioco: le regole di ogni sistema stanno in un
plugin di dati (§19). Ci lavorano il DM, gli agenti AI e la CI di GitHub.
I giocatori ne vedono solo ciò che il DM stampa o manda.

```mermaid
flowchart LR
    DM(["👤 DM<br/>decide, gioca, approva"])
    PL(["👥 Giocatori<br/>Thorik · Tordek · Hella · Artemis"])
    AG(["🤖 Agenti AI<br/>thread di progetto, coordinatore"])

    subgraph REPO["📦 Repository RumblingStone"]
        direction TB
        C["Contenuto<br/>archi 00-09, moduli autonomi,<br/>Bestiario, PG, stato della campagna"]
        K["Conoscenza<br/>18 skill, AGENTS.md, norme"]
        T["Strumenti<br/>dm.py e oltre 100 script"]
        G["Governo<br/>piani, ADR, decisioni del DM"]
    end

    subgraph GH["☁️ GitHub"]
        CI["CI<br/>cancelli bloccanti e job in prova"]
        REL["Release<br/>tag, archivio, attestazione"]
        BOT["Dependabot, CodeQL,<br/>Sourcery"]
    end

    DM -->|"chiede, sceglie, unisce"| AG
    AG -->|"rami e PR"| REPO
    DM -->|"dm.py in locale"| T
    T -->|"PDF, mappe, recap"| PL
    REPO --> CI
    CI -->|"verde = unibile"| DM
    REPO -->|"merge della PR di rilascio"| REL
    BOT --> REPO
```

Riferimenti: [ADR-0002](../../plans/adr/ADR-0002-cli-unica-dm-orchestratore.md) (un solo punto d'ingresso, `dm.py`),
[ADR-0081](../../plans/adr/ADR-0081-il-contratto-d-ambiente.md) (la CI è lo
standard), [ADR-0099](../../plans/adr/ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md).

## 2. Le parti del repo

```mermaid
flowchart TB
    subgraph CONT["Contenuto: lo legge un essere umano · CC BY-NC-SA 4.0"]
        ARC["00_ … 09_<br/>archi della campagna"]
        SA["10-stand-alone/<br/>moduli autonomi"]
        BES["Bestiario/<br/>mostri, PNG, villain"]
        PG["PG/<br/>schede dei personaggi"]
        CAMP["campaign/<br/>state.md, sessioni, recap, playbook"]
        MAP["Mappe nei master<br/>griglie e contratti JSON"]
    end

    subgraph KNOW["Conoscenza per agenti e persone"]
        SK["skills/<br/>18 skill con references/"]
        AGM["AGENTS.md<br/>regole operative"]
        ORC["skills/ORCHESTRAZIONE.md<br/>quale skill per cosa"]
    end

    subgraph TOOLS["Strumenti: li esegue una macchina · MIT"]
        DMPY["scripts/dm.py<br/>la CLI unica"]
        CORE["scripts/dmcore/<br/>libreria condivisa, __version__"]
        SCR["scripts/*.py<br/>validatori, renderer, esportatori, misure"]
        MAN["scripts/tools.manifest.json<br/>contratto di ogni tool"]
        CONV["converters/<br/>PDF e HTML in markdown"]
    end

    subgraph SYS["Regole dei sistemi di gioco: dati, OGL 1.0a"]
        STOML["sistemi.toml<br/>attivi, sistema di ogni cartella"]
        PLUG["sistemi/&lt;id&gt;/<br/>plugin d20, dnd35, pf1e"]
    end

    subgraph GOV["Governo"]
        PLANS["plans/<br/>piani, INDEX, CHANGELOG dei piani"]
        ADR["plans/adr/<br/>123 decisioni"]
        CHG["CHANGELOG.md<br/>i rilasci"]
    end

    subgraph GEN["Generati: mai a mano"]
        BUILD["build/<br/>pacchetti delle skill"]
        DOCS["docs/tools/<br/>registro dei tool"]
        OUT["SVG, PNG, UVTT, HTML, PDF"]
        STATO["plans/STATO-E-ORDINE…, MEMORIA.md"]
    end

    DMPY --> SCR
    SCR --> CORE
    CORE -->|"dmcore.sistemi"| SYS
    MAN -->|"tools_manifest.py"| DOCS
    SK -->|"build-skills.sh"| BUILD
    SCR -->|"leggono"| CONT
    SCR -->|"producono"| OUT
    PLANS -->|"decisioni_dm.py, memoria.py"| STATO
    ADR --> PLANS
```

Il taglio delle licenze è in [`LICENSES.md`](../../LICENSES.md): se lo legge un
essere umano al tavolo è testo, se lo esegue una macchina è strumento
([ADR-0029](../../plans/adr/ADR-0029-licenza-doppia-testo-e-script.md)).

## 3. L'infrastruttura software

Dove gira cosa. Gli strumenti devono partire sul portatile del DM la sera
della sessione, spesso senza rete: per questo il nucleo è Python 3.13 con la
sola libreria standard più tre eccezioni dichiarate
([ADR-0037](../../plans/adr/ADR-0037-stdlib-only-e-le-sue-eccezioni.md)), e ogni
binario esterno è facoltativo con un ripiego scritto in `scripts/binari.py`.
Dal 2026-11-08 typst e l'imposizione arrivano da PyPI con il resto delle
dipendenze, e il rilascio porta un archivio di wheel per installare senza
rete (`scripts/bundle_offline.py`,
[ADR-0116](../../plans/adr/ADR-0116-typst-si-installa-da-pypi.md), che supera
ADR-0113 e toglie mise).

```mermaid
flowchart TB
    subgraph MACC["🖥️ Macchina del DM (Linux, Bazzite/Debian)"]
        direction TB
        subgraph PY["Python 3.13 · nucleo"]
            STD["libreria standard"]
            YAML["pyyaml<br/>obbligatoria"]
            PIL["Pillow<br/>facoltativa: immagini"]
            TIK["tiktoken<br/>facoltativa: conta i token"]
            TPY["typst e pdfimpose da PyPI<br/>volumi di stampa, libretto"]
            VEN["dmcore/_vendor/<br/>simpleeval 1.0.8, copiata dentro"]
        end
        subgraph BIN["Binari facoltativi, censiti in binari.py"]
            GIT["git, gh"]
            CHR["Chromium<br/>PDF e PNG"]
            TYP["typst CLI<br/>solo ripiego di typst_motore"]
            INK["Inkscape, pandoc, xelatex,<br/>cwebp"]
            BLE["Blender<br/>mappe 3D"]
            JAVA["Java + LanguageTool<br/>secondo lettore della lingua"]
        end
        subgraph CONT["Container locali"]
            COMFY["ComfyUI in distrobox<br/>immagini con la GPU"]
            HB["Homebrewery in Docker<br/>anteprima delle pagine"]
        end
        DOC{{"dm.py doctor<br/>cosa c'è, cosa manca, il ripiego"}}
    end

    subgraph CLOUD["☁️ GitHub"]
        direction TB
        RUN["Runner ubuntu-24.04<br/>Python 3.13, stesse librerie"]
        DEV["requirements-dev.txt con uv<br/>pytest, pip-audit, pymupdf, tcod,<br/>numpy, scipy, scikit-image, ruff, xdist"]
        WF["ci.yml · release.yml · dipendenze.yml"]
        SEC["CodeQL, Dependabot,<br/>attestazioni Sigstore"]
    end

    subgraph AGT["🤖 Ambienti degli agenti"]
        direction TB
        CC["Container cloud dei thread<br/>con i domini aperti per le prove"]
        PKG["Pacchetti delle skill<br/>per Claude Code, Cursor e altri"]
        MCP["MCP: GitHub, Serena<br/>(opencode.json)"]
    end

    PY --> DOC
    BIN --> DOC
    CONT --> DOC
    RUN --> DEV --> WF
    WF --> SEC
    CC -->|"stessa Python, stesse librerie"| RUN
    PKG --> CC
```

| Strato | Cosa contiene | Chi decide la versione |
|---|---|---|
| Nucleo | Python 3.13, pyyaml, Pillow, tiktoken, markdown-it-py; `typst==0.15.2` e `pdfimpose==2.10.0` in `requirements.txt` | ADR-0037, ADR-0099 (Python sale con Debian), ADR-0116 (typst e imposizione da PyPI, Dependabot) |
| Librerie copiate dentro | `scripts/dmcore/_vendor/`: simpleeval 1.0.8 (MIT), con versione, sha256 e licenza in `LIBRERIE.toml` | ADR-0112 (D1: standard di fatto e misura che migliora) |
| Sviluppo e prove | `requirements-dev.txt` | Dependabot propone, la CI misura |
| Binari | git, gh, Chromium, Blender, Inkscape, pandoc, LanguageTool; la CLI typst solo come ripiego (`RUMBLINGSTONE_TYPST=cli`) | `scripts/binari.py`, `dm.py doctor`, `python3 scripts/typst_motore.py` |
| Container | ComfyUI (`scripts/comfyui-local/`), Homebrewery (`scripts/homebrew-local/`) | i loro README |
| Convertitori | `converters/`: motori PDF, OCR, HTML | dipendenze proprie, job `convertitori` in testing |
| CI | GitHub Actions, azioni fissate a una versione | Dependabot, ADR-0099 |

## 4. Come si integrano strumenti e fonti

Il repo prende materiale da fuori (regole, moduli in PDF, generatori di
città, corpus di prosa, modelli) e lo fa passare sempre dalla stessa porta:
diventa markdown o JSON nel repo, passa i cancelli, e solo allora produce
qualcosa. Le fonti di regole entrano nelle skill con la loro licenza (OGL
1.0a) e la loro provenienza
([ADR-0005](../../plans/adr/ADR-0005-confini-ip-uso-non-commerciale.md)).

```mermaid
flowchart LR
    subgraph EXT["🌐 Fonti esterne"]
        direction TB
        SRD["SRD 3.5<br/>d20srd.org"]
        PF["PF1e<br/>d20pfsrd, Archives of Nethys"]
        FR["Lore dei Forgotten Realms<br/>1372 DR"]
        PDFM["Moduli e manuali in PDF<br/>Red Hand of Doom, corpus prosa"]
        HTMLM["Moduli in HTML"]
        WAT["Watabou<br/>città e dungeon"]
        UC["Mappe Ultra-Clear"]
        PCG["PCGen, pregen storici"]
        HF["Hugging Face, PyTorch<br/>modelli di prova"]
        LT["LanguageTool<br/>server locale"]
        SPC["spaCy<br/>it_core_news_md"]
        OLL["modello locale<br/>Ollama, llama-server"]
    end

    subgraph ING["🔧 Ingresso"]
        direction TB
        CONV["converters/<br/>pdf-to-md, html-to-md"]
        IMH["import_html_module"]
        IMW["import_watabou,<br/>watabou_citta"]
        IMU["import_ultraclear"]
        BMC["build_monster_catalog"]
        COR["corpus fuori dal repo<br/>/mnt/project-files"]
    end

    subgraph REPO["📦 Verità nel repo"]
        direction TB
        SKL["skills/<br/>references con la fonte"]
        MST["master markdown<br/>archi, Bestiario, PG"]
        JSN["contratti JSON<br/>mappe, manifest, corredo"]
        CAT["monster_catalog.yaml<br/>magic_items_srd.yaml"]
    end

    subgraph CHK["🛡️ Cancelli"]
        direction TB
        VAL["validate_modules, maps,<br/>bestiario, skills, docs"]
        STB["extract e derive_statblocks"]
        LNG["validate_lingua,<br/>validate_tipografia"]
        MIS["misura_craft, ciclo_prosa,<br/>coerenza_campagna, misura_resa"]
    end

    subgraph OUT["📤 Uscite"]
        direction TB
        O1["booklet e volumi PDF"]
        O2["mappe SVG, PNG, UVTT"]
        O3["recap, handout, dossier"]
        O4["pacchetti delle skill"]
        O5["immagini ComfyUI"]
    end

    SRD & PF & FR --> SKL
    PDFM --> CONV --> MST
    PDFM --> COR --> MIS
    HTMLM --> IMH --> MST
    WAT --> IMW --> JSN
    UC --> IMU --> JSN
    PCG --> BMC --> CAT
    MST --> BMC
    HF -.->|"solo in unstable"| MIS
    LT --> LNG
    LT -.->|"facoltativo"| MIS
    SPC -.->|"facoltativo"| MIS
    OLL -.->|"solo in unstable"| MIS
    SKL --> VAL
    MST --> VAL & STB & LNG & MIS
    JSN --> VAL
    VAL & STB & LNG & MIS -->|"verde"| OUT
    SKL -->|"build-skills"| O4
    MST -->|"brief d'inquadratura"| O5
```

Tre regole tengono in ordine questo traffico:

- **Il materiale con diritti resta fuori dal repo.** I PDF dei moduli, i
  corpus di prosa e i pesi dei modelli vivono in cartelle esterne; nel repo
  entrano solo le misure e il markdown che il progetto ha scritto
  ([GUIDA-CONDIVISIONE-IP](../how-to/GUIDA-CONDIVISIONE-IP.md)).
- **Ogni dato di regole porta la sua fonte.** Uno statblocco dice da dove
  viene il numero (SRD, PF1e, `[GENERATO]` da uno script, una marca INFERRED con
  domanda e base in attesa del DM, [GUIDA-MARCATURE](../reference/GUIDA-MARCATURE.md)); il gioco preferisce la versione più forte e segna dove
  diverge dall'SRD.
- **Un componente nuovo passa dai canali.** Un modello di Hugging Face, una
  libreria di sintassi o un generatore nuovo entrano in unstable e salgono
  solo con una misura (§16).

## 5. La regola che tiene insieme tutto

**Il markdown è la verità, tutto il resto si rigenera**
([ADR-0003](../../plans/adr/ADR-0003-markdown-master-layout-generati.md)). Non si corregge un PDF, un SVG o un `.typ`: si
corregge il master e si rifà. Un master DEF diviso in storia e regole
([ADR-0208](../../plans/adr/ADR-0208-i-master-def-sono-indipendenti-dal-sistema-di-regole.md))
si compone con `componenti.py --componi`, un volume per edizione.

```mermaid
flowchart LR
    M["📝 Master markdown<br/>e contratti JSON"] --> V{"Cancelli<br/>validate_*, copertura_scene,<br/>componenti, domande_developer"}
    V -->|"verde"| A["Artefatti"]
    V -->|"rosso"| M
    A --> A1["SVG, PNG e UVTT delle mappe"]
    A --> A2["HTML e Homebrewery"]
    A --> A3["PDF di stampa, typst"]
    A --> A4["recap, dossier, handout"]
    A --> A5["pacchetti delle skill"]
    A1 & A2 & A3 & A4 & A5 -.->|"un errore si corregge a monte"| M
```

## 6. I casi d'uso

Chi fa cosa con il repo, un diagramma per attore. Gli ovali sono i casi
d'uso, le frecce piene chi li avvia, le tratteggiate le inclusioni (un caso
d'uso che ne usa un altro) e i rimandi.

**Il DM e i giocatori**

```mermaid
flowchart LR
    DM(["👤 DM"])
    PL(["👥 Giocatori"])
    subgraph UC1["Al tavolo e intorno al tavolo"]
        direction TB
        U1(["Preparare la serata"])
        U8(["Stampare booklet e corredo"])
        U7(["Fare una mappa"])
        U2(["Giocare la serata"])
        U3(["Chiudere la sessione<br/>e aggiornare il canone"])
        U15(["Ricevere recap e handout"])
        U14(["Avviare un gruppo nuovo"])
    end
    subgraph UC2["Governo"]
        direction TB
        U10(["Decidere: ADR e decisioni DM"])
        U6(["Votare la prosa al cieco"])
        U16(["Unire una PR"])
    end
    DM --> U1 & U2 & U3 & U14
    DM --> U10 & U6 & U16
    PL --> U2 & U15
    U1 -.->|"include"| U8
    U1 -.->|"include"| U7
    U3 -.->|"include"| U15
```

**L'agente AI**

```mermaid
flowchart LR
    AG(["🤖 Agente"])
    subgraph UC3["Lavoro sul contenuto"]
        direction TB
        U4(["Scrivere o rifare un master DEF"])
        U9(["Aggiungere o potenziare<br/>una creatura"])
        U5(["Fare il giro delle letture"])
        U6(["Misurare la prosa"])
        U7(["Fare una mappa"])
        U8(["Impaginare un booklet"])
    end
    subgraph UC4["Lavoro sul repo"]
        direction TB
        U17(["Aprire ramo e PR"])
        U13(["Provare un componente<br/>unstable, testing, stable"])
        U18(["Aggiornare piano,<br/>CHANGELOG, ADR"])
    end
    DMD(["👤 DM decide"])
    AG --> U4 & U5 & U7 & U8 & U9
    AG --> U17 & U13
    U4 -.->|"include"| U5
    U4 -.->|"include"| U9
    U5 -.->|"include"| U6
    U17 -.->|"include"| U18
    U5 -.->|"canone mancante"| DMD
    U13 -.->|"promozione"| DMD
```

**La CI e il rilascio**

```mermaid
flowchart LR
    CI(["⚙️ GitHub Actions"])
    BOT(["🛡️ Dependabot, CodeQL"])
    subgraph UC5["Automazione"]
        direction TB
        U11(["Controllare ogni PR<br/>ci.yml"])
        U12(["Rilasciare una versione<br/>release.yml"])
        U19(["Proporre aggiornamenti<br/>delle dipendenze"])
        U20(["Cercare vulnerabilità<br/>nel codice"])
        U21(["Audit settimanale<br/>dipendenze.yml"])
    end
    CI --> U11 & U12 & U21
    BOT --> U19 & U20
    U12 -.->|"include"| U11
    U19 -.->|"passa da"| U11
```

| Caso d'uso | Chi | Come | Dove si legge |
|---|---|---|---|
| Preparare la serata | DM | `dm.py prep`, `dm.py corredo` | [Playbook](../../campaign/DM-CAMPAIGN-PLAYBOOK.md) §2 |
| Chiudere la sessione | DM | `dm.py session end` sul ramo di gruppo | [ADR-0007](../../plans/adr/ADR-0007-scritture-canone-triplo-vincolo.md) |
| Scrivere un master DEF | agente | ciclo in sette passi, §9 | skill `rumblingstone-module-standard` |
| Il giro delle letture | agente, DM | otto passi, §9 | [ADR-0095](../../plans/adr/ADR-0095-il-giro-ha-correzione-verifica-e-seconda-passata.md) |
| Misurare la prosa | agente, DM | `dm.py prosa misura`, `ciclo`, `mqm`, voto al cieco | [ADR-0093](../../plans/adr/ADR-0093-la-prosa-migliora-se-la-sceglie-il-dm-alla-cieca.md) |
| Riscrivere un box | agente, DM | `dm.py prosa coerenza` → `sintassi` → `migliora` → `cieco` | §10.2, [ADR-0101](../../plans/adr/ADR-0101-la-prosa-ha-una-catena-sola.md) |
| Provare un modello locale | DM | `dm.py prosa banco`, poi `voto` | §10.4, [ADR-0089](../../plans/adr/ADR-0089-un-llm-locale-per-la-prosa-si-misura-prima.md) |
| Fare una mappa | agente | `compile_map_json` → `render_map_svg` | [GUIDA-MAPPE](../how-to/GUIDA-MAPPE.md) |
| Stampare | agente, DM | `dm.py volume`, `dm.py corredo` | [GUIDA-BOOKLET-E-PDF](../how-to/GUIDA-BOOKLET-E-PDF.md) |
| Una creatura | agente | `dm.py bestiario`, skill `npc-villain-boosting` | [GUIDA-BESTIARIO](../how-to/GUIDA-BESTIARIO.md) |
| Decidere | DM | tabelle `decisioni-dm` nei piani, ADR | §15 |
| Controllare una PR | CI | `ci.yml` | §14 |
| Rilasciare | CI | `release.yml` al merge | §17, [RILASCIO](../how-to/RILASCIO.md) |
| La piattaforma | agente, DM | canali di ADR-0099 | §16 |
| Un gruppo nuovo | DM | `dm.py gruppo nuovo` | Playbook §7 |

## 7. I rami

`main` ha il modulo come va giocato da un gruppo qualsiasi. Ogni gruppo ha il
suo ramo `campaign-group-<nome>`, dove vive il canone giocato: `state.md`, i
diari, le scelte del tavolo. Il lavoro sul repo passa da rami brevi e da una
PR.

```mermaid
gitGraph
    commit id: "main"
    branch campaign-group-rumblingstone
    checkout campaign-group-rumblingstone
    commit id: "serata 2026-09-25"
    checkout main
    branch claude/thread-x
    commit id: "master DEF"
    commit id: "giro di letture"
    checkout main
    merge claude/thread-x id: "PR unita"
    checkout campaign-group-rumblingstone
    merge main id: "main entra nel gruppo"
    commit id: "serata dopo"
    checkout main
    commit id: "PR di rilascio" tag: "v1.0.0"
```

Il canone giocato non torna mai su `main` da solo: le patch del ramo di gruppo
le applica il DM. Riferimenti:
[ADR-0007](../../plans/adr/ADR-0007-scritture-canone-triplo-vincolo.md),
[ADR-0090](../../plans/adr/ADR-0090-la-partita-riparte-su-un-ramo-di-gruppo-nuovo.md) (il ramo di gruppo del primo tavolo).

## 8. La serata: prima, al tavolo, dopo

Nessuno script gira durante la partita: è una scelta. Le scritture di canone
passano dal **triplo vincolo** di ADR-0007: ramo di gruppo, diff confermato dal
DM, solo dentro le regioni `<!-- auto:begin … -->`.

```mermaid
sequenceDiagram
    autonumber
    actor DM
    participant CLI as dm.py
    participant BR as ramo campaign-group-…
    participant ST as campaign/state.md
    actor PL as Giocatori

    rect rgb(235, 245, 255)
    note over DM,CLI: PRIMA
    DM->>CLI: prep <arco>
    CLI-->>DM: incontri a EL, tesoro, mappe
    DM->>CLI: corredo <serata>.corredo.json
    CLI-->>DM: volumi PDF misurati, handout
    end

    rect rgb(240, 255, 240)
    note over DM,PL: AL TAVOLO
    DM->>PL: carta, VTT, oggetti in mano
    PL-->>DM: scelte, conseguenze
    end

    rect rgb(255, 245, 235)
    note over DM,ST: DOPO
    DM->>CLI: session end --session N
    CLI->>BR: guardia: sei sul ramo di gruppo?
    BR-->>CLI: sì
    CLI->>CLI: ledger PE, diff proposto
    CLI-->>DM: ecco il diff
    DM->>CLI: confermo
    CLI->>ST: scrive solo le regioni auto
    DM->>CLI: session recap / recap --pg
    CLI-->>PL: recap senza spoiler, uno per PG
    DM->>CLI: session next
    CLI-->>DM: brief e teaser della prossima
    end
```

## 9. Il ciclo del master e il giro delle letture

Un master diventa **DEF** quando ha fatto sette passi
([ADR-0075](../../plans/adr/ADR-0075-il-ciclo-del-master-vale-per-ogni-piano.md), skill `rumblingstone-module-standard`). I passi 1-5
sono cancelli che la CI misura; il 6 e il 7 li fanno agenti. Il passo 6 è **il
giro**, che dal 2026-10-18 ha otto passi
([ADR-0095](../../plans/adr/ADR-0095-il-giro-ha-correzione-verifica-e-seconda-passata.md)).

```mermaid
flowchart TB
    subgraph CICLO["Il ciclo del master DEF"]
        direction LR
        P1["1 · Scene riconoscibili"] --> P2["2 · In scena,<br/>chi si trova qui, il banco"]
        P2 --> P3["3 · Componenti<br/>e statblocchi"]
        P3 --> P4["4 · Domande<br/>del developer"]
        P4 --> P5["5 · Box al metro"]
        P5 --> P6["6 · Il giro"]
        P6 --> P7["7 · Il ricordo<br/>del giorno dopo"]
    end
    P1 & P2 & P3 & P4 -.->|"cancelli in CI"| GATE{{"copertura_scene · componenti ·<br/>domande_developer"}}
    P7 --> DEF(["✅ master DEF"])
```

```mermaid
flowchart TB
    S1["1 · Copia a freddo<br/>senza storico e apparato"] --> S2
    S2["2 · Quattro agenti nuovi, uno alla volta<br/>lettore · playtester · developer · DM"] --> S3
    S3{"3 · Triage di chi orchestra"}
    S3 -->|"il testo lo risolve già"| FIXT["correzione sul posto"]
    S3 -->|"manca prosa"| PROSA["si scrive con<br/>rumblingstone-narrative-style"]
    S3 -->|"manca canone"| DEC["decisione del DM<br/>e intanto INFERRED"]
    FIXT & PROSA --> S4
    S4["4 · Correttore: ogni 🔴 e 🟠 ha un esito<br/>corretto · al DM · respinto · residuo"] --> S5
    S5["5 · Verificatore nuovo<br/>CHIUSO · PARZIALE · APERTO · IN ATTESA"] --> S6
    S6["6 · Seconda passata<br/>chiude parziali e nuovi"] --> Q
    Q{"Nessun 🔴<br/>nelle quattro letture?"}
    Q -->|"no"| S7["7 · Di nuovo il giro<br/>con agenti nuovi"]
    S7 --> S1
    Q -->|"sì"| S8["8 · Archivio<br/>plans/esperimenti, registro_letture,<br/>tabella decisioni-dm"]
    DEC --> DMD(["👤 DM decide"])
    DMD -->|"CANONE — DM data"| S4
```

Un tipo di rilievo che ricompare in due master diversi diventa una regola di
`copertura_scene.py` o di `domande_developer.py`: le letture trovano, i
cancelli impediscono che torni.

## 10. La prosa si misura, poi decide il DM

La prosa nuova entra solo se non peggiora la misura e, nei casi indecisi, se il
DM la sceglie al cieco ([ADR-0093](../../plans/adr/ADR-0093-la-prosa-migliora-se-la-sceglie-il-dm-alla-cieca.md), [ADR-0097](../../plans/adr/ADR-0097-scrittura-italiana-entra-come-eccezione.md) per l'eccezione
della scrittura italiana). Gli strumenti stanno in una catena sola, con un
ingresso solo, `dm.py prosa <azione>`
([ADR-0101](../../plans/adr/ADR-0101-la-prosa-ha-una-catena-sola.md)).

### 10.1 La catena

```mermaid
flowchart LR
    subgraph MIS["1 · misurare"]
        direction TB
        A1["misura<br/>misura_craft"]
        A2["ciclo<br/>ciclo_prosa"]
        A3["mqm<br/>punteggio_mqm"]
        A4["sintassi<br/>misura_sintassi"]
    end
    subgraph CTL["2 · controllare"]
        direction TB
        B1["coerenza<br/>coerenza_campagna"]
        B2["domande<br/>domande_developer"]
    end
    subgraph RIS["3 · riscrivere"]
        direction TB
        C0["candidate<br/>le scrive un agente"]
        C1["migliora<br/>migliora_prosa"]
    end
    subgraph DEC["4 · decidere"]
        direction TB
        D1["cieco<br/>cieco_versioni"]
        D2(["👤 DM"])
    end
    BOX["Box di un master"] --> MIS --> CTL --> RIS
    C0 --> C1
    C1 -->|"la migliore<br/>delle rimaste"| D1 --> D2
    D2 -->|"vince la nuova"| IN["entra nel master"]
    D2 -->|"vince la vecchia"| KEEP["resta la vecchia"]
    IN & KEEP --> FROZEN["CONGELATI.json<br/>i box votati non si toccano"]
    D2 -->|"ogni voto"| VOTI[("pipeline/VOTI.json")]
    VOTI -.->|"riaddestra"| C1
```

La fase 3 non genera niente: `migliora` scarta le candidate che cambiano un
fatto, che impoveriscono il box o che violano una delle regole misurabili di
`read-aloud-adulti.md` §2-ter, e ordina le rimaste. Il modello supera la
soglia scritta in `pipeline/SOGLIA.txt` dal 2026-10-23 (0,661 in leave-one-out
su 59 coppie): se anche la migliore perde contro l'originale, resta
l'originale e la coppia non va al cieco.

| Azione | Script | Canale (§16) | In CI |
|---|---|---|---|
| `misura` | `misura_craft` | stable | cancelli e tetti dei box |
| `ciclo` | `ciclo_prosa` | stable | `box_impoveriti`, verdetto misurato; in locale la riga che contraddice l'originale (NLI, `misura_fedelta_nli`) torna com'era |
| `mqm` | `punteggio_mqm` | stable | contro la baseline |
| `sintassi` | `misura_sintassi` | unstable, spaCy facoltativo | no |
| `coerenza` | `coerenza_campagna` | testing | `fatti --check plans/coerenza-residui.json` |
| `domande` | `domande_developer` | stable | sui master nuovi |
| `migliora` | `migliora_prosa` | unstable | solo `--help` |
| `cieco` | `cieco_versioni` | stable | no: decide il DM |
| `banco` | `banco_prosa_locale` | unstable (ADR-0089) | `corsa --dry-run` |
| `voto` | `voto_scrittura` | stable | i test |

### 10.2 Caso d'uso: riscrivere un box che c'era

Il caso più frequente: un agente rifà un box di un master già giocato o già
votato. La sequenza mostra chi chiama chi; le frecce tratteggiate sono le
risposte.

```mermaid
sequenceDiagram
    autonumber
    actor AG as 🤖 Agente
    participant DM as dm.py prosa
    participant CO as coerenza_campagna
    participant SI as misura_sintassi
    participant MI as migliora_prosa
    participant CP as ciclo_prosa
    participant CV as cieco_versioni
    actor J as 👤 DM
    AG->>DM: coerenza fatti ARC-07 ARC-08
    DM->>CO: fatti …
    CO-->>AG: contraddizioni fra scene (0 = si procede)
    AG->>DM: sintassi --per-box --file MASTER
    DM->>SI: (spaCy, se installato)
    SI-->>AG: calchi e subordinate, da guardare a occhio
    Note over AG: scrive 3-5 candidate in C.md
    AG->>DM: migliora MASTER --box N --candidate C.md
    DM->>MI: …
    MI->>CP: confronta_fatti, box_impoveriti
    CP-->>MI: scartate
    MI-->>AG: la migliore delle rimaste
    AG->>DM: migliora campione → cieco
    DM->>CV: scheda cieca, chiave a parte
    CV-->>J: SCHEDA-CIECA.md
    J-->>AG: voti (A/B e un'etichetta del perché)
    AG->>DM: migliora esito --voti VOTI.txt
    DM->>MI: registra in VOTI.json, riaddestra
    MI-->>AG: quanto vince la pipeline (Wilson)
```

### 10.3 Caso d'uso: una PR tocca un master

La CI non riscrive e non vota: ferma solo ciò che peggiora o contraddice.

```mermaid
sequenceDiagram
    autonumber
    participant PR as PR
    participant CI as ci.yml
    participant MC as misura_craft
    participant VP as validate_prosa
    participant MQ as punteggio_mqm
    participant CO as coerenza_campagna
    participant DD as domande_developer
    PR->>CI: push
    CI->>MC: tetti dei box, congegni
    CI->>VP: calchi, tic, «sembra»
    CI->>MQ: punteggio contro la baseline
    CI->>CO: fatti --check coerenza-residui.json
    CO-->>CI: 1 se c'è una contraddizione nuova<br/>o un residuo che non c'è più
    CI->>DD: domande del developer sui master nuovi
    CI-->>PR: verde o rosso, con la riga che ha fermato
```

### 10.4 Caso d'uso: provare un modello locale

Il modello locale (ADR-0089) produce candidate come un agente; il giudice è lo
stesso.

```mermaid
sequenceDiagram
    autonumber
    actor J as 👤 DM
    participant OL as Ollama / llama-server<br/>sulla macchina del DM
    participant BA as banco_prosa_locale
    participant VS as voto_scrittura
    J->>BA: corsa --modello …
    BA->>OL: /v1/chat/completions, dieci casi
    OL-->>BA: testi
    BA->>BA: plans/scrittura/corse/L-…/
    J->>VS: --corse
    VS-->>J: norme rispettate per corsa
    J->>BA: coppie (foglio alla cieca)
    J->>BA: esito (Wilson, κ col giudice automatico)
```

Il confronto cieco di R-050 chiede una GPU che il repo non ha.
`scripts/gpu_orchestra.py`, in sola libreria standard, dà a ogni motore
gratuito (oggi Kaggle e ZeroGPU) un adattatore con la stessa interfaccia, e
uno scheduler filtra per VRAM, durata e quota residua, ordina per costo e passa
al motore successivo se uno dà errore o resta in coda. Il confronto cieco vuole
un motore fisso e non ripiega mai. I token stanno in un file di Jfs fuori dal
repo, e il controllo settimanale delle quote propone senza cambiare niente
(ADR-0167).

### 10.5 Come dipendono fra loro

Chi importa chi, e le tre dipendenze di fuori. Le frecce vanno da chi usa a
chi è usato; le tratteggiate sono facoltative e degradano senza fermare la
catena (`binari.py`, catene «sintassi della prosa» e «secondo lettore
LanguageTool»).

```mermaid
flowchart BT
    MC["misura_craft<br/>rilevatori dei box"]
    VP["validate_prosa<br/>calchi, tic, «sembra»"]
    MQ["punteggio_mqm"]
    CV["cieco_versioni"]
    CP["ciclo_prosa"]
    SI["misura_sintassi"]
    MI["migliora_prosa"]
    VS["voto_scrittura"]
    CO["coerenza_campagna"]
    DD["domande_developer"]
    BA["banco_prosa_locale"]
    SP[("spaCy<br/>it_core_news_md")]
    LT[("LanguageTool<br/>127.0.0.1:8081")]
    OL[("modello locale<br/>endpoint OpenAI")]
    VP --> MC
    MQ --> MC & VP
    CV --> MC
    CP --> MC & VP & MQ & CV
    SI --> MC & VP
    MI --> MC & CP & CV & SI
    VS --> MC & VP
    SI -.-> SP
    MI -.->|"--lt"| LT
    CP -.->|"--languagetool"| LT
    BA -.-> OL
    BA -.->|"le corse"| VS
```

`coerenza_campagna` e `domande_developer` non dipendono dagli altri: leggono i
master e lo schema dei fronti (`scripts/schemas/fronti_orologi.schema.json`).

### 10.6 Cosa ha detto la misura

| Prova (2026-10-22/23) | Esito | Conseguenza |
|---|---|---|
| 17 misure di prosa della letteratura sui 38 voti ciechi | nessuna prevede il voto | niente cancelli di prosa nuovi |
| catena vecchia contro nuova, 16 box al cieco | vecchia 8, nuova 5, pari 1 | tre cautele in §2-ter, nessuna sostituzione |
| modello di preferenza di `migliora` | 0,611 il 22; col voto del 23, 0,661 su 59 coppie (Wilson basso 0,534) e 5 su 5 in prospettiva | scarta le candidate che perdono contro l'originale; il resto va al cieco |
| prima prova della pipeline al cieco | pipeline 4, originale 1, pari 1 (soglia 5 su 6) | miglioramento non dimostrato |
| LanguageTool sui box | 1 rilievo vero su 30, 6 errori piantati su 20 | filtro spento finché un gruppo non arriva a 0,70 |
| Stanza contro spaCy (PR #270) | non vince | resta spaCy |
| coerenza fra ARC-07 e ARC-08 | contraddizioni vere, 4 residui dichiarati | cancello in CI |

### 10.7 Il giudice automatico non entra nel flusso

Un secondo parere automatico sulla qualità della prosa costerebbe quasi niente,
ma farebbe passare per buono un testo che non lo è se sbaglia. Per questo il
giudice è un candidato e non un passo ([ADR-0174](../../plans/adr/ADR-0174-il-giudice-automatico-della-prosa-non-entra-nel-flusso-finche-non-batte-la-linea-di-base.md)).
La verità a cui si misura sono le 83 coppie votate alla cieca dal DM (59 di
qualità, 24 di ritmo); la linea da battere è il modello a tratti con spaCy, 39
coppie su 59 (0,661, Wilson 95% [0,534; 0,769]). Con Qwen3-4B su CPU nessuna
configurazione la batte: il diretto fa 0,644 e ogni pratica aggiunta
(rubrica, esempi, ragionamento) peggiora, per il bias di posizione. Il giudice
resta fuori dalla catena finché non supera quella soglia e κ 0,60 col DM
([ADR-0089](../../plans/adr/ADR-0089-un-llm-locale-per-la-prosa-si-misura-prima.md)); l'ultima parola
resta il voto cieco ([ADR-0093](../../plans/adr/ADR-0093-la-prosa-migliora-se-la-sceglie-il-dm-alla-cieca.md)).

```mermaid
flowchart LR
    SET["83 coppie votate alla cieca dal DM<br/>59 qualità, 24 ritmo"] --> BASE["linea di base<br/>modello a tratti con spaCy: 0,661"]
    SET --> GIU["giudice automatico<br/>Qwen3-4B, 5 configurazioni"]
    BASE --> CFR{"il giudice batte la base<br/>e κ ≥ 0,60 col DM?"}
    GIU --> CFR
    CFR -- "oggi no (diretto 0,644)" --> FUORI["resta fuori dalla catena<br/>unstable, solo misura"]
    CFR -- "se sì" --> AIUTO["aiuto prima del voto,<br/>testing poi stable (ADR-0099)"]
    AIUTO --> VOTO["voto cieco del DM<br/>ultima parola (ADR-0093)"]
```

## 11. La catena delle mappe

Una mappa nasce come griglia o contratto JSON e se ne ricavano tutte le
versioni. Ogni griglia a emoji di campagna ha il suo contratto JSON che,
ricompilato, la ridà identica cella per cella; i simboli fuori legenda stanno
in `simboli_locali`, e il cancello è `test_contratti_mappe.py` con
`render_map_svg --strict`
([ADR-0117](../../plans/adr/ADR-0117-ogni-mappa-ha-il-suo-contratto-json.md),
accettata il 2026-11-10). Lo schermo e i VTT usano pergamena e texture; un booklet stampa solo
la pianta di stampa, con le scritte a 7,4 pt e senza filtri
([ADR-0106](../../plans/adr/ADR-0106-ogni-mappa-si-stampa-in-pianta.md)).

```mermaid
flowchart LR
    W["Watabou e generatori<br/>import_watabou"] --> J
    U["Ultra-Clear<br/>import_ultraclear"] --> J
    H["A mano: griglia emoji<br/>o contratto JSON"] --> J
    J["Contratto JSON<br/>schema, legenda unica,<br/>simboli_locali"] -->|"compile_map_json"| MD["Master con griglia"]
    MD -. "test_contratti_mappe:<br/>ricompilato = identico" .-> J
    MD -->|"render_map_svg"| SVG["rendered/<br/>SVG pergamena e texture"]
    MD -->|"--tavole (con @tavola)"| TAV["tavole/<br/>una SVG per tavola e legenda"]
    SVG -->|"export_map_png"| PNG["PNG per lo schermo"]
    MD -->|"--tema pianta"| PIA["rendered-pianta/<br/>render_map_pianta"]
    MD -->|"--tema pianta --stampa"| STP["rendered-stampa-pianta/<br/>mappa e _legenda, 7,4 pt"]
    SCH["Disegni a caratteri<br/>che il renderer non legge"] -->|"render_schemi"| SCS["Schemi nello stile<br/>della pianta"]
    STP --> BK["Booklet<br/>(catena 12)"]
    SCS --> BK
    MD -->|"export_uvtt"| VTT["UVTT con muri e luci<br/>Foundry, Roll20"]
    MD -->|"render_map_blender"| B3D["volume 3D, profondità<br/>per ControlNet"]
    MD --> QM{"validate_maps<br/>gemelli allineati,<br/>qualita_mappe 0-100"}
    QM -->|"sotto soglia<br/>o gemello vecchio"| J
    PC["scripts/piante/<br/>Rethmar, Dauth, Channathgate"] -->|"genera_pianta_citta --check"| CIT["Piante delle città<br/>byte per byte"]
```

`validate_maps` pretende accanto a ogni `rendered/` il gemello in
`rendered-stampa-pianta/` allineato al master; `validate_booklets` ferma un
booklet che stampa la pergamena o un disegno a caratteri al posto dello
schema; `render_schemi.py --check` e `genera_pianta_citta.py --tutte --check`
girano in CI.

I segni che dicono chi è chi, quanto è grande e da che parte si sale si
accendono mappa per mappa con `@stile simboli`
([ADR-0201](../../plans/adr/ADR-0201-i-simboli-delle-mappe-dicono-chi-quanto-grande-e-da-che-parte.md),
proposta). Senza la riga, `render_map_svg` passa la mappa alle copie congelate
`render_map_classico.py` e `render_map_classico_pianta.py`, che ridanno l'SVG di
prima. Con la riga entrano anche `rosa_venti.py` (rosa e NORD/SUD nel margine) e
`posa_etichette.py` (posa delle scritte). La legenda da stampa su più fogli
(`legenda_pagine.py`) vale in entrambi i casi.

Riferimenti: [ADR-0048](../../plans/adr/ADR-0048-legenda-funzionale-fonte-unica.md) (legenda funzionale, fonte unica), [ADR-0098](../../plans/adr/ADR-0098-la-qualita-delle-mappe-si-misura-con-uno-standard.md) (standard di
qualità delle mappe), [ADR-0102](../../plans/adr/ADR-0102-lo-stile-delle-piante-e-i-generatori-delle-citta-nel-repo.md) (tema pianta e generatori delle città),
[ADR-0106](../../plans/adr/ADR-0106-ogni-mappa-si-stampa-in-pianta.md) (ogni mappa si stampa in pianta), [ADR-0117](../../plans/adr/ADR-0117-ogni-mappa-ha-il-suo-contratto-json.md) (contratto JSON di ogni mappa), [GUIDA-MAPPE](../how-to/GUIDA-MAPPE.md) §5.4-5.5.

## 12. La catena dei booklet

Due binari che leggono lo stesso manifest
([ADR-0020](../../plans/adr/ADR-0020-edizione-da-stampa-su-un-secondo-binario.md)).
Prima di comporre, il binario di stampa porta in ogni capitolo chi ci si
incontra, e alla fine il volume si misura come un controllo di prestampa.

```mermaid
flowchart LR
    MASTERS["Master markdown"] --> MANI["Manifest JSON<br/>capitoli, colophon,<br/>schede, chi_si_incontra"]
    MANI --> HTML["build_booklet_html<br/>HTML e Homebrewery"]
    HTML -->|"export_booklet_pdf, Chromium"| PDFS["PDF per capitolo<br/>schermo"]
    MANI --> CSI["dmcore.chi_si_incontra<br/>scheda d'entrata, riquadro,<br/>mappe nominate"]
    MASTERS -. "persone e mappe<br/>di altri master" .-> CSI
    CSI --> TYP["export_booklet_typst<br/>riquadro #statblocco,<br/>appendice-creature"]
    TYP -->|"typst, EB Garamond e Cinzel"| VOL["Volume -STAMPA.pdf<br/>segnalibri, indice"]
    CJ["serata.corredo.json"] -->|"dm.py corredo"| ALL["Il corredo della serata<br/>ogni volume, PDF misurati"]
    ALL --> TYP
    VOL --> VB{"validate_booklets --stampa"}
    VOL --> MS{"misura_stampa<br/>tetti per booklet"}
    VOL --> FR{"misura_fregio, misura_carattere<br/>linguetta nel margine, carattere contro gli AP<br/>testing, ADR-0184"}
    VOL --> MD["misura_distanza_pagine<br/>scena → numeri, indicatore"]
    VOL --> SV{"misura_distanza_pagine --volume<br/>S1-S5 contro Burnt Offerings e RHoD<br/>testing, ADR-0122"}
    RIF["riferimenti annotati<br/>chiavi delle mappe di carta"] -.-> SV
    TYP --> MSB{"misura_statblocchi_booklet<br/>misura_standard_tavolo"}
```

Il manifest decide dove esce il riquadro intero di ogni creatura (chiave
`schede`): `"appendice"` mette nell'incontro una riga con nome, GS, CA, pf,
rimando e tattica, e il riquadro in fondo al volume; `"qui"` lo lascia dove il
master lo scrive; `"entrambe"` fa tutte e due le cose. Con
`"chi_si_incontra": true` (di solito insieme a `"entrambe"`) il capitolo
riceve, per ogni persona con un nome che vi si incontra, la scheda d'entrata
con il ritratto e il riquadro con la tattica, e per ogni mappa che nomina la
pianta di stampa. Il master non cambia: cambia solo quello che va in stampa,
e la misura legge lo stesso testo. Al 2026-11-03 il modo è adottato in sei
booklet; Terros resta fuori perché la misura peggiorava.

| Misura | Cosa guarda | In CI |
|---|---|---|
| `validate_booklets --stampa` | ogni volume compila; niente pergamena né disegni a caratteri in stampa | bloccante |
| `misura_statblocchi_booklet --check` | le schede che non escono nel riquadro, per booklet | bloccante, tetto che scende |
| `misura_stampa --tutti --check` | corpo sotto 7 pt, testo oltre la gabbia, immagini sotto 300 dpi, riquadri spezzati, font | job `stampa-misurata`, tetti in `docs/audit/stampa-booklet.json` |
| `misura_standard_tavolo` | per capitolo e persona: numeri, aspetto, ritratto, chi è, cosa vuole, tattica, mappa; note di lavoro in stampa | cricchetto nei test sulle note di lavoro |
| `misura_fregio --base main --check` | la linguetta del margine esterno (ADR-0184): 5 mm dal bordo, contrasto ≥ 4,5, nulla sotto, testo del corpo uguale a main; `misura_carattere` misura corpo, x-height e contrasto contro gli AP | passo non bloccante nel job `stampa-misurata` |
| `misura_stampa` sulle tabelle (ADR-0185, ADR-0188) | da quattro colonne in su la tabella sta a tutta pagina; da una a tre sta in colonna, e se in colonna è più alta di 12 cm scavalca, purché a tutta pagina non superi i 20 cm (oltre, scorre in colonna: un float non si spezza). `<!-- tabella: larga -->` e `<!-- tabella: colonna -->` vincono sempre | cancello di stampa, la guardia sull'altezza è nel tema |
| il giudice dell'impaginazione (ADR-0187) | tre strati in ordine: guardia (le misure fisse di `misura_stampa`, che scartano prima del voto), leggibilità (occhio ≥ 1,46 mm, interlinea 1,20-1,45 e ≥ 3 volte l'occhio, 45-66 caratteri per riga, contrasto ≥ 7:1), voto cieco di Jfs. Il modello visivo è solo un segnalatore facoltativo | guardia in CI; il voto cieco resta del DM |
| `misura_distanza_pagine` | sul PDF, le pagine fra dove una persona agisce e la pagina con CA e pf | indicatore, a mano |
| `misura_distanza_pagine --volume` | lo standard del volume (ADR-0122): introduzione di capitolo (S1), chiavi d'area testo ↔ mappa (S2), mappa entro una pagina (S3), appendice regione e PNG (S4), ritratto dei PNG principali (S5), con le soglie prese da *Burnt Offerings* e *Red Hand of Doom* in `docs/audit/volume-booklet.json` | job `stampa-misurata`, passo non bloccante (testing) |

Riferimenti: [ADR-0105](../../plans/adr/ADR-0105-ogni-creatura-esce-nello-stesso-riquadro.md) (un riquadro per tutte le creature),
[ADR-0106](../../plans/adr/ADR-0106-ogni-mappa-si-stampa-in-pianta.md) (mappe in pianta),
[ADR-0107](../../plans/adr/ADR-0107-chi-si-incontra-sta-nel-capitolo.md) (chi si incontra sta nel capitolo),
[ADR-0108](../../plans/adr/ADR-0108-i-cancelli-deterministici-stanno-in-ogni-skill.md) (cricchetti e distanza in pagine),
[ADR-0122](../../plans/adr/ADR-0122-il-volume-segue-lo-schema-degli-adventure-path.md) (lo standard del volume),
[ADR-0184](../../plans/adr/ADR-0184-il-booklet-ha-un-fregio-nel-margine-esterno.md) (il fregio del margine e il carattere misurato),
[ADR-0185](../../plans/adr/ADR-0185-le-tabelle-larghe-stanno-a-tutta-pagina.md) (le tabelle larghe a tutta pagina, con la guardia dei 12 e 20 cm),
[ADR-0187](../../plans/adr/ADR-0187-il-giudice-dell-impaginazione-ha-tre-strati.md) (il giudice dell'impaginazione a tre strati),
[ADR-0188](../../plans/adr/ADR-0188-le-tabelle-seguono-gli-ap-con-una-guardia-sull-altezza.md) (le tabelle seguono gli AP, con una guardia sull'altezza; supera le soglie di ADR-0185),
[ADR-0190](../../plans/adr/ADR-0190-ogni-pr-ha-la-sua-milestone-e-la-barra-misura-il-lavoro-fatto.md) (la milestone su ogni PR),
[GUIDA-BOOKLET-E-PDF](../how-to/GUIDA-BOOKLET-E-PDF.md).

## 13. La catena delle skill

Le skill sono la conoscenza che gli agenti caricano: regole 3.5, canone,
stile, mestieri. Si scrivono una volta in `skills/` e si impacchettano per
ogni agente. Ogni `SKILL.md` chiude con la sezione «Cancelli
deterministici»: i comandi che verificano il lavoro fatto con quella skill
senza giudizio umano
([ADR-0108](../../plans/adr/ADR-0108-i-cancelli-deterministici-stanno-in-ogni-skill.md)).

```mermaid
flowchart LR
    RAW["skills/*/SKILL.md<br/>e references/"] -->|"compress_skills"| CMP["Compresse"]
    CMP -->|"index_skills"| IDX["index.json<br/>domini, parole chiave, instradamento"]
    IDX --> PKG["build/<skill>/packages<br/>Claude Code, Cursor, Windsurf…"]
    PKG -->|"sync-skills, dm.py skills sync"| DEP[".claude/skills e cartelle utente"]
    PKG -->|"release.yml"| ARCH["rumblingstone-skills-vX.Y.Z.tar.gz<br/>riproducibile con SOURCE_DATE_EPOCH"]
    RAW --> VS{"validate_skills<br/>frontmatter, link, YAML"}
    RAW --> TC{"test_cancelli_delle_skill<br/>sezione presente, ogni comando<br/>in tools.manifest.json"}
    RAW --> EV["skills/*/evals/<br/>54 prove con trappola"]
    EV -->|"prove_skill.py controlla (CI)"| PC{"forma delle prove"}
    EV -->|"prove_skill.py prepara / esito"| AB["A/B alla cieca<br/>fra due versioni di una skill"]
    SIS["sistemi.toml<br/>sistemi attivi e di rinforzo"] -->|"sistemi.py --skill-escluse"| PKG
```

Dal 2026-11-08 ogni `SKILL.md` segue una scheda fissa (Quando no, Fonti,
Vincoli sui fatti, Procedura, Formato d'uscita, Prima di consegnare, Cancelli
deterministici) e ogni skill ha almeno tre prove con trappola nella forma di
`claude plugin eval`. Una versione nuova di una skill entra solo se la prova
A/B alla cieca non peggiora gli inventati senza marca: nel lotto 2 sono scesi
da 32 a 30 su 54 consegne
([ADR-0114](../../plans/adr/ADR-0114-ogni-prompt-ha-una-scheda-e-le-sue-prove.md),
guida in [GUIDA-SCHEDE-PROMPT](../reference/GUIDA-SCHEDE-PROMPT.md)). Le skill di
un sistema spento non si impacchettano: `build-skills.sh` e `sync-skills.sh`
chiedono a `sistemi.py --skill-escluse` quali saltare (ADR-0111).

Una skill nuova senza la sezione, o con un comando che il manifest dei tool
non dichiara, rompe i test. Il giudice della prosa resta il cieco del DM
([ADR-0093](../../plans/adr/ADR-0093-la-prosa-migliora-se-la-sceglie-il-dm-alla-cieca.md)):
le skill di stile hanno cancelli che contano, non che giudicano.

## 14. Il giro di una modifica: dal thread al merge

Ogni lavoro sul repo è un thread di progetto, un ramo e una PR. La CI decide se
si può unire, il DM decide se si unisce.

```mermaid
sequenceDiagram
    autonumber
    actor DM
    participant CO as Coordinatore
    participant TH as Thread agente
    participant GH as GitHub PR
    participant CI as CI ci.yml
    participant BOT as CodeQL, Sourcery

    DM->>CO: richiesta nella chat di progetto
    CO->>TH: apre un thread con la richiesta
    TH->>TH: piano, misure prima
    TH->>GH: ramo claude/…, PR in bozza
    GH->>CI: validate, testing, convertitori, build
    GH->>BOT: analisi e revisione
    CI-->>TH: rosso: si corregge e si rispinge
    BOT-->>TH: rilievi: corretti o motivati
    CI-->>GH: verde
    TH->>DM: risultato, decisioni aperte
    DM-->>TH: scelte, ok
    TH->>GH: aggiorna piano, CHANGELOG, ADR
    DM->>GH: unisci
    GH->>CI: CI su main
```

Il job principale della CI (`validate`) ha oltre 50 passi bloccanti: Python
compilato, cancelli dei documenti e dei piani, prosa, mappe, bestiario, skill,
statblocchi, test. Nella stessa PR il piano, la riga in `plans/INDEX.md` e
quella in `plans/CHANGELOG.md` vanno insieme (regola d'oro,
`check_plans_discipline.py`).

### 14.1 Agenti, hook e cancelli del thread

Un thread di progetto parte fuori dal repo, nella cartella che contiene il
clone. `scripts/claude-progetto.sh` gli porta la configurazione del repo
(ADR-0140), e le regole di `AGENTS.md` arrivano divise in `.claude/rules/`,
ognuna con i file a cui serve (ADR-0141). Il lavoro lo fanno i tredici agenti
di `.claude/agents/`, che il thread lancia uno dopo l'altro: un agente non ne
avvia altri. Gli hook stanno intorno a ogni passo, e alcuni fermano.

```mermaid
flowchart LR
    I[Istruzioni del thread<br/>riga «Catena:»] --> P[UserPromptSubmit<br/>instradamento_agenti --prompt]
    P -->|suggerisce agente e catena<br/>registro locale| T[Thread]
    T -->|Agent| A[Agenti di .claude/agents/<br/>Autori · Tecnici · Verificatori]
    A -->|Edit, Write| V[PreToolUse<br/>vincolo_skill]
    V -->|prosa senza skill| X1[bloccata]
    T -->|git push, PR| C[PreToolUse<br/>instradamento_agenti --cancello]
    C -->|catena dal registro<br/>o dalla trascrizione| X2[bloccato se manca un agente<br/>o autore-documenti]
    C -->|canone su main,<br/>ramo di gruppo riscritto| X3[bloccato]
    C --> PR[PR]
    PR --> CI[ci.yml: cricchetto della prosa,<br/>verifica_px, verifica_rimandi,<br/>prove degli agenti,<br/>documentazione_allineata]
```

| Anello | Cosa ferma | ADR |
|---|---|---|
| `vincolo_skill.py` (PreToolUse su Edit e Write) | la prosa di gioco scritta senza `rumblingstone-narrative-style` | ADR-0146 |
| `instradamento_agenti.py --prompt`, `--stop` | niente: suggerisce e misura | ADR-0146 |
| `instradamento_agenti.py --cancello` | push e PR finché manca un agente della riga «Catena:», letta dal registro o, per il messaggio di avvio del thread, dalla trascrizione; agenti chiamati e deroghe, se la trascrizione non c'è più, dal registro per sessione; il canone fuori dal ramo di gruppo | ADR-0146, ADR-0149, ADR-0153 |
| `catena_agenti.py` (ADR-0175) | niente: per una richiesta mista compone la catena a strati, prima i produttori (il master prima della prosa), poi i verificatori (`custode-canone`, `lettore-a-freddo`), poi `autore-documenti` una volta; dichiara la confidenza (alta, media, bassa); il cancello avvisa degli agenti che il diff chiede e la sessione non ha chiamato, senza bloccare | ADR-0175 |
| `cricchetto_prosa.py` in CI | una norma di prosa che peggiora sui file di gioco cambiati | ADR-0146 |
| `verifica_px.py`, `verifica_rimandi.py`, `.claude/agent-evals/` in CI | somme di PX e rimandi sbagliati; un agente che non passa i suoi tre casi | ADR-0148 |
| `documentazione_allineata.py` in CI | un agente, uno script, un workflow, un hook, una cartella di primo livello o un modulo di `10-stand-alone/` aggiunto senza la riga nel suo indice (le cartelle, nel README); il debito vecchio sta sotto un tetto che scende | ADR-0153, ADR-0173 |
| `documentazione_allineata.py --attiva` nella routine del lunedì | niente: se una delle quattro regole scatta (debito oltre il tetto; agente, workflow o hook scoperto; ARCHITETTURA indietro di 3 ADR o di uno con più di 14 giorni; un indice fermo da 30 giorni) chiede al coordinatore un thread con `autore-documenti` e la lista del lavoro | ADR-0153 |

I registri degli hook (`.claude/.uso-*.jsonl`) restano nel container del
thread e muoiono con lui: dicono cosa è successo in un thread, non nella
storia del repo. Il cancello della documentazione controlla che un elemento
sia citato, non che la descrizione sia giusta. Un documento che resta indietro
senza che una PR aggiunga niente di scoperto lo trova la routine del lunedì,
che spende token solo quando `--attiva` dice che serve.

Il lavoro che i thread tengono ancora fuori da `main` (PR, rami, cartelle
condivise di `/mnt/project-files`) non passa da nessuno di questi anelli.
Lo raccoglie `scripts/lavoro_in_corso.py` in `plans/LAVORO-IN-CORSO.md`, dal
registro curato `plans/lavoro-in-corso.json`; la pagina dipende da rete e
macchina, e in CI entra solo la validazione del registro (ADR-0157).

### 14.2 Il registro dei nodi, il consumo e la sveglia del coordinatore

Il lavoro che resta da fare sta in un registro solo,
`plans/PIANO-RIPRESA-ORCHESTRATA.md`, e lo legge `scripts/piano_ripresa.py`
(ADR-0161). Ogni punto ha un id `R-nnn` che non si riusa, una casella, un
padre e le dipendenze: il piano è un grafo senza cicli, e `--check` esce 1 se
un id è doppio, una dipendenza non esiste o c'è più di un punto in corso. Dove
lo stato non si può verificare, la Misura del punto lo dice, e non lo
inventa. `--ordine` separa i punti pronti da quelli che aspettano Jfs o una
dipendenza, `--rientro` dice come riportare nel piano un thread o una PR senza
nodo, `--paralleli N` sceglie quanti nodi avviare insieme. Un hook sul
`git push` ferma i commit senza la riga «Nodo:», e il job `controlli` di
`.github/workflows/piano.yml` esegue `--check` e `--diff-nodo`, che confronta
il piano della base con quello della testa e boccia una PR che cambia un nodo
diverso dal suo. Verso un ramo `campaign-group-*` quel confronto riceve anche
il piano di main (`--main`): un nodo identico alla copia di main è arrivato dal
riallineo e non conta (ADR-0169).

Il costo del lavoro si fissa su modello, effort e contesto. Il modello di ogni agente sta
nel frontmatter `model:` di `.claude/agents/`, al minimo che la misura non
boccia, e il modello di partenza di un thread segue la classe di ADR-0045
(ADR-0158); `scripts/scala_modelli.py`, hook sul lancio degli agenti, per ora
registra soltanto. L'`effort:` si scrive solo dove il banco lo ha misurato pari
alla baseline: oggi cinque agenti haiku a `low`, con le misure in
`plans/contesto/effort.json`, e `scripts/tests/test_agenti.py` rifiuta `max` e
ogni valore senza riga misurata (ADR-0165). Il contesto fisso tiene una riga di
aggancio per regola, e le regole per compito vanno in `.claude/rules/`, che
`scripts/regole_claude.py` genera da `AGENTS.md`; le decisioni definitive
stanno negli ADR (ADR-0159). `scripts/misura_contesto.py` misura il costo di
avvio, e con quella misura Serena è rimasta fuori da Claude Code, dove nessun
suo strumento è stato chiamato nella prova, e dentro OpenCode (ADR-0160,
ADR-0168).

Prima di avviare più thread insieme il coordinatore interroga
`scripts/contatore_token.py`, che legge dalle tracce di `claude -p` l'utilizzo
misurato delle due finestre dell'abbonamento: `verdetto N` non avvia con la
settimana a 0,70 o più o le cinque ore a 0,75 o più, e `gradino` indica quando
mettere in pausa i thread non urgenti (ADR-0163, rivisto da ADR-0166).
`scripts/sveglia_coordinatore.py` legge i thread, il piano e la memoria storica
e stampa le azioni da compiere (risolvere, riprendere dopo il reset, attendere,
fermare); propone e non esegue. Entrambi sono file unici in sola libreria
standard, che il coordinatore, senza il repo, installa con `--installa`.

### 14.3 Dalla richiesta al nodo, alla milestone, alla sveglia

Una richiesta nuova deve entrare nel piano sotto un'ondata, e il suo nodo deve
dire a quale rilascio punta. `piano_ripresa.py --colloca` dà l'ondata come la
media di dieci voti con librerie standard (Complement Naive Bayes, kNN con
BM25, LinearSVC, regressione logistica, embedding multilingue); senza librerie
o modelli ripiega sul modo base (BM25 e Naive Bayes in sola libreria standard),
dichiara il motivo e la fiducia, e sotto la soglia del suo modo apre una card
invece di collocare ([ADR-0180](../../plans/adr/ADR-0180-la-collocazione-delle-richieste-e-la-media-di-dieci-voti-standard-con-il-modo-base-come-ripiego.md),
spiegazione in [COLLOCAZIONE-DELLE-RICHIESTE-PERCHE](COLLOCAZIONE-DELLE-RICHIESTE-PERCHE.md)).
Ogni nodo ha il campo `Milestone:` (`v1.1.0`…`v1.5.0`, `continuo` o
`da-collocare`) e la prontezza di una milestone si calcola dai nodi più i
criteri di uscita, non dai contatori di GitHub
([ADR-0177](../../plans/adr/ADR-0177-ogni-nodo-del-piano-dichiara-la-sua-milestone.md)).
Un nodo non sta su una release precedente a quella di una sua dipendenza
aperta, e `--check` boccia il piano se succede
([ADR-0205](../../plans/adr/ADR-0205-le-milestone-non-vanno-in-stallo.md),
proposta).
La sveglia del coordinatore chiude un'azione con la prova dell'effetto:
`--eseguite CHIAVE=PROVA` rifiuta una chiave senza prova (`msg:`, `stato:`,
`pr:`, `nodo:`, `visto:` o `salto:`), e il giro dopo verifica che l'effetto ci
sia ([ADR-0178](../../plans/adr/ADR-0178-la-sveglia-chiude-con-la-prova-dell-effetto.md)).
Il riallineo del README del piano cede il posto alla coda dei merge: con una PR
non bozza e auto-merge acceso fuori da `piano/readme` il job non apre niente, e
`piano-readme-cede.yml` spegne l'auto-merge del riallineo se una PR vi entra
dopo ([ADR-0183](../../plans/adr/ADR-0183-il-riallineo-del-readme-cede-alla-coda.md)).

Al 20/12 gli ADR 0175, 0178, 0180 e 0183 sono ancora «proposta» e girano nel canale
unstable (ADR-0099); gli ADR 0177 e 0179 sono accettati.

```mermaid
flowchart TD
    RICH["richiesta nuova<br/>(thread, PR, messaggio)"] --> COL["piano_ripresa.py --colloca<br/>media di 10 voti, o modo base"]
    COL --> SOGLIA{"fiducia sopra la soglia<br/>del suo modo?"}
    SOGLIA -- no --> CARD["card a Jfs<br/>con l'ondata consigliata"]
    SOGLIA -- sì --> NODO["nodo R-nnn sotto l'ondata<br/>con Milestone: (ADR-0177)"]
    CARD --> NODO
    NODO --> MIL["--milestone<br/>nodi fatti + criteri di uscita"]
    NODO --> PR["PR con «Nodo: R-nnn»<br/>hook sul push, --diff-nodo in CI"]
    PR --> MERGE["coda dei merge<br/>auto-merge, uno alla volta"]
    MERGE --> RDM{"PR non bozza fuori da piano/readme<br/>con auto-merge acceso? (ADR-0183)"}
    RDM -- sì --> ATT["il riallineo del README aspetta<br/>piano-readme-cede.yml lo spegne"]
    RDM -- no --> RAL["riallineo del README<br/>piano/readme"]
    MERGE --> SV["sveglia del coordinatore<br/>propone le azioni"]
    SV --> PROVA["--eseguite CHIAVE=PROVA<br/>msg, stato, pr, nodo, visto, salto"]
    PROVA --> GIRO["il giro dopo cerca l'effetto<br/>(ADR-0178)"]
    GIRO -- "effetto assente" --> SV
```

## 15. Le decisioni del DM

```mermaid
flowchart LR
    Q["Domanda nata dal lavoro<br/>piano, giro, misura"] --> T["Tabella decisioni-dm<br/>nel piano, con la proposta"]
    T --> DM(["👤 DM risponde"])
    DM --> E["Riga decisa: ~~Dn~~ ✅<br/>con le sue parole fra « »"]
    E --> ECO["Eco: decise, aperte,<br/>cambiate, dedotto da me"]
    E -->|"decisioni_dm.py --emit"| ST["STATO-E-ORDINE §4"]
    E -->|"se è strutturale"| ADR["ADR: contesto, alternative,<br/>decisione, conseguenze, da rivedere se"]
    E -->|"nel master"| CAN["CANONE — DM data"]
    ADR -->|"validate_docs"| IDX["docs/INDEX.md"]
```

Le decisioni stanno nei piani perché `decisioni_dm.py` legge solo quelle; un
ADR si scrive quando la decisione cambia la struttura. I numeri degli ADR si
prenotano in `plans/adr-prenotati.json`.

## 16. La piattaforma e i suoi tre canali

Ogni componente di terzi (Python, librerie, binari, strumenti, azioni CI) sta
in un canale, come i pacchetti in Debian
([ADR-0099](../../plans/adr/ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md)).

```mermaid
stateDiagram-v2
    [*] --> unstable: si prova a mano<br/>in un ramo o in plans/esperimenti
    unstable --> testing: licenza libera, misura prima e dopo,<br/>guadagno nominato, ok del DM
    testing --> stable: 14 giorni e 10 run su main,<br/>zero falsi allarmi, tempo ≤ +5%, ok del DM
    stable --> testing: boccia a torto o rompe,<br/>si scende il giorno stesso
    testing --> unstable: la misura non regge
    stable --> oldstable: Debian sale di versione
    oldstable --> [*]: dopo tre mesi
```

| Componente | Canale al 2026-12-03, con le promozioni del 2026-12-23 |
|---|---|
| Python 3.13 (Debian 13), pytest, pip-audit, Dependabot, typst e pdfimpose da PyPI (ADR-0116); ruff, uv e il job dei convertitori dal 2026-11-08 (#353, misure in `plans/esperimenti/promozioni-2026-11-08/`); dal 2026-11-25 pytest-xdist nel passo pytest del job principale e i cancelli delle marche sulle righe cambiate (`controlla_marche.py`, ADR-0109), della scheda in `validate_skills` (ADR-0114), dei numeri (`--cancello-numeri`, ADR-0118), dei 14 conti PF1e ora `fatti` (ADR-0119) e della *d* eufonica (ADR-0120), scelta del DM D8 (misure in `plans/esperimenti/promozioni-2026-11-25/`); dal 2026-12-03 shapely e il passo delle piante delle città (ADR-0102, misure in `plans/esperimenti/promozioni-2026-11-27/`) | stable |
| riscontro SRD (ADR-0103) dal 2026-12-02; dal 2026-12-23, con l'ok di Jfs: pedine delle mappe contro le schede, varianti di stampa, verificatori delle regole sulle schede (ADR-0124), indice dei prompt media (ADR-0172), misure dei componenti (ADR-0155), rimandi per sezione (ADR-0148), `shellcheck` sugli `.sh`, misura dei plugin 3.5 e PF1e (ADR-0121). Il ruleset di `main` richiede solo quattro job: i controlli di «Misure di stampa dei booklet» e di «Verificatori delle regole sulle schede» diventano rossi senza fermare il merge | stable |
| workflow Release, il job della suite su Python 3.14 e i convertitori su 3.14 (non bloccanti) | testing |
| spaCy, Stanza, LLM locale, mypy, sentence-transformers (`misura_ripetizioni_frasi`), transformers con un NLI multilingue (`misura_fedelta_nli`), tutti solo in locale | unstable |
| NLI per le contraddizioni fra file, varianti dei nomi, numeri incrociati (provati due volte per ADR-0108) | non adottati: nessun guadagno misurato |

## 17. Il rilascio

Rilasciare è unire una PR
([ADR-0100](../../plans/adr/ADR-0100-il-rilascio-e-una-pr.md), guida in
[RILASCIO](../how-to/RILASCIO.md)).

```mermaid
sequenceDiagram
    autonumber
    actor DM
    participant PR as PR di rilascio
    participant MAIN as main
    participant REL as release.yml
    participant PLAN as release_plan.py
    participant CI as ci.yml
    participant SIG as Sigstore
    participant GHR as GitHub Release

    DM->>PR: CHANGELOG ## [X.Y.Z] e __version__
    DM->>MAIN: unisci
    MAIN->>REL: push che tocca CHANGELOG.md
    REL->>PLAN: quale versione, quale commit?
    PLAN-->>REL: vX.Y.Z sul commit della PR,<br/>o la testa se le skill non sono cambiate
    REL->>REL: il commit è nella storia di main?
    REL->>CI: tutta la CI su quel commit
    CI-->>REL: verde
    REL->>REL: build-skills, tar riproducibile, SHA256SUMS
    REL->>SIG: attestazione di provenienza
    REL->>GHR: tag vX.Y.Z, archivio, note dal CHANGELOG
    note over REL,GHR: a ogni push che tocca il CHANGELOG<br/>le note pubblicate si riallineano
```

Il tag non parte con i fatti del README sbagliati
([ADR-0176](../../plans/adr/ADR-0176-la-release-non-si-tagga-con-i-fatti-del-readme-sbagliati.md)):
`validate_docs.py --readme-fatti` confronta con il disco i diagrammi che README
e `docs/INDEX.md` dichiarano (i blocchi mermaid di questo file) e le skill del
README, in cifre o in lettere, e gira nel controllo predefinito e quindi nel
rilascio, che riesegue `ci.yml` sul commit da taggare. Il passo «revisione
della documentazione» di [RILASCIO](../how-to/RILASCIO.md) aggiunge
`--readme-adr`, `documentazione_allineata.py --debito --check` e la lettura a
mano di README, indice, diagrammi, roadmap e milestone, con la misura prima e
dopo nella voce MS.

A ogni release stable il workflow `.github/workflows/distribuzione.yml` apre
una PR su EarlRagnar78/Rumblingstone, con auto-merge in squash, che porta
l'albero del tag sopra il `main` di quel repository: un fast-forward, in un
senso solo. Alla prima PR misura la divergenza e rifiuta di partire se
l'albero contiene dati personali; lo stato precedente dell'altro repository
resta nel ramo `archivio/pre-allineamento`. Gira nel canale unstable e con
permessi minimi, e `PIANO_OFF` lo ferma (ADR-0162).

## 18. Il flusso della qualità: mappe, moduli, regole, stampa

Gli strumenti che misurano la qualità sono nati uno per volta, ognuno con il
suo ADR. Qui stanno in un flusso solo, descritto come si descrive un servizio
di revisione del codice (Sourcery e simili): prima chi lo usa e per che cosa,
poi i componenti, poi i dati che passano fra loro. Tutti rispondono alla
stessa domanda, «questo master si può giocare così com'è scritto?», guardando
quattro cose diverse: la mappa, il testo, la regola e la pagina stampata che
il DM ha davanti al tavolo.

### Casi d'uso

| Attore | Obiettivo | Comando | Uscita | Canale |
|---|---|---|---|---|
| CI, a ogni PR | una mappa non mente (intestazione, griglia, legenda) | `python3 scripts/validate_maps.py` | errori, exit 1 | bloccante |
| CI, a ogni PR | il corpus delle mappe misurato sullo standard | `python3 scripts/qualita_mappe.py --solo-errori` | rilievi E e A, voto 0-100 | rapporto non bloccante |
| chi rifà una mappa | sapere se il rifacimento ha cambiato la tattica | `python3 scripts/qualita_mappe.py --json OUT --profonde` | metriche senza soglia (space syntax, `qualita_mappe_profonde`) | a mano |
| chi rifà una mappa | quanto è cambiata e se il voto è salito per quello | `python3 scripts/confronta_mappe.py --versioni A=REF C=HEAD --base C --out DIR FILE.md` | `confronto.json`, SVG affiancati | a mano |
| chi scrive un master | i congegni di mestiere e i box al metro dei banchi | `python3 scripts/misura_craft.py --box` | conteggi per arco, box fuori soglia | a mano |
| chi riscrive la prosa | il riscritto migliora, o va al cieco del DM | `python3 scripts/ciclo_prosa.py misura …` | verdetto misurato; il registro | `registro --check` bloccante |
| CI, a ogni PR | si gioca? volo, rumore, TS, soglie del boss | `python3 scripts/domande_developer.py --check` | rilievi con la ragione delle deroghe | bloccante |
| agenti del giro (ADR-0095) | una lettura a freddo, una scena alla volta | `python3 scripts/lettura_a_scene.py servi …` | rapporti di lettore, playtester, developer, DM | a mano, agenti |
| CI, a ogni PR | nessuna lettura scaduta, nessun 🔴 senza stato | `python3 scripts/registro_letture.py --check` | registro delle letture | bloccante (avviso finché vuoto) |
| chi fa il triage | una regola «a memoria» del giro è davvero nell'SRD | `python3 scripts/riscontro_srd.py riscontra FILE.yaml` | concorda, discorda, non trovata, con la citazione | stable (job `riscontro-srd`, bloccante dal 2026-12-02) |
| CI, a ogni PR | i conti degli statblocchi, anche dei boss recintati di ADR-0091 | `python3 scripts/conformita_statblocchi.py --master` | pf, CA, CD, scurovisione che non tornano | cricchetto nei test (ADR-0108) |
| CI, a ogni PR | le schede dei moduli PF1e con le regole del PRD: BAB, TS, BMC, DMC, contatto, sensi, incantesimi, incanalare (ADR-0119) | `python3 scripts/conformita_statblocchi.py --cancello-moduli` | ✗ sui conti `fatti`, ⚠ su un conto `in_prova` (oggi nessuno); `--severo` fa bloccare anche quelli | bloccante: i 14 conti sono `fatti` dal 2026-11-25 |
| CI, a ogni PR | la *d* eufonica fuori norma nei testi di contenuto (ADR-0120) | `python3 scripts/validate_lingua.py` | ✗ con file, riga e forma corretta | bloccante dal 2026-11-25, nel passo della lingua |
| chi prepara la serata | al tavolo chi si incontra ha tutto nel capitolo | `python3 scripts/misura_standard_tavolo.py` | sei elementi per capitolo e persona, mappe, note di lavoro in stampa | indicatore; cricchetto sulle note |
| chi prepara la serata | quante pagine sfoglia il DM per i numeri | `python3 scripts/misura_distanza_pagine.py PDF` | mediana delle distanze per persona | indicatore, a mano |
| CI, a ogni PR | il volume ha la struttura degli AP: introduzioni, chiavi d'area, mappe vicine, appendici, ritratti (ADR-0122) | `python3 scripts/misura_distanza_pagine.py --volume --tutti --check` | ✗ per booklet e misura sotto la soglia dei riferimenti | testing, non bloccante (job `stampa-misurata`) |
| CI, a ogni PR | il volume regge la prestampa | `python3 scripts/misura_stampa.py --tutti --check` | corpo, gabbia, dpi, riquadri spezzati | job `stampa-misurata`, tetti |
| CI, a ogni PR | ogni script e ogni test del repo gira davvero in CI, non solo è nominato (ADR-0171) | `python3 scripts/copertura_ci.py --check`, `--sintassi-sh` | ✗ con il percorso di ogni file fuori da CI (livello X); un `.sh` con la sintassi rotta | testing, non bloccante fino al 2026-12-19 (job `copertura-script`); gli `.sh` partono nel test con i comandi finti (livello T) e `--sintassi-sh` ne prova la sintassi |
| CI, a ogni PR | un box non dice al gruppo cosa capisce o sa («capite che…») | `python3 scripts/misura_box_telecomando.py --check` | colpi fuori da `ACCETTATI` | cancello nei test (`test_misure_rigorose`) |
| chi riscrive la prosa | un'immagine già usata in un altro box, anche con altre parole | `python3 scripts/misura_ripetizioni_frasi.py --check` | coppie sopra 0,80 (embedding MiniLM) fuori da `plans/scrittura/ripetizioni-accettate.json` | cancello locale |
| chi riscrive la prosa | il riscritto non contraddice l'originale | `python3 scripts/misura_fedelta_nli.py --ripara ORIGINALE RISCRITTO`, e da sé in `ciclo_prosa revisione` e `misura` | la riga che contraddice torna com'era | correzione automatica, solo in locale |
| chi scrive con una skill | il lavoro passa i cancelli che la skill dichiara | sezione «Cancelli deterministici» del `SKILL.md` | i comandi da far girare | `test_cancelli_delle_skill` |
| il DM | decidere le discordanze e i rilievi aperti | tabella `decisioni-dm` del piano | `[CANONE — DM data]` nel master | decisione umana |

### Il flusso

```mermaid
flowchart LR
    subgraph IN["Ingresso"]
        MAP["Griglie emoji<br/>nei master"]
        TXT["Master DEF<br/>prosa e statblocchi"]
        FONTI[("SRD 3.5 e PRD PF1e<br/>cache fuori dal repo,<br/>sha256 fissati")]
    end
    subgraph MAPPE["Mappe (ADR-0098)"]
        VM["validate_maps"] --> QM["qualita_mappe<br/>voto 0-100"]
        QM --> QP["qualita_mappe_profonde<br/>senza soglia"]
        QM --> CM["confronta_mappe<br/>versione contro versione"]
    end
    subgraph MODULI["Moduli (ADR-0095)"]
        MC["misura_craft"] --> CP["ciclo_prosa"]
        BT["misura_box_telecomando<br/>misura_ripetizioni_frasi"] --> CP
        FN["misura_fedelta_nli<br/>ripara"] --> CP
        DD["domande_developer"]
        GF["giro a freddo<br/>lettura_a_scene"] --> RL["registro_letture"]
    end
    subgraph REGOLE["Regole (ADR-0103, ADR-0108, ADR-0119)"]
        RS["riscontro_srd"]
        CS["conformita_statblocchi<br/>--master"]
        CM2["conformita_statblocchi<br/>--cancello-moduli<br/>regole PF1e dal PRD"]
        FONTI --> CM2
    end
    subgraph STAMPA["Stampa (ADR-0105…0108, ADR-0122)"]
        ST["misura_standard_tavolo"]
        DP["misura_distanza_pagine<br/>e --volume S1-S5"]
        MP["misura_stampa"]
    end
    MAP --> VM
    TXT --> MC
    TXT --> BT
    TXT --> DD
    TXT --> GF
    TXT --> RS
    TXT --> CS
    TXT -->|"booklet"| ST
    TXT -->|"PDF"| DP
    TXT -->|"PDF"| MP
    FONTI --> RS
    GF -->|"rilievi «a memoria»"| RS
    CM & QP & CP & DD & RL & RS & CS & ST & DP & MP --> TRI{"Triage"}
    TRI -->|"il testo lo risolve"| FIX["correzione<br/>nel master"]
    TRI -->|"è una scelta"| DM(["👤 DM decide"])
    DM --> FIX
    FIX -->|"si rimisura"| TXT
```

Il giro a freddo trova i rilievi; la misura dice se sono veri; il triage li
smista. La freccia dal giro al riscontro è il passo nuovo: un rilievo che un
lettore ha controllato a memoria diventa una voce del file dei riscontri e
arriva al triage con la citazione dell'SRD, non con un ricordo.

La stampa è il ramo più recente. Nasce dalla serata del 2026-11-02, quando i
validatori erano verdi e il DM ha dovuto cercare Zog'tar in tre punti del
booklet. Le sue misure leggono quello che va davvero in stampa, e le
correzioni che trovano nei master vanno al DM come proposte: i tetti scendono
a mano quando lui le applica, perché sono canone. Con la PR #308 il DM le ha
applicate ad ARC-07 e il cricchetto dei conti è a zero.

Tre controlli della prosa sono stati scartati alla prima prova e sono entrati
dopo una configurazione più rigorosa (ricerca sui guardrail, §8 e §9; PR #308
e #309). `misura_box_telecomando --check` è un cancello che gira nei test.
`misura_ripetizioni_frasi --check` è un cancello locale, con l'elenco delle
ripetizioni volute. `misura_fedelta_nli` corregge da sé: dentro `ciclo_prosa`
la riga del riscritto che contraddice l'originale torna com'era (F1 0,83 sulle
26 coppie etichettate dal DM, contro 0,62 dei soli numeri). Gli ultimi due
vogliono `sentence-transformers` e `transformers`, quindi girano solo in
locale. Il giudice della prosa resta il cieco del DM.

### Componenti e dati

```mermaid
flowchart TB
    subgraph COMP["Componenti"]
        direction LR
        C1["validate_maps · qualita_mappe<br/>confronta_mappe"]
        C2["misura_craft · ciclo_prosa<br/>domande_developer"]
        C3["lettura_a_scene<br/>registro_letture"]
        C4["riscontro_srd"]
    end
    subgraph DATI["Dati"]
        direction LR
        D1[/"scripts/legend.json<br/>standard-qualita-mappe.md"/]
        D2[/"CONGELATI.json<br/>domande-developer.json"/]
        D3[/"registro delle letture<br/>rapporti in plans/esperimenti"/]
        D4[/"riscontri-*.yaml<br/>regex, confronto, scala"/]
        D5[("~/.cache/rumblingstone/srd<br/>OGL 1.0a")]
    end
    subgraph OUT["Uscite"]
        direction LR
        O1["voto, metriche JSON, SVG"]
        O2["verdetti, rilievi con deroga"]
        O3["rilievi 🔴 🟠 con stato"]
        O4["tabella con citazioni,<br/>riepilogo del run CI"]
    end
    D1 --> C1 --> O1
    D2 --> C2 --> O2
    D3 --> C3 --> O3
    D4 --> C4
    D5 --> C4 --> O4
```

Il riscontro è l'unico di questi strumenti che legge un testo esterno al
repo. Lo legge da una cache con commit e sha256 fissati nel codice, e la
rete che manca la dice con l'exit 3. Il primo uso, su DEF-1 e DEF-2 di
ARC-08, è in
[RISCONTRO-ARC08](../../plans/esperimenti/ricerca-rete-2026-10-23/RISCONTRO-ARC08.md).

## 19. Il motore delle regole e i sistemi di gioco

Fino al 2026-11-07 le regole 3.5 erano costanti negli script: 31 script su
202 dipendevano dal sistema, con tre modi diversi di riconoscerlo. Oggi il
nucleo non conosce nessun gioco. Tutto quello che è regola sta in
`sistemi/<id>/` come dato, formula o funzione registrata, e uno strumento lo
riceve per il sistema del file su cui lavora
([ADR-0111](../../plans/adr/ADR-0111-il-sistema-di-gioco-e-un-plugin-di-dati.md),
[ADR-0112](../../plans/adr/ADR-0112-il-motore-e-agnostico-e-le-regole-d20-sono-dati-e-formule.md),
tutte e due accettate). Il modello è quello di PCGen e Foundry VTT: un
microkernel guidato dai dati.

```mermaid
flowchart LR
    subgraph CFG["Configurazione"]
        STOML["sistemi.toml<br/>predefinito, attivi, rinforzo,<br/>[moduli] cartella → sistema,<br/>[ambientazioni], [opzioni.pf1e]"]
        CAT["sistemi/catalogo.toml<br/>23 capacità"]
    end
    subgraph PLUG["Plugin in sistemi/"]
        D20["d20 · famiglia<br/>formule, statblocco, stampa,<br/>termini vietati; codice: potenze"]
        D35["dnd35 · sistema<br/>creature, talenti, PE, incontri,<br/>incantesimi, fonti SRD"]
        PF["pf1e · sistema<br/>classi, creature, talenti, PE, tesoro,<br/>conformità PRD; codice: somma_px"]
        D35 -->|"eredita, con motivo"| D20
        PF -->|"eredita, con motivo"| D20
    end
    subgraph CORE["Nucleo: scripts/dmcore/"]
        SIS["sistemi.py<br/>sistema_di · capacita · dati<br/>regole · modulo · regole_diverse"]
        FOR["formule.py<br/>simpleeval ristretto<br/>(_vendor/)"]
    end
    subgraph TOOLS["Strumenti"]
        MAN["tools.manifest.json<br/>sistema.capacita di ogni tool"]
        T["genera_creatura · conformita_statblocchi<br/>suggest_encounter · suggest_loot<br/>update_xp · derive_statblocks · …"]
    end
    STOML --> SIS
    CAT --> SIS
    PLUG --> SIS
    SIS --> FOR
    T -->|"regole(sistema_di(file))"| SIS
    MAN --> GATE{"sistemi.py --check<br/>in CI"}
    CFG --> GATE
    PLUG --> GATE
    GATE -. "dm.py sistemi" .- DMS(["DM o agente"])
```

Un plugin dichiara ogni capacità del catalogo in uno di quattro modi: `dati`
(i file TOML che la coprono), `codice` (ancora cablata, con il lotto che la
migra), `eredita` (da un altro plugin, con il motivo) o `non_supportato` (con
il motivo). Non c'è eredità implicita: una capacità che un plugin attivo non
dichiara è un buco, e il cancello lo dice. Il cancello controlla anche che
ogni formula usi solo nomi dichiarati, che ogni funzione registrata in
`[moduli]` si carichi solo da `sistemi/<id>/codice/`, e che la riga
«**Sistema:**» di un modulo dica lo stesso sistema di `sistemi.toml`.

Cosa succede quando uno strumento lavora su un file di un modulo PF1e:

```mermaid
sequenceDiagram
    autonumber
    participant T as strumento
    participant S as dmcore.sistemi
    participant P as plugin pf1e
    participant F as famiglia d20
    T->>S: sistema_di("10-stand-alone/Il-Drappo-di-Tarsilia/…")
    S-->>T: "pf1e" (il percorso più lungo in [moduli])
    T->>S: regole_diverse("pf1e", strumento)
    alt lo strumento è scritto sulle tabelle 3.5 e pf1e legge altri dati
        S-->>T: le capacità diverse
        T-->>T: salta il file e dice quali regole mancano
    else stessi dati o strumento che legge il sistema
        T->>S: regole("pf1e").dati("creature.conformita")
        S->>P: [capacita] creature.conformita
        P-->>S: dati = conformita.toml, conformita_prd.toml
        T->>S: regole("pf1e").dati("formule.regole")
        S->>P: [capacita] formule.regole
        P-->>S: eredita = "d20"
        S->>F: [capacita] formule.regole
        F-->>S: dati = formule.toml
        T->>S: modulo("pf1e", "somma_px")
        S->>P: [moduli] somma_px = "incontri:somma_px"
        S-->>T: la funzione, caricata con importlib<br/>solo da sistemi/pf1e/codice/
    end
```

Nessun modulo del nucleo legge un sistema all'import: lo sceglie il
chiamante, dal file. I nomi di sempre (`T.TIPI`, `I.LISTE`, …) restano come
involucro del sistema predefinito e danno i valori di prima. Ogni lotto della
migrazione è passato dal banco d'invarianza: le 12 impronte dei moduli 3.5
sono rimaste identiche byte per byte.

| Pezzo | Dove | Stato su main al 2026-11-12 (c2cc7756) |
|---|---|---|
| Configurazione e caricatore unico | `sistemi.toml`, `scripts/dmcore/sistemi.py` | fatto (L0-L8 di PIANO-SISTEMI-DI-GIOCO-PLUGIN) |
| Fonti delle regole come dati | `sistemi/<id>/dati/fonti.toml`, letto da `riscontro_srd.py` | fatto (F1) |
| Contesto esplicito, niente letture all'import | `regole(id)`, `regole_di(file)` | fatto (F2) |
| Formule come espressioni | `sistemi/d20/dati/formule.toml`, `dmcore/formule.py` | fatto per sei formule (F3); il BAB per frazione resta in Python |
| Strumenti per sistema del file | `regole_diverse`, capacità `creature.conformita` | fatto (F4) |
| Funzioni registrate nel plugin | `[moduli]`, `sistemi/<id>/codice/` | fatto (F5): «potenze» e «somma_px» |
| Schema JSON per ogni file di dati (ADR-0112 §3) | — | **non ancora nel codice**: `sistemi.py --check` controlla la struttura del plugin, non i campi dei file di dati |
| Regole complete delle creature (lotti 1-5, #369-#375) | capacità `creature.talenti` (`sistemi/<id>/dati/talenti.toml`, regola in `dmcore/talenti.py`; in PF1e anche i requisiti di 18 classi di prestigio in `[requisiti]`); in `creature.toml` le tabelle `[tratti_tipo]` (costrutti e non morti senza Costituzione, melme e parassiti senza Intelligenza) e `[pf_bonus_costrutti]` (pf bonus per taglia) | fatto: tratti dei tipi 45/45 in 3.5 e PF1e, bonus dei costrutti 9/9; li usa `genera_creatura` (e `creature_pf1e` per PF1e) |
| Verifica di una scheda via MCP (ADR-0124, accettata il 2026-12-05) | `scripts/verifica_talenti.py`, `scripts/verifica_scheda.py`, capacità `creature.gradi` e `creature.liste_incantesimi`; talenti e classi dei manuali 3.5 fuori SRD solo con nomi e numeri | fatto: prerequisiti dei talenti nell'ordine SRD d20 → 3.5 → PF1e, gradi, incantesimi per livello, numeri di `conformita_statblocchi` in una chiamata |
| Cumulo dei bonus per tipo (ADR-0126, attuata; lotti 9-12 fatti, residui nei nodi R-218..R-222) | capacità `bonus.cumulo` in `sistemi/d20/dati/bonus.toml`, `dmcore/bonus.py` | lotto 1 di 12 del programma «regole senza omissioni»: `verifica_scheda` giudica TS e attacco senza tolleranza; gli altri lotti cambieranno questa riga |
| Coerenza della storia (ADR-0125, accettata) | `coerenza_campagna.py fatti … --state` contro `campaign/state.yaml` | in testing, solo sui fatti strutturati |
| Prova con un plugin d20 finto e uno non d20 | `scripts/tests/dati/prova-d20-due/`, `prova-mucchio-d10/` | fatto: d20 senza toccare il nucleo; non d20 lavorato per intero da 4 strumenti e in parte da 3 (suggest_encounter, genera_creatura, verifica_scheda), 15 lo rifiutano. Resta una prova, non un sistema supportato |

### 19.1 Una scheda, le capacità `creature.*` e i dati dei manuali

`verifica_scheda.py` non porta con sé nessuna tabella. Legge la scheda, chiede
il sistema del file a `dmcore.sistemi` e interroga le capacità `creature.*` del
plugin; i prerequisiti dei talenti li fa giudicare a `verifica_talenti.py`, che
legge `creature.talenti`. Le voci che la regola non sa decidere escono come
«non verificabili», mai come violazioni.

```mermaid
flowchart LR
    SCH["scheda<br/>Bestiario/…-crN.md"] --> VS["verifica_scheda.py"]
    VS -->|"sistema_di(file)"| SIS["dmcore/sistemi.py"]
    VS --> VT["verifica_talenti.py"]
    VS -->|"giudica i numeri"| CF["conformita_statblocchi.py"]
    SIS --> CAP
    subgraph CAP["Capacità creature.* di sistemi/dnd35/"]
        C1["creature.costruzione<br/>tipi, BAB, taglie, classi dei manuali"]
        C2["creature.gradi<br/>gradi massimi, effetti dei talenti"]
        C3["creature.liste_incantesimi<br/>incantesimi per classe e livello"]
        C4["creature.talenti<br/>prerequisiti, talenti dei manuali"]
        C5["creature.base · incantatori<br/>prestigio · psionici · invocazioni · armi"]
    end
    VT --> C4
    VS --> C1
    VS --> C2
    VS --> C3
    VS --> C5
    CAP --> ESITO{"violazione<br/>o non verificabile"}
    ESITO -->|"riga, regola, fonte"| OUT(["testo, --json o --check"])
```

### 19.2 I dati dei manuali: quattro file, fonti singole o doppie

I manuali 3.5 fuori SRD non entrano come testo: nel repo restano nomi e numeri
(ADR-0124 §8). Quattro file di `sistemi/dnd35/dati/` li portano, e ognuno
dichiara nell'intestazione da quale fonte viene e quale script lo scrive. Dove
le fonti sono due, una voce nel campo `dati` dice `dndtools+pcgen`; dove la
fonte è una sola, dice `dndtools` o `pcgen`, e il riscontro incrociato manca.
Un nome dell'SRD vince sempre sul manuale.

```mermaid
flowchart TB
    subgraph FONTI["Fonti, solo nomi e numeri"]
        DT["srd.dndtools.org"]
        ND["new.dndtools.org"]
        PC["PCGen<br/>BahamutDragon/pcgen"]
    end
    subgraph FILE["sistemi/dnd35/dati/"]
        CM["classi_manuali.toml<br/>660 classi"]
        LM["liste_incantesimi_manuali.toml<br/>liste dei manuali"]
        LD["liste_incantesimi_dndtools.toml<br/>incantesimi che PCGen non ha"]
        CB["creature_base_dndtools.toml<br/>creature che l'SRD non ha"]
    end
    DT -->|"pagine delle classi"| CM
    PC -->|"*classes*.lst"| CM
    PC -->|"*spells*.lst, *class*.lst"| LM
    DT -->|"pagine degli incantesimi"| LD
    DT -->|"mind flayer"| CB
    ND -->|"monsters/nome"| CB
    CM -->|"dndtools+pcgen: diverge<br/>vince il manuale"| CAP2(["creature.costruzione<br/>creature.gradi"])
    LM -->|"vince l'SRD sul livello diverso"| CAP3(["creature.liste_incantesimi"])
    LD -->|"una fonte sola"| CAP3
    CB -->|"una fonte sola, vince l'SRD"| CAP4(["creature.base"])
    NIN["Ninja (R-212)<br/>Lord of Tides (R-213)<br/>FUORI_SITEMAP"] -.->|"pagine fuori elenco"| DT
```

Il Ninja (Complete Adventurer) non è nella sitemap del sito; il Lord of Tides
(Sandstorm) è nell'indice con un collegamento rotto, e la pagina vera ha
un'altra maiuscola. Lo script le scarica da un elenco a parte,
`FUORI_SITEMAP`: sono i due casi dei nodi R-212 e R-213.

### 19.3 Gli estrattori: dal sito al cancello

I file dei manuali non si scrivono a mano. Ogni estrattore ha un `--check` che
esce 1 se il file sul disco non è quello che le fonti darebbero, e la
misura dei plugin gira dopo di loro. Gli script stanno in
`plans/esperimenti/`, in attesa della promozione di ADR-0099.

```mermaid
flowchart LR
    SRC1["srd.dndtools.org<br/>sitemap e pagine"] --> E1["estrai_classi.py<br/>scarica · PAGINE · --pcgen · --check"]
    SRC2["PCGen<br/>clone di pcgen"] --> E1
    SRC2 --> E2["estrai_liste_manuali.py<br/>CLONE · --check"]
    SRC1 --> E3["estrai_liste_dndtools.py<br/>scarica · CARTELLA · --check"]
    SRC3["new.dndtools.org<br/>monsters/"] --> E4["estrai_creature_dndtools.py<br/>R-218"]
    E1 --> T["TOML in sistemi/dnd35/dati/"]
    E2 --> T
    E3 --> T
    E4 --> T
    T --> CAPA["capacità del plugin<br/>sistemi/dnd35/sistema.toml"]
    CAPA --> VS2["verifica_scheda.py"]
    CAPA --> MIS["misura_plugin_regole.py --check"]
    VS2 --> CI(["job verificatori-regole<br/>rosso, non richiesto"])
```

Nei nodi R-212..R-214 questo percorso è stato percorso tre volte: il Ninja e
il Lord of Tides in `classi_manuali.toml`, poi 152 incantesimi che né l'SRD né
PCGen nominano in `liste_incantesimi_dndtools.toml`. Come si ripete lo si legge
nella [guida per aggiungere regole](../how-to/GUIDA-AGGIUNGERE-REGOLE.md).

### 19.4 Il motore ha una porta sola, e le interfacce sono adattatori

Il motore del DM ha una porta sola: l'esecutore del manifest esce da
`mcp_server.py` e va in `dmcore/` (nodo R-235), applica le sei difese già in
vigore (S-1 allowlist, S-2 niente shell, S-3 schema, S-4 percorsi, S-5 sola
lettura, S-6 tempo e taglia) e restituisce una busta JSON con versione. Ogni
interfaccia è un adattatore che chiama la porta e non ha logica propria: la riga
di comando `dm.py`, il server MCP per gli agenti e l'API REST (contratto
OpenAPI 3.1 generato dal registro dei comandi, server a libreria standard su `127.0.0.1` con
token e in sola lettura per difetto); sopra l'API e mai dentro il motore stanno
l'interfaccia locale (pagine htmx, che disegna i moduli dagli schemi del
contratto) e il modulo di Foundry VTT, l'interfaccia principale al tavolo, che
importa le scene dall'esportazione UVTT. Le integrazioni che si accendono e si
spengono (ComfyUI, Homebrewery, Kaggle, Canva, l'esportazione per Foundry) le
dichiara `integrazioni.toml`, nello stesso formato TOML di `sistemi.toml`. Lo
stato è «accettata» e il codice arriva per nodi: oggi esistono la porta in
`dmcore/`, il server MCP, le integrazioni, l'API e l'interfaccia locale con il
menu del motore di regole; il modulo di Foundry (R-240) non c'è ancora
([ADR-0181](../../plans/adr/ADR-0181-il-motore-del-dm-ha-una-porta-e-le-interfacce-sono-adattatori.md)).

```mermaid
flowchart TB
    subgraph ADATT["Adattatori, senza logica propria"]
        CLI["dm.py<br/>riga di comando (ADR-0002)"]
        MCP["server MCP<br/>per gli agenti (ADR-0030)"]
        REST["API REST, contratto OpenAPI 3.1<br/>127.0.0.1 con token, sola lettura (R-237)"]
    end
    subgraph SOPRA["Sopra l'API, mai dentro il motore"]
        LOC["interfaccia locale htmx<br/>ripiego senza Foundry (R-238)"]
        FVTT["modulo Foundry VTT<br/>scene UVTT, handout (principale al tavolo)"]
    end
    REST --> LOC
    REST --> FVTT
    CLI --> PORTA
    MCP --> PORTA
    REST --> PORTA
    PORTA["porta del motore in dmcore/ (R-235)<br/>nome del tool + parametri → busta JSON<br/>difese S-1…S-6"] --> MAN["manifest dei tool<br/>scripts/tools.manifest.json"]
    MAN --> SCR["script e plugin di sistema<br/>sistemi/&lt;id&gt;/"]
    INT["integrazioni.toml (R-236)<br/>ComfyUI, Homebrewery, Kaggle, Canva, Foundry"] -. "accese o spente" .-> PORTA
    SEL["motore: srd35, dnd35, pf1e, rumblingstone (R-239)"] -.-> REST
```

### 19.5 Il libro letto in memoria

`scripts/riscontro_libro.py` confronta le schede con i blocchi delle appendici
di *Red Hand of Doom* (pp. 112-125 stampate) aprendo il PDF in memoria (percorso
in `RHOD_PDF`): non scrive testo del libro su disco e non stampa i numeri, salvo
con `--mostra`, solo in locale. Nel repo resta l'esito, in
`sistemi/dnd35/dati/libro_rhod.toml`: nome del blocco, pagina, ricetta e, per
ogni campo, `torna`, `potenziato` (più livelli o DV del blocco: il numero cambia
per regola) o `scarto` (stessi livelli, numero diverso, da guardare).
`verifica_scheda.py` chiude con quel registro le voci su velocità, dado dei
colpi e grado di sfida; un GS sopra la regola non è un'eccezione solo perché il
libro ha un altro numero ([ADR-0182](../../plans/adr/ADR-0182-il-libro-si-legge-in-memoria-e-nel-repo-resta-l-esito.md)).

Riferimenti: [ADR-0111](../../plans/adr/ADR-0111-il-sistema-di-gioco-e-un-plugin-di-dati.md),
[ADR-0112](../../plans/adr/ADR-0112-il-motore-e-agnostico-e-le-regole-d20-sono-dati-e-formule.md),
[ADR-0124](../../plans/adr/ADR-0124-le-regole-si-verificano-in-python-e-l-llm-riceve-regola-e-controesempio.md),
[ADR-0125](../../plans/adr/ADR-0125-la-coerenza-della-storia-si-verifica-contro-state-yaml-solo-sui-fatti-strutturati.md),
[ADR-0126](../../plans/adr/ADR-0126-una-scheda-si-verifica-senza-omissioni-e-col-motore-dichiarato.md),
[ADR-0181](../../plans/adr/ADR-0181-il-motore-del-dm-ha-una-porta-e-le-interfacce-sono-adattatori.md),
[ADR-0182](../../plans/adr/ADR-0182-il-libro-si-legge-in-memoria-e-nel-repo-resta-l-esito.md),
[GUIDA-SISTEMI-DI-GIOCO](../how-to/GUIDA-SISTEMI-DI-GIOCO.md) (uso),
[RIFERIMENTO-PLUGIN-DI-SISTEMA](../reference/RIFERIMENTO-PLUGIN-DI-SISTEMA.md) (chi scrive un plugin).

## 20. Da dove viene un fatto, un termine, un numero

Tre cancelli rispondono alla stessa domanda: chi ha deciso questa cosa, e si
può rifare? Un fatto della storia ha una marca. Un termine di regola ha una
riga in una tabella con la fonte. Un numero di combattimento si ricostruisce
dalla scheda con la regola del suo sistema.

```mermaid
flowchart TB
    subgraph FATTI["Fatti (ADR-0109)"]
        INF["[INFERRED — domanda; base: …]<br/>scritto da un agente"]
        CAN["[CANONE — DM data, codice]<br/>deciso dal DM"]
        GEN["[GENERATO]<br/>uscito da uno script"]
        INF -->|"il DM decide"| CAN
        CM{"controlla_marche.py<br/>righe cambiate della PR"}
        INF --> CM
    end
    subgraph TERMINI["Termini (ADR-0110)"]
        LT[/"lessico_it_35.tsv · lessico_it_pf1.tsv<br/>italiano → SRD 3.5 / PRD, con fonte"/]
        LR{"lessico_regole.py controlla<br/>talenti: 0 sconosciuti"}
        LT --> LR
    end
    subgraph NUMERI["Numeri (ADR-0118, ADR-0119)"]
        SCH["scheda: DV, caratteristiche,<br/>talenti, armi, armatura"]
        PLG[("plugin del sistema<br/>conformita.toml,<br/>conformita_prd.toml, formule")]
        CN{"conformita_statblocchi<br/>--cancello-numeri<br/>--cancello-moduli"}
        BL[/"docs/audit/numeri-baseline.json<br/>cricchetto"/]
        SCH --> CN
        PLG --> CN
        BL --> CN
    end
    subgraph TAB["Tabelle dei plugin (ADR-0121)"]
        MPR{"misura_plugin_regole.py --check<br/>riga per riga, esce 1 sotto il 100%"}
        SRD[("SRD 3.5 e PRD PF1e<br/>in cache, sha256 fissati")]
        SRD --> MPR
        PLG --> MPR
    end
    TESTO["master, Bestiario,<br/>stand alone, booklet"] --> CM & LR & CN
    CM & LR & CN & MPR --> ESITO{"torna?"}
    ESITO -->|"no, ed è un errore"| FIX["si corregge,<br/>prima e dopo misurati"]
    ESITO -->|"no, ed è una scelta"| DM(["👤 DM, con una card"])
    DM --> CAN
```

- **Fatti.** La grammatica è una sola, in [GUIDA-MARCATURE](../reference/GUIDA-MARCATURE.md):
  un INFERRED porta la domanda e la base, un CANONE la data e il codice della
  decisione. `controlla_marche.py` guarda solo le righe cambiate da una PR e
  in CI blocca dal 2026-11-25.
- **Termini.** Ogni nome italiano di una regola ha una riga nelle tabelle di
  `scripts/` con la sua fonte; sui talenti il cancello è a 0 sconosciuti, su
  incantesimi, abilità e oggetti per ora solo il conto (job `lessico-regole`).
- **Numeri.** Un numero entra solo se la regola lo ricostruisce, e fra quelli
  che si ricostruiscono vince il più forte. Il cancello dei numeri rifà pf,
  CA, TS, BAB, lotta o BMC, attacco, iniziativa, CD e l'AU delle unità sul
  Bestiario, i master, i recinti e gli stand alone, contro un cricchetto.
  Le schede PF1e si contano con le regole che `estrai_prd_pf1e.py` genera dal
  PRD; i 14 conti nuovi sono partiti `in_prova` e sono `fatti`, quindi
  bloccanti, dal 2026-11-25.
- **Tabelle.** Le tabelle dei plugin si misurano contro la fonte e non contro
  la loro dichiarazione: al 2026-11-10, dopo i lotti delle regole complete, dnd35
  ha 790 righe giuste su 791 verificabili e pf1e 217 su 217. Una divergenza voluta dal DM (il livello
  d'incantatore −3 di ranger e paladino anche in 3.5) sta nei dati con la
  fonte.

Riferimenti: [ADR-0109](../../plans/adr/ADR-0109-una-marcatura-sola-e-il-dm-decide-il-canone.md),
[ADR-0110](../../plans/adr/ADR-0110-i-termini-ufficiali-hanno-una-tabella-e-un-cancello.md),
[ADR-0118](../../plans/adr/ADR-0118-un-numero-entra-solo-se-la-regola-lo-calcola.md),
[ADR-0119](../../plans/adr/ADR-0119-le-regole-pf1e-del-cancello-vengono-dal-prd.md),
[ADR-0121](../../plans/adr/ADR-0121-un-plugin-di-regole-si-misura-contro-la-fonte.md).

## 21. Dove sta cosa

| Cerco… | Dove |
|---|---|
| lo stato della campagna giocata | `campaign/state.md` sul ramo di gruppo |
| un master di un arco | `0N_…/ARC0N-DEF-*.md` |
| una creatura | `Bestiario/`, catalogo `scripts/monster_catalog.yaml` |
| come si usa uno script | [`docs/tools/README.md`](../tools/README.md), `python3 scripts/<script>.py --help` |
| se una regola del master è nell'SRD | `python3 scripts/riscontro_srd.py regola NOME` o `riscontra FILE.yaml` (ADR-0103) |
| la mappa che va in un booklet | `rendered-stampa-pianta/` accanto al master (ADR-0106) |
| perché un capitolo stampato ha schede che il master non ha lì | `scripts/dmcore/chi_si_incontra.py`, chiave `chi_si_incontra` del manifest (ADR-0107) |
| il sistema di gioco di un file, e cosa sa fare ogni strumento con ogni sistema | `python3 scripts/dm.py sistemi --di FILE`, `python3 scripts/dm.py sistemi` (ADR-0111) |
| le regole di un sistema | `sistemi/<id>/sistema.toml` e `sistemi/<id>/dati/` (ADR-0112) |
| se un numero di una scheda si ricostruisce | `python3 scripts/conformita_statblocchi.py --cancello-numeri` (ADR-0118) |
| il nome ufficiale di una regola | `scripts/lessico_it_35.tsv`, `scripts/lessico_it_pf1.tsv`, `python3 scripts/lessico_regole.py` (ADR-0110) |
| come si marca chi ha deciso un fatto | [`reference/GUIDA-MARCATURE.md`](../reference/GUIDA-MARCATURE.md) (ADR-0109) |
| i comandi che verificano una skill | la sezione «Cancelli deterministici» del suo `SKILL.md` (ADR-0108) |
| se una scheda del Bestiario torna col blocco del libro | `python3 scripts/riscontro_libro.py` (ADR-0182) |
| come si colloca una richiesta nel piano | `python3 scripts/piano_ripresa.py --colloca "testo"` (ADR-0180) |
| la milestone di un nodo e quanto è pronta | campo `Milestone:` del nodo, `piano_ripresa.py --milestone` (ADR-0177) |
| i tetti delle misure di stampa | `docs/audit/stampa-booklet.json`, `docs/audit/statblocchi-booklet.json` |
| perché una cosa è fatta così | [`plans/adr/`](../../plans/adr/), indice in [`docs/INDEX.md`](../INDEX.md) §4 |
| cosa resta da fare | [`plans/INDEX.md`](../../plans/INDEX.md), [`plans/STATO-E-ORDINE-DEI-PIANI.md`](../../plans/STATO-E-ORDINE-DEI-PIANI.md) |
| il lavoro in sviluppo che non è ancora su `main` | [`plans/LAVORO-IN-CORSO.md`](../../plans/LAVORO-IN-CORSO.md), guida in [`how-to/GUIDA-LAVORO-IN-CORSO.md`](../how-to/GUIDA-LAVORO-IN-CORSO.md) (ADR-0157) |
| cosa è cambiato fra due versioni | [`CHANGELOG.md`](../../CHANGELOG.md) |
| una guida, un riferimento, una spiegazione | `docs/how-to/`, `docs/reference/`, `docs/explanation/`, `docs/tutorials/`, indice in [`docs/INDEX.md`](../INDEX.md) §3 (Diátaxis, ADR-0123) |
| come si prepara una macchina | [`tutorials/GUIDA-SETUP-MACCHINA.md`](../tutorials/GUIDA-SETUP-MACCHINA.md) |
| le regole per gli agenti | [`AGENTS.md`](../../AGENTS.md), [`skills/ORCHESTRAZIONE.md`](../../skills/ORCHESTRAZIONE.md) |
| quale agente per un lavoro, e gli hook che lo accompagnano | [`AGENTS.md`](../../AGENTS.md) «Gli agenti di `.claude/agents/`», [`how-to/GUIDA-CONFIGURAZIONE-CLAUDE.md`](../how-to/GUIDA-CONFIGURAZIONE-CLAUDE.md), §14.1 qui sopra (ADR-0146, ADR-0153) |
