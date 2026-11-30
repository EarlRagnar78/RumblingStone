# Progetto RumblingStone (gsamuele78/RumblingStone)
Indice corto, contesto fisso di ogni chiamata: una riga di aggancio per voce, i dettagli nelle note collegate, le decisioni definitive negli ADR. Tetto 6.656 byte (6,5 KB) sul ramo claude/project-thread-rb5scb, non ancora su main, dove resta 12 KB (ADR-0139); limite 16 KB: `memoria_storica.py --tetto-memoria <cartella>`. Chi chiude un lavoro toglie la sua riga, non aggiunge «unita il …». → [[custode-memoria]]
- Prima di togliere una riga (qui o in una nota) e prima di un merge: `python3 scripts/memoria_custode.py verifica`, se fallisce `archivia`. Storia: `memoria_storica.py`, `memoria_custode.py cerca`. → [[memoria-storica-repo]]
- Prima di chiedere a Jfs: memoria → memoria storica → repo → /mnt → thread passati. Lavoro senza PR: voce in /mnt/project-files/memoria-storica-coda/<thread>.md.

## Regole permanenti di Jfs (testo intero: [[regole-jfs-merge-e-lavoro]] [[regole-jfs-contenuto]])
- Italiano, onesto e non ottimistico; decisioni come ADR brevi; solo lettura su PR/issue esistenti senza conferma.
- Merge senza nuovo sì solo se: verde, mergeable clean, problemi e misure senza omissioni, miglioramento misurato contro main; se ne manca una, non entra e si dice quale. → [[chiusura-pr-dai-thread-figli]]
- Il merge lo ordina il coordinatore, uno alla volta; il suo «via» non è il sì di Jfs. Restano di Jfs: canone, tagli di testo, merge su EarlRagnar78.
- Dati personali (giocatori, macchine, utenti, email) mai nel repo: il repo è pubblico.
- Card: sempre con l'opzione consigliata e il perché (ADR-0158); chiusa solo con prova. → [[card-solo-se-risolte]]
- Fork: si lavora e si unisce su gsamuele78; EarlRagnar78 solo a fork stabile e su indicazione di Jfs. → [[fork-e-upstream]]
- Prima di partire da una soluzione nostra: lo standard di fatto della community (librerie comprese). → [[feedback-standard-di-fatto]]
- Schede e regole: versione più forte, ricostruibile da una scheda legale, con fonte (ADR-0118). → [[feedback-numeri-piu-forti-calcolati]]
- Prosa di gioco: skill di stile obbligatoria (ADR-0146), migliora solo se il DM la sceglie alla cieca (ADR-0093). → [[vincolo-skill-prosa]]
- Routine del lunedì 06:47 UTC (audit, piega della coda, un thread «Chiusura piano» alla volta). → [[weekly-audit-routine-scope]]

## Stato aperto (29/11; dettagli in [[stato-aperto]])
- #519 in bozza, attende cieco A/B. Card a Jfs: fantino PG/fuggito, etichette agenti; schede della Corona (#526) da rileggere; rilievi box X e XIII (#508).
- Pregen ARC-08: a Jfs libretto ARC08-18 r.154-156 e §6, secondo voto cieco sulla prosa del salto. → [[pregen-ciechi-arc08]]
- Rilascio 1.1.0: PR di rilascio con card prima del tag. D2 del Drappo tocca a Jfs. → [[drappo-flux-d2]]
- Al DM nel thread audit (13/11): pf di Terros, Virare/Virata, quinta domanda, pose D1 e D3; Gemini D6 attende l'esportazione.
[riga riservata · sha256:e4fd65d9]
- Sourcery e Codex non revisionano dal 12/11: ogni PR dichiara com'è andata.

## Tavolo, ambiente, standard
- Tavolo e campagna (PG, PX, ramo della partita, serata, tattiche): [[tavolo-e-campagna]]; giocato solo sul ramo [[giocato-solo-sul-ramo]].
- Ambiente e strumenti (Python, check di main, rilasci, numeri ADR, rete, Kaggle, 4050, config nei thread): [[ambiente-e-strumenti]] [[rete-e-fonti-web]].
- Numeri ADR: `validate_docs.py --prossimo-adr`, prenotare in plans/adr-prenotati.json su main.
[riga riservata · sha256:e08f1ff0]
