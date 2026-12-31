"""Test di comportamento per validate_docs.py (gate anti-deriva doc<->filesystem).

Copre i casi che rendono il gate affidabile: deve **trovare** un percorso
inventato e deve **tacere** su citazioni legittime (abbreviazioni ADR, modelli
di nome, segnaposto, direttive di esclusione). Un validatore che dà falsi
positivi viene disattivato dopo due settimane: i casi negativi qui sotto sono
quelli che ne difendono la credibilità.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import validate_docs as vd  # noqa: E402


def _documento_finto(prova: unittest.TestCase, testo: str,
                     nome: str = "finto.md") -> str:
    """Un documento finto fuori dal repo; torna il percorso assoluto.

    Scritto nel repo lo vedrebbero i controlli che le altre prove lanciano in
    parallelo, che diventerebbero rossi a caso (R-375).
    """
    cartella = tempfile.TemporaryDirectory()
    prova.addCleanup(cartella.cleanup)
    doc = Path(cartella.name) / nome
    doc.write_text(testo, encoding="utf-8")
    return str(doc)


class _RepoFinto(unittest.TestCase):
    """Un repo git minimo in una cartella temporanea, con una copia del cancello.

    `validate_docs.ROOT` punta qui sia nel processo (patch) sia nel
    sottoprocesso (la copia calcola ROOT dal proprio percorso).
    """

    def setUp(self):
        # con GIT_DIR esportato (hook, `git rebase -x`) git guarderebbe il repo vero
        ambiente = mock.patch.dict(os.environ)
        ambiente.start()
        self.addCleanup(ambiente.stop)
        for nome in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
            os.environ.pop(nome, None)
        cartella = tempfile.TemporaryDirectory()
        self.addCleanup(cartella.cleanup)
        self.r = Path(cartella.name).resolve()
        (self.r / "scripts").mkdir()
        shutil.copy(ROOT / "scripts" / "validate_docs.py", self.r / "scripts")
        self.adr = self.r / vd.CARTELLA_ADR
        self.adr.mkdir(parents=True)
        # Il minimo perche' `--sorgenti` sia verde prima di ogni ADR finto.
        for rel, testo in (
                ("README.md", "0 ADR, 1 diagrammi, 1 skill\n"),
                (vd.ARCHITETTURA, "```mermaid\nflowchart LR\n```\n"),
                ("skills/una/SKILL.md", "# s\n")):
            f = self.r / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(testo, encoding="utf-8")
        subprocess.run(["git", "-C", str(self.r), "init", "-q"], check=True)
        finto = mock.patch.object(vd, "ROOT", self.r)
        finto.start()
        self.addCleanup(finto.stop)

    def scrivi(self, nome: str, testo: str = "# prova\n") -> Path:
        f = self.adr / nome
        f.write_text(testo, encoding="utf-8")
        return f

    def cancello(self, *opzioni: str) -> "subprocess.CompletedProcess[str]":
        return subprocess.run(
            [sys.executable, str(self.r / "scripts" / "validate_docs.py"), *opzioni],
            cwd=self.r, capture_output=True, text=True)


class TestTreeParsing(unittest.TestCase):
    def test_ricostruisce_i_percorsi_annidati(self):
        text = "```\ncampaign/\n├── state.md\n└── lore/\n    └── house-rules.md\n```\n"
        got = [p for _, p in vd.paths_from_tree_blocks(text)]
        self.assertIn("campaign/state.md", got)
        self.assertIn("campaign/lore/house-rules.md", got)

    def test_ignora_i_commenti_a_destra(self):
        text = "```\ncampaign/                 # commento con parole/slash\n```\n"
        self.assertEqual([p for _, p in vd.paths_from_tree_blocks(text)], ["campaign"])

    def test_un_blocco_di_codice_non_e_un_albero(self):
        text = ("```mermaid\nflowchart LR\n    A --> B\n```\n"
                "```bash\ncd RumblingStone\npython3 scripts/dm.py doctor\n```\n"
                "```\ncampaign/\n```\n")
        self.assertEqual([p for _, p in vd.paths_from_tree_blocks(text)], ["campaign"])


class TestFalsiPositivi(unittest.TestCase):
    """Ogni caso qui è una citazione legittima: il gate NON deve segnalarla."""

    def test_abbreviazione_adr_accettata(self):
        # `plans/adr/ADR-0003` designa senza ambiguità un solo file.
        self.assertTrue(vd._exists("plans/adr/ADR-0003"))

    def test_prefisso_ambiguo_rifiutato(self):
        # `plans/adr/ADR-00` corrisponde a molti file: ambiguità = errore.
        self.assertFalse(vd._exists("plans/adr/ADR-00"))

    def test_modelli_di_nome_non_sono_percorsi(self):
        for tmpl in ("campaign/sessions/YYYY-MM-DD_session-N.md",
                     "campaign/npcs/[name-kebab-case].md"):
            self.assertTrue(
                vd.PLACEHOLDER.search(tmpl) or vd.NAME_TEMPLATE.search(tmpl),
                f"{tmpl} dovrebbe essere riconosciuto come modello",
            )

    def test_mirror_generati_esclusi(self):
        self.assertTrue(vd._is_generated_mirror(".claude/skills/x"))
        self.assertFalse(vd._is_generated_mirror(".github/workflows/ci.yml"))


class TestDirettiveDiEsclusione(unittest.TestCase):
    def test_ignore_su_singola_riga(self):
        text = "a\n`campaign/inesistente/` <!-- validate-docs: ignore -->\nb\n"
        self.assertEqual(vd.ignored_lines(text), {2})

    def test_ignore_a_blocco(self):
        text = ("a\n<!-- validate-docs: ignore-begin -->\nx\ny\n"
                "<!-- validate-docs: ignore-end -->\nb\n")
        self.assertEqual(vd.ignored_lines(text), {2, 3, 4, 5})


class TestGateReale(unittest.TestCase):
    def test_il_repo_e_pulito(self):
        """Il gate deve essere verde sul repo: è la condizione per tenerlo in CI."""
        tops = vd._toplevel_dirs()
        problems = []
        for d in vd.DEFAULT_DOCS:
            problems.extend(vd.check_doc(d, tops))
        self.assertEqual(problems, [], f"percorsi citati e inesistenti: {problems}")

    def test_trova_un_percorso_inventato(self):
        """Caso negativo: un documento che asserisce una cartella inesistente fallisce."""
        doc = _documento_finto(self, "```\ncampaign/\n└── npcs/\n```\n")
        problems = vd.check_doc(doc, vd._toplevel_dirs())
        self.assertTrue(any(p["path"] == "campaign/npcs" for p in problems))


class TestLinkDentroBacktick(unittest.TestCase):
    """Lotto 4b: un link citato dentro i backtick e' sintassi, non un rimando.

    Nove hit su ventisei erano di questa forma — fra cui, per intero, la riga di
    `plans/CHANGELOG.md` che descriveva proprio questo difetto nel convertitore
    Typst. Il rischio della correzione e' l'opposto: spegnere il controllo. I due
    test vanno letti in coppia.
    """

    def _link(self, riga: str) -> list[str]:
        doc = ROOT / "plans" / "FINTO.md"
        return [p for _, p in vd.paths_from_links(riga + "\n", doc)]

    def test_link_dentro_backtick_non_conta(self):
        self.assertEqual(self._link("il convertitore non gestisce `![alt](path)` e"), [])
        self.assertEqual(self._link("usciva stampato come `![Stemma](non/esiste.png)`"), [])

    def test_link_fuori_backtick_conta_ancora(self):
        """La correzione non deve spegnere il controllo: stesso link, senza backtick."""
        self.assertEqual(self._link("vedi [la spec](adr/ADR-9999-inventato.md)"),
                         ["plans/adr/ADR-9999-inventato.md"])

    def test_backtick_riaperti_sulla_stessa_riga(self):
        """Due span di codice: quel che sta *in mezzo* resta un link vero."""
        got = self._link("`![a](x)` poi [vero](adr/ADR-9999-inventato.md) poi `![b](y)`")
        self.assertEqual(got, ["plans/adr/ADR-9999-inventato.md"])

    def test_la_lunghezza_della_riga_e_conservata(self):
        """Si svuota, non si toglie: i numeri di colonna devono restare veri."""
        riga = "prima `![alt](path)` dopo"
        self.assertEqual(len(vd.senza_code_span(riga)), len(riga))


class TestLinkDentroCommentiHtml(unittest.TestCase):
    """Lotto E1: terza famiglia di falsi positivi, stessa forma delle prime due.

    I tre `URL` rimasti nei booklet dopo la correzione del generatore erano
    tutti dentro un commento HTML che *spiega al DM la sintassi da usare*:

        <!-- Copertina: carica un'immagine sul brew e inserisci qui:
             ![background](URL){position:absolute,...} -->

    Un commento non viene reso da nessun lettore markdown, quindi non puo'
    contenere un riferimento vivo. I due test vanno letti in coppia.
    """

    def _link(self, testo: str) -> list[str]:
        doc = ROOT / "plans" / "FINTO.md"
        return [p for _, p in vd.paths_from_links(testo, doc)]

    def test_link_dentro_un_commento_non_conta(self):
        self.assertEqual(self._link("<!-- usa ![bg](URL) qui -->\n"), [])
        self.assertEqual(
            self._link("<!-- vedi [x](adr/ADR-9999-inventato.md) -->\n"), [])

    def test_commento_su_piu_righe(self):
        testo = ("<!-- Copertina: carica un'immagine\n"
                 "     e inserisci ![bg](adr/ADR-9999-inventato.md) -->\n")
        self.assertEqual(self._link(testo), [])

    def test_link_fuori_dal_commento_conta_ancora(self):
        """La correzione non deve spegnere il controllo."""
        self.assertEqual(self._link("vedi [x](adr/ADR-9999-inventato.md)\n"),
                         ["plans/adr/ADR-9999-inventato.md"])

    def test_quel_che_sta_dopo_il_commento_conta(self):
        testo = "<!-- ![bg](URL) --> poi [vero](adr/ADR-9999-inventato.md)\n"
        self.assertEqual(self._link(testo), ["plans/adr/ADR-9999-inventato.md"])

    def test_i_numeri_di_riga_restano_veri(self):
        """Si svuota, non si toglie: la riga 3 deve restare la riga 3."""
        testo = "<!-- a\nb -->\n[x](adr/ADR-9999-inventato.md)\n"
        righe = [n for n, _ in vd.paths_from_links(testo, ROOT / "plans" / "FINTO.md")]
        self.assertEqual(righe, [3])

    def test_le_direttive_restano_leggibili_altrove(self):
        """`ignored_lines` legge il testo GREZZO: svuotare i commenti nei link
        non deve renderla cieca alle proprie direttive."""
        testo = "a\n`x/y/z` <!-- validate-docs: ignore -->\nb\n"
        self.assertEqual(vd.ignored_lines(testo), {2})


class TestPercorsiAssoluti(unittest.TestCase):
    def _scrivi(self, testo: str) -> str:
        return _documento_finto(self, testo)

    def test_boccia_un_checkout_personale(self):
        # Il fixture contiene il difetto per costruzione: la direttiva vale anche
        # per questo file.  validate-docs: ignore
        rel = self._scrivi("cd /home/tizio/Scrivania/RumblingStone/campaign\n")  # validate-docs: ignore
        self.assertEqual(len(vd.percorsi_assoluti(rel)), 1)

    def test_la_direttiva_lo_lascia_passare(self):
        """Chi *descrive* il difetto invece di commetterlo deve poterlo scrivere."""
        rel = self._scrivi("cd /home/tizio/RumblingStone <!-- validate-docs: ignore -->\n")
        self.assertEqual(vd.percorsi_assoluti(rel), [])

    def test_le_home_di_servizio_non_sono_un_difetto(self):
        """Il primo giro ne segnalo' undici in `converters/`, tutte corrette.

        Unit systemd, Dockerfile, il path standard di Homebrew su Linux: sono
        destinazioni di deploy, non la scrivania di chi scrive. Il segno che
        distingue le due cose e' il nome del repo dentro il percorso.
        """
        rel = self._scrivi(
            'WorkingDirectory=/home/htmlconverter/tools/html-converter\n'
            'export PATH="/home/linuxbrew/.linuxbrew/bin:$PATH"\n'
            'ENV PATH="/home/converter/.local/bin:${PATH}"\n'
        )
        self.assertEqual(vd.percorsi_assoluti(rel), [])


class TestPercorsiInline(unittest.TestCase):
    """I percorsi fra backtick su tutti i sorgenti (dal 2026-09-24).

    Prima `--sorgenti` guardava solo i link: il lotto 4f-2 ha tolto
    `campaign-history.md` e tre piani che lo citavano fra backtick sono rimasti
    verdi. Il primo test e' quel caso, preso com'era.
    """

    def _esito(self, testo: str) -> list[dict]:
        doc = _documento_finto(self, testo)
        return vd.percorsi_inline(doc, vd._toplevel_dirs(), vd._uscite_a_runtime())

    def test_il_rimando_rimasto_dopo_lo_split_e_rosso(self):
        esito = self._esito("vedi `campaign/lore/campaign-history.md` §2\n")
        self.assertEqual([(p["line"], p["path"]) for p in esito],
                         [(1, "campaign/lore/campaign-history.md")])

    def test_un_percorso_che_esiste_passa(self):
        self.assertEqual(self._esito("vedi `campaign/lore/campaign-chronicle.md`\n"), [])

    def test_i_documenti_datati_non_si_controllano(self):
        """Un ADR dice cosa era vero quando e' stato scritto: non si riscrive."""
        for rel in ("plans/adr/ADR-9999-ZZZ-prova.md", "plans/CHANGELOG.md",
                    "docs/audit/ZZZ-prova.md", "00_x/_ARCHIVIO/y.md"):
            self.assertTrue(vd._e_datato(rel), rel)
        self.assertFalse(vd._e_datato("plans/PIANO-RIPRESA-PR-ABBANDONATE.md"))

    def test_futuro_lascia_passare_un_file_che_non_c_e(self):
        self.assertEqual(self._esito(
            "Lo script `scripts/zzz_non_esiste.py` <!-- validate-docs: futuro -->\n"), [])

    def test_futuro_diventa_rosso_quando_il_file_arriva(self):
        """Il marcatore scade: il piano non puo' dire «da fare» di una cosa fatta."""
        esito = self._esito(
            "Lo script `scripts/validate_docs.py` <!-- validate-docs: futuro -->\n")
        self.assertEqual([p["source"] for p in esito], ["futuro"])

    def test_ignore_vale_anche_qui(self):
        self.assertEqual(self._esito(
            "`campaign/npcs/` non e' mai esistita <!-- validate-docs: ignore -->\n"), [])

    def test_i_quattro_falsi_positivi_misurati(self):
        """Le quattro famiglie trovate alla prima esecuzione, una riga ciascuna."""
        self.assertEqual(self._esito(
            "`campaign/sessions/…` e `scripts/foo|bar`\n"          # segnaposto
            "`campaign/recaps/pg/thorik.md`\n"                     # uscita a runtime (partita)
            "`scripts/comfyui-local/ComfyUI/` e `scripts/homebrew-local/homebrewery`\n"  # gitignore
            "`scripts/validate_docs.py:42` e `scripts/validate_docs.py:10-20`\n"          # riga
        ), [])

    def test_una_cartella_ignorata_senza_barra_resta_ignorata(self):
        """`git check-ignore` non sa che una cartella inesistente e' una cartella."""
        self.assertEqual(vd._ignorati_da_git(["scripts/comfyui-local/ComfyUI"]),
                         {"scripts/comfyui-local/ComfyUI", "scripts/comfyui-local/ComfyUI/"})

    def test_main_sorgenti_lo_esegue(self):
        """Il controllo non basta scriverlo: `--sorgenti` deve chiamarlo."""
        doc = _documento_finto(self, "vedi `campaign/lore/campaign-history.md`\n")
        with mock.patch.object(vd, "sorgenti", lambda *est: [doc]), \
                mock.patch("sys.stderr"), mock.patch("sys.stdout"):
            self.assertEqual(vd.main(["--sorgenti"]), 1)

    def test_il_repo_e_verde(self):
        esito = subprocess.run([sys.executable, "scripts/validate_docs.py", "--sorgenti"],
                               cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(esito.returncode, 0, esito.stderr[-2000:])


class TestSorgenti(unittest.TestCase):
    def test_esclude_generati_e_vendored(self):
        for rel in ("07_arco/homebrew/X.hb.md", "build/out.md",
                    "scripts/typst/packages/preview/droplet/0.3.1/README.md",
                    ".claude/skills/x/SKILL.md"):
            self.assertTrue(vd._e_generato(rel), f"{rel} andrebbe escluso")

    def test_tiene_i_sorgenti(self):
        for rel in ("plans/CHANGELOG.md", "docs/how-to/GUIDA-MAPPE.md",
                    ".github/workflows/ci.yml"):
            self.assertFalse(vd._e_generato(rel), f"{rel} andrebbe tenuto")

    def test_enumera_dal_repo_non_da_un_elenco_a_mano(self):
        """Quarta regola di ADR-0045: l'insieme si conta, non si dichiara."""
        md = vd.sorgenti(".md")
        self.assertIn("plans/CHANGELOG.md", md)
        self.assertGreater(len(md), 400)
        self.assertFalse([f for f in md if f.endswith(".hb.md")])


class TestIndiceADR(unittest.TestCase):
    """Lotto 4b: un elenco a mano accanto a una cartella si sfasa.

    `docs/INDEX.md` §4 si era fermato ad ADR-0020 mentre `plans/adr/` era a 0048:
    ventotto assenze, invisibili al controllo sui percorsi perche' nessun link
    era rotto. Stessa forma delle 13 skill su 18 di ADR-0041.
    """

    def test_il_repo_e_allineato(self):
        self.assertEqual(vd.indice_adr(), [], "ADR esistenti e non elencati")

    def test_conta_dalla_cartella_non_dall_elenco(self):
        """Quarta regola di ADR-0045: l'insieme si conta dalla fonte."""
        su_disco = {f.name for f in (ROOT / vd.CARTELLA_ADR).glob("ADR-*.md")}
        citati = set(vd.LINK_ADR.findall((ROOT / vd.INDICE_ADR).read_text(encoding="utf-8")))
        self.assertGreater(len(su_disco), 40)
        self.assertEqual(su_disco - citati, set())


class TestGateSorgentiSulRepoVero(unittest.TestCase):
    def test_zero_link_rotti_e_zero_percorsi_assoluti(self):
        """La condizione per tenere `--sorgenti` in CI. Lotto 4b."""
        tops = vd._toplevel_dirs()
        problemi = []
        for d in vd.sorgenti(".md"):
            problemi.extend(vd.check_doc(d, tops, solo_link=True))
        for d in vd.sorgenti(".md", ".py"):
            problemi.extend(vd.percorsi_assoluti(d))
        problemi.extend(vd.indice_adr())
        self.assertEqual(problemi, [], f"il repo non e' pulito: {problemi}")


if __name__ == "__main__":
    unittest.main()


class TestIFileNuoviNonSonoInvisibili(unittest.TestCase):
    """🐛 Il cancello era cieco ai file non ancora in stage (2026-09-16).

    `sorgenti()` enumerava da `git ls-files`, che elenca i **tracciati**: un
    documento appena creato non veniva guardato finche' qualcuno non lo
    aggiungeva. Chi scriveva un ADR nuovo con un link rotto dentro vedeva
    **verde in locale e rosso in CI** un minuto dopo, al primo `git add`.

    E' successo davvero: `ADR-0050`, creato nel lotto 4d-1, citava un nome di
    file inventato per ADR-0041, e il giro completo dei sedici cancelli —
    eseguito apposta prima di spingere — l'aveva dato verde **due volte**. Il
    difetto non era la disattenzione di chi scriveva: era che il controllo
    locale **non poteva** vederlo.
    """

    def test_i_file_ignorati_restano_fuori(self):
        """`--exclude-standard` e' la meta' che impedisce al gate di esplodere.

        Senza, l'enumerazione si mangerebbe `build/`, le cache e tutto cio'
        che `.gitignore` tiene fuori — e un gate che boccia troppo viene
        spento al primo giro.
        """
        sorgente = (ROOT / "scripts" / "validate_docs.py").read_text(encoding="utf-8")
        self.assertIn("--exclude-standard", sorgente)
        for f in vd.sorgenti():
            self.assertFalse(f.startswith("build/"), f)


class TestIlGateVedeUnFileNuovo(_RepoFinto):
    ROTTO = "[x](ADR-9999-che-non-esiste.md)\n"

    def test_un_file_nuovo_entra_nell_enumerazione(self):
        self.scrivi("ZZZ-prova-file-nuovo.md", self.ROTTO)
        self.assertIn("plans/adr/ZZZ-prova-file-nuovo.md", vd.sorgenti(),
                      "un file nuovo non tracciato deve essere gia' guardato")

    def test_e_il_gate_lo_boccia(self):
        """L'altra meta': vederlo non basta, deve anche diventare rosso."""
        prima = self.cancello("--sorgenti")
        self.assertEqual(prima.returncode, 0, prima.stderr[-2000:])
        self.scrivi("ZZZ-prova-file-nuovo.md", self.ROTTO)
        esito = self.cancello("--sorgenti")
        self.assertEqual(esito.returncode, 1)
        self.assertIn("ZZZ-prova-file-nuovo", esito.stdout + esito.stderr)


class TestIlNumeroDiUnAdrEUnico(unittest.TestCase):
    """🐛 `ADR-0049` e' stato dato DUE VOLTE in due giorni (2026-09-16).

    Prima all'edizione commerciale (PR #138), poi al margine del bosco
    (PR #141), perche' chi scriveva il secondo — io — non ha guardato la
    cartella. **Nessun controllo poteva vederlo**: nessun link era rotto e
    nessun ADR mancava dall'indice, che si limitava a mostrare due righe con
    lo stesso numero.

    Il numero di un ADR e' la sua identita': si cita nei commit, nei piani, nel
    codice e nei changelog. Due decisioni che lo condividono rendono ambigua
    ogni citazione **all'indietro**, sui documenti gia' scritti — e il repo ne
    ha centinaia.

    ⚠️ Il limite: il gate vede la collisione **dopo** che il file esiste. La
    meta' preventiva e' `--prossimo-adr`, ed e' per quello che la regola d'oro
    dice di eseguirlo PRIMA di scrivere.
    """

    def test_sul_repo_vero_nessun_numero_e_doppio(self):
        self.assertEqual(vd.adr_duplicati(), [])

    def test_il_prossimo_numero_e_quello_giusto(self):
        """La meta' che rende la regola seguibile invece che solo esigibile."""
        usati = [int(n) for n in vd.numeri_adr()]
        usati += [int(v["numero"]) for v in vd.prenotazioni_adr()]
        atteso = f"ADR-{max(usati) + 1:04d}"
        self.assertEqual(vd.prossimo_adr(), atteso)
        esito = subprocess.run(
            [sys.executable, "scripts/validate_docs.py", "--prossimo-adr"],
            cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(esito.returncode, 0, esito.stderr)
        self.assertIn(atteso, esito.stdout)

    def test_un_numero_prenotato_non_e_libero(self):
        """D7 di PIANO-RECUPERO: il doppio ADR-0086 di #216 e #230."""
        for v in vd.prenotazioni_adr():
            self.assertNotEqual(vd.prossimo_adr(), f"ADR-{v['numero']}")
        self.assertEqual(vd.adr_prenotati_in_conflitto(), [])


class TestLeCollisioniDiNumeroFannoRosso(_RepoFinto):
    """I casi che scrivono ADR finti, nel repo temporaneo."""

    VOCE = {"numero": "0135", "slug": "la-decisione-prenotata",
            "chi": "un ramo", "dal": "2026-12-01"}

    def prenota(self) -> None:
        (self.r / vd.PRENOTAZIONI_ADR).write_text(
            json.dumps({"prenotati": [self.VOCE]}), encoding="utf-8")

    def collisione(self) -> None:
        self.scrivi("ADR-0051-la-prima.md")
        self.scrivi("ADR-0051-la-seconda.md")

    def test_il_gate_morde(self):
        """Ricreata la collisione vera, non una inventata."""
        self.scrivi("ADR-0051-la-prima.md")
        self.assertEqual(vd.adr_duplicati(), [])
        self.scrivi("ADR-0051-la-seconda.md")
        duplicati = vd.adr_duplicati()
        self.assertEqual({p["path"] for p in duplicati}, {"ADR-0051"})
        esito = self.cancello("--sorgenti")
        self.assertEqual(esito.returncode, 1)
        self.assertIn("[duplicato]  ADR-0051", esito.stderr)

    def test_il_comando_segnala_le_collisioni_gia_presenti(self):
        self.collisione()
        esito = self.cancello("--prossimo-adr")
        self.assertEqual(esito.returncode, 1)
        self.assertIn("ADR-0051", esito.stderr)

    def test_un_numero_prenotato_usato_da_altri_da_rosso(self):
        self.prenota()
        self.scrivi("ADR-0135-altra-decisione.md")
        fuori = vd.adr_prenotati_in_conflitto()
        self.assertEqual([p["path"] for p in fuori], ["ADR-0135"])
        self.assertIn("prenotato", fuori[0]["reason"])
        esito = self.cancello("--sorgenti")
        self.assertEqual(esito.returncode, 1)
        self.assertIn("[prenotazione]  ADR-0135", esito.stderr)

    def test_una_prenotazione_arrivata_va_tolta(self):
        self.prenota()
        self.scrivi("ADR-0135-la-decisione-prenotata.md")
        fuori = vd.adr_prenotati_in_conflitto()
        self.assertIn("toglierla", fuori[0]["reason"])


class TestNumeroAdrNelReadme(unittest.TestCase):
    """Il «N ADR» del README deve essere il numero dei file ADR-NNNN-*.md.

    Conteggio: i file `plans/adr/ADR-NNNN-*.md`, con il template ADR-0000
    escluso; i file che non hanno quella forma non contano.
    """

    def _radice(self, tmp, nadr, readme, extra=()):
        adr = Path(tmp) / "plans" / "adr"
        adr.mkdir(parents=True)
        (adr / "ADR-0000-template.md").write_text("# t\n", encoding="utf-8")
        for i in range(1, nadr + 1):
            (adr / f"ADR-{i:04d}-x.md").write_text("# a\n", encoding="utf-8")
        for nome in extra:
            (adr / nome).write_text("# n\n", encoding="utf-8")
        if readme is not None:
            (Path(tmp) / "README.md").write_text(readme, encoding="utf-8")
        return Path(tmp)

    def test_conta_senza_template_e_senza_file_non_adr(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            r = self._radice(tmp, 3, "x\n", extra=("README.md", "ADR-12-corto.md"))
            self.assertEqual(vd.conta_adr(r), 3)

    def test_una_cartella_con_nome_da_adr_non_conta(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            r = self._radice(tmp, 3, "x\n")
            (r / "plans" / "adr" / "ADR-0099-cartella.md").mkdir()
            self.assertEqual(vd.conta_adr(r), 3)

    def test_verde_quando_il_numero_torna(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            r = self._radice(tmp, 3, "| 🧭 | Piani, 3 ADR, decisioni |\n")
            self.assertEqual(vd.adr_nel_readme(r), [])

    def test_rosso_quando_il_numero_non_torna(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            r = self._radice(tmp, 5, "| 🧭 | Piani, 3 ADR, decisioni |\n")
            fuori = vd.adr_nel_readme(r)
            self.assertEqual(len(fuori), 1)
            self.assertEqual(fuori[0]["source"], "readme-adr")
            self.assertEqual(fuori[0]["line"], 1)
            self.assertIn("3", fuori[0]["reason"])
            self.assertIn("5", fuori[0]["reason"])

    def test_rosso_quando_il_readme_non_ha_il_numero(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            r = self._radice(tmp, 2, "| 🧭 | Piani e decisioni |\n")
            fuori = vd.adr_nel_readme(r)
            self.assertEqual(len(fuori), 1)
            self.assertIn("non scrive", fuori[0]["reason"])

    def test_il_readme_vero_dice_il_numero_vero(self):
        self.assertEqual(vd.adr_nel_readme(), [])

    def test_il_comando_da_solo_esce_zero_sul_repo(self):
        esito = subprocess.run(
            [sys.executable, "scripts/validate_docs.py", "--readme-adr"],
            cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(esito.returncode, 0, esito.stderr)


class TestFattiNelReadme(unittest.TestCase):
    """I numeri che il README e l'indice scrivono (diagrammi, skill) devono
    tornare con i blocchi mermaid di ARCHITETTURA.md e con le cartelle di
    skills/ che hanno un SKILL.md. Nasce dal tag v1.1.0, uscito con «ventinove
    diagrammi» quando ce n'erano 30."""

    def _radice(self, tmp, diagrammi=30, skill=18, readme=None, indice=None):
        r = Path(tmp)
        arch = r / "docs" / "explanation"
        arch.mkdir(parents=True)
        (arch / "ARCHITETTURA.md").write_text(
            "# A\n" + "".join(f"```mermaid\ngraph TD\n```\n\ntesto\n\n" for _ in range(diagrammi)),
            encoding="utf-8")
        for i in range(skill):
            d = r / "skills" / f"s{i}"
            d.mkdir(parents=True)
            (d / "SKILL.md").write_text("# s\n", encoding="utf-8")
        (r / "skills" / "senza-skill-md").mkdir()
        if readme is None:
            readme = "Il disegno, con trenta diagrammi.\n\nCi sono 18 skill.\n"
        (r / "README.md").write_text(readme, encoding="utf-8")
        if indice is not None:
            (r / "docs" / "INDEX.md").write_text(indice, encoding="utf-8")
        return r

    def test_verde_quando_i_numeri_tornano(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            r = self._radice(tmp, indice="Architettura in 30 diagrammi Mermaid\n")
            self.assertEqual(vd.fatti_nel_readme(r), [])

    def test_rosso_diagrammi_in_lettere(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            r = self._radice(tmp, readme="Con ventinove diagrammi.\n18 skill\n")
            fuori = vd.fatti_nel_readme(r)
            self.assertEqual(len(fuori), 1)
            self.assertEqual(fuori[0]["source"], "readme-fatti")
            self.assertEqual(fuori[0]["doc"], "README.md")
            self.assertEqual(fuori[0]["line"], 1)
            self.assertIn("29", fuori[0]["reason"])
            self.assertIn("30", fuori[0]["reason"])

    def test_rosso_diagrammi_in_cifre_nell_indice(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            r = self._radice(tmp, indice="x\nin 29 diagrammi Mermaid\n")
            fuori = vd.fatti_nel_readme(r)
            self.assertEqual(len(fuori), 1)
            self.assertEqual(fuori[0]["doc"], "docs/INDEX.md")
            self.assertEqual(fuori[0]["line"], 2)

    def test_lettere_composte_e_accentate(self):
        for parola, n in [("trentuno", 31), ("trentatré", 33), ("ventotto", 28),
                          ("diciotto", 18), ("novantanove", 99), ("tre", 3)]:
            self.assertEqual(vd._numero_italiano(parola), n, parola)
        self.assertIsNone(vd._numero_italiano("molti"))

    def test_rosso_skill_che_non_tornano(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            r = self._radice(tmp, skill=17)
            fuori = vd.fatti_nel_readme(r)
            self.assertEqual(len(fuori), 1)
            self.assertEqual(fuori[0]["line"], 3)
            self.assertIn("17", fuori[0]["reason"])

    def test_skill_in_lettere(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            r = self._radice(tmp, readme="trenta diagrammi, diciotto skill\n")
            self.assertEqual(vd.fatti_nel_readme(r), [])
            r2 = self._radice(tmp + "/b", readme="trenta diagrammi, diciassette skill\n")
            self.assertEqual(len(vd.fatti_nel_readme(r2)), 1)

    def test_rosso_senza_i_numeri_nel_readme(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            r = self._radice(tmp, readme="Niente numeri qui.\n")
            fuori = vd.fatti_nel_readme(r)
            self.assertEqual(len(fuori), 2)
            self.assertTrue(all("non scrive" in p["reason"] for p in fuori))

    def test_l_indice_senza_il_numero_non_e_errore(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            r = self._radice(tmp, indice="Nessun numero.\n")
            self.assertEqual(vd.fatti_nel_readme(r), [])

    def test_il_repo_vero_e_verde(self):
        self.assertEqual(vd.fatti_nel_readme(), [])

    def test_il_comando_da_solo_esce_zero_sul_repo(self):
        esito = subprocess.run(
            [sys.executable, "scripts/validate_docs.py", "--readme-fatti"],
            cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(esito.returncode, 0, esito.stderr)

    def test_il_comando_da_solo_non_si_combina_con_doc(self):
        esito = subprocess.run(
            [sys.executable, "scripts/validate_docs.py", "--readme-fatti", "--doc", "README.md"],
            cwd=ROOT, capture_output=True, text=True)
        self.assertNotEqual(esito.returncode, 0)


class TestFattiNelReadmeFalsiPositivi(unittest.TestCase):
    """Riserve del verificatore: codice, commenti, backtick, contesti che non
    sono un conteggio, recinti di mermaid, opzioni combinate, file assenti."""

    _radice = TestFattiNelReadme._radice

    def _fuori(self, readme, **kw):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            r = self._radice(tmp, readme=readme, **kw)
            return vd.fatti_nel_readme(r)

    def test_ignora_blocchi_recintati_commenti_e_backtick(self):
        base = "trenta diagrammi, 18 skill\n"
        for extra in ("```\n5 diagrammi\n```\n", "~~~\n5 diagrammi\n~~~\n",
                      "<!-- 5 diagrammi -->\n", "<!--\n5 skill\n-->\n",
                      "`5 diagrammi` e `7 skill`\n"):
            self.assertEqual(self._fuori(base + extra), [], extra)

    def test_il_testo_dopo_un_blocco_si_controlla_ancora(self):
        fuori = self._fuori("trenta diagrammi, 18 skill\n```\nx\n```\n5 diagrammi\n")
        self.assertEqual(len(fuori), 1)
        self.assertEqual(fuori[0]["line"], 5)

    def test_contesti_che_non_sono_un_conteggio(self):
        base = "trenta diagrammi, 18 skill\n"
        for extra in ("2 diagrammi per area\n", "oltre 40 diagrammi\n",
                      "almeno 3 diagrammi\n", "circa 20 diagrammi\n",
                      "più di 9 diagrammi\n", "le 10 skill di contenuto\n"):
            self.assertEqual(self._fuori(base + extra), [], extra)

    def test_conta_diagrammi_tilde_e_recinti_annidati(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            r = self._radice(tmp, diagrammi=2)
            (r / "docs/explanation/ARCHITETTURA.md").write_text(
                "```mermaid\na\n```\n~~~mermaid\nb\n~~~\n"
                "````markdown\n```mermaid\nesempio\n```\n````\n", encoding="utf-8")
            self.assertEqual(vd.conta_diagrammi(r), 2)

    def test_opzioni_combinate_sono_un_errore(self):
        for extra in (["--readme-adr"], ["--doc", "README.md"], ["--sorgenti"]):
            esito = subprocess.run(
                [sys.executable, "scripts/validate_docs.py", "--readme-fatti", *extra],
                cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(esito.returncode, 2, extra)
        esito = subprocess.run(
            [sys.executable, "scripts/validate_docs.py", "--readme-adr", "--readme-fatti"],
            cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(esito.returncode, 2)

    def test_file_assenti_dicono_assente(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            r = Path(tmp)
            (r / "README.md").write_text("trenta diagrammi, 18 skill\n", encoding="utf-8")
            fuori = vd.fatti_nel_readme(r)
            self.assertEqual(len(fuori), 2)
            for p in fuori:
                self.assertIn("assente", p["reason"])
                self.assertNotIn("ne ha 0", p["reason"])


class TestJsonCompatto(unittest.TestCase):
    """R-117, terzo lotto: `--sorgenti --json` elencava 1.708 percorsi
    controllati, 125.579 byte che finivano nel contesto del thread."""

    def corri(self, *extra):
        return subprocess.run(
            [sys.executable, "scripts/validate_docs.py", "--sorgenti", "--json", *extra],
            cwd=ROOT, capture_output=True, text=True)

    def test_sorgenti_json_conta_i_documenti_senza_elencarli(self):
        esito = self.corri()
        dati = json.loads(esito.stdout)
        self.assertNotIn("docs", dati)
        self.assertGreater(dati["docs_totali"], 1000)
        self.assertIn("problems", dati)
        self.assertLess(len(esito.stdout), 20_000)

    def test_verbose_rimette_l_elenco(self):
        dati = json.loads(self.corri("--verbose").stdout)
        self.assertEqual(len(dati["docs"]), dati["docs_totali"])

    def test_il_codice_d_uscita_non_cambia(self):
        senza = subprocess.run([sys.executable, "scripts/validate_docs.py", "--sorgenti"],
                               cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(self.corri().returncode, senza.returncode)
