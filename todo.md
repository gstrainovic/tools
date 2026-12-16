# Offene Punkte

- **Frage 1439 (Goran stellt die Antwort auf 2027 zurück): Telegram-Gruppe auf dev nach Gorans Entscheid 1438a
  (dauerhaft auf dev)?** Bis dahin bleibt die Gruppe auf dem Laptop. Kosten: dev
  (a4-ram16-disk0) kostet geschätzt 0.02 €/h, rund 15 € im Monat bei Dauerbetrieb (Preisliste
  infomaniak.com/en/hosting/public-cloud/prices: a4_ram8_disk0 0.0145, a4_ram16_disk20_perf2 0.02446 €/h), dazu
  das Volume mit 100 GB perf1 (0.00011 €/GB/h, rund 8 €/Monat). Das hebt die Schätzung des Kostenwächters (rund
  54 CHF ohne dev) über das Limit von 70 CHF (Entscheid 1351a); der Laptop läuft wegen des Kleinanzeigen-Timers
  ohnehin rund um die Uhr. Vorschlag: Telegram bleibt auf dem Laptop, dev bekommt den Zugang per Rückkanal
  (Punkt oben). Grenzen für dev: Telegram erlaubt je Bot nur einen Abrufer (409 Conflict), dev schaltet sich per
  `leerlauf-aus.timer` ohne SSH ab; Token liegt im Tresor (`~/.claude/channels/telegram/.env`), Bun fehlt hier.
  Weitere Option find-jobs-lauf (läuft dauernd, 2,6 GB RAM frei, Disk 84 % voll): dort läuft schon die Sitzung
  `telegram` für den Akquise-Bot, absichtlich nur mit Schreibrecht auf eine Datei, weil der Lauf auf derselben
  Maschine fremde Mails liest. Die Gruppe bräuchte einen eigenen Benutzer mit vollen Rechten auf eigene Klone von
  `vesna`; Gorans Chrome (Skills `temu`, `ricardo`, `browser-wahl`) fehlt dort, das wäre ein Funktionsverlust.
  Laptop müsste dann ohne `--channels` starten (`~/.local/bin/claude-akquise-start.sh` und `tools/.bashrc`).

- **Laptop von dev aus erreichbar machen:** Auf dem Linux-Laptop einmal
  `cd ~/projects/tools && git fetch && bash <(git show origin/master:laptop-zugang-einrichten.sh)` ausführen
  (fragt das sudo-Passwort). Danach auf dev `ssh laptop hostname` prüfen, den Zugang in `~/.claude/CLAUDE.md`
  (Abschnitt «System») nennen und diesen Punkt streichen.

- **Kostenwächter zählt die Instanz `dev` nicht mit:** `wartungsheft-cost-watch.sh` meldet «Unbekannter Flavor
  a4-ram16-disk0 bei Instanz dev» und das Volume `dev-boot` als nicht eingeplant (Mail «Wartungsheft Cloud:
  Ressourcen-Hinweis» vom 08.12.); die Schätzung von CHF 53.96 pro Monat ist darum zu tief, und das Startguthaben
  von CHF 300 läuft am 31.12.2026 aus. Nächster Schritt: Stundenpreis von a4-ram16-disk0 und Volumenpreis je GB im
  Infomaniak-Manager bzw. per OpenStack-API nachsehen (die öffentliche Preisseite nennt den Flavor nicht), in
  `FLAVORS` und für Volumes eintragen, Test mit einem Volume ohne Plan.

- **`fragen neu` vergibt Nummern doppelt, wenn ein anderer Rechner noch nicht gezogen ist:** `hoechste()`
  liest nur den lokalen Stand von `~/projects`, der Zähler liegt je Rechner unter `~/.local/state/fragen`.
  Frage 1348 entstand am 29.11. auf dem Laptop (find-jobs `947aa751`), kam hier erst am 30.11. um 09:24 per
  `pull` an und wurde vorher hier für fubeto nochmals vergeben. Vorschlag: `neu` zieht die Repos unter
  `~/projects` vorher (`git pull --rebase`, wie `git-sync-all`) oder bricht ab, wenn ein Repo hinter seinem
  Remote liegt; der Test dazu mit einem Repo-Paar ohne Netz.

- **`hooks/skill-hinweis.sh` verlangt Skills, die in der Sitzung nicht ladbar sind:** Das Wort «Mail» im Prompt löst
  den Hinweis auf `nachhalten` aus. Dieser Skill liegt nur in `find-jobs/.claude/skills/`, in anderen Repos meldet
  das Skill-Werkzeug «Unknown skill» (so bei einem Entwurf im Firmenkonto aus `risscockpit-client`). Vorschlag:
  `hinzu` meldet einen Skill nur, wenn es ihn unter `~/.claude/skills/` oder in `.claude/skills/` des Arbeitsordners
  (`cwd` der Hook-Eingabe) gibt, mit Test.

- **`geheimnisse holen` kennt keine Einzeldatei:** `~/.claude/CLAUDE.md` (dev) verlangt, einzelne Dateien gezielt zu
  holen, aber `holen` nimmt nur `--ueberschreiben` und übergeht weitere Argumente still; `geheimnisse holen
  ~/.config/rclone/rclone.conf` schrieb darum alle fehlenden Dateien des Tresors auf dev (abweichende blieben
  unverändert). Nächster Schritt: `holen <datei> …` holt nur die genannten Dateien und bricht bei unbekanntem
  Argument ab, mit Test.

- **Exa-Guthaben aufgebraucht:** `recherche.py` bricht mit «HTTP Error 402: Payment Required» ab;
  bis zur Aufladung nur mit `--ohne-exa` und Gegenprobe. Goran: Guthaben auf dashboard.exa.ai aufladen oder bis zum
  nächsten Monatsguthaben warten.

- **Skripte an der Session `gchrome` öffnen neue Tabs in Gorans Fenster:** `newPage()` bzw. `tab-new` wird zu
  `chrome.tabs.create({ url })` ohne Fenster und ohne `active: false` (Skill `browser-wahl`, «Keine neuen Tabs»).
  Umstellen auf einen vorhandenen Session-Tab, je Skript mit Test: `find-jobs/linkedin/suche_cli.py` (jeder
  Laptop-Lauf), `find-jobs/automation/php_versionen.py`, `find-jobs/automation/kleinanzeigen_senden.py`
  (Windows-PC, alle 15 Minuten, nur ohne vorhandenen Kleinanzeigen-Tab), `tools/gsc_indexierung.js`,
  `myfactory-anbindung/myfactory/cli_login.sh`, `vesna/action-dupes/mallz/gshop_dz.js`,
  `vesna/action-dupes/konkurrenz_kanaele.sh`, `find-jobs/akquise/verzeichnisse/omr-nachfrage-*.js` und
  `provenexpert_login.sh`. Die Video-Aufnahmen starten einen eigenen Browser und sind nicht betroffen.

- Linux-Laptop: Die Historie dieses Repos wurde am 17.11. auf dem Windows-PC erneut neu geschrieben (nach Gorans
  Entscheid 1011a auch für Frage 1085: Repo-Name der Produktfotos und Shop-Domain entfernt). Dort `git fetch` und
  `git reset --hard origin/master` (vorher Uncommittetes sichern), dann `link.sh`.

- `mailbox send|reply --draft`: Die Sperre prüft nur den Entwurfsordner. Sie soll auch den Gesendet-Ordner
  prüfen (Mails von heute an denselben Empfänger, wie beim Senden) und dann «NICHT GESPEICHERT» melden. Sonst
  entsteht ein zweiter Entwurf, wenn Goran den ersten schon aus Thunderbird gesendet hat (so bei den
  Shop-Erstkontakten in find-jobs, CRM #1880 bis #1882).

- `sprachnachricht.py`: die Grenze `av<19` aufheben, sobald faster-whisper nach 1.2.1 erscheint (Fix in
  SYSTRAN/faster-whisper#1589).
- Chrome: Goran will die «Playwright-Gruppen» in den Favoriten löschen. In den Sync-Daten stehen aber nur 31
  gespeicherte Tab-Gruppen, alle namens «Claude» (von Claude in Chrome); Goran will alle 31 weg. Kein Knopf für
  alle auf einmal. Offene Frage 3: (a) Kästchen «Tab-Gruppen» in «Browserdaten löschen» → Erweitert (laut
  browserhow.com, ungeprüft), (b) Goran löscht per Rechtsklick, (c) Klicks per ydotool nur, wenn Goran Bildschirm
  und Tastatur nicht benutzt. Zählen: Sync-Datenbank kopieren und `saved_tab_group-dt-*` mit plyvel auslesen.
- ydotool tippt in das Fenster, das gerade vorne ist, nicht in ein bestimmtes: Tastatureingaben sind in eine
  Terminal-Sitzung von Goran geraten. Bevor ydotool tippt, mit `gui-screenshot` prüfen, welches Fenster vorne ist,
  und nur arbeiten, wenn Goran nicht am Rechner ist; gehört in den Skill screenshots.
- Linux-Laptop: Der Link `~/.local/bin/umschrift-am-stueck` zeigt ins Leere, seit `umschrift_am_stueck.py` in
  `mithoeren --nachher` aufgegangen ist (`link.sh` entfernt alte Links nicht); dort einmal löschen.
- `mithoeren`: kurze Einwürfe (unter `KURZ_S`) und `--nachher` sind nur mit Attrappen getestet. Beim nächsten echten
  Meeting prüfen, ob Voxtral live weniger fremde Sprachen erfindet und ob `--nachher` an der Tondatei durchläuft.
- `fragen pruefen` meldet «VERALTET Frage 312» für `skills-privat/claude/gemeinsam.md:36`: Dort steht «Frage 312» nur als
  Beispiel für die Form einer Frage. Entweder das Beispiel ohne echte Nummer schreiben (etwa «Frage N») oder
  `fragen.py` die Regeldateien unter `skills-privat/claude/` überspringen lassen, mit Test.
