# ADR-0179 — Le decisioni che si rifanno a uno standard citano la fonte letta

**Stato**: accettata (2026-12-09)
**Data**: 2026-12-09
**Decisione-fonte**: Jfs, messaggio del 2026-12-09 15:10 UTC nel thread «Riorganizzare il README sugli standard enterprise»: le decisioni che si rifanno a uno standard devono avere nella documentazione le fonti verificate.
**Rapporti**: estende la regola dello standard di fatto del 2026-11-08 (parti da ciò che la comunità usa) e ADR-0123 (Diátaxis). Nodo R-082.

## Contesto

ADR-0123 scrive che Diátaxis lo adottano Canonical, Cloudflare e NumPy. Quella frase si regge su un elenco di nomi, senza un indirizzo e senza la data in cui qualcuno l'ha letto. Per i README il 2026-12-09 l'audit ha trovato lo stesso schema: «come fanno i progetti grandi» è facile da dire a memoria e difficile da ricontrollare.

## Decisione

Un ADR, una guida o un piano che motiva una scelta con uno standard, una pratica di comunità o il comportamento di un progetto di riferimento riporta:

1. l'indirizzo della pagina o del file letto;
2. la data della lettura;
3. che cosa se ne è ricavato, in una riga, con la citazione fra virgolette quando il testo conta;
4. ciò che non è stato letto, se serve a capire il limite.

Un numero misurato su un progetto esterno (righe, badge, file) dice anche come è stato contato. Dove la fonte non si apre, la scelta lo dice e non finge di averla letta.

La regola vale per i thread, per il coordinatore e per le scelte già scritte quando le si rivede. Il primo esempio è `docs/audit/AUDIT-README-STANDARD.md`.

## Alternative considerate

| Opzione | A favore | Contro |
|---|---|---|
| **Fonte letta, indirizzo e data nel documento** (scelta) | si ricontrolla senza chiedere a chi ha scritto | ogni ADR sullo standard costa una lettura in più |
| Fonte solo nella chat del thread | nessun peso sul repo | la chat si perde, la memoria storica non la tiene intera |
| Un registro unico delle fonti | un posto solo | un registro nuovo da mantenere; resta da misurare se serve |

## Le conseguenze

Quello che si paga: le scelte già prese, come ADR-0123, restano senza data di lettura finché qualcuno non le rilegge; nessun cancello controlla la regola, che oggi si fa rispettare in revisione. Se si vuole un cancello, va prima registrata la norma in `skills/REGISTRO-NORME-EDITORIALI.md` con chi la misura (regola G3), e non è parte di questa PR.
