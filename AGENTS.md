# Tools — TUI/Terminal Automation

Hilfsmittel zum Steuern und Beobachten von Terminal-Anwendungen unter GNOME Wayland.
Stack: Ghostty → tmux → TUI-Tools. Reine Terminal-Werkzeuge, keine Editor- oder Dateimanager-Configs.

## Vor der Arbeit: alle Repos holen

Vor jeder Arbeit alle Repos unter `~/projects` auf den Stand von GitHub bringen, nicht nur dieses: uncommittete
Änderungen committen, dann `git pull --rebase`, Konflikte melden statt selbst lösen. Ein Ordner ohne `.git`, den es
als Repo `gstrainovic/<name>` gibt (`geheimnisse holen` legt nur `.env` und `.secrets/` an), wird zum Repo gemacht
(`git init`, `git remote add origin …`, `git fetch`, `git checkout -t origin/<branch>`); ein Repo, das die Aufgabe
braucht und fehlt, wird geklont. Skripte lesen quer über die Repos (etwa der YouTube-Abgleich die Manifeste aller
Produkte) und liefern mit veraltetem oder fehlendem Stand falsche Ergebnisse. Windows: Skill `git-sync-all` mit
`-Root "$env:USERPROFILE\projects"`.

## Setup auf neuem PC

```bash
bash ~/projects/tools/setup.sh
```

Installiert: System-Pakete (tmux, wkhtmltopdf, timg, ydotool, ImageMagick), tmux2html,
mcp-tui-driver, die Konten-Vorlage für mailbox und die MCP-Config. `link.sh` (läuft in `setup.sh`,
auch allein ausführbar, idempotent) verknüpft die Scripts nach `~/.local/bin` und jeden Ordner unter
`skills/` nach `~/.claude/skills/<name>`, dazu die Skills aus dem privaten Repo
`~/projects/skills-privat` (setup.sh klont es) und von dort aus `skills-privat/claude/` die globalen Dateien
`~/.claude/CLAUDE.md` (Quelle `CLAUDE-<Rechnername>.md`, falls vorhanden, sonst `CLAUDE.md`), `~/.claude/settings.json`, `~/.claude/caveman-statusline.sh`, `~/projects/AGENTS.md`
(Quelle `projects-AGENTS.md`) und `~/.agents/.skill-lock.json` (Quelle `skill-lock.json`, Liste der fremden Skills
für `npx skills`); eine vorhandene echte Datei wird als `<ziel>.vor-link-<Zeit>` gesichert.

**Voraussetzungen:** `uv`, `cargo`, `python3`.

## Dateien

| Datei | Beschreibung |
|-------|-------------|
| `tmux2png` | tmux-Session → lesbares PNG via tmux2html + wkhtmltoimage |
| `gui-screenshot.sh` | Vollbild-Screenshot via ydotool Shift+Print (GNOME Wayland), als `~/.local/bin/gui-screenshot` verknüpft |
| `img-proto-test` | Vergleich der drei Terminal-Bildprotokolle via timg |
| `mailbox.py` | Postfächer per IMAP/SMTP lesen und schreiben, als `~/.local/bin/mailbox` verknüpft |
| `test_mailbox.py` | Unit-Tests für `mailbox.py` ohne Netz (`python3 -m unittest test_mailbox.py`) |
| `fragen.py` | Fragen an Goran: `fragen neu` vergibt eindeutige Nummern (ab 310) über alle Repos, `fragen pruefen` listet offene Fragen und meldet `VERALTET`, wo eine Stelle noch auf eine beantwortete Frage wartet; als `~/.local/bin/fragen` verknüpft, Tests `python3 -m unittest test_fragen.py` |
| `mailbox-accounts.example.toml` | Vorlage für `~/.config/mail/accounts.toml` |
| `thunderbird_konten.py` | Thunderbird (Flatpak ESR) um fehlende Konten aus `accounts.toml` ergänzen, als `~/.local/bin/thunderbird-konten` verknüpft |
| `test_thunderbird_konten.py` | Unit-Tests gegen ein Test-Profil im tmp-Ordner, NSS echt (`python3 -m unittest test_thunderbird_konten.py`) |
| `fr_po_pruefen.py` | Französische `.po` prüfen (SPTE-Typografie, Glossar, Platzhalter), als `~/.local/bin/fr-po-pruefen` verknüpft; Aufruf in den `bin-test.sh` der WordPress-Plugin-Repos |
| `test_fr_po_pruefen.py` | Tests dazu, Fälle aus SPTEs `regex.test.js` (`uv run --with regex python3 -m unittest test_fr_po_pruefen.py`) |
| `fr-po/` | Glossar des französischen Teams als CSV mit Quelle und Abrufdatum (`fr-po-pruefen --glossar-aktualisieren`) |
| `chrome_sitzung.py` | Cookies gewählter Domains aus Gorans Chrome entschlüsseln und als Speicherstand für `playwright-cli state-load` schreiben, als `~/.local/bin/chrome-sitzung` verknüpft; gesperrt durch `hooks/browser-profil.sh` (Gorans Regel: nur Gorans Chrome per CDP, Skill browser-wahl) |
| `test_chrome_sitzung.py` | Tests gegen eine Cookie-Datenbank im tmp-Ordner (`uv run --with cryptography python -m unittest test_chrome_sitzung.py`) |
| `chrome_anhaengen.py` | playwright-cli-Session `gchrome` über die Playwright Extension an Gorans Chrome hängen, ohne Dialog, als `~/.local/bin/chrome-anhaengen` verknüpft; Linux: Arbeitsfenster minimiert, Windows: Arbeitsfenster auf dem virtuellen Desktop 2; Einrichtung im Skill browser-wahl |
| `test_chrome_anhaengen.py` | Tests des Linux-Zweigs mit falschem playwright-cli, gdbus und google-chrome im PATH (`python3 -m unittest test_chrome_anhaengen.py`) |
| `test_chrome_anhaengen_windows.py` | Tests des Windows-Zweigs mit falschem Desktop und playwright-cli im Modul, laufen auf jedem System (`python3 -m unittest test_chrome_anhaengen_windows.py`) |
| `vendor/virtualdesktop/` | Quelle von MScholtes/VirtualDesktop (V1.21, MIT) für Windows 11 24H2; `chrome_anhaengen.py` baut daraus `%LOCALAPPDATA%\virtualdesktop\vd.exe` |
| `mithoeren.py` | Live-Umschrift eines Online-Meetings (Mikrofon = Goran, Lautsprecher = Gegenüber) mit Voxtral in eine wachsende Textdatei, die Claude Code per Monitor mitliest; mit `--ton` bleibt das Gespräch als Stereo-Opus zum Nachhören von Hörfehlern; mit `--nachher <ton>` schreibt es diese Tondatei nach dem Meeting je Kanal am Stück neu um (trifft mehr als live; Ablauf im Skill meeting-hilfe); als `~/.local/bin/mithoeren` verknüpft. Namen von Kunden nur beim Aufruf per `--begriffe`, nie hier im öffentlichen Repo |
| `test_mithoeren.py` | Tests mit erzeugten WAV-Stücken, falscher Umschrift und Attrappen für ffmpeg und httpx (`uv run --python 3.13 python -m unittest test_mithoeren`) |
| `bildschirmaufnahme.py` | Bildschirm während eines Meetings in mp4-Stücken aufnehmen (GNOME Shell per D-Bus, kein Dialog, ohne Ton), damit Claude Code Standbilder von geteilten Bildschirmen ziehen kann; neben `mithoeren` starten, als `~/.local/bin/bildschirmaufnahme` verknüpft; Details im Skill screenshots |
| `wartungsheft-cost-watch.sh` | Kostenwächter für das OpenStack-Projekt bei Infomaniak (schätzt Monatskosten, mailt über Limit, legt abgeschaltete Dev-Instanzen per `dev-instanz-stilllegen.sh` still), als `~/.local/bin/wartungsheft-cost-watch` verknüpft; Aufruf im Tagescheck von find-jobs, Details im Skill infomaniak. Darf Git-Bash `curl` nicht ausführen (Windows-Firmen-PC), mailt es über `curl.exe` von Windows; Tests `bash tests/test-cost-watch.sh` |
| `chrome-policy/` | Chrome-Richtlinie, die die Playwright Extension ohne Klick installiert (nach `/etc/opt/chrome/policies/managed/`) |
| `.bashrc` | Shell-Aliase, wird von `~/.bashrc` gesourced |
| `setup.sh` | Einrichtungs-Script für neuen PC |
| `link.sh` | Verknüpfungen für Scripts und Skills |
| `link.ps1` | Windows: Skills als Junction, dazu Starter für Git-Bash in `~\.local\bin` (`gsc`, `ads`, `bing`, `fragen`, `chrome-anhaengen`, `wartungsheft-cost-watch`, `mailbox` über `find-jobs\.secrets\mailbox`); nur aus Git-Bash aufrufbar, Python findet sie per `subprocess` nicht |
| `skills/` | User-Skills für Claude Code, je Ordner eine `SKILL.md` |
| `mcps.json` | MCP-Server-Konfigurationen (aus `~/.claude.json`) |
| `tests/` | Konsistenz-Tests für Doku, Scripts und Skills |

## Screenshots und TUI-Steuerung

tmux2png, gui-screenshot, tmux-mcp und tui-driver: Skill screenshots (`skills/screenshots/SKILL.md`).

## img-proto-test

Zeigt dasselbe Bild nacheinander per iTerm2-Protokoll, Kitty Graphics Protocol und Sixel,
mit Zeitmessung. **Muss außerhalb von tmux laufen** — tmux filtert die Protokolle weg.
Ghostty spricht Kitty Graphics Protocol nativ.

## mailbox

Konten, IMAP/SMTP, Befehle und Entwicklung: Skill mailbox (im privaten Repo `~/projects/skills-privat`).

## Google Drive per rclone (Windows-PC)

Die Verbindung `gdrive:` (Konto g.strainovic@gmail.com, Konfiguration laut `rclone config file` im scoop-Ordner)
nutzt eine eigene OAuth-Kennung aus dem Google-Cloud-Projekt `rclone-gdrive-513615` (App «rclone Strainovic»,
extern, veröffentlicht, nicht überprüft; Client-Typ Desktop ohne Häkchen «AI-powered agent»). Veröffentlicht, weil
im Teststatus die Anmeldung nach 7 Tagen verfällt. Das Veröffentlichen und das Anlegen des Clients nehmen in der
Cloud Console keine Klicks per Skript an; das macht Goran von Hand. Neu anmelden: `rclone config reconnect gdrive:
--auto-confirm`, die Google-Warnung «App nicht überprüft» über «Erweitert» bestätigen. Einzelne Datei holen:
`rclone copy gdrive: <ziel> --drive-root-folder-id <ordner-id> --include "<name>"`.

## Tests

```bash
bash tests/test-repo-consistency.sh
```

Prüft, dass Doku und `setup.sh` nur auf real vorhandene Dateien verweisen, dass keine
Referenzen auf abgeschaffte Tools zurückkommen, dass alle Scripts syntaktisch valide
und ausführbar sind, dass jeder Skill gültiges Frontmatter hat und dass `link.sh` in einem
leeren HOME alle Verknüpfungen anlegt.
