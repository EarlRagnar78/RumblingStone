# ARC-08: audit e piano per portarlo al livello AP

Data: 2026-12-16. Sola lettura sul repo (main 51001921). Ogni numero qui sotto viene da un comando del repo, indicato accanto.

## 1. Cosa blocca e cosa no

Il lavoro sui file dell'ARC-08 aspetta due cose, come chiesto da Jfs.

- PR #899 e #900 (R-264, schede dei pregen e Giusto Potere di Harbek), ancora in bozza.
- Il thread «Integrare le analisi esterne nell'ARC-08 senza railroad» (fronte sotterraneo: frattura sotto lo sfiato murato, gallerie di Zeth del 372 in parte crollate, ritirata del Re sulla M7-E). Nessuna PR aperta trovata da `gh api pulls` che lo riguardi.
- La #559 (ARC-08 al 14°, Fauci GS 16) è in bozza dal 9/12 e tocca gli stessi master: R-040 la mette prima di R-041/R-043/R-047.

Il numero R-264 è già preso dalla #899/#900. Il primo libero è R-265.

## 2. Stato per area (fase 1)

| Area | Stato misurato | Giudizio contro le AP |
|---|---|---|
| Master giocabili | `ARC08-DEF-1` (Sessione 1) e `ARC08-DEF-2` (Sessione 2) esistono; `validate_modules.py`: 7 master conformi, 0 errori | DEF-1 e DEF-2 sono a livello DEF |
| Sessioni 3 e 4 | **`ARC08-DEF-3-DALLE-PROFONDITA` e `ARC08-DEF-4-TEMPESTA-E-VITTORIA` non esistono.** Il piano `PIANO-MASTER-DEF-ARC08-ARC09-STANDALONE.md` (righe 132-143) le prevede; il materiale sta ancora nella Guida DM (`ARC08-01`, righe 1506-2111 per il Cuore e il 3B, 2063-2680 per la Sessione 4) più `ARC08-10`, `ARC08-11` e la Cerimonia | È il buco più grande: il finale con i PG veri, la battaglia aerea e l'Apparizione non hanno un master. Base del piano (da rimisurare): DEF-3 7/23 congegni, nessuna via non combattente, nessuna contingenza; DEF-4 10/23 congegni, nessuna via non combattente |
| Boss | Fauci di Palude: scheda in revisione nella #559 (GS 15→16, carte R-042 in attesa). Grimjaw, Gorthak, Re Thorek: canone fissato il 26-30/11 (`pregen-ciechi-arc08`). Skullcrusher è ARC-07 (R-173, altro thread) | Da verificare dopo la #559, non prima |
| Battaglie campali | `ARC08-18` libretto (472 righe), `mass_combat_guide_Dm` (663), `ARC08-17` banco (261), `ARC08-19` segreti dell'orda (232). **Non li ho letti per intero**: l'audit di contenuto contro Heroes of Battle e il mass combat di Kingmaker è il primo passo del lotto L6 | Non valutabile ora |
| Handout | `ARC08-15` (495 righe). `misura_craft --copertura`: handout ARC-08 coprono 1 congegno su 15 (7%), debito verso i banchi 7. Il resto dell'arco è a 11/15 (73%) | Il punto più debole dopo i due master mancanti |
| Tattiche e spotlight | `misura_craft --spotlight`: ARC-08 50% 🟡 sbilanciato (norma pc-protagonism: oltre il 40% è sbilanciato); DEF-5 di ARC-07 36% | Da riequilibrare nei master nuovi |
| Immagini | 35 webp in `immagini/`; l'atlante `ARC08-14` è del 2026-07-02 e dichiara la rinomina «non ancora applicata» | Non toccare finché R-050 (FLUX) non decide la pipeline |
| INFERRED | ARC-08: 17 marcatori nei master e nei file comuni (`grep -c`); inventario del repo 55 aperti (`inventory_inferred.py`) | R-048 ne tratta una parte |
| Piano ARC-08 | R-044 dice che `ARC08-18` r.154-156 afferma «il comandante non muore»; ora `grep "non muore"` non trova nulla in ARC08-01, -02 e -18. La misura di R-044 cita un nome file inesistente (`ARC08-18-LIBRETTO.md`) | R-044 sembra già chiuso nei fatti: da confermare con il thread che l'ha trattato, poi Visto |

## 3. Mappe

### 3.1 Misura meccanica (verificatori esistenti)

- `qualita_mappe.py` sui tre file L e sui due DEF: 13 mappe, 0 errori, 0 avvisi, voto medio 97. Le più basse sono 1A-1, 1A-2, 2B-corretta, 3Y, 5 e H3-1 a 94, per copertura, vuoto ed esposizione.
- `collaudo_mappe.py`: 13 mappe, 0 errori, 21 avvisi (M1, M2, M4), soglie dichiarate euristiche e non calibrate.
- Contratti JSON: 12 in `Mappe/fortezza-json/`, 12 griglie tracciate. Le sette «mappe» dell'atlante senza griglia propria (2B frontale, 2C sezione, 2 schieramento, 3 movimenti, 4 danni, 3X, 4X) sono viste o tabelle, non griglie.

Questi verificatori dicono che ogni mappa regge da sola. Non misurano la coerenza fra epoche: nessuno script confronta il 372 con il 1372 (`grep 372 scripts/*.py` non trova niente di pertinente). Per questo la coerenza va misurata a parte, ed è quello che segue.

### 3.2 Coerenza 372 / 1372 della parte di superficie

Fonti del 372: `ARC07-MAPPE-DEFINITIVO.md` MAPPA M7-B (cortile 24×18 quadretti, r.673-775) e le decisioni D44-D48 in `ARC07-MAPPE-HAMMERFIST-372-1372.md`. Fonti del 1372: `Hammerfist-L2-REVISED` (2A, tabella misure, r.20-100) e `Hammerfist-L3-REVISED` (H3-1, r.22-176). Il confronto d'epoca era già stato abbozzato in `plans/esperimenti/a3-arc08/ZONE-HAMMERFIST-372-1372.md`, che resta una proposta «da approvare».

Risultati, tutti misurati sulle griglie e sui contratti:

1. **Quasi nessun oggetto del cortile del 372 compare nel 1372.** Nel 372 il cortile ha la fucina originale (B-E05), l'incudine del rito (C07), il pozzo sulla cisterna (T08), le campane della torre nord (T04), le due gru (B10, W10), la postierla (W18) e la torre est (X18). In `Hammerfist-L2`, `Hammerfist-L3`, `ARC08-DEF-2` e `ARC08-01` queste parole non compaiono mai (`grep` su fucina originale, pozzo, campane, gru, postierla, sacrario). L'unico oggetto che sopravvive è la statua. La tabella ZONE (righe 13-16) le fa sparire o le sposta («sacrario», «gru sparite») come proposte `[INFERRED]` mai approvate: è il contrario di «riprendere gli oggetti del 372 senza stravolgerli».
2. **L'asse porta-statua del 372 si è spezzato.** Nel 372 la porta principale (L-M18) e la statua (L-M05) stanno sulla stessa verticale, collegate dal selciato. Nel 1372 la ZONE dice che quella porta è la Porta Interna (riga 7). Ma la Porta Interna è a BG-BJ in 2A (AI-AL in H3-1) e la statua a BA-BB in 2A (AC-AD in H3-1): 6 colonne, cioè 9 m, di scarto. La ZONE dice che la statua si è spostata «verso il monte», non di lato.
3. **La torre nord del 372 non può essere B2.** Nel 372 la torre nord (S-T04) sta 7 colonne (10,5 m) a est della statua. `Hammerfist-L2` r.38, 215, 240 e 670 e `Hammerfist-L3` r.100 e 155 dicono che B2 è la torre nord del 372, ma B2 sta in CM-CT (2A) e BO-BT (H3-1): circa 38 colonne (57 m) a est della statua. Le due affermazioni non possono essere vere insieme. Ho cercato una decisione datata di Jfs su «B2 = torre nord del 372» in memoria, `memoria_storica.py` e nella ZONE: non c'è; nella ZONE (riga 10) è `[INFERRED]` («o ne è la base»). Va quindi trattata come ipotesi che qualcuno ha scritto come fatto.
4. **La porta alla montagna del 372 (O-P04) e l'atrio del 1372.** La porta è a 3-4 colonne dalla statua ed è larga 2 quadretti (3 m). L'atrio (BG-BJ riga 20 in 2A, AI-AL03 in H3-1) è a 6-9 colonne dalla statua ed è largo 4 (6 m). La Porta Interna è larga 6 m in L2 e due quadretti (3 m) in M7-B.
5. **Il cortile non è lo stesso spazio.** Nel 372 il cortile è 24×18 quadretti dichiarati 36×27 m, ma le righe 01-03 sono cielo: il cortile murato è di 15 righe (22,5 m). In 2A è 90×30 m, in H3-1 il cortile interno ha 20 righe aperte (30 m).
6. **Le quote reggono.** Cortile a +100 m (620 s.l.m.), torre nord e cittadella a +120 m, piana a 520 m: uguali nelle due epoche (decisione del 4/11, P16). Nessuna correzione.
7. **Nomi e personaggi.** M7-B dice Re Thorek I e il 1372 Re Thorek XIII: coerente con la dinastia, nessuna correzione.

Elenco delle mappe di superficie da rigenerare o ritoccare per questo: **2A** (zona del cortile interno, righe 21-40, B1/B2, atrio, statua, tunnel), **H3-1** (tutta), **MAPPA 1** di regia solo se si sposta B2, e i due contratti `HF-2A` e `HF-H3-1`. Le mappe 1A-1, 1A-2, 1A-3, 1D, 2B-corretta e 4 non toccano il nucleo del 372.

### 3.3 Coerenza della parte sotterranea

- Nessun file dell'ARC-08 cita M7-D, M7-E o M7-F (`grep -rn "M7-[DEF]" "08_…"` non trova nulla), solo la ZONE e il censimento. Le tre griglie del 1372 sono in `07_…/Mappe/hammerfist-372-1372/`.
- La catena dell'ARC-08 è tunnel dietro la statua, passaggi antichi (3X, senza griglia), ponte sospeso (3Y), incrocio dei sei tunnel (3Z), Cuore (MAPPA 5). La catena dell'ARC-07 è tunnel della statua, gallerie di Zeth (M7-E, 34×24 quadretti, un solo salone), fucina grande (M7-F), Cuore. In M7-E non c'è né un baratro né un incrocio a sei bocche, quindi 3Y e 3Z non hanno un posto: o stanno sotto M7-F, o sono l'espansione sotterranea che Jfs chiede di considerare. Va deciso dove.
- Il Cuore regge: CM-1 (33×27 a 3 m) è 99×81 m, la MAPPA 5 (67×53 a 1,5 m) è 100×80 m. Restano da verificare la porta di mithral (P-Q01 in CM-1, AE05-AJ05 in MAPPA 5) e l'altare a +3 m contro i 25 m della Guida (la ZONE, punto 7, li dava già come contraddizione).
- Questo fronte coincide con quello che sta riscrivendo il thread sulle analisi esterne. Nessuna mappa sotterranea va toccata prima che quella PR sia unita.

## 4. Scelte che sono di Jfs (una card per ciascuna)

Le propongo in questo ordine, ognuna con la consigliata. Non le apro finché il coordinatore non dà il via a portarle.

- **S1. Dove sta il nucleo del 372 nel cortile del 1372.** A (consigliata): il nucleo resta centrato sull'asse della Porta Interna, la statua torna sull'asse (6 colonne a est), l'atrio e la porta della montagna ricalcano O-P04, B2 non è più «la torre nord del 372» ma il bastione nuovo costruito sopra e accanto al suo moncone (che si vede ancora nel muro nord, con le campane). Si cambiano pochi coordinate e testi. B: il nucleo sta a est sotto B2, e si spostano porta, statua, atrio, tunnel, anelli dei 90 nani e tutte le posizioni di H3-1 e DEF-2 Scene 6-7. Rigenera molto di più.
- **S2. Oggetti del 372 che sopravvivono.** Consigliata: tutti restano e restano riconoscibili: fucina originale spenta ma al suo posto, incudine = altare di Moradin del cortile (già in `hammerfist_encounters` r.204), pozzo e cisterna (avvelenati dal soffio il Giorno 3), campane del moncone, anelli di ferro delle gru, la postierla murata con l'arco ancora visibile. È coerente con la richiesta di non stravolgere il 372. L'alternativa è la tabella ZONE (sacrario, gru sparite).
- **S3. Dove stanno 3Y e 3Z rispetto a M7-E e M7-F.** Dipende dalla PR del thread sul fronte sotterraneo; si decide dopo il suo merge, con la consigliata che scrive quel thread.

## 5. Piano a lotti (una PR per nodo)

Misura comune a tutti: confronto contro main con `qualita_mappe.py`, `collaudo_mappe.py`, `validate_modules.py`, `validate_maps.py`, `misura_craft --copertura --spotlight` e, per le mappe, la sovrapposizione 372/1372 del lotto L1.

| Nodo | Lotto | Catena | Dipende da | Misura di chiusura |
|---|---|---|---|---|
| R-265 | L0: audit, piano e nodi nel piano master (questa PR, nessun file ARC-08) | `autore-documenti` | nulla | `piano_ripresa.py --check` verde |
| R-266 | L1: verificatore di sovrapposizione 372/1372 (dati delle ancore e degli oggetti in un JSON, script che controlla asse, distanze e oggetti presenti nei contratti) | `sviluppatore`, `cartografo`, `autore-documenti` | R-265 | oggi 7 oggetti del 372 su 8 assenti nel 1372 e 4 scarti di asse; a fine L2 0 |
| R-267 | L2: cortile interno 1372 coerente col 372 (2A, H3-1, contratti, SVG e UVTT rigenerati, testi di DEF-2 Scene 6-7 e Guida) | `cartografo`, `regolista`, `autore-prosa-gioco`, `custode-canone`, `lettore-a-freddo`, `autore-documenti` | R-266, #899, #900, #559, card S1 e S2 | verificatore L1 a 0 scarti; voto `qualita_mappe` non sotto 94 |
| R-268 | L3: sotterraneo 3X-3Y-3Z-5 coerente con M7-D/E/F e CM-1; griglia nuova per 3X | `cartografo`, `custode-canone`, `autore-documenti` | PR del thread sulle analisi esterne, card S3 | nessuna mappa sotterranea senza posto nella catena; 3X con contratto JSON |
| R-269 | L4: `ARC08-DEF-3-DALLE-PROFONDITA` (Cuore, 3A pregen, passaggio di testimone, 3B Rumbling Stones) | `autore-master`, `cartografo`, `regolista`, `autore-prosa-gioco`, `custode-canone`, `lettore-a-freddo`, `autore-documenti` | R-268, R-267 | sette passi del ciclo del master (ADR-0075); congegni da 7/23 a almeno la fascia di DEF-1 e DEF-2 |
| R-270 | L5: `ARC08-DEF-4-TEMPESTA-E-VITTORIA` (battaglia aerea 4A, carica, Apparizione, Cerimonia, esiti) | stessa catena di L4 | R-269 | come sopra, e spotlight sotto il 40% |
| R-271 | L6: battaglie campali (libretto, mass combat, banco, segreti): audit di contenuto contro Heroes of Battle e le AP, poi correzioni | `regolista`, `autore-master`, `custode-canone`, `autore-documenti` | R-267 | audit con lacune per riga, poi chiusura delle lacune; il libretto dice le regole del 26-30/11 |
| R-272 | L7: handout e tattiche al formato AP (ARC08-15, handout dei DEF nuovi, schede da tavolo) | `autore-prosa-gioco`, `impaginatore`, `lettore-a-freddo`, `autore-documenti` | R-269, R-270 | copertura handout da 1/15 a almeno 10/15 |
| R-273 | L8: booklet e PDF dei DEF, lettura da DM al tavolo con il PDF prima di consegnare, documentazione | `impaginatore`, `lettore-a-freddo`, `autore-documenti` | R-267..R-272 | `validate_booklets.py` verde; lettura a freddo registrata |

L'ordine reale lo decide `piano_ripresa.py --ordine`. L1 e L6 (solo audit) si possono fare subito in parallelo. L2 e L3 non partono prima del via del coordinatore e dei merge indicati. Sulla catena: L1 chiede `sviluppatore`, che non è nella catena data dal coordinatore.

## 6. Cosa non ho fatto

- Non ho letto per intero il libretto, il mass combat, il banco, i segreti dell'orda e gli handout: la loro valutazione contro le AP è il lavoro del lotto L6 e L7.
- Non ho riletto le Sessioni 3 e 4 della Guida riga per riga. Le cifre su DEF-3 e DEF-4 sono quelle del piano, da rimisurare.
- Non ho misurato le immagini.
- Non ho scritto nulla nei file dell'ARC-08.

Documentazione da aggiornare: `plans/PIANO-RIPRESA-ORCHESTRATA.md` (nodi R-265..R-273 nell'ondata E), `plans/INDEX.md` e `plans/CHANGELOG.md` con la voce MS in `plans/MEMORIA-STORICA.md`, `plans/PIANO-MASTER-DEF-ARC08-ARC09-STANDALONE.md` (stato di DEF-3 e DEF-4), `plans/esperimenti/a3-arc08/ZONE-HAMMERFIST-372-1372.md` (esito delle card S1-S3), `MAPPE-CENSIMENTO.md` e `08_…/ARC08-00-INDICE.md` a lavoro fatto.
