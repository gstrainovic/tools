import unittest
from fenster_protokoll import lage, meldung


class FensterProtokoll(unittest.TestCase):
    def test_lage_nur_des_arbeitsfensters(self):
        f = [{"id": 1, "in_current_workspace": True, "focus": True}, {"id": 2, "in_current_workspace": False, "focus": False}]
        self.assertEqual(lage(f, 2), (False, False))
        self.assertIsNone(lage(f, 3))

    def test_sprung_nennt_den_befehl(self):
        self.assertIn("login.js", meldung((False, False), (True, True), ["run-code login.js"]))

    def test_eingabe_kurz_davor_heisst_goran_selbst_auch_bei_laufendem_befehl(self):
        self.assertIn("Goran selbst", meldung((False, False), (True, True), ["run-code a.js"], 300))

    def test_ohne_eingabe_nicht_goran(self):
        zeile = meldung((False, False), (True, True), ["run-code a.js"], 9000)
        self.assertIn("ohne Eingabe", zeile)
        self.assertIn("a.js", zeile)

    def test_verlassen_wird_auch_protokolliert(self):
        self.assertIn("sichtbar=False", meldung((True, True), (False, False), [], 200))

    def test_keine_zeile_ohne_wechsel_und_beim_start(self):
        self.assertIsNone(meldung((True, True), (True, True), []))
        self.assertIsNone(meldung(None, (False, False), []))


if __name__ == "__main__":
    unittest.main()
