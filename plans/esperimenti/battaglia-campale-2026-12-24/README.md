# Battaglia campale ARC-08: il simulatore di riferimento e le misure di partenza

Esperimento del 2026-12-24. Misura le regole di **oggi** (`ARC08-18`, `ARC08-19`,
`ARC08-DEF-2`, `ARC08-15`), senza proposte, sui criteri fissati prima delle
misure. Non è uno strumento del repo (ADR-0096). Sostituisce, per la battaglia a
quattro schiere, i numeri di `../battaglia-campale-2026-10-21/assedio_v3.py`, che
usa numeri dei pregen e regole superati.

```
python3 -m pytest -q .                      # un test per regola, con file:riga
python3 misure.py 4000 squadre > misure.txt
python3 misure.py 4000 sensibilita >> misure.txt
```

## Come gioca

- **bene**: a ogni round, per ogni settore, prova le combinazioni di ordini e
  gesti e tiene quella col punteggio atteso migliore di **quel round** (tacca,
  PFU persi, reparti persi). Il PFU tolto oltre le soglie vale zero: con un peso
  positivo giocava peggio (senza brecce 73% a 0, 67% a 0,15, 60% a 0,3). I pesi
  sono scelti su semi diversi da quelli della misura.
- **caso**: gesto, ordini, trappole e sfide a caso.
- **niente**: nessun gesto, tutti Colpire, trappole usate alla prima tacca.
- **semplice**: tenere a 4 PFU o meno, caricare se ci sono orchi, se no colpire;
  l'eroe combatte sempre. Serve di controllo.
- Squadre: A = Borin, Dara, Harbek, Nala; B = Yrsa, Dara, Harbek, Ragnhild; C =
  Borin, Dara, Yrsa, Ragnhild (tabella «Manca»). Le altre due figure restano in
  retrovia.

## Misure di partenza (3 semi × 4.000, errore al 95% circa ±1 punto)

| Criterio (soglia) | A | B | C |
|---|---|---|---|
| 1 · novità in 11 round su 14: media, e battaglie che ci arrivano (bene) | 10,1; 9% | 10,1; 6% | 10,1; 9% |
| 2 · gesto più usato, bene (≤60%) | Borin Comandare 72, Nala Comandare 71, Dara Combattere 49, Harbek 32 | Yrsa 69, Dara 53, Harbek 31, Ragnhild 58 | Borin 69, Dara 49, Yrsa 65, Ragnhild 51 |
| 3 · danno che pesa G1/G2/G3 (10-40%), breccia o reparto perso | 11 / 33 / 26 | 9 / 24 / 22 | 10 / 31 / 45 |
| 3 bis · solo breccia G1/G2/G3 | 0 / 12 / 16 | 0 / 8 / 11 | 0 / 8 / 18 |
| 4 · senza brecce G1-2: bene (60-85) / caso (≥40) | 88 / 31 | 92 / 36 | 91 / 36 |
| 5 · bene meno caso (≥15) | 56 | 56 | 56 |
| 6 · d20 / decisioni a battaglia (si riferisce) | 275 / 157 | 273 / 156 | 272 / 154 |
| 9 · pregen decisivo nel giorno, minimo (≥80%) | Borin 36 (G3), Dara 85, Harbek 23, Nala 17 | Yrsa 49, Dara 80, Harbek 37, Ragnhild 100 | Borin 48, Dara 84, Yrsa 39, Ragnhild 100 |
| 10 · bene meno niente, senza brecce (≥30); reparti vivi alla fine, bene / niente | 81; 7,2 / 1,3 | 85; 7,4 / 1,3 | 84; 7,0 / 1,3 |
| 11 · almeno un obiettivo fallito, bene (20-50%) / caso | 0,0 / 61 | 0,0 / 36 | 0,0 / 35 |

Semplice, squadra A: senza brecce 56%, breccia G3 91%.

**Comandanti.** Con la squadra A Grimjaw non esce mai: le tabelle di DEF-2 non
danno a Borin, Dara, Harbek e Nala nessuna riga con cui lo si cacci senza Yrsa
o Ragnhild. «Comandanti logorati» resta al massimo parziale.

## Sensibilità (squadra A, senza brecce G1-2 bene; base 87,5, caso 31,2)

Queste righe e la tabella sopra sono **senza urgenze**. Fino al 2026-12-25 i file
erano di prima della scelta del DM «il sorvolo colpisce un solo reparto di
balestrieri»: la base era 72,7 e 19,2.

| Parametro (INFERRED salvo ferocia e trappole) | bene | caso |
|---|---|---|
| ferocia 1 / 3 | 94,4 / 74,1 | 53,2 / 13,0 |
| i due del DM entrano nei duelli | 92,6 | 35,6 |
| morale di partenza 0 / +2 | 82,0 / 90,5 | 15,4 / 44,0 |
| trappole 0 / 6 | 82,0 / 87,5 | 15,5 / 35,9 |
| Dara mai sui vicini / su tutti | 88,0 / 87,0 | 36,7 / 30,9 |
| nessuna riserva | 87,5 (un obiettivo fallito 0,4) | 31,2 |

Meno di 2 punti: macigni sul più debole, probabilità di ferire il drago, paura,
fronte del Cancello solo se ha ceduto, carta di Grimjaw il Giorno 3, Re a terra,
numero delle cure di Harbek. Per i criteri 2 e 9 conta molto **come si gioca**:
con peso 0,15 al PFU tolto Borin passa a Combattere 45 / Comandare 40 e Nala a
Comandare 51.

## Parametri INFERRED (nome in `sim.PARAMETRI`)

- `sorvolo`: un solo reparto di balestrieri della Torre Ovest perde 1d4 (`ARC08-19` §5, Giorno 1 round 4, card del DM 2026-12-24: non è più una domanda aperta); «tutti» è la leva misurata a confronto.
- `breccia_cancello`: il fronte +1 dei giorni 2-3 è la carta «sempre» di DEF-2
  r.1588. Con `solo_se_ceduto` cambia di 0,1 punti.
- `dm_eroi`: i due del DM stanno in retrovia.
- `dara_vicini`: Cancello e Mura.
- `p_drago`, `paura_round`, `macigni`, `cure_singole`, `cure_massa`, `riserva`
  (veterani per primi), palla del Giorno 2 round 3 sul settore con più reparti.

Scelte nel codice senza parametro, anch'esse INFERRED: Spezzare la carica una
volta al giorno per ogni reparto di Guardia; lo Sbilanciare vale per chi ha i
lupi davanti; chi tiene il settore esce sempre nel duello, anche se la riga di
DEF-2 non lo nomina; una sola sfida per comandante a round; l'eroe a terra in un
duello è uno di quelli in mischia; il punto eroe vale +4 dopo il tiro; il
sorvolo fa il soffio a Dara una volta.

## Limiti

- Chi gioca **bene** guarda un solo round: non è il gioco ottimo. Le trappole
  le spende solo sulla terza tacca, e quelle che avanzano si perdono.
- Duelli e soffio non si giocano sulla mappa: i duelli sono le percentuali di
  DEF-2 con le schede corrette; i pf dei comandanti non passano da un duello
  all'altro, e chi è «fuggito» torna intero.
- Il cavaliere, la lancia, il cono e i valori di `capi-nemici/picchiata-2B` non
  entrano nel conto dei settori: stanno sulla mappa della Scena 6.
- Fuori: la mina della seconda notte (si suppone fermata), le torri minate, gli
  incantesimi di Dana, i modi A e C, il capitano, il capitano del re.
- Il criterio 9 conta i round in cui il gesto **ha cambiato** tacca, reparto o
  comandante, a parità di dadi; «poteva cambiare» sarebbe più alto. Il +1 del
  giorno e le cure sono contati per difetto. La balista non è un gesto.
- Il criterio 1 conta carte, arrivi, brecce e cambi di terreno; con brecce meno
  frequenti le novità calano.
- Minuti: non misurati. Criteri 7 e 8: fuori da questa misura.
- Simulazione, non prova al tavolo.

## Schede di Ragnhild e Yrsa (24/12, ancora fuori da main)

Il thread dell'ARC-08 ha corretto le due schede (in locale, entrano dopo la
#975): Yrsa CA 32, 9 m, Attacco Poderoso −4/+8; Ragnhild LI 13, 84 pf. Il
simulatore non usa CA né Attacco Poderoso nei settori; le tabelle dei duelli
`GORTHAK` e `GRIMJAW` precedono però queste schede e vanno ricalcolate quando
saranno su main. Riguarda le squadre B e C, non la squadra A.

## Sulle regole adottate (urgenze, schema C2)

Politica «stato», 3 semi × 4.000, senza brecce nei giorni 1-2 (bene / a caso).

| | Sorvolo su tutti (prima) | Sorvolo su un reparto (adottato) |
|---|---|---|
| senza brecce G1-2 | 69,7 / 19,2 | 84,8 / 29,8 |
| danno che pesa G1/G2/G3, bene | 21 / 50 / 48 | 12 / 36 / 46 |

Contro le soglie di `07-SOGLIE`: il gioco buono sta nella fascia 60-85, al bordo
alto. Il gioco a caso resta sotto 40, come prima. Leve misurate e **non
applicate** (bene / a caso): ferocia 3 69,8 / 12,6; nessuna trappola 73,3 / 12,6;
morale di partenza 0 80,9 / 24,9.

## Duello col comandante nelle urgenze (24/12, sera)

`duello_urg="vero"` (default): per Gorthak e Grimjaw l'invio non basta, il duello si
vince con le probabilità delle tabelle di DEF-2 (in due vale la riga migliore fra
quelle dei mandati: ipotesi). `"invio"` rifà le misure precedenti. 12 semi × 500,
schema C2, politica «stato», scelte buone, misurato prima della scelta sul
sorvolo; danno serio nei giorni 1/2/3, per cento:

| Variante | invio | vero |
|---|---|---|
| base | 15,6 / 40,4 / 43,4 | 12,4 / 36,5 / 47,6 |
| morale 2 | 11,2 / 35,9 / 40,5 | 10,5 / 33,8 / 46,0 |
| due gesti | 15,5 / 39,1 / 41,7 | 12,5 / 35,3 / 46,1 |
| morale 2 + gesti | 11,2 / 34,3 / 37,4 | 10,4 / 33,1 / 45,4 |

Il pendio e la ritirata non sono modellati.

## La battaglia media di prova e il suo duello (24/12)

`battaglia_media.py` gioca `ARC08-08` e `ARC08-09`: due settori, sei round, morale di
partenza 2, *Muro di pietra* e *Ispirare competenza* come gesti. `duello_capitano.py`
gioca il duello coi quadretti e viene da
`../scontri-epici-pregen-2026-11-25/simula_scontri_epici.py`. Tutte le misure sono in
`battaglia_media.txt` (20.000 partite per riga).

| Scelte buone | Vinta | Mezza | Persa |
|---|---|---|---|
| 100% | 88 | 12 | 0 |
| 70% | 78 | 21 | 1 |
| 60% | 74 | 25 | 1 |
| 0%, a caso | 37 | 56 | 7 |

Il duello, da soli, andando avanti: Yrsa 65, Harbek 75, Dara 71, Nala 64. Sulla mappa ci
sono un canale gelato, una pedana e un carico appeso. La pedana porta Yrsa a 71; il carico
porta Harbek a 82, lascia Dara a 71. Il canale
costa 4 punti a Dara. In coppia da 88 a 100 andando avanti, da 93 a 100 col piano migliore.
Usato dall'eroe sbagliato un elemento costa caro (Dara sulla pedana 12, Yrsa alla fune 9).
Con la soglia del libretto per la tacca (2) la battaglia si vince il 99% delle volte:
nella prova è 4, sempre. Con la Sfida di Yrsa, o se il
capitano fugge sotto metà dei punti ferita, il duello è vinto quasi sempre.

**Correzione del 25/12, arma del capitano.** Scorzanera aveva spadone e scudo insieme, non
legale. Il DM ha scelto spada lunga e scudo e poi, sulla seconda card, la scheda completa:
spada lunga +1 infuocata e due talenti in più, difesa 21, attacco +20/+15, danni 18. Le
percentuali di vittoria degli eroi sono quelle di prima. Nel duello va a terra Nala, andando
avanti, nel 20% dei casi; con la sola spada perfetta (13 danni) non andava a terra nessuno.

Limiti: chi gioca «bene» guarda un round solo; il duello è su una linea, e gli eroi
fanno sempre la mossa più ovvia; nella battaglia entra un eroe solo.

## Ferocia terrificante come regola normale (25/12)

Il DM ha scelto che l'orda dell'assedio sia **terrificante** (ferocia 3 nel simulatore:
+1 ad AU e DU di ogni reparto dell'orda, PFU invariati; `sim.nemico`, `ferocia − 2`).
Nei libretti i numeri stampati sono già quelli di terrificante: hobgoblin 13/23/10,
guerrieri 9/21/11, orchi 9/17/8, lupi e goblin 10/20/10 (dal 2026-12-25 sera gli orchi
scendono da 10 a 9 di AU: regola di casa, ARC08-02 §5, misura in `misura_ferocia3.txt`).

Misure con `urgenze.Battaglia`, schema C2, politica «stato», squadra A, 3 semi × 4.000
(`ferocia` è il solo parametro cambiato; driver fuori dal repo). «Bene» = gioco buono,
«caso» = gioco a caso. «Breccia G3» = partite con almeno una breccia nel terzo giorno.

| Ferocia | Senza brecce G1-2, bene / caso | Breccia G3, bene / caso | Un obiettivo fallito, bene / caso |
|---|---|---|---|
| 1 (normale, −2 sul libretto) | 93,7 / 50,4 | 17,2 / 70,8 | 0,0 / 12,6 |
| 2 (feroce, −1) | 84,7 / 29,9 | 34,5 / 87,0 | 0,0 / 33,5 |
| 3 (terrificante, nuova normale), orchi AU 10 | 70,0 / 12,7 | 56,7 / 96,9 | 0,4 / 66,7 |
| 3 (terrificante), orchi AU 9 (adottata) | **70,8 / 13,7** | 54,3 / 96,3 | 0,3 / 63,8 |

Confronto con prima: 84,8 / 29,8 (ferocia 2, la base precedente). La riga 2 riproduce
quella base entro l'errore, quindi la misura è coerente. Dopo: **70,0 / 12,7** con gli orchi
ad AU 10; con gli orchi ad AU 9 (hobgoblin 13, orchi 9, il 25/12 sera): **70,8 / 13,7**
(`misura_ferocia3.py 4000`, 3 semi × 4.000, C2, «stato», squadra A, ferocia 3; attesa circa 70).
Il bianco contro gli orchi scende a 31 (22 + AU 9) e il rosso resta 15 nel round d'arrivo.

Che cosa sono i due numeri: «senza brecce G1-2» è la quota di battaglie in cui il
settore non cede nei giorni 1 e 2 (la soglia del gioco buono è 60-85; quella del gioco
a caso è sotto 40). «Breccia G3» è la quota di battaglie in cui il terzo giorno apre una
breccia. Il terzo giorno, e non i giorni 3-4, perché l'assedio dura tre giorni.

Limiti: il simulatore resta con `ferocia=2` nel default di `sim.PARAMETRI` (cambiarlo
spostava tutte le misure storiche di questa cartella). Le misure sono su
`urgenze.py`, non sulla scaramuccia né sulla battaglia media (ARC08-05..09), che non
sono state toccate. La riga «feroce» della tabella di ARC08-19 §4 usa questi numeri;
le percentuali del 2026-10-21 sono state tolte da lì.

## Due scaramucce corte, in bozza (25/12)

In `scaramucce-nuove/` ci sono A «La scala nella roccia» e B «Il carro al guado»,
ognuna con il foglio dei giocatori e quello del DM. Sono bozze fuori dal canone e
nessuna è stata provata al tavolo.

```
python3 scaramucce-nuove/sim.py            # regole dei fogli
python3 scaramucce-nuove/sim.py --facile   # le varianti più facili dei fogli del DM
```

Vittorie su 100 (`[GENERATO]`, 20.000 partite per riga):

| | gioca bene | metà scelte buone | a caso |
|---|---|---|---|
| A | 76 | 49 | 25 |
| A facile (cima al quinto gradino) | 96 | 76 | 49 |
| B | 74 | 45 | 11 |
| B facile (8 caselle) | 91 | 61 | 24 |

I generatori delle mappe sono in `mappe/` (sezione qui sotto). Il verbale dei
lettori simulati (`LETTORI-2026-12-25.md`) sta fuori dal repo, in
`/mnt/project-files/battaglia-campale/booklet-mappe/scaramucce-AB/`.

## Scaramucce A e B, libretti della media e mappe (25/12)

- `scaramucce-nuove/`: i fogli delle scaramucce A (scala) e B (guado) e il loro `sim.py`.
- `mappe/`: i generatori del booklet delle mappe (ponte, mulino e granaio, duello, A, B, segnalini).
  Si lanciano in quest'ordine e scrivono in `mappe/uscita/`, fuori da git; `RS_MAPPE_USCITA` cambia cartella.
  Serve `reportlab`, che non è fra le dipendenze del repo (ADR-0037): senza, `test_mappe.py` si salta.
- `mappe/stile-v11/`: lo stile di mappa scelto il 25/12 per tutte le battaglie campali, con le sei mappe
  (ponte, scala, guado, mulino e granaio, duello, rocca) e il suo `README.md`; prova in `test_mappe_v11.py`.

```
cd mappe && for f in genera-ponte genera-mulino-granaio genera-duello genera-segnalini \
  genera-A-scala-nella-roccia genera-B-carro-al-guado monta; do python3 $f.py; done
```

