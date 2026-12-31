Cartella dei risultati dei nodi R-301…R-310 (misure prima e dopo). Vuota finché un nodo non parte: il censimento
sta in `docs/audit/standard-vs-custom-2026-12-21.md`.

R-307 (unstable): `confronto_skills_ref.py` fa girare `skills-ref` 0.1.1 accanto a
`validate_skills.py` e scrive [`skills-ref.md`](skills-ref.md). La libreria si installa a
mano (`pip install skills-ref==0.1.1`); senza, lo script esce 3.

Il frontmatter ora si confronta con lo schema pubblicato
([ADR-0195](../../adr/ADR-0195-il-frontmatter-delle-skill-si-valida-con-lo-schema-pubblicato.md)).
Misure del 22/12 su 31 sonde; le 3 su cui la specifica non dice niente non contano.

| Controllo | Non validi accettati | Validi rifiutati |
|---|---|---|
| il nostro, prima | 15 | 0 |
| regole scritte a mano | 0 | 0 |
| `skills-ref` 0.1.1 | 5 | 1 |
| `skill-validator` v1.8.0 (MIT, Go), sola categoria Frontmatter | 3 | 0 |
| schema della PR #169, con la sola lettura YAML (manca `name` = cartella) | 1 | 0 |
| `skills-ref` e schema | 0 | 1 |
| `skill-validator` e schema | 0 | 0 |
| schema e controllo `name` = cartella (la scelta) | 0, di cui 15 solo avvisati | 0 |

Nella scelta le violazioni dello schema sono avvisi finché `jsonschema` è in testing: delle 22
sonde non valide 7 fanno uscire 1 (le bloccava già `main`) e 15 solo avvisano.

Le 18 skill restano a 0 errori e 0 avvisi con la scelta; `skill-validator` ne dà 46, tutti di categoria
Structure (link che escono dalla cartella della skill), nessuno di Frontmatter. Le sonde
sono test fissi in `scripts/tests/test_validate_skills_spec.py`.

`skill-validator` non sta nel repo. Si rifà così, contando i soli risultati con
`category` uguale a `Frontmatter` e `level` uguale a `error`:

```bash
go install github.com/agent-ecosystem/skill-validator/cmd/skill-validator@v1.8.0
skill-validator validate structure -o json <cartella>
```
