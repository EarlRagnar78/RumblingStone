# Il sicario doppelganger (senza nome nel canone)
**Faction**: drow-sonjak (ingaggio, non membro) | **Role**: sicario, colpo su un PG solo | **Environment**: urban (Dauth, Cannath Vale) | **CR**: 13 | **Source**: Monster Manual 3.5 SRD, doppelganger (`dnd-35-srd`, d20srd.org/srd/monsters/doppelganger.htm) + Ladro 10 (SRD, classi) · Avanzamento: SRD Miglioramento dei mostri (DMG 3.5, `npc-villain-boosting/references/boost-methods-35.md`) · Equipaggiamento: tabella PF NPC Gear, riga di livello 11, 16.350 mo (benchmark PF, non SRD; la riga DMG 4-23 non è nel repo) | **Status**: proposed | **Location**: Dauth, fra la folla del Torneo | **Motivation**: consegnare l'anello a Sonjak per il compenso | **Race/Class**: doppelganger, ladro 10

> ⚠️ **Il nome e la storia non ci sono.** Il sicario non ha un nome nel canone: la traccia lo chiama «il doppelganger» e «il ladro». Classe, equipaggiamento, veleno e tattiche sono scelte di questa scheda, e sono **INFERRED** dove lo dicono (domande in fondo). Nessun fatto di canone nuovo.

```statblocco
gs: 13
tipo: Medium monstrous humanoid (shapechanger), Rogue 10 (ladro, classe associata) [INFERRED — domanda: ladro 10 o altra classe?; base: la traccia dice «ladro», la build è una scelta di questa scheda]
taglia: Media
spazio: 1,5 m
portata: 1,5 m
ca: 24
ca-dettaglio: contatto 16, colto alla sprovvista 24 (armatura naturale +4, cuoio borchiato +1 +4, Des +5, anello di protezione +1 deviazione +1; Schivare prodigioso tiene la Des)
pf: 95
pf-dado: 4d8+12 (30) + 10d6+30 (65) = 95, medie, non tirate
ts: Temp +10, Rifl +17, Vol +11
attributi: For 10 Des 20 Cos 16 Int 12 Sag 16 Car 16
velocita: 9 m
iniziativa: +9
attacchi:
  - Mischia pugnale +1 +17/+12/+7 (1d4+1, 19-20/x2; Arma Accurata) + attacco furtivo 5d6 (forma umanoide), lama unta
  - Presa +11 (BAB +11, For +0)
  - Mischia schiaffo +16 (1d6), solo in forma naturale (SRD)
  - Veleno: Ferita, Tempra CD 18 (dose del mandante, non SRD: vedi Note)
voci:
  - Talenti (5, 1 + DV/3): Schivare, Tempra possente (SRD); Arma Accurata, Iniziativa Migliorata, Mobilità
  - Capacità di ladro (10): attacco furtivo 5d6, Trovare trappole, Eludere, Senso delle trappole +3, Schivare prodigioso, Schivare prodigioso migliorato, Maestria delle abilità (Raggirare, Camuffare, Muoversi Silenziosamente) [INFERRED — domanda: è la scelta giusta?; base: la capacità è del Ladro 10 SRD, la scelta delle tre no]
  - Abilità (111 gradi: 17 in Raggirare, Camuffare, Nascondersi, Muoversi Silenziosamente, Osservare e Percepire Intenzioni, 9 in Ascoltare, massimo 17; Diplomazia, Intimidire e Raccogliere Informazioni senza gradi): Raggirare 24 (28 se legge la mente), Camuffare 24 (36 recitando e con il cambio di forma, 40 se legge la mente), Nascondersi 22, Muoversi Silenziosamente 27, Osservare 20, Percepire Intenzioni 20, Ascoltare 12, Diplomazia +7, Intimidire +5, Raccogliere Informazioni +3
```

> **Il conto.** Il doppelganger SRD è GS 3, 4 DV, modificatore di livello +4. Il ladro è una classe **associata**, perché rafforza ciò in cui il doppelganger è già forte (inganno e furtività): GS +1 per livello. GS = 3 + 10 = **13** (`boost-methods-35.md` §3). Array d'élite, incrementi di caratteristica, talenti ed equipaggiamento non aggiungono GS.

> **Caratteristiche.** Array d'élite (Des 15, Cos 14, Car 13, Sag 12, Int 10, For 8), più i modificatori di razza SRD (+2 For, Des, Cos, Int, Car; +4 Sag), più gli incrementi a 8 e 12 DV (Des, Car) e i guanti di destrezza +2.

**Iniziativa** +9 (Des +5, Iniziativa Migliorata +4) · **Sensi** scurovisione 18 m, Ascoltare +12, Osservare +20 · **Armatura** leggera.

**Difesa** **CA 24**, contatto 16, colto alla sprovvista 24 · **pf 95** · TS Temp +10, Rifl +17, Vol +11.

**Conto della difesa.** CA: 10 + armatura 4 + Des 5 + naturale 4 + deviazione 1 = 24. Contatto: 10 + 5 + 1 = 16. Pf: 4 × (4,5 + 3) = 30; 10 × (3,5 + 3) = 65. Tempra: 1 (DV) + 3 (ladro) + 3 (Cos) + 2 (Tempra possente) + 1 (mantello) = 10. Riflessi: 4 + 7 + 5 + 1 = 17. Volontà: 4 + 3 + 3 + 1 = 11.

**Attacco** Vel 9 m · **Mischia** pugnale +1 +17/+12/+7 (1d4+1, 19-20/x2), attacco furtivo **5d6**. Conto: BAB +11 (4 dai DV, 7 da ladro) + Des 5 + potenziamento 1 = +17. **Attacchi speciali** attacco furtivo 5d6, veleno · **Qualità speciali** Cambio di forma (SRD: umanoidi Piccoli e Medi), immune a sonno e charme, Individuazione dei pensieri, Senso delle trappole +3, Schivare prodigioso e migliorato, Eludere.

**Individuazione dei pensieri (Su, SRD).** Continua, sospendibile come azione gratuita; Volontà **CD 20** nega (10 + metà dei 14 DV + Car 3, capacità basata sul Carisma; con 4 DV e Car 13 dà la CD 13 della SRD); livello dell'incantatore 18. La SRD non prevede un tiro per scena: quello della traccia è una scelta del DM.

**Veleno (dose del mandante).** Ferita, Tempra **CD 18**, sulla lama una dose. Chi fallisce sviene per 1d4 ore e perde 2d4 di Forza, come nella scena del Cerchio (`Arco-Post-Hammerfist-P1C-Debito-della-Radice-SCENA.md`, «Le tre ondate»). ⚠ **Non SRD**

**Equipaggiamento** (13.877 mo su 16.350): pugnale +1 (2.302), cuoio borchiato +1 (1.175), guanti di destrezza +2 (4.000), mantello della resistenza +1 (1.000), anello di protezione +1 (2.000), stivali degli elfi (2.500, +5 a Muoversi Silenziosamente), 3 pozioni di cura ferite moderate (900). La corona di ferro e l'ascia finta sono oggetti di scena, senza magia.

**Tattiche**
- *Prima del colpo*: legge i pensieri dal margine della scena (CD 20) e prende la faccia di Thorik, come nella traccia.
- *Il colpo*: il pugnale unto alla spalla di Artemis, colta alla sprovvista: attacco furtivo 5d6 e veleno. Colpisce l'85% delle volte contro CA 21 (sprovvista), il 65% contro CA 25.
- *Se resiste*: non combatte a viso aperto. Lascia lo zaino, si confonde nella folla cambiando faccia e scappa nella città assediata; Mobilità lo protegge dagli attacchi di opportunità.
- *Morale*: sotto i 20 pf cambia faccia o fugge; non si arrende.

**Boost log:** 2027-01-01 · classe associata (Ladro 10), array d'élite, incrementi a 8 e 12 DV, equipaggiamento da PNG di livello 11 · GS 3 → 13.

**Benchmark** (GS 13, entro il tetto EL 18 per un gruppo di 14°): **CA 24, pf 95, attacco +17, CD 20.** I punti ferita sono pochi per scelta: è un sicario che mette un colpo e scappa.

**Note (divergenze dall'SRD):**
1. Il veleno ha CD 18 invece di 13 e aggiunge la perdita di Forza: è la dose della scena del Cerchio. ⚠ **Non SRD**
2. L'armatura naturale resta nella forma umanoide: la SRD toglie solo gli attacchi naturali. È una lettura.

**Domande aperte (INFERRED):**
- Classe: ladro 10 o altra? [INFERRED — domanda: ladro 10?; base: la traccia dice «ladro»; ladro 8 darebbe GS 11]
