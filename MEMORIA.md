# 🧠 MEMORIA — il lavoro su RumblingStone in un posto solo

> **Generata da `scripts/memoria.py`: non si scrive a mano** ([ADR-0087](plans/adr/ADR-0087-la-memoria-del-lavoro-e-generata.md)). Ogni riga viene da una fonte che ha la sua casa, e il link porta lì: si corregge la fonte, poi `python3 scripts/memoria.py`. La CI boccia questo file se resta indietro.

## Come si riparte, in una sessione nuova

```bash
git fetch --prune origin
python3 scripts/memoria.py --check      # questa pagina è allineata?
python3 scripts/decisioni_dm.py --check # le decisioni aperte
python3 scripts/fase1.py <file>         # sempre, prima di toccare
python3 scripts/memoria_storica.py --pr N  # la storia di una PR, di un ADR, di un tema
python3 scripts/piano_ripresa.py --rientro # dove il lavoro ha deviato dal piano
python3 scripts/piano_ripresa.py --ordine  # il prossimo nodo pronto (l'ordine di Jfs)
python3 scripts/piano_ripresa.py --stato   # lo specchietto: ondate, in corso, fermi
```

Poi si legge questa pagina dall'alto: prima cosa aspetta il DM, poi da dove riparte l'agente. Le regole di lavoro stanno in [`AGENTS.md`](AGENTS.md). Lo stato dei nodi di ripresa sta nel registro [`PIANO-RIPRESA-ORCHESTRATA.md`](plans/PIANO-RIPRESA-ORCHESTRATA.md) ([ADR-0161](plans/adr/ADR-0161-il-lavoro-rimasto-ha-un-registro-con-caselle-e-una-misura.md)), non nelle sezioni qui sotto.

## Aspetta il DM: 0 decisioni aperte

Fonte: le tabelle `decisioni-dm` dei piani, aggregate in [STATO-E-ORDINE §4](plans/STATO-E-ORDINE-DEI-PIANI.md). Si risponde col numero e il piano: *«CODA-SECONDO-LETTORE D2 sì»*.

| Piano | # | Ambito | Domanda |
|---|---|---|---|

### Revisioni della prosa da approvare: 0

Fonte: i documenti `REVISIONE-*.md` sotto `plans/scrittura/` che `ciclo_prosa.py applica` può ancora applicare. Ogni cartella ha un `LEGGIMI.md` con i passaggi interi.

Nessuna.

## ▶ In corso: da qui si riparte: 5

Fonte: [STATO-E-ORDINE §0](plans/STATO-E-ORDINE-DEI-PIANI.md), la lista viva.

| Cosa | Dove sta il dettaglio | Da dove si parte |
|---|---|---|
| **P01 · MASTER-DEF: A3 chiuso, D4 e D5 decise** (#259, ARC-08: il collo e l'ala nella presa di Thorik, ADR-0096) | [MASTER-DEF](plans/PIANO-MASTER-DEF-ARC08-ARC09-STANDALONE.md) A3 | merge della #259 quando il thread dà il via; poi S1-S4 |
| **P02 · AVVENTURE-COMMUNITY 7c**: D4-D6 decise dal DM il 2026-10-23 e applicate (ARC-08 allineato al Bestiario nella #286, possessivo vietato solo sul corpo, fronti e orologi canone da ARC-08). Resta il primo… | [AVVENTURE-COMMUNITY](plans/PIANO-AVVENTURE-COMMUNITY-2026-10.md) §Decisioni | il thread di ARC-08, col prossimo master |
| **P03 · ARC-07 riscritto con le norme nuove**, misurato contro le versioni di prima (tag `prima-rifacimento-arc07`), e l'handout del contratto del Seme da portare in `ARC07-HANDOUTS` | ADR-0093 · `/mnt/project-files/contratto-seme/` | il thread |
| **P04 · LLM locale, la prova del 12B sull'ASUS e del 26B sulla Dell** (gemma4 e4b bocciato, #234 su `main`) | [ADR-0089](plans/adr/ADR-0089-un-llm-locale-per-la-prosa-si-misura-prima.md) · `plans/scrittura/` | una PR nuova dal thread |
| **P16 · Le marcature rimaste nel contenuto**: rimisurate il 2026-11-04 con `inventory_inferred.py` corretto (righe di regola in «meta», note che vanno a capo contate): **240 aperte su `main`**, non 44 (il `grep` vedeva… | … | le card di ARC-08, poi un lotto per arco: ARC-07, ARC-09, il resto |

## 🙋 Aspetta il DM: 9

Fonte: [STATO-E-ORDINE §0](plans/STATO-E-ORDINE-DEI-PIANI.md), la lista viva.

| Cosa | Dove sta il dettaglio | Da dove si parte |
|---|---|---|
| **P06 · Accettare le ADR ancora «proposta»**: ADR-0090 (la partita sul ramo di gruppo nuovo, dal 2026-10-11), ADR-0094 (il giro si misura contro la versione di prima), ADR-0095 (correzione, verifica e seconda passata).… | `plans/adr/` | un sì o un no per ADR; l'agente cambia lo stato e la riga di CHANGELOG |
| **P07 · Le decisioni numerate dei piani**: resta solo RIPRESA-PR D2 (l'arte del Drappo: Gemini o la pipeline locale con FLUX.2 klein, da scegliere guardando 2-3 tavole, metodo del DM dell'8/11). Rimisurata il 2026-11-16… | §4, generata da `decisioni_dm.py` | rispondere col piano e il numero: *«RIPRESA-PR D2 A»* |
| **P08 · Le patch di `state.md` sul ramo di gruppo**, scritte e mai applicate (verificato su `ce34599`): il Bane di Aegis Fang contro Fauci (affresco A7); la Cintura della Devastazione a 4 cariche al giorno (lo stato dic… | `/mnt/project-files/ramo-di-gruppo-2026-11-05/` (serie unica 0001-0004, provata su `ce34599` il 2026-11-05: ingloba le… | `git am --3way` sul ramo `campaign-group-rumblingstone`, passi in `docs/how-to/GUIDA-PATCH-RAMO-DI-GRUPPO.md` |
| **P09 · Le domande di canone lasciate aperte dai thread di ARC-07 e ARC-08**: restano le domande 28-33 del giro 4 (non riverificate). Chiuse: i pf di Terros (348, deciso dal DM il 2026-11-13); *Virata* (si chiama «Virar… | `plans/esperimenti/giro4-arc07-2026-10-19/DECISIONI-DM.md` · `DEF-4` · `ARC08` | una risposta per domanda; l'agente le porta nei master in una PR |
| **P10 · Mappe, le scelte del DM**: texture e tessere nella pagina di scelta (R8, livello B), la prima immagine di ComfyUI (R4-quinquies), il giro di prova sui modelli 3D CC0 e lo zip Standard di Quaternius (R4-ter), il… | [RESA-ASSET](plans/PIANO-RESA-E-ASSET-DELLE-MAPPE.md) §8 · [COLLAUDO-MAPPE](plans/PIANO-COLLAUDO-E-GENERAZIONE-MAPPE.md) | DM; poi l'agente mette le tessere nel tema e rimisura |
| **P11 · I collaudi che solo il DM può fare**: l'import `.uvtt` in Foundry (INTEGRAZIONE, ~92%), il gate κ ≥ 0,6 (MISURA-EDITORIALE, ~90%), la prova del blocco dei segreti (PRATICHE PI-3), il collaudo del Drappo L9 al ta… | i piani | DM |
| **P12 · Immagini da Canva**: gli originali a piena risoluzione dei sette ritratti al posto delle copie da 533 × 800, e Skullcrusher nel cortile col cane di Hella sbagliato; con loro le immagini che le schede degli artef… | `07_…/Immagini/PROMPT-RITRATTI-E-TAVOLE-ARC07.md` §4 | esportare da Canva con lo stesso nome di file |
| **P14 · Le promozioni a stable** (ADR-0099): ruff e uv proponibili dal 2026-11-06, pytest-xdist dopo 14 giorni dal 2026-10-23 | [PIATTAFORMA](plans/PIANO-PIATTAFORMA-DI-SVILUPPO.md) | la card nel thread padre |
| **P29 · Le chat di Claude.ai, la parte che solo il DM può fare**: archiviare a mano le 24 chat del triage (nessuno strumento qui le raggiunge, né i loro allegati) e ripetere la ricerca dentro gli altri progetti di Claud… | triage chat 2026-10-23, «Note oneste» | archiviare; dire se esistono altri progetti RumblingStone |

## ⬜ Da fare, nell'ordine dei piani: 9

Fonte: [STATO-E-ORDINE §0](plans/STATO-E-ORDINE-DEI-PIANI.md), la lista viva.

| Cosa | Dove sta il dettaglio | Da dove si parte |
|---|---|---|
| **P19 · Il rilevatore dei box e le battute etichettate** (`> **2 di 3 — …**`): da riverificare se `misura_craft.box_read_aloud` le apre; se no, allargare l'apertura e rimisurare i residui | `scripts/misura_craft.py` | prima la prova su `DEF-4` (Balvar) |
| **P20 · Residui di stampa**: «Naviga i capitoli qui sopra» ancora stampato nel Palio (`PALIO-BOOKLET-INTRO.md`); l'ultima riga dell'indice dell'Abbazia sola a pagina 35; i residui d'apparato del Palio e del Drappo (… | §11.3 · CICLO-SESSIONE 2g | una PR di classe M |
| **P22 · L'ambiente riproducibile dentro la piattaforma**: A1-A3 di AMBIENTE (checksum nel registro, tre piattaforme, lock) vanno rimisurati contro ADR-0099, che ha già portato Python 3.13, i canali e i test una volta so… | [AMBIENTE](plans/PIANO-AMBIENTE-RIPRODUCIBILE.md) · [PIATTAFORMA](plans/PIANO-PIATTAFORMA-DI-SVILUPPO.md) | dire cosa di AMBIENTE è superato, poi A1 |
| **P23 · PRATICHE**: PI-6, PI-2, PI-5, PI-4 (dopo CICLO D6); PI-1 4i-3 aspetta la prima PR che resta indietro rispetto a `main` | [PRATICHE](plans/PIANO-PRATICHE-DI-INGEGNERIA.md) §5 e §8 | una PR ciascuno, in quest'ordine |
| **P24 · CICLO-DI-SESSIONE, la Fase 0** (D1-D7 decise il 2026-09-30): ripresa il 2026-11-27 senza il menu, 0a ADR-0068 → 0c i contratti → 1a+1b proposte → domande (ADR-0149). Il menu 3a/3b e 2g-bis in attesa, scelte di J… | [CICLO-SESSIONE](plans/PIANO-CICLO-DI-SESSIONE-E-MENU.md) §5 | 0a |
| **P25 · Il Drappo L9, la lettura a freddo**: lettore e playtester che non vedono il piano sul §2-bis, e un dry-run cronometrato | [DRAPPO](plans/PIANO-DRAPPO-DI-TARSILIA-STANDALONE-PF1E.md) Lotto 9 | due agenti a freddo, poi P11 |
| **P27 · I nomi dell'Elsir Vale rimasti nel testo di gioco**: il triage delle chat dice «sostituiti da Cannath», ma «Elsir» compare ancora in ~30 file di contenuto. Molte righe sono note d'adattamento e vanno tenute (REA… | triage chat 2026-10-23, chat 15 | censire le righe, separare note d'adattamento e finzione, correggere solo la finzione |
| **P30 · Gli altri archi senza testo, e cosa si è perso nell'import**: 06, 07, 10 senza perdite. D7-D12 decise dal DM il 2026-10-23 e la cronaca corretta (P30-b: partenza all'8° livello, appunti d'apertura giocati, chier… | [ARCHI-SENZA-TESTO](plans/RICERCA-ARCHI-SENZA-TESTO-2026-10.md) §5 | P30-a, le schede che mancano nel Bestiario |
| **P31 · I lotti ripresi dei sette piani fermi** (revisione del 27/11, uno alla volta): T9-bis (in corso nella #539) · D4 l'igiene dei prompt, annullato il 4/12 per scelta di Jfs (MS-0312) · M2.1 i 7 master marcati e il… | INDEX, righe dei sette piani · `/mnt/project-files/audit-settimanale/piani-fermi-2026-11-27/SINTESI.md` | T9-bis, poi M2.1 |

## 🟡 Fatto a metà: 0

Fonte: [STATO-E-ORDINE §0](plans/STATO-E-ORDINE-DEI-PIANI.md), la lista viva.

Nessuna.

## Fatto di recente: le ultime 12 righe del CHANGELOG

Fonte: [`plans/CHANGELOG.md`](plans/CHANGELOG.md), una riga per lotto chiuso.

| Data | Piano | Lotto | Esito |
|---|---|---|---|
| 2026-12-05 | AUTOMAZIONE-STATO-SESSIONI | R-147, S6 di `sincronia_giocato`: una cella con più INFERRED che ne chiude uno… | Prima `chiusure()` cercava la marca solo nelle righe nuove senza più campi aperti, e la cella della Corona (due INFERRED, uno chiuso con la marca del 3/12 e de… |
| 2026-12-05 | PIANO-RIPRESA-ORCHESTRATA | R-155, primo seguito: un kernel Kaggle si riguarda dai tempi veri di coda e di… | Jfs, 5/12: se Kaggle esegue ogni tre ore non ha senso guardarlo ogni ora. Registro condiviso, intervallo al 30% della fine stimata fra 2 e 60 minuti con jitter… |
| 2026-12-05 | PIANO-RIPRESA-ORCHESTRATA | R-157: `piano.yml` tenta quattro volte al giorno fuori dal minuto 0 (05:17, 06:… | Una corsa scartata da GitHub non dà errore: si ritenta con altri cron e il controllo idempotente legge le corse riuscite di oggi dall'API. 12 test passano. La… |
| 2026-12-05 | PIANO-RIPRESA-ORCHESTRATA | R-156: `--diff-nodo --main` non conta i nodi arrivati da main, e `piano.yml` lo… | 96 test di `test_piano_ripresa.py`, uno nuovo per i tre casi; verso main il controllo non cambia. La #633 vede l'eccezione dopo aver ripreso main. |
| 2026-12-04 | LEVEL-DESIGN-E-INQUADRATURA | ADR-0019 §1-bis: deroga per FLUX 3 Image Klein (licenza FLUX Kommunity, commerc… | Obblighi accettati: provenienza, filtri, dichiarazione AI, niente ridistribuzione dei pesi, soglia da riaprire. Giudizio dei fogli ciechi a Jfs. |
| 2026-12-04 | PIANO-RIPRESA-ORCHESTRATA | R-152, quarto seguito: la scala dei modelli ha anche lo sforzo, torna al minimo… | Jfs, 4/12: salire solo con errori, tornare al minimo finita la parte del task. Un gradino per errore di fila, prima sforzo poi modello; `--riepilogo` conta se… |
| 2026-12-04 | PIANO-RIPRESA-ORCHESTRATA | R-152, terzo seguito: le bozze per scelta non ricevono il via e la CI del ramo… | Al primo giro dopo la #630 la sveglia proponeva il via per #424, #559 e #601, tenute in bozza da Jfs, e credeva alla CI verde di `list_prs` per la #629, rossa… |
| 2026-12-04 | LEVEL-DESIGN-E-INQUADRATURA | D4 annullato per scelta di Jfs: i 12 file di `campaign/ai-media-prompts/` torna… | Jfs, 4/12: «ripristina tutto altrimenti allucini di più». Revert del solo commit 76d76b8b. Restano com'erano ADR-0015 §5 (divieto di `by <nome>` e artisti vive… |
| 2026-12-03 | PIANO-PIATTAFORMA-DI-SVILUPPO | R-016, ADR-0160 segnata «superata in parte» da ADR-0168 e questione aperta di A… | Restano validi Headroom scartata e la finestra di compattazione; superati il piano A/B di Serena e la stima di 3,6k token fissi (costo reale circa +53). Solo d… |
| 2026-12-03 | PIANO-RIPRESA-ORCHESTRATA | R-155, Modal e Lightning escono dall'orchestratore (chiedono la carta), Kaggle… | Restano Kaggle e ZeroGPU; cancellata la cartella delle app Modal; 43 test verdi; prova vera su Kaggle con un kernel minimo, esito completo |
| 2026-12-03 | PIANO-RIPRESA-ORCHESTRATA | R-155, il controllo settimanale dei motori GPU entra nel job del lunedì | Jfs ha scelto su card «Sì, nel job del lunedì»: `gpu_orchestra.py controllo-settimanale` gira nel job `lunedi`, mette rapporto e proposte nel riepilogo della i… |
| 2026-12-03 | PIANO-RIPRESA-ORCHESTRATA | R-054, DES di Thorik 14 → 12 → 10 nelle pagine Corona a due e tre gemme | Scelta di Jfs del 3/12: base 14, ora 10; corrette quattro righe e una nota. |

## Le misure che si portano dietro

- **Decisioni**: 0 aperte, 326 chiuse (`decisioni_dm.py`).
- **Memoria storica**: 320 voci, l'ultima MS-0320 del 2026-12-05 (`memoria_storica.py`, ADR-0127).
- **Prosa**: 11 revisioni applicate, segnalazioni -28, MQM +2.52 punti (`ciclo_prosa.py registro`).

## Dove vive ogni cosa

| Cosa | Casa unica |
|---|---|
| Lo stato del mondo di gioco | [`campaign/state.md`](campaign/state.md), e il canone si scrive sul ramo del gruppo (ADR-0007) |
| Cosa si fa e in che ordine | [STATO-E-ORDINE §0](plans/STATO-E-ORDINE-DEI-PIANI.md) |
| Le decisioni del DM | le tabelle `decisioni-dm` dentro ogni piano (ADR-0047) |
| Cosa è successo | [`plans/CHANGELOG.md`](plans/CHANGELOG.md) |
| Che piani esistono | [`plans/INDEX.md`](plans/INDEX.md) |
| Perché si è deciso così | [`plans/adr/`](plans/adr/) |
| Cosa sapevano le sessioni prima, la storia dietro una scelta | [`plans/MEMORIA-STORICA.md`](plans/MEMORIA-STORICA.md), si cerca con `scripts/memoria_storica.py` (ADR-0127) |
| Il lavoro che non è ancora su `main` (PR, rami, cartelle dei thread) | [`plans/LAVORO-IN-CORSO.md`](plans/LAVORO-IN-CORSO.md), istantanea dal registro `plans/lavoro-in-corso.json`: `python3 scripts/lavoro_in_corso.py --fetch` (ADR-0157) |
| Le norme e chi le misura | [`skills/REGISTRO-NORME-EDITORIALI.md`](skills/REGISTRO-NORME-EDITORIALI.md) |
| Le regole per gli agenti | [`AGENTS.md`](AGENTS.md) |
| Questa pagina | `scripts/memoria.py`, mai a mano |
