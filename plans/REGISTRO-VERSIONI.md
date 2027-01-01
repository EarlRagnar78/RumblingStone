<!-- generata da scripts/registro_versioni.py: non si scrive a mano.
     Fonte curata: plans/registro-versioni.json. Rigenera: python3 scripts/registro_versioni.py -->

# Registro delle versioni

- **11** approvate e non su main
- **23** aspettano Jfs
- **6** rischiano di perdersi

Per indicare una versione si scrive il suo codice. Le schede dell'eroe sono `S1`,
`S2`, …; il resto è `NOME vN`. I percorsi che non cominciano per `plans/`,
`scripts/` o `docs/` sono relativi a `/mnt/project-files/`, che sul PC del DM
non c'è.

## Approvate e non su main

| Codice | Che cos'è | Data | Stato | Sì di Jfs | Su main | Percorso | Thread | Prossimo passo |
|---|---|---|---|---|---|---|---|---|
| **SCHEDA-EROE v1** | La scheda dell'eroe che ricordi, con le azioni. Non è stata identificata. Presenza su main non verificata. Booklet campale, data ignota; quale sia fra le schede S non è deciso | ignota | approvata | sì (`cmsg_019sykApdKEBBe8D8NJyiFEGQJPznddjF7mcRCYcvAygvw`) | no | battaglia-campale/ricerca-schede-eroe/TUTTE-LE-SCHEDE-v2.pdf | Manuale campale | scrivi il codice, o «nessuna» |
| **SCHEDA-REPARTO v1 = S5** | La scheda del reparto, con la spiegazione | 2026-12-31 | approvata | sì (`cmsg_019sykApdKEBBe8D8NJyiFEG6V9jyAkd3FaGPPNtcFngVz`) | no | campale-chiarezza-2026-12-31/manuale/scheda-esempio.pdf | Chiarezza campale | prova in scala di grigi, poi PR |
| **REGOLE-CAMPALE v2** | Correzioni alle regole più la carica («ondata»). Approvata su card, poi riaperta da Jfs: regole da cambiare prima del 6/1 | 2026-12-31 | approvata | sì (`cmsg_019sykApdKEBBe8D8NJyiFEG13LUc7hHYB6jfCst346QiC`) | no (#1181) | ramo claude/project-thread-cinfel | Chiarezza campale | dire quale regola vale per il 6 |
| **GALLERIE-ARC08 v2** | Le mappe delle gallerie di ARC-08 | 2026-12-26 | approvata | sì (`cmsg_019sykApdKEBBe8D8NJyiFEG5JpxxdBdXKXhirtFKRQdH5`) | no | simboli-mappe/gallerie-v2/, gallerie-vere/ | Chiudere RENDER-MAPPE | PR delle mappe (nodo R-268) |
| **TEXTURE-ORDA v1** | Texture sulla mappa dell'orda | 2026-12-30 | approvata | sì (`cmsg_019sykApdKEBBe8D8NJyiFEGBjzwMvh3azXqTj2qdUurpE`) | no | nessun file | Chiudere RENDER-MAPPE | dopo il 6/1 |
| **DAUTH-BALOR v1** | ARC-09: il balor sotto Dauth | 2026-12-30 | approvata | sì (`cmsg_019sykApdKEBBe8D8NJyiFEG6TzH1ycxMeyjEUMfgo58G7`) | no | conseguenze-2026-12-26/SOTTO-DAUTH.md | Conseguenze | PR del suo nodo |
| **SHINING-AXES v1** | ARC-09: la compagnia di Durgan segue Tordek | 2026-12-30 | approvata | sì (`cmsg_019sykApdKEBBe8D8NJyiFEGGEchGLcrq6gVguGDLG6Ta1`) | no | conseguenze-2026-12-26/SHINING-AXES.md | Conseguenze | PR del suo nodo |
| **GIORNO32 v1** | ARC-09: il Giorno 32 in due serate | 2026-12-30 | approvata | sì (`cmsg_019sykApdKEBBe8D8NJyiFEGXRVxR8Fm99uBNJUzCZyyRA`) | no | conseguenze-2026-12-26/ | Conseguenze | PR del suo nodo |
| **ARC09-SCELTE v1** | ARC-09: Rihan 12°, Avatar 19, Azarr com'è, altre scelte. Su main solo in parte | 2026-12-31 | approvata | sì (`cmsg_019sykApdKEBBe8D8NJyiFEGQYHJf9nJ3YAYsnj7iGnCP2`) | no | conseguenze-2026-12-26/SCELTE-ARC09.md | Conseguenze | serie di PR |
| **FUCINE-QUOTE v1** | Profondità delle fucine, Altare, Dauth | 2026-12-31 | approvata | sì (`cmsg_019sykApdKEBBe8D8NJyiFEGE9WHgWYo5EJEYydvzTqGXY`) | no | quote-mappe/fucine-quote.bundle | Chiudere RENDER-MAPPE | aprire la PR |
| **S26** | Scheda dell'eroe campale: base approvata, forma congelata<br>dati: `docs/reference/dati-obbligatori/eroe-yrsa.toml`<br>dati: `docs/reference/dati-obbligatori/eroe-harbek.toml`<br>dati: `docs/reference/dati-obbligatori/eroe-dara.toml`<br>dati: `docs/reference/dati-obbligatori/eroe-nala.toml`<br>dati: `docs/reference/dati-obbligatori/eroe-borin.toml`<br>dati: `docs/reference/dati-obbligatori/eroe-ragnhild.toml`<br>con la forma (`--forma`) | 2027-01-01 | approvata | sì (`cmsg_019sykApdKEBBe8D8NJyiFEGA4z1TAcn6MGZMo6AYgCjj9`) | no | campale-chiarezza-2026-12-31/libretto-v2/s26-hammerfist.pdf e s26-prove.pdf | Chiarezza campale | controllare e correggere i dati, integrare gesti e capacità dalle schede complete |

## Aspettano Jfs

- **SCHEDA-EROE v1** (Manuale campale): Quale codice S è la scheda che intendi?
- **REGOLE-CAMPALE v2** (Chiarezza campale): Quale regola vale per il 6/1?
- **MAPPE-SCRITTE v1** (Chiudere RENDER-MAPPE): Vanno bene le 12 mappe con le sole scritte più leggibili? (PR o scarto)
- **SONJAK-ANIME v1** (Conseguenze): Le quattro domande a cui hai risposto sì erano Xilthra e la missione delle anime? (lettura non riletta)
- **STAMPA-6GEN v2** (Manuale campale): Per il 6/1 stampi il pacchetto intero vecchio (v1) o quello nuovo (v2)? Non si mescolano
- **REGOLE-CAMPALE v3** (Chiarezza campale): Due giochi con le stesse parole (consigliata)? Vale «chi Tiene due round di fila perde il bonus»? Reparti coi numeri del libretto (consigliati) o della scheda? Tacche 2,2,3,3,4,4? «Spezzare la carica» una volta al giorno?
- **MAPPA-2B v2** (Chiudere RENDER-MAPPE): La versione nuova sostituisce quella su main? Avevi chiesto curve più larghe vicino alla montagna
- **MAPPA-1D v2** (Chiudere RENDER-MAPPE): La versione nuova sostituisce quella su main?
- **DEF4 v0** (DEF in storia e regole): Thorik strappato a Fauci o Re Thorek coperto?
- **R319 v1** (Ridurre le schede non verificabili): Talenti di skullcrusher e bebilith: tenere e dichiarare, o correggere?
- **PX-GRUPPO v1** (ARC-08 a livello AP): Carico sul ramo di gruppo 91.000 PX e il 14° livello?
- **NANI-30M v1** (Chiudere RENDER-MAPPE): Nella caverna vale la mappa approvata (4,5-15 m) e correggo il testo?
- **PREGEN-RITOCCHI v1** (Riscrivere i prompt (immagini)): Fai i ritocchi Gemini a Dara, Borin, Harbek, Ragnhild, e Orion?
- **TORRIONE-DOMANDE v1** (ARC-08 a livello AP): Confermi le scelte che il coordinatore ha preso sul torrione?
- **RIHAN-COLPI v1** (Conseguenze): Approvi i tre colpi (Tordek vince 56 su 100)?
- **ARC09-CALENDARIO v1** (Conseguenze): La strada di Hella arriva il 24, sabotaggio la sera del 24?
- **RADICI v1** (Conseguenze): Hella sente gli artefatti dalle radici?
- **GHIANDA v1** (Conseguenze): Treant al round 39 (consigliato)?
- **RAMI-VECCHI v1** (Mettere in ordine): I rami superati li cancelli tu?
- **S18** (Chiarezza campale): La forma delle sei schede di Hammerfist ti va?
- **S23** (Chiarezza campale): Il +4 di Resistere resta fuori dalla scheda? Difendere è solo l'ordine Resistere al reparto? (in sospeso in regole.toml)
- **S27** (Chiarezza campale): Vanno bene la S27 e le due regole nuove per le prove?
- **LIBRETTO-CAMPALE v6** (Chiarezza campale): Va bene il libretto campale v6?

## Rischiano di perdersi

- **ADR-VOLUME v1** (Mettere in ordine): Ramo locale claude/r245; copia in ordine-repo-2026-12-30/rami/rami-locali-2027-01-01.bundle. Lo salva «Mettere in ordine»
- **AZARR-GS18 v1** (Mettere in ordine): Commit 2b4063ae nel ramo locale claude/r245; copia nello stesso bundle. Lo salva «Mettere in ordine»
- **RAMI-LOCALI v1** (Mettere in ordine): Copia salvata il 1/1 in ordine-repo-2026-12-30/rami/rami-locali-2027-01-01.bundle
- **R424 v1** (Conseguenze): Nel contenitore; nessun bundle trovato
- **ADR-CURVE v1** (Chiudere RENDER-MAPPE): Nessun file o bundle trovato
- **COMMIT-SPARSI v1** (Conseguenze): Non trovati il 1/1; la coda della memoria storica dice che il contenuto di f07ff444 e 929d0219 è su main (#1135)

## Tutte le altre

| Codice | Che cos'è | Data | Stato | Sì di Jfs | Su main | Percorso | Thread | Prossimo passo |
|---|---|---|---|---|---|---|---|---|
| **MAPPE-CAMPALI v11** | Lo stile delle mappe della campale | 2026-12-25 | approvata | sì (`cmsg_019sykApdKEBBe8D8NJyiFEGFE4cjQ5mzK2fdEem9Rb43U`) | sì (#1206) | battaglia-campale/mappe-nuove/v11/ e stile/ | Manuale campale | nessuno: è su main |
| **MAPPE-SCRITTE v1** | Altre mappe di ARC-08: solo scritte più leggibili. La regola delle sole scritte è richiesta di Jfs; il sì alle 12 mappe fatte è una lettura del coordinatore | 2026-12-25 | mostrata | no | no | simboli-mappe/r339-patch/, r376/ | Chiudere RENDER-MAPPE | PR o scarto |
| **SONJAK-ANIME v1** | ARC-09: Xilthra, la missione delle anime | 2026-12-30 | mostrata | no | no | conseguenze-2026-12-26/SONJAK-DUE-PADRONE.md, ANIME-DI-LOLTH.md | Conseguenze | PR del suo nodo |
| **ADR-VOLUME v1** | ADR-0122 e ADR-0128 (volume del DM, taglia sulle schede) | 2026-12-31 | approvata | sì (`cmsg_019sykApdKEBBe8D8NJyiFEGVwQEpop3ySFyPEFzp3Sqvm`) | sì (#1209) | plans/adr/ADR-0122-il-volume-segue-lo-schema-degli-adventure-path.md | Mettere in ordine | nessuno: è su main |
| **AZARR-GS18 v1** | Azarr Kul a GS 18 e gli scontri di ARC-09 tarati sul 14° livello | 2026-12-31 | approvata | sì (`cmsg_019sykApdKEBBe8D8NJyiFEGJqw3LfinnmebBLr32yB4V7`) | sì (#1209) | Bestiario/villain/Azarr_Kul/azarr-kul-final-cr18.md | Mettere in ordine | nessuno: è su main |
| **STAMPA-6GEN v2** | Pacchetto del 6/1 con l'ondata, 89 fogli | 2026-12-31 | mostrata | no | no | battaglia-campale/da-stampare-6-gennaio/ | Manuale campale | scelta vecchio/nuovo |
| **STAMPA-6GEN v1** | Pacchetto precedente, riserva | 2026-12-25 | bozza | no | no | battaglia-campale/da-stampare-6-gennaio/versione-25-dicembre/, congelati-per-il-6-gennaio/ | Manuale campale | tenere |
| **REGOLE-CAMPALE v3** | Regole nuove coi dadi, manuale IT/EN | 2026-12-31 | bozza | no | no | campale-chiarezza-2026-12-31/manuale/ | Chiarezza campale | dopo la scheda |
| **REGOLE-CAMPALE v1** | Libretto di oggi | 2026-12-26 | bozza | no | sì (#1135) | 08_La Battaglia Di Hammerfist/ARC08-18-LIBRETTO-BATTAGLIA-CAMPALE.md | Manuale campale | base |
| **ITALIANO-CAMPALE v1** | Passata sull'italiano (33 frasi su 57) | 2026-12-31 | bozza | no | no | campale-chiarezza-2026-12-31/giro-italiano/ | Chiarezza campale | nuovo giro |
| **MAPPA-2B v2** | Mappa 2B «stampa pulita» | 2026-12-25 | bozza | no | no | ramo claude/project-thread-j4e89u | Chiudere RENDER-MAPPE | vedi B |
| **MAPPA-1D v2** | Mappa 1D «stampa pulita» | 2026-12-25 | bozza | no | no | ramo claude/project-thread-j4e89u | Chiudere RENDER-MAPPE | vedi B |
| **MAPPE-ARC08 v2** | Mappe rifatte 1A-2, 1A-3, 3, 4, 5, HF1. Presenza su main non verificata | 2026-12-26 | bozza | no | no | simboli-mappe/arc08-definitive/ | Chiudere RENDER-MAPPE | confronto con main |
| **SABOTAGGIO v2** | Fogli del sabotaggio | 2026-12-30 | bocciata | no | no | sabotaggio-mappe/bozza-2/ | Chiudere RENDER-MAPPE | superata |
| **SABOTAGGIO v3** | Fogli rifatti. Su main solo in parte | 2026-12-30 | bozza | no | no (#1168) | sabotaggio-mappe/bozza-3/ | Chiudere RENDER-MAPPE | controllare i fogli |
| **DEF4 v0** | Scaletta del DEF-4 | 2026-12-31 | bozza | no | no | def-storia-regole-2026-12-31/SCALETTA-DEF4.md | DEF in storia e regole | vedi B |
| **DEF3-R269 v1** | Vecchio DEF-3 (PR #970) | 2026-12-24 | superata | no | no (#1190) | ramo claude/project-thread-shauur-r269 | ARC-08 a livello AP | chiudere dopo controllo |
| **CORTILE-2A v1** | Cortile del 372 (PR #972) | 2026-12-20 | bozza | no | no | ramo claude/project-thread-shauur-r267 | ARC-08 a livello AP | decidere |
| **ARC08-VOLUMI v1** | Volumi delle serate 1-2 | 2026-12-24 | bozza | no | no | arc08-6-gennaio/stampa-arc08.bundle | ARC-08 a livello AP | dopo il 6 |
| **ARC08-POSTO-RE v1** | Re al soffio, porticina, scelte sugli arieti | 2026-12-23 | bozza | no | no (#1169) | arc08-posto-re/, arc08-mappe/, arc08-carica-arieti/ | ARC-08 a livello AP | archiviare |
| **ALLEATI-IMMAGINI v1** | Orion, Tempestas e altri; scene | 2026-12-31 | bozza | no | no | ritratti-arc08/ | Riscrivere i prompt (immagini) | generare |
| **R319 v1** | Talenti per le schede | 2026-12-26 | bozza | no | no | r319-seguito-2026-12-26/ | Ridurre le schede non verificabili | vedi B |
| **ADR-MAPPE v1** | Giro delle mappe. ADR-0203 | 2026-12-26 | bozza | no | no | adr-giro-mappe-2026-12-25/ | Pathfinding nelle mappe | dopo ARC-08 |
| **ARC09-PILA v1** | 13 nodi ARC-09, 99 file (a16ce97f) | 2026-12-31 | bozza | no | no | conseguenze-2026-12-26/arc09-pr-pronte.bundle | Conseguenze | PR in serie |
| **ARC09-MAPPE v1** | Sei bozze di mappe, mai mostrate | 2026-12-31 | bozza | no | no | arc09-mappe/ | Chiudere RENDER-MAPPE | mostrarle |
| **ARC09-PROPOSTE v1** | Scorta, Momenti PG, Anello, Witchcross, handout R-429 | 2026-12-26 | bozza | no | no | conseguenze-2026-12-26/ | Conseguenze | una domanda alla volta |
| **SCENE-ARCHI v1** | Censimento delle scene, prime cinque mappe | 2026-12-26 | bozza | no | no | giro-mappe-arc09/, giro-mappe-fase1/ | Pathfinding nelle mappe | dopo il 6 |
| **PR-APERTE v1** | In bozza: #1181 #1163 #1154 #1044 #972 #970 #963 #893 #718 #715 #712 #711 #601 #424. Pronte: #1156 #957, dependabot | 2027-01-01 | bozza | no | no (#1181 #1163 #1154 #1044 #972 #970 #963 #893 #718 #715 #712 #711 #601 #424 #1156 #957) | GitHub | Mettere in ordine | una per una |
| **RAMI-PR-CHIUSE v1** | Rami remoti senza PR o con PR chiusa (#899: RD di Harbek da controllare). Presenza su main non verificata | ignota | bozza | no | no | origin | Mettere in ordine | classificare; cancella solo Jfs |
| **PATCH-VARIE v1** | Patch in conflitto (cavaliere C/D, carica, arco07, mura 372) | ignota | bozza | no | no | cartelle in /mnt | Mettere in ordine | archiviare |
| **CARTELLE-PRIMA v1** | italiano-2026-12-24, pr-bozze, piano-master e altre (di prima del 26/12). Presenza su main non verificata | 2026-12-26 | bozza | no | no | /mnt/project-files/ | Mettere in ordine | secondo giro |
| **PX-GRUPPO v1** | PX e livello del gruppo sul ramo di gruppo | 2027-01-01 | mostrata | no | no | percorso non verificato | ARC-08 a livello AP | risposta di Jfs |
| **NANI-30M v1** | Distanze nella caverna: mappa approvata o testo | 2027-01-01 | mostrata | no | no | percorso non verificato | Chiudere RENDER-MAPPE | risposta di Jfs |
| **PREGEN-RITOCCHI v1** | Ritocchi alle immagini dei pregenerati | 2027-01-01 | mostrata | no | no | percorso non verificato | Riscrivere i prompt (immagini) | risposta di Jfs |
| **TORRIONE-DOMANDE v1** | Scelte prese dal coordinatore sul torrione | 2027-01-01 | mostrata | no | no | percorso non verificato | ARC-08 a livello AP | risposta di Jfs |
| **RIHAN-COLPI v1** | I tre colpi di Rihan | 2027-01-01 | mostrata | no | no | percorso non verificato | Conseguenze | risposta di Jfs |
| **ARC09-CALENDARIO v1** | Calendario della strada di Hella | 2027-01-01 | mostrata | no | no | percorso non verificato | Conseguenze | risposta di Jfs |
| **RADICI v1** | Hella sente gli artefatti dalle radici | 2027-01-01 | mostrata | no | no | percorso non verificato | Conseguenze | risposta di Jfs |
| **GHIANDA v1** | Round del treant | 2027-01-01 | mostrata | no | no | percorso non verificato | Conseguenze | risposta di Jfs |
| **RAMI-VECCHI v1** | Rami superati da cancellare | 2027-01-01 | mostrata | no | no | percorso non verificato | Mettere in ordine | risposta di Jfs |
| **RAMI-LOCALI v1** | Altri 17 rami locali con commit su nessun remoto, molti forse superati | 2027-01-01 | bozza | no | no | percorso non verificato | Mettere in ordine | salvare in un ramo spinto o in un bundle |
| **R424 v1** | MS-0686 (bc5beff1) e statblocco del doppelganger | 2027-01-01 | bozza | no | sì (#1204) | percorso non verificato | Conseguenze | nessuno: è su main |
| **ADR-CURVE v1** | Curve nel renderer, ADR-0202 (dd741554) | 2027-01-01 | bozza | no | no | percorso non verificato | Chiudere RENDER-MAPPE | salvare in un ramo spinto o in un bundle |
| **COMMIT-SPARSI v1** | Commit 25a29366 e 306f0a4f (ARC-09), f07ff444 e 929d0219 (campale) | 2027-01-01 | bozza | no | no | percorso non verificato | Conseguenze | salvare in un ramo spinto o in un bundle |
| **LIBRETTO-CAMPALE v2** | Libretto della battaglia campale, seconda versione; la sua base approvata è il libretto di 44 pagine (percorso non verificato) | 2027-01-01 | superata | no | no | campale-chiarezza-2026-12-31/libretto-v2/LIBRETTO-CAMPALE-v2.pdf | Chiarezza campale | tenere per confronto |
| **LIBRETTO-CAMPALE v3** | Libretto della battaglia campale, terza versione | 2027-01-01 | superata | no | no | campale-chiarezza-2026-12-31/libretto-v3/LIBRETTO-CAMPALE-v3.pdf | Chiarezza campale | tenere per confronto |
| **LIBRETTO-CAMPALE v4** | Libretto della battaglia campale, quarta versione | 2027-01-01 | superata | no | no | campale-chiarezza-2026-12-31/libretto-v4/LIBRETTO-CAMPALE-v4.pdf | Chiarezza campale | tenere per confronto |
| **LIBRETTO-CAMPALE v5** | Libretto della battaglia campale, quinta versione (comparsa nella cartella il 1/1) | 2027-01-01 | superata | no | no | campale-chiarezza-2026-12-31/libretto-v5/LIBRETTO-CAMPALE-v5.pdf | Chiarezza campale | tenere per confronto |
| **LIBRETTO-CAMPALE v6** | Libretto della battaglia campale, sesta versione | 2027-01-01 | mostrata | no | no | campale-chiarezza-2026-12-31/libretto-v6/LIBRETTO-CAMPALE-v6.pdf | Chiarezza campale | aspetta Jfs |

## Le schede dell'eroe non in testa

| Codice | Che cos'è | Data | Stato | Sì di Jfs | Su main | Percorso | Thread | Prossimo passo |
|---|---|---|---|---|---|---|---|---|
| **S1** | carta dei poteri di Yrsa | 2026-12-24 | superata | no | sì (#1106) | arc08-6-gennaio/SCHEDE-DA-STAMPARE/vecchie/pacchetto-giocatori/ARC08-GIOCATORE-YRSA-STAMPA.pdf p2 (PR #1106) | Manuale campale | nessuno |
| **S2** | foglio «Battaglia campale», sei eroi<br>dati: `docs/reference/dati-obbligatori/eroe-yrsa.toml`<br>dati: `docs/reference/dati-obbligatori/eroe-harbek.toml`<br>dati: `docs/reference/dati-obbligatori/eroe-dara.toml`<br>dati: `docs/reference/dati-obbligatori/eroe-nala.toml`<br>dati: `docs/reference/dati-obbligatori/eroe-borin.toml`<br>dati: `docs/reference/dati-obbligatori/eroe-ragnhild.toml` | 2026-12-25 | approvata | sì (`cmsg_019sykApdKEBBe8D8NJyiFEGEpzZGcic3NRoaL2aQQCyUy`) | sì (#1125) | arc08-6-gennaio/SCHEDE-DA-STAMPARE/giocatori/ARC08-GIOCATORE-YRSA-STAMPA.pdf p7 (PR #1125) | Manuale campale | nessuno |
| **S3** | pagina con ritratto e numeri | 2026-12-25 | mostrata | no | no | battaglia-campale/da-stampare-6-gennaio/versione-25-dicembre/14-eroe-yrsa.pdf | Manuale campale | dire se è quella che intendi |
| **S4** | ritratto e azioni (Harbek) | 2026-12-31 | mostrata | no | no | campale-chiarezza-2026-12-31/dopo/eroi/15-eroe-harbek.pdf | Manuale campale | dire se è quella che intendi |
| **S6** | riquadri con azioni, foglio 18. Per Jfs è «più o meno questa», mancavano gli scudetti del PG | 2026-12-31 | mostrata | no | no | battaglia-campale/da-stampare-6-gennaio/18-eroi-scheda-campale.pdf | Manuale campale | dire se è quella che intendi |
| **S7** | come S6, Hammerfist | 2026-12-31 | mostrata | no | no | campale-chiarezza-2026-12-31/manuale/schede/schede-eroi-hammerfist-it.pdf p1 | Manuale campale | dire se è quella che intendi |
| **S8** | pagina dell'eroe nel pacchetto | 2026-12-31 | mostrata | no | no | battaglia-campale/da-stampare-6-gennaio/14-eroe-yrsa.pdf | Manuale campale | dire se è quella che intendi |
| **S9** | tabellone con scudi (non è una scheda) | 2026-12-31 | mostrata | no | no | battaglia-campale/da-stampare-6-gennaio/11-battaglia-mappa-e-duello.pdf p1 | Manuale campale | dire se è quella che intendi |
| **S10** | Yrsa e la Guardia | 2026-12-31 | mostrata | no | no | campale-chiarezza-2026-12-31/report/catalogo-schede/schede-numerate.pdf p1 | Chiarezza campale | dire se è quella che intendi |
| **S11** | foglio di Yrsa coi bonus | 2026-12-31 | mostrata | no | no | campale-chiarezza-2026-12-31/report/catalogo-schede/schede-numerate.pdf p2 | Chiarezza campale | dire se è quella che intendi |
| **S12** | Yrsa contro i Fanti, soglie. Formato a soglie non capito | 2026-12-31 | bocciata | no | no | campale-chiarezza-2026-12-31/giro-carte/battaglia-yrsa.pdf | Chiarezza campale | nessuno |
| **S13** | versione A. Ferma il 1/1 | 2027-01-01 | superata | no | no | campale-chiarezza-2026-12-31/report/yrsa/yrsa-A.pdf | Chiarezza campale | nessuno |
| **S14** | versione B. Ferma il 1/1 | 2027-01-01 | superata | no | no | campale-chiarezza-2026-12-31/report/yrsa/yrsa-B.pdf | Chiarezza campale | nessuno |
| **S15** | versione C | 2027-01-01 | bocciata | no | no | campale-chiarezza-2026-12-31/report/yrsa/yrsa-C.pdf | Chiarezza campale | nessuno |
| **S16** | versione D | 2027-01-01 | bocciata | no | no | campale-chiarezza-2026-12-31/report/yrsa-D/yrsa-D.pdf | Chiarezza campale | nessuno |
| **S17** | versione D per Hammerfist | 2027-01-01 | bocciata | no | no | campale-chiarezza-2026-12-31/report/yrsa-D/yrsa-hammerfist.pdf | Chiarezza campale | nessuno |
| **S18** | sei eroi di Hammerfist | 2027-01-01 | mostrata | no | no | campale-chiarezza-2026-12-31/report/schede-hf/schede-eroi-hammerfist-complete-it.pdf | Chiarezza campale | dire se è quella che intendi |
| **S19** | pagina generale coi simboli accanto a ordini e azioni (manuale p. 3) | 2026-12-31 | mostrata | no | no | campale-chiarezza-2026-12-31/manuale/MANUALE-IT.pdf p3 | Chiarezza campale | dire se è quella che intendi |
| **S20** | Harbek, stessa forma di S12. Formato a soglie non capito | 2026-12-31 | bocciata | no | no | campale-chiarezza-2026-12-31/giro-carte/battaglia-harbek.pdf | Chiarezza campale | nessuno |
| **S21** | prima versione di S6, quattro eroi | 2026-12-31 | mostrata | no | no | campale-chiarezza-2026-12-31/pacchetto-6-gennaio-da-guardare.pdf p42-43 | Chiarezza campale | dire se è quella che intendi |
| **S22** | foglio completo: round, nemici, reparto con ordini, azioni (Harbek; quattro eroi, ponte e battaglia; stessa forma di S11) | 2026-12-31 | mostrata | no | no | campale-chiarezza-2026-12-31/giro-dadi/tutto-da-guardare.pdf p6-15, 21-30 | Chiarezza campale | dire se è quella che intendi |
| **S23** | Scheda dell'eroe nuova, in preparazione. La scheda nuova si controlla con le liste di S2 (verifica_dati_scheda.py); due dati in sospeso: p-resistere-4 e azione-difendere<br>dati: `docs/reference/dati-obbligatori/eroe-yrsa.toml`<br>dati: `docs/reference/dati-obbligatori/eroe-harbek.toml`<br>dati: `docs/reference/dati-obbligatori/eroe-dara.toml`<br>dati: `docs/reference/dati-obbligatori/eroe-nala.toml`<br>dati: `docs/reference/dati-obbligatori/eroe-borin.toml`<br>dati: `docs/reference/dati-obbligatori/eroe-ragnhild.toml` | 2027-01-01 | bozza | no | no | percorso non verificato | Chiarezza campale | mostrarla a Jfs dopo il controllo dei dati |
| **S25** | Scheda vecchia per Dara e Nala (a p. 1 anche Yrsa e Harbek), prima della passata sull'italiano. Il codice S24 non è mai esistito: saltato, non si usa | 2026-12-31 | mostrata | no | no | battaglia-campale/da-stampare-6-gennaio/prima-italiano-31-dicembre/18-eroi-scheda-campale.pdf | Chiarezza campale | superata da S26 se Jfs non dice altro |
| **S27** | Scheda dell'eroe con due regole nuove per le prove<br>dati: `docs/reference/dati-obbligatori/eroe-yrsa.toml`<br>dati: `docs/reference/dati-obbligatori/eroe-harbek.toml`<br>dati: `docs/reference/dati-obbligatori/eroe-dara.toml`<br>dati: `docs/reference/dati-obbligatori/eroe-nala.toml`<br>dati: `docs/reference/dati-obbligatori/eroe-borin.toml`<br>dati: `docs/reference/dati-obbligatori/eroe-ragnhild.toml`<br>con la forma (`--forma`) | 2027-01-01 | mostrata | no | no | campale-chiarezza-2026-12-31/libretto-v3/s27-hammerfist.pdf e s27-prove.pdf | Chiarezza campale | aspetta Jfs |
