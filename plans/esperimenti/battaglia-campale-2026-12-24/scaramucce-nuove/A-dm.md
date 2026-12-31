# La scala nella roccia: il foglio del DM

> **Per chi**: il DM della battaglia di prova. I giocatori hanno il loro foglio; questo non lo leggono.
> **Regole**: quelle del ponte (i due fascicoli del ponte), più le due regole nuove del foglio dei giocatori.
> **Fuori dal canone**: scala, cava e banda sono inventate per la prova. Il luogo non dice niente della battaglia vera, e nessun esito passa alla campagna.
> **Stato**: bozza, manca la prova al tavolo.

<!-- Che cosa insegna, solo per chi lavora al file: il posto conta quanto i numeri. Chi sta davanti prende i colpi e si stanca, chi sta dietro picchia senza rischi. Tolto per restare su due regole: il cerchio che torna al fondo quando cade, gli attacchi dai fianchi, le pietre che crollano.
[INFERRED — Vanno bene i tre cerchi del ponte in fila, Tagliaborse, Tagliaborse, Mazzieri?; base: ARC08-06 §2 per i numeri; con i Mazzieri per secondi si vince 66 volte su 100 giocando bene invece di 76, stesso sim.py con coda="BMB"]
[INFERRED — Se la rigiocate, va bene la cima al quinto gradino per renderla più facile?; base: sim.py --facile: 96, 76 e 49 volte su 100 giocando bene, a metà e a caso] -->

## Prima di cominciare

Servono i segnalini del ponte, tutti e nove, e la mappa stampata della scala: fondo,
gradini 1, 2 e 3, cima. Mettete sul **fondo** un cerchio di **Tagliaborse** e scrivete **11** lì accanto. L'altro
cerchio di Tagliaborse e i Mazzieri vanno nei posti d'attesa, nella fascia sotto la scala. I due quadrati vanno sui posti DAVANTI e DIETRO, sopra la scala. Leggete il riquadro, dite come si vince
e come si perde, poi leggete l'esempio spostando i segnalini.

## I briganti

| Ordine di salita | Briganti | Difesa | Assalto |
|---|---|---|---|
| 1. Tagliaborse | 11 | **20** | **30** |
| 2. Tagliaborse | 11 | **20** | **30** |
| 3. Mazzieri | 10 | **22** | **34** |

**Non scelgono mai niente.** Sale un cerchio per volta, in quest'ordine. Se è in piedi attacca
il reparto davanti. I numeri non cambiano, nemmeno se resta un brigante solo.
Voi tirate un dado soltanto per *colpo infuocato* e *barriera di lame*, come al ponte: con **17 o più** i caduti si dimezzano. Il dado da quattro lo tira chi muove Harbek.

## Ogni round, in quest'ordine

1. Se il posto è vuoto, mettete il cerchio seguente **sul gradino dov'era l'ultimo** e scrivete quanti sono. Dite difesa, assalto, gradino e round.
2. I giocatori parlano e dicono chi sta davanti. Se è lo stesso reparto del round prima, ricordate voi il **−6**.
3. Gesti, dadi rossi (tutti e due i reparti), dado bianco (solo chi è davanti), come al ponte.
4. Cerchio in piedi: sale di **1**, più **1** per ogni soldato perso nel round. Cerchio caduto: non sale.
5. Se è in cima, hanno perso. Se è finito il quarto round e non c'è, hanno vinto.

**Da dire**, una riga a round. <!-- Read-aloud (Salvatore) -->

> *Round 1. Salgono in fila, una mano sulla roccia. Il primo conta i gradini a bassa voce.*
>
> *Round 2. Un sasso si stacca e rimbalza fino in fondo. Nessuno, sotto, dice «attento».*
>
> *Round 3. Nel piazzale la capra è legata. La madia è ancora per terra.*
>
> *Round 4. Il mulo si muove. Dalla scala arrivano di corsa. Che fate?*

Se chiedono che cosa conviene, rispondete coi numeri e mai con un parere: la scelta è loro.

## Casi rari

- **Il cerchio cade coi gesti**: i dadi rossi di quel round non hanno bersaglio. Il cerchio nuovo entra solo al round dopo.
- **La cura**: Harbek tira il dado da quattro; contano solo i soldati che tornano in piedi davvero. Con un soldato a terra i briganti scendono di 1, anche se il dado fa 4.
- **Tre soldati persi in un colpo**: i briganti salgono di 4, quindi sono in cima e la partita è persa.
- **Cadono tutti e tre i cerchi** (i due di Tagliaborse e i Mazzieri), anche in round diversi: vittoria immediata, anche prima del quarto round. **Un reparto finito** non può capitare: la cima arriva prima.

## Come finisce, e quanto è incerta

**Vinta**: la famiglia è sul sentiero, e i briganti si siedono sui gradini a riprendere fiato.
**Persa**: i nani si spostano di lato. La famiglia scappa col mulo, la madia resta lì.

Su cento partite ne vince **76** chi gioca bene, **49** chi azzecca una scelta su due, **25** chi sceglie a caso.
Con i Veterani sempre davanti le 76 diventano 62. Conto a tavolino, `[GENERATO]` da `sim.py` (20.000 partite per riga).
Le note di fine partita sono quelle del ponte.

**La variante più facile**, se la rigiocate ed è stata troppo dura: la cima è al **quinto** gradino. Le vittorie diventano
**96**, **76** e **49**. Sulla mappa cancellate «perdete» sulla cima e scrivete **4**: lì i briganti non hanno ancora vinto, e si perde solo
se a fine round deve salire un altro gradino. Tre soldati persi in un colpo, partendo dal fondo, non bastano più a perdere.
