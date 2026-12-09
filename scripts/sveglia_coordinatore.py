#!/usr/bin/env python3
"""La sveglia del coordinatore: dai thread aperti ricava le azioni da fare, senza farle.

Un coordinatore che lancia thread in parallelo ne perde il filo: quelli che hanno
finito restano aperti, quelli fermi da un limite d'uso non ripartono, quelli che
consumano quando la quota è alta non si fermano. Questo script legge lo stato
(l'elenco dei thread, le istantanee delle sessioni, il piano, la memoria storica,
la coda, il registro delle finestre) e stampa una lista di azioni. Non chiama
nessuno strumento: le azioni (`risolvi`, `riprendi`, `programma`, `pausa`,
`emergenza`, `via`, `prosegui`, `sbloccato`, `fermo_da`) le esegue chi lo lancia, con i suoi strumenti. Non conosce nessun
progetto: percorsi e regole arrivano da argomenti o da un JSON di configurazione.

Uso:
  python3 sveglia_coordinatore.py --threads FILE... [--sessioni FILE...] [--piano FILE]
        [--memoria-storica FILE] [--coda DIR] [--registro FILE] [--urgenti ID_O_TITOLO,...]
        [--non-urgenti ID_O_TITOLO,...] [--prs FILE] [--git FILE] [--letture FILE_O_DIR...]
        [--stato-compito FILE] [--giri FILE [--scrivi-giro]] [--config FILE] [--ora ISO] [--json]
  python3 sveglia_coordinatore.py --giri FILE --eseguite CHIAVE,...   # azioni del giro eseguite
  python3 sveglia_coordinatore.py --check-giri FILE   # esce 1 se il registro è fermo o ha pendenti
  python3 sveglia_coordinatore.py --check-nodi FILE   # esce 1 se un thread è senza nodo in due giri di fila
  python3 sveglia_coordinatore.py --giri FILE --accetta-giri JSONL    # righe da fuori, validate
  python3 sveglia_coordinatore.py --installa DIR      # copia autonoma con l'hash in testa
  python3 sveglia_coordinatore.py --check-copia FILE  # esce 1 se la copia è vecchia

Ingressi (tutti accettano JSON puro, JSONL o testo con JSON dentro):
  --threads FILE...   l'elenco dei thread: lista, o {threads: [...]}; ogni thread ha id,
                      title, state (working, blocked, review_ready, done, failed, stopped)
                      e l'ultima attività. Facoltativi: session_id, last_error, status_detail,
                      rate_limit_info, resolved. Più file si uniscono per id: vince l'ultima
                      attività più recente, a pari attività il file dato dopo.
  --prs FILE          le PR (list_prs): lista o {pull_requests: [...]}; ogni PR ha number, title, state
                      (draft, open, merged, closed, anche maiuscolo), url e, facoltativi, ci_rollup_state
                      (SUCCESS, PENDING, FAILURE, ERROR) e session_id. Si abbinano al thread sul suffisso
                      del session_id («session_X» e «cse_X» hanno lo stesso X). Facoltativo: senza, nulla cambia.
  --git FILE          i rami delle PR letti con gh api: {rami: [{pr, head_ref, draft, ci, ultimo_commit,
                      avanti_di, indietro_di, mergeable_state?, title?, url?, session_id?}]}. ci SALTATI
                      (solo check skipped/neutral) non è verde; mergeable_state dirty: mai via. Una PR che c'è solo qui (list_prs
                      troncato) entra lo stesso: il session_id viene da una PR di list_prs con lo stesso ramo.
  --letture FILE...   read_thread di un thread ({thread_id, messages}), file o cartelle di .json: per le card,
                      per il lavoro dichiarato («Resta:», «Stato:»), per la PR attesa e per la riga «Nodo:».
                      Date le letture, un thread risolvibile senza la sua dà `manca`, non `risolvi`.
  --stato-compito FILE il registro di stato_compito.py (JSONL: ora, sessione, evento stato|eluso|...):
                      per l'azione `stato` (R-160). Un file che non c'è è un registro vuoto.
  --giri FILE         il registro dei giri (JSONL): righe {tipo: giro, ora, trovate, pendenti} e
                      {tipo: eseguite, giro, ora, chiavi}. Solo chiavi (tipo:#pr, tipo:id), mai titoli o testo.
  --sessioni FILE...  istantanee di una sessione ({ccr: {...}}): servono per il limite d'uso
                      (rate_limit_info.status/resetsAt, post_turn_summary.status_detail).
                      Si abbinano al thread per session_id, per id o per titolo.
  --piano FILE        un registro a caselle: righe `- [x] **R-nnn** titolo` e, sotto, i campi
                      `Thread: titolo` e `Visto: #PR · SHA · data · chi`.
  --memoria-storica FILE   voci `### MS-nnnn` con `- **PR:** #n` e `- **Nodo:** R-nnn`.
  --coda DIR          un file .md per thread, nome = titolo (anche scritto per esteso: si confronta la forma
                      slug, minuscolo senza accenti e trattini): «Fissare lo standard» -> fissare-lo-standard.md.
                      Una riga «Origine: thread «Titolo»» dà al file anche quel titolo (solo un titolo esatto
                      fra « », mai una frase che somiglia). I nodi si leggono dalle righe «Nodo: R-nnn» e da
                      «(nodo R-nnn)» nell'Origine: sono l'ultima fonte di nodo (R-140), dopo il campo Thread
                      del piano, la riga «Nodo:» nei messaggi e il titolo della PR.
  --registro FILE     il registro delle finestre del piano (righe `{"tipo": "finestre", ...}`,
                      come lo scrive contatore_token.py): per il gradino di pausa.

Azioni (testo e --json), ognuna con tipo, thread, motivo e prove:
  risolvi    il thread è done/review_ready, il suo unico nodo è [x] con Visto (PR o SHA con una lettera
             a-f) e c'è una voce di memoria storica che cita il nodo, o la PR del Visto se la voce non
             ha un campo Nodo; oppure un file di coda. Un thread senza nodo si chiude solo col file di
             coda. Una voce con `Nodo: nessuno` o altri nodi non prova nulla. Se manca una prova, o il
             thread è in più nodi: `manca`, con l'elenco, mai `risolvi`.
  riprendi   failed/stopped per un limite d'uso, reset + margine passato, gradino 0 o non valutabile.
  attendi    il limite è passato ma il gradino è a/b/c: non riparte (`quando`: il reset di quella finestra).
  programma  il reset è nel futuro: `quando` è l'ora UTC per send_later; sopra soglia è il più tardo
             fra il reset del thread e quello della finestra sopra soglia.
  pausa      gradino b: i thread working non urgenti, fino al reset (`quando`).
  emergenza  gradino c (cinque ore da 0,90): i thread working non urgenti da interrompere.
  via        (solo con --prs) «dai il via / riavvia». Una PR aperta (draft/open), del piano (il titolo ha un
             id di nodo, con confini, e con --piano il nodo esiste nel piano) o abbinata a un thread, quando:
             (a) il thread manca, è risolto o non è attivo e la CI è SUCCESS: `gesto` = merge; oppure (b) il
             thread non è attivo da più di `attesa_via_min` minuti, anche con CI non verde: `gesto` = riavvia.
             Attivo = non risolto, working, status_category ≠ review_ready, ultima attività entro
             `attesa_via_min` minuti. Mai `via` per un thread blocked (con PR verde: `manca`, serve una
             persona), per PR merged/closed, né per un thread failed/stopped per un limite d'uso
             (riprendi/programma/attendi), né per una PR dirty (in conflitto con main: `saltati`). Una PR
             senza session_id non si abbina: `manca`. Un thread
             done/review_ready con la PR ancora aperta non si risolve: è `via`. Con list_prs troncato, un
             thread finito senza PR visibile è `manca` («rilancia list_prs con limit più alto»).
             Campi: gesto, consuma, thread, thread_id, pr, url, ci, nodo, attesa_min, motivo, prove,
             messaggio (`messaggio_via`; null senza thread) e posizione. Un «riavvia» a gradino ≠ 0 o non
             valutabile ha consuma=true. Il merge lo fa il coordinatore col suo strumento, nell'ordine di
             `posizione` (prima `Ordine:` del nodo nel piano, poi il numero di PR), uno alla volta: la
             prima è «prima in coda». `via` non avvia thread nuovi: non dipende dal gradino.
             Un thread blocked con PR verde da più di `attesa_via_min` minuti (dall'ultimo commit, se --git
             lo dà) è `via` con `etichetta` «via o rispondi»; così ogni `merge` che aspetta da più di
             `attesa_via_min`. Con --git: niente `via` per una PR il cui thread va riavviato o chiuso.
  riavvia    (con --git) il thread è working, non aspetta una risposta (status_category ≠ need_input,
             review_ready) e il ramo della PR non riceve commit da più di `attesa_commit_min` (90) minuti,
             anche se il thread scrive messaggi. Campi: pr, url, attesa_min, consuma, messaggio_commit.
  chiudi     (con --git) il ramo della PR non ha commit fuori da main (avanti_di 0): si chiude la PR o
             si risolve il thread. Mai un merge.
  inoltra    (con --letture) l'utente ha risposto a card (decide con chosen_by) e da allora il thread
             non ha scritto niente di suo (un messaggio ricevuto non conta) per più di `attesa_via_min`
             minuti: `scelte` (domanda, etichetta scelta) e `messaggio` da mandare al thread.
  riproponi  (con --letture) una card senza risposta da più di `attesa_via_min` minuti: `card`, `domanda`.
  stato      (con --stato-compito FILE, il registro di stato_compito.py) un thread working con session_id
             che nelle ultime `stato_max_min` (120) ore-minuti non ha dichiarato il proprio Stato (evento
             «stato» della sua sessione), o che dall'ultimo Stato ha eluso il hook (evento «eluso»):
             `messaggio` (`messaggio_stato`), `elusi`, `ultimo_stato`. Regola di R-160.
  eluso      (con --stato-compito) un thread non risolto la cui sessione ha eluso il hook dello Stato
             (evento «eluso») nelle ultime `eluso_ore` (24) ore: `elusi`, `ids` (i file in
             plans/stato-compito/elusi/), `messaggio` (`messaggio_eluso`). È l'allarme di R-160 ed entra
             fra le azioni trovate del giro.
  avvia      (R-140, passo e; con --piano) un nodo pronto del piano (stato [ ], Dip tutte [x], Resp non di Jfs né del
             coordinatore, nessun thread, nessuna PR aperta, nessun avvio recente nel registro, nessuna PR già su main)
             da avviare come thread nuovo: `nodo`, `catena` (gli agenti fra apici nel Resp), `istruzioni` con la riga
             «Nodo: R-nnn» da sola. Solo con `avvio` true, al più `avvia_per_giro` (2) per giro e mai oltre
             `avvia_max_paralleli` (4) thread working (review_ready e need_input non tengono un posto).
  visto      (R-140; con --piano e --memoria-storica) un nodo pronto con una voce di memoria storica che lo cita e una
             PR già unita, senza Visto e senza thread working: se i Criteri sono veri e la PR lo chiude, si scrive il
             Visto (`comando`). Al più `visto_per_giro` (5) per giro. Così i nodi, i thread e le milestone si aggiornano.
  collega    (R-140; con --piano) un thread senza nodo, o una PR aperta il cui titolo e il cui thread non hanno un
             nodo: `modo` esistente (il nodo più somigliante), nuovo (`nodo_proposto`, il prossimo id libero) o
             superato (finito o fermo da `superato_ore` senza nodo né PR). `messaggio` per il thread. Al più
             `collega_per_giro` (4) per giro, i più vecchi prima.
  riproponi  (R-140) ciò che aspetta Jfs non si salta: una card senza risposta, o una PR in `aspetta_jfs` senza card, dà
             `riproponi` verso il coordinatore con `domanda`, `opzioni`, `consigliata` e `motivo_consigliata` (la scheda
             della card, o una generata con `generata` true), da portare a Jfs su card (ADR-0158); poi la coda passa
             alla PR successiva. Una scheda già portata (--eseguite riproponi:ID=msg:...) torna ogni `riproponi_ore` (6) e
             compare sempre nel riepilogo `attesa_jfs` dell'esito.
  non_provata (R-140) un'azione segnata eseguita con una prova (--eseguite CHIAVE=PROVA) che nei due giri dopo non ha
             lasciato effetto: thread ancora aperto, PR ancora aperta, nessun movimento nel thread, nodo senza thread
             o senza Visto. Resta aperta (chiave `np_tipo:id`). «Eseguita» da sola non chiude niente.
  allarme    (con --giri) l'ultimo giro è più vecchio di `giri_max_min` (40) minuti.
  non_eseguita (con --giri) un'azione dell'ultimo giro che nessuno ha segnato con --eseguite.
  prosegui   (R-140) un thread done/review_ready senza card aperte e senza PR aperta che ha dichiarato
             lavoro che resta: nell'ultimo messaggio di testo una riga «Resta:» non vuota (niente, nessuno,
             nulla contano vuoti) o una riga «Stato:» che dice che prosegue, resta, manca, è in corso; oppure
             l'ultimo evento «stato» della sua sessione in --stato-compito ha `resta` non vuoto. Vince su
             `risolvi`: un thread con lavoro dichiarato non si chiude. Solo se fermo da più di
             `attesa_via_min`. Una card senza risposta: il thread va in `saltati`, mai `risolvi`.
  sbloccato  (R-140) un thread done/review_ready che non si può risolvere, o blocked senza card aperte, e
             fermo da più di `attesa_via_min`, quando quello che aspettava è arrivato: negli ultimi tre
             messaggi di testo aspetta una PR #N che è unita (citata da una voce di memoria storica o merged
             in --prs), oppure il suo nodo è aperto e tutte le sue Dip sono [x]. `messaggio_sbloccato`.
  riprendi   (R-070) anche un failed/stopped senza limite d'uso riconoscibile, fermo da più di
             `ripresa_senza_limite_ore` (2): `perche` = senza_limite, `r070` = true,
             `messaggio_ripresa_senza_limite`. Più giovane: in `saltati`.
  fermo_da   (R-070) un thread non risolto e non working, fermo da più di `fermo_da_ore` (24), che non ha
             nessuna azione con un gesto: `eta_ore`, `nodi`, `fonte_nodo`, `aspetta`. È un gesto.
             Il nodo di un thread viene dal campo Thread del piano, poi da una riga «Nodo: R-xxx» nei suoi
             messaggi (--letture), poi dall'id di nodo nel titolo di una PR abbinata per sessione.
  manca      una prova o un dato non c'è o non torna (reset di testo e JSON discordi, reset senza fuso,
             titolo di sessione ambiguo, reset della finestra assente): nessun gesto.
Il reset di un thread fermo viene dalla finestra che limita: una con status ≠ allowed, poi rateLimitType,
poi il massimo dei reset noti. I thread blocked sono lasciati stare («serve una persona»).
Urgente: un thread in review_ready, un id o titolo di --urgenti, un thread senza nodo nel piano,
un nodo non chiuso con `Urgenza: high` o con `Ordine:`. --non-urgenti dichiara fermabile un thread
(anche senza nodo); --urgenti vince.

Avvio: `avvio` (true/false) e `avvio_motivo` nell'esito, «NESSUN AVVIO: motivo» nel testo. Si avvia
solo a gradino 0; col gradino non valutabile non si avvia (fallisce chiuso).

Gradino: 0 sotto soglia, a sopra soglia, b a soglia + margine, c cinque ore >= 0,90, con le
stesse soglie di contatore_token.py (settimana 0,70, cinque ore 0,75). La lettura più
vecchia di `finestre_eta_max_min` (30), o osservata più di un minuto nel futuro, non conta: l'avviso
lo dice e non si ferma nessuno. Senza --registro si usa «registro» di --config; se manca anche
quello, avviso ATTENZIONE e nessun avvio.

Configurazione (--config, JSON; le chiavi che iniziano per `_` sono commenti; non si legge
nessun file da solo, quindi in questo repo si passa `--config plans/contesto/consumi.json`).
I DEFAULT sono quelli di questo repo (id dei nodi `R-nnn`, campi `Thread`/`Visto`/`Urgenza`/`Ordine`,
voci `MS-nnnn`): un altro progetto li cambia con id_nodo_regex, campo_thread, campo_visto,
campo_urgenza, campo_ordine, prefisso_ms, campi_piano. Altre chiavi: soglia_settimana, soglia_cinque_ore,
gradino_b_margine, gradino_c_cinque_ore, finestre_eta_max_min, stati_risolvibili, messaggio_ripresa,
attesa_via_min (20), messaggio_via, attesa_commit_min (90), messaggio_commit, messaggio_inoltra,
giri_max_min (40), stato_max_min (120), messaggio_stato, eluso_ore (24), messaggio_eluso,
ripresa_senza_limite_ore (2), messaggio_ripresa_senza_limite, messaggio_prosegui, messaggio_sbloccato,
fermo_da_ore (24), bozze_per_scelta (PR in bozza per scelta: niente `via` finché restano bozze),
margine_reset_s, registro (il registro delle finestre, se manca --registro). Il file di
contatore_token.py va bene com'è.

Ogni azione ha `chiave` (tipo:#pr o tipo:id). Con --scrivi-giro le chiavi delle azioni con un gesto
(non manca, attendi, allarme, non_eseguita) vanno nel registro come `trovate`, e le `non_eseguita` del
giro prima come `pendenti`; chi esegue un'azione la segna con --eseguite, che accetta sia le
trovate sia le pendenti dell'ultimo giro.

Prove (R-140): `--eseguite CHIAVE=PROVA,...` rifiuta una chiave senza prova. Prove: msg:ID (messaggio al thread),
stato:ID (thread risolto), pr:N (PR unita o chiusa), nodo:R-nnn, visto:R-nnn, salto:motivo (non eseguita). La sveglia
cerca l'effetto nel giro dopo (esito `prove`: verificate, fallite, in_verifica, saltate). La coda dei merge salta le
PR che aspettano Jfs (`aspetta_jfs` in --config, o una card senza risposta nel loro thread) e le ricorda come `sospese`
nel giro, con `non_provate` e `avanzamento` (conti di nodi e milestone, solo numeri). `--misura FILE` conta per giorno
giri, azioni ripetute, segnate con e senza prova, avvii e visti. `--milestone FILE` (milestone_pronte.py --json) aggiunge
la prontezza ai conti per milestone del campo `Milestone` dei nodi.

Codici d'uscita: 0 nessuna azione, 1 almeno un'azione, 2 input illeggibile (o copia non verificabile).
--check-giri: 0 registro vivo e senza pendenti, 1 vuoto, fermo da più di giri_max_min o con pendenti.
--check-nodi: 0 se nessun thread è senza nodo negli ultimi due giri (o se non c'è storia), 1 se uno lo è in
entrambi. Con --piano l'esito elenca i `senza_nodo` (thread non risolti senza nodo, con il nodo più somigliante
e il punteggio, o «proporre un nodo nuovo con una PR sul piano» sotto `soglia_proposta_nodo`): è un suggerimento,
non scrive nel piano. Il codice d'uscita della sveglia non cambia: 1 resta «ci sono azioni».
Canale: unstable (ADR-0099). Solo stdlib; un file solo, gira con `python3 -I` da una copia.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path

QUI = Path(__file__).resolve()
NOME = "sveglia_coordinatore.py"
INTESTAZIONE = "# copia di scripts/sveglia_coordinatore.py, sha256 "

DEFAULT = {
    "soglia_settimana": 0.70,
    "soglia_cinque_ore": 0.75,
    "gradino_b_margine": 0.05,
    "gradino_c_cinque_ore": 0.90,
    "finestre_eta_max_min": 30,
    "stati_risolvibili": ["done", "review_ready"],
    "messaggio_ripresa": "Il limite d'uso è passato: riprendi il lavoro da dove ti eri fermato, senza rifare i passi già fatti.",
    "margine_reset_s": 60,
    "registro": None,
    "attesa_via_min": 20,  # minuti oltre i quali un thread fermo con la PR aperta aspetta il via
    "messaggio_via": ("La tua PR è verde e aspetta il via: allinea il ramo a main se serve, controlla la CI e, "
                      "se il piano lo prevede, mettila in auto-merge; altrimenti dimmi che cosa manca."),
    "attesa_commit_min": 90,  # minuti senza commit sul ramo della PR oltre i quali un thread working si riavvia
    "messaggio_commit": ("Il tuo ramo non riceve commit da troppo tempo, anche se scrivi messaggi: fai commit e "
                         "push del lavoro fatto, oppure dimmi che cosa ti blocca."),
    "messaggio_inoltra": "Jfs ha risposto alle tue card, ma da allora non sei ripartito. Le scelte:",
    "giri_max_min": 40,  # minuti oltre i quali il registro dei giri è fermo: allarme
    "stato_max_min": 120,  # minuti oltre i quali un thread working senza Stato dichiarato riceve `stato`
    "messaggio_stato": ("Non trovo il tuo Stato del compito nel registro: dichiaralo con "
                        "`python3 scripts/stato_compito.py dichiara NODO --fatto ... --in-corso ... --resta ...` "
                        "(percentuale calcolata dai criteri del nodo) e riportalo nella tua prossima risposta."),
    "eluso_ore": 24,  # ore in cui un «eluso» del hook dello Stato resta un allarme nel giro (`eluso`)
    "messaggio_eluso": ("Hai chiuso un turno senza Stato del compito dopo tre richiami: il file in "
                        "plans/stato-compito/elusi/ va committato col prossimo push e la CI della PR resta rossa "
                        "finché non lo saneremo con `stato_compito.py sana ID --motivo ...`. Dichiara ora il tuo Stato."),
    "bozze_per_scelta": [424, 559, 601],  # PR in bozza per scelta del DM: nessun `via` finché restano bozze
    "tolleranza_testo_s": 300,  # testo e JSON dello stesso reset: il testo arriva all'ora o al minuto
    # i thread fermi di qualunque età (R-140, R-070): nessuno resta ad aspettare in eterno
    "ripresa_senza_limite_ore": 2,  # ore oltre le quali un failed/stopped senza limite d'uso riceve `riprendi`
    "messaggio_ripresa_senza_limite": ("Il tuo thread è fermo da ore e non per un limite d'uso: riprendi da dove ti "
                                       "eri fermato, senza rifare i passi già fatti; se ti blocca qualcosa, dimmi che cosa."),
    "messaggio_prosegui": ("Hai dichiarato lavoro che resta, ma il thread è fermo: prosegui con quello che hai "
                           "scritto in «Resta», oppure dimmi che cosa ti blocca."),
    "messaggio_sbloccato": ("Quello che aspettavi è arrivato: riprendi il lavoro da dove ti eri fermato, senza "
                            "rifare i passi già fatti."),
    # R-140, passo e: il giro avvia i nodi pronti, chiude con prova, salta chi aspetta Jfs
    "riproponi_ore": 6,  # una card o una PR che aspetta Jfs si riporta al coordinatore una volta ogni tante ore
    "passo_e": True,  # avvia, visto e collega: false li spegne (le prove e la coda saltata restano)
    "avvia_max_paralleli": 4,  # thread working insieme (da 2 a 4, Jfs 3/12); sopra, nessun `avvia`
    "avvia_per_giro": 2,  # nodi avviati al più per giro: si sale piano
    "visto_per_giro": 5,  # nodi con la PR su main proposti per il Visto a ogni giro
    "collega_per_giro": 4,  # thread e PR senza nodo a cui scrivere per giro
    "avvia_attesa_min": 60,  # minuti in cui un `avvia` eseguito conta come thread già partito
    "prova_attesa_min": 5,  # minuti dopo --eseguite prima di verificare l'effetto sul giro successivo
    "superato_ore": 48,  # ore oltre le quali un thread finito senza nodo e senza PR è «superato»
    "aspetta_jfs": [],  # PR (numeri) che aspettano una scelta di Jfs: la coda di merge le salta
    "campo_milestone": "Milestone",
    "milestone_rilasciate": [],  # milestone già rilasciate: un nodo aperto su una di esse è un'eccezione
    "resp_non_avviabili": r"^\s*(Jfs|coordinatore)\b|Jfs (su card|sceglie)",
    "fermo_da_ore": 24,  # ore oltre le quali un thread fermo senza nessun gesto diventa `fermo_da`
    "soglia_proposta_nodo": 0.45,  # somiglianza (coseno sulle parole) sotto cui un thread senza nodo non ha candidato
    # i default di questo repo (RumblingStone): un altro progetto li cambia in --config
    "id_nodo_regex": r"R-\d+",
    "campo_thread": "Thread",
    "campo_visto": "Visto",
    "campo_urgenza": "Urgenza",
    "campo_ordine": "Ordine",
    "prefisso_ms": "MS-",
    "campi_piano": ["Resp", "Dip", "Dal", "Fonte", "Padre", "Visto", "Thread", "Card", "Budget", "Ramo",
                    "Canale", "Urgenza", "Ok", "Promozione", "Ordine", "Milestone"],
}
STATI = {"working", "blocked", "review_ready", "done", "failed", "stopped"}
RE_LIMITE = re.compile(r"\b(usage|weekly|five[- ]?hour|5[- ]?hour|session|rate)[ -]?limit\b|"
                       r"\blimit\b[^.\n]{0,40}\b(reached|hit|exceeded)\b|\bhit your[^.\n]{0,20}\blimit\b|"
                       r"\bout of (usage|credits)\b", re.I)
MESI = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


class ErroreInput(ValueError):
    """Input illeggibile o incompleto (codice d'uscita 2)."""


# ---------------------------------------------------------------- tempo

def _ora(testo: str | None) -> datetime:
    if not testo:
        return datetime.now(timezone.utc)
    try:
        d = datetime.fromisoformat(str(testo).strip().replace("Z", "+00:00"))
    except ValueError as e:
        raise ErroreInput(f"ora illeggibile: {testo!r} ({e})") from e
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def _iso(d: datetime) -> str:
    return d.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _epoca(v) -> datetime | None:
    if isinstance(v, (int, float)) and v > 0:
        return datetime.fromtimestamp(v / 1000 if v > 1e11 else v, timezone.utc)
    return None


def reset_da_testo(testo: str, ora: datetime) -> tuple[datetime | None, bool]:
    """«resets Dec 9, 7am (UTC)» -> (datetime UTC, False). Senza fuso -> (None, True); senza reset -> (None, False)."""
    m = re.search(r"resets?\s+(?:(?:on\s+)?([A-Za-z]{3})[a-z]*\s+(\d{1,2}),?\s+)?(?:at\s+)?(\d{1,2})(?::(\d\d))?\s*(am|pm)"
                  r"(?:\s*\(?(UTC|GMT|Z)\)?)?", testo, re.I)
    if not m:
        return None, False
    if not m.group(6):
        return None, True
    h = int(m.group(3)) % 12 + (12 if m.group(5).lower() == "pm" else 0)
    minuti = int(m.group(4) or 0)
    try:
        if m.group(1):
            mese = MESI.get(m.group(1).lower())
            if not mese:
                return None, False
            d = datetime(ora.year, mese, int(m.group(2)), h, minuti, tzinfo=timezone.utc)
            return (d.replace(year=d.year + 1) if d < ora - timedelta(days=180) else d), False
        d = ora.replace(hour=h, minute=minuti, second=0, microsecond=0)
        return (d if d >= ora else d + timedelta(days=1)), False
    except ValueError:
        return None, False


def slug(titolo: str) -> str:
    """Il nome di un file di coda (la stessa regola di memoria_coda.py), senza estensione."""
    s = unicodedata.normalize("NFKD", titolo.casefold())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


# ---------------------------------------------------------------- lettura degli ingressi

def estrai_json(testo: str) -> list:
    """Valori JSON dal testo: puro, JSONL, o oggetti bilanciati in mezzo al testo."""
    t = testo.strip()
    try:
        return [json.loads(t)]
    except json.JSONDecodeError:
        pass
    righe = [r.strip() for r in t.splitlines() if r.strip()]
    try:
        valori = [json.loads(r) for r in righe]
        if valori:
            return valori
    except json.JSONDecodeError:
        pass
    dec, i, trovati = json.JSONDecoder(), 0, []
    while True:
        cand = [p for p in (t.find("{", i), t.find("[", i)) if p >= 0]
        if not cand:
            break
        i = min(cand)
        try:
            v, fine = dec.raw_decode(t, i)
        except json.JSONDecodeError:
            i += 1
            continue
        if isinstance(v, (dict, list)):
            trovati.append(v)
            i = fine
        else:
            i += 1
    if not trovati:
        raise ErroreInput("nessun oggetto JSON nel testo")
    return trovati


def _leggi(percorso: Path, cosa: str) -> str:
    if not percorso.is_file():
        raise ErroreInput(f"{cosa} non trovato: {percorso}")
    return percorso.read_text(encoding="utf-8", errors="replace")


def _dict_thread(v, fuori: list) -> None:
    if isinstance(v, list):
        for x in v:
            _dict_thread(x, fuori)
    elif isinstance(v, dict):
        if "state" in v and ("title" in v or "id" in v or "thread_id" in v):
            fuori.append(v)
        else:
            for chiave in ("threads", "sessions", "items", "data", "result"):
                if chiave in v:
                    _dict_thread(v[chiave], fuori)


def leggi_thread(testo: str, vuoto_ok: bool = False) -> list[dict]:
    """I thread di un elenco. Con `vuoto_ok` un elenco senza thread dà [] (una delle istantanee da unire può
    essere vuota): il controllo «almeno un thread» lo fa allora chi unisce."""
    grezzi: list[dict] = []
    for v in estrai_json(testo):
        _dict_thread(v, grezzi)
    if not grezzi and vuoto_ok:
        return []
    if not grezzi:
        raise ErroreInput("nessun thread riconoscibile (servono i campi state e title o id)")
    thread = []
    for g in grezzi:
        stato = str(g.get("state") or "").strip().lower()
        if stato not in STATI:
            raise ErroreInput(f"stato di thread sconosciuto: {g.get('state')!r} (id {g.get('id')})")
        tid = g.get("id") or g.get("thread_id")
        thread.append({"id": tid, "title": str(g.get("title") or g.get("name") or tid or ""),
                       "state": stato, "session_id": g.get("session_id"),
                       "status_bucket": g.get("status_bucket"), "status_category": g.get("status_category"),
                       "ultima_attivita": g.get("last_activity") or g.get("lastActivity") or g.get("last_activity_at")
                       or g.get("updated_at"),
                       "resolved": bool(g.get("resolved")), "grezzo": g})
    return thread


def leggi_prs(testo: str) -> tuple[list[dict], bool]:
    """(PR, troncato): da list_prs, lista o {pull_requests: [...]}; `truncated: true` è riportato."""
    prs, troncato, contenitore = [], False, False

    def cerca(v):
        nonlocal troncato, contenitore
        if isinstance(v, list):
            contenitore = True
            for x in v:
                cerca(x)
        elif isinstance(v, dict):
            if "number" in v and "state" in v:
                prs.append(v)
                return
            if v.get("truncated"):
                troncato = True
            for chiave in ("pull_requests", "prs", "items", "data", "result"):
                if chiave in v:
                    contenitore = True
                    cerca(v[chiave])

    for v in estrai_json(testo):
        cerca(v)
    if not contenitore:  # una lista o {pull_requests: []} vuoti sono validi: nessuna PR
        raise ErroreInput("nessun elenco di PR riconoscibile (una lista, o {pull_requests: [...]})")
    return prs, troncato


def leggi_git(testo: str) -> dict[int, dict]:
    """I rami delle PR, letti con gh api: {rami: [{pr, head_ref, draft, ci, ultimo_commit, avanti_di, ...}]}."""
    rami: dict[int, dict] = {}
    elenco_trovato = False  # {"rami": []} è valido: nessuna PR aperta
    for v in estrai_json(testo):
        voci = v.get("rami") if isinstance(v, dict) else v
        if not isinstance(voci, list):
            continue
        elenco_trovato = elenco_trovato or isinstance(v, dict)
        for r in voci:
            if isinstance(r, dict) and str(r.get("pr", "")).isdigit():
                rami[int(r["pr"])] = r
    if not rami and not elenco_trovato:
        raise ErroreInput("nessun ramo riconoscibile in --git (serve {rami: [{pr, ultimo_commit, avanti_di}]})")
    return rami


def _corpo_messaggio(m: dict) -> dict:
    b = m.get("body")
    if isinstance(b, dict):
        return b
    if isinstance(b, str) and b.lstrip().startswith("{"):
        try:
            v = json.loads(b)
            return v if isinstance(v, dict) else {}
        except json.JSONDecodeError:
            return {}
    return {}


def leggi_letture(percorsi: list[Path]) -> dict[str, list[dict]]:
    """read_thread per thread: {thread_id: [messaggi]}; un percorso può essere una cartella di .json."""
    fuori: dict[str, list[dict]] = {}
    file = []
    for p in percorsi:
        file.extend(sorted(p.glob("*.json")) if p.is_dir() else [p])
    for f in file:
        for v in estrai_json(_leggi(f, "lettura di thread")):
            if not isinstance(v, dict) or not isinstance(v.get("messages"), list):
                continue
            for m in v["messages"]:
                tid = m.get("thread_id") or v.get("thread_id")
                if tid and m.get("created_at"):
                    fuori.setdefault(tid, []).append(m)
    return fuori


def suffisso_sessione(sid) -> str | None:
    """«cse_X» e «session_X» hanno lo stesso suffisso X: è quello che abbina PR e thread."""
    if not sid or not str(sid).strip():
        return None
    s = str(sid).strip()
    return s.split("_", 1)[1] if "_" in s else s


def della_sessione(v: dict, sid) -> bool:
    """Una voce del registro stato-compito appartiene al thread di session_id ``sid``?

    Il registro scrive in «sessione» l'uuid locale di Claude Code e in «sessione_remota» il cse_ della
    sessione remota; la lista dei thread porta il cse_ (o session_). Si abbina sull'uguaglianza esatta
    o sul suffisso comune, come per le PR."""
    if not sid:
        return False
    if v.get("sessione") == sid:
        return True
    suf = suffisso_sessione(sid)
    return any(suffisso_sessione(v.get(k)) == suf for k in ("sessione_remota", "sessione") if v.get(k))


def leggi_sessioni(testi: list[str]) -> list[dict]:
    """Istantanee di sessione: {id, title, status, rl, dettaglio}. Quelle senza `ccr` si ignorano."""
    trovate: list[dict] = []

    def cerca(v):
        if isinstance(v, list):
            for x in v:
                cerca(x)
        elif isinstance(v, dict):
            if isinstance(v.get("ccr"), dict):
                ccr = v["ccr"]
                ext = ccr.get("external_metadata") or v.get("external_metadata") or {}
                trovate.append({"id": ccr.get("id"), "title": ccr.get("title"), "status": ccr.get("session_status"),
                                "rl": ext.get("rate_limit_info") if isinstance(ext.get("rate_limit_info"), dict) else None,
                                "dettaglio": (ccr.get("post_turn_summary") or {}).get("status_detail") or ""})
            else:
                for chiave in ("sessions", "items", "data"):
                    if chiave in v:
                        cerca(v[chiave])

    for t in testi:
        for v in estrai_json(t):
            cerca(v)
    return trovate


def leggi_piano(testo: str, cfg: dict) -> list[dict]:
    campi = sorted(set(cfg["campi_piano"]) | {cfg["campo_thread"], cfg["campo_visto"], cfg["campo_urgenza"], cfg["campo_ordine"]})
    re_punto = re.compile(r"^- \[(.)\] \*\*(" + cfg["id_nodo_regex"] + r")\*\* (.+)$")
    re_campo = re.compile(r"(?:^|\s·\s)(" + "|".join(map(re.escape, campi)) + r"): ")
    punti, corrente = [], None
    for riga in testo.splitlines():
        m = re_punto.match(riga)
        if m:
            corrente = {"stato": m.group(1), "id": m.group(2), "titolo": m.group(3), "campi": {}}
            punti.append(corrente)
            continue
        if corrente is None:
            continue
        if not riga.startswith("  - "):
            if riga.strip() and not riga.startswith("  "):
                corrente = None
            continue
        corpo = riga[4:]
        if re.match(r"(Chiusura|Misura): ", corpo):
            continue
        parti = re_campo.split(corpo)
        for i in range(1, len(parti) - 1, 2):
            corrente["campi"][parti[i]] = parti[i + 1].strip()
    return punti


def leggi_ms(testo: str, cfg: dict) -> list[dict]:
    re_voce = re.compile(r"^### (" + re.escape(cfg["prefisso_ms"]) + r"\d+)\b")
    voci, corrente = [], None
    for riga in testo.splitlines():
        m = re_voce.match(riga)
        if m:
            corrente = {"id": m.group(1), "prs": set(), "nodi": set(), "nodo_dichiarato": False}
            voci.append(corrente)
            continue
        if corrente is None:
            continue
        m = re.match(r"^- \*\*(PR|Nodo):\*\*\s*(.*)$", riga)
        if m and m.group(1) == "PR":
            corrente["prs"] |= {int(n) for n in re.findall(r"#(\d+)", m.group(2))}
        elif m:
            corrente["nodo_dichiarato"] = True
            corrente["nodi"] |= set(re.findall(cfg["id_nodo_regex"], m.group(2)))
    return voci


RE_CODA_ORIGINE = re.compile(r"^\s*(?:[-*]\s*)?\*{0,2}Origine\*{0,2}:?\*{0,2}\s*(.+)$")
RE_CODA_THREAD = re.compile(r"^\s*thread\s+«([^»]+)»", re.I)  # solo se l'Origine comincia così: un titolo per riga
RE_CODA_NODO_TRA_TONDE = re.compile(r"\(\s*nodo\s+([^)]*)\)", re.I)
RE_CODA_NODO_RIGA = re.compile(r"^\s*(?:[-*]\s*)?\*{0,2}Nodo(?:\*{0,2}:|:\*{0,2})\s*(.+)$")


def _voce_di_coda(testo: str, id_nodo: str) -> tuple[list[tuple[str, list[str]]], list[list[str]]]:
    """([(titolo, nodi della stessa riga)], [nodi dichiarati, in ordine]) di un file di coda. I titoli sono solo
    quelli di «Origine: ... thread «Titolo»»; i nodi solo da una riga «Nodo: R-xxx[, R-yyy]» tutta fatta di id
    e da «(nodo R-xxx)» nella riga Origine: un id citato in prosa non è una dichiarazione."""
    solo_id = re.compile(r"^(?:" + id_nodo + r")(?:\s*(?:,|/|\be\b)\s*(?:" + id_nodo + r"))*\s*\.?\s*$")
    titoli, dichiarati = [], []
    for riga in testo.splitlines():
        m = RE_CODA_ORIGINE.match(riga)
        if m:
            sulla_riga = [n for tonda in RE_CODA_NODO_TRA_TONDE.findall(m.group(1))
                          for n in re.findall(id_nodo, tonda)]
            mt = RE_CODA_THREAD.match(m.group(1))
            if mt:
                titoli.append((mt.group(1), sulla_riga))
            if sulla_riga:
                dichiarati.append(sulla_riga)
            continue
        m = RE_CODA_NODO_RIGA.match(riga)
        if m and solo_id.match(m.group(1).strip().strip("*").strip()):
            dichiarati.append(re.findall(id_nodo, m.group(1)))
    return titoli, dichiarati


def file_di_coda(cartella: Path | None, cfg: dict | None = None) -> dict[str, dict]:
    """Le voci di coda per chiave slug: {slug: {"file": nome senza estensione, "nodi": [id]}}. Una voce risponde a
    un thread se il nome del file, normalizzato con `slug`, è il titolo del thread (anche «Titolo del thread.md»),
    oppure se una sua riga Origine dice `thread «Titolo»` con quel titolo esatto: niente abbinamento per
    somiglianza. I nodi sono quelli dell'ultima dichiarazione del file (la più recente); per un titolo che sta
    in una riga Origine con «(nodo R-xxx)» valgono quelli di quella riga."""
    if cartella is None:
        return {}
    if not cartella.is_dir():
        raise ErroreInput(f"cartella di coda non trovata: {cartella}")
    id_nodo = (cfg or DEFAULT)["id_nodo_regex"]
    voci: dict[str, dict] = {}

    esatti: set[str] = set()  # chiavi il cui file porta proprio quel nome: vincono su ogni Origine

    def aggiungi(chiave: str, file: str, nodi: list[str], esatto: bool = False) -> None:
        if not chiave:
            return
        corrente = voci.get(chiave)
        if corrente is None:
            voci[chiave] = {"file": file, "nodi": list(nodi)}
        elif esatto and chiave not in esatti:
            # il file col nome esatto prende il posto; i nodi dell'altro restano se lui non ne ha
            voci[chiave] = {"file": file, "nodi": list(nodi) or corrente["nodi"]}
        elif not corrente["nodi"] and nodi:
            voci[chiave] = {"file": corrente["file"], "nodi": list(nodi)}
        if esatto:
            esatti.add(chiave)

    for f in sorted(cartella.glob("*.md")):
        if not (f.is_file() and f.stat().st_size > 0 and f.stem != "LEGGIMI"):
            continue
        titoli, dichiarati = _voce_di_coda(f.read_text(encoding="utf-8", errors="replace"), id_nodo)
        ultimi = dichiarati[-1] if dichiarati else []
        aggiungi(slug(f.stem), f.stem, ultimi, esatto=True)
        for titolo, sulla_riga in titoli:
            aggiungi(slug(titolo), f.stem, sulla_riga or ultimi)
    return voci


def voce_coda(coda, titolo: str) -> dict | None:
    """La voce di coda di un thread, o None. Accetta anche un insieme di nomi slug (forma vecchia)."""
    chiave = slug(titolo)
    if isinstance(coda, dict):
        return coda.get(chiave)
    return {"file": chiave, "nodi": []} if coda and chiave in coda else None


# ---------------------------------------------------------------- configurazione e gradino

def carica_config(percorso: Path | None) -> dict:
    cfg = dict(DEFAULT)
    if percorso:
        try:
            dati = json.loads(_leggi(percorso, "configurazione"))
        except json.JSONDecodeError as e:
            raise ErroreInput(f"{percorso}: JSON illeggibile ({e})") from e
        if not isinstance(dati, dict):
            raise ErroreInput(f"{percorso}: serve un oggetto JSON")
        cfg.update({k: v for k, v in dati.items() if not k.startswith("_")})
    return cfg


def gradino_dal_registro(registro: Path | None, ora: datetime, cfg: dict) -> tuple[dict | None, str | None]:
    """(gradino, avviso). Lo stesso calcolo di `contatore_token.py gradino`; (None, avviso) se non si può dire."""
    if registro is None:
        return None, ("ATTENZIONE: nessun registro delle finestre (né --registro né «registro» in --config): "
                      "il gradino non è valutabile, nessun avvio e nessuna pausa")
    if not registro.is_file():
        return None, (f"ATTENZIONE: registro delle finestre non trovato ({registro}): "
                      "il gradino non è valutabile, nessun avvio e nessuna pausa")
    letture = []
    for n, r in enumerate(registro.read_text(encoding="utf-8").splitlines(), 1):
        if not r.strip():
            continue
        try:
            d = json.loads(r)
        except json.JSONDecodeError as e:
            raise ErroreInput(f"{registro}:{n}: riga illeggibile ({e})") from e
        if isinstance(d, dict) and d.get("tipo") == "finestre":
            letture.append(d)
    if not letture:
        return None, "nessuna lettura delle finestre nel registro: il gradino non è valutabile, nessuna pausa"

    def quando(d):
        return _ora(d.get("osservata") or d["ora"])

    ultima = max(letture, key=quando)
    eta = (ora - quando(ultima)).total_seconds() / 60
    massimo = float(cfg["finestre_eta_max_min"])
    if eta < -1:  # più di un minuto avanti all'orologio (la stessa soglia di contatore_token.py)
        return None, (f"la lettura delle finestre è osservata nel futuro ({_iso(quando(ultima))}, {-eta:.0f} minuti "
                      "oltre l'ora): scartata, gradino non valutabile, nessuna pausa")
    if eta > massimo:
        return None, f"la lettura delle finestre ha {eta:.0f} minuti, oltre {massimo:.0f}: gradino non valutabile, nessuna pausa"
    for k in ("five_hour", "seven_day"):
        if ultima.get(f"{k}_reset") and _ora(ultima[f"{k}_reset"]) <= ora:
            return None, f"la finestra {k} si è azzerata dopo la lettura: gradino non valutabile, nessuna pausa"
    eps = 1e-9
    sw, sf = float(cfg["soglia_settimana"]), float(cfg["soglia_cinque_ore"])
    m, c5 = float(cfg["gradino_b_margine"]), float(cfg["gradino_c_cinque_ore"])
    w, f = float(ultima["seven_day"]), float(ultima["five_hour"])
    sopra = {"seven_day": w >= sw - eps, "five_hour": f >= sf - eps}
    sopra_b = {"seven_day": w >= sw + m - eps, "five_hour": f >= sf + m - eps}
    if f >= c5 - eps:
        g, di = "c", ["five_hour"]
    elif any(sopra_b.values()):
        g, di = "b", [k for k, v in sopra_b.items() if v]
    elif any(sopra.values()):
        g, di = "a", [k for k, v in sopra.items() if v]
    else:
        g, di = "0", []
    resets = [_ora(ultima[f"{k}_reset"]) for k in di if ultima.get(f"{k}_reset")]
    return {"gradino": g, "reset": _iso(max(resets)) if resets else None, "seven_day": w, "five_hour": f,
            "osservata": _iso(quando(ultima))}, None


def avvio_dal_gradino(gradino: dict | None, avviso: str | None) -> tuple[bool, str]:
    """Si può avviare un thread nuovo? Solo a gradino 0; se il gradino non si sa, no (fallisce chiuso)."""
    if gradino is None:
        return False, avviso or "il gradino non è valutabile"
    quadro = f"settimana {gradino['seven_day']:.2f}, cinque ore {gradino['five_hour']:.2f}"
    if gradino["gradino"] == "0":
        return True, f"gradino 0 ({quadro}), sotto soglia"
    fino = f", fino al reset del {gradino['reset']}" if gradino["reset"] else ""
    return False, f"gradino {gradino['gradino']} ({quadro}), sopra soglia{fino}"


# ---------------------------------------------------------------- le azioni

def _azione(tipo: str, t: dict, motivo: str, prove: list[str] | None = None, **extra) -> dict:
    a = {"tipo": tipo, "thread": {"id": t["id"], "title": t["title"], "state": t["state"],
                                  "ultima_attivita": t["ultima_attivita"]},
         "motivo": motivo, "prove": prove or []}
    a.update(extra)
    return a


def visto_valido(visto: str) -> tuple[list[str], list[str]]:
    """Numeri di PR e SHA del Visto. Uno SHA ha 7-40 cifre esadecimali e almeno una lettera a-f
    (una data o un numero di sette cifre non lo è)."""
    prs = re.findall(r"#(\d+)", visto)
    shas = re.findall(r"\b(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b", visto)
    return prs, shas


def azione_risolvi(t: dict, nodi: list[dict], ms: list[dict], coda: dict[str, dict], con_piano: bool, cfg: dict) -> dict:
    prove, mancano = [], []
    voce_c = voce_coda(coda, t["title"])
    coda_ok = voce_c is not None
    if coda_ok:
        prove.append(f"file di coda {voce_c['file']}.md")
    if not nodi:
        if not coda_ok:
            mancano.append("il file di coda (un thread senza nodo nel piano si chiude solo con quello)")
            if not con_piano:
                mancano.append("il piano non è stato dato: il nodo non si può cercare")
        if mancano:
            return _azione("manca", t, "thread senza nodo nel piano e senza voce di coda", prove, mancano=mancano)
        return _azione("risolvi", t, "thread senza nodo nel piano, con la voce di coda", prove)
    if len(nodi) > 1:
        return _azione("manca", t, "il thread compare in più nodi del piano", prove,
                       mancano=["più nodi per questo thread: " + ", ".join(n["id"] for n in nodi)
                                + " (quale chiude il thread lo decide una persona)"])
    nodo = nodi[0]
    prove.insert(0, f"nodo {nodo['id']} [{nodo['stato']}]")
    if nodo["stato"] != "x":
        mancano.append(f"il nodo {nodo['id']} è [{nodo['stato']}], non [x]")
    visto = nodo["campi"].get(cfg["campo_visto"], "")
    prs, shas = visto_valido(visto)
    if not (prs or shas):
        mancano.append(f"il {cfg['campo_visto']} del nodo {nodo['id']} (numero di PR o SHA)")
    else:
        prove.append(f"{cfg['campo_visto']} {visto}")
    voce = next((v for v in ms if nodo["id"] in v["nodi"]), None)
    via = f"cita il nodo {nodo['id']}"
    if voce is None:
        # la sola PR vale se la voce non dichiara nessun campo Nodo; con `Nodo: nessuno` o altri nodi non prova nulla
        voce = next((v for v in ms if not v["nodo_dichiarato"] and any(int(p) in v["prs"] for p in prs)), None)
        via = "cita la PR del Visto (nessun campo Nodo)"
    if voce is not None:
        prove.append(f"memoria storica {voce['id']} {via}")
    elif not coda_ok:
        solo_pr = next((v for v in ms if v["nodo_dichiarato"] and any(int(p) in v["prs"] for p in prs)), None)
        if solo_pr is not None:
            altri = ", ".join(sorted(solo_pr["nodi"])) or "nessun nodo"
            mancano.append(f"la voce {solo_pr['id']} cita la PR del Visto ma non {nodo['id']} (Nodo: {altri}): "
                           "solo PR, nessun nodo citato, non è una prova")
        mancano.append(f"una voce di memoria storica che citi {nodo['id']}, oppure il file di coda")
    if mancano:
        return _azione("manca", t, "prove incomplete per chiudere il thread", prove, mancano=mancano)
    return _azione("risolvi", t, f"nodo {nodo['id']} chiuso con {cfg['campo_visto']} e voce di memoria", prove)


def reset_del_limite(rl: dict) -> tuple[datetime | None, str]:
    """Il reset della finestra che limita davvero. Ordine: una finestra di unifiedWindows con status ≠ allowed,
    poi quella che nomina rateLimitType, poi il massimo dei reset noti (la finestra limitante non si sa);
    senza unifiedWindows, il resetsAt di primo livello."""
    top = _epoca(rl.get("resetsAt"))
    uw = rl.get("unifiedWindows") if isinstance(rl.get("unifiedWindows"), dict) else {}
    finestre = {k: v for k, v in uw.items() if isinstance(v, dict)}
    if not finestre:
        return top, "resetsAt di primo livello"
    bloccanti = [(k, _epoca(v.get("resetsAt"))) for k, v in finestre.items() if v.get("status") not in (None, "allowed")]
    bloccanti = [(k, r) for k, r in bloccanti if r]
    if bloccanti:
        k, r = max(bloccanti, key=lambda x: x[1])
        return r, f"finestra {k} (status ≠ allowed)"
    tipo = rl.get("rateLimitType")
    if tipo in finestre and _epoca(finestre[tipo].get("resetsAt")):
        return _epoca(finestre[tipo]["resetsAt"]), f"finestra {tipo} (rateLimitType)"
    noti = [r for r in [_epoca(v.get("resetsAt")) for v in finestre.values()] + [top] if r]
    if noti:
        return max(noti), "massimo dei reset (la finestra limitante non si sa)"
    return None, "nessun reset"


def limite_d_uso(t: dict, sess: dict | None, ora: datetime, cfg: dict) -> dict:
    """{limite, reset, fonti, problemi}: se è un limite d'uso, quando si azzera, da dove lo so e cosa non torna."""
    g = t["grezzo"]
    rls = [r for r in (g.get("rate_limit_info"), sess["rl"] if sess else None) if isinstance(r, dict)]
    testi = [str(x) for x in (g.get("last_error"), g.get("error"), g.get("status_detail"), g.get("message"),
                              sess["dettaglio"] if sess else None) if x]
    fonti, problemi, is_limite = [], [], False
    r_json = None
    for rl in rls:
        if rl.get("status") not in (None, "allowed"):
            is_limite = True
            fonti.append(f"rate_limit_info.status = {rl.get('status')}")
        r, da = reset_del_limite(rl)
        if r and r_json is None:
            r_json = r
            fonti.append(f"reset dal JSON: {da}")
    r_testo, senza_fuso = None, []
    for tx in testi:
        if RE_LIMITE.search(tx):
            is_limite = True
            fonti.append(f"«{tx[:80]}»")
            r, manca_fuso = reset_da_testo(tx, ora)
            if r and r_testo is None:
                r_testo = r
            elif manca_fuso:
                senza_fuso.append(tx[:80])
    reset = r_json or r_testo
    if r_json and r_testo and abs((r_json - r_testo).total_seconds()) > float(cfg["tolleranza_testo_s"]):
        problemi.append(f"il reset nel JSON ({_iso(r_json)}) e quello nel testo ({_iso(r_testo)}) non concordano: "
                        "non so quale finestra limita")
        reset = None
    elif reset is None and senza_fuso:
        problemi.append(f"il reset nel testo non ha il fuso orario («{senza_fuso[0]}»): non lo interpreto")
    if is_limite and reset:
        fonti.append(f"reset {_iso(reset)}")
    return {"limite": is_limite, "reset": reset, "fonti": fonti, "problemi": problemi}


def abbina_sessione(t: dict, sessioni: list[dict]) -> tuple[dict | None, list[dict]]:
    """(sessione, ambigue): per id si abbina una sola; per titolo, se ce n'è più d'una non si sceglie."""
    sid = t["grezzo"].get("session_id")
    for s in sessioni:
        if s["id"] and s["id"] in (sid, t["id"]):
            return s, []
    titolo = t["title"].strip().casefold()
    uguali = [s for s in sessioni if (s["title"] or "").strip().casefold() == titolo]
    if len(uguali) > 1:
        return None, uguali
    return (uguali[0] if uguali else None), []


MANCA_PR_NON_VISIBILE = "PR non visibile: list_prs troncato, rilancia list_prs con limit più alto"


def _minuti(ultima, ora: datetime) -> int | None:
    if not ultima:
        return None
    try:
        return int((ora - _ora(str(ultima))).total_seconds() // 60)
    except ErroreInput:
        return None


def thread_attivo(t: dict, ora: datetime, cfg: dict) -> bool:
    """Non risolto, working (anche per status_bucket) e attivo da meno di attesa_via_min minuti."""
    if t["resolved"] or t["state"] != "working" or t.get("status_bucket") not in (None, "working"):
        return False
    if t.get("status_category") == "review_ready":  # ha finito il turno
        return False
    m = _minuti(t["ultima_attivita"], ora)
    return m is not None and m <= float(cfg["attesa_via_min"])


def _manca_pr(p: dict, t: dict | None, motivo: str, mancano: list[str], prove: list[str]) -> dict:
    t = t or {"id": None, "title": f"PR #{p.get('number')}", "state": "(nessun thread)", "ultima_attivita": None}
    return _azione("manca", t, motivo, prove, mancano=mancano, pr=p.get("number"), url=p.get("url"))


def prs_con_git(prs: list[dict], git: dict[int, dict]) -> list[dict]:
    """Le PR di list_prs più quelle che ci sono solo in --git (list_prs troncato): il session_id arriva da una PR
    di list_prs con lo stesso ramo (una PR chiusa dello stesso thread)."""
    numeri = {p.get("number") for p in prs}
    per_ramo = {p.get("head_ref"): p.get("session_id") for p in prs if p.get("head_ref") and p.get("session_id")}
    # i «Nodo: R-nnn» del corpo arrivano solo da --git (list_prs non dà il corpo)
    fuori = [dict(p, nodi=_nodi_del_corpo(git[p.get("number")])) if p.get("number") in git else p for p in prs]
    for num, r in sorted(git.items()):
        if num in numeri:
            continue
        fuori.append({"number": num, "state": "draft" if r.get("draft") else "open", "title": r.get("title") or "",
                      "url": r.get("url"), "head_ref": r.get("head_ref"), "ci_rollup_state": r.get("ci"),
                      "session_id": r.get("session_id") or per_ramo.get(r.get("head_ref")), "da_git": True,
                      "nodi": _nodi_del_corpo(r)})
    return fuori


def _nodi_del_corpo(r: dict) -> list[str]:
    """Il campo `nodi` di un ramo di --git: solo una lista di stringhe vale (una stringa sola darebbe i caratteri)."""
    n = r.get("nodi")
    return [x for x in n if isinstance(x, str)] if isinstance(n, list) else []


def azioni_via(a_thread: list[dict], prs: list[dict], piano: list[dict], con_piano: bool, da_limite: set,
               gradino: dict | None, troncato: bool, cfg: dict, ora: datetime,
               git: dict[int, dict] | None = None, aspetta: set[int] | None = None) -> tuple[list[dict], list[dict]]:
    """«Dai il via / riavvia»: PR aperte del piano o abbinate a un thread che non lavora. Mai eseguite.
    Torna (azioni, saltati): `via`, poi `riavvia` e `chiudi` (con --git), poi gli eventuali `manca`."""
    git = git or {}
    prs = prs_con_git(prs, git)
    attesa_commit = float(cfg["attesa_commit_min"])
    altre: list[dict] = []
    per_suffisso: dict[str, list[dict]] = {}
    for t in a_thread:
        k = suffisso_sessione(t.get("session_id"))
        if k:
            per_suffisso.setdefault(k, []).append(t)
    attesa = float(cfg["attesa_via_min"])
    ordine_nodo = {n["id"]: int(n["campi"][cfg["campo_ordine"]]) for n in piano
                   if n["campi"].get(cfg["campo_ordine"], "").strip().isdigit()}
    nodi_piano = {n["id"] for n in piano}
    re_nodo = re.compile(r"(?<![A-Za-z0-9])(?:" + cfg["id_nodo_regex"] + r")\b")
    if gradino is None:
        g_testo = "non valutabile"
    else:
        g_testo = gradino["gradino"]
    consuma_gradino = gradino is None or gradino["gradino"] != "0"
    trovate, manca, saltati = [], [], []
    for p in sorted(prs, key=lambda x: x.get("number") or 0):
        stato = str(p.get("state") or "").strip().lower()
        if stato not in ("draft", "open"):
            continue
        num = p.get("number")
        etichetta = f"PR #{num}"
        ci = str(p.get("ci_rollup_state") or "").strip().upper() or "assente"
        prove = [("git: " if p.get("da_git") else "list_prs: ") + f"#{num} {stato} {ci}"]
        ramo = git.get(num)
        ci_git = str((ramo or {}).get("ci") or "").strip().upper()
        if ci_git and ci_git != ci:  # la CI letta dal ramo vince su quella di list_prs, che può essere vecchia
            prove.append(f"git: CI {ci_git} (list_prs diceva {ci}): vale quella del ramo")
            ci = ci_git
        verde = ci == "SUCCESS"  # SALTATI (solo check skipped/neutral) non è verde
        m = re_nodo.search(str(p.get("title") or ""))
        nodo = m.group(0) if m else None
        del_piano = nodo is not None and (not con_piano or nodo in nodi_piano)
        chiave = suffisso_sessione(p.get("session_id"))
        if chiave is None:
            if del_piano:
                manca.append(_manca_pr(p, None, "PR del piano senza session_id: non si abbina a nessun thread",
                                       ["PR senza session_id: non so se un thread ci lavora"], prove))
            else:
                saltati.append({"thread": etichetta, "motivo": "non del piano e senza session_id: nessun thread da abbinare"})
            continue
        cand = per_suffisso.get(chiave, [])
        t = next((c for c in cand if not c["resolved"]), cand[0] if cand else None)
        if t is None and not del_piano:
            saltati.append({"thread": etichetta, "motivo": "non del piano (nessun nodo del piano nel titolo) e senza thread"})
            continue
        if t is not None and id(t) in da_limite:
            saltati.append({"thread": etichetta, "motivo": f"il thread «{t['title']}» segue la logica del limite d'uso"})
            continue
        vivo = t is not None and not t["resolved"]
        tf = t or {"id": None, "title": f"PR #{num}", "state": "(nessun thread)", "ultima_attivita": None}
        if ramo is not None and str(ramo.get("avanti_di", "")).strip() == "0":
            prove.append(f"git: il ramo {ramo.get('head_ref')} non ha commit fuori da main")
            altre.append(_azione("chiudi", tf, "il ramo è già tutto su main: chiudi la PR o risolvi il thread, "
                                 "mai un merge", prove, pr=num, url=p.get("url")))
            continue
        m_commit = _minuti(ramo.get("ultimo_commit"), ora) if ramo is not None else None
        if (vivo and t["state"] == "working" and m_commit is not None and m_commit > attesa_commit
                and t.get("status_category") not in ("review_ready", "need_input")):
            prove.append(f"git: ultimo commit {ramo.get('ultimo_commit')} ({m_commit} minuti fa)")
            prove.append(f"list_threads: ultima attività {t['ultima_attivita']} (stato working)")
            altre.append(_azione("riavvia", t, f"il thread è working ma il ramo non riceve commit da {m_commit} minuti "
                                 f"(soglia {attesa_commit:.0f}): i messaggi non sono lavoro, riavvialo",
                                 prove, pr=num, url=p.get("url"), attesa_min=m_commit,
                                 consuma=consuma_gradino, messaggio=cfg["messaggio_commit"]))
            continue
        conflitto = str((ramo or {}).get("mergeable_state") or p.get("mergeable_state") or "").strip().lower()
        if conflitto == "dirty":  # in conflitto con main: la CI non parte, i check che restano non provano nulla
            prove.append("git: mergeable_state dirty")
            saltati.append({"thread": etichetta, "motivo": "PR in conflitto con main (dirty): mai via, il thread "
                            "deve prima unire main"})
            continue
        if stato == "draft" and num in {int(x) for x in cfg["bozze_per_scelta"]}:
            saltati.append({"thread": etichetta, "motivo": "in bozza per scelta (bozze_per_scelta): non aspetta il via; `chiudi` e `riavvia` valgono lo stesso"})
            continue
        if num in (aspetta or set()):  # R-140: una PR che aspetta Jfs non blocca la coda: si passa alla successiva verde
            saltati.append({"thread": etichetta, "motivo": "aspetta una scelta di Jfs (card aperta o `aspetta_jfs`): "
                            "la coda di merge passa alla successiva verde"})
            continue
        if t is not None and t["state"] == "blocked" and not t["resolved"]:
            m_blocco = m_commit if m_commit is not None else _minuti(t["ultima_attivita"], ora)
            if verde and m_blocco is not None and m_blocco > attesa:
                prove.append(f"thread bloccato con PR verde da {m_blocco} minuti"
                             + (" (dall'ultimo commit)" if m_commit is not None else ""))
                trovate.append({"tipo": "via", "gesto": "merge", "etichetta": "via o rispondi", "consuma": False,
                                "thread": t["title"], "thread_id": t["id"], "pr": num, "url": p.get("url"), "ci": ci,
                                "nodo": nodo, "attesa_min": m_blocco,
                                "motivo": f"il thread aspetta il via da {m_blocco} minuti: dai il via o rispondigli",
                                "prove": prove, "messaggio": cfg["messaggio_via"]})
                continue
            if verde:
                manca.append(_manca_pr(p, t, "thread bloccato con PR aperta e verde",
                                       ["thread bloccato con PR verde: guarda tu se aspetta solo il via"], prove))
            else:
                saltati.append({"thread": etichetta, "motivo": f"il thread «{t['title']}» è bloccato, serve una persona"})
            continue
        if t is not None and thread_attivo(t, ora, cfg):
            saltati.append({"thread": etichetta, "motivo": f"il thread «{t['title']}» è attivo"})
            continue
        if vivo and t["state"] == "working" and _minuti(t["ultima_attivita"], ora) is None:
            saltati.append({"thread": etichetta, "motivo": f"il thread «{t['title']}» lavora, ma l'ultima attività non si legge"})
            continue
        m_att = _minuti(t["ultima_attivita"], ora) if vivo else None
        prove.append(f"list_threads: ultima attività {t['ultima_attivita']} (stato {t['state']}"
                     + (", risolto" if t["resolved"] else "") + ")" if t is not None
                     else "list_threads: nessun thread con la sessione di questa PR")
        if verde:
            gesto = "merge"
            if not vivo:
                motivo = ("PR verde senza thread: va in merge dal coordinatore (nessun messaggio)" if t is None else
                          "PR verde, thread risolto: va in merge dal coordinatore (nessun messaggio)")
                messaggio = None
            else:
                motivo = ("PR verde, il thread non lavora: va in merge dal coordinatore, nell'ordine di posizione "
                          "(o riavvia il thread col messaggio)")
                messaggio = cfg["messaggio_via"]
        elif vivo and m_att is not None and m_att > attesa:
            gesto = "riavvia"
            motivo = f"aspetta da {m_att} minuti: dai il via o riavvia per controllare la CI (CI {ci})"
            if t["state"] == "working":
                motivo += ". Se il thread è working, controlla prima che non stia eseguendo un comando lungo"
            messaggio = cfg["messaggio_via"]
        else:
            saltati.append({"thread": etichetta, "motivo": f"CI {ci} e il thread non aspetta da più di {attesa:.0f} minuti"
                            if t is not None else f"CI {ci} e nessun thread: niente da avviare"})
            continue
        consuma = gesto == "riavvia" and consuma_gradino
        if consuma:
            motivo += f". Riavviare consuma: gradino {g_testo}"
        trovate.append({"tipo": "via", "gesto": gesto, "consuma": consuma,
                        "etichetta": "via o rispondi" if gesto == "merge" and m_att is not None and m_att > attesa else None,
                        "thread": t["title"] if t is not None else "(nessun thread)",
                        "thread_id": t["id"] if t is not None else None, "pr": num, "url": p.get("url"), "ci": ci,
                        "nodo": nodo, "attesa_min": m_att, "motivo": motivo, "prove": prove, "messaggio": messaggio})
    trovate.sort(key=lambda a: (ordine_nodo.get(a["nodo"], 10 ** 9), a["pr"] or 0))
    for i, a in enumerate(trovate, 1):
        a["posizione"] = i
    if troncato:  # un thread working con category review_ready ha finito il turno: la sua PR potrebbe essere fuori elenco
        visibili = {suffisso_sessione(p.get("session_id")) for p in prs}
        for t in a_thread:
            if (t["state"] == "working" and t.get("status_category") == "review_ready" and not t["resolved"]
                    and not thread_attivo(t, ora, cfg) and suffisso_sessione(t.get("session_id")) not in visibili):
                manca.append(_azione("manca", t, "list_prs è troncato e il thread ha finito il turno", [],
                                     mancano=[MANCA_PR_NON_VISIBILE]))
    return trovate + altre + manca, saltati


def _scheda_card(dec: dict) -> dict:
    """La scheda da portare a Jfs: domanda, opzioni e la consigliata della card (ADR-0158)."""
    opzioni = [{"label": o.get("label"), "consequence": o.get("consequence")} for o in (dec.get("options") or [])
               if isinstance(o, dict)]
    i = dec.get("recommended")
    consigliata = opzioni[i]["label"] if isinstance(i, int) and 0 <= i < len(opzioni) else None
    return {"opzioni": opzioni, "consigliata": consigliata, "motivo_consigliata": dec.get("reason"),
            "destinatario": "coordinatore"}


def azioni_carte(a_thread: list[dict], letture: dict[str, list[dict]], ora: datetime,
                 cfg: dict) -> tuple[list[dict], list[dict]]:
    """Le card dei thread letti (read_thread): `riproponi` per una domanda senza risposta da più di
    `attesa_via_min` minuti, `inoltra` per risposte dell'utente dopo le quali il thread non ha più scritto."""
    attesa = float(cfg["attesa_via_min"])
    per_id = {t["id"]: t for t in a_thread}
    azioni, saltati = [], []
    for tid, messaggi in sorted(letture.items()):
        t = per_id.get(tid) or {"id": tid, "title": tid, "state": "(non in elenco)", "ultima_attivita": None,
                                "resolved": False}
        if t.get("resolved"):
            saltati.append({"thread": t["title"], "motivo": "risolto: le sue card non contano"})
            continue
        domande: dict[str, dict] = {}
        risposte: list[tuple[datetime, dict, dict]] = []
        ultimo_agente: datetime | None = None
        for m in messaggi:
            try:
                quando = _ora(str(m["created_at"]))
            except ErroreInput:
                continue
            if quando > ora:
                continue
            c = _corpo_messaggio(m)
            strumento = c.get("tool")
            if strumento == "decide":
                risposte.append((quando, m, c))
                continue
            if strumento == "send_message" and c.get("direction") == "received":
                continue
            if strumento == "ask_decision":
                domande[m.get("id")] = {"quando": quando, "id": m.get("id"), "decisione": c.get("decision") or {}}
            ultimo_agente = quando if ultimo_agente is None or quando > ultimo_agente else ultimo_agente
        decise = {c.get("decision_id") for _, _, c in risposte}
        for d in sorted(domande.values(), key=lambda x: x["quando"]):
            eta = int((ora - d["quando"]).total_seconds() // 60)
            if d["id"] not in decise and eta > attesa:
                azioni.append(_azione("riproponi", t, f"card senza risposta da {eta} minuti: riproponila a Jfs",
                                      [f"read_thread: ask_decision {d['id']} del {_iso(d['quando'])}"],
                                      card=d["id"], domanda=d["decisione"].get("question"),
                                      **_scheda_card(d["decisione"])))
        utente = [(q, m, c) for q, m, c in risposte if c.get("chosen_by") and not c.get("closed_by")
                  and (ultimo_agente is None or q > ultimo_agente)]
        if not utente:
            continue
        eta = int((ora - max(q for q, _, _ in utente)).total_seconds() // 60)
        if eta <= attesa:
            saltati.append({"thread": t["title"], "motivo": f"risposta alle card da {eta} minuti: ha ancora tempo"})
            continue
        scelte = []
        for q, m, c in sorted(utente, key=lambda x: x[0]):
            dom = domande.get(c.get("decision_id"), {}).get("decisione") or {}
            opzioni = dom.get("options") or []
            i = c.get("option_index")
            etich = opzioni[i].get("label") if isinstance(i, int) and 0 <= i < len(opzioni) and isinstance(opzioni[i], dict) else None
            scelte.append({"card": c.get("decision_id"), "domanda": dom.get("question"), "scelta": etich,
                           "indice": i, "quando": _iso(q)})
        testo = " ".join(f"«{s['domanda'] or s['card']}»: {s['scelta'] or 'opzione ' + str(s['indice'])}." for s in scelte)
        azioni.append(_azione("inoltra", t, f"{len(scelte)} risposte alle card da {eta} minuti e il thread non è "
                              "ripartito: inoltragli le scelte", [f"read_thread: decide {s['card']} del {s['quando']}"
                                                                   for s in scelte],
                              scelte=scelte, messaggio=f"{cfg['messaggio_inoltra']} {testo}"))
    return azioni, saltati


# ---------------------------------------------------------------- i thread fermi (R-140, R-070)

RE_RESTA = re.compile(r"^\s*(?:[-*]\s*)?\**\s*(Resta|Stato|In lavorazione)[ \t]*\**[ \t]*:[ \t]*\**[ \t]*(.*)$", re.I | re.M)
RE_VUOTO = re.compile(r"^\W*(niente|nessuno|nessuna|nulla|nothing|none|-|—)?\W*$", re.I)
RE_PENDENTE = re.compile(r"prosegu|resta|manca|da fare|in corso|in lavorazione|continu|prossim", re.I)
RE_ATTESA_PR = re.compile(r"(?:aspett|attend|attes|dopo (?:il merge|l'unione) d)\w*[^.\n]{0,60}?#(\d+)", re.I)
RE_IMPEGNO = re.compile(r"\b(?:continuo a|ti scrivo|ti mando|ti aggiorno|riprendo|torno a|controllo ogni)\b", re.I)
RE_NODO_RIGA = re.compile(r"^\s*Nodo:\s*(\S+)\s*$", re.M)


MANCA_LETTURA = ("la read_thread del thread (--letture): senza, il lavoro che dichiara di avere ancora "
                 "non si vede e il thread non si chiude")


def unisci_thread(liste: list[list[dict]]) -> list[dict]:
    """Più elenchi di thread (istantanee diverse) in uno: per id vince l'ultima attività più recente, a pari
    attività l'elenco dato dopo. Così un thread fermo da giorni resta visibile anche se `list_threads since`
    non lo restituisce più."""
    per_id: dict = {}
    senza_id: list[dict] = []
    for lista in liste:
        for t in lista:
            if t["id"] is None:
                senza_id.append(t)
                continue
            prima = per_id.get(t["id"])
            if prima is None:
                per_id[t["id"]] = t
                continue
            nuova, vecchia = _ora_o_none(t["ultima_attivita"]), _ora_o_none(prima["ultima_attivita"])
            if nuova is None:
                piu_nuovo = vecchia is None  # un'ora illeggibile non scalza una leggibile
            else:
                piu_nuovo = vecchia is None or nuova >= vecchia
            if piu_nuovo:
                per_id[t["id"]] = t
    return list(per_id.values()) + senza_id


def _ora_o_none(v) -> datetime | None:
    if v in (None, ""):
        return None
    try:
        return _ora(str(v))
    except ErroreInput:
        return None


def _testi_agente(messaggi: list[dict], ora: datetime) -> list[tuple[datetime, str]]:
    """I messaggi di testo del thread (non le chiamate di strumento), dal più recente."""
    fuori = []
    for m in messaggi or []:
        b = m.get("body")
        if not isinstance(b, str) or not b.strip() or _corpo_messaggio(m):
            continue
        if m.get("author") not in (None, "agent", "assistant"):
            continue
        try:
            quando = _ora(str(m["created_at"]))
        except (ErroreInput, KeyError):
            continue
        if quando <= ora:
            fuori.append((quando, b))
    return sorted(fuori, key=lambda x: x[0], reverse=True)


def card_aperte(messaggi: list[dict]) -> list[str]:
    """Le card (ask_decision) del thread a cui nessuno ha risposto (decide)."""
    domande, decise = [], set()
    for m in messaggi or []:
        c = _corpo_messaggio(m)
        if c.get("tool") == "ask_decision":
            domande.append(m.get("id"))
        elif c.get("tool") == "decide":
            decise.add(c.get("decision_id"))
    return [d for d in domande if d not in decise]


def lavoro_dichiarato(t: dict, messaggi: list[dict], voci_stato: list[dict], ora: datetime) -> str | None:
    """La prova che il thread ha dichiarato lavoro che resta, o None. Dall'ultimo messaggio di testo: una riga
    «In lavorazione:» o «Resta:» non vuota (una «Resta:» vuota chiude, senza guardare il registro), una riga «Stato:» che dice che si prosegue o, senza nessuna delle due, un impegno detto
    («continuo a…», «ti scrivo…», RE_IMPEGNO); poi dall'ultimo evento «stato» della sua
    sessione nel registro stato-compito, se ha `resta` non vuoto."""
    testi = _testi_agente(messaggi, ora)
    if testi:
        quando, testo = testi[0]
        righe = {k.lower(): v.strip() for k, v in RE_RESTA.findall(testo)}
        lav = righe.get("in lavorazione", "")
        if lav and not RE_VUOTO.match(lav):
            return f"read_thread del {_iso(quando)}: «In lavorazione: {lav[:80]}»"
        if "resta" in righe:
            if not RE_VUOTO.match(righe["resta"]):
                return f"read_thread del {_iso(quando)}: «Resta: {righe['resta'][:80]}»"
            return None  # «Resta:» vuoto nel messaggio più recente: vale più del registro, che è più vecchio
        elif "stato" in righe and RE_PENDENTE.search(righe["stato"]):
            return f"read_thread del {_iso(quando)}: «Stato: {righe['stato'][:80]}»"
        elif not righe and (m := RE_IMPEGNO.search(testo)):
            # nessuna riga Resta/Stato, ma un impegno detto («continuo a controllare», «ti scrivo appena…»)
            return f"read_thread del {_iso(quando)}: impegno «{testo[max(0, m.start() - 20):m.end() + 60].strip()}»"
    sid = t.get("session_id")
    if sid:
        sue = sorted((v for v in voci_stato if della_sessione(v, sid) and v.get("evento") == "stato"),
                     key=lambda v: v["_ora"])
        if sue:
            resta = sue[-1].get("resta")
            testo = " ".join(map(str, resta)) if isinstance(resta, list) else str(resta or "")
            if testo.strip() and not RE_VUOTO.match(testo):
                return f"registro stato-compito del {_iso(sue[-1]['_ora'])}: resta «{testo[:80]}»"
    return None


def pr_unite(ms: list[dict], prs: list[dict] | None) -> set[int]:
    """Le PR unite che si possono provare: citate da una voce di memoria storica (che sta su main) o merged in
    list_prs."""
    unite = {n for v in ms for n in v["prs"]}
    for p in prs or []:
        if str(p.get("state") or "").strip().lower() == "merged" and str(p.get("number") or "").isdigit():
            unite.add(int(p["number"]))
    return unite


def pr_attese(messaggi: list[dict], ora: datetime) -> list[int]:
    """Le PR che gli ultimi tre messaggi di testo del thread dicono di aspettare («aspetta la #673»): un
    messaggio più recente che non ripete l'attesa non la cancella."""
    viste: list[int] = []
    for _, testo in _testi_agente(messaggi, ora)[:3]:
        for n in RE_ATTESA_PR.findall(testo):
            if int(n) not in viste:
                viste.append(int(n))
    return viste


def sblocco(t: dict, nodi: list[dict], per_id_nodo: dict, messaggi: list[dict], unite: set[int],
            ora: datetime) -> str | None:
    """La prova che quello che il thread aspettava è arrivato, o None: una PR che dice di aspettare (negli
    ultimi tre messaggi di testo) è unita, oppure il suo nodo è aperto e tutte le sue Dip sono [x]. Le Dip
    valgono solo con un nodo solo (con più nodi non si sa quale riprendere) e solo se il thread non aspetta
    anche una PR non ancora unita."""
    attese_non_unite = False
    for quando, testo in _testi_agente(messaggi, ora)[:3]:
        for n in RE_ATTESA_PR.findall(testo):
            if int(n) in unite:
                return f"read_thread del {_iso(quando)}: aspettava la PR #{n}, che è unita"
            attese_non_unite = True
    if attese_non_unite or len(nodi) != 1:
        return None
    for nodo in nodi:
        dip = re.findall(r"R-\d+", nodo["campi"].get("Dip", ""))
        if nodo["stato"] != "x" and dip and all(per_id_nodo.get(d, {}).get("stato") == "x" for d in dip):
            return f"nodo {nodo['id']} aperto con tutte le Dip chiuse ({', '.join(dip)})"
    return None


FONTE_CODA = "voce di coda del thread"


def nodi_del_thread(t: dict, per_thread: dict, per_id_nodo: dict, messaggi: list[dict],
                    prs: list[dict] | None, cfg: dict, coda: dict[str, dict] | None = None) -> tuple[list[dict], str | None]:
    """(nodi, fonte): dal campo Thread del piano; poi da una riga «Nodo: R-xxx» nei messaggi del thread; poi
    dall'id di nodo nel titolo di una PR abbinata per suffisso di sessione; infine dal nodo dichiarato nella voce
    di coda del thread (solo id che il piano conosce)."""
    nodi = per_thread.get(slug(t["title"]), [])
    if nodi:
        return nodi, f"campo {cfg['campo_thread']} del piano"
    def _quando(m: dict) -> str:
        return str(m.get("created_at") or "")
    for m in sorted(messaggi or [], key=_quando, reverse=True):  # la riga «Nodo:» più recente vince
        b = m.get("body")
        testo = b if isinstance(b, str) else ""
        trovati = [nid for nid in RE_NODO_RIGA.findall(testo) if nid in per_id_nodo]
        if trovati:
            return [per_id_nodo[trovati[-1]]], "riga «Nodo:» nei messaggi del thread"
    suf = suffisso_sessione(t.get("session_id"))
    if suf:
        for p in prs or []:
            if suffisso_sessione(p.get("session_id")) == suf:
                for nid in re.findall(r"\b" + cfg["id_nodo_regex"] + r"\b", str(p.get("title") or "")):
                    if nid in per_id_nodo:
                        return [per_id_nodo[nid]], f"titolo della PR #{p.get('number')}"
    voce = voce_coda(coda, t["title"]) if coda else None
    if voce:
        dalla_coda = [per_id_nodo[n] for n in dict.fromkeys(voce["nodi"]) if n in per_id_nodo]
        if dalla_coda:
            return dalla_coda, FONTE_CODA
    return [], None


PAROLE_VUOTE = frozenset("il lo la le gli un una uno i di del dello della dei degli delle da dal dalla dai dalle in nel "
                         "nella nei nelle sul sulla per con su tra fra che chi come e ed o ma non si al alla alle agli "
                         "ai a se".split())
PROPOSTA_NUOVO = "proporre un nodo nuovo con una PR sul piano"


def _parole(testo: str) -> set[str]:
    """Le parole che contano di un titolo, ridotte ai primi sei caratteri (il singolare e il plurale si incontrano)."""
    return {w[:6] for w in slug(testo).split("-") if len(w) > 2 and w not in PAROLE_VUOTE}


def proponi_nodo(titolo: str, piano: list[dict], cfg: dict) -> dict:
    """Il suggerimento per un thread senza nodo: il nodo del piano il cui titolo somiglia di più (coseno sulle
    parole, 0..1), se supera `soglia_proposta_nodo`; altrimenti «proporre un nodo nuovo con una PR sul piano».
    È un suggerimento: non scrive niente e non collega niente da solo."""
    mie = _parole(titolo)
    punteggi = []
    for n in piano:
        loro = _parole(n["titolo"])
        comuni = len(mie & loro)
        if comuni:
            punteggi.append((comuni / (len(mie) * len(loro)) ** 0.5, n["stato"] != "x", n["id"], n["titolo"]))
    punteggi.sort(key=lambda x: (-x[0], not x[1], x[2]))  # a pari punteggio, prima il nodo aperto
    candidati = [{"nodo": i, "titolo": tit, "punteggio": round(sc, 2)} for sc, _, i, tit in punteggi[:3]]
    soglia = float(cfg["soglia_proposta_nodo"])
    if candidati and candidati[0]["punteggio"] >= soglia:
        c = candidati[0]
        return {"tipo": "nodo_esistente", "nodo": c["nodo"], "titolo_nodo": c["titolo"], "punteggio": c["punteggio"],
                "testo": f"collegare il thread a {c['nodo']} (suggerimento: somiglianza {c['punteggio']}, da verificare) "
                         f"con `Thread:` sul nodo", "candidati": candidati}
    return {"tipo": "nodo_nuovo", "nodo": None, "titolo_nodo": None,
            "punteggio": candidati[0]["punteggio"] if candidati else 0.0,
            "testo": PROPOSTA_NUOVO, "candidati": candidati}


def chiave_senza_nodo(t: dict) -> str:
    """La chiave nel registro dei giri: `thread:ID`, mai il titolo."""
    return "thread:" + re.sub(r"[^A-Za-z0-9_.-]", "-", str(t["id"]))[:80]


def senza_nodo(a_thread: list[dict], piano: list[dict], prima: set[str] | None, ora: datetime, cfg: dict) -> list[dict]:
    """I thread non risolti che, dopo tutte le fonti di nodo, restano senza: ognuno con la proposta. `prima` è
    l'elenco del giro precedente (None se non c'è storia): `da_piu_giri` è vero per chi c'era già."""
    righe = []
    for t in a_thread:
        if t.get("resolved") or t.get("_nodi"):
            continue
        k = chiave_senza_nodo(t)
        righe.append({"id": t["id"], "title": t["title"], "state": t["state"], "eta_ore": _eta_ore(t, ora),
                      "chiave": k, "proposta": proponi_nodo(t["title"], piano, cfg),
                      "da_piu_giri": prima is not None and k in prima})
    return righe


def _eta_ore(t: dict, ora: datetime) -> float | None:
    m = _minuti(t.get("ultima_attivita"), ora)
    return None if m is None else round(m / 60, 1)


def azioni_fermi(a_thread: list[dict], azioni: list[dict], ora: datetime, cfg: dict) -> tuple[list[dict], list[dict]]:
    """(azioni `fermo_da`, censimento `fermi`). Ogni thread non risolto e non working: età, nodo, fonte del nodo
    e azione che lo muove. Uno fermo da più di `fermo_da_ore` senza nessun gesto riceve `fermo_da`, che è un
    gesto: dirlo a una persona e collegarlo a un nodo. Nessun thread resta in attesa senza che lo si dica."""
    gesti: dict = {}
    for az in azioni:
        tid = az.get("thread_id") if az["tipo"] == "via" else (az.get("thread") or {}).get("id")
        if tid is not None:
            gesti.setdefault(tid, []).append(az["tipo"])
    nuove, fermi = [], []
    for t in a_thread:
        if t.get("resolved") or t["state"] == "working":
            continue
        eta = _eta_ore(t, ora)
        sue = gesti.get(t["id"], [])
        mosse = [g for g in sue if g not in NON_GESTI]
        nodi = [n["id"] for n in t.get("_nodi", [])]
        voce = {"id": t["id"], "title": t["title"], "state": t["state"], "eta_ore": eta, "nodi": nodi,
                "fonte_nodo": t.get("_fonte_nodo"), "azioni": list(sue)}
        fermi.append(voce)
        if not mosse and eta is not None and eta >= float(cfg["fermo_da_ore"]):
            voce["azioni"].append("fermo_da")
            nuove.append(_azione("fermo_da", t, f"{t['state']} da {eta} ore senza nessun gesto che lo muova: dillo "
                                 "a una persona e collegalo a un nodo (R-070)",
                                 [f"ultima attività {t['ultima_attivita']}"] + ([f"azioni: {', '.join(sue)}"] if sue else []),
                                 eta_ore=eta, nodi=nodi, fonte_nodo=t.get("_fonte_nodo"),
                                 aspetta="una persona" if t["state"] == "blocked" else "un gesto o una prova"))
    return nuove, fermi


def calcola(a_thread: list[dict], sessioni: list[dict], piano: list[dict], ms: list[dict], coda: dict[str, dict],
            gradino: dict | None, urgenti: set[str], non_urgenti: set[str], cfg: dict, ora: datetime,
            con_piano: bool, prs: list[dict] | None = None, troncato: bool = False,
            git: dict[int, dict] | None = None, letture: dict[str, list[dict]] | None = None,
            voci_stato: list[dict] | None = None) -> tuple[list[dict], list[dict]]:
    prs_tutte = prs_con_git(prs, git or {}) if prs is not None else None
    per_thread: dict[str, list[dict]] = {}
    for p in piano:
        if p["campi"].get(cfg["campo_thread"]):
            per_thread.setdefault(slug(p["campi"][cfg["campo_thread"]]), []).append(p)
    per_id_nodo = {p["id"]: p for p in piano}
    letture_date = letture is not None
    letture = letture or {}
    voci_stato = voci_stato or []
    unite = pr_unite(ms, prs_tutte)
    attesa = float(cfg["attesa_via_min"])

    def urgente(t: dict, nodi: list[dict]) -> tuple[bool, str]:
        chiavi = {slug(t["title"]), slug(str(t["id"]))}
        if t["state"] == "review_ready":
            return True, "in review_ready"
        if chiavi & urgenti or any(slug(n["id"]) in urgenti for n in nodi):
            return True, "indicato in --urgenti"
        if chiavi & non_urgenti or any(slug(n["id"]) in non_urgenti for n in nodi):
            return False, "indicato in --non-urgenti"
        if not nodi:
            return True, "senza nodo nel piano: non so se è sul cammino critico, non lo fermo"
        for n in nodi:
            if n["stato"] != "x" and (n["campi"].get(cfg["campo_urgenza"], "").strip().lower() == "high"
                                      or n["campi"].get(cfg["campo_ordine"], "").strip().isdigit()):
                return True, f"nodo {n['id']} sul cammino critico ({cfg['campo_urgenza']} high o {cfg['campo_ordine']})"
        return False, "nodo " + ", ".join(n["id"] for n in nodi) + " fuori dal cammino critico"

    azioni, saltati = [], []
    margine = timedelta(seconds=float(cfg["margine_reset_s"]))
    sopra = gradino is not None and gradino["gradino"] != "0"
    g_reset = _ora(gradino["reset"]) if sopra and gradino["reset"] else None
    ripartenza = _iso(g_reset + margine) if g_reset else None
    aperte = {suffisso_sessione(p.get("session_id")): p for p in (prs_tutte or [])
              if str(p.get("state") or "").strip().lower() in ("draft", "open") and suffisso_sessione(p.get("session_id"))}
    da_limite: set = set()
    for t in a_thread:
        messaggi = letture.get(t["id"], [])
        nodi, fonte_nodo = nodi_del_thread(t, per_thread, per_id_nodo, messaggi, prs_tutte, cfg, coda)
        t["_nodi"], t["_fonte_nodo"] = nodi, fonte_nodo
        if fonte_nodo == FONTE_CODA:
            prova_nodo = [f"nodo {', '.join(n['id'] for n in nodi)} da {fonte_nodo}"]
        else:
            prova_nodo = [f"nodo da {fonte_nodo}"] if fonte_nodo and not fonte_nodo.startswith("campo ") else []
        fermo_min = _minuti(t["ultima_attivita"], ora)
        quieto = fermo_min is None or fermo_min > attesa
        if t["resolved"]:
            saltati.append({"thread": t["title"], "motivo": "già risolto"})
        elif t["state"] in cfg["stati_risolvibili"]:
            pr_aperta = aperte.get(suffisso_sessione(t.get("session_id")))
            visibili = {suffisso_sessione(p.get("session_id")) for p in (prs_tutte or [])}
            aperte_card = card_aperte(messaggi)
            if prs is not None and troncato and pr_aperta is None and suffisso_sessione(t.get("session_id")) not in visibili:
                azioni.append(_azione("manca", t, "list_prs è troncato: la PR del thread potrebbe essere aperta",
                                      [], mancano=[MANCA_PR_NON_VISIBILE]))
            elif pr_aperta is not None:
                saltati.append({"thread": t["title"], "motivo": f"PR #{pr_aperta.get('number')} ancora aperta: "
                                "non si chiude il thread (vedi `via`)"})
            elif aperte_card:
                saltati.append({"thread": t["title"], "motivo": f"card senza risposta ({', '.join(map(str, aperte_card))}): "
                                "non si chiude (vedi `riproponi`)"})
            elif attese_aperte := [n for n in pr_attese(messaggi, ora) if n not in unite]:
                saltati.append({"thread": t["title"], "motivo": "aspetta la PR " + ", ".join(f"#{n}" for n in attese_aperte)
                                + ", non ancora unita: non si chiude"})
            elif (resta := lavoro_dichiarato(t, messaggi, voci_stato, ora)) is not None:
                if quieto:
                    azioni.append(_azione("prosegui", t, "ha dichiarato lavoro che resta: non si chiude, si fa proseguire",
                                          [resta] + prova_nodo, messaggio=cfg["messaggio_prosegui"]))
                else:
                    saltati.append({"thread": t["title"], "motivo": f"lavoro dichiarato, fermo da {fermo_min} minuti: ha ancora tempo"})
            elif letture_date and t["id"] not in letture:
                azioni.append(_azione("manca", t, "letture date, ma non quella di questo thread", [],
                                      mancano=[MANCA_LETTURA]))
            else:
                # il nodo che dice la voce di coda non cambia la prova: la voce c'è, ed è quella che chiude
                r = azione_risolvi(t, [] if fonte_nodo == FONTE_CODA else nodi, ms, coda, con_piano, cfg)
                sb = sblocco(t, nodi, per_id_nodo, messaggi, unite, ora) if r["tipo"] != "risolvi" else None
                if sb and quieto:
                    azioni.append(_azione("sbloccato", t, "quello che aspettava è arrivato: riparte",
                                          [sb] + prova_nodo, messaggio=cfg["messaggio_sbloccato"]))
                else:
                    r["prove"].extend(prova_nodo)
                    if r["tipo"] == "risolvi" and not letture_date:
                        r["prove"].append("senza --letture: lavoro dichiarato, card e PR attese non controllati, "
                                          "leggi il thread prima di chiuderlo")
                    azioni.append(r)
        elif t["state"] == "blocked":
            sb = sblocco(t, nodi, per_id_nodo, messaggi, unite, ora)
            if sb and quieto and not card_aperte(messaggi):
                azioni.append(_azione("sbloccato", t, "bloccato, ma quello che aspettava è arrivato: riparte",
                                      [sb] + prova_nodo, messaggio=cfg["messaggio_sbloccato"]))
            else:
                saltati.append({"thread": t["title"], "motivo": "bloccato, serve una persona (con una PR verde in attesa: vedi `via`)"})
        elif t["state"] in ("failed", "stopped"):
            sess, ambigue = abbina_sessione(t, sessioni)
            if ambigue:
                azioni.append(_azione("manca", t, "più sessioni con lo stesso titolo", [],
                                      mancano=["abbinamento ambiguo: il titolo coincide con le sessioni "
                                               + ", ".join(str(s["id"]) for s in ambigue)
                                               + " (serve session_id nel thread)"]))
                continue
            info = limite_d_uso(t, sess, ora, cfg)
            reset, fonti = info["reset"], info["fonti"]
            if info["limite"]:
                da_limite.add(id(t))
            if not info["limite"]:
                soglia = float(cfg["ripresa_senza_limite_ore"]) * 60
                if fermo_min is not None and fermo_min >= soglia:
                    azioni.append(_azione("riprendi", t, f"{t['state']} da {fermo_min // 60} ore senza un limite d'uso "
                                          "riconoscibile: si riprende (R-070)",
                                          [f"ultima attività {t['ultima_attivita']}"] + prova_nodo,
                                          perche="senza_limite", r070=True,
                                          messaggio=cfg["messaggio_ripresa_senza_limite"]))
                else:
                    saltati.append({"thread": t["title"], "motivo": f"{t['state']} senza un limite d'uso riconoscibile"})
            elif info["problemi"]:
                azioni.append(_azione("manca", t, "fermo per un limite d'uso, ma l'ora di reset non è affidabile",
                                      fonti, mancano=info["problemi"]))
            elif reset is None:
                azioni.append(_azione("manca", t, "fermo per un limite d'uso, ma non so quando si azzera", fonti,
                                      mancano=["l'ora di reset (resetsAt o «resets ...» nel dettaglio)"]))
            else:
                pronto = reset + margine
                if sopra:
                    perche = (f"gradino {gradino['gradino']}: settimana {gradino['seven_day']:.2f}, "
                              f"cinque ore {gradino['five_hour']:.2f}")
                    if pronto <= ora:
                        azioni.append(_azione("attendi", t, f"il suo limite si è azzerato il {_iso(reset)}, ma {perche}: "
                                              "non riparte finché la finestra sopra soglia non si azzera", fonti,
                                              quando=ripartenza))
                    elif g_reset is None:
                        azioni.append(_azione("manca", t, f"{perche}: la ripresa non si può programmare", fonti,
                                              mancano=["il reset della finestra sopra soglia (manca nel registro)"]))
                    else:
                        azioni.append(_azione("programma", t, f"il limite d'uso si azzera il {_iso(reset)}; {perche}: "
                                              "riparte col più tardo dei due reset", fonti,
                                              quando=_iso(max(pronto, g_reset + margine)),
                                              messaggio=cfg["messaggio_ripresa"]))
                elif pronto <= ora:
                    azioni.append(_azione("riprendi", t, f"il limite d'uso si è azzerato il {_iso(reset)}", fonti,
                                          messaggio=cfg["messaggio_ripresa"]))
                else:
                    azioni.append(_azione("programma", t, f"il limite d'uso si azzera il {_iso(reset)}", fonti,
                                          quando=_iso(pronto), messaggio=cfg["messaggio_ripresa"]))
        elif t["state"] == "working" and gradino and gradino["gradino"] in ("b", "c"):
            u, perche = urgente(t, nodi)
            if u:
                saltati.append({"thread": t["title"], "motivo": f"urgente ({perche}): non si ferma"})
                continue
            g = gradino["gradino"]
            prova = [f"lettura del {gradino['osservata']}"]
            if g_reset is None:
                azioni.append(_azione("manca", t, f"gradino {g}, ma il reset della finestra sopra soglia non è nel registro: "
                                      "non so fino a quando fermarlo", prova,
                                      mancano=["il reset della finestra sopra soglia (manca nel registro)"]))
            elif g == "b":
                azioni.append(_azione("pausa", t, f"gradino b: finestre a settimana {gradino['seven_day']:.2f}, "
                                      f"cinque ore {gradino['five_hour']:.2f}; non urgente ({perche})",
                                      prova, quando=ripartenza))
            else:
                azioni.append(_azione("emergenza", t, f"gradino c: cinque ore a {gradino['five_hour']:.2f}; "
                                      f"non urgente ({perche})", prova, quando=ripartenza))
    if prs is not None:
        ferme, _ = aspetta_jfs(a_thread, letture, prs_tutte, cfg)
        via, saltati_via = azioni_via(a_thread, prs, piano, con_piano, da_limite, gradino, troncato, cfg, ora, git, ferme)
        azioni.extend(via)
        saltati.extend(saltati_via)
    if letture:
        carte, saltati_carte = azioni_carte(a_thread, letture, ora, cfg)
        azioni.extend(carte)
        saltati.extend(saltati_carte)
    return azioni, saltati


# ---------------------------------------------------------------- lo stato del compito (R-160)

def leggi_stato_compito(percorso: Path) -> tuple[list[dict], list[str]]:
    """(voci, problemi) del registro stato-compito: una riga JSON per evento (ora, sessione, evento).
    Un file che non c'è è un registro vuoto."""
    if not percorso.is_file():
        return [], []
    voci, problemi = [], []
    for n, riga in enumerate(percorso.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if not riga.strip():
            continue
        try:
            v = json.loads(riga)
            if not isinstance(v, dict) or not v.get("evento") or not v.get("ora"):
                raise ValueError("senza evento o ora")
            v["_ora"] = _ora(str(v["ora"]))
            voci.append(v)
        except (json.JSONDecodeError, ValueError, ErroreInput) as e:
            problemi.append(f"riga {n}: {e}")
    return voci, problemi


def azioni_stato(a_thread: list[dict], voci: list[dict], ora: datetime, cfg: dict) -> tuple[list[dict], list[dict]]:
    """`stato` per ogni thread working (non risolto) con session_id che non ha uno Stato entro
    `stato_max_min` minuti o che ha eluso il hook dopo l'ultimo Stato. Senza session_id: in `saltati`."""
    limite = ora - timedelta(minutes=float(cfg["stato_max_min"]))
    finestra_elusi = ora - timedelta(hours=float(cfg["eluso_ore"]))
    azioni, saltati = [], []
    for t in a_thread:
        if t.get("resolved"):
            continue
        if t.get("session_id"):
            recenti = [v for v in voci if della_sessione(v, t["session_id"]) and v["evento"] == "eluso"
                       and v["_ora"] >= finestra_elusi]
            if recenti:
                ids = [v.get("id") or "senza id" for v in recenti]
                azioni.append(_azione("eluso", t, f"hook dello Stato eluso {len(recenti)} volte nelle ultime "
                                      f"{cfg['eluso_ore']} ore: la PR che porta il file eluso non passa la CI "
                                      "finché non è sanato", [f"registro stato-compito: {', '.join(ids)}"],
                                      elusi=len(recenti), ids=ids, messaggio=cfg["messaggio_eluso"]))
        if t["state"] != "working":
            continue
        if not t.get("session_id"):
            saltati.append({"thread": t["title"], "motivo": "stato del compito non verificabile: manca session_id"})
            continue
        sue = [v for v in voci if della_sessione(v, t["session_id"])]
        stati = [v["_ora"] for v in sue if v["evento"] == "stato"]
        ultimo = max(stati) if stati else None
        elusi = sum(1 for v in sue if v["evento"] == "eluso" and (ultimo is None or v["_ora"] > ultimo))
        if ultimo is not None and ultimo >= limite and not elusi:
            continue
        if ultimo is None:
            perche = "nessuno Stato del compito dichiarato nel registro"
        elif ultimo < limite:
            perche = f"ultimo Stato del compito il {_iso(ultimo)}, più vecchio di {cfg['stato_max_min']} minuti"
        else:
            perche = f"ultimo Stato il {_iso(ultimo)}"
        if elusi:
            perche += f"; hook eluso {elusi} volte dopo l'ultimo Stato"
        azioni.append(_azione("stato", t, perche, [f"registro stato-compito: {len(sue)} eventi della sessione"],
                              elusi=elusi, ultimo_stato=_iso(ultimo) if ultimo else None,
                              messaggio=cfg["messaggio_stato"]))
    return azioni, saltati


# ---------------------------------------------------------------- il registro dei giri

NON_GESTI = {"manca", "attendi", "allarme", "non_eseguita"}  # azioni senza un gesto da eseguire: non entrano nel giro
RE_CHIAVE = re.compile(r"^[a-z_]+:[#A-Za-z0-9_.-]{1,80}$")


def chiave(a: dict) -> str:
    """Una chiave senza titoli né testo: tipo e numero di PR, o tipo e id (card o thread)."""
    if a.get("pr") is not None and a["tipo"] in ("via", "riavvia", "chiudi"):
        return f"{a['tipo']}:#{a['pr']}"
    if a.get("card"):
        return f"{a['tipo']}:{a['card']}"
    tid = a.get("thread_id") if a["tipo"] == "via" else (a.get("thread") or {}).get("id")
    return f"{a['tipo']}:{tid or 'nessuno'}"


def leggi_giri(percorso: Path) -> tuple[list[dict], list[str]]:
    """(righe valide, problemi). Un file che non c'è è un registro vuoto."""
    if not percorso.is_file():
        return [], []
    righe, problemi = [], []
    for n, riga in enumerate(percorso.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if not riga.strip():
            continue
        try:
            righe.append(valida_riga_giro(json.loads(riga)))
        except (json.JSONDecodeError, ErroreInput) as e:
            problemi.append(f"riga {n}: {e}")
    return righe, problemi


def _ora_piena(testo) -> datetime:
    """Come `_ora`, ma una data vuota o assente è un errore: nel registro non vale «adesso»."""
    if not isinstance(testo, str) or not testo.strip():
        raise ErroreInput(f"ora mancante o vuota nel registro dei giri: {testo!r}")
    return _ora(testo)


def valida_riga_giro(v) -> dict:
    """Una riga del registro: {tipo: giro, ora, trovate, pendenti} o {tipo: eseguite, giro, ora, chiavi}.
    Solo chiavi (tipo:#pr, tipo:id): niente titoli, testo o dati personali."""
    if not isinstance(v, dict) or v.get("tipo") not in ("giro", "eseguite"):
        raise ErroreInput("riga del registro dei giri senza tipo giro/eseguite")
    _ora_piena(v.get("ora"))
    campi = ("trovate", "pendenti") if v["tipo"] == "giro" else ("chiavi",)
    if v["tipo"] == "eseguite":
        _ora_piena(v.get("giro"))
    # R-140: senza_nodo (thread:ID), sospese (jfs:…, ciò che aspetta Jfs), non_provate (np_tipo:ID), avanzamento
    # (conti di piano e milestone, solo numeri) per un giro; prove (chiave -> msg:ID, pr:N, …) per le eseguite
    facoltativi = ("senza_nodo", "sospese", "non_provate") if v["tipo"] == "giro" else ()
    ammessi = {"tipo", "ora", "giro", *campi, *facoltativi, *(("avanzamento",) if v["tipo"] == "giro" else ("prove",))}
    if set(v) - ammessi:
        raise ErroreInput(f"campi non ammessi nel registro dei giri: {sorted(set(v) - ammessi)}")
    for c in (*campi, *(f for f in facoltativi if f in v)):
        if not isinstance(v.get(c), list) or not all(isinstance(x, str) and RE_CHIAVE.match(x) for x in v[c]):
            raise ErroreInput(f"«{c}» deve essere una lista di chiavi tipo:#pr o tipo:id")
    if "avanzamento" in v and not _solo_numeri(v["avanzamento"]):
        raise ErroreInput("«avanzamento» deve contenere solo numeri (conti di nodi e criteri), mai testo")
    if "prove" in v:
        pr = v["prove"]
        if not isinstance(pr, dict) or set(pr) - set(v["chiavi"]) or not all(
                isinstance(x, str) and RE_PROVA.match(x) for x in pr.values()):
            raise ErroreInput("«prove» deve associare a ogni chiave segnata una prova msg:ID, stato:ID, pr:N, "
                              "nodo:R-nnn, visto:R-nnn o salto:motivo")
    return v


def _solo_numeri(x) -> bool:
    if isinstance(x, bool):
        return False
    if isinstance(x, int):
        return True
    if isinstance(x, dict):
        return all(isinstance(k, str) and len(k) < 40 and _solo_numeri(v) for k, v in x.items())
    return False


def stato_giri(righe: list[dict]) -> tuple[dict | None, set[str]]:
    """(ultimo giro, chiavi eseguite per quel giro)."""
    giri = [r for r in righe if r["tipo"] == "giro"]
    if not giri:
        return None, set()
    ultimo = sorted(giri, key=lambda r: _ora(r["ora"]))[-1]  # a parità di ora, l'ultimo del file
    eseguite = {c for r in righe if r["tipo"] == "eseguite" and _ora(r["giro"]) == _ora(ultimo["ora"])
                for c in r["chiavi"]}
    return ultimo, eseguite


def senza_nodo_del_giro(righe: list[dict]) -> set[str] | None:
    """I thread senza nodo dell'ultimo giro che li registrava, o None se nessun giro li registrava."""
    con_elenco = sorted((r for r in righe if r["tipo"] == "giro" and "senza_nodo" in r), key=lambda r: _ora(r["ora"]))
    return set(con_elenco[-1]["senza_nodo"]) if con_elenco else None


def azioni_giri(righe: list[dict], ora: datetime, cfg: dict) -> tuple[list[dict], list[str]]:
    """`allarme` se l'ultimo giro è più vecchio di giri_max_min; `non_eseguita` per ogni azione dell'ultimo giro
    che nessuno ha segnato con --eseguite."""
    ultimo, eseguite = stato_giri(righe)
    registro = {"id": None, "title": "registro dei giri", "state": "-", "ultima_attivita": None}
    if ultimo is None:
        return [], ["registro dei giri vuoto: questo è il primo giro"]
    azioni = []
    m = int((ora - _ora(ultimo["ora"])).total_seconds() // 60)
    if m > float(cfg["giri_max_min"]):
        azioni.append(_azione("allarme", {**registro, "ultima_attivita": ultimo["ora"]},
                              f"l'ultimo giro è di {m} minuti fa (soglia {cfg['giri_max_min']}): la sveglia si è fermata",
                              [f"registro: giro del {ultimo['ora']}"]))
    for c in ultimo["trovate"]:
        if c not in eseguite:
            azioni.append(_azione("non_eseguita", registro, f"l'azione {c} del giro del {ultimo['ora']} non è stata "
                                  "eseguita: eseguila ora o spiega perché no", [f"registro: giro del {ultimo['ora']}"],
                                  chiave_giro=c))
    return azioni, []


def scrivi_riga(percorso: Path, riga: dict) -> None:
    valida_riga_giro(riga)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    with percorso.open("a", encoding="utf-8") as f:
        f.write(json.dumps(riga, ensure_ascii=False, separators=(",", ":")) + "\n")


def cmd_eseguite(giri: Path, chiavi: str, ora: datetime) -> int:
    righe, problemi = leggi_giri(giri)
    ultimo, _ = stato_giri(righe)
    if ultimo is None:
        raise ErroreInput(f"nessun giro in {giri}: --eseguite segna le azioni dell'ultimo giro")
    prove = parse_eseguite(chiavi)
    elenco = list(prove)
    ammesse = set(ultimo["trovate"]) | set(ultimo["pendenti"])  # una pendente del giro prima si chiude qui
    ignote = [c for c in elenco if c not in ammesse]
    if ignote:
        raise ErroreInput(f"chiavi non nell'ultimo giro ({ultimo['ora']}), né fra le trovate né fra le pendenti: "
                          f"{', '.join(ignote)}")
    scrivi_riga(giri, {"tipo": "eseguite", "giro": ultimo["ora"], "ora": _iso(ora), "chiavi": elenco, "prove": prove})
    print(f"segnate {len(elenco)} azioni del giro del {ultimo['ora']}, ognuna con la sua prova: al giro dopo la sveglia "
          "cerca l'effetto, e senza effetto l'azione torna come `non_provata`")
    return 0


def cmd_check_giri(giri: Path, ora: datetime, cfg: dict) -> int:
    """Esce 1 se il registro è vuoto, fermo da più di giri_max_min o se l'ultimo giro porta azioni pendenti."""
    righe, problemi = leggi_giri(giri)
    for pr in problemi:
        print(f"{giri}: {pr}")
    ultimo, eseguite = stato_giri(righe)
    if ultimo is None:
        print(f"{giri}: nessun giro registrato")
        return 1
    m = int((ora - _ora(ultimo["ora"])).total_seconds() // 60)
    esito = 0
    if m > float(cfg["giri_max_min"]):
        print(f"{giri}: l'ultimo giro è del {ultimo['ora']}, {m} minuti fa (soglia {cfg['giri_max_min']})")
        esito = 1
    aperte = [c for c in ultimo["pendenti"] if c not in eseguite]
    if aperte:
        print(f"{giri}: il giro del {ultimo['ora']} ha trovato azioni del giro prima non eseguite: "
              + ", ".join(aperte))
        esito = 1
    if ultimo.get("non_provate"):
        print(f"{giri}: azioni segnate eseguite senza effetto nel giro del {ultimo['ora']}: " + ", ".join(ultimo["non_provate"]))
        esito = 1
    if problemi:
        esito = 1
    if esito == 0:
        print(f"{giri}: ultimo giro del {ultimo['ora']} ({m} minuti fa), nessuna azione pendente")
    return esito


def cmd_check_nodi(giri: Path) -> int:
    """Esce 1 se un thread non risolto è senza nodo in entrambi gli ultimi due giri (R-140): nessun thread resta
    senza nodo per più di un giro. Esce 0 senza storia (meno di due giri con l'elenco) o se nessuno si ripete."""
    righe, problemi = leggi_giri(giri)
    for pr in problemi:
        print(f"{giri}: {pr}")
    giri_ok = sorted((r for r in righe if r["tipo"] == "giro" and "senza_nodo" in r),
                     key=lambda r: _ora(r["ora"]))[-2:]  # gli ultimi due che hanno l'elenco; a parità di ora, l'ordine del file
    if len(giri_ok) < 2:
        print(f"{giri}: meno di due giri con l'elenco dei thread senza nodo: niente da confrontare")
        return 1 if problemi else 0
    ripetuti = sorted(set(giri_ok[0]["senza_nodo"]) & set(giri_ok[1]["senza_nodo"]))
    if ripetuti:
        print(f"{giri}: ERRORE, senza nodo da più di un giro (giri del {giri_ok[0]['ora']} e del {giri_ok[1]['ora']}): "
              + ", ".join(ripetuti))
        return 1
    print(f"{giri}: nessun thread senza nodo da più di un giro ({len(giri_ok[1]['senza_nodo'])} senza nodo nell'ultimo)")
    return 1 if problemi else 0


def cmd_accetta_giri(testo: str, giri: Path) -> int:
    """Valida righe JSONL arrivate da fuori (repository_dispatch) e le scrive: rifiuta tutto alla prima riga storta."""
    righe = []
    for n, riga in enumerate(testo.splitlines(), 1):
        if riga.strip():
            try:
                righe.append(valida_riga_giro(json.loads(riga)))
            except json.JSONDecodeError as e:
                raise ErroreInput(f"riga {n} non è JSON: {e}") from e
    if not righe:
        raise ErroreInput("nessuna riga di giro ricevuta")
    for r in righe:
        scrivi_riga(giri, r)
    print(f"{len(righe)} righe accettate in {giri}")
    return 0


# ---------------------------------------------------------------- uscita

def stampa(esito: dict) -> None:
    g = esito["gradino"]
    print(f"Sveglia delle {esito['ora']}: gradino " + (f"{g['gradino']} (settimana {g['seven_day']:.2f}, "
          f"cinque ore {g['five_hour']:.2f}, lettura del {g['osservata']})" if g else "non valutabile"))
    for av in esito["avvisi"]:
        print(f"Avviso: {av}")
    print(("Avvio consentito: " if esito["avvio"] else "NESSUN AVVIO: ") + esito["avvio_motivo"])
    if not esito["azioni"]:
        print("Nessuna azione.")
    for az in esito["azioni"]:
        if az["tipo"] == "via":
            coda_txt = "  <- prima in coda (il merge è uno alla volta)" if az["posizione"] == 1 else ""
            nome = az.get("etichetta") or "dai il via / riavvia"
            print(f"{'via':<10} {nome} ({az['gesto']}): {az['thread']}  [PR #{az['pr']}, CI {az['ci']}, "
                  f"posizione {az['posizione']}]{coda_txt}")
            print(f"  motivo: {az['motivo']}")
            print(f"  prove: " + "; ".join(az["prove"]))
            if az.get("url"):
                print(f"  url: {az['url']}")
            if az.get("thread_id"):
                print(f"  thread_id: {az['thread_id']}")
            print(f"  messaggio: {az['messaggio']}" if az["messaggio"] else "  messaggio: nessuno")
            continue
        t = az["thread"]
        print(f"{az['tipo']:<10} {t['title']}  [{t['id']}, {t['state']}]")
        print(f"  motivo: {az['motivo']}")
        if az.get("mancano"):
            print("  mancano: " + "; ".join(az["mancano"]))
        if az["prove"]:
            print("  prove: " + "; ".join(az["prove"]))
        if az.get("quando"):
            print(f"  quando (UTC, per send_later): {az['quando']}")
        if az.get("pr"):
            print(f"  PR #{az['pr']}: {az.get('url')}")
        if az.get("domanda"):
            print(f"  domanda: {az['domanda']}")
            if az.get("opzioni"):
                print("  opzioni: " + " | ".join(str(o["label"]) for o in az["opzioni"])
                      + f"  (consigliata: {az.get('consigliata')}, destinatario: {az.get('destinatario')})")
        if az.get("chiave_giro"):
            print(f"  chiave: {az['chiave_giro']}")
        if az.get("messaggio"):
            print(f"  messaggio: {az['messaggio']}")
        if az.get("istruzioni"):
            print("  istruzioni per il thread nuovo:\n    " + az["istruzioni"].replace("\n", "\n    "))
        if az.get("comando"):
            print(f"  comando: {az['comando']}")
    if esito.get("prove"):
        pv = esito["prove"]
        print(f"Prove delle azioni segnate: {pv['verificate']} con effetto, {pv['fallite']} senza (tornano come "
              f"`non_provata`), {pv['in_verifica']} in verifica, {pv['saltate']} saltate")
    if esito.get("piano"):
        pn = esito["piano"]
        print(f"Piano: {pn['fatti']}/{pn['nodi']} nodi fatti" + (f", {pn['pronti']} pronti, {pn['lavorano']} thread working "
              f"su {pn['posti'] + pn['lavorano']} posti" if "pronti" in pn else ""))
    for m, d in (esito.get("milestone") or {}).items():
        print(f"Milestone {m}: {d['nodi_fatti']}/{d['nodi_totali']} nodi"
              + (f", criteri {d['criteri_veri']}/{d['criteri_totali']}" if "criteri_veri" in d and "criteri_totali" in d else ""))
    for e in esito.get("milestone_eccezioni") or []:
        print(f"  ECCEZIONE milestone: {e['nodo']}: {e['motivo']}")
    if esito.get("attesa_jfs"):
        print(f"In attesa di Jfs ({len(esito['attesa_jfs'])}): " + "; ".join(
            f"{x['domanda']} → consigliata: {x['consigliata'] or 'nessuna'}" for x in esito["attesa_jfs"]))
    if esito.get("sospese"):
        print("Sospese (aspettano Jfs): " + ", ".join(esito["sospese"]))
    senza = esito.get("senza_nodo") or []
    if senza:
        print(f"Senza nodo ({len(senza)}): thread non risolti che nessuna fonte collega a un nodo del piano")
        for r in senza:
            p = r["proposta"]
            print(f"  - {r['title']}  [{r['id']}, {r['state']}] -> {p['testo']}"
                  + (f"  (candidato {p['candidati'][0]['nodo']}, {p['candidati'][0]['punteggio']})"
                     if p["tipo"] == "nodo_nuovo" and p["candidati"] else ""))
            if r["da_piu_giri"]:
                print(f"    ERRORE: senza nodo da più di un giro ({r['chiave']}): collegalo o proponi il nodo")
    fermi = esito.get("fermi") or []
    if fermi:
        print(f"Thread fermi ({len(fermi)}): " + "; ".join(
            f"{f['title']} ({f['state']}, {f['eta_ore']} ore, nodo {', '.join(f['nodi']) or 'nessuno'}, "
            f"azioni {', '.join(f['azioni']) or 'nessuna'})" for f in fermi))
    if esito["saltati"]:
        print(f"Lasciati stare ({len(esito['saltati'])}): " + "; ".join(f"{s['thread']} ({s['motivo']})" for s in esito["saltati"]))


def _chiavi(gruppi: list[str]) -> set[str]:
    """Id o titoli separati da virgole -> la forma slug (la stessa per titoli, id di thread e id di nodo)."""
    return {slug(x) for gruppo in gruppi for x in gruppo.split(",") if x.strip()}


def esegui(a) -> int:
    ora, cfg = _ora(a.ora), carica_config(a.config)
    piu = len(a.threads) > 1
    thread = unisci_thread([leggi_thread(_leggi(f, "elenco dei thread"), vuoto_ok=piu) for f in a.threads])
    if not thread:
        raise ErroreInput("nessun thread riconoscibile in nessuna delle istantanee date")
    sessioni = leggi_sessioni([_leggi(f, "istantanea") for f in a.sessioni]) if a.sessioni else []
    piano = leggi_piano(_leggi(a.piano, "piano"), cfg) if a.piano else []
    ms = leggi_ms(_leggi(a.memoria_storica, "memoria storica"), cfg) if a.memoria_storica else []
    coda = file_di_coda(a.coda, cfg)
    prs, troncato = leggi_prs(_leggi(a.prs, "elenco delle PR")) if a.prs else (None, False)
    git = leggi_git(_leggi(a.git, "rami delle PR")) if a.git else None
    if git is not None and prs is None:
        prs = []
    letture = leggi_letture(a.letture) if a.letture else None
    registro = a.registro or (Path(cfg["registro"]) if cfg.get("registro") else None)
    gradino, avviso = gradino_dal_registro(registro, ora, cfg)
    avvio, avvio_motivo = avvio_dal_gradino(gradino, avviso)
    voci, problemi_stato = leggi_stato_compito(a.stato_compito) if a.stato_compito else ([], [])
    azioni, saltati = calcola(thread, sessioni, piano, ms, coda, gradino, _chiavi(a.urgenti), _chiavi(a.non_urgenti),
                              cfg, ora, a.piano is not None, prs, troncato, git, letture, voci)
    avvisi = [avviso] if avviso else []
    if a.stato_compito:
        avvisi.extend(f"registro stato-compito, {pr}" for pr in problemi_stato)
        da_stato, saltati_stato = azioni_stato(thread, voci, ora, cfg)
        azioni.extend(da_stato)
        saltati.extend(saltati_stato)
    da_fermi, fermi = azioni_fermi(thread, azioni, ora, cfg)
    azioni.extend(da_fermi)
    if a.giri:
        righe, problemi = leggi_giri(a.giri)
        avvisi.extend(f"registro dei giri, {pr}" for pr in problemi)
        da_giri, avvisi_giri = azioni_giri(righe, ora, cfg)
        azioni = da_giri + azioni
        avvisi.extend(avvisi_giri)
    # R-140, passo e: collega, visto, avvia; e le azioni segnate eseguite che non hanno lasciato effetto
    righe_giri = leggi_giri(a.giri)[0] if a.giri else []
    prs_tutte = prs_con_git(prs, git or {}) if prs is not None else None
    unite = pr_unite(ms, prs_tutte)
    entrati = nodi_con_pr_unita(piano, ms, unite) if a.piano and cfg["passo_e"] else {}
    misure_piano: dict = {}
    if a.piano and cfg["passo_e"]:
        senza_ora = senza_nodo(thread, piano, senza_nodo_del_giro(righe_giri), ora, cfg)
        azioni.extend(azioni_collega(senza_ora, thread, prs_tutte, piano, ora, cfg))
        azioni.extend(azioni_visto(piano, thread, entrati, cfg))
        da_avvio, saltati_avvio, misure_piano = azioni_avvia(piano, thread, prs_tutte, entrati, avvio, avvio_motivo,
                                                             righe_giri, ora, cfg)
        azioni.extend(da_avvio)
        saltati.extend(saltati_avvio)
    for az in azioni:
        az["chiave"] = az.get("chiave_giro") or chiave(az)
    # R-140: ciò che aspetta Jfs si riporta al coordinatore su card, con la consigliata, una volta ogni `riproponi_ore`
    if a.piano or a.prs:
        for az in azioni_pr_jfs(prs_tutte, thread, cfg, letture):
            az["chiave"] = az["chiave_giro"]
            azioni.append(az)
    attesa_jfs = [{"chiave": az["chiave"], "domanda": az.get("domanda"), "consigliata": az.get("consigliata"),
                   "thread": az["thread"]["title"], "pr": az.get("pr")} for az in azioni if az["tipo"] == "riproponi"]
    finestra = float(cfg["riproponi_ore"]) * 60
    ultime = {}
    for r in righe_giri:
        if r["tipo"] == "eseguite":
            for c in r["chiavi"]:
                if c.startswith("riproponi:"):
                    ultime[c] = max(ultime.get(c, _ora(r["ora"])), _ora(r["ora"]))
    tenute = []
    for az in azioni:
        u = ultime.get(az["chiave"]) if az["tipo"] == "riproponi" else None
        if u is not None and (ora - u).total_seconds() / 60 < finestra:
            saltati.append({"thread": az["thread"]["title"], "motivo": f"scheda già portata a Jfs alle {_iso(u)}: "
                            f"si ripropone nel riepilogo ogni {cfg['riproponi_ore']} ore"})
        else:
            tenute.append(az)
    azioni = tenute
    conteggi_prove: dict = {}
    if a.giri:
        fallite, conteggi_prove = verifica_prove(righe_giri, thread, prs_tutte, piano, letture,
                                                 {az["chiave"] for az in azioni}, ora, cfg)
        for az in fallite:
            az["chiave"] = az["chiave_giro"]
        rifatte = {az["originale"] for az in fallite}  # la non_provata dice già «rifalla»: niente doppione non_eseguita
        azioni = [az for az in azioni if not (az["tipo"] == "non_eseguita" and az.get("chiave_giro") in rifatte)]
        azioni = fallite + azioni
    avanzamento, eccezioni_milestone = avanzamento_milestone(
        piano, cfg, _leggi_milestone(a.milestone) if a.milestone else None)
    ferme_jfs, sospese = aspetta_jfs(thread, letture, prs_tutte, cfg)
    # R-140: senza piano non si sa chi ha un nodo; con il piano ogni thread non risolto senza nodo è elencato
    nodi_mancanti = (senza_nodo(thread, piano, senza_nodo_del_giro(righe_giri), ora, cfg)
                     if a.piano is not None else [])
    if a.scrivi_giro:
        trovate = sorted({az["chiave"] for az in azioni if az["tipo"] not in NON_GESTI})
        pendenti = sorted({az["chiave_giro"] for az in azioni if az["tipo"] == "non_eseguita"})
        riga = {"tipo": "giro", "ora": _iso(ora), "trovate": trovate, "pendenti": pendenti}
        if a.piano is not None:
            riga["senza_nodo"] = sorted(r["chiave"] for r in nodi_mancanti)
            conti = {"piano": {"nodi": len(piano), "fatti": sum(1 for n in piano if n["stato"] == "x"),
                               **{k: v for k, v in misure_piano.items()}},
                     **{f"milestone_{m}": d for m, d in avanzamento.items()}}
            riga["avanzamento"] = conti
        non_provate = sorted(az["chiave"] for az in azioni if az["tipo"] == "non_provata")
        for campo, valore in (("sospese", sospese), ("non_provate", non_provate)):
            if valore:  # un elenco vuoto non dice niente al coordinatore che arriva dopo
                riga[campo] = valore
        scrivi_riga(a.giri, riga)
    if troncato:
        avvisi.append("list_prs è troncato: ci sono PR non viste, e per quelle nessun «via» è possibile")
    esito = {"ora": _iso(ora), "gradino": gradino, "avvio": avvio, "avvio_motivo": avvio_motivo,
             "avvisi": avvisi, "azioni": azioni, "saltati": saltati, "fermi": fermi, "senza_nodo": nodi_mancanti,
             "prove": conteggi_prove, "sospese": sospese, "attesa_jfs": attesa_jfs, "piano": {"nodi": len(piano), "fatti": sum(1 for n in piano if n["stato"] == "x"),
                                                                      **misure_piano},
             "milestone": avanzamento, "milestone_eccezioni": eccezioni_milestone}
    if a.json:
        print(json.dumps(esito, indent=2, ensure_ascii=False, default=str))
    else:
        stampa(esito)
    return 1 if azioni else 0


# ---------------------------------------------------------------- R-140, passo e: avvia, prove, visto, collega

RE_PROVA = re.compile(r"^(msg|stato|pr|nodo|visto|salto):[#A-Za-z0-9_.-]{1,80}$")
# le prove ammesse per tipo di azione: la prova dice che cosa si è osservato, non che si è «fatto»
PROVE_PER_TIPO = {
    "risolvi": {"stato", "salto"},
    "via": {"pr", "msg", "salto"},
    "chiudi": {"pr", "stato", "salto"},
    "avvia": {"msg", "nodo", "salto"},
    "visto": {"visto", "salto"},
}
PROVE_DEFAULT = {"msg", "stato", "nodo", "salto"}


def _tipo_di(chiave_az: str) -> str:
    return chiave_az.split(":", 1)[0]


def parse_eseguite(testo: str) -> dict[str, str | None]:
    """«CHIAVE=PROVA,CHIAVE=PROVA» -> {chiave: prova}. Una chiave senza prova è rifiutata: «eseguita» è un'affermazione,
    la prova è ciò che si può controllare (messaggio mandato, thread risolto, PR unita, nodo spuntato)."""
    esito: dict[str, str | None] = {}
    senza = []
    for voce in (v.strip() for v in re.split(r",(?=[a-z_]+:)", testo)):  # la virgola dentro un salto:motivo non spezza
        if not voce:
            continue
        k, _, prova = voce.partition("=")
        k, prova = k.strip(), prova.strip()
        if not prova:
            senza.append(k)
            continue
        if not RE_PROVA.match(prova):
            raise ErroreInput(f"prova non valida per {k}: «{prova}» (usa msg:ID, stato:ID, pr:N, nodo:R-nnn, "
                              "visto:R-nnn o salto:motivo)")
        ammesse = PROVE_PER_TIPO.get(_tipo_di(k), PROVE_DEFAULT)
        if prova.split(":", 1)[0] not in ammesse:
            raise ErroreInput(f"per {k} la prova può essere: " + ", ".join(sorted(ammesse)) + f" (data: {prova})")
        esito[k] = prova
    if senza:
        raise ErroreInput("azioni segnate senza prova: " + ", ".join(senza) + ". Scrivi CHIAVE=PROVA "
                          "(msg:ID del thread a cui hai scritto, stato:ID del thread risolto, pr:N della PR unita, "
                          "nodo:R-nnn, visto:R-nnn) oppure CHIAVE=salto:motivo se non la esegui")
    return esito


def _dopo(testo, quando: datetime) -> bool:
    d = _ora_o_none(testo)
    return d is not None and d > quando


def _thread_della_pr(p: dict, a_thread: list[dict]) -> dict | None:
    k = suffisso_sessione(p.get("session_id"))
    return next((t for t in a_thread if k and suffisso_sessione(t.get("session_id")) == k), None)


def verifica_prove(righe: list[dict], a_thread: list[dict], prs: list[dict] | None, piano: list[dict],
                   letture: dict[str, list[dict]] | None, trovate_ora: set[str], ora: datetime,
                   cfg: dict) -> tuple[list[dict], dict]:
    """Per ogni azione segnata eseguita con prova nei due giri prima, cerca nello stato di adesso l'effetto che la
    prova promette. (azioni `non_provata`, conteggi). Senza effetto l'azione resta aperta: è la sola «chiusa»
    che la sveglia riconosce."""
    giri = sorted({r["ora"] for r in righe if r["tipo"] == "giro"}, key=_ora)[-2:]
    pretese: dict[str, tuple[str, datetime]] = {}
    for r in sorted((r for r in righe if r["tipo"] == "eseguite" and r.get("giro") in giri), key=lambda r: _ora(r["ora"])):
        for k, prova in (r.get("prove") or {}).items():
            pretese[k] = (prova, _ora(r["ora"]))
    for k in [k for k in pretese if k.startswith("np_")]:  # una non provata rifatta sostituisce la pretesa originale
        pretese[k[3:]] = pretese.pop(k)
    per_id = {t["id"]: t for t in a_thread}
    nodi_piano = {n["id"]: n for n in piano}
    letture = letture or {}
    registro = {"id": None, "title": "registro dei giri", "state": "-", "ultima_attivita": None}
    conteggi = {"verificate": 0, "fallite": 0, "in_verifica": 0, "saltate": 0, "non_verificabili": 0}
    fallite = []
    attesa = float(cfg["prova_attesa_min"])
    for k, (prova, quando) in sorted(pretese.items()):
        if prova.startswith("salto:"):
            conteggi["saltate"] += 1
            continue
        if (ora - quando).total_seconds() / 60 < attesa:
            conteggi["in_verifica"] += 1
            continue
        tipo, _, ident = k.partition(":")
        come = prova.split(":", 1)[0]
        ok, perche = None, ""
        t = per_id.get(ident)
        if come == "stato":  # prova «il thread è risolto»
            if t is None:
                ok, perche = None, "thread non nell'elenco"
            else:
                ok = bool(t.get("resolved"))
                perche = "il thread risulta ancora aperto" if not ok else ""
        elif come == "pr":  # prova «la PR è unita o chiusa»: serve la PR, con lo stato
            num = int(ident[1:]) if ident.startswith("#") and ident[1:].isdigit() else None
            p = next((x for x in prs or [] if x.get("number") == num), None)
            if p is None:
                ok, perche = None, "PR non nell'elenco"
            else:
                ok = str(p.get("state") or "").strip().lower() in ("merged", "closed")
                perche = "la PR è ancora aperta" if not ok else ""
        elif tipo == "avvia":
            if not piano:
                ok, perche = None, "senza --piano"
            else:
                presi = {n["id"] for x in a_thread if not x.get("resolved") for n in x.get("_nodi", [])}
                re_nodo = re.compile(r"(?<![A-Za-z0-9])" + re.escape(ident) + r"\b")
                su_pr = any(re_nodo.search(str(x.get("title") or "")) for x in prs or [])
                ok = ident in presi or su_pr or nodi_piano.get(ident, {}).get("stato") == "x"
                perche = "nessun thread o PR con quel nodo" if not ok else ""
        elif tipo == "visto":
            n = nodi_piano.get(ident)
            if n is None:
                ok, perche = None, "senza --piano o nodo ignoto"
            else:
                ok = n["stato"] == "x" or bool(n["campi"].get(cfg["campo_visto"], "").strip())
                perche = "il nodo non ha Visto" if not ok else ""
        elif t is not None:  # prova «ho scritto al thread»: il thread si muove (o trova il suo nodo)
            mosso = _dopo(t.get("ultima_attivita"), quando) or any(
                _dopo(m.get("created_at"), quando) for m in letture.get(t["id"], []))
            if tipo in ("collega", "fermo_da"):
                mosso = mosso or bool(t.get("_nodi"))
            ok = bool(mosso)
            perche = "nessun segno nel thread dopo l'azione" if not ok else ""
        elif ident.startswith("#") and tipo in ("via", "riavvia"):  # msg: su una PR: il thread della PR
            p = next((x for x in prs or [] if f"#{x.get('number')}" == ident), None)
            tp = _thread_della_pr(p, a_thread) if p else None
            if tp is None:
                ok, perche = None, "PR o thread non nell'elenco"
            else:
                ok = _dopo(tp.get("ultima_attivita"), quando) or any(
                    _dopo(m.get("created_at"), quando) for m in letture.get(tp["id"], []))
                perche = "nessun segno nel thread della PR dopo l'azione" if not ok else ""
        else:  # una card o un'azione di registro: vale se l'azione non è tornata
            ok = k not in trovate_ora
            perche = "l'azione è tornata nel giro" if not ok else ""
        if ok is None:  # l'elenco non basta per giudicare: non si dice né vera né falsa
            conteggi["non_verificabili"] += 1
            continue
        if ok:
            conteggi["verificate"] += 1
        else:
            conteggi["fallite"] += 1
            fallite.append(_azione("non_provata", t or registro,
                                   f"{k} era segnata eseguita ({prova}) ma {perche}: l'azione non è chiusa, rifalla "
                                   "e segnala la prova vera",
                                   [f"segnata alle {_iso(quando)}", f"prova dichiarata: {prova}"],
                                   chiave_giro="np_" + k, originale=k))
    return fallite, conteggi


def _numero(i: str) -> int:
    m = re.search(r"\d+", i)
    return int(m.group()) if m else 10 ** 9


def _catena(resp: str) -> list[str]:
    return [a for a in re.findall(r"`([a-z][a-z-]+)`", resp)]


def nodi_con_pr_unita(piano: list[dict], ms: list[dict], unite: set[int]) -> dict[str, list[int]]:
    """I nodi non chiusi che una voce di memoria storica cita con una PR già unita: manca solo il Visto."""
    esito: dict[str, list[int]] = {}
    for n in piano:
        if n["stato"] not in (" ", "~"):
            continue
        prs = sorted({p for m in ms if n["id"] in m["nodi"] for p in m["prs"] if p in unite})
        if prs:
            esito[n["id"]] = prs
    return esito


def azioni_avvia(piano: list[dict], a_thread: list[dict], prs: list[dict] | None, entrati: dict[str, list[int]],
                 avvio: bool, avvio_motivo: str, righe: list[dict], ora: datetime, cfg: dict) -> tuple[list[dict], list[dict], dict]:
    """`avvia` per i nodi pronti del piano che nessun thread, nessuna PR e nessun avvio recente ha preso: i Dip sono
    tutti [x], il nodo non aspetta Jfs o il coordinatore, non ha già la PR su main (quello è `visto`). Al più
    `avvia_per_giro` per giro e mai oltre `avvia_max_paralleli` thread working. Torna (azioni, saltati, misure)."""
    if not piano:
        return [], [], {}
    per_id = {n["id"]: n for n in piano}
    re_nodo = re.compile(r"(?<![A-Za-z0-9])(?:" + cfg["id_nodo_regex"] + r")\b")
    presi: set[str] = set()
    for t in a_thread:
        if not t.get("resolved"):
            presi |= {n["id"] for n in t.get("_nodi", [])}
    for p in prs or []:
        if str(p.get("state") or "").strip().lower() in ("draft", "open"):
            presi |= set(re_nodo.findall(str(p.get("title") or "")))
    for r in righe:
        if r["tipo"] == "eseguite" and (ora - _ora(r["ora"])).total_seconds() / 60 <= float(cfg["avvia_attesa_min"]):
            presi |= {k.split(":", 1)[1] for k in r["chiavi"] if k.startswith("avvia:")}
    re_resp = re.compile(cfg["resp_non_avviabili"], re.I)
    pronti = []
    for n in piano:
        if n["stato"] != " " or n["id"] in presi or n["id"] in entrati:
            continue
        if re_resp.search(n["campi"].get("Resp", "")):
            continue
        if not all(per_id.get(d, {}).get("stato") == "x" for d in re.findall(cfg["id_nodo_regex"], n["campi"].get("Dip", ""))):
            continue
        pronti.append(n)
    pronti.sort(key=lambda n: (int(n["campi"][cfg["campo_ordine"]]) if n["campi"].get(cfg["campo_ordine"], "").strip().isdigit()
                               else 10 ** 6, n["campi"].get("Padre", "~"), _numero(n["id"])))
    # un thread working che ha chiuso il turno (review_ready) o aspetta una risposta (need_input) non tiene un posto
    lavorano = sum(1 for t in a_thread if t["state"] == "working" and not t.get("resolved")
                   and t.get("status_category") not in ("review_ready", "need_input"))
    posti = max(0, int(cfg["avvia_max_paralleli"]) - lavorano)
    misure = {"pronti": len(pronti), "lavorano": lavorano, "posti": posti}
    saltati: list[dict] = []
    if not pronti:
        return [], saltati, misure
    if not avvio:
        saltati.append({"thread": f"{len(pronti)} nodi pronti", "motivo": f"nessun avvio: {avvio_motivo}"})
        return [], saltati, misure
    if posti == 0:
        saltati.append({"thread": f"{len(pronti)} nodi pronti",
                        "motivo": f"{lavorano} thread working su {cfg['avvia_max_paralleli']} posti: nessun avvio"})
        return [], saltati, misure
    azioni = []
    registro = {"id": None, "state": "-", "ultima_attivita": None}
    for n in pronti[:min(posti, int(cfg["avvia_per_giro"]))]:
        resp = n["campi"].get("Resp", "")
        catena = _catena(resp)
        righe_istr = [f"Tipo di lavoro: da {resp or 'assegnare'}",
                      "Catena: " + (" → ".join(catena) if catena else "scegli dalla GUIDA-COORDINATORE.md"),
                      f"Nodo: {n['id']}", "", f"{n['id']} {n['titolo']}",
                      "Legge i «Criteri» e la «Chiusura» del nodo in plans/PIANO-RIPRESA-ORCHESTRATA.md; una PR sola "
                      "per il nodo, merge tramite il coordinatore.",
                      "Chiudi il resoconto con «Documentazione da aggiornare:»."]
        azioni.append(_azione("avvia", {**registro, "title": f"{n['id']} {n['titolo'][:80]}"},
                              f"nodo {n['id']} pronto (Dip tutte [x]), senza thread né PR: avvia un thread",
                              [f"piano: {n['id']} [ ] Dip {n['campi'].get('Dip', '—')}",
                               f"{lavorano} working su {cfg['avvia_max_paralleli']} posti"],
                              nodo=n["id"], catena=catena, istruzioni="\n".join(righe_istr),
                              chiave_giro=f"avvia:{n['id']}"))
    return azioni, saltati, misure


def azioni_visto(piano: list[dict], a_thread: list[dict], entrati: dict[str, list[int]], cfg: dict) -> list[dict]:
    """`visto` per un nodo non chiuso la cui PR è già su main (voce di memoria storica con Nodo e PR unita) e il cui
    thread non sta più lavorando: se i Criteri sono veri il nodo si chiude col Visto, e i thread e le milestone
    si aggiornano da lì. La sveglia non decide i Criteri: li lascia a chi esegue."""
    lavorano = {n["id"] for t in a_thread if t["state"] == "working" and not t.get("resolved") for n in t.get("_nodi", [])}
    per_id = {n["id"]: n for n in piano}
    registro = {"id": None, "state": "-", "ultima_attivita": None}
    azioni = []
    for n in piano:
        prs = entrati.get(n["id"])
        if not prs or n["id"] in lavorano:
            continue
        # solo i nodi che il piano considera pronti (Dip tutte [x]): gli altri hanno una PR parziale, non un Visto da scrivere
        if not all(per_id.get(d, {}).get("stato") == "x" for d in re.findall(cfg["id_nodo_regex"], n["campi"].get("Dip", ""))):
            continue
        if len(azioni) >= int(cfg["visto_per_giro"]):
            break
        azioni.append(_azione("visto", {**registro, "title": f"{n['id']} {n['titolo'][:80]}"},
                              f"il nodo {n['id']} ha la PR " + ", ".join(f"#{p}" for p in prs) + " già su main e nessun Visto: "
                              "se i Criteri sono veri (e la PR chiude il nodo, non solo una parte), scrivi il Visto",
                              ["memoria storica: voce con Nodo e PR unita", f"piano: {n['id']} non chiuso"],
                              nodo=n["id"], prs=prs, chiave_giro=f"visto:{n['id']}",
                              comando=f"python3 scripts/piano_ripresa.py --visto {n['id']} {prs[-1]} <SHA> <CHI>"))
    return azioni


def azioni_collega(senza: list[dict], a_thread: list[dict], prs: list[dict] | None, piano: list[dict],
                   ora: datetime, cfg: dict) -> list[dict]:
    """`collega` per ogni thread (e ogni PR) senza nodo: il nodo esistente più somigliante, un nodo nuovo con il
    prossimo id libero, o il thread superato da chiudere. Al più `collega_per_giro` per giro, i più vecchi
    prima; chi resta senza nodo resta nell'elenco e torna al giro dopo. Libero vuol dire fuori dal piano e
    fuori dalle PR aperte: un id nel titolo o nella riga «Nodo:» del corpo (da --git) è già preso, anche se la
    PR sul piano non è ancora unita."""
    re_nodo = re.compile(r"(?<![A-Za-z0-9])(?:" + cfg["id_nodo_regex"] + r")\b")
    nel_piano = {n["id"] for n in piano}
    presi = {_numero(i) for i in nel_piano}
    prenotati: dict[str, str] = {}  # thread → id nuovo già prenotato da una sua PR aperta, non ancora nel piano
    per_id = {t["id"]: t for t in a_thread}

    def ids_della_pr(p: dict) -> list[str]:
        return ([m.group(0) for m in re_nodo.finditer(str(p.get("title") or ""))]
                + [x for x in p.get("nodi") or [] if isinstance(x, str) and re_nodo.fullmatch(x)])

    for p in prs or []:
        if str(p.get("state") or "").strip().lower() in ("draft", "open"):
            ids = ids_della_pr(p)
            presi.update(_numero(x) for x in ids)
            tp = _thread_della_pr(p, a_thread)
            nuovo = next((x for x in ids if x not in nel_piano), None)
            if tp is not None and nuovo is not None:
                prenotati.setdefault(tp["id"], nuovo)
    presi.discard(10 ** 9)  # un id senza cifre (regex di config con gruppi) non sposta la numerazione
    prossimo = max(presi or [0]) + 1
    con_pr = {suffisso_sessione(p.get("session_id")) for p in prs or []
              if str(p.get("state") or "").strip().lower() in ("draft", "open")}
    voci = []
    for r in senza:
        t = per_id[r["id"]]
        voci.append((-(r["eta_ore"] or 0), t, r["proposta"], None))
    for p in prs or []:
        if str(p.get("state") or "").strip().lower() not in ("draft", "open") or re_nodo.search(str(p.get("title") or "")):
            continue
        if ids_della_pr(p):  # la riga «Nodo:» del corpo basta: la PR ha già il suo nodo
            continue
        tp = _thread_della_pr(p, a_thread)
        if tp is not None and tp.get("_nodi"):
            continue
        voci.append((0, tp, proponi_nodo(str(p.get("title") or ""), piano, cfg), p))
    azioni, visti = [], set()
    registro = {"id": None, "state": "-", "ultima_attivita": None}
    # gli id nuovi si assegnano in ordine di id del thread, su tutti quelli senza nodo e non solo sui quattro del giro:
    # finché l'elenco non cambia, a un thread tocca sempre lo stesso; il thread che ha già aperto la PR con il suo
    # id nuovo tiene quello, finché la PR non è unita e il nodo entra nel piano
    nuovi, n_liberi = {}, 0
    for _, t, prop, p in sorted(voci, key=lambda v: str((v[1] or {}).get("id") or v[3])):
        if prop["tipo"] != "nodo_esistente" and (t is None or t["id"] not in nuovi):
            if t is not None and t["id"] in prenotati:
                nuovi[t["id"]] = prenotati[t["id"]]
                continue
            nuovi[t["id"] if t is not None else f"#{p['number']}"] = f"R-{prossimo + n_liberi:03d}"
            n_liberi += 1
    for _, t, prop, p in sorted(voci, key=lambda v: v[0]):
        if len(azioni) >= int(cfg["collega_per_giro"]):
            break
        if t is not None and t["id"] in visti:
            continue
        if t is not None:
            visti.add(t["id"])
        eta = _eta_ore(t, ora) if t is not None else None
        fermo = t is not None and t["state"] in ("done", "review_ready", "failed", "stopped")
        if (p is None and fermo and eta is not None and eta >= float(cfg["superato_ore"])
                and suffisso_sessione(t.get("session_id")) not in con_pr):
            modo, testo, extra = "superato", (f"finito o fermo da {eta} ore, senza nodo né PR: è superato. Se non ha lavoro "
                                              "che resta, scrivi la voce di coda e risolvilo; se ne ha, collegalo a un nodo"), {}
        elif prop["tipo"] == "nodo_esistente":
            modo, testo, extra = "esistente", prop["testo"], {"nodo": prop["nodo"], "punteggio": prop["punteggio"]}
        else:
            nuovo = nuovi[t["id"] if t is not None else f"#{p['number']}"]
            modo, testo, extra = "nuovo", (f"nessun nodo somiglia: proponi {nuovo} con una PR sul piano (Padre, Resp, "
                                           "Chiusura, Criteri) e scrivi «Nodo: " + nuovo + "» da sola su una riga"), {"nodo_proposto": nuovo}
        chiave_az = f"collega:#{p['number']}" if p is not None else f"collega:{re.sub(r'[^A-Za-z0-9_.-]', '-', str(t['id']))[:80]}"
        msg = ("Il tuo lavoro non è collegato a un nodo del piano. " + testo[0].upper() + testo[1:] + ". "
               "Dichiara il nodo con una riga «Nodo: R-nnn» da sola nel tuo prossimo messaggio.")
        azioni.append(_azione("collega", t if t is not None else {**registro, "title": f"PR #{p['number']}"},
                              f"senza nodo ({modo}): {testo}", [f"proposta: {prop['tipo']}"] +
                              ([f"PR #{p['number']} senza id di nodo nel titolo"] if p is not None else []),
                              modo=modo, messaggio=msg, chiave_giro=chiave_az, **({"pr": p["number"]} if p else {}), **extra))
    return azioni


def azioni_pr_jfs(prs: list[dict] | None, a_thread: list[dict], cfg: dict,
                  letture: dict[str, list[dict]] | None = None) -> list[dict]:
    """`riproponi` per una PR che aspetta Jfs senza una card aperta nel suo thread (la lista `aspetta_jfs` di
    --config): la scheda è generata, con la consigliata «dare il via al merge» da confermare (ADR-0158), e va al
    coordinatore perché la porti subito a Jfs su card. La sveglia non decide per lui."""
    registro = {"id": None, "state": "-", "ultima_attivita": None}
    azioni = []
    for p in prs or []:
        n = p.get("number")
        if n not in {int(x) for x in cfg["aspetta_jfs"]} or str(p.get("state") or "").strip().lower() not in ("draft", "open"):
            continue
        t = _thread_della_pr(p, a_thread)
        if t is not None and card_aperte((letture or {}).get(t["id"], [])):
            continue  # la card del thread c'è già: la riporta la sua `riproponi`
        azioni.append(_azione("riproponi", t or {**registro, "title": f"PR #{n}"},
                              f"la PR #{n} aspetta una scelta di Jfs: portala al coordinatore su card, poi si passa alla successiva",
                              [f"config aspetta_jfs: #{n}"], pr=n, url=p.get("url"), generata=True,
                              domanda=f"Dai il via al merge della PR #{n} ({p.get('title')})?",
                              opzioni=[{"label": "Sì, merge", "consequence": "La PR entra in main quando la CI è verde, dal coordinatore."},
                                       {"label": "No, la tengo ferma", "consequence": "La PR resta aperta e la coda passa alla successiva."}],
                              consigliata="Sì, merge",
                              motivo_consigliata="scheda generata: se la PR ha una scelta più precisa da fare, il thread la scrive nella sua card",
                              destinatario="coordinatore", chiave_giro=f"riproponi:#{n}"))
    return azioni


def aspetta_jfs(a_thread: list[dict], letture: dict[str, list[dict]] | None, prs: list[dict] | None,
                cfg: dict) -> tuple[set[int], list[str]]:
    """Le PR che aspettano una scelta di Jfs (cfg `aspetta_jfs`, o il loro thread ha una card senza risposta) e le
    chiavi `jfs:…` di ciò che resta sospeso: la coda di merge passa oltre e il registro lo ricorda al
    coordinatore che arriva dopo."""
    pr_ferme = {int(x) for x in cfg["aspetta_jfs"]}
    sospese = {f"jfs:#{n}" for n in pr_ferme}
    for t in a_thread:
        if t.get("resolved"):
            continue
        aperte = card_aperte((letture or {}).get(t["id"], []))
        for c in aperte:
            sospese.add("jfs:" + re.sub(r"[^A-Za-z0-9_.-]", "-", str(c))[:76])
        if aperte:
            for p in prs or []:
                if (suffisso_sessione(p.get("session_id")) == suffisso_sessione(t.get("session_id"))
                        and suffisso_sessione(t.get("session_id")) and isinstance(p.get("number"), int)):
                    pr_ferme.add(p["number"])
                    sospese.add(f"jfs:#{p['number']}")
    return pr_ferme, sorted(sospese)


def avanzamento_milestone(piano: list[dict], cfg: dict, stato_milestone: dict | None = None) -> tuple[dict, list[dict]]:
    """L'avanzamento di ogni milestone dal campo `Milestone` dei nodi (R-nnn fatti su totali) e le eccezioni:
    nodi aperti su una milestone già rilasciata, nodi senza campo quando il campo esiste già altrove. Legge anche,
    se dato, il JSON di `milestone_pronte.py --json` per la prontezza (criteri veri su totali). Il campo arriva con
    il thread «Legare le milestone al piano master»: senza, torna un dizionario vuoto e nessuna eccezione."""
    campo = cfg["campo_milestone"]
    con = [n for n in piano if n["campi"].get(campo, "").strip()]
    if not con:
        return {}, []
    conti: dict[str, list[int]] = {}
    for n in con:
        m = n["campi"][campo].strip().split()[0]
        c = conti.setdefault(m, [0, 0])
        c[1] += 1
        c[0] += 1 if n["stato"] == "x" else 0
    eccezioni = []
    for n in piano:
        m = n["campi"].get(campo, "").strip().split()[0] if n["campi"].get(campo, "").strip() else None
        if m is None and n["stato"] != "x":
            eccezioni.append({"nodo": n["id"], "motivo": f"nodo aperto senza {campo}"})
        elif m in set(cfg["milestone_rilasciate"]) and n["stato"] != "x":
            eccezioni.append({"nodo": n["id"], "motivo": f"nodo aperto su {m}, già rilasciata"})
    avanzamento = {m: {"nodi_fatti": c[0], "nodi_totali": c[1]} for m, c in sorted(conti.items())}
    for m, dati in (stato_milestone or {}).items():
        if m in avanzamento and isinstance(dati, dict):
            for k in ("criteri_veri", "criteri_totali"):
                if isinstance(dati.get(k), int):
                    avanzamento[m][k] = dati[k]
    return avanzamento, eccezioni


def _leggi_milestone(percorso: Path) -> dict:
    try:
        dati = json.loads(_leggi(percorso, "milestone"))
    except json.JSONDecodeError as e:
        raise ErroreInput(f"{percorso}: JSON illeggibile ({e})") from e
    if not isinstance(dati, dict):
        raise ErroreInput(f"{percorso}: serve un oggetto {{milestone: {{criteri_veri, criteri_totali}}}}")
    return dati


def cmd_misura(giri: Path, ora: datetime) -> int:
    """Misura del registro dei giri (R-140): per giorno, giri, azioni trovate, ripetute (la stessa chiave in giri di
    fila), segnate con prova e senza, avvii e visti eseguiti. È la misura prima e dopo del passo e."""
    righe, problemi = leggi_giri(giri)
    giorni: dict[str, dict] = {}
    visti_prima: set[str] = set()
    for r in sorted(righe, key=lambda r: _ora(r["ora"])):
        g = giorni.setdefault(r["ora"][:10], {"giri": 0, "trovate": 0, "ripetute": 0, "con_prova": 0, "senza_prova": 0,
                                              "avviati": 0, "visti": 0, "non_provate": 0, "senza_nodo_max": 0})
        if r["tipo"] == "giro":
            g["giri"] += 1
            g["trovate"] += len(r["trovate"])
            g["ripetute"] += len(set(r["trovate"]) & visti_prima)
            g["non_provate"] += len(r.get("non_provate", []))
            g["senza_nodo_max"] = max(g["senza_nodo_max"], len(r.get("senza_nodo", [])))
            visti_prima = set(r["trovate"])
        else:
            prove = r.get("prove") or {}
            g["con_prova"] += len(prove)
            g["senza_prova"] += len([c for c in r["chiavi"] if c not in prove])
            g["avviati"] += len([c for c in prove if c.startswith("avvia:")])
            g["visti"] += len([c for c in prove if c.startswith("visto:")])
    print(f"{'giorno':<11}{'giri':>5}{'trovate':>9}{'ripetute':>9}{'con prova':>10}{'senza':>7}{'avviati':>8}{'visti':>6}{'non prov.':>10}{'s.nodo':>7}")
    for d, g in sorted(giorni.items()):
        print(f"{d:<11}{g['giri']:>5}{g['trovate']:>9}{g['ripetute']:>9}{g['con_prova']:>10}{g['senza_prova']:>7}"
              f"{g['avviati']:>8}{g['visti']:>6}{g['non_provate']:>10}{g['senza_nodo_max']:>7}")
    for pr in problemi:
        print(f"{giri}: {pr}")
    return 1 if problemi else 0


# ---------------------------------------------------------------- copia autonoma

def _corpo(dati: bytes) -> bytes:
    prima, _, resto = dati.partition(b"\n")
    return resto if prima.decode("utf-8", "replace").startswith(INTESTAZIONE) else dati


def cmd_installa(cartella: Path) -> int:
    corpo = _corpo(QUI.read_bytes())
    h = hashlib.sha256(corpo).hexdigest()
    cartella.mkdir(parents=True, exist_ok=True)
    dest = cartella / NOME
    dest.write_bytes((INTESTAZIONE + h + "\n").encode("utf-8") + corpo)
    dest.chmod(0o755)
    print(f"copia in {dest} (sha256 {h})")
    return 0


def _e_copia(percorso: Path) -> bool:
    return percorso.read_bytes().partition(b"\n")[0].decode("utf-8", "replace").startswith(INTESTAZIONE)


def cmd_check_copia(copia: Path) -> int:
    if not copia.is_file():
        raise ErroreInput(f"copia non trovata: {copia}")
    dati = copia.read_bytes()
    prima = dati.partition(b"\n")[0].decode("utf-8", "replace")
    if not prima.startswith(INTESTAZIONE):
        print(f"{copia}: manca la riga «{INTESTAZIONE.strip()}» in testa")
        return 1
    dichiarato = prima[len(INTESTAZIONE):].strip()
    reale = hashlib.sha256(_corpo(dati)).hexdigest()
    if dichiarato != reale:
        print(f"{copia}: modificata a mano (intestazione {dichiarato[:12]}, contenuto {reale[:12]})")
        return 1
    sorgente = QUI if not _e_copia(QUI) else QUI.parent.parent / "scripts" / NOME
    if not sorgente.is_file() or _e_copia(sorgente):
        print(f"{copia}: integra (sha256 {dichiarato[:12]}) ma non verificabile contro il sorgente: "
              f"questo script è una copia e accanto non c'è scripts/{NOME}; rilancia dal repo")
        return 2
    atteso = hashlib.sha256(_corpo(sorgente.read_bytes())).hexdigest()
    if atteso != dichiarato:
        print(f"{copia}: vecchia, il sorgente è {atteso[:12]} e la copia {dichiarato[:12]}: rifare con --installa")
        return 1
    print(f"{copia}: corrisponde al sorgente (sha256 {dichiarato[:12]})")
    return 0


EPILOGO = """\
La sequenza del coordinatore:
  list_threads -> get_session (per ogni thread) -> `contatore_token.py sonda` (o `finestre FILE` su una
  trace già fatta) -> `contatore_token.py gradino` -> list_prs (limit 100) -> gh api dei rami (--git)
  -> read_thread dei thread aperti (--letture) -> sveglia_coordinatore.py --giri FILE --scrivi-giro
  -> esecuzione delle azioni -> --eseguite.
  Questo script non chiama nessuno strumento: stampa le azioni, le esegue chi lo lancia.

Azioni e strumento che le esegue:
  risolvi    -> set_thread_resolved (il thread è finito e le prove ci sono)
  riprendi   -> message_thread col messaggio indicato (il limite d'uso è passato, il gradino non frena)
  programma  -> send_later all'ora `quando` (UTC) col messaggio indicato
  attendi    -> nessuno: il limite del thread è passato ma il gradino è a/b/c; rilanciare la sveglia
  pausa      -> message_thread «pausa» e send_later al reset (`quando`): gradino b, thread non urgenti
  emergenza  -> interrupt_session: gradino c (cinque ore da 0,90), thread non urgenti
  manca      -> nessuno: non c'è la prova o il dato; l'elenco `mancano` dice quale. Mai un gesto al buio.
  riavvia    -> message_thread col `messaggio` (thread working senza commit da attesa_commit_min minuti)
  chiudi     -> chiusura della PR (gh api PATCH state=closed) o set_thread_resolved: mai un merge
  inoltra    -> message_thread col `messaggio`, che contiene le scelte dell'utente
  riproponi  -> una card nuova all'utente con la stessa `domanda` (o il link alla card del thread)
  stato      -> message_thread col `messaggio`: il thread dichiari il suo Stato (R-160)
  allarme    -> nessuno: dirlo all'utente; la sveglia è stata ferma
  non_eseguita -> eseguire l'azione indicata da `chiave`, o dire all'utente perché no
  prosegui   -> message_thread col `messaggio`: il thread ha dichiarato lavoro che resta (R-140)
  sbloccato  -> message_thread col `messaggio`: quello che il thread aspettava è arrivato (R-140)
  fermo_da   -> dirlo all'utente e collegare il thread a un nodo: fermo da più di `fermo_da_ore` senza gesti (R-070)
Dopo ogni gesto: --giri FILE --eseguite CHIAVE,... (la `chiave` dell'azione, trovata o pendente).
  via        -> (solo con --prs; list_prs con limit 100) gesto «merge»: il merge lo fa il coordinatore col suo
                strumento, nell'ordine di `posizione`, uno alla volta (la prima è «prima in coda»), col
                `messaggio` al thread se c'è; gesto «riavvia»: message_thread col `messaggio` (consuma se il
                gradino non è 0).
Un thread blocked è in `saltati` («serve una persona»), salvo `sbloccato` o, dopo `fermo_da_ore`, `fermo_da`.
L'esito ha `fermi`: ogni thread non risolto e non working, con età, nodo, fonte del nodo e azioni.
--threads accetta più file: si passa anche l'istantanea completa (list_threads senza since, paginato), perché
un thread fermo da giorni non torna in `list_threads since`. Un thread senza nodo nel piano è urgente
(non si ferma): `--non-urgenti` lo dichiara fermabile, `--urgenti` vince su `--non-urgenti`.

Regole del via (solo con --prs; usare list_prs con limit 100, un elenco troncato lascia PR non viste):
  - una PR è del piano se il titolo ha un id di nodo (con --piano: che esiste nel piano); le altre si
    saltano, salvo che siano abbinate a un thread (suffisso del session_id: «session_X» = «cse_X»);
  - una PR dirty non riceve mai il via; la CI deve essere SUCCESS (SALTATI, soli check skipped, non
    vale) per il gesto «merge»; con CI non verde si «riavvia» solo se il thread non è
    attivo da più di 20 minuti (`attesa_via_min`); un thread working fermo: controlla che non stia
    eseguendo un comando lungo;
  - un thread blocked non ha mai `via`: con PR verde è `manca`; un thread fermo per limite d'uso segue
    riprendi/programma/attendi;
  - list_prs troncato (avviso): un thread finito senza PR visibile è `manca`, non `risolvi`;
  - il merge è uno alla volta, nell'ordine di `posizione`; un «riavvia» consuma se il gradino non è 0.

Avvio di thread nuovi: l'esito ha `avvio` true/false e `avvio_motivo`; il testo stampa «NESSUN AVVIO: ...»
quando è false. Si avvia solo a gradino 0; col gradino non valutabile (registro assente, vecchio, osservato
nel futuro) non si avvia: fallisce chiuso. Il codice d'uscita non lo dice: leggere `avvio`.

Codici d'uscita: 0 nessuna azione, 1 almeno un'azione (attendi e manca comprese), 2 input illeggibile
(con --check-copia: 2 = copia non verificabile contro il sorgente).

File letti: --threads (list_threads), --prs (list_prs), --sessioni (get_session), --piano, --memoria-storica, --coda,
--registro (scritto da contatore_token.py; se manca, «registro» di --config), --config (di questo repo:
plans/contesto/consumi.json, lo stesso di contatore_token.py). Nessun file è letto da solo.
I nomi del piano (R-nnn, Thread, Visto, Urgenza, Ordine, MS-) sono quelli di questo repo: si cambiano in --config.
"""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], epilog=EPILOGO,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--installa", type=Path, metavar="DIR")
    ap.add_argument("--check-copia", type=Path, metavar="FILE")
    ap.add_argument("--threads", type=Path, nargs="+",
                    help="l'elenco dei thread (JSON); più file si uniscono per id (vince l'attività più recente)")
    ap.add_argument("--sessioni", type=Path, nargs="*", default=[], help="istantanee di sessione")
    ap.add_argument("--prs", type=Path, help="le PR (list_prs): per il caso «dai il via / riavvia»")
    ap.add_argument("--piano", type=Path)
    ap.add_argument("--memoria-storica", type=Path)
    ap.add_argument("--coda", type=Path)
    ap.add_argument("--registro", type=Path, help="registro delle finestre (contatore_token.py)")
    ap.add_argument("--urgenti", action="append", default=[], metavar="ID_O_TITOLO,...",
                    help="thread (titolo, id) o nodi che non si fermano mai")
    ap.add_argument("--non-urgenti", action="append", default=[], metavar="ID_O_TITOLO,...",
                    help="thread (titolo, id) o nodi che si possono fermare, anche senza nodo nel piano")
    ap.add_argument("--git", type=Path, help="i rami delle PR letti con gh api: {rami: [...]}")
    ap.add_argument("--stato-compito", type=Path, default=None,
                    help="registro di stato_compito.py (jsonl): thread working senza Stato recente -> `stato`")
    ap.add_argument("--letture", type=Path, nargs="*", default=[], help="read_thread per thread (file o cartelle)")
    ap.add_argument("--giri", type=Path, help="il registro dei giri (JSONL)")
    ap.add_argument("--scrivi-giro", action="store_true", help="aggiunge questo giro a --giri")
    ap.add_argument("--eseguite", metavar="CHIAVE=PROVA,...",
                    help="segna azioni dell'ultimo giro di --giri, ognuna con la sua prova (msg:ID, stato:ID, pr:N, "
                         "nodo:R-nnn, visto:R-nnn, salto:motivo): senza prova è rifiutata")
    ap.add_argument("--check-giri", type=Path, metavar="FILE", help="esce 1 se il registro è fermo o ha pendenti")
    ap.add_argument("--check-nodi", type=Path, metavar="FILE",
                    help="esce 1 se un thread è senza nodo negli ultimi due giri di FILE (R-140)")
    ap.add_argument("--accetta-giri", metavar="JSONL", help="valida righe di giro arrivate da fuori e le scrive in --giri")
    ap.add_argument("--milestone", type=Path, help="JSON di milestone_pronte.py --json: la prontezza accanto all'avanzamento")
    ap.add_argument("--misura", type=Path, metavar="FILE", help="misura il registro dei giri: azioni ripetute, con e senza prova")
    ap.add_argument("--config", type=Path)
    ap.add_argument("--ora", help="istante ISO (default: adesso, UTC), per i test")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.installa:
            return cmd_installa(a.installa)
        if a.check_copia:
            return cmd_check_copia(a.check_copia)
        if a.check_giri:
            return cmd_check_giri(a.check_giri, _ora(a.ora), carica_config(a.config))
        if a.check_nodi:
            return cmd_check_nodi(a.check_nodi)
        if a.misura:
            return cmd_misura(a.misura, _ora(a.ora))
        if (a.eseguite or a.accetta_giri is not None or a.scrivi_giro) and not a.giri:
            raise ErroreInput("--eseguite, --accetta-giri e --scrivi-giro vogliono --giri FILE")
        if a.eseguite:
            return cmd_eseguite(a.giri, a.eseguite, _ora(a.ora))
        if a.accetta_giri is not None:
            return cmd_accetta_giri(a.accetta_giri, a.giri)
        if not a.threads:
            ap.print_help()
            return 2
        return esegui(a)
    except ErroreInput as e:
        print(f"errore: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
