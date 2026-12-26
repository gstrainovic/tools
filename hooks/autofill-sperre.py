#!/usr/bin/env python3
"""PreToolUse-Hook für Bash: lehnt playwright-cli-Befehle ab, die Chromes Passwortliste per Pfeiltaste öffnen, solange
der Bildschirm entsperrt ist (Entscheid 1515b, Skill browser-wahl). Grund: Dabei sprang Gorans Ansicht auf
Arbeitsfläche 2. Geprüft werden der Befehl und jede mit --filename genannte Datei auf `ArrowDown`. Mit Gorans Ja im
Gespräch `GORAN_ERLAUBT=1` voranstellen. Tests: test_autofill_sperre.py (BILDSCHIRM_GESPERRT ersetzt GNOME)."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

CLI = re.compile(r"(^|[;&|\s(])playwright-cli\s")
DATEI = re.compile(r"--filename[=\s]+[\"']?([^\s\"';&|]+)")
ZUWEISUNG = re.compile(r"(?:^|[;&\s])([A-Za-z_]\w*)=([^\s;&|]+)")


def gesperrt() -> bool:
    if "BILDSCHIRM_GESPERRT" in os.environ:
        return os.environ["BILDSCHIRM_GESPERRT"] == "true"
    try:
        r = subprocess.run(["gdbus", "call", "--session", "--dest", "org.gnome.ScreenSaver", "--object-path",
                            "/org/gnome/ScreenSaver", "--method", "org.gnome.ScreenSaver.GetActive"],
                           capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return "true" in r.stdout


def main() -> int:
    try:
        befehl = (json.load(sys.stdin).get("tool_input") or {}).get("command") or ""
    except ValueError:
        return 0
    if not CLI.search(befehl) or "GORAN_ERLAUBT=1" in befehl:
        return 0
    werte = {**os.environ, **{n: w.strip("\"'") for n, w in ZUWEISUNG.findall(befehl)}}
    texte = [befehl]
    for pfad in DATEI.findall(befehl):
        pfad = re.sub(r"\$\{?(\w+)\}?", lambda m: werte.get(m[1], m[0]), pfad)
        try:
            texte.append(Path(pfad).expanduser().read_text(errors="replace"))
        except OSError:
            pass
    if not any("ArrowDown" in t for t in texte) or gesperrt():
        return 0
    grund = ("Abgelehnt (Entscheid 1515b, Skill browser-wahl): ArrowDown öffnet Chromes Passwortliste und holt Gorans "
             "Ansicht auf Arbeitsfläche 2. Felder, die schon gefüllt sind, per JavaScript absenden; sind sie leer, Portal "
             "auslassen und Goran bitten, sich in seinem Fenster einzuloggen. Nur mit seinem Ja: GORAN_ERLAUBT=1 davor.")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                             "permissionDecisionReason": grund}}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
