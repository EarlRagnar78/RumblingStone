# ADR-0164 — L'assedio di Rethmar comincia al Day 43 e dura tre giorni locali

**Stato**: accettata (2026-12-03): le scelte sono di Jfs, prese su card il 3/12
**Data**: 2026-12-03
**Decisione-fonte**: domande di Jfs del 3/12 (08:27, 08:35, 08:37) e quattro card dello stesso giorno
**Rapporti**: nodo R-151 di `plans/PIANO-RIPRESA-ORCHESTRATA.md`; `ARC08-12-CRONOLOGIA-MARCH-CLOCK.md` §2 (Hammerfist finisce al Day 19); [ADR-0161](ADR-0161-il-lavoro-rimasto-ha-un-registro-con-caselle-e-una-misura.md)

## Contesto

I file dell'arco 09 dicevano che Rethmar è alla Fase 1 il Day 40, il 42 o «40+2», e davano tre date diverse al Rito di Hella (Day 21, 25, 33-35) e al Torneo (Day 25-34, 28-32, 30-32). Il Palio aveva una deadline al Day 40 in un file e al Day 38 negli altri. `state.yaml` dà `giorno_arrivo` 42; il numero 40 viene solo da `DM-QUICKSTART-ARC09` e da `P3-ARMATE-SYNC` §5.

## Decisione

1. **Arrivo al Day 42, Fase 1 al Day 43.** L'orda perde un giorno per soggiogare loxo e centauri, e il March Clock si ferma all'arrivo. L'assedio dura tre giorni locali: Giorno 1 è la Fase 1, Giorno 2 la Fase 2, Giorno 3 le Fasi 3-4. La finestra PG resta Day 20-42.
2. **Orda +190.** Loxo e centauri arrivano interi, per +190 sull'orda (stima INFERRED: la base della sottrazione non è in nessun file, `Armate-CALCOLI` §2.4 dà 480). Su una base di 8.390 (ledger di `Armate-SINCRONIZZAZIONE-CAMPAGNA` §3) fa circa 8.580. La rivolta del Day 38-39 resta possibile.
3. **Cinque filoni più una missione breve.** Hella, Torre e Torneo in parallelo; Palio e Cisterna; più Mercante o Sabotaggio in una sola sessione.
4. **Palio dopo il Torneo, gruppo unito.** Torneo Day 30-32, Palio Day 34-38, rinforzi pieni se si parte entro il Day 38; la Seduta 2 del Consiglio (Day 33) si tiene senza i PG. La distanza Dauth–Channathgate non è dichiarata e si fissa a 2-3 giorni (INFERRED).
5. **La Cisterna si gioca durante l'assedio**, come fronte del Giorno 2 con i ritualisti. Hella è viva (ramo di gruppo `campaign-group-rumblingstone`), come il Giardino richiede.

## Le conseguenze

- Senza Palio il voto del Consiglio va a RESA e c'è il 35% di rottura del Mythal. I difensori sono 2.200 garantiti più al massimo 2.250 condizionali (4.450), contro 6.800-8.000 attaccanti (`DM-QUICKSTART-ARC09` §7): gli scenari danno 2,6 a 1 nel medio e 1,66 a 1 nell'ottimale. Il Palio decide Mythal e voto, non il numero dei soldati.
- Tocca in questa PR: `DM-QUICKSTART-ARC09`, `Armate-SINCRONIZZAZIONE-CAMPAGNA`, `P3-…-RETHMAR-STRUTTURA` e il HUB del Palio. Dopo il merge della #591 (Abithriax) tocca `state.yaml` (`giorno_arrivo` 43), `state.md`, Armate-CALCOLI, Armate-COMPOSIZIONE e `P3-…-ARMATE-SYNC`.
- Restano da risolvere dopo la #591, con un nodo di seguito: baseline 9.940 (`Armate-CALCOLI` §2.5) contro 9.400 (§6 e quickstart); «assalto al Giorno 42» in CALCOLI §7; scenario Leggendario 4.700 oltre il massimo di 4.450; livelli 11-12 in P1A, P1B, Torre parte 1 e Lhesper; Starsong +500 contro +120; Dauth +400 contro +300; Ghostlord ostile +2.400 contro circa 1.000; rivolta dei loxo −480 contro −150; Tyrgarun nero adulto contro blu molto antico; convoglio da Dauth Day 33 contro Day 36; Torre mobile Day 30 contro finestra Day 35.
