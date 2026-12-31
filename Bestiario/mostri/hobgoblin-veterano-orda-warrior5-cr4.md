# Hobgoblin Veterano dell'Orda (Warrior 5) [INFERRED — GS, ricchezza e talenti sono giusti?; base: SRD NPC Warrior, SRD Hobgoblin e scheda hobgoblin-regular-warrior3-cr2]
**Faction**: red-hand | **Role**: melee | **Environment**: any | **CR**: 4 | **Source**: SRD d20 — NPC Warrior (`npcClasses/warrior`: d8, BAB pieno, Tempra buona, Riflessi e Volontà deboli) + Hobgoblin (`monsters/hobgoblin`: LA +1, Scurovisione 18 m, Allerta) · costruito da `hobgoblin-regular-warrior3-cr2` (+2 livelli di guerriero) | **Status**: inferred


```statblocco
gs: 4
tipo: Medium humanoid (goblinoid), Warrior 5, LE
taglia: Media
spazio: 1,5 m
portata: 1,5 m
ca: 19
ca-dettaglio: touch 11, flat-footed 18 (+5 cotta di maglia perfetta, +3 scudo pesante di acciaio +1, +1 Des)
pf: 32
pf-dado: 5d8+10
ts: Temp +7, Rifl +3, Vol +1
attributi: For 14 Des 13 Cos 14 Int 10 Sag 9 Car 8
velocita: 6 m
iniziativa: +1
attacchi:
  - Mischia spada lunga perfetta +9 (1d8+2/19-20)
voci:
  - Talenti: Allerta, Arma Focalizzata (spada lunga)
  - Equipaggiamento da combattimento: pozione di cura ferite moderate
  - Altro equipaggiamento: cotta di maglia perfetta, scudo pesante di acciaio +1, spada lunga perfetta, arco lungo composito (+1 For), mantello della resistenza +1, abito da esploratore
```


> Caratteristiche riportate a mano dalla scheda `hobgoblin-regular-warrior3-cr2`, con For 13 → 14 per l'aumento del 4° DV (la regola di avanzamento dei mostri: +1 a una caratteristica ogni 4 DV; le schede Warrior 4 e 6 del repo hanno For 14). Gli altri punteggi restano quelli della W3.

Medium humanoid (goblinoid), Warrior 5, LE. **hp 32** (5d8+10, media 32,5 arrotondata per difetto); **AC 19**, touch 11, flat-footed 18. Init +1; Vel 6 m. TS Temp +7, Rifl +3, Vol +1. BAB +5; Lotta +7.
**Mischia** spada lunga perfetta +9 (1d8+2/19-20). **Distanza** arco lungo composito (+1) +6 (1d8+1/x3). Scurovisione 18 m. Talenti: Allerta, Arma Focalizzata (spada lunga). Linguaggi: Comune, Goblin.

**Conto (legale, SRD 3.5):**
- Classe Warrior NPC, d8, BAB pieno: 5 livelli danno BAB +5, Tempra +4 (2 + 5/2), Riflessi +1 (5/3), Volontà +1 (5/3). Sono le righe della tabella SRD `npcClasses/warrior`.
- Modificatori: Cos +2 → Tempra +6; Des +1 → Riflessi +2; Sag −1 → Volontà +0. Mantello della resistenza +1 su tutti e tre → Temp +7, Rifl +3, Vol +1. Il confronto con la W3 (Temp +6, Rifl +3, Vol +1): la Tempra sale a +7 perché è buona (2 + DV/2: da 3 a 5 DV passa da +1 a +2); Riflessi e Volontà restano +3 e +1, perché 3/3 e 5/3 danno lo stesso 1.
- Pf: 5d8 + 10 (Cos +2 per livello). Media per dado: 4,5 × 5 = 22,5, più 10 = 32,5, arrotondato per difetto come nelle schede SRD (il Hobgoblin 1° da 1d8+2 ha 6 pf).
- Attacco: BAB +5, For +2, Arma Focalizzata +1, spada perfetta +1 = +9. Danno: 1d8 + For +2. Lotta: BAB +5 + For +2 = +7. L'arco resta +6 (1d8+1/x3): il composito (+1 For) non aggiunge più del suo +1, e il tiro usa la Des. Un solo attacco: BAB +5 dà un attacco (SRD, Attacco Base).
- Talenti: 1 + ⌊DV/3⌋ = 2 a 5 DV, come la scheda W3. Nessun talento nuovo a questo livello. `[INFERRED — a 5 DV i talenti sono due?; base: regola MM dei talenti dei mostri non verificata sul testo, scheda W3 (2) e W6 (3) del repo]`.
- CA: invariata, 19. Il guerriero non porta armatura migliore: la cotta perfetta e lo scudo sono gli stessi.
- Ricchezza: lo stesso corredo della scheda W3, più nulla. `[INFERRED — il corredo sta nel valore del livello effettivo 6?; base: corredo della scheda W3, tabella di ricchezza del DMG non ricostruita qui]`.
- Livello effettivo: 6 (5 di Warrior + LA +1, SRD `monsters/hobgoblin`).
- GS: 4. `[INFERRED — il GS è 4?; base: nel repo la W3 è GS 2 e la W6 GS 5, quindi GS = livelli − 1; regola GS dei PNG del DMG non riscontrata sul testo]`.
- Abilità: non ricostruite, come nella scheda W3 (il repo non le tiene per i regolari). `[INFERRED — le abilità servono per i reparti?; base: la scheda W3 e il repo non le tengono per i regolari]`.

Boost log: non è un potenziamento di una scheda esistente: è una scheda nuova costruita dalla W3 con due livelli di Warrior in più (2026-12-25, decisione del coordinatore). La W3 resta com'è, e lo scontro sulla griglia non cambia.

Notes: **solo per i reparti dell'assedio** (hobgoblin dell'orda in ARC08-18 e ARC08-19, AU 13 per la regola della AU del reparto, ARC08-02 §5). Non si usa in nessun'altra scena: la scheda del guerriero hobgoblin usata sulla griglia (`hobgoblin-regular-warrior3-cr2`) resta invariata.
