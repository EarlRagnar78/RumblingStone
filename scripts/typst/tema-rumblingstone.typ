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
// sua forma. L'etichetta `<fuori-flusso>` lo tiene fuori dal blocco che `libro`
// ridà ai titoli: le spaziature di quel blocco vincono sul `set` qui sopra, e
// nelle carte da tavolo il nome finiva incollato al numero (R-350).
//
// Con `segnalibro: true` (l'apertura di capitolo) è lui a fare il segnalibro:
// typst annida un segnalibro sotto l'ultimo titolo che lo precede, e se il
// titolo di livello 1 più vicino non ha segnalibro le sezioni salgono al
// primo livello. Era la causa dei segnalibri piatti (ADR-0145).
#let titolo-visibile(livello, corpo, segnalibro: false) = {
  show heading: set block(above: 0pt, below: 0pt, sticky: false)
  [#heading(level: livello, outlined: false, bookmarked: segnalibro, corpo) <fuori-flusso>]
}

#let SERIF = "EB Garamond"
#let TITOLI = "Cinzel"
#let MONO = "Inconsolata"
#let SIMBOLI = json("simboli.json")
// le stesse classi di `ICONA` nell'esportatore; i glifi di testo restano
#let _icona-titolo = regex("[\u{2139}\u{2300}-\u{23ff}\u{2600}-\u{2712}\u{2714}-\u{2716}\u{2718}-\u{2725}\u{2727}-\u{27bf}\u{2b00}-\u{2b25}\u{2b27}-\u{2bff}\u{1F000}-\u{1FAFF}]\u{FE0F}? ?")

#let _senza-icone(t) = t.replace(_icona-titolo, "").trim()

// Apertura di capitolo: il medaglione + il titolo, su tutta la larghezza delle
// due colonne. È il segno che dice al lettore dov'è prima che legga il titolo.
#let capitolo-aperto(titolo, fregio) = {
  // Nessun simbolo nei titoli (R-348): al loro posto, per la lettera da
  // consegnare senza «handout» nel nome, l'etichetta a parole.
  let lettera = titolo.contains("\u{2709}") and not lower(titolo).contains("handout")
  let titolo = _senza-icone(titolo)
  // Un capitolo si apre su una pagina sua. Il titolo è un float in cima alla
  // pagina: se il capitolo di prima finiva a metà pagina, il titolo nuovo
  // saliva SOPRA la coda di quello (volume del −1000, 2026-09-25: le note del
  // carry-over B4 stampate sotto il titolo delle Cronache).
  pagebreak(weak: true)
  // L'heading (voce d'indice + segnalibro PDF) va emesso PRIMA del float:
  // altrimenti la testatina della pagina d'apertura mostra ancora il capitolo
  // precedente, perché la query si risolve prima che il float atterri.
  // Il segnalibro lo fa il titolo visibile (sotto): vedi `titolo-visibile`.
  // fuori dal blocco `sticky`: altrimenti segue il blocco dopo nella pagina
  // seguente, e indice e fregio leggono la pagina sbagliata
  hide[#heading(level: 1, bookmarked: false, titolo) <fuori-flusso>]
  place(top, float: true, scope: "parent", clearance: 14pt)[
    #block(width: 100%, above: 0pt)[
      #line(length: 100%, stroke: 0.6pt + seppia)
      #v(7pt)
      #grid(columns: (1.5cm, 1fr), column-gutter: 10pt, align: horizon,
        // il fregio è decorazione: un artefatto, senza testo alternativo (PDF/UA-1)
        if fregio != none { pdf.artifact(image(fregio, width: 1.5cm)) } else { [] },
        // un titolo di capitolo non va a capo con il trattino: «read-» sporgeva
        // di 4 pt dal margine e toccava la linguetta del fregio (ADR-0184)
        // il sottotitolo sta sulla sua riga, più piccolo e senza il trattino
        // lungo (Jfs, 2026-12-22): l'indice e il piè usano il titolo intero.
        {
          // R-348: la lettera da consegnare si dichiara a parole, come «Handout N» negli AP
          if lettera {
            block(above: 0pt, below: 4pt, text(font: TITOLI, size: 8.5pt, tracking: 1.5pt, fill: seppia)[HANDOUT])
          }
          titolo-visibile(1, {
          let parti = titolo.split(" — ")
          set text(font: TITOLI, weight: 600, fill: rosso, hyphenate: false)
          text(size: 17pt, parti.first())
          if parti.len() > 1 {
            linebreak()
            text(size: 12.5pt, parti.slice(1).join(" — "))
          }
        }, segnalibro: true)
        })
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

// Lo stacco senza titolo dopo porta il rombo e due punti (R-348); dove segue un
// titolo, o il capitolo finisce, basta lo spazio, come negli AP.
// Il rombo sta fra due testi della stessa colonna: `sticky` lo porta di là col
// testo che segue, e se ci arriva da solo si nasconde. Lo dice un segno senza
// ingombro lasciato dove finisce il testo di prima (`place` non migra col blocco
// sticky): se è in un'altra colonna, sopra il rombo non c'è niente. Vale anche
// sotto un titolo o una tabella a tutta pagina, dove la colonna comincia più in
// basso del margine. `hide` tiene l'ingombro, quindi l'impaginazione converge.
#let fregio() = {
  place(left, [#metadata(none) <prima-del-rombo>])
  block(sticky: true, breakable: false, width: 100%, context {
    let qui = here().position()
    let prima = query(selector(<prima-del-rombo>).before(here())).last().location().position()
    let segno = align(center)[
      #v(0.3em)
      #pdf.artifact(image("stemmi/rombo.svg", width: 3.2cm))
      #v(0.3em)
    ]
    if prima.page != qui.page or calc.abs((prima.x - qui.x).pt()) > 30 { hide(segno) } else { segno }
  })
}

// La riga che introduce un elenco o una tabella non resta sola a fondo colonna:
// `sticky` la tiene col primo punto o con la testata. Spazi e rientro restano
// quelli di un paragrafo; sotto, la tabella tiene il suo spazio.
#let attacco(corpo, stretto: false, rientro: false, tabella: false) = context {
  set par(first-line-indent: (amount: par.first-line-indent.amount, all: true)) if rientro
  block(sticky: true, width: 100%, above: par.spacing,
        below: if tabella { auto } else if stretto { par.leading } else { par.spacing }, par(corpo))
}
// La voce che apre un sotto-elenco resta col primo punto di quello. `sopra` e
// `sotto`: attaccata (nessuna riga bianca nel sorgente), come in un elenco stretto.
#let voce-che-apre(corpo, sopra: false, sotto: false) = context block(
  sticky: true, width: 100%,
  above: if sopra { par.leading } else { par.spacing },
  below: if sotto { par.leading } else { par.spacing }, corpo)
// non «weak»: si somma allo spazio del titolo, sennò il titolo si incolla al testo
#let stacco() = v(1.1em)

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
  // il fregio del margine esterno (vedi `fregio-margine`): «piede» (default,
  // Jfs 22/12) la linguetta lunga sulle destre, il nome del booklet e del
  // capitolo in basso e il numero di pagina nella targa; «lunga» la linguetta su
  // entrambe le facciate (ADR-0189); «destra» e «entrambe» la linguetta a tre
  // righe; «nessuno» il libro di prima
  fregio: sys.inputs.at("fregio", default: "piede"),
  // la forma che contiene il numero di pagina col fregio «piede»: la targa antica,
  // o una delle alternative (stemmi/CREDITI.md)
  sigillo: sys.inputs.at("sigillo", default: "antica"),
  // la forma della bandella in basso: «filo» (default, scelta di Jfs del 22/12),
  // «piatta», «coda», «cartiglio»
  bandella: sys.inputs.at("bandella", default: "filo"),
)
#let inchiostroLeggi = rgb("#5b3417")

// Il fregio del margine esterno: la linguetta che dice dove sei prima che si
// legga una riga. La misura sugli AP (2026-12-18, plans/esperimenti/fregio-margine-2026-12-18/):
// Paizo (*Burnt Offerings*) ha sulle sole pagine destre una linguetta piena nell'angolo in
// alto del margine esterno, di un colore per sezione del libro, e la sezione
// nella testatina; Wizards (*Red Hand of Doom*) ha su tutte le pagine
// un'etichetta ruotata nel margine esterno. Questa porta tre righe in testo
// ruotato, come la testatina che il fregio ha sostituito (ADR-0184, Jfs 18/12):
// il titolo del volume, il capitolo con il suo numero romano («I · Il Piano
// della Terra e Terros») e il sottocapitolo corrente; in fondo il numero del
// capitolo in un medaglione. Il colore cambia a ogni capitolo.
//
// Sta TUTTA nel margine esterno e dentro l'area che una stampante di casa
// riesce a stampare (5 mm dal bordo, anche dall'alto): quindi non cambia lo
// spazio del testo, e la gabbia è la stessa su ogni pagina.
#let _fregio-colori = (rosso, seppia, rgb("#3b5a3a"), rgb("#2d4a62"), rgb("#55375c"))
// nelle prove del piè la linguetta sta ferma in alto e il capitolo si riconosce
// dalla tinta: dodici toni scuri, tutti leggibili col testo avorio (Jfs 22/12)
#let _fregio-tinte = ("#7d2b1f", "#784110", "#5d4e11", "#39571e", "#1f5a3c", "#14565a",
                     "#1f4a70", "#2b3478", "#4a2d78", "#6e2568", "#4a4a4a", "#7d1f45").map(h => rgb(h))
#let _fregio-romano = regex("^([IVXL]+)\s*[·.\-–—]\s*")
// «lunga» (Jfs 19/12): la linguetta lunga a destra e a sinistra, con il numero
// del capitolo in un medaglione, il titolo del volume e l'elenco delle parti del
// capitolo (un quadratino numerato per parte, quella corrente in negativo); in
// basso un nastro col sottocapitolo (o il capitolo) e il numero di pagina in un
// badge, specchiati fra destra e sinistra. Solo la struttura delle idee viste su
// Trono Cremisi e Stirpi: nessuna grafica presa da lì.
#let _lunga-dati() = {
  let pag = here().page()
  let capi = query(selector(heading.where(level: 1, outlined: true)).before(here()))
  let romano = ""
  let riga-capitolo = ""
  let inizio = (page: 0, y: 0pt)
  if capi.len() > 0 {
    let testo = to-string(capi.last().body)
    riga-capitolo = testo
    let m = testo.match(_fregio-romano)
    if m != none { romano = m.captures.at(0) }
    let p = capi.last().location().position()
    inizio = (page: p.page, y: p.y)
  }
  let dopo = query(selector(heading.where(level: 1, outlined: true)).after(here()))
    .filter(h => h.location().page() > pag)
  let fine = if dopo.len() > 0 { dopo.first().location().page() } else { 100000 }
  let parti = query(selector(heading.where(level: 2, outlined: true)))
    .filter(h => {
      let q = h.location().position()
      (q.page > inizio.page or (q.page == inizio.page and q.y >= inizio.y)) and q.page < fine
    })
  let corrente = -1
  for (i, h) in parti.enumerate() {
    if h.location().page() <= pag { corrente = i }
  }
  let valori = (I: 1, V: 5, X: 10, L: 50)
  let numero = 0
  let prec = 0
  for c in romano.rev().clusters() {
    let v = valori.at(c, default: 0)
    if v < prec { numero -= v } else { numero += v; prec = v }
  }
  let tinte = if VARIANTE.fregio == "piede" { _fregio-tinte } else { _fregio-colori }
  let colore = if numero == 0 { seppia } else { tinte.at(calc.rem(numero - 1, tinte.len())) }
  (numero: numero, colore: colore, capitolo: riga-capitolo, parti: parti, corrente: corrente,
   sotto: if corrente >= 0 { to-string(parti.at(corrente).body) } else { "" })
}
// Il piè di pagina scelto da Jfs il 22/12: nastro col nome del booklet sulle
// sinistre e del capitolo sulle destre, numero di pagina in un contenitore
// nell'angolo basso esterno, linguetta sempre alla stessa altezza.
#let _PIEDE = ("piede",)
// Il contenitore del numero (Jfs 22/12): grande, nella colonna della linguetta,
// tre la targa antica e le alternative (`--input sigillo=`). Disegni nostri; dagli AP viene solo
// l'idea (numero in un sigillo nell'angolo esterno, RHoD; in una targa, Paizo).
#let _oro = rgb("#b8924a")
// «Ouroboros» di Lorc, game-icons.net, CC BY 3.0 (va
// nel colophon con l'attribuzione)
#let _OUROBOROS = read("stemmi/drago.svg")
// stemmi alternativi (Jfs 22/12: il primario è la targa antica); autori e
// licenze in stemmi/CREDITI.md
#let _ICONE = (nastro: read("stemmi/nastro.svg"),
              ulivo: read("stemmi/ulivo.svg"),
              cartiglio: read("stemmi/cartiglio.svg"),
              alloro: read("stemmi/alloro.svg"),
              alato: read("stemmi/alato.svg"),
              stendardo: read("stemmi/stendardo.svg"))
#let _sigillo(forma, colore, numero) = {
  let W = 22.5pt
  let cifre = text(font: TITOLI, size: if numero > 99 { 9.5pt } else { 12pt }, weight: 700, fill: avorio, tracking: 0pt)[#numero]
  // poligono pieno con bordo d'oro e un secondo filo sottile all'interno
  let doppio(H, punti, dentro) = {
    place(polygon(fill: colore, stroke: (paint: _oro, thickness: 1.1pt, join: "round"), ..punti))
    place(polygon(fill: none, stroke: 0.35pt + _oro, ..dentro))
  }
  box(width: W, height: if forma == "antica" { 37pt } else { 31pt })[
    #if forma in _ICONE {
      let inchiostro = if forma in ("alloro", "alato", "ulivo", "cartiglio") { colore } else { avorio }
      let dim = if numero > 99 { 8pt } else { 10.5pt }
      // lo stendardo ha due filetti chiari: sotto il numero si ricopre il campo
      place(dy: 4pt, image(bytes(_ICONE.at(forma).replace("currentColor", colore.to-hex())), format: "svg", width: W))
      if forma == "stendardo" { place(dx: 6.2pt, dy: 9pt, rect(width: 10.1pt, height: 13pt, fill: colore)) }
      place(dy: 4pt, box(width: W, height: W, align(center + horizon,
        text(font: TITOLI, size: dim, weight: 700, fill: inchiostro, tracking: 0pt)[#numero])))
    } else if forma == "drago" {
      place(dy: 4pt, image(bytes(_OUROBOROS.replace("currentColor", colore.to-hex())), format: "svg", width: W))
      place(dy: 4pt, box(width: W, height: W, align(center + horizon,
        text(font: TITOLI, size: if numero > 99 { 8pt } else { 10.5pt }, weight: 700, fill: colore, tracking: 0pt)[#numero])))
    } else if forma == "antica" {
      // targa antica: cuspidi in alto e in basso, doppio filo d'oro, gemme ai
      // fianchi e tacche a forma di runa (disegno nostro)
      doppio(37pt,
        ((11.25pt, 0pt), (14pt, 5pt), (22.5pt, 8.5pt), (20.8pt, 18.5pt), (22.5pt, 28.5pt), (14pt, 32pt),
         (11.25pt, 37pt), (8.5pt, 32pt), (0pt, 28.5pt), (1.7pt, 18.5pt), (0pt, 8.5pt), (8.5pt, 5pt)),
        ((11.25pt, 3.6pt), (13.1pt, 7pt), (20.1pt, 10pt), (18.5pt, 18.5pt), (20.1pt, 27pt), (13.1pt, 30pt),
         (11.25pt, 33.4pt), (9.4pt, 30pt), (2.4pt, 27pt), (4pt, 18.5pt), (2.4pt, 10pt), (9.4pt, 7pt)))
      for y in (8.2pt, 27.4pt) {
        for (x, verso) in ((7.6pt, 1), (11.25pt, 0), (14.9pt, -1)) {
          place(line(start: (x, y), end: (x, y + 2.6pt), stroke: 0.5pt + _oro))
          place(line(start: (x, y + 0.4pt), end: (x + 1.3pt * verso + if verso == 0 { 1.2pt } else { 0pt }, y + 1.5pt), stroke: 0.5pt + _oro))
        }
      }
      for x in (0.1pt, 19.4pt) {
        place(dx: x, dy: 17pt, polygon(fill: _oro, stroke: 0.3pt + seppia, (1.5pt, 0pt), (3pt, 1.5pt), (1.5pt, 3pt), (0pt, 1.5pt)))
      }
      place(top + center, dy: 14pt)[#cifre]
    } else if forma == "scudo" {
      place(curve(fill: colore, stroke: (paint: _oro, thickness: 1.1pt, join: "round"),
        curve.move((0pt, 3pt)), curve.quad((5.6pt, 4.5pt), (11.25pt, 0pt)), curve.quad((16.9pt, 4.5pt), (22.5pt, 3pt)),
        curve.line((22.5pt, 17pt)), curve.quad((21pt, 26pt), (11.25pt, 31pt)), curve.quad((1.5pt, 26pt), (0pt, 17pt)), curve.close(mode: "straight")))
      place(curve(fill: none, stroke: 0.35pt + _oro,
        curve.move((2pt, 5pt)), curve.quad((6.6pt, 6pt), (11.25pt, 2.6pt)), curve.quad((15.9pt, 6pt), (20.5pt, 5pt)),
        curve.line((20.5pt, 17pt)), curve.quad((19pt, 24.6pt), (11.25pt, 28.6pt)), curve.quad((3.5pt, 24.6pt), (2pt, 17pt)), curve.close(mode: "straight")))
      place(top + center, dy: 9pt)[#cifre]
    } else if forma == "runa" {
      doppio(31pt, ((11.25pt, 0pt), (22.5pt, 8pt), (22.5pt, 23pt), (11.25pt, 31pt), (0pt, 23pt), (0pt, 8pt)),
             ((11.25pt, 2.6pt), (20.4pt, 9.1pt), (20.4pt, 21.9pt), (11.25pt, 28.4pt), (2.1pt, 21.9pt), (2.1pt, 9.1pt)))
      for y in (4.6pt, 23.6pt) {
        place(dx: 9.75pt, dy: y, polygon(fill: _oro, (1.5pt, 0pt), (3pt, 1.5pt), (1.5pt, 3pt), (0pt, 1.5pt)))
      }
      place(top + center, dy: 11pt)[#cifre]
    } else {
      // sigillo: due nastri a coda di rondine sotto il disco dentellato
      for x in (3.5pt, 12pt) {
        place(dx: x, dy: 17pt, polygon(fill: colore, stroke: 0.6pt + _oro,
          (0pt, 0pt), (7pt, 0pt), (7pt, 14pt), (3.5pt, 10pt), (0pt, 14pt)))
      }
      place(circle(radius: 11.25pt, fill: colore, stroke: 1.1pt + _oro))
      for i in range(24) {
        let a = i * 15deg
        place(dx: 11.25pt + 9.3pt * calc.cos(a) - 0.55pt, dy: 11.25pt + 9.3pt * calc.sin(a) - 0.55pt, circle(radius: 0.55pt, fill: _oro))
      }
      place(dx: 0pt, dy: 0pt, box(width: W, height: 22.5pt, align(center + horizon, cifre)))
    }
  ]
}
#let _sigillo-pagina() = context {
  if here().page() == 1 { return }
  let pag = counter(page).get().first()
  let destra = calc.odd(pag)
  let d = _lunga-dati()
  // centrato sulla colonna della linguetta: 0,5 cm dal bordo, larga 22,5 pt
  pdf.artifact(place(bottom + (if destra { right } else { left }), dx: if destra { -0.5cm } else { 0.5cm }, dy: -24pt)[
    #_sigillo(VARIANTE.sigillo, d.colore, pag)])
}
#let fregio-lunga(titolo) = context {
  let pag = here().page()
  if pag == 1 { return }
  let destra = calc.odd(pag)
  // nelle prove del piè di pagina il nome del booklet sta solo sulle destre (Jfs 22/12)
  if VARIANTE.fregio in _PIEDE and not destra { return }
  let d = _lunga-dati()
  let W = 22.5pt
  let H = page.height * 0.62
  let giro = if destra { 90deg } else { -90deg }
  // nelle prove del piè i quadratini non ci sono (Jfs 22/12: doppioni)
  let N = if VARIANTE.fregio in _PIEDE { 0 } else { d.parti.len() }
  let MAXQ = 12
  let da = if N > MAXQ { calc.max(0, calc.min(d.corrente - calc.quo(MAXQ, 2), N - MAXQ)) } else { 0 }
  let a = calc.min(N, da + MAXQ)
  let q = 10pt
  let altezza-quadri = (a - da) * (q + 1.5pt)
  let fisso = 8pt + 20pt + 8pt + altezza-quadri + 8pt + 26pt
  let disponibile = H - fisso
  let provo(s) = text(size: 7pt, tracking: 0.6pt)[#s]
  let titolo-v = upper(titolo)
  let accorcia(s) = {
    if measure(provo(s)).width <= disponibile { return s }
    let parole = s.split(" ")
    while parole.len() > 1 and measure(provo(parole.join(" ") + "…")).width > disponibile {
      parole = parole.slice(0, parole.len() - 1)
    }
    parole.join(" ") + "…"
  }
  pdf.artifact(place(top + (if destra { right } else { left }), dx: if destra { -0.5cm } else { 0.5cm }, dy: 0.5cm)[
    #block(width: W, height: H, fill: d.colore, radius: (bottom-left: 2pt, bottom-right: 2pt), clip: true)[
      #set text(font: TITOLI, fill: avorio, weight: 600, hyphenate: false)
      #align(center + top)[
        #v(8pt)
        #if d.numero > 0 {
          box(fill: avorio, stroke: 1pt + d.colore, radius: 10pt, width: 20pt, height: 20pt)[
            #align(center + horizon)[#text(font: TITOLI, size: 9pt, weight: 700, fill: d.colore)[#d.numero]]
          ]
        } else { v(20pt) }
        #v(8pt)
        #rotate(giro, reflow: true)[#box(width: disponibile)[
          #align(horizon + (if destra { left } else { right }))[#provo(accorcia(titolo-v))]
        ]]
        #v(8pt)
        #stack(dir: ttb, spacing: 1.5pt, ..range(da, a).map(i => {
          let attiva = i == d.corrente
          box(width: q, height: q, radius: 1.5pt,
              fill: if attiva { avorio } else { none },
              stroke: if attiva { none } else { 0.6pt + avorio })[
            #align(center + horizon)[#text(size: 7pt, weight: 700, tracking: 0pt, fill: if attiva { d.colore } else { avorio })[#(i + 1)]]
          ]
        }))
      ]
    ]
  ])
}
// La forma della bandella (`--input bandella=`; Jfs 22/12 ha scelto «filo»): «filo» è disegno
// nostro, con le cuspidi e il filo d'oro della targa antica; «coda» e «cartiglio»
// vengono da Openclipart, CC0 (stemmi/CREDITI.md). Le code restano in scala, si
// allunga solo il tratto piano, dove sta la scritta.
#let _bandella(forma, colore, larga, scritta) = {
  let alta = if forma == "cartiglio" { 15pt } else { 17pt }
  if forma == "filo" {
    let p = 9pt
    box(width: larga, height: alta, {
      place(polygon(fill: colore, stroke: (paint: _oro, thickness: 1pt, join: "miter"),
        (0pt, alta / 2), (p, 0pt), (larga - p, 0pt), (larga, alta / 2), (larga - p, alta), (p, alta)))
      for y in (2.4pt, alta - 2.4pt) {
        place(dx: p, dy: y, line(length: larga - 2 * p, stroke: 0.4pt + _oro))
      }
      for x in (p - 1pt, larga - p - 4pt) {
        place(dx: x, dy: alta / 2 - 2.5pt, polygon(fill: _oro, (2.5pt, 0pt), (5pt, 2.5pt), (2.5pt, 5pt), (0pt, 2.5pt)))
      }
      place(dx: p + 9pt, box(width: larga - 2 * p - 18pt, height: alta, align(horizon, scritta)))
    })
  } else {
    // (file, rapporto altezza/larghezza, inizio e fine del tratto piano in
    // frazioni dell'altezza, larghezza di una coda in frazione del disegno)
    let (rapporto, su, giu, coda) = if forma == "coda" {
      (355 / 2637, 0.0, 0.50, 0.23)
    } else { (214.31 / 1276.2, 0.345, 0.958, 0.235) }
    let H = alta / (giu - su)
    let W = H / rapporto
    let c = W * coda
    let img = image(bytes(read("stemmi/bandella-" + forma + ".svg").replace("currentColor", colore.to-hex())),
                    format: "svg", width: W, height: H)
    box(width: larga, height: alta, {
      place(dy: -H * su, box(width: c, height: H, clip: true, img))
      place(dx: larga - c, dy: -H * su, box(width: c, height: H, clip: true, place(dx: c - W, img)))
      place(dx: c - 0.5pt, rect(width: larga - 2 * c + 1pt, height: alta, fill: colore))
      place(dx: c, box(width: larga - 2 * c, height: alta, align(horizon, scritta)))
    })
  }
}
// Il nastro in basso della linguetta lunga: capitolo e sottocapitolo, col numero
// di pagina in un badge sul lato esterno (a destra sulle destre, a sinistra sulle
// sinistre). Sta nel piede della pagina, dove c'era il numero.
#let nastro-lunga(titolo: "") = context {
  let pag = counter(page).get().first()
  let destra = calc.odd(pag)
  if here().page() == 1 { return }
  let d = _lunga-dati()
  let modo = VARIANTE.fregio
  // col piè: a sinistra il nome del booklet, a destra il capitolo
  let testo = if modo in _PIEDE { if destra { d.capitolo } else { titolo } }
              else if d.sotto != "" { d.sotto } else { d.capitolo }
  // il numero del capitolo è già in testa alla linguetta, e il § è un numero
  // da redazione: nella bandella resta il nome (Jfs 22/12)
  if modo in _PIEDE {
    testo = testo.replace(_fregio-romano, "").replace(regex("^§\s*[0-9]+[a-z]?(-[a-z]+)?\s*[—–·.\-]*\s*"), "")
  }
  let badge = if modo in _PIEDE { none } else {
    box(fill: d.colore, radius: 7pt, inset: (x: 5pt, y: 2.5pt))[
      #text(font: TITOLI, size: 8pt, weight: 700, fill: avorio)[#pag]]
  }
  let larg = page.width - 3.5cm - 30pt - (if VARIANTE.bandella == "piatta" { 0pt } else if VARIANTE.bandella == "filo" { 24pt } else { 130pt })
  // col piè la scritta è più grande (Jfs 22/12: a 7 pt si legge poco)
  let grande = modo in _PIEDE
  let provo(s) = text(font: TITOLI, size: if grande { 9.5pt } else { 7pt },
                      weight: if grande { 700 } else { "regular" }, tracking: 0.5pt, fill: avorio)[#s]
  let testo-fit = {
    if measure(provo(testo)).width <= larg { testo } else {
      let parole = testo.split(" ")
      while parole.len() > 1 and measure(provo(parole.join(" ") + "…")).width > larg {
        parole = parole.slice(0, parole.len() - 1)
      }
      parole.join(" ") + "…"
    }
  }
  let scritta = align(if destra { left } else { right })[#provo(upper(testo-fit))]
  // il filo d'oro è del piè: le altre forme del fregio tengono il nastro piatto
  let band = if VARIANTE.bandella == "piatta" or modo not in _PIEDE {
    box(width: 1fr, fill: d.colore, radius: 2pt, inset: (x: 6pt, y: if grande { 3.5pt } else { 3pt }))[#scritta]
  } else {
    // le code restano a 5 mm dal bordo e le volute sotto l'ultima riga del corpo
    let sposta = if VARIANTE.bandella == "coda" { -3pt } else if VARIANTE.bandella == "cartiglio" { 1.5pt } else { 0pt }
    box(width: 1fr, move(dy: sposta, layout(spazio => _bandella(VARIANTE.bandella, d.colore, spazio.width, scritta))))
  }
  // col piè il numero sta nella colonna della linguetta (`_sigillo-pagina`)
  if modo in _PIEDE { return grid(columns: 1fr, band) }
  grid(columns: if destra { (1fr, auto) } else { (auto, 1fr) }, column-gutter: 4pt, align: horizon,
    ..if destra { (band, badge) } else { (badge, band) })
}
#let fregio-margine(titolo: "", capitolo: "") = context {
  if VARIANTE.fregio in _PIEDE { return { fregio-lunga(titolo); _sigillo-pagina() } }
  if VARIANTE.fregio == "lunga" { return fregio-lunga(titolo) }
  let pag = here().page()
  if pag == 1 or VARIANTE.fregio == "nessuno" { return }
  // con rilegatura a sinistra le pagine dispari sono le destre
  let destra = calc.odd(pag)
  if not destra and VARIANTE.fregio != "entrambe" { return }
  let capi = query(selector(heading.where(level: 1, outlined: true)).before(here()))
  let n = capi.len()
  let romano = ""
  let riga-capitolo = ""
  let inizio = (page: 0, y: 0pt)
  if n > 0 {
    let testo = to-string(capi.last().body)
    riga-capitolo = testo
    let m = testo.match(_fregio-romano)
    if m != none { romano = m.captures.at(0) }
    let p = capi.last().location().position()
    inizio = (page: p.page, y: p.y)
  }
  // il sottocapitolo: l'ultimo titolo di livello 2 che comincia su questa
  // pagina o prima, e viene DOPO l'ultimo di livello 1 (altrimenti un capitolo
  // nuovo ereditava quello del precedente). «Prima di here()» da solo non basta:
  // il segnaposto del fregio sta in cima alla pagina, e un sottocapitolo che
  // comincia più in basso non sarebbe mai visto.
  let riga-sotto = ""
  let sotto = query(selector(heading.where(level: 2, outlined: true)))
    .filter(h => h.location().page() <= here().page())
  if sotto.len() > 0 {
    let p = sotto.last().location().position()
    // `>=`: il primo sottocapitolo di un capitolo sta alla stessa quota del
    // titolo di capitolo nascosto, cioè in cima alla pagina d'apertura
    if p.page > inizio.page or (p.page == inizio.page and p.y >= inizio.y) {
      riga-sotto = to-string(sotto.last().body)
    }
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
  // Larghezza: dal bordo 0,5 cm. Il margine esterno è 1,5 cm, e il testo ci
  // sporge di circa 2,5 pt (overhang: trattino a fine riga, corsivo, righe
  // giustificate): la linguetta lascia almeno 2 pt d'aria anche al peggiore
  // (il titolo di capitolo «read-» di pagina 287, 1,8 pt con 23 pt). Tre righe
  // a 7 pt entrano con 6,9 pt di passo.
  let W = 22.5pt
  let sbalzo = 0.5cm     // dal bordo laterale: dentro l'area stampabile
  let dall-alto = 0.5cm  // dal bordo superiore: idem
  let H = page.height * 0.36
  let passo = 6.9pt      // interlinea fra le tre righe (7 pt di corpo)
  let giro = if destra { 90deg } else { -90deg }
  let dx = if destra { -sbalzo } else { sbalzo }
  let etichetta = upper(if titolo != "" { titolo } else { capitolo })
  // decorazione: un artefatto, fuori dall'albero dei tag (PDF/UA-1)
  pdf.artifact(place(top + (if destra { right } else { left }), dx: dx, dy: dall-alto)[
    #block(width: W, height: H, fill: colore, radius: (bottom-left: 2pt, bottom-right: 2pt), clip: true)[
      #set text(font: TITOLI, fill: avorio, weight: 600, hyphenate: false)
      // 7 pt come minimo (misura_stampa: nessun testo sotto 7 pt): se una riga
      // non ci sta si accorcia con «…» parola per parola, non si rimpicciolisce
      #let provo(t) = text(size: 7pt, tracking: 0.6pt)[#t]
      #let disponibile = H - 16pt - if numero > 0 { 24pt } else { 0pt }
      #let accorcia(t) = {
        if measure(provo(t)).width <= disponibile { return t }
        let parole = t.split(" ")
        while parole.len() > 1 and measure(provo(parole.join(" ") + "…")).width > disponibile {
          parole = parole.slice(0, parole.len() - 1)
        }
        parole.join(" ") + "…"
      }
      #let righe = (etichetta, riga-capitolo, riga-sotto).filter(t => t != "")
      #align(center + top)[
        #v(8pt)
        #rotate(giro, reflow: true)[#box(width: disponibile)[
          #stack(dir: ttb, spacing: 0.4pt, ..righe.map(t => box(width: disponibile, height: passo)[
            #align(horizon + (if destra { left } else { right }))[#provo(accorcia(t))]
          ]))
        ]]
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
#let nota(body) = [#metadata("nota") <testo-lista>] + block(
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
// Al posto delle mappe ripetute in appendice: didascalia e pagina di ogni
// figura del volume.
#let indice-mappe() = context {
  // non `outline`: il tema ne ha già una sua per l'indice del volume
  for f in query(figure.where(kind: image)) {
    if f.caption != none {
      block(above: 0.5em, below: 0.5em, link(f.location())[#f.caption.body
        #box(width: 1fr, repeat[~.]) #counter(page).at(f.location()).first()])
    }
  }
}

// Tavola: un'immagine grande che ha le pagine sue, senza margini né piè
// (regola mista, card del DM del 31/12). `doppia` comincia da una pagina pari,
// così le due metà si guardano; la sceglie l'autore quando la piega non tocca
// il soggetto, altrimenti `ruotata`. L'immagine riempie il foglio e perde ai
// bordi quel che eccede le sue proporzioni.
#let tavola(percorso, modo, alt: none, didascalia: none, abbondanza: 0mm, giu: 0mm) = {
  if modo == "doppia" { pagebreak(to: "even", weak: true) }
  set page(margin: 0pt, header: none, footer: none, foreground: none, columns: 1)
  // col rifilo la pagina è l'A4 più l'abbondanza; il taglio lo leva la tipografia
  set page(width: 210mm + 2 * abbondanza, height: 297mm + 2 * abbondanza) if abbondanza > 0mm
  set text(hyphenate: false)
  context {
    let (w, h) = (page.width, page.height)
    let scritta = if didascalia != none { text(font: "Libertinus Serif", size: 13pt, fill: white, didascalia) }
    let targa = if didascalia != none {
      place(bottom + left, dx: 13mm, dy: -13mm,
        box(fill: rgb(0, 0, 0, 170), inset: 3mm, scritta))
    }
    if modo == "doppia" {
      // le due metà combaciano al taglio: ognuna avanza solo nel proprio rifilo
      let utile = w - 2 * abbondanza
      for meta in (0, 1) {
        if meta == 1 { pagebreak() }
        // il riquadro parte dal bordo del foglio e sporge di due abbondanze:
        // con `dx: abbondanza` restava una striscia bianca nel rifilo
        place(top + left, dx: -utile * meta,
          image(percorso, width: 2 * utile + 4 * abbondanza, height: h, fit: "cover", alt: alt))
        if meta == 0 { targa }
      }
    } else if modo == "ruotata" and didascalia != none {
      // l'immagine tiene le sue proporzioni e la scritta sta sotto, sul fondo
      let immagine = image(percorso, width: h, alt: alt)
      let alta = measure(immagine).height
      // un'immagine sotto il 3:2 arriva in fondo: la didascalia sale sopra di lei
      let sotto = calc.min(alta + 10mm,
        w - measure(block(width: h - 26mm, scritta)).height - 8mm)
      place(top + left, rotate(-90deg, reflow: true,
        block(width: h, height: w, fill: rgb("#14110f"), clip: true, {
          place(top + left, immagine)
          place(top + left, dx: 13mm, dy: sotto, scritta)
        })))
    } else if modo == "ruotata" {
      place(top + left, rotate(-90deg, reflow: true,
        image(percorso, width: h, height: w, fit: "cover", alt: alt)))
    } else {
      // `giu` abbassa il soggetto: se l'immagine è più alta del foglio si
      // sposta quella intera, così in testa non resta una striscia scoperta
      // `measure` di un'immagine con la sola larghezza la stringe al foglio:
      // l'altezza vera si ricava dalle proporzioni del file
      let naturale = measure(image(percorso))
      let alta = w * (naturale.height / naturale.width)
      if giu != 0mm and alta >= h + 2 * giu {
        place(top + left, dy: (h - alta) / 2 + giu,
          image(percorso, width: w, height: alta, alt: alt))
      } else {
        // allargata quanto serve, o `giu` lascerebbe una striscia vuota
        place(top + left, dy: giu - calc.abs(giu),
          image(percorso, width: w, height: h + 2 * calc.abs(giu), fit: "cover", alt: alt))
      }
      targa
    }
  }
}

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

// R-056: un blocco FATTO/LETTURA/NOME/PORTE è prosa con l'etichetta in testa.
// Sta in colonna a 7 pt con rientro sospeso: l'etichetta a sinistra, il testo
// a capo sotto di sé, e le stesse parole.
#let etichette(..voci) = block(width: 100%, breakable: true, {
  for v in voci.pos() {
    grid(columns: (2.1cm, 1fr), column-gutter: 3pt,
      text(size: 7.4pt, weight: 700, tracking: 0.3pt)[#v.at(0)],
      text(size: 7.6pt)[#v.at(1)])
  }
})

// Una griglia a spaziatura fissa (mappa ASCII, schema, statblocco
// preformattato) non va mai a capo: una mappa che va a capo è una fila di
// simboli. Se è più larga dello spazio, il corpo scende finché ci sta, non
// sotto i 7 pt; solo se a 7 pt andrebbe comunque a capo scende fino a 5,5
// (meglio piccola che spezzata). Che la griglia stia in colonna o su una pagina A4 lo decide
// l'esportatore (`CELLE_COLONNA`); qui si garantisce solo che non si spezzi.
// `larga`: uno schema che non è una mappa e non entra in colonna nemmeno a
// 7 pt scavalca le due colonne, come una tabella larga.
#let griglia(testo, corpo: 9pt, minimo: 7pt, larga: false, titolo: none) = {
  let dentro = layout(spazio => {
    let fatto(dim) = { show raw: set text(size: dim); raw(testo, block: true) }
    let naturale = measure(fatto(corpo)).width
    let dim = if naturale > spazio.width {
      let giusto = corpo * (spazio.width / naturale) * 0.98
      let pavimento = calc.max(minimo, giusto)
      if naturale * (pavimento / corpo) > spazio.width { calc.max(5.5pt, giusto) } else { pavimento }
    } else { corpo }
    block(breakable: not larga, width: 100%, fatto(dim))
  })
  // R-056: il titolo della griglia viaggia con lei, nello stesso float
  if larga { place(top, float: true, scope: "parent", clearance: 12pt, block(breakable: false, {
    if titolo != none { titolo }
    dentro
  }))
    place.flush()
  }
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
// `presenta`: la riga che nel master precede la tabella. Sta con lei: in colonna
// attaccata alla testata (`attacco`), e dentro il float quando la tabella scavalca.
// `titolo`: il titolo (o i titoli) di una tabella che chiude il capitolo.
// Lasciato nel flusso, un float in cima alla pagina ci finisce sopra: viaggia
// con la tabella, al posto della riga di `sezione` (R-348).
// `controlli_stampa` (DEF-3): una tabella da tre colonne in su che resta in
// colonna lascia un segnaposto `<tab-colonna>` col numero di colonne. Il cancello
// dell'esportatore lo legge e non fa uscire il PDF.
// Il cancello dei titoli soli conta anche un elenco come testo che segue: le
// voci di elenco non sono interrogabili, e lasciano questo segnaposto.
#let segna-elenco(it) = [#metadata("elenco") <testo-lista>] + it
#let in-colonna(n, c) = {
  if n >= 3 [#metadata(n) <tab-colonna>]
  c
}
#let tabella(n, pagina: false, larga: auto, sezione: none, presenta: none, titolo: none, rientro: false, pesi: none, grandi: false, intera: false, testata: true, unite: false, sezione-una-volta: false, ..celle) = {
  // `misurata` è la griglia tutta giustificata: decide se la tabella scavalca.
  // `griglia` è quella che si stampa, con la prima colonna (i nomi, in celle
  // strette) a bandiera, perché la giustificazione ci apriva buchi (R-348).
  // Tutte le celle a bandiera allungavano le tabelle e le facevano salire a
  // tutta pagina (da 1430 a 1445 pagine sui 22 booklet). La sillabazione resta,
  // sennò una parola lunga esce dalla cella.
  let misurata = table(
    columns: if pesi != none { pesi } else if grandi { (auto,) * n } else { n },
    stroke: none,
    inset: (x: 6pt, y: 4.5pt),
    fill: (_, row) => if row == 0 and testata { seppia.lighten(60%) }
                      else if calc.odd(row) { boxLato } else { none },
    // la prima riga è la testata: Typst non la lascia sola in fondo a una
    // colonna e la ripete se la tabella continua (R-345)
    ..if testata { (table.header(repeat: true, ..celle.pos().slice(0, n)),) + celle.pos().slice(n) }
      else { celle.pos() },
  )
  let griglia = {
    show table.cell.where(x: 0): set par(justify: false, linebreaks: "optimized")
    show table.cell.where(x: 0): set text(hyphenate: true)
    // con le colonne pesate la testata stretta non si giustifica
    show table.cell.where(y: 0): it => if pesi == none { it } else {
      set par(justify: false)
      it
    }
    // `unite` (manifest `tabelle_intere`): le righe non si spezzano e una
    // tabella di poche righe sta intera. Non è il predefinito: sui volumi
    // dell'arco 07 portava celle fuori margine.
    set table.cell(breakable: false) if pesi != none or unite
    // riquadro dei numeri di una scheda: valori grandi, etichette piccole
    show table.cell: it => if not grandi { it } else {
      set align(center)
      set par(justify: false)
      set text(size: if it.y == 0 { 8.5pt } else { 16pt })
      it
    }
    misurata
  }
  let corpo = {
    titolo
    if presenta != none { attacco(presenta, tabella: true, rientro: rientro) }
    // colonne pesate (carte dei poteri, schede): 3pt d'aria dalla linguetta del margine
    block(breakable: not (intera or (unite and celle.pos().len() <= 5 * n)), if pesi == none { griglia } else { pad(x: 3pt, griglia) })
  }
  // `<!-- tabella: intera -->`: titolo e tabella in un blocco solo, che passa
  // intero alla colonna o alla pagina dopo
  let corpo = if intera or (unite and celle.pos().len() <= 5 * n) { block(breakable: false, width: 100%, corpo) } else { corpo }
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
    #titolo
    #if sezione != none and titolo == none {
      let riga = [
        #text(font: TITOLI, size: 7.5pt, fill: seppia, tracking: 0.3pt)[#upper(sezione)]
        #v(-4pt)
      ]
      if not sezione-una-volta { riga } else {
        // `controlli_stampa`: la riga non ripete un titolo che sta già sulla
        // stessa pagina, né la riga di un'altra tabella salita lì sopra
        context {
          let qui = here().page()
          let liscio(t) = lower(to-string(t)).replace(regex("[^\\p{L}\\p{N}]"), "")
          let voluto = liscio(sezione)
          let titoli = query(heading).filter(h => h.location().page() == qui and liscio(h.body).ends-with(voluto))
          let prime = query(selector(<sez-riga>).before(here())).filter(m => m.location().page() == qui and m.value == voluto)
          if titoli.len() == 0 and prime.len() == 0 [#metadata(voluto) <sez-riga>#riga]
        }
      }
    }
    #if presenta != none { par(first-line-indent: 0pt, presenta) }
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
      let alta = measure(misurata, width: TABELLA-PAGINA).height
      let stretta = measure(misurata, width: TABELLA-COLONNA).height
      if n >= 4 { if troppo-alta() { su-pagina } else { scavalca } }
      else if alta > TABELLA-FLOAT-MAX { in-colonna(n, corpo) }
      else if stretta > TABELLA-INTERA-IN-COLONNA { scavalca }
      else { in-colonna(n, corpo) }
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
  let intero(tattiche, spezzabile: true, entra: false) = block(
    width: 100%, fill: boxLato, inset: (x: 9pt, y: 8pt), radius: 2pt,
    stroke: (top: 1.4pt + rosso, bottom: 1.4pt + rosso),
    breakable: spezzabile,
  )[
    // Segnaposti invisibili per la misura di stampa (scripts/misura_stampa.py):
    // la pagina del primo e dell'ultimo segnaposto dice se il riquadro si spezza.
    #metadata(to-string(nome)) <sb-inizio>
    // il cancello di stampa (export_booklet_typst.schede_divise)
    #if entra [#metadata(to-string(nome)) <sb-entra>]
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
        // Una scheda che sta in una colonna non si divide, né in una pagina a
        // una colonna né a due (Orog, ARC08-S7, p. 5-6). La scheda larga e
        // quella più alta di una colonna si spezzano.
        let spezza = larga or measure(intero(tattiche, spezzabile: false), width: larghezza).height >= colonna * 0.92
        let corpo = intero(tattiche, spezzabile: spezza, entra: not spezza)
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
        intero(tattiche, spezzabile: alto >= colonna * 0.92, entra: alto < colonna * 0.92)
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
          intero(tattiche, spezzabile: false, entra: true)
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
            // Una scheda che sta in una colonna non si divide mai: titolo e
            // corpo in colonne diverse (Grimjaw, ARC08-S7, p. 6-7) era il
            // difetto. Solo quella più alta di una colonna si spezza.
            intero(tattiche, spezzabile: alto >= colonna * 0.92, entra: alto < colonna * 0.92)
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
           crediti: none, indice-profondita: 4, indice: true,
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
  show list: segna-elenco
  show enum: segna-elenco
  let a5 = formato == "a5"
  let fondo = if carta == "bianca" { white } else { avorio }
  set document(title: titolo)
  // Col fregio (fregio=destra|entrambe) la testatina non c'è più e il margine
  // alto scende a 1,9 cm (ADR-0184). Vale su OGNI pagina, destra e sinistra,
  // così la gabbia non cambia da una pagina all'altra. Non si scende sotto:
  // con 1,3-1,6 cm, e 1,8 sul booklet della notte, l'impaginazione dei rimandi
  // «p. N» non converge (misura_stampa); 1,7 converge sul volume ma non sulla
  // notte; 1,9 converge su tutti e due.
  // L'A5 non ha il fregio: il margine esterno è 1,1 cm e la linguetta, a 5 mm
  // dal bordo, ci sporgerebbe nel testo.
  let con-fregio = not a5 and VARIANTE.fregio in ("destra", "entrambe", "lunga") + _PIEDE
  let lungo = VARIANTE.fregio == "lunga" or VARIANTE.fregio in _PIEDE
  set page(
    paper: if a5 { "a5" } else { "a4" },
    // Margini SPECULARI: rilegato o pinzato, il margine interno finisce nella
    // piega. `inside`/`outside` è ciò che distingue un libro da una risma.
    margin: if VARIANTE.prova == "margini" { (inside: 0.45cm, outside: 0.4cm, top: 1.1cm, bottom: 0.9cm) }
            else if VARIANTE.margini == "ampi" and not a5 { (inside: 2.4cm, outside: 1.9cm, top: 2.4cm, bottom: 2.3cm) }
            else if a5 { (inside: 1.5cm, outside: 1.1cm, top: 1.5cm, bottom: 1.4cm) }
            else { (inside: 2.0cm, outside: 1.5cm, top: if con-fregio { 1.9cm } else { 2.1cm }, bottom: 2.0cm) },
    binding: left,
    fill: fondo,
    header: if con-fregio { none } else { context {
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
    } },
    // il nastro in basso sta 10 pt più su del numero centrato di prima: validate_corredo
    // esige 30 pt dal bordo del foglio, e il badge con il suo respiro ne lasciava 29
    footer-descent: if con-fregio and lungo { 18% } else { 30% },
    // La prima pagina (copertina o frontespizio, sempre una destra) non ha
    // piè né numero (R-348, eccezione di ADR-0197).
    footer: if con-fregio and lungo { nastro-lunga(titolo: titolo) } else { context {
      if here().page() == 1 { return }
      set text(size: 9pt, fill: seppia)
      align(center)[#text(size: 7pt)[⬦]~#counter(page).display()~#text(size: 7pt)[⬦]]
    } },
    // Il fregio del margine esterno: vedi `fregio-margine`. Sta nel margine,
    // fuori dall'area del testo: non toglie una riga.
    foreground: if a5 { none } else { fregio-margine(titolo: titolo, capitolo: capitolo) },
  )
  set text(font: SERIF, size: if VARIANTE.corpo != "base" and not a5 { eval(VARIANTE.corpo) } else if a5 { 9.6pt } else { 10.8pt },
           fill: inchiostro, lang: "it")
  set par(justify: VARIANTE.bandiera != "si", leading: eval(VARIANTE.interlinea), first-line-indent: 1.1em)
  set par(first-line-indent: 0pt, spacing: 0.9em) if VARIANTE.rientro == "no"

  // Il § nei TITOLI diventa un numero dentro un medaglione — la stessa cornice
  // circolare dei fregi di capitolo, così il libro ha un segno solo invece di
  // due. Nei RIMANDI dentro il testo il § resta piatto: serve a ritrovare la
  // sezione («vedi §4»), e sostituirlo lì romperebbe i riferimenti.
  // un numero lungo («0-bis», «0-ter») nel cerchio va a capo e non si legge:
  // il medaglione si allarga a pastiglia e il numero resta su una riga
  let medaglione(n) = box(baseline: 16%, {
    let cifra = box(text(font: TITOLI, size: 0.66em, fill: seppia, weight: 600)[#n])
    if n.len() <= 2 {
      circle(radius: 0.52em, stroke: 0.7pt + seppia, fill: none, align(center + horizon, cifra))
    } else {
      box(height: 1.04em, radius: 0.52em, inset: (x: 0.22em), stroke: 0.7pt + seppia,
          align(horizon, cifra))
    }
  })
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
  // Un titolo in fondo alla colonna, col suo testo nella colonna dopo, è il
  // difetto che si nota per primo sfogliando. La regola sopra ridisegna il
  // titolo come testo e così perde il suo blocco: glielo si ridà, `sticky`
  // (nodo R-350, misure lì). Il titolo e il paragrafo che lo segue
  // perdono con questo il rientro di prima riga che ereditavano.
  let fuori = it => it.at("label", default: none) == <fuori-flusso>
  show heading: it => if fuori(it) { it } else { block(above: 1.1em, below: 0.65em, sticky: true, it) }
  // «ariosi» (fascicolo cieco di R-169): più aria sopra e sotto il titolo. Il
  // titolo è ridisegnato come testo, e il `set block` non lo raggiunge
  // (misurato: stessa posizione con e senza): serve un blocco suo.
  show heading: it => if VARIANTE.titoli == "ariosi" and not fuori(it) {
    block(above: 1.9em, below: 0.9em, sticky: true, it)
  } else { it }
  show strong: set text(fill: rgb("#4a2c12"), weight: 600)
  show raw: set text(font: MONO, size: 9pt)
  // Simboli disegnati al posto delle emoji (R-348): l'elenco sta in simboli.json.
  show regex("(" + SIMBOLI.disegnati.map(d => d.at(0)).join("|") + ")\u{FE0F}?"): it => {
    let d = SIMBOLI.disegnati.find(d => it.text.starts-with(d.at(0)))
    box(baseline: 0.18em, image("stemmi/" + d.at(1), height: 1.05em, alt: d.at(2)))
  }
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

  // Frontespizio. È una pagina sola (R-348): una copertina alta si
  // rimpicciolisce, o striscione e riga di dati passano sul verso.
  let testata = {
    v(if copertina == none { 3.2cm } else { 1.4cm })
    text(font: TITOLI, size: 11pt, fill: seppia, tracking: 3pt)[#brand]
    v(0.6cm)
    line(length: 45%, stroke: 0.6pt + seppia)
    v(0.5cm)
    text(font: TITOLI, size: 27pt, weight: 600, fill: rosso)[#titolo]
    v(0.25cm)
    text(size: 11.5pt, style: "italic", fill: seppia)[#sottotitolo]
    v(0.5cm)
    line(length: 45%, stroke: 0.6pt + seppia)
  }
  let coda = {
    v(0.8cm)
    text(font: TITOLI, size: 8.5pt, fill: seppia, tracking: 1.5pt)[#banner]
    if meta != "" [
      #v(0.35cm)
      #text(size: 8.5pt, style: "italic", fill: seppia)[#meta]
    ]
  }
  align(center)[
    #testata
    #if copertina != none [
      #v(0.7cm)
      #layout(spazio => {
        let larga = image(copertina, width: 11cm, alt: titolo)
        let intorno = measure(block(width: spazio.width, testata + coda)).height
        // 1,5 cm: lo stacco sopra l'immagine più gli spazi fra i blocchi
        let libera = spazio.height - intorno - 1.5cm
        block(clip: true, radius: 2pt, stroke: 0.7pt + seppia,
          if measure(larga).height <= libera { larga } else { image(copertina, height: libera, alt: titolo) })
      })
    ]
    #coda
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

  // Indice cliccabile (e segnalibri PDF dagli heading). Un volume di una
  // scena sola non ne ha bisogno: il manifest dice `indice: false` (il DEF
  // intero lo tiene). I segnalibri restano in ogni caso.
  if indice {
    align(center)[#text(font: TITOLI, size: 13pt, fill: rosso)[Indice]]
    v(0.4cm)
    outline(title: none, depth: indice-profondita, indent: 1em)
    pagebreak()
  }

  set page(columns: if a5 { 1 } else { 2 })
  corpo
}
