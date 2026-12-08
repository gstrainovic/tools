#!/usr/bin/env python3
"""Pre- und PostToolUse-Hook für Bash: hält das Chrome-Arbeitsfenster der playwright-cli-Session auf Arbeitsfläche 2
(Entscheid 6a, Skill browser-wahl). Bei jedem Befehl, der den Browser bedient (playwright-cli, chrome-anhaengen und
Skripte, die selbst anhängen), liest er die Fenster-ID aus ~/.config/playwright-extension/fenster-<session> und
schiebt das Fenster per Window Calls zurück, falls es auf Gorans Arbeitsfläche liegt; das meldet er Claude.
Grund: Ein Neuanhängen holt das Fenster kurz auf Gorans Arbeitsfläche, und ein Fehler danach liess es dort stehen."""
import json
import re
import subprocess
import sys
from pathlib import Path

ARBEITSFLAECHE = 1  # nullbasiert: Arbeitsfläche 2
BROWSER = re.compile(r"playwright-cli|chrome[-_]anhaengen|kleinanzeigen_senden|php_versionen|pw\.sh")
DBUS = ["gdbus", "call", "--session", "--dest", "org.gnome.Shell", "--object-path",
        "/org/gnome/Shell/Extensions/Windows", "--method"]


def main() -> int:
    try:
        daten = json.load(sys.stdin)
    except ValueError:
        return 0
    befehl = (daten.get("tool_input") or {}).get("command") or ""
    if not BROWSER.search(befehl):
        return 0
    konfig = Path.home() / ".config" / "playwright-extension"
    ids = set()
    for datei in konfig.glob("fenster-*"):
        try:
            ids.add(int(datei.read_text().strip()))
        except ValueError:
            pass
    if not ids:
        return 0
    r = subprocess.run([*DBUS, "org.gnome.Shell.Extensions.Windows.List"], capture_output=True, text=True)
    if r.returncode != 0:
        return 0
    try:
        import ast
        liste = json.loads(ast.literal_eval(r.stdout.strip())[0])
    except (ValueError, SyntaxError, IndexError):
        return 0
    verschoben = []
    for w in liste:
        if w.get("id") in ids and w.get("workspace", ARBEITSFLAECHE) != ARBEITSFLAECHE:
            subprocess.run([*DBUS, "org.gnome.Shell.Extensions.Windows.MoveToWorkspace", str(w["id"]),
                            str(ARBEITSFLAECHE)], capture_output=True)
            verschoben.append(str(w["id"]))
    if verschoben:
        text = (f"Arbeitsfenster {', '.join(verschoben)} lag auf Gorans Arbeitsfläche und wurde auf Arbeitsfläche 2 "
                "zurückgeschoben (Entscheid 6a). Prüfen, ob dort Tabs in Gorans Fenster entstanden sind, und Goran "
                "melden.")
        print(json.dumps({"hookSpecificOutput": {"hookEventName": daten.get("hook_event_name", "PreToolUse"),
                                                 "additionalContext": text}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
