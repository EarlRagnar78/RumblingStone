---
name: ambiente-e-strumenti
description: Ambiente e strumenti: Python e canali, check di main, rilasci e numeri ADR, typst, rete, Kaggle, prove 4050, dependabot, PC di Jfs, corpus, config Claude nei thread, PR degli agenti (indice del 29/11 più ambiente-dettagli fusa)
metadata:
  type: reference
---

Righe spostate testuali da MEMORY.md il 29/11/2026 (thread «Ridurre consumo token cache», richiesta di Jfs del 29/11: l'indice tiene solo l'aggancio, i dettagli stanno qui). L'indice è contesto fisso di ogni chiamata; questa nota arriva per pertinenza.
Il 29/11 vi è stata fusa ambiente-dettagli (righe spostate dall'indice il 27/11); l'originale sta redatto in `plans/memoria-progetto/archivio/`.

- Python 3.13, tre canali Debian (ADR-0099); un test che scrive nel repo va in SCRIVONO_NEL_REPO; check richiesti su main = Validate + Build skill packages → [[piattaforma-di-sviluppo]] [[piattaforma-promozioni-stable]]
- Rilasci: v1.0.0 pubblicata; rilasciare = PR con `## [X.Y.Z]` in CHANGELOG.md e `__version__`. Numeri ADR: prenotarli in plans/adr-prenotati.json su main e controllare i rami aperti; chi non può scrivere su main dichiara il numero nel corpo della PR.
- typst e pdfimpose da PyPI (ADR-0116); typst 0.15.1 ha un bug dei tag PDF/UA (MS-0180). → [[strumenti-binari-lockfile]]
- Rete: HF con HF_HUB_DISABLE_XET=1; dnd.arkalseif.info solo nomi e numeri, mai nei test CI; srd.dndtools.org bloccato → [[rete-e-fonti-web]]
- Kaggle (token nell'ambiente, una GPU alla volta, immagini dei PG mai senza sì di Jfs, HF_TOKEN solo con riga scritta di Jfs): dettagli sotto
- Prove RTX 4050: uno script per prova in `scripts/prove-4050/`, guida GUIDA-PROVE-PORTATILE-4050, risultati come archivio caricato nel thread; nulla è mai girato su GPU. → [[prove-portatile-4050]]
- I commenti `@dependabot` di Claude arrivano con l'@ neutralizzata: un recreate lo scrive Jfs.
[riga riservata · sha256:ee890d45]
- Corpus prosa in /mnt/project-files/corpus-prosa/, mai nel repo. Skill esterna scrittura-italiana (CC BY-SA) mai nel repo (ADR-0097).
- Ambiente RumblingStone-corpus: il setup installa requirements-dev.txt, fa unshallow e lancia scripts/claude-progetto.sh. Nei thread Claude parte in /home/user: la config del repo arriva solo così (ADR-0140, #486). Plugin accesi solo pdf-viewer, review, tdd (#487, scelta di Jfs del 19/11: solo quelli usati nello storico). Baseline 20/11: zero caricamenti di skill su 188 chiamate in 5 thread. → [[claude-config-nei-thread]]

Da ambiente-dettagli (27/11):
- Python 3.13; job 3.14 non bloccante. Dal 25/11 (#516, D8) stable e bloccanti: xdist nel job principale, cancello dei numeri, 14 conti PF1e, d eufonica, scheda delle skill, marche; un test che scrive nel repo va in SCRIVONO_NEL_REPO (conftest.py) o dà rossi a caso; passo pytest su main ×4 in 13 giorni senza causa nota (P2). Ruleset da aggiornare da Jfs.
- Rete aperta: pytorch, SRD 3.5/PF1e, LanguageTool, Debian, typst, api.kaggle.com, www.kaggleusercontent.com, dnd.arkalseif.info (scelta di Jfs del 19/11: solo nomi e numeri nel repo, mai nei test CI).
- Kaggle: nessun connettore; token nell'ambiente cloud RumblingStone-corpus (KAGGLE_API_TOKEN o KAGGLE_USERNAME+KAGGLE_KEY, li mette Jfs, mai in chat). Istruzioni /mnt/project-files/kaggle-2026-11-18/IMPOSTAZIONI-KAGGLE.md. Funziona (21/11, CLI 2.2.5 + `six`): notebook privato FLUX sulle tavole del Drappo 6/6 su T4; machine_shape vuoto, una sessione GPU alla volta. HF_TOKEN (sola lettura gated) nell'ambiente per FLUX 3 Klein dal 25/11; i lavori Kaggle possono restare in coda per ore.
- Agenti: #510 e #518 (ADR-0146: hook di prosa, dodici agenti, cricchetto) → [[vincolo-skill-prosa]]; #512 (ADR-0148: verifica_px, verifica_rimandi, prove per agente) → [[verificatori-e-prove-agenti]]; #515 (ADR-0149: sincronizzatore-giocato) → [[sincronizzatore-giocato]]. Chi coordina usa /mnt/project-files/agenti-2026-11-20/GUIDA-COORDINATORE.md.
