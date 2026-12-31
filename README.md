<div align="center">

# ⚒️ RumblingStone

**Una campagna di D&D 3.5 nei Forgotten Realms, con gli strumenti che la
preparano, la controllano e la stampano.**

*Red Hand of Doom* portata nella Valle di Cannath (l'Elsir Vale adattata,
Faerûn, 1372 DR), per un tavolo adulto di PG al 13° livello.

[![CI](https://github.com/gsamuele78/RumblingStone/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/gsamuele78/RumblingStone/actions/workflows/ci.yml)
[![Release](https://github.com/gsamuele78/RumblingStone/actions/workflows/release.yml/badge.svg)](https://github.com/gsamuele78/RumblingStone/actions/workflows/release.yml)
[![Ultimo rilascio](https://img.shields.io/github/v/release/gsamuele78/RumblingStone?label=rilascio&sort=semver)](https://github.com/gsamuele78/RumblingStone/releases)
[![Testo: CC BY-NC-SA 4.0](https://img.shields.io/badge/testo-CC%20BY--NC--SA%204.0-lightgrey)](LICENSE)

[Architettura](docs/explanation/ARCHITETTURA.md) ·
[Indice dei documenti](docs/INDEX.md) ·
[Playbook del DM](campaign/DM-CAMPAIGN-PLAYBOOK.md) ·
[Strumenti](docs/tools/README.md) ·
[Piani](plans/INDEX.md) ·
[Changelog](CHANGELOG.md)

Avanzamento · <!-- release:inizio -->**Prossima versione: v1.3.0** `█████████░░░░░░░░░░░` 46% · 6 nodi fatti su 13 · aperti: R-228, R-033, R-245, R-397, R-434, R-435, R-421 ([elenco](docs/reference/LAVORO-RIMASTO.md)). Nodi fatti non vuol dire release pronta: i [criteri](plans/milestone.json) sono di più, e li misura `python3 scripts/milestone_pronte.py`.<!-- release:fine -->

</div>

---

## Indice

- [Che cos'è](#che-cosè)
- [Cosa c'è dentro](#cosa-cè-dentro)
- [Come funziona](#come-funziona)
- [Per iniziare](#per-iniziare)
- [La campagna](#la-campagna)
- [I moduli autonomi](#i-moduli-autonomi)
- [Documentazione](#documentazione)
- [Il lavoro rimasto](#il-lavoro-rimasto)
- [Versioni e rilasci](#versioni-e-rilasci)
- [Contribuire](#contribuire)
- [Licenze e proprietà intellettuale](#licenze-e-proprietà-intellettuale)

## Che cos'è

RumblingStone è due cose nello stesso repo:

1. **Una campagna giocata.** Dieci archi (00-09) che portano *Red Hand of
   Doom* nella Valle di Cannath, con un Bestiario proprio, quattro PG, lo stato
   della campagna aggiornato dopo ogni serata e moduli autonomi.
2. **Un'officina per scriverla e giocarla.** Una CLI unica (`dm.py`), oltre 100
   script che controllano i master, disegnano le mappe e impaginano i volumi da
   stampa, 18 skill che istruiscono gli agenti AI, e una CI che boccia ciò che
   non è all'altezza prima che arrivi al tavolo.

Il principio di fondo è che **il markdown è la verità**: si scrive e si
corregge solo il master, e PDF, mappe, recap e pacchetti si rigenerano.

## Cosa c'è dentro

| | Cosa | Dove |
|---|---|---|
| 📜 | Archi della campagna, master **DEF** al livello di un Adventure Path | `00_…` → `09_…`, elenco in [La campagna in breve](docs/reference/LA-CAMPAGNA.md) |
| 👹 | Bestiario: mostri, PNG, villain con statblocco e dossier a sezioni fisse | [`Bestiario/`](Bestiario/) |
| 🧝 | Schede dei quattro PG | [`PG/`](PG/) |
| 🗺️ | Mappe a scala reale: griglia, JSON, SVG pergamena, PNG, UVTT per Foundry e Roll20 | [GUIDA-MAPPE](docs/how-to/GUIDA-MAPPE.md) |
| 📕 | Booklet e volumi di stampa: HTML, Homebrewery, PDF con typst; in ogni capitolo chi si incontra, con scheda, ritratto, riquadro e mappa | [GUIDA-BOOKLET-E-PDF](docs/how-to/GUIDA-BOOKLET-E-PDF.md) |
| 🎲 | Stato della campagna, sessioni, recap per PG, ledger dei PE | [`campaign/`](campaign/) |
| 🧠 | 18 skill per agenti: regole 3.5 e PF1e, lore 1372 DR, stile, mappe, editoria; ognuna dichiara i suoi cancelli deterministici | [`skills/`](skills/) |
| 🛠️ | `dm.py` e gli script, ognuno con il suo contratto nel manifest | [`scripts/`](scripts/), [registro](docs/tools/README.md) |
| 🎯 | Regole come plugin di dati: D&D 3.5 per la campagna, Pathfinder 1e per due dei moduli autonomi; `dm.py sistemi` dice quale sistema usa un file | [`sistemi/`](sistemi/), [GUIDA-SISTEMI-DI-GIOCO](docs/how-to/GUIDA-SISTEMI-DI-GIOCO.md), [cancelli delle regole](docs/how-to/GUIDA-CANCELLI-DELLE-REGOLE.md) |
| 🧩 | Quattro moduli autonomi, fuori dalla campagna o agganciati a un solo punto | [`10-stand-alone/`](10-stand-alone/), [sotto](#i-moduli-autonomi) |
| 🔄 | Convertitori di contenuto (PDF, HTML e immagini verso markdown e webp), distinti dall'automazione del DM; i plugin di `dm.py` si accendono da `integrazioni.toml`, con l'esempio in [`plugin-esempio/`](plugin-esempio/) e i plugin veri in [`plugins/`](plugins/); l'interfaccia locale senza Foundry sta in [`interfacce/`](interfacce/locale/__init__.py) | [`converters/`](converters/) |
| 📦 | Materiale esterno al repo, con la sua provenienza e licenza | [`asset-esterni/`](asset-esterni/) |
| 🧭 | Piani, 199 ADR, decisioni del DM tracciate | [`plans/`](plans/) |
| ✍️ | Misure della prosa e voto al cieco del DM | ADR-0093 |

## Come funziona

Il disegno completo, con trentasei diagrammi (infrastruttura, integrazione fra
strumenti e fonti, casi d'uso, la catena della prosa, la serata, il giro
delle letture, le mappe e i booklet in stampa, i rilasci, il motore delle
regole con la sua porta, dalla richiesta alla milestone, da dove viene un numero),
sta in **[docs/explanation/ARCHITETTURA.md](docs/explanation/ARCHITETTURA.md)**. In breve:

```mermaid
flowchart LR
    F["🌐 Fonti<br/>SRD 3.5, PF1e, PDF,<br/>Watabou"] --> M["📝 Master markdown<br/>e contratti JSON"]
    M --> G{"🛡️ Cancelli<br/>validate_*, misure,<br/>giro delle letture"}
    G -->|"verde"| O["📤 PDF, mappe, recap,<br/>pacchetti delle skill"]
    G -->|"rosso"| M
    O --> T(["🎲 Il tavolo"])
    T -->|"dm.py session end<br/>sul ramo di gruppo"| S["campaign/state.md"]
    S --> M
```

## Per iniziare

Serve **Python 3.13** (quella di Debian 13) e git. Tutto il resto è
facoltativo e `dm.py doctor` dice cosa manca e cosa succede senza.

```bash
git clone https://github.com/gsamuele78/RumblingStone.git
cd RumblingStone
pip install -r requirements.txt          # pyyaml, Pillow, tiktoken, typst, pdfimpose, markdown-it-py
python3 scripts/dm.py --version          # la versione del repo
python3 scripts/dm.py doctor             # cosa c'è sulla macchina
python3 scripts/dm.py --help             # tutti i comandi
```

Per chi usa un agente AI (Claude Code, Cursor, Windsurf e altri):

```bash
./scripts/build-skills.sh                # pacchetti delle skill per ogni agente
```

oppure si scarica l'archivio delle skill già costruito e firmato dalla
[pagina dei rilasci](https://github.com/gsamuele78/RumblingStone/releases).

Per sviluppare e far girare le prove come in CI:

```bash
pip install -r requirements-dev.txt
python3 -m pytest scripts/tests -q
```

La guida passo passo per una macchina nuova (hook git, ramo di gruppo,
container facoltativi) è
[GUIDA-SETUP-MACCHINA](docs/tutorials/GUIDA-SETUP-MACCHINA.md).

## La campagna

Chi dirige la campagna parte dal
**[Playbook del DM](campaign/DM-CAMPAIGN-PLAYBOOK.md)**: il modello di stato a
tre livelli, il prima, durante e dopo della serata, gli orologi, e come
ripartire con un gruppo nuovo (`python3 scripts/dm.py gruppo nuovo`, un
questionario, nessun YAML a mano). Ogni gruppo gioca sul suo ramo
`campaign-group-<nome>` ([ADR-0007](plans/adr/ADR-0007-scritture-canone-triplo-vincolo.md)).
Per una serata: `python3 scripts/dm.py session next` (prepara il brief per il DM e il teaser per i giocatori, senza spoiler), poi la [checklist del Playbook](campaign/DM-CAMPAIGN-PLAYBOOK.md#2--pre-session-checklist-15-min-prima-del-tavolo). L'installazione serve una volta per macchina: [GUIDA-SETUP-MACCHINA](docs/tutorials/GUIDA-SETUP-MACCHINA.md).

Gli archi con la cartella di ciascuno, i personaggi giocanti, i PNG e i villain principali stanno in
[La campagna in breve](docs/reference/LA-CAMPAGNA.md).

Lo stile del tavolo: conseguenze che durano archi interi, intrigo politico,
ambienti distruttibili e un momento di gloria scritto per ogni PG, senza
binari.

## I moduli autonomi

In `10-stand-alone/` stanno quattro avventure che si giocano in una o due sessioni lunghe (il Drappo in tre),
ognuna con il suo apparato d'uso. Il sistema di ciascuna lo dice
[`sistemi.toml`](sistemi.toml), e dove non c'è una riga vale D&D 3.5.

| Modulo | Sistema e luogo | Da dove partire |
|---|---|---|
| *Il Giardino di Sale e Calce* | D&D 3.5, Rethmar prima dell'assedio; quattro PG di 13° della campagna, EL 12-17, una sessione lunga | [`giardino_sale_calce.md`](<10-stand-alone/Il Giardino di Sale e Calce/giardino_sale_calce.md>) |
| *Il Giardino di Sale e Calce PF1e* | Pathfinder 1e, Qasr al-Milah (città inventata); quattro PG di 13° di qualunque classe, con righe di scala per l'11° e il 15° | [`giardino_sale_calce_pf1e.md`](<10-stand-alone/Il Giardino di Sale e Calce PF1e/giardino_sale_calce_pf1e.md>) |
| [*Il Drappo di Tarsilia*](10-stand-alone/Il-Drappo-di-Tarsilia/00-HUB-E-QUICKSTART-DM.md) | Pathfinder 1e (solo il Manuale di gioco), Golarion; tre serate da 3-4 ore per sei giocatori con sei PG pregenerati di 3° livello, in una città fluviale originale dei Regno dei Fiumi | [`00-HUB-E-QUICKSTART-DM.md`](10-stand-alone/Il-Drappo-di-Tarsilia/00-HUB-E-QUICKSTART-DM.md) |
| *L'abbazia Della Rotta Sicura* | D&D 3.5, Vènere Bassa; quattro PG di 7°-8°, indagine e incursione, una sessione lunga | [`abbazia_rotta_sicura.md`](<10-stand-alone/L'abbazia Della Rotta Sicura/abbazia_rotta_sicura.md>) |

Le due versioni del Giardino sono moduli distinti: la 3.5 è canonica e sta sotto
Rethmar, la PF1e non ha legami con la campagna. Il Drappo non condivide nulla con
la campagna. L'abbazia ha un tono duro (un culto che uccide ragazzi, mai in
scena): la nota in testa al modulo va letta prima. La situazione della proprietà
intellettuale del Drappo è in
[IP-E-LICENZE](10-stand-alone/Il-Drappo-di-Tarsilia/IP-E-LICENZE.md). Perché i
moduli sono autoconclusivi: [ADR-0017](plans/adr/ADR-0017-moduli-autoconclusivi-classe-di-artefatto.md).

## Documentazione

| Vuoi… | Documento |
|---|---|
| capire come è fatto il progetto | [ARCHITETTURA](docs/explanation/ARCHITETTURA.md) |
| trovare un documento qualsiasi | [docs/INDEX.md](docs/INDEX.md) |
| sapere cosa fa uno script, i parametri, cosa produce | [registro dei tool](docs/tools/README.md), [README-automation](scripts/README-automation.md) |
| la roadmap e cosa manca | [plans/INDEX.md](plans/INDEX.md), [plans/CHANGELOG.md](plans/CHANGELOG.md) |
| il perché delle scelte | [plans/adr/](plans/adr/) |
| preparare una macchina | [GUIDA-SETUP-MACCHINA](docs/tutorials/GUIDA-SETUP-MACCHINA.md) |
| stampare booklet e PDF | [GUIDA-BOOKLET-E-PDF](docs/how-to/GUIDA-BOOKLET-E-PDF.md) |
| controllare che le schede e le regole tornino | [GUIDA-CANCELLI-DELLE-REGOLE](docs/how-to/GUIDA-CANCELLI-DELLE-REGOLE.md) |
| fare una mappa | [GUIDA-MAPPE](docs/how-to/GUIDA-MAPPE.md) |
| aggiungere un mostro, un PNG, un villain | [GUIDA-BESTIARIO](docs/how-to/GUIDA-BESTIARIO.md) |
| generare le immagini | [GUIDA-IMMAGINI](docs/how-to/GUIDA-IMMAGINI.md) |
| i container locali (Homebrewery, PDF, ComfyUI) | [homebrew-local](scripts/homebrew-local/README.md), [booklet-container](scripts/booklet-container/README.md), [comfyui-local](scripts/comfyui-local/README.md) |
| condividere il materiale | [GUIDA-CONDIVISIONE-IP](docs/how-to/GUIDA-CONDIVISIONE-IP.md) |
| le regole per gli agenti | [AGENTS.md](AGENTS.md), [skills/ORCHESTRAZIONE.md](skills/ORCHESTRAZIONE.md) |

## Il lavoro rimasto

Il registro dei punti ancora aperti, con le ondate e la percentuale di chiusi, sta nel [cruscotto](docs/reference/LAVORO-RIMASTO.md); il piano intero in [plans/PIANO-RIPRESA-ORCHESTRATA.md](plans/PIANO-RIPRESA-ORCHESTRATA.md). Una milestone è una versione con criteri misurabili, in [plans/milestone.json](plans/milestone.json); ogni punto del piano dichiara a quale appartiene ([ADR-0177](plans/adr/ADR-0177-ogni-nodo-del-piano-dichiara-la-sua-milestone.md)), e `python3 scripts/milestone_pronte.py --pronte` stampa le versioni pronte (tutti i criteri veri, salvo changelog, versione e tag), una per riga; se non stampa niente, nessuna è pronta. Nel campo `Milestone:` del punto, `continuo` vuol dire lavoro che non blocca un rilascio e `da-collocare` un punto appena nato, in attesa di una versione. Ogni PR, unita o aperta, ha la milestone di GitHub della sua versione ([ADR-0190](plans/adr/ADR-0190-ogni-pr-ha-la-sua-milestone-e-la-barra-misura-il-lavoro-fatto.md)), messa dal workflow `milestone-pr.yml`: la barra misura il lavoro fatto, e nella descrizione di ogni milestone c'è la percentuale dei nodi del piano fatti; la prontezza al rilascio resta `piano_ripresa.py --milestone`.

## Versioni e rilasci

Le versioni seguono il [versionamento semantico](https://semver.org/lang/it/) e i cambiamenti
sono in [CHANGELOG.md](CHANGELOG.md). **Rilasciare è unire una PR**
([ADR-0100](plans/adr/ADR-0100-il-rilascio-e-una-pr.md)): il workflow Release crea il tag, pubblica
l'archivio riproducibile delle skill con le impronte SHA-256 e un'attestazione di provenienza
Sigstore. Come verificare un archivio scaricato è in [docs/how-to/RILASCIO.md](docs/how-to/RILASCIO.md).

La piattaforma è una sola: **Python 3.13 ovunque**, e ogni componente di terzi sta in uno dei tre
canali unstable, testing e stable, come i pacchetti in Debian ([ADR-0099](plans/adr/ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md)).

## Contribuire

Il lavoro passa da un ramo e da una PR, con la CI verde e il piano, l'indice e
il changelog aggiornati nello stesso commit. Le regole intere sono in
[CONTRIBUTING.md](CONTRIBUTING.md); le segnalazioni di sicurezza in
[SECURITY.md](SECURITY.md).

## Licenze e proprietà intellettuale

Due licenze, con il taglio dichiarato in [LICENSES.md](LICENSES.md)
([ADR-0029](plans/adr/ADR-0029-licenza-doppia-testo-e-script.md)): se lo legge
un essere umano al tavolo è testo, se lo esegue una macchina è strumento.

| Parte | Licenza |
|---|---|
| Testo: avventure, canone, guide, skill | [CC BY-NC-SA 4.0](LICENSE) |
| Strumenti in `scripts/` | MIT |
| Contenuto derivato da SRD 3.5 e Pathfinder 1e | Open Game Content, [OGL 1.0a](OGL.txt) con la Sezione 15 |
| Componenti di terzi inclusi (`droplet`, `in-dexter`, `systematic-debugging`) | la loro |

> [!WARNING]
> Il repo è a **uso privato e non commerciale**. Contiene IP di terzi (Wizards
> of the Coast, Forgotten Realms fuori dall'SRD) che nessuna licenza
> dell'autore può sanare, e l'arco del Palio di Channathgate evoca segni
> tutelati del Palio di Siena. Cosa si può fare caso per caso è in
> [GUIDA-CONDIVISIONE-IP](docs/how-to/GUIDA-CONDIVISIONE-IP.md) e
> [ADR-0005](plans/adr/ADR-0005-confini-ip-uso-non-commerciale.md).
