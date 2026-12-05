# Dati veri del 3 dicembre 2026, ridotti

Istantanea delle 22:57 UTC del 3/12, presa dal coordinatore e dai thread del
progetto, per il test di `scripts/sveglia_coordinatore.py`
(`TestDatiVeri3Dicembre`). Il giorno in cui l'arco 07 è rimasto fermo dalle
16:35 alle 22:47 con le risposte di Jfs alle sue quattro card.

- `threads.json`: `list_threads`, solo i thread che servono al test.
- `prs.json`: `list_prs` (troncato, come quel giorno: la #623 non c'è).
- `git.json`: per ogni PR aperta, ramo, ultimo commit e confronto con main,
  presi con `gh api` (`pulls`, `commits/SHA`, `compare/main...ramo`).
- `letture/*.json`: `read_thread` dell'arco 07, con i testi accorciati e
  l'id di chi ha scelto sostituito da `user_X`.

Che cosa deve trovare la sveglia: l'arco 07 senza commit da nove ore e mezza
(`riavvia`), la #623 che aspetta il via da oltre due ore (`via o rispondi`) e,
alle 20:00, le quattro risposte alle card dell'arco 07 mai riprese
(`inoltra`).
