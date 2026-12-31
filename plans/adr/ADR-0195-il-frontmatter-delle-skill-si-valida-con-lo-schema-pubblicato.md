# ADR-0195 · Il frontmatter delle skill si valida con lo schema pubblicato

**Stato**: accettata (2026-12-22: Jfs ha letto l'ADR e `skills-ref.md` e ha approvato, «ok letti approvata»)
**Data**: 2026-12-22
**Decisione-fonte**: richiesta di Jfs di usare lo standard della community al posto di regole nostre scritte a mano.
**Rapporti**: applica [ADR-0192](ADR-0192-dove-esiste-uno-standard-maturo-si-adotta-e-il-nostro-resta-solo-se-la-misura-lo-boccia.md); tocca il canale di `jsonschema` ([ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md)). Nodo: R-307.

## Contesto

Il controllo a mano del frontmatter in `scripts/validate_skills.py` accettava 15 sonde non valide per la specifica Agent Skills. Nel primo giro del secondo lotto i vincoli erano stati scritti a mano nel nostro script; Jfs ha chiesto di usare lo standard della community.

## La misura

31 sonde del frontmatter; le 3 su cui la specifica non dice niente non contano. Versioni e comando in [`LEGGIMI.md`](../esperimenti/standard-vs-custom-2026-12-21/LEGGIMI.md).

| Controllo | Non validi accettati | Validi rifiutati |
|---|---|---|
| il nostro, prima | 15 | 0 |
| regole scritte a mano | 0 | 0 |
| `skills-ref` 0.1.1 | 5 | 1 |
| `skill-validator` v1.8.0, sola categoria Frontmatter | 3 | 0 |
| schema della PR #169, con la sola lettura YAML | 1 | 0 |
| `skills-ref` e schema | 0 | 1 |
| `skill-validator` e schema | 0 | 0 |
| schema e controllo `name` = cartella (la scelta) | 0, di cui 15 solo avvisati | 0 |

Con la scelta, delle 22 sonde non valide 7 danno un errore (le bloccava già
`main`) e 15 solo un avviso: sono le 15 che `main` accettava, e finché dura il
testing di `jsonschema` non fanno rosso.

Sulle 18 skill `skill-validator` dà 46 errori, tutti di categoria Structure (link che escono dalla cartella della skill, che da noi è una convenzione), e nessuno di Frontmatter.

## La decisione

Il frontmatter si confronta con lo schema pubblicato, applicato da `jsonschema`, che il repo usa già: nessuna dipendenza nuova. Lo schema sta in `scripts/schemas/skill_frontmatter.schema.json`, copiato byte per byte e non modificato a mano.

Il coordinatore, non Jfs, ha deciso di rispettare
[ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md): fino alla
promozione di `jsonschema` la verifica a schema è un avviso
(`WARN … schema (avviso): …`), visibile nel log della CI e non bloccante. Senza
`jsonschema` lo script dà un avviso e non esce 2.

Fanno uscire 1:

- i controlli bloccanti che `main` aveva: frontmatter presente e leggibile,
  `name` uguale alla cartella, `description` presente, non vuota (nemmeno di
  soli spazi) e al massimo 1024 caratteri;
- la chiave ripetuta: la specifica tace, YAML la vieta e PyYAML non la segnala.
  `yamllint` la troverebbe, ma è GPL-3.0 e sarebbe una dipendenza in più;
- un alias YAML, rifiutato nel loader: alias ripetuti a strati esaurivano la
  memoria;
- un file `.md` che non si legge (non UTF-8, una cartella, un link rotto), con
  un errore che nomina il file al posto del traceback.

Un campo che la specifica non elenca è un avviso: scelta del coordinatore, non
di Jfs.

Il binario Go di `skill-validator` è scartato: [ADR-0116](ADR-0116-typst-si-installa-da-pypi.md) ha tolto il gestore dei binari scaricati, e qui sarebbe servito a coprire un controllo di una riga.

Una revisione separata, con casi fuori dalle sonde, ne ha trovati due che
sbagliavano l'esito, ora corretti con un test ciascuno: i delimitatori `---`
erano cercati anche dentro i valori (difetto precedente a questo lotto), e le
chiavi non testuali in `metadata` passavano (lo schema controlla solo i valori,
quindi il controllo delle chiavi è nostro e avvisa come quelli dello schema).

## Le conseguenze

- Un nome con lettere accentate e un numero, un vero/falso o una data in
  `metadata` ora si vedono, come avvisi.
- Una skill che passava su `main` esce 1 solo per una chiave ripetuta o un alias
  YAML.

Quello che si paga:

- Fino alla promozione i 15 casi non bloccano: li vede chi legge il log.
- La parte su `description` ripete lo schema, e resta finché lo schema avvisa
  soltanto.
- Lo schema viene da una PR [aperta e non unita](https://github.com/agentskills/agentskills/pull/169) (sha256 `8f3d7da6389111dd35c161f285f237be0477a9b77479e86c1424f4421bbe28d0`). Se cambia, si ricopia a mano e si aggiorna l'impronta nel test.

## La copia dello schema

`scripts/schemas/skill_frontmatter.fonte.json` fissa la fonte: PR #169 di
`agentskills/agentskills`, commit `ab149fa9` del 2026-03-18, licenza Apache-2.0,
copiata il 2026-12-22. La CI non scarica niente. `python3 scripts/validate_skills.py
--controlla-fonte` confronta la copia con la PR, con un eventuale schema su `main`
e con il testo della specifica, e avvisa se qualcosa è cambiato; va lanciato a
mano o nel giro del lunedì. **Limite:** finché nessuno lo lancia, un cambio a
monte non si vede, e lo schema di una PR non unita può non diventare mai quello
ufficiale.

## Il canale di jsonschema

Sul blocco dei 15 casi Jfs ha chiesto il parere del thread, che ha consigliato
di aspettare il 2027-01-04 senza fare eccezioni ad ADR-0099; la card è stata
chiusa su «Aspetta il 4 gennaio» dicendolo a Jfs, salvo suo contrordine.

`jsonschema` è entrato in testing il 2026-12-21 (#1020). ADR-0099 lo fa salire a
stable quando sono veri tutti e quattro i criteri:

- almeno 14 giorni e 10 run della CI su `main` in testing;
- zero falsi allarmi non spiegati in quei run;
- nessuna misura della piattaforma peggiorata oltre la soglia (tempo del job
  principale non più di +5%, nessun test in meno, nessun passo verde che diventa
  rosso);
- l'ok del DM.

La data più vicina è il **2027-01-04**. Quel giorno, se i criteri valgono, la
verifica a schema diventa bloccante e si toglie la parte doppia: il blocco su
`description` che ripete lo schema (presente, al massimo 1024) e simili. Restano
i controlli che lo schema non copre.

**Scarto da ADR-0099, non cambiato qui:** `tools_manifest.py --check` è già
bloccante e dipende da `jsonschema` in testing.
