<!-- Modello delle PR (R-158; prima versione D7 di plans/PIANO-RECUPERO-DECISIONI-E-REVISIONI-INCOMPIUTE-2026-10.md).
     In testa il riassunto per una persona che non leggerà il diff: le cinque sezioni sotto, scritte in parole
     chiare (standard di fatto: il modello delle PR di GitHub e Google eng-practices, «Writing good CL descriptions»).
     Sotto la riga «---» le righe tecniche e la lista di controllo del repo.
     Il controllo «Il corpo ha il riassunto» (piano.yml, canale testing) segnala una sezione mancante o vuota:
     un commento come questo non conta come testo. -->

## Cosa fa

<!-- Una o due frasi: che cosa cambia per chi usa il repo o gioca. Se aiuta, «Prima: … Dopo: …». -->

## Perché

<!-- Il problema o la richiesta che la motiva (messaggio, issue, ADR, misura) e perché questa soluzione
     invece di un'altra. Le scelte che il diff non spiega da solo. -->

## Parte del progetto

<!-- Dove lavora: motore del DM, CI e script, piano, arco o modulo, Bestiario, documentazione, stampa.
     Chi se ne accorge: il DM, i giocatori, chi lavora sul repo. -->

## Come si verifica

<!-- I comandi e la misura prima e dopo. Un controllo che non è girato si scrive «non eseguito», mai «passato». -->

## Rischi e limiti

<!-- Cosa può rompersi, cosa resta fuori, cosa è dedotto invece di misurato, come si torna indietro
     (basta il revert, o servono file generati, stato di gruppo, una PR che dipende da questa?). -->

---

Nodo: R-nnn
Chiude: no
MS: MS-NNNN
<!-- Nodo: il punto del piano (plans/PIANO-RIPRESA-ORCHESTRATA.md) che la PR fa avanzare. Lavoro non ancora nel
     piano: «Nodo: nuovo» e aggiungi il punto. Nessun nodo: «Nodo: nessuno (motivo)».
     Chiude: «sì» se il merge chiude il nodo (parte il Visto), altrimenti «no».
     MS: la voce di plans/MEMORIA-STORICA.md che accompagna la riga del CHANGELOG, se c'è. -->

<details>
<summary>Lista di controllo del repo</summary>

- [ ] piano, riga in `plans/INDEX.md` e riga in `plans/CHANGELOG.md` nello **stesso commit** (regola d'oro di `rumblingstone-plans`)
- [ ] con la riga del changelog, una voce `MS-NNNN` in coda a `plans/MEMORIA-STORICA.md`: decisioni, misure, questioni aperte, rimandi (addendum, ADR-0127; la CI la esige)
- [ ] le decisioni del DM nelle tabelle `<!-- decisioni-dm: … -->`, con l'eco; §4 di STATO rigenerato con `decisioni_dm.py --emit`
- [ ] un ADR nuovo ha il numero prenotato in `plans/adr-prenotati.json` e la prenotazione è tolta in questa PR
- [ ] un cambio della superficie pubblica (CLI `dm.py`, contratti dei file, skill, versione di Python) ha una riga in «Non rilasciato» di `CHANGELOG.md` (ADR-0100)
- [ ] una norma nuova è registrata in `skills/REGISTRO-NORME-EDITORIALI.md` con chi la misura (G3)

</details>
