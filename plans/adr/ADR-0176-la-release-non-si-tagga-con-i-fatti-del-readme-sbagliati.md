# ADR-0176 — Il rilascio non si tagga con i fatti del README sbagliati

**Stato**: proposta (2026-12-06)
**Data**: 2026-12-06
**Decisione-fonte**: Jfs, 6/12 05:31: «il README è ancora vecchio e non c'era un trigger»; coordinatore, 6/12.
**Rapporti**: nodo R-182 di [ADR-0161](ADR-0161-il-lavoro-rimasto-ha-un-registro-con-caselle-e-una-misura.md); estende [ADR-0173](ADR-0173-il-readme-cita-ogni-cartella-di-primo-livello-e-ogni-modulo-autonomo.md) e [ADR-0153](ADR-0153-la-documentazione-segue-la-struttura.md); chiude la parte di R-080 che si può contare.

## Contesto

La 1.1.0 (tag `cedbb979`, 5/12) è uscita con il README di prima. Dentro c'erano
«Pathfinder 1e per due moduli», «164 ADR», «ventinove diagrammi» (erano
trenta), un solo modulo autonomo su quattro e nessuna riga per `10-stand-alone/`,
`converters/` e `asset-esterni/`. R-174 e ADR-0173 l'hanno corretto su `main`
dopo il tag. Il passo «revisione della documentazione» (R-080) non era stato
fatto, e nessun controllo copriva diagrammi e skill; `--readme-adr` c'era già e
copriva solo gli ADR.

Lo standard di fatto è la documentazione come codice: un fatto che si può
contare si controlla in CI, e una lista di controllo di rilascio copre il resto
(Keep a Changelog per le note, già in uso).

## Decisione

1. `validate_docs.py --readme-fatti` confronta con il disco il numero di
   diagrammi che README e `docs/INDEX.md` dichiarano (blocchi mermaid di
   `docs/explanation/ARCHITETTURA.md`) e il numero di skill del README (le
   cartelle di `skills/` con un `SKILL.md`), scritti in cifre o in lettere da 1
   a 99. Gira nel controllo predefinito e in `--sorgenti`, quindi in CI e,
   perché `release.yml` riesegue `ci.yml` sul commit da taggare, nella verifica
   del rilascio.
2. `docs/how-to/RILASCIO.md` ha il passo «revisione della documentazione» prima
   del tag: `--readme-adr`, `--readme-fatti`, `documentazione_allineata.py
   --debito --check`, e la lettura a mano di README, `docs/INDEX.md`, diagrammi,
   roadmap e milestone, con la misura prima e dopo nella voce MS del rilascio.
3. Nessuno strumento nuovo: il rilevatore sta dove stava quello degli ADR.

Alternative scartate: un workflow a parte che ferma il tag (la CI già lo fa);
un controllo sulle frasi del README (nessun contatore le legge).

## Le conseguenze

Misura del 6/12: sul README del tag v1.1.0, messo in una radice finta,
`--readme-fatti` dà 1 problema («dice 29 diagrammi, il disco ne ha 30», riga
83); su `main` ne dà 0.

Quello che si paga: ogni diagramma o skill aggiunti chiedono di aggiornare il
numero nel README nella stessa PR. Il limite resta dichiarato: il controllo
vede i numeri, non le descrizioni. Una tabella di cartelle invecchiata, un
modulo descritto male o una roadmap ferma si accorgono solo a chi legge il
README prima del tag; per questo il passo a mano resta nella guida.
