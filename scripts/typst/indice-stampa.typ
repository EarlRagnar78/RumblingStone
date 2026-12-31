// L'indice dei booklet e le pagine dei rimandi (R-336).
//
// Le voci e le ancore le sceglie `scripts/dmcore/indice_stampa.py`; qui si fa
// solo ciò che sa Typst, cioè a quale pagina cade ciascuna. Sta fuori dal tema
// perché il tema resti com'è: l'esportatore lo aggancia con `#show outline`.

// Un'ancora sta subito prima del suo titolo, e la pagina è quella del titolo:
// un titolo `sticky` può passare alla colonna o alla pagina dopo.
#let rs-dove(id) = {
  let segno = query(label(id)).first().location()
  let dopo = query(selector(heading).after(segno))
  if dopo.len() > 0 { dopo.first().location() } else { segno }
}

#let rs-numeri(ids) = {
  let pagine = ()
  for id in ids {
    let l = rs-dove(id)
    let n = counter(page).at(l).first()
    if pagine.all(p => p.at(0) != n) { pagine.push((n, l)) }
  }
  pagine.map(p => (p.at(0), link(p.at(1))[#p.at(0)]))
}

#let rs-elenco(voci) = if voci.len() < 2 { voci.join() } else {
  [#voci.slice(0, -1).join(", ") e #voci.last()]
}

// «pagina 34» · «pagine 22 e 43»
#let rs-pag(ids) = context {
  let p = rs-numeri(ids)
  [#if p.len() > 1 [pagine] else [pagina]~#rs-elenco(p.map(x => x.at(1)))]
}

// «p. 34» · «pp. 22 e 43»: dentro le tabelle, la forma breve di ADR-0144
#let rs-p(ids) = context {
  let p = rs-numeri(ids)
  [#if p.len() > 1 [pp.] else [p.]~#rs-elenco(p.map(x => x.at(1)))]
}

// Solo il numero, per la cella di una tabella con la colonna «Pag.»
#let rs-num(ids) = context rs-elenco(rs-numeri(ids).map(x => x.at(1)))

#let rs-riga(livello, titolo, dove) = {
  let capo = livello == 1
  block(above: if capo { 0.95em } else { 0.45em }, below: 0pt,
    sticky: capo, breakable: false, inset: (left: if capo { 0pt } else { 1.3em }),
    link(dove)[
      #set text(weight: if capo { 700 } else { 400 })
      #titolo
      #box(width: 1fr, inset: (x: 0.3em), repeat(gap: 0.25em)[.])
      #counter(page).at(dove).first()
    ])
}

#let rs-gruppo(titolo) = block(above: 0.95em, below: 0pt, sticky: true, text(weight: 700)[#titolo])

#let rs-indice(creature: true) = context {
  set par(first-line-indent: 0pt, justify: false)
  // dopo l'ultima voce può non esserci un titolo (l'indice analitico)
  let dopo(m) = {
    let h = query(selector(heading).after(m.location()))
    if h.len() > 0 { h.first().location() } else { m.location() }
  }
  let voci = query(<rs-voce>)
  // l'appendice delle creature la compone il tema: si legge da lì
  let schede = query(<sb-app>)
  let inizio = query(<sb-app-inizio>)
  let creature-qui = if inizio.len() > 0 { inizio.first().location() } else { none }
  let stampa-creature() = {
    let capo = query(selector(heading.where(level: 1)).before(creature-qui)).last()
    rs-riga(1, [Appendice: le creature], capo.location())
    if creature {
      for s in schede {
        let intero = s.value.split("|").first()
        // in indice il nome senza la nota fra parentesi
        let nome = intero.replace(regex(" \\([^)]*\\)"), "")
        rs-riga(2, nome, s.location())
      }
    }
  }
  let fatte = creature-qui == none
  for m in voci.filter(m => m.value.g in ("capitolo", "voce")) {
    if not fatte and m.location().page() > creature-qui.page() {
      stampa-creature()
      fatte = true
    }
    rs-riga(if m.value.g == "capitolo" { 1 } else { 2 }, m.value.t, dopo(m))
  }
  if not fatte { stampa-creature() }
  for (g, titolo) in (("mappa", "Mappe"), ("lettera", "Lettere ai giocatori")) {
    let del-gruppo = voci.filter(m => m.value.g == g)
    if del-gruppo.len() > 0 {
      rs-gruppo(titolo)
      for m in del-gruppo { rs-riga(2, m.value.t, dopo(m)) }
    }
  }
}
