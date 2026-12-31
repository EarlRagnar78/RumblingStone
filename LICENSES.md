# Le licenze di questo repo

> Non è una licenza sola, ed è deliberato. Questo repo è **per tre quarti prosa**
> e per un quarto strumenti: applicare a entrambi la stessa licenza avrebbe
> significato sbagliarne una. Decisione:
> [ADR-0029](plans/adr/ADR-0029-licenza-doppia-testo-e-script.md), che sostituisce
> il `LICENSE` GPL-3.0 unico e richiama esplicitamente il perimetro di
> [ADR-0005](plans/adr/ADR-0005-confini-ip-uso-non-commerciale.md).

## Il taglio, in due righe

| Cosa | Licenza | File |
|---|---|---|
| **Il testo** — avventure, moduli, canone, guide, piani, ADR, skill, tavole e immagini prodotte qui | **CC BY-NC-SA 4.0** | [`LICENSE`](LICENSE) |
| **Gli strumenti** — tutto ciò che sta in `scripts/` (Python, Typst, CI) | **MIT** | [`scripts/LICENSE`](scripts/LICENSE) |
| **Gli strumenti di terzi** — `scripts/terzi/`, copiati da fuori com'erano | **la licenza del loro autore** (oggi solo Apache 2.0) | [`scripts/terzi/README.md`](scripts/terzi/README.md) · [ADR-0076](plans/adr/ADR-0076-adozione-da-awesome-llm-apps.md) |

In caso di dubbio su un file: **se lo legge un essere umano al tavolo è testo; se
lo esegue una macchina è strumento.**

## Perché due

- **Il testo** è un'opera dell'ingegno, e CC BY-NC-SA è scritta per quelle: dà
  attribuzione, impone la stessa licenza a chi lo rielabora, e **vieta l'uso
  commerciale** — che è esattamente la postura che ADR-0005 dichiara da sempre e
  che la GPL, scritta per il software, non sapeva dire.
- **Gli strumenti** sono utili fuori di qui — un validatore di prosa italiana, un
  esportatore Typst con colophon, un convertitore HTML→markdown — e MIT è la
  licenza che non contamina chi li riusa. Un DM che vuole il nostro
  `validate_prosa.py` per la sua campagna non deve ereditare la licenza della
  nostra campagna.

## ⚠️ Cosa queste due licenze NON coprono

Sono tre cose, e ignorarle è il modo di trasformare una licenza in un problema.

### 1. Il contenuto SRD resta sotto OGL 1.0a — e non è solo 3.5

Statblocchi, incantesimi, classi, oggetti magici e regole derivati da un
**System Reference Document** sono **Open Game Content** e restano governati
dalla **Open Game License 1.0a**, non da CC BY-NC-SA. Le due cose convivono
nello stesso repo perché riguardano **porzioni diverse** del materiale: la prosa
originale è nostra e va sotto CC; ciò che deriva dall'SRD resta OGC.

Le fonti OGC sono **tre** (le prime due da sempre, Pathfinder 2e dal 21/12/2026, sotto):

| Fonte | Cosa ne viene | Dove sta |
|---|---|---|
| **SRD 3.5** (d20 System Reference Document) | regole, incantesimi, classi, mostri, oggetti — il sistema su cui la campagna gira | ovunque |
| **Pathfinder 1e** (PRD, OGL) | i bersagli per GS e i template semplici (Bestiary Table 1-1), la ricchezza per livello del PNG (Core Rulebook), le liste di incantesimi APG, e i nomi e i numeri delle regole in prosa di combattimento e magia del Core Rulebook (`sistemi/pf1e/dati/regole_prosa.toml`, R-325: nessun testo copiato); i dati del plugin PF1e: classi, talenti, razze, creature (Core, APG, ACG, ARG, UM, UC, UCampaign, UE, Mythic Adventures, Bestiary 1-4, GMG, NPC e Monster Codex, Technology Guide) | `skills/pathfinder-1e-srd/`, `scripts/dmcore/tabelle.py`, `scripts/dmcore/incantesimi.py`, `sistemi/pf1e/dati/` |

> **La catena della Sezione 15 sta in [`OGL.txt`](OGL.txt)**, insieme al testo
> integrale della licenza. Sono le voci del materiale da cui il repo deriva
> davvero: sei fino al 2026-11-10, poi 25 quando i dati del plugin PF1e sono stati
> confrontati coi libri da cui vengono (14 libri Paizo e 5 creature del Tome of
> Horrors). La catena del PRD di Pathfinder ne ha 93, perché raccoglie
> l'intera linea Paizo più il Tome of Horrors — copiarle tutte dichiarerebbe un
> uso che qui non c'è, ed è il modo più rapido di rendere inutile una catena di
> copyright.
>
> **Chi aggiunge materiale derivato da un'altra fonte OGC aggiunge la sua voce in
> `OGL.txt`, nello stesso commit.** È la regola d'oro dei piani applicata a una
> cosa che si dimentica più facilmente.
>
> Averlo scritto non è un adempimento finché il repo resta a uso privato: lo
> diventa nel momento in cui qualcosa esce (Sezione 10: una copia della licenza va
> con ogni copia dell'OGC), ed è **parte del cancello d'uscita** di
> [`docs/how-to/GUIDA-CONDIVISIONE-IP.md`](docs/how-to/GUIDA-CONDIVISIONE-IP.md) §7.
> Il file c'è perché quel cancello si possa **passare**, invece che solo citare.

#### L'SRD 5.2.1 di D&D 5e sta sotto CC-BY-4.0, con una frase da riportare

I dati del plugin `dnd5e` (`sistemi/dnd5e/dati/`) vengono dall'SRD 5.2.1, che Wizards of the
Coast rilascia sotto **Creative Commons Attribution 4.0 International** (letto dal PDF dell'SRD,
pagina «Legal Information», il 21/12/2026). La licenza chiede questa attribuzione, e Wizards
chiede di non aggiungerne altre a suo nome:

> This work includes material from the System Reference Document 5.2.1 ("SRD 5.2.1") by Wizards of the
> Coast LLC, available at https://www.dndbeyond.com/srd. The SRD 5.2.1 is licensed under the Creative
> Commons Attribution 4.0 International License, available at https://creativecommons.org/licenses/by/4.0/legalcode.

Chi fa uscire dal repo dati o testi dell'SRD 5.2.1 porta con sé la frase. Si può scrivere
«compatibile con la quinta edizione» (o «5E compatible»), senza altri riferimenti a Wizards.

#### I dati di Pathfinder 2e vengono da Archives of Nethys, sotto la Community Use Policy di Paizo e l'OGL

`sistemi/pf2e/dati/` contiene nomi e numeri letti dall'indice di Archives of Nethys (2e.aonprd.com): oggi le
condizioni; i pericoli, le malattie e le maledizioni arrivano col lotto 3 di R-320 (#1018), le abilità col lotto 4
(#1022). La pagina `Licenses.aspx` dell'Archives (letta il 21/12/2026) dice che il sito usa marchi e diritti di
Paizo Inc. sotto la **Community Use Policy** (paizo.com/licenses/communityuse), che non è pubblicato né approvato da
Paizo e che non può farsi pagare, e riporta il testo dell'**Open Game License** (la pagina lo intesta 1.0a, la sua
Section 15 lo scrive «v 1.0»). In fondo ha una **Section 15** con i titolari dei diritti di ogni libro. Non c'è
nessuna riga ORC.

- **Terza fonte OGC.** Pathfinder 2e si aggiunge alle due della tabella sopra. Le voci della Section 15 che
  riguardano i libri da cui il repo legge (Archives of Nethys, Core Rulebook, Gamemastery Guide, GM Core, Player
  Core) sono in [`OGL.txt`](OGL.txt), copiate da quella pagina, come chiede la catena sopra.
- **Nomi d'avventura.** I nomi dei pericoli, delle malattie, delle maledizioni, delle condizioni e delle abilità che
  esistono solo in un'avventura non entrano nel repo, che è pubblico: per prudenza li trattiamo come
  Product Identity, anche se le meccaniche, di per sé, rientrano nell'Open Game Content. Restano solo come conto per fonte
  (`*_avventura_per_fonte`). I titoli dei prodotti compaiono come chiave di quei conti, come attribuzione della fonte.
- **Uso.** Il repo non vende nulla. Il divieto di farsi pagare è dichiarato dall'Archives sulla propria pagina: la
  Community Use Policy non è stata letta su paizo.com.
- **Prima che qualcosa esca dal repo** il gate d'uscita di `rumblingstone-edizione` va passato sui dati PF2e: tocca a
  Jfs. Non si aggiungono diciture a nome di Paizo: «not published, endorsed, or specifically approved by Paizo» vale
  anche per questo repo.

### 2. I marchi altrui non si licenziano perché si nominano

*Dungeons & Dragons*, *Forgotten Realms*, i nomi di divinità e luoghi dei Reami e
ogni altro marchio di Wizards of the Coast **restano dei rispettivi titolari**.
Metterli sotto CC BY-NC-SA non li rende nostri da dare. ADR-0005 è la regola che
governa il loro uso, e questa licenza non la allarga di un millimetro.

### 3. I componenti di terzi tengono la loro licenza

Sono vendorizzati, con il loro file `LICENSE` **integro** — è la condizione per
cui possiamo tenerli:

| Componente | Licenza | Dove | ADR |
|---|---|---|---|
| `droplet` 0.3.1 — capolettera annegato | MIT © Eric Biedert | `scripts/typst/packages/preview/droplet/` | [ADR-0026](plans/adr/ADR-0026-vendoring-pacchetti-typst.md) |
| `in-dexter` 0.7.2 — indice analitico | Apache-2.0 © JKRB e contributori | `scripts/typst/packages/preview/in-dexter/` | [ADR-0026](plans/adr/ADR-0026-vendoring-pacchetti-typst.md) |
| `systematic-debugging` — metodo delle 4 fasi | MIT © 2025 Jesse Vincent | `skills/rumblingstone-debugging/` | [ADR-0010](plans/adr/ADR-0010-vendoring-skill-terzi.md) |

**MIT su `scripts/` non si applica a `scripts/typst/packages/`**: quella cartella
è codice di terzi, e le sue licenze sono quelle della tabella.

Dipendenze **non** vendorizzate, che si installano da PyPI con
`pip install -r requirements.txt` e non stanno nel repo:
- `typst` (typst-py, Apache-2.0), il compilatore dell'edizione da stampa
  ([ADR-0020](plans/adr/ADR-0020-edizione-da-stampa-su-un-secondo-binario.md),
  [ADR-0116](plans/adr/ADR-0116-typst-si-installa-da-pypi.md));
- `pdfimpose` (AGPL-3.0-or-later) per l'imposizione del libretto, con le sue
  dipendenze `pymupdf` (AGPL-3.0), `papersize` (GPL-3.0+), `argdispatch`
  (GPL-3.0+) e `pyxdg` (LGPL-2.0) ([ADR-0027](plans/adr/ADR-0027-imposizione-con-pdfcpu.md),
  [ADR-0116](plans/adr/ADR-0116-typst-si-installa-da-pypi.md)). Sono strumenti
  che girano sulla macchina di chi stampa: non si distribuiscono col repo e non
  finiscono dentro i PDF, quindi le loro licenze non toccano né il codice MIT né
  i volumi. Il bundle offline del rilascio le ridistribuisce come wheel
  invariate, con le loro licenze dentro;
- `markdown-it-py` 4.2.0 o successiva (MIT) con la sua dipendenza `mdurl` (MIT),
  il parser CommonMark che dice a `validate_lingua.py` quali righe sono codice
  ([ADR-0120](plans/adr/ADR-0120-la-d-eufonica-si-misura-con-una-regex-tarata-su-languagetool.md),
  emendamento del 2026-11-11). Entra nel bundle offline come le altre wheel di
  `requirements.txt`.

Fino al 2026-11-08 typst e `pdfcpu` (Apache-2.0) erano eseguibili scaricati da
GitHub Releases. L'elenco vivo sta in [`scripts/binari.py`](scripts/binari.py).

## Se vuoi usare qualcosa

- **Giocare questo materiale al tuo tavolo** → sì, liberamente. È il caso per cui
  esiste.
- **Rielaborarlo e ripubblicarlo gratis, citando la fonte** → sì, con la stessa
  licenza (è cosa vuol dire *ShareAlike*), e con la Sezione 15 dell'OGL se porti
  con te dell'OGC.
- **Riusare uno script** → sì, MIT, fai pure. Ci fa piacere.
- **Venderlo, in qualunque forma** → **no.** CC BY-NC-SA lo vieta, e prima ancora
  lo vieta ADR-0005 finché non è stata eseguita la bonifica §7. Se stai pensando
  di farlo, la conversazione comincia da lì e non da questa pagina.

*Questa pagina descrive delle scelte, non è un parere legale. Il testo che vale è
quello dei file `LICENSE`.*
