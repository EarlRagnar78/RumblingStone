"""Il metro del mestiere, e le cinque volte che al primo giro diceva il falso.

Il DM il 2026-09-18: *«c'e' un modo di misurare che il nuovo stile a 9 pilastri
e le altre cose inserite sono presenti in quella parte, in che percentuale»*.

🔴 **La prima tabella invertiva la verita'.** Non per un bug di sintassi: per il
difetto di ADR-0053 — *un matcher largo traveste l'ignoranza*. Ogni classe di
test qui sotto fissa **una** di quelle cinque bugie, e la fissa **dal lato che
morde**: un rilevatore che tornasse largo torna rosso qui.

⚠️ Il sesto difetto non era nei rilevatori ma nei **bersagli**: misuravo 6 file
del Palio su 15 e 1 di ARC-08 su 23, e la tabella non lo diceva. Gli zeri
sembravano assenze di mestiere ed erano assenze di misura.
"""
from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _mc():
    spec = importlib.util.spec_from_file_location(
        "misura_craft", ROOT / "scripts" / "misura_craft.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


MC = _mc()
RX = {nome: rx for nome, rx, _ in MC.CONGEGNI}


def conta(congegno: str, testo: str) -> int:
    return len(RX[congegno].findall(testo))


class TestReadAloudNonEUnaNotaEditoriale(unittest.TestCase):
    """🐛 `^>` prendeva QUALSIASI citazione. DEF-1 segnava 183 read-aloud e
    sono `> **Sistema: D&D 3.5 SRD**`; l'Abbazia ne segnava 11 ed erano tutti
    prosa vera. Il numero diceva il contrario del vero."""

    NOTA = "> **Sistema: D&D 3.5 SRD** (al massimo Pathfinder 1e)\n"
    PROSA = "> *La mattina sulla soglia dell'osteria c'e' del sale grosso.*\n"

    def test_la_nota_editoriale_non_conta(self):
        self.assertEqual(conta("read-aloud narrativo", self.NOTA), 0)

    def test_la_prosa_in_corsivo_conta(self):
        """Il lato che morde: stringere non deve aver spento il rilevatore."""
        self.assertEqual(conta("read-aloud narrativo", self.PROSA), 1)

    def test_sul_documento_vero_il_banco_resta_intero(self):
        """L'Abbazia perde **zero** read-aloud passando al metro stretto: e'
        la prova che i suoi 11 erano tutti veri e i 183 di DEF-1 no."""
        testo, _, _ = MC.carica(MC.BERSAGLI["★ Abbazia (stand-alone)"])
        largo = len(__import__("re").findall(r"^>\s*[*_]*[A-ZÀ-Ù«\"]", testo,
                                            __import__("re").M))
        self.assertEqual(conta("read-aloud narrativo", testo), 11)
        self.assertEqual(largo, 11, "il banco e' il caso in cui i due metri "
                                    "coincidono: se diverge, la prova non vale piu'")


class TestEcoConosceIlPlurale(unittest.TestCase):
    """🐛 Il Palio ha un **file intero** chiamato `PALIO-CONSEGUENZE-ECHI.md`
    e segnava **zero echi**: il rilevatore non conosceva il plurale."""

    def test_echi_al_plurale_conta(self):
        self.assertGreaterEqual(conta("eco / conseguenze a distanza",
                                      "Echi (stile BG3) e echi RP"), 2)

    def test_il_palio_non_e_piu_a_zero_echi(self):
        testo, _, _ = MC.carica(MC.BERSAGLI["★ Palio di Channathgate"])
        self.assertGreater(conta("eco / conseguenze a distanza", testo), 0,
                           "il banco degli echi torna a dichiarare zero echi")


class TestIlPilastroDichiarato(unittest.TestCase):
    """🔎 La risposta vera alla domanda del DM.

    La *fusion rule* dice «UN pilastro guida, al piu' due di supporto». I
    documenti che la applicano **la scrivono**: `(Casa di Davide lead)`,
    `(BG3 lead)`, `(Mercer support)`. Si conta quella marca."""

    def test_la_marca_del_pilastro_conta(self):
        self.assertEqual(
            conta("PILASTRO dichiarato (lead/support)",
                  "### 🌙 HELLA — la seconda vita alla prova (BG3 lead)"), 1)

    def test_il_support_tattico_NON_conta(self):
        """🔴 Il lato che morde: nel repo «support» e' quasi sempre un ruolo di
        combattimento. Senza il nome del pilastro dentro la parentesi, il
        rilevatore ripescherebbe «healing support» e direbbe una bugia."""
        for falso in ("un chierico da healing support", "ranged support",
                      "Kitor full support", "blaster e support"):
            with self.subTest(falso=falso):
                self.assertEqual(
                    conta("PILASTRO dichiarato (lead/support)", falso), 0)

    def test_solo_DEF_2_5_dichiarano_i_pilastri(self):
        """Il fatto misurato, e vale come non-regressione del canone: la marca
        esiste **solo** in DEF-2..DEF-5. Se un giorno comparisse altrove, e'
        perche' qualcuno ha portato lo stile — e questo test va aggiornato
        **di proposito**, non per caso."""
        con, senza = [], []
        for nome in MC.BERSAGLI:
            testo, _, _ = MC.carica(MC.BERSAGLI[nome])
            (con if conta("PILASTRO dichiarato (lead/support)", testo) else senza
             ).append(nome)
        # 2026-10-07: ARC-08 entra di proposito. `ARC08-17-BANCO-HAMMERFIST-1372.md`
        # porta il read-aloud etichettato col pilastro (il banco della rocca).
        # 2026-10-11: DEF-1 entra di proposito. Il box di fine ora del
        # contratto del Seme (§6-bis) porta l'etichetta del pilastro, come
        # chiede editorial-standards.md §2.
        # 2026-10-21: gli handout di ARC-08 entrano di proposito. L'handout 0
        # (la visione della Corona, D4 di MASTER-DEF) porta il pilastro.
        # 2026-10-22: gli handout di ARC-08 escono di proposito. Il giro sulla
        # Sessione 1 ha tolto l'etichetta dall'handout 0: un handout va in mano
        # ai giocatori, e l'etichetta del pilastro è regia.
        self.assertEqual(sorted(con), ["ARC-08 Hammerfist",
                                       "DEF-1 Piano della Terra",
                                       "DEF-2 Ritorno e affreschi",
                                       "DEF-3 Resurrezione Hella",
                                       "DEF-4 Viaggio 1.000 anni",
                                       "DEF-5 Ritorno Hammerfist"])
        self.assertIn("★ Abbazia (stand-alone)", senza)


class TestGliStandardRedazionaliScrittiEMaiApplicati(unittest.TestCase):
    """🔎 Il DM il 2026-09-18: *«parti da quello che è definito davvero per la
    parte di scrittura, stile e linea editoriale, e che c'è davvero nel repo
    skills»*. Partendo da lì si trova che gli standard esistono, sono
    **numerici**, e nessun cancello li guarda.

    `validate_modules.py` conta le occorrenze della **parola** «read-aloud» e
    si ferma a cinque: un master con cinque menzioni e **zero box** passa.
    """

    def test_la_regia_etichettata_e_la_forma_prescritta(self):
        """`editorial-standards` §2 chiede `**Read-aloud (pilastro lead).**`."""
        self.assertEqual(
            conta("regia etichettata **Read-aloud (X)**",
                  "> **Read-aloud (LotR lead).** *La sala si apre.*"), 1)
        self.assertEqual(conta("regia etichettata **Read-aloud (X)**",
                               "> **Read-aloud.** *senza pilastro*"), 0)

    def test_il_dialogo_prescritto_non_e_una_forma_inventata(self):
        """🔴 Correzione a una mia conclusione sbagliata.

        Avevo scritto che `Nome: «…»` era «una forma che nessun documento
        usa». È il contrario: `editorial-standards` §2 la **prescrive** come
        `**NOME (registro/tono):** *«battuta»*`. Il fatto misurato non è che
        la forma sia inventata — è che **quasi nessuno la segue**: esiste
        sei volte in tutto il repo.
        """
        self.assertEqual(
            conta("dialogo nella forma dichiarata",
                  '**BALVAR (stanco, passato remoto):** *«Fu una notte lunga.»*'), 1)

    def test_i_box_non_contano_le_note_editoriali(self):
        """🐛 Trovato due volte, la seconda in `box_read_aloud`.

        Scritta larga (`^>\\s*[*_]`), la funzione apriva un box su
        `> **Sostituisce e fonde**` e dava **51 box «con parentesi» su 67**
        in DEF-1: erano note di redazione, non letture.
        """
        nota = "> **Sistema: D&D 3.5 SRD** (max PF1e), MAI 5e.\n"
        prosa = "> *La sala si apre, e l'aria sa di ferro.*\n"
        self.assertEqual(len(MC.box_read_aloud(nota)), 0)
        self.assertEqual(len(MC.box_read_aloud(prosa)), 1)

    def test_il_tetto_delle_dodici_righe_morde(self):
        corto = "> *" + "riga.*\n> *".join(["a"] * 5) + "*\n"
        lungo = "> *" + "riga.*\n> *".join(["a"] * 20) + "*\n"
        self.assertEqual(MC.difetti_dei_box(corto)["oltre 12 righe"], 0)
        self.assertEqual(MC.difetti_dei_box(lungo)["oltre 12 righe"], 1)

    def test_l_abbazia_rispetta_il_proprio_standard(self):
        """Il banco misurato contro la norma che il repo dichiara: **zero**
        box oltre il tetto e **zero** con parentesi, su undici. È la ragione
        per cui è un banco, e la prova che il metro non è impossibile."""
        testo, _, _ = MC.carica(MC.BERSAGLI["★ Abbazia (stand-alone)"])
        d = MC.difetti_dei_box(testo)
        self.assertGreaterEqual(d["box"], 10)
        self.assertEqual(d["oltre 12 righe"], 0)
        self.assertEqual(d["con parentesi"], 0)

    def test_ADR_0014_e_stato_applicato_a_un_documento_solo(self):
        """🔎 Il fatto che il DM sospettava, misurato.

        `ADR-0014` (regia sensoriale obbligatoria) fu applicato nel commit
        `d9c357b` a **ARC07-DEF-1 e basta**. Questo test non impone che resti
        così: impone che **cambiarlo sia deliberato**.

        ✅ **Ed è successo due volte.** Il 2026-09-18 la riscrittura di DEF-4
        ha portato la regia di round nel **secondo** documento; il 2026-09-19
        quella di DEF-3 nel **terzo** — il rito corale aveva sei step e nessuna
        regia, che è il caso esatto che ADR-0014 §1 nomina. Ogni volta il
        cancello è diventato rosso, che era il suo scopo, e ogni volta è stato
        aggiornato a mano. Tre su nove archi: la strada è ancora lunga.

        ✅ **Il quarto, il 2026-10-18.** La riscrittura di stile di DEF-5 ha
        dato alla Scena 3 una «Regia dei round» (§5, la pulizia del Cuore
        della Montagna: un round per riga, ramo luminoso, ramo meno luminoso,
        i nani). Quattro documenti su cinque in ARC-07; manca DEF-2.
        """
        con = []
        for nome in MC.BERSAGLI:
            testo, _, _ = MC.carica(MC.BERSAGLI[nome])
            if conta("regia di round (una battuta per attore)", testo):
                con.append(nome)
        self.assertEqual(sorted(con), ["DEF-1 Piano della Terra",
                                       "DEF-3 Resurrezione Hella",
                                       "DEF-4 Viaggio 1.000 anni",
                                       "DEF-5 Ritorno Hammerfist"],
                         "la regia di round e' comparsa altrove (bene!) oppure "
                         "e' sparita da uno dei due (male): aggiornare di proposito")


class TestIlBoxETICHETTATOEUnBoxAnchEsso(unittest.TestCase):
    """🔴 **Il difetto piu' grave dello strumento, e il terzo della stessa
    famiglia.** Trovato il 2026-09-18 **usando** lo strumento per riscrivere
    DEF-4: i numeri non si muovevano mentre il testo cambiava.

    `editorial-standards.md` §2 **prescrive** la forma
    `> **Read-aloud (pilastro lead).** *prosa*`. Il rilevatore contava solo i
    box che cominciano con prosa in corsivo **nuda**, e saltava tutti quelli
    etichettati — cioe' **i migliori**, quelli scritti a norma.

    ⚠️ **Ha reso false tre cifre gia' pubblicate**: «DEF-4 ha 5 read-aloud»
    (ne ha 15), «DEF-5 ne ha zero» (ne ha 4), «DEF-4 ha il divario piu' grave
    col Palio» (era gia' **sopra** il Palio in densita'). Reggono invece le
    due piu' forti: la Torre e la Battaglia Finale sono davvero a **zero**.
    """

    ETICHETTATO = "> **Read-aloud (LotR lead).** *La sala si apre.*\n"
    NUDO = "> *La sala si apre.*\n"
    NOTA = "> **Sistema: D&D 3.5 SRD** (max PF1e).\n"

    def test_il_box_etichettato_conta(self):
        self.assertEqual(conta("read-aloud narrativo", self.ETICHETTATO), 1)

    def test_il_box_nudo_conta_ancora(self):
        self.assertEqual(conta("read-aloud narrativo", self.NUDO), 1)

    def test_la_nota_editoriale_resta_fuori(self):
        """Il lato che morde da sopra: allargare per prendere gli etichettati
        non deve far rientrare le note, che erano il difetto **originale**."""
        self.assertEqual(conta("read-aloud narrativo", self.NOTA), 0)

    def test_anche_box_read_aloud_riconosce_l_etichetta(self):
        """La funzione gemella aveva lo stesso buco: `--box` misurava DEF-4
        su **2** box invece che su 12."""
        self.assertEqual(len(MC.box_read_aloud(self.ETICHETTATO)), 1)
        self.assertEqual(len(MC.box_read_aloud(self.NOTA)), 0)

    def test_l_etichetta_non_conta_come_prosa_da_leggere(self):
        """🔴 Il terzo strato dello stesso difetto. `**Read-aloud (Salvatore
        lead)**` e' rivolta al DM e non si legge ad alta voce: contarne le
        parentesi e i nomi dei pilastri faceva risultare **peggiore** ogni box
        scritto nella forma prescritta. DEF-4 segnava 9 box «con parentesi»
        e ne ha **2**."""
        d = MC.difetti_dei_box(self.ETICHETTATO)
        self.assertEqual(d["con parentesi"], 0,
                         "le parentesi dell'etichetta sono tornate a contare")
        self.assertEqual(d[">1 nome proprio"], 0,
                         "«LotR» e' un nome di pilastro, non un nome proprio "
                         "della scena")

    def test_i_numeri_veri_dei_read_aloud(self):
        """Le cifre corrette, fissate perche' non si possa tornare indietro
        in silenzio. Se cambiano, e' perche' qualcuno ha scritto o tolto
        prosa — e allora si aggiornano **di proposito**."""
        for nome, atteso in (("★ Abbazia (stand-alone)", 11),
                             ("★ Palio di Channathgate", 41),
                             ("ARC-09 Torre di Zalkatar", 0),
                             ("ARC-09 Battaglia Finale", 0)):
            with self.subTest(bersaglio=nome):
                testo, _, _ = MC.carica(MC.BERSAGLI[nome])
                self.assertEqual(conta("read-aloud narrativo", testo), atteso)


class TestIDueCongegniDiMercer(unittest.TestCase):
    """🔴 Quarta e quinta cosa dichiarata e mai applicata di questo repo.

    Il DM il 2026-09-18 ha chiesto *«qualcosa che stimoli i PG a soluzioni
    creative — vedi se c'è tra le skill»*. C'era, in `style-pillars.md`
    §Mercer, e in due forme:

    - **`[HDYWTDT]`** — al colpo che uccide un boss la narrazione passa a chi
      l'ha tirato, e la skill dice che il marcatore **va scritto** nel testo
      dell'incontro. Era a **zero in tutti e nove gli archi**.
    - **yes-and with teeth** — l'invenzione del giocatore entra nel canone
      **e** genera una complicazione. Mai applicata.

    ⚠️ Nessuno dei due era nel metro, ed è il motivo per cui erano invisibili:
    *se una cosa sta in una skill e in nessun rilevatore, prima o poi sparisce.*
    """

    def test_il_marcatore_del_finisher_conta(self):
        self.assertEqual(
            conta("[HDYWTDT] il finisher al giocatore",
                  "`[HDYWTDT — il finisher a chi lo abbatte]`"), 1)

    def test_assorbi_e_rilancia_conta(self):
        self.assertGreaterEqual(
            conta("assorbi e rilancia (yes-and with teeth)",
                  "La regola e' **assorbi, poi rilancia** (yes-and with teeth)"), 1)

    def test_dove_sono_arrivati(self):
        """Il fatto misurato, aggiornato il 2026-09-19: da UNO a DUE documenti.

        DEF-4 li ha portati per primo (riscrittura del 2026-09-18), DEF-3 il
        giorno dopo — il `[HDYWTDT]` allo Step 5 del rito, dove il richiamo
        riesce e la voce finale la sceglie il giocatore invece del DM. Quando
        arriveranno altrove, questo cancello va aggiornato **di proposito**.

        ✅ **Aggiornato di proposito il 2026-10-18**, dopo la riscrittura di
        stile dei cinque master di ARC-07, e da qui i due congegni hanno due
        attese diverse. Il `[HDYWTDT]` arriva in DEF-1 (alla terza crepa del
        duello di Tordek e al colpo che porta Terros a 0) e in DEF-5 (l'ultimo
        hobgoblin della pulizia, Scena 3); DEF-2 non ha un boss da finire e
        resta fuori. Lo *yes-and with teeth* arriva in DEF-1 (§7a, la strada
        che il tavolo inventa per l'oceano), in DEF-2 (il gesto per la
        Cronaca, inciso su A8 e col suo prezzo) e in DEF-5 (§0-ter, tre
        invenzioni assorbite, ognuna con la sua complicazione)."""
        attesi = {
            "[HDYWTDT] il finisher al giocatore": [
                "DEF-1 Piano della Terra", "DEF-3 Resurrezione Hella",
                "DEF-4 Viaggio 1.000 anni", "DEF-5 Ritorno Hammerfist"],
            "assorbi e rilancia (yes-and with teeth)": [
                "DEF-1 Piano della Terra", "DEF-2 Ritorno e affreschi",
                "DEF-3 Resurrezione Hella", "DEF-4 Viaggio 1.000 anni",
                "DEF-5 Ritorno Hammerfist"],
        }
        for congegno in attesi:
            con = []
            for nome in MC.BERSAGLI:
                testo, _, _ = MC.carica(MC.BERSAGLI[nome])
                if conta(congegno, testo):
                    con.append(nome)
            with self.subTest(congegno=congegno):
                self.assertEqual(sorted(con), attesi[congegno])


class TestIBersagliNonSiCampionanoInSilenzio(unittest.TestCase):
    """🔴 Il difetto che non era in nessun rilevatore.

    Misuravo **6 file del Palio su 15**, **1 di ARC-08 su 23**, **4 del Torneo
    su 22** — e la tabella stampava zeri che sembravano assenze di mestiere.
    E' la stessa forma del censimento tarato sul campione."""

    def test_un_modello_che_non_pesca_niente_e_un_errore(self):
        """Il lato che morde: prima un percorso sbagliato spariva in silenzio."""
        with self.assertRaises(SystemExit):
            MC.espandi(["07_il Portale Della Forgia Eterna/QUESTO-NON-ESISTE-*.md"])

    def test_ogni_bersaglio_pesca_i_file_che_dice(self):
        atteso = {"★ Palio di Channathgate": 15, "ARC-09 Torneo di Dauth": 23,
                  "ARC-09 Torre di Zalkatar": 12, "ARC-09 Battaglia Finale": 16,
                  "ARC-08 Hammerfist": 24}  # 16 dal 2026-10-21: ARC08-18 e ARC08-19, la battaglia campale; 17 con ARC08-DEF-1; 18 dal 2026-10-22 con ARC08-DEF-2; 21 dal 2026-12-24 con ARC08-05, 06 e 07, la scaramuccia di prova; 23 con ARC08-08 e 09, la battaglia media di prova; 24 dal 2027-01-01 con ARC08-20, il volume di tavole
        for nome, n in atteso.items():
            with self.subTest(bersaglio=nome):
                self.assertEqual(len(MC.espandi(MC.BERSAGLI[nome])), n)

    def test_le_versioni_superate_restano_fuori(self):
        """Un `DEPRECATO` o una `ERRATA-` non dicono niente sul documento vivo,
        e ARC-08 ne ha **quattro** che gonfierebbero ogni conteggio."""
        presi = {f.name for f in MC.espandi(MC.BERSAGLI["ARC-08 Hammerfist"])}
        self.assertTrue(presi, "nessun file: il modello si e' rotto")
        for nome in presi:
            self.assertNotIn("DEPRECATO", nome)
            self.assertNotIn("ERRATA-", nome)


class TestIndicatoriDungeon(unittest.TestCase):
    """Le due colonne-indicatore del 2026-10-01: frasi e caratteri.

    Contano, non pesano: una soglia proposta si misura prima di diventare
    norma, così il DM decide guardando quanto costa (G2).
    """

    STANZA = ("> *Un soffitto a volta crollato si apre sul cielo notturno. Al "
              "centro, fra macerie di marmo, una fontana a forma di drago getta "
              "un liquido cremisi. Tre porte di legno marcio danno sulle pareti, "
              "e l'aria sa di zolfo.*\n")

    def test_la_stanza_esemplare_resta_sotto_tutti_e_due(self):
        d = MC.difetti_dei_box(self.STANZA)
        self.assertEqual(d["box"], 1)
        self.assertEqual(d["oltre 4 frasi"], 0)
        self.assertEqual(d["oltre 500 caratteri"], 0)

    def test_le_frasi_mordono_alla_quinta(self):
        quattro = "> *" + " ".join(["La pietra suda piano."] * 4) + "*\n"
        cinque = "> *" + " ".join(["La pietra suda piano."] * 5) + "*\n"
        self.assertEqual(MC.difetti_dei_box(quattro)["oltre 4 frasi"], 0)
        self.assertEqual(MC.difetti_dei_box(cinque)["oltre 4 frasi"], 1)

    def test_i_caratteri_si_contano_sul_corpo_non_sulla_marcatura(self):
        """L'etichetta di regia e gli asterischi non si leggono ad alta voce."""
        corpo = "a" * 490
        box = f"> **Read-aloud (Salvatore lead).** *{corpo}.*\n"
        self.assertEqual(len(MC.corpo_del_box(MC.box_read_aloud(box)[0])), 491)
        self.assertEqual(MC.difetti_dei_box(box)["oltre 500 caratteri"], 0)
        lungo = f"> *{'a' * 520}.*\n"
        self.assertEqual(MC.difetti_dei_box(lungo)["oltre 500 caratteri"], 1)

    def test_decimali_e_battute_chiuse(self):
        self.assertEqual(MC.frasi_del_box("La lama pesa 2.5 libbre. Poi tace."), 2)
        self.assertEqual(MC.frasi_del_box("«Fermi tutti.» Nessuno si muove."), 2)


if __name__ == "__main__":
    unittest.main()


class TestStileDeiBox(unittest.TestCase):
    """ADR-0093: tre indicatori, e i casi che li fanno sbagliare."""

    def test_gerundio_appeso_in_fondo_alla_frase(self):
        self.assertEqual(MC.gerundi_in_coda(
            "Il drago scende sul campo, formando una tempesta di fuoco."), ["formando"])

    def test_l_inciso_fra_due_virgole_non_e_coda(self):
        # Il falso positivo del primo giro: italiano normale.
        self.assertEqual(MC.gerundi_in_coda(
            "Il metallo, raffreddandosi, prese la forma di un cubo."), [])

    def test_quando_e_secondo_non_sono_gerundi(self):
        self.assertEqual(MC.gerundi_in_coda("Lo vedi, quando il sole cala."), [])
        self.assertEqual(MC.gerundi_in_coda("Arriva un messo, secondo il patto."), [])

    def test_avverbi_in_mente_e_le_parole_che_non_lo_sono(self):
        self.assertEqual(MC.avverbi_mente("Cammina lentamente, la mente altrove."),
                         ["lentamente"])
        self.assertEqual(MC.avverbi_mente("Un vento inclemente, una semente."), [])

    def test_battute_nella_forma_prescritta(self):
        testo = ("**BALVAR (piano):** *«Sta' buono.»*\n\n"
                 "**DURIN:** *«" + " ".join(["parola"] * 30) + "»*\n")
        self.assertEqual(MC.battute_png(testo), [2, 30])

    def test_stile_dei_box_conta_solo_dentro_i_box(self):
        testo = ("Fuori dal box, correndo veloce.\n\n"
                 "> *Il drago scende sul campo, formando una tempesta. "
                 "Lentamente, il fumo sale.*\n")
        d = MC.stile_dei_box(testo)
        self.assertEqual(d["box"], 1)
        self.assertEqual(d["gerundio in coda"], 1)
        self.assertEqual(d["-mente"], 1)


class TestGulpease(unittest.TestCase):
    def test_frasi_corte_e_parole_brevi_sono_piu_facili(self):
        facile = "Il re dorme. La porta è chiusa. Fuori piove."
        difficile = ("L'amministrazione dell'insolvenza contrattuale comporta "
                     "conseguenze giurisdizionali particolarmente significative.")
        self.assertGreater(MC.gulpease(facile), MC.gulpease(difficile))

    def test_formula_su_un_caso_fatto_a_mano(self):
        # 3 parole, 9 lettere, 1 frase: 89 + (300 - 90) / 3 = 159
        self.assertAlmostEqual(MC.gulpease("Casa del re."), 159.0)

    def test_testo_vuoto(self):
        self.assertEqual(MC.gulpease(""), 0.0)

    def test_entra_nello_stile_dei_box(self):
        self.assertIn("Gulpease", MC.stile_dei_box("> *Il re dorme.*\n"))


class TestLunghezzeCheVariano(unittest.TestCase):
    def test_quota_dei_box_fra_30_e_70_parole(self):
        corto = " ".join(["pietra"] * 10)
        medio = " ".join(["pietra"] * 50)
        testo = "\n\n".join(f"> *{x}.*" for x in (corto, medio, medio, medio))
        self.assertEqual(MC.stile_dei_box(testo)["30-70 %"], 75.0)


class TestFasciaUmana(unittest.TestCase):
    """ADR-0093: fuori fascia in basso è un indizio come in alto."""

    def test_sotto_dentro_sopra(self):
        self.assertEqual(MC.rispetto_alla_fascia(0.5, MC.FASCIA_MENTE, 2000), "↓")
        self.assertEqual(MC.rispetto_alla_fascia(5.5, MC.FASCIA_MENTE, 2000), "·")
        self.assertEqual(MC.rispetto_alla_fascia(20.0, MC.FASCIA_MENTE, 2000), "↑")

    def test_campione_piccolo_non_si_giudica(self):
        self.assertEqual(MC.rispetto_alla_fascia(0.0, MC.FASCIA_MENTE, 400), "–")


class TestLAperturaDelCapitolo(unittest.TestCase):
    """read-aloud-adulti §2-quater: il box che promette, senza contabilità."""

    def test_la_contabilita_si_conta_fuori_dalla_nota_del_livello(self):
        testo = ("Servono le mappe M7-C e il foglio delle tacche.\n\n"
                 "> **Read-aloud (Salvatore lead).** *Il fumo sale.\n> I tamburi tacciono.*\n\n"
                 "**Il livello degli eroi.** Si comincia al 13°, con i PX del capitolo VII.")
        d = MC.misura_apertura(testo)
        self.assertEqual((d["box"], d["righe"], d["nota del livello"]), (1, 2, True))
        self.assertEqual(d["ultima riga"], "I tamburi tacciono.")
        # «mappe», «M7-C», «tacche»: tre su ventuno parole, la nota non conta
        self.assertGreater(d["contabilità /100"], 10)
        senza = MC.misura_apertura(testo.split("\n\n", 1)[1])
        self.assertEqual(senza["contabilità /100"], 0.0)

    def test_il_doctest(self):
        import doctest
        self.assertEqual(doctest.testmod(MC).failed, 0)
