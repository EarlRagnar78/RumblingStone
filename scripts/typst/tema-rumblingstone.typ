// Pacchetti vendorizzati (ADR-0026): stanno in `scripts/typst/packages/` e la
// compilazione non scarica niente. `droplet` fa il capolettera annegato,
// `in-dexter` l'indice analitico.
#import "@preview/droplet:0.3.1": dropcap
#import "@preview/in-dexter:0.7.2": index, make-index

// tema-rumblingstone.typ — il tema di stampa del repo (ADR-0020).
//
// Lo usa scripts/export_booklet_typst.py: NON si modifica il .typ generato,
// si modifica questo. Il contenuto arriva dai master markdown (ADR-0003).
// Impaginazione da manuale: due colonne, carta avorio, capolettera, fregi,
// box read-aloud, tabelle a righe alternate, indice cliccabile.
//
// I font sono in `scripts/fonts/` — EB Garamond, Cinzel e Inconsolata, tutti
// OFL, tutti embeddati. Nessun font di sistema: è il motivo per cui esiste
// questa catena (ADR-0020 §Attuazione).

#let avorio    = rgb("#f6efe0")
#let inchiostro = rgb("#241d16")
#let seppia    = rgb("#6b4f2a")
#let rosso     = rgb("#7d2b1f")
#let boxLeggi  = rgb("#ece0c6")
#let boxLato   = rgb("#efe6d2")

// Il titolo VISIBILE di un capitolo o di una scheda è anche il titolo che legge
// un lettore di schermo (PDF/UA-1, ISO 14289-1, dal 2026-11-13). Il titolo
// nascosto con `hide` resta, perché fa la voce d'indice, il segnalibro e la
// testatina; ma `hide` lo toglie dall'albero dei tag, e senza un titolo di
// livello 1 lì dentro typst con `pdf_standards: ua-1` si ferma su «the first
// heading must be of level 1». Questo è fuori dall'indice e dai segnalibri,
// che restano di quello nascosto, e si disegna com'era: `corpo` porta già la
// sua forma, e le spaziature del `show heading` del tema qui non valgono.
//
// Con `segnalibro: true` (l'apertura di capitolo) è lui a fare il segnalibro:
// typst annida un segnalibro sotto l'ultimo titolo che lo precede, e se il
// titolo di livello 1 più vicino non ha segnalibro le sezioni salgono al
// primo livello. Era la causa dei segnalibri piatti (ADR-0145).
#let titolo-visibile(livello, corpo, segnalibro: false) = {
  show heading: set block(above: 0pt, below: 0pt, sticky: false)
  heading(level: livello, outlined: false, bookmarked: segnalibro, corpo)
}

#let SERIF = "EB Garamond"
#let TITOLI = "Cinzel"
#let MONO = "Inconsolata"

// Apertura di capitolo: il medaglione + il titolo, su tutta la larghezza delle
// due colonne. È il segno che dice al lettore dov'è prima che legga il titolo.
#let capitolo-aperto(titolo, fregio) = {
  // Un capitolo si apre su una pagina sua. Il titolo è un float in cima alla
  // pagina: se il capitolo di prima finiva a metà pagina, il titolo nuovo
  // saliva SOPRA la coda di quello (volume del −1000, 2026-09-25: le note del
  // carry-over B4 stampate sotto il titolo delle Cronache).
  pagebreak(weak: true)
  // L'heading (voce d'indice + segnalibro PDF) va emesso PRIMA del float:
  // altrimenti la testatina della pagina d'apertura mostra ancora il capitolo
  // precedente, perché la query si risolve prima che il float atterri.
  // Il segnalibro lo fa il titolo visibile (sotto): vedi `titolo-visibile`.
  hide(heading(level: 1, bookmarked: false, titolo))
  place(top, float: true, scope: "parent", clearance: 14pt)[
    #block(width: 100%, above: 0pt)[
      #line(length: 100%, stroke: 0.6pt + seppia)
      #v(7pt)
      #grid(columns: (1.5cm, 1fr), column-gutter: 10pt, align: horizon,
        // il fregio è decorazione: un artefatto, senza testo alternativo (PDF/UA-1)
        if fregio != none { pdf.artifact(image(fregio, width: 1.5cm)) } else { [] },
        titolo-visibile(1, text(font: TITOLI, size: 17pt, weight: 600, fill: rosso)[#titolo], segnalibro: true))
      #v(5pt)
      #line(length: 100%, stroke: 0.6pt + seppia)
    ]
  ]
}

// Typst non ha un «content → string» nativo: serve per leggere il «§N» dai titoli.
#let to-string(c) = {
  if type(c) == str { c }
  else if c.has("text") { c.text }
  else if c.has("children") { c.children.map(to-string).join("") }
  else if c.has("body") { to-string(c.body) }
  else if c == [ ] { " " }
  // l'apostrofo del markdown è un `smartquote`: senza questa riga i titoli
  // ricomposti uscivano «LALBA» per «L'ALBA» (misura titoli_rovinati)
  else if c.func() == smartquote { if c.at("double", default: true) { "\u{201D}" } else { "\u{2019}" } }
  else { "" }
}

// Il numero di pagina dietro un rimando a un capitolo del volume («cap. V
// Scena 6» → «cap. V Scena 6, p. 50»), come fanno gli AP («see page 50»):
// un rimando senza pagina obbliga il DM a sfogliare. `rom` è il numero romano
// del capitolo, `chiave` l'inizio del titolo cercato dentro quel capitolo
// («SCENA 6», «§8» o «8.», «C.2»); vuota, vale la pagina d'apertura. Se il
// titolo non c'è non stampa niente: meglio nessun numero che uno sbagliato.
// Lo inserisce l'esportatore quando il manifest ha `"pagine_nei_rimandi"`.
#let _rif-inizia(t, k) = {
  let t = upper(t.trim().replace("\u{2019}", "'"))
  let k = upper(k.replace("\u{2019}", "'"))
  if not t.starts-with(k) { return false }
  if t.len() == k.len() { return true }
  t.slice(k.len()).match(regex("^[\p{L}\p{N}-]")) == none
}
#let rif-pagina(rom, chiave) = context {
  // senza capitolo («statistiche in A.6»): il primo titolo con quella sigla
  // DOPO il rimando, cioè l'appendice del master che lo cita
  if rom == "" {
    let dopo = query(selector(heading).after(here())).filter(h => _rif-inizia(to-string(h.body), chiave))
    if dopo.len() == 0 or dopo.first().location().page() == here().page() { return }
    let l = dopo.first().location()
    return [, #link(l)[p.~#counter(page).at(l).first()]]
  }
  let aperture = query(heading.where(level: 1))
  let caps = aperture.filter(h => to-string(h.body).starts-with(rom + " ·"))
  if caps.len() == 0 { return }
  let inizio = caps.first().location()
  let dopo = aperture.filter(h => h.location().page() > inizio.page() or (
    h.location().page() == inizio.page() and h.location().position().y > inizio.position().y))
  let sel = selector(heading).after(inizio, inclusive: false)
  if dopo.len() > 0 { sel = sel.before(dopo.first().location(), inclusive: false) }
  let bersaglio = if chiave == "" { inizio } else if chiave.starts-with("?") {
    // «?Balvar»: il primo titolo del capitolo che contiene la parola (la
    // scheda di una persona, la pagina delle mappe); se non c'è, l'apertura
    let k = upper(chiave.slice(1).replace("\u{2019}", "'"))
    let trovati = query(sel).filter(h => upper(to-string(h.body).replace("\u{2019}", "'")).contains(k))
    if trovati.len() == 0 { inizio } else { trovati.first().location() }
  } else {
    let chiavi = if chiave.starts-with("§") { (chiave, chiave.slice("§".len()) + ".") } else { (chiave,) }
    let trovati = query(sel).filter(h => chiavi.any(k => _rif-inizia(to-string(h.body), k)))
    if trovati.len() == 0 { none } else { trovati.first().location() }
  }
  if bersaglio == none { return }
  let n = counter(page).at(bersaglio).first()
  // il rimando punta a una pagina che il DM ha già sotto gli occhi: niente numero
  if bersaglio.page() == here().page() { return }
  [, #link(bersaglio)[p.~#n]]
}

// Una figura: se è più larga che alta scavalca le due colonne (le tavole
// d'ambiente), se è verticale sta in colonna (i ritratti). La didascalia è
// l'alt del markdown.
#let figura(percorso, alt, larga: false) = {
  let corpo = block(breakable: false, width: 100%)[
    #image(percorso, width: 100%)
    #v(2pt)
    #text(size: 8pt, style: "italic", fill: seppia)[#alt]
  ]
  if larga { place(top, float: true, scope: "parent", clearance: 12pt, corpo) }
  else { corpo }
}

#let fregio() = align(center)[
  #v(0.3em)
  #text(fill: seppia, size: 11pt)[❦]
  #v(0.3em)
]

// Segno di fine voce: il rombo che i manuali mettono in coda a una sezione per
// dire «questa voce finisce qui» senza spendere una riga bianca.
#let fine = box(baseline: 0%)[#h(0.35em)#text(fill: seppia, size: 8pt)[⬦]]

// Le varianti di impaginazione da provare alla cieca (piano dello standard di
// stampa, I6). Arrivano da `typst compile --input chiave=valore`, cioè da
// `scripts/varianti_stampa.py`; senza --input il libro è quello di sempre.
#let VARIANTE = (
  // l'interlinea del testo, come `leading` di Typst: 0.62em dà 1,30 volte il corpo
  interlinea: sys.inputs.at("interlinea", default: "0.62em"),
  // «tondo» (il default dal 18/12, voto cieco di Jfs nel fascicolo 3 di R-169):
  // il box sul fondo colorato col testo in tondo a 10 pt, perché il corsivo
  // regge l'enfasi, non un brano intero letto ad alta voce; «riquadro»: lo
  // stesso box in corsivo a 9,4 pt, il libro fino al 18/12; «colore»: corsivo
  // colorato nel testo, senza riquadro, come fanno WotC e Paizo
  leggi: sys.inputs.at("leggi", default: "tondo"),
  // Le varianti plausibili del fascicolo cieco di R-169, tutte scelte che un
  // manuale stampato fa davvero; il default è il libro di sempre.
  // «ampi»: la gabbia più stretta, con margini vicini a quelli delle AP Paizo
  margini: sys.inputs.at("margini", default: "base"),
  // il corpo del testo su A4, per esempio «9.6pt»; «base» tiene 10,8 pt (dal
  // 18/12, voto cieco di Jfs; prima 10,2: occhio 1,61 mm contro 1,52, R-169)
  corpo: sys.inputs.at("corpo", default: "base"),
  // «grandi»: titoli di un gradino più grandi; «ariosi»: più spazio sopra e sotto
  titoli: sys.inputs.at("titoli", default: "base"),
  // «si»: testo a bandiera, non giustificato
  bandiera: sys.inputs.at("bandiera", default: "no"),
  // «no»: paragrafi senza rientro, separati da uno spazio
  rientro: sys.inputs.at("rientro", default: "si"),
  // Solo per la prova a verità nota del giudice d'impaginazione (R-169): una
  // pagina peggiorata di proposito, che nessun libro vero usa. «margini»: gabbia
  // quasi al bordo; «titoli»: titoli al corpo del testo, senza colore né peso;
  // «riquadro»: il box da leggere senza fondo né filetto, confuso col testo.
  // `varianti_stampa.py --prova` è l'unico che la passa.
  prova: sys.inputs.at("prova", default: "nessuna"),
  // il fregio del margine esterno (vedi `fregio-margine`): «destra» solo sulle
  // pagine destre, come Paizo; «entrambe» anche a sinistra, come Wizards;
  // «nessuno» è il libro di prima
  fregio: sys.inputs.at("fregio", default: "destra"),
)
#let inchiostroLeggi = rgb("#5b3417")

// Il fregio del margine esterno: la linguetta che dice dove sei prima che si
// legga una riga. La misura sugli AP (2026-12-18, plans/esperimenti/fregio-margine-2026-12-18/):
// Paizo (*Burnt Offerings*) ha sulle sole pagine destre una linguetta piena nell'angolo in
// alto del margine esterno, 31 x 45 pt su 603 x 783, di un colore per sezione
// del libro (marrone avventura, azzurro Sandpoint, rosso Thassilon), e il nome
// della sezione nella testatina; Wizards (*Red Hand of Doom*) ha su tutte le
// pagine, a destra e a sinistra, un'etichetta ruotata «PART I / THE WITCHWOOD»
// nel margine esterno a un quinto dell'altezza. Questa unisce le due: la
// linguetta parte dall'angolo in alto, porta il nome della sezione ruotato e
// sotto il numero del capitolo in cifre arabe (1, 2, 3…) in un medaglione; il colore cambia a ogni
// capitolo.
//
// Sta TUTTA nel margine esterno e dentro l'area che una stampante di casa
// riesce a stampare (5 mm dal bordo), quindi non cambia lo spazio del testo.
#let _fregio-colori = (rosso, seppia, rgb("#3b5a3a"), rgb("#2d4a62"), rgb("#55375c"))
#let _fregio-romano = regex("^([IVXL]+)\s*[·.\-–—]\s*")
#let fregio-margine(titolo: "", capitolo: "") = context {
  let pag = here().page()
  if pag == 1 or VARIANTE.fregio == "nessuno" { return }
  // con rilegatura a sinistra le pagine dispari sono le destre
  let destra = calc.odd(pag)
  if not destra and VARIANTE.fregio != "entrambe" { return }
  let qui = query(selector(heading.where(level: 1, outlined: true)).before(here()))
  let n = qui.len()
  let romano = ""
  if n > 0 {
    let m = to-string(qui.last().body).match(_fregio-romano)
    if m != none { romano = m.captures.at(0) }
  }
  // il colore segue il NUMERO del capitolo (I, II, ...), non la posizione fra
  // i titoli: un titolo di livello 1 senza numero non sposta la tavolozza
  let valori = (I: 1, V: 5, X: 10, L: 50)
  let numero = 0
  let prec = 0
  for c in romano.rev().clusters() {
    let v = valori.at(c, default: 0)
    if v < prec { numero -= v } else { numero += v; prec = v }
  }
  let colore = if numero == 0 { seppia } else { _fregio-colori.at(calc.rem(numero - 1, _fregio-colori.len())) }
  let W = 19pt            // larghezza della linguetta
  let sbalzo = 0.5cm      // dal bordo: dentro l'area stampabile
  let H = page.height * 0.36
  let etichetta = upper(if titolo != "" { titolo } else { capitolo })
  let giro = if destra { 90deg } else { -90deg }
  let dx = if destra { -sbalzo } else { sbalzo }
  // decorazione: un artefatto, fuori dall'albero dei tag (PDF/UA-1)
  pdf.artifact(place(top + (if destra { right } else { left }), dx: dx, dy: 0pt)[
    #block(width: W, height: H, fill: colore, radius: (bottom-left: 2pt, bottom-right: 2pt), clip: true)[
      #set text(font: TITOLI, fill: avorio, weight: 600, hyphenate: false)
      // 7 pt come minimo (misura_stampa: nessun testo sotto 7 pt): se il nome
      // della sezione non ci sta si accorcia, non si rimpicciolisce
      #let provo(t) = text(size: 7pt, tracking: 0.9pt)[#t]
      #let disponibile = H - 10pt - if numero > 0 { 24pt } else { 0pt }
      #let testo = {
        let t = etichetta
        if measure(provo(t)).width > disponibile {
          let parole = t.split(" ")
          while parole.len() > 1 and measure(provo(parole.join(" ") + "…")).width > disponibile {
            parole = parole.slice(0, parole.len() - 1)
          }
          t = parole.join(" ") + "…"
        }
        t
      }
      #align(center + top)[
        #v(7pt)
        #rotate(giro, reflow: true)[#box(width: disponibile)[#align(if destra { left } else { right })[#provo(testo)]]]
      ]
    ]
    #if numero > 0 {
      place(top + center, dy: H - 20pt)[
        #box(fill: avorio, stroke: 1pt + colore, radius: 8pt, inset: (x: 3pt, y: 2pt))[
          #text(font: TITOLI, size: 7pt, weight: 700, fill: colore, tracking: 0pt)[#numero]
        ]
      ]
    }
  ])
}


// Read-aloud: il testo che si legge ad alta voce al tavolo.
// Il segnaposto <leggi> dice in che pagine stanno i box (scripts/varianti_stampa.py).
#let leggi(body) = [#metadata("leggi") <leggi>] + if VARIANTE.prova == "riquadro" {
  block(width: 100%, breakable: true, text(size: 10.2pt)[#body])
} else if VARIANTE.leggi == "tondo" {
  block(
    width: 100%, fill: boxLeggi, inset: (x: 9pt, y: 8pt), radius: 2pt,
    stroke: (left: 2pt + seppia),
    breakable: true,
  )[#text(size: 10pt, fill: inchiostro)[#body]]
} else if VARIANTE.leggi == "colore" {
  block(width: 100%, inset: (left: 0.6em), above: 0.9em, below: 0.9em, breakable: true,
    text(style: "italic", size: 9.8pt, fill: inchiostroLeggi)[#body])
} else {
  block(
    width: 100%, fill: boxLeggi, inset: (x: 9pt, y: 8pt), radius: 2pt,
    stroke: (left: 2pt + seppia),
    breakable: true,
  )[#text(style: "italic", size: 9.4pt, fill: inchiostro)[#body]]
}

// Nota di regia per il DM.
#let nota(body) = block(
  width: 100%, inset: (x: 8pt, y: 6pt),
  stroke: (left: 1.5pt + rgb("#b9a789")),
  breakable: true,
)[#text(size: 9pt, fill: rgb("#4a3f33"))[#body]]

// Riquadro laterale: la regola opzionale, la nota d'ambientazione, la variante.
// È il terzo caso che mancava — `leggi` è per i giocatori, `nota` è per la
// regia, questo è per il regolamento che si può anche non usare.
#let riquadro(titolo: "", body) = block(
  width: 100%, fill: boxLato, inset: (x: 9pt, y: 8pt), radius: 2pt,
  stroke: 0.6pt + seppia.lighten(30%),
  breakable: true,
)[
  #if titolo != "" [
    #text(font: TITOLI, size: 9.5pt, weight: 600, fill: rosso, tracking: 0.4pt)[#upper(titolo)]
    #v(3pt)
    #line(length: 100%, stroke: 0.4pt + seppia.lighten(40%))
    #v(3pt)
  ]
  #text(size: 9pt)[#body]
]

// Capolettera ANNEGATO: la maiuscola d'apertura scende dentro il paragrafo e il
// testo le scorre attorno, come nei manuali.
//
// Il commento che stava qui diceva: «se un giorno si vuole l'annegato, si apre
// un ADR sul vendoring dei pacchetti Typst». Quell'ADR ora esiste — ADR-0026 —
// e `droplet` è vendorizzato in `scripts/typst/packages/`, con la sua licenza
// MIT, quindi il ripiego è scaduto e questa è la cosa vera.
//
// ⚠️ Il versale resta, come `capolettera-versale`, e non per nostalgia: un
// capolettera annegato ha bisogno di **almeno tre righe** di paragrafo sotto di
// sé, altrimenti la lettera esce dal blocco e si porta dietro il testo. Chi
// chiama decide; il ripiego è scritto, non implicito.
// L'indice analitico: le voci marcate nel testo, raccolte in coda al volume con
// il numero di pagina. Lo fa `in-dexter` (ADR-0026), che è vendorizzato.
//
// ⚠️ Le voci NON si annotano a mano: le marca l'esportatore prendendo i nomi
// canonici dal glossario (`campaign/GLOSSARIO-E-LOCALIZZAZIONE.md`). Chiedere a
// chi scrive di marcare a mano ogni ricorrenza è il modo in cui un indice
// analitico resta vuoto per sempre.
#let voce-indice(termine) = index(termine)

#let indice-analitico(colonne: 2) = page(columns: colonne, header: none)[
  #place(top + center, scope: "parent", float: true,
    block(width: 100%, inset: (bottom: 8pt))[
      #align(center)[
        #text(font: TITOLI, size: 13pt, fill: rosso, tracking: 1.2pt)[INDICE ANALITICO]
        #v(2pt)
        #line(length: 38%, stroke: 0.6pt + seppia)
      ]
    ])
  #set text(size: 8.6pt)
  // ⚠️ `section-title` va passato. Il default di in-dexter e' un `heading`, e i
  // nostri `show heading` lo impaginano come un titolo di sezione del volume:
  // la lettera finiva sulla STESSA riga della prima voce, e sembrava ripetuta
  // («C Colpo dell'Alba Oscura»). Qui e' un blocco suo, con l'aria che deve
  // avere: una lettera capitale, sola, sopra il suo gruppo.
  #make-index(
    title: none,
    use-page-counter: true,
    section-title: (lettera, _) => block(above: 9pt, below: 3pt, breakable: false)[
      #text(font: TITOLI, size: 10.5pt, weight: 600, fill: rosso, tracking: 1pt)[#lettera]
      #v(-3pt)
      #line(length: 100%, stroke: 0.4pt + seppia.lighten(35%))
    ],
  )
]

#let capolettera-versale(lettera, corpo) = {
  set par(first-line-indent: 0pt)
  par[#box(baseline: 25%)[
      #text(font: TITOLI, size: 2.6em, weight: 600, fill: rosso)[#lettera]
    ]#h(0.05em)#corpo]
}

#let capolettera(lettera, corpo) = {
  set par(first-line-indent: 0pt)
  dropcap(
    height: 3,
    gap: 6pt,
    hanging-indent: 0pt,
    font: TITOLI,
    weight: 600,
    fill: rosso,
    [#lettera#corpo],
  )
}

// Una figura. In due colonne un'immagine più larga della colonna va in float a
// piena larghezza, esattamente come le tabelle larghe: dentro la colonna
// verrebbe scalata fino a non vedersi più.
#let figura(percorso, didascalia: none, larga: false, pagina: false, alt: none) = {
  // `pagina`: l'immagine sta su un foglio a una colonna (appendici, mappe) e
  // non deve superarne l'altezza, didascalia compresa.
  // Fuori da una pagina dedicata, un'immagine non supera i 16 cm: un ritratto
  // verticale a tutta larghezza su una colonna sola è più alto del foglio,
  // scivola alla pagina dopo e lascia il suo titolo da solo in fondo a quella
  // prima (la scheda di Hella nel fascicolo dei giocatori, 2026-09-25).
  // Il tetto si applica misurando, mai con un'altezza fissa adattata a
  // «contain»: la cornice sarebbe alta 21 cm anche per una mappa da 16, e
  // la coda della pagina scivolerebbe alla successiva (il Palio, 2026-09-25:
  // una riga sola a pagina 4, un fregio solo a pagina 62).
  let tetto = if pagina { 21cm } else { 16cm }
  let corpo = figure(
    layout(spazio => {
      let alta = measure(image(percorso, width: spazio.width)).height
      if alta > tetto { align(center, image(percorso, height: tetto, alt: alt)) }
      else { image(percorso, width: 100%, alt: alt) }
    }),
    caption: if didascalia == none { none } else {
      text(size: 8.4pt, style: "italic", fill: seppia)[#didascalia]
    },
    supplement: none,
    numbering: none,
  )
  if larga { place(top, float: true, scope: "parent", clearance: 12pt, block(width: 100%, corpo)) }
  else {
    // Se non entra nello spazio che resta nella colonna, va a capo colonna
    // da sé, come la scheda delle creature: sotto un float a tutta pagina
    // Typst 0.15 sbaglia lo spazio che resta, e la figura, che non si
    // spezza, usciva dal foglio (il ritratto di Vatore nella serata di
    // ARC-07, 2026-11-19; misura `immagini_tagliate` di misura_stampa.py).
    // `layout` dà la larghezza vera della colonna; il blocco esterno porta la
    // spaziatura di sempre, che `layout` da solo cambierebbe di qualche punto
    // (una scheda spezzata in più nel fascicolo dei giocatori di ARC-07).
    // Solo `context`, senza `layout`, non basta: il ritratto esce lo stesso.
    block(width: 100%, above: 0.8em, below: 0.8em, layout(spazio => context {
      let a5 = page.width < 16cm
      let larghezza = spazio.width
      let colonna = page.height - if a5 { 2.9cm } else { 4.1cm }
      let fondo-col = page.height - if a5 { 1.4cm } else { 2.0cm }
      let alto = measure(block(width: larghezza, corpo)).height + 0.8em.to-absolute()
      let resta = fondo-col - here().position().y
      // Un float di colonna sarebbe meglio (il testo dopo riempirebbe lo
      // spazio), ma Typst 0.15 lo colloca lo stesso sotto i float a tutta
      // pagina e l'immagine esce ancora dal foglio: provato e scartato.
      if alto > resta and alto < colonna { colbreak() }
      corpo
    }))
  }
}

// Una griglia a spaziatura fissa (mappa ASCII, schema, statblocco
// preformattato) non va mai a capo: una mappa che va a capo è una fila di
// simboli. Se è più larga dello spazio, il corpo scende finché ci sta, non
// sotto i 5,5 pt. Che la griglia stia in colonna o su una pagina A4 lo decide
// l'esportatore (`CELLE_COLONNA`); qui si garantisce solo che non si spezzi.
// `larga`: uno schema che non è una mappa e non entra in colonna nemmeno a
// 5,5 pt scavalca le due colonne, come una tabella larga.
#let griglia(testo, corpo: 9pt, minimo: 5.5pt, larga: false) = {
  let dentro = layout(spazio => {
    let fatto(dim) = { show raw: set text(size: dim); raw(testo, block: true) }
    let naturale = measure(fatto(corpo)).width
    let dim = if naturale > spazio.width {
      calc.max(minimo, corpo * (spazio.width / naturale) * 0.98)
    } else { corpo }
    block(breakable: not larga, width: 100%, fatto(dim))
  })
  if larga { place(top, float: true, scope: "parent", clearance: 12pt, dentro) }
  else { dentro }
}

// Una tabella che in una colonna da 8 cm va a capo in ogni cella non si legge:
// si spezzano perfino le parole del titolo. Allora scavalca le due colonne, in
// cima o in fondo alla pagina dove è citata (`auto`), che è quello che fa un
// manuale stampato. Nel punto esatto non si può: Typst 0.15 non bilancia le
// colonne, e un blocco a due colonne interrotto a metà pagina riempie solo
// quella di sinistra (provato il 2026-09-25).
//
// Chi decide:
// - `larga: true` / `false`: l'autore, con `<!-- tabella: larga -->` o
//   `<!-- tabella: colonna -->` sopra la tabella nel master;
// - `auto`: la misura. Da quattro colonne in su scavalca sempre, perché in
//   colonna le celle si sovrappongono (l'Abbazia, pagina 26, provato il
//   2026-09-25). Da una a tre colonne resta in colonna, come le tabelle dei
//   volumi di Burnt Offerings e Red Hand of Doom, salvo la guardia dell'altezza
//   sotto. Oltre le 30 righe l'esportatore la manda su una pagina A4.
// - una tabella da una a tre colonne più alta di `TABELLA-INTERA-IN-COLONNA` in
//   colonna scavalca, se a tutta pagina ci sta come float (non oltre
//   `TABELLA-FLOAT-MAX`): in una colonna non ci sta senza spezzarsi. Oltre
//   `TABELLA-FLOAT-MAX` a tutta pagina scorre in colonna, perché un float non si
//   spezza.
// `pagina`: la tabella sta già su un foglio a una colonna, e lì non scavalca
// niente (l'indice delle 48 aree dell'Abbazia si stampava sopra se stesso).
// Origine della regola (ADR-0185 superata in parte, card di Jfs del 18/12 «Come
// gli AP, con guardia 12 cm»): le tabelle larghe stanno in colonna come negli AP
// (Burnt Offerings, Red Hand of Doom), e scavalcano solo se in colonna sono
// alte più di 12 cm. Non scavalcano più da tre colonne in su, né per rapporto.
#let TABELLA-FLOAT-MAX = 20cm
// Una tabella in colonna più alta di questo non ci sta in una colonna A4 senza
// spezzarsi fra le due colonne (una colonna è alta circa 24 cm, e un titolo e
// un po' di testo le stanno sopra): una tabella a metà colonna e a metà nella
// vicina non si legge (Jfs, voto cieco 18/12, coppie 1 e 24). Sopra questa
// altezza, se a tutta pagina è un float che ci sta, scavalca. Un blocco che non
// si spezza (`breakable: false`) fu provato e scartato: dietro una catena di
// titoli sticky esce dalla pagina (Giardino di Sale e Calce, p. 37).
#let TABELLA-INTERA-IN-COLONNA = 12cm
#let TABELLA-COLONNA = 8.1cm
#let TABELLA-PAGINA = 17.5cm
// `sezione`: il titolo della sezione in cui la tabella è citata. Un float sale
// in cima alla pagina e può finire sopra il suo titolo, o nella pagina dopo;
// scavalcando porta con sé una riga che dice a quale sezione appartiene.
#let tabella(n, pagina: false, larga: auto, sezione: none, ..celle) = {
  let griglia = table(
    columns: n,
    stroke: none,
    inset: (x: 6pt, y: 4.5pt),
    fill: (_, row) => if row == 0 { seppia.lighten(60%) }
                      else if calc.odd(row) { boxLato } else { none },
    ..celle
  )
  let corpo = block(breakable: true, griglia)
  // `clearance` 18pt, non 10: con 10 la riga della `sezione` di un float in
  // fondo alla pagina finiva sulla stessa linea della didascalia di un
  // ritratto nella colonna sopra, 7 pt dentro lo spazio riservato (booklet
  // della serata del −1000, p. 65 e p. 72, 2026-09-26). Il flusso a due colonne
  // di Typst 0.15 sbaglia di quel tanto l'altezza lasciata al float: è una
  // mitigazione misurata, non la cura. `validate_booklets --stampa` la tiene.
  // La tabella della persona portata da ADR-0107 («Chi si incontra in questo
  // capitolo») sta sempre in cima: in fondo alla pagina Typst 0.15 la mette
  // sopra il riquadro della colonna accanto (Notte e Alba, p. 24, 2026-11-03).
  // Dal 2026-11-12 vale per ogni tabella che scavalca: con la riga di taglia,
  // spazio e portata (ADR-0128) e la CA spiegata (ADR-0126) la scheda di
  // Skullcrusher Vecchio finiva 3 righe dentro il float in fondo (Notte e
  // Alba p. 114, Resurrezione p. 128; validate_corredo, 98 difetti).
  let dove = top
  let dentro = [
    #if sezione != none [
      #text(font: TITOLI, size: 7.5pt, fill: seppia, tracking: 0.3pt)[#upper(sezione)]
      #v(-4pt)
    ]
    #griglia
  ]
  let scavalca = place(dove, float: true, scope: "parent", clearance: 18pt, block(width: 100%, dentro))
  // Un float non si spezza: una tabella che scavalca ma è più alta della
  // pagina utile esce dal margine in fondo. Succedeva a corpo o interlinea
  // maggiori (R-169, fascicolo cieco 3: la tabella delle tattiche round per
  // round di Zog'tar, ARC07, 6 righe sotto il bordo). Allora va su una pagina
  // a una colonna, dove scorre, come quelle oltre le 30 righe.
  // Si misura il float com'è, con la riga della sezione, contro l'altezza
  // utile (la pagina meno i margini, come in `appendice-creature`): la tabella
  // delle tattiche di Zog'tar nella base ci sta con 1,5 pt di avanzo, e resta
  // dov'è. Nella base cambia una tabella sola, quella forzata larga di «Dove
  // sono i PG all'alba» (cap. VI), che sforava di 8 pt nel margine in fondo:
  // ora va su una pagina sua, e il volume passa da 293 a 294 pagine.
  let su-pagina = page(columns: 1, block(width: 100%, breakable: true, dentro))
  let alto-float() = measure(block(width: TABELLA-PAGINA, dentro)).height
  let utile() = page.height - if page.width < 16cm { 2.9cm } else { 4.1cm }
  let troppo-alta() = alto-float() > utile()
  if pagina or larga == false { corpo }
  else if larga == true { context if page.columns < 2 { corpo }
    else { if troppo-alta() { su-pagina } else { scavalca } } }
  else {
    context {
      // una pagina a una colonna (A5, appendici A4) non ha niente da scavalcare
      if page.columns < 2 { return corpo }
      let alta = measure(griglia, width: TABELLA-PAGINA).height
      let stretta = measure(griglia, width: TABELLA-COLONNA).height
      if n >= 4 { if troppo-alta() { su-pagina } else { scavalca } }
      else if alta > TABELLA-FLOAT-MAX { corpo }
      else if stretta > TABELLA-INTERA-IN-COLONNA { scavalca }
      else { corpo }
    }
  }
}

// Dove sta il riquadro intero (ADR-0105 punto 7, D5 del piano dello standard di
// stampa). «appendice»: nel punto dell'incontro esce una riga col nome, il GS,
// CA e pf e il rimando alla pagina, più la tattica di quell'incontro; il
// riquadro intero va nell'appendice in fondo (`appendice-creature`), una volta
// sola per creatura. «qui»: il riquadro intero esce dove è scritto, come nei
// fascicoli di schede da dare in mano. «entrambe»: il riquadro intero dove è
// scritto e, in più, l'appendice in fondo (richiesta del DM, 2026-11-03, per i
// booklet della serata). L'esportatore sceglie dal manifest.
#let modo-schede = state("modo-schede", "qui")

// Blocco statistiche: il riquadro del mostro/PNG, coi numeri dove il DM li
// cerca invece che dentro un paragrafo (ADR-0021). I campi arrivano già
// strutturati da `dmcore.statblock`: qui c'è solo la forma.
//
// La forma è una sola per ogni creatura, dal goblin al drago (ADR-0105): il
// nome e il GS sulla barra, il tipo sotto, la riga dell'iniziativa, poi le
// fasce DIFESA, ATTACCO, TATTICHE, STATISTICHE e CAPACITÀ SPECIALI, come nelle
// AP PF1e (ordine di Burnt Offerings, Jfs 2026-11-13). Le fasce si riempiono con le righe leggibili di ADR-0091 (`sezioni`)
// quando la scheda le ha, e se no coi campi del blocco: la forma non cambia,
// cambia solo quanto è piena. Una fascia senza niente dentro non si stampa.
#let statblocco(
  nome: "", tipo: "", gs: "", iniziativa: "", sensi: "",
  // ADR-0128: «Taglia · Spazio (quadretti) · Portata (quadretti)», già composta
  // da dmcore.statblock.ingombro; vuota finché la scheda non dichiara la taglia.
  ingombro: "",
  ca: "", pf: "", ts: "", velocita: "",
  attributi: (), attacchi: (), voci: (), tattica: "", fonte: "",
  sezioni: (:),
  larga: false,
  // Le sigle del riquadro vengono dal plugin del sistema (stampa.etichette,
  // ADR-0111, L7): export_booklet_typst.py le passa a ogni chiamata.
  etichette: (ca: "CA", pf: "pf", ts: "TS", vel: "Vel", iniziativa: "Iniziativa", sensi: "Sensi"),
) = {
  let fascia(titolo, corpo) = if corpo != none [
    #v(3.5pt)
    #block(width: 100%, below: 3pt, stroke: (bottom: 0.6pt + rosso), inset: (bottom: 1.5pt))[
      #text(font: TITOLI, size: 7.4pt, weight: 600, fill: rosso, tracking: 0.8pt)[#upper(titolo)]
    ]
    #corpo
  ]
  // Dai campi, le voci di una fascia stanno su una riga sola separate da «·»,
  // come le righe di ADR-0091: le due vie danno lo stesso riquadro.
  let in-riga(coppie) = {
    let piene = coppie.filter(c => c.at(1) != "" and c.at(1) != [])
    if piene.len() == 0 { none } else { piene.map(c => [*#c.at(0)* #c.at(1)]).join([ · ]) }
  }
  let difesa = sezioni.at("Difesa", default: in-riga(((etichette.ca, ca), (etichette.pf, pf), (etichette.ts, ts))))
  let attacco = sezioni.at("Attacco", default: in-riga(
    ((etichette.vel, velocita),) + attacchi.map(a => (a.at(0), a.at(1)))))
  // La griglia delle caratteristiche solo quando ci sono tutte e sei: con
  // tre colonne su sei il riquadro sembra rotto. Altrimenti stanno in riga.
  let griglia-car = attributi.len() == 6
  let statistiche = {
    let testo = sezioni.at("Statistiche", default: in-riga(
      (if griglia-car { () } else { attributi.map(((k, v)) => (k, v)) }) + voci.map(v => (v.at(0), v.at(1)))))
    if not griglia-car and testo == none { none } else [
      #if griglia-car [
        #grid(columns: (1fr,) * attributi.len(), column-gutter: 4pt,
          ..attributi.map(((k, v)) => align(center)[
            #text(font: TITOLI, size: 7pt, fill: seppia)[#upper(k)] \
            #text(size: 9pt, weight: 600)[#v]
          ]))
        #v(2pt)
      ]
      #testo
    ]
  }
  let capacita = sezioni.at("Capacità speciali", default: none)
  let tattiche = sezioni.at("Tattiche", default: if tattica == "" { none } else [#tattica])
  let apertura = sezioni.at("Iniziativa", default: {
    let pezzi = ()
    if iniziativa != "" { pezzi.push([*#etichette.iniziativa* #iniziativa]) }
    if sensi != "" { pezzi.push([*#etichette.sensi* #sensi]) }
    if pezzi.len() == 0 { none } else { pezzi.join([ · ]) }
  })

  let testa = grid(columns: (1fr, auto), align: (left + bottom, right + bottom),
    par(justify: false, text(font: TITOLI, size: 12pt, weight: 600, fill: rosso, hyphenate: false)[#nome]),
    if gs != "" { text(font: TITOLI, size: 9pt, fill: seppia)[#gs] } else { [] })
  let resto(tattiche) = [
    #if tipo != "" [ #v(1pt) #text(size: 8.6pt, style: "italic", fill: seppia)[#tipo] ]
    #set text(size: 8.8pt)
    #set par(spacing: 0.5em, first-line-indent: 0pt, justify: false)
    #if ingombro != "" and ingombro != [] { v(2pt); ingombro }
    #if apertura != none { v(2pt); apertura }
    #fascia("Difesa", difesa)
    #fascia("Attacco", attacco)
    #if tattiche != none [
      #fascia("Tattiche", text(size: 8.5pt)[#tattiche])
    ]
    #fascia("Statistiche", statistiche)
    #fascia("Capacità speciali", capacita)
    #if fonte != "" [ #v(3pt) #text(size: 7.4pt, fill: seppia)[#fonte] ]
  ]
  let intero(tattiche, spezzabile: true) = block(
    width: 100%, fill: boxLato, inset: (x: 9pt, y: 8pt), radius: 2pt,
    stroke: (top: 1.4pt + rosso, bottom: 1.4pt + rosso),
    breakable: spezzabile,
  )[
    // Segnaposti invisibili per la misura di stampa (scripts/misura_stampa.py):
    // la pagina del primo e dell'ultimo segnaposto dice se il riquadro si spezza.
    #metadata(to-string(nome)) <sb-inizio>
    #testa
    // ADR-0133: in una pagina a una colonna la scheda sarebbe larga tutta la
    // pagina, con righe da 130 caratteri e più. Burnt Offerings e Red Hand of
    // Doom stampano la scheda sempre in una colonna di due: qui il corpo si
    // divide in due colonne pari dentro il riquadro. Sotto i 6 cm resta
    // intero: due colonne di tre righe si leggono peggio di una. Il blocco è
    // alto metà del corpo più 16pt di gioco, perché le fasce non si dividono
    // mai esattamente a metà; se il riquadro si spezza a pagina girata, le
    // due colonne riprendono nella pagina dopo.
    #context {
      if page.columns == 1 {
        layout(size => {
          let canale = 16pt
          let meta = (size.width - canale) / 2
          let alto = measure(block(width: meta, resto(tattiche))).height
          if alto < 6cm { resto(tattiche) } else {
            block(width: 100%, height: alto / 2 + 16pt, columns(2, gutter: canale, resto(tattiche)))
          }
        })
      } else { resto(tattiche) }
    }
    #metadata(to-string(nome)) <sb-fine>
  ]
  // Il riquadro più alto di una colonna, in appendice: si spezza per forza, e
  // allora fa come Red Hand of Doom. In fondo al pezzo «continua» e dove; in
  // cima al pezzo dopo il nome ripetuto con «(segue)». Testata e piede sono
  // quelli di una tabella, che Typst ripete a ogni pezzo; il contesto dice se
  // il pezzo è il primo o l'ultimo.
  // `accanto`: il riquadro comincia nella colonna di sinistra e finisce in
  // quella di destra della stessa pagina, in due pezzi. Allora la colonna
  // basta a dire quale pezzo è, senza chiedere a Typst dove sono la testa e
  // la fine: meno giri di impaginazione.
  let lungo(chiave, accanto: false) = {
    let inizio() = query(<sb-app>).filter(m => m.value == chiave).first().location()
    let fine() = query(selector(<sb-fine>).after(inizio())).first().location()
    table(columns: 1, stroke: none, inset: (x: 9pt, y: 0pt), fill: boxLato,
      table.header(repeat: true, table.cell(inset: (x: 9pt, top: 8pt, bottom: 2pt),
        stroke: (top: 1.4pt + rosso))[
        #context {
          let primo = if accanto { here().position().x < page.width / 2 } else {
            here().page() == inizio().page() and calc.abs(here().position().y - inizio().position().y) < 30pt and calc.abs(here().position().x - inizio().position().x) < 40pt }
          if primo { testa } else {
            text(font: TITOLI, size: 9.5pt, weight: 600, fill: rosso, hyphenate: false)[#nome]
            text(size: 8pt, style: "italic", fill: seppia)[ (segue)]
          }
        }
      ]),
      table.cell(inset: (x: 9pt, y: 2pt))[
        #metadata(to-string(nome)) <sb-inizio>
        #resto(none)
        #metadata(to-string(nome)) <sb-fine>
      ],
      table.footer(repeat: true, table.cell(inset: (x: 9pt, top: 2pt, bottom: 6pt),
        stroke: (bottom: 1.4pt + rosso))[
        #context {
          let qui = here().position()
          let ultimo = if accanto { qui.x >= page.width / 2 or fine().position().x < page.width / 2 } else {
            // La colonna, non la x esatta: il piede è allineato a destra e
            // la sua x cade lontano da quella del segnaposto di fine.
            let f = fine()
            here().page() == f.page() and (qui.x < page.width / 2) == (f.position().x < page.width / 2) }
          // Il piede ha la stessa altezza con e senza «continua»: se cambiasse,
          // cambierebbe anche dove si spezza il riquadro e Typst non
          // troverebbe un'impaginazione stabile.
          let dove = if page.columns > 1 and qui.x < page.width / 2 [nella colonna accanto] else [a pagina #(counter(page).get().first() + 1)]
          let riga = align(right, text(size: 8pt, style: "italic", fill: seppia)[continua #dove])
          if ultimo { hide(riga) } else { riga }
        }
      ]),
    )
  }
  // La chiave dice se due comparse sono la stessa creatura: stesso nome e
  // stessi numeri. La tattica non conta, perché cambia da un incontro all'altro.
  let chiave = to-string(nome) + "|" + repr(intero(none))
  context {
    // Con «entrambe» la stessa scheda esce in due capitoli, e i rimandi
    // riscritti per capitolo cambiano il testo: lì la stessa creatura è
    // stesso nome, GS, CA e pf, non lo stesso testo.
    let modo = modo-schede.get()
    let chiave = if modo == "entrambe" or modo == "prima-volta" {
      to-string(nome) + "|" + repr(gs) + "|" + repr(ca) + "|" + repr(pf)
    } else { chiave }
    // La riga dell'incontro (ADR-0105 §7): CA, pf, la pagina della scheda e
    // la tattica di QUESTO incontro. `dove`: «scheda a pagina N».
    let riga(pagina) = {
      let pezzi = ()
      if ca != "" and ca != [] { pezzi.push([*CA* #ca]) }
      if pf != "" and pf != [] { pezzi.push([*pf* #pf]) }
      // intera: spezzata fra due colonne la riga breve perde iniziativa, TS e
      // attacco per chi la legge (serata, p. 58, 2026-11-12)
      block(width: 100%, breakable: false, above: 0.9em, below: 0.6em,
        stroke: (left: 2pt + rosso), inset: (left: 7pt, y: 3pt))[
        #set par(first-line-indent: 0pt, justify: false, spacing: 0.4em)
        #text(font: TITOLI, size: 9.5pt, weight: 600, fill: rosso, hyphenate: false)[#nome]
        #if gs != "" { h(0.4em); text(font: TITOLI, size: 8pt, fill: seppia)[#gs] }
        #if pagina != none {
          h(1fr); text(size: 8.4pt, style: "italic", fill: seppia)[scheda a pagina #pagina]
        }
        #if pezzi.len() > 0 [ \ #text(size: 8.8pt)[#pezzi.join([ · ])] ]
        #if ingombro != "" and ingombro != [] [ \ #text(size: 8.8pt)[#ingombro] ]
        // Giro del 2026-11-10 (lettura del DM): con CA e pf soltanto si
        // sfoglia a ogni attacco del nemico. La riga porta anche iniziativa,
        // velocità, TS e gli attacchi, come il blocco breve degli AP.
        #{
          let mossa = ()
          if iniziativa != "" and iniziativa != [] { mossa.push([*#etichette.iniziativa* #iniziativa]) }
          if velocita != "" and velocita != [] { mossa.push([*#etichette.vel* #velocita]) }
          if ts != "" and ts != [] { mossa.push([*#etichette.ts* #ts]) }
          if mossa.len() > 0 [ \ #text(size: 8.8pt)[#mossa.join([ · ])] ]
          if attacchi.len() > 0 [ \ #text(size: 8.8pt)[#attacchi.map(a => [*#a.at(0)* #a.at(1)]).join([ · ])] ]
        }
        #if tattiche != none [
          #v(2pt)
          #text(font: TITOLI, size: 7.4pt, weight: 600, fill: rosso, tracking: 0.8pt)[TATTICHE]
          #v(1pt)
          #text(size: 8.6pt)[#tattiche]
        ]
      ]
    }
    // «prima-volta» (ADR-0122, scelta del DM del 2026-11-10): come negli AP
    // Paizo, la scheda intera esce nel corpo solo la prima volta; dopo, la
    // riga con la pagina della scheda e la tattica di questo incontro. In
    // appendice ci sono tutte, come con «entrambe».
    if modo == "prima-volta" {
      let gia = query(selector(<sb-corpo>).before(here())).filter(m => m.value == chiave)
      if gia.len() > 0 {
        [#metadata((chiave: chiave, nome: to-string(nome), intero: intero(none, spezzabile: false),
                    lungo: lungo(chiave), accanto: lungo(chiave, accanto: true))) <sb-dato>]
        // la pagina dove la scheda comincia davvero: il segnaposto sta prima
        // del riquadro, che può passare intero alla colonna o alla pagina dopo
        let dentro = query(selector(<sb-inizio>).after(gia.first().location()))
          .filter(m => m.value == to-string(nome))
        let dove = if dentro.len() > 0 { dentro.first().location() } else { gia.first().location() }
        riga(counter(page).at(dove).first())
        return
      }
      [#metadata(chiave) <sb-corpo>]
    }
    if modo-schede.get() != "appendice" {
      // «entrambe»: il riquadro intero qui, e una copia anche nell'appendice.
      if modo == "entrambe" or modo == "prima-volta" {
        [#metadata((chiave: chiave, nome: to-string(nome), intero: intero(none, spezzabile: false),
                    lungo: lungo(chiave), accanto: lungo(chiave, accanto: true))) <sb-dato>]
      }
      // Con «entrambe» il riquadro nel capitolo non si spezza a pagina
      // girata: passa intero alla colonna o alla pagina dopo, come in appendice.
      // Un riquadro più alto di una colonna si spezza lo stesso.
      // Se non entra nello spazio che resta nella colonna, va a capo colonna
      // da sé: sotto un float Typst 0.15 sbaglia lo spazio che resta, e un
      // blocco che non si spezza finirebbe sopra il piede.
      let a5 = page.width < 16cm
      let larghezza = if page.columns > 1 { TABELLA-COLONNA } else { page.width - if a5 { 2.6cm } else { 3.5cm } }
      let colonna = page.height - if a5 { 2.9cm } else { 4.1cm }
      let fondo-col = page.height - if a5 { 1.4cm } else { 2.0cm }
      if (modo != "entrambe" and modo != "prima-volta") or larga {
        // Su una pagina a una colonna la scheda che sta in una pagina non si
        // spezza nemmeno con «qui»: col corpo a 10,8 il Treant di Adamantio
        // nella scheda di Hella (volume dei giocatori della serata) cominciava
        // in fondo a p. 11 e finiva a p. 12 (R-169). È la regola già usata
        // sotto per «entrambe», che converge.
        let spezza = if page.columns < 2 and not larga {
          measure(intero(tattiche, spezzabile: false), width: larghezza).height >= colonna * 0.92
        } else { true }
        let corpo = intero(tattiche, spezzabile: spezza)
        if larga { place(top, float: true, scope: "parent", clearance: 10pt, corpo) } else { corpo }
        return
      }
      let alto = measure(intero(tattiche, spezzabile: false), width: larghezza).height
      // Su una pagina a una colonna (l'appendice A4 delle statistiche) non
      // c'è una colonna accanto né una pagina girata da evitare: il riquadro
      // che sta in una pagina non si spezza, e Typst lo porta da sé alla
      // pagina dopo. La scelta presa su `here()` qui non convergeva: la
      // scheda del Vecchio (DEF-4, A.1-bis) andava a capo, tornava su e
      // spostava di una pagina tutto quello che segue, e il volume d'arco
      // stampava 15 rimandi sbagliati su 242 (misura_rimandi.py, 2026-11-19).
      if page.columns < 2 {
        intero(tattiche, spezzabile: alto >= colonna * 0.92)
        return
      }
      // Qui c'era un primo «a capo colonna» preso sulla posizione prima del
      // riquadro, e dentro un secondo controllo che rimisura. Il primo non
      // convergeva: l'Abbazia della Rotta Sicura stampava nell'indice un
      // numero di pagina diverso a ogni giro (30, 31, 32). Resta solo il
      // secondo, che fa la stessa scelta dove il riquadro cade davvero.
      // La colonna dopo può essere accorciata da un float a tutta pagina (la
      // scheda d'entrata, una tabella larga), e un blocco che non si spezza
      // finirebbe sopra il piede: intero solo se entra davvero dove cade.
      context {
        let qui = fondo-col - here().position().y - 4pt
        // in cima a una colonna quasi intera si fa come prima della prova
        // (#305): intero se sta in una colonna; Typst lo porta avanti da sé
        if alto < qui or (qui > colonna * 0.8 and alto < colonna * 0.92) {
          intero(tattiche, spezzabile: false)
        }
        // in fondo a una colonna resterebbe il solo titolo: si va a capo, e
        // lì si spezza solo se la colonna è accorciata da un float
        else if alto < colonna * 0.97 and qui < colonna * 0.66 {
          colbreak()
          // ADR-0144: in cima alla colonna nuova si misura di nuovo. Se un
          // float l'accorcia e la colonna è quella di destra, il riquadro si
          // spezzerebbe a pagina girata: va alla pagina dopo, che comincia a
          // sinistra e lascia la colonna accanto per continuare.
          context {
            let qui2 = fondo-col - here().position().y - 4pt
            if alto >= qui2 and here().position().x > page.width / 2 { colbreak() }
            // In cima alla colonna di sinistra accorciata da un float a tutta
            // pagina, anche quella di destra è accorciata allo stesso modo: se
            // il riquadro non sta nelle due, si spezzerebbe a pagina girata
            // e va alla pagina dopo (lo Skullcrusher Vecchio nel volume
            // d'arco, pp. 204-205, finiva su tre colonne).
            else if alto > 2 * qui2 - 12pt and qui2 < colonna * 0.8 { colbreak(); colbreak() }
            intero(tattiche, spezzabile: true)
          }
        } else {
          // un riquadro più alto di una colonna si spezza. Nella colonna di
          // sinistra continua accanto, sulla stessa pagina; in fondo a quella
          // di destra lascerebbe il titolo da solo a pagina girata, e va a capo
          // ADR-0144: un riquadro che sta in due colonne non si spezza a
          // pagina girata. Se comincia a destra va alla pagina dopo, dove
          // scorre da sinistra a destra; se comincia a sinistra e non entra
          // in quel che resta più la colonna accanto, va anche lui alla
          // pagina dopo. Si paga lo spazio bianco che lascia.
          let destra = here().position().x > page.width / 2
          let due = page.columns > 1 and alto < colonna * 1.9
          if due and destra { colbreak() }
          else if due and alto > qui + colonna - 12pt { colbreak(); colbreak() }
          // Un quarto di colonna, non un terzo: con il corpo a 10,8 la scheda
          // di Terros (DEF-1, Scena 8) cadeva a 239,4 pt dalla soglia di
          // 239,5, e a ogni giro andava a capo e tornava indietro: il volume
          // d'arco non convergeva più (R-169). Sotto un quarto resta davvero
          // poco più del titolo.
          else if qui < colonna * 0.25 and destra { colbreak() }
          intero(tattiche, spezzabile: true)
        }
      }
      return
    }
    [#metadata((chiave: chiave, nome: to-string(nome), intero: intero(none, spezzabile: false),
                lungo: lungo(chiave), accanto: lungo(chiave, accanto: true))) <sb-dato>]
    // La riga dell'incontro: quanto serve per tenere il conto al tavolo, e la
    // pagina dove sta il resto, in appendice.
    let pagina = {
      let qui = query(<sb-app>).filter(m => m.value == chiave)
      if qui.len() > 0 { counter(page).at(qui.first().location()).first() } else { none }
    }
    riga(pagina)
  }
}

// L'appendice delle creature: ogni riquadro intero una volta sola, in ordine
// di nome, a due colonne. Un riquadro non si spezza mai a pagina girata
// (criterio WotC del piano, I6): nella colonna di destra, se non entra, passa
// intero alla pagina dopo; in quella di sinistra continua nella colonna
// accanto, col «continua» in fondo e il nome ripetuto in cima. Se
// nessuna scheda è andata in appendice, la pagina non esiste.
#let appendice-creature(titolo: "Appendice: le creature") = context {
  let viste = (:)
  for m in query(<sb-dato>) {
    if m.value.chiave not in viste { viste.insert(m.value.chiave, m.value) }
  }
  if viste.len() == 0 { return }
  let elenco = viste.values().sorted(key: v => lower(v.nome))
  capitolo-aperto(titolo, none)
  [#metadata(none) <sb-app-inizio>]
  // Le misure della pagina. La larghezza della colonna è quella delle tabelle
  // (`TABELLA-COLONNA`); l'altezza è la pagina meno i margini.
  let a5 = page.width < 16cm
  let due = page.columns > 1
  let larghezza = if due { TABELLA-COLONNA } else { page.width - if a5 { 2.6cm } else { 3.5cm } }
  let colonna = page.height - if a5 { 2.9cm } else { 4.1cm }
  let cima = if a5 { 1.5cm } else { 2.1cm }
  let fondo-col = page.height - if a5 { 1.4cm } else { 2.0cm }
  // Dove cade ogni riquadro si calcola qui, sommando le altezze, e non con
  // `here()`: un riquadro che non si spezza si porta dietro anche la propria
  // posizione nella colonna dopo, e una scelta presa sulla posizione chiede
  // a Typst giri di impaginazione in più che non convergono. Il conto è
  // prudente (spazio fra i riquadri largo, colonna destra della prima pagina
  // presa alla stessa altezza della sinistra): sbaglia solo nel senso di
  // spostare un riquadro che sarebbe entrato, come prima.
  let inizio = query(<sb-app-inizio>)
  let y-prima = if inizio.len() > 0 { inizio.first().location().position().y } else { cima }
  let spazio = 12pt
  let col = 0
  let y = y-prima
  let cima-destra = y-prima
  for v in elenco {
    let alto = measure(v.intero, width: larghezza).height
    let resta = fondo-col - y
    // Nella colonna di sinistra un riquadro che non entra continua nella
    // colonna accanto, sulla stessa pagina, invece di lasciare bianca metà
    // della colonna (ARC-07 Notte e Alba p. 100, colonna piena al 29%,
    // rimisura del 2026-10-29). Non gira pagina: il criterio WotC regge.
    let nella-accanto = due and col == 0 and resta > 6cm and alto > resta and alto - resta < (fondo-col - cima-destra) * 0.9
    if nella-accanto {
      [#metadata(v.chiave) <sb-app>]
      block(width: 100%, below: 1em, v.accanto)
      col = 1
      y = cima-destra + alto - resta + 12pt + spazio
    } else if alto < colonna * 0.92 {
      [#metadata(v.chiave) <sb-app>]
      block(width: 100%, breakable: false, below: 1em, v.intero)
      if alto > resta {
        if due and col == 0 { col = 1; y = cima-destra } else { col = 0; y = cima; cima-destra = cima }
      }
      y += alto + spazio
    } else {
      // Più alto di una colonna: comincia in cima a una pagina, così due
      // colonne lo tengono senza girare pagina; più alto di due, comincia su
      // una pagina pari e si legge sulle due facciate aperte.
      pagebreak(weak: true, to: if due and alto > colonna * 1.85 { "even" } else { none })
      [#metadata(v.chiave) <sb-app>]
      block(width: 100%, below: 1em, v.lungo)
      cima-destra = cima
      if not due or alto <= colonna { col = 0; y = cima + alto + spazio }
      else if alto <= colonna * 2 { col = 1; y = cima + alto - colonna + 30pt + spazio }
      else { col = 0; y = cima + alto - colonna * 2 + 60pt + spazio }
    }
  }
}

// La pagina dei crediti, sul verso del frontespizio — dov'e' in un manuale
// stampato. Prima del 2026-09-02 i volumi di questo repo uscivano anonimi: senza
// autore, senza data, senza versione e senza la riga che dice su cosa si basano.
// Due PDF dello stesso capitolo, stampati a un mese di distanza, erano
// indistinguibili sul tavolo.
//
// La `data` arriva SEMPRE dal manifest, mai da `datetime.today()`: un volume che
// prende la data dall'orologio cambia a ogni compilazione e smette di essere
// byte-identico, che e' la proprieta' su cui poggia il gate di stampa in CI.
#let colophon(voci: (), licenza: "", nota: "") = page(columns: 1, header: none)[
  #v(1fr)
  #align(center)[
    #text(font: TITOLI, size: 10pt, fill: seppia, tracking: 2.5pt)[COLOPHON]
    #v(0.35cm)
    #line(length: 30%, stroke: 0.5pt + seppia)
  ]
  #v(0.7cm)
  #block(width: 100%, inset: (x: 2.2cm))[
    #set text(size: 9pt, fill: inchiostro)
    #set par(justify: false, first-line-indent: 0pt, leading: 0.7em)
    #for (etichetta, valore) in voci {
      if valore != "" {
        grid(columns: (3.4cm, 1fr), column-gutter: 0.5em, row-gutter: 0.5em,
          text(font: TITOLI, size: 8pt, fill: seppia)[#upper(etichetta)],
          [#valore])
        v(0.18cm)
      }
    }
    #if licenza != "" [
      #v(0.5cm)
      #line(length: 100%, stroke: 0.4pt + seppia.lighten(45%))
      #v(0.35cm)
      #text(size: 8.5pt, style: "italic", fill: seppia)[#licenza]
    ]
    #if nota != "" [
      #v(0.35cm)
      #text(size: 8pt, fill: seppia)[#nota]
    ]
  ]
  #v(1fr)
  #align(center)[#text(fill: seppia, size: 12pt)[⬦]]
]

// `apparato: false` toglie frontespizio e indice. Serve a un fascicolo di
// schede: sei fogli da stampare e dare in mano, dove una copertina e un indice
// sarebbero due pagine da saltare ogni volta che si va alla fotocopiatrice.
//
// `carta: "bianca"` toglie il fondo avorio. Sessanta pagine di fondo pieno su
// una stampante di casa sono una cartuccia: il volume «da leggere» e il volume
// «da stampare stasera» non sono lo stesso file.
#let libro(titolo: "", sottotitolo: "", brand: "", banner: "", meta: "", capitolo: "",
           apparato: true, carta: "avorio", formato: "a4", copertina: none, intro: none,
           crediti: none, indice-profondita: 4,
           corpo) = {
  // A5 è il formato «libretto»: **una colonna sola**, perché in A5 due colonne
  // sarebbero da 5 cm e nessuno impagina un manuale così.
  //
  // Sta accanto all'imposizione (ADR-0027), non al posto suo, e la differenza è
  // il corpo del testo: imporre il volume A4 (pdfcpu allora, pdfimpose ora) ne mette due per
  // foglio, cioè **scala tutto al 71%** — 10.2 pt diventano ~7.2, che si
  // stampano ma non si leggono al tavolo. Comporre in A5 e poi imporre due
  // pagine per foglio A4 tiene il corpo a 9.6 pt, che è la misura di un manuale
  // tascabile vero.
  let a5 = formato == "a5"
  let fondo = if carta == "bianca" { white } else { avorio }
  set document(title: titolo)
  set page(
    paper: if a5 { "a5" } else { "a4" },
    // Margini SPECULARI: rilegato o pinzato, il margine interno finisce nella
    // piega. `inside`/`outside` è ciò che distingue un libro da una risma.
    margin: if VARIANTE.prova == "margini" { (inside: 0.45cm, outside: 0.4cm, top: 1.1cm, bottom: 0.9cm) }
            else if VARIANTE.margini == "ampi" and not a5 { (inside: 2.4cm, outside: 1.9cm, top: 2.4cm, bottom: 2.3cm) }
            else if a5 { (inside: 1.5cm, outside: 1.1cm, top: 1.5cm, bottom: 1.4cm) }
            else { (inside: 2.0cm, outside: 1.5cm, top: 2.1cm, bottom: 2.0cm) },
    binding: left,
    fill: fondo,
    header: context {
      if counter(page).get().first() > 1 {
        set text(size: 8pt, fill: seppia, style: "italic")
        // La testatina destra segue il CAPITOLO corrente: è ciò che rende
        // sfogliabile un volume di sessanta pagine.
        let qui = query(selector(heading.where(level: 1, outlined: true)).before(here()))
        grid(columns: (1fr, 1fr),
          align(left)[#titolo],
          align(right)[#if qui.len() > 0 { qui.last().body } else { capitolo }],
        )
        v(-6pt)
        line(length: 100%, stroke: 0.4pt + seppia.lighten(40%))
      }
    },
    footer: context {
      set text(size: 9pt, fill: seppia)
      align(center)[#text(size: 7pt)[⬦]~#counter(page).display()~#text(size: 7pt)[⬦]]
    },
    // Il fregio del margine esterno: vedi `fregio-margine`. Sta nel margine,
    // fuori dall'area del testo: non toglie una riga.
    foreground: fregio-margine(titolo: titolo, capitolo: capitolo),
  )
  set text(font: SERIF, size: if VARIANTE.corpo != "base" and not a5 { eval(VARIANTE.corpo) } else if a5 { 9.6pt } else { 10.8pt },
           fill: inchiostro, lang: "it")
  set par(justify: VARIANTE.bandiera != "si", leading: eval(VARIANTE.interlinea), first-line-indent: 1.1em)
  set par(first-line-indent: 0pt, spacing: 0.9em) if VARIANTE.rientro == "no"

  // Il § nei TITOLI diventa un numero dentro un medaglione — la stessa cornice
  // circolare dei fregi di capitolo, così il libro ha un segno solo invece di
  // due. Nei RIMANDI dentro il testo il § resta piatto: serve a ritrovare la
  // sezione («vedi §4»), e sostituirlo lì romperebbe i riferimenti.
  let medaglione(n) = box(baseline: 16%)[
    #circle(radius: 0.52em, stroke: 0.7pt + seppia, fill: none)[
      #align(center + horizon)[
        #text(font: TITOLI, size: 0.66em, fill: seppia, weight: 600)[#n]
      ]
    ]
  ]
  // Un titolo in fondo alla colonna, col suo testo nella colonna dopo, è il
  // difetto che si nota per primo sfogliando: `sticky` lo tiene attaccato.
  show heading: set block(above: 1.1em, below: 0.65em, sticky: true)
  show heading: it => {
    let etichetta = it.at("label", default: none)
    // `<come-N>`: un titolo che nei master saltava un livello sale nell'albero
    // dei tag (export_booklet_typst.titoli_senza_salti) ma si disegna come prima.
    // Si disegna per `depth`, non per `level`: dentro un capitolo i titoli dei
    // master scendono di un livello nei segnalibri (`offset: 1`,
    // export_booklet_typst.titoli_annidati, ADR-0145) e la pagina resta uguale.
    // I titoli con `level` esplicito (capitolo, carta, scheda) portano già la
    // loro forma nel corpo.
    if VARIANTE.prova == "titoli" { return text(size: 10.2pt)[#it.body] }
    let livello = if etichetta == <come-2> { 2 } else if etichetta == <come-3> { 3 } else if etichetta == <come-4> { 4 } else { it.depth }
    set text(font: TITOLI, fill: if livello == 1 { rosso } else { seppia })
    let grandi = VARIANTE.titoli == "grandi"
    if livello == 1 { text(size: if grandi { 18pt } else { 15pt }, weight: 600)[#it.body] }
    else {
      // «§3 · Titolo» → medaglione(3) + Titolo. Se il titolo non comincia con
      // un §, resta esattamente com'è.
      let grezzo = to-string(it.body)
      let m = grezzo.match(regex("^§\s*([0-9]+(?:[-–][a-z]+)?)\s*(?:·|-|—)?\s*(.*)$"))
      let dim = if livello == 2 { if grandi { 13.5pt } else { 11.5pt } } else { if grandi { 11.5pt } else { 10pt } }
      if m != none {
        text(size: dim, weight: 600)[#medaglione(m.captures.at(0))~#m.captures.at(1)]
      } else {
        text(size: dim, weight: 600)[#it.body]
      }
    }
  }
  // «ariosi» (fascicolo cieco di R-169): più aria sopra e sotto il titolo. La
  // regola sopra disegna il titolo come testo, e il `set block` non lo
  // raggiunge (misurato: stessa posizione con e senza): serve un blocco suo.
  show heading: it => if VARIANTE.titoli == "ariosi" {
    block(above: 1.9em, below: 0.9em, sticky: true, it)
  } else { it }
  show strong: set text(fill: rgb("#4a2c12"), weight: 600)
  show raw: set text(font: MONO, size: 9pt)
  // Un percorso in `codice` è una parola sola: senza punti di rottura esce
  // dalla colonna e si stampa sopra quella accanto (il volume del −1000 e la
  // sessione di Terros, 2026-09-25). Si spezza dopo / _ . - e fra una
  // minuscola e una maiuscola (`PortaleDellaForgiaEterna`), e non altrove.
  show raw.where(block: false): it => {
    show regex("[/_.\-]"): c => c + sym.zws
    show regex("\p{Ll}\p{Lu}"): c => c.text.first() + sym.zws + c.text.last()
    it
  }

  if not apparato {
    corpo
    return
  }

  // Frontespizio
  align(center)[
    #v(if copertina == none { 3.2cm } else { 1.4cm })
    #text(font: TITOLI, size: 11pt, fill: seppia, tracking: 3pt)[#brand]
    #v(0.6cm)
    #line(length: 45%, stroke: 0.6pt + seppia)
    #v(0.5cm)
    #text(font: TITOLI, size: 27pt, weight: 600, fill: rosso)[#titolo]
    #v(0.25cm)
    #text(size: 11.5pt, style: "italic", fill: seppia)[#sottotitolo]
    #v(0.5cm)
    #line(length: 45%, stroke: 0.6pt + seppia)
    #if copertina != none [
      #v(0.7cm)
      #block(clip: true, radius: 2pt, stroke: 0.7pt + seppia,
        image(copertina, width: 11cm, alt: titolo))
    ]
    #v(0.8cm)
    #text(font: TITOLI, size: 8.5pt, fill: seppia, tracking: 1.5pt)[#banner]
    #if meta != "" [
      #v(0.35cm)
      #text(size: 8.5pt, style: "italic", fill: seppia)[#meta]
    ]
    #v(1.2cm)
    #text(fill: seppia, size: 15pt)[❦]
  ]
  pagebreak()

  // Il colophon sta sul verso del frontespizio: e' la prima cosa che si trova
  // aprendo il volume, come in un manuale stampato.
  if crediti != none { crediti }

  // La pagina d'introduzione del manifest (`intro_md`): la catena HTML la
  // stampa da sempre, questa la ignorava in silenzio.
  if intro != none {
    intro
    pagebreak()
  }

  // Indice cliccabile (e segnalibri PDF dagli heading)
  align(center)[#text(font: TITOLI, size: 13pt, fill: rosso)[Indice]]
  v(0.4cm)
  outline(title: none, depth: indice-profondita, indent: 1em)
  pagebreak()

  set page(columns: if a5 { 1 } else { 2 })
  corpo
}
