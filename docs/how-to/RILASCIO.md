# Come si rilascia RumblingStone

> Forma: **guida pratica** ([Diátaxis](../../plans/adr/ADR-0123-la-documentazione-segue-diataxis.md)).

La regola è [ADR-0100](../../plans/adr/ADR-0100-il-rilascio-e-una-pr.md). Il
meccanismo è quello di iemod-fetch.

## Cos'è un rilascio

Un tag `vX.Y.Z` e il rilascio GitHub che lo accompagna. Dentro ci sono i
pacchetti delle skill in un archivio riproducibile, le impronte `SHA256SUMS`
e le note prese dal [CHANGELOG](../../CHANGELOG.md). Il tag è l'unica cosa che
conta, e non lo crea nessuno a mano.

## I numeri

Versionamento semantico sulla superficie pubblica: la CLI `dm.py`, i contratti
dei file (JSON delle mappe, `campaign/group.yaml`, le regioni `auto` di
`state.md`), nomi e formato dei pacchetti delle skill, la versione di Python.

- **Maggiore**: un comando o un'opzione di `dm.py` tolti o cambiati di senso;
  un contratto che non legge più i file di prima; il salto di Python a ogni
  rilascio di Debian (ADR-0099).
- **Minore**: uno strumento, una skill, un arco o un modulo nuovi.
- **Correzione**: un bug, un'errata, un documento.

## Sapere se una milestone è pronta

Le milestone della roadmap (v1.1.0…v1.5.0) stanno su GitHub, e i loro criteri
d'uscita in [`plans/milestone.json`](../../plans/milestone.json), in forma che
una macchina legge ([ADR-0152](../../plans/adr/ADR-0152-la-milestone-pronta-si-misura-su-main.md)).
Lo schema è in testa al file.

```bash
python3 scripts/milestone_pronte.py                          # una riga per milestone, con i criteri falsi
python3 scripts/milestone_pronte.py --pronte                 # solo le versioni pronte
python3 scripts/milestone_pronte.py --check --solo-integrita # il registro, senza lanciare i comandi
python3 scripts/milestone_pronte.py --github                 # numeri e titoli confrontati con GitHub
python3 scripts/milestone_pronte.py --json > /tmp/ms.json
python3 scripts/piano_ripresa.py --milestone --stati /tmp/ms.json  # avanzamento e prontezza, e le eccezioni
```

Una milestone è **pronta** quando tutti i criteri sono veri tranne
`fatto-changelog`, `fatto-versione` e `fatto-tag`: quelli li rende veri la
PR di rilascio qui sotto, e allora la milestone è **rilasciata**. Il comando
esce 2 se il registro è rotto, 0 altrimenti, anche se niente è pronto.

Un criterio può essere di tipo `piano` ([ADR-0177](../../plans/adr/ADR-0177-ogni-nodo-del-piano-dichiara-la-sua-milestone.md)):
`nodi-fatti`, uno per v1.2.0…v1.5.0, vero se ogni nodo del piano master con
quel `Milestone:` è `[x]` con un Visto che ha una prova. L'elenco dei nodi sta
solo nel piano: un nodo nuovo con quella milestone riapre il criterio, e un
nodo che va a un'altra milestone lo chiude.

`piano_ripresa.py --milestone` mette accanto due numeri che non sono la stessa
cosa: l'avanzamento (nodi fatti su nodi della milestone) e la prontezza (criteri
veri su criteri, letti dall'uscita di `milestone_pronte.py --json` passata con
`--stati`). Elenca anche le eccezioni: nodi aperti su una milestone già
rilasciata, nodi `da-collocare`, nodi senza campo. Un nodo aperto su una
milestone rilasciata si sposta alla successiva; con `--check` il comando esce 1
finché ce n'è uno. Il 9/12 sono R-031 e R-036, aperti su v1.1.0.

Il workflow [`milestone.yml`](../../.github/workflows/milestone.yml) lo lancia
a ogni push su main e ogni lunedì alle 06:35 UTC, e scrive l'esito nel
riepilogo del run. Quando una milestone è pronta, il job `rilascio` apre da
solo la PR di rilascio in bozza ([ADR-0191](../../plans/adr/ADR-0191-la-pr-di-rilascio-si-apre-da-sola-in-bozza.md),
R-296): a voi resta il merge.

Il registro si aggiorna a mano, in una PR, quando:

- cambia la descrizione di una milestone su GitHub, o se ne apre una nuova;
- un criterio cambia (un passo di `ci.yml` rinominato, un file spostato, un
  ADR che entra nella milestone);
- Jfs conferma un criterio `dm`: `confermato` prende
  `{"data": "AAAA-MM-GG", "dove": "file e riga, o voce MS, dove l'ha detto"}`.
  Una conferma senza il posto in cui è scritta non vale.

## La PR di rilascio che si apre da sola

Con la milestone pronta, `milestone.yml` prepara il ramo `rilascio/vX.Y.Z` con
`python3 scripts/release_plan.py --prepara X.Y.Z` (sposta «Non rilasciato» sotto
`## [X.Y.Z] - data` e alza `__version__`) e apre la PR in bozza. Che cosa fa e
che cosa no:

- Una PR alla volta, la versione pronta più bassa. Non ne apre una seconda se ce
  n'è una aperta, se il ramo ha già una PR in qualunque stato, o se la versione
  ha già il tag o la sezione nel CHANGELOG.
- Una PR chiusa senza unire non si riapre: il bot rispetta chi l'ha chiusa. Per
  farla ripartire si cancella il ramo `rilascio/vX.Y.Z`.
- La PR non si aggiorna dopo l'apertura. Se in «Non rilasciato» su main entra
  altro, si porta a mano sul ramo prima di unire. La data è quella di apertura.
- Si ferma con la variabile di repository `RILASCIO_PR_OFF=1`.
- Si prova senza GitHub: `python3 scripts/release_plan.py --decidi X.Y.Z` (dice
  `apri` o `salta` e perché) e `python3 -m pytest scripts/tests/test_rilascio.py`
  (il passo del workflow gira con un `gh` finto).

La revisione della documentazione qui sotto resta un passo umano: va fatta sulla
bozza prima di toglierla dalla bozza.

## Fare un rilascio a mano

È una PR come le altre, ed è anche quello che la PR automatica fa al posto vostro:

```bash
# 1. CHANGELOG.md: le righe di «Non rilasciato» vanno sotto
#    ## [1.1.0] - AAAA-MM-GG, e «Non rilasciato» resta in cima vuota.
# 2. La versione, nello stesso commit:
$EDITOR scripts/dmcore/__init__.py      # __version__ = "1.1.0"
# 3. Revisione della documentazione (R-080, ADR-0176), prima del tag:
#    i numeri del README (ADR e diagrammi, skill) e le cartelle citate.
python3 scripts/validate_docs.py --readme-adr
python3 scripts/validate_docs.py --readme-fatti
python3 scripts/documentazione_allineata.py --debito --check
# 4. Verde in locale, poi la PR.
python3 -m pytest scripts/tests -q
```

### La revisione della documentazione

Il tag non si mette su un README vecchio. La 1.1.0 è uscita dicendo
«Pathfinder 1e per due moduli», «164 ADR» e «ventinove diagrammi» quando i
diagrammi erano trenta, con un modulo autonomo su quattro e senza
`10-stand-alone/`, `converters/` e `asset-esterni/` nella tabella delle
cartelle. I tre comandi sopra coprono la parte che si conta:

- `--readme-adr` confronta il numero di ADR del README con la cartella
  `plans/adr/`;
- `--readme-fatti` confronta i diagrammi (i blocchi mermaid di
  `docs/explanation/ARCHITETTURA.md`) e le skill (le cartelle di `skills/` con
  un `SKILL.md`) che il README e `docs/INDEX.md` dichiarano, in cifre o in
  lettere da 1 a 99;
- `documentazione_allineata.py --debito --check` boccia una cartella di primo
  livello o un modulo autonomo che nessun documento cita.

I primi due girano già nel controllo predefinito di `validate_docs.py` e con
`--sorgenti`, quindi in CI, e il workflow Release riesegue la CI sul commit da
taggare: un numero sbagliato ferma il rilascio. Quello che i controlli non
vedono si legge a mano: la tabella delle cartelle del README, i moduli
autonomi, i numeri del blocco del piano, `docs/INDEX.md`, i diagrammi, la
roadmap e le milestone. Le frasi e le descrizioni non hanno un contatore, e
questo resta un passo umano: è un limite dichiarato, non una promessa.

Nella voce MS del rilascio (`plans/MEMORIA-STORICA.md`) si scrive la misura
prima e dopo: quante lacune davano i tre comandi sul README com'era, quante
dopo la correzione, e che cosa si è letto a mano.

Unirla è il rilascio. Il push su main cambia `CHANGELOG.md`, e il workflow
Release:

1. con `scripts/release_plan.py` sceglie il commit: l'unione in cui
   `__version__` è diventato 1.1.0. Se da allora i pacchetti non sono cambiati
   (solo piani, CI, contenuti), sceglie la testa di main;
2. riesegue tutta la CI su quel commit;
3. controlla che `dm.py --version` dica il numero del tag;
4. costruisce i pacchetti con `build-skills.sh --no-deploy` e li chiude in
   `rumblingstone-skills-v1.1.0.tar.gz`. L'archivio è riproducibile: con
   `SOURCE_DATE_EPOCH` alla data del commit, ordine dei nomi, proprietario e
   data sono fissi, e tre costruzioni dello stesso commit hanno dato la stessa
   impronta;
5. firma l'archivio con un'attestazione di provenienza (Sigstore);
6. crea il tag `v1.1.0` e il rilascio, con la sezione del CHANGELOG come note
   e le impronte in fondo.

Una versione che ha già il tag si salta. Rieseguire il workflow o correggere
una sezione vecchia del CHANGELOG non fa danni.

## Correggere le note

Si corregge la sezione nel CHANGELOG e si unisce. A ogni push su main il job
«Note dei rilasci allineate al CHANGELOG» riscrive il testo dei rilasci che non
corrisponde più. Il blocco delle impronte resta quello originale.

## Prova senza pubblicare

Non c'è un avvio a mano del workflow: eseguirebbe con i permessi di main il
codice di un commit scelto da chi lo lancia (CodeQL lo segnala come cache
poisoning). Per rifare un rilascio fallito si rilancia il run da Actions.

- Una PR che cambia `release.yml`, `release_plan.py` o `release_notes.py`
  prova la catena sul proprio commit: piano e costruzione, mai tag né rilascio.

## Quando il token non basta

GITHUB_TOKEN non può creare un tag su un commit i cui file in
`.github/workflows/` differiscono da quelli di main. Succede solo se, fra
l'unione della PR di rilascio e il run, è entrata un'altra PR che cambia i
workflow e anche le skill. Il workflow si ferma al piano e lo dice. Si esce
spingendo il tag a mano:

```bash
git tag -a v1.1.0 -m "1.1.0" <sha> && git push origin v1.1.0
```

Il push del tag fa partire il workflow, che rilascia esattamente quel commit.

## Verificare uno scaricamento

```bash
sha256sum -c SHA256SUMS
# chi l'ha costruito: quale workflow, su quale commit (Sigstore, senza chiavi)
gh attestation verify rumblingstone-skills-v1.1.0.tar.gz --repo gsamuele78/RumblingStone
# e, dal sorgente, lo stesso archivio:
git checkout v1.1.0
export SOURCE_DATE_EPOCH=$(git log -1 --format=%ct)
./scripts/build-skills.sh --no-deploy
tar --sort=name --owner=0 --group=0 --numeric-owner --mtime="@$SOURCE_DATE_EPOCH" \
    -C build -cf - . | gzip -n -9 | sha256sum
```

## Se un rilascio è sbagliato

Se ne fa uno di correzione. Il tag non si sposta: qualcuno ha già scaricato
ciò a cui puntava.

## Cosa non esce

I PDF dei booklet, gli asset esterni e tutto ciò che non sta nel repo. Per
farli uscire serve una decisione del DM che passi dal gate d'uscita di
`rumblingstone-edizione` (ADR-0100 §6).
