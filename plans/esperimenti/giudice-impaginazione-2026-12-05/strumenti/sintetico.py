import typst, random, json, sys, collections, warnings, os
warnings.filterwarnings("ignore")
import pymupdf
def build(seed, costs0, out, npar=140):
    rnd = random.Random(seed)
    pars = []
    for i in range(npar):
        nw = rnd.choice([14,18,22,30,36,44,52,60,75,90])
        pars.append(" ".join(f"p{i}w{k}" + "x"*rnd.randint(0,5) for k in range(nw)))
    costs = "#set text(costs: (widow: 0%, orphan: 0%))\n" if costs0 else ""
    doc = f'''#set page(paper: "a4", margin: (x: 43pt, top: 60pt, bottom: 55pt),
  background: place(top + left, dx: 43pt, dy: 42pt, line(length: 509.3pt, stroke: 0.4pt)))
#set text(font: "Libertinus Serif", size: 10.2pt, hyphenate: false)
#set par(justify: true, first-line-indent: 11pt, leading: 0.55em, spacing: 0.55em)
{costs}
#show: columns.with(2, gutter: 17pt)
''' + "\n\n".join(pars)
    typst.compile(doc.encode(), output=out)
    return pars
if __name__ == "__main__":
    for costs0 in (False, True):
        for seed in range(4):
            build(seed, costs0, f"sint/s{seed}-{'zero' if costs0 else 'def'}.pdf")
