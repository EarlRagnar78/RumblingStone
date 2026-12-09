# ADR-0178 — La sveglia chiude un'azione con la prova dell'effetto, non con il «fatto»

**Stato**: proposta (2026-12-09)
**Data**: 2026-12-09
**Decisione-fonte**: Jfs, 9/12: thread senza nodo e PR senza nodo vanno sistemati «in maniera coerente, altrimenti sono solo parole», e l'avanzata delle milestone va aggiornata man mano che le PR si fanno e i thread si chiudono.
**Rapporti**: nodo R-140 di [ADR-0161](ADR-0161-il-lavoro-rimasto-ha-un-registro-con-caselle-e-una-misura.md); estende [ADR-0166](ADR-0166-la-soglia-si-legge-dalla-finestra-misurata-e-la-sveglia-propone-senza-eseguire.md), che fa proporre le azioni alla sveglia senza eseguirle.

## Contesto

La sveglia trova le azioni e il coordinatore le esegue; il registro dei giri
(`giri.jsonl`) dice quali sono state segnate con `--eseguite`. Sul registro
reale, 248 giri dal 4 al 9/12, la segnatura non prova niente:

- 1.082 azioni `risolvi` sono state trovate con la stessa chiave fino a 143
  volte;
- il 96% delle azioni trovate è ripetuta dal giro prima (97 su 107 il 4/12, 668
  su 697 il 6/12, 331 su 345 il 9/12);
- 0 azioni segnate con una prova, 0 nodi avviati dalla sveglia;
- il 9/12 ogni giro ha 264 thread senza nodo, e `senza_nodo` li elenca senza
  che nessuno li colleghi.

Il difetto è di metodo. «Eseguita» è una dichiarazione di chi esegue, e il giro
dopo non la controlla: se il messaggio non è partito o il thread non si è
chiuso, l'azione ricompare identica e nessuno sa se è nuova o già tentata.
In più la coda dei merge si ferma sulla prima PR che aspetta una scelta di Jfs,
e i nodi pronti restano pronti perché nessuno li avvia.

Lo standard di fatto è quello dei sistemi di riconciliazione (controller di
Kubernetes, `terraform plan`): un'azione è idempotente, e si dà per riuscita
solo se un controllo successivo trova lo stato voluto. La dichiarazione
dell'esecutore non conta.

## Decisione

1. `--eseguite` vuole `CHIAVE=PROVA` e rifiuta una chiave senza prova. Le prove
   ammesse sono `msg:ID` (messaggio al thread), `stato:ID` (thread risolto),
   `pr:N` (PR unita o chiusa), `nodo:R-nnn`, `visto:R-nnn` e `salto:motivo`
   (non eseguita, e dice perché). Le righe `eseguite` del registro hanno il campo
   `prove`.
2. Il giro che segue `verifica_prove` cerca l'effetto: thread risolto, PR
   chiusa, movimento nel thread, nodo con thread o con Visto. Senza effetto
   l'azione torna come `non_provata` (chiave `np_tipo:id`) e resta aperta;
   `--check-giri` esce 1 se l'ultimo giro ne ha.
3. Con `--piano` la sveglia ha tre azioni nuove. `avvia`: un nodo pronto (stato
   `[ ]`, dipendenze chiuse, Resp né di Jfs né del coordinatore, nessun thread,
   nessuna PR) da avviare come thread nuovo, con la riga «Nodo: R-nnn» già
   scritta; solo con `avvio` acceso, al più 2 per giro e mai oltre 4 thread
   working. `visto`: un nodo con la PR già su main e i criteri veri, con il
   comando per scrivere il Visto. `collega`: un thread o una PR senza nodo, con
   il nodo più somigliante, un nodo nuovo proposto o la dichiarazione di
   «superato».
4. La coda dei merge salta le PR che aspettano Jfs (`aspetta_jfs`, o una card
   senza risposta nel loro thread) e le ricorda come `sospese`. Il giro porta
   anche `avanzamento`, solo conti di nodi e milestone, e i nodi hanno il campo
   `Milestone`.
5. `--misura FILE` conta per giorno giri, azioni ripetute, segnate con e senza
   prova, avvii e visti; `--milestone FILE` aggiunge la prontezza ai conti per
   milestone. Il «dopo» si legge dai giri futuri con lo stesso comando.

Alternative scartate:

- **Deduplicare le azioni ripetute per chiave senza guardare l'effetto.** Le
  azioni sparirebbero, ma una non riuscita non tornerebbe più: si nasconde il
  sintomo.
- **Far eseguire alla sveglia le azioni da sola.** Va contro ADR-0166: la
  sveglia propone, chi esegue ha i permessi e risponde. L'avvio resta spento
  finché `avvio` non è acceso a mano.
- **Una macchina a stati per ogni azione, con ripetizioni e scadenze.** È più
  completa e pesa di più del bisogno: bastano la prova e il controllo del giro
  dopo.
- **Lasciare che la coda dei merge aspetti la PR di Jfs.** Una scelta in attesa
  fermerebbe tutte le PR verdi dietro di lei.

## Le conseguenze

Misura prima, dal registro reale (248 giri, 4-9/12): 96% delle azioni trovate
ripetuta dal giro prima, 0 segnate con prova, 0 nodi avviati, 264 thread senza
nodo per giro il 9/12. Il «dopo» si misura dai giri futuri con
`python3 scripts/sveglia_coordinatore.py --misura /mnt/project-files/consumi/giri.jsonl`;
questo ADR non lo dichiara ancora.

Quello che si paga:

- chi esegue un'azione deve indicare la prova, e per le azioni che non lasciano
  un effetto leggibile (un messaggio a un thread già chiuso) deve scegliere
  `salto:`;
- una prova sbagliata dà un `non_provata` in più e un giro rosso in
  `--check-giri`: è il comportamento voluto, e costa attenzione nei primi giorni;
- l'avvio dei nodi apre thread veri e consuma contesto, per questo resta dietro
  l'interruttore `avvio` e il limite di thread working;
- il registro dei giri cresce di tre campi facoltativi, e i vecchi giri senza
  `prove` restano validi.

Ciò che aspetta Jfs (scelta di Jfs, 9/12) non si salta in silenzio: la coda dei
merge passa alla PR successiva, e la sveglia produce un `riproponi` verso il
coordinatore con la domanda, le opzioni e la consigliata (la scheda della card, o
una generata per una PR in `aspetta_jfs`), che il coordinatore porta subito a Jfs
su card (ADR-0158). Una scheda già portata non torna a ogni giro: ritorna ogni
`riproponi_ore` (6) e il riepilogo `attesa_jfs` dell'esito la elenca sempre. La
scheda generata è un'ipotesi («Sì, merge»): se la PR ha una scelta più precisa la
scrive il suo thread in una card.

Limite dichiarato: la sveglia vede solo ciò che sta nei file che le si danno
(thread, PR, piano, memoria storica). Un effetto che non lascia traccia lì, per
esempio una decisione presa a voce, si segna con `salto:` e non si può provare.
