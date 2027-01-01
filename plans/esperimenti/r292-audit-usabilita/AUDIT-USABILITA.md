# Audit di completezza e usabilità dei plugin di sistema (R-292, lotto 12)

GENERATO da `plans/esperimenti/r292-audit-usabilita/audit_usabilita.py`. Non si corregge a mano: si cambia la fonte (catalogo, plugin o manifest) e si rigenera.

## Sintesi

- Capacità nel catalogo: 41. Con dati, codice o eredità in almeno un sistema: 41.
- Con almeno uno strumento del manifest o un modulo del codice che la legge: 41. Senza nessuno: 0.
- Dichiarate «non supportato» in un sistema e con dati nell'altro: 8 (`creature.png_livelli`, `creature.invocazioni`, `creature.psionici`, `regole.archetipi`, `regole.tratti`, `regole.epico`, `regole.mitico`, `regole.varianti_classe`).

## Per chi serve

| Pubblico | Capacità | Senza lettore |
|---|---|---|
| PG | 4 | 0 |
| DM | 14 | 0 |
| entrambi | 15 | 0 |
| motore | 8 | 0 |

Lettura: ogni capacità con dati ha un lettore. Le dodici che prima non ne avevano (le undici `regole.*` e `creature.png_livelli`) si consultano con `python3 scripts/dm.py regola <capacità> [chiave] [--sistema S]` (R-297, strumento `regola_consulta` del manifest, in sola lettura, dall'esecutore di R-235); il test `test_audit_usabilita.py -k senza_lettore_zero` tiene il conto a zero.

## Quadro per capacità

| Capacità | Pubblico | 3.5 | PF1e | Strumenti che la leggono | Moduli che la nominano |
|---|---|---|---|---|---|
| `termini.vietati` | motore | eredita | eredita | `validate_modules`, `validate_standalone` | — |
| `lessico.abilita` | motore | dati | dati | `domande_developer`, `validate_prosa` | — |
| `lessico.entita` | motore | dati | dati | `coerenza_campagna` | `coerenza_campagna.py` |
| `lessico.italiano` | motore | dati | dati | `lessico_regole` | — |
| `fonti.regole` | motore | dati | dati | `errata_srd`, `lessico_regole`, `riscontro_srd`, `verifica_scheda` | `riscontro_srd.py` |
| `pe.soglie` | DM | dati | dati | `update_xp` | `update_xp.py` |
| `tesoro.per_livello` | DM | dati | dati | `suggest_loot` | `suggest_loot.py` |
| `incontri.livello` | DM | dati | dati | `suggest_encounter` | `suggest_encounter.py` |
| `creature.costruzione` | DM | dati | dati | `conformita_statblocchi`, `derive_statblocks`, `genera_attributi`, `genera_creatura`, `impronta_creature`, `suggest_encounter`, `verifica_scheda` | `conformita_statblocchi.py`, `dmcore/carico.py`, `dmcore/classe_armatura.py`, `dmcore/creature_base.py`, `dmcore/creature_pf1e.py`, `dmcore/modelli.py`, `dmcore/tabelle.py`, `genera_creatura.py`, `verifica_scheda.py` |
| `creature.statistiche_per_gs` | DM | eredita | dati | `derive_statblocks`, `genera_creatura`, `validate_bestiario` | — |
| `creature.incantesimi` | entrambi | dati | dati | `genera_creatura` | `dmcore/incantesimi.py`, `genera_creatura.py` |
| `creature.regole_di_tipo` | DM | dati | dati | `conformita_statblocchi`, `verifica_scheda` | `dmcore/lettura_creatura.py` |
| `creature.conformita` | motore | dati | dati | `conformita_statblocchi`, `verifica_scheda` | `conformita_statblocchi.py`, `dmcore/creature_pf1e.py`, `genera_creatura.py` |
| `creature.talenti` | entrambi | dati | dati | `genera_creatura`, `motore_scheda`, `verifica_scheda`, `verifica_talenti` | `dmcore/talenti.py` |
| `creature.gradi` | entrambi | dati | dati | `verifica_scheda` | `verifica_scheda.py` |
| `creature.liste_incantesimi` | entrambi | dati | dati | `genera_creatura`, `motore_scheda`, `verifica_scheda` | `genera_creatura.py`, `motore_scheda.py`, `verifica_scheda.py` |
| `statblocco.campi` | DM | eredita | eredita | `build_monster_catalog`, `conformita_statblocchi`, `extract_statblocks`, `genera_creatura`, `validate_bestiario`, `verifica_scheda` | `dmcore/statblock.py` |
| `statblocco.taglie` | DM | eredita | eredita | **nessuno** | `dmcore/statblock.py` |
| `formule.regole` | motore | eredita | eredita | `genera_creatura`, `verifica_scheda` | `dmcore/formule.py` |
| `creature.armi` | entrambi | dati | dati | `verifica_scheda` | `dmcore/danno.py`, `verifica_scheda.py` |
| `creature.incantatori` | entrambi | dati | dati | `verifica_scheda` | `dmcore/magia.py` |
| `creature.prestigio` | entrambi | dati | dati | `verifica_scheda` | `dmcore/prestigio.py` |
| `creature.base` | DM | dati | dati | `riscontro_libro`, `verifica_scheda` | `dmcore/creature_base.py`, `verifica_scheda.py` |
| `creature.png_livelli` | DM | non_supportato | dati | `regola_consulta` | `dmcore/consulta_regole.py` |
| `creature.invocazioni` | entrambi | dati | non_supportato | `verifica_scheda` | `verifica_scheda.py` |
| `creature.psionici` | entrambi | dati | non_supportato | `verifica_scheda` | `verifica_scheda.py` |
| `bonus.cumulo` | entrambi | eredita | eredita | `verifica_scheda` | `dmcore/bonus.py` |
| `stampa.etichette` | motore | eredita | eredita | `build_booklet_html`, `export_booklet_typst` | — |
| `regole.condizioni` | entrambi | dati | dati | `regola_consulta` | `dmcore/consulta_regole.py` |
| `regole.modelli` | DM | dati | dati | **nessuno** | `dmcore/modelli_35.py` |
| `regole.trappole` | DM | dati | dati | `regola_consulta` | `dmcore/consulta_regole.py` |
| `regole.veleni_malattie` | DM | dati | dati | `regola_consulta` | `dmcore/consulta_regole.py` |
| `regole.ambienti` | DM | dati | dati | `regola_consulta`, `verifica_scheda` | `dmcore/consulta_regole.py`, `dmcore/danno.py` |
| `regole.archetipi` | PG | non_supportato | dati | `regola_consulta` | `dmcore/consulta_regole.py` |
| `regole.tratti` | PG | non_supportato | dati | `regola_consulta` | `dmcore/consulta_regole.py` |
| `regole.domini` | PG | dati | dati | `regola_consulta` | `dmcore/consulta_regole.py` |
| `regole.epico` | entrambi | dati | non_supportato | `regola_consulta` | `dmcore/consulta_regole.py` |
| `regole.mitico` | entrambi | non_supportato | dati | `regola_consulta` | `dmcore/consulta_regole.py` |
| `regole.varianti_classe` | PG | dati | non_supportato | `regola_consulta` | `dmcore/consulta_regole.py` |
| `regole.tabelle_gioco` | entrambi | dati | dati | `regola_consulta` | `dmcore/consulta_regole.py` |
| `regole.abilita_usi` | entrambi | dati | dati | `regola_consulta` | `dmcore/consulta_regole.py` |

## Lacune di contenuto note (non misurabili con questo script)

- PNG con livelli di classe del PRD: 655 voci nei dati (lotto 17), ma 25 senza punti ferita e 5 senza GS; circa 13 creature senza voce.
- Regole in prosa di combattimento e di magia (manovre, azioni speciali, durata, portata e bersagli degli incantesimi): le tabelle ci sono (lotto 9), le regole scritte no.
- Il 3.5 oltre l'SRD si misura per manuale (91, 47 con dati, lotto 18) e non ancora per nome: le liste per nome del sito arkalseif sono raggiungibili con `index.html%3Fpage=N` e non sono ancora lette.
- PF1e: abilità e CD dei soli libri base per `regole.abilita_usi`; archetipi, tratti e domini sì di tutti i libri.
- Epico 3.5: mancano i mostri epici; PF1e: manca il livello epico, mancano le creature mitiche.
- Varianti di classe del 3.5 (Unearthed Arcana) senza una capacità propria.
- Consultazione: `dm.py regola` legge tutte le capacità (R-297), ma 0 schede e 0 moduli rimandano al comando (553 file letti); i nomi delle regole nei testi sono in italiano o troppo comuni per un abbinamento automatico senza inventare, e il rimando si aggiunge dove serve. La prova con un giocatore e un DM veri resta a Jfs.
