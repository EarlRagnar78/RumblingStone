# Specchietto: artefatti e salto contro Skullcrusher (ARC07-DEF-4, Scena 11)

Stato: bozza di lavoro per Jfs. Branch `claude/project-thread-d0hr2h`. Nessun file di campagna è stato modificato.

Fonti: `07_il Portale Della Forgia Eterna/ARC07-DEF-4-VIAGGIO-MILLE-ANNI.md` (duello A.1 e A.1-bis, «Dove sono i PG all'alba», «Chi non vola»); le schede dei giocatori in `PG/Artefatti/Artefatti-Pg/`; l'SRD in cache `skills/dnd-35-srd/references/`. Dove una cifra manca in queste fonti è marcata INFERRED con domanda e base (ADR-0109).

## Il bersaglio, come lo scrive il modulo

| Voce | Valore nel modulo | Fonte |
|---|---|---|
| Drago | Skullcrusher il Nero, drago nero adulto maturo (duello A.1) o Vecchio e Avanzato (GS 17, 337 pf, CA 39, soffio 16d4 acido CD 31) | A.1, A.1-bis, quadro «Tavolo» |
| Tipo | caotico malvagio, soffio **acido**, immune ad acido, sonno, paralisi | A.1 r.4479 e r.4452, r.314 |
| Volo | velocità 18 m, **volare 45 m (scarsa)** | A.1 «Attacco» |
| Quota dei PG | in volo a 18 m (12 m con armatura media o pesante); sulle mura a H 10-15 m | «Dove sono i PG» |
| Resistenza agli incantesimi | **RI 21** nell'adulto, **RI 22** nel Vecchio | A.1, A.1-bis |
| Riduzione del danno | **RD 10/magia** | A.1 r.4479 |
| Quota del drago nel duello | **19,5 m** fra un turno e l'altro (canone di Jfs, lavagna del 30/11; il modulo dice «a più di 18 m»). I **45 m** sono solo la quota d'entrata | Scena 11, M7-B |

**Quota.** Il drago entra a 45 m e poi resta a 19,5 m fra un turno e l'altro (canone di Jfs); scende a 9 m o meno solo per mordere. I PG volano a 18 m (12 in armatura media o pesante). Il calcolo qui sotto usa i 19,5 m e i 9 m dei morsi.

**Lo stato dei Doni è certo.** I tre Doni sono stati fatti (session-4 r.29 sul ramo `campaign-group-rumblingstone`): la deviazione della Corona è +1, il blast di Artemis è a 6d6, Hella ha il Rovo. La Corona +3 e l'Aura della Forgia Eterna arrivano dopo (Scena 12, 1372) e qui non ci sono.

## Tabella per PG

Legenda: **PUÒ** = dentro le regole del modulo e della scheda. **NON PUÒ** = fuori portata, oppure bloccato da una regola. Tutte le durate e le CD sono prese dalle schede.

### Thorik (Corona di Adamantio, Aegis Fang)

| Oggetto | Potere | Raggio / portata | Azione | CD / TS | Durata / usi | Contro il drago |
|---|---|---|---|---|---|---|
| Corona | Corona di Protezione: +1 deviazione alla CA (dopo il Dono a Hella) | personale | sempre attiva | — | sempre | **PUÒ**: +1 alla CA di Thorik, anche a quella di contatto. Contro il morso del drago cambia poco. |
| Corona | Consapevolezza della Pietra: +1 morale e +2 intuizione alla CA **solo su terra o pietra** | — | sempre attiva | — | sempre | **NON PUÒ** in volo: il bonus vale solo su terra o pietra naturale. Sulle mura può valere se la pietra è naturale (INFERRED, da verificare). |
| Corona | Volontà Adamantina: immunità a charme e compulsione su terra o pietra; +4 ai TS mentali | — | sempre attiva | — | sempre | **PUÒ** solo a terra o su pietra. |
| Corona | Manto di Pietra e Spirito: Mente Vuota (immune a mentale e divinazione, anche staccato da terra); RD 5/epico e malvagio sul portatore | personale | sempre attiva | — | sempre | **PUÒ**: il drago non entra nella mente di Thorik. La RD 5 è di Thorik, non sul drago. |
| Corona | Giudizio della Montagna (Smeraldo): terremoto 15 m, Riflessi CD 22, risparmia i nani designati | 15 m | azione standard | Riflessi CD 22 | 1 volta a settimana, 1.000 mo di gemma | **NON PUÒ** in quota in modo sicuro: il terremoto colpisce a terra. Se il drago vola, l'effetto sul volo non è chiaro: **INFERRED** (SRD Earthquake, non in cache, da verificare). |
| Corona | Risonanza con Aegis (sempre, solo Thorik): +2 sacro a tutti i TS; +1d6 sacro contro caotici o malvagi | personale | sempre con l'ascia | — | sempre | **PUÒ**: il drago è caotico malvagio (A.1). |
| Corona | Richiamo Ancestrale: Aegis torna in mano se è entro 30 m e Thorik è disarmato | 30 m | azione gratuita | — | 1 volta al giorno | **PUÒ** per riprendere l'ascia se il drago la fa cadere con la Ritornante. |
| Aegis Fang | +2 al colpo e ai danni, arma magica | — | — | — | sempre | **PUÒ** superare la RD 10/magia del drago (un'arma +2 è magica). |
| Aegis Fang | Ritornante: torna in mano a inizio del turno successivo se lanciata | gittata: valore non in scheda | azione standard | — | sempre | **PUÒ** lanciarla, ma la gittata non è scritta: **INFERRED**. |
| Aegis Fang | Dragondoom: +1d6 per ogni taglia sopra la Media contro i draghi | — | — | — | 3 volte al giorno | **PUÒ** `[CANONE — DM 2026-10-12, D61]`: è canone (`state.md` r.405 sul ramo; modulo, Scena 11). La Catena non la blocca. |
| Aegis Fang | Resistere all'energia: resistenza 10 a un tipo di energia (scelto da Thorik) | personale | azione gratuita | — | 1 volta al giorno | **PUÒ** contro il soffio acido: la resistenza 10 vale per ogni istanza di acido. Il soffio fa 16d4 (CD 31) e resta forte. |
| Aegis Fang | Cura ferite moderate: 2d8 + livello (max +10) | tocco | azione standard | — | 3 volte al giorno | **PUÒ** curare Thorik tra un passaggio e l'altro. Non cura altri PG. |
| Aegis Fang | Bane contro Fauci di Palude | — | — | Volontà CD 22 | 1 volta a scontro | **NON PUÒ** nulla: il bane vale solo contro Fauci. |
| Aegis Fang | Ego 14: l'arma può opporsi a Thorik | — | — | — | — | Un rischio di gioco, non un potere. Se Thorik rifiuta Hella, l'Ego può tirare l'opposizione. |

**Thorik e la gittata.** Thorik non vola (la sua scheda non ha volo). Per colpire il drago in quota deve essere salito (Tordek o Artemis) o usare la Ritornante a distanza (gittata non scritta, INFERRED).

### Tordek (Bracieri Gemelli di Moradin, Salto Fiammeggiante)

I numeri del salto sono nella sezione seguente. Qui gli altri poteri.

| Oggetto | Potere | Raggio / portata | Azione | CD / TS | Durata / usi | Contro il drago |
|---|---|---|---|---|---|---|
| Bracieri | Salto Fiammeggiante: vedi sezione «Il salto di Tordek» | vedi sotto | movimento | Riflessi CD 20 per l'anello di fuoco (#664) | 3 volte al giorno | **PUÒ** raggiungere il drago solo se è basso (vedi #664). |
| Bracieri | Anello di fuoco all'atterraggio: 2d6 fuoco | raggio 3 m dal punto di atterraggio | — | Riflessi dimezza, CD 20 | con il salto | **PUÒ** colpire il drago solo se vola dentro i 3 m dal punto di atterraggio. A 19,5 m di quota **NON PUÒ**. |
| Bracieri | Pugno Frana: 4d6 contundenti + Riflessi CD 19 o prono | colpo | azione standard | Riflessi CD 19 | 3 volte al giorno | **NON PUÒ** far cadere un drago che vola: il prono ha senso solo a terra. Sul round di terra (ali inchiodate dalle gru) **PUÒ**. |
| Bracieri | Tremore del Forgiatore: 6 m, creature a terra, Riflessi CD 18 | 6 m | standard | Riflessi CD 18 | 1 volta al giorno | **NON PUÒ** in volo: colpisce solo le creature a terra. |
| Bracieri | Colpi del Fuoco: 2d6 fuoco con spinta 1,5 m, Tempra CD 18 | mischia | standard | Tempra CD 18 | 3 volte al giorno | **PUÒ** a terra, se il drago atterra. Il fuoco non è immunità per il drago. |
| Bracieri | Frantumare (Shatter) dopo critico confermato, CL 13, CD 16 | sul nemico colpito | gratuita | CD 16 | 1 volta al giorno | **PUÒ** sul drago dopo un critico. Lo Shatter contro un drago fa 1d6 sonoro per CL su creature con parti cristalline: **INFERRED** per il drago, non ha parti cristalline. |
| Bracieri | Cariche di Devastazione: 3 cariche (4 con Benedizione), +2d6/+3d6/+4d6 di forza | colpo | — | — | all'alba | **PUÒ** colpire in mischia. Se la carica supera la RD 10/magia dipende dal fatto che il colpo sia magico: **INFERRED**. |
| Bracieri | Castigo del Drago: +2 al potenziamento e +2d6 contro i draghi (citato dalla scena) | — | — | — | — | **PUÒ** (come citato nella scena; il testo della scheda va verificato). |
| Bracieri | RD 5/adamantio | personale | sempre attiva | — | sempre | Solo sul portatore. |
| Cintura della Devastazione | — | — | — | — | — | **NON PUÒ** essere usata contro il drago: la scena la esclude. |

### Hella (Collana dei Semi Eterni, Durik)

| Oggetto | Potere | Raggio / portata | Azione | CD / TS | Durata / usi | Contro il drago |
|---|---|---|---|---|---|---|
| Collana | Corteccia del Guardiano (continuo) | personale | sempre attiva | — | sempre | **INFERRED**: il dettaglio è nella scheda `01_Collana_Radicata.html`, non nel `.md` letto. |
| Collana | Avatar della Radice: Ibrido Treant di taglia | personale | azione standard | — | 1 volta al giorno, all'alba | **PUÒ** diventare un bersaglio per il drago (la scena lo cita). La Collana **non** mitiga la vulnerabilità al fuoco di Hella. |
| Collana | Evocazione dei Guardiani: Durik (seme III, solo se distrutto) | — | azione standard | — | 3 volte al giorno | **PUÒ** evocare Durik. Durik per un'ora. Il seme III richiama Durik solo se distrutto. |
| Dono di Artemis | Rovo Eldritch: contatto a distanza 18 m, 2d6 (metà rovi, metà fuoco) | 18 m | azione standard | contatto | a volontà | **PUÒ** colpire il drago entro 18 m: a 19,5 m solo se Hella gli sta vicino in quota. Il Dono è fatto: Hella ha il Rovo. |

### Artemis (Ring of Chaotic Illumination, invocazioni)

| Oggetto | Potere | Raggio / portata | Azione | CD / TS | Durata / usi | Contro il drago |
|---|---|---|---|---|---|---|
| Anello | Ali d'Ombra: volo 18 m, manovrabilità buona, Attacco in Volo | personale | gratuita | — | a volontà | **PUÒ** volare 18 m per round. Quanti round servono per salire a 19,5 m da terra dipende dalla salita (SRD, volo tattico): **INFERRED**. Dalle mura (H 10-15 m) il drago è vicino. |
| Anello | Passo d'Ombra: Porta dimensionale fino a 18 m | 18 m a vista | movimento | — | 1 ogni 5 round | **NON PUÒ** all'alba: serve penombra o buio. |
| Anello | Luce di Lathander: Luce del Giorno (CL 15), raggio 18 m, 10 minuti; alleati +2 morale al colpo per 3 round | 18 m | rapida | — | 1 volta al giorno | **PUÒ** aiutare gli alleati nel raggio. Al drago non toglie niente. |
| Anello | Ombra di Mask: Invisibilità Superiore su sé e un alleato, 5 round | tocco | rapida | — | 1 volta al giorno | **NON PUÒ** contro il drago: il drago lancia *vedere invisibilità* prima di partire (A.1), e vede gli invisibili. |
| Anello | Dono dell'Unità: un alleato entro 9 m ottiene un'azione standard extra | 9 m | rapida | — | 1 volta al giorno | **PUÒ** a terra, con un alleato vicino. |
| Anello | Invocazione Tempesta di Fuoco: 8d6 fuoco, raggio 9 m, Riflessi CD 19 dimezza, alleati immuni | 9 m | standard | Riflessi CD 19 | 1 volta al giorno | **PUÒ** se il drago è dentro i 9 m dal punto scelto. Il drago non è immune al fuoco (immune solo ad acido). |
| Anello | Doppia Fiamma: resistenza al fuoco 10; *Eldritch Blast* +1d6 fuoco e +1d6 freddo | personale / blast | — | — | sempre | **PUÒ** aggiungere 1d6 fuoco e 1d6 freddo al blast. |
| Warlock | *Eldritch Blast*: 6d6 (Artemis ha donato un dado a Hella) | gittata: **non trovata nella cache SRD**, INFERRED | azione standard | — | a volontà | **PUÒ** colpire il drago entro la gittata. La gittata va verificata sulla scheda di Artemis. |
| Warlock | Dono di un dado a Hella | — | — | — | per sempre | Fatto (session-4 r.29): il blast è a 6d6. |
| Anello (crisi) | Poteri di crisi: scattano da soli se Artemis è trasformato | — | — | — | — | **NON PUÒ** usarli di proposito. Il DM li gestisce. |

**Un punto che tutti i PG devono sapere: la RD 10/magia.** La RD del drago si supera con colpi fisici magici di bonus +1 o più (Aegis +2 sì). Il danno da energia (fuoco, freddo, incantesimi) non passa dalla RD: è un'istanza di energia, non un'arma (regola SRD sulla riduzione del danno, da verificare in `combat.md` prima del tavolo). Quindi il fuoco di Artemis e di Hella non è frenato dalla RD. Il colpo senz'armi dei Bracieri, con gli antecedenti di magia, è **INFERRED**.

## Il salto di Tordek

Il salto non si calcola più qui: la fonte unica è la **#664** (thread R-172). Questo specchietto la rimanda e non ripete le tabelle, per non avere due versioni. Allineamento di questo file alla #664, scelta di Jfs:

- Punti di salto: **6-8** (non più 4-7). Nel caso della serata servono **7 punti**.
- Salto obliquo: avanti **(punti + ⌊punti/2⌋) × 1,5 m**, su **(punti − ⌈punti/4⌉) × 1,5 m**, cioè tre quarti del lungo e tre quarti dell'alto, per difetto al quadretto (scelta di Jfs, 16/12, MS-0461; 05b, «Il conto»). Supera la «metà» del 5/12, in vigore nella serata del 14/12.
- Con 7 punti: in obliquo 15 m avanti e 7,5 m su; dritto in alto 10,5 m, in lungo 21 m. Il colpo arriva alla portata sopra i piedi (SRD, *Reach*); nel salto in alto, da Medio (1,5 m) 12 m, con 6 punti 10,5 m e con 8 punti 13,5 m; da Grande (3 m) 13,5 m, 12 m e 15 m. L'attacco però si fa dopo l'atterraggio, non in cima al salto, e dopo il salto non c'è danno da caduta (Jfs, 5/12).
- CD dell'anello di fuoco all'atterraggio: **20** (non 18). I Riflessi CD 18 degli altri poteri dei Bracieri restano com'erano.
- Resta vero che a 19,5 m il drago è fuori portata; vale solo quando è basso.
- ⚠ Livello di Tordek: la #664 lo conta al 12° con 7 punti, `state.md` r.94 lo dà Guerriero 4 / Monaco 9 (13 livelli). È una card per Jfs; le conclusioni non cambiano (da Medio 12 m o 13,5 m, da Grande 13,5 m o 15 m, comunque sotto i 19,5 m).


## Cosa non si può fare

1. **Raggiungere il drago in quota con il salto di Tordek.** Il salto porta il colpo a 12 m da Medio e a 13,5 m da Grande con 7 punti (13,5 m e 15 m con 8 punti), e l'attacco si fa solo dopo l'atterraggio. Il drago a 19,5 m è fuori. Il modulo deve dire questo ai giocatori.
2. **Far cadere il drago che vola con Pugno Frana o con il Tremore.** Il prono e il Tremore colpiscono solo le creature a terra.
3. **Usare l'Ombra di Mask contro il drago.** Il drago vede gli invisibili con *vedere invisibilità*.
4. **Usare il Passo d'Ombra all'alba.** Serve penombra o buio.
5. **Usare il Giudizio della Montagna (Smeraldo) su un drago in volo.** L'effetto sul volo è da verificare (INFERRED).
6. **Usare la Consapevolezza della Pietra e la Volontà Adamantina in volo.** Sono legate a terra o pietra.
7. **Usare la Cintura della Devastazione.** La scena la esclude.
8. **Il Rovo di Hella oltre 18 m, e l'Anello oltre 18 m di volo per round.**
9. **Ferire con il fuoco un drago immune ad acido, se il drago fosse immune al fuoco.** Il drago nero non è immune al fuoco (solo ad acido): la limitazione è per il soffio, non per i PG.
10. **Eludere la RD 10/magia con colpi non magici** (Tordek con colpi senz'armi non magici).

## Domande aperte per Jfs

**1. Quota del drago.** Chiusa: 19,5 m fra un turno e l'altro, canone di Jfs; i 45 m sono solo l'entrata. Il salto di Tordek non ci arriva.

**2-5. Chiuse il 5/12 nella #664:** il tiro 40+ vale una decina in più (8 punti), la diagonale a 1 punto non si pone (minimo 6 punti), Tordek è Guerriero 4 / Monaco 9 con velocità 15 m, Forza +5 e Saggezza +4 (scheda 05 e 05c). Per i numeri fa fede la #664.
