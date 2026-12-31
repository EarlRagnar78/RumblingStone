# ADR-0187 — Il giudice dell'impaginazione ha tre strati, e il modello visivo non c'è

**Stato**: accettata (2026-12-18)
**Data**: 2026-12-18
**Decisione-fonte**: Jfs, 2026-12-18: il criterio «preferisco il layout che migliora la leggibilità», il voto cieco del fascicolo 3 e la card delle 17:31 che sceglie il default «corpo 10,8 + box in tondo»
**Rapporti**: nodo R-169 di `plans/PIANO-RIPRESA-ORCHESTRATA.md`; prove e misure in `plans/esperimenti/giudice-impaginazione-2026-12-05/RICERCA.md` §6-§7 e in MS-0473; il voto cieco è quello di [ADR-0093](ADR-0093-la-prosa-migliora-se-la-sceglie-il-dm-alla-cieca.md); tocca `scripts/misura_stampa.py`, `scripts/varianti_stampa.py` e `scripts/typst/tema-rumblingstone.typ`; porta a 10,8 pt il corpo che [ADR-0122](ADR-0122-il-volume-segue-lo-schema-degli-adventure-path.md) teneva a 10,2; si somma a [ADR-0184](ADR-0184-il-booklet-ha-un-fregio-nel-margine-esterno.md) (fregio e misura del carattere) e [ADR-0185](ADR-0185-le-tabelle-larghe-stanno-a-tutta-pagina.md) (tabelle).

## Contesto

R-169 voleva un misuratore della qualità editoriale dei booklet, come quello della prosa, con le AP di Wizards e Paizo come polo alto. La parte che si conta c'era già. Per il giudizio (gerarchia, equilibrio, densità) l'ipotesi era un giudice visione-linguaggio a coppie, da calibrare su una prova a verità nota e poi sul voto cieco di Jfs. Le prove, in ordine:

| Prova | Esito |
|---|---|
| 20 coppie peggiorate apposta, Qwen3-VL-8B | 13/20 con il verdetto secco, 8/20 a pagine affiancate (20 inversioni su 20: sceglie per posizione), 11/20 col voto per pagina. Soglia di Jfs: 16/20 |
| stesse coppie, Qwen3.8-27B | media dei due ordini 9/20, voto per pagina 11/20: non meglio dell'8B, con il triplo della memoria |
| stesse coppie, sole misure fisse | 14/20 |
| fascicolo cieco 2, 41 coppie, voto di Jfs | le misure fisse concordano con Jfs in 13 coppie su 23 (limite basso di Wilson 0,37, κ 0,16) |
| fascicolo cieco 3, 22 coppie, voto di Jfs | la variante più leggibile vince 16 a 4, con 2 pari (Wilson 0,58-0,92) |

Il giudice visivo non passa nemmeno la prova facile. Le misure fisse riconoscono una pagina rovinata e non scelgono fra due pagine accettabili: sul fascicolo 2 Jfs preferiva la base 28 volte su 36 decise, e le misure tarate sulle AP non lo seguivano. La combinazione misure più VLM a spareggio dava 18/20, ma i rilevatori erano stati scritti conoscendo i peggioramenti, quindi quel numero è ottimista per costruzione.

## Decisione

Un giudice a tre strati, applicati in ordine. Il modello visivo non ne fa parte.

1. **Guardia.** Le misure fisse di `scripts/misura_stampa.py` contro i difetti grossi: testo fuori margine, schede spezzate, pagine corte, sovrapposizioni. Ogni misura ha il suo tetto, e una composizione che lo supera si scarta prima del voto. È un cancello, e sta in CI.
2. **Leggibilità.** Vincoli tipografici con fonte, che valgono insieme: occhio (altezza mediana di «x» e «z») di almeno 1,46 mm; interlinea fra 1,20 e 1,45 volte il corpo e almeno 3 volte l'occhio; 45-66 caratteri per riga; contrasto di almeno 7:1. Le fonti sono Legge e Bigelow (2011) per l'occhio, Butterick per il corpo e l'interlinea, Bringhurst per la riga, WCAG AAA per il contrasto. Non è la somma dei migliori valori delle due AP, perché nessuna delle due vince su tutto:

   | | occhio | interlinea | interlinea su occhio | caratteri per riga |
   |---|---|---|---|---|
   | RHoD (Wizards) | 1,46 mm | 1,10 | 2,60 | 60 |
   | Burnt Offerings (Paizo) | 1,12 mm | 1,33 | 3,76 | 64 |
   | base fino al 18/12 | 1,52 mm | 1,27 | 3,00 | 61 |

   RHoD ha l'occhio e non l'interlinea, Paizo il contrario. Le AP comprimono per stare nelle pagine di una rivista; i booklet si leggono al tavolo, a volte a voce, e dove le due cose divergono vince la leggibilità.
3. **Voto cieco di Jfs** (ADR-0093) fra le composizioni che passano i primi due strati, con il criterio scritto da Jfs prima di votare: «preferisco il layout che migliora la leggibilità». Un tema nuovo entra solo se vince.

Il modello visivo resta un segnalatore facoltativo: può affiancare il voto, mai prenderne il posto, e conta solo dopo aver superato la prova a verità nota in entrambi gli ordini.

**Il default che ne esce.** Nel fascicolo 3: corpo-grande 7 a 1, leggibile 5 a 2, leggi-tondo 4 a 1. Jfs ha scelto su card (18/12, 17:31) **corpo 10,8 pt e box «leggi» in tondo**. Il box passa dal corsivo a 9,4 pt al tondo a 10 pt.

Alternative scartate: un giudice VLM in CI (bocciato a verità nota, con bias di posizione; il lavoro su Kaggle si ferma e kernel e uscite restano in `/mnt` come documentazione); le sole misure fisse (13 coppie su 23, non decidono la bellezza); il meglio di ciascuna AP (un vincolo preso da due pagine diverse non descrive nessuna pagina che esista).

## Le conseguenze

- Si guadagna una guardia che resta in CI, un criterio di leggibilità misurabile dalla pagina senza GPU e un voto cieco che interviene solo dove una macchina non decide. Il metro delle AP vale ancora per ciò che è un difetto e non vale più per ciò che è meglio.
- Si paga in pagine: sui 23 manifest da 1.355 a 1.430 (+5,5%), il volume dell'arco 07 da 294 a 316.
- La combinazione scelta non è stata votata per intero: il box «leggi» in tondo resta a 10 pt, sotto il corpo a 10,8. Il voto ha confermato le due scelte separate, non il loro accostamento.
- Il corpo più grande ha scoperto due difetti del tema, corretti nello stesso lavoro:
  - il volume d'arco non convergeva, perché la scheda di Terros oscillava. La soglia del ramo dei riquadri lunghi scende da 0,33 a 0,25 di colonna; lo 0,33 veniva da 2b9de742 senza un motivo scritto. È la classe di difetto di [ADR-0144](ADR-0144-due-stampe-per-arco-e-rimandi-con-la-pagina.md): una scelta presa su `here()` dentro un riquadro che sposta se stesso;
  - la regola «qui» su una pagina a una colonna spezzava la scheda del Treant di Adamantio nella SERATA. Ora la spezza solo oltre il 92% della pagina.
- `parole_ripetute` segnala avvisi in dieci volumi; non fermano niente.
- `scripts/varianti_stampa.py` ha `_ALLORA` (corpo 10,2 pt, `leggi` a riquadro) per riprodurre il fascicolo 3 dalla base di prima.
- Rischio dichiarato: i rilevatori dell'ablazione erano scritti conoscendo i peggioramenti, quindi le percentuali della prova valgono come tetto. Per variante i campioni sono piccoli (da 5 a 8 coppie decise), e il fascicolo 2 confrontava con la base a 10,2: con la base nuova quei voti indicano una direzione. Una preferenza non è velocità di lettura, e una prova di tipo MNREAD non si è fatta.
