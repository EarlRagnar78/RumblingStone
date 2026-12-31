# Il carro al guado: il foglio del DM

> **Per chi**: il DM della battaglia di prova. I giocatori hanno il loro foglio; questo non lo leggono.
> **Regole**: quelle del ponte (i due fascicoli del ponte), più le due regole nuove del foglio dei giocatori.
> **Fuori dal canone**: torrente, carro e banda sono inventati per la prova. Il luogo non dice niente della battaglia vera, e nessun esito passa alla campagna.
> **Stato**: bozza, manca la prova al tavolo.

<!-- Che cosa insegna, solo per chi lavora al file: ogni round si sceglie fra colpire, difendersi e andare avanti. Spingere sempre e colpire prima valgono uguale (74 e 73); chi le mescola al meglio arriva a 85. Tolto per restare su due regole: gli eroi che spingono, un reparto che copre l'altro, la riva sbarrata finché non cade un cerchio, i rinforzi.
[INFERRED — Vanno bene un cerchio di Mazzieri davanti ai Veterani e uno di Tagliaborse davanti ai Balestrieri, senza rinforzi?; base: ARC08-06 §2 per i numeri; coi rinforzi del ponte far cadere un cerchio non serviva quasi a niente, variante provata il 2026-12-25 e poi tolta da sim.py]
[INFERRED — Se la rigiocate, vanno bene 8 caselle per renderla più facile?; base: sim.py --facile: 91, 61 e 24 volte su 100 giocando bene, a metà e a caso] -->

## Prima di cominciare

Servono, dall'ultima pagina dei giocatori, i due fogli delle coppie; i segnalini del ponte (due quadrati, quattro tondi col volto, un cerchio di Tagliaborse e quello dei Mazzieri);
una moneta per il carro; la mappa stampata del guado. Il carro parte da **PARTENZA**, sulla riva vicina e fuori dall'acqua,
non dalla casella 1. Quadrati e cerchi stanno nell'acqua, i cerchi dalla parte della riva lontana. Mettete i **Mazzieri** davanti ai Veterani e scrivete **10**; i **Tagliaborse** davanti ai
Balestrieri e scrivete **11**. Leggete il riquadro, dite come si
vince e come si perde, poi leggete l'esempio muovendo la moneta.

## I briganti

| Cerchio | Davanti a | Briganti | Difesa | Assalto |
|---|---|---|---|---|
| Mazzieri | Veterani | 10 | **22** | **34** |
| Tagliaborse | Balestrieri | 11 | **20** | **30** |

**Non scelgono mai niente.** Ogni cerchio in piedi attacca il reparto che ha di fronte, a ogni round. Non si
spostano, non toccano il carro, non arrivano rinforzi. I numeri non cambiano, nemmeno se resta un brigante solo.
Voi tirate un dado soltanto per *colpo infuocato* e *barriera di lame*, come al ponte: con **17 o più** i caduti si dimezzano.

## Ogni round, in quest'ordine

1. Dite difesa e assalto dei cerchi in piedi, la casella del carro e quanti round restano.
2. Ordini e gesti, dadi rossi, dadi bianchi, come al ponte. Chi **Spinge** non tira il rosso.
3. Per ogni reparto chiedete: «Avete perso soldati?» Se no, il carro avanza di **1**, o di **2** se spingeva. Se sì, di niente.
4. Casella 9: hanno vinto. Quarto round finito senza la 9: hanno perso.

**Da dire**, una riga a round. <!-- Read-aloud (Salvatore) -->

> *Round 1. Vengono avanti in due gruppi, con l'acqua alle cosce. Uno tiene gli stivali in mano, per non bagnarli.*
>
> *Round 2. Il mulo abbassa le orecchie. Un sacco di farina si è aperto, e la corrente porta via una striscia bianca.*
>
> *Round 3. Sotto le ruote il fondo cambia: meno fango, più sasso. Uno dei briganti lo grida agli altri.*
>
> *Round 4. Adesso urlano tutti, sulle due sponde e in mezzo. Il mugnaio ha preso il mulo per la cavezza. Che fate?*

Se chiedono che cosa conviene, rispondete coi numeri e mai con un parere: la scelta è loro.

## Casi rari

- **Un cerchio cade coi gesti o coi rossi**: in quel round non attacca già più, quindi il reparto davanti non perde nessuno e fa avanzare il carro. Chi doveva ancora colpirlo colpisce l'altro cerchio, come al ponte.
- **La cura di Harbek** rimette in piedi i soldati, ma non cambia la domanda del punto 3: conta chi cade coi dadi bianchi di quel round.
- **Un reparto finito**: togliete il quadrato. L'altro ha −1 ai dadi, attacca un cerchio a scelta (con Tenere o Spingere no), tira un bianco per ogni cerchio in piedi, ognuno contro il suo assalto, e muove il carro solo se non perde nessuno in tutti i tiri.
- **Un eroe ferito** (tre soldati persi in un colpo): come al ponte, −2 a Combattere nel round dopo.

## Come finisce, e quanto è incerta

**Vinta**: la ruota morde la ghiaia. I briganti restano in acqua a guardare, poi uno torna a cercare gli stivali.
**Persa**: il carro è fermo in mezzo al guado. I briganti staccano il mulo, e la macina la lasciano al torrente.

Su cento partite ne vince **74** chi gioca bene, **45** chi azzecca una scelta su due, **11** chi sceglie a caso.
Chi prima Colpisce e poi Spinge vince quanto chi Spinge sempre (73 e 74); chi non Spinge mai, nessuna.
Conto a tavolino, `[GENERATO]` da `sim.py` (20.000 partite per riga). Le note di fine partita sono quelle del ponte.

**La variante più facile**, se la rigiocate ed è stata troppo dura: il carro fa **8** caselle invece di 9. Le vittorie diventano
**91**, **61** e **24**. La mappa resta la stessa: mettete la moneta sulla casella **1** invece che su PARTENZA, e si vince sempre alla 9.
