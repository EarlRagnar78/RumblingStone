<div align="center">

# ⚒️ RumblingStone

**Una campagna di D&D 3.5 nei Forgotten Realms, con gli strumenti che la
preparano, la controllano e la stampano.**

*Red Hand of Doom* portata nella Valle di Cannath (l'Elsir Vale adattata,
Faerûn, 1372 DR), per un tavolo adulto di PG al 13° livello.

[![CI](https://github.com/gsamuele78/RumblingStone/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/gsamuele78/RumblingStone/actions/workflows/ci.yml)
[![Release](https://github.com/gsamuele78/RumblingStone/actions/workflows/release.yml/badge.svg)](https://github.com/gsamuele78/RumblingStone/actions/workflows/release.yml)
[![Ultimo rilascio](https://img.shields.io/github/v/release/gsamuele78/RumblingStone?label=rilascio&sort=semver)](https://github.com/gsamuele78/RumblingStone/releases)
[![Keep a Changelog](https://img.shields.io/badge/changelog-Keep%20a%20Changelog-E05735)](CHANGELOG.md)
[![SemVer](https://img.shields.io/badge/versioni-SemVer%202.0-blue)](https://semver.org/lang/it/)

[![Python 3.13](https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white)](plans/adr/ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md)
[![Testo: CC BY-NC-SA 4.0](https://img.shields.io/badge/testo-CC%20BY--NC--SA%204.0-lightgrey)](LICENSE)
[![Strumenti: MIT](https://img.shields.io/badge/strumenti-MIT-yellow)](LICENSES.md)
[![OGL 1.0a](https://img.shields.io/badge/regole-OGL%201.0a-8B0000)](OGL.txt)
[![D&D 3.5](https://img.shields.io/badge/sistema-D%26D%203.5-red)](skills/dnd-35-srd/SKILL.md)
[![Dependabot](https://img.shields.io/badge/Dependabot-attivo-025E8C?logo=dependabot)](.github/dependabot.yml)
[![Sigstore](https://img.shields.io/badge/rilasci-attestati%20Sigstore-6E40C9)](docs/how-to/RILASCIO.md)

[Architettura](docs/explanation/ARCHITETTURA.md) ·
[Indice dei documenti](docs/INDEX.md) ·
[Playbook del DM](campaign/DM-CAMPAIGN-PLAYBOOK.md) ·
[Strumenti](docs/tools/README.md) ·
[Piani](plans/INDEX.md) ·
[Changelog](CHANGELOG.md)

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
| 📜 | Archi della campagna, master **DEF** al livello di un Adventure Path | `00_…` → `09_…` |
| 👹 | Bestiario: mostri, PNG, villain con statblocco e dossier a sezioni fisse | [`Bestiario/`](Bestiario/) |
| 🧝 | Schede dei quattro PG | [`PG/`](PG/) |
| 🗺️ | Mappe a scala reale: griglia, JSON, SVG pergamena, PNG, UVTT per Foundry e Roll20 | [GUIDA-MAPPE](docs/how-to/GUIDA-MAPPE.md) |
| 📕 | Booklet e volumi di stampa: HTML, Homebrewery, PDF con typst; in ogni capitolo chi si incontra, con scheda, ritratto, riquadro e mappa | [GUIDA-BOOKLET-E-PDF](docs/how-to/GUIDA-BOOKLET-E-PDF.md) |
| 🎲 | Stato della campagna, sessioni, recap per PG, ledger dei PE | [`campaign/`](campaign/) |
| 🧠 | 18 skill per agenti: regole 3.5 e PF1e, lore 1372 DR, stile, mappe, editoria; ognuna dichiara i suoi cancelli deterministici | [`skills/`](skills/) |
| 🛠️ | `dm.py` e gli script, ognuno con il suo contratto nel manifest | [`scripts/`](scripts/), [registro](docs/tools/README.md) |
| 🎯 | Regole come plugin di dati: D&D 3.5 per la campagna, Pathfinder 1e per due dei moduli autonomi; `dm.py sistemi` dice quale sistema usa un file | [`sistemi/`](sistemi/), [GUIDA-SISTEMI-DI-GIOCO](docs/how-to/GUIDA-SISTEMI-DI-GIOCO.md), [cancelli delle regole](docs/how-to/GUIDA-CANCELLI-DELLE-REGOLE.md) |
| 🧩 | Quattro moduli autonomi, fuori dalla campagna o agganciati a un solo punto | [`10-stand-alone/`](10-stand-alone/), [sotto](#i-moduli-autonomi) |
| 🔄 | Convertitori di contenuto (PDF, HTML e immagini verso markdown e webp), distinti dall'automazione del DM | [`converters/`](converters/) |
| 📦 | Materiale esterno al repo, con la sua provenienza e licenza | [`asset-esterni/`](asset-esterni/) |
| 🧭 | Piani, 172 ADR, decisioni del DM tracciate | [`plans/`](plans/) |
| ✍️ | Misure della prosa e voto al cieco del DM | ADR-0093 |

## Come funziona

Il disegno completo, con trenta diagrammi (infrastruttura, integrazione fra
strumenti e fonti, casi d'uso, la catena della prosa, la serata, il giro
delle letture, le mappe e i booklet in stampa, i rilasci, il motore delle
regole e i suoi plugin, da dove viene un numero),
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

<details>
<summary><b>Gli archi</b></summary>

| Arco | Cartella |
|---|---|
| 00 · L'adattamento di *Red Hand of Doom* | `00_Red Hand Of Doom` |
| 01 · La miniera | `01_LaMiniera` |
| 02 · La Scala d'Ossa e l'Abbattor dei funghi | `02_scaladossa-abbattor-funghi` |
| 03 · La Cittadella | `03_la Cittadella` |
| 04 · La tomba di Belkram | `04_tomba_di_Belkram` |
| 05 · La stanza runica | `05_aa-stanza-runica` |
| 06 · La stanza della Corona di Adamantio | `06_Stanza-corona-di-adamantio` |
| 07 · Il Portale della Forgia Eterna | `07_il Portale Della Forgia Eterna` |
| 08 · La battaglia di Hammerfist | `08_La Battaglia Di Hammerfist` |
| 09 · Dopo Hammerfist: Rethmar, Dauth, Channathgate | `09_Continuazione Arco Narrativo dopo Battaglia di Hammerfist` |

</details>

<details>
<summary><b>I personaggi giocanti</b></summary>

| PG | Classe | Al tavolo |
|---|---|---|
| **Thorik** | Guerriero 13 | lo stratega, l'erede della Corona di Adamantio |
| **Tordek** | Guerriero 4 / Monaco 9 | l'ingegnere del campo di battaglia, i Bracieri Gemelli |
| **Hella** | Ranger / Druido | la bussola morale, con il compagno rinoceronte di pietra |
| **Artemis** | Warlock 13 | l'analista: furtività, commercio planare |

</details>

<details>
<summary><b>PNG e villain principali</b></summary>

- **Azarr Kul**, Gran Signore dei Wyrm di Tiamat, il comandante dell'orda della Mano Rossa.
- **Il Collezionista**, rakshasa collezionista di artefatti e segreti, la mente nell'ombra.
- **Sonjak**, matrona drow che muove le forze del Sottosuolo nella Valle.
- **Conte Valerius**, che finanzia l'orda con prestiti «patriottici»: non si batte con la spada.
- **Salvatore «Sal» della Luna d'Argento**, spia temporale e mercante del deserto.
- **Maestro Varis «Seta-Argento»**, mediatore di Rethmar che vende statue che erano vive.
- **Zeth il Murato**, il lich druido del Thornwaste, alleato o nemico secondo le scelte del gruppo.
- **Xal'thor**, comandante githyanki illithid sulle tracce dei Bracieri.
- **Therysol**, **Capitana Lorana**, il **Consiglio di Rethmar**.

Schede e dossier in [`Bestiario/villain/`](Bestiario/villain/) e
[`Bestiario/png/`](Bestiario/png/), costruiti con lo standard di ADR-0091.

</details>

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

Come funziona il registro, i canali e gli automatismi, con i limiti: [riferimento](docs/reference/RIFERIMENTO-PIANO-DI-RIPRESA.md) e [spiegazione](docs/explanation/PIANO-DI-RIPRESA-PERCHE.md).

<!-- piano:inizio -->
Registro del lavoro rimasto: 150 punti, 10.0% chiusi ([piano](plans/PIANO-RIPRESA-ORCHESTRATA.md), generato da `scripts/piano_ripresa.py --cruscotto`).

```mermaid
graph LR
  A["A · Debito di infrastruttura<br/>5/8"]:::incorso
  B["B · Piattaforma<br/>0/9"]:::aperto
  C["C · Contesto<br/>0/8"]:::aperto
  D["D · Milestone e rilascio<br/>0/12"]:::aperto
  E["E · ARC-08 e gioco<br/>1/12"]:::incorso
  F["F · Casi in sospeso e…<br/>2/26"]:::incorso
  G["G · Questo piano e la sua…<br/>2/7"]:::incorso
  H["H · Documentazione e README a…<br/>1/9"]:::incorso
  I["I · Gli automatismi del grafo…<br/>4/59"]:::incorso
  classDef fatto fill:#2e7d32,color:#fff
  classDef incorso fill:#f9a825
  classDef aperto fill:#eceff1,color:#000
```

| Ondata | Fatti | Stato |
|---|---|---|
| A · Debito di infrastruttura | 5/8 | iniziata |
| B · Piattaforma | 0/9 | aperta |
| C · Contesto | 0/8 | aperta |
| D · Milestone e rilascio | 0/12 | aperta |
| E · ARC-08 e gioco | 1/12 | iniziata |
| F · Casi in sospeso e disciplina | 2/26 | iniziata |
| G · Questo piano e la sua misura | 2/7 | iniziata |
| H · Documentazione e README a ogni rilascio di piattaforma | 1/9 | iniziata |
| I · Gli automatismi del grafo e i messaggi di rientro | 4/59 | iniziata |
<!-- piano:fine -->

## Versioni e rilasci

Le versioni seguono il [versionamento semantico](https://semver.org/lang/it/)
e i cambiamenti sono in [CHANGELOG.md](CHANGELOG.md). **Rilasciare è unire una
PR** ([ADR-0100](plans/adr/ADR-0100-il-rilascio-e-una-pr.md)): il workflow
Release crea il tag, pubblica l'archivio riproducibile delle skill con le
impronte SHA-256 e un'attestazione di provenienza Sigstore. Come verificare un
archivio scaricato è in [docs/how-to/RILASCIO.md](docs/how-to/RILASCIO.md).

La piattaforma è una sola: **Python 3.13 ovunque**, e ogni componente di terzi
sta in uno dei tre canali unstable, testing e stable, come i pacchetti in
Debian ([ADR-0099](plans/adr/ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md)).

## Contribuire

Il lavoro passa da un ramo e da una PR, con il modello in
[`.github/pull_request_template.md`](.github/pull_request_template.md): in testa
un riassunto leggibile da chi non apre il diff (che cosa fa, perché, in quale
parte del progetto, come si verifica, rischi e limiti), sotto le righe tecniche.
Prima di aprirla:

- la CI deve essere verde: `python3 -m pytest scripts/tests -q` e i cancelli
  `validate_*` in locale danno lo stesso esito;
- un lotto chiuso aggiorna nello stesso commit il piano, `plans/INDEX.md` e
  `plans/CHANGELOG.md` (skill [rumblingstone-plans](skills/rumblingstone-plans/SKILL.md));
- un cambiamento per chi usa gli strumenti va sotto «Non rilasciato» in
  [CHANGELOG.md](CHANGELOG.md);
- una scelta strutturale diventa un ADR, con il numero prenotato in
  `plans/adr-prenotati.json`;
- una skill nuova chiude con la sezione «Cancelli deterministici», i comandi
  che la verificano ([ADR-0108](plans/adr/ADR-0108-i-cancelli-deterministici-stanno-in-ogni-skill.md));
  una tecnica nuova diventa standard solo se una prova ne misura il guadagno
  sul repo;
- i documenti seguono [rumblingstone-prosa-documenti](skills/rumblingstone-prosa-documenti/SKILL.md),
  la prosa di gioco [rumblingstone-narrative-style](skills/rumblingstone-narrative-style/SKILL.md).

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
