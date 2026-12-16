# Audit del README contro lo standard dei progetti grandi

Data: 2026-12-09. Richiesta di Jfs. Solo lettura: nessun testo del README è
stato cambiato. Nodo del piano: R-082 (il README come punto di partenza, confermato dal
coordinatore), che dipende da R-081. Il taglio del testo vecchio è di Jfs e si decide su card.

## Fonti lette

Ogni riga dice che cosa è stato aperto e che cosa se ne è ricavato. Le pagine
sono state lette il 2026-12-09, non citate a memoria.

| Fonte | Che cosa dice, per questo audit |
|---|---|
| [GitHub Docs, About READMEs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes) (testo del file `about-readmes.md` nel repo `github/docs`) | Il README dice cosa fa il progetto, perché serve, come si parte, dove chiedere aiuto, chi lo mantiene. Va in `.github`, radice o `docs`. Oltre 500 KiB viene troncato. «A README should only contain information necessary for developers to get started using and contributing to your project. Longer documentation is best suited for wikis.» |
| [GitHub Docs, Creating a default community health file](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file) | I file di salute della comunità (CONTRIBUTING, CODE_OF_CONDUCT, SECURITY, SUPPORT) stanno in `.github`, radice o `docs`; se mancano, GitHub usa quelli del repo `.github` dell'account. |
| [GitHub Docs, Adding a security policy](https://docs.github.com/en/code-security/getting-started/adding-a-security-policy-to-your-repository) | Un `SECURITY.md` con versioni supportate e modo di segnalare una vulnerabilità. |
| [GitHub Docs, About CITATION files](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-citation-files) | `CITATION.cff` nella radice, leggibile da persone e macchine. |
| [standard-readme, spec](https://github.com/RichardLitt/standard-readme/blob/main/spec.md) | Ordine delle sezioni: titolo, badge, descrizione breve sotto 120 caratteri, indice (obbligatorio sopra le 100 righe), installazione, uso, manutentori, contribuire, licenza. Nasce per librerie open source: per un repo di campagna è un riferimento, non un obbligo. Sui badge: facoltativi, senza titolo; per i badge statici suggerisce immagini locali. |
| [Diátaxis](https://diataxis.fr/) | Quattro forme di documentazione: tutorial, guide pratiche, riferimento, spiegazione, e una struttura di documenti che le rispetta. |

Non letta: la pagina GitHub sullo «standard della comunità» (la lista di
controllo che compare nel repo). Non so quindi dire che punteggio darebbe
GitHub a questo repo.

## Misure

README di riferimento letti da `raw.githubusercontent.com` il 2026-12-09
(ramo predefinito). Le immagini di badge sono contate con `![`, `shields.io`
o `badge` nel testo.

| README | Righe | Byte | Intestazioni | Badge |
|---|---|---|---|---|
| RumblingStone | 329 | 17.923 | 12 sezioni `##` | 12 |
| kubernetes/kubernetes | 100 | 4.236 | 10 | 1 |
| rust-lang/rust | 79 | 3.304 | 7 | 0 |
| home-assistant/core (README.rst) | 33 | 1.964 | 0 (titoli rst) | 2 |
| fastapi/fastapi | 534 | 22.825 | 29 | 6 |

File di comunità cercati in radice, `.github/` e `docs/` di ciascun repo (non
vedo i file predefiniti dell'organizzazione, che GitHub applica da fuori):

| Repo | Trovati |
|---|---|
| kubernetes/kubernetes | CONTRIBUTING, SECURITY, SUPPORT |
| rust-lang/rust | CONTRIBUTING, CODE_OF_CONDUCT |
| home-assistant/core | CONTRIBUTING, CODE_OF_CONDUCT |
| fastapi/fastapi | CITATION.cff |
| RumblingStone | nessuno dei cinque (cercato fino a tre livelli); in `.github/` ci sono solo il modello di PR, `dependabot.yml`, i workflow e `copilot` |

La sonda non trova SECURITY di FastAPI e di Rust: può essere un limite del
metodo (file di organizzazione, altri percorsi), non una prova che manchino.

Link del README: 78 relativi, 0 rotti; 18 esterni, non controllati; ancore
interne tutte valide.

Peso delle sezioni del README (righe): Indice 14, Che cos'è 15, Cosa c'è
dentro 19, Come funziona 19, Per iniziare 34, La campagna 61, I moduli
autonomi 21, Documentazione 19, Il lavoro rimasto 36, Versioni e rilasci 13,
Contribuire 23, Licenze 21.

## I dodici badge

Scelta di Jfs (2026-12-09): restano i badge che si aggiornano da soli, gli
altri escono. «Dinamico» vuol dire che l'immagine la calcola GitHub o
shields.io dallo stato vero del repo; «statico» che il testo è scritto a mano
nell'indirizzo e può invecchiare senza che nessuno se ne accorga.

| # | Badge | Tipo | Esito |
|---|---|---|---|
| 1 | CI | dinamico (stato del workflow `ci.yml` su main) | resta |
| 2 | Release | dinamico (stato del workflow `release.yml`) | resta |
| 3 | Ultimo rilascio | dinamico (shields.io, ultima release) | resta |
| 4 | Keep a Changelog | statico | tolto; il changelog è nella barra dei link |
| 5 | SemVer | statico | tolto |
| 6 | Python 3.13 | statico, scritto a mano: non legge `requirements*.txt` | tolto; 3.13 è nel testo di «Per iniziare» |
| 7 | Testo CC BY-NC-SA 4.0 | statico | **resta** come unico badge di licenza, perché Jfs ha chiesto la licenza fra i badge; è scritto a mano (GitHub non riconosce questa licenza da `LICENSE`), quindi va rivisto se la licenza cambia |
| 8 | Strumenti MIT | statico | tolto; è nella tabella «Licenze» |
| 9 | OGL 1.0a | statico | tolto; è nella tabella «Licenze» |
| 10 | D&D 3.5 | statico | tolto; il sistema è già nel titolo |
| 11 | Dependabot «attivo» | statico: dice «attivo» anche se il file smette di funzionare | tolto; il file è in `.github/dependabot.yml` |
| 12 | Sigstore | statico | tolto; è nel paragrafo «Versioni e rilasci» |

Dopo il taglio: 4 badge (tre dinamici e una licenza statica) invece di 12.
Dependabot, Keep a Changelog e SemVer non sono più nominati nel testo del
README; restano nei file che li provano.

## Che cosa regge

- L'ordine segue a grandi linee standard-readme: che cos'è, come si parte,
  documentazione, contribuire, licenza. L'indice c'è e serve (329 righe).
- Il documento ha due forme per due lettori, e `docs/` è già in Diátaxis
  (ADR-0123: `tutorials/`, `how-to/`, `reference/`, `explanation/`).
- Nessun link relativo rotto; la CI controlla README, AGENTS e INDEX
  (`validate_docs.py`).
- La descrizione breve sta sotto i 120 caratteri.
- Licenze e avvertenza sull'IP in vista, come chiede un repo con materiale di
  terzi.

## Che cosa non regge

1. **Lunghezza.** 329 righe contro 33-100 di Home Assistant, Rust e
   Kubernetes. FastAPI ne ha 534, quindi la lunghezza da sola non è un difetto
   provato; ma lì il README è anche la pagina del prodotto. Qui «La campagna»
   (61 righe) e «I moduli autonomi» (21) sono contenuto, non avvio, e «Il lavoro
   rimasto» (36 righe, in parte generato dal bot) cambia a ogni PR. GitHub
   chiede in README solo ciò che serve per partire e contribuire.
2. **Badge.** 12 contro 0-6. Sette dicono licenze o strumenti e non cambiano
   mai; standard-readme li ammette come facoltativi, non come obbligo.
3. **File di comunità assenti.** Niente modelli di issue in `.github/` (c'è solo quello di PR), niente CONTRIBUTING (la regola sta in 23 righe
   del README), niente SECURITY, SUPPORT, CODE_OF_CONDUCT, CITATION.cff.
   Kubernetes, Rust e Home Assistant hanno almeno un CONTRIBUTING.
4. **Stato nel README.** Il blocco del piano si rigenera e fa crescere il
   file: è il problema che R-082 descrive («le decisioni nuove non lo
   allungano»).
5. **Manutentori e dove chiedere aiuto** non ci sono come sezioni: GitHub li
   elenca tra ciò che un README dovrebbe dire.

## Proposta

In quest'ordine, ognuno come PR a parte, dopo il via di Jfs:

1. `CONTRIBUTING.md` con la sezione di 23 righe e `SECURITY.md` breve; nel
   README resta un rimando. Condotta, supporto e citazione solo se Jfs li
   vuole (card posta).
2. Taglio del README verso circa 150 righe: «Il lavoro rimasto» e «La
   campagna» passano in pagine di `docs/` con rimando; il testo non si cancella
   (card posta). Prima serve la misura di R-081, che oggi non esiste
   (`misura_documentazione.py` assente): senza, il prima e il dopo sono solo
   conti a mano come quelli di questo file.
3. Badge da 12 a 4 (fatto, per scelta di Jfs; vedi «I dodici badge»).

## Dopo il taglio (2026-12-10)

Misurato con `python3 scripts/misura_documentazione.py` prima e dopo:

| | Prima (main f1ca5601) | Dopo |
|---|---|---|
| Righe del README | 304 | 228 |
| Link rotti nei tre documenti d'ingresso | 0 | 0 |
| Debito di struttura | 105 (tetto 106) | 105 (tetto 106) |
| Pagine di `docs/` | 35 | 36 |

Passo 1: il cruscotto del lavoro rimasto è in `docs/reference/LAVORO-RIMASTO.md`.
Passo 2: archi, personaggi e PNG sono in `docs/reference/LA-CAMPAGNA.md`.
Per spostare la tabella degli archi, `documentazione_allineata.py` legge ora
anche quella pagina (senza il cambio il debito saliva da 105 a 115); Jfs ha
scelto questa strada su card il 2026-12-10. Il README non arriva alle circa 150
righe della card: la stima era sbagliata, e per scendere ancora servirebbe
il taglio di «Cosa c'è dentro» e «Per iniziare».

Limiti dichiarati: i quattro README di confronto sono di prodotto o libreria,
non di campagna; nessun repo di campagna D&D è stato letto.

Documentazione da aggiornare: `docs/INDEX.md` (riga per questo audit),
`plans/CHANGELOG.md` e `plans/MEMORIA-STORICA.md`, ADR-0179.
