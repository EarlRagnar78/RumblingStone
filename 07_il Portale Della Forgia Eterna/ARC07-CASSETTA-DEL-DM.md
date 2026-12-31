# ARC-07 — La cassetta del DM
<!-- breve: La cassetta del DM -->

> **A cosa serve.** L'arco ha cinque master e quasi tredicimila righe. Sono
> scritti bene e sono profondi, ma **al tavolo non si consultano**: nessuno cerca
> un PNG in mezzo a milleseicento righe mentre quattro persone aspettano.
>
> <!-- storico -->
> Questa è la fetta che mancava — l'**apparato d'uso** di
> [ADR-0018](../plans/adr/ADR-0018-apparato-uso-obbligatorio.md), che l'arco
> aveva **una voce su nove** (il quick-reference dentro ogni master). Sei pagine
> che nessuno legge per piacere, e che si aprono ogni volta che si gioca.
>
> **Modello**: `10-stand-alone/Il-Drappo-di-Tarsilia/08-CASSETTA-DEL-DM.md` e
> `08_La Battaglia Di Hammerfist/ARC08-16-CUE-SONORI.md`.
> **Stato**: apparato d'uso (non canone narrativo). **Data**: 2026-08-31.
> <!-- /storico -->

⚠️ **Cosa questo file NON fa.** Non riscrive niente, non aggiunge fatti e non
decide nulla: **rimanda**. Dove i master tacciono — ed è il caso di qualche tic
vocale — la voce è stata scelta qui ed è canone, e il DM la cambia senza
chiedere il permesso a nessuno. I master restano la fonte di verità<!-- storico -->
(ADR-0018: i cinque `ARC*-DEF-*` non si riscrivono retroattivamente)<!-- /storico -->.

| § | Cosa |
|---|---|
| 1 | Il foglio del cast — chi parla, cosa vuole, come suona |
| 2 | Come si pronunciano |
| 3 | Indice dei read-aloud — **260 blocchi**, dove sono |
| 4 | I suoni dell'arco |
| 5 | Il momento da fotografare, uno per master |
| 6 | Accessibilità |
| 7 | Cosa resta scoperto, dichiarato <!-- storico: riga --> |

---

## §1 · Il foglio del cast
<!-- breve: Il foglio del cast -->

Una riga a testa. **Il tic vocale è la colonna che conta**: è ciò che rende un
PNG riconoscibile senza fare accenti, ed è la cosa che al tavolo si dimentica per
prima.

### Chi sta dall'altra parte

| Chi | Cosa vuole | Il tic | Dove |
|---|---|---|---|
| **Terros l'Antico** — guardiano del Nodo di Terra, GS 15 | che nessuno tocchi lo Smeraldo. Non odia: **custodisce** | parla **lentissimo**, come chi non ha mai avuto fretta in diecimila anni. Non alza mai la voce, nemmeno quando colpisce | `DEF-1` §8 |
| **La Sentinella di Mithral** — l'anticamera | verificare chi entra. Non uccide chi supera la prova | **non parla**: risponde battendo. Un colpo = no, due = passa. | `DEF-1` §7b |
| **Skullcrusher il Nero** — il duello a −1000 | vincere davanti all'orda, perché il potere è ciò che gli altri hanno visto | dice **il nome** dell'avversario prima di colpire, ogni volta | `DEF-4` Scena 11 |
| **Zog'tar** — il generale dell'orda | prendere Hammerfist. Sa uccidere diecimila uomini | parla ai suoi **contando**: «due file», «tre ore», «cento» | `DEF-4` Scena 8 |
| **Balvar Fuocospento** — il runaio esiliato, consigliere | incidere di nuovo, per chi glielo lascia fare | **non smette di lavorare mentre ti parla**. La punta sull'ardesia continua sotto le sue frasi | `DEF-4` Scena 7 |
| **Grask** — l'araldo col corno, fuori dalla tenda | non perdere più il corno | **non parla: soffia** | `DEF-4` Scene 6-8 |
| **Vatore** (Sal a −1000) | la stessa cosa che vuole Sal oggi, mille anni prima | il tono del **collega**, non del nemico. Riconosce una firma, non un debito | `DEF-4` Scena 9 |

### Chi sta dalla vostra

| Chi | Cosa vuole | Il tic | Dove |
|---|---|---|---|
| **Durik** — il cane di pietra di Hella, nato dalla polvere di Terros al rito dello Smeraldo | stare fra Hella e il pericolo («Protegge Hella», la risposta data a Moradin nel viaggio) | **non parla e non abbaia**: suoni di pietra, un click, uno strofinio, una faglia lontana. Il click vuol dire che qualcosa si muove sotto i piedi<!-- storico --> *(corretto 2026-09-24: la riga lo diceva un nano che parla)*<!-- /storico --> | `DEF-1` §9 fase 3 · `DEF-3` §7 |
| **Therysol** — veglia il corpo di Hella | che qualcuno resti col morto. Non scende: veglia | frasi **corte e complete**. Non chiede mai niente | `DEF-2`, `DEF-3` |
| **Re Thorek I** — Hammerfist ≈372 DR | reggere le mura fino all'alba | parla **al plurale** anche quando parla di sé: «la fortezza pensa» | `DEF-4` Scena 4 |
| **Durin** — la pattuglia, di notte | portare a casa i suoi | ride **prima** di dire una cosa seria | `DEF-4` Scena 2, Appendice A |
| **Thorgrim Barbadiferro** — l'antenato | che l'ascia torni in una mano che sa perché | nomina **il sangue**, mai la persona: «il sangue riconosce il sangue» | `DEF-4` Scena 4 |
| **Sorella Brynja** — la cappella della fortezza | che all'alba ci siano incantesimi per le mura | **conta ad alta voce**, sempre; fa ogni domanda due volte, la seconda più piano | `DEF-4` Scena 5 |
| **Kettra** — l'alchimista del re | finire le fiasche per le mura prima dell'alba | **ride** quando qualcosa sta quasi per andare storto, e solo allora | `DEF-4` Scena 5 |
| **Gunnvor** — la maestra armaiola | che i duecento vecchi e ragazzi vadano sulle mura con un'arma vera | conta tutto in **braccia**: una pozione «vale un braccio» | `DEF-4` Scena 5 |
| **Hrodgar** — il capitano delle mura | tenere il tratto est finché il re non gli dice di lasciarlo | dà gli ordini con **una parola sola** | `DEF-4` Scena 10 |
| **Hald** — il nipote di Balvar, di guardia | il master non lo dice: è una recluta di diciannove anni, e non sa che lo zio esiliato è vivo, né che è nel campo | poco e **a bassa voce**; si drizza quando passa il capitano | `DEF-4` Scena 10 |
| **Il Custode** (ruolo, non persona) | leggere i pannelli e ricordare un fatto vero | — (è una funzione: la assume un PG) | `DEF-2` §3-4 |

⚠️ **Fauci** e **Skullcrusher** arrivano da prima di quest'arco e tornano dopo:
la loro voce sta dove è nata, nella Battaglia di Hammerfist<!-- apparato --> (`08_La Battaglia Di Hammerfist`, `Bestiario/villain/`)<!-- /apparato -->.
Non rifarla qui — **due versioni di una stessa voce sono peggio di nessuna**.

---

## §2 · Come si pronunciano
<!-- breve: Come si pronunciano i nomi -->

Un nome su cui il DM esita è un nome che sparisce dal gioco: si sente una volta,
non torna, e il PNG resta senza etichetta.

| Si scrive | Si dice | Nota |
|---|---|---|
| **Terros** | *TÈR-ros*, accento sulla prima | non «terròs» |
| **Zog'tar** | *ZOG-tar*, l'apostrofo è uno stacco netto, non una vocale | |
| **Balvar Fuocospento** | *BAL-var*, e il cognome **si traduce sempre**: è un soprannome, non un casato | |
| **Thorgrim** | *TÒR-grim*, la *h* non si sente | come Thorik |
| **Thorek** | *TÒ-rek* | ⚠️ si confonde con **Thorik** (il PG) a voce: dì sempre «**Re** Thorek» |
| **Therysol** | *te-RÌ-sol* | |
| **Durik** | *DÙ-rik* | ⚠️ e si confonde con **Durin**: uno emerge dal rituale, l'altro è la pattuglia di mille anni fa. Se li usi nella stessa serata, chiama il secondo «Durin della pattuglia» |
| **Vatore** | *va-TÓ-re* | è **Sal** a −1000: al tavolo non dirlo mai per primo |
| **Kettra** | *KÈT-tra* | |
| **Brynja** | *BRÌN-ia* | la *j* si legge *i* |
| **Gunnvor** | *GÙNN-vor* | |
| **Grask** | *GRASK*, una sillaba | |
| **Hrodgar** | *RÒD-gar*, la *h* non si sente | |
| **Hald** | *HALD*, una sillaba, la *h* aspirata | ⚠️ non confonderlo con **Hella**: chiamalo «il ragazzo di Hrodgar» se serve |
| **Hammerfist** | all'inglese, *HÀMMER-fist* | è così che lo dicono i giocatori da nove archi: non correggerli |

---

## §3 · Indice dei read-aloud — 260 blocchi
<!-- breve: Indice dei read-aloud -->

> **Perché esiste.** Un read-aloud si prova **prima, ad alta voce**: è l'unico
> modo perché suoni come una scena invece che come un paragrafo. Con 260 blocchi
> sparsi su cinque file, senza un indice non si prova niente e si legge tutto a
> freddo.

**Come si usa**: la sera prima, apri le tre righe più dense della sessione che
giocherai e leggile a voce. Tre. Non trenta.

### Il Piano della Terra & Terros — **130 blocchi**
<!-- rimandi: master 1 -->

| N. | Dove |
|---|---|
| 15 | Meccanica sintetica (3.5) — dentro §6-bis |
| 10 | §6-bis Seme-Mercato di Varis |
| 10 | §7b Anticamera della Magnetite — la Sentinella |
| 8 | L'apertura dell'Affresco A5 |
| 7 | testata dell'arco · 7 in §8b Il Distacco |
| 6 | §8a L'arrivo — i primi sei secondi |
| 5 | §9 fase 2, la regia dei tre round |
| 4 | §6 Cristalli Viventi · 4 in §8c-2b · 4 in §9 fase 1 · 4 in Round 1 |
| 3 | §7a il salto co-op · Skill Challenge · Round 2 · fase 3 |
| ≤2 | §1 highlight · §2 ingresso · §3 gravità · §4 viaggio · le 4 zone · eventi · §5 Xorn · §10 · §11-bis · §12 |

### Il Ritorno e gli Affreschi — **39 blocchi**
<!-- rimandi: master 2 -->

| N. | Dove |
|---|---|
| 6 | ⚒️ Tordek — le mani fredde, e poi lo zaino |
| 4 | testata |
| 3 | 🔮 Artemis — la porta · 🌙 Hella — dall'altra parte |
| 2 | Artemis davanti alla porta del Tempo · 🛡️ Thorik · «prima la regola» |
| 1 | gli otto affreschi (A1-A8), zone A e B, §3 Cronaca, §5 Visione Condivisa, §6 Stanza della Corona, mappa S-2 |

### La Resurrezione di Hella — **30 blocchi**
<!-- rimandi: master 3 -->

| N. | Dove |
|---|---|
| 7 | §6 Il debito della radice |
| 5 | testata |
| 4 | §4 Il rito corale · §7 Il risveglio |
| 3 | §3 Il Cuore di Moradin |
| ≤2 | §2 l'altare · §5 i tre doni · §8 il racconto delle prove · tesoro |

### Il Viaggio a Mille Anni fa — **43 blocchi**
<!-- rimandi: master 4 -->

| N. | Dove |
|---|---|
| 7 | Scena 9 Vatore · 7 il Sigillo di Ossidiana (Appendice B) |
| 6 | Scena 7, Balvar |
| 4 | testata · Scena 11 Skullcrusher |
| ≤2 | §0 quickstart · le 3 zone · le altre scene · supporto PF1e |

### Il Ritorno a Hammerfist — **18 blocchi**
<!-- rimandi: master 5 -->

| N. | Dove |
|---|---|
| 5 | testata |
| 3 | §5 La pulizia → passaggio all'ARC-08 |
| 2 | §3 L'accensione del Rubino · §4 La manifestazione · mappa CM-1 |
| 1 | stato di consegna all'ARC-08 · zone 1-2 · budget PX |

<!-- apparato -->
> **Come si rigenera** quando i master cambiano — l'indice cita **file e §**, mai
> i numeri di riga, proprio per invecchiare piano:
>
> ```bash
> cd "07_il Portale Della Forgia Eterna"
> python3 - <<'PY'
> import re, pathlib
> for f in sorted(pathlib.Path('.').glob('ARC07-DEF-*.md')):
>     sez, gruppi = '(testata)', {}
>     for ln in f.read_text(encoding='utf-8').split('\n'):
>         m = re.match(r'^##+\s+(.*)', ln)
>         if m: sez = m.group(1).strip()[:58]
>         if re.match(r'^>\s*\*', ln): gruppi.setdefault(sez, []).append(ln)
>     print(f"\n{f.name} — {sum(len(v) for v in gruppi.values())}")
>     for s, v in sorted(gruppi.items(), key=lambda k: -len(k[1])):
>         print(f"  {len(v):>3}× {s}")
> PY
> ```
<!-- /apparato -->

---

## §4 · I suoni dell'arco
<!-- breve: I suoni dell’arco -->

**Descrizioni, mai titoli di brani**: ognuno usa quello che ha, e il file non
invecchia con le piattaforme.

> **La regola di quest'arco**, e non è quella dell'ARC-08. Là il fragore era lo
> stato di riposo e i suoni si spegnevano per fare spazio. **Qui il silenzio è lo
> stato di riposo**: il Piano della Terra non ha vento, non ha uccelli, non ha
> acqua. Ogni suono che metti dentro **pesa il doppio**, e va tolto appena ha
> fatto il suo lavoro.

| Momento | Che suono |
|---|---|
| **L'ingresso nel Piano** (`DEF-1` §2) | il **cambio di gravità si sente**: un tonfo sordo sotto lo sterno, una volta sola. Poi niente, e il niente dura |
| **Il viaggio, zone 1-4** (`DEF-1` §4) | il passo sul cristallo, che cambia timbro a ogni zona: vetro, poi legno, poi pietra bagnata. **È l'unico cue del viaggio** |
| **Il campo dei Cristalli Viventi** (`DEF-1` §6) | un accordo lunghissimo, appena udibile, che **c'era già da prima** che entrassero. Se il tavolo se ne accorge tardi, è perfetto |
| **La Sentinella** (`DEF-1` §7b) | metallo su metallo, **due colpi**, e poi il silenzio che aspetta una risposta |
| **Terros — l'arrivo** (`DEF-1` §8a) | ⚠️ **taglia tutto.** Il boss entra nel vuoto: nessuna musica sotto i primi sei secondi. La roccia che si muove è l'unico suono, e arriva **da sotto** |
| **Il Rituale dello Smeraldo** (`DEF-1` §9) | qui, e **solo qui**, un tono che cresce per tre round e si chiude di colpo sull'incastonatura |
| **La Sala e gli Affreschi** (`DEF-2`) | eco lunga di stanza vuota. Le voci dei PG tornano indietro: falle tornare anche quando parlano piano |
| **Il Cuore di Moradin** (`DEF-3` §3-4) | **un battito.** Uno solo, lento, che si sente col corpo più che con l'orecchio. Smette quando Hella apre gli occhi |
| **Hammerfist ≈372 DR, di notte** (`DEF-4` zona 2) | diecimila tende: cuoio, ferro, e voci in una lingua che non si capisce. **Mai grida**: è un accampamento che dorme |
| **Le mura all'alba** (`DEF-4` Scena 10) | tamburi, e sotto i tamburi **il drago che non si vede ancora** |
| **Il duello con Skullcrusher** (`DEF-4` Scena 11) | il pubblico. Non i colpi: **la folla che reagisce ai colpi** |
| **Il ritorno e la manifestazione** (`DEF-5` §4) | silenzio pieno, poi **una voce sola** che riconosce chi è arrivato |

---

## §5 · Il momento da fotografare
<!-- breve: Il momento da fotografare -->

Uno per master: il picco che il DM sa in anticipo, e che non manda di fretta.

| Master | Il momento | Perché è quello |
|---|---|---|
| `DEF-1` | **Il Distacco** — l'Altare si centra sul guardiano (§8b) | è il round in cui il tavolo capisce che la stanza combatte con loro, non contro |
| `DEF-2` | **La Visione Condivisa** dei Quattro Eroi (§5) | l'unico momento dell'arco in cui i quattro vedono **la stessa cosa** |
| `DEF-3` | **Hella apre gli occhi** (§7) | tre sessioni di lutto si chiudono in una riga. Non aggiungere niente dopo |
| `DEF-4` | **Il colpo finale del duello** (Scena 11): chi abbatte Skullcrusher, e *«com'è che lo fai?»* | il drago di mille anni fa cade per mano loro, o fugge ferito. Il gesto di Thorgrim con l'ascia di Thorik (Scena 4) è già stato giocato |
| `DEF-5` | **La manifestazione** (§4) | la disfatta che si ribalta davanti a chi l'aveva già data per persa |

⚠️ **La regola**: un beat che non sa qual è il suo picco lo brucia correndo. Se la
serata è in ritardo, **si taglia altro** — non questo.

---

## §6 · Accessibilità
<!-- breve: Accessibilità -->

- **Daltonismo**: nelle mappe dell'arco il colore non porta mai da solo
  un'informazione — le zone hanno anche un simbolo e un numero. Se descrivi a
  voce, di' *«la piattaforma tre»*, non *«quella verde»*.
- **Dislessia e carico di lettura**: nessun giocatore deve leggere handout in
  silenzio al tavolo. Gli affreschi (`DEF-2` §4) **si raccontano**, non si passano.
- **Carico cognitivo**: la gravità 2× (`DEF-1` §3) è la regola che affatica di più.
  Tienila su **un foglietto solo**, e ripetila a voce ogni volta che qualcuno
  dichiara un movimento invece di aspettare che se la ricordino.
- **Sicurezza emotiva**: quest'arco contiene una **resurrezione** e il lutto che
  la precede. È il tipo di scena che tocca cose vere: se qualcuno al tavolo ha
  perso qualcuno di recente, si chiede prima, in privato, e si è pronti a
  giocarla più corta.
- **Ritmo**: il master `DEF-1` è lungo il doppio degli altri. Se la sessione è di
  tre ore, **arriva fino alla Sentinella e fermati lì**: è una soglia naturale.

<!-- storico -->
---

## §7 · Cosa resta scoperto — dichiarato

Perché nessuno creda che l'arco sia a norma quando non lo è ancora (è la stessa
onestà di `ARC08-16-CUE-SONORI.md`).

| Voce ADR-0018 | Stato |
|---|---|
| 1 · foglio del cast | ✅ §1 |
| 2 · pronuncia | ✅ §2 |
| 3 · indice read-aloud | ✅ §3 |
| 4 · inserto per lo schermo | ✅ **già esistente**: il §0-bis quick-reference dentro ogni master |
| 5 · cue sonori | ✅ §4 |
| 6 · momento da fotografare | ✅ §5 |
| 7 · **prop fisici** | ✅ `homebrew/HANDOUT-*.hb.md` — **cinque fogli** da consegnare. ⚠️ *Correzione: quando ho scritto questa riga la prima volta dicevo che mancavano tutti. Non era vero: le Cronache dei Quattro Eroi avevano già il loro prop dal 2026-07-10. Ne mancavano tre, e ora ci sono.* La **nota per il DM che non si stampa** resta in `ARC07-HANDOUTS.md` («Quando darlo», le fonti, l'avviso anti-spoiler B4): il generatore la toglie dal prop apposta |
| 8 · accessibilità | ✅ §6 |
| 9 · memoria fra le sessioni | ✅ coperta da `campaign/state.md` + ADR-0007 — **non si duplica** |

---

## Materiale collegato

- [ADR-0018](../plans/adr/ADR-0018-apparato-uso-obbligatorio.md) — perché l'apparato è parte del contenuto
- [`PIANO-TRAVASO-DRAPPO-CAMPAGNA`](../plans/PIANO-TRAVASO-DRAPPO-CAMPAGNA.md) — il lotto A1 è questo file
- `ARC07-00-INDICE.md` — l'indice dell'arco (file → parte → stato)
- `10-stand-alone/Il-Drappo-di-Tarsilia/08-CASSETTA-DEL-DM.md` — il modello
- `08_La Battaglia Di Hammerfist/ARC08-16-CUE-SONORI.md` — il modello dei suoni
<!-- /storico -->
