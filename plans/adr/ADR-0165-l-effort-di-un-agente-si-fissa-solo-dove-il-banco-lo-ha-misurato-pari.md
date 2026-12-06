# ADR-0165 — L'effort di un agente si fissa solo dove il banco lo ha misurato pari alla baseline

**Stato**: proposta (2026-12-03)
**Data**: 2026-12-03
**Decisione-fonte**: nodo R-020 di `plans/PIANO-RIPRESA-ORCHESTRATA.md`, lotto 3 del thread «Ridurre il consumo di contesto nei thread»
**Rapporti**: [ADR-0158](ADR-0158-il-modello-parte-dal-minimo-misurato-e-il-contesto-si-misura.md) (scala dei modelli: il modello parte dal minimo misurato); [ADR-0045](ADR-0045-ogni-lotto-dichiara-engine-effort-e-qualita.md) (l'effort si abbassa prima dell'engine)

## Contesto

ADR-0158 ha fissato `model:` in ogni scheda di `.claude/agents/`. Restava l'effort, che per default segue quello della sessione. Il 2026-11-29 un banco con `prove_skill.py esegui --effort` ha fatto girare gli agenti a effort diversi, 3 casi per cella (5 per `sincronizzatore-giocato`), contro la baseline del 27/11 a effort di default.

## Decisione

1. **`effort:` nel frontmatter solo dove un banco lo ha misurato pari alla baseline.** Oggi sono cinque agenti haiku, tutti a `low`: `art-director`, `cartografo`, `impaginatore`, `piattaforma`, `regolista`. Fanno 1,00 come prima, a 0,021-0,029 $ per 3 casi contro 0,031-0,112 $.
2. **Dove il banco dà un punteggio più basso l'effort non si fissa.** `lettore-a-freddo` a low scende da 1,00 a 0,83 e resta com'è.
3. **`max` è vietato.** Su haiku non ha mai migliorato e costa da 10 a 20 volte medium: `autore-documenti` 0,63 per 0,76 $, `custode-canone` 0,00, `sviluppatore` 0,50, `autore-master` 0,67. `scripts/tests/test_agenti.py` accetta solo `low`, `medium`, `high`, `xhigh`.
4. **La misura sta in `plans/contesto/effort.json`**, con la tabella aggregata in `plans/contesto/effort-banco-2026-11-29.tsv`. Lo stesso test verifica che frontmatter e file coincidano: cambiare un effort senza una misura nuova fa fallire il test.
5. **Gli agenti sonnet e opus non cambiano.** Non sono stati misurati sul proprio modello a effort diversi.

## Le conseguenze

- Cinque agenti costano da una frazione a un quarto di prima a parità di punteggio sul banco.
- Un effort nuovo richiede una riga misurata in `effort.json`; un `max` non passa il test.
- Si paga un file di misure da tenere e un banco da rifare quando cambiano modello o schede.

## I limiti, detti chiaramente

- **n=3 per cella**, e il rumore è alto: «pari» vuol dire che non si è visto un calo, non che non ci sia.
- **Costo contro baseline** confronta due corse di giorni diversi; la baseline è quella del 27/11.
- **Questione aperta, non decisione.** Haiku a medium ha dato 1,00 su `autore-prosa-gioco` e 0,92 su `autore-master`, sotto il loro modello attuale. Serve un banco più grande prima di toccare i modelli: va a R-021 o a un nodo successivo.
