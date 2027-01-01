# Lo standard di stampa dei booklet

> Forma: **riferimento** ([Diátaxis](../../plans/adr/ADR-0123-la-documentazione-segue-diataxis.md)).

Le scelte di stampa già prese, dove sono scritte e che cosa le difende. Vale
per l'edizione Typst (`export_booklet_typst.py`), cioè per i PDF di volume. La
catena HTML e Homebrewery non applica le regole di indice, piè, simboli e
separatore.

Un booklet nuovo le prende da sé: si scrive il master, si prepara il manifest e
si compila. Una scelta nuova si mette nel tema o nell'esportatore, con un test o
un tetto, e prende una riga qui. Non si corregge un file alla volta (Jfs,
2026-12-23). Come si fa un booklet è in
[GUIDA-BOOKLET-E-PDF](../how-to/GUIDA-BOOKLET-E-PDF.md), il manifest e la
tipografia in [RIFERIMENTO-BOOKLET](RIFERIMENTO-BOOKLET.md), il mestiere nella
skill [`rumblingstone-editoria`](../../skills/rumblingstone-editoria/SKILL.md).

## Il controllo di tutti i booklet

```bash
python3 scripts/misura_stampa.py --tutti --check
```

In CI è il job `stampa-misurata` e ferma la PR. I tetti per booklet stanno in
`docs/audit/stampa-booklet.json`; una misura senza tetto registrato vale 0. I
test citati sotto stanno in `scripts/tests/` e girano con
`python3 -m pytest -q scripts/tests/<file>`. Quelli che compilano il tema si
saltano se mancano typst o PyMuPDF.

## Le scelte

Nella colonna «Che cosa manca», ciò che oggi nessuna macchina controlla.

| Scelta | Dove è scritta | Chi la difende | Che cosa manca |
|---|---|---|---|
| **Titoli senza simboli**; «HANDOUT» sopra il capitolo di una lettera | [ADR-0199](../../plans/adr/ADR-0199-nei-booklet-da-stampa-pochi-simboli-e-il-rombo-solo-dove-serve.md); `typst/simboli.json`, tema, `export_booklet_typst.py` | tetto `simboli_nei_titoli` di `misura_stampa`; `test_simboli_stampa.py` | l'etichetta «HANDOUT» non ha test |
| **Pochi simboli nel testo**: rombo, pergamena, tre forme per gli esiti, mappe, glifi; via spunte, croci, sigle davanti a parole e le decorative; il simbolo che è il dato resta | ADR-0199; `typst/simboli.json` | tetti `spunte_nel_testo` e `icone_fuori_elenco`; `test_simboli_stampa.py` | righe tutte in monospazio e legende SVG fuori controllo; i simboli di mappa (anche ⭐ 🎯 ✨) restano in prosa; che il dato si legga ancora lo giudica chi rilegge |
| **«Attivo:» non si usa più**: nelle tabelle con «inerte» la spunta si toglie senza parole al suo posto; una cella di sola spunta resta com'è | ADR-0199; `pulisci_cella` nell'esportatore | `test_simboli_stampa.py` | che l'esito si capisca lo giudica chi rilegge |
| **La sigla che ripete l'intestazione della colonna** e che niente richiama si toglie («S1 — Paradox Blessing» sotto «Sinergia») | ADR-0199; `sigle_di_colonna` in `typst/simboli.json`, `togli_sigle_di_colonna` nell'esportatore | `test_simboli_stampa.py` (classe `TestSigleDiColonna`) | vale solo per le colonne in elenco; il richiamo da un altro capitolo si vede solo con la parola intera («la sinergia S1»); **nessun tetto** sul PDF |
| **Prima colonna delle tabelle a bandiera**, con la sillabazione; se scavalcare lo decide la tabella giustificata | ADR-0199; `tabella` nel tema | `test_tema_stampa.py` (classe `TestPrimaColonnaABandiera`) | le altre colonne restano giustificate e possono aprire spazi; **nessun cancello** sul conto delle pagine; schede PG e riquadri hanno le loro regole |
| **Nessun fiorellino** (❦ ❧ ☙) | ADR-0199; tema, `typst/simboli.json` | tetto `fiorellini`; `test_prima_pagina_stampa.py` | solo la catena Typst |
| **Prima pagina senza piè né numero**, e frontespizio in una pagina sola | ADR-0199, eccezione di ADR-0197; tema | tetto `pie_in_prima_pagina`; `test_prima_pagina_stampa.py` | le carte e le schede hanno un modello proprio; **nessun tetto** sul frontespizio che passa a pagina 2 |
| **Rombo e due punti solo negli stacchi senza titolo dopo**, altrove spazio | ADR-0199; `segno_di_stacco` nell'esportatore, `fregio()` e `stacco()` nel tema | `test_simboli_stampa.py` (classe `TestStacco`) | **nessuna misura sul PDF** |
| **Indice** a titoli brevi su due livelli, senza EL né GS; EL accanto al titolo nella pagina | [ADR-0198](../../plans/adr/ADR-0198-l-indice-porta-titoli-brevi-e-i-rimandi-stampano-la-pagina.md); `dmcore/indice_stampa.py`, `typst/indice-stampa.typ` | `test_indice_stampa.py`; `difetti_ordine` (indice oltre due pagine) solo per i manifest con i ruoli, cioè ARC-07 | **nessun tetto** sulle pagine d'indice degli altri booklet |
| **Rimandi con la pagina**, niente «§» | ADR-0198, [ADR-0144](../../plans/adr/ADR-0144-due-stampe-per-arco-e-rimandi-con-la-pagina.md) | l'esportazione si ferma su un rimando ambiguo; `test_indice_stampa.py`; tetto `rimandi_sbagliati` per i rimandi alle schede | **nessuno conta i «§»** nel PDF; che il numero porti al titolo giusto lo dice la rilettura |
| **Piè di pagina**: targa col numero, filo d'oro, booklet a sinistra e capitolo a destra, una tinta per capitolo | [ADR-0197](../../plans/adr/ADR-0197-il-pie-di-pagina-ha-la-targa-il-filo-d-oro-e-una-tinta-per-capitolo.md); tema, `fregio=piede` | tetto `pagine_senza_pie`, dalla pagina 2 | fuori l'A5, le carte e le schede a modello proprio; disegno e tinte non hanno cancello |
| **Linguetta** solo sulle pagine destre, a 5 mm dal bordo, sopra il vuoto | [ADR-0184](../../plans/adr/ADR-0184-il-booklet-ha-un-fregio-nel-margine-esterno.md), [ADR-0189](../../plans/adr/ADR-0189-il-fregio-e-una-linguetta-lunga-con-le-parti-del-capitolo.md), ADR-0197 | `misura_fregio.py PDF --check`; `test_misura_fregio.py` | in CI **non blocca** e guarda un booklet solo |
| **Titoli col loro testo**, mai in fondo alla colonna; numero lungo del medaglione su una riga | nodo R-350 del piano di ripresa; `show heading` del tema | `test_titoli_in_colonna.py`, `test_medaglione.py`, `test_titolo_nella_carta.py`, `test_titolo_con_tabella.py` | **nessun tetto sui booklet veri**; un titolo può ancora stare sotto la propria tabella o mappa salita in cima (vedi «Il titolo e la tabella che sale») |
| **Immagini grandi, «regola mista»**: con `<!-- tavola: doppia -->` l'immagine prende due pagine affiancate, quando la piega non tocca il soggetto; altrimenti `ruotata` (orizzontali) o `pagina` (verticali), a tutta pagina, senza piè né fregio. La scelta si fa immagine per immagine | scelta del DM del 31/12/2026; `tavola` nel tema, direttiva in `export_booklet_typst.py` | `test_booklets.py` (classe `TestTavola`); `test_misura_fregio.py`, perché il tetto `pagine_senza_pie` salta le tavole | che la piega non tagli il soggetto lo guarda chi impagina; il ritaglio a riempimento toglie i bordi e nessuno misura quanto; la pagina prima di una doppia può restare corta |
| **Titoli ed elenchi citati** stampati come tali, senza «###» né trattini a vista | nodo R-355; `md_to_typ` | `test_titolo_nel_riquadro.py` | **nessuna misura sul PDF** |
| **Tabelle**: fino a tre colonne stanno in colonna, scavalcano oltre 12 cm; da quattro a tutta pagina | [ADR-0188](../../plans/adr/ADR-0188-le-tabelle-seguono-gli-ap-con-una-guardia-sull-altezza.md) | `test_tabella_colonna.py`, `test_booklets.py` (classe `TestTabelleLargheCompilate`), `test_tabelle_citazione.py` | sui booklet veri c'è solo il tetto `fuori_margine` |
| **Scheda a due colonne** dentro il riquadro, nelle pagine a una colonna | [ADR-0133](../../plans/adr/ADR-0133-la-scheda-a-tutta-pagina-va-su-due-colonne.md) (accettata, tenuta da Jfs il 22/12) | `test_scheda_due_colonne.py`; tetto `schede_spezzate` | la lunghezza delle righe non ha tetto |
| **Una scheda che sta in una colonna non si divide** fra colonne o pagine | [ADR-0208](../../plans/adr/ADR-0208-i-master-def-sono-indipendenti-dal-sistema-di-regole.md); tema, `controlla_schede` nell'esportatore | l'esportazione si ferma e cancella il PDF; `test_booklets.py` (classe `TestCancelloSchedeETestate`) | fuori le schede larghe o alte almeno il 92% di una colonna, `--per-scheda` e la catena HTML; con `schede: entrambe` o `prima-volta` un ramo del tema spezza senza segnaposto (letto nel tema, non riprodotto) |
| **Righe di tabella intere** solo dove il manifest scrive `tabelle_intere`; non è il predefinito perché sui volumi di ARC-07 porta testo fuori margine (fino a 18, misura del 31/12) | ADR-0208; tema e esportatore | `test_booklets.py` (`test_tabelle_intere_solo_se_il_manifest_le_chiede`) | `misura_stampa` non legge la chiave: i tetti non misurano il volume che produce |
| **Stampa controllata**, solo dove il manifest scrive `controlli_stampa`: tabelle da tre colonne in su a tutta pagina, nessun titolo solo in fondo a pagina o colonna, nessuna nota di lavoro | [ADR-0208](../../plans/adr/ADR-0208-i-master-def-sono-indipendenti-dal-sistema-di-regole.md); tema e `controlla_stampa` nell'esportatore | l'esportazione si ferma e il PDF non esce; `test_booklets.py` (classe `TestControlliDiStampa`) | nessun manifest del repo la accende (misura del 31/12); `misura_stampa` e `--per-scheda` non la applicano |
| **Niente indice** in un volume di una scena (`indice: false`); **testata vuota** di una tabella non stampata | ADR-0208; tema e esportatore | `test_booklets.py` (classi `TestStampaDefettiARC08`, `TestCancelloSchedeETestate`) | quando togliere l'indice lo decide chi scrive il manifest |
| **Corpo** 10,8 pt, riquadro da leggere in tondo a 10 pt | [ADR-0187](../../plans/adr/ADR-0187-il-giudice-dell-impaginazione-ha-tre-strati.md); tema | `test_booklets.py` (`test_senza_input_resta_il_libro_di_sempre`, `test_leggi_tondo_toglie_il_corsivo_e_tiene_il_riquadro`); tetto `testi_sotto_minimo` (7 pt) | il corpo mediano si registra e non ha soglia |
| **Stampa fronte-retro**: margini speculari, linguetta sulle destre, targa nell'angolo esterno | tema (`inside`/`outside`), ADR-0197, skill editoria §2 | `test_misura_stampa.py` (la misura rispetta i margini speculari); tetto `fuori_margine` | **nessun ADR decide il fronte-retro in quanto tale** e nessun controllo prova che il tema resti speculare |
| **Divisione modulo per tutti / appendice del gruppo** | non è ancora su main: è il lavoro del nodo R-349, di un altro thread | nessuno su main | tutto, finché quel ramo non entra |

I tetti di `immagini_sotto_300dpi` e `testi_sotto_minimo` oggi non sono a zero:
impediscono di peggiorare, non dicono che il volume è pulito.

## Il titolo e la tabella che sale

Se una tabella chiude il capitolo, il suo titolo viaggia con lei: quando la
tabella sale a tutta pagina, il titolo le sta sopra (`_titoli_della_tabella`
nell'esportatore, `titolo:` di `tabella` nel tema).

La regola non vale quando dopo la tabella viene altro nel capitolo. La prova
del 2026-12-23 la estendeva alle sezioni seguite da un altro titolo: in 33
punti la tabella passava alla pagina dopo col suo titolo, e il titolo della
sezione seguente la precedeva. In quei casi il titolo resta nel flusso e la
tabella porta in testa la riga con il nome della sezione, quindi può ancora
stampare sopra il proprio titolo.

Misura sui 22 booklet il 2026-12-23, prima e dopo la regola: pagine 1432 e
1432, titoli senza niente sotto in colonna da 10 a 6, pagine col titolo sotto
la riga di sezione omonima da 63 a 61, segnalibri fuori ordine 0 e 0. I due
conteggi sui titoli vengono da uno script di sessione che non è nel repo e
contano anche falsi positivi (capolettera, frammenti in Cinzel).
