#!/usr/bin/env bash
# Install the whole package into a throwaway HOME and check that what it installed is right.
# Touches only temp dirs, which it removes on exit. Proves the package installs
# on a fresh machine without trusting prose.
#
# Counting files only proves something arrived. These checks compare content, so
# a truncated copy or a stale instruction block fails here instead of on a user's
# machine.

# `sh scripts/test-install.sh` runs this file under a shell that lacks [[ and
# process substitution, so start again under bash.
# On macOS, sh is bash in POSIX mode, which sets BASH_VERSION too.
case "${BASH_VERSION:-}:${SHELLOPTS:-}" in
  :*|*posix*) exec bash "$0" "$@" ;;
esac
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# One table, read by every check below. A new tool goes here and nowhere else.
# Fields: label | skills dir | instruction file. Both paths are relative to HOME.
TOOLS="
codex|.codex/skills|.codex/AGENTS.md
claude|.claude/skills|.claude/CLAUDE.md
copilot|.copilot/skills|.copilot/copilot-instructions.md
"

tool_rows() { printf '%s\n' "$TOOLS" | grep -v '^[[:space:]]*$'; }

# Compare the whole home so an unexpected tool or file fails the check.
home_contains_only() {
  local home="$1"
  shift
  [[ -d "$home" ]] || return 1
  if [[ "$#" -eq 0 ]]; then
    [[ -z "$(ls -A "$home")" ]]
    return
  fi
  diff <(printf '%s\n' "$@" | sort) <(ls -A1 "$home" | sort) >/dev/null
}

EXPECTED_PER_TOOL="$(find "$ROOT/skills" -mindepth 2 -maxdepth 2 -name SKILL.md | wc -l | tr -d ' ')"
TOOL_COUNT="$(tool_rows | wc -l | tr -d ' ')"
EXPECTED_TOTAL=$(( EXPECTED_PER_TOOL * TOOL_COUNT ))

TMP_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/toby-install-test.XXXXXX")"
trap 'rm -rf "$TMP_ROOT"' EXIT

fail=0

pass() { printf 'ok   %-9s %s\n' "$1" "$2"; }
flunk() { printf 'FAIL %-9s %s\n' "$1" "$2"; fail=1; }

install_into() {
  local home="$1"
  shift
  mkdir -p "$home"
  HOME="$home" CODEX_HOME="$home/.codex" "$ROOT/scripts/install.sh" "$@"
}

# The instruction block as base/toby.md defines it, which is what every
# installed instruction file must contain verbatim.
base_block() { cat "$ROOT/base/toby.md"; }

installed_block() {
  python3 - "$1" <<'PY'
import re, sys
from pathlib import Path
text = Path(sys.argv[1]).read_text()
match = re.search(
    r"<!-- BEGIN TOBY INSTRUCTIONS -->\n?(.*?)\n?<!-- END TOBY INSTRUCTIONS -->", text, re.S
)
if not match:
    raise SystemExit(1)
print(match.group(1).strip())
PY
}

# --- 1. fresh install ---------------------------------------------------------

FRESH="$TMP_ROOT/fresh"
install_into "$FRESH" --tool all --force >/dev/null

expected_homes=()
while IFS='|' read -r label skills_rel instr_rel; do
  expected_homes+=("${skills_rel%%/*}")
  dir="$FRESH/$skills_rel"
  instr="$FRESH/$instr_rel"

  count=0
  [[ -d "$dir" ]] && count="$(find "$dir" -mindepth 2 -maxdepth 2 -name SKILL.md | wc -l | tr -d ' ')"
  if [[ "$count" -ne "$EXPECTED_PER_TOOL" ]]; then
    flunk "$label" "$count skills installed, want $EXPECTED_PER_TOOL"
  else
    pass "$label" "$count skills"
  fi

  # Every installed skill must be byte-identical to the repo copy.
  # The installer strips .DS_Store, so a Finder copy in the repo is not a difference.
  if [[ -d "$dir" ]] && diff -r -x .DS_Store -x __pycache__ "$ROOT/skills" "$dir" >/dev/null 2>&1; then
    pass "$label" "skill contents match the repo"
  else
    flunk "$label" "installed skills differ from $ROOT/skills"
  fi

  if [[ ! -f "$instr" ]]; then
    flunk "$label" "missing instruction file $instr_rel"
  elif ! grep -q '<!-- BEGIN TOBY INSTRUCTIONS -->' "$instr"; then
    flunk "$label" "instruction marker missing in $instr_rel"
  elif ! diff <(installed_block "$instr") <(base_block) >/dev/null 2>&1; then
    flunk "$label" "instruction block in $instr_rel is out of sync with base/toby.md"
  else
    pass "$label" "instruction block matches base/toby.md"
  fi

done < <(tool_rows)

if home_contains_only "$FRESH" "${expected_homes[@]}"; then
  pass tools "--tool all creates exactly the supported tool homes"
else
  flunk tools "--tool all created unexpected tool homes"
fi

status=0
out="$(install_into "$TMP_ROOT/unsupported" --tool claude,unknown 2>&1)" || status=$?
if [[ "$status" -eq 2 && "$out" == *"Usage:"* && "$out" != *unknown* ]] \
  && home_contains_only "$TMP_ROOT/unsupported"; then
  pass tools "an unsupported tool stops the whole request before installation"
else
  flunk tools "an unsupported tool was accepted or allowed a partial install"
fi

total="$(find "$FRESH" -path '*/skills/toby-*/SKILL.md' | wc -l | tr -d ' ')"
if [[ "$total" -ne "$EXPECTED_TOTAL" ]]; then
  flunk total "$total skill files across all tools, want $EXPECTED_TOTAL"
else
  pass total "$EXPECTED_TOTAL skill files across $TOOL_COUNT tools"
fi

# --- 2. unmodified re-install updates; modified skill refuses -----------------

if install_into "$FRESH" --tool claude >/dev/null 2>&1; then
  pass update "unmodified re-install updates without --force"
else
  flunk update "unmodified re-install refused without --force"
fi

# Simulate a skill from an earlier install whose digest is recorded in
# .toby-manifest: re-running without --force must update it to the repo copy.
printf 'older repo version\n' > "$FRESH/.claude/skills/toby-voice/SKILL.md"
python3 - "$FRESH/.claude/skills/toby-voice" "$FRESH/.claude/.toby-manifest" <<'PY'
import hashlib, sys
from pathlib import Path
skill = Path(sys.argv[1])
manifest = Path(sys.argv[2])
h = hashlib.sha256()
for p in sorted(skill.rglob("*")):
    if p.is_file() and ".DS_Store" not in p.parts and "__pycache__" not in p.parts:
        h.update(p.relative_to(skill).as_posix().encode() + b"\0" + p.read_bytes() + b"\0")
lines = [l for l in (manifest.read_text().splitlines() if manifest.exists() else []) if not l.startswith("toby-voice\t")]
lines.append(f"toby-voice\t{h.hexdigest()}")
manifest.write_text("\n".join(lines) + "\n")
PY
if install_into "$FRESH" --tool claude >/dev/null 2>&1 && diff -q "$ROOT/skills/toby-voice/SKILL.md" "$FRESH/.claude/skills/toby-voice/SKILL.md" >/dev/null 2>&1; then
  pass update "stale unmodified skill updates without --force"
else
  flunk update "stale unmodified skill did not update without --force"
fi

printf 'hand edit\n' >> "$FRESH/.claude/skills/toby-voice/SKILL.md"
if install_into "$FRESH" --tool claude >/dev/null 2>&1; then
  flunk safety "modified skill was overwritten without --force"
else
  pass safety "modified skill refuses without --force"
fi
install_into "$FRESH" --tool claude --force >/dev/null 2>&1

# A conflict in one tool must stop the install for every tool before anything is
# written, and the message must list every conflicting file.
PARTIAL="$TMP_ROOT/partial"
mkdir -p "$PARTIAL/.claude/skills/toby-voice" "$PARTIAL/.codex"
printf 'hand edit\n' > "$PARTIAL/.claude/skills/toby-voice/SKILL.md"
printf 'user notes, no toby marker\n' > "$PARTIAL/.codex/AGENTS.md"

status=0
out="$(install_into "$PARTIAL" --tool all 2>&1)" || status=$?
if [[ "$status" -eq 0 ]]; then
  flunk safety "install with conflicts exited 0"
elif [[ -e "$PARTIAL/.codex/skills" ]] || ! home_contains_only "$PARTIAL" .claude .codex; then
  flunk safety "install with conflicts wrote files before it stopped"
elif [[ "$(cat "$PARTIAL/.claude/skills/toby-voice/SKILL.md")" != "hand edit" ]]; then
  flunk safety "install with conflicts replaced an existing skill"
elif ! grep -q "skills/toby-voice" <<<"$out" || ! grep -q ".codex/AGENTS.md" <<<"$out"; then
  flunk safety "the refusal did not list every conflicting file"
else
  pass safety "conflicts stop every tool, are all listed, and nothing is written"
fi

status=0
out="$(install_into "$PARTIAL" --tool all --dry-run 2>&1)" || status=$?
if [[ "$status" -ne 0 ]]; then
  flunk dry-run "exits $status when there are conflicts, want 0"
elif ! grep -q "skill directory already exists: .*skills/toby-voice" <<<"$out"; then
  flunk dry-run "does not list the conflicting files"
else
  pass dry-run "lists the conflicting files and exits 0"
fi

# Use a small local history so these checks also run from an exported checkout.
HISTORY="$(cd "$TMP_ROOT" && pwd -P)/history"
OLD="$TMP_ROOT/old"
mkdir -p "$HISTORY/scripts" "$HISTORY/skills/toby-example/references"
cp "$ROOT/scripts/install.sh" "$ROOT/scripts/skill_manifest.py" "$HISTORY/scripts/"
cp "$ROOT/AGENTS.md" "$HISTORY/"
printf 'Old skill\n' > "$HISTORY/skills/toby-example/SKILL.md"
printf 'Original note\n' > "$HISTORY/skills/toby-example/references/note.md"
# Isolate Git from a caller that started the test inside a hook.
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_OBJECT_DIRECTORY GIT_COMMON_DIR
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
git -C "$HISTORY" init -q
git -C "$HISTORY" add skills
git -C "$HISTORY" -c user.name=Fixture -c user.email=test@example.invalid \
  -c core.hooksPath=/dev/null -c commit.gpgsign=false commit -qm "Save the old skill"
mkdir -p "$OLD/.codex"
cp -R "$HISTORY/skills" "$OLD/.codex/"
printf 'Updated skill\n' > "$HISTORY/skills/toby-example/SKILL.md"

update_example() {
  local home="$1"
  shift
  HOME="$home" CODEX_HOME="$home/.codex" bash "$HISTORY/scripts/install.sh" --tool codex "$@"
}

for change in missing copied checksum; do
  edited="$TMP_ROOT/$change"
  cp -R "$OLD" "$edited"
  skill="$edited/.codex/skills/toby-example"
  case "$change" in
    missing) mv "$skill/references/note.md" "$TMP_ROOT/removed-note.md" ;;
    copied) cp "$skill/SKILL.md" "$skill/references/copied.md" ;;
    checksum) printf 'toby-example\t%064d\n' 0 > "$edited/.codex/.toby-manifest" ;;
  esac
  cp -R "$edited" "$edited-before"
  status=0
  out="$(update_example "$edited" 2>&1)" || status=$?
  if [[ "$status" -ne 1 || "$out" != *"skill directory already exists"* ]] \
    || ! diff -r "$edited-before" "$edited" >/dev/null; then
    flunk safety "$change changed the target or allowed replacement"
  else
    pass safety "$change stopped the update before it wrote anything"
  fi
done

cp -R "$OLD" "$TMP_ROOT/before-preview"
out="$(update_example "$OLD" --dry-run)"
if [[ "$out" == *"Source: $HISTORY"* && "$out" == *"matches revision"* && "$out" == *"toby-example/SKILL.md"* ]] \
  && diff -r "$TMP_ROOT/before-preview" "$OLD" >/dev/null; then
  pass dry-run "shows the selected checkout, old revision and changed paths without writing"
else
  flunk dry-run "preview changed files or omitted the source, revision or differences"
fi
if update_example "$OLD" >/dev/null \
  && diff -r "$HISTORY/skills" "$OLD/.codex/skills" >/dev/null \
  && diff "$HISTORY/AGENTS.md" "$OLD/.codex/AGENTS.md" >/dev/null; then
  pass update "the complete older copy upgrades to the selected skills and guide"
else
  flunk update "the complete older copy did not upgrade"
fi

# --- 3. surrounding text in an instruction file survives ----------------------

MERGE="$TMP_ROOT/merge"
mkdir -p "$MERGE/.claude"
cat >"$MERGE/.claude/CLAUDE.md" <<'EOF'
# My own notes

Keep this line.

<!-- BEGIN TOBY INSTRUCTIONS -->
stale content that must be replaced
<!-- END TOBY INSTRUCTIONS -->

Keep this trailing line too.
EOF

install_into "$MERGE" --tool claude --force >/dev/null

merged="$MERGE/.claude/CLAUDE.md"
if grep -q 'Keep this line.' "$merged" && grep -q 'Keep this trailing line too.' "$merged"; then
  pass merge "text around the marker block survives"
else
  flunk merge "install destroyed text outside the marker block"
fi

if grep -q 'stale content that must be replaced' "$merged"; then
  flunk merge "stale block content was left in place"
elif diff <(installed_block "$merged") <(base_block) >/dev/null 2>&1; then
  pass merge "marker block updated to base/toby.md"
else
  flunk merge "marker block does not match base/toby.md"
fi

# --- 4. a file with no marker block is not touched without --force ------------

NOMARK="$TMP_ROOT/nomark"
mkdir -p "$NOMARK/.claude"
printf 'user content, no toby marker\n' >"$NOMARK/.claude/CLAUDE.md"

if install_into "$NOMARK" --tool claude >/dev/null 2>&1; then
  flunk safety "install appended to an unmarked file without --force"
elif [[ "$(cat "$NOMARK/.claude/CLAUDE.md")" == "user content, no toby marker" ]]; then
  pass safety "unmarked instruction file left untouched"
else
  flunk safety "unmarked instruction file was modified"
fi

# Default install: the full guide, and no output style. Installing both would
# put the writing sections in front of every turn twice.
PLAIN_HOME="$TMP_ROOT/plain"
install_into "$PLAIN_HOME" --tool claude >/dev/null 2>&1
if [[ -f "$PLAIN_HOME/.claude/output-styles/toby.md" ]]; then
  flunk claude "default install shipped the output style, which duplicates the guide"
elif ! grep -q '^## Voice$' "$PLAIN_HOME/.claude/CLAUDE.md"; then
  flunk claude "default install left the writing rules out of CLAUDE.md"
else
  pass claude "default install contains the whole guide, no style"
fi

# --output-style: the style contains the writing rules and CLAUDE.md drops them.
STYLE_HOME="$TMP_ROOT/style"
install_into "$STYLE_HOME" --tool claude --output-style >/dev/null 2>&1
STYLE="$STYLE_HOME/.claude/output-styles/toby.md"
STYLE_MD="$STYLE_HOME/.claude/CLAUDE.md"
if grep -q '^## Voice$' "$STYLE_MD"; then
  flunk claude "--output-style left the writing rules in CLAUDE.md as well"
elif ! grep -q '^## Skill Routing$' "$STYLE_MD"; then
  flunk claude "--output-style dropped the operating floor from CLAUDE.md"
elif ! grep -q '^## Voice$' "$STYLE"; then
  flunk claude "--output-style did not put the writing rules in the style"
else
  pass claude "--output-style splits the guide, no section in both"
fi
if [[ ! -f "$STYLE" ]]; then
  flunk claude "output style did not install"
elif ! diff -q "$ROOT/output-styles/toby.md" "$STYLE" >/dev/null; then
  flunk claude "installed output style differs from the repo"
elif ! grep -q '^keep-coding-instructions: true$' "$STYLE"; then
  flunk claude "installed output style would switch off the coding instructions"
else
  pass claude "output style matches the repo"
fi

# --- 5. switching from --output-style back to default removes the style -------

if ! install_into "$STYLE_HOME" --tool claude >/dev/null 2>&1; then
  flunk claude "switching back to default refused on an unmodified install"
elif [[ -e "$STYLE" || -L "$STYLE" ]]; then
  flunk claude "switching back to default left $STYLE on disk"
elif ! grep -q '^## Voice$' "$STYLE_MD"; then
  flunk claude "switching back to default did not restore the full guide in CLAUDE.md"
else
  pass claude "switching from --output-style back to default removes output style file"
fi

# --- 6. auto-detect installed tools and comma-separated --tool ----------------

AUTO_HOME="$TMP_ROOT/autodetect"
mkdir -p "$AUTO_HOME/.claude" "$AUTO_HOME/.copilot" "$AUTO_HOME/.other"
if install_into "$AUTO_HOME" >/dev/null 2>&1 \
  && [[ -f "$AUTO_HOME/.claude/skills/toby-voice/SKILL.md" ]] \
  && [[ -f "$AUTO_HOME/.copilot/skills/toby-voice/SKILL.md" ]] \
  && home_contains_only "$AUTO_HOME" .claude .copilot .other \
  && home_contains_only "$AUTO_HOME/.other"; then
  pass tools "omitting --tool installs only detected tool homes"
else
  flunk tools "omitting --tool did not restrict install to detected tool homes"
fi

MULTI_HOME="$TMP_ROOT/multi"
if install_into "$MULTI_HOME" --tool claude,codex >/dev/null 2>&1 \
  && [[ -f "$MULTI_HOME/.claude/skills/toby-voice/SKILL.md" ]] \
  && [[ -f "$MULTI_HOME/.codex/skills/toby-voice/SKILL.md" ]] \
  && home_contains_only "$MULTI_HOME" .claude .codex; then
  pass tools "--tool claude,codex installs selected tools"
else
  flunk tools "--tool claude,codex did not install the selected tools"
fi

# --- 7. --link symlinks skills and output style to the checkout ---------------

LINK_HOME="$TMP_ROOT/link"
if install_into "$LINK_HOME" --tool claude --link --output-style >/dev/null 2>&1 \
  && [[ -L "$LINK_HOME/.claude/skills/toby-voice" ]] \
  && [[ "$(readlink "$LINK_HOME/.claude/skills/toby-voice")" == "$ROOT/skills/toby-voice" ]] \
  && [[ -L "$LINK_HOME/.claude/output-styles/toby.md" ]] \
  && [[ "$(readlink "$LINK_HOME/.claude/output-styles/toby.md")" == "$ROOT/output-styles/toby.md" ]]; then
  pass link "--link symlinks skills and output style to repo"
else
  flunk link "--link did not symlink skills and output style to repo"
fi

# --- 9. --status and --uninstall ----------------------------------------------

status_ok=0
status_out="$(install_into "$FRESH" --status 2>&1)" || status_ok=$?
printf 'drift\n' >> "$FRESH/.claude/skills/toby-voice/SKILL.md"
drift_rc=0
drift_out="$(install_into "$FRESH" --status 2>&1)" || drift_rc=$?
if [[ "$status_ok" -eq 0 && "$status_out" == *"in sync"* && "$drift_rc" -ne 0 && "$drift_out" == *"out of sync"* ]]; then
  pass status "--status reports sync and drift"
else
  flunk status "--status did not report sync and drift"
fi

if install_into "$MERGE" --tool claude --uninstall >/dev/null 2>&1 \
  && [[ ! -e "$MERGE/.claude/skills/toby-voice" ]] \
  && ! grep -q '<!-- BEGIN TOBY INSTRUCTIONS -->' "$MERGE/.claude/CLAUDE.md" \
  && grep -q 'Keep this line.' "$MERGE/.claude/CLAUDE.md" \
  && grep -q 'Keep this trailing line too.' "$MERGE/.claude/CLAUDE.md"; then
  pass uninstall "--uninstall removes Toby files and keeps user notes"
else
  flunk uninstall "--uninstall failed to remove Toby files or lost user notes"
fi

if [[ "$fail" -ne 0 ]]; then
  printf '\nInstall smoke test failed.\n' >&2
  exit 1
fi
printf '\nInstall smoke test passed.\n'
