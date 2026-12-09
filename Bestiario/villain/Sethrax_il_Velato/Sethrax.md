# SETHRAX IL VELATO — EMISSARIO ILLITHID DELLA TORRE INVISIBILE
## *Il Concorrente Mascherato del Torneo di Dauth, agente di Zalkatar*


```statblocco
gs: 12
taglia: Media
spazio: 1,5 m
portata: 1,5 m
ca: 22
ca-dettaglio: (10 base, +1 Des, +3 armatura [tuta psicoadattiva], +4 naturale, +4 deviazione [scudo psionico passivo]), contatto 15, colto alla sprovvista 21
pf: 74
ts: Temp +5, Rifl +6, Vol +15
velocita: 9 m
```

> ⚠ `ts` ritrascritto dalla prosa di questa scheda (sezione dei tiri salvezza) il 2026-09-23. Il blocco portava «Temp +9, Rifl +7, Vol +7», derivati da `derive_statblocks --apply-ts` il 2 settembre con una matrice di caratteristiche sua, un giorno prima che il lettore imparasse questo formato (`d859a31`).

**Role**: Emissario covert al Torneo di Dauth (Arco 09 P2B). Missione: estrarre un “seme di Porta” dall’Orbe delle Otto Porte per gli esperimenti planari di Zalkatar.
**Status**: [DA SCRIVERE — la scheda non dice in che stato è oggi; i rami del Torneo sono in §Esiti possibili]
**Location**: [DA SCRIVERE — la scheda non dice dove si trova adesso; la missione lo porta al Torneo di Dauth]
**Motivation**: → §Cosa vuole (l’obiettivo reale: il “seme di Porta”)
**CR**: 12 | **Race/Class**: Illithid (Mind Flayer — Aberrazione Medio) [Private source — Monster Manual]; Psion 5 (Telepath; SRD 3.5, psionici) — DV totali 8d8 + 5d4 + 26 → GS 13 per somma (8 + 5), tenuto a 12 per il ruolo; Legale Malvagio (servizio metodico, non zelo)
**Identità di copertura:** *Kethran “Mano di Pietra”* — monaco errante umano, presunto Monk 11.
**Patrono:** **Zalkatar**, Illithid Warlock Drow della **Torre Invisibile** (vedi `Arco-Post-Hammerfist-P2A-Torre-PARTE4-FINALE-Boss-Zalkatar.md`).
**Countdown Clock:** Sincronizzato con il Torneo (eventi automatici Giorni 1–3). Esito finale impatta il clock di Zalkatar (P2A).
**Key stats**: → §In combattimento. I numeri stanno in questa scheda.

> **Questo file è la FONTE AUTORITATIVA per:**
> - tutti i **trigger di smascheramento** (vedi sezione *Disguise Self psionico*),
> - i **limiti d'uso dei poteri psionici** (vedi sezione *Poteri Psionici*),
> - la **tabella esiti / impatto cross-arco** su Zalkatar nel finale di Artemis (sezione *ESITI E IMPATTO CROSS-ARCO*).
>
> Tutti gli altri file (PARTE2, PARTE3, MINIMAPPA, STATBLOCCHI voce 10) **rimandano qui**. In caso di divergenza vince questo file.

---

## Chi è

[DA SCRIVERE — la scheda non racconta la storia di Sethrax prima del Torneo. Ci sono il patrono e la copertura (in testa), la collana di cinque cristalli, uno per ogni mese al servizio della Torre (§Aspetto e voce), e il suo posto fra i cinque emissari di Zalkatar (§Rapporti).]

## Aspetto e voce

### DESCRIZIONE

**In incognito (Kethran):**
Uomo umano sulla quarantina, rasato, viso largo nascosto da una maschera cerimoniale di cuoio bollito che lascia scoperti solo gli occhi. Indossa veste monastica grigia con guanti che coprono completamente le mani e gli avambracci. Si muove con economia di gesti che ricorda un monaco veterano, ma chi tira buone Percezioni nota che **non sbatte mai gli occhi** alla luce viva e che la sua respirazione non altera mai il ritmo, neppure dopo uno scontro.

**Forma reale:**
Mind Flayer adulto, struttura snella e composta — diverso dal “predatore di mandria” Xal’thor. Pelle grigio-perla, occhi viola tendenti al lavanda, quattro tentacoli flessibili che muove con coordinazione da chirurgo. Tuta scura psicoadattiva con incisioni che ricordano formule planari (un omaggio alle ricerche di Zalkatar). Sotto la veste monastica nasconde una **collana di cinque cristalli psionici** — uno per ogni mese al servizio della Torre.

Parla solo telepaticamente, mai ad alta voce. La sua voce nella mente del bersaglio ha tono **sarcastico, paziente, freddamente curioso** — come uno scienziato che sta dissezionando qualcosa che ancora respira.

### DIALOGO (TELEPATICO)

- Ingresso al torneo (come Kethran, voce dell’allievo): *“Il mio maestro chiede dispensa dal parlare. Lascerà che siano i pugni a presentarlo.”*
- Smascheramento forzato (Round 7 Giorno 3): *“Non oggi, fratello del cielo. Non per la tua flotta sciatta. Quest’Orbe ha un padrone più paziente.”*
- A Tordek mentre tenta l’Orbe: *“Tu apri le sue porte come un bambino apre un giocattolo. Io le studio. Differenza filosofica, vorrei spiegartela. Ma il tempo manca.”*
- Al PG monaco se riceve aiuto contro Xal’thor: *“Considera questo un acconto. La Torre paga sempre i suoi debiti — di solito in scoperte di anatomia.”*
- Prima di *Plane Shift*: *“Il Padrone vorrà conoscere il vostro nome. E poi il resto.”*
- Se catturato vivo: *“Interessante. Il Padrone aveva calcolato una probabilità di cattura del 7%. Mi correggerà i parametri.”*

## Cosa vuole

### L’OBIETTIVO REALE: IL “SEME DI PORTA”

Sethrax non è venuto per vincere. La sua missione è restare **vicino all’Orbe nel suo momento di massima risonanza** (Giorno 3, durante la finale o subito dopo), **canalizzare un’estrazione psionica** (azione standard, prova Use Magic Device CD 25, 1d6 round di canalizzazione) e portare a Zalkatar un **frammento solidificato della frequenza “Otto Porte”**.

**Cosa Zalkatar farà col seme:**
- Innestarlo nella Torre Invisibile come nodo psionico aggiuntivo (Arco P2A PARTE4: +2 CR effettivo a Zalkatar, nuovo *Mind Blast* tematico).
- Usarlo per **esperimenti planari**: capire se le “Otto Porte” possono essere replicate per aprire portali stabili senza un Monaco vivo come catalizzatore.

**Cosa Sethrax NON sa:**
- Che Xal’thor invaderà lo stesso torneo il Giorno 3 (i due conclavi illithid non si parlano).
- Che i Githyanki di Vaereth arrivano per recuperare l’Orbe (storia ancestrale, Sethrax la sta scoprendo solo ora interrogando i propri *Detect Thoughts* sul pubblico).

## Nella campagna

- Sethrax è progettato come **scena tattica + indizio**, non come boss definitivo. GS 12 (sotto Xal’thor e Zalkatar, entrambi GS 14) = vince per copertura, non per potenza.
- Il **valore narrativo principale** di Sethrax è far convergere il Torneo di Tordek (P2B) e la Torre Invisibile di Artemis (P2A) in un’unica cospirazione planare. Senza di lui i due archi corrono paralleli; con lui si toccano.
- Se i PG lo smascherano nel Giorno 2: premia con XP narrativa (1500 XP) per investigazione anche se non scontro.
- Se Artemis non è al Torneo: assicurati che riceva la notizia entro 24h via messaggero / lettera / sogno (vedi `PARTE3` epilogo cross-arco).

## Rapporti

### CONNESSIONI

- **Zalkatar** (Patrono, Torre Invisibile): Sethrax è uno dei **5 emissari** del suo conclave; gli altri 4 sono distribuiti in altri progetti planari (DM: ganci futuri).
- **Xal’thor** (Fazione rivale): non si conoscono di persona ma si riconoscono al primo Mind Blast incrociato. Disprezzo professionale reciproco.
- **Vaereth** (Githyanki, Giorno 3 Fase 3): Sethrax sente la sua firma psionica e capisce solo lì la storia planare dell’Orbe. Reazione: panico tecnico — la sua missione è in pericolo da una terza variabile non prevista.
- **Tordek** (organizzatore + parallelo del PG monaco): Sethrax lo studia intensamente nel Giorno 1–2 perché Tordek **conosce** la voce dell’Orbe meglio di chiunque altro. Probabile bersaglio di *Detect Thoughts* prolungato.
- **Artemis** (PG, Arco P2A): Sethrax **non lo conosce ancora**. Se Sethrax fugge alla Torre, Artemis se lo troverà davanti come secondo boss del Livello 4. Se viene catturato, Artemis ha mappa e nomi.

## In combattimento

### STATISTICHE D&D 3.5 (FORMA REALE)

| Caratteristica | Valore | Mod. |
|:---|:---:|:---:|
| **Forza** | 12 | +1 |
| **Destrezza** | 12 | +1 |
| **Costituzione** | 14 | +2 |
| **Intelligenza** | 20 | +5 |
| **Saggezza** | 17 | +3 |
| **Carisma** | 17 | +3 |

**Punti Ferita:** 74 (8d8 base Illithid + 5d4 Psion 5 + 26 Cos)
**Iniziativa:** +5 (+1 Des, +4 Improved Initiative)
**Velocità:** 9 m

**Classe Armatura:** 22
*(10 base, +1 Des, +3 Armatura [tuta psicoadattiva], +4 Naturale, +4 Deflessione [Mental Barrier passivo / 3 al giorno come azione immediata])*
*Touch 15 / Flat-footed 21*

**Tiri Salvezza:**
- **Tempra:** +5 (+3 Base: illithid +2, Psion +1; +2 Cos)
- **Riflessi:** +6 (+3 Base: illithid +2, Psion +1; +1 Des, +2 Riflessi Fulminei)
- **Volontà:** +15 (+10 Base: illithid +6, Psion +4; +3 Sag, +2 Volontà di Ferro)

**RI:** 25 (razziale dell'illithid)

**BAB/Grapple:** +8 / +9

**Attacchi (forma reale):**
- 4 Tentacoli +9 (1d4+1 ciascuno; se 4 colpiscono lo stesso bersaglio → grapple → estrazione cervello al round successivo, TS Tempra CD 18 o morte istantanea)

**Attacchi (forma “Kethran” in arena):**
- Pugno senz’armi +12/+7 (1d8+3) — i tentacoli incappucciati eseguono i colpi, simulando un Monk 11.

### CAPACITÀ SPECIALI

#### Mind Blast (Su)
Cono 18 m. Storditi 3d4 round. TS Volontà CD 17 (10 + 4 per gli 8 DV razziali + 3 Car). Ricarica 1d4 round.
**Mai usato sotto copertura.** Solo dopo lo smascheramento.

#### Detect Thoughts (Su, sempre attivo entro 18 m)
**Modalità covert filtrata:** il bersaglio percepisce solo un vago disagio invece della pressione mentale tipica degli Illithid. Solo *Detect Thoughts* attivo o *True Seeing* rivela la presenza dell’effetto.

#### Disguise Self psionico (Su, sempre attivo)
Manifestazione gratuita, mantenuta da Sethrax come stato persistente.
**Si annulla automaticamente se:**
- Subisce 30+ danni in un singolo colpo.
- Investito da *True Seeing* o *Greater Dispel Magic* (CL 11+).
- L’**Orbe delle Otto Porte** viene aperta a Porta 3+ entro 9 m da lui.
- Pressione psionica esterna estrema (es. apertura del portale di Xal’thor — trigger automatico al Round 7 del Giorno 3).

#### Slave Psionico — “l’Allievo”
Lo accompagna sempre come traduttore/voce. È un monaco umano (Adept 1, PF 6, AC 12) con cervello già parzialmente cerebromorfizzato. Parla con voce piatta, non sbatte mai gli occhi, sanguina dal naso sotto pressione (Diplomazia / Raggirare CD 25 → fugge balbettando, indizio chiave per i PG).

#### Poteri Psionici (CL 5, PP 39 — 25 da Psion 5, 12 da Int 20, 2 da Psionic Talent)

- *Charm Monster* (Vol CD 17), a volontà come l'illithid del *Monster Manual* — usato in arena travestito come “Stunning Fist tecnico”.
- *Suggestion* (Vol CD 16), a volontà.
- *Mental Barrier* (azione immediata, +4 CA per 1 round), 3/giorno.
- *Psionic Dimension Door*, 3/giorno — fuga rapida.
- *Psionic Plane Shift*, 1/giorno — fuga di emergenza verso la **Torre Invisibile**. Richiede 1 round di canalizzazione (vulnerabile a counterspell / readied attack).
- *Concealing Amorpha*, *Force Screen* — utility difensive.

> ⚠ Prerequisito: un Psion 5 manifesta poteri fino al 3° livello; *Psionic Dimension Door* è del 4°, e lo manifesta un Psion 7. Tenuto, perché è nella scheda. PF1e: Psichico (*Occult Adventures*, OGL) — si avvicina: incantatore mentale spontaneo con *porta dimensionale* al 4° livello, ma senza punti potere.

#### Talenti
Improved Initiative, Combat Casting, Combat Manifestation, Psionic Talent, Iron Will, Lightning Reflexes, Psionic Endowment: 13 DV e i due talenti bonus del Psion danno sette talenti. *Combat Manifestation* prende il posto di «Psicocrafter», che fra i talenti psionici SRD non c'è, e gli tiene la canalizzazione sul piedistallo quando lo minacciano; *Psionic Talent* (Dote Psionica, ⚠ **Non SRD** [Private source — Expanded Psionics Handbook]) prende il posto di *Inner Strength*, talento del Psionics Handbook 3.0 che la 3.5 ha sostituito con questo (DM 2026-11-07); *Psionic Endowment* è il settimo, e dà +1 alla CD di *Charm Monster* e *Suggestion* quando spende la concentrazione psionica (DM 2026-10-18). Car 17 viene da un *mantello del carisma +2*, nascosto sotto la veste monastica: tiene le CD della versione di prima.

#### Abilità chiave
Bluff +12, Camuffare +14 (+22 con *Disguise Self* psionico attivo), Conoscenze (arcane, planari, dungeoneering) +18, Diplomazia +12, Ascoltare e Osservare +14, Psicocrafting +18.

### STATBLOCCO “KETHRAN MANO DI PIETRA” (PUBBLICO, FALSO)

Quando combatte come finalista mascherato, dichiara questi numeri all’arbitro per credibilità:

- PF: 74
- CA: 24 (10 base, +5 Des “simulato”, +3 Sag, +1 Dodge, +4 bonus monaco, +1 Mental Barrier passivo)
- BAB +8/+3
- Unarmed +13/+8 (1d10+3) — i tentacoli incappucciati colpiscono come pugni
- TS dichiarati: Temp +9, Rif +11, Vol +9
- **Non usa Mind Blast.** **Non usa tentacoli visibili.** **Non usa estrazione cervello.**
- Si arrende prima di andare a 0 pf piuttosto che rivelarsi.

### TATTICHE DI COMBATTIMENTO (FORMA REALE, POST-SMASCHERAMENTO)

#### Round 1
*Mental Barrier* su sé stesso (azione immediata) → *Psionic Dimension Door* fino al piedistallo dell’Orbe (azione standard) → inizia canalizzazione del “seme di Porta”.

#### Round 2
Se interrotto: lancia Mind Blast — ma **non** sul party del PG monaco se questo sta fronteggiando Xal’thor. Preferisce coni che colpiscano gli schiavi di Xal’thor (alleato di convenienza).
Se libero di canalizzare: continua. PF residui sul piedistallo lo lasciano vulnerabile a un attacco preparato.

#### Round 3+
- Se ha estratto il seme → *Psionic Plane Shift* (1 round canalizzazione) verso la Torre Invisibile.
- Se NON ha estratto il seme e sta perdendo → *Psionic Dimension Door* per ritirarsi dietro le ondate di Xal’thor, prova a riavvicinarsi.
- Se ridotto sotto il 30% PF e in trappola: si arrende con un colpo non letale (1 pf). **Mai combatte fino alla morte.** È un agente, non un fanatico.

#### Atteggiamento verso il PG monaco
- Se il PG **lo ignora e va su Xal’thor**: Sethrax gli lancia *Mental Barrier* opportunista (+4 CA 1 round contro un attacco di Xal’thor). Telepatica: *“Il tuo nemico è il mio nemico. Per ora.”*
- Se il PG **lo attacca direttamente**: combatte normalmente, priorità alla ritirata. Telepatica: *“Scelta interessante. La tua specie è sempre stata sentimentale con i propri giocattoli.”*

## Esiti possibili

### ESITI E IMPATTO CROSS-ARCO (P2A — TORRE INVISIBILE / ARTEMIS)

| Esito al Torneo | Effetto su Zalkatar e sull’incontro finale di Artemis |
|---|---|
| **Ucciso in arena** | Zalkatar perde il suo emissario di campo. Clock Zalkatar +1 turno (rallenta). Il “seme di Porta” cade come loot — distruggibile o portabile in Torre come prova schiacciante. |
| **Catturato vivo** | Interrogabile (Diplomazia CD 28 / Intimidazione CD 26 / *Detect Thoughts*): rivela mappa parziale del Livello 4 della Torre + nome di Zalkatar. **–1 CR effettivo** all’incontro finale di Artemis. |
| **Fugge senza il seme** | Status quo. Sethrax sopravvive come futuro NPC ricorrente (può tornare come spia in altri archi, anche post-Rethmar). |
| **Fugge col “seme di Porta”** | Zalkatar potenzia la Torre. P2A PARTE4: Zalkatar guadagna **+2 CR effettivo** in Fase 3 e nuova capacità *Mind Blast* derivata dall’Orbe. Per Artemis è uno scenario molto più duro. |

## Al tavolo

### Note per il master

- Tono: **lucido, sarcastico, professionale.** È l’opposto del fanatismo militare di Xal’thor. Aiuta il party a capire che il “mondo Illithid” non è monolitico — diversi conclavi vogliono cose diverse, e i PG sono dentro a una guerra per procura tra fazioni illithid.

## Fonti e canone

- **File correlati:** `09_Continuazione.../Arco-Post-Hammerfist-P2B-Torneo-Tordek-PARTE2-Giorno2-Semifinali.md`, `…-PARTE3-Giorno3-Finale-e-Invasione.md`, `…-STATBLOCCHI-COMPLETO.md` voce **10**, `…-OTTO-PORTE-e-ORBE.md` §2.1.1, `Bestiario/villain/Xal_thor/Xal_thor/Xal_thor.md` (fazione rivale).
- Il riquadro in testa dichiara questo file fonte autoritativa per i trigger di smascheramento, i limiti dei poteri psionici e la tabella degli esiti.

Benchmark: PF T1-1 riga 12: CA 22 (−5), pf 74 (−86), att +9 (−12), CD 17 (−4). Sotto su tutto, come vuole il ruolo: è un agente che vince per copertura e scappa, non un boss.

Boost log: correzione dei conti 3.5 sulla build della scheda (illithid 8 DV + Psion 5) — GS 12 → 12 — pf, TS, BAB e punti potere rifatti sulle progressioni; RI, esplosione mentale e poteri razziali portati a quelli dell'illithid del *Monster Manual*; Car 17 (mantello) e Riflessi Fulminei tengono CD e Riflessi della versione di prima.

<!-- storico -->
- era: `ca-dettaglio` del blocco con la CA finta di Kethran (somma 24) accanto a `ca` 22, la vera
- era: pf 70 (la formula 8d8 + 5d4 + 26 dà 74)
- era: TS Temp +5, Rifl +5, Vol +11 (Volontà di Ferro elencata e non contata)
- era: Car 15; Rifl +5
- era: RI 21; BAB/Lotta +7/+8; esplosione mentale CD 17, storditi 1d4 round
- era: PP 37 (senza il +2 di Psionic Talent, SRD psionico, scelta del DM del 9/12); PP 33; *charme sui mostri* CD 17 e *suggestione* CD 16, 3/giorno
<!-- /storico -->
