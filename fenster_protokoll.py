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
EINGABE_MS = 1500  # Abfragetakt 0,4 s plus Animation des Wechsels
LISTE = ["gdbus", "call", "--session", "--dest", "org.gnome.Shell", "--object-path",
         "/org/gnome/Shell/Extensions/Windows", "--method", "org.gnome.Shell.Extensions.Windows.List"]


def lage(fenster: list, arbeitsfenster: int) -> tuple | None:
    """(sichtbar, Fokus) des Arbeitsfensters, None ohne Arbeitsfenster."""
    a = next((w for w in fenster if w.get("id") == arbeitsfenster), None)
    return (bool(a.get("in_current_workspace")), bool(a.get("focus"))) if a else None


def meldung(alt: tuple | None, neu: tuple | None, befehle: list, leerlauf_ms: int | None = None) -> str | None:
    """Zeile bei jedem Wechsel, sonst None. Eine Eingabe kurz davor (Tastatur, Maus) heisst: Goran selbst."""
    if not neu or neu == alt or (alt is None and not any(neu)):
        return None
    if leerlauf_ms is None:
        wer = "Eingabe unbekannt"
    elif leerlauf_ms <= EINGABE_MS:
        wer = f"Goran selbst (Eingabe vor {leerlauf_ms} ms)"
    else:
        wer = f"ohne Eingabe (letzte vor {leerlauf_ms} ms)"
    return f"sichtbar={neu[0]} fokus={neu[1]} {wer} befehle={befehle}"


def leerlauf() -> int | None:
    r = subprocess.run(["gdbus", "call", "--session", "--dest", "org.gnome.Mutter.IdleMonitor", "--object-path",
                        "/org/gnome/Mutter/IdleMonitor/Core", "--method", "org.gnome.Mutter.IdleMonitor.GetIdletime"],
                       capture_output=True, text=True, timeout=5)
    zahl = r.stdout.strip().split(" ")[-1].strip("(),")
    return int(zahl) if zahl.isdigit() else None


def browserbefehle() -> list:
    r = subprocess.run(["pgrep", "-af", "playwright-cli.* (run-code|goto|click|press|tab-|attach|fill)|[c]hrome.anhaengen"],
                       capture_output=True, text=True)
    return [z.split(" ", 1)[1][-160:] for z in r.stdout.splitlines()
            if " node " in z and "pgrep" not in z and "bash -c" not in z]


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
        zeile = meldung(alt, neu, list(dict.fromkeys(b for _, b in letzte)), leerlauf() if neu != alt else None)
        if zeile:
            with LOG.open("a") as f:
                f.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S.%f} {zeile}\n")
        alt = neu
        time.sleep(0.4)


if __name__ == "__main__":
    main()
