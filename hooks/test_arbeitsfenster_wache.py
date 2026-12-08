"""Tests für arbeitsfenster-wache.py mit falschem gdbus im PATH: python3 -m unittest test_arbeitsfenster_wache.py"""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).with_name("arbeitsfenster-wache.py")

FALSCH_GDBUS = """#!/bin/bash
echo "gdbus $*" >> "$AUFRUFE"
python3 - "$FENSTER" "$*" <<'EOF'
import json, sys
p = sys.argv[1]; f = json.load(open(p)); args = sys.argv[2].split()
if "Windows.List" in args[-1]:
    print("('" + json.dumps(f) + "',)")
elif "Windows.MoveToWorkspace" in sys.argv[2]:
    for w in f:
        if w["id"] == int(args[-2]): w["workspace"] = int(args[-1])
    print("()")
json.dump(f, open(p, "w"))
EOF
"""


class ArbeitsfensterWache(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / "bin").mkdir()
        g = self.tmp / "bin" / "gdbus"
        g.write_text(FALSCH_GDBUS)
        g.chmod(0o755)
        konfig = self.tmp / ".config" / "playwright-extension"
        konfig.mkdir(parents=True)
        (konfig / "fenster-gchrome").write_text("77\n")
        self.fenster = self.tmp / "fenster.json"
        self.env = {**os.environ, "PATH": f"{self.tmp / 'bin'}:{os.environ['PATH']}", "HOME": str(self.tmp),
                    "AUFRUFE": str(self.tmp / "aufrufe"), "FENSTER": str(self.fenster)}

    def setze(self, arbeitsflaeche):
        self.fenster.write_text(json.dumps([
            {"id": 2, "wm_class": "google-chrome", "title": "Goran", "workspace": 0},
            {"id": 77, "wm_class": "google-chrome", "title": "Arbeit", "workspace": arbeitsflaeche}]))

    def lauf(self, befehl):
        eingabe = json.dumps({"tool_name": "Bash", "tool_input": {"command": befehl}})
        return subprocess.run(["python3", str(HOOK)], input=eingabe, env=self.env, capture_output=True, text=True,
                              timeout=30)

    def arbeitsflaeche(self, fid):
        return {w["id"]: w for w in json.loads(self.fenster.read_text())}[fid]["workspace"]

    def test_arbeitsfenster_auf_gorans_flaeche_wird_zurueckgeschoben_und_gemeldet(self):
        self.setze(0)
        r = self.lauf("playwright-cli -s=gchrome run-code --filename x.js")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.arbeitsflaeche(77), 1)
        self.assertEqual(self.arbeitsflaeche(2), 0, "Gorans Fenster unberührt")
        self.assertIn("Arbeitsfläche 2", json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"])

    def test_auch_nach_skripten_die_selbst_anhaengen(self):
        # kleinanzeigen_senden.py hängt die Session selbst an; danach (PostToolUse) muss das Fenster weg sein.
        self.setze(0)
        eingabe = json.dumps({"hook_event_name": "PostToolUse", "tool_name": "Bash",
                              "tool_input": {"command": "python3 -u automation/kleinanzeigen_senden.py --ersatz"}})
        r = subprocess.run(["python3", str(HOOK)], input=eingabe, env=self.env, capture_output=True, text=True,
                           timeout=30)
        self.assertEqual(self.arbeitsflaeche(77), 1)
        self.assertEqual(json.loads(r.stdout)["hookSpecificOutput"]["hookEventName"], "PostToolUse")

    def test_richtig_liegendes_fenster_bleibt_still(self):
        self.setze(1)
        r = self.lauf("playwright-cli -s=gchrome tab-list")
        self.assertEqual(r.stdout.strip(), "")
        self.assertFalse(any("MoveToWorkspace" in z for z in (self.tmp / "aufrufe").read_text().splitlines()))

    def test_andere_befehle_fragen_gnome_nicht(self):
        self.setze(0)
        self.lauf("git status")
        self.assertFalse((self.tmp / "aufrufe").exists())
        self.assertEqual(self.arbeitsflaeche(77), 0)


if __name__ == "__main__":
    unittest.main()
