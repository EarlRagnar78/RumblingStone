# Guida per aggiungere regole: una classe dei manuali, una lista di incantesimi, una regola

> Forma: **guida pratica** (Diátaxis, [ADR-0123](../../plans/adr/ADR-0123-la-documentazione-segue-diataxis.md)).
> Per chi deve far conoscere a `verifica_scheda.py` una classe, un incantesimo o
> una regola che i dati del sistema non hanno. Come si lanciano e si leggono i
> cancelli sta nella [guida ai cancelli delle regole](GUIDA-CANCELLI-DELLE-REGOLE.md);
> com'è fatto un plugin, nel [riferimento](../reference/RIFERIMENTO-PLUGIN-DI-SISTEMA.md);
> il disegno dei dati e degli estrattori, in [ARCHITETTURA §19](../explanation/ARCHITETTURA.md#191-una-scheda-le-capacità-creature-e-i-dati-dei-manuali).
>
> Gli estrattori scaricano da `srd.dndtools.org` e da un clone di PCGen: servono
> la rete e il clone. I comandi qui sotto sono quelli scritti nelle intestazioni
> degli script; quando un passo non è stato rieseguito per scrivere questa
> guida, la riga lo dice.

## 0 · Prima di cominciare

Le regole del repo sono dati in `sistemi/dnd35/dati/`, scritti da script, e un
file generato non si ritocca a mano: si corregge lo script o la fonte e si
rigenera. Chi lo modifica a mano trova alla rigenerazione successiva la propria
correzione sparita, e `--check` esce 1.

Delle fonti che non sono OGL (i manuali oltre l'SRD) nel repo entrano **solo
nomi e numeri**: dado vita, BAB, tiri salvezza, punti abilità, livelli per
classe. Nessuna frase dei manuali, nessuna tabella copiata, nessun PDF. Se una
voce ti obbliga a copiare del testo, quella voce non entra: la si marca
non verificabile (§4).

Il lavoro si ferma su un ramo a parte e la prova è sempre la stessa: la misura
prima, la modifica, la misura dopo.

```bash
python3 scripts/dm.py sistemi --check                      # il plugin è coerente
python3 scripts/verifica_scheda.py Bestiario --check       # 133 schede: dura circa 4 minuti
```

Gli stessi strumenti passano da un solo ingresso: `python3 scripts/dm.py regole
verifica|estrai-classi|estrai-liste` inoltra i flag allo script. Gli estrattori
non hanno `--help` e riscrivono i dati: `dm.py` rifiuta l'aiuto invece di
lanciarli.

## 1 · Una classe dei manuali

Le classi fuori SRD stanno in `sistemi/dnd35/dati/classi_manuali.toml`
(capacità `creature.costruzione` e `creature.gradi`). Lo scrive
`plans/esperimenti/classi-manuali-35-2026-11-12/estrai_classi.py` da due fonti:
le pagine delle classi di `srd.dndtools.org` e i file `*classes*.lst` di PCGen
(repository `BahamutDragon/pcgen`).

1. **Controlla che manchi davvero.** Le chiavi sono nomi inglesi in minuscolo:

   ```bash
   grep -n '^"ninja"' sistemi/dnd35/dati/classi_manuali.toml
   ```

2. **Scarica le pagine** in una cartella fuori dal repo. L'elenco viene dalla
   sitemap del sito, più due pagine che la sitemap non ha (`FUORI_SITEMAP`: il
   Ninja e il Lord of Tides, nodi R-212 e R-213):

   ```bash
   python3 plans/esperimenti/classi-manuali-35-2026-11-12/estrai_classi.py scarica /tmp/classi-dndtools
   ```

3. **Se la classe non compare**, controlla se la pagina esiste sul sito con un
   altro indirizzo: il Lord of Tides era nell'indice con un collegamento rotto
   (`lordofTides.html`, 404) e la pagina vera è `lordOfTides.html`. In quel
   caso l'indirizzo giusto si aggiunge a `FUORI_SITEMAP` nello script, con una
   riga di commento che dice quando l'hai misurato.

4. **Rigenera il file**, con o senza il clone di PCGen. Con il clone la
   voce ha due fonti e il campo `dati` dice `dndtools+pcgen`:

   ```bash
   python3 plans/esperimenti/classi-manuali-35-2026-11-12/estrai_classi.py /tmp/classi-dndtools --pcgen /percorso/del/clone
   python3 plans/esperimenti/classi-manuali-35-2026-11-12/estrai_classi.py /tmp/classi-dndtools --pcgen /percorso/del/clone --check
   ```

   Il primo scrive `classi_manuali.toml` e stampa i conti (classi in tutte e
   due le fonti, uguali, diverse); il secondo esce 1 se il file sul disco non
   coincide con ciò che le fonti darebbero.

5. **Leggi la voce nuova** e confrontala col libro che hai in mano. Ogni voce ha
   `dv`, `bab`, `ts_buoni`, `punti`, `livelli` (dove la pagina li dà),
   `prestigio`, `libro`, `dati` e, se la pagina ha l'elenco, `abilita`. Un nome
   dell'SRD vince sempre: una classe che l'SRD ha già non entra.

6. **Prova su una scheda** che usa la classe:

   ```bash
   python3 scripts/verifica_scheda.py Bestiario/villain/draxoksus-shamano-draconico-cr8.md
   ```

   Il Dragon Shaman di quell'esempio è in `classi_manuali.toml` con fonte
   `dndtools+pcgen`; la scheda esce senza violazioni.

## 2 · Una lista di incantesimi

Le liste hanno tre file, e il cancello li legge insieme (capacità
`creature.liste_incantesimi`):

| File | Da dove | Script (in `plans/esperimenti/incantesimi-35-2026-11-12/`) |
|---|---|---|
| `liste_incantesimi.toml` | SRD 3.5, sette classi | `estrai_liste.py` |
| `liste_incantesimi_manuali.toml` | PCGen, i manuali | `estrai_liste_manuali.py` |
| `liste_incantesimi_dndtools.toml` | srd.dndtools.org, ciò che PCGen non ha (R-214) | `estrai_liste_dndtools.py` |

Per un incantesimo o una classe che mancano:

```bash
python3 -I plans/esperimenti/incantesimi-35-2026-11-12/estrai_liste_manuali.py /percorso/del/clone --check
python3 -I plans/esperimenti/incantesimi-35-2026-11-12/estrai_liste_dndtools.py scarica /tmp/incantesimi-dndtools
python3 -I plans/esperimenti/incantesimi-35-2026-11-12/estrai_liste_dndtools.py /tmp/incantesimi-dndtools
python3 -I plans/esperimenti/incantesimi-35-2026-11-12/estrai_liste_dndtools.py /tmp/incantesimi-dndtools --check
```

Il primo dice se la lista dei manuali coincide con ciò che PCGen darebbe:
esce 1 se va rigenerata, e prima di passare a dndtools controlla che
l'incantesimo non sia già lì. Gli altri leggono le pagine di dndtools e
tengono, per ogni incantesimo che i dati non nominano, **solo nome,
scuola e livello per classe o dominio**. Qui la fonte è una sola, quindi manca
il riscontro a due fonti che ADR-0126 (D-D) chiede: il file lo dice
nell'intestazione, e una voce a fonte sola non si promuove a «verificata».

Se l'SRD e PCGen danno lo stesso incantesimo a livelli diversi, nella lista dei
manuali vince l'SRD e la voce si conta fra i divergenti nell'intestazione. Il
conto è un dato: se cresce, qualcosa nella fonte è cambiato e va letto.

## 3 · Una regola

Una regola nuova non è una riga di Python. Nel motore del repo una regola è un
dato, una formula o una funzione registrata
([ARCHITETTURA §19](../explanation/ARCHITETTURA.md#19-il-motore-delle-regole-e-i-sistemi-di-gioco)).

1. **Scrivi il dato** in `sistemi/<id>/dati/` e dichiara la capacità in
   `sistemi/<id>/sistema.toml`, con la fonte nel campo `nota`: sezione dell'SRD
   o nome del manuale, e se è la «sola fonte».
2. **Se esiste uno script che scrive quel file**, la regola va nello script e
   il file si rigenera; se non esiste, si scrive in testa al file da dove viene.
3. **Controlla il plugin**: `python3 scripts/dm.py sistemi --check` deve dire
   `0 problemi`. Una capacità non dichiarata è un buco e il cancello lo dice.
4. **Misura il plugin contro le fonti**:

   ```bash
   python3 plans/esperimenti/plugin-regole-2026-11-09/misura_plugin_regole.py --md /tmp/mpr.md
   python3 plans/esperimenti/plugin-regole-2026-11-09/misura_plugin_regole.py --check
   ```

   `--check` esce 1 sotto il 100% e se manca una fonte in cache. Le tabelle
   delle classi dei manuali non fanno parte di questa misura: copre l'SRD 3.5 e
   il PRD, e per i manuali il confronto è quello a due fonti dell'estrattore.
5. **Prova il banco d'invarianza** se hai toccato una regola che altri strumenti
   leggono: `python3 scripts/impronta_creature.py --confronta`. Una correzione
   entra con la misura prima e dopo.
6. **Scrivi un test** in `scripts/tests/` che fa fallire la regola nuova prima
   di scriverla.

## 4 · Marcare una divergenza voluta

Capita che il repo scelga di scostarsi dalla fonte, o che due fonti non
concordino. Si dichiara dove il cancello la legge, mai a voce:

| Caso | Dove si dichiara | Effetto |
|---|---|---|
| due fonti dei manuali danno numeri diversi per una classe | `diverge = [...]` nella voce di `classi_manuali.toml`, scritto da `estrai_classi.py` | vince la tabella del manuale; i verificatori che leggono quel campo trattano il valore come un dubbio. La voce va riletta sul libro |
| il plugin scrive una scelta diversa dalla fonte | `SCELTE_DICHIARATE` in `misura_plugin_regole.py`, con chiave (tabella, riga, campo) e il motivo | non conta come sbagliata e resta elencata; un altro campo sbagliato sulla stessa riga non è coperto |
| una scheda del repo contiene un numero che la regola non sa giudicare | niente: esce come «non verificabile» | il conto si legge, non si azzera |
| un elemento di fonte incerta dentro un documento | marcatura `INFERRED` con domanda e base, grammatica in [GUIDA-MARCATURE](../reference/GUIDA-MARCATURE.md) | il DM decide |

Una divergenza non si nasconde per far passare il cancello: se un numero non
torna, o si corregge il dato, o si dichiara la scelta con il suo motivo.

## 5 · Prima di aprire la PR

- `python3 scripts/dm.py sistemi --check`, `verifica_scheda.py Bestiario --check`
  e `misura_plugin_regole.py --check` verdi, con i numeri prima e dopo nel corpo.
- Il file di dati rigenerato con `--check` dell'estrattore.
- Nessun testo di manuale nel diff: solo nomi, numeri e il campo `libro`.
- Se sei passato da uno strumento nuovo, `scripts/tools.manifest.json` e
  `docs/tools/` vanno rigenerati con `python3 scripts/tools_manifest.py --emit-all`.
- Per un nodo del piano di ripresa, la voce in `plans/` si scrive nello stesso
  commit del lotto (guida al piano: [rumblingstone-plans](../../skills/rumblingstone-plans/SKILL.md)).
