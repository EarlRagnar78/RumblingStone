# ADR-0208 · I master DEF sono indipendenti dal sistema di regole

**Stato**: accettata (2026-12-31)
**Data**: 2026-12-31
**Decisione-fonte**: messaggio di Jfs del 31/12: «le immagini sono quelle gia presenti nel repo quindi perche non le metti negli def multi sistema e e fixi i problemi che hai individuato in modo da avere dei def agnostici al sistema di regole utilizzato? Il bilanciamento verrà dopo e si parte sempre da quello giocato che in questo caso e d20 3.5 e poi si prova per la versione pf1e?»
**Rapporti**: estende [ADR-0039](ADR-0039-profili-regole-multisistema.md) dalla legenda delle mappe ai master e [ADR-0074](ADR-0074-il-master-come-componenti.md) con un terzo uso dei blocchi; si collega a [ADR-0111](ADR-0111-il-sistema-di-gioco-e-un-plugin-di-dati.md) e [ADR-0112](ADR-0112-il-motore-e-agnostico-e-le-regole-d20-sono-dati-e-formule.md) per i sistemi. Nodo R-437.

## Contesto

ADR-0039 mette il testo neutro da una parte e i numeri in un profilo per
sistema. I master DEF mescolano le due cose, quindi cambiare sistema vuol dire
riscriverli. ADR-0111 e ADR-0112 hanno portato nei plugin tabelle e formule, ma
schede, CD e soglie restano scritte dentro le scene.

La prova è la Scena 7 di `ARC08-DEF-3` (bozza della PR #970), divisa in una
storia e tre file di regole. Il materiale sta fuori dal repo, in
`/mnt/project-files/def-storia-regole-2026-12-31/`. In due letture alla cieca
con l'ordine delle copie scambiato i voti sono stati 6 e 7 per il master unito,
7 e 6 per quello diviso: nessuna differenza misurabile con due lettori.

## Alternative considerate

| Opzione | A favore | Contro |
|---|---|---|
| Storia più un file di regole per edizione | la storia si corregge una volta; ogni edizione è un volume suo | ogni modifica di regole si ripete per edizione |
| Master uniti, come oggi | nessun lavoro | un secondo sistema è una copia del master, che poi diverge |
| Numeri di più sistemi nella stessa pagina | un file solo | pagine illeggibili, e le licenze dei regimi si mescolano |

## Decisione

**Un master DEF si scrive in due parti: la storia, senza numeri di sistema, e un
file di regole per ogni edizione.**

1. `<base>-STORIA.md` contiene chi c'è, che cosa fa e perché, box, voci,
   scelte e conseguenze. `<base>-REGOLE-<edizione>.md`, accanto, contiene i
   numeri nei blocchi `<!-- blocco: id -->` di ADR-0074.
2. La storia richiama le regole con `<!-- regole: id -->`. Lo slot può stare su
   una riga sua (diventa un capoverso o una tabella) o in linea (il testo entra
   nella frase o nella cella). Le schede `a<n>-…` non hanno richiamo e vanno in
   appendice.
3. La storia comanda: un file di regole non cambia chi c'è, quanti sono, quando
   entrano e come finisce. Se una regola lo imponesse, resta una domanda al DM.
4. `python3 scripts/componenti.py --componi STORIA.md --regole REGOLE.md
   [--appendice]` compone il volume di un'edizione. `--storie`, incluso in
   `--check` e quindi in CI, boccia un numero di sistema nella storia, uno slot
   senza blocco in una qualunque edizione, un blocco inutilizzato e una storia
   senza file di regole.
5. Le immagini sono quelle già presenti nel repo, uguali in ogni edizione.
6. Si parte dall'edizione giocata, D&D 3.5, poi si prova PF1e. Il bilanciamento
   di un'edizione si fa dopo e si prova a parte.

### Le regole di stampa nate dalla stessa prova

- **Una scheda che sta in una colonna non si divide.** Il tema la tiene intera
  e mette il segnaposto `<sb-entra>`; dopo la compilazione
  `export_booklet_typst.py` interroga il volume, e se inizio e fine della
  scheda cadono in pagine o colonne diverse cancella il PDF ed esce 1. Il 31/12
  i 29 manifest del repo danno 0 schede divise.
- **`"indice": false`** nel manifest toglie l'indice dalla testa di un volume
  di una scena o di poche pagine. I segnalibri del PDF restano.
- **`"tabelle_intere": true`** non spezza le righe di tabella e tiene intere le
  tabelle fino a cinque righe, testata compresa. È una scelta del singolo manifest e non
  il predefinito, perché sui volumi di ARC-07 porta testo fuori margine. Misura
  del 31/12 con `misura_stampa` sugli undici manifest dell'arco 07, forzando
  l'opzione (`fuori_margine` prima e dopo):

| Volume | Prima | Dopo |
|---|---:|---:|
| `ARC07-VOLUME-ARCO` | 0 | 18 |
| `ARC07-SERATA-RESURREZIONE-BOOKLET` | 0 | 10 |
| `ARC07-NOTTE-E-ALBA-BOOKLET` | 0 | 7 |
| `ARC07-MILLE-ANNI-VOLUME` | 0 | 7 |
| `ARC07-NOTTE-E-ALBA-SERATA` | 0 | 4 |
| gli altri sei | invariati | invariati |

### La stampa controllata (`controlli_stampa`)

Nata stampando DEF-3 diviso. Si accende nel manifest, volume per volume: le
tabelle da tre colonne in su vanno a tutta pagina (salvo un marcatore di
tabella scritto a mano), «Read-aloud» si stampa «Da leggere ad alta voce», e il
PDF non esce se resta un titolo solo in fondo a pagina o colonna, una tabella
di tre o più colonne in colonna o una nota di lavoro. Al 31/12 nessun manifest
del repo la accende; `misura_stampa` e `--per-scheda` non la applicano.

### Dove stanno i file divisi

Storia e regole stanno insieme nella cartella `diviso/` dell'arco, fuori dai
bersagli dello stile. `build_monster_catalog.py` salta i nomi `-STORIA.md` e
`-REGOLE-<edizione>.md` ovunque stiano: sono un modulo, e le creature hanno già
la loro voce.

### I limiti del cancello sulle schede

- Guarda i soli riquadri di statistiche, non le tabelle né gli altri riquadri.
- Le schede larghe (a tutta pagina) e quelle alte almeno il 92% di una colonna
  si possono spezzare e non sono controllate.
- Gira quando `export_booklet_typst.py` compila un volume. Non gira con
  `--per-scheda` né sulla catena HTML e Homebrewery.
- Con `"schede": "entrambe"` o `"prima-volta"`, su due colonne, il tema ha un
  ramo che lascia spezzare senza segnaposto anche una scheda che starebbe in
  una colonna, quando lo spazio rimasto è fra due terzi e l'altezza della
  scheda. Il limite viene dalla lettura del tema e non è stato riprodotto.
- `misura_stampa.py` compone il volume senza leggere `tabelle_intere`: i tetti
  in CI non misurano il PDF che quell'opzione produce.

## Conseguenze

- Aprire un sistema diventa scrivere un file di regole. La storia resta, ma
  schede, CD e scontri vanno progettati e provati per quel sistema: non è una
  traduzione automatica.
- Una modifica alla storia si fa una volta e si ristampa ogni edizione. Una
  modifica alle regole si fa, si verifica e si stampa in ognuna.
- Il cancello sui numeri riconosce forme scritte (CD, CA, GS, EL, pf, dadi,
  bonus ai tiri). «difficoltà 18», «Classe Armatura 18», «RD 5/magia», «ranger
  8°» o «6 dadi vita» passano: la storia la rilegge comunque una persona.
- Qualche parola della storia dipende dal sistema («orog» non è SRD) e chiede
  un glossario d'edizione.
- Il contratto vale per la famiglia d20.
- Il volume composto non è il master: si rigenera e non si corregge a mano.
- Dividere non rende pubblicabile niente: la storia viene dall'adattamento di
  *Red Hand of Doom*, in ogni edizione.
- Al 31/12 il repo ha una storia divisa, `ARC08-DEF3` in
  `08_La Battaglia Di Hammerfist/diviso/`, con la sola edizione 3.5. Il piano
  (R-437) dice che DEF-4 si scrive già diviso e DEF-1 e DEF-2 si convertono
  dopo il 6/1.

**Da rivedere se**: il DM apre un sistema fuori dalla famiglia d20, oppure una
lettura con più di due lettori trova il formato diviso peggiore di quello
unito.
