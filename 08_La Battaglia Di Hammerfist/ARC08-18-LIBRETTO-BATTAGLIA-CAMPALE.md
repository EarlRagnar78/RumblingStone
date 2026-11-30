# Il libretto della battaglia campale

> **Per chi**: i giocatori e il DM, lo stesso libretto per tutti. Si spiega
> a pezzi, quando serve (§12), e si tiene aperto al tavolo. Quello che
> l'orda sa fare e i giocatori non devono sapere sta in un file a parte, solo
> per il DM (`ARC08-19-SEGRETI-DELL-ORDA.md`).
> **Dove si usa**: la scaramuccia dell'avanguardia nella Sessione 1 (§13), poi
> i tre giorni dell'assedio di Hammerfist, giocati con i quattro eroi scelti
> con le sei gemme del salto (`ARC07-DEF-4` Scena 13-bis; `ARC08-15`).
> **Fonte delle regole**: il sistema canonico di `mass_combat_guide_Dm.md`
> (1d20 + AU contro DU, PFU, morale), con le stesse probabilità, ma con i
> dadi in mano ai giocatori. Perché e come è stato provato:
> [ADR-0096](../plans/adr/ADR-0096-la-battaglia-campale-si-gioca-con-un-libretto.md).
> **Stato**: proposta, provata in simulazione e con due letture a freddo;
> manca la prova al tavolo.

---

## 1. In una pagina

- **Il reparto** è una decina di soldati. Ha tre numeri: **AU**
  (quanto colpisce), **DU** (quanto si difende) e **PFU**, i suoi punti ferita.
  Un PFU è un soldato: quando i PFU arrivano a zero, il reparto non c'è più.
- **La schiera** è la tua: il tuo eroe e i suoi due reparti.
- **Il settore** è il pezzo di fortezza che la tua schiera tiene: il
  Cancello, le Mura, la Torre Ovest o la Torre Est.
- **Il round di battaglia** dura un minuto. In un giorno d'assedio ce ne sono
  cinque.
- **I dadi li tirate voi**, anche quelli che dicono quanto vi colpisce
  l'orda. Il DM pesca l'orda, gioca le sue carte, tira i tiri salvezza dei
  reparti nemici e racconta.
- **Una tabella sola** decide tutti i tiri (§3).

Servono due d20 di colore diverso per giocatore: uno **rosso** per
l'attacco, uno **bianco** per la difesa. Il foglio dei reparti (§14), con
i quadratini dei PFU e le tacche del settore.

**Chi tiene cosa**, se il gruppo non decide altro. Si guarda all'alba del
Giorno 1, insieme ai modi di gioco (§9):

| Eroe | Settore | Reparti | Fronte |
|---|---|---|---|
| **Borin** | il Cancello | due di Guardia del Cancello | 3 |
| **Harbek** | le Mura | due di veterani | 3 |
| **Dara** | la Torre Ovest | due di balestrieri | 2 |
| **Nala** | la Torre Est | due di veterani | 2 |

Il **fronte** è quanti reparti nemici ti stanno addosso nello stesso
momento.

**La riserva.** Hammerfist ha 300 nani, trenta reparti. Le quattro schiere ne
usano otto; gli altri tengono le postazioni della MAPPA 2 (torri, bastioni,
cortile interno, ingegneri) e non si giocano. Tre reparti non hanno posto:
due di balestrieri e uno di veterani, fermi nel cortile esterno. Sono la
**riserva**, e la manda il DM: quando un settore cede (§7), la riserva entra
in quel settore come terzo reparto della schiera che lo tiene. Una volta
mandata non torna indietro.

---

## 2. Il round in quattro passi

**1 · L'orda avanza.** Ogni settore ha il suo **mazzo dell'orda** per il
giorno. Il DM pesca reparti dal mazzo finché davanti al settore ce ne
sono tanti quanti dice il fronte. I reparti nemici feriti restano dove sono,
con i PFU che hanno. Poi il DM gioca una carta, se ne ha una per quel round,
e la racconta.

**2 · Gli ordini.** Ogni giocatore sceglie un **ordine** per ognuno dei suoi
reparti (§4) e un **gesto** per il suo eroe (§5). Decidi tu quale reparto
sta davanti a quale nemico. L'eroe non occupa un posto sul fronte.

**3 · Il lancio.** Prima i rossi, poi i bianchi.

- **Rosso, l'attacco.** Per ogni tuo reparto: d20 + AU contro la DU del
  nemico che ha davanti. L'eroe tira il suo gesto.
- **Bianco, la difesa.** Per ogni reparto nemico **ancora in piedi**: d20 +
  la DU del tuo reparto che ha davanti, contro **22 + AU** del nemico. Un
  nemico distrutto dai rossi non tira. Se i nemici sono più dei tuoi
  reparti, quelli in più li fai cadere tu sul reparto che scegli. Il
  bersaglio del bianco te lo dice sempre il DM («stavolta contro 32»).

**4 · Il conto.** Si segnano i PFU persi da tutti e due i lati. Un reparto
a zero è distrutto. Poi si guarda la pressione sul settore (§7).

**Il primo giorno** le mura e le torri sono intatte: **+1** al bianco in
tutti i settori. Dal secondo giorno, niente.

---

## 3. La tabella unica

| Il tuo tiro… | Rosso (attacco) | Bianco (difesa) |
|---|---|---|
| arriva al bersaglio o lo supera di 0-4 | il nemico perde **1 PFU** | non perdi niente |
| lo supera di 5-9 | il nemico perde **2 PFU** | non perdi niente |
| lo supera di 10 o più | il nemico perde **3 PFU** | non perdi niente |
| lo manca di 1-5 | niente | perdi **1 PFU** |
| lo manca di 6-10 | niente | perdi **2 PFU** |
| lo manca di 11 o più | niente | perdi **3 PFU** e l'eroe è ferito (§5) |

Il bianco è il tiro d'attacco del nemico rovesciato, con le stesse
probabilità: per questo le sue fasce sono spostate di uno.

---

## 4. Gli ordini

| Ordine | Effetto | Quando conviene |
|---|---|---|
| **Tenere** | niente rosso; **+4** al bianco | un reparto è ridotto male e deve durare |
| **Colpire** | nessun modificatore | quasi sempre |
| **Caricare** | **+2** al rosso, **−2** al bianco | contro gli orchi, o per finire un reparto quasi distrutto |

Ogni reparto ha il suo ordine: uno può tenere mentre l'altro carica. Alcuni
reparti hanno un ordine in più, scritto sulla loro riga in §11.

⚠️ **Tenere sempre salva i reparti e perde le mura.** Chi non colpisce non
toglie PFU all'orda, e la pressione (§7) apre la breccia. Nelle prove, chi
tiene sempre arriva alla ritirata con quasi tutti i reparti, ma chiude i
primi due giorni senza brecce solo una volta su quattro. Caricare sempre
perde tutte e due le cose: due volte su tre le mura cedono più di una volta,
e alla ritirata non resta quasi nessuno.

---

## 5. Il gesto dell'eroe

Ogni round il tuo eroe fa **una** di queste cose.

- **Combattere.** Tira d20 + il **miglior bonus d'attacco** della sua scheda
  contro la DU di un reparto nemico del tuo settore, e usa la tabella unica.
  Borin e Dara valgono da soli due reparti; Harbek e Nala poco più di uno.
  Dara, con l'arco, può tirare anche contro un reparto di un settore vicino.
- **Comandare.** L'eroe non colpisce: gira fra i suoi, chiama i nomi, tiene
  la linea. **+2** a tutti i dadi, rossi e bianchi, dei suoi reparti per quel
  round.
- **Incantesimo.** Spende un incantesimo di 3° livello o più della sua
  scheda, o un uso di un canto bardico.
  - Un incantesimo d'area che fa danni toglie **1d4+1 PFU** a un reparto
    nemico. Il DM tira il TS del reparto (d20 + 4 contro la CD
    dell'incantesimo): se riesce, i PFU si dimezzano, arrotondando per
    difetto.
  - Una cura di massa ridà **1d4 PFU** a un tuo reparto, fino al suo
    massimo. Una cura su un bersaglio solo (*guarigione*) ne ridà **1**.
  - Un incantesimo o un canto che aiuta tutti (*preghiera*, *eroismo*,
    *velocità*, il canto di Nala) dà **+1** ai dadi dei tuoi reparti per
    tutto il giorno. Gli aiuti che durano tutto il giorno non si sommano fra
    loro: un reparto ne ha uno solo.
- **Sfidare.** Solo quando il DM gioca la carta di un comandante nemico
  nel tuo settore. Il duello si gioca sulla mappa con le regole
  normali, quanti round servono, e vale come un round di battaglia: in quel
  round i tuoi reparti tirano senza di te, e il settore non prende tacche.
  Sotto la metà dei punti ferita un comandante fugge, ferito, e la sua
  carta esce dal giorno. Se lo porti a 0 punti ferita o meno prima che
  fugga, è abbattuto: la sua carta esce dall'assedio e non torna. Nei due
  casi **+2** al morale della rocca (§6), una volta per duello. Nella prima battaglia
  si sfida il sergente dell'avanguardia (§13).

**Gli incantesimi minori e quelli su di te.** Un incantesimo sotto il 3°
livello non è un gesto: si lancia in più, perché un round di battaglia
sono dieci round. Nella battaglia campale vale quello che dice la sua carta
dei poteri, e quasi sempre non vale niente. Un effetto su di te che dura 10
round o più (*potere divino*, *potere della giustizia*) vale per il round
di battaglia in cui lo lanci, insieme al gesto Combattere. Uno che dura meno
di 10 round (*postura difensiva*) nella battaglia campale non vale.

**L'eroe ferito.** Quando un tuo bianco manca di 11 o più, il colpo arriva
anche al tuo eroe: **3d6 danni** veri sulla sua scheda, e nel round dopo il
suo gesto ha **−2**. Un eroe a zero esce dalla battaglia per il giorno, e i
suoi reparti restano senza gesto.

---

## 6. Il morale della rocca

Un numero solo per tutto l'esercito dei nani, da **−5** a **+5**. Parte da
**+1**. Si somma a **tutti** i dadi dei reparti nanici, rossi e bianchi, non
ai gesti degli eroi, ma sui dadi conta **al massimo ±2**: da +2 in su la
rocca è al suo meglio, da −2 in giù al suo peggio. Il resto della scala dice
quanto manca a risalire. I numeri dei reparti in §11 hanno già dentro il morale
di ogni singolo reparto: il morale della rocca si aggiunge.

| Cosa succede | Morale |
|---|---|
| un vostro reparto è distrutto | **−1** |
| un settore cede (breccia) | **−2** |
| un comandante nemico fugge o è abbattuto | **+2** |
| un giorno finisce senza brecce | **+1**, la notte |
| carte dell'orda | quello che dice la carta |

A **−5** la rocca è sull'orlo della rotta: il DM può raccontare un reparto
che si sbanda, ma le regole non cambiano.

---

## 7. La pressione e la breccia

L'orda è sette volte più numerosa. Non vince uccidendo: vince spingendo.

- Se in un round la tua schiera, eroe compreso, toglie all'orda **meno di 2
  PFU**, il tuo settore prende **una tacca**.
- Alla **terza tacca** dello stesso giorno, o quando la tua schiera non ha
  più reparti, **il settore cede**: è una breccia, e il morale scende di 2.
- **Il settore caduto.** La tua schiera si ritira sulla seconda linea con
  quello che le resta e per quel giorno non combatte più. Gli altri settori
  vanno avanti come prima. Il giorno dopo la schiera torna al suo posto, con
  i reparti che le sono rimasti.
- Le tacche si azzerano a ogni giorno nuovo.

---

## 7-bis. Il terreno e le macchine

Ogni settore ha qualcosa che lo rende diverso. Vale per tutti i giorni, se non
è scritto altro.

| Settore | Cosa c'è | Cosa vale |
|---|---|---|
| **Tutti** | mura e torri intatte | il primo giorno **+1** al bianco (§2) |
| **Il Cancello** | la strada a tornanti che arriva al ponte, larga 6 m, col pendio ripido ai lati | il fronte è di tre, e l'orda in salita non allarga il fronte |
| **Le Mura** | le merlature | **+1** al bianco **dal secondo giorno**, finché le Mura non hanno ceduto una volta (il primo giorno vale già il +1 di tutti) |
| **Le torri** | venti metri d'altezza, una balista | i balestrieri sulle torri hanno **+1** al rosso e al bianco. **La balista**: ogni round il giocatore della torre tira anche d20 + 10 contro la DU di un reparto nemico del suo settore, con la tabella del rosso |
| **I primi due giorni** | le trappole dell'avanguardia (§13) | ogni trappola **annulla una tacca del Giorno 1 o del Giorno 2**, nel settore che volete |

Le macchine e le trappole sono vostre: decidete voi quando usarle. Quello che
ha l'orda lo scoprirete sul campo.

---

## 8. La notte

Fra un giorno e l'altro: ogni reparto ancora vivo **recupera 1 PFU** (i
feriti leggeri tornano in linea), gli eroi dormono e recuperano incantesimi e
punti ferita come sempre, il morale sale di 1 se il giorno è finito senza
brecce. I reparti distrutti non tornano.

---

## 9. Tre modi di giocare, soli o insieme

Il gruppo sceglie il modo prima di ogni giorno, e ogni giocatore può
cambiarlo per la sua schiera.

| Modo | Cosa giochi | Cosa succede intorno a te |
|---|---|---|
| **A · Solo l'eroe** | il tuo eroe, nei combattimenti sulla mappa che il DM prepara: le scale, il cancello, i comandanti | la battaglia di massa va come la racconta il DM, senza tiri |
| **B · L'eroe alla testa della schiera** (consigliato) | eroe e due reparti, con le regole di questo libretto | |
| **C · Il capitano** | **tre** reparti dello stesso tipo; l'eroe resta dietro la linea a dare gli ordini e non tira | |

Nelle prove i modi B e C hanno quasi la stessa probabilità di fermare la
breccia, ma nel modo C si perdono più reparti: senza un eroe in linea l'orda
logora di più.

**Chi non vuole un pregen.** Non lo si obbliga. Ha due posti, e sceglie lui:

- **il capitano** (modo C): tre reparti suoi e nessuna scheda d'eroe da
  imparare. Il suo pregen resta nelle retrovie e lo muove il DM, senza tiri;
- **l'orda**: gioca contro gli amici. Pesca il mazzo, sceglie dove cadono le
  carte e dà voce a Gorthak e Grimjaw, con il DM accanto che decide i limiti.

Nella Sessione 1 la battaglia campale c'è solo nell'avanguardia (§13).

- **Il capitano**, nella ricognizione, guida due esploratori nani di scorta:
  prove di gruppo a **+8**, nessuna scheda. Nell'avanguardia guida una
  squadra di veterani in più, senza eroe, che scava e non combatte.
- **Chi gioca l'orda**, nella ricognizione, tira Osservare e Ascoltare degli
  esploratori della Mano Rossa. Nell'avanguardia pesca le carte e decide su
  quale squadra cadono i lupi. Dei segreti dell'orda gli si dà solo la parte
  dell'avanguardia (`ARC08-19` §2).
- Se nessuno ha preso la gemma viola, Dara la muove il DM come guida del
  gruppo di ricognizione: porta il gruppo sul crinale, e dove andare lo
  decidono i giocatori `[CANONE — DM 2026-11-30]`.

**Soli o insieme.** Due o più eroi possono tenere lo stesso settore: ognuno
porta i suoi reparti e il suo gesto, e il fronte si allarga di **un** reparto
nemico per ogni eroe in più. Un settore che resta senza eroi lo tiene un
capitano del re: a fine giorno il DM tira 1d6, e con **1-2** quel settore ha
ceduto, e conta come breccia.

---

## 10. Un round giocato

**Il Cancello, primo giorno, secondo round.** Borin e due reparti della
Guardia del Cancello (AU 11, DU 22, PFU 12) contro tre reparti: uno di
hobgoblin (AU 12, DU 22), uno di guerrieri (AU 8, DU 20) e uno d'orchi (AU
9, DU 16), arrivati al round prima. Il morale della rocca è +1, il primo
giorno dà +1 al bianco. Il settore ha una tacca.

1. **L'orda avanza.** Il fronte è pieno. Il DM gioca i giganti: due macigni
   sul settore di Borin, e tutti e due cadono sul primo reparto. I macigni li
   tira il DM, e sono gli unici tiri che non tirate voi. Il primo: d20 = 17,
   + AU 9 = **26**, contro DU 22 + 1 + 1 = **24**: supera di 2, il reparto
   perde 1 PFU. Il secondo: d20 = 16, + 9 = **25**: supera di 1, un altro PFU.
   Il primo reparto ha perso **2 PFU** (ne restano 10).
2. **Gli ordini.** Il giocatore mette il primo reparto contro gli hobgoblin e
   il secondo contro i guerrieri; l'orco resta senza nessuno davanti. Tutti e
   due **Colpire**; Borin **Combattere** sull'orco.
3. **Il lancio.** Rossi: Borin 7 + 21 = **28** contro DU 16, supera di 12,
   l'orco perde **3 PFU** (ne restano 5). Primo reparto 12 + 11 + 1 = **24**
   contro 22, **1 PFU**. Secondo reparto 4 + 12 = **16** contro 20, niente.
   Bianchi, uno per nemico in piedi: gli hobgoblin contro il primo reparto,
   14 + 22 + 1 + 1 = **38** contro 22 + 12 = **34**, niente; i guerrieri contro
   il secondo, 5 + 24 = **29** contro 22 + 8 = **30**, manca di 1, **1 PFU**;
   l'orco lo fa cadere il giocatore sul primo reparto, 11 + 24 = **35** contro
   22 + 9 = **31**, niente.
4. **Il conto.** L'orda ha perso 4 PFU, più dei 2 che servono: nessuna
   tacca nuova. La Guardia ha perso 3 PFU in tutto.

Al tavolo, così, un round dura tre o quattro minuti: si tira tutti insieme e
il DM racconta il conto.

---

## 11. I reparti

**I nani.** Il morale di ogni reparto è già dentro i numeri.

| Reparto | AU | DU | PFU | Capacità |
|---|---|---|---|---|
| **Guardia del Cancello** (élite) | 11 | 22 | 12 | **Spezzare la carica**: una volta al giorno, al posto del rosso, un reparto d'orchi davanti a te perde 1d4 PFU, senza tiro |
| **Veterani** | 10 | 21 | 11 | **Muro di scudi**: con Tenere hanno **+6** al bianco invece di +4 |
| **Balestrieri** | 9 | 18 | 9 | **Fuoco di copertura**: al posto del rosso, **+2** al bianco di un altro reparto del settore per quel round. È l'aiuto fra reparti |

**L'orda feroce**, quella che il DM usa se non dice altro.

| Reparto | AU | DU | PFU | Nota |
|---|---|---|---|---|
| **Hobgoblin** | 12 | 22 | 10 | il grosso dell'orda |
| **Guerrieri hobgoblin** | 8 | 20 | 11 | lenti, duri da finire |
| **Orchi** | 9 | 16 | 8 | caricano a testa bassa: conviene **Caricare** |
| **Lupi e goblin** | 9 | 19 | 10 | veloci, arrivano dai fianchi |
| **Giganti** (carta) | 9 | — | — | due per settore: lanciano macigni dal gomito della strada, a ~100 m; non si attaccano dalle mura |

**Gli eroi.** Bonus d'attacco per **Combattere**, dalle schede del Bestiario:
Borin **+21**, Dara **+19** (+25 contro gli orchi, +23 contro i giganti, +21
con *grazia del gatto*), Harbek **+13**, Nala **+13**.
<!-- storico: fino al 2026-11-19 Harbek +14, con Arma Focalizzata dal dominio della Guerra che Moradin non dà (scelta del DM sulla card del 2026-11-19) -->

---

## 12. Il tempo

Tre o quattro minuti a round, cinque round a giorno: il
primo e il secondo giorno stanno in una serata con i duelli. Il terzo giorno
dura quattro round e lascia il resto della serata alla resistenza al Cuore.

**Cosa si spiega quando.** Nella Sessione 1, trenta secondi in apertura:
più tardi guiderete i vostri soldati, e vi si spiega come quando succede.
Dopo il drago e prima della scaramuccia, dieci-quindici minuti: §1, §3, §4
con Scavare, il gesto Combattere e Comandare di §5, la tacca di §7 e le
regole del pendio di §13, poi il primo round giocato piano come l'esempio
di §10. Il morale (§6), la notte (§8) e i modi di gioco (§9), con «Chi tiene
cosa» di §1, si spiegano all'inizio della Sessione 2; sul pendio il DM dice
solo quanto vale il morale sui dadi.

---

## 13. La prima battaglia: l'avanguardia

**Quando**: nella Sessione 1, dopo l'avvistamento, il giorno prima che l'orda
arrivi alle mura. Il libretto si spiega subito prima, dopo il drago (§12), e
questa è la prima volta che si tira.

**La scena.** Ogni eroe guida una **squadra di guastatori**: un solo reparto
(Borin la Guardia del Cancello, Harbek e Nala veterani, Dara balestrieri),
sul pendio sotto le mura, senza merlature. Scavano fosse, abbattono pini sul
sentiero, preparano frane. Le trappole sono già a metà: i round sono gli
ultimi colpi di piccone. Ogni ora che rubano all'orda è un'ora in più per le
mura. L'avanguardia della Mano Rossa li trova prima di sera.

**Come si gioca.** Le regole sono quelle dell'assedio, con un ordine in più:

- **Scavare**: niente rosso, **−2** al bianco. Ogni round di scavo di una
  squadra vale **mezza trappola**, e le mezze trappole si contano su tutto il
  gruppo: quattro squadre che scavano un round fanno due trappole. L'eroe
  intanto può combattere: è lui che tiene lontani i lupi mentre i suoi
  scavano. Davanti ai lupi chi scava ha **−4** al bianco, perché i lupi
  tirano giù chi lavora chino.
- Il fronte di ogni squadra è di **uno** nei primi due round, poi di **due**.
- **La ritirata è di tutto il gruppo.** Alla fine di ogni round si decide
  insieme se restare o correre alle mura ad avvertire le retrovie. Se si
  corre, il round dopo è il **round della ritirata**: nessuno scava, l'orda
  tira i suoi bianchi come sempre, e alla fine di quel round la scaramuccia
  è finita. Una squadra sola non si ritira: può solo smettere di scavare e
  combattere (Colpire o Tenere).
- **La squadra travolta.** Alla terza tacca, o a 0 PFU, la squadra fugge, e
  l'orda trova e disfa le mezze trappole che quella squadra ha scavato.
  L'eroe torna con lei, con i punti ferita che ha.
- **Sfidare il sergente.** Dal round 3 un eroe lascia la sua squadra per un
  round e sfida il sergente hobgoblin sulla mappa, come il gesto Sfidare di
  §5. In quel round la sua squadra tira senza di lui e non prende tacche.
  Sotto metà dei punti ferita il sergente fugge, e quello che dava
  all'avanguardia se ne va con lui. Non è un comandante dell'assedio: la sua
  fuga non muove il morale della rocca, e nemmeno la sua morte.
- **La retroguardia.** Nel round della ritirata un eroe può restare
  indietro a coprire la ritirata di tutti: in quel round nessuna squadra è
  travolta.
- **L'inganno** (Nala, o chiunque abbia un'illusione o un ammaliamento di
  1° livello o più). È un gesto, anche con un incantesimo di 1°. Il reparto
  nemico davanti alla tua squadra tira il TS, d20 + 4 contro la CD
  dell'incantesimo: se lo fallisce, per quel round non tira il bianco e la
  squadra non prende la tacca. Con *immagine silenziosa* (CD 15) riesce metà
  delle volte, con *affascinare* due su tre: nella battaglia campale la sua
  CD è **18**, mentre sulla mappa è il risultato della prova di Intrattenere.

**Cosa vale sul pendio, e cosa no.**

| Regola dell'assedio | Sul pendio |
|---|---|
| il +1 al bianco del primo giorno | **non vale**: non ci sono mura |
| il morale della rocca | **vale**: parte da +1, più quello che la serata ha già portato (il drago) |
| un reparto distrutto, −1 al morale | **vale**: una squadra travolta o a 0 PFU è un reparto perso, e il −1 resta per l'assedio |
| l'eroe ferito (§5) | **vale** |
| le tacche | **vale**, ma si contano per squadra |
| i guastatori nell'assedio | **non entrano**, travolti o no: non sono i reparti delle mura |

**Con tre o cinque giocatori.** Con tre, il capitano porta la quarta squadra
senza eroe, e le soglie qui sotto diventano **5** / **2-4** / **meno di 2**.
Con cinque, il quinto guida una squadra di veterani senza eroe, e le soglie
salgono a **7** / **4-6** / **meno di 4**.

**Cosa porta all'assedio.** Ogni trappola annulla una tacca **del Giorno 1 o
del Giorno 2**, nel settore che volete (§7-bis). Il numero delle trappole
decide anche la riga **Difese preparate** di `ARC08-10` §5.1: **6 o più**
«pieno», **3-5** «parziale», **meno di 3** «fallito».

**Quanto restare.** Nelle prove, con l'orda feroce: chi si ritira dopo il
secondo round porta a casa quattro trappole sicure e nessuna squadra persa.
Dopo il terzo, in media cinque trappole, una volta su tre sei o più, e una
squadra travolta ogni quattro serate. Dopo il quarto, lo stesso numero di
trappole e quasi una squadra travolta ogni volta. Chi resta fino al sesto ne
porta a casa due, e perde tre squadre su quattro. Nell'assedio ogni trappola,
fino alla sesta, vale tre o quattro probabilità su cento di tenere le mura
senza brecce.

**Il tempo.** Da quattro a sei round, una mezz'ora.

---

## 14. Il foglio dei reparti

Una facciata per giocatore, da fotocopiare. Sul retro si stampano la tabella
unica (§3), gli ordini (§4) e i gesti (§5).

```
SCHIERA DI ____________________   SETTORE ______________   FRONTE ___

REPARTO 1 ____________________   AU ___   DU ___   capacità ____________
PFU   □ □ □ □ □ □ □ □ □ □ □ □
ordine   r1 ______  r2 ______  r3 ______  r4 ______  r5 ______

REPARTO 2 ____________________   AU ___   DU ___   capacità ____________
PFU   □ □ □ □ □ □ □ □ □ □ □ □
ordine   r1 ______  r2 ______  r3 ______  r4 ______  r5 ______

REPARTO 3 (solo il capitano, modo C) ____________   AU ___   DU ___
PFU   □ □ □ □ □ □ □ □ □ □ □ □
ordine   r1 ______  r2 ______  r3 ______  r4 ______  r5 ______

EROE ______________   pf ____   gesto  r1 ____ r2 ____ r3 ____ r4 ____ r5 ____
ferito, −2 al gesto del round dopo  □

TACCHE        Giorno 1 □ □ □    Giorno 2 □ □ □    Giorno 3 □ □ □
TRAPPOLE (Giorno 1 o 2)   □ □ □ □ □ □ □ □
AIUTO DEL GIORNO (uno solo) ______________________   +1 ai dadi
MORALE DELLA ROCCA   −5 −4 −3 −2 −1  0 +1 +2 +3 +4 +5   (sui dadi al massimo ±2)
```

Per l'avanguardia basta la riga del primo reparto, con le mezze trappole
segnate accanto ai PFU.
