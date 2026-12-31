# R-307: `skills-ref validate` accanto a `validate_skills.py`

Generato da `confronto_skills_ref.py --scrivi` con skills-ref 0.1.1. Non si
modifica a mano. Specifica: agentskills.io/specification, letta il 2026-12-22.

«Nostro» è `check_skills`, la parte di `validate_skills.py` che legge le skill: il
frontmatter passa dallo schema di `scripts/schemas/skill_frontmatter.schema.json` con
`jsonschema`. Gli altri controlli dello script non entrano nel confronto.

Blocca (exit 1): frontmatter assente o illeggibile, alias YAML, chiave ripetuta,
`name` diverso dalla cartella, `description` assente, non testuale, vuota o oltre
1024 caratteri. Avvisa (exit 0): il resto dello schema e le chiavi di `metadata`,
finché `jsonschema` è nel canale testing (ADR-0099).

## Sulle skill del repo

Skill esaminate: 18. Bloccate da `check_skills`: 0.
Con solo avvisi dello schema: 0.
Bocciate da skills-ref: 0.

## Sulle sonde

I due validatori danno esiti diversi su 8 sonde su 31.

| Sonda | Che cosa prova | Specifica | Nostro | skills-ref | Primo motivo di skills-ref |
|---|---|---|---|---|---|
| minima | solo `name` e `description` | valida | valida | valida |  |
| campi-facoltativi | tutti i campi facoltativi | valida | valida | valida |  |
| **campo-sconosciuto** | un campo che la specifica non elenca | non lo dice | valida | non valida | Unexpected fields in frontmatter: versione. Only ['allowed-tools', 'compatibility', 'de... |
| nome-maiuscolo | `name` solo minuscole | non valida | non valida (avvisa) | non valida | Skill name 'Nome-Maiuscolo' must be lowercase |
| nome-trattino-iniziale | `name` non inizia con un trattino | non valida | non valida (avvisa) | non valida | Skill name cannot start or end with a hyphen |
| nome-doppio-trattino | `name` senza `--` | non valida | non valida (avvisa) | non valida | Skill name cannot contain consecutive hyphens |
| nome-sottolineato | `name` solo lettere, numeri, trattini | non valida | non valida (avvisa) | non valida | Skill name 'con_sottolineato' contains invalid characters. Only letters, digits, and hy... |
| **nome-accentato** | lettera accentata (la specifica dice `unicode` e `a-z`) | non lo dice | non valida (avvisa) | valida |  |
| nome-trattino-finale | `name` non finisce con un trattino | non valida | non valida (avvisa) | non valida | Skill name cannot start or end with a hyphen |
| nome-64 | `name` di 64 caratteri | valida | valida | valida |  |
| nome-65 | `name` al massimo 64 caratteri | non valida | non valida (avvisa) | non valida | Skill name 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa' exceeds ... |
| nome-diverso | `name` uguale alla cartella | non valida | non valida (blocca) | non valida | Directory name 'altra-cartella' must match skill name 'nome-diverso' |
| nome-mancante | `name` obbligatorio | non valida | non valida (blocca) | non valida | Missing required field in frontmatter: name |
| descrizione-mancante | `description` obbligatoria | non valida | non valida (blocca) | non valida | Missing required field in frontmatter: description |
| descrizione-vuota | `description` non vuota | non valida | non valida (blocca) | non valida | Field 'description' must be a non-empty string |
| descrizione-oltre-1024 | `description` al massimo 1024 caratteri | non valida | non valida (blocca) | non valida | Description exceeds 1024 character limit (1025 chars) |
| descrizione-1024 | `description` di 1024 caratteri | valida | valida | valida |  |
| descrizione-elenco | `description` è una stringa | non valida | non valida (avvisa) | non valida | Field 'description' must be a non-empty string |
| compatibilita-500 | `compatibility` di 500 caratteri | valida | valida | valida |  |
| **compatibilita-vuota** | `compatibility` ha almeno 1 carattere | non valida | non valida (avvisa) | valida |  |
| compatibilita-oltre-500 | `compatibility` al massimo 500 caratteri | non valida | non valida (avvisa) | non valida | Compatibility exceeds 500 character limit (501 chars) |
| compatibilita-elenco | `compatibility` è una stringa | non valida | non valida (avvisa) | non valida | Field 'compatibility' must be a string |
| **metadata-stringa** | `metadata` è una mappa | non valida | non valida (avvisa) | valida |  |
| **metadata-elenco** | `metadata` è una mappa, non un elenco | non valida | non valida (avvisa) | valida |  |
| **metadata-annidata** | `metadata` ha valori stringa | non valida | non valida (avvisa) | valida |  |
| **metadata-in-linea** | `metadata` scritta in linea (`{a: b}`) | valida | valida | non valida | Invalid YAML in frontmatter: While scanning |
| strumenti-in-linea | `allowed-tools` è una stringa, non un elenco | non valida | non valida (avvisa) | non valida | Invalid YAML in frontmatter: While scanning |
| **strumenti-elenco** | `allowed-tools` è una stringa (elenco a righe) | non valida | non valida (avvisa) | valida |  |
| chiave-doppia | chiave ripetuta (YAML la vieta) | non lo dice | non valida (blocca) | non valida | Invalid YAML in frontmatter: While parsing |
| senza-frontmatter | il frontmatter è obbligatorio | non valida | non valida (blocca) | non valida | SKILL.md must start with YAML frontmatter (---) |
| frontmatter-aperto | il frontmatter si chiude con `---` | non valida | non valida (blocca) | non valida | SKILL.md frontmatter not properly closed with --- |

## Contro la specifica

- Non valide per la specifica e accettate dal nostro: nessuna.
- Non valide per la specifica che il nostro blocca (7): `nome-diverso`, `nome-mancante`, `descrizione-mancante`, `descrizione-vuota`, `descrizione-oltre-1024`, `senza-frontmatter`, `frontmatter-aperto`.
- Non valide per la specifica per cui il nostro avvisa soltanto (15): `nome-maiuscolo`, `nome-trattino-iniziale`, `nome-doppio-trattino`, `nome-sottolineato`, `nome-trattino-finale`, `nome-65`, `descrizione-elenco`, `compatibilita-vuota`, `compatibilita-oltre-500`, `compatibilita-elenco`, `metadata-stringa`, `metadata-elenco`, `metadata-annidata`, `strumenti-in-linea`, `strumenti-elenco`.
- Non valide per la specifica e accettate da skills-ref: `compatibilita-vuota`, `metadata-stringa`, `metadata-elenco`, `metadata-annidata`, `strumenti-elenco`.
- Valide per la specifica e bocciate dal nostro: nessuna.
- Valide per la specifica e bocciate da skills-ref: `metadata-in-linea`.

La colonna «Specifica» è un giudizio scritto a mano nelle sonde, sonda per sonda.

## Che cosa resta fuori dal confronto

- `validate_skills.py` controlla anche i link relativi, i dati YAML, l'instradamento
  in `AGENTS.md` e gli strati, le regole e le schede delle skill. skills-ref no.
- La specifica ammette qualunque cartella oltre a `scripts/`, `references/` e
  `assets/`, e nessuno dei due le controlla.
- Le sonde sono casi scelti sul frontmatter: un vincolo senza sonda, o un'altra
  forma di YAML, può comportarsi diversamente.
