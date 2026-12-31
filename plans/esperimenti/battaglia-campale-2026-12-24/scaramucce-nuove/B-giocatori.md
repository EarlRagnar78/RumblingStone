# Il carro al guado

<!-- Nota di lavoro, non si stampa. Per chi: i quattro giocatori della battaglia di prova, anche se non hanno mai giocato. Una copia a testa, accanto al fascicolo del ponte (ARC08-05), che porta tutte le regole: qui c'è solo quello che cambia. Le mosse dei briganti stanno in B-dm.md. Luogo e fatti sono inventati per la prova e non entrano nel canone della campagna. Stato: bozza, manca la prova al tavolo.
[INFERRED — Va bene un torrente senza nome con un carro di farina da far passare?; base: nessuna, scena inventata fuori dal canone come quella del ponte] -->

Una partita corta, da quattro round al massimo. Quello che succede qui non conta
per la campagna, e alla fine gli eroi tornano interi.

**Le regole sono quelle della scaramuccia al ponte**: stessi eroi (Yrsa,
Harbek, Dara e Nala), stessi due reparti di nani, stessi dadi, stessi numeri. Tenete sul tavolo quel fascicolo. I fogli
delle coppie invece sono nuovi: stanno nell'ultima pagina di questo. Se al ponte non avete giocato, leggete prima quello, fino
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

> *Qui il torrente si allarga e rallenta, e il guado è una lingua di ciottoli
> larga come un'aia. L'acqua arriva al ginocchio di un nano, così fredda che dopo
> un po' i piedi non si sentono più. Sulla riva lontana non c'è un albero né un muro:
> solo sassi, e il cielo.*
>
> *Il carro porta farina, e una macina che il mugnaio non ha voluto lasciare. Il
> mulo arriva all'acqua, ci mette uno zoccolo, lo tira fuori e si ferma. Dalla riva
> lontana arriva una risata. Poi uno sciabordio, da due parti insieme.*

Voi dovete portare il carro dalla riva vicina alla riva lontana. I briganti vi
aspettano in mezzo all'acqua.

- **Vincete** appena, alla fine di un round, il carro arriva alla **casella 9**, la
  riva lontana.
- **Perdete** se alla fine del **quarto round** il carro non c'è arrivato.
- **Perdete** se alla fine di un round non resta un soldato né ai Veterani né ai
  Balestrieri.

Quanti briganti cadono qui non decide la partita.

## La mappa

Mettete in mezzo al tavolo la **mappa stampata del guado**. Le caselle del carro sono in
fila: **PARTENZA** sulla riva vicina, fuori dall'acqua; da **1** a **8** nell'acqua;
**9** sulla riva lontana. I segnalini cominciano così:

- **Il carro**, una moneta, sta su **PARTENZA**. La casella 1 è il primo passo: non si
  parte da lì.
- **I Veterani** stanno nell'acqua, da un lato delle caselle. Davanti a loro, dalla
  parte della riva lontana, c'è il cerchio dei **Mazzieri**.
- **I Balestrieri** stanno nell'acqua, dall'altro lato. Davanti a loro, dalla parte
  della riva lontana, c'è il cerchio dei **Tagliaborse**.
- **I tondi degli eroi** (col volto) stanno sotto il quadrato della coppia: guida sopra, gesto sotto. Guida e gesto si scambiano a ogni round.

**Si muove solo il carro**, sulle caselle. I
quadrati e i cerchi restano dove sono: ogni reparto combatte col cerchio che ha di
fronte, come al ponte.

| Cerchio | Davanti a chi | Briganti | Difesa | Assalto |
|---|---|---|---|---|
| **Mazzieri** | Veterani | 10 | 22 | 34 |
| **Tagliaborse** | Balestrieri | 11 | 20 | 30 |

Ci sono tutti e due dal primo round, e dopo non arriva nessun altro. Se un cerchio
cade, il suo posto resta vuoto fino alla fine della partita.

<!-- nuova-pagina -->

## Prima regola nuova: quando il carro si muove

<!-- [INFERRED — Va bene che il carro avanzi di una casella per ogni reparto che nel round non perde soldati, e che ne servano 9?; base: sim.py, con 8 caselle si vince 91 volte su 100 giocando bene, con 9 si vince 74] -->

Alla fine di ogni round, dopo i dadi bianchi, guardate un reparto per volta e
fate una domanda sola: **in questo round ha perso soldati?**

- **No, nessuno.** Il carro avanza di **1** casella.
- **Sì, anche uno solo.** Quel reparto non fa avanzare il carro.

Si guarda il round appena giocato: i soldati persi prima non contano. Un reparto
che non ha più un cerchio davanti non viene attaccato, quindi non perde nessuno. Il
carro non torna mai indietro.

## Seconda regola nuova: l'ordine Spingere

<!-- [INFERRED — Va bene un quarto ordine, Spingere, che toglie il rosso e vale 2 caselle, col bianco di Colpire?; base: i numeri di Colpire in ARC08-05; sim.py: spingere sempre 74 su 100, prima colpire e poi spingere 73] -->

Chi guida ha un ordine in più fra cui scegliere. Gli altri tre, Colpire, Caricare e
Tenere, restano come al ponte. È già stampato sul foglio della vostra coppia:

| Ordine | Che cosa vuol dire | Veterani | Balestrieri |
|---|---|---|---|
| **Spingere** | metà del reparto spinge il carro, l'altra metà si difende | niente rosso, bianco **+22** | niente rosso, bianco **+19** |

Se un reparto spinge e in quel round non perde soldati, il carro avanza di **2**
caselle invece di 1. Se ne perde anche uno solo, non avanza per niente, come per gli
altri ordini.

Quindi in un round il carro fa da **0** a **4** caselle, sommando quelle dei due
reparti. Gli eroi non spingono: fanno il loro gesto come al ponte. I +2 di
Comandare e i +1 del canto valgono anche per il bianco di chi spinge.

## Un esempio

Primo round. Harbek guida i Veterani e dà l'ordine **Tenere**. Dara guida i
Balestrieri e dà l'ordine **Spingere**. Yrsa combatte, e Nala canta: +1 ai dadi dei
due reparti.

- Nessuno dei due reparti tira il rosso: chi tiene e chi spinge non attacca.
- Yrsa sì, perché è un eroe: 8 + 23 = **31** contro i Mazzieri, difesa 22. Ne
  cadono **2**, e ne restano 8.
- Harbek tira il **bianco** contro i Mazzieri: esce 9, e 9 + 28 + 1 = **38**.
  L'assalto è 34: ci arriva, e non perde nessuno. Il carro avanza di **1**.
- Dara tira il **bianco** contro i Tagliaborse: esce 11, e 11 + 19 + 1 = **31**.
  L'assalto è 30: ci arriva. I Balestrieri spingevano, e il carro avanza di **2**.

In tutto 3 caselle: il carro va da PARTENZA alla **casella 3**. Se a Dara fosse
uscito 9, il totale sarebbe stato 29: un soldato perso, e dai Balestrieri nessuna
casella.

## Se succede questo

- **Un cerchio è caduto.** Il reparto che l'aveva davanti non tira più il bianco.
  Chi doveva ancora colpirlo colpisce l'altro, come al ponte, anche nei round dopo.
- **Cadono tutti e due i cerchi.** Nessuno perde più soldati. Si gioca lo stesso,
  finché il carro arriva o finisce il quarto round.
- **Un reparto resta senza soldati.** Vale la regola del ponte: l'altro toglie 1 da
  tutti i suoi dadi, attacca un cerchio a scelta (con Tenere o Spingere non attacca) e tira un bianco per ogni cerchio in piedi, ognuno contro l'assalto di quel
  cerchio. Fa avanzare il carro
  solo se non perde soldati in nessuno dei due tiri. Il reparto tolto non dà caselle. I due eroi rimasti senza reparto fanno il
  gesto tutti e due.
- **Il carro supererebbe la casella 9.** Si ferma lì, e avete vinto.
- **«Non sapete che cosa scegliere?»** Quel riquadro del ponte qui vale per gli
  eroi, non per i reparti.

<!-- nuova-pagina -->

<!-- Numeri di Colpire, Caricare, Tenere e dei gesti copiati dai due fogli in ARC08-05; Spingere ha il bianco di Colpire. Questa pagina si stampa una volta sola e si taglia a metà. -->

**Una metà per coppia.** Su «persi» scrivete i soldati caduti in quel round, su «carro»
le caselle che il vostro reparto gli ha fatto fare: 0, 1 o 2. Le tabelle del rosso e
del bianco sono quelle del ponte.

## Il foglio dei Veterani, per il guado

```
Yrsa e Harbek. Soldati, una casella ciascuno: annerite chi cade.   □ □ □ □ □ □ □

ORDINE      dado rosso         dado bianco       il carro, se non perdete soldati
Colpire     rosso + 11         bianco + 22       1 casella
Caricare    rosso + 13         bianco + 20       1 casella
Tenere      non si tira        bianco + 28       1 casella
Spingere    non si tira        bianco + 22       2 caselle

GESTO       Yrsa     Combattere: rosso + 23
            Harbek   Combattere: rosso + 13
            Harbek   colpo infuocato o barriera di lame (dado da quattro + 1), cura
            tutti    Comandare: +2 ai dadi dei due reparti, questo round

Harbek, una volta ciascuno:   □ colpo infuocato   □ barriera di lame   □ cura
□ Nala ha cantato: +1 a tutti i dadi      □ L'altro reparto è caduto: −1 a tutti i dadi

round | guida  | gesto  | dif/ass   | ordine   | che gesto, contro chi | persi | carro
  1   | Harbek | Yrsa   | ___ / ___ | ________ | _____________________ | _____ | _____
  2   | Yrsa   | Harbek | ___ / ___ | ________ | _____________________ | _____ | _____
  3   | Harbek | Yrsa   | ___ / ___ | ________ | _____________________ | _____ | _____
  4   | Yrsa   | Harbek | ___ / ___ | ________ | _____________________ | _____ | _____

Ferito (nel prossimo round, −2 a Combattere): ______________________
```

## Il foglio dei Balestrieri, per il guado

```
Dara e Nala. Soldati, una casella ciascuno: annerite chi cade.   □ □ □ □ □

ORDINE      dado rosso         dado bianco       il carro, se non perdete soldati
Colpire     rosso + 10         bianco + 19       1 casella
Caricare    rosso + 12         bianco + 17       1 casella
Tenere      non si tira        bianco + 23       1 casella
Spingere    non si tira        bianco + 19       2 caselle

GESTO       Dara     Combattere: rosso + 22
            Nala     Combattere: rosso + 14
            Nala     cantare, una volta: +1 ai dadi dei due reparti, fino alla fine
            tutti    Comandare: +2 ai dadi dei due reparti, questo round

□ Nala ha cantato: +1 a tutti i dadi      □ L'altro reparto è caduto: −1 a tutti i dadi

round | guida  | gesto  | dif/ass   | ordine   | che gesto, contro chi | persi | carro
  1   | Dara   | Nala   | ___ / ___ | ________ | _____________________ | _____ | _____
  2   | Nala   | Dara   | ___ / ___ | ________ | _____________________ | _____ | _____
  3   | Dara   | Nala   | ___ / ___ | ________ | _____________________ | _____ | _____
  4   | Nala   | Dara   | ___ / ___ | ________ | _____________________ | _____ | _____

Ferito (nel prossimo round, −2 a Combattere): ______________________
```
