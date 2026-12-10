# Politica di sicurezza

## Versioni supportate

Si corregge solo l'ultimo rilascio stabile e `main`. I rilasci sono elencati in
[CHANGELOG.md](CHANGELOG.md), con impronte SHA-256 e attestazione Sigstore
(come si verificano: [docs/how-to/RILASCIO.md](docs/how-to/RILASCIO.md)).

## Che cosa segnalare

Il repo contiene testo di campagna e strumenti (`scripts/`, MIT) che girano sul
computer di chi li usa. Interessano soprattutto: esecuzione di codice dagli
script o dai convertitori su file non fidati, segreti o dati personali finiti
nel repo, workflow di CI o dipendenze che aprono una via d'attacco.

## Come segnalare

Non aprire un'issue pubblica. Usa la scheda **Security** del repo su GitHub,
«Report a vulnerability», se è attiva; altrimenti scrivi a chi mantiene il
repo ([gsamuele78](https://github.com/gsamuele78)) tramite il suo profilo
GitHub, senza i dettagli dell'exploit nel primo messaggio.

Il progetto è tenuto da una persona sola nel tempo libero: non ci sono tempi di
risposta garantiti.
