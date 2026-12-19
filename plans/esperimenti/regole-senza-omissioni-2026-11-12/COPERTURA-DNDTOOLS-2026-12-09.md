# Copertura dei dati delle regole contro srd.dndtools.org (9/12/2026)

Richiesta di Jfs (9/12): controllare se abbiamo già tutto, con i numeri. Misura fatta leggendo i nomi
dalle pagine di srd.dndtools.org (solo nomi, nessun testo copiato) e confrontandoli, normalizzati
(minuscole, senza segni), con i nomi nei dati di `sistemi/dnd35/dati/`. Un nome presente nei dati
non dice che le sue **cifre** ci siano o siano giuste: dice che la voce esiste. Gli script di
misura sono in `/tmp` e non nel repo: vanno riscritti da un nodo se la misura deve ripetersi.

## Numeri per categoria

| Categoria | Nel sito | Nei nostri dati | Buchi | Note |
|---|---|---|---|---|
| Classi base | 68 | 67 | 1: Ninja (Complete Adventurer) | `classi_manuali.toml`, 658 voci totali |
| Classi di prestigio 3.5 | 282 | 281 | 1: Lord of Tides (Sandstorm) | più `prestigio.toml`, 493 voci |
| Incantesimi (nomi unici, 23 pagine raggiungibili) | 1.591 | 1.415 | 176 | vedi sotto per libro |
| Talenti | non misurato | 2.193 + 363 | ? | la pagina `featsAll` è un indice di 110 categorie, non l'elenco: servono le pagine per manuale |
| Invocazioni (nomi e gradi) | 8 pagine | 0 | tutte | solo i numeri di classe (questo lotto); nessun nome (es. Eldritch Spear assente) |
| Manovre e stanze (Tome of Battle) | 2 pagine | 0 | tutte | solo le tabelle di classe, a una fonte |
| Poteri psionici (nomi, livello, punti) | 20 pagine | 255 poteri dell'Expanded Psionics Handbook (lotto 7) | nome, lista e livello a due fonti concordi; punti potere non coperti | fuori i poteri di disciplina del Psion e dei manuali oltre l'Expanded Psionics Handbook; costo in punti non in tabella |
| Truename, patto, ombra | 6 pagine | ombra: 69 misteri (lotto 3); patto: 51 vestigi (lotto 4); truename: 65 enunciati (lotto 5) | ombra: nome per due fonti, percorso e livello da una; patto: 32 a due fonti, 19 a una; truename: una sola fonte | nessuna scheda del Bestiario li usa |
| Mostri | 8 pagine + indice | `mostri/` del repo | non misurato | fuori dalle regole dei plugin |
| Oggetti magici | ~14 pagine | `oggetti.toml` (9 tabelle di prezzo) | non misurato | |

Incantesimi mancanti per pagina del sito (nome del file: mancanti su presenti): spellsAllCore 10/668,
spellsboed 32/128, spellsstorm 37/44, spellshob 22/23, spellstom 21/21, spellsrotw 9/9, spellsdrac 7/58,
spellsmh 5/67, spellsphb2 4/123, spellsph 10/75, spellshoh 8/30, spellsfrost 3/101, spellssand 2/67,
spellsdragonmagic 3/42, spellscity 2/8, spellsmoi 1/37; zero mancanti in dotu, lm, lom, rod, ros, rotd, wol.
Nove pagine di manuali (`spellsca`, `cadv`, `cc`, `cdiv`, `cmage`, `cscou`, `cwar`, `fc1`, `fc2`) rispondono 404 con il
nome che il menu dà: i loro incantesimi **non sono misurati** da questa fonte. Il libro di ogni sigla va riscontrato dal nodo.

**Aggiornamento del 2026-12-18 (R-222).** Gli indirizzi sono stati riprovati: tutte e nove rispondono ancora 404 e nessuna è nella sitemap. La seconda fonte è PCGen, che l'estrattore dei manuali (`estrai_liste_manuali.py`) legge già: ha gli incantesimi di Complete Arcane, Adventurer, Champion, Divine, Mage, Scoundrel e Warrior (548 voci con lista di classe o dominio, tutte già nei dati: 0 senza lista) e di Fiendish Codex II (`fc2`, 18 voci, tutte nei dati). Resta **non misurato** il Fiendish Codex I (`fc1`): PCGen non ha nessun file di quel libro e dndtools risponde 404. L'elenco è in `MANUALI_NON_RAGGIUNGIBILI` di `estrai_liste_dndtools.py`, con una prova in `test_liste_dndtools.py`. Le classi di quei nove libri non sono state riscontrate in questo lotto: restano come erano.

## Che cosa tocca le schede del Bestiario (viene prima)

1. **Artemis, Warlock 13** (nei master di ARC07, fuori da `Bestiario/`): 7d6 di eldritch blast contro 6d6 della tabella
   e 7 invocazioni conosciute contro 8, su 5 righe di 4 file e un booklet generato. Scelta di Jfs (card).
2. Incantesimi 3.5 senza lista: i 176 nomi mancanti si incrociano con le schede (nodo di misura: quante schede li scrivono).
3. Nomi delle invocazioni, delle manovre e dei poteri psionici scritti nelle schede: oggi non si giudicano.
4. Talenti: misura per manuale prima di dire che manca qualcosa (G2).

## Lotti proposti (nell'ordine; il numero del nodo lo dà il coordinatore, R-179…R-185 sono già presi)

- **Lotto A** Incantesimi mancanti: i 176 nomi con scuola e livello per classe da due fonti (dndtools e PCGen), prima quelli che una scheda usa.
- **Lotto B** Invocazioni, manovre, poteri psionici per nome: livello/grado e requisito, giudicati sulle schede (dipende da R-176).
- **Lotto C** Talenti: elenco per manuale dalle pagine di dndtools e confronto con `talenti_manuali.toml`.
- **Lotto D** Ninja e Lord of Tides, più truename, patto e magia dell'ombra se una scheda li usa.
- Mostri e oggetti magici restano fuori dai plugin: non si propongono lotti senza una misura che dica che servono.

Limiti dichiarati: misura per nome, non per cifra; una sola fonte (il sito); le pagine dei manuali che dànno 404 non sono contate.

## Seconda misura (9/12, richiesta di Jfs): equipaggiamento, combattimento, ambiente, magia generale

Stesso metodo (nomi letti da srd.dndtools.org, confronto normalizzato con `sistemi/dnd35/dati/`).

| Categoria | Nel sito | Nei nostri dati | Buco misurato | Serve al verificatore e alle schede? |
|---|---|---|---|---|
| Armi | 78 righe (tabella armi) | `armi.toml`: 72 armi con nomi italiani e alias | 19 righe senza nome uguale, ma sono note a piè di tabella attaccate al nome (Glaive4…) e munizioni | Sì, già usate (dadi e minaccia). Nessun lotto. |
| Armature e scudi | 14 righe | `creature.toml`: 30 armature e 11 scudi (nomi e alias) | 1: Gauntlet, locked | Sì, già usate (CA). Nessun lotto. |
| Oggetti magici (nomi) | circa 471 voci nelle cinque pagine (AW 101, ICA 29, PRR 22, SSW 21, WI 298) | `oggetti.toml`: 9 tabelle di prezzo per livello, nessun nome di oggetto | nomi, slot, tipi di bonus, prezzi | In parte. I bonus dello stesso tipo sono già giudicati (`bonus.toml`). Servirebbero slot (due oggetti nello stesso slot) e prezzo per oggetto. Prima va misurato quante schede nominano un oggetto con bonus. **Lotto E, condizionato alla misura.** |
| Beni, servizi, materiali speciali | 3 pagine | prezzi solo nelle tabelle di tesoro | prezzi singoli | Poco: le schede non scrivono prezzi di beni comuni. Nessun lotto. |
| Combattimento (azioni, modificatori, danni e morte, movimento) | 7 pagine, 13 attacchi speciali | movimento, DMC, lotta e attacco già giudicati | non misurabile per nome: sono regole, non liste | Già coperte dove una scheda scrive un numero. Il resto è testo di regole e non serve come dato. |
| Condizioni | 18 voci | nessun elenco (solo `termini-vietati.toml`) | elenco delle condizioni | Poco: servirebbe solo a riconoscere una condizione scritta male. Nessun lotto. |
| Ambiente e pericoli (trappole, terreni, natura) | trappole 1 pagina, natura 4 voci | niente | tutto | Solo per i moduli, non per il Bestiario: le trappole hanno GS e CD da riscontrare. **Lotto F, se Jfs lo vuole**, dopo A-E. |
| Magia generale (panoramica, scuole) | 2 pagine | scuola di 600 incantesimi in `liste_incantesimi.toml` | regole generali | No: sono regole di testo. La scuola dei 176 incantesimi mancanti entra con il lotto A. |

Esito: armi e armature sono coperte. Condizioni, combattimento e magia generale non servono come dati. Restano due candidati, gli oggetti magici (lotto E) e le trappole (lotto F), e per entrambi manca ancora la misura di quante schede li usano.

## Aggiornamento del 2026-12-18 (R-221, lotto 1)

Il lotto B (manovre per nome) è fatto per i Tome of Battle: `sistemi/dnd35/dati/sottosistemi_residui.toml` ha 204 manovre in 9 discipline, scritte da `plans/esperimenti/r221-sottosistemi-residui/estrai_sottosistemi.py` dalle pagine di dndtools e da `tob_abilities.lst` di PCGen. 200 voci hanno le due fonti concordi su nome, disciplina, tipo e livello; 4 ne hanno una sola e lo dicono (conti corretti il 18/12: i primi, 219 e 185/34, includevano 15 voci false da nomi tagliati). Una voce è esclusa per discordanza (Bloodletting Strike, Shadow Hand: Boost di 5° per dndtools, Strike di 5° per PCGen). Per disciplina: Desert Wind 27, Devoted Spirit 26, Stone Dragon 24, Tiger Claw 24, Diamond Mind 22, Iron Heart 21, Shadow Hand 21, Setting Sun 20, White Raven 19. Solo nomi e numeri: le fonti non sono OGL.

Il lotto B non è chiuso. Restano fuori i poteri psionici per nome, l'incarnum, le manovre per classe (livello di accesso, numero di conosciute e pronte) e le varianti «Novice». Nessuna regola del verificatore legge ancora il file nuovo, e infatti `verifica_scheda.py Bestiario --json` dà lo stesso risultato prima e dopo (129 schede, 0 violazioni, 97 non verificabili, 21 verificate sul libro).

## Aggiornamento del 2026-12-19 (R-221, lotto 3)

La magia delle ombre è fatta: la tabella `[ombra]` di `sottosistemi_residui.toml` ha 69 misteri (9 fondamentali, 21 da apprendista, 21 da iniziato, 18 da maestro), letti dalla pagina `magic/shadowMagic/mysteries.html` di dndtools e dalle voci «Shadow Mystery ~ Nome» di `tm_spells.lst` di PCGen. Tutti e 69 hanno le due fonti, nessuno ne ha una, nessuno sta solo in PCGen, nessuna discordanza. Il confronto vale per il nome: PCGen non porta percorso né livello, che vengono dalla sola dndtools. Restano fuori truename, patto, incarnum e i poteri psionici per nome.

## Aggiornamento del 2026-12-19 (R-221, lotto 4)

Il patto è fatto: la tabella `[patto]` di `sottosistemi_residui.toml` ha 51 vestigi, letti dalla pagina `magic/pactMagic/vestiges.html` di dndtools (livelli 1-8 con 5, 5, 6, 10, 5, 9, 3 e 4 voci, più 4 epici senza CD di legame) e dalle voci «Vestige ~ Nome» di `tm_abilities.lst` di PCGen. PCGen ne ha 32, e per tutti livello, CD e requisito concordano; i 19 restanti hanno la sola dndtools e lo dichiarano. Il libro non è nel repo, quindi l'accordo fra le due fonti non prova la stampa. Restano fuori truename, incarnum e i poteri psionici per nome.

## Aggiornamento del 2026-12-19 (R-221, lotto 5)

Il truenaming è fatto: la tabella `[truename]` di `sottosistemi_residui.toml` ha 65 enunciati, letti dalla pagina `magic/truenameMagic/utterances.html` di dndtools, in tre lessici (Evolving Mind 43, Crafted Tool 10, Perfected Map 12). L'elenco dei nomi c'era: le pagine lette in precedenza non lo avevano. PCGen non elenca gli enunciati, ha solo i privilegi di classe del Truenamer, quindi ogni voce ha la sola dndtools e lo dichiara. Il livello dell'elenco combacia per nome con la scheda di dettaglio della stessa pagina in 65 casi su 65, ma è un controllo interno. Il libro non è nel repo: se ha più enunciati della pagina, la pagina è incompleta. Restano fuori l'incarnum e i poteri psionici per nome.

## Aggiornamento del 2026-12-19 (R-221, lotto 6)

L'incarnum è fatto per i soulmeld: la tabella `[incarnum]` di `sottosistemi_residui.toml` ha 117 voci, una per coppia classe-nome, su 89 nomi distinti (Incarnate 47, Soulborn 32, Totemist 38), ciascuna con la sua chakra. Vengono dalle voci base di `moi_abilities.lst` di PCGen. Su dndtools non c'è un elenco dei soulmeld: le pagine delle classi di baseMoi non li nominano e `powersMoi.html` ha solo quattro poteri psionici, che passano al criterio dei poteri per nome. La fonte è una sola e lo dichiara. Il libro non è nel repo e non si sa se PCGen è completo. Restano fuori essentia, legami e poteri, i soulmeld delle classi di prestigio e delle razze, e i poteri psionici per nome.

## Aggiornamento del 2026-12-19 (R-221, lotto 7)

I poteri psionici dell'SRD sono fatti per nome: la tabella `[poteri]` di `sottosistemi_residui.toml` ha 255 voci dell'Expanded Psionics Handbook, 161 della lista Psion/Wilder (livelli 1-9) e 94 della lista Psychic Warrior (livelli 1-6), con nome, lista e livello. Le fonti sono due e concordano su tutte: la pagina `magic/psionics/powers/powersAllCore.html` di dndtools e `xph_spells.lst` di PCGen, dove il Wilder dà la lista Psion/Wilder. Due nomi si riscontrano solo dopo la normalizzazione («Déjà Vu»/«Deja Vu», «Insanity»/«Insanity, Psionic») e si tiene quello dell'SRD. Restano fuori i poteri di disciplina del Psion e quelli dei manuali oltre l'Expanded Psionics Handbook, dichiarati come `poteri_psionici_oltre_eph`. Il costo in punti potere non è in tabella: la riga della tabella sopra lo dice, e non c'è un lotto che lo copra. Il libro non è nel repo, quindi l'accordo fra le due fonti non prova la stampa. Con questo lotto l'elenco dei residui di R-221 è chiuso.
