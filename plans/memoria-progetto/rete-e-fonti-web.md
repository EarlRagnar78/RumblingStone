---
name: rete-e-fonti-web
description: Cosa raggiunge la rete del container e come si cerca sul web (SRD in rete, Hugging Face, Firecrawl, archivi Wizards/Paizo); fonde sei note del 18/10-19/11 (29/11)
metadata:
  type: reference
---

Nota fusa il 29/11/2026 (thread «Ridurre consumo token cache»): qui confluiscono ricerca-web-senza-firecrawl, srd-in-rete, hugging-face-rete, rete-ambiente-2026-10-29, ricerca-archivi-wizards e ricerca-avventure-community. Originali redatti in `plans/memoria-progetto/archivio/`. Le prove sono datate: prima di promettere un dominio, riprovarlo.

**Ricerca web.** Se Firecrawl è senza crediti o rifiuta, si usano WebSearch e WebFetch (via ToolSearch) o curl/python attraverso il proxy, e lo si dice nel rapporto (Jfs, 18/10). Nei prompt degli agenti di ricerca indicare subito l'alternativa.

**SRD in rete.** Il proxy blocca d20pfsrd.com, web.archive.org e srd.dndtools.org (d20srd.org a volte 403). Mirror che funzionano con WebSearch + WebFetch: `dungeons.fandom.com/wiki/SRD:<Nome>`, `birthright.net/wiki` (D20 SRD 3.5), `www.rpgcrossing.com/srd/*.html`; PF1e `legacy.aonprd.com` e aonprd.com; seconda fonte 3.5 realmshelps.net. dnd.arkalseif.info solo nomi e numeri, mai nei test CI. Con un 429 si passa a un altro mirror. Mai dichiarare un numero «SRD» a memoria: con i mirror un giro su ARC-07 ha trovato 9 discrepanze vere (PR #245).

**Hugging Face.** I modelli si scaricano (CDN aperto da Jfs il 22/10), ma il protocollo Xet resta chiuso: sempre `HF_HUB_DISABLE_XET=1` con huggingface_hub, stanza o transformers. PyTorch CPU da pypi o dal dominio aperto il 23/10. Prima di promettere un modello: `curl -I` sul file `resolve/main/...` seguendo il redirect.

**Archivi e AP (29/10).** Rispondono reddit, archive.org, paizo.com, huggingface.co; non rispondono web.archive.org, drivethrurpg.com, dmsguild.com. Materiale Wizards è All Rights Reserved: solo indice e ricette, nessuno statblock trascritto (precedente Sons of Gruumsh). La Web Enhancement di RHoD caricata da Jfs è solo la compilazione degli statblock del libro. I testi di terzi non entrano mai nel repo; il corpus sta in /mnt/project-files/corpus-prosa/.

**Esiti già nel repo.** Domande del developer D9/D10/D15/D16 in `domande_developer.py --check` (ADR-0092, PR #244); la prosa migliora solo se il DM sceglie la nuova versione alla cieca in almeno 14 coppie su 20 (`cieco_versioni.py`, ADR-0093, PR #246); quattro creature dalla WE in Bestiario/mostri/ (PR #247-#248). Rapporti in /mnt/project-files/archivi-wizards/ e /mnt/project-files/avventure-community/.

Vedi [[ambiente-e-strumenti]].
