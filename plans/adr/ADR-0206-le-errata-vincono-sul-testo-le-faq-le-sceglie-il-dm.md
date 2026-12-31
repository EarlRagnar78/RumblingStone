# ADR-0206 · Le errata vincono sul testo, le FAQ cambiano un numero solo se lo sceglie Jfs

**Stato**: accettata (2026-12-30): Jfs, «ok per le scelte se sono legali e fattibili», in risposta al riepilogo che elencava la regola sulle errata
**Data**: 2026-12-30
**Decisione-fonte**: domanda di Jfs del 30/12, se errata e FAQ ufficiali sono state considerate nelle regole 3.5 e PF1e.
**Rapporti**: completa [ADR-0118](ADR-0118-un-numero-entra-solo-se-la-regola-lo-calcola.md); lavoro nel nodo R-434.

## Contesto

Le fonti dichiarate sono le copie SRD 3.5 (`olimot/srd-v3.5-md@c7f30a0c`) e PRD di Pathfinder
(`devonjones/PSRD-Data@76ea4784`). Nessun passo del repo le confronta con errata o FAQ. La prova a
campione del 30/12 mostra che le copie le incorporano solo in parte:

| Voce | Nella copia | Dopo le errata | Riscontro |
|---|---|---|---|
| PF1e, *Crane Wing* | +4 di schivare | uguale | dentro |
| PF1e, *Amulet of Mighty Fists* +1 | 4.000 mo | uguale | dentro |
| PF1e, *Divine Protection* | Car a tutti i TS, sempre | una volta al giorno | manca; Archives of Nethys |
| PF1e, *Slashing Grace* | senza limiti sull'altra mano | non vale con due armi o raffica | manca; Archives of Nethys |
| PF1e, *Jingasa of the Fortunate Soldier* | +1 di fortuna, una volta al giorno | +1 di deviazione, una volta sola | manca; Archives of Nethys |
| 3.5, occhi del *retriever* | azione gratuita | uguale | dentro; MM errata |
| 3.5, modello *zombie* | la RD 5/taglienti è nelle schede di esempio, manca nel testo del modello | RD 5/taglienti | manca nel testo del modello e in `modelli.toml`; la Main FAQ 3.5 (30/6/2008, p. 108) dice che l'errata del Monster Manual la dà a tutti gli zombie |
| 3.5, druido, *A Thousand Faces* | *alter self* | *disguise self* | manca; PHB errata p. 37 |
| 3.5, druido, *Wild Shape* | funziona come *polymorph* | funziona come *alternate form* | manca; PHB errata p. 37 |

Il 30/12 Jfs ha fornito la raccolta delle errata di Wizards (53 PDF, errata e FAQ 3.0 e 3.5),
la Main FAQ 3.5 del 30/6/2008, la Main FAQ 3.0, le FAQ di singoli manuali e un'errata corrige
italiana non ufficiale. La Main FAQ 3.5 della raccolta è di marzo 2008: vale quella di giugno. Le
FAQ 3.0 servono da contesto, l'errata italiana a trovare gli errori di traduzione.

### I tre manuali base 3.5 contro i nostri dati

Letti per intero il 30/12 PHB errata del 17/2/2006, DMG errata del 10/3/2004 e MM errata del
17/2/2006. Delle voci di quei tre documenti, queste toccano un numero che i dati di `dnd35` tengono:

| Errata | Dato | Oggi | Corretto |
|---|---|---|---|
| DMG p. 60, Scalare sui muri (muratura, muratura superiore, pietra tagliata, roccia) | `ambienti.toml`, tabella *Walls* | 15, 20, 22, 20 | 20, 25, 25, 15 |
| DMG p. 100, ariete | `ambienti.toml` | 3d6 | 3d8 |
| DMG p. 247, *necklace of fireballs* V | `oggetti.toml` | 6.150 mo | 5.850 mo |
| DMG p. 249, *necklace of fireballs* VII | `oggetti.toml` | 9.150 mo | 8.700 mo |
| MM p. 266, *zombie* | `modelli.toml` | nessuna RD | RD 5/taglienti |
| MM p. 201, *gelatinous cube* | `creature_base.toml` | Enorme | Grande |
| MM p. 60, *deinonychus* | `creature_base.toml` | Grande, artiglio 2d6 | Media, artiglio 1d8 |
| MM p. 60, *megaraptor* | `creature_base.toml` | Enorme, artiglio 2d8, morso 2d6 | Grande, artiglio 2d6, morso 1d8 |

Nessuna di queste entra nell'ARC-08, per la ricerca fatta nei file dell'arco: l'ariete di Gorthak ha
un danno suo (3d10+20).

Il PHB cambia testi di regole e di incantesimi che i dati tengono solo per nome. Due contano per le
schede, perché la copia SRD è superata: *Righteous Might* (nella copia For +8, Cos +4, armatura
naturale +4, RD 5/10/15; dopo l'errata +4, +2, +2, RD 3/6/9) e *Divine Favor* (massimo +6 nella
copia, +3 dopo l'errata). Lo handout dell'ARC-08 e la scheda viva di Azarr Kul usano già i valori
dell'errata: un controllo fatto contro la copia SRD li guasterebbe. La vecchia
`ERRATA-PARTE2-3-35-Verification.md` dell'ARC-09 porta ancora i valori della copia.

### I supplementi 3.5

Il 31/12 un regolista a freddo ha riletto le correzioni dei tre manuali e le errata degli altri
26 documenti 3.5. Cinque voci toccavano i dati e sono entrate:

| Errata | Dato | Correzione |
|---|---|---|
| *Complete Divine* p. 142 | lista del druido, 3° livello | via *Embrace the Wild* |
| *Magic of Faerûn* p. 71 e 109 | lista del druido, 5° livello | dentro *Monstrous Regeneration* |
| *Expanded Psionics Handbook* p. 51 | talento *Sidestep Charge* | generale, non psionico |
| *Player's Guide to Faerûn* p. 40 | *Magic in the Blood* | anche fey'ri (Delimbiyr Vale) |
| *Player's Guide to Faerûn* p. 33 | *Arcane Schooling* | anche umani di Old Shanatar |

Restano aperte, senza toccare il dato:

- **Dominio *Ocean*.** *Complete Divine* lo dichiara inesistente per tre suoi incantesimi, ma il
  dominio esiste nei manuali dei Reami. Va riscontrato su quelle liste prima di togliere.
- ***Dimensional Lock*.** *Magic of Faerûn* dà chierico e stregone 5°, l'SRD 8°. L'errata riguarda
  la versione di quel manuale, e il prezzo dell'oggetto è coerente con l'8°.

La correzione passa da `scripts/errata_srd.py`, che legge `sistemi/dnd35/errata.toml`; gli
estrattori la richiamano a ogni rigenerazione.

### La sella

La Main FAQ 3.5 (30/6/2008) dà tre risposte: la lancia retta con una mano in sella è un'arma a una
mano (p. 48); la carica in sella segue le regole di ogni carica (p. 73); l'errata del Manuale del
Giocatore toglie il travolgere dalla carica (p. 95). Nessun dato di `dnd35` tiene questi numeri.

### Che cosa manca

Le errata di Pathfinder: nel repo c'è solo il campione qui sopra.

## Decisione

1. **Le errata ufficiali vincono sul testo** della copia SRD o PRD. La correzione passa
   dall'estrattore, con la fonte accanto, mai a mano sul file generato.
2. **Una FAQ è un'interpretazione.** Cambia un numero di una scheda o di un dato solo se Jfs lo
   sceglie su una card; la scelta si scrive nel registro delle regole del DM.
3. **Nel repo entrano solo esito e riferimento** (documento, data, pagina), mai testi di terzi.

## Alternative considerate

| Alternativa | Perché no |
|---|---|
| Fidarsi delle copie | la prova mostra voci superate |
| Applicare anche le FAQ da sole | alcune cambiano il senso di una regola: la scelta è del tavolo |

## Le conseguenze

- I file di `dnd35/dati` sono generati dalla copia SRD: le correzioni vogliono un passo di errata
  nell'estrattore, e `test_ricchezza.py` si aspetta oggi 9.150 mo.
- Qualche numero di scheda può cambiare; ogni scheda toccata va elencata prima di correggerla.
- **Quello che si paga**: un elenco di errata da tenere, con i PDF fuori dal repo.
