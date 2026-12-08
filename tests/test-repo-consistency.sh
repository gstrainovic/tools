#!/bin/bash
# tests/test-repo-consistency.sh — Doku und Setup gegen den echten Repo-Inhalt pruefen
# Verhindert, dass CLAUDE.md/README.md/setup.sh auf geloeschte Tools verweisen.
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PASS=0
FAIL=0

fail() { echo "FAIL: $1"; FAIL=$((FAIL + 1)); }
pass() { echo "PASS: $1"; PASS=$((PASS + 1)); }

DOCS=(CLAUDE.md README.md setup.sh link.sh tmux2png img-proto-test)

# Test 1: Keine Referenzen auf abgeschaffte Tools
for term in wezterm WezTerm yazi Yazi nvim neovim Neovim lazyvim LazyVim zed Zed; do
    HITS=""
    for doc in "${DOCS[@]}"; do
        [[ -f "$ROOT/$doc" ]] || continue
        if grep -qF -- "$term" "$ROOT/$doc"; then
            HITS="$HITS $doc"
        fi
    done
    if [[ -z "$HITS" ]]; then
        pass "keine Referenz auf '$term'"
    else
        fail "'$term' noch referenziert in:$HITS"
    fi
done

# Test 2: Jede in setup.sh kopierte Datei existiert auch
while read -r script; do
    if [[ -f "$ROOT/$script" ]]; then
        pass "setup.sh kopiert vorhandenes '$script'"
    else
        fail "setup.sh kopiert nicht existierendes '$script'"
    fi
done < <(grep -oP '(?<=\$SCRIPT_DIR/)[A-Za-z0-9._-]+' "$ROOT/setup.sh" | sort -u)

# Test 3: Jede in der CLAUDE.md-Dateitabelle genannte Datei existiert
while read -r entry; do
    if [[ -e "$ROOT/$entry" ]]; then
        pass "CLAUDE.md nennt vorhandenes '$entry'"
    else
        fail "CLAUDE.md nennt nicht existierendes '$entry'"
    fi
done < <(grep -oP '^\| `\K[^`]+' "$ROOT/CLAUDE.md" | sort -u)

# Test 4: Alle Shell-Scripts sind syntaktisch valide und ausfuehrbar
for f in "$ROOT"/*.sh "$ROOT"/tmux2png "$ROOT"/img-proto-test "$ROOT"/tests/*.sh; do
    [[ -f "$f" ]] || continue
    name="$(basename "$f")"
    if bash -n "$f" 2>/dev/null; then
        pass "$name: Syntax ok"
    else
        fail "$name: Syntax-Fehler"
    fi
    if [[ -x "$f" ]]; then
        pass "$name: ausfuehrbar"
    else
        fail "$name: nicht ausfuehrbar"
    fi
done

# Test 5: .bashrc ist sourcebar (wird von ~/.bashrc eingebunden, kein Script)
if bash -n "$ROOT/.bashrc" 2>/dev/null; then
    pass ".bashrc: Syntax ok"
else
    fail ".bashrc: Syntax-Fehler"
fi

# Test 6: mailbox.py kompiliert und seine Unit-Tests laufen (ohne Netz)
if python3 -m py_compile "$ROOT/mailbox.py" 2>/dev/null; then
    pass "mailbox.py: Syntax ok"
else
    fail "mailbox.py: Syntax-Fehler"
fi
if (cd "$ROOT" && python3 -m unittest -q test_mailbox.py >/dev/null 2>&1); then
    pass "test_mailbox.py: Unit-Tests grün"
else
    fail "test_mailbox.py: Unit-Tests rot"
fi
if (cd "$ROOT" && python3 -m unittest -q test_geheimnisse.py >/dev/null 2>&1); then
    pass "test_geheimnisse.py: Unit-Tests grün"
else
    fail "test_geheimnisse.py: Unit-Tests rot"
fi
if (cd "$ROOT" && python3 -m unittest -q test_thunderbird_konten.py >/dev/null 2>&1); then
    pass "test_thunderbird_konten.py: Unit-Tests grün"
else
    fail "test_thunderbird_konten.py: Unit-Tests rot"
fi

# Test 7: Jeder Skill unter skills/ hat Frontmatter mit name = Ordnername und einer description
for skill in "$ROOT"/skills/*/; do
    [[ -d "$skill" ]] || continue
    name="$(basename "$skill")"
    file="$skill/SKILL.md"
    if [[ ! -f "$file" ]]; then
        fail "skills/$name: SKILL.md fehlt"
        continue
    fi
    if [[ "$(head -1 "$file")" == "---" ]] \
        && awk 'NR>1 && /^---$/ {exit} NR>1' "$file" | grep -qxE "name: ('$name'|\"$name\"|$name)" \
        && awk 'NR>1 && /^---$/ {exit} NR>1' "$file" | grep -qE '^description: .+'; then
        pass "skills/$name: Frontmatter ok"
    else
        fail "skills/$name: Frontmatter ohne 'name: $name' oder description"
    fi
done

# Test 8: link.sh verknüpft die Skills nach ~/.claude/skills (ohne echtes HOME anzufassen)
TMP_HOME="$(mktemp -d)"
if HOME="$TMP_HOME" bash "$ROOT/link.sh" >/dev/null 2>&1 && HOME="$TMP_HOME" bash "$ROOT/link.sh" >/dev/null 2>&1; then
    ok=1
    for skill in "$ROOT"/skills/*/; do
        name="$(basename "$skill")"
        [[ "$(readlink -e "$TMP_HOME/.claude/skills/$name")" == "$(readlink -e "$skill")" ]] || ok=0
    done
    [[ "$(readlink -e "$TMP_HOME/.local/bin/gui-screenshot")" == "$ROOT/gui-screenshot.sh" ]] || ok=0
    [[ "$(readlink -e "$TMP_HOME/.local/bin/thunderbird-konten")" == "$ROOT/thunderbird_konten.py" ]] || ok=0
    if [[ $ok -eq 1 ]]; then
        pass "link.sh: Skills und Scripts verknüpft, zweimal ausführbar"
    else
        fail "link.sh: Verknüpfungen fehlen oder zeigen falsch"
    fi
else
    fail "link.sh: läuft nicht fehlerfrei (zweimal hintereinander)"
fi
rm -rf "$TMP_HOME"

# Test 9: link.sh verknüpft auch die Skills aus dem privaten Repo ~/projects/skills-privat
TMP_HOME="$(mktemp -d)"
mkdir -p "$TMP_HOME/projects/skills-privat/skills/probe"
printf -- '---\nname: probe\ndescription: Test\n---\n' > "$TMP_HOME/projects/skills-privat/skills/probe/SKILL.md"
if HOME="$TMP_HOME" bash "$ROOT/link.sh" >/dev/null 2>&1 \
    && [[ "$(readlink -e "$TMP_HOME/.claude/skills/probe")" == "$TMP_HOME/projects/skills-privat/skills/probe" ]]; then
    pass "link.sh: private Skills aus ~/projects/skills-privat verknüpft"
else
    fail "link.sh: private Skills aus ~/projects/skills-privat fehlen"
fi
rm -rf "$TMP_HOME"

# Test 10: link.sh verknüpft die globale CLAUDE.md aus skills-privat und sichert eine vorhandene echte Datei
TMP_HOME="$(mktemp -d)"
mkdir -p "$TMP_HOME/projects/skills-privat/claude" "$TMP_HOME/.claude"
echo "# Global" > "$TMP_HOME/projects/skills-privat/claude/CLAUDE.md"
echo "# Alt" > "$TMP_HOME/.claude/CLAUDE.md"
if HOME="$TMP_HOME" bash "$ROOT/link.sh" >/dev/null 2>&1 \
    && [[ "$(readlink -e "$TMP_HOME/.claude/CLAUDE.md")" == "$TMP_HOME/projects/skills-privat/claude/CLAUDE.md" ]] \
    && grep -q '# Alt' "$TMP_HOME"/.claude/CLAUDE.md.vor-link-* 2>/dev/null; then
    pass "link.sh: globale CLAUDE.md aus skills-privat verknüpft, alte Datei gesichert"
else
    fail "link.sh: globale CLAUDE.md nicht verknüpft oder alte Datei nicht gesichert"
fi
rm -rf "$TMP_HOME"

# Test 10a: Gibt es CLAUDE-<Rechnername>.md, verknüpft link.sh diese statt CLAUDE.md
TMP_HOME="$(mktemp -d)"
mkdir -p "$TMP_HOME/projects/skills-privat/claude"
echo "# Global" > "$TMP_HOME/projects/skills-privat/claude/CLAUDE.md"
echo "# Server" > "$TMP_HOME/projects/skills-privat/claude/CLAUDE-testrechner.md"
if HOME="$TMP_HOME" RECHNER=testrechner bash "$ROOT/link.sh" >/dev/null 2>&1 \
    && [[ "$(readlink -e "$TMP_HOME/.claude/CLAUDE.md")" == "$TMP_HOME/projects/skills-privat/claude/CLAUDE-testrechner.md" ]] \
    && HOME="$TMP_HOME" RECHNER=anderer bash "$ROOT/link.sh" >/dev/null 2>&1 \
    && [[ "$(readlink -e "$TMP_HOME/.claude/CLAUDE.md")" == "$TMP_HOME/projects/skills-privat/claude/CLAUDE.md" ]]; then
    pass "link.sh: CLAUDE-<Rechnername>.md hat Vorrang, sonst CLAUDE.md"
else
    fail "link.sh: CLAUDE-<Rechnername>.md nicht berücksichtigt"
fi
rm -rf "$TMP_HOME"

# Test 10b: link.sh verknüpft die übrigen globalen Dateien aus skills-privat/claude und sichert vorhandene echte Dateien
TMP_HOME="$(mktemp -d)"
mkdir -p "$TMP_HOME/projects/skills-privat/claude" "$TMP_HOME/.claude"
declare -A GLOBALE=(
    [settings.json]=".claude/settings.json"
    [caveman-statusline.sh]=".claude/caveman-statusline.sh"
    [projects-AGENTS.md]="projects/AGENTS.md"
    [skill-lock.json]=".agents/.skill-lock.json"
)
for quelle in "${!GLOBALE[@]}"; do echo "neu" > "$TMP_HOME/projects/skills-privat/claude/$quelle"; done
echo "alt" > "$TMP_HOME/.claude/settings.json"
ok=1
if HOME="$TMP_HOME" bash "$ROOT/link.sh" >/dev/null 2>&1 && HOME="$TMP_HOME" bash "$ROOT/link.sh" >/dev/null 2>&1; then
    for quelle in "${!GLOBALE[@]}"; do
        [[ "$(readlink -e "$TMP_HOME/${GLOBALE[$quelle]}")" == "$TMP_HOME/projects/skills-privat/claude/$quelle" ]] || ok=0
    done
    grep -q 'alt' "$TMP_HOME"/.claude/settings.json.vor-link-* 2>/dev/null || ok=0
else
    ok=0
fi
if [[ $ok -eq 1 ]]; then
    pass "link.sh: settings.json, Statuszeile, projects/AGENTS.md und Skill-Lock aus skills-privat verknüpft"
else
    fail "link.sh: globale Dateien aus skills-privat fehlen oder alte Datei nicht gesichert"
fi
rm -rf "$TMP_HOME"

# Test 11: öffentliches Repo ohne Kunden- oder Arbeitgebernamen (Sperrliste aus dem privaten find-jobs, falls da)
SPERRLISTE="$HOME/projects/find-jobs/akquise/website-sperrbegriffe.txt"
if [[ -f "$SPERRLISTE" ]]; then
    muster="$(grep -v '^[[:space:]]*#' "$SPERRLISTE" | sed '/^[[:space:]]*$/d' | paste -sd'|')"
    treffer="$(cd "$ROOT" && git ls-files -z | xargs -0 grep -l -i -E "$muster" -- 2>/dev/null | grep -v '^tests/' || true)"
    if [[ -z "$treffer" ]]; then
        pass "öffentliches Repo: keine Begriffe aus der Sperrliste"
    else
        fail "öffentliches Repo: Sperrbegriffe in: $treffer"
    fi
else
    pass "öffentliches Repo: Sperrliste nicht vorhanden, übersprungen"
fi

echo ""
echo "$PASS passed, $FAIL failed"
[[ $FAIL -eq 0 ]]
