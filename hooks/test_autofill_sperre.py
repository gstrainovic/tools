"""Tests für autofill-sperre.py: python3 -m unittest hooks/test_autofill_sperre.py (ohne Browser und ohne GNOME)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).with_name("autofill-sperre.py")
AUTOFILL = "async page => { await page.keyboard.press('ArrowDown'); await page.keyboard.press('Enter'); }"
HARMLOS = "async page => { await page.evaluate(() => document.querySelector('button').click()); }"


class AutofillSperre(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.ordner = Path(self.tmp.name)
        (self.ordner / "login.js").write_text(AUTOFILL)
        (self.ordner / "klick.js").write_text(HARMLOS)

    def lauf(self, befehl, gesperrt="false"):
        r = subprocess.run([sys.executable, str(HOOK)], input=json.dumps({"tool_input": {"command": befehl}}),
                           capture_output=True, text=True, env={**os.environ, "BILDSCHIRM_GESPERRT": gesperrt})
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"] if r.stdout.strip() else "erlaubt"

    def test_datei_mit_pfeiltaste_ist_bei_offenem_bildschirm_gesperrt(self):
        self.assertEqual(self.lauf(f"playwright-cli -s=gchrome run-code --filename {self.ordner}/login.js"), "deny")

    def test_pfad_ueber_shell_variable_wird_aufgeloest(self):
        self.assertEqual(self.lauf(f"S={self.ordner}; playwright-cli run-code --filename $S/login.js"), "deny")
        self.assertEqual(self.lauf(f"S={self.ordner}\nplaywright-cli run-code --filename=\"${{S}}/login.js\""), "deny")

    def test_skript_im_selben_befehl_geschrieben(self):
        b = f"cat > /tmp/gibtesnicht.js <<'X'\n{AUTOFILL}\nX\nplaywright-cli run-code --filename /tmp/gibtesnicht.js"
        self.assertEqual(self.lauf(b), "deny")

    def test_press_als_cli_befehl(self):
        self.assertEqual(self.lauf("playwright-cli -s=gchrome press ArrowDown"), "deny")

    def test_gesperrter_bildschirm_erlaubt(self):
        self.assertEqual(self.lauf(f"playwright-cli run-code --filename {self.ordner}/login.js", "true"), "erlaubt")

    def test_gorans_ja_erlaubt(self):
        self.assertEqual(self.lauf(f"GORAN_ERLAUBT=1 playwright-cli run-code --filename {self.ordner}/login.js"), "erlaubt")

    def test_javascript_klick_bleibt_erlaubt(self):
        self.assertEqual(self.lauf(f"playwright-cli run-code --filename {self.ordner}/klick.js"), "erlaubt")

    def test_ohne_browser_kein_eingriff(self):
        self.assertEqual(self.lauf("rg -n ArrowDown ~/projects"), "erlaubt")
        self.assertEqual(self.lauf(f"cat {self.ordner}/login.js"), "erlaubt")


if __name__ == "__main__":
    unittest.main()
