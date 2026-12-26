import unittest
from fenster_protokoll import lage, meldung


class FensterProtokoll(unittest.TestCase):
    def test_lage_nur_des_arbeitsfensters(self):
        f = [{"id": 1, "in_current_workspace": True, "focus": True}, {"id": 2, "in_current_workspace": False, "focus": False}]
        self.assertEqual(lage(f, 2), (False, False))
        self.assertIsNone(lage(f, 3))

    def test_sprung_nennt_den_befehl(self):
        self.assertIn("login.js", meldung((False, False), (True, True), ["run-code login.js"]))

    def test_ohne_befehl_als_eigener_wechsel_markiert(self):
        self.assertIn("Goran selbst", meldung((False, False), (True, True), []))

    def test_keine_zeile_ohne_wechsel_oder_beim_verlassen(self):
        self.assertIsNone(meldung((True, True), (True, True), []))
        self.assertIsNone(meldung((True, True), (False, False), []))


if __name__ == "__main__":
    unittest.main()
