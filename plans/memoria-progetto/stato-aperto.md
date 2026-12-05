---
name: stato-aperto
description: Stato aperto del progetto in dettaglio (PR e card in attesa, pregen ARC-08, rilascio 1.1.0, D2 del Drappo, decisioni al DM, carte del Drappo, coerenza, regole, Document AI, cancelli), spostato dall'indice il 29/11
metadata:
  type: project
---

Righe spostate testuali da MEMORY.md il 29/11/2026 (thread «Ridurre consumo token cache», richiesta di Jfs del 29/11: l'indice tiene solo l'aggancio, i dettagli stanno qui). L'indice è contesto fisso di ogni chiamata; questa nota arriva per pertinenza.

La riga «Main = d8005593 …» del 27/11 era superata (main a 0ea6f358, #547): archiviata in coda, non copiata qui. Lo SHA di main non si scrive in memoria: si legge con `git log origin/main`.

- Al 29/11 (verificato con l'API di GitHub): #505, #506, #508, #509, #526, #528, #531, #493, #498 unite; #519 ancora in bozza, attende il cieco A/B. Restano dal 27/11: card aperte a Jfs (fantino PG/fuggito, etichette agenti); FLUX 3 di Vanna in coda su Kaggle (note di Jfs del 27/11); schede giocatore della Corona della #526 da far rileggere a Jfs; rilievi di stile sui box X e XIII nel corpo della #508, aperti a Jfs senza card; commenti Codex su #493/#498 da leggere al lunedì.
- Pregen ARC-08 (25/11, Jfs): giocatori ciechi sul dopo, unico indizio le frasi delle sei schegge del Rubino; abbinamento noto solo al DM; rivelazione alla sfera nel Cuore. Pegno di Artemis: pegno di carne, Tempra CD 20. Restano 23 INFERRED di altri archi/Fauci; box del Consiglio versione Y su main. A Jfs: libretto ARC08-18 r.154-156 e §6 dice ancora che il comandante non muore; secondo voto cieco sulla prosa del salto.
- Rilascio 1.1.0: promozioni a stable fatte (#516), PR di rilascio con card prima del tag. Lychee su richiesta di Jfs.
[riga riservata · sha256:c449ca4a]
- Aperto a Jfs senza card: hero map di PIANO-INTEGRAZIONE-PIPELINE-MAPPE-3-MODALITA.md §(c). Lotti interni in plans/adozioni-in-attesa.json solo con condizione misurata da script (MS-0109). Chi apre una bozza con file nuovi la registra in plans/contenuti-nei-rami.json.
- Aperti al DM su card nel thread audit (13/11): pf di Terros 345/348, nome Virare/Virata, quinta domanda del piano di recupero, immagini in posa D1 e D3. Inventario Gemini D6 aspetta l'esportazione di Jfs. Non verificate: domande 28-33 del giro 4.
- Carte del Drappo (B3): restano 🟡 finché non si gioca la prima corsa; dopo, rivedere quali carte restano, griglia delle Lunghezze, nove carte tratto.
- Coerenza della storia: prova del lettore 7B bocciata (MS-0192), il RAG resta fuori; riprovare solo cambiando la domanda. → [[coerenza-storia-verificatore]]
- Regole: stato e cosa resta in [[regole-stato-2026-11-14]]; storia in plans/MEMORIA-STORICA.md (`memoria_storica.py --tema regole`).
- Document AI / XAI: una tecnica per PR con misura contro main; prossima: andata e ritorno del testo dei booklet. → [[document-ai-xai-genai-2026-11-13]]
[riga riservata · sha256:4242f527]
- Sourcery e Codex non revisionano dal 12/11: ogni PR dichiara com'è andata.
