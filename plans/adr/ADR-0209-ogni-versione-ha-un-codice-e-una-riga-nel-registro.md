# ADR-0209 · Ogni versione ha un codice e una riga in un registro, coi dati obbligatori controllati

**Stato**: accettata (2027-01-01)
**Data**: 2027-01-01
**Decisione-fonte**: messaggio di Jfs del 1/1/2027 (cmsg_019sykApdKEBBe8D8NJyiFEGApaiCN3zvYhjRspu5zM8x3): «Ok ma possiamo usare questo schema con le verifiche che hai proposto in modo da evitare problemi futuri ?e anche er completare questo handbook:D». Risponde al post che proponeva la versione approvata come riferimento, un elenco di dati obbligatori e un controllo automatico. Il sì copre questo schema coi suoi controlli. Il rapporto settimanale è stato proposto a parte, non ha avuto risposta e resta spento.
**Rapporti**: estende [ADR-0157](ADR-0157-il-lavoro-fuori-da-main-ha-una-pagina-dal-vivo.md); usa il nome dei file di coda di [ADR-0138](ADR-0138-la-coda-della-memoria-storica-ha-un-cancello.md). Nodo R-446.

## Contesto

L'inventario del 1/1 ha trovato cose approvate da Jfs che non sono su main: lo stile v11 delle mappe campali, la scheda del reparto, le mappe delle gallerie, due ADR accettati. Jfs cercava una scheda dell'eroe e non c'era un nome con cui indicarla. Le schede dell'eroe rifatte avevano anche perso dati: nelle istruzioni non c'erano né una base approvata né l'elenco di ciò che la scheda deve dire.

`scripts/lavoro_in_corso.py` (ADR-0157) guarda i filoni: PR, rami di origin, cartelle condivise. Non vede le singole versioni, i rami locali, i bundle né le approvazioni. La coda della memoria storica dice che un thread ha lasciato la sua voce, non in che stato è una bozza.

## Alternative considerate

| Opzione | A favore | Contro |
|---|---|---|
| Un registro delle versioni con un suo script (`registro_versioni.py`) | regole e test propri; `lavoro_in_corso.py` resta com'è | una seconda pagina da tenere |
| Estendere `lavoro_in_corso.py` (proposta della bozza) | una pagina sola | filoni e versioni hanno campi diversi e cambiano con ritmi diversi |
| Solo istruzioni ai thread | nessun codice | nessuno si accorge di una riga mancante |

## Decisione

### Codici, stati, righe

Ogni versione ha un codice, `NOME vN` oppure `S<n>` per le schede dell'eroe, che non si riusa. La riga sta in `plans/registro-versioni.json` e la pagina [`plans/REGISTRO-VERSIONI.md`](../REGISTRO-VERSIONI.md) si genera con `python3 scripts/registro_versioni.py`. Gli stati sono `bozza`, `mostrata`, `bocciata`, `superata`, `approvata`; `approvata_da_jfs` e `su_main` sono campi distinti. Il sì richiede l'id `cmsg_` del messaggio o della card, `su_main` richiede il numero della PR, e lo stato `approvata` non vale senza il sì. La CI esegue `--check`: registro valido e pagina allineata.

### La coda

Il thread che mostra o salva una versione scrive la riga nello stesso turno in un file JSON per thread, `{"voci": [...]}`, in `/mnt/project-files/registro-versioni-coda/`. Una voce è una riga intera, oppure un aggiornamento con `"aggiorna": true` e `quando`; `codice`, `che_cosa` e `data` non cambiano. `--check-coda` ne controlla la forma, `--porta-coda` la porta nel registro. La CI non legge la coda.

### Ciò che non ha una riga

`--senza-riga` elenca PR in bozza, rami di origin senza PR, rami locali non spinti del contenitore in cui gira, cartelle di primo livello e bundle di `/mnt/project-files`. Vale la regola: prima di chiudere il turno, la bozza va in `/mnt/project-files` o in un ramo spinto.

### Dati obbligatori

Il campo `dati_obbligatori` di una riga nomina uno o più TOML di `docs/reference/dati-obbligatori/`. La versione che la sostituisce passa da quelle liste prima di essere mostrata a Jfs. Oggi ci sono le liste dei sei eroi, più `regole.toml` con le regole comuni. La base dichiarata è il foglio approvato del 25/12, ma le liste chiedono anche regole arrivate dopo: quel foglio oggi è bocciato.

Le voci di una lista sono di due tipi. I **dati di gioco** (il tipo di default) valgono per ogni scheda. La **forma** (`tipo = "forma"`, più le voci `[[a_vista]]`: riquadri ATTACCO e DIFESA in alto, scudetto, ritratto) si pretende solo dalle schede nate dalla S26: lo script la controlla con `--forma`, e nel registro le righe da S26 in poi con dati obbligatori portano `"forma": true`, che `--check` esige lì e rifiuta sulle schede precedenti. Per il contesto delle prove l'approvazione è `"manca"`, e il controllo lo stampa.

```bash
python3 scripts/verifica_dati_scheda.py LISTA.toml SCHEDA.pdf \
    --contesto hammerfist|prove [--forma] [--base BASE.pdf] [--tutto-base] [--mutazioni]
```

Ogni `[[dato]]` ha `id`, `nome`, `cerca` (regex), `contesto` e `fonte`. Un dato assente boccia la scheda, salvo due casi: un `[[tolto]]` col perché e l'id del messaggio che lo approva, oppure un `[[sospeso]]` col perché, per una regola da confermare, che si stampa a ogni lancio e non boccia. Con `--forma`, `[[a_vista]]` stampa ciò che va guardato a occhio. Con `--base` si controllano lo sha256 e i dati che citano la base; con `--tutto-base` ogni frase, titolo e riga della sezione della base deve esserci nella scheda, tante volte quante nella base. `--mutazioni` toglie una riga e un numero alla volta e conta quante mancanze il controllo vede. Esce 0 se accetta, 1 se boccia, 2 per un errore d'uso.

### Il rapporto settimanale

Il codice c'è (`--rapporto`) ed è spento: `rapporto_settimanale` è `false`. Si accende solo col sì di Jfs.

## Conseguenze

Jfs indica una versione con un codice e trova in testa alla pagina ciò che è approvato e non è su main. Il 1/1, dopo il caricamento iniziale: 77 righe, di cui 13 approvate e non su main.

Quello che si paga:

- ogni thread scrive una riga in più, e una riga dimenticata per una versione che sta solo in un contenitore non la trova nessun controllo;
- col rapporto spento nessuna routine porta la coda nel registro: lo fa chi apre la PR con `--porta-coda`, e intanto la pagina resta indietro;
- il controllo dei dati prova che un testo è presente, non che il giocatore lo capisca o che la regola sia giusta; le liste sono curate a mano;
- i PDF delle basi stanno fuori dal repo: la CI prova lo script, non le schede;
- di un id `cmsg_` si controlla la forma, non che il messaggio sia un sì di Jfs;
- le card senza risposta non le legge nessuno script;
- in `--senza-riga` «ha una riga» vuol dire che il nome compare in una riga, non che la riga parli di quella versione.

## Da rivedere se

Dopo due lunedì si contano le versioni trovate fuori dal registro e le domande di Jfs «dov'è finito». Se ne restano, il registro scritto a mano dai thread non basta.
