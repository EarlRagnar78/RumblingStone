# ADR-0204 · Le regole mancanti si colmano a release, con un elenco chiuso di nodi per difficoltà

**Stato**: proposta (2026-12-30), attende l'ok di Jfs
**Data**: 2026-12-30
**Decisione-fonte**: richiesta di Jfs del 30/12, di colmare le regole mancanti a poco a poco, in
nodi ordinati per difficoltà crescente e distribuiti sulle release che vengono.
**Rapporti**: usa le milestone di [ADR-0177](ADR-0177-ogni-nodo-del-piano-dichiara-la-sua-milestone.md)
e lavora sotto i nodi R-292 e R-329. Non cambia nessun dato dei plugin.

## Contesto

La v1.2.0 chiede le regole complete di 3.5, SRD e PF1e. Il 30/12 ha 35 nodi, di cui 33 chiusi.
Senza un confine, ogni lacuna trovata dopo può entrare nella stessa release e rimandarla.

Misure su main del 30/12:

| Che cosa | Misura |
|---|---|
| `misura_plugin_regole.py --check` | esce 0; dnd35 791 su 791; pf1e 1.063 su 1.063 coperte e 1.059 giuste, 4 armi senza nome italiano |
| `verifica_scheda.py --json Bestiario` | 130 schede, 0 violazioni, 68 voci non verificabili (25 sul GS, 23 sul danno, 20 altre) |
| Tratti PF1e | 82 su 298 senza bonus |
| Archetipi PF1e | 46 frammenti di livello in `sostituisce` |
| Trappole PF1e | 57 nei dati, contro 47 più 1 infestazione attese dall'audit del 20/12 |
| Domini PF1e | 112 nei dati; l'audit ne contava 99, senza i 13 del druido |
| SRD 3.5 epico | 162 talenti nei dati; 22 classi di prestigio presenti per nome, progressione non controllata; 51 intestazioni di mostri su 52 assenti dalle creature base (alcune sono sezioni di modello); nessuna voce di oggetti magici in `epico.toml` |
| Requisiti di prestigio 3.5 | 875 non ridotti a numeri, in 431 classi; il testo non si copia per scelta (ADR-0126) |
| PF1e, GameMastery Guide | ambienti non estratti, con `book-gmg.db` in cache |

## Decisione

1. **Ogni release dopo la 1.2.0 ha un elenco chiuso di nodi di regole**, ordinati per difficoltà:

   | Difficoltà | Che cosa serve |
   |---|---|
   | 1 | correggere dati con una fonte già in cache |
   | 2 | un estrattore su una fonte già usata |
   | 3 | anche un lettore, o un consumatore dei dati |
   | 4 | molti manuali, o una fonte che dà solo i nomi |

2. **Un gap trovato dopo va alla release successiva.** L'elenco di una release non si allunga.
3. **Senza una fonte legale non nasce un nodo.** Legale vuol dire SRD, PRD, oppure OGL o Creative
   Commons raggiungibile; dai siti che vanno oltre l'SRD si prendono solo nomi e numeri. Il resto
   è un limite dichiarato.
4. **La v1.2.0 resta ferma ai suoi 35 nodi.** La v1.6.0 non riceve nodi nuovi, perché ne ha già
   50 aperti.

### I nodi nuovi

| Release | Difficoltà | Nodo | Che cosa |
|---|---|---|---|
| v1.3.0 | 1 | R-397 | correzioni PF1e: bonus dei tratti, frammenti negli archetipi, conti di trappole e domini |
| v1.4.0 | 2 | R-398 | oggetti magici epici 3.5 e progressione delle classi di prestigio epiche |
| v1.4.0 | 2 | R-399 | ambienti e terreni PF1e della GameMastery Guide |
| v1.5.0 | 2 | R-407 | capacità dei cammini e oggetti mitici PF1e |
| v1.5.0 | 3 | R-400 | mostri epici 3.5 nelle creature base, con il lettore |
| v1.7.0 | 3 | R-401 | requisiti di prestigio 3.5 che si riducono a nomi |
| v1.7.0 | 4 | R-402 | incantesimi oltre l'SRD, per nome |
| v1.7.0 | 4 | R-403 | classi oltre l'SRD, per nome |
| v1.7.0 | 4 | R-404 | talenti dei Forgotten Realms e di Dragonlance, per nome |
| v1.8.0 | 4 | R-405 | talenti di Eberron, per nome |
| v1.8.0 | 4 | R-406 | talenti dei Supplementals, per nome |
| v1.8.0 | 4 | R-408 | varianti di classe di Unearthed Arcana, spente, da PCGen |

### I nodi che ci sono già

Non si duplicano.

| Nodo | Milestone | Stato il 30/12 |
|---|---|---|
| R-292 | v1.2.0 | criteri tutti spuntati, manca il Visto |
| R-322 | v1.2.0 | aperto: restano le righe senza fonte e le scelte di Jfs |
| R-228, R-245 | v1.3.0 | aperti |
| R-297, R-298, R-319, R-320, R-321, R-323 | v1.6.0 | aperti |
| R-324 (lettore delle schede dei PG), R-325 (regole in prosa di PF1e) | v1.6.0 | criteri spuntati, manca il Visto |
| R-133, R-134 | continuo | riscontri sugli SRD |
| R-326, R-327, R-328 | continuo | 5e e PF2e in fondo, PF2e in deroga |
| R-329 | continuo | padre di R-402…R-406 |

### Limiti dichiarati

Questi non diventano nodi.

- Il testo delle regole: entrano solo nomi e numeri.
- I bonus numerici scritti dentro la prosa dei contenuti mitici.
- I mostri oltre l'SRD che la fonte non trascrive: ne trascrive 47, e 30 di questi mancano nei
  dati.
- Le schede senza fonte legale: githyanki, orog, loxo, abishai azzurro, rocce dei giganti.
- Quattro armi PF1e senza nome italiano.
- L'epico di PF1e: il PRD non ha regole epiche, ha il mitico.

### Le release nuove e la proposta aperta

Il registro `plans/milestone.json` ha le release v1.7.0 e v1.8.0 per i nodi più difficili; è la
scelta consigliata, applicata perché si cambia a mano, e le milestone su GitHub si creano dopo il
merge. Resta a Jfs R-322: la v1.2.0 rischia di restare aperta per i suoi criteri «non
verificabile», e la domanda è davanti a Jfs nella chat del progetto, con la proposta di spostarlo
alla v1.6.0.

## Alternative considerate

| Alternativa | Perché no |
|---|---|
| Tutto nella v1.2.0 | la release non esce, perché l'elenco cresce a ogni audit |
| Tutto `continuo` | nessun elenco chiuso: non si sa mai che cosa porta una release |

## Le conseguenze

- Ogni release dopo la 1.2.0 dice prima quali regole aggiunge.
- **Quello che si paga**: fino alla v1.7.0 o v1.8.0 restano fuori incantesimi, classi e talenti
  oltre l'SRD, e una lacuna trovata tardi aspetta una release.
- I conti oltre l'SRD sono del 21/12
  (`plans/esperimenti/r292-oltre-srd-nomi/misura.toml`) e non sono stati rimisurati il 30/12: il
  primo criterio di ogni lotto è rimisurare.
