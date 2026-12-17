# Risultati del giudice di prosa (R-168)

Generato da `strumenti/tabella.py`: non si modifica a mano.

Come si legge:

- Accordo: quota di coppie in cui il giudice sceglie il testo scelto dal DM, con la media dei due ordini di presentazione. Con un pareggio esatto (`pari`) la coppia vale mezzo punto nell'«accordo atteso» e una moneta (seme fisso) nell'«accordo».
- Wilson: intervallo al 95% sull'accordo.
- `accordo_un_ordine` non è riportato: nel sottoinsieme qualità x è il testo scelto dal DM ed è sempre in posizione A nell'ordine xy, quindi quel numero misura soltanto la preferenza per A.
- Coerenza: quota di coppie in cui i due ordini danno lo stesso vincitore. Sceglie A: quota di verdetti per la posizione A (0,5 = nessun bias di posizione). L'assoluto giudica ogni testo da solo: la coerenza 1,000 è per costruzione, non un merito.
- Pari: coppie in cui la media dei due ordini è esattamente 0,5 (verdetti secchi discordi, tipico del cot).
- Il cot è parziale: solo il sottoinsieme qualità, e solo le coppie con entrambi gli ordini.
- Linea di base da battere (qualità): modello a tratti spaCy, 39/59 = 0,661 [0,534; 0,769]; fonte `plans/esperimenti/qualita-misurabile-2026-10-22/pipeline/MODELLO.txt`.

## Qwen3-4B-Instruct-2507 Q4_K_M, CPU (llama-cpp-python)

| Configurazione | Sottoinsieme | n | Accordo | Wilson 95% | Pari | Accordo atteso | Kappa | Coerenza ordini | Sceglie A |
|---|---|---|---|---|---|---|---|---|---|
| diretto | qualità | 59 | 0,644 | [0,517; 0,754] | 0 | 0,644 | 0,286 | 0,458 | 0,517 |
| diretto | ritmo | 24 | 0,708 | [0,508; 0,851] | 0 | 0,708 | 0,425 | 0,333 | 0,708 |
| rubrica | qualità | 59 | 0,458 | [0,337; 0,583] | 0 | 0,458 | -0,124 | 0,424 | 0,669 |
| rubrica | ritmo | 24 | 0,417 | [0,245; 0,612] | 0 | 0,417 | -0,105 | 0,292 | 0,812 |
| cot | qualità | 36 | 0,611 | [0,449; 0,752] | 11 | 0,542 | 0,192 | 0,306 | 0,819 |
| assoluto | qualità | 59 | 0,576 | [0,449; 0,694] | 0 | 0,576 | 0,150 | 1,000 | 0,500 |
| assoluto | ritmo | 24 | 0,583 | [0,388; 0,755] | 0 | 0,583 | 0,143 | 1,000 | 0,500 |
| fewshot | qualità | 59 | 0,492 | [0,368; 0,616] | 0 | 0,492 | -0,040 | 0,322 | 0,364 |
| fewshot | ritmo | 24 | 0,542 | [0,351; 0,721] | 0 | 0,542 | 0,070 | 0,250 | 0,500 |

## qwen3-14b (Kaggle, transformers + bitsandbytes nf4)

| Configurazione | Sottoinsieme | n | Accordo | Wilson 95% | Pari | Accordo atteso | Kappa | Coerenza ordini | Sceglie A |
|---|---|---|---|---|---|---|---|---|---|
| diretto | qualità | 59 | 0,661 | [0,534; 0,769] | 0 | 0,661 | 0,333 | 0,271 | 0,136 |
| diretto | ritmo | 24 | 0,667 | [0,467; 0,820] | 0 | 0,667 | 0,314 | 0,208 | 0,104 |
| rubrica | qualità | 59 | 0,627 | [0,500; 0,739] | 0 | 0,627 | 0,237 | 0,305 | 0,186 |
| rubrica | ritmo | 24 | 0,667 | [0,467; 0,820] | 1 | 0,646 | 0,314 | 0,333 | 0,375 |
| cot | qualità | 59 | 0,661 | [0,534; 0,769] | 35 | 0,585 | 0,316 | 0,390 | 0,381 |
| cot | ritmo | 24 | 0,542 | [0,351; 0,721] | 15 | 0,521 | 0,070 | 0,375 | 0,688 |
| cot5 | qualità | 59 | 0,644 | [0,517; 0,754] | 8 | 0,627 | 0,267 | 0,390 | 0,398 |
| cot5 | ritmo | 24 | 0,458 | [0,279; 0,649] | 6 | 0,542 | -0,164 | 0,375 | 0,688 |
| fewshot | qualità | 59 | 0,576 | [0,449; 0,694] | 0 | 0,576 | 0,139 | 0,136 | 0,085 |
| fewshot | ritmo | 24 | 0,583 | [0,388; 0,755] | 1 | 0,562 | 0,167 | 0,167 | 0,083 |
