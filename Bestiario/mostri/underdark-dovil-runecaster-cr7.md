# Dovil Runecaster / Deep Diviner (Diviner 5/Deep Diviner 1/Fighter 1) [TRANSCRIBED — PCGen, L1 2026-07-08]
**Faction**: unknown | **Role**: caster-arcane | **Environment**: underdark | **CR**: 7 | **Source**: PCGen export `Bestiario/pregen-pcgen/png_La_mano_rossa_del_destino/Underdark dovil runecaster deep diviner cr7.htm` | **Status**: transcribed-pcgen
> ⚠️ **`underdark` era una fazione, ma è un ambiente.** Questa scheda è una
> trascrizione PCGen del modulo RHoD **mai collocata in un arco** di questa
> campagna: l'alleanza non è stabilita, e dichiararne una sarebbe inventarla.
> Il fatto vero — che vive nel Sottosuolo — sta già in `Environment: underdark`,
> e `suggest_encounter --env underdark` la trova insieme a tutte le altre.


```statblocco
gs: 7
tipo: Medium humanoid (dwarf, hill), Wizard 5 (Diviner) / Deep Diviner 1 / Fighter 1, N
taglia: Media
spazio: 1,5 m
portata: 1,5 m
ca: 20
ca-dettaglio: touch 12, flat-footed 19 (piastre complete)
pf: 37
ts: Temp +5, Rifl +3, Vol +6
attributi: For 12 Des 14 Cos 15 Int 16 Sag 10 Car 6
velocita: 6 m
iniziativa: +6
attacchi:
  - Mischia spadone +1 a due mani +6 (2d6+2/19-20)
voci:
  - Talenti: Incantare in Combattimento, Iniziativa Migliorata, Scrivere Pergamene, Smiting Spell, Incantesimi Focalizzati (Divinazione), Arma Focalizzata (spadone)
  - Altro equipaggiamento: armatura completa, spadone +1, anello di protezione +1, libro degli incantesimi
```

> `pf-dado` tolto da `scripts/conformita_statblocchi.py`: portava «2d6+2», che non sono i dadi vita (pf-dado «2d6+2» ha 2 dadi, il testo dichiara 7 DV). I dadi non si ricostruiscono senza inventare: la composizione delle classi non è leggibile o comprende una classe non SRD. Da completare a mano.

> [GENERATO] `attributi` trascritti dalla fonte citata in `Bestiario/pregen-pcgen/` da `scripts/genera_attributi.py`.

Medium humanoid (dwarf, hill), Diviner 5 / Deep Diviner 1 / Fighter 1, N. **hp 37** (7 HD); **AC 20**, touch 12, flat-footed 19 (piastre complete). Init +6; Vel 6 m. TS Temp +5, Rifl +3, Vol +6. BAB +3; Lotta +4.
**Mischia** spadone +1 a due mani +6 (2d6+2/19-20). Incantesimi da mago divinatore, livello d'incantatore 6 (Diviner 5 + Deep Diviner 1), slot 5/5/5/4 (0, 1°, 2°, 3°), CD 13 + livello, 14 + livello per le divinazioni (scuola Divinazione; +2 Sapienza Magica sulle divinazioni); **Node Spellcasting**, Locate Node, famiglio. SLA da oggetto: *repair minor damage, comprehend languages*. Scurovisione 18 m, tratti nanici. Talenti: Incantare in Combattimento, Iniziativa Migliorata, Scrivere Pergamene, Smiting Spell, Incantesimi Focalizzati (Divinazione), Arma Focalizzata (spadone).

**Skills**: Knowledge (underdark local) +11, Survival +2, Concentration +8, Spellcraft +10, Knowledge (arcana) +10, Decipher Script +8, Knowledge (dungeoneering) +9 (43 points of 50: Diviner 5, Deep Diviner 1, Fighter 1; Int 16). Survival is cross-class (2 ranks cost 4 points). Deep diviner needs Knowledge (underdark local) 8 ranks and Survival 2.
Notes: runecaster nanico legato ai nodi terrestri dell'Underdark.

> RC-001 (2026-11-15, ADR-0134) `[CANONE — DM 2026-11-15, RC-001]`: il corredo è quello che l'export PCGen elenca alla voce «Possessions» (Full Plate, Greatsword +1, ring of protection +1, spellbook) e che i numeri della scheda già contano: CA 20 = 10, +8 armatura, +1 Des (il massimo dell'armatura completa), +1 deviazione; contatto 12 = 10, +1 Des (il limite dell'armatura vale anche al contatto), +1 deviazione. I Codex PF1e non hanno un PNG con queste tre classi e niente altro entra. Valore 5.865 mo contro i 7.200 del 7° livello (DMG 3.5, Tabella 4-23).

> `[CANONE — regola, ADR-0118]` Spadone +1 a **+6**, non +5 come nell'export: BAB +3, For +1, +1 di potenziamento, +1 Arma Focalizzata (spadone).

> correzione 3.5 da `scripts/verifica_scheda.py` (2026-11-13, decisioni del DM sulle card): il Deep Diviner fa avanzare gli incantesimi, quindi il livello d'incantatore è **6** (Diviner 5 + Deep Diviner 1) e gli slot passano da 5/5/4/3 a **5/5/5/4** (tabella del mago di 6°, specialista, Int 16). **Incidere Rune** chiede incantesimi divini che un mago non ha: al suo posto **Scrivere Pergamene**, il talento bonus del mago di 1° che in scheda mancava. «Runecaster» resta nel nome come colore.
