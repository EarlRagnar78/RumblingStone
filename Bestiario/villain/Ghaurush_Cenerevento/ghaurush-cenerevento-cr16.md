# Ghaurush «Cenerevento» — Generale Elementalista della Mano Rossa [CANONE — DM 2026-08-05]
**Faction**: mano-rossa | **Role**: boss-caster-brute | **Environment**: any (colline/accampamenti/assedio) | **CR**: 16 | **Source**: SRD *Ogre Mage* (base CR 8) + livelli di Stregone (SRD PHB); template PF1e *Advanced* per la variante | **Status**: accepted


```statblocco
gs: 16
tipo: Large giant (ogre mage), Stregone 8, LE
taglia: Grande
spazio: 3 m
portata: 3 m
ca: 22
ca-dettaglio: (−1 taglia, +5 naturale, +6 giaco di maglia +2 Large, +2 deflessione), contatto 11, colto alla sprovvista 22 — 26 con *scudo* attivo
pf: 107
pf-dado: 5d8+8d4+65
ts: Temp +11, Rifl +3, Vol +11
attributi: For 21 Des 10 Cos 21 Int 14 Sag 14 Car 22
velocita: 12 m (9 m in armatura), volo 12 m (perfetto/buono, Sop, a volontà)
attacchi:
  - Mischia spadone Large +11/+6 (3d6+7/19-20)
```

> Correzione 3.5 da `scripts/conformita_statblocchi.py`, superata dalla nota qui sotto: variante «Cenere Piena», CA 23 → **25** (29 con *scudo*): il template Advanced dà +2 di armatura naturale **e** +4 Des, cioè altri +2 alla CA. La regola rapida PF1e dice lo stesso: +4 alla CA.

> Con l'armatura naturale +5 dell'ogre mage SRD (la scheda contava +4) la variante sale a CA 26, 30 con *scudo*.


> [GENERATO] `attributi` copiati dalla riga delle caratteristiche di questa stessa scheda da `scripts/genera_attributi.py`. ⚠ Des 14 derivata dalla CA di contatto, ma la scheda scrive 10: si tiene la scheda, da verificare.

> L'avviso qui sopra lo rigenera `scripts/genera_attributi.py`, che non conta la deflessione: la CA della scheda torna con Des 10 (contatto 11 = 10 −1 taglia +2 deflessione).

Large giant (ogre magi), LE.

**Iniziativa** **+4** · **Sensi** scurovisione 27 m, visione crepuscolare

**Difesa** **CA 22** (−1 taglia, +5 naturale, +6 giaco di maglia +2 Large, +2 deflessione), contatto 11, colto alla sprovvista 22 — **26 con *scudo* attivo** · **hp 107** (**DV 5d8 + 8d4**, Stregone 8; Con 21 con *amuleto di salute +4*) · **TS** Temp +11, Rifl +3, Vol +11 · **RI 19**, **Rigenerazione 5** (fuoco e acido infliggono danni normali)

**Attacco** Vel 12 m (9 m in armatura), **volo 12 m (perfetto/buono, Sop, a volontà)** · **Mischia** spadone Large +11/+6 (3d6+7/19-20) · **Distanza** — usa incantesimi.

**Incantesimi da Stregone 8** (CL 8; CD 10 + livello + 6, +1 per Invocazione)
| Liv | Al giorno | Conosciuti (SRD) |
|---|---|---|
| 0 | 6 | *individuazione del magico, leggere il magico, prestidigitazione, resistenza, messaggio, tocco della fatica* |
| 1 | 6+2 | *scudo*, *dardo incantato*, *raggio di indebolimento*, *protezione dal bene* (CD 17) |
| 2 | 6+2 | *immagine speculare*, **polvere scintillante** (CD 18), *raggio rovente* |
| 3 | 5+1 | **velo di dislocamento**, **palla di fuoco** (CD 20) |
| 4 | 3+1 | **pelle di pietra** (RD 10/adamantio, fino a 80 danni assorbiti) |

> Gli slot sono quelli dello Stregone 8 più i bonus di Car 22 (+6): 6/8/8/6/4. Uno Stregone 8 conosce 8/5/3/2/1 incantesimi: la tabella ne scrive 6/4/3/2/1, quindi due trucchetti e un incantesimo di 1° sono ancora da scegliere [DA SCRIVERE].

> ⚠️ Uno Stregone 8 **conosce un solo incantesimo di 4° livello**. La varietà elementale di Ghaurush viene dall'**equipaggiamento**, non da slot inventati.

**Tattiche** — *Ghaurush non viene mai sorpreso e non combatte mai a terra.*

*Prima del combattimento*

1. **Pre-scontro (2 round di preavviso, sempre)**: *pelle di pietra* estesa + *scudo*. Se ha 10 minuti: anche *invisibilità* e posizione in quota.

*Durante il combattimento*

2. **Round 1**: **muro di fuoco** (bastone) piazzato per **tagliare in due il party**, con Hella dal lato sbagliato. Nessun TS, 2d6+8 fuoco a contatto — **×1,5 su Hella** (Ibrido Treant).
3. **Round 2**: **assorbimento vitale** (pergamena) su Artemis o Hella — tocco a distanza, nessun TS: aggira le difese sui TS del party.
4. **Round 3+**: *velo di dislocamento* addosso, vola a 12 m, alterna *palla di fuoco* e **cono di freddo** quando 3+ PG sono raggruppati.
5. **Se Tordek lo aggancia in lotta**: **forma gassosa** (1/giorno) — la lotta si annulla, lui esce e risale.

*Morale*

6. **Fuga** (≤ 25% pf o RD superata): *metamorfosi* in qualcosa di piccolo + *invisibilità*, oppure forma gassosa nei camini/crepacci. **Ghaurush è progettato per tornare.**

**Statistiche** For 21, Des 10, Cos 21, Int 14, Sag 14, Car 22 (20 base + *mantello del carisma +2*) · **BAB/Lotta** +7/**+16** · **Talenti** Iniziativa Migliorata, Volontà di Ferro, Incantare in Combattimento, Incantesimi Focalizzati (Invocazione), Incantesimi Estesi · **Qualità speciali** tratti dei giganti

**Equipaggiamento** (tabella PNG livello 16, DMG): *amuleto di salute +4*, *mantello del carisma +2*, giaco di maglia +2 (Large), *anello di protezione +2*, **bastone del fuoco** (*mani brucianti*, *palla di fuoco*, **muro di fuoco** — 10 cariche), 2 pergamene di **assorbimento vitale** (*enervation*: tocco a distanza, 1d4 livelli negativi, **nessun TS**), 2 pergamene di *dissolvi magie*, spadone Large.

**Capacità speciali**

**Capacità magiche (CL 9, CD basata su Car)**: *a volontà* — **oscurità**, **invisibilità**; *1/giorno* — **charme su persone** (CD 17), **cono di freddo** (9d6, **CD 21**), **forma gassosa**, **metamorfosi**, **sonno** (CD 17).

**Il puzzle dell'adamantio (la parte memorabile)**: con *pelle di pietra* attiva ha **RD 10/adamantio**. I pugni di Tordek (Bracieri, adamantio) e i Treant Adamantini di Hella la **superano**; **Aegis Fang no** (è sacra, non adamantina). Il tank del gruppo scopre di essere l'unico che non buca — e la soluzione è il compagno che di solito sta dietro.
**Il puzzle del fuoco**: la Rigenerazione 5 si spegne **solo** con fuoco o acido. L'unico fuoco affidabile del party è quello di Tordek e Artemis — e ogni fiamma che accendono è una minaccia per Hella (vulnerabilità ×1,5). **Ucciderlo costa a Hella lo spazio in cui stare.**

**Variante «Cenere Piena» (Advanced, template semplice PF1e) — CR 17**: +4 a tutte le caratteristiche, +2 CA naturale, +2 a tiri per colpire, TS e CD. Risultato: **hp 133, CA 26** (30 con *scudo*), For 25 → spadone +13/+8 (3d6+10), **cono di freddo CD 23**, *palla di fuoco* CD 22. Usare questa versione **solo se Ghaurush combatte da solo** (EL 17 = APL+4, tetto della skill di boosting).

Benchmark: PF T1-1 riga 16: CA 22 (−9), pf 107 (−133), att +11 (−15), CD 21 (−3) → **CA molto sotto, pf sotto, CD sotto**. Questo è atteso e voluto: un PNG-incantatore 3.5 non regge i benchmark PF sui numeri puri. La sua CS reale viene da **negazione del contatto** (volo + dislocamento + forma gassosa), **danni senza TS** (muro di fuoco, assorbimento vitale) e **rigenerazione**. Se il DM lo vuole "solido" a numeri, usare la variante *Advanced*.

Notes: generale elementalista alleato/vassallo di Azarr Kul, non un Wyrmlord hobgoblin (vedi dossier `Ghaurush_Cenerevento.md`). Comprimari naturali: `Bestiario/mostri/ogre-frantumapietra-barbaro6-cr9.md` (×2, EL complessivo ≈ 16,6) e `Bestiario/mostri/ogre-micelio-sporeborn-cr8.md`. Collocazione proposta: Rethmar Fase 1, oppure incontro di viaggio ARC-09 Giorni 33-38. **Nessun incantesimo non-SRD, nessun potere inventato.**

Boost log: 2026-08-02 — livelli di classe (Stregone 8) su base SRD *Ogre Mage* + equipaggiamento PNG da tabella — CR 8 → **16**; variante *Advanced* (PF1e simple template) CR 16 → **17** — motivo: serviva un incantatore-bruto della Mano Rossa capace di reggere più di 2 round contro 4 PG di livello 13 con artefatti.

Boost log: correzione dei conti (armatura naturale +5 e scurovisione 27 m dell'ogre mage SRD, slot con i bonus di Car, danno della variante con For 25) — GS 16 → 16 — la scheda contava +4 di armatura naturale, gli slot senza i bonus di Carisma e la riga 16 del benchmark con 200 pf e +25.

<!-- storico -->
- era: CA 21 (+4 naturale), colto alla sprovvista 21, 25 con *scudo*; variante «Cenere Piena» CA 25 (29 con *scudo*)
- era: scurovisione 18 m
- era: incantesimi al giorno 6/6/6/5/3, senza i bonus di Car 22
- era: variante «Cenere Piena» spadone 3d6+9
- era: benchmark letto sulla riga 16 con pf 200 e attacco +25 (la tabella del repo dà 240 e +26)
<!-- /storico -->

> correzione 3.5 da `scripts/verifica_scheda.py` (2026-11-12, lotto 2 di ADR-0126): critico di «Mischia spadone Large» scritto (19-20, tabella delle armi dell'SRD).
