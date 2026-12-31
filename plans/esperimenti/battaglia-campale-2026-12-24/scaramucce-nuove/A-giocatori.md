# La scala nella roccia

<!-- Nota di lavoro, non si stampa. Per chi: i quattro giocatori della battaglia di prova, anche se non hanno mai giocato. Una copia a testa, accanto al fascicolo del ponte (ARC08-05), che porta tutte le regole: qui c'è solo quello che cambia. Le mosse dei briganti stanno in A-dm.md. Luogo e fatti sono inventati per la prova e non entrano nel canone della campagna. Stato: bozza, manca la prova al tavolo.
[INFERRED — Va bene una scala senza nome che sale a una vecchia cava, con una famiglia da far partire?; base: nessuna, scena inventata fuori dal canone come quella del ponte] -->

Una partita corta, da quattro round. Quello che succede qui non conta per la
campagna, e alla fine gli eroi tornano interi.

**Le regole sono quelle della scaramuccia al ponte**: stessi eroi (Yrsa,
Harbek, Dara e Nala), stessi due reparti di nani, stessi dadi, stessi numeri. Tenete sul tavolo quel fascicolo e i
due fogli delle coppie. Se al ponte non avete giocato, leggete prima quello, fino
all'esempio «Un round intero, coi dadi». Qui trovate solo le cose che cambiano.

**Le regole del ponte che servono a ogni round.** Il **dado rosso** colpisce: aggiungete il
numero del vostro ordine o del vostro eroe; se arrivate alla difesa dei briganti ne cade
**1**, se la superate di 5 ne cadono **2**, di 10 **3**. Il **dado bianco** difende: se
arrivate al loro assalto non perdete nessuno; sotto di 1-5 perdete **1** soldato, di
6-10 **2**, di 11 o più **3**, e chi guida è **ferito**: nel round dopo toglie 2 a
Combattere. Un cerchio di briganti o un reparto attacca con gli stessi numeri finché gli
resta anche un solo combattente.

| Ordine | Veterani | Balestrieri |
|---|---|---|
| **Colpire** | rosso **+11**, bianco **+22** | rosso **+10**, bianco **+19** |
| **Caricare** | rosso **+13**, bianco **+20** | rosso **+12**, bianco **+17** |
| **Tenere** | niente rosso, bianco **+28** | niente rosso, bianco **+23** |

## La situazione

**Da leggere ad alta voce.** <!-- Read-aloud (LotR) -->

> *La scala l'hanno tagliata nella parete i cavatori, per scendere a prendere
> l'acqua, e da quando la cava è chiusa non la ripara nessuno. È larga quanto le
> spalle di un nano. Verso la cima i gradini sono rotti, e la pietra si muove
> sotto i piedi.*
>
> *In cima, nel piazzale della cava, una famiglia carica un mulo: due sacchi, una
> madia, una capra che non si lascia legare. La nonna guarda il nodo, scuote la
> testa e lo rifà da capo. Dal fondo della scala sale un rumore di ghiaia.
> Smette. Poi ricomincia, più in alto.*

Voi tenete la cima della scala finché la famiglia è partita. I briganti salgono dal
fondo.

- **Vincete** se alla fine del **quarto round** i briganti non sono arrivati in cima.
- **Perdete** se alla fine di un round, anche dell'ultimo, i briganti sono in
  **cima**.

Quanti briganti cadono qui non decide la partita. La fila di 18 caselle della
mappa del ponte non si usa.

## La mappa

Mettete in mezzo al tavolo la **mappa stampata della scala**. La scala va dal **fondo**
alla **cima**, e fra i due ci sono i gradini **1**, **2** e **3**. I segnalini cominciano così:

- **I due reparti** tengono la cima della scala. Mettete i loro due quadrati
  sopra la scala: uno sul posto **DAVANTI** all'imbocco, l'altro sul posto **DIETRO** alle sue spalle. Chi va davanti lo scegliete voi, a ogni round.
- **I tondi degli eroi** sono ai lati della scala, già divisi per coppia, con «guida» e «gesto». Guida e gesto si scambiano a ogni round.
- **Il primo cerchio di Tagliaborse** sta sul **fondo**, prima del gradino 1.
- **Il secondo cerchio di Tagliaborse e i Mazzieri** stanno nei **posti d'attesa**, nella fascia sotto
  la scala.

La scala è stretta: **sale un cerchio di briganti per volta**, e tutti i vostri
colpi vanno a quello. Gli altri stanno nei **posti d'attesa** e non si possono colpire. Quando un cerchio
cade, il suo posto resta vuoto fino alla fine del round. All'inizio del round dopo
ne arriva un altro, sullo stesso gradino.

| Cerchio, nell'ordine in cui sale | Briganti | Difesa | Assalto |
|---|---|---|---|
| **Tagliaborse**, due cerchi | 11 per cerchio | 20 | 30 |
| **Mazzieri**, un cerchio | 10 | 22 | 34 |

<!-- nuova-pagina -->

## Prima regola nuova: uno davanti, uno dietro

<!-- [INFERRED — Va bene che combatta un reparto davanti e uno dietro, che chi sta dietro tiri solo il rosso, e che chi resta davanti due round di fila tolga 6?; base: gradini dove si passa uno alla volta; il 6 viene da sim.py: con 4 tenere sempre davanti i Veterani costa 2 punti su 100, con 6 ne costa 14] -->

In cima alla scala c'è posto per un reparto solo. A ogni round, quando parlate fra
voi, decidete **tutti insieme** quale reparto sta **davanti** e mettete il suo
quadrato davanti all'altro. Potete cambiare a ogni round.

- **Il reparto davanti** fa tutto come al ponte: chi guida sceglie l'ordine
  (Colpire, Caricare o Tenere), tira il dado rosso e poi il bianco.
- **Il reparto dietro** non sceglie un ordine. Tira solo il **dado rosso**, col
  numero di Colpire: rosso + 11 i Veterani, che fanno rotolare pietre; rosso + 10
  i Balestrieri, che tirano sopra le teste. Il dado bianco non lo tira, e non perde
  soldati.
- **Chi resta davanti si stanca.** Se un reparto era davanti anche nel round
  prima, in questo round **toglie 6** da tutti e due i suoi dadi, il rosso e il
  bianco. Se passa un round dietro, torna riposato.

Gli eroi non cambiano: chi fa il gesto lo fa come al ponte, col suo reparto davanti
o dietro. I +2 di Comandare e i +1 del canto valgono per tutti e due i reparti.

## Seconda regola nuova: i gradini

<!-- [INFERRED — Vanno bene un gradino a ogni round per il cerchio in piedi, uno per ogni soldato perso, la cima al quarto, e la cura che fa scendere i briganti?; base: sim.py, con la cima al terzo gradino si vince 47 volte su 100 giocando bene, al quinto 96] -->

Il cerchio dei briganti parte dal **fondo**. Sopra ci sono tre gradini, e il
quarto passo è la **cima**. Alla fine di ogni round, dopo i dadi bianchi, spostatelo così:

1. **Il cerchio è caduto?** Non sale nessuno.
2. **Il cerchio è ancora in piedi**, anche con un brigante solo? Sale di **1**.
3. **Avete perso soldati in questo round?** Sale di **1 in più per ogni soldato**.

I gradini saliti restano saliti anche quando il cerchio cade: quello dopo riparte
da lì. C'è un modo solo per farli scendere, la ***cura ferite leggere di massa*** di
Harbek: per ogni soldato che torna in piedi, i briganti scendono di **1**, subito. Più giù
del fondo non vanno.

## Un esempio

Primo round. Davanti ci sono i Veterani, e Harbek ha dato l'ordine **Colpire**. Yrsa e
Nala scelgono Combattere. Nessuno canta, nessuno comanda. Poi i dadi rossi, contro
difesa 20:

- Yrsa: 8 + 23 = **31**, ne cadono **3**. Nala: 9 + 14 = **23**, ne cade **1**.
- Harbek, coi Veterani: 7 + 11 = **18**, nessuno. Dara, dietro: 16 + 10 = **26**, ne
  cadono **2**.

Dei Tagliaborse ne restano 11 − 6 = **5**: il cerchio è in piedi, quindi attacca.

- Harbek tira il **bianco**: esce 7, e 7 + 22 = **29**. L'assalto è 30: si resta
  sotto di 1, e cade **1** soldato. Dara non tira il bianco, perché i Balestrieri
  sono dietro.
- Il cerchio sale di 1 perché è in piedi, e di 1 per il soldato perso: dal fondo
  arriva al **gradino 2**. Al gradino 4, la cima, ne mancano 2.

Secondo round. Se i Veterani restano davanti sono stanchi: con Colpire tirano
rosso +5 invece di +11, e bianco +16 invece di +22. Se passano davanti i
Balestrieri, sono freschi e usano i loro numeri di sempre.

## Se succede questo

- **Il cerchio cade a metà round.** Chi doveva ancora colpirlo non ha più nessuno
  davanti: quel colpo si perde. Il dado bianco non si tira.
- **Cadono tutti e tre i cerchi** (i due di Tagliaborse e i Mazzieri), anche in round diversi. Avete vinto subito, anche prima del quarto round.
- **Un reparto senza soldati** qui non può capitare: prima i briganti sono in cima.
- **Un reparto perde 3 soldati in un colpo.** Con il cerchio in piedi sono quattro
  gradini in una volta: i briganti sono in cima, e avete perso.
- **«Non sapete che cosa scegliere?»** Quel riquadro del ponte qui vale per gli
  eroi, non per i reparti.
