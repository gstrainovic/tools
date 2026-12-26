#!/usr/bin/env python3
"""Protokolliert, wann das Chrome-Arbeitsfenster (Skill browser-wahl) auf Gorans Bildschirm erscheint oder den Fokus
bekommt, samt den Browserbefehlen der letzten 15 s. Zweck: den Auslöser des Sprungs auf Arbeitsfläche 2 finden
(find-jobs/TODO.md, Entscheid 1515b). Läuft als Benutzerdienst `fenster-protokoll`, ändert nichts am Bildschirm.
Protokoll: ~/.local/state/fenster-protokoll.log. Tests: test_fenster_protokoll.py."""
import ast
import datetime
import json
import subprocess
import time
from collections import deque
from pathlib import Path

ID_DATEI = Path.home() / ".config/playwright-extension/fenster-gchrome"
LOG = Path.home() / ".local/state/fenster-protokoll.log"
LISTE = ["gdbus", "call", "--session", "--dest", "org.gnome.Shell", "--object-path",
         "/org/gnome/Shell/Extensions/Windows", "--method", "org.gnome.Shell.Extensions.Windows.List"]


def lage(fenster: list, arbeitsfenster: int) -> tuple | None:
    """(sichtbar, Fokus) des Arbeitsfensters, None ohne Arbeitsfenster."""
    a = next((w for w in fenster if w.get("id") == arbeitsfenster), None)
    return (bool(a.get("in_current_workspace")), bool(a.get("focus"))) if a else None


def meldung(alt: tuple | None, neu: tuple | None, befehle: list) -> str | None:
    """Zeile bei einem Wechsel zu sichtbar oder Fokus, sonst None."""
    if not neu or neu == alt or not any(neu):
        return None
    return f"sichtbar={neu[0]} fokus={neu[1]} befehle={befehle or ['keine: vermutlich Goran selbst']}"


def browserbefehle() -> list:
    r = subprocess.run(["pgrep", "-af", "playwright-cli.* (run-code|goto|click|press|tab-|attach|fill)|[c]hrome.anhaengen"],
                       capture_output=True, text=True)
    return [z.split(" ", 1)[1][-160:] for z in r.stdout.splitlines() if "pgrep" not in z and "bash -c" not in z]


def main() -> None:
    alt, letzte = None, deque()
    while True:
        try:
            r = subprocess.run(LISTE, capture_output=True, text=True, timeout=5)
            neu = lage(json.loads(ast.literal_eval(r.stdout.strip())[0]), int(ID_DATEI.read_text()))
        except (OSError, ValueError, SyntaxError, IndexError, subprocess.TimeoutExpired):
            time.sleep(5)
            continue
        jetzt = time.time()
        for b in browserbefehle():
            if not letzte or letzte[-1][1] != b:
                letzte.append((jetzt, b))
            else:
                letzte[-1] = (jetzt, b)
        while letzte and jetzt - letzte[0][0] > 15:
            letzte.popleft()
        zeile = meldung(alt, neu, [b for _, b in letzte])
        if zeile:
            with LOG.open("a") as f:
                f.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S.%f} {zeile}\n")
        alt = neu
        time.sleep(0.4)


if __name__ == "__main__":
    main()
