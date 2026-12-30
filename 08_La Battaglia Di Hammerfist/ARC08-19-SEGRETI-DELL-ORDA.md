# I segreti dell'orda — il booklet del DM

> **Per chi**: il DM. I giocatori leggono il libretto (`ARC08-18`), non questo
> file: quello che sta qui lo scoprono sul campo, quando succede.
> **Cosa c'è**: tutto quello che serve per condurre la battaglia campale, da come
> si prepara il tavolo a che cosa fare quando qualcosa va storto. Le regole sono
> nel libretto, e se i due non vanno d'accordo vince il libretto.
> **Stato**: proposta (ADR-0096), mai provata al tavolo. Le capacità sono nelle
> simulazioni di `plans/esperimenti/battaglia-campale-2026-10-21/assedio_v3.py`;
> le carte dell'avanguardia in `avanguardia.py`; urgenze e duelli in
> `plans/esperimenti/battaglia-campale-2026-12-24/`.

## Dove trovo che cosa

Leggete il libretto dal §1 al §8, poi qui i paragrafi dal §6 al §12. Al tavolo
bastano il §7, la tabella del giorno (§8) e la pagina delle urgenze (§9).

| Quando | Che cosa vi serve | Dove |
|---|---|---|
| nei giorni prima | che cosa stampare, i mazzi, chi muove chi | §6 |
| il pendio, prima serata | mazzo, sergente, tracciatore | §2 |
| a ogni round | i passi, che cosa dire, i numeri da dare | §7 |
| all'inizio del giorno | nemici e carte, round per round | §8 |
| quando la tabella dice «urgenza» | la frase, chi ci va, come finisce | §9 |
| quando qualcuno sfida un comandante | il duello, dall'inizio alla fine | §10, coi numeri del §5 |
| dopo l'ultimo round | la notte, il foglio delle perdite, la pausa | §11 |
| quando non sapete che fare | il rimedio | §12 |

---

## 1. Le capacità dei reparti dell'orda

Vengono dalle schede delle unità di `ARC08-02` §1 e §4, lette con i numeri del
libretto. Il DM non le spiega, ma dice sempre il numero del bersaglio
(«stavolta contro 32»). La prima volta racconta quello che si vede, senza
spiegare la regola.

| Reparto | Capacità | Effetto nel libretto | Fonte |
|---|---|---|---|
| **Orchi** | **Carica selvaggia** | nel round in cui arrivano sul fronte: **+1** AU e **−2** DU. Se Dara ha avuto il presagio nella Sessione 1, al round 1 del Giorno 1 non vale (`ARC08-DEF-2`, Scena 1, le leve) `[INFERRED — Il presagio di Dara toglie agli orchi sia il +1 AU sia il −2 DU?; base: «gli orchi arrivano senza slancio», ARC08-DEF-2 Scena 1, che rinvia a questa tabella]` | `ARC08-02`, unità orchi (AU +7 e DU 12 al primo round) |
| **Orchi** | **Furia** | a 4 PFU o meno: **+1** AU | `ARC08-02`, unità orchi (AU +7 a ≤4 PFU) |
| **Hobgoblin** | **Formazione tattica** | se sul fronte ci sono due o più reparti di hobgoblin (i guerrieri non contano: non marciano al tamburo), ognuno ha **+1** DU | `ARC08-02` e `ARC08-01`, unità hobgoblin |
| **Lupi e goblin** | **Sbilanciare** | il reparto nanico che hanno davanti ha **−2** al bianco, una volta sola anche con due reparti di lupi davanti | `ARC08-02`, unità worg (−2 DU al bersaglio) |
| **Giganti** | **Bombardamento** | due macigni per settore; ignora le merlature delle Mura | `ARC08-02`, giganti |

Come si raccontano, la prima volta:

- la Carica selvaggia è il muro di scudi che arretra di un passo sotto l'urto,
  e gli orchi che restano scoperti dopo;
- la Formazione tattica è il suono: gli hobgoblin avanzano al passo, al
  tamburo, e gli scudi si chiudono fra un reparto e l'altro;
- lo Sbilanciare sono i lupi che tirano le caviglie e i goblin che tagliano i
  tendini a chi cade.

## 2. L'avanguardia (Sessione 1, libretto §13)

### Il mazzo, round per round

È la versione più dura, la stessa di `avanguardia.py`. La ferocia è quella
dell'assedio: terrificante, se il DM non dice altro. I reparti hanno i numeri del
libretto §11 (all'orda terrificante, il grado di partenza dal 2026-12-25: lupi e goblin AU 10,
DU 20, PFU 10; hobgoblin AU 13, DU 23, PFU 10; i reparti d'orchi non stanno nell'avanguardia).

| Round | Carta | Cosa arriva |
|---|---|---|
| 1-2 | **I lupi cavalcati** | un reparto di lupi e goblin per squadra, che sbilancia (§1). Se cade, ne arriva un altro |
| 3 | **La pattuglia avanzata** | arrivano gli hobgoblin: il fronte di ogni squadra sale a due, e il **sergente** dà **+1** ad AU e DU di tutta l'avanguardia. Da qui ogni reparto distrutto è sostituito da un reparto di hobgoblin, senza limite: l'avanguardia è lunga quanto la pazienza del gruppo |
| 4 | nessuna | |
| 5 | **Il corno di Grimjaw** | un altro **+1** ad AU e DU di tutta l'avanguardia, +2 col sergente. Si legge il box sotto |

Il giocatore che ha scelto l'orda pesca le carte e decide su quale squadra
cadono i lupi; il DM gli dà questo paragrafo e il successivo, non il resto
del file.

> **Read-aloud (Tolkien lead) — il corno.** *Dalla cresta viene un suono
> lungo, basso, che non è di un animale. Le file degli hobgoblin si fermano
> tutte insieme, e poi ripartono più in fretta. Laggiù, in piedi sulla
> cresta, un orog con una benda nera guarda verso le mura e non si muove.
> Che fate?*

Grimjaw non si sfida e non si colpisce: la cresta è a 400 m, oltre la
portata dell'arco di Dara (330 m). Guarda, e ricorda chi ha visto.

### Il sergente

Si può **Sfidare** dal round 3 (libretto §13): l'eroe lascia la squadra per
un round e lo affronta sulla mappa del pendio. Ha **50 pf**; quando ne ha
perso la metà fugge, come un comandante, e il suo +1 esce dall'avanguardia; ma non è un comandante
dell'assedio, e la sua fuga non dà il +2 al morale (libretto §13). Se muore
nel duello vale lo stesso. La retroguardia è un'altra
cosa: copre la ritirata e non porta al duello.

È lo stesso sergente della postazione degli scout nella ricognizione. Se lì
è morto o è stato preso, la carta del round 3 arriva **senza il suo +1**.

**Il sergente** · *hobgoblin bladebearer* di *Red Hand of Doom* (D&D 3.5,
⚠️ **non SRD**), dal PCGen `hobgoblin bladebearer 6 liv longsword`, con
l'armatura completa al posto della corazza di piastre +1 · GS 6 · hobgoblin
guerriero 6°, Medio, LM · Iniz +4 · scurovisione 18 m · Ascoltare +1,
Osservare +1 · CA **21** (armatura completa +8, Des +1 fino al tetto
dell'armatura, anello di protezione +1, Difesa con Due Armi +1), contatto 12,
colto alla sprovvista 20 · pf **50** (6d10+12) · Temp +7, Rifl +6, Vol +5 ·
velocità 6 m · *spada lunga +1* +11/+6 (1d8+6, 19-20); con due spade +9/+4
(1d8+6, 19-20) e *spada lunga perfetta* +9/+4 (1d8+3, 19-20) · For 16, Des
18, Cos 15, Int 10, Sag 12, Car 8 · Combattere con Due Armi, Combattere con
Due Armi Migliorato, Difesa con Due Armi, Arma Focalizzata e Arma
Specializzata (spada lunga), Volontà di Ferro, *Oversized Two-Weapon
Fighting* (⚠️ non SRD, *Complete Warrior*: la seconda spada lunga conta come
arma leggera) · due pozioni di *cura ferite moderate*, il corno · lingue
Comune, Goblin.
*Nota di conto*: l'armatura completa toglie 6 a Scalare, Saltare, Muoversi
Silenziosamente e Acrobazia del PCGen (Scalare +3, Muoversi Silenziosamente
+3, Acrobazia +0) e porta la velocità da 9 a 6 m. La scheda del Bestiario
`hobgoblin-sergente-cr5` (guerriero 5°, 37 pf) è il sergente di un reparto
qualunque; questo è più forte, e vale solo per l'avanguardia.

### La ricognizione: pattuglia e scout

Gli statblocchi della Sessione 1, scena della ricognizione. Fonti nell'ordine
del DM: le schede di *Red Hand of Doom* sono D&D 3.5 ma ⚠️ **non SRD**
(PCGen in `Bestiario/pregen-pcgen/png_La_mano_rossa_del_destino/`, trascritte
in `Bestiario/mostri/`).

**Goblin cavalcatore di worg** (×3, la pattuglia) · *goblin worg raider*,
non SRD · GS 5 · goblin guerriero 5°, Piccolo, LM · Iniz +4 · scurovisione
18 m · Ascoltare +1, Osservare +3, Nascondersi +9, Muoversi Silenziosamente
+9, Cavalcare +17 · CA 19, contatto 15, colto alla sprovvista 15 · pf 42
(5d10+10) · Temp +7, Rifl +6, Vol +2 · *arco corto composito perfetto* +12
(1d4, ×3), entro 9 m +13 (1d4+1); *scimitarra perfetta* +7 (1d4, 18-20) ·
Tiro in Sella, Combattere in Sella, Tiro Ravvicinato, Tiro Preciso, Arma
Focalizzata (arco corto) · lingue Comune, Draconico, Goblin.

**Worg** (×3, le cavalcature) · scheda del Bestiario `worg-cavalcatura-cr2`,
avanzato a 6 DV (⚠️ potenziamento: l'SRD dà 4 DV e 30 pf) · GS 2 · bestia
magica Media, NM · Iniz +2 · scurovisione 18 m, visione crepuscolare,
**fiuto** (sente chi passa entro 9 m; 18 m se il vento gli porta l'odore, 4,5 m se chi passa è sottovento) · Ascoltare +7,
Osservare +7, Nascondersi +4, Muoversi Silenziosamente +7, Sopravvivenza +2
(+6 seguendo col fiuto) · CA 14 · pf 51 · Temp +7, Rifl +7, Vol +4 ·
velocità 15 m · morso +9 (1d8+4) e **sbilanciare** gratuito (+3) · Allerta,
Attacco Naturale Migliorato (morso), Robustezza Migliorata (⚠️ non SRD).

La pattuglia intera: EL 9 (tre GS 5 fanno 8,2; i tre worg GS 2 la portano a 9,0).

**Hobgoblin regolare** (×9, la postazione degli scout) · *hobgoblin
regular*, non SRD · GS 2 · hobgoblin combattente 3°, Medio, LM · Iniz +1 ·
scurovisione 18 m · Ascoltare +3, Osservare +2 · CA 19 (cotta di maglia
perfetta, scudo pesante +1), contatto 11, colto alla sprovvista 18 · pf 23
(3d8+6) · Temp +6, Rifl +3, Vol +1 · velocità 6 m · *spada lunga perfetta*
+6 (1d8+1, 19-20); arco lungo composito (+1) +4 (1d8+1, ×3) · Allerta, Arma
Focalizzata (spada lunga) · *mantello della resistenza +1*, una pozione di
*cura ferite moderate* · lingue Comune, Goblin.

Gli scout sono nove più **il sergente** qui sopra: EL 9 circa (9,4). Pattuglia e
scout insieme: EL 11 circa (11,2). Con tre pregen gli scout sono sei più il
sergente.

### Il tracciatore dell'avanguardia

Una riga per squadra, fino a due reparti nemici ciascuna. Si copia su un
foglio e si cancella a matita.

| Squadra | Nemico 1 · PFU | Nemico 2 · PFU | Tacche | Mezze trappole | Travolta |
|---|---|---|---|---|---|
| Yrsa o Borin (Guardia) | ______ □□□□□□□□□□ | ______ □□□□□□□□□□ | □□□ | □□□□□□ | □ |
| Dara (balestrieri) | ______ □□□□□□□□□□ | ______ □□□□□□□□□□ | □□□ | □□□□□□ | □ |
| Harbek (veterani) | ______ □□□□□□□□□□ | ______ □□□□□□□□□□ | □□□ | □□□□□□ | □ |
| Nala (veterani) | ______ □□□□□□□□□□ | ______ □□□□□□□□□□ | □□□ | □□□□□□ | □ |
| capitano (veterani) | ______ □□□□□□□□□□ | ______ □□□□□□□□□□ | □□□ | □□□□□□ | □ |

<!-- storico -->Fino al 2026-11-14 la terza squadra era di «Thorin»: il pregen chierico si chiama Harbek Runaforte per scelta del DM (card del 14/11).<!-- /storico -->

Sotto: round □□□□□□ · sergente in campo □ · sergente fuggito □ · corno □ ·
morale della rocca ____.

## 3. Le scelte fra numeri che non si accordavano

La ricerca nell'arco ha trovato fonti che si contraddicono. Il libretto ha
preso queste, e le altre restano dove sono senza correzioni in questo
giro.

| Cosa | Le versioni | Scelta del libretto |
|---|---|---|
| Massi dei giganti | AU +14 (`ARC08-02` fino al 2026-11-09: era l'attacco col randello), +8 (il masso dell'SRD: BAB +9, Des −1, taglia −1, +1 razziale; ADR-0118), 3d8 dal gomito della strada a ~100 m, incremento 36 m (`Mappe` L2), 2d8+12 (scontri, fino al 2026-12-26) | **due macigni per settore a d20 + 9** (+8 e il morale +1 dei giganti). Fino al 2026-11-09 la carta era un macigno a d20 + 14; la simulazione `tre_giorni.py` dà la stessa battaglia con le due forme (orda feroce, nessuna breccia: 50% prima, 54% ora; posizioni tenute 74% e 73%), mentre un macigno solo a +9 la rende più facile (61%) |
| Riserva | 30 nani senza postazione nel cortile esterno, che il DM manda alla breccia (DM, 2026-10-22; `Mappe` L2, MAPPA 2) | nel libretto (§1) entra nel settore che cede come terzo reparto della schiera, e non torna indietro `[CANONE — DM 2026-11-04, P16, la ritirata e i tunnel]` |
| Baliste | 10 con AU +10 (`ARC08-01`, `ARC08-02`, `ARC08-03` e MAPPA 2, allineati il 2026-12-22 per scelta del DM; il +10 è il conto del mastro artigliere, ADR-0118), 12 (archivio) | **un tiro per torre a round**, d20 + 10, perché nel libretto le altre stanno sui settori senza giocatore. Sulla mappa ogni torre ne ha due: la seconda è di scorta `[INFERRED — Nel libretto la seconda balista di ogni torre è di scorta e non tira?; base: libretto §7-bis, «una balista»; MAPPA 2, 2 baliste per torre; le simulazioni contano un tiro per torre]`. Contro il drago, al sorvolo, tirano tutte e due (`ARC08-DEF-2`, Scena 2): è un tiro sulla mappa, non un round di libretto |
| Carica | +2 att/−1 CA, +2 att/+2 danni/+1 morale (due righe di `mass_combat_guide_Dm.md`) | l'ordine **Caricare**: +2 al rosso, −2 al bianco |
| Comandare | Car CD 15 (`ARC08-02`), Diplomazia CD 18 (`ARC08-01`) | il gesto **Comandare** senza prova |
| Trappole | 2d6, +2 danni, 4d6 ×3, −2 CA in quattro file | una trappola **annulla una tacca del Giorno 1 o del Giorno 2**, nel settore che i giocatori vogliono |
| Morale | scala ±5 (`ARC08-02`), ±4 (variante 2d6), −6 (`Mappe` L3) | scala ±5, sui dadi al massimo ±2 (libretto §6) |
| Morale all'alba del Giorno 1 | +1 (libretto fino al 2026-12-24), il numero lasciato dalla Sessione 1 (`ARC08-DEF-2` §0-bis) | quello lasciato dalla Sessione 1; **+1** se non è stata giocata `[INFERRED — All'assedio si parte dal morale lasciato dalla Sessione 1, e da +1 solo se non è stata giocata?; base: ARC08-DEF-2 §0, «se la scheda manca», e §0-bis, «Il morale della rocca»]` |
| Quando vale il morale perso | nessuna fonte lo dice | dal conto in poi: i dadi del round usano per tutti il morale dell'inizio (libretto §2). C'è un'eccezione sola. Se un'urgenza va male e fa scendere il morale, il morale cambia prima dei tiri e vale già per quei tiri. Così fa anche il simulatore (`urgenze.py`) `[INFERRED — Il morale perso in un round vale dal conto in poi, per tutti i settori?; base: libretto §10, «si tira tutti insieme»]` |
| Olio bollente | non c'è in nessun file | non c'è nemmeno qui |

Le strutture (mura 1.800 pf in `ARC08-02` contro 240 in `Mappe` L2) restano
fuori dal libretto: la breccia si misura con le tacche, non con i pf delle
mura. Il **cancello ha 200 pf** `[CANONE — DM 2026-10-21]`: valgono nei
combattimenti sulla mappa coi PG. I giocatori nel libretto non li vedono; voi li contate alla
pausa (§11).

## 4. Il mazzo, la ferocia e le carte (era il §12 del libretto)

Stava nel libretto dei giocatori; dal 2026-10-21 sta qui, perché il libretto dice che quello che l'orda sa fare i giocatori lo scoprono sul campo `[CANONE — DM 2026-10-21]`.

**Il mazzo dell'orda.** Ogni giorno, per ogni settore, quattordici reparti
mescolati: sei di hobgoblin, quattro di guerrieri, tre d'orchi, uno di lupi.
Si pesca a caso. Quello che resta nel mazzo a fine giorno non torna.

**La ferocia.** Un numero solo, da dire prima della battaglia, che si somma
ad AU e DU di tutti i reparti dell'orda. Le percentuali sono dalle prove con
il terreno, le capacità, le baliste e da tre a sei trappole.

Dal 2026-12-25 la ferocia normale è **terrificante** (default): i numeri del libretto §11 sono già quelli di terrificante, e il DM non somma nulla. Per scendere di grado si sottrae, come sotto. Misure del 2026-12-25 (`plans/esperimenti/battaglia-campale-2026-12-24/`, schema C2, politica «stato», 3 semi × 4.000; «bene» = gioco buono, «caso» = gioco a caso):

| Orda | AU e DU rispetto al libretto §11 | Senza brecce G1-2, bene / caso | Breccia nel G3, bene / caso |
|---|---|---|---|
| **Normale** | −2 | 93,7 / 50,4 | 17,2 / 70,8 |
| **Feroce** | −1 | 84,7 / 29,9 | 34,5 / 87,0 |
| **Terrificante** (default) | come in §11 | 70,0 / 12,7 | 56,7 / 96,9 |

Con le trappole che valgono il primo e il secondo giorno, ognuna fino alla
sesta toglie all'orda feroce tre o quattro probabilità su cento di aprire una
breccia. Negli script la ferocia ha un numero: normale = 1, feroce = 2,
terrificante = 3.

**Le carte dell'orda.** Una per round al massimo, in un settore a scelta;
solo i giganti tirano in tutti i settori. Il round in cui si giocano è al §8.
Le simulazioni del 2026-12-24 le contano tutte, coi duelli presi dalle tabelle
di `ARC08-DEF-2`; al tavolo non le ha ancora provate nessuno. Le capacità
dell'orda sono al §1.

| Giorno | Carta | Effetto |
|---|---|---|
| 1-2 | **I giganti** | round 2: **due macigni per settore** (otto giganti, quattro settori). Per ognuno il DM tira d20 + 9 contro la DU di un reparto del settore, anche lo stesso (la DU ha il morale e, il primo giorno, il +1 delle mura intatte; le merlature delle Mura non contano). Il 9 è già tutto: +8 il masso, +1 il morale dei giganti (`ARC08-DEF-2`, Scena 2). I giocatori non tirano il bianco; si usa la colonna del rosso: i PFU li perde il reparto colpito |
| 1-2 | **Gorthak al cancello** | comandante: il Cancello può **Sfidare**. Finché c'è, il fronte del Cancello sale di uno |
| 1-2 | **La palla di fuoco** | 1d4+1 PFU a un reparto; il giocatore tira d20 + 5 contro 16, se riesce dimezza |
| 2 | **La breccia del cancello** | non occupa un round: dall'inizio del giorno il fronte del Cancello è 4, e 5 finché c'è Gorthak |
| 2-3 | **Grimjaw e la guardia nera** | comandante: si può **Sfidare**. Finché c'è, i reparti dell'orda nel suo settore hanno **+1** ad AU e DU (§5) |
| 3 | **Il soffio** | round 2: ogni reparto sulle Mura perde 1d4 PFU (§5, il drago) |
| 3 | **La ritirata** | non occupa un round: il terzo giorno ha quattro round, poi tutti verso il Cuore della Montagna |

**Cosa si legge nella tabella dei bonus** (`ARC08-10-ESITI-E-CONTINGENZE.md`
§5) alla fine dell'assedio:

| Obiettivo | Pieno | Parziale | Fallito |
|---|---|---|---|
| **Breccia contenuta** (§5.2) | nessuna breccia nei giorni 1 e 2 | una | due o più |
| **Comandanti logorati** (§5.2) | Gorthak e Grimjaw fuggiti feriti o abbattuti (`ARC08-DEF-2`, §0-bis, «Il comandante a 0 pf o meno») | uno dei due (Grimjaw ricacciato dal Re non conta) | nessuno |
| **Cantitrici protette** (§5.2) | le Mura non cedono il giorno 2 | cedono al round 4 o 5 | cedono entro il round 3 |
| **Posizioni tenute** (§5.3) | alla ritirata restano tre quarti dei reparti o più | da un terzo a tre quarti | meno di un terzo |
| **Re Thorek** ed **evacuazione** (§5.3) | come nel master, nella resistenza al Cuore | | |

Le Cantitrici sono un obiettivo, non una carta: si annunciano all'alba del
secondo giorno. Nel modo A le righe di massa sono **parziali**, e contano solo
i combattimenti sulla mappa.

## 5. Le schede di battaglia dei comandanti e del drago

Quello che serve al DM quando la carta è in gioco. I numeri vengono da
`ARC08-DEF-2` (Scene 2, 4 e 6, Appendice A), dove stanno le regole intere;
La scheda di Gorthak è in `ARC08-DEF-2`, Appendice A.1 (CA 25, 202 pf, due stelle del
mattino +21/+16/+11, 2d6+10 l'una), e la sua entrata nella Scena 2. Quelli di Fauci e del cavaliere sono i più
recenti, scelti dal DM il 2026-12-23.

Nessuno di loro è un reparto: non ha AU, DU e PFU e non occupa un posto sul
fronte. Quando la sua carta dice che il fronte sale di uno, il posto in più va a un reparto del mazzo. Contro un comandante c'è solo il gesto **Sfidare**: reparti, gesto Combattere e baliste non lo colpiscono (§12). Così si gioca stasera, finché il DM non risponde alla domanda
`[INFERRED — Un comandante si può colpire anche coi rossi dei reparti e col gesto Combattere, e con che DU?; base: libretto §5, che dà solo Sfidare; ARC08-DEF-2 non dà a nessuno di loro AU, DU e PFU]`.

### Grimjaw

| | |
|---|---|
| **Entra** | Giorno 2, round 1, nel settore che ha preso più tacche ieri; a pari, dove ci sono meno reparti; a pari ancora, alla Torre Est. Giorno 3, round 1, se il DM gioca la carta: dove il Giorno 2 non è stato sfidato o da dove è fuggito, coi pf che la notte gli ha lasciato |
| **Nel round di battaglia** | i reparti dell'orda nel suo settore hanno **+1** ad AU e DU. Con l'orda terrificante il bianco si tira contro **36** (hobgoblin), **32** (guerrieri, orchi), **33** (lupi); la Carica selvaggia e la Furia si aggiungono come sempre |
| **Un attacco suo ai reparti** | nessuno `[INFERRED — Nel round di battaglia Grimjaw toglie PFU di persona, oltre al +1 che dà ai suoi?; base: ARC08-DEF-2, Scena 4, che gli dà solo il +1]` |
| **Nel duello** | CA 27, 122 pf; *spada bastarda* +24/+19/+14 (1d10+10, 17-20). Dal round di combattimento 2, in Furia: +28 pf, +26/+21/+16 (1d10+12). Presenza: Volontà CD 19, o −2 a colpire entro 9 m |
| **Sotto 61 pf** | ripiega dietro la guardia: **+2** al morale della rocca, la carta esce per quel giorno |
| **Sotto 30 pf, o se cade Fauci** | si ritira del tutto e torna fra i suoi. Se succede nel duello, il **+2** è quello del ripiego e non si conta due volte. Il Giorno 3, se giocate la carta, torna nel settore da cui è fuggito, coi pf che la notte gli ha lasciato. È la regola provvisoria di `ARC08-DEF-2`, Scena 4: usatela stasera, la conferma del DM manca ancora |
| **A 0 pf o meno** | abbattuto: **+2** al morale della rocca, al posto di quello della fuga. La carta esce dall'assedio. Il −3 dell'orda si segna sulla scheda della serata e non tocca i dadi del libretto |
| **Se nessuno lo sfida** | Giorno 2: alla fine del round 2 lo ricaccia il Re, a racconto. La carta esce per quel giorno, **senza** il +2, e il Re prende 4d10+20 danni. Giorno 3: al corno del drago, round 2, la guardia lo porta via, senza il +2 |
| **Da rivedere** | il duello del Giorno 3 resta com'è scritto qui e in `ARC08-DEF-2`, Scena 6, fino alla prova del 6 gennaio. Poi si rivede coi resoconti |

### La guardia nera

| | |
|---|---|
| **Entra** | con Grimjaw: quattro orog, sulla sua stessa carta |
| **Nel round di battaglia** | niente di suo: non riempie il fronte e non tira `[INFERRED — Nel round di battaglia la guardia nera toglie PFU o occupa un posto sul fronte?; base: ARC08-DEF-2, Scena 4, che alla carta dà solo il +1; quattro soldati non fanno un reparto da dieci (libretto §1)]` |
| **Nel duello** | CA 21, 45 pf l'uno; *ascia bipenne* +14/+9 (1d12+12), con Attacco Poderoso +11/+6 (1d12+18). Due davanti chiudono la cima e due stanno ai lati di Grimjaw: per arrivare a lui prima si abbatte uno dei due davanti |
| **Quando smette** | mai. Se Grimjaw ripiega, lo copre e resta indietro. Se cade, due lo riportano fra i suoi e gli altri coprono la ritirata fino alla morte; se ne resta uno, lo trascina da solo; se non ne resta nessuno, Grimjaw resta dov'è caduto |

### Le dieci guardie del capitano

| | |
|---|---|
| **Entrano** | mai nei tre giorni di libretto. Sono dell'ondata finale della 3A, round 12, e solo se Grimjaw è stato abbattuto: vengono col capitano minore |
| **Nel round di battaglia** | niente `[INFERRED — Se il DM vuole le dieci guardie in un settore del libretto, quali AU, DU e PFU hanno?; base: nessuna: ARC08-DEF-2 le usa solo sulla griglia, e dieci soldati farebbero un reparto (libretto §1)]` |
| **Sulla griglia** | la scheda della guardia nera qui sopra; il capitano, `Bestiario/mostri/hobgoblin-captain-cr8.md` |
| **Quando smettono** | non sfidano nessuno: al turno del capitano, round 13, escono con lui dalla porta di mithral |

### Fauci di Palude e il cavaliere

| | |
|---|---|
| **Giorno 1, round 4 · il sorvolo** | sopra la Torre Ovest, dopo la palla di fuoco. **Un solo reparto** di balestrieri della torre perde **1d4 PFU**, senza tiro `[CANONE — DM 2026-12-24, card sul sorvolo: un reparto solo]`; se sono due, quale lo decide un dado, pari o dispari. Gli eroi entro 90 m tirano Volontà CD 25: chi fallisce ha **−2** al gesto. Dara e chi è sulla torre prendono anche il soffio, 16d4 di acido, Riflessi CD 29 dimezza |
| **La risposta degli eroi** | un'azione contro il drago al posto del gesto. Se gli toglie almeno 1 pf, **+1** al morale della rocca |
| **Giorno 3, round 2 · il soffio** | ogni reparto sulle Mura perde **1d4 PFU**. Poi suona il corno del drago e la Scena 6 si gioca sulla mappa: quel round i reparti lo tirano da soli |
| **Se il Re cade sul cancello** | **−2** al morale della rocca, per i round 3 e 4 |
| **Con i rossi, i gesti e le baliste del libretto** | non si colpisce: non è un reparto. Le baliste contro di lui tirano sulla mappa, +8 (`ARC08-DEF-2`, Scena 2) |

**Sulla mappa · Fauci**, GS 16: CA 40 con *armatura magica*, 36 senza (col corredo; `ARC08-DEF-2`, A.5),
contatto 10; 337 pf; Tempra +24, Riflessi +19, Volontà **+20**; RD 10/magia, RI
22. Soffio, 16d4 di acido, Riflessi CD 29 dimezza: a ogni soffio sceglie la
linea di 30 m (poi aspetta 1d4 round) o, con *Shape Breath*
`[Private source — Draconomicon]`, il **cono di 15 m** (poi 1d4+1)
`[CANONE — DM 2026-12-23, Shape Breath al posto di Volontà di Ferro]`. *Dissolvi
magie*: d20 + 7. A terra: morso +34 (2d8+10), artigli, ali e coda +31. Sotto
~230 pf se ne va.

**Sulla mappa · il cavaliere**, hobgoblin Guerriero 7 / Guardia Nera 4, GS 11
`[CANONE — DM 2026-12-23, card «cavaliere di Fauci»]`: CA 23, 21 senza scudo; 104
pf; Tempra +15, Riflessi +6, Volontà +6. *Lancia da cavaliere +1* +17/+12/+7
(1d8+7, ×3). In carica, con due mani, *forza del toro* e Punire il Bene: +21,
3d8+66 (critico 5d8+110) con Attacco Poderoso a −3; +24, 3d8+48 senza. Aura di
Disperazione: −2 ai tiri salvezza entro 3 m.

⚠️ `ARC08-DEF-2` (§0-bis, Scena 6, A.5 e A.6) porta ancora i numeri di prima:
Volontà +22, cono di 18 m una volta al giorno, cavaliere GS 10 con 95 pf e lancia +16.
Finché non sono allineati, valgono quelli di qui.

## 6. Prima della serata

### Che cosa mettere sul tavolo

| Cosa | Quante | Dove si trova |
|---|---|---|
| scheda e carta dei poteri di ogni eroe | una a testa | `ARC08-15` |
| foglio dei reparti, col riepilogo del round sul retro | uno a testa per ogni giorno | libretto §14 e §15 |
| foglio delle perdite | uno a testa per ogni giorno | libretto §14 |
| il vostro foglio dei nemici | uno per giorno | qui sotto |
| un d20 rosso, un d20 bianco, un d4 e qualche d6 | per ogni giocatore | |
| segnalini | 8 reparti nanici, 3 di riserva, 12 reparti dell'orda, un comandante, gli eroi | |
| la pianta della fortezza | una, in mezzo al tavolo | Handout 7 di `ARC08-15` |
| la mappa del duello | una | MAPPA 2A, `ARC08-DEF-2`, Appendice B |
| `ARC08-DEF-2`, aperto sul giorno che si gioca | uno | i box da leggere stanno lì |

**I mazzi.** Quattro per giorno, uno per settore, da quattordici carte: sei
hobgoblin, quattro guerrieri, tre orchi, uno di lupi. Con due mazzi di carte da
gioco si fanno tutti e quattro: 24 picche sono gli hobgoblin, 16 fiori i
guerrieri, 12 cuori gli orchi, i 4 jolly i lupi. Mescolate ogni mazzo da solo e
tenetelo coperto. Ogni giorno si rifanno da capo.

**Il foglio dei nemici.** Uno per giorno. A ogni reparto che entra scrivete
sigla (H, G, O, L) e PFU, poi cancellate e riscrivete il numero che resta.

```
GIORNO ___     ROUND  □ □ □ □ □     MORALE ____     TRAPPOLE ____

               nemico 1   nemico 2   nemico 3   nemico 4   nemico 5   tacche
CANCELLO       ___ ____   ___ ____   ___ ____   ___ ____   ___ ____   □ □ □
MURA           ___ ____   ___ ____   ___ ____                         □ □ □
TORRE OVEST    ___ ____   ___ ____                                    □ □ □
TORRE EST      ___ ____   ___ ____                                    □ □ □

URGENZA 1  round ___  chi è via ______________  risolta □  lasciata □
URGENZA 2  round ___  chi è via ______________  risolta □  lasciata □
COMANDANTE  settore __________  pf ____  fuggito □  abbattuto □
CANCELLO, pf ____     RISERVA rimasta □ □ □     RE, pf ____
```

### Chi muove chi

La tabella dei settori e delle sostituzioni è nel libretto, §1, ed è quella che
vale. Nel vostro gruppo:

| Settore | Reparti | Fronte del Giorno 1 | Eroe | Chi lo muove |
|---|---|---|---|---|
| Cancello | due di Guardia del Cancello | 3 | Yrsa, portastendardo | un giocatore |
| Mura | due di veterani | 3 | Harbek, chierico | un giocatore |
| Torre Ovest | due di balestrieri | 2 | Dara, ranger | un giocatore |
| Torre Est | due di veterani | 2 | Nala, barda | un giocatore |

**Borin e Ragnhild li muovete voi.** Nella battaglia dei reparti stanno in
linea: niente settore, niente dadi, niente gesti, niente urgenze, niente punto
eroe. Sulla mappa combattono e aiutano senza rubare la scena. Dove stanno,
scena per scena, è nella tabella «L'eroe del DM» di `ARC08-DEF-2`, §0-bis; come
combattono, in `ARC08-01`, «Se un giocatore non vuole guidare un eroe».

**Se una sera manca un giocatore:**

| Manca chi gioca | Il settore |
|---|---|
| **Yrsa**, **Harbek** o **Nala** | passa a Ragnhild, se un giocatore accetta di muovere anche lei. Se no lo tiene un capitano del re: niente tiri per tutto il giorno, e a sera un d6. Con 1-2 il settore ha ceduto (libretto §9) |
| **Dara** | resta suo, e la muovete voi, con ordini, gesto e dadi. I suoi reparti non si scambiano, e il punto eroe non lo spende |

**Se un giocatore prende Borin o Ragnhild**, il bonus per Combattere è **+21**
per Borin, **+22** nel round in cui usa la Postura Difensiva, e Borin non ha il
gesto Incantesimo. Ragnhild ha **+5**, e il suo gesto è l'Incantesimo.

### Le decisioni da prendere prima

1. **Quanto si gioca.** Di norma un giorno d'assedio a serata (libretto §12). I
   tempi di `ARC08-DEF-2`, §0, sono ancora quelli dei tre giorni in una sera
   sola: servono per la durata di ogni scena, non per il totale.
2. **La ferocia.** Terrificante, se non avete un motivo per cambiare (§4). Si dice
   prima di cominciare, e si cambia solo coi rimedi del §12.
3. **Il morale di partenza.** Quello scritto sulla scheda della Sessione 1. Se
   la scheda manca, **+1**.
4. **Le leve della Sessione 1.** Trappole, presagi, ricognizione: la tabella è in
   `ARC08-DEF-2`, Scena 1. Copiate sul foglio dei nemici solo quelle che avete.

**Un nome per reparto.** Prima del primo round chiedete a ognuno come si chiama
un soldato di ogni suo reparto, e una cosa che fa sempre. Lo scrivono accanto al
reparto. Quando quel reparto perde PFU, dite che cosa succede a lui. È un
consiglio, non una regola.

---

## 7. Il round, passo per passo

I quattro passi sono quelli del libretto, §2. Qui c'è la vostra parte.

| Passo | Che cosa fate | Che cosa dite |
|---|---|---|
| **1 · L'orda avanza** | togliete i reparti distrutti; pescate dal mazzo di ogni settore finché il fronte è pieno; giocate la carta del round (§8); annunciate l'urgenza | il box, se c'è; poi, settore per settore, chi è arrivato; poi la carta e il suo effetto; per ultima l'urgenza |
| **2 · Gli ordini** | aspettate. Date un tempo: due minuti bastano, urgenza compresa | *«Un ordine per reparto, un gesto per l'eroe, chi affronta chi. Quando avete scritto tutti, si tira.»* |
| **3 · I tiri** | prima fate cadere l'effetto di un'urgenza andata male che scade in questo round. Se un'urgenza va male e fa scendere il morale, il morale cambia prima dei tiri e vale già per quei tiri. Poi dite i numeri. Di vostro tirate i tiri salvezza dei nemici, d20 + 4 | *«Rossi contro 23. Bianchi contro 35.»* Un numero per ogni nemico, sempre ad alta voce. Si tira un bianco per ogni nemico in piedi: se sono più dei reparti, un reparto ne tira due (libretto §2) |
| **il duello, se c'è** | si gioca sulla mappa quando tutti hanno tirato (§10) | |
| **4 · Il conto** | segnate i PFU dei nemici; tacche; morale | quanti PFU restano a ogni nemico, quante tacche ha ogni settore, il morale nuovo e perché è cambiato |

**L'ordine del conto.** PFU, tacche, trappole, brecce, morale. Una schiera che, con l'eroe e la balista, ha tolto meno di **2 PFU** prende una tacca, e il gruppo può annullarla subito
con una trappola, il primo e il secondo giorno. Un reparto vostro distrutto toglie 1 di morale. Alla terza il settore cede: morale −2, il gruppo sceglie un reparto della riserva, morale +2. Quel reparto
comincia a combattere il giorno dopo.

### I numeri da dire

Con l'orda terrificante, i numeri stampati. Con la feroce togliete 1 a tutti, con la normale 2.

| Nemico | PFU | Rosso: arrivare a | Bianco: arrivare a | Quando cambia |
|---|---|---|---|---|
| **Hobgoblin** | 10 | **23** | **35** | rosso **24** se sul fronte ce ne sono due reparti o più |
| **Guerrieri** | 11 | **21** | **31** | mai |
| **Orchi** | 8 | **17** | **31** | nel round in cui arrivano, rosso **15** e bianco **32**. Con 4 PFU o meno, bianco **32**; se sono appena arrivati e già ridotti così, **33** |
| **Lupi e goblin** | 10 | **20** | **32** | il reparto nanico che hanno davanti ha −2 a tutti i suoi bianchi: ditegli numeri più alti di 2 |

- **Con Grimjaw nel settore**: tutti i numeri di quel settore salgono di 1.
- **Il +1 dei balestrieri, delle mura e del morale** lo sommano i giocatori: non
  mettetelo voi nel numero.
- **I tiri della prima volta.** Quando una capacità scatta la prima volta,
  raccontate quello che si vede (§1) e date il numero. Non spiegate la regola.

### Quando il tavolo rallenta

- Un settore cui nessun tiro può più cambiare l'esito del round si chiude con
  una frase. Vale solo se è impossibile, non se è improbabile.
- Nel round 1 chiamate i passi uno alla volta. Dal round 2 il tavolo va da solo.
- Chi ha finito i suoi tiri conta le perdite del vicino.

---

## 8. I tre giorni, round per round

**Quanti nemici mettere.** Il numero è il fronte: si riempie dal mazzo a ogni
inizio di round. Che cosa esce lo decide il mazzo.

| Settore | Giorno 1 | Giorno 2 | Giorno 3 |
|---|---|---|---|
| **Cancello** | 3; **4** finché c'è Gorthak | 4; **5** finché c'è Gorthak | 4 |
| **Mura** | 3 | 3 | 3 |
| **Torre Ovest** | 2 | 2 | 2 |
| **Torre Est** | 2 | 2 | 2; **1** se il Coro delle Cantitrici ha fatto crollare la rampa (`ARC08-DEF-2`, Scena 4) |

Quando il fronte scende non si toglie nessuno dal campo: si smette di
rimpiazzare i caduti finché il numero è giusto. Se il mazzo di un settore
finisce, lì non arriva più nessuno fino a sera.

Le carte si giocano al passo 1, prima degli ordini. I box sono in
`ARC08-DEF-2`, nella scena indicata. L'ultima colonna dice come va se i
giocatori lasciano fare.

### Giorno 1 (Scene 1 e 2)

Prima del round 1: il box dell'alba, le leve, le regole di urgenze, sfida e notte (libretto §12, §5 e §8),
chi difende cosa. Mura intatte: +1 al bianco per tutti, lo sommano i giocatori.

| Round | Che cosa giocate | Che cosa leggete o dite | Se nessuno interviene |
|---|---|---|---|
| **1** | nessuna carta. Valgono le leve del round 1 | il box «il primo urto» | solo i dadi dei settori |
| **2** | **I giganti**: due macigni per settore, d20 + 9 contro la DU di un reparto (con il morale e, il primo giorno, il +1 delle mura), e la tabella del rosso. I giocatori non tirano il bianco. Saltano se la ricognizione è stata «pulita» | il box «i giganti» | le perdite dei macigni |
| **3** | **Gorthak al cancello**, e **urgenza 1** (§9) | il box di Gorthak, poi la frase dell'urgenza | al round 4 morale −2, e un reparto del Cancello perde 2d4 PFU |
| **4** | **La palla di fuoco** sul settore con più reparti in piedi: 1d4+1 PFU a un reparto; il giocatore tira d20 + 5 e con 16 dimezza. Poi **il sorvolo** (§5) | il box «il cielo sopra le torri» | un reparto di balestrieri perde 1d4 PFU |
| **5** | **urgenza 2** (§9) | la frase dell'urgenza; è l'ultimo round: dopo il conto l'orda si ritira | un reparto della Torre Ovest perde 1d4 PFU |

### Giorno 2 (Scena 4)

Prima del round 1: il box dell'alba, e dite in chiaro l'obiettivo. *«Le
Cantitrici sono sulle Mura. Se le Mura reggono fino a sera, ci saranno ancora
quando servirà.»* Il +1 delle mura intatte non c'è più; le Mura hanno il +1 delle
merlature finché non cedono.

| Round | Che cosa giocate | Che cosa leggete o dite | Se nessuno interviene |
|---|---|---|---|
| **1** | **Grimjaw e la guardia nera**, nel settore che ieri ha preso più tacche; a pari, dove ci sono meno reparti; a pari ancora, alla Torre Est | il box «la rampa, Grimjaw» | il suo settore combatte contro numeri più alti di 1 |
| **2** | **I giganti**, come ieri ma senza il +1 delle mura. **Urgenza 1** (§9) | la frase dell'urgenza | la Torre Est prende una tacca. A fine round il Re ricaccia Grimjaw, a racconto: niente +2 |
| **3** | **Gorthak al cancello**, se ha più di 101 pf. Se no, o se è stato abbattuto, **la palla di fuoco** | *«È di nuovo lui, sul ponte. Chi tiene il Cancello può sfidarlo.»* | il Cancello ha un nemico in più |
| **4** | **La palla di fuoco** sulle Mura, e **urgenza 2** (§9) | la frase dell'urgenza | al round 5 le Mura prendono una tacca, e morale −1 |
| **5** | nessuna carta | se le Mura reggono, al conto il box «le Mura, al tramonto» | |

### Giorno 3 (Scena 6)

Quattro round. Le trappole non valgono più. Prima del round 1: il box del Re che
scende, poi quello del cancello. Il cancello cade, ma non è una breccia: il
settore combatte nell'androne. Se la mina sotto una torre non è stata fermata
(`ARC08-DEF-2`, Scena 5), quella torre cede adesso, prima di tutto il resto.

| Round | Che cosa giocate | Che cosa leggete o dite | Se nessuno interviene |
|---|---|---|---|
| **1** | **Grimjaw**, se non è stato abbattuto: nel settore dove ieri non è stato sfidato o da dove è fuggito. **Urgenza 1** (§9) | la frase dell'urgenza | al round 2 morale −2 e una tacca nel suo settore |
| **2** | nell'ordine: **il soffio** (ogni reparto sulle Mura perde 1d4 PFU), l'effetto dell'urgenza 1 se è andata male, **il corno del drago**. Grimjaw se ne va. I reparti tirano senza eroi, poi la scena del soffio sulla mappa | il box «il cielo, il corno» | il conto del Re, Scena 6 |
| **3** | nessuna carta. Morale −2 se il Re è a terra | *«Ognuno sceglie: resta col Re, o torna al suo settore.»* | il settore di chi resta tira senza eroe |
| **4** | **urgenza 2** (§9) | la frase dell'urgenza; al conto, il corno della ritirata | un reparto della Torre Est perde 1d4 PFU |

Poi contate i reparti vivi e passate alla ritirata (Scena 7).

### L'orda cambia tattica

Il libretto avverte i giocatori che a volte un movimento si vede un round
prima. I segnali sono tre, al massimo uno al giorno. Descrivete il segnale in un
round, e in quello dopo fate la mossa. AU, DU e PFU non cambiano mai: cambia
dove l'orda colpisce.

| Se i giocatori… | Che cosa si vede | Il round dopo |
|---|---|---|
| tengono fermo un settore per due round senza tacche | le insegne si spostano di lato, i lupi con loro | **Tenaglia**: in un settore senza eroe la prima carta che entra è quella dei lupi, se è ancora nel mazzo |
| cacciano o abbattono un comandante | corni di raccolta, la linea ondeggia e si stringe | **Martello**: la prossima palla di fuoco cade sul settore con più tacche. Fa eccezione quella del Giorno 2, round 4, che resta sulle Mura |
| fanno strage con le baliste | scudi grandi portati davanti, a due mani | niente di diverso nei numeri: lo raccontate, e basta |

`[INFERRED — Vanno bene Tenaglia e Martello con queste due mosse, e gli scudi contro le baliste solo raccontati?; base: piano approvato il 2026-12-24, decisione D2 (posture e segnali, senza numeri nuovi); solo la mossa dei lupi è nel simulatore, 'worg' in sim.py]`

---

## 9. Le urgenze

Due al giorno, una da un eroe e una da due. Le regole che i giocatori conoscono
sono nel libretto, §12.

**Come si conduce.** Al passo 1 leggete la frase: dice che cosa succede, quanti
eroi servono, per quanto, che cosa si rischia. Poi disegnate in mezzo al tavolo
una casella per ogni round che dura, e barratene una a ogni conto. Chi va lo
scrive al posto del gesto. Dopo quel round non parte più nessuno.

| Giorno | Round | Urgenza | Eroi | Dura | Se va male, nell'ultimo round prima dei tiri |
|---|---|---|---|---|---|
| **1** | 3 | **Gorthak sul ponte** | 2, e va vinto il duello | 2 round (3-4) | morale **−2**; il reparto del Cancello con più PFU ne perde **2d4** |
| **1** | 5 | **I lupi sotto la Torre Ovest** | 1 | 1 round | il reparto della Torre Ovest con più PFU ne perde **1d4** |
| **2** | 2 | **Le scale alla Torre Est** | 1 | 1 round | la Torre Est prende **una tacca** |
| **2** | 4 | **Il fuoco sulle Cantitrici** | 2 | 2 round (4-5) | le Mura prendono **una tacca**; morale **−1** |
| **3** | 1 | **Grimjaw** | 2, e va vinto il duello | 2 round (1-2) | morale **−2**; il suo settore prende **una tacca** |
| **3** | 4 | **I lupi sotto la Torre Est** | 1 | 1 round | il reparto della Torre Est con più PFU ne perde **1d4** |

`[INFERRED — Vanno bene queste sei urgenze, coi loro round e i loro effetti?; base: schema C2 di plans/esperimenti/battaglia-campale-2026-12-24/urgenze.py, due al giorno e una da due eroi come ha scelto il DM il 2026-12-24; nelle prove il round è a caso, qui è fissato; la tacca di Grimjaw nelle prove cade sempre sul Cancello, qui nel settore dove sta lui]`

### Le frasi da dire

**Gorthak sul ponte.** Dopo il box di `ARC08-DEF-2`, Scena 2.

> «Il gigante a tre teste è sul ponte, e l'ariete batte al suo ritmo. Per
> cacciarlo servono due eroi, per questo round e per il prossimo. Andarci non
> basta: il duello va vinto. Se resta lì, al prossimo round il morale scende di
> 2 e un reparto del Cancello perde 2d4 PFU.»

*Vinto*: morale +2, l'ariete rallenta, il fronte del Cancello torna a tre.
*Perso o lasciato*: Gorthak resta, con la sua carta, e il Cancello può ancora
sfidarlo col gesto.

**I lupi sotto la Torre Ovest.**

> «I goblin sui lupi hanno girato il fianco. Sono sotto la Torre Ovest, dal lato
> che i balestrieri non coprono, e tirano verso l'alto. Ci vuole un eroe, per
> questo round. Se non va nessuno, un reparto della torre perde 1d4 PFU.»

*Risolta*: i lupi tornano giù per il pendio. *Lasciata*: tirate il d4 e chiedete
al giocatore chi è caduto.

**Le scale alla Torre Est.**

> «Due scale, contro il lato della Torre Est che nessuno guarda. I primi sono
> già a metà. Ci vuole un eroe, per questo round. Se non va nessuno, la Torre Est
> prende una tacca.»

*Risolta*: le scale vanno giù con chi c'è sopra. *Lasciata*: la tacca si segna
subito, prima dei dadi.

**Il fuoco sulle Cantitrici.** Dopo la palla di fuoco sulle Mura.

> «Il fuoco è arrivato davanti alle Cantitrici, e il canto trema. Per tenere gli
> scudi alti davanti a loro servono due eroi, per questo round e per il prossimo.
> Se non bastano, al prossimo round le Mura prendono una tacca e il morale scende
> di 1.»

*Risolta*: il canto riprende. *Lasciata*: una voce si spezza. Quante Cantitrici
cadono lo decide solo la breccia delle Mura (§4), non questa urgenza.

**Grimjaw, all'alba dell'ultimo giorno.** Resta com'è fino alla prova del 6 gennaio, poi si
rivede (§5).

> «Il generale dell'orda è salito di nuovo, e con lui la guardia nera. Per
> cacciarlo servono due eroi, per questo round e per il prossimo. Andarci non
> basta: il duello va vinto. Se resta lì, al prossimo round il morale scende di 2
> e quel settore prende una tacca.»

*Vinto*: morale +2. *Perso o lasciato*: gli effetti cadono al round 2, poi al
corno la guardia lo porta via, senza il +2.

**I lupi sotto la Torre Est.** La frase dei lupi, con «Torre Est» e «i veterani».

### I casi dubbi

| Se… | Allora |
|---|---|
| ne servono due e ne va uno | l'urgenza va male come se non fosse andato nessuno, e quell'eroe ha perso il gesto |
| un eroe solo sfida il comandante e vince | il comandante se ne va e il morale sale di 2; ciò che avevate annunciato succede lo stesso, perché ne servivano due `[INFERRED — Se un eroe solo vince il duello di un'urgenza da due, l'effetto annunciato cade lo stesso?; base: libretto §12, «meno eroi del richiesto: succede quello che il DM aveva annunciato»; il §5 lascia sfidare da soli]` |
| vanno al duello in tre | si può: anche il terzo lascia il suo settore e il gesto |
| ci va chi difende quel settore | si può, e perde il gesto come gli altri |
| la tacca dell'urgenza è la terza | il settore cede subito, e i suoi reparti in quel round non tirano. Una trappola l'annulla, nei Giorni 1 e 2 |
| in quel round nello stesso settore si combatte un duello | la tacca non si prende |
| il settore dell'urgenza ha già ceduto | l'urgenza non arriva, e per oggi ne resta una |
| Gorthak o Grimjaw non ci sono più | lo stesso: non si inventa un sostituto |
| l'eroe via per un'urgenza ha il settore che cede | finisce l'urgenza, poi rinforza un altro settore (libretto §7) |
| nessuno vuole andare | è una scelta. Non insistete: dite l'effetto e andate avanti |

---

## 10. I comandanti e il duello

Un comandante si può sfidare col gesto **Sfidare** dell'eroe del
suo settore, finché la carta è in gioco, o rispondendo all'urgenza del §9. Il
duello è lo stesso.

| Comandante | Quando c'è | Come lo si affronta |
|---|---|---|
| **Gorthak**, 202 pf | Giorno 1, dal round 3 al 5 (l'urgenza del §9 copre i round 3 e 4; se va male o nessuno risponde, Gorthak resta); Giorno 2, dal round 3 al 5, se ha più di 101 pf | il Giorno 1 è un'urgenza; dopo, col gesto dal Cancello |
| **Grimjaw**, 122 pf | Giorno 2, round 1 e 2; Giorno 3, round 1 | il Giorno 2 col gesto dal suo settore; il Giorno 3 è un'urgenza |

### Prima che partano, ditelo in chiaro

*«Se scende sotto la metà dei punti ferita scappa. Se lo portate a zero prima che
scappi, è abbattuto e non torna più. In tutti e due i casi il morale sale di 2.
Se cadete o vi ritirate, resta dov'è.»*

La tabella è per voi. Non dite ai giocatori chi mandare né quanto è duro il nemico (DM,
2026-12-09): il pericolo lo mostrate in quello che i personaggi vedono. Le cifre sono volte su cento, dalle prove simulate di
`ARC08-DEF-2` (§0-bis e Scena 4). «Vinto» somma fuga e abbattimento.

| Chi va | Gorthak: vinto | un eroe a terra | Grimjaw: vinto | un eroe a terra |
|---|---|---|---|---|
| **Yrsa** da sola | 81 | 52 | 21 | 82 |
| **Dara** da sola, dalla torre | 100 | mai | non provato | |
| **Harbek e Nala** | mai | sempre | mai | sempre |
| **Harbek e Nala, con Dara** | 100 | 98 | non provato | |
| **Yrsa, poi Borin**, se un giocatore ha Borin | 99 | 19 | 76 | 68 |

Yrsa e Dara insieme contro Gorthak non sono nella tabella, ma Dara da sola lo
caccia già sempre. Per il vostro gruppo Grimjaw è troppo forte: fatelo vedere nel mondo, prima che scelgano. Il Giorno 2 c'è
un'altra via: se entro la fine del round 2 nessuno lo sfida, lo ricaccia il Re.
Le prove non contano gli incantesimi di Harbek e Nala, che al tavolo aiutano.

### Il duello, dall'inizio alla fine

1. **Tutti tirano il round di battaglia**, anche nei settori di chi è via. In
   quel round il settore dove sta il comandante non prende tacche. Quelli che gli
   altri eroi hanno lasciato possono prenderne.
2. **Mettete la mappa 2A.** Gorthak sta sul ponte, contro il battente; gli eroi
   escono dallo sportello uno a round. Grimjaw sta in cima alla rampa, dietro
   due guardie: prima se ne abbatte una. Le posizioni e le tattiche sono in
   `ARC08-DEF-2`, «Tattiche dei comandanti, round per round». Dara può tirare su
   Gorthak dalla sua torre, senza scendere, e perde il gesto. Nell'urgenza conta come uno dei due eroi. Fuori dall'urgenza non può sfidarlo lei: comincia l'eroe del Cancello (libretto §5), e Dara si unisce (`ARC08-DEF-2`, Scena 2).
3. **Chi non duella ha qualcosa da fare.** Contro Gorthak muove i due troll dell'ariete (numeri in `ARC08-DEF-2`, Appendice A.2),
   che al round di combattimento 1 reggono il tronco e dal 2 entrano nel duello; contro Grimjaw le due guardie dietro. Il comandante lo tenete voi.
4. **Si gioca con le regole normali**, per tutti i round di combattimento che
   servono. Se siete in ritardo, il duello di Gorthak si ferma dopo il quinto round
   di combattimento: la
   testa centrale lo richiama, senza la fuga e senza il +2 (`ARC08-DEF-2`,
   «Scalare lo scontro»): vale la riga «perso» qui sotto.
5. **Al conto** segnate l'esito.

| Esito | Morale | La carta | Che cosa succede dopo |
|---|---|---|---|
| **fugge**, sotto metà dei pf | **+2** | esce per oggi | segnate i suoi pf. Gorthak ne recupera 15 per notte, e il Giorno 2 torna solo se ne ha più di 101 |
| **abbattuto**, a 0 pf o meno | **+2**, non in più | esce per tutto l'assedio | il −3 dell'orda si scrive sulla scheda della serata e non tocca i dadi |
| **perso**: gli eroi cadono o si ritirano | niente | resta | dal round dopo si può sfidare di nuovo. Se era un'urgenza, succede quello che avevate annunciato |

Il +2 si prende una volta per duello. Chi è andato per un'urgenza di due round
salta due gesti, anche se vince al primo. Un eroe a 0 pf è fuori dalla battaglia
dei reparti fino a domani, anche se qualcuno lo cura.

---

## 11. La fine del giorno e la pausa

### Dopo l'ultimo round, in quest'ordine

1. **I settori senza eroe**: un d6 per ogni settore tenuto da un capitano del re.
   Con 1-2 ha ceduto.
2. **Copiate le tacche di oggi** prima che i giocatori le cancellino: domani
   Grimjaw sale dove ce ne sono di più.
3. **Se oggi nessun settore ha ceduto**, morale +1.
4. **La notte** (libretto §8): ogni reparto vivo riprende 1 PFU, mai oltre il
   massimo. I distrutti non tornano. Gli eroi recuperano punti ferita e
   incantesimi. Le trappole non usate il Giorno 1 valgono ancora il Giorno 2.
5. **Il cancello**: ha 200 pf. Ogni giorno ne perde 80, o 40 se Gorthak è stato
   cacciato o abbattuto; ogni notte ne riprende 20. Il Giorno 3 cade comunque, qualunque sia il numero di pf rimasti.
6. **I pf di Gorthak, di Grimjaw e del Re**, se hanno combattuto.
7. **La scena della notte**: `ARC08-DEF-2`, Scena 3 dopo il Giorno 1, Scena 5
   dopo il Giorno 2. Nella seconda c'è la mina, e chi scende non dorme.

### Il rapporto delle perdite

Fatelo a voce, prima di alzarvi. Ognuno legge il suo foglio, e di ogni reparto
distrutto dice il nome che gli aveva dato. Voi scrivete il vostro.

```
SERA DEL GIORNO ___        MORALE a sera ____   dopo la notte ____

SETTORE        tacche oggi   ha ceduto   reparti vivi   distrutti (nome)
CANCELLO          ____           □           ____       __________________
MURA              ____           □           ____       __________________
TORRE OVEST       ____           □           ____       __________________
TORRE EST         ____           □           ____       __________________

URGENZE    risolte ____________________   lasciate ____________________
GORTHAK    pf ____   fuggito □   abbattuto □   mai sfidato □
GRIMJAW    pf ____   fuggito □   abbattuto □   ricacciato dal Re □
RE         pf ____        CANCELLO  pf ____        TRAPPOLE rimaste ____
RISERVA    entrata in __________________   rimasti □ □ □
```

Alla fine dell'assedio questo foglio riempie la scheda della serata
(`ARC08-DEF-2` §7) e la tabella degli obiettivi (§4).

### La pausa fra due serate

- **Prima di chiudere**, i giocatori scrivono le cinque righe del libretto, §8.
- **L'ultima frase della serata** è una cosa che si vede e che riguarda domani.
  Dopo il Giorno 1: sotto il Muro Est i giganti lavorano al buio, e la rampa
  cresce. Dopo il Giorno 2: il Re dice che domani il drago viene per lui.
- **La volta dopo** si comincia dalle cinque righe lette ad alta voce, poi il
  morale, i reparti rimasti e il box dell'alba.

**Se vi fermate a metà giorno**, fatelo dopo un conto. Niente notte: nessuno
recupera, tacche e aiuti del giorno restano. Fotografate il tavolo e segnate i
PFU di ogni nemico, il round, le carte già giocate, chi è ancora via per
un'urgenza. Mettete un elastico attorno a ogni mazzo.

---

## 12. Se qualcosa va storto

**La regola che vale sempre**: se non trovate una risposta in un minuto,
decidete voi a favore dei giocatori, ditelo, segnatelo, e per quella sera resta
così. Si controlla dopo.

| Che cosa succede | Che cosa fate |
|---|---|
| **avete dato un numero sbagliato** | se il round non è chiuso, si corregge chi cambia esito. Se è chiuso, resta com'è, e dal round dopo dite quello giusto |
| **avete saltato una carta o un'urgenza** | non si recupera. Il round dopo giocate quello che dice la tabella |
| **si litiga su chi va all'urgenza** | due minuti, poi ognuno scrive il suo gesto e si guarda chi è andato |
| **un settore ha ceduto** | i suoi reparti sono fuori fino a domani. Il giocatore va a un'urgenza o rinforza un altro settore con Combattere o Comandare. Non lasciatelo fermo nemmeno un round |
| **hanno ceduto tutti i settori** | la battaglia di oggi è finita: passate alla sera. Domani ogni schiera torna al suo posto coi reparti vivi |
| **la riserva è finita** | il settore che cede non riceve nessuno, e il +2 non c'è |
| **un eroe va a 0 pf** | i suoi reparti combattono senza gesto fino a sera. Al giocatore date i nemici di un settore da muovere, o i troll nel duello con Gorthak (§10) |
| **un eroe muore** | non torna finché dura l'assedio. Il giocatore continua da subito col capitano, nello stesso settore (libretto §9). I dettagli sono qui sotto, in «Se un eroe muore» |
| **manca un giocatore** | la tabella del §6. Se va via a metà serata, i suoi reparti li muove il vicino, senza gesto |
| **è tutto troppo facile**: nessuna tacca nei primi due round | l'orda resta terrificante, che è già la normale; non c'è un grado più duro nella scala `[INFERRED — Come si rende più dura un'orda che è già terrificante? Nessuna regola nuova: da decidere col DM]` |
| **è tutto troppo duro**: due settori con due tacche al round 3 | orda feroce fino a sera, e raccontate che le file si sono allentate |
| **il round dura troppo** | tirate tutti insieme, non a turno. Le carte e le urgenze restano: tagliate le descrizioni |
| **siete in ritardo prima di un duello** | dite che il comandante si tiene a distanza e lasciatelo in campo coi suoi effetti; oppure fermatevi dopo il conto e aprite la prossima serata col duello |
| **vogliono colpire Grimjaw o Gorthak coi reparti** | non si può: non sono un reparto. Si sfidano (§5) |
| **vogliono colpire il drago coi reparti o con la balista del libretto** | non si può. Gli eroi a tiro hanno un'azione contro di lui al posto del gesto (§5) |
| **inseguono un comandante che fugge** | dite che oltre il ponte o la rampa c'è l'orda, e lasciateli decidere |
| **chiedono una cosa che il libretto non dice** | chiedete che cosa vogliono ottenere, e trattatela come il gesto più vicino: Combattere, Comandare o Incantesimo |

Non toccate mai, nemmeno per rimediare, i dadi già tirati e il numero dei PFU
di un reparto nanico. I giocatori li hanno sul foglio.

---

### Se un eroe muore

**La regola.** Un eroe morto torna in vita solo ad assedio finito: i diamanti di
Harbek e della Madre Superiora Dana si usano dopo la battaglia. Chi perde l'eroe continua da subito
col capitano (libretto §9, modo C), nello stesso settore
`[CANONE — DM 2026-12-25, card sull'eroe morto nell'assedio]`. Il capitano non ha
gesto e non va alle urgenze (libretto §12): da lì in poi contate un eroe in meno.
Se chi gioca Harbek vuole usare subito il diamante, ditegli che *rianimare
morti* deve aspettare la fine dell'assedio: è scritto nel libretto, §5.

**Il perché, solo per voi.** I Rumbling Stones arrivano in una fortezza che ha
pagato un prezzo. La morte resta nella storia anche se poi l'eroe viene rianimato
`[CANONE — DM 2026-12-25, card sull'eroe morto nell'assedio]`. Ai giocatori date
la regola, non questo motivo.

<!-- storico -->
Fino al 2026-12-25 la tabella qui sopra faceva tornare l'eroe il giorno dopo con *rianimare morti*, e questo blocco proponeva di passare subito a Borin o Ragnhild. La card del DM ha sostituito tutte e due le cose.
<!-- /storico -->

**Prima che succeda.** Prima che i giocatori scelgano chi va al duello, mostrate
che cosa fa il generale a chi gli sta davanti. Non dite chi mandare (§10).

**Morente e morto.** Da −1 a −9 pf l'eroe è morente: perde 1 pf a round, e ogni
round ha una probabilità su dieci di stabilizzarsi da solo. Lo fermano una cura
o Guarire **CD 15**. A −10 pf o meno è morto `[SRD: Injury and Death]`. Vale
per tutti, Yrsa compresa. `[CANONE — DM 2026-12-25]`

<!-- storico -->
Fino al 2026-12-25 Yrsa non scendeva sotto −9 (card del 25/11): restava a terra e il giorno dopo rientrava.
<!-- /storico -->

**Soccorrere e rianimare.** Chi è accanto al morente lo stabilizza con
un'azione standard: una cura, o Guarire **CD 15** `[SRD: Heal]`. Non c'è una
regola a parte per portarlo via. Chi torna con *rianimare morti*, dopo
l'assedio, perde un livello e ha tanti pf quanti sono i suoi Dadi Vita
`[SRD: Raise Dead]`.

**Il terzo reparto.** Il capitano non ne riceve uno nuovo: guida quelli che
restavano all'eroe, al massimo due. `[INFERRED — Confermate che il capitano resta senza terzo reparto?; base: scelta del coordinatore del 2026-12-25, reversibile]`

| Se è morto | Che cosa cambia fino alla fine dell'assedio (`ARC08-DEF-2`) |
|---|---|
| **Borin** | nessuno spinge il Re fuori dal cono del soffio (Scena 6) |
| **Dara** | sul drago tirano solo le baliste, Harbek e Ragnhild (Scena 6) |
| **Harbek** | la *protezione dall'energia* c'è solo se Dana l'ha messa (Scena 6); il Re va stabilizzato da qualcun altro (`ARC08-10` §5.3) |
| **Nala** | il drago non perde il round dietro all'illusione (Scena 6); la statua va aperta con un'altra prova (§0-bis) |
| **Ragnhild** | i 50 danni al drago non arrivano quasi mai (Scena 6) |
| **Yrsa** | accanto al Re non c'è lo stendardo, che dà +3 ai TS contro la paura (Scena 6) |

**Quanto succede.** Contando i due duelli, almeno un eroe muore sul colpo in
17-36 assedi su cento, a seconda di chi va; ne muoiono due o più in 2-9 su
cento. Le coppie provate sono Yrsa con Dara, con Harbek, con Nala o con Borin.
Il rischio più basso è con Yrsa e Harbek: 4 duelli su cento contro Gorthak e 7
contro Grimjaw. Harbek e Nala da soli rischiano molto di più: ne muore almeno
uno in 87 duelli su cento con Gorthak e in 73 con Grimjaw. Se invece Harbek,
Nala, Dara e Yrsa fanno un duello a testa, almeno un eroe muore in 21-89 assedi
su cento, secondo le coppie.
Sono 20.000 prove al computer, con Harbek che cura chi è sotto metà e
lancia *colpo infuocato*, e Nala che canta al primo turno. Il conto semplifica
due cose: chi muore contro Gorthak è di nuovo in piedi contro Grimjaw, e ogni
morente si salva.

---

## 13. Le regole di prova, che qui non valgono

La battaglia media del 6 gennaio (`ARC08-08`, `ARC08-09`) usa il
morale che comincia da **2**, il gesto *Muro di pietra* di Harbek e il gesto
*Ispirare competenza* di Nala. Sono **regole di prova**: nell'assedio non si
usano. Se un giocatore le chiede, dite che si decide dopo la prova.
