# Contribuire a RumblingStone

Il progetto è a uso privato e non commerciale (vedi [LICENSES.md](LICENSES.md) e
[GUIDA-CONDIVISIONE-IP](docs/how-to/GUIDA-CONDIVISIONE-IP.md)). Le regole per
chi lavora sul repo stanno qui; le segnalazioni di sicurezza vanno invece
secondo [SECURITY.md](SECURITY.md).

Il lavoro passa da un ramo e da una PR, con il modello in
[`.github/pull_request_template.md`](.github/pull_request_template.md): in testa
un riassunto leggibile da chi non apre il diff (che cosa fa, perché, in quale
parte del progetto, come si verifica, rischi e limiti), sotto le righe tecniche.
Prima di aprirla:

- la CI deve essere verde: `python3 -m pytest scripts/tests -q` e i cancelli
  `validate_*` in locale danno lo stesso esito;
- un lotto chiuso aggiorna nello stesso commit il piano, `plans/INDEX.md` e
  `plans/CHANGELOG.md` (skill [rumblingstone-plans](skills/rumblingstone-plans/SKILL.md));
- un cambiamento per chi usa gli strumenti va sotto «Non rilasciato» in
  [CHANGELOG.md](CHANGELOG.md);
- una scelta strutturale diventa un ADR, con il numero prenotato in
  `plans/adr-prenotati.json`;
- una skill nuova chiude con la sezione «Cancelli deterministici», i comandi
  che la verificano ([ADR-0108](plans/adr/ADR-0108-i-cancelli-deterministici-stanno-in-ogni-skill.md));
  una tecnica nuova diventa standard solo se una prova ne misura il guadagno
  sul repo;
- i documenti seguono [rumblingstone-prosa-documenti](skills/rumblingstone-prosa-documenti/SKILL.md),
  la prosa di gioco [rumblingstone-narrative-style](skills/rumblingstone-narrative-style/SKILL.md).
