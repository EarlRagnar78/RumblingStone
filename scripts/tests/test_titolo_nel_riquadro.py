"""Un titolo dentro una citazione non si stampa coi cancelletti (R-355)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from export_booklet_typst import md_to_typ  # noqa: E402


def _righe(fuori):
    return fuori.split("\n")


class TitoliEdElenchiNelRiquadro(unittest.TestCase):
    def test_titolo_citato_resta_nel_riquadro_senza_cancelletti(self):
        fuori = md_to_typ("> ### ✅ CANONE GIOCATO\n> Il party è entrato.\n")
        assert "\\#" not in fuori and "###" not in fuori
        assert "CANONE GIOCATO" in fuori and "Il party è entrato." in fuori
        assert fuori.lstrip().startswith("#nota[")
        assert "\n= " not in fuori and "\n=== " not in fuori

    def test_il_neretto_dentro_il_titolo_non_si_annida(self):
        fuori = md_to_typ("> ##### Il banco di **Gunnvor**\n> Vende.\n")
        assert "**" not in fuori and "Gunnvor" in fuori

    def test_una_citazione_senza_titoli_non_cambia(self):
        assert md_to_typ("> una riga\n> e la sua coda\n").count("#nota[") == 1

    def test_un_titolo_di_quinto_e_sesto_livello_e_un_titolo(self):
        fuori = md_to_typ("##### Il banco\n\n###### Testimoni\n")
        assert "\\#" not in fuori and "===== Il banco" in fuori and "====== Testimoni" in fuori

    def test_elenco_puntato_citato_resta_un_elenco(self):
        fuori = md_to_typ("> Il DM sceglie:\n> - la porta\n> - il pozzo\n")
        assert "- la porta" in _righe(fuori) and "- il pozzo" in _righe(fuori)
        assert fuori.startswith("#nota[") and fuori.rstrip().endswith("]")

    def test_elenco_numerato_citato_tiene_i_numeri(self):
        fuori = md_to_typ("> Due hook:\n> 1. la ghianda\n> 2. il messo\n")
        assert "+ la ghianda" in _righe(fuori) and "+ il messo" in _righe(fuori)
        assert "4. il filo" in _righe(md_to_typ("> Segue.\n>\n> 4. il filo\n"))

    def test_la_voce_citata_tiene_la_riga_di_continuazione(self):
        fuori = md_to_typ("> - la rotta di marcia,\n>   waypoint per waypoint\n> - Lhesper\n")
        assert "- la rotta di marcia, waypoint per waypoint" in _righe(fuori)

    def test_elenco_con_asterisco_non_e_un_read_aloud(self):
        fuori = md_to_typ("> * la porta\n> * il pozzo\n")
        assert fuori.startswith("#nota[") and "- la porta" in _righe(fuori)

    def test_read_aloud_in_corsivo_non_cambia(self):
        md = "> *La porta si apre.*\n> — *Brenna*, *voce*\n> + 14 = 122\n> arrivati al giorno\n> 24. Poi basta.*\n"
        fuori = md_to_typ(md)
        assert fuori.startswith("#leggi[") and "\n" not in fuori.strip()

    def test_le_direttive_valgono_anche_sotto_il_quinto_livello(self):
        from dmcore.indice_stampa import _TITOLO_MD
        self.assertEqual(_TITOLO_MD.match("##### Il banco").group(1), "#####")


if __name__ == "__main__":
    unittest.main()
